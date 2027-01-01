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

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import check_supply  # noqa: E402  (puts pcb_checks on the path)
import read_losses  # noqa: E402
import review_supply  # noqa: E402
import total_supply  # noqa: E402
from pcb_checks import job  # noqa: E402

NEEDED = ("bom.csv", "netlist.csv", "voltages.csv", "bodies.csv", "design.json", "gerbers.zip", "schematic.pdf")
PARTS = ("size", "cost", "efficiency")


def failed(why: str) -> dict:
    """The result of a supply that can't be scored at all."""
    return {"labels": [total_supply.FAILS["function"]], "score": 0.0, "needs": [], **{k: {"passes": False, "failed": [why]} for k in total_supply.FAILS},
            "size": {"mark": 0.0}, "cost": {"mark": 0.0}, "efficiency": {"mark": 0.0}}


def score_trial(trial: Path, prices: dict) -> job.Scored:
    return job.score_design(trial, NEEDED, check_supply.read, failed, review_supply.review, check_supply.lists(), read_losses.look_up,
                            lambda output: total_supply.total(output, read_losses.efficiency(trial), trial, prices))


def row(_, result: dict) -> tuple[list[str], list[str]]:
    notes = list(result["labels"])
    waiting = [k for k in total_supply.FAILS if result[k]["passes"] is None]
    notes += [f"{' and '.join(waiting)} not settled"] if waiting else []
    notes += [f"{k}: {', '.join(f.split(':')[0] for f in result[k]['failed'])}" for k in total_supply.FAILS if result[k]["failed"]]
    notes += [f"{k} partial: {', '.join(result[k]['partial'])}" for k in total_supply.FAILS if result[k].get("partial")]
    return [job.show(result["score"]), *(job.show(result[k]["mark"]) for k in PARTS)], notes


def main() -> None:
    parser = job.parser(__doc__)
    args = parser.parse_args()
    prices = json.loads(total_supply.PRICES.read_text(encoding="utf-8")) if total_supply.PRICES.is_file() else {}
    job.run(parser, args, check_supply.KINDS, lambda trial: score_trial(trial, prices), ("score", *PARTS), row,
            "Marks are from 0 to 1. A supply that fails safety or function ranks below every one that passes, whatever its score.",
            f"benchmarks/mains_psu/scoring/score_job.py {args.job}", "passes both checks", total_supply.rank)


if __name__ == "__main__":
    main()
