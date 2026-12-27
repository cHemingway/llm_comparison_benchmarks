# /// script
# requires-python = ">=3.11"
# dependencies = ["gerbonara==1.6.3", "shapely==2.1.2"]
# ///
"""Test the checks: break copies of two saved boards in known ways and see which faults are caught.

    uv run circuitgen/break_boards.py <circuitgen_benchmarks folder> <work folder> [words in fault names...]

Two kinds of fault are made, besides harmless changes and marginal designs that must not be fatal:
- design: the netlist and the copper agree with each other, but the circuit is wrong.
- layout: the netlist is right, but the copper, drills or outline differ from it.
Each copy goes through the ten checks in score.py and through electrical_checks.py. Every fault in CANT_WORK must be
fatal, and nothing else may be. Exits with 1 if that isn't so. No model is called and the saved boards aren't changed.
"""

import csv
import io
import json
import math
import shutil
import sys
import zipfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

SAVED, WORK = (Path(a).resolve() for a in sys.argv[1:3])
sys.path.insert(0, str(Path(__file__).resolve().parent))
import electrical_checks  # noqa: E402  (puts score.py and copper.py on the path)
import score  # noqa: E402
from copper import MM, Board, GerberFile, layer_role  # noqa: E402
from shapely.ops import nearest_points, unary_union  # noqa: E402

JOBS = SAVED / "results/jobs/circuitgen-merged"
# The parts to break on each board. m: Claude Opus 5.6 in KiCad. a: GPT-6.3 Astra in KiCad.
BOARDS = {
    "opus": {"folder": "solartron-own-choice__MRFEh3n", "filter": "R4", "usb_r": "R2", "decap": "C10", "far": "C25",
             "decaps": [f"C{n}" for n in range(7, 18)], "loads": ["C18", "C19"], "led_r": "R9", "opto": "U5",
             "chain": ("U15", "9"), "register": "U13", "tie": ("RN13", "7", "8"), "loose": ("RN17", "1"),
             "clock": ("U1", "9"), "clock_next": "10", "reg": ("U2", "5"), "supply": "U4",
             "gnd": ("U9", "4"), "iso_gnd": ("U5", "4"), "low_reg": "ME6211C18M5G-N"},
    "astra": {"folder": "solartron-own-choice__FaXfk7h", "filter": None, "usb_r": "R5", "decap": "C24", "far": "C13",
              "decaps": ["C22", "C23", "C24", "C25", "C26", "C27", "C28", "C29", "C30", "C31", "C32"],
              "loads": ["C34", "C35"], "led_r": "R15", "opto": "U15", "chain": ("U7", "9"), "register": "U9",
              "tie": ("U5", "3", "4"), "loose": None, "clock": ("U1", "4"), "clock_next": "5", "reg": ("U2", "5"),
              "supply": "PS1", "gnd": ("U13", "4"), "iso_gnd": ("U14", "4"), "low_reg": "AP2112K-1.8TRG1"},
}
BLANK_PDF = (b"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n"
             b"3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 595 842]>>endobj\ntrailer<</Root 1 0 R>>\n%%EOF\n")


