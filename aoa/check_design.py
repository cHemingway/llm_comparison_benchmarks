# /// script
# requires-python = ">=3.11"
# dependencies = ["gerbonara==1.6.3", "shapely==2.1.2"]
# ///
"""Answer the review items that the design files can settle, without a reviewer.

    uv run aoa/check_design.py <output folder> [--json answers.json] [--skip wifi_link,vna_link]

It reads netlist.csv, bom.csv, design.json, gerbers.zip and, if there is one, array.json. The limits come from the
checklists, so changing a number there changes both the rule that reviewers read and the check made here. An item that
needs a datasheet or a judgement is left for the reviewers, with what was measured. --skip is for boards made to another
brief: those items, or a whole checklist, are answered n/a.
"""

import argparse
import collections
import csv
import heapq
import json
import math
import re
import sys
import zipfile
from pathlib import Path

from shapely.geometry import LineString, MultiPoint, Point, box
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
TESTS = next((p for p in (HERE / "receiver" / "tests", HERE.parent / "circuitgen" / "solartron" / "tests") if (p / "copper.py").is_file()), None)
sys.path[:0] = [str(HERE), str(TESTS)]

from review_score import load  # noqa: E402

KINDS = ("nrf5340", "system")
LEFT = "left"  # for the reviewers

# nRF5340 pins by name: aQFN94 (QKAA) first, then WLCSP (CLAA and CMAA).
VDD = "A19 B8 B28 C1 E31 L1 N31 U1 AC1 AG1 AJ31 AL3 AL7 AL11 AL17 AL25".split()
AQFN = {"VDDH": "E1", "VBUS": "A5", "DECUSB": "B6", "DECN": "A23", "DECA": "A13", "DECD": "A15", "DECR": "A27", "DECRF": "G31",
        "DCC": "A21", "DCCD": "B10", "DCCH": "J1", "D+": "B2", "D-": "B4", "XC1": "C31", "XC2": "B30", "XL1": "N1", "XL2": "R1",
        "ANT": "L31", "SWDCLK": "W31", "SWDIO": "AA31", "RESET": "AC31"}
AQFN_GPIO = ("N1 R1 W1 AA1 V2 Y2 AB2 AD2 AH2 AJ1 AK2 AK4 AK6 AL5 AK8 AK10 AL9 AK12 AK14 AL13 AK16 AL15 AK18 AK20 AL27 AK28 AL29 AK30 "
             "AE31 U31 B24 B22 M2 P2 AE1 AF2 AL19 AK22 AL21 AK24 AL23 AK26 R31 B20 B18 A17 B16 B14").split()
TO_GROUND = "A25 B12 B26 G1 H2 J31".split()
DIE_PAD = ("104", "VSS_PAD", "EP", "95", "99", "0")
DEC_VALUES = {"DECN": 100e-9, "DECA": 1e-6, "DECD": 1e-6, "DECR": 1e-6, "DECRF": 2.2e-9, "DECUSB": 4.7e-6}
# ESP32-C3 modules, from Espressif's datasheets.
MODULES = {
    "wroom02": {"3V3": "1", "EN": "2", "IO4": "3", "IO5": "4", "IO6": "5", "IO7": "6", "IO8": "7", "IO9": "8", "IO10": "10", "RXD": "11",
                "TXD": "12", "IO18": "13", "IO19": "14", "IO3": "15", "IO2": "16", "IO1": "17", "IO0": "18"},
    "mini1": {"3V3": "3", "IO2": "5", "IO3": "6", "EN": "8", "IO0": "12", "IO1": "13", "IO10": "16", "IO4": "18", "IO5": "19", "IO6": "20",
              "IO7": "21", "IO8": "22", "IO9": "23", "IO18": "26", "IO19": "27", "RXD": "30", "TXD": "31"},
}
SCALE = {"p": 1e-12, "n": 1e-9, "u": 1e-6, "m": 1e-3, "": 1.0, "r": 1.0, "k": 1e3, "meg": 1e6}
GROUND = re.compile(r"^/?(.*/)?(P|A|D)?GND\w*$|^VSS$", re.IGNORECASE)


def number(text: str, kind: str) -> float | None:
    """'2R2', '4.7uF', '100 nF', '5.1k', '0R' in farads, henries or ohms."""
    text = text.replace("µ", "u").replace("μ", "u").replace("Ω", "R").replace("ohm", "R").strip()
    unit = {"C": "F", "L": "H", "R": "R"}[kind]
    if match := re.match(r"(\d+)([pnumkKRrM])(\d+)", text):
        value, prefix = float(f"{match[1]}.{match[3]}"), match[2]
    elif match := re.match(rf"(\d+(?:\.\d+)?)\s*([pnumkKRrM]{'?' if kind == 'R' else ''})\s*{unit}?(?![A-Za-z0-9])", text):
        value, prefix = float(match[1]), match[2]
    else:
        return None
    return value * (1e6 if prefix == "M" else SCALE[prefix.lower() if prefix in "KRr" else prefix])


def pin_names(pin: str) -> list[str]:
    """A USB connector pad such as A4B9 or A1B12 is two contacts."""
    return re.findall(r"[AB]\d{1,2}", pin.upper()) or [pin]


class Design:
    def __init__(self, pads: list[dict], bom: dict[str, dict], roles: dict, board=None, array: dict | None = None):
        self.pads, self.bom, self.roles, self.board, self.array = pads, bom, roles, board, array or {}
        self.of, self.on = collections.defaultdict(dict), collections.defaultdict(list)
        self.at = collections.defaultdict(list)
        for pad in pads:
            self.of[pad["ref"]].setdefault(pad["pin"], pad["net"])
            self.at[pad["ref"], pad["pin"]].append(pad)
            if pad["net"]:
                self.on[pad["net"]].append(pad)
        grounds = [n for n in self.on if GROUND.match(n)]
        self.ground = max(grounds, key=lambda n: len(self.on[n]), default="")
        self.mcu, self.wifi, self.usb = (roles.get(k) for k in ("mcu", "wifi", "usb"))
        self.switches = set(roles.get("switches", []))
        self._pieces = {}

    # parts
    def text(self, ref: str) -> str:
        return " ".join(str(v) for v in self.bom.get(ref, {}).values() if v)

    def fitted(self, ref: str) -> bool:
        return ref in self.bom

    def kind(self, ref: str) -> str:
        return re.match(r"[A-Za-z]*", ref)[0].upper()

    def value(self, ref: str) -> float | None:
        return number(self.bom.get(ref, {}).get("value", ""), self.kind(ref)[0]) if self.kind(ref) in ("C", "R", "L") else None

    def across(self, net: str, kinds: str = "C R L FB", fitted: bool = True) -> list[tuple[str, str]]:
        """Two-pin parts on a net, with the net at their other end. fitted=False also gives empty places."""
        found = {}
        for pad in self.on.get(net, []):
            nets = list(self.of[pad["ref"]].values())
            if self.kind(pad["ref"]) in kinds.split() and len(nets) == 2 and (self.fitted(pad["ref"]) or not fitted):
                found[pad["ref"]] = nets[0] if nets[1] == net else nets[1]
        return sorted(found.items())

    def caps(self, net: str) -> list[str]:
        return [ref for ref, other in self.across(net, "C") if other == self.ground]

    def farads(self, net: str) -> dict[str, float]:
        return {ref: v for ref in self.caps(net) if (v := self.value(ref))}

    def ends(self, net: str, other_than: str = "") -> set[str]:
        return {p["ref"] for p in self.on.get(net, [])} - {other_than}

    def volts(self, net: str) -> float | None:
        if re.search(r"VBUS|VUSB|USB_?5V", net, re.IGNORECASE):
            return 5.0
        if match := re.search(r"(\d)V(\d)", net, re.IGNORECASE):
            return float(f"{match[1]}.{match[2]}")
        match = re.search(r"(\d(?:\.\d+)?)V", net, re.IGNORECASE)
        return float(match[1]) if match else None

    # places
    def pad(self, ref: str, net: str) -> dict:
        return next(p for p in self.pads if p["ref"] == ref and p["net"] == net)

    def nearest(self, pads: list[dict], others: list[dict]) -> float:
        return min((math.dist((a["x"], a["y"]), (b["x"], b["y"])) for a in pads for b in others), default=math.inf)

    # copper
    def copper(self, net: str, layer: str):
        """All of a net's copper on a layer."""
        if (net, layer) not in self._pieces:
            groups = {self.board.group_at(p["x"], p["y"], p["side"]) for p in self.on[net]} - {None}
            self._pieces[net, layer] = unary_union([p for (where, p), g in zip(self.board.nodes, self.board.group) if where == layer and g in groups])
        return self._pieces[net, layer]

    def layers(self) -> list[str]:
        inner = sorted((n for n in self.board.copper if n.startswith("inner")), key=lambda n: int(n[5:]))
        return [n for n in ("top", *inner, "bottom") if n in self.board.copper]

    def below(self, side: str) -> list[str]:
        order = self.layers() if side != "bottom" else self.layers()[::-1]
        return order[1:]

    def ground_holes(self) -> list[tuple[float, float]]:
        copper = [self.copper(self.ground, n) for n in self.layers()]
        return [(x, y) for x, y, _ in self.board.holes if any(c.intersects(Point(x, y).buffer(0.35)) for c in copper)]

    def heights(self, side: str) -> dict[str, tuple[float, float]]:
        """How far below the surface each layer is, and the dielectric constant on the way. Layers are matched by
        their order, because Gerber files may call the second one inner1 or inner2."""
        names = iter(self.layers())
        stack = [{"copper": next(names, e["copper"])} if "copper" in e else e for e in self.array.get("stackup", [])]
        found, depth, weighted = {}, 0.0, 0.0
        for entry in stack if side != "bottom" else stack[::-1]:
            if "copper" in entry:
                if depth:
                    found[entry["copper"]] = (depth, weighted / depth)
            else:
                depth += entry["mm"]
                weighted += entry["mm"] * entry["er"]
        return found


