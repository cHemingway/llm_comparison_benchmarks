# /// script
# requires-python = ">=3.11"
# dependencies = ["gerbonara==1.6.3", "shapely==2.1.2"]
# ///
"""Find faults that mean a finished board can't work, and cap its review scores.

    uv run circuitgen/electrical_checks.py jobs/<name>          # every trial in a job
    uv run circuitgen/electrical_checks.py path/to/output       # one board, prints what it finds

The ten checks in score.py compare a board's files with each other, so a board with no power can pass them all.
This follows the connections instead: power from the USB socket to every chip, USB data to the MCU, and each
multimeter signal through the shift registers and isolators to the MCU. Connections come from the copper, not
from the netlist, so a broken track counts. No model is called and score.py isn't changed.

- A fault is "fatal" if the board, built from its files, can't be expected to do its job reliably. It caps the review it
  belongs to at 50%.
- Anything marginal, or only bad practice, is left to the reviews.
- Parts this script has no pinout for are listed as "not checked", for a person to look at. They never cap a score.

Writes electrical.json next to each trial's result, and prints the scores with and without the cap. summarise.py applies
the cap, so run this before it.
"""

import argparse
import collections
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TESTS = next(HERE.glob("solartron/tests"), None) or next(ROOT.glob("variants/solartron/*/tests"))
sys.path[:0] = [str(TESTS), str(ROOT)]

import score  # noqa: E402
from shapely.geometry import Point  # noqa: E402

from known_parts import CRYSTALS, PARTS, USB_ESD  # noqa: E402

from pcb_checks import design, rp2350  # noqa: E402
from pcb_checks.circuit import Circuit  # noqa: E402
from pcb_checks.copper import Board  # noqa: E402
from pcb_checks.layout import mask_covers, too_close  # noqa: E402
from pcb_checks.parts import find, high_needed  # noqa: E402
from pcb_checks.rp2350 import rp2350_gpio  # noqa: E402

CAP = 0.5  # what a fatal fault limits a review to. An AoA board with one fails outright instead
REVIEWS = ("guide", "interface")
MIN_GAP = 0.05  # mm between tracks: well under what ordinary board makers can etch
TRIGGER = (39, 40)
METER_HIGH = 2.4  # V, the lowest high that the multimeter's manual promises
READING = range(1, 28)  # digits and polarity: without any of these the reading is wrong


class MeterCircuit(Circuit):
    """The interface board: power and data from the USB socket on one side, and the meter's D-sub on the other."""

    def __init__(self, output: Path):
        self.design, pads, bom = score.read_design(output)
        mcu, self.dsub, self.usb = (self.design[k] for k in ("mcu", "dsub", "usb"))
        self.isolators = set(self.design.get("isolators") or [])
        super().__init__(pads, bom, Board(output / "gerbers.zip"), PARTS, mcu, rp2350_gpio, (self.usb, "1", 5.0), [(self.usb, "4"), (self.dsub, "37")],
                         main=(self.dsub, self.usb), inputs={(self.dsub, str(pin)): ("meter", pin) for pin in range(1, 37)}, ground_names="the USB or meter ground")
        self.usb_ground, self.meter_ground = self.grounds


def by_netlist(output: Path, board: Board | None = None) -> design.Design:
    """The board as the checks that any benchmark can use take it."""
    def make(pads, bom, roles, board):
        ground = next((p["net"] for p in pads if p["ref"] == roles["usb"] and p["pin"] == "4"), "")  # not the meter's
        return design.Design(pads, bom, roles, board, chips=rp2350.CHIP, ground=ground, crystals=CRYSTALS, through=USB_ESD)
    return design.read(output, make, board)


