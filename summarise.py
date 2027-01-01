# /// script
# requires-python = ">=3.11"
# dependencies = ["matplotlib"]
# ///
"""Summarise a job: summary.md with charts, summary.csv and a trajectory.md per trial.

    uv run summarise.py              # newest job
    uv run summarise.py jobs/<name>  # a particular job
    uv run summarise.py --stages     # also break each trial into stages (uses a model)
"""

import argparse
import csv
import hashlib
import json
import os
import sys
from datetime import datetime
from pathlib import Path

import report
import stages
from transcripts import MAX_LINES, chain, export_markdown, load, trajectory_paths

ROOT = Path(__file__).resolve().parent
COLUMNS = [
    "task", "trial", "agent", "agent_version", "model", "effort", "reward", "wall_s", "agent_s",
    "input_tokens", "cached_tokens", "output_tokens", "cost_usd", "tool_calls", "error", "collection",
    "trajectory", "artifacts", "working_files",
]
# From board-facts.json, which only circuit benchmarks have.
BOARD = {"bom_usd": "total_usd", "bom_without_dsub_usd": "without_dsub_usd", "board_width_mm": "width_mm",
         "board_height_mm": "height_mm", "board_area_cm2": "area_cm2"}
STAGE_COLUMNS = [
    "task", "trial", "agent", "model", "stage", "steps", "time_s", "input_tokens",
    "cached_tokens", "output_tokens", "cost_usd", "cost_estimated", "tool_calls",
]


def newest_job(jobs: Path) -> Path:
    # config.json is written when a job starts, so its mtime orders jobs by start time.
    found = [p.parent for p in jobs.glob("*/config.json")]
    if not found:
        sys.exit(f"no jobs in {jobs}")
    return max(found, key=lambda d: (d / "config.json").stat().st_mtime)


def seconds(start: str | None, end: str | None) -> float | None:
    if not (start and end):
        return None
    delta = datetime.fromisoformat(end) - datetime.fromisoformat(start)
    return round(delta.total_seconds(), 1)


def working_time(trial: Path, execution: dict) -> float | None:
    """The agent's time, without any pause at a usage limit: pause.json, written by hand, has its length as {"seconds": 8208}."""
    total = seconds(execution.get("started_at"), execution.get("finished_at"))
    return None if total is None else round(total - load(trial / "pause.json").get("seconds", 0), 1)


def count_tool_calls(trajectories: list[dict]) -> int:
    """Tool calls in ATIF trajectories, including embedded subagents."""
    total = 0
    for trajectory in trajectories:
        total += sum(
            len(step.get("tool_calls") or [])
            for step in trajectory.get("steps") or []
            if not step.get("is_copied_context")
        )
        total += count_tool_calls(trajectory.get("subagent_trajectories") or [])
    return total


def tool_calls(trial: Path) -> int | None:
    trajectories = [t for path in trajectory_paths(trial) for t in chain(path)]
    return count_tool_calls(trajectories) if trajectories else None


def digest(path: Path) -> str:
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def files_under(folder: Path) -> list[Path]:
    # Links are skipped so that nothing an agent left can point outside the trial.
    return sorted(
        p for p in folder.rglob("*")
        if p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(folder.resolve())
        and "__pycache__" not in p.parts and ".git" not in p.parts
    )


def collection_problems(trial: Path) -> str:
    """Artifacts Harbor didn't save. A failed collection doesn't fail the trial."""
    manifests = [trial / "artifacts" / "manifest.json", *sorted(trial.glob("steps/*/artifacts/manifest.json"))]
    problems = []
    for path in manifests:
        if not path.is_file():
            continue
        entries = load(path)
        if not isinstance(entries, list):
            problems.append("unreadable manifest")
            continue
        problems += [f"{e.get('status')}: {e.get('source')}" for e in entries if e.get("status") in ("failed", "skipped")]
    return "; ".join(problems)


# What a person would open first. Anything else comes after these, and JSON, logs and the like last.
FILE_ORDER = [
    {".pdf"}, {".md"}, {".html", ".svg", ".png", ".jpg", ".jpeg"}, {".zip", ".step", ".stl"}, {".csv", ".xlsx"},
    {".kicad_pro", ".kicad_sch", ".kicad_pcb", ".tsx", ".ato"},
]
FILES_LAST = {".json", ".jsonl", ".log", ".lock", ".txt", ".data"}
GENERATED = {"dist", "build", "cache", "node_modules"}


def priority(path: Path, base: Path) -> tuple:
    """Sorts files by how useful they are to a reader: deliverables, then sources, then generated files."""
    folders, name, kind = path.relative_to(base).parts[:-1], path.name.lower(), path.suffix.lower()
    generated = name.startswith(".") or any(f.startswith(".") or f.lower() in GENERATED for f in folders)
    rank = next((i for i, kinds in enumerate(FILE_ORDER) if kind in kinds), len(FILE_ORDER) + (kind in FILES_LAST))
    return generated, "output" not in folders, rank, "schematic" not in name, len(folders), path.as_posix().lower()


