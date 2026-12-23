# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml"]
# ///
"""Build a standalone repo for one benchmark run: its report, results and what's needed to rerun it.

    uv run export_benchmark.py --config bench.yaml --job jobs/<name> --report summary.md --out ../my-benchmark

The report becomes README.md. The scripts in this folder are not copied. The export stops if
anything looks like a credential or an email address. Read the output before publishing it.
"""

import argparse
import re
import shutil
import sys
from pathlib import Path

import yaml

from transcripts import SECRET_PATTERNS, redact

ROOT = Path(__file__).resolve().parent
SKIP = shutil.ignore_patterns("__pycache__", "codex-secrets", ".hb-transfer-*", "*.tar.gz", "auth.json", ".env")
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@(?:gmail|googlemail|outlook|hotmail|yahoo|icloud|proton|protonmail)\.[a-z.]{2,}")
FROM = re.compile(r"^FROM\s+(\S+)", re.MULTILINE)
BUILD = re.compile(r"docker build -t (\S+) (\S+)")


def local_images() -> dict[str, str]:
    """Image tag -> folder, from the "docker build -t TAG FOLDER" comment in each */Dockerfile."""
    found = {}
    for dockerfile in ROOT.glob("*/Dockerfile"):
        for tag, folder in BUILD.findall(dockerfile.read_text(encoding="utf-8")):
            if folder == dockerfile.parent.name:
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
        if redact(clean) != clean:
            problems.append(f"possible credential: {path.relative_to(out)}")
        if EMAIL.search(clean):
            problems.append(f"email address: {path.relative_to(out)}")
        if clean != text:
            path.write_bytes(clean.encode("utf-8"))
    return problems


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--config", type=Path, required=True, help="Harbor job config, such as bench.yaml")
    parser.add_argument("--job", type=Path, required=True, help="job folder in jobs/")
    parser.add_argument("--report", type=Path, default=ROOT / "summary.md", help="becomes README.md")
    parser.add_argument("--out", type=Path, required=True, help="new or empty folder")
    args = parser.parse_args()

    out = args.out.resolve()
    if out.is_relative_to(ROOT):
        sys.exit("--out must be outside this folder")
    if out.exists() and any(out.iterdir()):
        sys.exit(f"{out} is not empty")

    config = yaml.safe_load(args.config.read_text(encoding="utf-8"))
    datasets = [(ROOT / d["path"]).resolve() for d in config.get("datasets", [])]
    if not datasets or not all(d.is_relative_to(ROOT) and d.is_dir() for d in datasets):
        sys.exit("the config needs datasets that are folders inside this one")
    job = args.job.resolve()
    if not (job / "config.json").is_file():
        sys.exit(f"{job} is not a job folder")
    images = images_needed(datasets)

    out.mkdir(parents=True, exist_ok=True)
    shutil.copy2(args.config, out / args.config.name)
    for folder in [*datasets, *(ROOT / name for _, name in images)]:
        shutil.copytree(folder, out / folder.relative_to(ROOT), ignore=SKIP, dirs_exist_ok=True)
    shutil.copytree(job, out / "jobs" / job.name, ignore=SKIP)
    if (ROOT / ".gitattributes").is_file():
        shutil.copy2(ROOT / ".gitattributes", out)

    commands = [f"docker build -t {tag} {folder}" for tag, folder in images]
    commands.append(f"harbor run -c {args.config.name}")
    rerun = "\n\n".join(f"```powershell\n{c}\n```" for c in commands)
    readme = args.report.read_text(encoding="utf-8").rstrip()
    readme += "\n\n## Run it again\n\nNeeds Docker, Harbor and the logins named in the config.\n\n" + rerun + "\n"
    (out / "README.md").write_text(readme, encoding="utf-8", newline="\n")

    if problems := scrub(out):
        sys.exit("do not publish this export:\n  " + "\n  ".join(problems))
    print(f"Exported to {out}. Read it before publishing.")


if __name__ == "__main__":
    main()