def check(output: Path, checks: dict | None = None) -> dict:
    """{"fatal": [{review, check, detail}], "other": [...], "not_checked": [refs]}"""
    fatal, other = [], []

    def add(review, name, detail, where=fatal):
        where.append({"review": review, "check": name, "detail": detail})

    c = MeterCircuit(output)
    volts, node = c.volts, c.node

    # The board can be made, and is the one the files describe
    checks = checks or score.run(output)
    for name in ("D-sub has all 50 pins", "D-sub not mirrored"):
        if not checks[name]["passed"]:
            add("interface", "D-sub fits the meter", f"{name}: {checks[name]['detail']}")
    if c.board.outline is not None:
        outside = sorted({p["ref"] for p in c.pads if not c.board.outline.contains(Point(p["x"], p["y"]))})
        if outside:
            add("both", "all pads are on the board", f"outside the outline: {', '.join(outside[:8])}")
    if close := too_close(c.board, set(c.name), MIN_GAP):
        add("both", "copper can be made", close)
    covered, no_mask = mask_covers(output / "gerbers.zip", [p for p in c.pads if p["ref"] in (c.mcu, c.dsub, c.usb)])
    if covered:
        add("both", "pads can be soldered", f"solder mask covers {covered[:5]}")
    text = c.text[c.dsub]
    if re.search(r"female|socket|receptacle|DD-?50S", text, re.IGNORECASE):
        if re.search(r"(?<!fe)male|plug|DD-?50P", text, re.IGNORECASE):
            add("interface", "D-sub fits the meter", f"the BOM calls {c.dsub} both plug and socket: {text}", other)
        else:
            add("interface", "D-sub fits the meter", f"{c.dsub} is a socket, and so is the meter's: {text}")
    if m := re.search(r"USB[\s_-]*C\b|TYPE[\s_-]*C\b|micro|mini", c.text[c.usb], re.IGNORECASE):
        add("guide", "USB-B socket", f"{c.usb} in the BOM isn't a USB-B part: {c.text[c.usb]} ({m[0]})")
    for ref, what in ((c.dsub, "interface"), (c.usb, "guide"), (c.mcu, "guide")):
        if not c.text[ref].strip():
            add(what, "main parts are in the BOM", f"{ref} isn't in the BOM, so the board is built without it")
    if c.text[c.mcu].strip() and not re.search(r"RP2354A", c.text[c.mcu], re.IGNORECASE):
        add("guide", "RP2354A", f"{c.mcu} is {c.text[c.mcu]}, which has no flash, and the design has none either")

    for where, found in zip((fatal, other), rp2350.faults(c, by_netlist(output, c.board))):
        for name, detail in found:
            add("guide", name, detail, where)

    # Isolation: only a part that isolates may bridge the two sides, whatever design.json says
    real = {r for r in c.isolators if r in c.optos or find(PARTS.converters, c.text[r]) or r in c.unknown
            or re.match(r"C\d", r) or re.search(r"capacitor|isolat|TLP|HCPL|ISO\d|ADUM|SI86", c.text[r], re.IGNORECASE)}
    bridging = sorted(c.isolators - real)
    both = c.joined(c.dsub, c.usb, real)
    if both:
        add("both", "isolation", "the USB and meter sides are joined by copper or parts that don't isolate"
            + (f": design.json lists {', '.join(bridging)} as isolators, but {c.text[bridging[0]].strip() or 'not in the BOM'} isn't one" if bridging else ""))

    # Meter side
    if c.meter_ground is None or len(c.at[c.meter_ground]) < 2:
        add("interface", "meter ground", "pin 37, the meter's ground, isn't connected to anything")
    registers = {**c.reg_in, **c.reg_out}
    if not registers:
        add("interface", "serial chain", "no shift register that this script knows", other)
    broken = {}
    for ref in registers:
        if problems := c.register_faults(ref, c.meter_ground, "the meter's ground, pin 37"):
            broken[ref] = problems
    readable, writable = c.readable(broken), c.writable(broken)

    heard = collections.defaultdict(set)  # register input -> meter pins
    for ref in readable:
        for pin in c.reg_in[ref]["data"]:
            heard[(ref, pin)] = {s[1] for s in c.sources(node(ref, pin)) if s[0] == "meter"}
    for _, pin in c.gpios():
        heard[(c.mcu, pin)] = {s[1] for s in c.sources(node(c.mcu, pin)) if s[0] == "meter"}
    deaf = {}
    for ref, part in {**{r: {"vcc": p["vcc"], "in": p["data"]} for r, p in c.reg_in.items()},
                      **{r: {"vcc": p["vcc"], "in": p["gates"].values()} for r, p in c.gates.items()}}.items():
        supply_volts = volts.get(node(ref, part["vcc"]))
        needs = high_needed(c.text[ref], supply_volts) if supply_volts else None
        if needs and needs > METER_HIGH and any(from_meter(c, node(ref, pin)) for pin in part["in"]):
            deaf[ref] = f"{needs:.1f} V at {supply_volts:g} V"
    if deaf:
        add("interface", "reads the meter's levels", f"{', '.join(sorted(deaf))} need {next(iter(deaf.values()))} for a high, and the meter promises only {METER_HIGH} V")
    alone = {next(iter(pins)) for pins in heard.values() if len(pins) == 1}
    lost = [n for n in range(1, 37) if n not in alone]
    causes = [p for problems in broken.values() for p in problems]
    if known := not c.unknown and registers:
        if bits := [n for n in lost if n in READING]:
            add("interface", "the MCU can read the meter", f"digit or polarity outputs that don't reach it separately: {short(bits)}")
        if rest := [n for n in lost if n not in READING]:
            add("interface", "the MCU can read the meter", f"status outputs that don't reach it separately: {short(rest)}", other)
        commands = {n: any(s[0] == "gpio" or s[0] == "command" and s[1] in writable for s in c.sources(node(c.dsub, n)))
                    for n in (38, *range(39, 51))}
        idle = [n for n, driven in commands.items() if not driven and n not in TRIGGER]
        if idle:
            add("interface", "the MCU can set the meter", f"command pins it can't drive: {short(idle)}", fatal if len(idle) > 2 else other)
        if not any(commands[n] for n in TRIGGER):
            add("interface", "the MCU can start a measurement", "it can't drive pin 39 or pin 40")
    elif lost:
        add("interface", "the MCU can read the meter", f"couldn't follow outputs {short(lost)}, because of parts this script doesn't know", other)
    if causes:
        add("interface", "serial chain", "; ".join(causes[:6]), fatal if known else other)
    for ref, part in c.optos.items():
        for led in part["channels"].values():
            if any(node(ref, pin) is not None and len(c.at[node(ref, pin)]) > 1 for pin in led) and (fault := c.opto_fault(ref, led)):
                add("interface", "isolators", fault, other)
    return {"fatal": fatal, "other": other, "not_checked": sorted(set(c.unknown)) + (["solder mask"] if no_mask else [])}


