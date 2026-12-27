"""Turn several reviewers' answers to an AoA checklist into one score, and show where they disagree.

    python aoa/review_score.py aoa/checklist-nrf5340.json reviewer-a.json reviewer-b.json

Each review is {"items": [{"id": "...", "answer": "yes|partial|no|n/a|unclear", "evidence": "..."}, ...]}, the same as
the circuit benchmark's reviewers write. The rules are in REVIEW.md beside this script.
"""

import itertools
import json
import statistics
import sys
from pathlib import Path

POINTS = {"yes": 1.0, "partial": 0.5, "no": 0.0}
OTHER = ("n/a", "unclear")
FATAL_CAP = 0.5


def score(checklist: dict, reviews: list[dict]) -> dict:
    """The weighted score, and the items a person must settle before it is final."""
    if not reviews:
        raise ValueError("no reviews")
    answers = [{a["id"]: a["answer"] for a in review["items"]} for review in reviews]
    earned = possible = 0.0
    settle, fatal = {}, []
    for item in checklist["items"]:
        given = [a.get(item["id"]) for a in answers]
        if bad := [g for g in given if g not in (*POINTS, *OTHER)]:
            raise ValueError(f"{item['id']}: no usable answer ({bad[0]})")
        points = [POINTS[g] for g in given if g in POINTS]
        # yes against no, n/a against an answer, or nobody could tell
        if (points and max(points) - min(points) == 1) or ("n/a" in given and set(given) != {"n/a"}) or set(given) == {"unclear"}:
            settle[item["id"]] = given
        if not points:
            continue
        earned += item["weight"] * statistics.mean(points)
        possible += item["weight"]
        if item.get("fatal") and max(points) == 0:
            fatal.append(item["id"])
    raw = earned / possible if possible else None
    capped = min(raw, FATAL_CAP) if fatal else raw
    return {"score": None if raw is None else round(capped, 3), "before_cap": None if raw is None else round(raw, 3),
            "fatal": fatal, "settle": settle, "final": not settle}


def agreement(reviews: list[dict]) -> float | None:
    """The share of items on which two reviewers gave the same answer, averaged over every pair."""
    answers = [{a["id"]: a["answer"] for a in review["items"]} for review in reviews]
    same = [a[i] == b[i] for a, b in itertools.combinations(answers, 2) for i in a.keys() & b.keys()]
    return round(statistics.mean(same), 3) if same else None


def main() -> None:
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    checklist, *reviews = (json.loads(Path(p).read_text(encoding="utf-8")) for p in sys.argv[1:])
    print(json.dumps({**score(checklist, reviews), "agreement": agreement(reviews)}, indent=2))


if __name__ == "__main__":
    main()
