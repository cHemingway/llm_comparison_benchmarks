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
import math
import re
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TESTS = next(HERE.glob("solartron/tests"), None) or next(ROOT.glob("variants/solartron/*/tests"))
sys.path.insert(0, str(TESTS))

import score  # noqa: E402
from copper import Board, GerberFile, flatten  # noqa: E402
from shapely.geometry import Point  # noqa: E402

CAP = 0.5  # what a fatal fault limits a review to. An AoA board with one fails outright instead
REVIEWS = ("guide", "interface")
MIN_GAP = 0.05  # mm between tracks: well under what ordinary board makers can etch
LED_MA = 0.3  # far below what any isolator here needs to switch
TRIGGER = (39, 40)
SUPPLY_PINS = (1, 11, 20, 30, 38, 44, 45, 49, 53, 54, 6, 23, 39)  # 3.3 V, then the 1.1 V core
MIN_DECOUPLING = 4  # capacitors by the MCU. Raspberry Pi's guide has 11, and the saved boards have 8 to 15
DECOUPLING_REACH = 10  # mm from a supply pin
CRYSTALS = {"ABM8-272": 10e-12, "X322512MSB4SI": 20e-12}  # load capacitance each is made for
STRAY = 3e-12  # Raspberry Pi's figure for the tracks and pins
MAX_LOAD = 3  # times the crystal's own figure. The gain it needs goes up with about the square of the load
METER_HIGH = 2.4  # V, the lowest high that the multimeter's manual promises
READING = range(1, 28)  # digits and polarity: without any of these the reading is wrong

# Pinouts, by a pattern in the BOM's value and part number.
GATE6 = {"vcc": "14", "gnd": ["7"], "gates": {"2": "1", "4": "3", "6": "5", "8": "9", "10": "11", "12": "13"}}
LOGIC = [  # gates: output pin -> input pin
    (r"(HCT?|LV|LVC|AHCT?|AC|ACT)\d?G?(04|06|07|14|17|34)(?!\d)", GATE6),
    (r"(HCT?|LV|LVC|AHCT?|AC|ACT)125", {"vcc": "14", "gnd": ["7"], "gates": {"3": "2", "6": "5", "8": "9", "11": "12"},
                                        "enable": {"3": "1", "6": "4", "8": "10", "11": "13"}}),
]
SINGLE_GATE = {"vcc": "5", "gnd": ["3"], "gates": {"4": "2"}}
REGISTER_IN = {"vcc": "16", "gnd": ["8"], "clock": "2", "inhibit": "15", "latch": "1", "serial": "10", "out": ["9", "7"],
               "data": ["11", "12", "13", "14", "3", "4", "5", "6"]}
REGISTERS_OUT = [
    (r"TPIC6B595", {"vcc": "2", "gnd": ["10", "11", "19"], "clock": "13", "latch": "12", "enable": "9", "clear": "8",
                    "serial": "3", "out": ["18"], "data": ["4", "5", "6", "7", "14", "15", "16", "17"]}),
    (r"TPIC6C595", {"vcc": "1", "gnd": ["16"], "clock": "15", "latch": "10", "enable": "8", "clear": "7",
                    "serial": "2", "out": ["9"], "data": ["3", "4", "5", "6", "11", "12", "13", "14"]}),
    (r"(HCT?|LV|LVC|AHCT?)595", {"vcc": "16", "gnd": ["8"], "clock": "11", "latch": "12", "enable": "13", "clear": "10",
                                 "serial": "14", "out": ["9"], "data": ["15", "1", "2", "3", "4", "5", "6", "7"]}),
]
OPTOS = [  # channels: output pin -> (LED anode, LED cathode)
    (r"TLP236[12]", {"vcc": "6", "gnd": ["4"], "channels": {"5": ("1", "3")}}),
    (r"HCPL-?[0-9]63[01]", {"vcc": "8", "gnd": ["5"], "channels": {"7": ("1", "2"), "6": ("4", "3")}}),
]
CONVERTERS = [  # isolated: +in, -in, +out, -out, volts out
    (r"I[BF]0505L?S", ("1", "2", "6", "4", 5.0)),
    (r"(?<![IF])B0505S", ("2", "1", "4", "3", 5.0)),
    (r"(?<![IF])B0509S", ("2", "1", "4", "3", 9.0)),
    (r"F0512S", ("1", "2", "7", "5", 12.0)),
    (r"TMR ?1-0511", ("2", "1", "4", "6", 5.0)),
]
SOT25 = ("1", "2", "5", "3")  # in, ground, out, enable
REGULATORS = [  # pins, and volts as a number or as a pattern that finds them
    (r"AP2112K", SOT25, r"AP2112K[-_](\d)[._](\d)"),
    (r"ME6211C", SOT25, r"ME6211C(\d)(\d)"),
    (r"TLV7[35]\d\d\d", SOT25, r"TLV7[35]\d(\d)(\d)"),
    (r"LTP3311", SOT25, r"LTP33(\d)(\d)"),
    (r"HT75\d\d", ("2", "1", "3", None), r"HT75(\d)(\d)"),
    (r"78L05", ("3", "2", "1", None), 5.0),
    (r"78M05", ("1", "2", "3", None), 5.0),
]
SWITCHES = [(r"TPS22919", ("1", "2", "6", "3"))]  # load switches: in, ground, out, enable
FETS = r"AO340[01]"  # gate 1, source 2, drain 3
USB_ESD = [(r"USBLC6-2", (("1", "6"), ("3", "4")))]


