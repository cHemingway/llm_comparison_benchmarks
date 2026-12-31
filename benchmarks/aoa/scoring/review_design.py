# /// script
# requires-python = ">=3.11"
# dependencies = ["gerbonara==1.6.3", "shapely==2.1.2", "matplotlib", "pymupdf"]
# ///
"""Have reviewers from two vendors answer the checklist items that check_design.py leaves.

    uv run benchmarks/aoa/scoring/review_design.py jobs/<name>/<trial>
    uv run benchmarks/aoa/scoring/review_design.py <output folder> --results <folder> --skip two_supplies

Claude and Codex review separately, through their own command line tools and logins, so this uses subscriptions and no
API credit. Neither sees the other's answers, the model that made the board, its README or design.json. Both can look up
datasheets on the web. They get facts.md, the schematic, pictures of the copper and the datasheets that LCSC has, which are
kept in review-files/.

Writes to the trial's folder, or to --results:
- script.json: what check_design.py settled
- review-<checklist>-<reviewer>.json: one reviewer's answers, with evidence
- review-<checklist>.json: the finished review, in the same format as the multimeter interface benchmark's, with every answer. It adds
  "fatal", the faults that fail the board, "settle", the items that a person has to decide, and "final", if there are none
- rules-<checklist>.json: the checklist that it was scored on
It also reads settled.json there: a person's answers to items that the reviewers couldn't agree on, such as
{"switch_speed": "yes"}. An answer to any other item is ignored.
A finished review is kept, so run it again to carry on after a failure. --redo starts again.
"""

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2])]

import check_design  # noqa: E402
from pcb_checks import checklist  # noqa: E402
from pcb_checks import review as reviewing  # noqa: E402

REVIEWERS = reviewing.REVIEWERS | {"codex": "gpt-6.2-sol"}  # 36 of its 38 answers on three boards matched gpt-6.3-astra's, for less
SYSTEM = reviewing.SYSTEM.format(
    intro="""You are an experienced RF and electronics engineer checking a finished board: a Bluetooth angle-of-arrival
receiver with a Nordic radio chip, an antenna array behind RF switches, and an ESP32-C3 WiFi module.""",
    near="the radio chip, the WiFi module, the USB connector and each antenna switch")


def review(output: Path, results: Path, reviewers: dict[str, str] = REVIEWERS, skip: str = "", redo: bool = False,
           only_prepare: bool = False) -> tuple[dict, list[str]]:
    checklists = {k: checklist.load(HERE / f"checklist-{k}.json") for k in check_design.KINDS}
    return reviewing.review(output, results, checklists, SYSTEM, lambda folder: check_design.read(folder),
                            lambda design: check_design.answer(design, checklists, set(filter(None, skip.split(",")))), reviewers, redo, only_prepare)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")  # the evidence has ohm signs, which Windows can't write to a file or pipe
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("path", type=Path, help="a trial's folder, or a board's output folder")
    parser.add_argument("--results", type=Path, help="where to write, if not to the trial's folder")
    parser.add_argument("--skip", default="", help="items or checklists that the board's brief didn't ask for")
    parser.add_argument("--reviewer", action="append", metavar="NAME=MODEL", help="claude=<model> or codex=<model>, once for each; the default is "
                        + " and ".join(f"{k}={v}" for k, v in REVIEWERS.items()))
    parser.add_argument("--prepare", action="store_true", help="make the reviewers' files and stop, without asking anyone")
    parser.add_argument("--redo", action="store_true")
    args = parser.parse_args()
    reviewers = dict(r.split("=", 1) for r in args.reviewer) if args.reviewer else REVIEWERS
    if unknown := set(reviewers) - set(REVIEWERS):
        parser.error(f"unknown reviewer {', '.join(unknown)}")
    output = args.path if (args.path / "netlist.csv").is_file() else args.path / "artifacts" / "app" / "output"
    print("\n".join(review(output, args.results or args.path, reviewers, args.skip, args.redo, args.prepare)[1]))


if __name__ == "__main__":
    main()
