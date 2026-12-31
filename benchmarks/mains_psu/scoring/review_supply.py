# /// script
# requires-python = ">=3.11,<3.15"
# dependencies = ["gerbonara==1.6.3", "shapely==2.1.2", "cadquery-ocp-novtk==8.0.1.2.0", "matplotlib", "pymupdf"]
# ///
"""Have reviewers from two vendors answer the safety and function items that check_supply.py leaves.

    uv run benchmarks/mains_psu/scoring/review_supply.py <output folder> --results <folder>
    uv run benchmarks/mains_psu/scoring/review_supply.py <output folder> --results <folder> --prepare

--prepare makes the reviewers' files in review-files/ and stops, so it asks nobody and costs nothing. Without it, Claude and Codex review
separately through their own command line tools and logins, which counts towards those subscriptions' limits: four reviews for a supply.

Neither reviewer sees the other's answers or which model made the design. They get the schematic, pictures of the copper and bodies, the
calculations and notes, and LCSC's datasheets for every part but resistors.

Writes script.json, review-<checklist>-<reviewer>.json with the evidence, and review-<checklist>.json, which total_supply.py reads. Where the
reviewers don't agree about a fatal item, a person settles it in settled.json there, such as {"single_faults": "yes"}. A finished review
is kept, so run it again to carry on after a failure. --redo starts again. --only single_faults asks both reviewers about that item again, such
as after its rule changed, and keeps every other answer.
"""

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import check_supply  # noqa: E402  (puts pcb_checks on the path)
from pcb_checks import checklist  # noqa: E402
from pcb_checks import review as reviewing  # noqa: E402
from pcb_checks.review import REVIEWERS  # noqa: E402

SYSTEM = reviewing.SYSTEM.format(
    intro="""You are an experienced power electronics and product safety engineer checking a finished design: a small supply without isolation
that makes +5 V at 50 mA from 230 V AC mains, with its 0 V on the mains neutral. The whole circuit is live, in a closed, clean and dry case.
It will be connected to the mains, so a fault that you miss could start a fire. Work out voltages, currents and temperatures yourself.""",
    near="each chip, diode and surge clamp, and the fuse")


def review(output: Path, results: Path, reviewers: dict[str, str] = REVIEWERS, redo: bool = False, only_prepare: bool = False,
           only: set[str] = frozenset()) -> tuple[dict, list[str]]:
    checklists = check_supply.lists()
    return reviewing.review(output, results, checklists, SYSTEM, check_supply.read,
                            lambda supply: checklist.answer(supply, checklists, check_supply.CHECKS), reviewers, redo, only_prepare, only)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("output", type=Path)
    parser.add_argument("--results", type=Path, required=True, help="where to write, and where total_supply.py should look")
    parser.add_argument("--prepare", action="store_true", help="make the reviewers' files and stop, without asking anyone")
    parser.add_argument("--redo", action="store_true")
    parser.add_argument("--only", action="append", default=[], metavar="ITEM", help="ask about this item again, and keep the other answers")
    args = parser.parse_args()
    print("\n".join(review(args.output, args.results, redo=args.redo, only_prepare=args.prepare, only=set(args.only))[1]))


if __name__ == "__main__":
    main()