def find(table, text):
    return next((row[1] if len(row) == 2 else row[1:] for row in table if re.search(row[0], text, re.IGNORECASE)), None)


def ohms(text: str) -> float | None:
    """Resistance from a value such as 4k7, 27R, 4x 100k or 470, or from a part number such as 4D03WGJ0103T5E."""
    if m := re.search(r"(?:W[A-Z]*[FJ]|^4D03\w*?J)0?(\d{2,3})(\d)T", text):
        return int(m[1]) * 10.0 ** int(m[2])
    value = re.sub(r"^\d+\s*x\s*", "", text.strip().split(" ")[0] if not re.match(r"^\d+x ", text.strip()) else text.strip()[2:].strip())
    if m := re.match(r"^(\d+(?:\.\d+)?)([RrkKM]?)(\d*)", value):
        number = float(f"{m[1]}.{m[3]}" if m[3] and m[2] else m[1])
        return number * {"k": 1e3, "K": 1e3, "M": 1e6}.get(m[2], 1)
    return None


def farads(text: str) -> float | None:
    """Capacitance from a value such as 100n, 4u7, 4.7uF or 15 pF."""
    if m := re.match(r"\s*(\d+(?:\.\d+)?)\s*([pnuµμ])(\d*)", text, re.IGNORECASE):
        number = float(f"{m[1]}.{m[3]}") if m[3] else float(m[1])
        return number * {"p": 1e-12, "n": 1e-9}.get(m[2].lower(), 1e-6)
    return None


def high_needed(text: str, volts: float) -> float | None:
    """The input voltage a logic chip promises to read as high: 0.7 of its supply for plain CMOS, 2 V for TTL levels."""
    if m := re.search(r"74(HCT|AHCT|ACT|HC|AHC|AC|LVC|LV)(?!\dT)\d", text, re.IGNORECASE):
        return 2.0 if m[1].upper().endswith("CT") else 0.7 * volts
    return None


