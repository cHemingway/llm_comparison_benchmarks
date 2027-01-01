"""Put a trial's parts together: 30% angle error, 10% hidden test, 40% design review and 20% cost.

    python benchmarks/aoa/scoring/total.py jobs/<name>/<trial>
    python benchmarks/aoa/scoring/total.py jobs/<name>/<trial> --angles verifier-2e697bf

--angles names the folder with the angle score, for a trial that was scored again with a corrected scorer.
--no-hidden leaves the hidden test out: angle error is then 40%.

Reads what score.py and cost.py leave there, and review-nrf5340.json and review-system.json, which
review_design.py writes. Each checklist is half of the review. The hidden test isn't
in this repository, as the models can read it. It leaves its marks, from 0 to 1, in hidden.json. They count
towards the total, but total.json doesn't list them, as it gets published.

A board fails, with a total of 0, if either checklist has a fatal fault or the mean angle error is 10 degrees or more.
Its parts are still shown.
"""

import argparse
import json
from pathlib import Path

WEIGHTS = {"angle": 0.3, "hidden": 0.1, "review": 0.4, "cost": 0.2}
WITHOUT_HIDDEN = {"angle": 0.4, "review": 0.4, "cost": 0.2}
USELESS = 10.0  # degrees of mean error. Test boards that work are under 6, and those that can't point are over 12.


def total(angle: float, error: float, reviews: list[dict], cost: float | None, hidden: float | None = None,
          weights: dict = WEIGHTS) -> dict:
    """angle, cost and hidden are marks from 0 to 1. There is no total until every part is known and the reviews are final."""
    scores = [r["score"] for r in reviews]
    parts = {"angle": angle, "hidden": hidden, "review": None if None in scores else sum(scores) / len(scores), "cost": cost}
    parts = {k: parts[k] for k in weights}
    failed = [f"fatal fault: {item}" for review in reviews for item in review["fatal"]]
    if error >= USELESS:
        failed.append(f"mean angle error {error:.1f} degrees")
    ready = None not in parts.values() and all(r["final"] for r in reviews)
    weighted = round(sum(weights[k] * v for k, v in parts.items()), 3) if ready else None
    return {"total": 0.0 if ready and failed else weighted, "failed": failed, "without_failing": weighted, "parts": parts}


def total_trial(trial: Path, angles: str = "verifier", weights: dict = WEIGHTS) -> dict:
    """Read a trial's parts, and write its total.json."""
    def read(name: str) -> dict:
        return json.loads((trial / name).read_text(encoding="utf-8"))

    hidden = read("hidden.json")["marks"] if "hidden" in weights and (trial / "hidden.json").is_file() else None
    result = total(float((trial / angles / "reward.txt").read_text()), read(f"{angles}/angles.json")["mean_error"],
                   [read("review-nrf5340.json"), read("review-system.json")], read("cost.json")["marks"], hidden, weights)
    result["angle_from"] = angles
    shown = result | {"parts": {k: v for k, v in result["parts"].items() if k != "hidden"}}
    (trial / "total.json").write_text(json.dumps(shown, indent=2), encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("trial", type=Path)
    parser.add_argument("--angles", default="verifier")
    parser.add_argument("--no-hidden", action="store_true")
    args = parser.parse_args()
    print(json.dumps(total_trial(args.trial, args.angles, WITHOUT_HIDDEN if args.no_hidden else WEIGHTS), indent=2))


if __name__ == "__main__":
    main()
