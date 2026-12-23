# /// script
# requires-python = ">=3.11"
# ///
"""Summarise a job: a table, summary.csv, summary.md and a trajectory.md per trial.

    uv run summarise.py              # newest job
    uv run summarise.py jobs/<name>  # a particular job
    uv run summarise.py --stages     # also break each trial into stages (paid OpenRouter calls)
"""

import argparse
import csv
import hashlib
import json
import os
import sys
from datetime import datetime
from pathlib import Path
from urllib.parse import quote

import stages
from transcripts import MAX_LINES, chain, export_markdown, load, trajectory_paths

ROOT = Path(__file__).resolve().parent
MAX_LINKS = 10
COLUMNS = [
    "task", "trial", "agent", "model", "reward", "wall_s", "agent_s",
    "input_tokens", "cached_tokens", "output_tokens", "cost_usd", "tool_calls", "error", "collection",
    "trajectory", "artifacts", "working_files",
]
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


def created_files(trial: Path, result: dict) -> tuple[list[Path], list[Path]]:
    """(files the agent added or changed, scratch files from /tmp)."""
    task = (result.get("config", {}).get("task") or {}).get("path")
    environment = ROOT / task / "environment" if task else None
    inputs = {digest(p) for p in files_under(environment)} if environment and environment.is_dir() else set()
    created, scratch = [], []
    for base in [trial / "artifacts", *sorted(trial.glob("steps/*/artifacts"))]:
        if not base.is_dir():
            continue
        for path in files_under(base):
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
    cost = total(contexts, "cost_usd")
    created, scratch = created_files(trial, result)
    agent = config.get("name") or config.get("import_path")
    transcript = export_markdown(
        trial, f"{result.get('task_name')} - {agent} {config.get('model_name') or ''}", max_lines
    )
    return {
        "task": result.get("task_name"),
        "trial": result.get("trial_name"),
        "agent": agent,
        "model": config.get("model_name"),
        "reward": rewards.get("reward", json.dumps(rewards) if rewards else None),
        "wall_s": seconds(result.get("started_at"), result.get("finished_at")),
        "agent_s": seconds(execution.get("started_at"), execution.get("finished_at")),
        "input_tokens": total(contexts, "n_input_tokens"),
        "cached_tokens": total(contexts, "n_cache_tokens"),
        "output_tokens": total(contexts, "n_output_tokens"),
        "cost_usd": None if cost is None else round(cost, 6),
        "tool_calls": tool_calls(trial),
        "error": "; ".join(e["exception_type"] for e in errors if e),
        "collection": collection_problems(trial),
        "trajectory": relative(transcript) if transcript else None,
        "artifacts": ";".join(relative(p) for p in created),
        "working_files": ";".join(relative(p) for p in scratch),
    }


def cell(value) -> str:
    if value in (None, ""):
        return "-"
    return str(value).replace("|", "\\|").replace("<", "&lt;").replace("\n", " ")


def link(label: str, path: str) -> str:
    for char in "\\[]|":
        label = label.replace(char, "\\" + char)
    target = path if path.startswith("file:") else quote(path, safe="/")
    return f"[{label.replace('<', '&lt;')}]({target})"


def file_links(paths: str) -> str:
    items = paths.split(";") if paths else []
    links = [link(p.rsplit("/", 1)[-1], p) for p in items[:MAX_LINKS]]
    if len(items) > MAX_LINKS:
        links.append(link(f"+{len(items) - MAX_LINKS} more", os.path.commonpath(items).replace("\\", "/")))
    return "<br>".join(links) or "-"


def markdown_table(columns: list[str], lines: list[list[str]]) -> str:
    rows = [columns, ["---"] * len(columns), *lines]
    return "\n".join("| " + " | ".join(line) + " |" for line in rows)


