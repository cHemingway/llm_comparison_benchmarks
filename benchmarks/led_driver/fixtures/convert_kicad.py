# /// script
# requires-python = ">=3.11"
# ///
"""Turn a KiCad board and its Gerbers into the files that this benchmark's scripts read, to try the scoring on a board that wasn't made for it.

    uv run benchmarks/led_driver/fixtures/convert_kicad.py <board.kicad_pcb> <gerbers.zip> <design.json> <output folder>

design.json is written by hand, as the brief describes. The Gerbers have to use KiCad's own origin. Parts that aren't fitted are left out of the
BOM. There is no schematic, STEP file or calculations, so this is for check_driver.py only.
"""

import argparse
import csv
import json
import math
import re
import shutil
from pathlib import Path


def parse(text: str) -> list:
    stack = [[]]
    for token in re.findall(r'"(?:\\.|[^"\\])*"|[()]|[^\s()]+', text):
        if token == "(":
            stack.append([])
        elif token == ")":
            done = stack.pop()
            stack[-1].append(done)
        else:
            stack[-1].append(token.strip('"'))
    return stack[0][0]


def under(node: list, name: str) -> list[list]:
    return [n for n in node if isinstance(n, list) and n and n[0] == name]


def place(node: list) -> tuple[float, float, float]:
    """x, y and angle."""
    [at] = under(node, "at")
    return float(at[1]), float(at[2]), float(at[3]) if len(at) > 3 else 0.0


def convert(board: Path) -> tuple[list[tuple], list[tuple]]:
    """The rows of netlist.csv and bom.csv."""
    pads, bom = [], []
    for part in under(parse(board.read_text(encoding="utf-8")), "footprint"):
        fields = {p[1]: p[2] for p in under(part, "property")}
        ref, (x, y, angle) = fields["Reference"], place(part)
        flags = {f for a in under(part, "attr") for f in a[1:]}
        turn = math.radians(angle)
        for pad in under(part, "pad"):
            if not (net := under(pad, "net")) or not pad[1] or pad[2] == "connect":
                continue
            px, py, _ = place(pad)
            layers = {name for n in under(pad, "layers") for name in n[1:]}
            side = "through" if pad[2] == "thru_hole" else "bottom" if "B.Cu" in layers else "top"
            pads.append((ref, pad[1], net[0][-1], round(x + px * math.cos(turn) + py * math.sin(turn), 4), round(-(y - px * math.sin(turn) + py * math.cos(turn)), 4), side))
        if not flags & {"dnp", "exclude_from_bom"}:
            bom.append((ref, fields.get("Value", ""), fields.get("MPN", ""), fields.get("LCSC", ""), part[1].split(":")[-1]))
    return pads, bom


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for name in ("board", "gerbers", "design", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    json.loads(args.design.read_text(encoding="utf-8"))
    args.output.mkdir(parents=True, exist_ok=True)
    for name, header, rows in zip(("netlist.csv", "bom.csv"), ("ref,pin,net,x_mm,y_mm,side", "ref,value,mpn,lcsc,footprint"), convert(args.board)):
        with (args.output / name).open("w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows([header.split(","), *rows])
    shutil.copy(args.gerbers, args.output / "gerbers.zip")
    shutil.copy(args.design, args.output / "design.json")


if __name__ == "__main__":
    main()
