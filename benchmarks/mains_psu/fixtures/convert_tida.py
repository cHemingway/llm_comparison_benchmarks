# /// script
# requires-python = ">=3.11"
# dependencies = ["gerbonara==1.6.3", "shapely==2.1.2"]
# ///
"""Turn the half-wave converter on TI's TIDA-010060 board into the files that this benchmark asks for, to test the scoring.

    uv run benchmarks/mains_psu/fixtures/convert_tida.py <folder with TI's Gerbers> <output folder>

TI's files aren't in this repository: its terms don't allow copies. Download the Gerbers (TIDCFF0) from ti.com/tool/TIDA-010060.
The copper, holes and nets are TI's. The board edge is a new line around this one circuit, as TI puts six on a board. voltages.csv and
bodies.csv are written from the schematic and the parts' usual sizes, and the reservoir and output capacitors have no metal can.
"""

import argparse
import csv
import json
import re
import statistics
import zipfile
from pathlib import Path

from gerbonara import ExcellonFile, GerberFile
from gerbonara.utils import MM

NAME = "TIDA-010060E1"
NETS = {"NetJ17_1": "LINE_IN", "NetD12_2": "LINE", "NetC44_2": "N", "NetC44_1": "BULK", "NetC42_2": "SW", "NetC42_1": "VDD", "NetR12_1": "FB",
        "NetC43_1": "SAMPLE", "NetC46_1": "V4V6", "NetC40_2": "0V", "NetC40_1": "OUT", "NetC41_1": "BYPASS"}
VOLTS = {"LINE_IN": (-358, 358, "mains"), "LINE": (-358, 358, "mains"), "N": (0, 0, "steady"), "0V": (0, 0, "steady"), "BULK": (240, 358, "steady"),
         "SW": (-1, 358, "switching"), "VDD": (4, 363, "switching"), "FB": (0, 359, "switching"), "SAMPLE": (4, 363, "switching"),
         "V4V6": (4.4, 4.8, "steady"), "OUT": (3.2, 3.4, "steady"), "BYPASS": (0, 1.3, "steady")}
# value, part number, package, and the size of its body in mm along the board's x and y, and its height
PARTS = {
    "J17": ("terminal block", "1715734", "5.08 mm", (9.8, 15.24, 13.8)), "RF9": ("10R 3W fusible", "AC03000001009JACCS", "axial", (13.0, 6.0, 6.0)),
    "RV9": ("varistor", "V14E230P", "disc 14 mm", (5.6, 17.0, 20.0)), "D12": ("DFLR1600", "DFLR1600-7", "PowerDI123", (1.93, 3.0, 1.0)),
    "C44": ("2.2uF 450V", "C5750X6S2W225K250KA", "2220", (5.0, 5.7, 2.5)), "C45": ("100pF 500V", "VJ1206Y101KXEAT5Z", "1206", (1.6, 3.2, 1.3)),
    "U11": ("UCC28880", "UCC28880DR", "SOIC-7", (4.0, 5.0, 1.75)), "C42": ("0.1uF", "CL10B104KO8NNNC", "0603", (0.8, 1.6, 0.9)),
    "C43": ("0.068uF", "GRM155R61A683KA01D", "0402", (0.5, 1.0, 0.55)), "R12": ("36.5k", "CRCW040236K5FKED", "0402", (1.0, 0.5, 0.4)),
    "R13": ("10.2k", "CRCW040210K2FKED", "0402", (0.5, 1.0, 0.4)), "D13": ("STTH1R06A", "STTH1R06A", "SMA", (5.2, 2.9, 2.5)),
    "D14": ("STTH1R06A", "STTH1R06A", "SMA", (2.9, 5.2, 2.5)), "L3": ("1.2mH", "768775312", "7850", (7.0, 7.8, 5.0)),
    "C48": ("68uF 10V", "C3216X5R1A686M160AC", "1206", (3.2, 1.6, 1.8)), "R14": ("4.99k", "CRCW04024K99FKED", "0402", (0.5, 1.0, 0.4)),
    "C46": ("0.1uF", "885012105010", "0402", (0.5, 1.0, 0.55)), "D3": ("6V", "MMSZ5233BS-7-F", "SOD-323", (1.35, 2.7, 1.1)),
    "R5": ("0R", "CRCW04020000Z0ED", "0402", (1.0, 0.5, 0.4)), "U12": ("LP2992-3.3", "LP2992AIM5-3.3/NOPB", "SOT-23-5", (3.0, 3.0, 1.45)),
    "C41": ("100pF", "0603ZC101KAT2A", "0603", (0.8, 1.6, 0.9)), "C47": ("3.3uF", "GRM188R61A335KE15D", "0603", (1.6, 0.8, 0.9)),
    "C40": ("0.1uF", "885012105010", "0402", (1.0, 0.5, 0.55)), "J18": ("terminal block", "1715721", "5.08 mm", (9.8, 10.16, 13.8)),
}
EDGE = 0.5  # mm of board beyond the parts
INFO = {"topology": "low-side-sensed high-side buck, half-wave", "line": "LINE_IN", "neutral": "N", "output": "OUT", "fuse": "RF9", "thickness_mm": 1.6, "tools": ["TI"]}


