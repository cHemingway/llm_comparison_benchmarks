# /// script
# requires-python = ">=3.11,<3.15"
# dependencies = ["gerbonara==1.6.3", "shapely==2.1.2", "cadquery-ocp-novtk==8.0.1.2.0", "matplotlib", "pymupdf"]
# ///
"""Check, price, review and total every supply in a job, and list what a person has to settle.

    uv run benchmarks/mains_psu/scoring/score_job.py jobs/<name>
    uv run benchmarks/mains_psu/scoring/score_job.py jobs/<name> --settle <trial>/single_faults=yes

A single trial's folder works too. Claude and Codex answer the safety and function items that the script leaves, then look up the datasheet
values for the efficiency. That is six questions for each supply, through their logins, and counts towards those subscriptions' limits.
Finished answers are kept: run it again to carry on after a failure, or after settling an item. --settle saves the answer in the trial's
settled.json.

If the two reviewers' efficiencies are too far apart, write a losses.json in the trial's folder, as losses.py describes. New prices are added
to prices.json: commit it with the results.
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import check_supply  # noqa: E402  (puts pcb_checks on the path)
import read_losses  # noqa: E402
import review_supply  # noqa: E402
import total_supply  # noqa: E402
from pcb_checks.review import model, settle, to_settle  # noqa: E402

NEEDED = ("bom.csv", "netlist.csv", "voltages.csv", "bodies.csv", "design.json", "gerbers.zip", "schematic.pdf")


def failed(why: str) -> dict:
    """The result of a supply that can't be scored at all."""
    return {"labels": [total_supply.FAILS["function"]], "score": 0.0, "needs": [], **{k: {"passes": False, "failed": [why]} for k in total_supply.FAILS},
            "size": {"mark": 0.0}, "cost": {"mark": 0.0}, "efficiency": {"mark": 0.0}}


def score_trial(trial: Path, prices: dict) -> tuple[dict, list[str]]:
    """One supply's total.json, and what is still needed before it is final."""
    output, needs = trial / "artifacts" / "app" / "output", []
    absent = [f for f in NEEDED if not (output / f).is_file()]
    try:
        if not absent:
            check_supply.read(output)
        unreadable = ""
    except Exception as exc:
        unreadable = f"{type(exc).__name__}: {exc}"
    if absent or unreadable:
        result = failed(f"no complete design: {'missing ' + ', '.join(absent) if absent else unreadable}")
    else:
        scores, lines = review_supply.review(output, trial)
        needs = [line for line in lines if "NOT REVIEWED" in line]
        answered = {k: v for k, v in scores.items() if v}
        needs += to_settle(trial, answered, check_supply.lists())
        if not (trial / "losses.json").is_file():
            needs += read_losses.look_up(trial)
        result = total_supply.total(output, read_losses.efficiency(trial), trial, prices)
        result["settled"] = {k: v for s in answered.values() for k, v in s["settled"].items()}
        needs += [n for n in result["needs"] if not n.startswith(tuple(total_supply.FAILS))]
    (trial / "total.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result, needs


def status(result: dict) -> str:
    notes = list(result["labels"])
    waiting = [k for k in total_supply.FAILS if result[k]["passes"] is None]
    notes += [f"{' and '.join(waiting)} not settled"] if waiting else []
    notes += [f"{k}: {', '.join(f.split(':')[0] for f in result[k]['failed'])}" for k in total_supply.FAILS if result[k]["failed"]]
    notes += [f"{k} partial: {', '.join(result[k]['partial'])}" for k in total_supply.FAILS if result[k].get("partial")]
    if result.get("settled"):
        notes.append("settled by hand: " + ", ".join(f"{k}={v}" for k, v in result["settled"].items()))
    return "; ".join(notes) or "passes both checks"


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
        settle(trials, args.settle, check_supply.KINDS)
    except ValueError as exc:
        parser.error(str(exc))

    prices = json.loads(total_supply.PRICES.read_text(encoding="utf-8")) if total_supply.PRICES.is_file() else {}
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

    table = [("trial", "model", "score", "size", "cost", "efficiency", "")]
    for r in total_supply.rank(results):
        table.append((r["trial"].name, model(r["trial"]), show(r["score"]), *(show(r[k]["mark"]) for k in ("size", "cost", "efficiency")), status(r)))
    widths = [max(map(len, column)) for column in zip(*table)]
    print()
    for line in table:
        print("  ".join(f"{text:{width}}" for text, width in zip(line, widths)).rstrip())
    print("\nMarks are from 0 to 1. A supply that fails safety or function ranks below every one that passes, whatever its score.")
    if needs:
        print("\nNot final yet:\n" + "\n".join(needs))
        if any(line.startswith("settle ") for line in needs):
            print(f"\nTo settle an item, run this again with your answer: yes, partial, no or n/a\n"
                  f"    uv run benchmarks/mains_psu/scoring/score_job.py {args.job} --settle <trial>/<item>=<answer>")
        sys.exit(1)


if __name__ == "__main__":
    main()