def from_meter(c, node) -> bool:
    """Is this input wired to a meter output, directly or through a resistor?"""
    return node is not None and any(what[0] == "meter" for n in (node, *(o for o, _, _ in c.links[node] if not c.level_of_rail(o)))
                                    for what in c.driver.get(n, []))


def short(numbers):
    return ", ".join(map(str, numbers[:8])) + (f" and {len(numbers) - 8} more" if len(numbers) > 8 else "")


def capped(result: dict, review: str, value: float | None) -> float | None:
    hit = any(f["review"] in (review, "both") for f in result["fatal"])
    return value if value is None else min(value, CAP) if hit else value


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("path", type=Path, help="job folder, or one output folder")
    args = parser.parse_args()
    if (args.path / "design.json").is_file():
        print(json.dumps(check(args.path), indent=2))
        return
    trials = sorted(t.parent for t in args.path.glob("*/result.json") if (t.parent / "artifacts/app/output/design.json").is_file())
    if not trials:
        sys.exit(f"no finished boards in {args.path}")
    for trial in trials:
        try:
            result = check(trial / "artifacts/app/output")
        except Exception as exc:  # an unreadable board shouldn't stop the others
            (trial / "electrical.json").unlink(missing_ok=True)  # an earlier result may no longer hold
            print(f"{trial.name}: NOT CHECKED, {type(exc).__name__}: {exc}")
            continue
        scores = {}
        for review in REVIEWS:
            path = trial / f"review-{review}.json"
            before = json.loads(path.read_text(encoding="utf-8"))["score"] if path.is_file() else None
            scores[review] = {"before": before, "after": capped(result, review, before)}
        result |= {"cap": CAP, "scores": scores}
        (trial / "electrical.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
        shown = ", ".join(f"{k} {v['before']:.0%} -> {v['after']:.0%}" for k, v in scores.items() if v["before"] is not None)
        print(f"{trial.name}: {len(result['fatal'])} fatal faults. {shown}")
        for kind in ("fatal", "other"):
            for f in result[kind]:
                print(f"  {kind}: {f['check']}: {f['detail']}")
        if result["not_checked"]:
            print(f"  not checked: {', '.join(result['not_checked'])}")


if __name__ == "__main__":
    main()
