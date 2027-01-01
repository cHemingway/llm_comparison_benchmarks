# /// script
# requires-python = ">=3.11"
# dependencies = ["gerbonara==1.6.3", "shapely==2.1.2", "matplotlib", "pymupdf"]
# ///
"""Price, review and total every board in a job, and list what a person has to settle.

    uv run benchmarks/aoa/scoring/score_job.py jobs/<name>
    uv run benchmarks/aoa/scoring/score_job.py jobs/<name> --settle <trial>/switch_speed=yes

A single trial's folder works too. The reviews use the Claude and Codex logins, so they count towards those
subscriptions' limits. A finished review is kept: run it again to carry on after a failure, or after settling an item, and only
what is missing is asked for. --settle saves the answer in the trial's settled.json. It can be given more than once.

The angle score must be there already, as Harbor makes it. --angles names its folder, for trials that were scored again.
The marks of the hidden test, which isn't in this repository, must be in each trial's hidden.json. --no-hidden is for the
pilot runs, whose brief had no such test.
New prices are added to prices.json: commit it with the results.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import cost  # noqa: E402
import review_design  # noqa: E402  (puts pcb_checks on the path)
import total  # noqa: E402
from pcb_checks import checklist, job  # noqa: E402
from pcb_checks.review import to_settle  # noqa: E402

NEEDED = ("bom.csv", "netlist.csv", "design.json", "gerbers.zip", "schematic.pdf")  # for a review


def score_trial(trial: Path, angles: str, prices: dict, weights: dict = total.WEIGHTS) -> tuple[dict | None, list[str]]:
    """One board's total.json, and what is still needed before its total is final."""
    if not (trial / angles / "reward.txt").is_file():
        return None, [f"no angle score in {angles}/"]
    output, needs = trial / "artifacts" / "app" / "output", []
    priced = cost.price_trial(trial, output, prices)
    if priced["marks"] is None:
        needs.append(f"cost: {cost.describe(priced)}")
    if absent := [f for f in NEEDED if not (output / f).is_file()]:
        result = {"total": 0.0, "failed": [f"no complete board: missing {', '.join(absent)}"], "parts": {}, "angle_from": angles}
        (trial / "total.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
        return result, []
    if "hidden" in weights and not (trial / "hidden.json").is_file():
        needs.append("no hidden.json: run the hidden test, or add --no-hidden for a pilot run")
    scores, lines = review_design.review(output, trial)
    needs += [line for line in lines if "NOT REVIEWED" in line]
    if None in scores.values():
        return None, needs
    needs += to_settle(trial, scores, {k: checklist.load(review_design.HERE / f"checklist-{k}.json") for k in scores})
    settled = {k: v for score in scores.values() for k, v in score["settled"].items()}
    return total.total_trial(trial, angles, weights) | {"settled": settled}, needs


def main() -> None:
    parser = job.parser(__doc__)
    parser.add_argument("--angles", default="verifier")
    parser.add_argument("--no-hidden", action="store_true")
    args = parser.parse_args()
    weights = total.WITHOUT_HIDDEN if args.no_hidden else total.WEIGHTS
    prices = json.loads(cost.PRICES.read_text(encoding="utf-8"))

    def row(trial: Path, result: dict) -> tuple[list[str], list[str]]:
        notes = [f"FAILED: {'; '.join(result['failed'])}"] if result["failed"] else []
        notes += ["not final"] if result["total"] is None else []
        paid = json.loads((trial / "cost.json").read_text(encoding="utf-8")).get("unit_usd")
        marks = (job.show(result["parts"].get(k)) + (f" (${paid:.2f})" if paid and k == "cost" else "") for k in weights)
        return [job.show(result["total"]), *marks], notes

    shares = ", ".join(f"{k} {v:.0%}" for k, v in weights.items())
    job.run(parser, args, review_design.check_design.KINDS, lambda trial: score_trial(trial, args.angles, prices, weights), ("total", *weights), row,
            f"Marks are from 0 to 1. The total is {shares}. Angle marks are from {args.angles}/.",
            f"benchmarks/aoa/scoring/score_job.py {args.job} --angles {args.angles}{' --no-hidden' if args.no_hidden else ''}")


if __name__ == "__main__":
    main()