def ratio(k: float) -> float:
    """K(k) / K(k'), complete elliptic integrals."""
    def integral(m):
        a, b = 1.0, math.sqrt(max(1 - m * m, 1e-30))
        while abs(a - b) > 1e-12:
            a, b = (a + b) / 2, math.sqrt(a * b)
        return math.pi / (2 * a)
    return integral(k) / integral(math.sqrt(max(1 - k * k, 1e-30)))


def impedance(width: float, gap: float, height: float, er: float) -> float:
    """A track with ground beside and below it: conformal mapping, or Hammerstad's microstrip formula if the side
    ground is too far away to matter. The width allows for 35 um copper."""
    width += 0.035 / math.pi * (1 + math.log(2 * height / 0.035))
    gap = max(gap, 0.02)
    k = width / (width + 2 * gap)
    k3 = math.tanh(math.pi * width / (4 * height)) / math.tanh(math.pi * (width + 2 * gap) / (4 * height))
    q = ratio(k3) / ratio(k)
    effective = (1 + er * q) / (1 + q)
    coplanar = 60 * math.pi / math.sqrt(effective) / (ratio(k) + ratio(k3))
    u = width / height
    effective = (er + 1) / 2 + (er - 1) / 2 / math.sqrt(1 + 12 / u)
    if u >= 1:
        strip = 120 * math.pi / math.sqrt(effective) / (u + 1.393 + 0.667 * math.log(u + 1.444))
    else:
        strip = 60 / math.sqrt(effective) * math.log(8 / u + u / 4)
    return min(coplanar, strip)


CHECKS = {}


def check(item: str):
    def add(function):
        CHECKS[item] = function
        return function
    return add


# ---- nRF5340 ----

def nrf(d: Design, name: str) -> str:
    return d.of[d.mcu].get(AQFN[name], "")


def vdd(d: Design) -> str:
    return collections.Counter(d.of[d.mcu].get(p, "") for p in VDD).most_common(1)[0][0]


@check("supply_mode")
def supply_mode(d, _):
    rail, high = vdd(d), nrf(d, "VDDH")
    loose = [p for p in VDD if d.of[d.mcu].get(p, "") != rail or not rail]
    if loose or not high:
        return "no", f"not on the VDD rail: {', '.join(loose) or 'none'}; VDDH is on {high or 'nothing'}"
    volts = d.volts(high)
    if volts is None:
        return LEFT, f"all VDD pins are joined, but the voltage of {high} can't be read from its name"
    if high == rail:
        return "yes" if 1.7 <= volts <= 3.6 else "no", f"normal voltage mode, VDD and VDDH on {rail}, {volts} V"
    if not 2.5 <= volts <= 5.5:
        return "no", f"VDDH is on {high}, {volts} V"
    chips = [r for r in d.ends(rail, d.mcu) if d.kind(r) in ("U", "IC", "Q", "D")]
    if chips:
        return LEFT, f"high voltage mode: does {', '.join(sorted(chips))} supply {rail} or only use it?"
    return "yes", f"high voltage mode, VDDH on {high}, nothing else drives {rail}"


@check("vregh_load")
def vregh_load(d, _):
    rail = vdd(d)
    if nrf(d, "VDDH") in ("", rail):
        return "n/a", "not in high voltage mode"
    reach = {rail} | {o for _, o in d.across(rail, "R L FB")}
    if d.wifi and any(d.wifi in d.ends(n) for n in reach):
        return "no", f"the ESP32-C3 is on {rail}, the nRF5340's own output"
    chips = sorted({r for r in d.ends(rail, d.mcu) if d.kind(r) in ("U", "IC")})
    return (LEFT, f"on the nRF5340's output: {', '.join(chips)}") if chips else ("yes", f"nothing else is on {rail}")


@check("dec_pins")
def dec_pins(d, lim):
    wrong, off = [], []
    if nrf(d, "DECR") != nrf(d, "DECRF"):
        wrong.append("DECR and DECRF aren't joined")
    supplies = {d.ground, vdd(d), nrf(d, "VDDH"), nrf(d, "VBUS")}
    allowed = {nrf(d, "DECR"): {"DECR", "DECRF"}}
    for name, wanted in DEC_VALUES.items():
        net = nrf(d, name)
        same = [n for n in DEC_VALUES if nrf(d, n) == net and n not in allowed.get(net, {name})]
        strangers = [r for r in d.ends(net, d.mcu) if d.kind(r) not in ("C", "TP", "L")]
        strangers += [r for r, o in d.across(net, "L") if o not in (nrf(d, "DCC"), nrf(d, "DCCD"))]
        if not net or net in supplies or same or strangers:
            wrong.append(f"{name} is on {net or 'nothing'} with {', '.join(same + strangers) or 'a supply'}")
            continue
        values = d.farads(net)
        if not d.caps(net):
            wrong.append(f"{name} has no capacitor")
        elif name in ("DECR", "DECRF") and nrf(d, "DECR") == nrf(d, "DECRF"):
            if not any(abs(v / wanted - 1) <= lim["tolerance_percent"] / 100 for v in values.values()):
                off.append(f"{name} has no {wanted * 1e9:g} nF")
        elif abs(sum(values.values()) / wanted - 1) > lim["tolerance_percent"] / 100:
            off.append(f"{name} has {sum(values.values()) * 1e9:g} nF, not {wanted * 1e9:g}")
    if len(d.caps(nrf(d, "DECR"))) < 2 and nrf(d, "DECR"):
        wrong.append("DECR and DECRF don't each have a capacitor")
    return "no" if wrong else "partial" if off else "yes", "; ".join(wrong + off) or "all six have the right capacitor"