def created_files(trial: Path, result: dict) -> tuple[list[Path], list[Path]]:
    """(files the agent added or changed, scratch files from /tmp)."""
    task = (result.get("config", {}).get("task") or {}).get("path")
    environment = ROOT / task / "environment" if task else None
    inputs = {digest(p) for p in files_under(environment)} if environment and environment.is_dir() else set()
    created, scratch = [], []
    for base in [trial / "artifacts", *sorted(trial.glob("steps/*/artifacts"))]:
        if not base.is_dir():
            continue
        for path in sorted(files_under(base), key=lambda p: priority(p, base)):
            relative = path.relative_to(base)
            if relative.as_posix() == "manifest.json" or relative.parts[0] == "logs":
                continue
            if relative.parts[0] == "tmp":
                scratch.append(path)
            elif digest(path) not in inputs:
                created.append(path)
    return created, scratch


def relative(path: Path) -> str:
    try:
        return Path(os.path.relpath(path, ROOT)).as_posix()
    except ValueError:  # another drive
        return path.resolve().as_uri()


def total(contexts: list[dict], key: str):
    values = [c[key] for c in contexts if c.get(key) is not None]
    return sum(values) if values else None


def openrouter_calls(trial: Path) -> list[dict]:
    """Every model call and web search, as logged by the adapter in the agents image."""
    try:
        lines = (trial / "agent" / "openrouter-usage.jsonl").read_text(encoding="utf-8").splitlines()
        return [json.loads(line) for line in lines]
    except (OSError, ValueError):
        return []


def cap_reviews(found: dict, electrical: dict) -> dict:
    """The review columns with electrical.json's cap applied, and the scores before it.

    Worked out from the faults each time, so reviews that are redone after the electrical checks are capped too."""
    capped, uncapped = {}, {}
    for column, value in found.items():
        kind = column.removesuffix("_review")
        hit = any(f["review"] in (kind, "both") for f in electrical["fatal"])
        capped[column] = min(value, electrical["cap"]) if hit and value is not None else value
        uncapped[f"{kind}_uncapped"] = value
    return {**capped, **uncapped, "fatal_faults": "; ".join(f["check"] for f in electrical["fatal"])}


def extras(trial: Path) -> dict:
    """Columns from files that a benchmark's own scripts leave in a trial: any review-<kind>.json, electrical.json, which can
    cap those reviews, and board-facts.json.

    source.json marks a run that was imported rather than made by Harbor here. It says where the run came from."""
    reviews = {path.stem.removeprefix("review-"): load(path) for path in sorted(trial.glob("review-*.json"))}
    found = {f"{kind}_review": review["score"] for kind, review in reviews.items() if "score" in review}  # one reviewer's answers have none
    if electrical := load(trial / "electrical.json"):
        found = cap_reviews(found, electrical)
    if board := load(trial / "board-facts.json"):
        found |= {column: board.get(key) for column, key in BOARD.items()}
    if source := load(trial / "source.json"):
        found["source"] = source.get("url")
    return found


def add_extras(rows: list[dict]) -> list[str]:
    """All the columns this job needs. Fills in None where a trial lacks one that others have."""
    reviews = sorted({c for r in rows for c in r if c.endswith("_review")})
    electrical = sorted({c for r in rows for c in r if c.endswith("_uncapped")}) + ["fatal_faults"] * any("fatal_faults" in r for r in rows)
    board = [c for c in BOARD if any(c in r for r in rows)]
    place = COLUMNS.index("reward") + 1
    columns = COLUMNS[:place] + reviews + electrical + board + COLUMNS[place:] + (["source"] if any("source" in r for r in rows) else [])
    for r in rows:
        for column in [*columns, *BOARD]:
            r.setdefault(column, None)
    return columns


def row(trial: Path, result: dict, max_lines: int = MAX_LINES) -> dict:
    config = result.get("config", {}).get("agent", {})
    steps = result.get("step_results") or []
    # Single-step trials record agent_result; multi-step trials record one per step.
    contexts = [result["agent_result"]] if result.get("agent_result") else [
        s["agent_result"] for s in steps if s.get("agent_result")
    ]
    rewards = (result.get("verifier_result") or {}).get("rewards") or {}
    errors = [result.get("exception_info")] + [s.get("exception_info") for s in steps]
    execution = result.get("agent_execution") or {}
    tokens = [total(contexts, key) for key in ("n_input_tokens", "n_cache_tokens", "n_output_tokens")]
    cost = total(contexts, "cost_usd")
    if calls := openrouter_calls(trial):  # exact, and includes subagents, which Antigravity's own totals don't
        tokens = [sum(c[key] for c in calls) for key in ("input_tokens", "cached_tokens", "output_tokens")]
        cost = sum(c["cost_usd"] or 0.0 for c in calls)
    created, scratch = created_files(trial, result)
    agent = config.get("name") or config.get("import_path")
    transcript = export_markdown(
        trial, f"{result.get('task_name')} - {agent} {config.get('model_name') or ''}", max_lines
    )
    return {
        "task": result.get("task_name"),
        "trial": result.get("trial_name"),
        "agent": agent,
        "agent_version": (result.get("agent_info") or {}).get("version"),
        "model": config.get("model_name"),
        "effort": (config.get("kwargs") or {}).get("reasoning_effort"),
        "reward": rewards.get("reward", json.dumps(rewards) if rewards else None),
        **extras(trial),
        "wall_s": seconds(result.get("started_at"), result.get("finished_at")),
        "agent_s": load(trial / "source.json").get("agent_s") or working_time(trial, execution),
        "input_tokens": tokens[0],
        "cached_tokens": tokens[1],
        "output_tokens": tokens[2],
        "cost_usd": None if cost is None else round(cost, 6),
        "tool_calls": tool_calls(trial),
        "error": "; ".join(e["exception_type"] for e in errors if e),
        "collection": collection_problems(trial),
        "trajectory": relative(transcript) if transcript else None,
        "artifacts": ";".join(relative(p) for p in created),
        "working_files": ";".join(relative(p) for p in scratch),
    }