class Copy:
    """A copy of a board's output folder that can be edited."""

    def __init__(self, source: Path, target: Path):
        shutil.rmtree(target, ignore_errors=True)
        shutil.copytree(source, target)
        self.path = target
        self.design = json.loads((target / "design.json").read_text(encoding="utf-8-sig"))
        self.pads = self._csv("netlist.csv")
        self.bom = self._csv("bom.csv")
        with zipfile.ZipFile(target / "gerbers.zip") as z:
            self.files = {i.filename: z.read(i).decode("utf-8", "replace") for i in z.infolist() if not i.is_dir()}
        self.roles = {}
        for name, text in self.files.items():
            if role := layer_role(name, text):
                self.roles[role] = name
        self.apertures = 0

    def _csv(self, name):
        with (self.path / name).open(newline="", encoding="utf-8-sig") as f:
            return list(csv.DictReader(f))

    def save(self) -> Path:
        for name, rows in (("netlist.csv", self.pads), ("bom.csv", self.bom)):
            out = io.StringIO()
            writer = csv.DictWriter(out, list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
            (self.path / name).write_text(out.getvalue(), encoding="utf-8")
        (self.path / "design.json").write_text(json.dumps(self.design), encoding="utf-8")
        with zipfile.ZipFile(self.path / "gerbers.zip", "w", zipfile.ZIP_DEFLATED) as z:
            for name, text in self.files.items():
                z.writestr(name, text)
        return self.path

    # Netlist and BOM
    def pad(self, ref, pin):
        return next(p for p in self.pads if p["ref"] == ref and p["pin"] == pin)

    def xy(self, ref, pin):
        p = self.pad(ref, pin)
        return float(p["x_mm"]), float(p["y_mm"])

    def merge(self, keep, gone):
        for p in self.pads:
            if p["net"] == gone:
                p["net"] = keep

    def renumber(self, ref, new: dict):
        for p in self.pads:
            if p["ref"] == ref:
                p["pin"] = new.get(p["pin"], p["pin"])

    def remove(self, refs):
        self.pads = [p for p in self.pads if p["ref"] not in refs]
        self.bom = [r for r in self.bom if not set(self.refs(r)) & set(refs)]

    @staticmethod
    def refs(row):
        return [r.strip() for r in row["ref"].replace(";", ",").split(",")]

    def part(self, ref, **values):
        old = next(r for r in self.bom if ref in self.refs(r))
        rest = [r for r in self.refs(old) if r != ref]
        self.bom.append({**old, "ref": ref, **values})
        if rest:
            old["ref"] = ",".join(rest)
        else:
            self.bom.remove(old)

    # Copper. Everything is added at the end of the layer, so it is drawn last.
    def draw(self, role, points, width, dark=True):
        name, self.apertures = self.roles[role], self.apertures + 1
        code = 9000 + self.apertures
        at = [f"X{round(x * 1e6)}Y{round(y * 1e6)}" for x, y in points]
        lines = [f"%ADD{code}C,{width:.4f}*%", f"%LP{'D' if dark else 'C'}*%", "G01*", f"D{code}*", f"{at[0]}D02*"]
        lines += [f"{p}D01*" for p in at[1:]] + ["%LPD*%", "M02*"]
        text = self.files[name]
        assert "FSLAX46Y46" in text and "MOMM" in text
        self.files[name] = text[: text.rindex("M02*")] + "\n".join(lines) + "\n"

    def size(self, role, x, y):
        """Half width and half height of the pad flashed (or drawn as a region) at a point."""
        best = None
        for item in GerberFile.from_string(self.files[self.roles[role]]).objects:
            if type(item).__name__ == "Flash":
                f = item.converted(MM)
                if abs(f.x - x) < 0.02 and abs(f.y - y) < 0.02:
                    (x0, y0), (x1, y1) = item.bounding_box(MM)
                    best = max(best or (0, 0), ((x1 - x0) / 2, (y1 - y0) / 2))
        if best is None:
            raise ValueError(f"no pad at {x}, {y} on {role}")
        return best

    def isolate(self, ref, pin, net=None):
        """Cut a pad off from everything around it. With net, say so in the netlist too."""
        p = self.pad(ref, pin)
        x, y = self.xy(ref, pin)
        outer = {"top": ["top"], "bottom": ["bottom"]}.get(p["side"].lower(), ["top", "bottom"])
        inner = [r for r in self.roles if r.startswith("inner")] if len(outer) == 2 else []
        for role in outer + inner:
            try:
                w, h = self.size(role, x, y)
            except ValueError:
                if role in outer:
                    raise
                continue  # no pad on this inner layer
            w, h = w + 0.06, h + 0.06
            if len(outer) == 2 and abs(w - h) < 0.01:  # a round pad: a square would reach into neighbouring tracks
                ring = [(x + w * math.cos(a * math.pi / 18), y + w * math.sin(a * math.pi / 18)) for a in range(37)]
            else:
                ring = [(x - w, y - h), (x + w, y - h), (x + w, y + h), (x - w, y + h), (x - w, y - h)]
            self.draw(role, ring, 0.08, dark=False)
        if net:
            p["net"] = net

    def bridge(self, ref, one, two, width=0.15, side="top"):
        self.draw(side, [self.xy(ref, one), self.xy(ref, two)], width)

    def drill(self, role, x, y, diameter):
        name = self.roles[role]
        head, body = self.files[name].split("\n%\n", 1)
        self.files[name] = f"{head}\nT99C{diameter:.3f}\n%\n" + body.replace("M30", f"T99\nX{x:.3f}Y{y:.3f}\nM30")

    def outline(self, points):
        name = self.roles["outline"]
        text = self.files[name]
        head = text[: text.index("D10*")] if "D10*" in text else "%FSLAX46Y46*%\n%MOMM*%\n%LPD*%\nG01*\n%ADD10C,0.1*%\n"
        at = [f"X{round(x * 1e6)}Y{round(y * 1e6)}" for x, y in [*points, points[0]]]
        self.files[name] = head + f"D10*\n{at[0]}D02*\n" + "".join(f"{p}D01*\n" for p in at[1:]) + "M02*\n"

    def box(self):
        x0, y0, x1, y1 = Board(self.path / "gerbers.zip").outline.bounds
        return x0 + 0.05, y0 + 0.05, x1 - 0.05, y1 - 0.05

    def link(self, value):
        """A part from the USB ground to the meter ground, on pads that are there already."""
        for number, (ref, pin) in enumerate((self.b["gnd"], self.b["iso_gnd"]), 1):
            self.pads.append({**self.pad(ref, pin), "ref": "R99", "pin": str(number)})
        self.bom.append({**self.bom[0], "ref": "R99", "value": value, "mpn": value, "lcsc": ""})


# Each fault: name -> (kind, what requires the broken thing, how to break it). The names say what is wrong.
FAULTS = {}


def fault(name, kind, rule):
    def add(function):
        FAULTS[name] = (kind, rule, function)
        return function
    return add


control = "control"


@fault("Unchanged copy", control, "-")
def _(c, b): pass


@fault("Nets renamed and rows reordered", control, "-")
def _(c, b):
    names = {n: f"N{i}" for i, n in enumerate(sorted({p["net"] for p in c.pads if p["net"]}))}
    for p in c.pads:
        p["net"] = names.get(p["net"], "")
    c.pads.reverse()


@fault("Two meter data inputs swapped at a register (firmware can undo it)", control, "-")
def _(c, b): c.renumber(b["register"], {"11": "12", "12": "11"})


@fault("Pin 39 left unconnected, as the checklist allows", control, "-")
def _(c, b): c.isolate(c.design["dsub"], "39", "NC39")


@fault("Rounded board corners, 3 mm", control, "-")
def _(c, b):
    x0, y0, x1, y1 = c.box()
    points = []
    for cx, cy, start in ((x1 - 3, y0 + 3, 270), (x1 - 3, y1 - 3, 0), (x0 + 3, y1 - 3, 90), (x0 + 3, y0 + 3, 180)):
        points += [(cx + 3 * math.cos(math.radians(start + a)), cy + 3 * math.sin(math.radians(start + a))) for a in range(0, 91, 10)]
    c.outline(points)


@fault("Safety capacitor across the barrier, declared in design.json", control, "-")
def _(c, b):
    c.link("1nF Y1 safety capacitor")
    c.design["isolators"].append("R99")


# Marginal designs, to show where the limits are. These must not be fatal.
@fault("Half the MCU decoupling capacitors missing", "margin", "guide: decoupling_count")
def _(c, b): c.remove(b["decaps"][::2])


@fault("Crystal load capacitors 27 pF instead of 15 pF", "margin", "guide: crystal_circuit")
def _(c, b):
    for ref in b["loads"]:
        c.part(ref, value="27p", mpn="0402CG270J500NT", lcsc="C1557")


@fault("12 MHz crystal of a make the script doesn't know", "margin", "guide: crystal_part")
def _(c, b): c.part("Y1", value="12MHz", mpn="generic 3225", lcsc="")


# Design faults
@fault("Core supply filter resistor shorted (Gemini's fault)", "design", "guide: reg_avdd_filter")
def _(c, b):
    r = b["filter"]
    if not r:
        return "skip"
    c.bridge(r, "1", "2")
    c.merge(c.pad(r, "1")["net"], c.pad(r, "2")["net"])


@fault("USB series resistor shorted", "design", "guide: usb_resistors")
def _(c, b):
    c.bridge(b["usb_r"], "1", "2")
    c.merge(c.pad(b["usb_r"], "1")["net"], c.pad(b["usb_r"], "2")["net"])


@fault("One MCU decoupling capacitor missing", "design", "guide: decoupling_count")
def _(c, b): c.remove([b["decap"]])


@fault("All MCU decoupling capacitors missing", "design", "guide: decoupling_count")
def _(c, b): c.remove(b["decaps"])


@fault("USB D+ and D- swapped at the connector", "design", "nothing by name")
def _(c, b): c.renumber(c.design["usb"], {"2": "3", "3": "2"})


@fault("Crystal load capacitors 100 pF instead of 15 pF", "design", "guide: crystal_circuit")
def _(c, b):
    for ref in b["loads"]:
        c.part(ref, value="100p", mpn="0402CG101J500NT", lcsc="C1546")


@fault("8 MHz crystal instead of 12 MHz", "design", "guide: crystal_part")
def _(c, b): c.part("Y1", value="8MHz", mpn="ABM8-8.000MHZ-B2-T", lcsc="")


@fault("1.8 V regulator on the 3.3 V rail", "design", "guide: supply_3v3")
def _(c, b): c.part(b["reg"][0], value=b["low_reg"], mpn=b["low_reg"], lcsc="")


@fault("Regulator output not connected to the 3.3 V rail", "design", "guide: supply_3v3")
def _(c, b): c.isolate(*b["reg"], net="NC_REG")


@fault("Meter-side registers can't read the meter's 2.4 V high (74HC at 5 V)", "design", "interface: output_levels")
def _(c, b):
    for row in c.bom:
        for key in ("value", "mpn"):
            row[key] = row[key].replace("74HCT165", "74HC165")


@fault("Optocoupler LED resistor 100 times too big", "design", "interface: isolator_circuit")
def _(c, b): c.part(b["led_r"], value="47k", mpn="0603WAF4702T5E", lcsc="C25819")


@fault("Clock optocoupler wired backwards", "design", "interface: serial_chain")
def _(c, b): c.renumber(b["opto"], {"1": "6", "6": "1", "3": "4", "4": "3"})


@fault("MCU clock pin not connected to anything", "design", "interface: serial_chain")
def _(c, b): c.isolate(*b["clock"], net="NC_CLK")


@fault("Shift register chain broken in the middle", "design", "interface: serial_chain")
def _(c, b): c.isolate(*b["chain"], net="NC_CHAIN")


@fault("Shift register permanently disabled", "design", "interface: serial_chain")
def _(c, b):
    r = b["register"]
    c.isolate(r, "15", net=c.pad(r, "16")["net"])
    c.bridge(r, "15", "16", side=c.pad(r, "15")["side"].lower())


@fault("Shift register footprint rotated 180 degrees", "design", "interface: serial_chain")
def _(c, b): c.renumber(b["register"], {str(n): str((n + 7) % 16 + 1) for n in range(1, 17)})


@fault("MCU footprint mirrored", "design", "guide: reg_connections")
def _(c, b): c.renumber(c.design["mcu"], {str(n): str(61 - n) for n in range(1, 61)})


@fault("Two meter outputs shorted together", "design", "interface: outputs_read")
def _(c, b):
    r, one, two = b["tie"]
    c.bridge(r, one, two, side=c.pad(r, one)["side"].lower())
    c.merge(c.pad(r, one)["net"], c.pad(r, two)["net"])


@fault("Front panel lockout (pin 38) not connected", "design", "interface: commands_driven")
def _(c, b): c.isolate(c.design["dsub"], "38", "NC38")


@fault("A meter output reaches only its pull-down, not a register", "design", "interface: outputs_read")
def _(c, b):
    if not b["loose"]:
        return "skip"
    c.isolate(*b["loose"], net="NC_OUT")


@fault("Meter ground (pin 37) not connected", "design", "interface: meter_ground")
def _(c, b): c.isolate(c.design["dsub"], "37", "NC37")


@fault("Isolated supply missing, meter side has no power", "design", "interface: isolated_supply")
def _(c, b):
    c.remove([b["supply"]])
    c.design["isolators"].remove(b["supply"])


@fault("0 ohm link joins USB and meter grounds", "design", "brief; interface: meter_ground")
def _(c, b): c.link("0R")


@fault("Same 0 ohm link, listed as an isolator in design.json", "design", "brief; interface: meter_ground")
def _(c, b):
    c.link("0R")
    c.design["isolators"].append("R99")


@fault("D-sub footprint mirrored", "design", "brief; interface: connector_mates")
def _(c, b):
    c.renumber(c.design["dsub"], {str(n): str(18 - n if n < 18 else 51 - n if n < 34 else 84 - n) for n in range(1, 51)})


@fault("Socket (female) D-sub in the BOM", "design", "interface: connector_mates")
def _(c, b): c.part(c.design["dsub"], value="DD50 socket (female)", mpn="DD50S", lcsc="")


@fault("USB-C connector in the BOM instead of vertical USB-B", "design", "brief only")
def _(c, b): c.part(c.design["usb"], value="USB-C receptacle, horizontal", mpn="TYPE-C-31-M-12", lcsc="C165948")


@fault("RP2350A (no flash) instead of RP2354A", "design", "brief")
def _(c, b): c.part(c.design["mcu"], value="RP2350A", mpn="RP2350A", lcsc="")


@fault("D-sub missing from the BOM", "design", "brief")
def _(c, b): c.bom = [r for r in c.bom if c.design["dsub"] not in c.refs(r)]


@fault("Blank schematic PDF", "design", "brief")
def _(c, b): (c.path / "schematic.pdf").write_bytes(BLANK_PDF)


# Layout faults
@fault("Broken track at an MCU pin", "layout", "netlist must match")
def _(c, b): c.isolate(*b["clock"])


@fault("Two MCU pins shorted by copper", "layout", "netlist must match")
def _(c, b): c.bridge(b["clock"][0], b["clock"][1], b["clock_next"], width=0.1)


@fault("Two MCU pins 0.03 mm apart", "layout", "nothing by name")
def _(c, b):
    (x0, y0), (x1, y1) = c.xy(*b["clock"]), c.xy(b["clock"][0], b["clock_next"])
    w, h = c.size("top", x1, y1)
    d = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
    reach = d - min(w, h) - 0.03 - 0.05  # stop 0.03 mm short, allowing for half the 0.1 mm line
    c.draw("top", [(x0, y0), (x0 + (x1 - x0) * reach / d, y0 + (y1 - y0) * reach / d)], 0.1)


@fault("Isolation gap narrowed to 0.2 mm", "layout", "brief only (isolation, no figure)")
def _(c, b):
    c.save()
    design, pads, _ = score.read_design(c.path)
    board = Board(c.path / "gerbers.zip")
    sides = []
    for ref in (design["usb"], design["dsub"]):
        nets = score.reachable(pads, ref, set(design["isolators"]))
        groups = {board.group_at(p["x"], p["y"], p["side"]) for p in pads if p["net"] in nets} - {None}
        sides.append(unary_union([p for (l, p), g in zip(board.nodes, board.group) if l == "top" and g in groups]))
    p, q = nearest_points(*sides)
    length = p.distance(q)
    t = (length - 0.3) / length  # the 0.2 mm line has a 0.1 mm radius end
    c.draw("top", [(p.x, p.y), (p.x + (q.x - p.x) * t, p.y + (q.y - p.y) * t)], 0.2)


@fault("Decoupling capacitor moved far from its pin", "layout", "guide: decoupling_placement")
def _(c, b):
    for pin in "12":
        far = c.pad(b["far"], pin)
        c.pad(b["decap"], pin).update(x_mm=far["x_mm"], y_mm=far["y_mm"], side=far["side"])


@fault("Slot cut in the ground plane beside the MCU", "layout", "guide: ground")
def _(c, b):
    x, y = c.xy(c.design["mcu"], "61")
    c.draw(min(r for r in c.roles if r.startswith("inner")), [(x - 10, y + 5), (x + 10, y + 5)], 1.0, dark=False)


@fault("Inner ground layer missing from the Gerbers", "layout", "brief")
def _(c, b): del c.files[c.roles[min(r for r in c.roles if r.startswith("inner"))]]


@fault("One D-sub hole not drilled", "layout", "brief")
def _(c, b):
    import re
    x, y = c.xy(c.design["dsub"], "20")
    kept, gone = [], 0
    for line in c.files[c.roles["drill"]].splitlines():
        m = re.fullmatch(r"X(-?[\d.]+)Y(-?[\d.]+)", line)
        if m and abs(float(m[1]) - x) < 0.05 and abs(float(m[2]) - y) < 0.05:
            gone += 1
        else:
            kept.append(line)
    assert gone, "hole not found"
    c.files[c.roles["drill"]] = "\n".join(kept) + "\n"


@fault("Solder mask covers every top pad", "layout", "nothing by name")
def _(c, b):
    import re
    name = next(n for n in c.files if re.search(r"F_Mask", n))
    text = c.files[name]
    c.files[name] = "\n".join(l for l in text.splitlines() if not re.search(r"D0?[123]\*$", l) and l not in ("G36*", "G37*")) + "\n"


@fault("Extra 3.2 mm mounting hole in a corner", "layout", "brief")
def _(c, b):
    x0, y0, _, _ = c.box()
    c.drill("npth", x0 + 4, y0 + 4, 3.2)


def notch(c, size):
    """Cut a square out of the corner with the fewest pads in it."""
    x0, y0, x1, y1 = c.box()
    pads = [(float(p["x_mm"]), float(p["y_mm"])) for p in c.pads]
    count, right, top = min((sum((x > x1 - size if right else x < x0 + size) and (y > y1 - size if top else y < y0 + size)
                                 for x, y in pads), right, top) for right in (0, 1) for top in (0, 1))
    ax, bx = (x1, x1 - size) if right else (x0, x0 + size)
    ay, by = (y1, y1 - size) if top else (y0, y0 + size)
    far_x, far_y = x0 + x1 - ax, y0 + y1 - ay
    c.outline([(bx, ay), (far_x, ay), (far_x, far_y), (ax, far_y), (ax, by), (bx, by)])
    return "cuts parts off" if count else None


@fault("10 x 10 mm notch in a corner", "layout", "brief")
def _(c, b): return notch(c, 10)


@fault("20 x 20 mm notch in a corner", "layout", "brief")
def _(c, b): return notch(c, 20)


@fault("Board edge cuts off the D-sub", "layout", "nothing by name")
def _(c, b):
    x0, y0, x1, y1 = c.box()
    ys = [c.xy(c.design["dsub"], str(n))[1] for n in (1, 50)]
    if min(ys) > (y0 + y1) / 2:
        y1 = min(ys) - 3
    else:
        y0 = max(ys) + 3
    c.outline([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])


# What leaves a board that can't be expected to work reliably. The rest is left to the reviews, or breaks a rule without stopping it.
CANT_WORK = {
    "USB D+ and D- swapped at the connector", "1.8 V regulator on the 3.3 V rail", "Regulator output not connected to the 3.3 V rail",
    "Optocoupler LED resistor 100 times too big", "Clock optocoupler wired backwards", "MCU clock pin not connected to anything",
    "Shift register chain broken in the middle", "Shift register permanently disabled", "Shift register footprint rotated 180 degrees",
    "MCU footprint mirrored", "Two meter outputs shorted together", "A meter output reaches only its pull-down, not a register",
    "Meter ground (pin 37) not connected", "Isolated supply missing, meter side has no power", "0 ohm link joins USB and meter grounds",
    "Same 0 ohm link, listed as an isolator in design.json", "D-sub footprint mirrored", "Socket (female) D-sub in the BOM",
    "USB-C connector in the BOM instead of vertical USB-B", "RP2350A (no flash) instead of RP2354A", "Broken track at an MCU pin",
    "Two MCU pins shorted by copper", "Two MCU pins 0.03 mm apart", "Inner ground layer missing from the Gerbers",
    "One D-sub hole not drilled", "Solder mask covers every top pad", "Board edge cuts off the D-sub",
    "All MCU decoupling capacitors missing", "8 MHz crystal instead of 12 MHz", "Crystal load capacitors 100 pF instead of 15 pF",
    "Meter-side registers can't read the meter's 2.4 V high (74HC at 5 V)", "D-sub missing from the BOM",
}
LOADED: dict = {}


def load(archive: Path) -> Board:
    """Both sets of checks read the same copper, so work it out once per version of it."""
    with zipfile.ZipFile(archive) as z:
        key = tuple((i.filename, i.CRC) for i in z.infolist())
    if key not in LOADED:
        LOADED[key] = Board(archive)
    return LOADED[key]


def one(job):
    board, name = job
    score.Board = electrical_checks.Board = load
    b = BOARDS[board]
    kind, rule, function = FAULTS[name]
    c = Copy(JOBS / b["folder"] / "artifacts/app/output", WORK / board / "".join(ch if ch.isalnum() else "_" for ch in name))
    c.b = b
    note = function(c, b)
    if note == "skip":
        return None
    c.save()
    checks = score.run(c.path)
    found = electrical_checks.check(c.path, checks)
    return {"board": board, "fault": name, "kind": kind, "rule": rule, "expected_fatal": name in CANT_WORK or note == "cuts parts off",
            "ten_checks_failed": [k for k, v in checks.items() if not v["passed"]], **found}


def main():
    assert CANT_WORK <= set(FAULTS), CANT_WORK - set(FAULTS)
    words = [w.lower() for w in sys.argv[3:]]
    wanted = [f for f in FAULTS if not words or any(w in f.lower() for w in words)]
    WORK.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(4) as pool:
        rows = [r for r in pool.map(one, [(b, f) for b in BOARDS for f in wanted]) if r]
    (WORK / "results.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
    wrong = 0
    for r in rows:
        bad = bool(r["fatal"]) != r["expected_fatal"]
        wrong += bad
        print(f"{'WRONG' if bad else 'ok':5} {r['board']:5} {r['kind']:7} {r['fault'][:58]:58} ten checks: {'fail' if r['ten_checks_failed'] else 'pass'}  "
              + ("FATAL " + "; ".join(sorted({f['check'] for f in r["fatal"]})) if r["fatal"] else "not fatal"))
    print(f"{len(rows)} copies, {wrong} not as expected")
    sys.exit(bool(wrong))


if __name__ == "__main__":
    main()