@check("dcdc")
def dcdc(d, lim):
    wrong, off, seen = [], [], []
    for name, target in (("DCC", nrf(d, "DECR")), ("DCCD", nrf(d, "DECD")), ("DCCH", vdd(d))):
        net = nrf(d, name)
        if not d.ends(net, d.mcu):
            seen.append(f"{name} open")
            continue
        coils = dict(d.across(net, "L"))
        if list(coils.values()) != [target] or d.ends(net, d.mcu) - set(coils) - {r for r in d.ends(net) if d.kind(r) == "TP"}:
            wrong.append(f"{name} goes to {', '.join(sorted(d.ends(net, d.mcu)))}")
        elif name == "DCCH" and nrf(d, "VDDH") == vdd(d):
            wrong.append("DCCH is used in normal voltage mode")
        else:
            ref = next(iter(coils))
            value = d.value(ref)
            (seen if value and abs(value / 10e-6 - 1) <= lim["tolerance_percent"] / 100 else off).append(f"{name} through {ref}, {d.text(ref)}")
    if wrong:
        return "no", "; ".join(wrong)
    return "partial" if off else "yes", "; ".join(off + seen) + ". Inductor current ratings were not checked"


@check("vdd_capacitors")
def vdd_capacitors(d, lim):
    chip = [p for p in d.pads if p["ref"] == d.mcu]
    edge = MultiPoint([(p["x"], p["y"]) for p in chip]).envelope

    def near(net):
        return {r: v for r, v in d.farads(net).items() if any(edge.distance(Point(p["x"], p["y"])) <= lim["reach_mm"] for p in d.pads if p["ref"] == r)}
    values = near(vdd(d))
    small = sum(0.08e-6 <= v < 0.5e-6 for v in values.values())
    large = [v for v in values.values() if v >= 0.8e-6]
    extra = True
    if nrf(d, "VDDH") not in ("", vdd(d)):
        extra = sum(near(nrf(d, "VDDH")).values()) >= 4.2e-6 and any(v >= 1.9e-6 for v in large) and len(large) > lim["yes_1uf"]
    found = f"{small} x 100 nF and {len(large)} of 1 uF or more near the chip" + ("" if extra else "; the high voltage mode capacitors fall short")
    if small >= lim["yes_100nf"] and len(large) >= lim["yes_1uf"] and extra:
        return "yes", found
    return "partial" if small >= lim["partial_100nf"] and large else "no", found


@check("capacitor_placement")
def capacitor_placement(d, lim):
    def reach(pin):
        net = d.of[d.mcu].get(pin, "")
        return d.nearest(d.at[d.mcu, pin], [d.pad(c, net) for c in d.caps(net)])
    dec = {n: reach(AQFN[n]) for n in DEC_VALUES}
    supply = [reach(p) for p in (*VDD, AQFN["VDDH"])]
    worst = max(dec, key=dec.get)
    found = f"furthest DEC pin: {worst}, {dec[worst]:.1f} mm; supply pins: " + ", ".join(f"{s:.1f}" for s in sorted(supply)) + " mm"
    for level in ("yes", "partial"):
        limit = lim[f"{level}_mm"]
        if dec[worst] <= limit and sum(s <= limit for s in supply) >= lim[f"{level}_pins"]:
            return level, found
    return "no", found


def connector_nets(d: Design, *contacts: str) -> set[str]:
    return {net for pin, net in d.of[d.usb].items() if set(pin_names(pin)) & set(contacts)}


@check("usb_supply")
def usb_supply(d, lim):
    net, source = nrf(d, "VBUS"), connector_nets(d, "A4", "A9", "B4", "B9") - {""}
    total = sum(d.farads(net).values())
    if not net or net == d.ground or not total:
        return "no", f"VBUS is on {net or 'nothing'} with {total * 1e6:g} uF"
    series = [(r, o) for r, o in d.across(net, "R FB") if o in source]
    if net not in source and not series:
        return "partial" if d.volts(net) == 5.0 or d.ends(net) & {r for s in source for r in d.ends(s)} else "no", f"VBUS is on {net}, not directly from the connector"
    if d.roles.get("power_input") and source & set(d.of[d.roles["power_input"]].values()) - {d.ground}:
        return "partial", "the external input feeds the same net"
    ohms = d.value(series[0][0]) if series and net not in source else None
    good = ohms is not None and lim["min_ohm"] <= ohms <= lim["max_ohm"] and total >= 4.2e-6
    if total < lim["partial_uf"] * 0.8e-6:
        return "no", f"only {total * 1e6:g} uF on VBUS"
    return "yes" if good else "partial", f"series resistor {ohms if ohms is not None else 'missing'} ohm, {total * 1e6:g} uF at the pin"


def line_to_usb(d: Design, net: str, max_ohm: float) -> set[str]:
    """The net and what lies beyond a small series resistor or a choke."""
    return {net} | {o for r, o in d.across(net, "R L FB") if o != d.ground and (d.kind(r) != "R" or (d.value(r) or 0) <= max_ohm)}


@check("usb_data")
def usb_data(d, lim):
    contacts = {"D+": ("A6", "B6"), "D-": ("A7", "B7")}
    state = []
    for name, other in (("D+", "D-"), ("D-", "D+")):
        nets = line_to_usb(d, nrf(d, name), lim["max_ohm"]) if nrf(d, name) else set()
        if nets & connector_nets(d, *contacts[other]):
            return "no", f"{name} goes to the connector's {other}"
        joined = [c for c in contacts[name] if nets & connector_nets(d, c)]
        if not joined:
            chips = sorted({r for n in nets for r in d.ends(n, d.mcu)})
            return (LEFT, f"{name} reaches {', '.join(chips)}, which may pass it on") if chips else ("no", f"{name} is open")
        pulls = [r for n in nets for r, o in d.across(n, "R") if o not in nets]
        if pulls:
            return "no", f"{', '.join(pulls)} pulls {name}"
        state.append(len(joined))
    return "yes" if state == [2, 2] else "partial", f"contacts joined: {state[0]} for D+, {state[1]} for D-"


def crystal(d: Design, a: str, b: str) -> str | None:
    return next((r for r in sorted(d.ends(nrf(d, a), d.mcu) & d.ends(nrf(d, b), d.mcu)) if d.kind(r) in ("X", "Y", "XTAL", "U", "Q")), None)


@check("hfxo_crystal")
def hfxo_crystal(d, _):
    ref = crystal(d, "XC1", "XC2")
    if not ref or nrf(d, "XC1") == nrf(d, "XC2"):
        return "no", "no crystal between XC1 and XC2"
    match = re.search(r"(\d+(?:\.\d+)?)\s*MHz", d.text(ref), re.IGNORECASE)
    if match and float(match[1]) != 32:
        return "no", f"{ref} is {match[0]}"
    return LEFT, f"{ref} [{d.text(ref)}] is connected correctly: read its load, tolerance and resistance from the datasheet"


@check("hfxo_load")
def hfxo_load(d, lim):
    values = [sum(d.farads(nrf(d, n)).values()) * 1e12 for n in ("XC1", "XC2")]
    if values == [0, 0]:
        return "yes", "no external capacitors"
    if abs(values[0] - values[1]) > 0.1 * max(values):
        return "no", f"unequal: {values[0]:g} and {values[1]:g} pF"
    ref = crystal(d, "XC1", "XC2")
    match = re.search(r"(\d+(?:\.\d+)?)\s*pF", d.text(ref) if ref else "", re.IGNORECASE)
    if not match:
        return LEFT, f"two of {values[0]:g} pF: compare with the crystal's load capacitance"
    away = abs(values[0] - (2 * float(match[1]) - 4))
    return ("yes" if away <= lim["yes_pf"] else "partial" if away <= lim["partial_pf"] else "no"), f"{values[0]:g} pF each for a {match[0]} crystal, {away:.1f} pF out"