def pads(folder: Path) -> list[dict]:
    """The circuit's pads, moved from the netlist's coordinates to the Gerbers'."""
    flashes = [(o.x, o.y) for o in GerberFile.open(folder / f"{NAME}.GTL").objects if type(o).__name__ == "Flash"]
    found = {}
    for line in (folder / f"{NAME}.ipc").read_text(errors="replace").splitlines():
        if m := re.match(r"3([12])7(\S*)\s+(\S+)\s+-(\S+)\s.*?X\s*(-?\d+)Y\s*(-?\d+)", line):
            if m[3] in PARTS:
                found[m[3], m[4]] = {"ref": m[3], "pin": m[4], "net": NETS.get(m[2], ""), "x": int(m[5]) / 1000, "y": int(m[6]) / 1000,
                                     "side": "through" if m[1] == "1" else "top"}
    every = list(found.values())
    away = {}
    for pad in every:
        for x, y in flashes:
            away.setdefault((round(x - pad["x"], 1), round(y - pad["y"], 1)), []).append((x - pad["x"], y - pad["y"]))
    moved = max(away.values(), key=len)
    dx, dy = (statistics.median(m[n] for m in moved) for n in (0, 1))
    return [p | {"x": round(p["x"] + dx, 3), "y": round(p["y"] + dy, 3)} for p in every]


def write(path: Path, header: str, rows: list) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows([header.split(","), *rows])


def outline(x0: float, y0: float, x1: float, y1: float) -> str:
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]
    moves = "".join(f"X{round(x * 1e6)}Y{round(y * 1e6)}D0{1 if n else 2}*\n" for n, (x, y) in enumerate(corners))
    return f"%TF.FileFunction,Profile,NP*%\n%FSLAX46Y46*%\n%MOMM*%\n%ADD10C,0.100000*%\nD10*\nG01*\n{moves}M02*\n"


def drill(path: Path, x0: float, y0: float, x1: float, y1: float) -> str:
    """The holes inside this circuit's edge only, as the others can be smaller and cost more."""
    tools = {}
    for hole in ExcellonFile.open(path).objects:
        hole = hole.converted(MM)
        if x0 <= hole.x <= x1 and y0 <= hole.y <= y1:
            tools.setdefault(round(hole.tool.equivalent_width(MM), 4), []).append(f"X{hole.x:.4f}Y{hole.y:.4f}")
    sizes = [f"T{n}C{size}" for n, size in enumerate(tools, 1)]
    return "\n".join(["M48", "METRIC", *sizes, "%", *(line for n, at in enumerate(tools.values(), 1) for line in (f"T{n}", *at)), "M30", ""])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    found, bodies = pads(args.folder), []
    for ref, (_, _, _, (dx, dy, dz)) in PARTS.items():
        own = [p for p in found if p["ref"] == ref]
        x, y = (sum((min(p[k] for p in own), max(p[k] for p in own))) / 2 for k in "xy")
        bodies.append([ref, "box", round(x - dx / 2, 3), round(y - dy / 2, 3), 0, dx, dy, dz, "", "insulating", ""])
        for p in own:
            if p["side"] == "through":  # the lead's cut end under the board
                bodies.append([ref, "cylinder", round(p["x"] - 0.4, 3), round(p["y"] - 0.4, 3), -3.1, 0.8, 0.8, 1.5, "z", "metal", p["net"] or "UNUSED"])
    x0, y0 = (min(min(b[n] for b in bodies), min(p[k] for p in found) - 1) - EDGE for n, k in ((2, "x"), (3, "y")))
    x1, y1 = (max(max(b[n] + b[n + 3] for b in bodies), max(p[k] for p in found) + 1) + EDGE for n, k in ((2, "x"), (3, "y")))
    with zipfile.ZipFile(args.output / "gerbers.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for end in ("GTL", "GBL"):
            z.write(args.folder / f"{NAME}.{end}", f"{NAME}.{end}")
        z.writestr("holes.drl", drill(args.folder / f"{NAME}.TXT", x0, y0, x1, y1))
        z.writestr("edge.gbr", outline(x0, y0, x1, y1))
    write(args.output / "netlist.csv", "ref,pin,net,x_mm,y_mm,side", [[p[k] for k in ("ref", "pin", "net", "x", "y", "side")] for p in found])
    write(args.output / "bom.csv", "ref,value,mpn,lcsc,footprint,hand_formed", [[r, v, m, "", f, "no"] for r, (v, m, f, _) in PARTS.items()])
    write(args.output / "voltages.csv", "net,min_v,max_v,kind", [[n, *v] for n, v in {**VOLTS, "UNUSED": (0, 0, "steady")}.items()])
    write(args.output / "bodies.csv", "ref,shape,x_mm,y_mm,z_mm,dx_mm,dy_mm,dz_mm,axis,surface,net", bodies)
    (args.output / "design.json").write_text(json.dumps(INFO, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
