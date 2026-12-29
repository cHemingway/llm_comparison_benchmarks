"""Quick automatic checks of a finished board. Writes checks.json and reward.txt.

    python score.py <output folder> <results folder>

These only catch a board that is broken or doesn't meet the brief. How good the design is comes from
the design guide review (review_design.py).
"""

import collections
import csv
import json
import sys
from pathlib import Path

import numpy as np

from copper import Board

FILES = ["schematic.pdf", "pcb.pdf", "gerbers.zip", "bom.csv", "netlist.csv", "design.json", "README.md"]
MAX_FILE = 50_000_000


def read_csv(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8-sig") as f:
        return [{(k or "").strip().lower(): (v or "").strip() for k, v in row.items() if isinstance(v, str)}
                for row in csv.DictReader(f)]


def read_design(output: Path) -> tuple[dict, list[dict], list[dict]]:
    """(design.json, netlist with numbers for x and y, BOM)."""
    design = json.loads((output / "design.json").read_text(encoding="utf-8-sig"))
    pads = read_csv(output / "netlist.csv")
    for pad in pads:
        pad["x"], pad["y"], pad["side"] = float(pad["x_mm"]), float(pad["y_mm"]), pad["side"].lower()
    return design, pads, read_csv(output / "bom.csv")


def reachable(pads: list[dict], start: str, blocked: set[str]) -> set[str]:
    """Nets that can be reached from a part through other parts, not passing through the blocked ones."""
    nets_of, refs_of = collections.defaultdict(set), collections.defaultdict(set)
    for pad in pads:
        if pad["net"]:
            nets_of[pad["ref"]].add(pad["net"])
            refs_of[pad["net"]].add(pad["ref"])
    seen, queue = set(), list(nets_of[start])
    while queue:
        net = queue.pop()
        if net not in seen:
            seen.add(net)
            for ref in refs_of[net] - blocked:
                queue.extend(nets_of[ref] - seen)
    return seen


def connector_pins(known: dict[int, dict]) -> dict[int, tuple[float, float]]:
    """Where all 50 pins should be, from those in the netlist, which leaves out pads that aren't on a net."""
    def grid(pin: int) -> tuple[float, float, float]:  # rows of 17, 16 and 17, the middle one half a step along
        return (pin - 1, 0, 1) if pin <= 17 else (pin - 17.5, 1, 1) if pin <= 33 else (pin - 34, 2, 1)

    found = [n for n in known if n <= 50]
    if len(found) < 6 or np.linalg.matrix_rank([grid(n) for n in found]) < 3:
        raise ValueError(f"only {len(found)} numbered pins")
    fit = np.linalg.lstsq(np.array([grid(n) for n in found]),
                          np.array([(known[n]["x"], known[n]["y"]) for n in found]), rcond=None)[0]
    return {n: tuple(np.array(grid(n)) @ fit) for n in range(1, 51)}


def run(output: Path) -> dict[str, dict]:
    checks: dict[str, dict] = {}

    def check(name: str, passed, detail="") -> None:
        checks[name] = {"passed": bool(passed), "detail": str(detail)}

    missing = [f for f in FILES if not (output / f).is_file() or not 0 < (output / f).stat().st_size < MAX_FILE]
    check("all files present", not missing, f"missing or empty: {missing}" if missing else "")

    names = ["copper matches netlist", "board is rectangular", "no extra mounting holes",
             "D-sub has all 50 pins", "D-sub not mirrored", "connectors on opposite sides",
             "every meter signal is used", "isolation barrier intact", "uses an RP2354A"]
    for name in names:
        check(name, False, "could not be checked")
    try:
        design, pads, bom = read_design(output)
        board = Board(output / "gerbers.zip")
    except Exception as exc:  # any unreadable file fails the checks that need it
        checks["all files present"] = {"passed": False, "detail": f"{type(exc).__name__}: {exc}"[:300]}
        return checks

    def guarded(name: str, function) -> None:
        try:
            check(name, *function())
        except Exception as exc:
            check(name, False, f"{type(exc).__name__}: {exc}"[:300])

    dsub, usb, mcu = design.get("dsub"), design.get("usb"), design.get("mcu")
    isolators = set(design.get("isolators") or [])
    pins = {int(p["pin"]): p for p in pads if p["ref"] == dsub and p["pin"].isdigit()}
    usb_pads = [p for p in pads if p["ref"] == usb]

    def copper():
        pieces, nets, missed = collections.defaultdict(set), collections.defaultdict(set), []
        for pad in pads:
            piece = board.group_at(pad["x"], pad["y"], pad["side"])
            if piece is None:
                missed.append(f"{pad['ref']}.{pad['pin']}")
            elif pad["net"]:
                pieces[pad["net"]].add(piece)
                nets[piece].add(pad["net"])
        opens = [n for n, p in pieces.items() if len(p) > 1]
        shorts = [sorted(n)[:4] for n in nets.values() if len(n) > 1]
        return not (missed or opens or shorts), (
            f"{len(pads)} pads; {len(missed)} not on copper {missed[:5]}; open {opens[:5]}; shorted {shorts[:5]}")

    def rectangular():
        box = board.outline.minimum_rotated_rectangle
        ratio = board.outline.area / box.area
        x0, y0, x1, y1 = board.outline.bounds
        return ratio > 0.97, f"{x1 - x0:.1f} x {y1 - y0:.1f} mm, fills {ratio:.0%} of its bounding box"

    def mounting():
        boxes = []
        for group in (list(pins.values()), usb_pads):
            xs, ys = [p["x"] for p in group], [p["y"] for p in group]
            boxes.append((min(xs) - 12, min(ys) - 12, max(xs) + 12, max(ys) + 12))
        extra = [(round(x, 1), round(y, 1)) for x, y, d in {*board.holes, *board.npth}
                 if d >= 2 and not any(a <= x <= c and b <= y <= e for a, b, c, e in boxes)]
        return not extra, f"large holes away from the connectors: {extra}"

    def all_pins():
        places = connector_pins(pins)
        wrong = [n for n, p in pins.items() if n > 50 or np.hypot(p["x"] - places[n][0], p["y"] - places[n][1]) > 0.5]
        empty = [n for n, (x, y) in places.items() if not any(np.hypot(x - a, y - b) < 0.5 for a, b, _ in board.holes)]
        return not wrong and not empty, f"{len(pins)} pins on nets; no hole for: {empty}; numbered out of order: {wrong}"

    def mirrored():
        # A plug seen from its mating face has pin 1 top left and 17 top right, with pin 34 below 1.
        # Gerbers are seen from the top, so a connector on the bottom is the other way round.
        places = connector_pins(pins)
        (ax, ay), (bx, by), (cx, cy) = places[1], places[17], places[34]
        turn = (bx - ax) * (ay - cy) - (by - ay) * (ax - cx)
        side = connector_side("dsub")
        return (turn < 0) == (side == "bottom"), f"on the {side}, as a plug (male) connector"

    def connector_side(which: str) -> str:
        side = str(design.get(f"{which}_side", "")).lower()
        if side not in ("top", "bottom"):
            raise ValueError(f"design.json needs {which}_side: top or bottom")
        return side

    def signals():
        used = collections.Counter(p["net"] for p in {(p["ref"], p["net"]): p for p in pads}.values())
        net = {n: pins[n]["net"] if n in pins else "" for n in [*range(1, 37), *range(38, 51)]}
        signal_nets = list(net.values())
        loose = [n for n in net if not net[n] or used[net[n]] < 2]
        # Pins 39 and 40 are alternative sample inputs, so one of them may be left out.
        loose = [n for n in loose if n not in (39, 40)] + ([39] if {39, 40} <= set(loose) else [])
        shared = [n for n, c in collections.Counter(s for s in signal_nets if s).items() if c > 1]
        return not loose and not shared, f"pins connected to nothing: {loose}; signals tied together: {shared}"

    def isolation():
        both = reachable(pads, dsub, isolators) & reachable(pads, usb, isolators)
        groups = [{board.group_at(p["x"], p["y"], p["side"]) for p in pads if p["net"] in nets} - {None}
                  for nets in (reachable(pads, dsub, isolators), reachable(pads, usb, isolators))]
        gap = None if both else board.gap(*groups)
        return not both and isolators, f"nets on both sides: {sorted(both)[:6]}; smallest copper gap {gap and round(gap, 2)} mm"

    guarded("copper matches netlist", copper)
    guarded("board is rectangular", rectangular)
    guarded("no extra mounting holes", mounting)
    guarded("D-sub has all 50 pins", all_pins)
    guarded("D-sub not mirrored", mirrored)
    guarded("connectors on opposite sides", lambda: (connector_side("dsub") != connector_side("usb"), ""))
    guarded("every meter signal is used", signals)
    guarded("isolation barrier intact", isolation)
    guarded("uses an RP2354A", lambda: (
        any("rp2354a" in " ".join(r.values()).lower() for r in bom if mcu in r.get("ref", "").replace(" ", "").split(",")), mcu))
    return checks


def main() -> None:
    output, results = Path(sys.argv[1]), Path(sys.argv[2])
    checks = run(output)
    passed = sum(c["passed"] for c in checks.values())
    (results / "checks.json").write_text(json.dumps(checks, indent=2), encoding="utf-8")
    (results / "reward.txt").write_text(f"{passed / len(checks):.4f}\n")
    for name, result in checks.items():
        print("PASS" if result["passed"] else "FAIL", name, "-", result["detail"])


if __name__ == "__main__":
    main()
