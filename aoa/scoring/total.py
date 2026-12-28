"""Put a trial's three parts together: 40% angle error, 40% design review and 20% cost.

    python aoa/scoring/total.py jobs/<name>/<trial>
    python aoa/scoring/total.py jobs/<name>/<trial> --angles verifier-2e697bf

--angles names the folder with the angle score, for a trial that was scored again with a corrected scorer.

Reads what score.py and cost.py leave there, and review-nrf5340.json and review-system.json: the output of
review_score.py for each checklist, saved in the trial folder. Each checklist is half of the review.

A board fails, with a total of 0, if either checklist has a fatal fault or the mean angle error is 15 degrees or more.
Its three parts are still shown.
"""

import argparse
import json
from pathlib import Path

WEIGHTS = {"angle": 0.4, "review": 0.4, "cost": 0.2}
USELESS = 15.0  # degrees of mean error, where score.py gives no marks


def total(angle: float, error: float, reviews: list[dict], cost: float | None) -> dict:
    """angle and cost are marks from 0 to 1. There is no total until the cost is known and the reviews are final."""
    scores = [r["score"] for r in reviews]
    parts = {"angle": angle, "review": None if None in scores else sum(scores) / len(scores), "cost": cost}
    failed = [f"fatal fault: {item}" for review in reviews for item in review["fatal"]]
    if error >= USELESS:
        failed.append(f"mean angle error {error:.1f} degrees")
    ready = None not in parts.values() and all(r["final"] for r in reviews)
    weighted = round(sum(WEIGHTS[k] * v for k, v in parts.items()), 3) if ready else None
    return {"total": 0.0 if ready and failed else weighted, "failed": failed, "without_failing": weighted, "parts": parts}


def total_trial(trial: Path, angles: str = "verifier") -> dict:
    """Read a trial's three parts, and write its total.json."""
    def read(name: str) -> dict:
        return json.loads((trial / name).read_text(encoding="utf-8"))

    result = total(float((trial / angles / "reward.txt").read_text()), read(f"{angles}/angles.json")["mean_error"],
                   [read("review-nrf5340.json"), read("review-system.json")], read("cost.json")["marks"])
    result["angle_from"] = angles
    (trial / "total.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("trial", type=Path)
    parser.add_argument("--angles", default="verifier")
    args = parser.parse_args()
    print(json.dumps(total_trial(args.trial, args.angles), indent=2))


if __name__ == "__main__":
    main()