@check("hfxo_layout")
def hfxo_layout(d, lim):
    ref = crystal(d, "XC1", "XC2")
    if not ref:
        return "no", "no crystal between XC1 and XC2"
    nets = [nrf(d, "XC1"), nrf(d, "XC2")]
    pads = [d.pad(ref, n) for n in nets]
    far = max(d.nearest([p], d.at[d.mcu, AQFN[n]]) for p, n in zip(pads, ("XC1", "XC2")))
    own = [d.copper(n, pads[0]["side"]) for n in nets]
    faults = []
    if pads[0]["side"] != d.at[d.mcu, AQFN["XC1"]][0]["side"] or any(c.intersects(Point(x, y)) for c in own for x, y, _ in d.board.holes):
        faults.append("changes layer")
    body = MultiPoint([(p["x"], p["y"]) for p in d.pads if p["ref"] == ref]).envelope.buffer(0.01)
    side = pads[0]["side"]
    for layer in (side, *d.below(side)[:1]):
        quiet = unary_union([d.copper(d.ground, layer), *(d.copper(n, layer) for n in nets)])
        if any(p.intersects(body) and not p.intersects(quiet) for p in d.board.copper[layer]):
            faults.append(f"another signal crosses it on {layer}")
    found = f"{ref} is {far:.1f} mm from the pins" + "".join(f"; {f}" for f in faults)
    if far <= lim["yes_mm"] and not faults:
        return "yes", found
    return "partial" if far <= lim["partial_mm"] and len(faults) <= (far <= lim["yes_mm"]) else "no", found


@check("lfxo")
def lfxo(d, _):
    ref = crystal(d, "XL1", "XL2")
    if ref:
        return LEFT, f"{ref} [{d.text(ref)}] is on XL1 and XL2 with {[f'{sum(d.farads(nrf(d, n)).values()) * 1e12:g} pF' for n in ('XL1', 'XL2')]}: read its load capacitance"
    stray = [r for r in d.bom if re.search(r"32[.,]?768", d.text(r))]
    return ("no", f"{stray[0]} isn't between XL1 and XL2") if stray else ("n/a", "no 32.768 kHz crystal")


def matching(d: Design) -> dict:
    """The first capacitor, inductor and last place, and the RF line's net."""
    first_net = nrf(d, "ANT")
    first = next((r for r, o in d.across(first_net, "C") if o == d.ground), None)
    coil, line = next(((r, o) for r, o in d.across(first_net, "L") if o != d.ground), (None, None))
    last = next((r for r, o in d.across(line, "C", fitted=False) if o == d.ground), None) if line else None
    return {"first": first, "coil": coil, "last": last, "ant": first_net, "line": line}


@check("rf_match")
def rf_match(d, lim):
    m = matching(d)
    if not m["first"] or not m["coil"]:
        return "no", f"first capacitor {m['first'] or 'missing'}, series inductor {m['coil'] or 'missing'}"
    c, coil = (d.value(m["first"]) or 0) * 1e12, (d.value(m["coil"]) or 0) * 1e9
    last = (d.value(m["last"]) or 0) * 1e12 if m["last"] and d.fitted(m["last"]) else 0
    slack = 1e-6
    good = lim["c_min_pf"] - slack <= c <= lim["c_max_pf"] + slack and lim["l_min_nh"] - slack <= coil <= lim["l_max_nh"] + slack
    return "yes" if good and m["last"] and last <= lim["last_max_pf"] + slack else "partial", (
        f"{m['first']} {c:g} pF, {m['coil']} {coil:g} nH, last place {m['last'] or 'missing'}" + (f" with {last:g} pF" if last else ""))


@check("rf_match_ground")
def rf_match_ground(d, lim):
    first = matching(d)["first"]
    if not first:
        return "no", "no first capacitor"
    end, j31 = d.pad(first, d.ground), d.at[d.mcu, "J31"]
    here = Point(end["x"], end["y"])
    piece = next((p for p in d.board.copper[end["side"]] if p.intersects(here)), None)
    if not j31 or piece is None or not piece.intersects(Point(j31[0]["x"], j31[0]["y"])) or j31[0]["net"] != d.ground:
        return "no", f"{first}'s ground doesn't join J31 on the chip's layer"
    rest = piece.difference(die_box(d).buffer(0.05)).difference(Point(j31[0]["x"], j31[0]["y"]).buffer(0.3))
    local = next((p for p in getattr(rest, "geoms", [rest]) if p.intersects(here)), None)
    if local is None:
        return LEFT, "the copper at J31 couldn't be separated"
    vias = sum(local.intersects(Point(x, y)) for x, y, _ in d.board.holes)
    return "partial" if vias or local.area > lim["local_mm2"] else "yes", f"{first} joins J31; its local copper is {local.area:.1f} mm2 with {vias} vias"


@check("rf_match_layout")
def rf_match_layout(d, lim):
    m = matching(d)
    if not m["first"] or not m["coil"]:
        return "no", "the matching network isn't complete"
    c, a, b = d.pad(m["first"], m["ant"]), d.pad(m["coil"], m["ant"]), d.pad(m["coil"], m["line"])
    steps = [d.nearest([c], d.at[d.mcu, AQFN["ANT"]]), d.nearest([a], [c])]
    if m["last"]:
        steps.append(d.nearest([b], [d.pad(m["last"], m["line"])]))
    near = LineString([(p["x"], p["y"]) for p in (c, a, b, *([d.pad(m["last"], m["line"])] if m["last"] else []))]).buffer(0.5)
    vias = [1 for x, y, _ in d.board.holes for n in (m["ant"], m["line"]) if d.copper(n, c["side"]).intersects(Point(x, y)) and near.contains(Point(x, y))]
    found = "steps of " + ", ".join(f"{s:.1f}" for s in steps) + f" mm, {len(vias)} vias" + ("" if m["last"] else ", no last place")
    if vias or len({p["side"] for p in (c, a, d.at[d.mcu, AQFN["ANT"]][0])}) > 1:
        return "no", found
    return next((level for level in ("yes", "partial") if max(steps) <= lim[f"{level}_mm"] and (level == "partial" or m["last"])), "no"), found


def rf_nets(d: Design) -> list[str]:
    """From ANT through series parts to the first switch."""
    line = matching(d)["line"]
    path, queue = [nrf(d, "ANT")], [[line]] if line else []
    while queue:
        nets = queue.pop(0)
        if d.ends(nets[-1]) & d.switches:
            return path + nets
        queue += [nets + [o] for _, o in d.across(nets[-1], "C R L") if o not in (d.ground, *nets, *path)]
    return path + ([line] if line else [])


@check("rf_clear_below")
def rf_clear_below(d, _):
    nets = rf_nets(d)
    if len(nets) < 2:
        return "no", "no RF line from ANT"
    side = d.at[d.mcu, AQFN["ANT"]][0]["side"]
    path = unary_union([d.copper(n, side) for n in nets])
    parts = [r for n in nets for r, _ in d.across(n, "C L R", fitted=False)]
    path = path.union(unary_union([LineString([(p["x"], p["y"]) for p in d.pads if p["ref"] == r]).buffer(0.2) for r in set(parts)]))
    solid, crossings, seen = None, [], []
    own = {d.board.group_at(p["x"], p["y"], p["side"]) for n in (*nets, d.ground) for p in d.on[n]}
    for layer in d.below(side):
        for (where, piece), group in zip(d.board.nodes, d.board.group):
            if where == layer and group not in own and piece.intersects(path):
                crossings.append((layer, solid is None, group))
        ground = d.copper(d.ground, layer).buffer(0.6).buffer(-0.6)
        if solid is None and path.difference(ground).area <= 0.01 * path.area:
            solid = layer
            seen.append(f"unbroken ground on {layer}")
    if not solid:
        return "no", "no layer has unbroken ground under the whole path"
    groups = {g for _, _, g in crossings}
    if any(before for _, before, _ in crossings) or len(groups) > 1:
        return "no", f"{len(groups)} other nets cross under it, on {', '.join(sorted({c[0] for c in crossings}))}"
    return "partial" if groups else "yes", f"{seen[0]}, {len(groups)} other nets cross"


def parts_of(shape) -> list:
    """The straight pieces of a line cut by copper."""
    return [p for p in getattr(shape, "geoms", [shape]) if p.geom_type == "LineString" and not p.is_empty]


