# /// script
# requires-python = ">=3.11"
# dependencies = ["gerbonara==1.6.3", "shapely==2.1.2", "cadquery-ocp-novtk==8.0.1.2.0"]
# ///
"""Measure a finished supply: spacing on the board and in three dimensions, polarity, and size.

    uv run benchmarks/mains_psu/scoring/check_supply.py <output folder>

Distances come from the Gerbers, netlist.csv, voltages.csv and bodies.csv, and the limits from limits.json. A distance below its limit is
a fail. If all are met, the item is still left to the reviewers with the measurements, because the voltages and bodies are the design's own
figures and somebody has to check them.
"""

import argparse
import json
import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(next(p for p in HERE.parents if (p / "pcb_checks").is_dir())))

from pcb_checks import checklist, design, spacing, step  # noqa: E402
from pcb_checks.checklist import LEFT  # noqa: E402
from pcb_checks.files import read_csv  # noqa: E402
from pcb_checks.layout import board_size  # noqa: E402

KINDS = ("safety", "function")
LIMITS = json.loads((HERE / "limits.json").read_text(encoding="utf-8"))
CLAMP = re.compile(r"varistor|\bMOV\b|\bTVS\b|transient|\bSM[A-DF]J?\d|P[46]SM|P[46]KE|1\.5(KE|SMC)|\b5KP", re.IGNORECASE)
MAKERS = re.compile(r"claude|anthropic|openai|codex|chatgpt|\bgpt|gemini|\bopus\b|\bsonnet\b|\bastra\b", re.IGNORECASE)
JOINED = "closer than the limit, but a small resistor joins the nets, so work out the voltage across it"
CLAMP_REFS = ("RV", "MOV", "VR", "VDR", "TVS")


