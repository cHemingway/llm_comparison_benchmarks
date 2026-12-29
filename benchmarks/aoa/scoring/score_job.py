# /// script
# requires-python = ">=3.11"
# dependencies = ["gerbonara==1.6.3", "shapely==2.1.2", "matplotlib", "pymupdf"]
# ///
"""Price, review and total every board in a job, and list what a person has to settle.

    uv run benchmarks/aoa/scoring/score_job.py jobs/<name>
    uv run benchmarks/aoa/scoring/score_job.py jobs/<name> --settle <trial>/switch_speed=yes

A single trial's folder works too. The reviews use the Claude and Codex logins, so they count towards those
subscriptions' limits. A finished review is kept: run it again to carry on after a failure, or after settling an item, and only
what is missing is asked for. --settle saves the answer in the trial's settled.json. It can be given more than once.

The angle score must be there already, as Harbor makes it. --angles names its folder, for trials that were scored again.
The marks of the hidden test, which isn't in this repository, must be in each trial's hidden.json. --no-hidden is for the
pilot runs, whose brief had no such test.
New prices are added to prices.json: commit it with the results.
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import cost  # noqa: E402
import review_design  # noqa: E402  (puts pcb_checks on the path)
import total  # noqa: E402
from pcb_checks import checklist  # noqa: E402
from pcb_checks.review import REVIEWERS, SETTLED  # noqa: E402
from pcb_checks.scoring import POINTS  # noqa: E402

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
        if answer not in (*POINTS, "n/a"):
            raise ValueError(f"{text}: the answer must be yes, partial, no or n/a")
        open_items = set()
        for kind in review_design.check_design.KINDS:
            path = names[name] / f"review-{kind}.json"
            if path.is_file():
                score = json.loads(path.read_text(encoding="utf-8"))
                open_items |= {*score["settle"], *score.get("settled", {})}
        if item not in open_items:
            raise ValueError(f"{text}: that item doesn't need settling")
        checked.append((names[name] / SETTLED, item, answer))
    for path, item, answer in checked:
        saved = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
        path.write_text(json.dumps(saved | {item: answer}, indent=2), encoding="utf-8")


def model(trial: Path) -> str:
    """Which model made a trial's board, and its effort level."""
    agent = json.loads((trial / "result.json").read_text(encoding="utf-8")).get("config", {}).get("agent", {})
    name = (agent.get("model_name") or "?").rpartition("/")[2]
    return " ".join(filter(None, (name, (agent.get("kwargs") or {}).get("reasoning_effort"))))


def score_trial(trial: Path, angles: str, prices: dict, weights: dict = total.WEIGHTS) -> tuple[dict | None, list[str]]:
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
    if "hidden" in weights and not (trial / "hidden.json").is_file():
        needs.append("no hidden.json: run the hidden test, or add --no-hidden for a pilot run")
    scores, lines = review_design.review(output, trial)
    needs += [line for line in lines if "NOT REVIEWED" in line]
    if None in scores.values():
        return None, needs
    for kind, score in scores.items():
        rules = {i["id"]: i["rule"] for i in checklist.load(review_design.HERE / f"checklist-{kind}.json")["items"]}
        for item in score["settle"]:
            needs += [f"settle {trial.name}/{item}:", f"    the rule: {rules[item]}"]
            for reviewer in REVIEWERS:
                review = json.loads((trial / f"review-{kind}-{reviewer}.json").read_text(encoding="utf-8"))
                needs += [f"    {reviewer} says {a['answer']}: {a['evidence']}" for a in review["items"] if a["id"] == item]
    settled = {k: v for score in scores.values() for k, v in score["settled"].items()}
    return total.total_trial(trial, angles, weights) | {"settled": settled}, needs


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("job", type=Path, help="job folder, or one trial's folder")
    parser.add_argument("--angles", default="verifier")
    parser.add_argument("--settle", action="append", default=[], metavar="TRIAL/ITEM=ANSWER")
    parser.add_argument("--no-hidden", action="store_true")
    args = parser.parse_args()
    weights = total.WITHOUT_HIDDEN if args.no_hidden else total.WEIGHTS
    for stream in (sys.stdout, sys.stderr):  # the evidence has ohm signs, which Windows can't write to a file or pipe
        stream.reconfigure(encoding="utf-8")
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
            result, more = score_trial(trial, args.angles, prices, weights)
        except Exception as exc:  # one bad trial shouldn't stop the others
            result, more = None, [f"{type(exc).__name__}: {exc}"]
        rows.append((trial.name, result))
        needs += [line if line.startswith(("settle ", "    ")) else f"{trial.name}: {line}" for line in more]

    def show(value: float | None) -> str:
        return "-" if value is None else f"{value:.3f}"

    table = [("trial", "model", "total", *weights, "")]
    for name, result in rows:
        trial = next(t for t in trials if t.name == name)
        parts, notes = (result or {}).get("parts", {}), []
        if result and result["failed"]:
            notes.append(f"FAILED: {'; '.join(result['failed'])}")
        if result and result["total"] is None:
            notes.append("not final")
        if result and result.get("settled"):
            notes.append("settled by hand: " + ", ".join(f"{k}={v}" for k, v in result["settled"].items()))
        paid = json.loads((trial / "cost.json").read_text(encoding="utf-8")).get("unit_usd") if result else None
        table.append((name, model(trial), show(result and result["total"]),
                      *(show(parts.get(k)) + (f" (${paid:.2f})" if paid and k == "cost" else "") for k in weights), "; ".join(notes)))
    widths = [max(map(len, column)) for column in zip(*table)]
    print()
    for line in table:
        print("  ".join(f"{text:{width}}" for text, width in zip(line, widths)).rstrip())
    shares = ", ".join(f"{k} {v:.0%}" for k, v in weights.items())
    print(f"\nMarks are from 0 to 1. The total is {shares}. Angle marks are from {args.angles}/.")
    if needs:
        print("\nNot final yet:\n" + "\n".join(needs))
        if any(line.startswith("settle ") for line in needs):
            print(f"\nTo settle an item, run this again with your answer: yes, partial, no or n/a\n"
                  f"    uv run benchmarks/aoa/scoring/score_job.py {args.job} --angles {args.angles}{' --no-hidden' if args.no_hidden else ''} --settle <trial>/<item>=<answer>")
        sys.exit(1)


if __name__ == "__main__":
    main()
