# /// script
# requires-python = ">=3.11"
# dependencies = ["gerbonara==1.6.3", "shapely==2.1.2"]
# ///
"""Plant one fault at a time in copies of the converted TI circuit, and show what check_supply.py says about it.

    uv run benchmarks/mains_psu/fixtures/plant_faults.py <folder made by convert_tida.py>

Changes that do no harm are there too, to catch false alarms. "left" means that the script finds nothing wrong and reviewers decide.
"""

import argparse
import csv
import shutil
import sys
import tempfile
import zipfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scoring"))

import check_supply  # noqa: E402
from pcb_checks import checklist  # noqa: E402
from pcb_checks.files import read_csv  # noqa: E402

BODY = "ref,shape,x_mm,y_mm,z_mm,dx_mm,dy_mm,dz_mm,axis,surface,net".split(",")
CAN = {"ref": "C44", "shape": "cylinder", "x_mm": 38, "y_mm": 91, "dx_mm": 11, "dy_mm": 6.3, "dz_mm": 6.3, "axis": "x", "surface": "metal", "net": "N"}


def rows(folder: Path, name: str, change) -> None:
    """Rewrite a table, with change given the rows and returning the new ones."""
    found = change(read_csv(folder / name))
    with (folder / name).open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, list(found[0]))
        writer.writeheader()
        writer.writerows(found)


def gerber(folder: Path, end: str, extra: str) -> None:
    """Add to the end of a Gerber file. TI's coordinates are in 0.0001 mm."""
    path = folder / "gerbers.zip"
    with zipfile.ZipFile(path) as z:
        files = {n: z.read(n) for n in z.namelist()}
    name = next(n for n in files if n.endswith(end))
    files[name] = files[name].replace(b"M02*", extra.encode() + b"M02*")
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for n, data in files.items():
            z.writestr(n, data)


def line(folder, a, b, width, layer="GTL", clear=False) -> None:
    ends = "".join(f"X{round(x * 1e4)}Y{round(y * 1e4)}D0{n}*\n" for n, (x, y) in ((2, a), (1, b)))
    gerber(folder, layer, f"{'%LPC*%' if clear else '%LPD*%'}\n%ADD990C,{width}*%\nD990*\nG01*\n{ends}")


def body(**changes):
    return lambda d: rows(d, "bodies.csv", lambda r: [*r, {k: str((CAN | changes).get(k, "")) for k in BODY}])


def volts(net, low, high):
    return lambda d: rows(d, "voltages.csv", lambda r: [x | {"min_v": low, "max_v": high} if x["net"] == net else x for x in r])


def no_varistor(d):
    rows(d, "bom.csv", lambda r: [x for x in r if x["ref"] != "RV9"])


# what is wrong, how it is planted, the item that should be a no (or None), and why the script can't tell if it can't
CASES = [
    ("nothing changed", lambda d: None, None),
    ("harmless: more copper on neutral, away from the rest", lambda d: line(d, (28, 85), (34, 85), 1.0), None),
    ("harmless: can at neutral 1 mm above the board", body(z_mm=1.0), None),
    ("harmless: 0.7 mm between the reservoir and the switch node", lambda d: line(d, (46.2, 93), (45.95, 93), 1.0) or line(d, (43, 93.95), (45.95, 93), 0.5), None),
    ("switch node 0.6 mm from the reservoir", lambda d: line(d, (43, 93.95), (46.3, 93), 1.0), "board_spacing"),
    ("line 1.2 mm from neutral ahead of the varistor, underneath", lambda d: line(d, (25.33, 95.7), (25.33, 88.2), 1.0, "GBL"), "board_spacing"),
    ("rectifier shorted by a sliver of copper", lambda d: line(d, (39.18, 96), (39.18, 98.4), 0.15), "board_spacing"),
    ("varistor left out, so 1.5 mm is needed everywhere", no_varistor, "board_spacing"),
    ("can at neutral 0.3 mm above the reservoir's copper", body(z_mm=0.3), "body_spacing"),
    ("the same can lying on the rectifier's line pad", body(z_mm=0.3, y_mm=96.5), "body_spacing"),
    ("metal can at the reservoir's voltage, against the varistor's lead", body(net="BULK", x_mm=27.5, y_mm=85, z_mm=-2.0), "body_spacing"),
    ("neutral track cut", lambda d: line(d, (30, 84), (30, 88), 0.4, clear=True), "output_polarity"),
    ("output negative", volts("OUT", -3.4, -3.2), "output_polarity"),
    ("can not declared", lambda d: rows(d, "bodies.csv", lambda r: [x for x in r if x["ref"] != "C44"]), None, "listed as missing, and there is no score"),
    ("reservoir declared as 5 V", volts("BULK", 5, 5), None, "voltages.csv is the design's own figure"),
    ("600 V rectifier with 716 V across it (in TI's design)", lambda d: None, None, "needs the datasheet"),
    ("varistor for 230 V AC (in TI's parts list)", lambda d: None, None, "needs the datasheet"),
]


def run(board: Path, number: int) -> tuple[bool, str]:
    name, plant, expected, *why = CASES[number]
    with tempfile.TemporaryDirectory() as folder:
        copy = Path(folder) / "output"
        shutil.copytree(board, copy)
        plant(copy)
        results = checklist.answer(check_supply.read(copy), check_supply.lists(), check_supply.CHECKS).values()
    said = {i["id"]: i["evidence"] for r in results for i in r["items"] if i["answer"] == "no"}
    broken = {k: v for r in results for k, v in r["left"].items() if "the check failed" in v}
    good = set(said) == ({expected} if expected else set()) and not broken
    found = "; ".join(f"{k}: {v[:150]}" for k, v in (said | broken).items()) or "left" + (f" ({why[0]})" if why else "")
    return good, f"{'ok   ' if good else 'WRONG'} {name}: {found}"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("board", type=Path)
    board = parser.parse_args().board
    with ProcessPoolExecutor() as pool:
        done = list(pool.map(run, [board] * len(CASES), range(len(CASES))))
    print("\n".join(text for _, text in done))
    sys.exit(not all(good for good, _ in done))


if __name__ == "__main__":
    main()