class Circuit:
    """The board as parts joined by pieces of copper. A node is a piece's number."""

    def __init__(self, output: Path):
        self.design, self.pads, bom = score.read_design(output)
        self.board = Board(output / "gerbers.zip")
        self.mcu, self.dsub, self.usb = (self.design[k] for k in ("mcu", "dsub", "usb"))
        self.isolators = set(self.design.get("isolators") or [])
        self.text, self.value = collections.defaultdict(str), {}
        for row in bom:
            for ref in re.split(r"[,; ]+", row.get("ref", "")):
                self.text[ref] = f"{row.get('value', '')} {row.get('mpn', '')}"  # not the footprint: it can name another part
                self.value[ref] = row.get("value") or row.get("mpn", "")
        # Pads of one pin are one piece of metal, so they join the copper they sit on.
        self.parent: dict = {}
        self.pins: dict[str, dict[str, object]] = collections.defaultdict(dict)
        self.name: dict = {}
        for number, pad in enumerate(self.pads):
            node = self.board.group_at(pad["x"], pad["y"], pad["side"])
            node = f"loose{number}" if node is None else node
            first = self.pins[pad["ref"]].setdefault(pad["pin"], node)
            if self.root(first) != self.root(node):
                self.parent[self.root(node)] = self.root(first)
            self.name.setdefault(node, pad["net"] or f"{pad['ref']}.{pad['pin']}")
        for pins in self.pins.values():
            for pin in pins:
                pins[pin] = self.root(pins[pin])
        self.at = collections.defaultdict(list)
        for ref, pins in self.pins.items():
            for pin, node in pins.items():
                self.at[node].append((ref, pin))
        self.links = collections.defaultdict(list)  # node -> (other node, ohms, ref)
        for ref, pins in self.pins.items():
            for a, b, r in self.passive(ref, pins):
                if a in pins and b in pins:
                    self.links[pins[a]].append((pins[b], r, ref))
                    self.links[pins[b]].append((pins[a], r, ref))
        self.usb_ground, self.meter_ground = self.node(self.usb, "4"), self.node(self.dsub, "37")
        self.kinds()
        self.power()

    def root(self, node):
        while self.parent.get(node, node) != node:
            node = self.parent[node]
        return node

    def node(self, ref, pin):
        return self.pins.get(ref, {}).get(str(pin))

    def passive(self, ref, pins):
        if ref.startswith("RN"):
            return [(str(n), str(9 - n), ohms(self.value.get(ref, ""))) for n in range(1, 5)]
        if re.match(r"R\d", ref):
            return [("1", "2", ohms(self.value.get(ref, "")))]
        if re.match(r"(FB|F|L)\d", ref):
            return [("1", "2", 0.0)]
        return []

    def kinds(self):
        self.reg_in, self.reg_out, self.optos, self.gates, self.unknown = {}, {}, {}, {}, []
        for ref in self.pins:
            text = self.text[ref]
            if re.search(r"(HCT?|LV|LVC|AHCT?)165", text):
                self.reg_in[ref] = REGISTER_IN
            elif found := find(REGISTERS_OUT, text):
                self.reg_out[ref] = found
            elif found := find(OPTOS, text):
                self.optos[ref] = found
            elif re.search(r"1G(04|06|07|14|17|34)", text):
                self.gates[ref] = SINGLE_GATE
            elif found := find(LOGIC, text):
                self.gates[ref] = found
            elif not (find(CONVERTERS, text) or find(REGULATORS, text) or find(SWITCHES, text) or find(USB_ESD, text)
                      or re.search(FETS, text) or ref in (self.mcu, self.dsub, self.usb)
                      or not re.match(r"(U|Q|IC|PS|OK|OC|T)\d", ref)):
                self.unknown.append(ref)
        self.driver = {}  # node -> what drives it
        for ref, part in self.gates.items():
            for out, into in part["gates"].items():
                self.drive(ref, out, ("gate", ref, into))
        for ref, part in self.optos.items():
            for out, led in part["channels"].items():
                self.drive(ref, out, ("opto", ref, led))
        for ref, part in {**self.reg_in, **self.reg_out}.items():
            for pin in part["out"]:
                self.drive(ref, pin, ("register", ref))
        for ref, part in self.reg_out.items():
            for pin in part["data"]:
                self.drive(ref, pin, ("command", ref, pin))
        for ref in self.pins:
            if re.search(FETS, self.text[ref]):
                self.drive(ref, "3", ("gate", ref, "1"))
        for pin in range(1, 37):
            self.drive(self.dsub, str(pin), ("meter", pin))

    def drive(self, ref, pin, what):
        if (node := self.node(ref, pin)) is not None:
            self.driver.setdefault(node, []).append(what)

    # Power
    def power(self):
        """Every supply node, with its voltage, by following the current from the USB socket."""
        self.volts, self.source_of = {}, {}
        start = self.node(self.usb, "1")
        queue = [(start, 5.0, self.usb)] if start is not None else []
        grounds = {self.usb_ground, self.meter_ground}
        while queue:
            node, volts, ref = queue.pop()
            if node is None or node in self.volts or node in grounds:
                continue
            self.volts[node], self.source_of[node] = volts, ref
            queue += [(other, volts, ref) for other, r, _ in self.links[node] if r is not None and r < 1]
            for part, pin in self.at[node]:
                text = self.text[part]
                if found := find(CONVERTERS, text):
                    plus, minus, out, back, made = found
                    if pin == plus and self.node(part, minus) == self.usb_ground and self.node(part, back) == self.meter_ground:
                        queue.append((self.node(part, out), made, part))
                elif found := find(REGULATORS, text):
                    (into, ground, out, enable), rule = found
                    if isinstance(rule, str):
                        m = re.search(rule, text)
                        made = float(f"{m[1]}.{m[2]}") if m else None
                    else:
                        made = rule
                    if pin == into and self.node(part, ground) in grounds:
                        if made is None:
                            self.unknown.append(part)
                        elif made < volts:
                            queue.append((self.node(part, out), made, part))
                elif found := find(SWITCHES, text):
                    into, ground, out, _ = found
                    if pin == into and self.node(part, ground) == self.usb_ground:
                        queue.append((self.node(part, out), volts, part))

    def powered(self, ref, part):
        """What is wrong with a chip's supply pins, if anything."""
        vcc, grounds = self.node(ref, part["vcc"]), {self.node(ref, g) for g in part["gnd"]}
        if vcc not in self.volts:
            return f"{ref} has no supply on pin {part['vcc']}"
        if len(grounds) > 1 or not grounds <= {self.usb_ground, self.meter_ground} - {None}:
            return f"{ref}'s ground pins {', '.join(part['gnd'])} aren't on the USB or meter ground"
        return None

    # Signals
    def level(self, node) -> str | None:
        """high or low if the node is fixed there, directly or by a pull resistor. None if something drives it."""
        if node in self.volts:
            return "high"
        if node in (self.usb_ground, self.meter_ground):
            return "low"
        if self.driven(node):
            return None
        pulls = {self.level_of_rail(other) for other, _, _ in self.links[node]} - {None}
        return pulls.pop() if len(pulls) == 1 else None

    def driven(self, node) -> bool:
        return node in self.driver or any(ref == self.mcu and is_gpio(pin) for ref, pin in self.at[node])

    def level_of_rail(self, node):
        return "high" if node in self.volts else "low" if node in (self.usb_ground, self.meter_ground) else None

    def sources(self, node, seen=None) -> set[tuple]:
        """What sets this node: MCU pins, meter pins or registers, back through gates, isolators and resistors."""
        seen = set() if seen is None else seen
        if node is None or node in seen or self.level_of_rail(node):
            return set()
        seen.add(node)
        found = {("gpio", pin) for ref, pin in self.at[node] if ref == self.mcu and is_gpio(pin)}
        for what in self.driver.get(node, []):
            if what[0] == "gate":
                part = self.gates.get(what[1])
                if part and self.powered(what[1], part):
                    continue
                if part and (enable := part.get("enable")):
                    pin = next(o for o, i in part["gates"].items() if i == what[2])
                    if self.level(self.node(what[1], enable[pin])) == "high":
                        continue
                found |= self.sources(self.node(what[1], what[2]), seen)
            elif what[0] == "opto":
                if not self.opto_fault(what[1], what[2]):
                    for pin in what[2]:
                        found |= self.sources(self.node(what[1], pin), seen)
            else:
                found.add(what)
        # An MCU pin on the far side of a resistor counts, but this node's own driver wins.
        if not found:
            for other, r, _ in self.links[node]:
                found |= self.sources(other, seen)
        return found

    def opto_fault(self, ref, led) -> str | None:
        part = self.optos[ref]
        if fault := self.powered(ref, part):
            return fault
        ends = [self.node(ref, pin) for pin in led]
        if None in ends or any(len(self.at[e]) < 2 for e in ends):
            return f"{ref}'s LED isn't connected at both ends"
        rails = [self.level_of_rail(e) or next((self.level_of_rail(o) for o, _, _ in self.links[e] if self.level_of_rail(o)
                 and not self.driven(e)), None) for e in ends]
        if rails[0] == "low" or rails[1] == "high":
            return f"{ref}'s LED is the wrong way round"
        in_series = [r for e in ends if not self.level_of_rail(e) for _, r, _ in self.links[e] if r]
        if in_series and (current := (5.0 - 1.4) / min(in_series) * 1000) < LED_MA:
            return f"{ref}'s LED gets at most {current:.2f} mA through {min(in_series):g} ohm"
        return None


