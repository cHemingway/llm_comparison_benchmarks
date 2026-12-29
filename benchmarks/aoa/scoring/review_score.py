"""Turn several reviewers' answers to an AoA checklist into one score, and show where they disagree.

    python benchmarks/aoa/scoring/review_score.py benchmarks/aoa/scoring/checklist-nrf5340.json reviewer-a.json reviewer-b.json --script answers.json

Each review is {"items": [{"id": "...", "answer": "yes|partial|no|n/a|unclear", "evidence": "..."}, ...]}, the same as
the circuit benchmark's reviewers write. answers.json comes from check_design.py. The
rules are in REVIEW.md beside this script.
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from pcb_checks.checklist import agreement, load, score  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("checklist", type=Path)
    parser.add_argument("reviews", type=Path, nargs="+")
    parser.add_argument("--script", type=Path, help="answers from check_design.py")
    args = parser.parse_args()
    reviews = [json.loads(p.read_text(encoding="utf-8")) for p in args.reviews]
    script = json.loads(args.script.read_text(encoding="utf-8"))[args.checklist.stem.removeprefix("checklist-")] if args.script else None
    print(json.dumps({**score(load(args.checklist), reviews, script), "agreement": agreement(reviews)}, indent=2))


if __name__ == "__main__":
    main()
