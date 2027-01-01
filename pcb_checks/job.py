"""The command that scores every trial in a job: what a benchmark's score_job.py has in common with the others.

The benchmark gives the function that scores one trial and says what its table shows. Finished answers are kept, so the command can be run again.
"""

import argparse
import json
import sys
from collections.abc import Callable
from pathlib import Path

from .review import model, settle, to_settle

Scored = tuple[dict | None, list[str]]  # a trial's total.json, and what is still needed before it is final


def add_answers(parser: argparse.ArgumentParser) -> None:
    """The options for a person's answers, which review.settle saves."""
    parser.add_argument("--settle", action="append", default=[], metavar="TRIAL/ITEM=ANSWER", help="your answer to an item that the reviewers disagreed on")
    parser.add_argument("--overrule", action="append", default=[], metavar="TRIAL/ITEM=ANSWER: REASON", help="your answer to an item that the reviewers agreed on")


def parser(doc: str) -> argparse.ArgumentParser:
    made = argparse.ArgumentParser(description=doc, formatter_class=argparse.RawDescriptionHelpFormatter)
    made.add_argument("job", type=Path, help="job folder, or one trial's folder")
    add_answers(made)
    return made


def show(value: float | None) -> str:
    return "-" if value is None else f"{value:.3f}"


def score_design(trial: Path, needed: tuple[str, ...], read: Callable[[Path], object], failed: Callable[[str], dict], review: Callable[[Path, Path], tuple[dict, list[str]]],
                 checklists: dict, look_up: Callable[[Path], list[str]], total: Callable[[Path], dict]) -> Scored:
    """For a benchmark whose efficiency comes from a loss model: the review, then the reviewers' datasheet values, then the total.
    failed: gives the total of a design that can't be scored. total: gives the total, with "needs" that start with the name of the part."""
    output, needs = trial / "artifacts" / "app" / "output", []
    why = f"missing {', '.join(absent)}" if (absent := [f for f in needed if not (output / f).is_file()]) else ""
    if not why:
        try:
            read(output)
        except Exception as exc:
            why = f"{type(exc).__name__}: {exc}"
    if why:
        result = failed(f"no complete design: {why}")
    else:
        scores, lines = review(output, trial)
        needs = [line for line in lines if "NOT REVIEWED" in line]
        answered = {k: v for k, v in scores.items() if v}
        needs += to_settle(trial, answered, checklists)
        if not (trial / "losses.json").is_file():
            needs += look_up(trial)
        result = total(output)
        result["settled"] = {k: v for s in answered.values() for k, v in s["settled"].items()}
        needs += [n for n in result["needs"] if not n.startswith(tuple(checklists))]  # to_settle has those already
    (trial / "total.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result, needs


def run(asked: argparse.ArgumentParser, args: argparse.Namespace, kinds: tuple[str, ...], score: Callable[[Path], Scored], columns: tuple[str, ...],
        row: Callable[[Path, dict], tuple[list[str], list[str]]], closing: str, command: str, fine: str = "", rank: Callable[[list[dict]], list[dict]] | None = None) -> None:
    """Score every trial, print the table and what a person has to settle, and exit with 1 if anything isn't final.
    row: a trial's cells under the columns, and notes about it. fine: shown if there are no notes. command: what to run to settle an item.
    rank: puts results in order, which is otherwise the job's own."""
    for stream in (sys.stdout, sys.stderr):  # the evidence has ohm signs, which Windows can't write to a file or pipe
        stream.reconfigure(encoding="utf-8")
    # A job has a result.json of its own, so look for the trials first.
    trials = [p.parent for p in sorted(args.job.glob("*/result.json"))] or ([args.job] if (args.job / "result.json").is_file() else [])
    if not trials:
        asked.error(f"no trials in {args.job}")
    try:
        settle(trials, args.settle, kinds, args.overrule)
    except ValueError as exc:
        asked.error(str(exc))

    results, needs = [], []
    for trial in trials:
        print(f"{trial.name} ...", file=sys.stderr, flush=True)
        try:
            result, more = score(trial)
        except Exception as exc:  # one bad trial shouldn't stop the others
            result, more = None, [f"{type(exc).__name__}: {exc}"]
        results.append((result or {}) | {"trial": trial})
        needs += [line if line.startswith(("settle ", "    ")) else f"{trial.name}: {line}" for line in more]
    if rank:
        results = rank([r for r in results if len(r) > 1]) + [r for r in results if len(r) == 1]

    table = [("trial", "model", *columns, "")]
    for result in results:
        trial = result["trial"]
        cells, notes = row(trial, result) if len(result) > 1 else (["-"] * len(columns), ["not scored"])
        if result.get("settled"):
            notes.append("settled by hand: " + ", ".join(f"{k}={v}" for k, v in result["settled"].items()))
        table.append((trial.name, model(trial), *cells, "; ".join(notes) or fine))
    widths = [max(map(len, column)) for column in zip(*table)]
    print()
    for line in table:
        print("  ".join(f"{text:{width}}" for text, width in zip(line, widths)).rstrip())
    print(f"\n{closing}")
    if needs:
        print("\nNot final yet:\n" + "\n".join(needs))
        if any(line.startswith("settle ") for line in needs):
            print(f"\nTo settle an item, run this again with your answer: yes, partial, no or n/a\n    uv run {command} --settle <trial>/<item>=<answer>")
        sys.exit(1)