def is_gpio(pin: str) -> bool:
    n = int(pin) if pin.isdigit() else 0
    return n in {2, 3, 4, 5, 7, 8, 9, 10, *range(12, 20), 27, 28, 29, *range(31, 38), 40, 41, 42, 43}


def check(output: Path, checks: dict | None = None) -> dict:
    """{"fatal": [{review, check, detail}], "other": [...], "not_checked": [refs]}"""
    fatal, other = [], []

    def add(review, name, detail, where=fatal):
        where.append({"review": review, "check": name, "detail": detail})

    c = Circuit(output)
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
    if close := too_close(c.board, set(c.name)):
        add("both", "copper can be made", close)
    covered, no_mask = mask_covers(output, c)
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

    # MCU power
    ground = node(c.mcu, 61)
    if ground is None or ground != c.usb_ground or node(c.mcu, 47) != ground:
        add("guide", "MCU power", "the MCU's ground pins 47 and 61 aren't both on the USB ground")
    supply = {}
    for pin in (1, 11, 20, 30, 38, 44, 45, 49, 53, 54):
        supply[pin] = volts.get(node(c.mcu, pin))
    analogue = node(c.mcu, 46)
    supply[46] = volts.get(analogue) or next((volts[o] for o, r, _ in c.links[analogue] if o in volts and (r or 0) <= 100), None)
    if dead := [p for p, v in supply.items() if v is None]:
        add("guide", "MCU power", f"no supply reaches MCU pins {dead}")
    if wrong := {p: v for p, v in supply.items() if v is not None and not 3.0 <= v <= 3.63}:
        add("guide", "MCU power", f"MCU supply pins at the wrong voltage: {wrong}")
    core = {node(c.mcu, p) for p in (6, 23, 39)}
    if len(core) != 1 or None in core:
        add("guide", "MCU core supply", "the DVDD pins 6, 23 and 39 aren't joined")
    else:
        rail = core.pop()
        coil = node(c.mcu, 48)
        own = any(o == rail and ref.startswith("L") for o, _, ref in c.links[coil]) if coil is not None else False
        if own:
            if node(c.mcu, 50) != rail:
                add("guide", "MCU core supply", "the regulator's feedback, pin 50, isn't on the core supply")
        elif rail not in volts:
            add("guide", "MCU core supply", "nothing makes the 1.1 V core supply")
        elif not 1.05 <= volts[rail] <= 1.21:
            add("guide", "MCU core supply", f"the core supply is {volts[rail]:g} V, not 1.1 V")
    if (run := node(c.mcu, 26)) is not None and run == c.usb_ground:
        add("guide", "MCU can run", "RUN is tied to ground, so the MCU stays in reset")

    near = decoupling(c)
    if len(near) < MIN_DECOUPLING:
        add("guide", "MCU decoupling", f"{len(near)} capacitors within {DECOUPLING_REACH} mm of the MCU's supply pins"
            + (f" ({', '.join(near)})" if near else "") + ", where the guide has 11")

    # Crystal
    xin, xout = node(c.mcu, 21), node(c.mcu, 22)
    crystals = {ref for ref in c.pins if re.match(r"[XY]\d", ref)}
    near_in = {ref for ref, _ in c.at[xin]} & crystals
    near_out = {ref for n in {xout, *(o for o, _, _ in c.links[xout])} - set(volts) - {c.usb_ground} for ref, _ in c.at[n]} & crystals
    if crystals and not near_in & near_out:
        add("guide", "crystal", "no crystal is connected to both XIN and XOUT")
    for ref in sorted(near_in & near_out):
        text = c.text[ref]
        rated = next((v for name, v in CRYSTALS.items() if name in text.upper()), None)
        if (speeds := {float(f) for f in re.findall(r"(\d+(?:\.\d+)?)\s*MHz", text, re.IGNORECASE)}) and 12 not in speeds:
            add("guide", "crystal", f"{ref} is {min(speeds):g} MHz. The chip's USB loader takes it to be 12 MHz, so a new board can't load firmware over USB")
        elif not speeds and not rated:
            add("guide", "crystal", f"the BOM doesn't give {ref}'s frequency: {text}", other)
        if not rated:  # 20 pF is about the most that crystals like this are made for
            rated = farads(m[0]) if (m := re.search(r"\b\d+(\.\d+)?\s*pF", text, re.IGNORECASE)) else 20e-12
        ends = {n for n in c.pins[ref].values() if n != c.usb_ground}
        sides = [sum(farads(c.value[r]) or 0 for r, _ in c.at[n] if re.match(r"C\d", r) and c.usb_ground in c.pins[r].values()) for n in ends]
        if len(sides) == 2 and all(sides) and (load := sides[0] * sides[1] / sum(sides) + STRAY) > MAX_LOAD * rated:
            add("guide", "crystal", f"{ref}'s capacitors load it with {load * 1e12:.0f} pF, and it is made for {rated * 1e12:.0f} pF, so it can't be relied on to start")

    # USB data
    for name, pin, good, bad in (("D-", 51, "2", "3"), ("D+", 52, "3", "2")):
        reached, queue = set(), [node(c.mcu, pin)]
        while queue:
            n = queue.pop()
            if n is None or n in reached or c.level_of_rail(n):
                continue
            reached.add(n)
            queue += [o for o, r, _ in c.links[n] if r is None or r <= 100]
            for ref, p in c.at[n]:
                for pair in find(USB_ESD, c.text[ref]) or ():
                    if p in pair:
                        queue += [c.node(ref, q) for q in pair]
        if node(c.usb, bad) in reached:
            add("guide", "USB data", f"the MCU's USB {name} reaches pin {bad} of the USB socket, not pin {good}")
        elif node(c.usb, good) not in reached:
            add("guide", "USB data", f"the MCU's USB {name} doesn't reach the USB socket")

    # Isolation: only a part that isolates may bridge the two sides, whatever design.json says
    real = {r for r in c.isolators if r in c.optos or find(CONVERTERS, c.text[r]) or r in c.unknown
            or re.match(r"C\d", r) or re.search(r"capacitor|isolat|TLP|HCPL|ISO\d|ADUM|SI86", c.text[r], re.IGNORECASE)}
    bridging = sorted(c.isolators - real)
    both = across(c, real)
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
    for ref, part in registers.items():
        problems = [p for p in [c.powered(ref, part)] if p]
        if not problems and node(ref, part["gnd"][0]) != c.meter_ground:
            problems.append(f"{ref}'s ground isn't the meter's ground, pin 37")
        clock, latch, serial = (c.sources(node(ref, part[k])) for k in ("clock", "latch", "serial"))
        if ref in c.reg_in:
            inhibit = node(ref, part["inhibit"])
            if not gpio(clock):
                clock, inhibit = c.sources(inhibit), node(ref, part["clock"])  # the two pins do the same job
            if c.level(inhibit) != "low" and not c.sources(inhibit):
                problems.append(f"{ref}'s clock is permanently disabled, or its enable isn't connected")
        else:
            enable, clear = node(ref, part["enable"]), node(ref, part["clear"])
            if c.level(enable) != "low" and not c.sources(enable):
                problems.append(f"{ref}'s outputs are never enabled")
            if c.level(clear) != "high" and not c.sources(clear):
                problems.append(f"{ref} is held in reset, or its reset isn't connected")
        if not gpio(clock):
            problems.append(f"the MCU can't clock {ref}")
        if not gpio(latch):
            problems.append(f"the MCU can't latch {ref}")
        if gpio(clock) and gpio(clock) == gpio(latch):
            problems.append(f"{ref}'s clock and latch are the same signal")
        if gpio(clock) & gpio(serial):
            problems.append(f"{ref}'s clock and data are the same signal")
        if problems:
            broken[ref] = problems
    readable = follow_back({s[1] for _, pin in mcu_pins(c) for s in c.sources(node(c.mcu, pin)) if s[0] == "register"}, c, broken)
    writable, growing = set(), True
    while growing:
        growing = False
        for ref in set(c.reg_out) - writable - set(broken):
            data = c.sources(node(ref, c.reg_out[ref]["serial"]))
            if gpio(data) or any(s[0] == "register" and s[1] in writable for s in data):
                writable.add(ref)
                growing = True

    heard = collections.defaultdict(set)  # register input -> meter pins
    for ref in readable:
        for pin in c.reg_in[ref]["data"]:
            heard[(ref, pin)] = {s[1] for s in c.sources(node(ref, pin)) if s[0] == "meter"}
    for _, pin in mcu_pins(c):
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


