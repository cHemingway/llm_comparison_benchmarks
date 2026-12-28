# /// script
# requires-python = ">=3.11"
# dependencies = ["gerbonara==1.6.3", "shapely==2.1.2"]
# ///
"""Answer the review items that the design files can settle, without a reviewer.

    uv run aoa/scoring/check_design.py <output folder> [--json answers.json] [--skip wifi_link,vna_link]

It reads netlist.csv, bom.csv, design.json, gerbers.zip and, if there is one, array.json. The limits come from the
checklists, so changing a number there changes both the rule that reviewers read and the check made here. An item that
needs a datasheet or a judgement is left for the reviewers, with what was measured. --skip is for boards made to another
brief: those items, or a whole checklist, are answered n/a.
"""

import argparse
import collections
import csv
import functools
import heapq
import json
import math
import re
import sys
import zipfile
from pathlib import Path

import numpy as np
from shapely.geometry import LineString, MultiPoint, Point, Polygon, box
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
TESTS = next((p for p in (HERE.parent / "receiver" / "tests", HERE.parents[1] / "circuitgen" / "solartron" / "tests") if (p / "copper.py").is_file()), None)
sys.path[:0] = [str(HERE), str(TESTS)]

from copper import polygons  # noqa: E402
from review_score import load  # noqa: E402

KINDS = ("nrf5340", "system")
LEFT = "left"  # for the reviewers

# nRF5340 pins by name, aQFN94 (QKAA).
VDD = "A19 B8 B28 C1 E31 L1 N31 U1 AC1 AG1 AJ31 AL3 AL7 AL11 AL17 AL25".split()
AQFN = {"VDDH": "E1", "VBUS": "A5", "DECUSB": "B6", "DECN": "A23", "DECA": "A13", "DECD": "A15", "DECR": "A27", "DECRF": "G31",
        "DCC": "A21", "DCCD": "B10", "DCCH": "J1", "D+": "B2", "D-": "B4", "XC1": "C31", "XC2": "B30", "XL1": "N1", "XL2": "R1",
        "ANT": "L31", "SWDCLK": "W31", "SWDIO": "AA31", "RESET": "AC31"}
AQFN_GPIO = ("N1 R1 W1 AA1 V2 Y2 AB2 AD2 AH2 AJ1 AK2 AK4 AK6 AL5 AK8 AK10 AL9 AK12 AK14 AL13 AK16 AL15 AK18 AK20 AL27 AK28 AL29 AK30 "
             "AE31 U31 B24 B22 M2 P2 AE1 AF2 AL19 AK22 AL21 AK24 AL23 AK26 R31 B20 B18 A17 B16 B14").split()
TO_GROUND = "A25 B12 B26 G1 H2 J31".split()
DIE_PAD = ("104", "VSS_PAD", "EP", "95", "99", "0")

# What the checks need to know about each chip. To cover another one, add its pins and Nordic's reference circuit here.
#   dec: internal supply pins that share a net, and the capacitors that net needs
#   dcdc: each DC/DC output, the net its inductor leads to and the inductance
#   match: matching parts from ANT outwards, a C to ground or an L in series, with limits in pF or nH. None uses the checklist's.
#   usb_needed: the brief asks for this chip's USB, so leaving it unused is a fault
#   limits: replaces the checklist's numbers, which are for the nRF5340
CHIPS = {
    "nRF5340": {
        "vdd": VDD, "pins": AQFN, "gpio": AQFN_GPIO, "die_pad": DIE_PAD, "to_ground": TO_GROUND, "match_ground": "J31",
        "dec": [(("DECN",), [100e-9]), (("DECA",), [1e-6]), (("DECD",), [1e-6]), (("DECR", "DECRF"), [1e-6, 2.2e-9]), (("DECUSB",), [4.7e-6])],
        "optional": (), "dcdc": {"DCC": ("DECR", 10e-6), "DCCD": ("DECD", 10e-6), "DCCH": ("VDD", 10e-6)},
        "crystal_capacitors_inside": True, "usb_needed": True, "match": None, "limits": {},
    },
    # nRF52833 product specification: pin assignments, and QDAA circuit configurations 3, 5 and 6. The published parts list
    # doesn't say which net each capacitor is on, so that and the order of the matching parts are our reading of it.
    "nRF52833": {
        "vdd": ["8", "18", "30", "40"],
        "pins": {"VDDH": "9", "VBUS": "10", "DECUSB": "11", "D-": "12", "D+": "13", "DEC1": "1", "DEC3": "27", "DEC4": "38", "DEC5": "21", "DEC6": "26",
                 "DCC": "39", "XC1": "28", "XC2": "29", "XL1": "2", "XL2": "3", "ANT": "24", "SWDCLK": "20", "SWDIO": "19", "RESET": "16"},
        "gpio": "2 3 4 5 6 7 14 15 16 17 22 23 31 32 33 34 35 36".split(), "die_pad": ("41", "EP", "0"), "to_ground": (), "match_ground": None,
        "dec": [(("DEC1",), [100e-9]), (("DEC3",), [100e-12]), (("DEC4", "DEC6"), [1e-6]), (("DEC5",), [820e-12]), (("DECUSB",), [4.7e-6])],
        "optional": ("DEC5",),  # not connected from build code Bxx
        "dcdc": {"DCC": ("DEC4", 10e-6)}, "crystal_capacitors_inside": False, "usb_needed": False,
        "match": [("C", 0.9, 1.1), ("L", 4.2, 5.2), ("C", 1.1, 1.3), ("L", 2.0, 2.4)],
        "limits": {"vdd_capacitors": {"yes_100nf": 2, "yes_1uf": 2, "partial_count": 2}, "capacitor_placement": {"pins": 4, "direct_pins": 2},
                   "die_pad_vias": {"yes": 9, "partial": 5}, "lfxo": {"load_pf": 12.5, "kohm": 100}},
    },
}
# ESP32-C3 modules, from Espressif's datasheets.
MODULES = {
    "wroom02": {"3V3": "1", "EN": "2", "IO4": "3", "IO5": "4", "IO6": "5", "IO7": "6", "IO8": "7", "IO9": "8", "IO10": "10", "RXD": "11",
                "TXD": "12", "IO18": "13", "IO19": "14", "IO3": "15", "IO2": "16", "IO1": "17", "IO0": "18"},
    "mini1": {"3V3": "3", "IO2": "5", "IO3": "6", "EN": "8", "IO0": "12", "IO1": "13", "IO10": "16", "IO4": "18", "IO5": "19", "IO6": "20",
              "IO7": "21", "IO8": "22", "IO9": "23", "IO18": "26", "IO19": "27", "RXD": "30", "TXD": "31"},
}
LINKS = ("JP", "SB", "SJ")
HEADERS = ("J", "P", "CN", "CON", "CONN", "X", "H", "HDR", "TC")
CONNECTOR = re.compile(r"SWD|JTAG|DBG|DEBUG|CONN|HEADER|HDR|SOCKET|TAG-?CONNECT|POGO|JST|MOLEX", re.IGNORECASE)
OTHER_PARTS = ("", "R", "RN", "C", "L", "FB", "F", "D", "LED", "Q", "U", "IC", "Y", "XTAL", "SW", "S", "K", "TP", "TVS", "ESD", "BT", "ANT", "AE", "FID", "MH", *LINKS)
# Logic by the number in its name. Reviewers judge what is in neither list.
PLAIN = set("00 02 04 05 06 07 08 10 11 14 17 20 21 27 30 32 34 86 97 98 57 58 125 126 138 139 153 157 158 237 238 240 241 244 245 251 257 541".split())
CLOCKED = set("73 74 79 80 109 112 160 161 163 164 165 166 173 174 175 191 193 194 195 259 273 299 373 374 377 573 574 590 594 595 4017 4094".split())
EXPANDER = re.compile(r"MCP23|PCA95|PCAL|TCA95|TCAL|PCF857|MAX73|SX150|TPIC6", re.IGNORECASE)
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
        # The same chip is sold in other packages, so half of the pin names must fit. Pins on no net may have no row.
        self.chip_name = next((n for n, c in CHIPS.items() if n.lower() in self.text(self.mcu).lower()
                               and 2 * len({*c["vdd"], *c["pins"].values()} & set(self.of[self.mcu])) >= len({*c["vdd"], *c["pins"].values()})), "")
        self.chip = CHIPS.get(self.chip_name, {})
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

    def jumps(self, net: str) -> list[tuple[str, str]]:
        """Jumpers and solder links on a net, with each net they can join it to. They needn't be in the BOM.
        With three pads, only the middle one can be joined to the others."""
        found = set()
        for ref in {p["ref"] for p in self.on.get(net, []) if self.kind(p["ref"]) in LINKS}:
            pads = [p for p in self.pads if p["ref"] == ref]
            middle = {min(pads, key=lambda p: (round(sum(math.dist((p["x"], p["y"]), (q["x"], q["y"])) for q in pads), 3), p["pin"] != "2"))["net"]} if len(pads) == 3 else set()
            found |= {(ref, p["net"]) for p in pads if p["net"] not in ("", net) and (not middle or middle & {net, p["net"]})}
        return sorted(found)

    def fed(self, net: str) -> set[str]:
        """The net and what supplies it or draws from it through a ferrite, a fuse, an inductor, a small resistor or a link."""
        found, queue = {net}, [net]
        while queue:
            here = queue.pop()
            near = [o for r, o in self.across(here, "L FB F R") if self.kind(r) != "R" or (self.value(r) or 0) <= 10]
            for other in {*near, *(o for _, o in self.jumps(here))} - found - {self.ground, ""}:
                found.add(other)
                queue.append(other)
        return found

    def connector(self, ref: str) -> bool:
        """By its reference, or by its reference or description naming one (SWD1, DBG1). A protection part never is."""
        words = f"{ref} {self.text(ref)}"
        return self.kind(ref) in HEADERS or (self.kind(ref) not in OTHER_PARTS and bool(CONNECTOR.search(words)) and not re.search(r"TVS|ESD", words, re.IGNORECASE))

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

    def severed(self, net: str, pins: list[tuple[str, str]]) -> list[str]:
        """Which of these pins (ref, pin) the copper doesn't join to the rest of their net, though the netlist does."""
        grounds = {self.board.group_at(p["x"], p["y"], p["side"]) for p in self.on.get(self.ground, [])}
        groups = collections.defaultdict(list)
        for pad in self.on.get(net, []):
            group = self.board.group_at(pad["x"], pad["y"], pad["side"])
            if group is not None and (group not in grounds or net == self.ground):
                groups[group].append(pad)
        if len(groups) < 2:
            return []
        # The main piece is the one that reaches other parts, such as the regulator, and then the largest.
        chips = {ref for ref, _ in pins}
        main = max(groups, key=lambda g: (any(p["ref"] not in chips and self.kind(p["ref"]) != "C" for p in groups[g]), len(groups[g])))
        return sorted({p["pin"] for g, pads in groups.items() if g != main for p in pads if (p["ref"], p["pin"]) in pins})

    def layers(self) -> list[str]:
        inner = sorted((n for n in self.board.copper if n.startswith("inner")), key=lambda n: int(n[5:]))
        return [n for n in ("top", *inner, "bottom") if n in self.board.copper]

    def below(self, side: str) -> list[str]:
        order = self.layers() if side != "bottom" else self.layers()[::-1]
        return order[1:]

    def ground_holes(self) -> list[tuple[float, float]]:
        return self.net_holes(self.ground, [(x, y) for x, y, _ in self.board.holes])

    def net_holes(self, net: str, holes: list[tuple[float, float]]) -> list[tuple[float, float]]:
        copper = [self.copper(net, n) for n in self.layers()]
        return [(x, y) for x, y in holes if any(c.intersects(Point(x, y).buffer(0.35)) for c in copper)]

    def solid(self, net: str, layer: str):
        """A net's copper with the clearances around vias filled in. Slots stay open."""
        if (net, layer, "solid") not in self._pieces:
            holes = MultiPoint([(x, y) for x, y, _ in self.board.holes])
            pieces = [Polygon(p.exterior, [h for h in p.interiors if max(h.bounds[2] - h.bounds[0], h.bounds[3] - h.bounds[1]) > 1.5 or holes.distance(Polygon(h)) > 0.6])
                      for p in polygons(self.copper(net, layer))]
            self._pieces[net, layer, "solid"] = unary_union(pieces)
        return self._pieces[net, layer, "solid"]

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


