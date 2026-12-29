# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml"]
# ///
"""Build a standalone folder for one benchmark, to share as a snapshot of exactly what was run.

    uv run export_benchmark.py --config benchmarks/circuitgen/bench.yaml --out ../my-benchmark
    uv run export_benchmark.py --config benchmarks/circuitgen/bench.yaml --job jobs/<name> --out ../my-benchmark
    uv run export_benchmark.py --results-only --job jobs/<name> --out benchmarks/<benchmark>/results

The folder has the config, tasks, Dockerfiles, summary scripts and README, so nothing else from this
repo is needed. With --job it also has that job's files and its summary, except the agents' raw session
folders, which hold account details, and what they left in /tmp. The export stops if anything
looks like a credential or an email address. Read the output before publishing it.

--results-only is small enough to commit. It takes the report from the last summarise.py run, as README.md so that
GitHub shows it, and what the report links to: designs, reviews, checks and readable transcripts. Raw agent logs,
build history and copies of the task's inputs are left out, so summarise.py can't be run on it.
"""

import argparse
import json
import re
import shutil
import subprocess
import sys
from functools import partial
from pathlib import Path
from urllib.parse import unquote

import yaml

from report import VIEWER as VIEWER_HERE
from transcripts import SECRET_PATTERNS, redact

ROOT = Path(__file__).resolve().parent
SKIP = shutil.ignore_patterns("__pycache__", "codex-secrets", ".hb-transfer-*", "*.tar.gz", "auth.json", ".env")
VIEWER = "https://chemingway.github.io/llm_comparison_benchmarks/viewer/"  # GitHub Pages of this repository
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@(?:gmail|googlemail|outlook|hotmail|yahoo|icloud|proton|protonmail)\.[a-z.]{2,}")
MODELS = {".step", ".stp", ".stl", ".3mf", ".glb", ".wrl"}
FROM = re.compile(r"^FROM\s+(\S+)", re.MULTILINE)
SCRIPTS = ["summarise.py", "report.py", "stages.py", "transcripts.py", "set-bench-credentials.ps1", ".gitattributes"]
BUILD = re.compile(r"docker build -t (\S+) (\S+)")


def skip_in_job(folder: str, names: list[str]) -> set[str]:
    """Also leaves out raw sessions (account details) and /tmp (mostly downloaded software and datasheets)."""
    private = {("agent", "sessions"), ("artifacts", "tmp")}
    return SKIP(folder, names) | {n for n in names if (Path(folder).name, n) in private}


def skip_in_results(folder: str, names: list[str], models: bool = False) -> set[str]:
    """Also leaves out raw logs, the inputs every trial was given, the agent's working files and, unless asked for, 3D models."""
    bulk = {"agent", "inputs", "logs", "trial.log", "manifest.json", "review-raw"}
    return skip_in_job(folder, names) | {n for n in names if n in bulk or not models and Path(n).suffix.lower() in MODELS or (Path(folder).name, n) == ("app", "design")}