class Supply(design.Design):
    """A board with the voltage on each net, the bodies on it and the output folder it came from."""

    def __init__(self, pads, bom, info, board, output: Path):
        super().__init__(pads, bom, info, board, ground=info.get("neutral", ""))
        self.info, self.output = info, output
        self.volts_on = {r["net"]: (float(r["min_v"]), float(r["max_v"]), r["kind"].lower()) for r in read_csv(output / "voltages.csv")}
        if wrong := [n for n, (low, high, kind) in self.volts_on.items() if low > high or kind not in ("mains", "steady", "switching")]:
            raise ValueError(f"voltages.csv: wrong kind, or highest below lowest: {', '.join(wrong)}")
        self.bodies = spacing.read_bodies(output / "bodies.csv")
        self.thickness = float(info.get("thickness_mm", 1.6))

    def clamps(self) -> list[str]:
        """Those across the mains or the reservoir. One on the 5 V output does nothing for the spacing."""
        found = [r for r in self.bom if self.kind(r) in CLAMP_REFS or CLAMP.search(self.text(r))]
        nets = {r: [self.volts_on[n] for n in set(self.of.get(r, {}).values()) if n in self.volts_on] for r in found}
        return [r for r in found if not nets[r] or any(rms(a, b) >= LIMITS["spacing"]["low_voltage"] for a in nets[r] for b in nets[r])]

    def joined(self, a: str, b: str) -> str | None:
        """The small resistor that joins two steady nets, if there is one, so that they rise and fall together."""
        if self.volts_on[a][2] != "steady" or self.volts_on[b][2] != "steady":
            return None
        return next((r for r, other in self.across(a, "R") if other == b and (self.value(r) or math.inf) <= LIMITS["spacing"]["joined_ohm"]), None)

    # for the reviewers
    def close_ups(self) -> list[str]:
        """Each chip, clamp and rectifier or other diode, and the fuse."""
        return sorted(r for r in self.bom if self.kind(r) in ("U", "IC", "Q", "D") or r in (*self.clamps(), self.info.get("fuse")))

    def with_datasheet(self) -> list[str]:
        """Everything but resistors, as nearly every rating matters here. A fuse can be a resistor."""
        return sorted(r for r in self.bom if self.kind(r) != "R" or r == self.info.get("fuse"))

    def extra_facts(self, folder: Path) -> str:
        """The design's own voltages, bodies, calculations and notes, to be checked. Lines that name a model or its maker are left out,
        so that reviewers can't tell whose design it is."""
        lines = ["", "# The design's own figures", "", "These are the designer's claims. Check them against the schematic and datasheets before you use them.", "",
                 *(f"- {net}: {low:g} to {high:g} V from neutral, {kind}" for net, (low, high, kind) in self.volts_on.items()), "",
                 "Bodies, from bodies.csv: lowest corner, then size, in mm. z is 0 on top of the board. Seen from above and two sides in bodies.png.", ""]
        lines += [f"- {s.ref}: {'box' if s.axis is None else 'cylinder along ' + 'xyz'[s.axis]} at {', '.join(f'{v:g}' for v in s.low)}, "
                  f"{' x '.join(f'{v:g}' for v in s.size)}, {'metal on ' + s.net if s.metal else 'insulating'}" for s in self.bodies]
        self.draw_bodies(folder)
        if (path := self.output / "calculations.pdf").is_file():
            import pymupdf

            from pcb_checks.review import save_pdf
            with pymupdf.open(path) as document:
                lines += ["", f"The design calculations are in {save_pdf(document, 'calculations', folder)}."]
            if (text := folder / "calculations.txt").is_file():
                text.write_text(anonymous(text.read_text(encoding="utf-8")), encoding="utf-8")
        else:
            lines += ["", "There is no calculations.pdf."]
        if (path := self.output / "README.md").is_file():
            (folder / "notes.txt").write_text(anonymous(path.read_text(encoding="utf-8", errors="replace")), encoding="utf-8")
            lines.append("The designer's notes, with how to assemble it, are in notes.txt.")
        return "\n".join(lines) + "\n"

    def draw_bodies(self, folder: Path) -> None:
        import matplotlib

        matplotlib.use("Agg")
        from matplotlib import pyplot
        x0, y0, x1, y1 = self.board.outline.bounds
        figure, every = pyplot.subplots(3, 1, figsize=(12, 18), dpi=100)
        for axes, (across, up), title in zip(every, ((0, 1), (0, 2), (1, 2)), ("from above", "from the side, along y", "from the side, along x")):
            low, high = ((x0, y0, -self.thickness), (x1, y1, 0.0))
            axes.add_patch(pyplot.Rectangle((low[across], low[up]), high[across] - low[across], high[up] - low[up], facecolor="#cfe3cf", edgecolor="black"))
            for body in self.bodies:
                corner, size = (body.low[across], body.low[up]), (body.size[across], body.size[up])
                axes.add_patch(pyplot.Rectangle(corner, *size, facecolor="#e2a88c" if body.metal else "none", edgecolor="#7a3b22" if body.metal else "#2040c0", alpha=0.6))
                axes.text(corner[0] + size[0] / 2, corner[1] + size[1] / 2, body.ref, fontsize=8, ha="center", va="center")
            axes.autoscale_view()
            axes.set(aspect="equal", title=f"bodies {title} (mm). Metal is filled")
        figure.savefig(folder / "bodies.png", bbox_inches="tight")
        pyplot.close(figure)


def anonymous(text: str) -> str:
    return "\n".join(line for line in text.splitlines() if not MAKERS.search(line))


def rms(a: tuple, b: tuple) -> float:
    """The RMS voltage between two nets, each given as its lowest and highest voltage and its kind.

    Mains is a sine and the others are steady at whichever end is worse. A switching net counts as steady at the highest voltage it reaches,
    but two of them are taken to move together, like a converter's own supply that rides on its switch node."""
    if a[2] == b[2] == "switching":
        return max(abs(a[0] - b[0]), abs(a[1] - b[1]))
    waves = [(high - low) / 2 if kind == "mains" else 0.0 for low, high, kind in (a, b)]
    ends = [((low + high) / 2,) if kind == "mains" else (low, high) for low, high, kind in (a, b)]
    return math.hypot((waves[0] - waves[1]) / math.sqrt(2), max(abs(x - y) for x in ends[0] for y in ends[1]))


def surface_limit(volts: float) -> float:
    """Millimetres along the surface. Beyond the table it grows in proportion."""
    table = LIMITS["spacing"]["surface"]
    if volts <= table[0][0]:
        return table[0][1]
    for (v0, d0), (v1, d1) in zip(table, table[1:]):
        if volts <= v1:
            return d0 + (d1 - d0) * (volts - v0) / (v1 - v0)
    return table[-1][1] * volts / table[-1][0]