@functools.cache
def pair_impedance(width: float, gap: float, side: float, height: float, er: float, mask: bool = True) -> float:
    """Differential impedance of two equal tracks over a plane, with ground beside them, from a 2D field solution.

    It solves one half, with the middle between the tracks at 0 V. Copper is 35 um thick. The solder mask is JLCPCB's:
    er 3.8, 30 um thick on the laminate and 15 um on copper.
    """
    copper, on_board, on_copper, mask_er = 0.035, 0.03 if mask else 0.0, 0.015 if mask else 0.0, 3.8
    x0, x1, x2 = gap / 2, gap / 2 + width, gap / 2 + width + side
    top = height + copper
    air = 2 + 8 * max(height, gap / 2, side / 2)

    def lines(stops, finest):
        """Grid lines through these places, fine beside each and growing with distance."""
        out = [stops[0]]
        for a, b in zip(stops, stops[1:]):
            steps, step = [], finest
            while 2 * sum(steps) + 2 * step < b - a:
                steps.append(step)
                step *= 1.25
            left = (b - a) - 2 * sum(steps)
            parts = max(1, round(left / step))
            out += list(out[-1] + np.cumsum([*steps, *[left / parts] * parts, *steps[::-1]]))
        return np.array(out)
    xs = lines(sorted({0.0, x0, x1, x2, x2 + air / 2}), min(width, gap, side, height) / 25)
    ys = lines(sorted({0.0, height, height + max(on_board, 1e-9), top, top + max(on_copper, 1e-9), top + air} if mask else {0.0, height, top, top + air}), min(copper, height) / 8)
    mid_x, mid_y = (xs[1:] + xs[:-1]) / 2, (ys[1:] + ys[:-1]) / 2
    near = lambda v, low, high: (v > low - 1e-6) & (v < high + 1e-6)  # noqa: E731
    fixed = np.zeros((len(ys), len(xs)), bool)
    volts = np.zeros_like(fixed, float)
    fixed[0] = True
    fixed[:, 0] = True
    metal = near(ys, height, top)[:, None]
    fixed |= metal & (xs > x2 - 1e-6)[None]
    track = metal & near(xs, x0, x1)[None]
    fixed |= track
    volts[track] = 1.0

    def capacitance(filled: bool) -> float:
        cell = np.ones((len(mid_y), len(mid_x)))
        if filled:
            over_copper = near(mid_x, x0 - on_copper, x1 + on_copper) | (mid_x > x2 - on_copper)
            cell[(mid_y > height)[:, None] & (mid_y < height + on_board)[:, None] & np.ones_like(cell, bool)] = mask_er
            cell[((mid_y > height) & (mid_y < top + on_copper))[:, None] & over_copper[None]] = mask_er
            cell[mid_y < height] = er
        dx, dy = np.diff(xs), np.diff(ys)
        padded = np.pad(cell * dy[:, None], ((1, 1), (0, 0)))
        across = (padded[1:] + padded[:-1]) / 2 / dx[None]  # between neighbours in x, by row
        padded = np.pad(cell * dx[None], ((0, 0), (1, 1)))
        up = (padded[:, 1:] + padded[:, :-1]) / 2 / dy[:, None]  # between neighbours in y
        # Row by row: each row's unknowns depend only on the rows above and below it.
        carried, offset, kept = np.zeros((len(xs), len(xs))), np.zeros(len(xs)), []
        for j in range(len(ys)):
            below = up[j - 1] if j else np.zeros(len(xs))
            above = up[j] if j < len(up) else np.zeros(len(xs))
            total = below + above
            total[:-1] += across[j]
            total[1:] += across[j]
            matrix = np.diag(total) - np.diag(across[j], 1) - np.diag(across[j], -1) - below[:, None] * carried
            right = below * offset
            matrix[fixed[j]] = np.eye(len(xs))[fixed[j]]
            right[fixed[j]] = volts[j][fixed[j]]
            forward = np.diag(np.where(fixed[j], 0.0, above))
            solved = np.linalg.solve(matrix, np.column_stack([forward, right]))
            carried, offset = solved[:, :-1], solved[:, -1]
            kept.append((carried, offset))
        field = np.zeros_like(volts)
        field[-1] = kept[-1][1]
        for j in range(len(ys) - 2, -1, -1):
            field[j] = kept[j][0] @ field[j + 1] + kept[j][1]
        return 8.854e-12 * (np.sum(across * np.diff(field, axis=1) ** 2) + np.sum(up * np.diff(field, axis=0) ** 2))
    return 2 / (2.998e8 * math.sqrt(capacitance(True) * capacitance(False)))