def decoupling(c) -> list[str]:
    """Capacitors of 10 nF or more from the MCU's supply pins to ground, close to one of those pins."""
    at = collections.defaultdict(list)
    for p in c.pads:
        at[(p["ref"], p["pin"])].append((p["x"], p["y"]))
    found = set()
    for pin in map(str, SUPPLY_PINS):
        for ref, side in c.at[c.node(c.mcu, pin)] if c.node(c.mcu, pin) is not None else ():
            if re.match(r"C\d", ref) and c.usb_ground in c.pins[ref].values() and (farads(c.value.get(ref, "")) or 1) >= 10e-9 \
                    and min(math.dist(a, b) for a in at[(c.mcu, pin)] for b in at[(ref, side)]) <= DECOUPLING_REACH:
                found.add(ref)
    return sorted(found)


def from_meter(c, node) -> bool:
    """Is this input wired to a meter output, directly or through a resistor?"""
    return node is not None and any(what[0] == "meter" for n in (node, *(o for o, _, _ in c.links[node] if not c.level_of_rail(o)))
                                    for what in c.driver.get(n, []))


def gpio(found):
    return {s for s in found if s[0] == "gpio"}


def mcu_pins(c):
    return [(c.mcu, pin) for pin in c.pins[c.mcu] if is_gpio(pin)]