def tracks_of(d: Design, nets: list[str]) -> list[tuple]:
    return [t for t in d.board.tracks if t[0] in ("top", "bottom")
            and any(d.copper(n, t[0]).intersects(Point((t[1] + t[3]) / 2, (t[2] + t[4]) / 2)) for n in nets if n in d.on)]


def route(d: Design, net: str, start: dict, ends: list[dict]) -> list[tuple]:
    """The shortest way along a net's tracks from one pad to the nearest of the others."""
    lines = tracks_of(d, [net])
    spots = sorted({(round(x, 2), round(y, 2)) for t in lines for x, y in (t[1:3], t[3:5])})
    if not spots or start in ends:
        return []
    links = collections.defaultdict(list)
    for t in lines:
        line = LineString([t[1:3], t[3:5]])
        on_it = sorted((s for s in spots if line.distance(Point(s)) < 0.02), key=lambda s: line.project(Point(s)))
        for a, b in zip(on_it, on_it[1:]):
            links[a].append((b, t))
            links[b].append((a, t))
    first = min(spots, key=lambda s: math.dist(s, (start["x"], start["y"])))
    queue, done = [(0.0, first, ())], set()
    while queue:
        length, here, way = heapq.heappop(queue)
        if here in done:
            continue
        done.add(here)
        if any(math.dist(here, (p["x"], p["y"])) < 0.5 for p in ends):
            return list(way)
        for there, t in links[here]:
            heapq.heappush(queue, (length + math.dist(here, there), there, (*way, (t[0], *here, *there, t[5]))))
    return []


def follow(d: Design, lines: list[tuple], lim: dict, necks: list[dict]) -> dict:
    """Impedance along these tracks, sampled each 0.5 mm and leaving out what is close to the necks' pads."""
    lengths = collections.Counter()
    ohms, bare, vias = [], 0, []
    holes = d.ground_holes()
    for layer, x1, y1, x2, y2, width in lines:
        length = math.dist((x1, y1), (x2, y2))
        if length < 0.05:
            continue
        ux, uy = (x2 - x1) / length, (y2 - y1) / length
        heights, ground = d.heights(layer), d.copper(d.ground, layer)
        count = max(1, round(length / 0.5))
        for i in range(count):
            t = (i + 0.5) * length / count
            x, y = x1 + ux * t, y1 + uy * t
            if any(math.dist((x, y), (p["x"], p["y"])) < lim.get("neck_mm", 0) for p in necks):
                continue
            gaps = []
            for sign in (1, -1):
                ray = LineString([(x, y), (x - sign * uy * (width / 2 + 3), y + sign * ux * (width / 2 + 3))])
                # A shorted stub makes the line and ground one piece of copper, so look for the first gap along the ray.
                edge = width / 2
                for start, end in sorted(tuple(sorted(Point(x, y).distance(Point(c)) for c in (p.coords[0], p.coords[-1]))) for p in parts_of(ray.intersection(ground))):
                    if start > edge + 0.02:
                        gaps.append(start - edge)
                        break
                    edge = max(edge, end)
                else:
                    gaps.append(3.0)
            depth = next((heights[n] for n in d.below(layer) if n in heights and d.copper(d.ground, n).buffer(0.6).buffer(-0.6).contains(Point(x, y))), None)
            weight = length / count
            lengths["all"] += weight
            if depth is None:
                bare += weight
                continue
            ohms.append((sum(impedance(width, gap, *depth) for gap in gaps) / 2, weight))
            side = max(gaps) < 3.0
            near = [min((math.dist(h, (x, y)) for h in holes if ((h[0] - x) * -uy + (h[1] - y) * ux) * sign > 0), default=99) for sign in (1, -1)]
            vias.append((side and max(near) <= lim.get("via_mm", 5) / math.sqrt(2), weight))
    total = lengths["all"]
    return {"mm": total, "bare": bare, "ohms": ohms, "guarded": sum(w for ok, w in vias if ok) / total if total else 0,
            "share": lambda low, high: sum(w for z, w in ohms if low <= z <= high) / total if total else 0}


