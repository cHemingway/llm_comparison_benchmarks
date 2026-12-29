"""Put the two receivers of github.com/cHemingway/llm-ble-aoa-locator into the layout the brief asks for.

    python3 benchmarks/aoa/fixtures/convert_locator.py <clone of that repository> <folder>

Needs KiCad's Python module, as in the bench-aoa image. Only reads the repository.
"""

import csv
import json
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

import pcbnew

ORDER = ["ref", "pin", "net", "x_mm", "y_mm", "side"]


def pads(path: Path) -> list[dict]:
    rows = []
    for part in pcbnew.LoadBoard(str(path)).GetFootprints():
        for pad in part.Pads():
            if not pad.GetNetname():
                continue
            side = ("through" if pad.GetAttribute() == pcbnew.PAD_ATTRIB_PTH
                    else "top" if pad.IsOnLayer(pcbnew.F_Cu) else "bottom")
            place = pad.GetPosition()
            rows.append({"ref": part.GetReference(), "pin": pad.GetNumber(), "net": pad.GetNetname(),
                         "x_mm": place.x / 1e6, "y_mm": -place.y / 1e6, "side": side, "value": part.GetValue()})
    return rows


def write(folder: Path, rows: list[dict], bom: Path, gerbers: Path, array: dict, roles: dict) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    values = {r["ref"]: r["value"].replace(" C0G", "") for r in rows}
    with (folder / "netlist.csv").open("w", newline="", encoding="utf-8") as f:
        out = csv.DictWriter(f, ORDER, extrasaction="ignore")
        out.writeheader()
        out.writerows(rows)
    with (folder / "bom.csv").open("w", newline="", encoding="utf-8") as f, bom.open(encoding="utf-8-sig") as g:
        out = csv.writer(f)
        out.writerow(["ref", "value", "mpn", "lcsc", "footprint"])
        for row in csv.DictReader(g):
            for ref in row["Designator"].split(","):
                out.writerow([ref, values.get(ref, ""), row["Comment"], row["LCSC Part #"], row["Footprint"]])
    with zipfile.ZipFile(folder / "gerbers.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for path in sorted(gerbers.iterdir()):
            z.write(path, path.name)
    (folder / "array.json").write_text(json.dumps(array, indent=1), encoding="utf-8")
    (folder / "design.json").write_text(json.dumps(roles, indent=1), encoding="utf-8")


def find(rows: list[dict], net: str, letter: str) -> list[str]:
    """The pad on a net of the first part whose reference starts with a letter."""
    return next([r["ref"], r["pin"]] for r in rows if r["net"] == net and r["ref"].startswith(letter))


def astra(repository: Path, folder: Path) -> None:
    rows = pads(next((repository / "astra6.3/hardware").glob("*.kicad_pcb")))
    centres = [(26, -26), (78, -26), (130, -26), (26, -78), (130, -78), (26, -130), (78, -130), (130, -130)]
    antennas = [{"name": f"AE{i}", "x_mm": x, "y_mm": y, "feed": [f"AE{i}", "1"], "switch": find(rows, f"RF{i}", "U")}
                for i, (x, y) in enumerate(centres, 1)]
    prepreg, core = {"mm": 0.2104, "er": 4.4, "tan_d": 0.019}, {"mm": 1.065, "er": 4.6, "tan_d": 0.019}
    write(folder, rows, repository / "astra6.3/hardware/fab/BOM.csv", repository / "astra6.3/hardware/fab/gerbers", {
        "facing": "bottom", "antennas": antennas, "order": ["AE6", "AE4", "AE2", "AE1", "AE8", "AE7", "AE5", "AE3"],
        "stackup": [{"copper": "top"}, prepreg, {"copper": "inner1"}, core, {"copper": "inner2"}, prepreg,
                    {"copper": "bottom"}]},
        {"mcu": "U1", "usb": "J1", "vna": "J2", "switches": ["U2", "U4", "U5"]})
    shutil.copy2(repository / "astra6.3/hardware/schematic.pdf", folder / "schematic.pdf")


def opus(repository: Path, folder: Path) -> None:
    rows = pads(next((repository / "opus5.5/hw").glob("*.kicad_pcb")))
    antennas = []
    for i, name in enumerate(["NW", "N", "NE", "E", "SE", "S", "SW", "W"], 1):
        patch = next(r for r in rows if r["ref"] == f"AE{i}")
        # The first four patches are the other way round from the last four.
        antennas.append({"name": name, "x_mm": patch["x_mm"], "y_mm": patch["y_mm"], "group": "A" if i < 5 else "B",
                         "feed": find(rows, f"ANT_{name}", "C"), "switch": find(rows, f"/Switch/LEAFOUT_{name}", "U")})
    write(folder, rows, repository / "opus5.5/hw/fab/aoa-bom.csv", repository / "opus5.5/hw/fab/gerbers", {
        "facing": "top", "antennas": antennas, "order": [a["name"] for a in antennas],
        "stackup": [{"copper": "top"}, {"mm": 1.6, "er": 4.4, "tan_d": 0.018}, {"copper": "bottom"}]},
        {"mcu": "U5", "wifi": "U4", "usb": "J1", "vna": "J2", "switches": ["U6", "U7", "U8", "U9", "U10"]})
    with tempfile.TemporaryDirectory() as name:  # kicad-cli may write beside the schematic
        copy = Path(shutil.copytree(repository / "opus5.5/hw", Path(name) / "hw"))
        subprocess.run(["kicad-cli", "sch", "export", "pdf", "-o", str(folder.resolve() / "schematic.pdf"), str(copy / "aoa.kicad_sch")], check=True)


if __name__ == "__main__":
    source, target = Path(sys.argv[1]), Path(sys.argv[2])
    astra(source, target / "astra6.3")
    opus(source, target / "opus5.5")
