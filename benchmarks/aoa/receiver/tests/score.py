"""Automatic checks and the simulated angle error of a finished board. Writes checks.json, angles.json, em.npz
and reward.txt.

    python score.py <output folder> <results folder>

The reward is the angle score, 0 to 1, times the share of checks passed. The design review and cost are scored
separately.
"""

import collections
import json
import sys
from pathlib import Path

import angle_score
from copper import Board

FILES = ["schematic.pdf", "pcb.pdf", "gerbers.zip", "bom.csv", "cpl.csv", "netlist.csv", "array.json", "design.json",
         "cost.csv", "README.md"]
MAX_FILE = 50_000_000
MAX_SIZE = 160.0  # mm
BEST, PASS, WORST = 2.0, 5.0, 15.0  # degrees of mean error, for marks of 1, 0.7 and 0


def marks(error: float) -> float:
    if error <= PASS:
        return min(1.0, 0.7 + 0.3 * (PASS - error) / (PASS - BEST))
    return max(0.0, 0.7 * (WORST - error) / (WORST - PASS))


def run_checks(output: Path) -> dict[str, dict]:
    checks: dict[str, dict] = {}

    def check(name: str, function) -> None:
        try:
            passed, detail = function()
        except Exception as exc:  # an unreadable file fails the checks that need it
            passed, detail = False, f"{type(exc).__name__}: {exc}"[:300]
        checks[name] = {"passed": bool(passed), "detail": str(detail)}

    loaded = {}

    def files():
        missing = [f for f in FILES if not (output / f).is_file() or not 0 < (output / f).stat().st_size < MAX_FILE]
        case = [p.suffix.lower() for p in (output / "case").glob("*")] if (output / "case").is_dir() else []
        missing += [f"case/*{s}" for s in (".step", ".stl") if s not in case and not (s == ".step" and ".stp" in case)]
        return not missing, f"missing or empty: {missing}" if missing else ""

    def load():
        loaded["design"] = json.loads((output / "design.json").read_text(encoding="utf-8-sig"))
        loaded["array"] = json.loads((output / "array.json").read_text(encoding="utf-8-sig"))
        loaded["bom"] = {ref.strip(): row for row in angle_score.read_csv(output / "bom.csv")
                         for ref in row["ref"].split(",")}
        return True, ""

    def copper():
        pads = angle_score.read_csv(output / "netlist.csv")
        board = loaded["board"] = Board(output / "gerbers.zip")
        pieces, nets, missed = collections.defaultdict(set), collections.defaultdict(set), []
        for pad in pads:
            piece = board.group_at(float(pad["x_mm"]), float(pad["y_mm"]), pad["side"].lower())
            if piece is None:
                missed.append(f"{pad['ref']}.{pad['pin']}")
            elif pad["net"]:
                pieces[pad["net"]].add(piece)
                nets[piece].add(pad["net"])
        opens = [n for n, p in pieces.items() if len(p) > 1]
        # A patch with two feeds joins their nets on purpose, one for each polarisation. It is only copper, so it isn't in the parts list.
        antennas = {a["feed"][0] for a in loaded.get("array", {}).get("antennas", [])} - set(loaded.get("bom", {}))
        joined = [{p["net"] for p in pads if p["ref"] == ref} for ref in antennas]
        shorts = [sorted(n)[:4] for n in nets.values() if len(n) > 1 and not any(n <= j for j in joined)]
        return not (missed or opens or shorts), (
            f"{len(pads)} pads; {len(missed)} not on copper {missed[:5]}; open {opens[:5]}; shorted {shorts[:5]}")

    def size():
        x0, y0, x1, y1 = loaded["board"].outline.bounds
        # The outline is measured to the outside of the drawn line, so allow for its width.
        fits = max(x1 - x0, y1 - y0) <= MAX_SIZE + 0.5
        full = loaded["board"].outline.area / loaded["board"].outline.minimum_rotated_rectangle.area
        return fits and full > 0.97, f"{x1 - x0:.1f} x {y1 - y0:.1f} mm, fills {full:.0%} of its bounding box"

    def part(role: str, wanted: str):
        ref = loaded["design"][role]
        text = " ".join(loaded["bom"][ref].values()).lower().replace("-", "")
        return wanted in text, f"{ref}: {text[:120]}"

    def switched():
        switches = set(loaded["design"]["switches"])
        loose = [a["name"] for a in loaded["array"]["antennas"] if a["switch"][0] not in switches]
        unused = {a["name"] for a in loaded["array"]["antennas"]} ^ set(loaded["array"]["order"])
        pins = [tuple(a["switch"]) for a in loaded["array"]["antennas"]]
        return not loose and not unused and len(set(pins)) == len(pins), (
            f"not on a listed switch: {loose}; not in both lists: {sorted(unused)}; {len(pins)} antennas")

    check("all files present", files)
    check("design files readable", load)
    check("copper matches netlist", copper)
    check("fits 160 x 160 mm", size)
    check("uses an nRF5340", lambda: part("mcu", "nrf5340"))
    check("uses an ESP32-C3", lambda: part("wifi", "esp32c3"))
    check("every antenna has its own switch pin", switched)
    return checks


def main() -> None:
    output, results = Path(sys.argv[1]), Path(sys.argv[2])
    checks = run_checks(output)
    (results / "checks.json").write_text(json.dumps(checks, indent=2), encoding="utf-8")
    for name, result in checks.items():
        print("PASS" if result["passed"] else "FAIL", name, "-", result["detail"])
    try:
        found = angle_score.main(output, results / "em.npz")
    except Exception as exc:  # a board that can't be simulated scores nothing, with the reason
        found = {"error": f"{type(exc).__name__}: {exc}", "mean_error": angle_score.angles.CAP}
    # A board with an antenna that doesn't work can't pass, however well the others do without it.
    found["marks"] = marks(found["mean_error"]) * (0.5 if found.get("dead_antennas") else 1)
    (results / "angles.json").write_text(json.dumps(found, indent=2), encoding="utf-8")
    share = sum(c["passed"] for c in checks.values()) / len(checks)
    (results / "reward.txt").write_text(f"{found['marks'] * share:.4f}\n")
    print(json.dumps(found))


if __name__ == "__main__":
    main()