CHECKS = {}


def check(item: str):
    def add(function):
        CHECKS[item] = function
        return function
    return add


# ---- the radio chip ----

def nrf(d: Design, name: str) -> str:
    return d.of[d.mcu].get(d.chip["pins"].get(name), "")


def vdd(d: Design) -> str:
    return collections.Counter(d.of[d.mcu].get(p, "") for p in d.chip["vdd"]).most_common(1)[0][0]


@check("supply_mode")
def supply_mode(d, lim):
    rail, high = vdd(d), nrf(d, "VDDH")
    loose = [p for p in d.chip["vdd"] if d.of[d.mcu].get(p, "") != rail or not rail]
    if loose or not high:
        return "no", f"not on the VDD rail: {', '.join(loose) or 'none'}; VDDH is on {high or 'nothing'}"
    if d.board and (cut := [p for net in {rail, high} for p in d.severed(net, [(d.mcu, p) for p in (*d.chip["vdd"], d.chip["pins"]["VDDH"])])]):
        return "no", f"the copper doesn't join {', '.join(cut)} to its supply"
    volts = d.volts(high)
    if volts is None:
        return LEFT, f"all VDD pins are joined, but the voltage of {high} can't be read from its name"
    if high == rail:
        return "yes" if 1.7 <= volts <= 3.6 else "no", f"normal voltage mode, VDD and VDDH on {rail}, {volts} V"
    if not 2.5 <= volts <= 5.5:
        return "no", f"VDDH is on {high}, {volts} V"
    chips = {r for n in d.fed(rail) for r in d.ends(n, d.mcu) if d.kind(r) in ("U", "IC", "Q", "D")}
    if chips:
        return LEFT, f"high voltage mode: does {', '.join(sorted(chips))} supply {rail} or only use it?"
    found = f"high voltage mode, VDDH on {high}, {volts} V, nothing else drives {rail}"
    # The chip makes VDD from VDDH, at 1.8 to 3.3 V as firmware sets it.
    made = d.volts(rail)
    if made is not None and not 1.8 <= made <= min(3.3, volts - lim["drop_v"] + 1e-9):
        return "partial", f"{found}, but it can't make {made} V from that"
    return "yes", found


@check("vregh_load")
def vregh_load(d, _):
    rail = vdd(d)
    if nrf(d, "VDDH") in ("", rail):
        return "n/a", "not in high voltage mode"
    reach = d.fed(rail)
    if d.wifi and any(d.wifi in d.ends(n) for n in reach):
        return "no", f"the ESP32-C3 is on {rail}, the {d.chip_name}'s own output"
    chips = sorted({r for n in reach for r in d.ends(n, d.mcu) if d.kind(r) in ("U", "IC")})
    return (LEFT, f"on the {d.chip_name}'s output: {', '.join(chips)}") if chips else ("yes", f"nothing else is on {rail}")


def usb_unused(d: Design) -> bool:
    return nrf(d, "VBUS") in ("", d.ground) and not nrf(d, "D+") and not nrf(d, "D-")


def dec_groups(d: Design) -> list[tuple]:
    """The internal supplies that this board has to decouple."""
    return [(names, needs) for names, needs in d.chip["dec"]
            if not (names == ("DECUSB",) and usb_unused(d)) and not (names[0] in d.chip["optional"] and len(d.ends(nrf(d, names[0]))) < 2)]


@check("dec_pins")
def dec_pins(d, lim):
    wrong, off, taken = [], [], {}
    supplies = {d.ground, vdd(d), nrf(d, "VDDH"), nrf(d, "VBUS")}
    outputs = {nrf(d, n) for n in d.chip["dcdc"]}
    far = lim["tolerance_percent"] / 100
    for names, needs in dec_groups(d):
        name, nets = " and ".join(names), {nrf(d, n) for n in names}
        if len(nets) > 1:
            wrong.append(f"{name} aren't joined")
            continue
        net = nets.pop()
        strangers = [taken[net]] if net in taken else []
        strangers += [f"pin {p}" for p, n in d.of[d.mcu].items() if n == net and p not in {d.chip["pins"][n] for n in names}] if net else []
        strangers += [r for r in d.ends(net, d.mcu) if d.kind(r) not in ("C", "TP", "L")]
        strangers += [r for r, o in d.across(net, "L") if not outputs & {o, *(n for _, n in d.across(o, "L"))}]
        if not net or net in supplies or strangers:
            wrong.append(f"{name} is on {net or 'nothing'} with {', '.join(strangers) or 'a supply'}")
            continue
        taken[net] = name
        values = d.farads(net).values()
        if len(d.caps(net)) < len(needs):
            wrong.append(f"{name} has {len(d.caps(net))} capacitors of {len(needs)}")
        elif len(needs) == 1:
            if abs(sum(values) / needs[0] - 1) > far:
                off.append(f"{name} has {sum(values) * 1e9:g} nF, not {needs[0] * 1e9:g}")
        else:
            off += [f"{name} has no {need * 1e9:g} nF" for need in needs if not any(abs(v / need - 1) <= far for v in values)]
    return "no" if wrong else "partial" if off else "yes", "; ".join(wrong + off) or f"all {len(dec_groups(d))} internal supplies have the right capacitors"


@check("dcdc")
def dcdc(d, lim):
    wrong, off, seen, unrated = [], [], [], []
    for name, (target, wanted) in d.chip["dcdc"].items():
        net, goal = nrf(d, name), vdd(d) if target == "VDD" else nrf(d, target)
        # Without its inductor an output is open.
        if not [r for r in d.ends(net, d.mcu) if d.kind(r) != "TP" and (d.fitted(r) or d.kind(r) not in ("R", "L", "C", "FB"))]:
            seen.append(f"{name} open")
            continue
        used, here = [], net
        while here != goal:  # Nordic puts two inductors in series on some chips
            step = [(r, o) for r, o in d.across(here, "L") if r not in used]
            if len(step) != 1 or {r for r in d.ends(here, d.mcu) if d.kind(r) != "TP"} - {step[0][0], *used}:
                break
            used.append(step[0][0])
            here = step[0][1]
        if here != goal or not used:
            wrong.append(f"{name} goes to {', '.join(sorted(d.ends(net, d.mcu)))}")
        elif name == "DCCH" and nrf(d, "VDDH") == vdd(d):
            wrong.append("DCCH is used in normal voltage mode")
        else:
            good = abs(sum(d.value(r) or 0 for r in used) / wanted - 1) <= lim["tolerance_percent"] / 100
            needs = lim["high_ma"] if name == "DCCH" else lim["min_ma"]
            ratings = [float(m[1]) * (1 if m[2].lower() == "ma" else 1000) for r in used if (m := re.search(r"(\d+(?:\.\d+)?)\s*(mA|A)\b", d.text(r), re.IGNORECASE))]
            good = good and min(ratings, default=needs) >= needs
            unrated += used if len(ratings) < len(used) else []
            (seen if good else off).append(f"{name} through {', '.join(f'{r}, {d.text(r)}' for r in used)}")
    if wrong:
        return "no", "; ".join(wrong)
    if unrated and not off:
        return LEFT, "; ".join(seen) + f": connected correctly, so check that {', '.join(unrated)} can carry {lim['min_ma']} mA ({lim['high_ma']} mA on DCCH)"
    return "partial" if off else "yes", "; ".join(off + seen)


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
        extra = sum(near(nrf(d, "VDDH")).values()) >= 4.2e-6 and any(v >= 1.9e-6 for v in large)
    found = f"{small} x 100 nF and {len(large)} of 1 uF or more near the chip" + ("" if extra else "; the high voltage mode capacitors fall short")
    if small >= lim["yes_100nf"] and len(large) >= lim["yes_1uf"] and extra:
        return "yes", found
    count = sum(v >= lim["smallest_nf"] * 0.99e-9 for v in values.values())
    return "partial" if count >= lim["partial_count"] else "no", f"{found}, {count} capacitors in all"


