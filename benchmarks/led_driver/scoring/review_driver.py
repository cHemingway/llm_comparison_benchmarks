# /// script
# requires-python = ">=3.11,<3.15"
# dependencies = ["gerbonara==1.6.3", "shapely==2.1.2", "cadquery-ocp-novtk==8.0.1.2.0", "matplotlib", "pymupdf"]
# ///
"""Have reviewers from two vendors answer the function and design items that check_driver.py leaves.

    uv run benchmarks/led_driver/scoring/review_driver.py <output folder> --results <folder>
    uv run benchmarks/led_driver/scoring/review_driver.py <output folder> --results <folder> --prepare

--prepare makes the reviewers' files in review-files/ and stops, so it asks nobody and costs nothing. Without it, each reviewer answers separately
through its own command line tool and login, which counts towards those subscriptions' limits: four reviews for a driver. Neither sees the other's
answers or which model made the design.

The files it writes, and how a person settles an item, are as in benchmarks/mains_psu/scoring/review_supply.py. --redo starts again.
--only led_current asks about that item again, such as after its rule changed, and keeps every other answer.
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import check_driver  # noqa: E402  (puts pcb_checks on the path)
from pcb_checks import checklist  # noqa: E402
from pcb_checks import review as reviewing  # noqa: E402

REVIEWERS = reviewing.REVIEWERS | {"codex": "gpt-6.2-sol"}  # as for the multimeter and direction finder: it costs less than gpt-6.3-astra
SYSTEM = reviewing.SYSTEM.format(
    intro="""You are an experienced power electronics engineer checking a finished design before it is ordered: an LED driver that makes a constant
4.8 A at about 6 V from 10 to 14 V DC, dimmed by a PWM signal from full to completely off. It replaces an existing board, so it must fit the same
holes and connectors. Work out voltages, currents, tolerances and temperatures yourself.""",
    near="each chip, transistor, inductor, sense resistor and connector")


def review(output: Path, results: Path, reviewers: dict[str, str] = REVIEWERS, redo: bool = False, only_prepare: bool = False,
           only: set[str] = frozenset()) -> tuple[dict, list[str]]:
    checklists = check_driver.lists()
    return reviewing.review(output, results, checklists, SYSTEM, check_driver.read,
                            lambda driver: checklist.answer(driver, checklists, check_driver.CHECKS), reviewers, redo, only_prepare, only)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("output", type=Path)
    parser.add_argument("--results", type=Path, required=True, help="where to write")
    parser.add_argument("--prepare", action="store_true", help="make the reviewers' files and stop, without asking anyone")
    parser.add_argument("--redo", action="store_true")
    parser.add_argument("--only", action="append", default=[], metavar="ITEM", help="ask about this item again, and keep the other answers")
    args = parser.parse_args()
    print("\n".join(review(args.output, args.results, redo=args.redo, only_prepare=args.prepare, only=set(args.only))[1]))


if __name__ == "__main__":
    main()