def write_csv(path: Path, columns: list[str], rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=columns, extrasaction="ignore")  # rows always have the board columns
        writer.writeheader()
        writer.writerows(rows)


def stage_names(value: str | None) -> dict[str, str] | None:
    """{name: what it covers} from a JSON file or a comma-separated list."""
    if not value:
        return None
    if value.endswith(".json"):
        return {name.lower(): text for name, text in json.loads(Path(value).read_text(encoding="utf-8")).items()}
    return {name.strip().lower(): "" for name in value.split(",") if name.strip()}


def stage_breakdown(job: Path, rows: list[dict], args: argparse.Namespace) -> list[dict]:
    """Stage rows from each trial's saved stages.json, creating them first if asked."""
    known: dict[str, list[str]] = {}  # stage names per task, so agents can be compared
    fixed = stage_names(args.stage_names)
    stage_rows, spent = [], 0.0
    for r in rows:
        trial = job / r["trial"]
        saved = load(trial / "stages.json")
        names = known.setdefault(r["task"], [])
        if args.stages and (args.redo or not saved):
            try:
                saved = stages.analyse(trial, args.stage_model, names, r["cost_usd"], fixed) or {}
                spent += saved.get("analysis_cost_usd") or 0.0
            except Exception as exc:  # one bad reply shouldn't lose the rest
                print(f"stage analysis failed for {r['trial']}: {exc}", file=sys.stderr)
        for stage in saved.get("stages") or []:
            if stage["stage"] not in names:
                names.append(stage["stage"])
            stage_rows.append({**{c: r.get(c) for c in ("task", "trial", "agent", "model")}, **stage})
    if args.stages:
        print(f"Stage analysis: ${spent:.4f} at API prices")
    return stage_rows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("job", nargs="?", type=Path, help="job folder (default: newest in jobs/)")
    parser.add_argument("--max-lines", type=int, default=MAX_LINES, help="lines kept per tool output")
    parser.add_argument("--stages", action="store_true", help="analyse stages with a model")
    parser.add_argument("--stage-model", default=stages.DEFAULT_MODEL, help="model for --stages: claude-code/<model> (subscription) or an OpenRouter model")
    parser.add_argument("--stage-names", help="the only stages to use: a comma-separated list, or a .json file of {name: what it covers}")
    parser.add_argument("--redo", action="store_true", help="redo stages already analysed")
    args = parser.parse_args()
    if args.max_lines < 2:
        parser.error("--max-lines must be at least 2")

    job = (args.job or newest_job(ROOT / "jobs")).resolve()
    rows = []
    for path in sorted(job.glob("*/result.json")):
        if result := load(path):
            rows.append(row(path.parent, result, args.max_lines))
    if not rows:
        sys.exit(f"no finished trials in {job}")
    rows.sort(key=lambda r: (r["task"] or "", r["agent"] or "", r["model"] or "", r["trial"] or ""))

    columns = add_extras(rows)
    stage_rows = stage_breakdown(job, rows, args)
    write_csv(ROOT / "summary.csv", columns, rows)
    write_csv(ROOT / "stages.csv", STAGE_COLUMNS, stage_rows)
    report.write(ROOT, job, rows, stage_rows)

    shown = columns[: columns.index("trajectory")]
    table = [shown] + [["-" if r[c] in (None, "") else str(r[c]) for c in shown] for r in rows]
    widths = [max(len(line[i]) for line in table) for i in range(len(shown))]
    print(f"Job: {job}")
    for line in table:
        print("  ".join(value.ljust(width) for value, width in zip(line, widths)).rstrip())
    for r in rows:
        if r["collection"]:
            print(f"\nWARNING: artifacts not saved for {r['trial']} ({r['collection']})", file=sys.stderr)
    print(f"\nWrote summary.md, its charts, summary.csv and stages.csv in {ROOT}")


if __name__ == "__main__":
    main()
