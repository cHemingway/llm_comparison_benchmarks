"""A finished board as its netlist, BOM and copper together, to ask what is connected to what.

It goes by the netlist's nets, and checks them against the copper where that matters. circuit.py goes by the copper alone.
"""

import collections
import csv
import json
import math
import re
from pathlib import Path

from shapely.geometry import MultiPoint, Point, Polygon
from shapely.ops import unary_union

from .copper import Board, polygons
from .layout import read_tracks
from .values import number

LINKS = ("JP", "SB", "SJ")
HEADERS = ("J", "P", "CN", "CON", "CONN", "X", "H", "HDR", "TC")
CONNECTOR = re.compile(r"SWD|JTAG|DBG|DEBUG|CONN|HEADER|HDR|SOCKET|TAG-?CONNECT|POGO|JST|MOLEX", re.IGNORECASE)
OTHER_PARTS = ("", "R", "RN", "C", "L", "FB", "F", "D", "LED", "Q", "U", "IC", "Y", "XTAL", "SW", "S", "K", "TP", "TVS", "ESD", "BT", "ANT", "AE", "FID", "MH", *LINKS)
GROUND = re.compile(r"^/?(.*/)?(P|A|D)?GND\w*$|^VSS$", re.IGNORECASE)


class Design:
    """pads: the netlist's rows. bom: each part's row. roles: which part is the mcu, usb, wifi or power_input, and the switches, from design.json.
    stackup: copper and laminate from top to bottom. chips: what checks may know of each chip by name, with "vdd" pins and other "pins" by name.
    crystals: the load capacitance, in farads, that crystals of these names are made for, where a BOM may not say.
    ground: the chip's, for a board with more than one or with nets named otherwise. through: protection parts that a line goes in and out of,
    as a pattern for the BOM's text and the pairs of pins."""

    ROLES = ("mcu", "wifi", "usb", "power_input")  # and the switches
    SWITCH = "switch"  # what a reviewer is told they are

    def __init__(self, pads: list[dict], bom: dict[str, dict], roles: dict, board=None, stackup: list[dict] | None = None, chips: dict[str, dict] | None = None,
                 ground: str = "", crystals: dict[str, float] | None = None, through: list[tuple] = ()):
        self.crystals, self.through = crystals or {}, through
        self.pads, self.bom, self.roles, self.board, self.stackup, chips = pads, bom, roles, board, stackup or [], chips or {}
        self.of, self.on = collections.defaultdict(dict), collections.defaultdict(list)
        self.at = collections.defaultdict(list)
        for pad in pads:
            self.of[pad["ref"]].setdefault(pad["pin"], pad["net"])
            self.at[pad["ref"], pad["pin"]].append(pad)
            if pad["net"]:
                self.on[pad["net"]].append(pad)
        grounds = [n for n in self.on if GROUND.match(n)]
        self.ground = ground or max(grounds, key=lambda n: len(self.on[n]), default="")
        self.mcu, self.wifi, self.usb = (roles.get(k) for k in ("mcu", "wifi", "usb"))
        self.switches = set(roles.get("switches", []))
        # The same chip is sold in other packages, so half of the pin names must fit. Pins on no net may have no row.
        self.chip_name = next((n for n, c in chips.items() if n.lower() in self.text(self.mcu).lower()
                               and 2 * len({*c["vdd"], *c["pins"].values()} & set(self.of[self.mcu])) >= len({*c["vdd"], *c["pins"].values()})), "")
        self.chip = chips.get(self.chip_name, {})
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

    # the main chip
    def net(self, name: str) -> str:
        """The net on one of the chip's named pins."""
        return self.of[self.mcu].get(self.chip["pins"].get(name), "")

    def vdd(self) -> str:
        """The net that most of the chip's supply pins are on."""
        return collections.Counter(self.of[self.mcu].get(p, "") for p in self.chip["vdd"]).most_common(1)[0][0]

    def pull(self, net: str, rail: str) -> float | None:
        """The resistance from a net to a rail, through one resistor."""
        values = [self.value(r) for r, o in self.across(net, "R") if o == rail and self.value(r)]
        return min(values, default=None)

    # places
    def pad(self, ref: str, net: str) -> dict:
        return next(p for p in self.pads if p["ref"] == ref and p["net"] == net)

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
        stack = [{"copper": next(names, e["copper"])} if "copper" in e else e for e in self.stackup]
        found, depth, weighted = {}, 0.0, 0.0
        for entry in stack if side != "bottom" else stack[::-1]:
            if "copper" in entry:
                if depth:
                    found[entry["copper"]] = (depth, weighted / depth)
            else:
                depth += entry["mm"]
                weighted += entry["mm"] * entry["er"]
        return found


def read(output: Path, make=Design, board: Board | None = None) -> Design:
    """A board from its output folder. make builds it from the pads, BOM, design.json and board, which is read unless it is given."""
    def rows(name):
        with (output / name).open(encoding="utf-8-sig", newline="") as file:
            return list(csv.DictReader(file))
    # KiCad gives an open pin a net of its own, such as unconnected-(U5-D+-Pad13).
    pads = [{"ref": r["ref"], "pin": r["pin"], "net": "" if r["net"].startswith("unconnected-(") else r["net"], "x": float(r["x_mm"]), "y": float(r["y_mm"]), "side": r["side"].lower()} for r in rows("netlist.csv")]
    bom = {ref.strip(): row for row in rows("bom.csv") for ref in re.split(r"[,;\s]+", row["ref"]) if ref.strip()}
    board = board or Board(output / "gerbers.zip")
    board.tracks = read_tracks(output / "gerbers.zip")
    return make(pads, bom, json.loads((output / "design.json").read_text(encoding="utf-8-sig")), board)