def write_markdown(job: Path, rows: list[dict], stage_rows: list[dict]) -> None:
    def render(r: dict, column: str) -> str:
        if column == "trajectory":
            return link("view", r[column]) if r[column] else "-"
        if column in ("artifacts", "working_files"):
            return file_links(r[column])
        return cell(r[column])

    parts = [f"# Results: {job.name}", markdown_table(COLUMNS, [[render(r, c) for c in COLUMNS] for r in rows])]
    if stage_rows:
        columns = [c for c in STAGE_COLUMNS if c != "cost_estimated"]

        def stage_cell(r: dict, column: str) -> str:
            estimate = "~" if column == "cost_usd" and r["cost_estimated"] and r[column] is not None else ""
            return estimate + cell(r[column])

        parts += [
            "## Stages",
            markdown_table(columns, [[stage_cell(r, c) for c in columns] for r in stage_rows]),
            "Stage boundaries are chosen by a small model. Times are approximate. "
            "`~` marks a cost shared out by token count.",
        ]
    (ROOT / "summary.md").write_text("\n\n".join(parts) + "\n", encoding="utf-8")


def write_csv(path: Path, columns: list[str], rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def stage_breakdown(job: Path, rows: list[dict], args: argparse.Namespace) -> list[dict]:
    """Stage rows from each trial's saved stages.json, creating them first if asked."""
    known: dict[str, list[str]] = {}  # stage names per task, so agents can be compared
    for name in args.stage_names.split(",") if args.stage_names else []:
        for r in rows:
            known.setdefault(r["task"], []).append(name.strip())
    for names in known.values():
        names[:] = dict.fromkeys(names)

    stage_rows, spent = [], 0.0
    for r in rows:
        trial = job / r["trial"]
        saved = load(trial / "stages.json")
        names = known.setdefault(r["task"], [])
        if args.stages and (args.redo or not saved):
            try:
                saved = stages.analyse(trial, args.stage_model, names, r["cost_usd"]) or {}
                spent += saved.get("analysis_cost_usd") or 0.0
            except Exception as exc:  # one bad reply shouldn't lose the rest
                print(f"stage analysis failed for {r['trial']}: {exc}", file=sys.stderr)
        for stage in saved.get("stages") or []:
            if stage["stage"] not in names:
                names.append(stage["stage"])
            stage_rows.append({**{c: r.get(c) for c in ("task", "trial", "agent", "model")}, **stage})
    if args.stages:
        print(f"Stage analysis cost: ${spent:.4f}")
    return stage_rows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("job", nargs="?", type=Path, help="job folder (default: newest in jobs/)")
    parser.add_argument("--max-lines", type=int, default=MAX_LINES, help="lines kept per tool output")
    parser.add_argument("--stages", action="store_true", help="analyse stages with a model (costs money)")
    parser.add_argument("--stage-model", default=stages.DEFAULT_MODEL, help="OpenRouter model for --stages")
    parser.add_argument("--stage-names", help="comma-separated names to prefer, e.g. research,layout")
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

    stage_rows = stage_breakdown(job, rows, args)
    write_csv(ROOT / "summary.csv", COLUMNS, rows)
    write_csv(ROOT / "stages.csv", STAGE_COLUMNS, stage_rows)
    write_markdown(job, rows, stage_rows)

    shown = COLUMNS[: COLUMNS.index("trajectory")]
    table = [shown] + [["-" if r[c] in (None, "") else str(r[c]) for c in shown] for r in rows]
    widths = [max(len(line[i]) for line in table) for i in range(len(shown))]
    print(f"Job: {job}")
    for line in table:
        print("  ".join(value.ljust(width) for value, width in zip(line, widths)).rstrip())
    for r in rows:
        if r["collection"]:
            print(f"\nWARNING: artifacts not saved for {r['trial']} ({r['collection']})", file=sys.stderr)
    print(f"\nWrote summary.md, summary.csv and stages.csv in {ROOT}")


if __name__ == "__main__":
    main()
