# /// script
# requires-python = ">=3.11"
# dependencies = ["gerbonara==1.6.3", "shapely==2.1.2", "matplotlib", "pymupdf"]
# ///
"""Price, review and total every board in a job, and list what a person has to settle.

    uv run aoa/scoring/score_job.py jobs/<name>
    uv run aoa/scoring/score_job.py jobs/<name> --settle <trial>/switch_speed=yes

A single trial's folder works too. The reviews use the Claude and Codex logins, so they count towards those
subscriptions' limits. A finished review is kept: run it again to carry on after a failure, or after settling an item, and only
what is missing is asked for. --settle saves the answer in the trial's settled.json. It can be given more than once.

The angle score must be there already, as Harbor makes it. --angles names its folder, for trials that were scored again.
New prices are added to prices.json: commit it with the results.
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import cost  # noqa: E402
import review_design  # noqa: E402
import review_score  # noqa: E402
import total  # noqa: E402

NEEDED = ("bom.csv", "netlist.csv", "design.json", "gerbers.zip", "schematic.pdf")  # for a review


def settle(trials: list[Path], answers: list[str]) -> None:
    """Save answers given as <trial>/<item>=<answer>, after checking all of them."""
    names, checked = {t.name: t for t in trials}, []
    for text in answers:
        where, _, answer = text.partition("=")
        name, _, item = where.rpartition("/")
        if not name and len(trials) == 1:
            name = trials[0].name
        if name not in names:
            raise ValueError(f"{text}: no trial called {name!r}")
        if answer not in (*review_score.POINTS, "n/a"):
            raise ValueError(f"{text}: the answer must be yes, partial, no or n/a")
        open_items = set()
        for kind in review_design.check_design.KINDS:
            path = names[name] / f"review-{kind}.json"
            if path.is_file():
                score = json.loads(path.read_text(encoding="utf-8"))
                open_items |= {*score["settle"], *score.get("settled", {})}
        if item not in open_items:
            raise ValueError(f"{text}: that item doesn't need settling")
        checked.append((names[name] / review_design.SETTLED, item, answer))
    for path, item, answer in checked:
        saved = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
        path.write_text(json.dumps(saved | {item: answer}, indent=2), encoding="utf-8")


def score_trial(trial: Path, angles: str, prices: dict) -> tuple[dict | None, list[str]]:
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
    scores, lines = review_design.review(output, trial)
    needs += [line for line in lines if "NOT REVIEWED" in line]
    if None in scores.values():
        return None, needs
    for kind, score in scores.items():
        for item in score["settle"]:
            needs.append(f"settle {trial.name}/{item}:")
            for reviewer in review_design.REVIEWERS:
                review = json.loads((trial / f"review-{kind}-{reviewer}.json").read_text(encoding="utf-8"))
                needs += [f"    {reviewer} says {a['answer']}: {a['evidence']}" for a in review["items"] if a["id"] == item]
    return total.total_trial(trial, angles), needs


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("job", type=Path, help="job folder, or one trial's folder")
    parser.add_argument("--angles", default="verifier")
    parser.add_argument("--settle", action="append", default=[], metavar="TRIAL/ITEM=ANSWER")
    args = parser.parse_args()
    # A job has a result.json of its own, so look for the trials first.
    trials = [p.parent for p in sorted(args.job.glob("*/result.json"))] or ([args.job] if (args.job / "result.json").is_file() else [])
    if not trials:
        parser.error(f"no trials in {args.job}")
    try:
        settle(trials, args.settle)
    except ValueError as exc:
        parser.error(str(exc))

    prices = json.loads(cost.PRICES.read_text(encoding="utf-8"))
    rows, needs = [], []
    for trial in trials:
        print(f"{trial.name} ...", file=sys.stderr, flush=True)
        try:
            result, more = score_trial(trial, args.angles, prices)
        except Exception as exc:  # one bad trial shouldn't stop the others
            result, more = None, [f"{type(exc).__name__}: {exc}"]
        rows.append((trial.name, result))
        needs += [line if line.startswith(("settle ", "    ")) else f"{trial.name}: {line}" for line in more]

    def show(value: float | None) -> str:
        return "-" if value is None else f"{value:.3f}"

    width = max(len(name) for name, _ in rows)
    print(f"\n{'trial':{width}}  total  angle  review  cost")
    for name, result in rows:
        parts = result["parts"] if result else {}
        print(f"{name:{width}}  {show(result and result['total']):5}  {show(parts.get('angle')):5}  {show(parts.get('review')):6}  "
              f"{show(parts.get('cost')):5}" + (f"  FAILED: {'; '.join(result['failed'])}" if result and result["failed"] else ""))
    if needs:
        print("\nNot final yet:\n" + "\n".join(needs))
        sys.exit(1)


if __name__ == "__main__":
    main()