def own_vias(places: dict[str, tuple[float, float]], holes: dict[str, list[tuple[float, float]]], reach: float) -> set[str]:
    """The capacitors left without a via when each via serves one of them, sharing them out as well as possible.
    places: where each capacitor's pad is. holes: the vias on that pad's net."""
    near = {ref: sorted((h for h in holes[ref] if math.dist(h, at) <= reach), key=lambda h: math.dist(h, at)) for ref, at in places.items()}
    taken = {}

    def serve(ref, tried):
        for hole in near[ref]:
            if hole not in tried:
                tried.add(hole)
                if hole not in taken or serve(taken[hole], tried):
                    taken[hole] = ref
                    return True
        return False
    return {ref for ref in sorted(places) if not serve(ref, set())}


def decoupling(d: Design, chip: str, groups: list[tuple[str, ...]], lim: dict) -> dict:
    """How any chip's supply pins are decoupled. Pins in a group are joined and share a capacitor.
    Returns {group: (mm to its nearest capacitor, whether one within reach is joined to it on the chip's own layer)},
    and the capacitors within reach that lack a ground via, or a power via to a plane below, of their own."""
    pieces = {}

    def copper(pad):
        """The piece of copper that a pad is on, on its own layer."""
        key = pad["net"], pad["side"]
        if key not in pieces:
            pieces[key] = polygons(d.copper(*key))
        return next((p for p in pieces[key] if p.distance(Point(pad["x"], pad["y"])) < 0.05), None)
    pins, used = {}, {}
    for group in groups:
        found = []
        for pin in group:
            for pad in d.at.get((chip, pin), []):
                for ref in d.caps(pad["net"]):
                    own = d.pad(ref, pad["net"])
                    away = math.dist((pad["x"], pad["y"]), (own["x"], own["y"]))
                    joined = away <= lim["max_mm"] and own["side"] == pad["side"] and copper(pad) is not None and copper(pad) is copper(own)
                    found.append((away, joined))
                    if away <= lim["max_mm"]:
                        used[ref] = own
        pins[group] = min((f[0] for f in found), default=math.inf), any(f[1] for f in found)

    # Vias under the chip are its own ground, so they don't count for a capacitor.
    body = MultiPoint([(p["x"], p["y"]) for p in d.pads if p["ref"] == chip]).envelope
    near = [(x, y) for x, y, _ in d.board.holes if body.distance(Point(x, y)) <= 3 * max(lim["max_mm"], lim["via_mm"]) and not body.covers(Point(x, y))]
    holes = {net: d.net_holes(net, near) for net in {d.ground, *(p["net"] for p in used.values())}}

    def plane(pad):
        """Another layer where this net fills most of the area around the pad."""
        around = Point(pad["x"], pad["y"]).buffer(lim["via_mm"])
        return any(d.copper(pad["net"], n).intersection(around).area >= around.area / 2 for n in d.layers() if n != pad["side"])
    grounds = {ref: d.pad(ref, d.ground) for ref in used}
    powers = {ref: pad for ref, pad in used.items() if plane(pad)}
    return {"pins": pins, "capacitors": sorted(used), "planes": sorted(powers)} | {
        name: sorted(own_vias({r: (p["x"], p["y"]) for r, p in pads.items()}, {r: holes[p["net"]] for r, p in pads.items()}, lim["via_mm"]))
        for name, pads in (("no_ground_via", grounds), ("no_power_via", powers))}


def joined_to_capacitor(d: Design, chip: str, group: tuple[str, ...]) -> bool:
    """Whether copper on any layer joins one of these pins to a capacitor."""
    def piece(pad):
        return d.board.group_at(pad["x"], pad["y"], pad["side"])
    pads = [pad for pin in group for pad in d.at.get((chip, pin), [])]
    return any(piece(pad) in (None, *(piece(d.pad(ref, pad["net"])) for ref in d.caps(pad["net"]))) for pad in pads)


def judge_decoupling(d: Design, chip: str, must: dict[tuple[str, ...], str], supply: list[tuple[str, ...]], lim: dict) -> tuple[str, str]:
    """The answer for any chip. must: the groups of pins that each need a capacitor, with their names. supply: the
    other supply pins, of which lim's pins must be close to a capacitor and direct_pins joined to it on their layer."""
    result = decoupling(d, chip, [*must, *supply], lim)
    pins = result["pins"]
    worst = max(must, key=lambda g: pins[g][0], default=None)
    found = (f"furthest from its capacitor: {must[worst]}, {pins[worst][0]:.1f} mm; " if must else "") + "supply pins: " + ", ".join(f"{s:.1f}" for s in sorted(pins[g][0] for g in supply)) + " mm"
    if must and pins[worst][0] > lim["max_mm"] or sum(pins[g][0] <= lim["max_mm"] for g in supply) < lim["pins"]:
        return "no", found
    nets = {d.of[chip].get(p, "") for g in supply for p in g} - {""}
    if cut := [p for net in sorted(nets) for p in d.severed(net, [(chip, p) for g in supply for p in g])]:
        return "no", f"{found}; the copper doesn't join {', '.join(cut)} to its supply"
    if cut := [name for g, name in must.items() if not joined_to_capacitor(d, chip, g)]:
        return "no", f"{found}; the copper doesn't join {', '.join(cut)} to a capacitor"
    short = []
    if loose := [name for g, name in must.items() if not pins[g][1]]:
        short.append(f"{', '.join(loose)} not joined to a capacitor on the chip's layer")
    direct = sum(pins[g][1] for g in supply)
    found += f"; {direct} of {len(supply)} supply pins joined to a capacitor on the chip's layer"
    if direct < lim["direct_pins"]:
        short.append("too few supply pins joined that way")
    for key, kind in (("no_ground_via", "ground"), ("no_power_via", "power")):
        if result[key]:
            short.append(f"no {kind} via of its own within {lim['via_mm']} mm: {', '.join(result[key])}")
    return ("partial", f"{found}; {'; '.join(short)}") if short else ("yes", found)


@check("capacitor_placement")
def capacitor_placement(d, lim):
    pin = d.chip["pins"]
    # Joined pins that share one capacitor only need it beside one of them.
    dec = {tuple(pin[n] for n in g): " and ".join(g) for names, needs in dec_groups(d) for g in ([(n,) for n in names] if len(needs) > 1 else [names])}
    return judge_decoupling(d, d.mcu, dec, [(p,) for p in (*d.chip["vdd"], pin["VDDH"])], lim)


def connector_nets(d: Design, *contacts: str) -> set[str]:
    return {net for pin, net in d.of[d.usb].items() if set(pin_names(pin)) & set(contacts)}


@check("usb_supply")
def usb_supply(d, lim):
    if usb_unused(d) and not d.chip["usb_needed"]:
        return "n/a", f"the {d.chip_name}'s USB isn't used"
    net, source = nrf(d, "VBUS"), connector_nets(d, "A4", "A9", "B4", "B9") - {""}
    while more := {o for n in source for _, o in d.across(n, "FB F L") if o != d.ground} - source:
        source |= more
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
    if usb_unused(d) and not d.chip["usb_needed"]:
        return "n/a", f"the {d.chip_name}'s USB isn't used"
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
    return next((r for r in sorted(d.ends(nrf(d, a), d.mcu) & d.ends(nrf(d, b), d.mcu)) if d.kind(r) in ("X", "Y", "XTAL") or (d.kind(r) in ("U", "Q") and re.search(r"\d\s*[Mk]Hz|32[.,]?768", d.text(r), re.IGNORECASE))), None)


