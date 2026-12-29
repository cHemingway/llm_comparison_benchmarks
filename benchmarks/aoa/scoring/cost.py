# /// script
# requires-python = ">=3.11"
# dependencies = ["gerbonara==1.6.3", "shapely==2.1.2"]
# ///
"""Price each finished board as JLCPCB would for 5: the bare board, assembly and parts.

    uv run benchmarks/aoa/scoring/cost.py jobs/<name>
    uv run benchmarks/aoa/scoring/cost.py --board <output folder>

Fees come from pcb_checks/fabrication.json and parts from prices.json, so every board pays the same for the same thing. A part
that isn't in prices.json yet is looked up once at LCSC, and in JLCPCB's stock list for whether it is a basic part,
then kept there. Commit prices.json with the results, so that the scores can be worked out again.

Writes cost.json next to each trial's result: full marks at $25 or less a board, none at $40 or more. A part with no
price is listed under "missing", and one that isn't known to be basic or extended under "library_unknown". Run it again
or add them to prices.json by hand: until then there are no marks.
"""

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from pcb_checks import cost  # noqa: E402
from pcb_checks.cost import describe  # noqa: E402

PRICES = HERE / "prices.json"
BOARDS = 5  # made at once, as the brief says
FULL, NONE = 25.0, 40.0  # dollars a board


def price_trial(trial: Path, output: Path, prices: dict) -> dict:
    return cost.price_trial(trial, output, prices, PRICES, BOARDS, (FULL, NONE))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("job", type=Path, help="job folder, or one board's output folder with --board")
    parser.add_argument("--board", action="store_true")
    args = parser.parse_args()
    trials = [(args.job, args.job)] if args.board else [
        (t.parent, t.parent / "artifacts" / "app" / "output") for t in sorted(args.job.glob("*/result.json"))]
    prices = json.loads(PRICES.read_text(encoding="utf-8"))
    for trial, output in trials:
        print(f"{trial.name}: {describe(price_trial(trial, output, prices))}")


if __name__ == "__main__":
    main()
