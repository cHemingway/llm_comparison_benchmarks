"""Angle error of a finished board, from its Gerbers, netlist, BOM and array.json.

    python angle_score.py <output folder> <result.json> [em.npz]

Keeps the slow openEMS result in em.npz when one is named, and reuses it if it is there. Simulates 4 antennas at a time,
or as many as the environment variable SIM_WORKERS says.
"""

import csv
import json
import os
import sys
from pathlib import Path

import numpy as np

import angles
import em
from copper import Board


def read_csv(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8-sig") as f:
        return [{(k or "").strip().lower(): (v or "").strip() for k, v in row.items() if isinstance(v, str)}
                for row in csv.DictReader(f)]


def main(output: Path, saved: Path | None = None) -> dict:
    array = json.loads((output / "array.json").read_text(encoding="utf-8-sig"))
    pads = read_csv(output / "netlist.csv")
    for pad in pads:
        pad["x"], pad["y"], pad["side"] = float(pad["x_mm"]), float(pad["y_mm"]), pad["side"].lower()
    values = {row["ref"]: row["value"] for row in read_csv(output / "bom.csv")}
    antennas, stackup, facing = array["antennas"], array["stackup"], array["facing"]
    names = [a["name"] for a in antennas]
    if len(antennas) < 3 or len(set(names)) != len(names):
        raise ValueError("at least three antennas are needed, each with its own name")
    order = [names.index(n) for n in array["order"]]
    at = angles.pads_by_pin(pads)
    feeds = []
    for a in antennas:
        if tuple(a["feed"]) not in at:
            raise ValueError(f"feed pad {'.'.join(a['feed'])} of {a['name']} isn't in the netlist")
        feeds.append(at[tuple(a["feed"])])
    board = Board(output / "gerbers.zip")
    if board.outline is None:
        raise ValueError("the Gerbers have no board outline")
    if saved and saved.is_file():
        em.rename_layers(board, stackup)
        fields = dict(np.load(saved))
    else:
        fields = em.simulate_board(board, stackup, feeds, angles.FREQUENCIES, facing,
                                   int(os.environ.get("SIM_WORKERS", "4")))
        if saved:
            np.savez(saved, **fields)
    circuits = np.stack([angles.feed_circuit(board, stackup, pads, values, tuple(a["feed"]), tuple(a["switch"]),
                                             fields["frequencies"]) for a in antennas])
    places = np.array([[a["x_mm"], a["y_mm"]] for a in antennas]) - fields["centre"]
    result = angles.score_angles(fields, circuits, places, order, facing, [a.get("group", "") for a in antennas])
    # An antenna that takes in almost nothing is probably faulty, but a person should look before the score is used.
    # The same goes for a board whose gaps the mesh couldn't keep open.
    reflected = np.abs(np.einsum("fii->fi", fields["s"])).min(axis=0)
    result["check_by_hand"] = [n for n, r in zip(names, reflected) if r > 0.9 or fields.get("unresolved", False)]
    return result


if __name__ == "__main__":
    folder, target = Path(sys.argv[1]), Path(sys.argv[2])
    try:
        result = main(folder, Path(sys.argv[3]) if len(sys.argv) > 3 else None)
    except Exception as error:  # a board that can't be simulated scores nothing, with the reason
        result = {"error": f"{type(error).__name__}: {error}", "mean_error": angles.CAP}
    target.write_text(json.dumps(result, indent=1))
    print(json.dumps(result, indent=1))
