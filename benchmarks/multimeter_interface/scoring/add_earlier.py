# /// script
# requires-python = ">=3.11"
# dependencies = ["gerbonara==1.6.3", "shapely==2.1.2", "numpy"]
# ///
"""Add boards from an earlier benchmark to a finished job, so they are scored and reported beside its own.

    uv run benchmarks/multimeter_interface/scoring/add_earlier.py jobs/<name>

earlier/boards.json says which boards, which commit each comes from, and their time and cost. The schematic,
prints and Gerbers are downloaded from that commit. The netlist, BOM and design.json, which the earlier
benchmark didn't ask for, are in earlier/<board>/. Each board becomes a trial folder with the same layout as
Harbor's and goes through the same automatic checks, so review_design.py, board_facts.py and summarise.py
then treat it like any other. A source.json marks it as imported. Nothing else in the job changes: delete
the earlier-* folders to take them out again.
"""

import argparse
import json
import shutil
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
TESTS = next(HERE.parent.glob("solartron/tests"), None) or next(HERE.parents[2].glob("variants/solartron/*/tests"))


def save(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def add(job: Path, name: str, board: dict, about: dict) -> str:
    trial = job / f"earlier-{name}"
    output, verifier = trial / "artifacts" / "app" / "output", trial / "verifier"
    output.mkdir(parents=True, exist_ok=True)
    verifier.mkdir(exist_ok=True)
    project = about["repository"].removeprefix("https://github.com/")
    for target, path in board["files"].items():
        address = f"https://raw.githubusercontent.com/{project}/{board['commit']}/{board['folder']}/{path}"
        with urllib.request.urlopen(address, timeout=60) as reply:
            (output / target).write_bytes(reply.read())
    for path in (HERE / "earlier" / name).iterdir():
        shutil.copy2(path, output)

    checks = run(output)
    reward = round(sum(c["passed"] for c in checks.values()) / len(checks), 4)
    save(verifier / "checks.json", checks)
    save(trial / "stages.json", {"model": "copied from the earlier benchmark's README", "stages": board["stages"]})
    save(trial / "source.json", {
        "name": project.split("/")[-1], "project": about["figures"], "note": about["note"], "agent_s": board["agent_s"],
        "url": f"{about['repository']}/tree/{board['commit']}/{board['folder']}"})
    save(trial / "result.json", {
        "task_name": f"multimeter_interface/{board['task']}", "trial_name": trial.name,
        "config": {"agent": {"name": "claude-code", "model_name": board["model"], "kwargs": {"reasoning_effort": board["effort"]}}},
        "agent_result": {"n_input_tokens": board["input_tokens"], "n_cache_tokens": board["cached_tokens"],
                         "n_output_tokens": board["output_tokens"], "cost_usd": board["cost_usd"]},
        "verifier_result": {"rewards": {"reward": reward}}})
    failed = [f"{check}: {c['detail']}" for check, c in checks.items() if not c["passed"]]
    return f"{trial.name}: {len(checks) - len(failed)}/{len(checks)} checks" + "".join(f"\n  FAIL {f}" for f in failed)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("job", type=Path, help="job folder")
    args = parser.parse_args()
    if not (args.job / "config.json").is_file():
        sys.exit(f"{args.job} is not a job folder")
    about = json.loads((HERE / "earlier" / "boards.json").read_text(encoding="utf-8"))
    for name, board in about["boards"].items():
        print(add(args.job, name, board, about))


sys.path.insert(0, str(TESTS))
from score import run  # noqa: E402

if __name__ == "__main__":
    main()