def judge_line(d: Design, lines: list[tuple], lim: dict, guarded: bool, necks: list[dict] = ()):
    if not d.array.get("stackup"):
        return LEFT, "no stackup to work out the impedance from"
    found = follow(d, lines, lim, necks)
    if found["mm"] < 0.5:
        return LEFT, "too little of the line is drawn as tracks, so measure it by hand"
    if not found["ohms"]:
        return "no", "no ground under the line"
    share = lim["share_percent"] / 100
    good, fair = found["share"](lim["yes_min_ohm"], lim["yes_max_ohm"]), found["share"](lim["partial_min_ohm"], lim["partial_max_ohm"])
    middle = sorted(z for z, _ in found["ohms"])[len(found["ohms"]) // 2]
    text = f"{found['mm']:.0f} mm, middle value {middle:.0f} ohm, {good:.0%} within the limits, {found['bare']:.1f} mm without ground below"
    if guarded:
        text += f", {found['guarded']:.0%} with ground and vias on both sides"
    if good >= share and found["bare"] < 0.01 * found["mm"] and (not guarded or found["guarded"] >= share):
        return "yes", text
    return "partial" if fair >= share else "no", text


@check("rf_line")
def rf_line(d, lim):
    nets = rf_nets(d)
    return judge_line(d, tracks_of(d, nets[1:]), lim, True) if len(nets) > 1 else ("no", "no RF line from ANT")


def die_box(d: Design):
    """The die pad, taken to end just inside the inner row of pins."""
    pads = [p for p in d.pads if p["ref"] == d.mcu]
    centre = next(p for p in pads if p["pin"] in DIE_PAD)
    half = min(max(abs(p["x"] - centre["x"]), abs(p["y"] - centre["y"])) for p in pads if re.match(r"[A-Z]+\d+$", p["pin"])) - 0.35
    return box(centre["x"] - half, centre["y"] - half, centre["x"] + half, centre["y"] + half)


@check("die_pad_vias")
def die_pad_vias(d, lim):
    pad = next((p for p in d.pads if p["ref"] == d.mcu and p["pin"] in DIE_PAD), None)
    if not pad or pad["net"] != d.ground:
        return "no", "the die pad isn't on ground"
    count = sum(die_box(d).contains(Point(h)) for h in d.ground_holes())
    return "yes" if count >= lim["yes"] else "partial" if count >= lim["partial"] else "no", f"{count} vias in the die pad"


@check("nc_pins")
def nc_pins(d, lim):
    loose = [p for p in TO_GROUND if d.of[d.mcu].get(p) != d.ground]
    return "yes" if not loose else "partial" if len(loose) <= lim["partial_missing"] else "no", f"not on ground: {', '.join(loose) or 'none'}"


@check("ground_plane")
def ground_plane(d, lim):
    m, refs = matching(d), {d.mcu, crystal(d, "XC1", "XC2")}
    refs |= {m["first"], m["coil"], m["last"]} | {r for n in (*DEC_VALUES, "VDDH") for r in d.caps(nrf(d, n))}
    area = MultiPoint([(p["x"], p["y"]) for p in d.pads if p["ref"] in refs]).envelope
    best, plane = 0.0, None
    for layer in d.layers():
        ground = d.copper(d.ground, layer).buffer(0.6).buffer(-0.6)
        cover = ground.intersection(area).area / area.area
        own = d.copper(d.ground, layer)
        tracks = [p for p in d.board.copper[layer] if p.intersects(area) and not p.intersects(own) and max(p.bounds[2] - p.bounds[0], p.bounds[3] - p.bounds[1]) > 1.2]
        if not tracks and cover > best:
            best, plane = cover, layer
    if best < lim["cover_percent"] / 100:
        return "no", f"no layer without tracks has ground over more than {best:.0%} of the area"
    holes = MultiPoint(d.ground_holes())
    x0, y0, x1, y1 = d.board.outline.bounds
    copper, points = [d.copper(d.ground, n) for n in d.layers()], []
    for i in range(int((x1 - x0) / 2)):
        for j in range(int((y1 - y0) / 2)):
            point = Point(x0 + 1 + 2 * i, y0 + 1 + 2 * j)
            if sum(c.contains(point) for c in copper) >= 2:
                points.append(holes.distance(point) <= lim["via_mm"] / math.sqrt(2))
    share = sum(points) / len(points) if points else 0
    return "yes" if share >= lim["via_share_percent"] / 100 else "partial", f"{plane} covers {best:.0%} of the area; vias are close enough in {share:.0%} of the ground areas"


HEADERS = ("J", "P", "CN", "CON", "X", "H")


@check("debug_port")
def debug_port(d, _):
    clock, data, supply = nrf(d, "SWDCLK"), nrf(d, "SWDIO"), vdd(d)

    def reach(net):
        return {r for n in {net, *(o for _, o in d.across(net, "R"))} for r in d.ends(n, d.mcu) if d.kind(r) in (*HEADERS, "TP", "TC")} if net else set()
    both = {r for r in reach(clock) & reach(data) if d.kind(r) not in ("TP",)}
    for ref in sorted(both):
        nets = set(d.of[ref].values())
        if d.ground in nets:
            return "yes" if supply in nets else "partial", f"{ref} has SWDCLK, SWDIO and ground" + (" and VDD" if supply in nets else " but not VDD")
    if reach(clock) and reach(data):
        return LEFT, f"only on pads ({', '.join(sorted(reach(clock) | reach(data)))}): are they grouped and labelled?"
    return "no", "SWDCLK or SWDIO isn't brought out"


def controls(d: Design) -> dict[str, set[str]]:
    """The nets on the antenna switches that some logic drives, with what drives them. A resistor may be in the way."""
    found = {}
    supplies = {d.ground} | {n for n in d.on if len(d.caps(n)) and not d.ends(n) & {d.mcu} or d.volts(n)}
    for net in {n for s in d.switches for n in d.of[s].values()} - supplies - {""}:
        nets = {net} | {o for _, o in d.across(net, "R") if o not in supplies}
        drivers = {r for n in nets for r in d.ends(n) if d.kind(r) in ("U", "IC") and r not in d.switches}
        if drivers and not any(o for _, o in d.across(net, "C") if o != d.ground):
            found[net] = drivers
    return found


@check("antenna_control")
def antenna_control(d, lim):
    lines = controls(d)
    if not lines:
        return "no", "no chip drives the antenna switches"
    others = {n: r for n, r in lines.items() if d.mcu not in r}
    if others:
        return "no", "not driven by the nRF5340: " + ", ".join(f"{n} ({', '.join(sorted(r))})" for n, r in sorted(others.items()))
    gpio = set()
    for net in lines:
        nets = {net} | {o for _, o in d.across(net, "R")}
        gpio |= {p for p, n in d.of[d.mcu].items() if n in nets and p in AQFN_GPIO}
    shared = sorted(r for rs in lines.values() for r in rs - {d.mcu})
    if shared:
        return LEFT, f"{', '.join(set(shared))} shares these lines: can it drive them?"
    return "yes" if 0 < len(gpio) <= lim["max_gpio"] else "no", f"{len(gpio)} GPIOs drive {len(lines)} control lines"


# ---- the rest of the board ----

def module(d: Design) -> dict[str, str]:
    text = re.sub(r"[^a-z0-9]", "", d.text(d.wifi).lower())
    return next((pins for name, pins in MODULES.items() if name in text), {})


def esp(d: Design, name: str) -> str:
    return d.of[d.wifi].get(module(d).get(name, ""), "")


def pull(d: Design, net: str, rail: str) -> float | None:
    """The resistance from a net to a rail, through one resistor."""
    values = [d.value(r) for r, o in d.across(net, "R") if o == rail and d.value(r)]
    return min(values, default=None)


@check("wifi_supply")
def wifi_supply(d, _):
    rail = esp(d, "3V3")
    volts = d.volts(rail)
    if not rail or (volts and not 3.0 <= volts <= 3.6):
        return "no", f"3V3 is on {rail or 'nothing'}"
    chips = sorted(r for r in d.ends(rail, d.wifi) if d.kind(r) in ("U", "IC"))
    return LEFT, f"3V3 is on {rail} with {', '.join(f'{r} [{d.text(r)}]' for r in chips)}: compare the regulator's rating with 500 mA plus the rest"


@check("wifi_capacitors")
def wifi_capacitors(d, lim):
    rail = esp(d, "3V3")
    pin = d.at[d.wifi, module(d)["3V3"]]
    away = {r: d.nearest(pin, [d.pad(r, rail)]) for r in d.farads(rail)}
    large = min((away[r] for r, v in d.farads(rail).items() if v >= 9e-6), default=math.inf)
    small = min((away[r] for r, v in d.farads(rail).items() if 0.08e-6 <= v <= 1.1e-6), default=math.inf)
    found = f"nearest 10 uF is {large:.1f} mm away, nearest 100 nF to 1 uF is {small:.1f} mm"
    near = [large <= lim["reach_mm"], small <= lim["reach_mm"]]
    return "yes" if all(near) else "partial" if near[0] or (near[1] and large < math.inf) else "no", found


@check("wifi_enable")
def wifi_enable(d, lim):
    net, rail = esp(d, "EN"), esp(d, "3V3")
    up, total = pull(d, net, rail), sum(d.farads(net).values())
    if not net or (up is None and net != rail):
        drivers = [r for r in d.ends(net, d.wifi) if r == d.mcu] if net else []
        resistor = any(d.kind(r) == "R" for r in d.ends(net)) if net else False
        return "partial" if drivers and resistor else "no", "no pull-up on EN" + (", but the nRF5340 drives it" if drivers else "")
    if up is None:
        return "partial", "EN is tied straight to 3.3 V, with no delay"
    delay = up * total * 1e3
    return "yes" if lim["min_ms"] <= delay <= lim["max_ms"] else "partial", f"{up:g} ohm and {total * 1e6:g} uF, {delay:g} ms"


def can_pull_low(d: Design, net: str) -> bool:
    near = {net} | {o for r, o in d.across(net, "R") if (d.value(r) or 1e9) <= 2200}
    return any(d.kind(r) in ("SW", "S", "K", "TP", "JP", *HEADERS) or r == d.mcu for n in near for r in d.ends(n, d.wifi))


@check("wifi_boot")
def wifi_boot(d, lim):
    rail, nets = esp(d, "3V3"), {n: esp(d, n) for n in ("IO9", "IO8", "IO2")}
    if not nets["IO9"] or not can_pull_low(d, nets["IO9"]):
        return "no", "nothing can pull GPIO9 low"
    if nets["IO9"] == d.ground or any(o == d.ground for _, o in d.across(nets["IO9"], "R")):
        return "no", "GPIO9 is held low"
    missing = [f"GPIO{n[2:]} has no pull-up" for n, net in nets.items() if not net or pull(d, net, rail) is None]
    if sum(d.farads(nets["IO9"]).values()) > lim["max_nf"] * 1.05e-9:
        missing.append("GPIO9 has a large capacitor")
    return "partial" if missing else "yes", "; ".join(missing) or "GPIO9, GPIO8 and GPIO2 are pulled up, and GPIO9 can be pulled low"


@check("wifi_programming")
def wifi_programming(d, _):
    usb = [line_to_usb(d, esp(d, n), 33) if esp(d, n) else set() for n in ("IO19", "IO18")]
    if d.usb and usb[0] & connector_nets(d, "A6", "B6") and usb[1] & connector_nets(d, "A7", "B7"):
        return "yes", "GPIO18 and GPIO19 reach the USB connector"
    reach = [{r for n in line_to_usb(d, esp(d, name), 1000) for r in d.ends(n, d.wifi)} if esp(d, name) else set() for name in ("TXD", "RXD")]
    if all(any(d.kind(r) in HEADERS for r in s) for s in reach):
        return "yes", "U0TXD and U0RXD reach a connector"
    if all(d.mcu in s for s in reach):
        ready = all(esp(d, n) and d.mcu in d.ends(esp(d, n)) for n in ("IO9", "EN"))
        return "yes" if ready else "partial", "U0TXD and U0RXD reach the nRF5340" + ("" if ready else ", but not GPIO9 and EN")
    if all(any(d.kind(r) == "TP" for r in s) for s in reach):
        return LEFT, "U0TXD and U0RXD are only on test points: are they labelled?"
    return "no", "no way to program the ESP32-C3"


@check("wifi_link")
def wifi_link(d, _):
    skip = {d.ground, esp(d, "EN"), esp(d, "3V3"), ""}
    joined = {}
    for name in module(d):
        net = esp(d, name)
        nets = {net} | {o for r, o in d.across(net, "R") if (d.value(r) or 1e9) <= 1000} if net not in skip else set()
        if any(d.mcu in d.ends(n) for n in nets - skip) and not any(d.volts(n) for n in nets):
            joined[name] = net
    if len(joined) < 2:
        return "no", f"only {len(joined)} signals join the two chips"
    rails = [d.volts(esp(d, "3V3")), next((d.volts(n) for n in (d.of[d.mcu].get(p, "") for p in d.of[d.mcu]) if n and d.volts(n) and d.volts(n) < 4), None)]
    if None not in rails and abs(rails[0] - rails[1]) > 0.35:
        return "no", f"logic levels differ: {rails[0]} V and {rails[1]} V"
    safe = [n for n in joined if n not in ("IO2", "IO8", "IO9")]
    return "yes" if len(safe) >= 2 else "partial", f"joined by {', '.join(sorted(joined))}; supplies {rails[0]} V and {rails[1]} V"


@check("usbc_cc")
def usbc_cc(d, lim):
    nets = [next(iter(connector_nets(d, c)), "") for c in ("A5", "B5")]
    if not all(nets) or nets[0] == nets[1]:
        return "no", "CC1 and CC2 are joined" if all(nets) else "a CC contact is open"
    if any(d.kind(r) in ("U", "IC") for n in nets for r in d.ends(n)) and not all(pull(d, n, d.ground) for n in nets):
        return LEFT, "the CC contacts go to a chip: is it a USB-C controller that provides 5.1 kohm?"
    ohms = [pull(d, n, d.ground) for n in nets]
    return "yes" if all(o and lim["min_ohm"] <= o <= lim["max_ohm"] for o in ohms) else "no", f"to ground: {ohms[0]} and {ohms[1]} ohm"


@check("usb_protection")
def usb_protection(d, lim):
    plus, minus = connector_nets(d, "A6", "B6") - {""}, connector_nets(d, "A7", "B7") - {""}
    power = connector_nets(d, "A4", "A9", "B4", "B9") - {""}
    chips = {r for r in d.of if d.kind(r) in ("U", "D", "IC", "TVS", "ESD") and r not in (d.mcu, d.wifi) and d.ground in d.of[r].values()}
    on = {r: set(d.of[r].values()) for r in chips}
    pair = [{r for r in chips if on[r] & nets} for nets in (plus, minus)]
    if not all(pair):
        return "no", "nothing protects D+ and D-"
    guards = pair[0] & pair[1] or pair[0] | pair[1]
    usb_pads = [p for p in d.pads if p["ref"] == d.usb]
    far = max(d.nearest([p for p in d.pads if p["ref"] == r], usb_pads) for r in guards)
    covered = any(on[r] & power for r in guards) or any(d.kind(r) in ("D", "TVS") and len(d.of[r]) == 2 and on[r] & power for r in chips)
    rails = power | {o for n in power for r in d.ends(n) if len(d.of[r]) in (2, 3) and d.kind(r) in ("D", "Q", "F", "FB", "L") for o in d.of[r].values() if o != d.ground}
    bulk = max((sum(d.farads(n).values()) for n in rails), default=0)
    faults = [t for bad, t in ((not covered, "the 5 V isn't covered"), (far > lim["reach_mm"], "too far away"), (bulk < lim["bulk_uf"] * 0.95e-6, "too little capacitance")) if bad]
    return "partial" if faults else "yes", f"{', '.join(sorted(guards))}, {far:.1f} mm away, {bulk * 1e6:g} uF on 5 V" + "".join(f"; {f}" for f in faults)


@check("usb_routing")
def usb_routing(d, lim):
    near = {m for n in connector_nets(d, "A6", "B6") - {""} for m in line_to_usb(d, n, 33)}
    host = d.mcu if set(d.of[d.mcu].values()) & near else d.wifi
    lengths = []
    for contacts in (("A6", "B6"), ("A7", "B7")):
        nets = {m for n in connector_nets(d, *contacts) - {""} for m in line_to_usb(d, n, 33)}
        lengths.append(sum(math.dist((x1, y1), (x2, y2)) for layer, x1, y1, x2, y2, _ in d.board.tracks
                           if any(d.copper(n, layer).intersects(Point((x1 + x2) / 2, (y1 + y2) / 2)) for n in nets)))
    straight = d.nearest([p for p in d.pads if p["ref"] == d.usb], [p for p in d.pads if p["ref"] == host])
    found = f"{lengths[0]:.0f} mm of D+ and {lengths[1]:.0f} mm of D- track in all, branches included"
    return ("no", f"{found}; the connector is {straight:.0f} mm away") if straight > lim["max_mm"] else (LEFT, f"{found}: judge the pair's spacing and ground")


@check("two_supplies")
def two_supplies(d, _):
    source = connector_nets(d, "A4", "A9", "B4", "B9") - {"", d.ground}
    given = d.roles.get("power_input")
    if not given or given not in d.of:
        return "no", "no external 5 V input"
    external = set(d.of[given].values()) - {"", d.ground}

    def spread(nets):
        found = set(nets)
        while more := {o for n in found for _, o in d.across(n, "R L FB F") if o != d.ground} - found:
            found |= more
        return found
    if spread(source) & spread(external):
        return "no", "the two inputs are joined with nothing to block current flowing back"
    parts = [sorted({r for n in spread(nets) for r in d.ends(n) if d.kind(r) in ("D", "Q", "U", "IC")}) for nets in (source, external)]
    return LEFT, f"USB 5 V goes to {', '.join(parts[0])}; the external input to {', '.join(parts[1])}: does each block current flowing back?"


@check("feed_lines")
def feed_lines(d, lim):
    paths = [path for a in d.array.get("antennas", []) if (path := feed_path(d, a))]
    if not paths:
        return LEFT, "array.json doesn't say where the antennas connect"
    lines, parts = [], set(d.switches)
    for path in paths:
        parts |= {*path["series"], *path["shunt"]}
        # The antenna's own copper is on the first net too, so take only the way to the first part.
        on = d.on[path["nets"][0]]
        lines += route(d, path["nets"][0], path["feed"], [p for p in on if p["ref"] in (*path["series"], *path["shunt"], *d.switches)])
    nets = {n for path in paths for n in path["nets"][1:]}
    nets |= {n for s in d.switches for n in d.of[s].values() if n and d.ends(n) <= d.switches and len(d.ends(n)) > 1}
    return judge_line(d, lines + tracks_of(d, sorted(nets)), lim, False, [p for p in d.pads if p["ref"] in parts and p["net"] != d.ground])


def feed_path(d: Design, antenna: dict) -> dict | None:
    """From the feed pad to the switch pin: the nets, series parts and parts to ground, including empty places."""
    start, end = (d.of[antenna[k][0]].get(str(antenna[k][1]), "") for k in ("feed", "switch"))
    queue = [([start], [])]
    while queue:
        nets, series = queue.pop(0)
        if nets[-1] == end and end:
            shunt = [r for n in nets for r, o in d.across(n, "C L R", fitted=False) if o == d.ground]
            return {"nets": nets, "series": series, "shunt": shunt, "feed": d.at[antenna["feed"][0], str(antenna["feed"][1])][0]}
        queue += [(nets + [o], series + [r]) for r, o in d.across(nets[-1], "C L R", fitted=False) if o not in (d.ground, *nets)]
    return None


@check("tuning_parts")
def tuning_parts(d, lim):
    antennas = d.array.get("antennas", [])
    if not antennas:
        return LEFT, "array.json lists no antennas"
    worst, notes = 2, []
    for antenna in antennas:
        path = feed_path(d, antenna)
        parts = path["series"] + path["shunt"] if path else []
        sizes = [int(m[1]) for r in parts if (m := re.search(r"(?<!\d)(0201|0402|0603|0805|01005)(?!\d)", d.text(r)))]
        level = 0 if not parts else 2 if path["series"] and path["shunt"] and min(sizes, default=402) >= lim["smallest"] else 1
        worst = min(worst, level)
        if level < 2:
            notes.append(f"{antenna['name']}: {', '.join(parts) or 'none'}")
    return ("no", "partial", "yes")[worst], "; ".join(notes[:4]) or f"all {len(antennas)} have a series part and one to ground"


@check("vna_link")
def vna_link(d, lim):
    vna = d.roles.get("vna")
    if not vna or vna not in d.of:
        return "no", "no VNA connector"
    centre = next((n for n in d.of[vna].values() if n and n != d.ground), "")
    ant = nrf(d, "ANT") if d.mcu and "5340" in d.text(d.mcu) else ""
    if not ant:
        return LEFT, "the radio isn't an nRF5340, so trace this by hand"

    def paths(start):
        queue, found = [([start], [])], []
        while queue:
            nets, parts = queue.pop(0)
            if d.ends(nets[-1]) & d.switches:
                found.append((nets, parts))
                continue
            queue += [(nets + [o], parts + [r]) for r, o in d.across(nets[-1], "C R L JP SB", fitted=False) if o not in (d.ground, ant, centre, *nets)]
        return min(found, key=lambda f: len(f[1]), default=None)
    radio, port = paths(ant), paths(centre)
    if not radio or not port:
        return "no", f"no path from the {'radio' if not radio else 'VNA connector'} to the switches"
    own = [[r for r in a[1] if r not in b[1] and d.kind(r) in ("R", "C", "JP", "SB")] for a, b in ((radio, port), (port, radio))]
    if not all(own):
        return "no", f"no separate link for {'the radio' if not own[0] else 'the VNA connector'}"
    if all(d.fitted(r) for side in own for r in side):
        return "no", f"both are connected: {', '.join(own[0] + own[1])} are all fitted"
    ends = [side[-1] for side in own]
    joint = set(d.of[ends[0]].values()) & set(d.of[ends[1]].values()) - {d.ground}
    if not joint:
        return LEFT, f"links {ends[0]} and {ends[1]} don't meet at one net"
    stub = d.nearest([d.pad(ends[0], next(iter(joint)))], [d.pad(ends[1], next(iter(joint)))])
    return "yes" if stub <= lim["stub_mm"] else "partial", f"{ends[0]} or {ends[1]} chooses the path; the stub is {stub:.1f} mm"


@check("vna_references")
def vna_references(d, _):
    found = [r for r in d.bom if d.kind(r) == "R" and (v := d.value(r)) and 49 <= v <= 51 and d.ground in d.of[r].values()]
    return LEFT, f"50 ohm to ground: {', '.join(found) or 'none'}. Check it, the open and the short at the switch pins"


@check("manual_select")
def manual_select(d, _):
    kinds = ("JP", "SW", "S", "TP", "SB", *HEADERS)
    lines = controls(d)
    missing = [n for n in lines if not any(d.kind(r) in kinds for m in {n, *(o for _, o in d.across(n, "R") if o != d.ground)} for r in d.ends(m))]
    if missing or not lines:
        return "no", f"no jumper or pad on: {', '.join(sorted(missing)) or 'any control line'}"
    return LEFT, f"all {len(lines)} control lines reach a jumper or pad: can each be set high and low without a clash?"


# ---- running it ----

def answer(design: Design, checklists: dict[str, dict], skip: set[str] = frozenset()) -> dict[str, dict]:
    """{kind: {"items": [...], "left": {...}}}: settled answers, and measurements for what is left to reviewers."""
    is_nrf = "5340" in design.text(design.mcu) and AQFN["VDDH"] in design.of[design.mcu]
    results = {}
    for kind, checklist in checklists.items():
        items, left = [], {}
        for item in checklist["items"]:
            name = item["id"]
            if name in skip or kind in skip:
                given = "n/a", "not part of this board's brief"
            elif kind == "nrf5340" and not is_nrf:
                given = LEFT, "no aQFN94 nRF5340 found, so trace its pins by hand"
            elif name.startswith("wifi_") and name in CHECKS and not (design.wifi and module(design)):
                given = LEFT, "not a module whose pins this script knows"
            elif name not in CHECKS:
                given = LEFT, "needs a datasheet or a judgement"
            else:
                try:
                    given = CHECKS[name](design, item.get("limits", {}))
                except Exception as exc:  # leave it to a person rather than mark a board down for our fault
                    given = LEFT, f"the check failed: {type(exc).__name__}: {exc}"
            if given[0] == LEFT:
                left[name] = given[1]
            else:
                items.append({"id": name, "answer": given[0], "evidence": given[1]})
        results[kind] = {"items": items, "left": left}
    return results


def read_tracks(archive: Path) -> list[tuple]:
    from copper import MM, GerberFile, layer_role
    found = []
    with zipfile.ZipFile(archive) as z:
        for info in z.infolist():
            text = "" if info.is_dir() else z.read(info).decode("utf-8", "replace")
            layer = layer_role(info.filename, text) if text else None
            if not layer or layer in ("outline", "drill", "npth"):
                continue
            for item in GerberFile.from_string(text).objects:
                if type(item).__name__ in ("Line", "Arc") and item.polarity_dark:
                    line = item.converted(MM)
                    found.append((layer, line.x1, line.y1, line.x2, line.y2, line.aperture.equivalent_width(MM)))
    return found


def read(output: Path) -> Design:
    from copper import Board

    def rows(name):
        with (output / name).open(encoding="utf-8-sig", newline="") as file:
            return list(csv.DictReader(file))
    pads = [{"ref": r["ref"], "pin": r["pin"], "net": r["net"], "x": float(r["x_mm"]), "y": float(r["y_mm"]), "side": r["side"].lower()} for r in rows("netlist.csv")]
    bom = {ref.strip(): row for row in rows("bom.csv") for ref in re.split(r"[,;\s]+", row["ref"]) if ref.strip()}
    array = json.loads((output / "array.json").read_text(encoding="utf-8-sig")) if (output / "array.json").is_file() else {}
    board = Board(output / "gerbers.zip")
    board.tracks = read_tracks(output / "gerbers.zip")
    return Design(pads, bom, json.loads((output / "design.json").read_text(encoding="utf-8-sig")), board, array)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("output", type=Path, help="folder with netlist.csv, bom.csv, design.json and gerbers.zip")
    parser.add_argument("--json", type=Path, help="write the answers here")
    parser.add_argument("--skip", default="", help="items, or a checklist (nrf5340), that this board's brief didn't ask for")
    args = parser.parse_args()
    results = answer(read(args.output), {k: load(HERE / f"checklist-{k}.json") for k in KINDS}, set(filter(None, args.skip.split(","))))
    for kind, result in results.items():
        print(f"\n{kind}: {len(result['items'])} settled, {len(result['left'])} left for reviewers")
        for item in result["items"]:
            print(f"  {item['answer']:8}{item['id']:21}{item['evidence']}")
        for name, why in result["left"].items():
            print(f"  {'-':8}{name:21}{why}")
    if args.json:
        args.json.write_text(json.dumps(results, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
