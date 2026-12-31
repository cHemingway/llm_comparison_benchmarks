# /// script
# requires-python = ">=3.11,<3.15"
# dependencies = ["gerbonara==1.6.3", "shapely==2.1.2", "cadquery-ocp-novtk==8.0.1.2.0", "matplotlib", "pymupdf"]
# ///
"""Check, price, review and total every driver in a job, and list what a person has to settle.

    uv run benchmarks/led_driver/scoring/score_job.py jobs/<name>
    uv run benchmarks/led_driver/scoring/score_job.py jobs/<name> --settle <trial>/led_current=yes

A single trial's folder works too. Two reviewers answer the items that the script leaves, then look up the datasheet values for the efficiency.
That is six questions for each driver, through their logins, and counts towards those subscriptions' limits. Finished answers are kept: run it
again to carry on after a failure, or after settling an item. --settle saves the answer in the trial's settled.json.

If the two reviewers' efficiencies are too far apart, write a losses.json in the trial's folder, as buck_losses.py describes. New prices are added
to prices.json: commit it with the results.
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import check_driver  # noqa: E402  (puts pcb_checks on the path)
import review_driver  # noqa: E402
import total_driver  # noqa: E402
from pcb_checks.review import model, settle, to_settle  # noqa: E402

NEEDED = ("bom.csv", "netlist.csv", "design.json", "gerbers.zip", "schematic.pdf")


def score_trial(trial: Path, prices: dict) -> tuple[dict, list[str]]:
    """One driver's total.json, and what is still needed before it is final."""
    output, needs = trial / "artifacts" / "app" / "output", []
    why = f"missing {', '.join(absent)}" if (absent := [f for f in NEEDED if not (output / f).is_file()]) else ""
    if not why:
        try:
            check_driver.read(output)
        except Exception as exc:
            why = f"{type(exc).__name__}: {exc}"
    if why:
        result = total_driver.failed(f"no complete design: {why}")
    else:
        scores, lines = review_driver.review(output, trial)
        needs = [line for line in lines if "NOT REVIEWED" in line]
        answered = {k: v for k, v in scores.items() if v}
        needs += to_settle(trial, answered, check_driver.lists())
        if not (trial / "losses.json").is_file():
            needs += total_driver.look_up(trial)
        result = total_driver.total(output, trial, prices)
        result["settled"] = {k: v for s in answered.values() for k, v in s["settled"].items()}
        needs += [n for n in result["needs"] if not n.startswith(check_driver.KINDS)]
    (trial / "total.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result, needs


def status(result: dict) -> str:
    function, notes = result["function"], []
    if function["failed"]:
        notes.append(f"{total_driver.FAILS}: {', '.join(f.split(':')[0] for f in function['failed'])}")
    elif function["passes"] is None:
        notes.append("function not settled")
    if function.get("partial"):
        notes.append(f"partial: {', '.join(function['partial'])}")
    if result.get("settled"):
        notes.append("settled by hand: " + ", ".join(f"{k}={v}" for k, v in result["settled"].items()))
    return "; ".join(notes) or "meets the brief"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("job", type=Path, help="job folder, or one trial's folder")
    parser.add_argument("--settle", action="append", default=[], metavar="TRIAL/ITEM=ANSWER")
    args = parser.parse_args()
    for stream in (sys.stdout, sys.stderr):  # the evidence has ohm signs, which Windows can't write to a file or pipe
        stream.reconfigure(encoding="utf-8")
    # A job has a result.json of its own, so look for the trials first.
    trials = [p.parent for p in sorted(args.job.glob("*/result.json"))] or ([args.job] if (args.job / "result.json").is_file() else [])
    if not trials:
        parser.error(f"no trials in {args.job}")
    try:
        settle(trials, args.settle, check_driver.KINDS)
    except ValueError as exc:
        parser.error(str(exc))

    prices = json.loads(total_driver.PRICES.read_text(encoding="utf-8"))
    results, needs = [], []
    for trial in trials:
        print(f"{trial.name} ...", file=sys.stderr, flush=True)
        try:
            result, more = score_trial(trial, prices)
            results.append(result | {"trial": trial})
        except Exception as exc:  # one bad trial shouldn't stop the others
            more = [f"{type(exc).__name__}: {exc}"]
        needs += [line if line.startswith(("settle ", "    ")) else f"{trial.name}: {line}" for line in more]

    def show(value: float | None) -> str:
        return "-" if value is None else f"{value:.3f}"

    table = [("trial", "model", "score", *total_driver.NAMES, "")]
    for r in total_driver.rank(results):
        table.append((r["trial"].name, model(r["trial"]), show(r["score"]), *(show(r[k]["mark"]) for k in total_driver.NAMES), status(r)))
    widths = [max(map(len, column)) for column in zip(*table)]
    print()
    for line in table:
        print("  ".join(f"{text:{width}}" for text, width in zip(line, widths)).rstrip())
    print("\nMarks are from 0 to 1. A driver that doesn't meet the brief ranks below every one that does, whatever its score.")
    if needs:
        print("\nNot final yet:\n" + "\n".join(needs))
        if any(line.startswith("settle ") for line in needs):
            print(f"\nTo settle an item, run this again with your answer: yes, partial, no or n/a\n"
                  f"    uv run benchmarks/led_driver/scoring/score_job.py {args.job} --settle <trial>/<item>=<answer>")
        sys.exit(1)


if __name__ == "__main__":
    main()