def limits(d: Supply, a: str, b: str) -> tuple[float, float, float] | None:
    """The RMS voltage between two nets, and the least distance through air and along the surface. None if it is low."""
    volts, rules = rms(d.volts_on[a], d.volts_on[b]), LIMITS["spacing"]
    if volts < rules["low_voltage"]:
        return None
    # Ahead of the clamp is the line's own net, up to the fuse. The fuse itself sees no more than the clamp lets through.
    behind_fuse = d.of.get(d.info.get("fuse", ""), {}).values()
    ahead = d.info["line"] in (a, b) and not {a, b} <= set(behind_fuse)
    return volts, rules["air_unclamped_mm"] if ahead or not d.clamps() else rules["air_mm"], surface_limit(volts)


def unknown(d: Supply) -> list[str]:
    return sorted({*d.on, *(s.net for s in d.bodies if s.metal)} - d.volts_on.keys())


def board_spacing(d: Supply, _) -> tuple[str, str]:
    copper, shorts = spacing.net_copper(d)
    if shorts:
        return "no", "; ".join(shorts[:5])
    if missing := unknown(d):
        return LEFT, f"no usable voltage for {', '.join(missing)}"
    under, slotted, pins, joined, closest = [], [], [], [], []
    for gap in spacing.copper_gaps(d, copper, spacing.cutouts(d.output / "gerbers.zip")):
        if (need := limits(d, *gap.nets)) is None:
            continue
        volts, air, surface = need
        text = f"{gap}, needs {max(air, surface):.2f} for {volts:.0f} V"
        closest.append((gap.mm / max(air, surface), text))
        if gap.mm < max(air, surface) - 0.005:
            if resistor := d.joined(*gap.nets):
                joined.append(f"{text}, joined by {resistor}")
            else:
                (pins if gap.package else slotted if gap.slot and gap.mm >= air else under).append(text)
    if under:
        return "no", "; ".join(under)
    if not closest:
        return LEFT, "no two nets more than 50 V apart were found on one layer"
    notes = [f"closest: {'; '.join(t for _, t in sorted(closest)[:4])}"]
    if pins:
        notes.append(f"compare with the package's land pattern: {'; '.join(pins)}")
    if joined:
        notes.append(f"{JOINED}: {'; '.join(joined)}")
    if slotted:
        notes.append(f"there is a slot, so work out the way round it: {'; '.join(slotted)}")
    return LEFT, "the script finds enough space, if voltages.csv is right. " + ". ".join(notes)


def body_spacing(d: Supply, _) -> tuple[str, str]:
    absent = sorted(set(d.bom) - {s.ref for s in d.bodies})
    if missing := unknown(d):
        return LEFT, f"no usable voltage for {', '.join(missing)}"
    metal, (copper, shorts) = [s for s in d.bodies if s.metal], spacing.net_copper(d)
    if shorts:
        return LEFT, "nets are shorted, so which copper is which isn't known. See board_spacing"
    under, joined, closest = [], [], []

    def compare(names: str, a: str, b: str, measure) -> None:
        if a == b or (need := limits(d, a, b)) is None:
            return
        found = measure()
        text = f"{names} ({a} to {b}) {found:.2f} mm, needs {need[1]:.2f}"
        closest.append((found / need[1], text))
        if found < need[1] - 0.005:
            resistor = d.joined(a, b)
            (joined if resistor else under).append(f"{text}, joined by {resistor}" if resistor else text)

    for n, one in enumerate(metal):
        for other in metal[n + 1:]:
            if one.ref != other.ref:  # a part's own terminals are its maker's business
                compare(f"{one.ref} and {other.ref}", one.net, other.net, lambda: spacing.between(one, other))
        own = set(d.of[one.ref].values())
        for (net, layer), shape in copper.items():
            if net not in own:
                height = 0.0 if layer == "top" else -d.thickness
                compare(f"{one.ref} and copper on the {layer}", one.net, net, lambda: spacing.to_copper(one, shape, height))
    if under:
        return "no", "; ".join(under)
    notes = [f"closest: {'; '.join(t for _, t in sorted(closest)[:4])}"] if closest else ["no metal bodies at different voltages"]
    if joined:
        notes.append(f"{JOINED}: {'; '.join(joined)}")
    if absent:
        notes.append(f"not in bodies.csv: {', '.join(absent)}")
    if cans := [r for r in d.bom if re.search(r"electrolytic|\bCP_|CAPAE", d.text(r), re.IGNORECASE) and not any(s.ref == r and s.metal for s in d.bodies)]:
        notes.append(f"no metal can given for {', '.join(cans)}")
    return LEFT, "the script finds enough space, if bodies.csv is right. " + ". ".join(notes)


