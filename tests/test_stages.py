# /// script
# requires-python = ">=3.11"
# ///
"""Check the --stages time split against hand-made breakdowns from llm_circuitgen_tests.

    uv run tests/test_stages.py                 # free: replays saved replies and checks the adding up
    uv run tests/test_stages.py --live          # uses quota: asks the stage model again and saves its replies
    uv run tests/test_stages.py --live --model anthropic/claude-sonnet-5.6 --runs 3

A session passes when every stage's time is within 10% of the session's active time of the
hand-made figure. "agree" is the share of time put in the right stage: totals can match by luck when
mistakes cancel out, agreement can't.
"""

import argparse
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import stages  # noqa: E402
from transcripts import main_steps  # noqa: E402

TOLERANCE = 0.10
SESSIONS = ["skidl", "kicad", "konnect", "skidl-review"]
STAGES = json.loads((HERE.parent / "benchmarks/multimeter_interface/scoring/stages.json").read_text(encoding="utf-8"))
CATEGORIES = list(STAGES)


def truth_for(session: str) -> list[tuple[str, float]]:
    truth = json.loads((HERE / "fixtures" / session / "truth.json").read_text(encoding="utf-8"))
    return [(t["category"].lower(), t["active_s"]) for t in truth]


def score(session: str, reply: str) -> dict:
    steps, truth = main_steps(HERE / "fixtures" / session), truth_for(session)
    boundaries = stages.parse_stages(reply, len(steps), STAGES)
    measured = {s["stage"]: s["time_s"] for s in stages.measure(steps, boundaries, None)}
    total = sum(seconds for _, seconds in truth)
    labels, current, starts = [], "", {first: name for name, first in boundaries}
    for number in range(1, len(steps) + 1):
        current = starts.get(number, current)
        labels.append(current)
    rows = {}
    for name in dict.fromkeys(CATEGORIES + list(measured)):
        expected = sum(seconds for category, seconds in truth if category == name)
        rows[name] = (expected, measured.get(name, 0.0), (measured.get(name, 0.0) - expected) / total)
    agree = sum(seconds for (category, seconds), label in zip(truth, labels) if category == label) / total
    return {"rows": rows, "agree": agree, "passed": all(abs(r[2]) <= TOLERANCE for r in rows.values())}


def show(title: str, result: dict) -> None:
    print(f"{'PASS' if result['passed'] else 'FAIL'}  {title}  agree {result['agree']:.0%}")
    for name, (expected, measured, error) in result["rows"].items():
        relative = f"{(measured - expected) / expected:+.0%} of the stage" if expected else "not a known stage"
        print(f"      {name:22} true {expected / 60:6.1f} min  estimated {measured / 60:6.1f} min  "
              f"{error:+.1%} of the session ({relative})")


def test_adding_up() -> None:
    """Perfect boundaries must reproduce the hand-made totals (the last step has no end time)."""
    for session in SESSIONS:
        items, previous = [], None
        for number, (category, _) in enumerate(truth_for(session), start=1):
            if category != previous:
                items.append({"name": category, "first_step": number})
            previous = category
        result = score(session, json.dumps({"stages": items}))
        assert result["agree"] > 0.999, session
        assert all(abs(error) < 0.01 for _, _, error in result["rows"].values()), (session, result)


def test_saved_replies() -> None:
    """The default model's saved replies stay within tolerance."""
    for session in SESSIONS:
        saved = json.loads((HERE / "fixtures" / session / "reply.json").read_text(encoding="utf-8"))
        assert saved["model"] == stages.DEFAULT_MODEL, f"{session}: rerun with --live, the default model changed"
        result = score(session, saved["reply"])
        show(f"{session} (saved, {saved['model']})", result)
        assert result["passed"], session


def live(session: str, model: str) -> tuple[str, str, float | None, float]:
    steps = main_steps(HERE / "fixtures" / session)
    started = time.monotonic()
    _, reply, cost = stages.request_stages(steps, model, [], STAGES)
    return session, reply, cost, time.monotonic() - started


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--live", action="store_true", help="ask the model (uses quota or costs money)")
    parser.add_argument("--model", default=stages.DEFAULT_MODEL)
    parser.add_argument("--runs", type=int, default=1, help="repeats per session, to see the spread")
    parser.add_argument("--sessions", default=",".join(SESSIONS))
    args = parser.parse_args()

    test_adding_up()
    print("PASS  adding up: perfect boundaries reproduce the hand-made totals")
    if not args.live:
        test_saved_replies()
        return

    jobs = [s for s in args.sessions.split(",") for _ in range(args.runs)]
    failed, spent = 0, 0.0
    with ThreadPoolExecutor(6) as pool:
        futures = [(s, pool.submit(live, s, args.model)) for s in jobs]
        for session, future in futures:
            try:
                _, reply, cost, seconds = future.result()
                result = score(session, reply)
            except Exception as exc:  # a bad reply is a failed run, not a crash
                print(f"FAIL  {session} ({args.model}): {type(exc).__name__}: {exc}")
                failed += 1
                continue
            spent += cost or 0.0
            show(f"{session} ({args.model}, ${cost or 0:.4f}, {seconds:.0f} s)", result)
            failed += not result["passed"]
            if args.model == stages.DEFAULT_MODEL:
                (HERE / "fixtures" / session / "reply.json").write_text(
                    json.dumps({"model": args.model, "reply": reply}, indent=1), encoding="utf-8", newline="\n")
    print(f"{len(jobs) - failed}/{len(jobs)} passed, ${spent:.4f} at API prices")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
