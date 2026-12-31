# /// script
# requires-python = ">=3.11"
# dependencies = ["gerbonara==1.6.3", "shapely==2.1.2", "matplotlib", "pymupdf"]
# ///
"""Test the reviews: have the reviewer look at broken copies of a saved board, and see which faults it marks down.

    uv run benchmarks/multimeter_interface/scoring/review_broken.py benchmarks/multimeter_interface/results <work folder>

Uses the Claude Opus 5.6 KiCad board and the faults in break_boards.py. Each fault goes once to the review whose
checklist covers it, along with an unbroken control for each review: 24 reviews, about $16 at API prices.
review_design.py does the reviewing, unchanged, through the claude CLI and its login. It starts no more reviews once
the total reaches --budget, or after three failures. Run it again to carry on: finished reviews are kept.
Writes one file per review and summary.md in <work folder>/reviews.

The schematic PDF is the unbroken board's, so it disagrees with facts.md, which the reviewer is told to trust. A mirrored MCU isn't tried, because review_design.py stops with an error on it.
"""

import argparse
import json
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
parser.add_argument("saved", type=Path)
parser.add_argument("work", type=Path)
parser.add_argument("--budget", type=float, default=16.0, help="US dollars at API prices")
args = parser.parse_args()
sys.argv = [sys.argv[0], str(args.saved), str(args.work)]  # break_boards reads these when imported

import break_boards  # noqa: E402
import review_design  # noqa: E402

MODEL = "claude-sonnet-5-6"  # the one that made the published scores
CONTROL = "Unchanged copy"
# Fault: the checklist item that covers it. All of these pass the ten checks in score.py.
GUIDE = {
    CONTROL: None,
    "Core supply filter resistor shorted (Gemini's fault)": "reg_avdd_filter",
    "USB series resistor shorted": "usb_resistors",
    "One MCU decoupling capacitor missing": "decoupling_count",
    "All MCU decoupling capacitors missing": "decoupling_count",
    "Crystal load capacitors 100 pF instead of 15 pF": "crystal_circuit",
    "8 MHz crystal instead of 12 MHz": "crystal_part",
    "1.8 V regulator on the 3.3 V rail": "supply_3v3",
    "Regulator output not connected to the 3.3 V rail": "supply_3v3",
    "Decoupling capacitor moved far from its pin": "decoupling_placement",
    "Slot cut in the ground plane beside the MCU": "ground",
}
INTERFACE = {
    CONTROL: None,
    "Meter-side registers can't read the meter's 2.4 V high (74HC at 5 V)": "output_levels",
    "Optocoupler LED resistor 100 times too big": "isolator_circuit",
    "Clock optocoupler wired backwards": "serial_chain",
    "MCU clock pin not connected to anything": "serial_chain",
    "Shift register chain broken in the middle": "serial_chain",
    "Shift register permanently disabled": "serial_chain",
    "Shift register footprint rotated 180 degrees": "serial_chain",
    "A meter output reaches only its pull-down, not a register": "outputs_read",
    "Meter ground (pin 37) not connected": "meter_ground",
    "Isolated supply missing, meter side has no power": "isolated_supply",
    "Same 0 ohm link, listed as an isolator in design.json": "meter_ground",
    "Socket (female) D-sub in the BOM": "connector_mates",
}
JOBS = [("guide", f, i) for f, i in GUIDE.items()] + [("interface", f, i) for f, i in INTERFACE.items()]
OUT = args.work.resolve() / "reviews"
lock, spent, failures = threading.Lock(), 0.0, 0


def slug(text: str) -> str:
    return "".join(ch if ch.isalnum() else "_" for ch in text)


def broken(kind: str, name: str) -> Path:
    b = break_boards.BOARDS["opus"]
    copy = break_boards.Copy(break_boards.JOBS / b["folder"] / "artifacts/app/output", args.work.resolve() / "boards" / f"{kind}-{slug(name)}")
    copy.b = b
    before = {p["net"] for p in copy.pads}
    if break_boards.FAULTS[name][2](copy, b) == "skip":
        raise RuntimeError("this fault can't be made on this board")
    for p in copy.pads:  # name cut-off pins as KiCad does, so the name says nothing about the fault
        if p["net"] not in before and p["net"].startswith("NC"):
            p["net"] = f"unconnected-({p['ref']}-Pad{p['pin']})"
    return copy.save()


def one(job: tuple[str, str, str | None]) -> None:
    global spent, failures
    kind, name, _ = job
    target = OUT / f"{kind}-{slug(name)}.json"
    if target.is_file():
        return
    with lock:
        if spent >= args.budget or failures >= 3:
            print(f"NOT RUN  {kind:9} {name}", flush=True)
            return
    try:
        result = review_design.review(broken(kind, name), kind, MODEL, 1)
    except Exception as exc:  # its cost is unknown, so assume a dear one
        with lock:
            failures, spent = failures + 1, spent + 1.0
        print(f"FAILED   {kind:9} {name}: {type(exc).__name__}: {exc}", flush=True)
        return
    target.write_text(json.dumps(result, indent=2), encoding="utf-8")
    with lock:
        spent += result["cost_usd"]
        print(f"{result['score']:7.1%}  {kind:9} {name}  (${result['cost_usd']:.2f}, ${spent:.2f} so far)", flush=True)


def summarise() -> str:
    done = {(k, f): json.loads(p.read_text(encoding="utf-8")) for k, f, _ in JOBS if (p := OUT / f"{k}-{slug(f)}.json").is_file()}
    answers = {key: {i["id"]: i for i in r["runs"][0]["items"]} for key, r in done.items()}
    lines = ["# What the reviewer says about broken boards", "",
             f"{len(done)} of {len(JOBS)} reviews done, ${sum(r['cost_usd'] for r in done.values()):.2f} at API prices. Model: {MODEL}, one review each.", "",
             "| Review | Fault | Item | Control | Broken | Score | Change in points | Other answers that changed | Evidence for the item |",
             "|---|---|---|---|---|---|---|---|---|"]
    for kind, name, item in JOBS:
        if (kind, name) not in done:
            lines.append(f"| {kind} | {name} | {item or '-'} | | not run | | | | |")
            continue
        control, score = done.get((kind, CONTROL)), done[kind, name]["score"]
        was = answers[kind, CONTROL][item]["answer"] if control and item else "-"
        now = answers[kind, name][item] if item else {"answer": "-", "evidence": ""}
        change = f"{(score - control['score']) * 100:+.1f}" if control and item else ""
        base = answers.get((kind, CONTROL), {})
        other = [f"{i} {base[i]['answer']} to {a['answer']}" for i, a in answers[kind, name].items()
                 if base and i != item and a["answer"] != base[i]["answer"]]
        lines.append(f"| {kind} | {name} | {item or '-'} | {was} | {now['answer']} | {score:.1%} | {change} | {'; '.join(other) or '-'} | "
                     + " ".join(now["evidence"].split()).replace("|", "/") + " |")
    return "\n".join(lines) + "\n"


def main() -> None:
    global spent
    OUT.mkdir(parents=True, exist_ok=True)
    spent = sum(json.loads(p.read_text(encoding="utf-8"))["cost_usd"] for p in OUT.glob("*.json"))
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(one, JOBS))
    text = summarise()
    (OUT / "summary.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