def export_results(job: Path, out: Path, repo: str | None, models: bool = False) -> None:
    report = ROOT / "summary.md"
    text = report.read_text(encoding="utf-8") if report.is_file() else ""
    if not text.startswith(f"# Results: {job.name}\n"):
        sys.exit(f"summary.md is not about this job: run summarise.py jobs/{job.name} first")
    shutil.copytree(job, out / "jobs" / job.name, ignore=partial(skip_in_results, models=models))
    for path in (out / "jobs").rglob("*"):  # programs an agent compiled; their source stays
        if path.is_file():
            with path.open("rb") as file:
                compiled = file.read(4) == b"\x7fELF"
            if compiled:
                path.unlink()
    for path in [ROOT / "summary.csv", ROOT / "stages.csv", *ROOT.glob("summary-*.png")]:
        shutil.copy2(path, out)

    where = f"{repo or 'cHemingway/circuitgen_benchmarks'}&job={out.name}"
    if out.is_relative_to(ROOT):  # results kept in this repository, whose viewer is the one of the dev branch
        where = f"{repo or 'cHemingway/llm_comparison_benchmarks'}&ref=dev&job={out.relative_to(ROOT).as_posix()}"
    text = text.replace(f"]({VIEWER_HERE}", f"]({VIEWER}?repo={where}/jobs/")

    def keep(match: re.Match) -> str:  # links to files that were left out become plain text
        label, target = match.groups()
        return match[0] if "://" in target or (out / unquote(target)).exists() else label

    def listed(line: str) -> str:  # a list of a trial's files names only those that are here
        head, bold, links = line.partition(":** ")
        if not (bold and line.startswith("- **") and "/artifacts/" in links):
            return line
        here = [x for x in links.split(", ") if not (m := re.search(r"\]\(([^)]+)\)$", x)) or (out / unquote(m[1])).exists()]
        return head + bold + re.sub(r"\[\+\d+ more\]", "[all files]", ", ".join(here))

    lines = [listed(line) for line in text.splitlines() if ", scratch files:**" not in line]
    (out / "README.md").write_text(re.sub(r"(?<!!)\[([^\]]*)\]\(([^)]+)\)", keep, "\n".join(lines)) + "\n", encoding="utf-8", newline="\n")
    index = out / "jobs" / job.name / "viewer.json"
    if index.is_file():
        shown = json.loads(index.read_text(encoding="utf-8"))
        for trial in shown["trials"]:
            trial["outputs"] = [p for p in trial["outputs"] if (index.parent / trial["trial"] / p).is_file()]
        index.write_text(json.dumps(shown, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    if problems := scrub(out):
        sys.exit("do not publish these results:\n  " + "\n  ".join(problems))
    print(f"Results in {out}. Read them before publishing.")


def local_images() -> dict[str, str]:
    """Image tag -> folder, from the "docker build -t TAG FOLDER" comment in each images/*/Dockerfile and benchmarks/*/*image/Dockerfile."""
    found = {}
    for dockerfile in [*ROOT.glob("images/*/Dockerfile"), *ROOT.glob("benchmarks/*/*image/Dockerfile")]:
        for tag, folder in BUILD.findall(dockerfile.read_text(encoding="utf-8")):
            if folder == dockerfile.parent.relative_to(ROOT).as_posix():
                found[tag] = folder
    return found


def images_needed(datasets: list[Path]) -> list[tuple[str, str]]:
    """(tag, folder) of every local image the tasks build on, base images first."""
    images, ordered = local_images(), []

    def add(dockerfile: Path) -> None:
        for tag in FROM.findall(dockerfile.read_text(encoding="utf-8")):
            if tag in images:
                add(ROOT / images[tag] / "Dockerfile")
                if (tag, images[tag]) not in ordered:
                    ordered.append((tag, images[tag]))

    for dataset in datasets:
        for dockerfile in sorted(dataset.rglob("Dockerfile")):
            add(dockerfile)
    return ordered


def make_tasks(folder: Path) -> None:
    """Refresh the tasks made from the template and CSV beside the config, if there are any."""
    templates = [p.parent for p in folder.glob("*/instruction.md")]
    tables = list(folder.glob("*.csv"))
    if len(templates) == 1 and len(tables) == 1:
        command = [sys.executable, str(ROOT / "make_variants.py"), str(templates[0]), str(tables[0]), "--force"]
        subprocess.run(command, cwd=ROOT, check=True)


def scrub(out: Path) -> list[str]:
    """Replace this user's home folder with ~ and report anything that must not be published."""
    home = Path.home()
    # As written by Windows, with forward slashes, and escaped once or twice inside JSON.
    spellings = [str(home).replace("\\", "\\" * n) for n in (4, 2, 1)] + [home.as_posix()]
    problems = []
    for path in out.rglob("*"):
        if not path.is_file():
            continue
        data = path.read_bytes()
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            text = data.decode("latin-1")
            if SECRET_PATTERNS.search(text) or str(home) in text:
                problems.append(f"binary file with a credential or home path: {path.relative_to(out)}")
            continue
        clean = text
        for spelling in spellings:
            clean = clean.replace(spelling, "~")
        # transcripts.py holds the search patterns, which match themselves.
        if redact(clean) != clean and path != out / "transcripts.py":
            problems.append(f"possible credential: {path.relative_to(out)}")
        if EMAIL.search(clean):
            problems.append(f"email address: {path.relative_to(out)}")
        if clean != text:
            path.write_bytes(clean.encode("utf-8"))
    return problems


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--config", type=Path, help="Harbor job config, such as bench.yaml")
    parser.add_argument("--job", type=Path, help="job folder in jobs/ (default: export without results)")
    parser.add_argument("--report", type=Path, help="becomes README.md (default: the README beside the config)")
    parser.add_argument("--out", type=Path, required=True, help="new or empty folder")
    parser.add_argument("--results-only", action="store_true", help="just the report of --job and what it links to")
    parser.add_argument("--models", action="store_true", help="with --results-only, keep STEP, STL and other 3D models that the brief asked for")
    parser.add_argument("--repo", help="GitHub repository that --out is the results folder of, for links to the viewer (default: this one if --out is in it, otherwise circuitgen_benchmarks)")
    args = parser.parse_args()

    out = args.out.resolve()
    if out.exists() and any(out.iterdir()):
        sys.exit(f"{out} is not empty")
    if args.results_only:
        if not args.job or not (args.job / "config.json").is_file():
            parser.error("--results-only needs --job")
        out.mkdir(parents=True, exist_ok=True)
        return export_results(args.job.resolve(), out, args.repo, args.models)
    if not args.config:
        parser.error("--config is needed")
    if out.is_relative_to(ROOT):
        sys.exit("--out must be outside this folder")

    support = args.config.resolve().parent
    if support == ROOT:
        support = None
    report = args.report or (support and support / "README.md")
    if not report or not report.is_file():
        sys.exit("no README beside the config, so --report is needed")
    if support and not args.job:  # with a job, export the tasks as they were when it ran
        make_tasks(support)

    config = yaml.safe_load(args.config.read_text(encoding="utf-8"))
    datasets = [(ROOT / d["path"]).resolve() for d in config.get("datasets", [])]
    if not datasets or not all(d.is_relative_to(ROOT) and d.is_dir() for d in datasets):
        sys.exit("the config needs datasets that are folders inside this one")
    job = args.job and args.job.resolve()
    if job and not (job / "config.json").is_file():
        sys.exit(f"{job} is not a job folder")
    images = images_needed(datasets)

    out.mkdir(parents=True, exist_ok=True)
    shutil.copy2(args.config, out / args.config.name)
    for folder in [*datasets, *(ROOT / name for _, name in images)]:
        shutil.copytree(folder, out / folder.relative_to(ROOT), ignore=SKIP, dirs_exist_ok=True)
    shutil.copytree(ROOT / "viewer", out / "viewer", ignore=SKIP)
    for name in SCRIPTS:
        shutil.copy2(ROOT / name, out)
    if support:
        shutil.copytree(ROOT / "pcb_checks", out / "pcb_checks", ignore=SKIP)  # the scripts below import it
        shutil.copytree(ROOT / "tests" / "boards", out / "tests" / "boards", ignore=SKIP)  # and this, to test the checks
        # Everything beside the config except the config, the template and its CSV.
        for path in support.iterdir():
            target = out / path.relative_to(ROOT)
            if path.is_dir() and not (path / "instruction.md").is_file():
                shutil.copytree(path, target, ignore=SKIP, dirs_exist_ok=True)
            elif path.is_file() and path.suffix not in (".csv", ".yaml", ".md"):
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(path, target)
    if job:
        shutil.copytree(job, out / "jobs" / job.name, ignore=skip_in_job)
        # Made there, so its links point inside the exported folder.
        subprocess.run(["uv", "run", "summarise.py", f"jobs/{job.name}"], cwd=out, check=True)

    commands = [f"docker build -t {tag} {folder}" for tag, folder in images]
    commands.append(f"harbor run -c {args.config.name}")
    # The benchmark's own scripts that work on a finished job.
    steps = [("scoring/review_design.py", " --runs 3"), ("scoring/electrical_checks.py", ""), ("scoring/board_facts.py", "")]
    if support and (support / "scoring/score_job.py").is_file():  # it runs the others
        steps = [("scoring/score_job.py", "")]
    for name, options in steps:
        if support and (support / name).is_file():
            commands.append(f"uv run {(support / name).relative_to(ROOT).as_posix()} jobs/<name>{options}")
    names = f" --stage-names {(support / 'scoring/stages.json').relative_to(ROOT).as_posix()}" if support and (support / "scoring/stages.json").is_file() else ""
    commands.append(f"uv run summarise.py --stages{names}")
    rerun = "\n\n".join(f"```powershell\n{c}\n```" for c in commands)
    readme = report.read_text(encoding="utf-8").rstrip()
    if job:
        readme += "\n\n## Results\n\nSee [summary.md](summary.md). The agents' raw session folders and `/tmp` files are left out.\n"
    readme += "\n\n## Run it again\n\nNeeds Docker, uv, Harbor (`uv tool install harbor==0.31.0`) and the logins named in the config, which\n"
    readme += "`set-bench-credentials.ps1` sets up. From this folder, in PowerShell:\n\n" + rerun + "\n"
    (out / "README.md").write_text(readme, encoding="utf-8", newline="\n")

    if problems := scrub(out):
        sys.exit("do not publish this export:\n  " + "\n  ".join(problems))
    print(f"Exported to {out}. Read it before publishing.")


if __name__ == "__main__":
    main()
