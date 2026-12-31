"""Automatic checks of a finished driver's files. Writes checks.json and reward.txt.

    python score.py <output folder> <results folder>

The reward is the share of checks passed. It says that the files are complete, agree with each other and fit the brief's mechanical rules. The
rest of the brief, efficiency, cost and the design review are scored separately, by scripts outside this task.
"""

import collections
import csv
import json
import sys
import zipfile
from pathlib import Path

from copper import Board
from fit import fits, pinout

FILES = ["schematic.pdf", "pcb.pdf", "gerbers.zip", "bom.csv", "cpl.csv", "netlist.csv", "assembly.step", "calculations.pdf", "design.json", "README.md"]
COLUMNS = {"bom.csv": "ref,value,mpn,lcsc,footprint", "netlist.csv": "ref,pin,net,x_mm,y_mm,side"}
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

    def named():
        design = loaded["design"] = json.loads((output / "design.json").read_text(encoding="utf-8-sig"))
        parts = {ref.strip() for row in tables["bom.csv"] for ref in row["ref"].replace(";", ",").split(",") if ref.strip()}
        nets = {row["net"] for row in tables["netlist.csv"]}
        given = design["nets"]
        used = {name: [given[name]] for name in ("vin", "gnd", "pwm", "led_plus", "led_minus")} | {"switch": given["switch"]}
        wrong = [name for name, these in used.items() if not these or not set(these) <= nets]
        refs = {name: design[name] for name in ("switches", "inductors", "sense")} | {"connectors": list(design["connectors"].values())}
        # A chip can measure its current without a resistor.
        wrong += [name for name, these in refs.items() if not set(these) <= parts or (not these and name != "sense")]
        return not wrong, f"not found on the board: {wrong}" if wrong else ""

    def gerbers():
        with zipfile.ZipFile(output / "gerbers.zip") as z:
            if sum(i.file_size for i in z.infolist()) > 200_000_000:
                return False, "gerbers.zip unpacks to over 200 MB"
        board = loaded["board"] = Board(output / "gerbers.zip")
        return "top" in board.copper and board.outline is not None and board.holes, f"copper layers {sorted(board.copper)}, {len(board.holes)} plated holes"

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

    def connectors():
        pads = [{"ref": r["ref"], "pin": r["pin"], "net": r["net"], "x": float(r["x_mm"]), "y": float(r["y_mm"]), "side": r["side"].lower()}
                for r in tables["netlist.csv"]]
        wrong = pinout(loaded["design"], pads)
        return not wrong, "; ".join(wrong)

    check("all files present", files)
    check("tables have their columns", columns)
    check("design.json names real nets and parts", named)
    check("gerbers readable", gerbers)
    check("copper matches netlist", copper)
    check("outline and mounting holes", lambda: fits(loaded["board"]))
    check("connector pins", connectors)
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
