"""Work out what is really connected on a board from its Gerber and drill files.

This file is in pcb_checks/, with a copy in the tests/ folder of each task that needs it: Harbor gives a task's scoring container only that folder.
Change the one in pcb_checks/ and copy it to the others. tests/test_pcb_checks.py checks that they match.
"""

import math
import re
import warnings
import zipfile
from pathlib import Path

import shapely
from gerbonara import ExcellonFile, GerberFile
from gerbonara.utils import MM
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
from shapely.strtree import STRtree

warnings.filterwarnings("ignore")
ARC_ERROR = 0.005  # mm


def layer_role(name: str, text: str) -> str | None:
    """top, bottom, inner1.., outline, drill, npth or None, from the file's own attributes, then its name."""
    if match := re.search(r"TF\.FileFunction,([^*%\n]+)", text):
        function = match[1].split(",")
        if function[0] == "Copper":
            if "Top" in function:
                return "top"
            if "Bot" in function:
                return "bottom"
            return f"inner{function[1].lstrip('L')}"
        if function[0] == "Profile":
            return "outline"
        if function[0] in ("Plated", "MixedPlating"):
            return "drill" if "drl_map" not in name else None
        if function[0] == "NonPlated":
            return "npth" if "drl_map" not in name else None
        return None
    low = Path(name).name.lower()
    if low.endswith((".drl", ".xln", ".exc", ".txt")) and re.search(r"^M48|^T\d+C", text, re.MULTILINE):
        return "npth" if "npth" in low else "drill"
    for role, pattern in (
        ("top", r"f[_.]cu|\.gtl$|top.*copper|copper.*top"),
        ("bottom", r"b[_.]cu|\.gbl$|bottom.*copper|copper.*bottom"),
        ("outline", r"edge[_.]?cuts|\.gm1$|\.gko$|outline|profile"),
    ):
        if re.search(pattern, low):
            return role
    if match := re.search(r"in(\d+)[_.]cu|\.g(\d+)$", low):
        return f"inner{match[1] or match[2]}"
    return None


def shape(primitive):
    poly = primitive.to_arc_poly()
    # An arc whose centre is its own start has no radius, and can't be approximated.
    for i, (start, arc) in enumerate(zip(poly.outline, poly.arc_centers)):
        if arc and math.dist(start, arc[1]) < 1e-9:
            poly.arc_centers[i] = None
    points = list(poly.approximate_arcs(max_error=ARC_ERROR).outline)
    if len(points) < 3:
        return None
    polygon = Polygon(points)
    return polygon if polygon.is_valid else shapely.make_valid(polygon)


def flatten(gerber: GerberFile):
    """The layer's copper: dark objects joined, clear ones cut out, in file order."""
    result, batch, dark = Polygon(), [], True

    def apply():
        nonlocal result
        if batch:
            joined = unary_union(batch)
            result = result.union(joined) if dark else result.difference(joined)

    for item in gerber.objects:
        for primitive in item.to_primitives(unit=MM):
            if primitive.polarity_dark != dark:
                apply()
                batch, dark = [], primitive.polarity_dark
            if (polygon := shape(primitive)) is not None and not polygon.is_empty:
                batch.append(polygon)
    apply()
    return result


def polygons(geometry) -> list:
    return [g for g in getattr(geometry, "geoms", [geometry]) if g.geom_type == "Polygon" and g.area > 1e-6]


class Board:
    def __init__(self, archive: Path):
        self.copper: dict[str, list] = {}
        self.holes: list[tuple[float, float, float]] = []  # plated: x, y, diameter
        self.npth: list[tuple[float, float, float]] = []
        self.outline = None
        with zipfile.ZipFile(archive) as z:
            for info in z.infolist():
                if info.is_dir() or info.file_size > 50_000_000:
                    continue
                text = z.read(info).decode("utf-8", "replace")
                role = layer_role(info.filename, text)
                if role in ("drill", "npth"):
                    self._drills(text, role)
                elif role == "outline":
                    self._outline(GerberFile.from_string(text))
                elif role:
                    self.copper[role] = polygons(flatten(GerberFile.from_string(text)))
        self._connect()

    def _drills(self, text: str, role: str) -> None:
        for item in ExcellonFile.from_string(text).objects:
            target = self.npth if role == "npth" or getattr(item, "plated", True) is False else self.holes
            tool = item.tool.equivalent_width(MM)
            if hasattr(item, "x1"):  # a slot
                a, b = item.converted(MM), None
                target += [(a.x1, a.y1, tool), (a.x2, a.y2, tool)]
            else:
                a = item.converted(MM)
                target.append((a.x, a.y, tool))

    def _outline(self, gerber: GerberFile) -> None:
        lines = []
        for item in gerber.objects:
            for primitive in item.to_primitives(unit=MM):
                if (polygon := shape(primitive)) is not None:
                    lines.append(polygon)
        # The drawn line encloses the board; its outer edge is half a line width out.
        joined = unary_union(lines)
        rings = [Polygon(p.exterior) for p in polygons(joined)]
        if rings:
            self.outline = max(rings, key=lambda p: p.area)

    def _connect(self) -> None:
        self.nodes = [(layer, p) for layer, items in self.copper.items() for p in items]
        parent = list(range(len(self.nodes)))

        def find(i):
            while parent[i] != i:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i

        self.tree = STRtree([p for _, p in self.nodes])
        for x, y, diameter in self.holes:
            touching = self.tree.query(Point(x, y).buffer(diameter / 2 + 0.01), predicate="intersects")
            for other in touching[1:]:
                parent[find(other)] = find(touching[0])
        self.group = [find(i) for i in range(len(self.nodes))]

    def group_at(self, x: float, y: float, side: str) -> int | None:
        """The connected piece of copper under a pad. side is top, bottom or through."""
        layers = {"top": ("top",), "bottom": ("bottom",)}.get(side, ("top", "bottom"))
        for index in self.tree.query(Point(x, y).buffer(0.02), predicate="intersects"):
            if self.nodes[index][0] in layers:
                return self.group[index]
        return None

    def gap(self, first: set[int], second: set[int]) -> float | None:
        """Smallest same-layer distance between two sets of connected pieces."""
        best = None
        for layer in self.copper:
            a = [p for (l, p), g in zip(self.nodes, self.group) if l == layer and g in first]
            b = [p for (l, p), g in zip(self.nodes, self.group) if l == layer and g in second]
            if a and b:
                distance = unary_union(a).distance(unary_union(b))
                best = distance if best is None else min(best, distance)
        return best
