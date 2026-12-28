"""Break a finished board in a known way, to test that the checks notice."""

import csv
import io
import json
import math
import re
import shutil
import zipfile
from pathlib import Path

from pcb_checks.copper import MM, Board, GerberFile, layer_role


class BoardCopy:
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
        tool = next(n for n in range(99, 0, -1) if not re.search(rf"^T0*{n}(?!\d)", head, re.MULTILINE))
        self.files[name] = f"{head}\nT{tool:02d}C{diameter:.3f}\n%\n" + body.replace("M30", f"T{tool:02d}\nX{x:.3f}Y{y:.3f}\nM30")

    def outline(self, points):
        name = self.roles["outline"]
        text = self.files[name]
        head = text[: text.index("D10*")] if "D10*" in text else "%FSLAX46Y46*%\n%MOMM*%\n%LPD*%\nG01*\n%ADD10C,0.1*%\n"
        at = [f"X{round(x * 1e6)}Y{round(y * 1e6)}" for x, y in [*points, points[0]]]
        self.files[name] = head + f"D10*\n{at[0]}D02*\n" + "".join(f"{p}D01*\n" for p in at[1:]) + "M02*\n"

    def box(self):
        x0, y0, x1, y1 = Board(self.path / "gerbers.zip").outline.bounds
        return x0 + 0.05, y0 + 0.05, x1 - 0.05, y1 - 0.05