@check("hfxo_crystal")
def hfxo_crystal(d, lim):
    ref = crystal(d, "XC1", "XC2")
    if not ref or nrf(d, "XC1") == nrf(d, "XC2"):
        return "no", "no crystal between XC1 and XC2"
    match = re.search(r"(\d+(?:\.\d+)?)\s*MHz", d.text(ref), re.IGNORECASE)
    if match and float(match[1]) != 32:
        return "no", f"{ref} is {match[0]}"
    rated = re.search(r"(\d+(?:\.\d+)?)\s*pF", d.text(ref), re.IGNORECASE)
    load = max(sum(d.farads(nrf(d, n)).values()) for n in ("XC1", "XC2")) * 1e12 / 2 + 2
    if rated and load > lim["overload"] * float(rated[1]):
        return "no", f"{ref} is made for {rated[0]} and its capacitors load it with {load:g} pF"
    return LEFT, f"{ref} [{d.text(ref)}] is connected correctly: read its load, tolerance and resistance from the datasheet"


@check("hfxo_load")
def hfxo_load(d, lim):
    values = [sum(d.farads(nrf(d, n)).values()) * 1e12 for n in ("XC1", "XC2")]
    if values == [0, 0]:
        return ("yes", "no external capacitors") if d.chip["crystal_capacitors_inside"] else ("no", f"no capacitors, and the {d.chip_name} has none inside")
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
    far = max(d.nearest([p], d.at[d.mcu, d.chip["pins"][n]]) for p, n in zip(pads, ("XC1", "XC2")))
    own = [d.copper(n, pads[0]["side"]) for n in nets]
    faults = []
    if pads[0]["side"] != d.at[d.mcu, d.chip["pins"]["XC1"]][0]["side"] or any(c.intersects(Point(x, y)) for c in own for x, y, _ in d.board.holes):
        faults.append("changes layer")
    body = MultiPoint([(p["x"], p["y"]) for p in d.pads if p["ref"] == ref]).envelope.buffer(0.01)
    side = pads[0]["side"]
    for layer in (side, *d.below(side)[:1]):
        quiet = unary_union([d.copper(d.ground, layer), *(d.copper(n, layer) for n in nets)])
        if any(p.intersects(body) and not p.intersects(quiet) for p in d.board.copper[layer]):
            faults.append(f"another signal crosses it on {layer}")
    # Both sides need the same stray capacitance, and that goes with the length of track, branches included.
    lengths = [unary_union([LineString([t[1:3], t[3:5]]) for t in tracks_of(d, [n])]).length for n in nets]
    if all(lengths) and abs(lengths[0] - lengths[1]) > lim["match_mm"]:
        faults.append(f"its tracks are {lengths[0]:.1f} and {lengths[1]:.1f} mm long")
    found = f"{ref} is {far:.1f} mm from the pins" + "".join(f"; {f}" for f in faults)
    if far <= lim["yes_mm"] and not faults:
        return "yes", found
    return "partial" if far <= lim["partial_mm"] and len(faults) <= (far <= lim["yes_mm"]) else "no", found


@check("lfxo")
def lfxo(d, lim):
    ref = crystal(d, "XL1", "XL2")
    if ref:
        text, outside = d.text(ref), [sum(d.farads(nrf(d, n)).values()) * 1e12 for n in ("XL1", "XL2")]
        found = f"{ref} [{text}] is on XL1 and XL2 with {outside[0]:g} and {outside[1]:g} pF"
        faults = []
        if outside == [0, 0] and not d.chip["crystal_capacitors_inside"]:
            faults.append(f"the {d.chip_name} has no capacitors inside")
        elif abs(outside[0] - outside[1]) > 0.1 * max(outside):
            faults.append("they aren't equal")
        # A text with two figures may give the shunt capacitance too, so only a lone one is sure to be the load.
        rated = re.findall(r"(\d+(?:\.\d+)?)\s*pF", text, re.IGNORECASE)
        if len(rated) == 1:
            load = float(rated[0])
            if load > lim["load_pf"]:
                faults.append(f"its load is over {lim['load_pf']} pF")
            if any(outside) and max(abs(c - (2 * load - 5)) for c in outside) > lim["margin_pf"]:
                faults.append(f"it needs about {2 * load - 5:g} pF each")
        resistance = re.search(r"(\d+(?:\.\d+)?)\s*k\s*(?:ohms?|[Ω\u2126])", text, re.IGNORECASE)
        if resistance and float(resistance[1]) > lim["kohm"]:
            faults.append(f"its resistance is over {lim['kohm']} kohm")
        if faults:
            return "partial", f"{found}, but {' and '.join(faults)}"
        return LEFT, f"{found}: read its load capacitance, shunt capacitance (up to {lim['shunt_pf']} pF) and series resistance (up to {lim['kohm']} kohm) from the datasheet"
    stray = [r for r in d.bom if re.search(r"32[.,]?768", d.text(r))]
    return ("no", f"{stray[0]} isn't between XL1 and XL2") if stray else ("n/a", "no 32.768 kHz crystal")


def matching(d: Design) -> dict:
    """The matching parts from ANT outwards (None where one is missing), and the nets from ANT to the RF line."""
    kinds = [k for k, *_ in d.chip["match"] or [("C",), ("L",), ("C",)]]
    parts, nets = [], [nrf(d, "ANT")]
    for i, kind in enumerate(kinds):
        if kind == "C":  # the last place may be empty
            parts.append(next((r for r, o in d.across(nets[-1], "C", fitted=i < len(kinds) - 1) if o == d.ground), None))
            continue
        coil, beyond = next(((r, o) for r, o in d.across(nets[-1], "L") if o not in (d.ground, *nets)), (None, None))
        parts.append(coil)
        if not coil:
            return {"parts": parts + [None] * (len(kinds) - i - 1), "kinds": kinds, "nets": nets, "complete": False}
        nets.append(beyond)
    needed = parts if d.chip["match"] else parts[:-1]
    return {"parts": parts, "kinds": kinds, "nets": nets, "complete": None not in needed}


@check("rf_match")
def rf_match(d, lim):
    m = matching(d)
    listed = ", ".join(r or f"{'capacitor' if k == 'C' else 'inductor'} missing" for r, k in zip(m["parts"], m["kinds"]))
    if not m["complete"]:
        return "no", f"from ANT: {listed}"
    limits = d.chip["match"] or [("C", lim["c_min_pf"], lim["c_max_pf"]), ("L", lim["l_min_nh"], lim["l_max_nh"]), ("C", 0, lim["last_max_pf"])]
    values = [(d.value(r) or 0) * (1e12 if k == "C" else 1e9) if r and d.fitted(r) else 0 for r, k in zip(m["parts"], m["kinds"])]
    good = all(low - 1e-6 <= v <= high + 1e-6 for v, (_, low, high) in zip(values, limits))
    return "yes" if good and None not in m["parts"] else "partial", f"from ANT: {listed}, with " + ", ".join(
        f"{v:g} {'pF' if k == 'C' else 'nH'}" for v, k in zip(values, m["kinds"]))


@check("rf_match_ground")
def rf_match_ground(d, lim):
    name = d.chip["match_ground"]
    if not name:
        return "n/a", f"Nordic asks for no such pin on the {d.chip_name}"
    first = matching(d)["parts"][0]
    if not first:
        return "no", "no first capacitor"
    end, j31 = d.pad(first, d.ground), d.at[d.mcu, name]
    here = Point(end["x"], end["y"])
    piece = next((p for p in d.board.copper[end["side"]] if p.intersects(here)), None)
    if not j31 or piece is None or not piece.intersects(Point(j31[0]["x"], j31[0]["y"])) or j31[0]["net"] != d.ground:
        return "no", f"{first}'s ground doesn't join {name} on the chip's layer"
    if not piece.intersects(die_box(d).buffer(-0.2)):
        return "no", f"{name} doesn't join the die pad on the chip's layer"
    rest = piece.difference(die_box(d).buffer(0.05)).difference(Point(j31[0]["x"], j31[0]["y"]).buffer(0.3))
    local = next((p for p in getattr(rest, "geoms", [rest]) if p.intersects(here)), None)
    if local is None:
        return LEFT, f"the copper at {name} couldn't be separated"
    vias = sum(local.intersects(Point(x, y)) for x, y, _ in d.board.holes)
    return "partial" if vias or local.area > lim["local_mm2"] else "yes", f"{first} joins {name}; its local copper is {local.area:.1f} mm2 with {vias} vias"


