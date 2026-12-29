"""Make simple test boards for the scorer: one that should do well and others with one known fault each.

    uv run benchmarks/aoa/fixtures/make_boards.py <folder>

They are antenna arrays with a stub of feed track, not full receivers, so only the angle score applies.
"""

import csv
import json
import sys
import zipfile
from pathlib import Path

STACKUP = [{"copper": "top"}, {"mm": 0.2104, "er": 4.4, "tan_d": 0.02}, {"copper": "inner1"},
           {"mm": 1.065, "er": 4.6, "tan_d": 0.02}, {"copper": "inner2"},
           {"mm": 0.2104, "er": 4.4, "tan_d": 0.02}, {"copper": "bottom"}]
SIZE, TRACK = 160.0, 0.38


def number(v: float) -> str:
    return str(round(v * 1e6))


def rectangle(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def gerber(function: str, dark=(), clear=(), pads=(), tracks=()) -> str:
    """dark is polygons, clear is rectangles (x0, y0, x1, y1), pads are (x, y, diameter), tracks are point lists."""
    out = [f"%TF.FileFunction,{function}*%", "%FSLAX46Y46*%", "%MOMM*%", "G01*"]
    sizes = sorted({p[2] for p in pads} | {TRACK})
    out += [f"%ADD{10 + i}C,{s:.4f}*%" for i, s in enumerate(sizes)]

    def region(points):
        points = [*points, points[0]]
        return ["G36*", *(f"X{number(x)}Y{number(y)}D0{1 if i else 2}*" for i, (x, y) in enumerate(points)), "G37*"]

    out.append("%LPD*%")
    for points in dark:
        out += region(points)
    out.append("%LPC*%")
    for r in clear:
        out += region(rectangle(*r))
    out.append("%LPD*%")
    for x, y, d in pads:
        out += [f"D{10 + sizes.index(d)}*", f"X{number(x)}Y{number(y)}D03*"]
    for points in tracks:
        out.append(f"D{10 + sizes.index(TRACK)}*")
        out += [f"X{number(x)}Y{number(y)}D0{1 if i else 2}*" for i, (x, y) in enumerate(points)]
    return "\n".join([*out, "M02*"]) + "\n"


def make(folder: Path, n=3, spacing=50.0, patch=28.3, cut=4.2, feed=7.5, extra=None, swap=None, short=None,
         no_ground=False, turned=False, drill=0.3) -> None:
    """cut: size of the two corners taken off each patch to make it circularly polarised, 0 for linear.
    turned: every other patch is fed from another side, and in a group of its own.
    extra: {antenna: added mm of feed track}. swap: two antennas each declared where the other is.
    short: an antenna whose via has no clearance in the ground plane."""
    folder.mkdir(parents=True, exist_ok=True)
    top, holes, pads, tracks, anti, rows, bom, antennas = [], [], [], [], [], [], [], []
    for k in range(n * n):
        cx = SIZE / 2 + (k % n - (n - 1) / 2) * spacing
        cy = SIZE / 2 + (k // n - (n - 1) / 2) * spacing
        h = patch / 2
        corners = [(-h, -h), (h - cut, -h), (h, -h + cut), (h, h), (-h + cut, h), (-h, h - cut)] if cut \
            else rectangle(-h, -h, h, h)
        top.append([(cx + x, cy + y) for x, y in corners])
        across = turned and k % 2
        dx, dy = (0, 1) if across else (1, 0)
        fx, fy = cx - feed * dx, cy - feed * dy
        holes.append((fx, fy))
        pads.append((fx, fy, 0.6))
        anti.append((fx - 0.75, fy - 0.75, fx + 0.75, fy + 0.75))
        name, part, switch = f"A{k + 1}", f"R{k + 1}", f"U{k + 1}"
        ax, ay = fx + 2 * dx, fy + 2 * dy  # antenna side of the series part
        bx, by = ax + dx, ay + dy
        length = 6 + (extra or {}).get(k, 0)
        ex, ey = bx + length * dx, by + length * dy
        tracks += [[(fx, fy), (ax, ay)], [(bx, by), (ex, ey)]]
        pads += [(ax, ay, 0.5), (bx, by, 0.5), (ex, ey, 0.4)]
        rows += [(part, 1, f"ANT{k + 1}", ax, ay, "bottom"), (part, 2, f"RF{k + 1}", bx, by, "bottom"),
                 (switch, 1, f"RF{k + 1}", ex, ey, "bottom")]
        bom.append((part, "0R", "", "", "0402"))
        antennas.append({"name": name, "x_mm": cx, "y_mm": cy, "feed": [part, "1"], "switch": [switch, "1"],
                         "group": "y" if across else "x"})
    edge = 0.5
    plane = [rectangle(edge, edge, SIZE - edge, SIZE - edge)]
    if no_ground:
        plane = [rectangle(edge, edge, SIZE - edge, SIZE / 2 - spacing / 2)]
    if short is not None:
        anti.pop(short)
    files = {
        "top.gbr": gerber("Copper,L1,Top", dark=top, pads=[(x, y, 0.6) for x, y in holes]),
        "in1.gbr": gerber("Copper,L2,Inr", pads=[(x, y, 0.6) for x, y in holes]),
        "in2.gbr": gerber("Copper,L3,Inr", dark=plane, clear=anti,
                          pads=[(x, y, 0.6) for x, y in holes]),
        "bottom.gbr": gerber("Copper,L4,Bot", pads=pads, tracks=tracks),
        "outline.gbr": gerber("Profile,NP", tracks=[[(0, 0), (SIZE, 0), (SIZE, SIZE), (0, SIZE), (0, 0)]]),
        "drill.drl": f"M48\n; #@! TF.FileFunction,Plated,1,4,PTH\nFMAT,2\nMETRIC\nT1C{drill:.3f}\n%\nG90\nG05\nT1\n"
                     + "".join(f"X{x:.3f}Y{y:.3f}\n" for x, y in holes) + "M30\n",
    }
    with zipfile.ZipFile(folder / "gerbers.zip", "w") as z:
        for name, text in files.items():
            z.writestr(name, text)
    with (folder / "netlist.csv").open("w", newline="") as f:
        csv.writer(f).writerows([("ref", "pin", "net", "x_mm", "y_mm", "side"), *rows])
    with (folder / "bom.csv").open("w", newline="") as f:
        csv.writer(f).writerows([("ref", "value", "mpn", "lcsc", "footprint"), *bom])
    if swap:
        a, b = antennas[swap[0]], antennas[swap[1]]
        for key in ("x_mm", "y_mm"):
            a[key], b[key] = b[key], a[key]
    order = [f"A{k + 1}" for k in range(n * n)]
    (folder / "array.json").write_text(json.dumps(
        {"facing": "top", "stackup": STACKUP, "antennas": antennas, "order": order}, indent=1))


BOARDS = {
    "good": {},
    "linear": {"cut": 0, "patch": 28.4},
    "linear-turned": {"cut": 0, "patch": 28.4, "turned": True},
    "detuned": {"patch": 31.0},
    "unequal-feeds": {"extra": {1: 5.0, 4: 9.0, 8: 7.0}},
    "swapped-antennas": {"swap": (0, 2)},
    "wide-spacing": {"n": 2, "spacing": 100.0},
    "shorted-feed": {"short": 4},
    "no-ground": {"no_ground": True},
}

if __name__ == "__main__":
    for name, options in BOARDS.items():
        make(Path(sys.argv[1]) / name, **options)