def follow_back(first, c, broken):
    """Input registers whose data gets to the MCU: the ones feeding it, and those feeding them."""
    good, queue = set(), [r for r in first if r in c.reg_in]
    while queue:
        ref = queue.pop()
        if ref in good or ref in broken:
            continue
        good.add(ref)
        queue += [s[1] for s in c.sources(c.node(ref, c.reg_in[ref]["serial"])) if s[0] == "register" and s[1] in c.reg_in]
    return good


def short(numbers):
    return ", ".join(map(str, numbers[:8])) + (f" and {len(numbers) - 8} more" if len(numbers) > 8 else "")


def across(c, isolators) -> bool:
    """Can the USB side be reached from the meter side without going through an isolating part?"""
    seen, queue = set(), [n for n in c.pins[c.dsub].values()]
    while queue:
        n = queue.pop()
        if n in seen:
            continue
        seen.add(n)
        for ref, _ in c.at[n]:
            if ref not in isolators:
                queue += [m for m in c.pins[ref].values() if m not in seen]
    return bool(seen & set(c.pins[c.usb].values()))


def too_close(board, used: set) -> str | None:
    """Two pieces of copper with pads on them that nearly touch. Stray slivers with no pad don't matter."""
    shapes = [p for _, p in board.nodes]
    if not shapes:
        return None
    left, right = board.tree.query(shapes, predicate="dwithin", distance=MIN_GAP)
    for i, j in zip(left, right):
        (a, p), (b, q) = board.nodes[i], board.nodes[j]
        if i < j and a == b and board.group[i] != board.group[j] and {board.group[i], board.group[j]} <= used:
            at = p.intersection(q.buffer(MIN_GAP + 0.001)).representative_point()
            return f"separate pieces of {a} copper only {p.distance(q):.3f} mm apart near ({at.x:.1f}, {at.y:.1f})"
    return None


def mask_covers(output: Path, c) -> tuple[list[str], bool]:
    """Pads of the MCU and the two connectors that the solder mask covers, and whether a mask file was missing."""
    openings = {}
    with zipfile.ZipFile(output / "gerbers.zip") as z:
        for info in z.infolist():
            low = Path(info.filename).name.lower()
            text = "" if info.is_dir() else z.read(info).decode("utf-8", "replace")
            function = re.search(r"TF\.FileFunction,Soldermask,(Top|Bot)", text)
            side = function[1].lower() if function else "top" if re.search(r"f[_.]mask|\.gts$", low) else "bot" if re.search(r"b[_.]mask|\.gbs$", low) else None
            if side:
                openings["top" if side == "top" else "bottom"] = flatten(GerberFile.from_string(text))
    covered = []
    for pad in c.pads:
        sides = [s for s in (("top", "bottom") if pad["side"] == "through" else (pad["side"],)) if s in openings]
        if pad["ref"] in (c.mcu, c.dsub, c.usb) and sides and not any(openings[s].distance(Point(pad["x"], pad["y"])) < 0.05 for s in sides):
            covered.append(f"{pad['ref']}.{pad['pin']}")
    return covered, len(openings) < 2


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