@check("rf_match_layout")
def rf_match_layout(d, lim):
    m = matching(d)
    if not m["complete"]:
        return "no", "the matching network isn't complete"
    chip = d.at[d.mcu, d.chip["pins"]["ANT"]]
    pads, steps, at, last = [], [], chip, 0
    for ref, kind in zip(m["parts"], m["kinds"]):
        if ref:
            near = d.pad(ref, m["nets"][last])
            steps.append(d.nearest([near], at))
            last += kind == "L"
            at = [d.pad(ref, m["nets"][last])]
            pads += [near, *at]
    near = LineString([(p["x"], p["y"]) for p in pads]).buffer(0.5)
    vias = [1 for x, y, _ in d.board.holes for n in m["nets"] if d.copper(n, pads[0]["side"]).intersects(Point(x, y)) and near.contains(Point(x, y))]
    whole = None not in m["parts"]
    found = "steps of " + ", ".join(f"{s:.1f}" for s in steps) + f" mm, {len(vias)} vias" + ("" if whole else ", no last place")
    if vias or len({p["side"] for p in (*pads, chip[0])}) > 1:
        return "no", found
    return next((level for level in ("yes", "partial") if max(steps) <= lim[f"{level}_mm"] and (level == "partial" or whole)), "no"), found


def rf_nets(d: Design) -> list[str]:
    """The RF line: from the end of the matching network through series parts to the first switch."""
    m = matching(d)
    if not m["complete"]:
        return []
    queue = [[m["nets"][-1]]]
    while queue:
        nets = queue.pop(0)
        if d.ends(nets[-1]) & d.switches:
            return nets
        queue += [nets + [o] for _, o in d.across(nets[-1], "C R L") + d.jumps(nets[-1]) if o not in (d.ground, *nets, *m["nets"])]
    return m["nets"][-1:]