def output_polarity(d: Supply, _) -> tuple[str, str]:
    line, neutral, output = (d.info[k] for k in ("line", "neutral", "output"))
    if absent := [n for n in (line, neutral, output) if n not in d.on]:
        return "no", f"not in the netlist: {', '.join(absent)}"
    low, high, _ = d.volts_on[output]
    if high <= 0 or low < 0:
        return "no", f"{output} is {low:g} to {high:g} V from neutral"
    pieces = {d.board.group_at(p["x"], p["y"], p["side"]) for p in d.on[neutral]}
    if len(pieces) > 1 or None in pieces:
        return "no", f"{neutral} is in {len(pieces)} pieces of copper that don't join"
    drilled = [(x, y) for x, y, diameter in d.board.holes if diameter >= 0.99]
    wires = {net: sum(any(math.dist((p["x"], p["y"]), h) < 0.1 for h in drilled) for p in d.on[net] if not d.fitted(p["ref"]) or d.connector(p["ref"]))
             for net in (line, neutral, output)}
    if wires[line] < 1 or wires[neutral] < 2 or wires[output] < 1:
        return LEFT, f"expected wire holes of 1 mm for L, N, +5V and 0V, with N and 0V on {neutral}; found {wires}"
    return LEFT, f"0 V and N are one piece of copper, {neutral}, with a wire hole each. voltages.csv gives {output} as {low:g} to {high:g} V: is it positive in the circuit?"


CHECKS = {"board_spacing": board_spacing, "body_spacing": body_spacing, "output_polarity": output_polarity}


def size(d: Supply) -> dict:
    """The volume of the box around the supply, from bodies.csv, and of the box around assembly.step to check it against.
    Wires in the four holes aren't counted as leads."""
    leads = any(p["side"] == "through" and d.fitted(p["ref"]) for p in d.pads)
    width, height, _ = board_size(d.output / "gerbers.zip", d.board)
    solids = spacing.bounding_box(d.bodies, d.board.outline, d.thickness, LIMITS["below_board_mm"] if leads else 0.0)
    return {"size_cm3": round(math.prod(solids) / 1000, 3), "box_mm": [round(v, 2) for v in solids], "board_mm": [round(width, 2), round(height, 2)],
            "not_in_bodies": sorted(set(d.bom) - {s.ref for s in d.bodies}), **step_size(d.output / "assembly.step", solids)}


def step_size(path: Path, solids: tuple[float, float, float]) -> dict:
    """The box around the STEP file. check: what a person has to look at, if it can't be measured or isn't the same size as the bodies.csv box."""
    try:
        box = step.bounding_box(path)
    except ValueError as error:
        return {"check": str(error)}
    found = {"step_cm3": round(math.prod(box) / 1000, 3), "step_mm": [round(v, 2) for v in box]}
    if max(abs(math.log(a / b)) if a and b else math.inf for a, b in zip(sorted(box), sorted(solids))) > math.log(1 + LIMITS["step_agreement"]):
        found["check"] = f"assembly.step measures {' x '.join(f'{v:.1f}' for v in box)} mm, but bodies.csv {' x '.join(f'{v:.1f}' for v in solids)} mm"
    return found


def read(output: Path) -> Supply:
    return design.read(output, lambda *files: Supply(*files, output))


def lists() -> dict[str, dict]:
    return {k: checklist.load(HERE / f"checklist-{k}.json") for k in KINDS}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("output", type=Path)
    parser.add_argument("--json", type=Path, help="write the answers here")
    args = parser.parse_args()
    supply = read(args.output)
    results = checklist.answer(supply, lists(), CHECKS)
    for kind, result in results.items():
        print(f"\n{kind}: {len(result['items'])} settled, {len(result['left'])} left for reviewers")
        for item in result["items"]:
            print(f"  {item['answer']:8}{item['id']:20}{item['evidence']}")
        for name, why in result["left"].items():
            print(f"  {'-':8}{name:20}{why}")
    print(f"\nsize: {size(supply)}")
    if args.json:
        args.json.write_text(json.dumps(results, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
