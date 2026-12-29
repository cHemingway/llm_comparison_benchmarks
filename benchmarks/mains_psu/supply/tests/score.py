"""Automatic checks of a finished supply's files. Writes checks.json and reward.txt.

    python score.py <output folder> <results folder>

The reward is the share of checks passed. It says that the files are complete and agree with each other. Safety, function, size, cost and
efficiency are scored separately, by scripts outside this task.
"""

import collections
import csv
import json
import math
import sys
import zipfile
from pathlib import Path

from copper import Board

FILES = ["schematic.pdf", "pcb.pdf", "gerbers.zip", "bom.csv", "cpl.csv", "netlist.csv", "voltages.csv", "bodies.csv", "assembly.step", "calculations.pdf",
         "design.json", "README.md"]
COLUMNS = {
    "bom.csv": "ref,value,mpn,lcsc,footprint,hand_formed", "netlist.csv": "ref,pin,net,x_mm,y_mm,side", "voltages.csv": "net,min_v,max_v,kind",
    "bodies.csv": "ref,shape,x_mm,y_mm,z_mm,dx_mm,dy_mm,dz_mm,axis,surface,net",
}
MAX_FILE = 100_000_000


def read_csv(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8-sig") as f:
        return [{(k or "").strip().lower(): (v or "").strip() for k, v in row.items() if isinstance(v, str)} for row in csv.DictReader(f)]


def run_checks(output: Path) -> dict[str, dict]:
    checks: dict[str, dict] = {}
    tables: dict[str, list[dict]] = {}
    loaded = {}

    def check(name: str, function) -> None:
        try:
            passed, detail = function()
        except Exception as exc:  # an unreadable file fails the checks that need it
            passed, detail = False, f"{type(exc).__name__}: {exc}"[:300]
        checks[name] = {"passed": bool(passed), "detail": str(detail)}

    def files():
        missing = [f for f in FILES if not (output / f).is_file() or not 0 < (output / f).stat().st_size < MAX_FILE]
        return not missing, f"missing or empty: {missing}" if missing else ""

    def columns():
        wrong = []
        for name, wanted in COLUMNS.items():
            tables[name] = read_csv(output / name)
            if not tables[name] or (absent := set(wanted.split(",")) - set(tables[name][0])):
                wrong.append(f"{name}: {'no rows' if not tables[name] else f'no {sorted(absent)}'}")
        return not wrong, "; ".join(wrong)

    def parts() -> set[str]:
        return {ref.strip() for row in tables["bom.csv"] for ref in row["ref"].replace(";", ",").split(",") if ref.strip()}

    def named():
        design = loaded["design"] = json.loads((output / "design.json").read_text(encoding="utf-8-sig"))
        nets = {row["net"] for row in tables["netlist.csv"]}
        wrong = [k for k in ("line", "neutral", "output") if design.get(k) not in nets] + ([] if design.get("fuse") in parts() else ["fuse"])
        return not wrong, f"not found on the board: {wrong}" if wrong else ""

    def gerbers():
        with zipfile.ZipFile(output / "gerbers.zip") as z:
            if sum(i.file_size for i in z.infolist()) > 200_000_000:
                return False, "gerbers.zip unpacks to over 200 MB"
        board = loaded["board"] = Board(output / "gerbers.zip")
        return {"top", "bottom"} <= set(board.copper) and board.outline is not None and board.holes, f"copper layers {sorted(board.copper)}, {len(board.holes)} plated holes"

    def copper():
        pieces, nets, missed = collections.defaultdict(set), collections.defaultdict(set), []
        for pad in tables["netlist.csv"]:
            piece = loaded["board"].group_at(float(pad["x_mm"]), float(pad["y_mm"]), pad["side"].lower())
            if piece is None:
                missed.append(f"{pad['ref']}.{pad['pin']}")
            elif pad["net"]:
                pieces[pad["net"]].add(piece)
                nets[piece].add(pad["net"])
        opens = [n for n, p in pieces.items() if len(p) > 1]
        shorts = [sorted(n)[:4] for n in nets.values() if len(n) > 1]
        return not (missed or opens or shorts), f"{len(tables['netlist.csv'])} pads; {len(missed)} not on copper {missed[:5]}; open {opens[:5]}; shorted {shorts[:5]}"

    def voltages():
        wrong = [r["net"] for r in tables["voltages.csv"] if r["kind"].lower() not in ("mains", "steady", "switching") or not float(r["min_v"]) <= float(r["max_v"])]
        given = {r["net"] for r in tables["voltages.csv"]}
        absent = sorted({r["net"] for r in tables["netlist.csv"] if r["net"] and not r["net"].startswith("unconnected-(")} - given)
        return not (wrong or absent), f"wrong {wrong[:5]}; no voltage for {absent[:5]}"

    def bodies():
        wrong = [r["ref"] for r in tables["bodies.csv"] if r["shape"].lower() not in ("box", "cylinder") or min(float(r[f"d{a}_mm"]) for a in "xyz") <= 0
                 or not all(math.isfinite(float(r[f"{a}_mm"])) for a in "xyz") or r["surface"].lower() not in ("metal", "insulating")
                 or (r["shape"].lower() == "cylinder" and r["axis"].lower() not in ("x", "y", "z")) or (r["surface"].lower() == "metal" and not r["net"])]
        absent = sorted(parts() - {r["ref"] for r in tables["bodies.csv"]})
        return not (wrong or absent), f"wrong {wrong[:5]}; parts with no body {absent[:5]}"

    def wires():
        design, drilled = loaded["design"], [(x, y) for x, y, d in loaded["board"].holes if d >= 0.99]
        found = {}
        for name in ("line", "neutral", "output"):
            at = {(float(p["x_mm"]), float(p["y_mm"])) for p in tables["netlist.csv"] if p["net"] == design[name]}
            found[name] = sum(any(math.dist(a, h) < 0.1 for h in drilled) for a in at)
        return found["line"] >= 1 and found["neutral"] >= 2 and found["output"] >= 1, f"plated holes of 1 mm: {found}"

    check("all files present", files)
    check("tables have their columns", columns)
    check("design.json names real nets and parts", named)
    check("gerbers readable", gerbers)
    check("copper matches netlist", copper)
    check("every net has a voltage", voltages)
    check("every part has a body", bodies)
    check("four wire holes", wires)
    return checks


def main() -> None:
    output, results = Path(sys.argv[1]), Path(sys.argv[2])
    checks = run_checks(output)
    (results / "checks.json").write_text(json.dumps(checks, indent=2), encoding="utf-8")
    for name, result in checks.items():
        print("PASS" if result["passed"] else "FAIL", name, "-", result["detail"])
    (results / "reward.txt").write_text(f"{sum(c['passed'] for c in checks.values()) / len(checks):.4f}\n")


if __name__ == "__main__":
    main()
