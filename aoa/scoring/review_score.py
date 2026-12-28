"""Turn several reviewers' answers to an AoA checklist into one score, and show where they disagree.

    python aoa/scoring/review_score.py aoa/scoring/checklist-nrf5340.json reviewer-a.json reviewer-b.json --script answers.json

Each review is {"items": [{"id": "...", "answer": "yes|partial|no|n/a|unclear", "evidence": "..."}, ...]}, the same as
the circuit benchmark's reviewers write. answers.json comes from check_design.py. The
rules are in REVIEW.md beside this script.
"""

import argparse
import itertools
import json
import statistics
from pathlib import Path

POINTS = {"yes": 1.0, "partial": 0.5, "no": 0.0}
OTHER = ("n/a", "unclear")


def load(path: Path) -> dict:
    """A checklist, with each item's limits written into its rule."""
    checklist = json.loads(Path(path).read_text(encoding="utf-8"))
    for item in checklist["items"]:
        if "limits" in item:
            item["rule"] = item["rule"].format(**item["limits"])
    return checklist


def score(checklist: dict, reviews: list[dict], script: dict | None = None) -> dict:
    """The weighted score, and the items a person must settle before it is final. The script's answers stand:
    reviewers only need to answer what it left. The score leaves out what a fatal fault does, which is to fail the whole
    board: total.py does that from the fatal list."""
    if not reviews:
        raise ValueError("no reviews")
    settled = {a["id"]: a["answer"] for a in script["items"]} if script else {}
    answers = [{a["id"]: a["answer"] for a in review["items"]} | settled for review in reviews]
    earned = possible = 0.0
    settle, fatal = {}, []
    for item in checklist["items"]:
        given = [a.get(item["id"]) for a in answers]
        if bad := [g for g in given if g not in (*POINTS, *OTHER)]:
            raise ValueError(f"{item['id']}: no usable answer ({bad[0]})")
        points = [POINTS[g] for g in given if g in POINTS]
        sunk = bool(item.get("fatal")) and "no" in given
        # yes against no, n/a against an answer, nobody could tell, or only some say that a fatal fault is there
        if (sunk and set(given) != {"no"}) or (points and max(points) - min(points) == 1) or ("n/a" in given and set(given) != {"n/a"}) or set(given) == {"unclear"}:
            settle[item["id"]] = given
        if not points:
            continue
        earned += item["weight"] * statistics.mean(points)
        possible += item["weight"]
        if sunk and set(given) == {"no"}:
            fatal.append(item["id"])
    return {"score": round(earned / possible, 3) if possible else None, "fatal": fatal, "settle": settle, "final": not settle}


def agreement(reviews: list[dict]) -> float | None:
    """The share of items on which two reviewers gave the same answer, averaged over every pair."""
    answers = [{a["id"]: a["answer"] for a in review["items"]} for review in reviews]
    same = [a[i] == b[i] for a, b in itertools.combinations(answers, 2) for i in a.keys() & b.keys()]
    return round(statistics.mean(same), 3) if same else None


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
