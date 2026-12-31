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

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import check_driver  # noqa: E402  (puts pcb_checks on the path)
import review_driver  # noqa: E402
import total_driver  # noqa: E402
from pcb_checks import job  # noqa: E402

NEEDED = ("bom.csv", "netlist.csv", "design.json", "gerbers.zip", "schematic.pdf")


def score_trial(trial: Path, prices: dict) -> job.Scored:
    return job.score_design(trial, NEEDED, check_driver.read, total_driver.failed, review_driver.review, check_driver.lists(), total_driver.look_up,
                            lambda output: total_driver.total(output, trial, prices))


def row(_, result: dict) -> tuple[list[str], list[str]]:
    function, notes = result["function"], []
    if function["failed"]:
        notes.append(f"{total_driver.FAILS}: {', '.join(f.split(':')[0] for f in function['failed'])}")
    elif function["passes"] is None:
        notes.append("function not settled")
    if function.get("partial"):
        notes.append(f"partial: {', '.join(function['partial'])}")
    return [job.show(result["score"]), *(job.show(result[k]["mark"]) for k in total_driver.NAMES)], notes


def main() -> None:
    parser = job.parser(__doc__)
    args = parser.parse_args()
    prices = json.loads(total_driver.PRICES.read_text(encoding="utf-8"))
    job.run(parser, args, check_driver.KINDS, lambda trial: score_trial(trial, prices), ("score", *total_driver.NAMES), row,
            "Marks are from 0 to 1. A driver that doesn't meet the brief ranks below every one that does, whatever its score.",
            f"benchmarks/led_driver/scoring/score_job.py {args.job}", "meets the brief", total_driver.rank)


if __name__ == "__main__":
    main()