@check("rf_clear_below")
def rf_clear_below(d, _):
    if not rf_nets(d):
        return "no", "no RF line from ANT"
    nets = [*matching(d)["nets"][:-1], *rf_nets(d)]
    side = d.at[d.mcu, d.chip["pins"]["ANT"]][0]["side"]
    path = unary_union([d.copper(n, side) for n in nets])
    parts = [r for n in nets for r, o in d.across(n, "C L R", fitted=False) + d.jumps(n) if o in (*nets, d.ground)]
    path = path.union(unary_union([LineString([(p["x"], p["y"]) for p in d.pads if p["ref"] == r and p["net"] in (*nets, d.ground)]).buffer(0.2) for r in set(parts)]))
    solid, crossings, seen = None, [], []
    own = {d.board.group_at(p["x"], p["y"], p["side"]) for n in (*nets, d.ground) for p in d.on[n]}
    for layer in d.below(side):
        for (where, piece), group in zip(d.board.nodes, d.board.group):
            if where == layer and group not in own and piece.intersects(path):
                crossings.append((layer, solid is None, group))
        ground = d.solid(d.ground, layer)
        if solid is None and path.difference(ground).area <= 0.01 * path.area:
            solid = layer
            seen.append(f"unbroken ground on {layer}")
    if not solid:
        return "no", "no layer has unbroken ground under the whole path"
    between = {g: layer for layer, before, g in crossings if before}
    if between:
        return "no", f"{len(between)} other nets cross between the line and its ground, on {', '.join(sorted(set(between.values())))}"
    return "yes", f"{seen[0]}, and nothing crosses above it"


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
    drawn = {n: unary_union([LineString([t[1:3], t[3:5]]).buffer(t[5] / 2) for t in lines if t[0] == n]) for n in ("top", "bottom")}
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
                if drawn[layer].covers(LineString([(x, y), (x - sign * uy * (width / 2 + 0.1), y + sign * ux * (width / 2 + 0.1))])):
                    continue  # a bend: the line itself is on this side, so judge by the other
                # A shorted stub makes the line and ground one piece of copper, so look for the first gap along the ray.
                edge = width / 2
                for start, end in sorted(tuple(sorted(Point(x, y).distance(Point(c)) for c in (p.coords[0], p.coords[-1]))) for p in parts_of(ray.intersection(ground))):
                    if start > edge + 0.02:
                        gaps.append(start - edge)
                        break
                    edge = max(edge, end)
                else:
                    gaps.append(3.0)
            gaps = gaps or [3.0]
            depth = next((heights[n] for n in d.below(layer) if n in heights and d.solid(d.ground, n).contains(Point(x, y))), None)
            weight = length / count
            lengths["all"] += weight
            if depth is None:
                bare += weight
                continue
            ohms.append((sum(impedance(width, gap, *depth) for gap in gaps) / len(gaps), weight))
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
    if guarded:  # rf_clear_below marks a gap in the ground, so don't take it off twice
        covered = found["mm"] - found["bare"]
        found["share"], full = (lambda low, high, share=found["share"]: share(low, high) * full), found["mm"] / covered
        found["guarded"] *= full
    share = lim["share_percent"] / 100
    good, fair = found["share"](lim["yes_min_ohm"], lim["yes_max_ohm"]), found["share"](lim["partial_min_ohm"], lim["partial_max_ohm"])
    middle = sorted(z for z, _ in found["ohms"])[len(found["ohms"]) // 2]
    text = f"{found['mm']:.0f} mm, middle value {middle:.0f} ohm, {good:.0%} within the limits, {found['bare']:.1f} mm without ground below"
    if guarded:
        text += f", {found['guarded']:.0%} with ground and vias on both sides"
    if good >= share and (guarded or found["bare"] < 0.01 * found["mm"]) and (not guarded or found["guarded"] >= share):
        return "yes", text
    return "partial" if fair >= share else "no", text


@check("rf_line")
def rf_line(d, lim):
    nets = rf_nets(d)
    parts = {r for n in nets for r, _ in d.across(n, fitted=False)} | d.switches
    return judge_line(d, tracks_of(d, nets), lim, True, [p for p in d.pads if p["ref"] in parts and p["net"] in nets]) if nets else ("no", "no RF line from ANT")


def die_box(d: Design):
    """The die pad, taken to end just inside the inner row of pins."""
    pads = [p for p in d.pads if p["ref"] == d.mcu]
    centre = next(p for p in pads if p["pin"] in d.chip["die_pad"])
    half = min(max(abs(p["x"] - centre["x"]), abs(p["y"] - centre["y"])) for p in pads if p["pin"] not in d.chip["die_pad"]) - 0.35
    return box(centre["x"] - half, centre["y"] - half, centre["x"] + half, centre["y"] + half)


@check("die_pad_vias")
def die_pad_vias(d, lim):
    pad = next((p for p in d.pads if p["ref"] == d.mcu and p["pin"] in d.chip["die_pad"]), None)
    if not pad or pad["net"] != d.ground:
        return "no", "the die pad isn't on ground"
    count = sum(die_box(d).contains(Point(h)) for h in d.ground_holes())
    return "yes" if count >= lim["yes"] else "partial" if count >= lim["partial"] else "no", f"{count} vias in the die pad"


@check("nc_pins")
def nc_pins(d, lim):
    if not d.chip["to_ground"]:
        return "n/a", f"the {d.chip_name} has no such pins"
    loose = [p for p in d.chip["to_ground"] if d.of[d.mcu].get(p) != d.ground]
    return "yes" if not loose else "partial" if len(loose) <= lim["partial_missing"] else "no", f"not on ground: {', '.join(loose) or 'none'}"


@check("ground_plane")
def ground_plane(d, lim):
    m, refs = matching(d), {d.mcu, crystal(d, "XC1", "XC2")}
    refs |= set(m["parts"]) | {r for names, _ in dec_groups(d) for n in (*names, "VDDH") for r in d.caps(nrf(d, n))}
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
        return "no", f"ground without tracks covers at most {best:.0%} of the area" if best else "tracks cross the area on every layer"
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



@check("debug_port")
def debug_port(d, _):
    clock, data, supply = nrf(d, "SWDCLK"), nrf(d, "SWDIO"), vdd(d)

    def reach(net):
        return {r for n in {net, *(o for _, o in d.across(net, "R"))} for r in d.ends(n, d.mcu) if d.connector(r) or d.kind(r) == "TP"} if net else set()
    both = {r for r in reach(clock) & reach(data) if d.kind(r) not in ("TP",)}
    for ref in sorted(both):
        nets = set(d.of[ref].values())
        if d.ground in nets:
            return "yes" if supply in nets else "partial", f"{ref} has SWDCLK, SWDIO and ground" + (" and VDD" if supply in nets else " but not VDD")
    if reach(clock) and reach(data):
        return LEFT, f"only on pads ({', '.join(sorted(reach(clock) | reach(data)))}): are they grouped and labelled?"
    beyond = [{r for n in {net, *(o for _, o in d.across(net, "R"))} for r in d.ends(n, d.mcu) if d.kind(r) != "R"} if net else set() for net in (clock, data)]
    if all(beyond):
        return LEFT, f"SWDCLK and SWDIO reach {', '.join(sorted(beyond[0] | beyond[1]))}: can a debugger be connected there?"
    return "no", "SWDCLK or SWDIO isn't brought out"


def controls(d: Design) -> dict[str, set[str]]:
    """The nets on the antenna switches that some logic drives, with what drives them. A resistor may be in the way."""
    found = {}
    gpio = {d.of[d.mcu].get(p, "") for p in d.chip.get("gpio", ())} - {""}

    def chips(net):
        return {r for r in d.ends(net) if d.kind(r) in ("U", "IC") and r not in d.switches}

    def driven(net):
        """Only a GPIO or logic is behind its resistor, so its capacitor is a filter."""
        return not chips(net) and any(o in gpio or any(logic(d, r) for r in chips(o)) for _, o in d.across(net, "R") if o != d.ground)
    # A supply has decoupling. One without is told by its name, but only if no chip is on it, because lines get names like SW1V1.
    supplies = {d.ground, vdd(d) if d.chip else ""} | {n for n in d.on if sum(d.farads(n).values()) >= 9e-9 and not driven(n)}
    supplies |= {n for n in d.on if d.volts(n) and not driven(n) and not chips(n)}
    for net in {n for s in d.switches for n in d.of[s].values()} - supplies - {""}:
        nets = {net} | {o for _, o in d.across(net, "R") if o not in supplies}
        drivers = {r for n in nets for r in chips(n)}
        if drivers and not any(o for _, o in d.across(net, "C") if o != d.ground):
            found[net] = drivers
    return found


def logic(d: Design, ref: str) -> str:
    """'plain' for gates and decoders, 'clocked' for registers and expanders, otherwise ''."""
    text = d.text(ref)
    if ref == d.wifi or EXPANDER.search(text):
        return "clocked"
    numbers = re.findall(r"(?:74|54)[A-Z]{1,5}(?:\dG)?(\d{2,4})|NC7[A-Z]{1,3}(\d{2,4})|(?:CD|HEF)(4\d{3})", text, re.IGNORECASE)
    kinds = {"clocked" if n in CLOCKED else "plain" if n in PLAIN else "" for n in map("".join, numbers)}
    return kinds.pop() if len(kinds) == 1 else ""


@check("antenna_control")
def antenna_control(d, lim):
    lines = controls(d)
    if not lines:
        return "no", "no chip drives the antenna switches"

    def gpio_on(nets):
        nets = {m for n in nets for m in (n, *(o for _, o in d.across(n, "R")))}
        return {p for p, n in d.of[d.mcu].items() if n in nets and p in d.chip["gpio"]}
    chips = {r for rs in lines.values() for r in rs - {d.mcu}}
    behind = {n: r for n, r in lines.items() if d.mcu not in r}
    bad = [f"{n} ({', '.join(sorted(r))})" for n, r in sorted(behind.items()) if any(logic(d, c) == "clocked" for c in r)]
    if bad:
        return "no", f"not driven by the {d.chip_name}, or through clocked logic: {', '.join(bad)}"
    unsure = sorted(c for c in chips if logic(d, c) != "plain" or not gpio_on(set(d.of[c].values()) - {d.ground, vdd(d)}))
    if unsure:
        return LEFT, f"{', '.join(f'{c} [{d.text(c)}]' for c in unsure)} is on these lines: is it logic without a clock, driven only by the {d.chip_name}?"
    gpio = gpio_on(lines) | gpio_on({n for c in chips for n in d.of[c].values()} - {d.ground, vdd(d)})
    found = f"{len(gpio)} GPIOs drive {len(lines)} control lines" + (f", some through {', '.join(sorted(chips))}" if chips else "")
    if len(gpio) <= lim["max_gpio"]:
        return "yes" if gpio else "no", found
    if chips or len(gpio) - len(d.switches) <= lim["max_gpio"]:
        return LEFT, f"{found}: do more than {lim['max_gpio']} of them change between antennas, leaving out enable pins?"
    return "no", found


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
        return "partial" if drivers and resistor else "no", "no pull-up on EN" + (", but the radio chip drives it" if drivers else "")
    if up is None:
        return "partial", "EN is tied straight to 3.3 V, with no delay"
    delay = up * total * 1e3
    return "yes" if lim["min_ms"] <= delay <= lim["max_ms"] else "partial", f"{up:g} ohm and {total * 1e6:g} uF, {delay:g} ms"


def can_pull_low(d: Design, net: str) -> bool:
    near = {net} | {o for r, o in d.across(net, "R") if (d.value(r) or 1e9) <= 2200}
    return any(d.kind(r) in ("SW", "S", "K", "TP", *LINKS) or d.connector(r) or r == d.mcu for n in near for r in d.ends(n, d.wifi))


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
    if all(any(d.connector(r) for r in s) for s in reach):
        return "yes", "U0TXD and U0RXD reach a connector"
    if all(d.mcu in s for s in reach):
        ready = all(esp(d, n) and d.mcu in d.ends(esp(d, n)) for n in ("IO9", "EN"))
        return "yes" if ready else "partial", "U0TXD and U0RXD reach the radio chip" + ("" if ready else ", but not GPIO9 and EN")
    if all(any(d.kind(r) == "TP" for r in s) for s in reach):
        return LEFT, "U0TXD and U0RXD are only on test points: are they labelled?"
    if all(s - {r for r in s if d.kind(r) in ("R", "C", "D", "LED")} for s in reach):
        return LEFT, f"U0TXD and U0RXD reach {', '.join(sorted(reach[0] | reach[1]))}: can they program it?"
    return "no", "no way to program the ESP32-C3"


@check("wifi_link")
def wifi_link(d, _):
    absent = [r for r in (d.mcu, d.wifi) if not d.fitted(r)]
    if absent:
        return "no", f"not in the BOM: {', '.join(map(str, absent))}"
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


def usb_pair(d: Design, neck: float = 0.0, reach: float = 1.0) -> dict | None:
    """Where D+ and D- run side by side, no more than reach apart, and the impedance there, sampled each 0.25 mm.
    What is within neck mm of a pad on these nets is left out."""
    plus, minus = ([m for n in connector_nets(d, *c) - {""} for m in line_to_usb(d, n, 33)] for c in (("A6", "B6"), ("A7", "B7")))
    pads = [(p["x"], p["y"]) for n in (*plus, *minus) for p in d.on[n]]
    total = beside = bare = 0.0
    ohms = []
    for layer, x1, y1, x2, y2, width in tracks_of(d, plus):
        length = math.dist((x1, y1), (x2, y2))
        if length < 0.05:
            continue
        ux, uy = (x2 - x1) / length, (y2 - y1) / length
        other = unary_union([d.copper(n, layer) for n in minus if n in d.on])
        ground, heights = d.copper(d.ground, layer), d.heights(layer)
        count = max(1, round(length / 0.25))
        for i in range(count):
            x, y = x1 + ux * (i + 0.5) * length / count, y1 + uy * (i + 0.5) * length / count
            if any(math.dist((x, y), p) < neck for p in pads):
                continue
            total += length / count

            def hits(sign, copper, far):
                """Where copper starts and ends along a ray to one side."""
                ray = LineString([(x, y), (x - sign * uy * far, y + sign * ux * far)])
                return sorted(tuple(sorted(Point(x, y).distance(Point(c)) for c in (p.coords[0], p.coords[-1]))) for p in parts_of(ray.intersection(copper)))
            sides = [(hits(s, other, width / 2 + reach), s) for s in (1, -1)]
            sides = [(h[0], s) for h, s in sides if h]
            if not sides:
                continue
            (start, end), sign = min(sides)
            if any(a < start for a, _ in hits(sign, ground, start)):
                continue  # ground runs between them
            beside += length / count
            depth = next((heights[n] for n in d.below(layer) if n in heights and d.solid(d.ground, n).contains(Point(x, y))), None)
            if depth is None:
                bare += length / count
                continue
            own = next((a - width / 2 for a, _ in hits(-sign, ground, width / 2 + 2)), 2.0)
            mate = next((a - end for a, _ in hits(sign, ground, end + 2) if a > end), 2.0)
            shape = (round(width, 2), round(max(start - width / 2, 0.05), 2), round(max((own + mate) / 2, 0.05), 1 if own + mate > 1 else 2), round(depth[0], 3), round(depth[1], 2))
            ohms.append((pair_impedance(*shape), length / count))
    if not ohms:
        return None
    return {"mm": total, "beside": beside, "bare": bare, "ohms": ohms, "middle": sorted(z for z, _ in ohms)[len(ohms) // 2]}


@check("usb_routing")
def usb_routing(d, lim):
    near = {m for n in connector_nets(d, "A6", "B6") - {""} for m in line_to_usb(d, n, 33)}
    host = d.mcu if set(d.of[d.mcu].values()) & near else d.wifi
    lengths = []
    for contacts in (("A6", "B6"), ("A7", "B7")):
        nets = {m for n in connector_nets(d, *contacts) - {""} for m in line_to_usb(d, n, 33)}
        lengths.append(sum(math.dist((x1, y1), (x2, y2)) for layer, x1, y1, x2, y2, _ in d.board.tracks
                           if any(d.copper(n, layer).intersects(Point((x1 + x2) / 2, (y1 + y2) / 2)) for n in nets)))
    pair = usb_pair(d, lim["neck_mm"]) or usb_pair(d)  # a very short route may be all ends
    straight = d.nearest([p for p in d.pads if p["ref"] == d.usb], [p for p in d.pads if p["ref"] == host])
    found = f"{lengths[0]:.0f} mm of D+ and {lengths[1]:.0f} mm of D- track in all, branches included"
    if pair:
        inside = sum(w for z, w in pair["ohms"] if lim["min_ohm"] <= z <= lim["max_ohm"]) / pair["beside"]
        found += (f"; away from its pads, D+ is {pair['mm']:.0f} mm long and beside D- for {pair['beside'] / pair['mm']:.0%} of that, at {pair['middle']:.0f} ohm (middle value, by field solution with solder mask and side ground)"
                  f", {inside:.0%} of it within {lim['min_ohm']} to {lim['max_ohm']} ohm, with {pair['bare']:.1f} mm of that over no ground")
    return ("no", f"{found}; the connector is {straight:.0f} mm away") if straight > lim["max_mm"] else (LEFT, f"{found}: judge its length matching, spacing, vias and ground")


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


@check("unused_antennas")
def unused_antennas(d, _):
    antennas = d.array.get("antennas", [])
    if not d.switches or not antennas:
        return LEFT, "design.json lists no switches, or array.json no antennas"

    def joined(net):
        """The switches on a net, or beyond one part in series with it."""
        return {r for n in {net, *(o for _, o in d.across(net, "C R L") if o != d.ground)} for r in d.ends(n)} & d.switches
    notes = []
    for ref in sorted(d.switches, key=lambda r: (len(r), r)):
        names = [a["name"] for a in antennas if a["switch"][0] == ref]
        others = {o for net in d.of[ref].values() if net not in ("", d.ground) and not d.volts(net) and net not in controls(d) for o in joined(net)} - {ref}
        notes.append(f"{ref} [{d.text(ref)}] has {', '.join(names) or 'no antennas'}" + (f" and is joined to {', '.join(sorted(others))}" if others else ""))
    return LEFT, "; ".join(notes) + ": what do the unselected ports of each do?"


@check("vna_link")
def vna_link(d, lim):
    vna = d.roles.get("vna")
    if not vna or vna not in d.of:
        return "no", "no VNA connector"
    centre = next((n for n in d.of[vna].values() if n and n != d.ground), "")
    ant = nrf(d, "ANT") if d.chip else ""
    if not ant:
        return LEFT, "the radio chip isn't in this script's table, so trace this by hand"

    def paths(start):
        queue, found = [([start], [])], []
        while queue:
            nets, parts = queue.pop(0)
            if d.ends(nets[-1]) & d.switches:
                found.append((nets, parts))
                continue
            queue += [(nets + [o], parts + [r]) for r, o in sorted({*d.across(nets[-1], "C R L", fitted=False), *d.jumps(nets[-1])}) if o not in (d.ground, ant, centre, *nets)]
        return min(found, key=lambda f: len(f[1]), default=None)
    radio, port = paths(ant), paths(centre)
    if not radio or not port:
        return "no", f"no path from the {'radio' if not radio else 'VNA connector'} to the switches"
    for link in set(radio[1]) & set(port[1]):
        before = [nets[parts.index(link)] for nets, parts in (radio, port)]
        if d.kind(link) in LINKS and before[0] != before[1]:
            return "yes", f"{link} joins the switches to one or the other"
    own = [[r for r in a[1] if r not in b[1] and d.kind(r) in ("R", "C", "L", *LINKS)] for a, b in ((radio, port), (port, radio))]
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


@check("manual_select")
def manual_select(d, _):
    kinds = ("SW", "S", "TP", *LINKS)
    lines = controls(d)
    missing = [n for n in lines if not any(d.kind(r) in kinds or d.connector(r) for m in {n, *(o for _, o in d.across(n, "R") if o != d.ground)} for r in d.ends(m))]
    if missing or not lines:
        return "no", f"no jumper or pad on: {', '.join(sorted(missing)) or 'any control line'}"
    return LEFT, f"all {len(lines)} control lines reach a jumper or pad: can each be set high and low without a clash?"


# ---- running it ----

def answer(design: Design, checklists: dict[str, dict], skip: set[str] = frozenset()) -> dict[str, dict]:
    """{kind: {"items": [...], "left": {...}}}: settled answers, and measurements for what is left to reviewers."""
    results = {}
    for kind, checklist in checklists.items():
        items, left = [], {}
        for item in checklist["items"]:
            name = item["id"]
            if name in skip or kind in skip:
                given = "n/a", "not part of this board's brief"
            elif kind == "nrf5340" and not design.chip:
                given = LEFT, f"no chip with known pins found ({', '.join(CHIPS)}), so trace this by hand"
            elif name.startswith("wifi_") and name in CHECKS and not (design.wifi and module(design)) and not (name == "wifi_link" and design.wifi in design.of and not design.fitted(design.wifi)):
                given = LEFT, "not a module whose pins this script knows"
            elif name not in CHECKS:
                given = LEFT, "needs a datasheet or a judgement"
            else:
                try:
                    given = CHECKS[name](design, item.get("limits", {}) | design.chip.get("limits", {}).get(name, {}))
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
    # KiCad gives an open pin a net of its own, such as unconnected-(U5-D+-Pad13).
    pads = [{"ref": r["ref"], "pin": r["pin"], "net": "" if r["net"].startswith("unconnected-(") else r["net"], "x": float(r["x_mm"]), "y": float(r["y_mm"]), "side": r["side"].lower()} for r in rows("netlist.csv")]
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
