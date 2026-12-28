"""Distances between metal at different voltages: copper on the board's outer layers, and bodies above and below it in three dimensions.

What distance is enough, and which voltages are present, is for each benchmark to say.
"""

import itertools
import math
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

from gerbonara import GerberFile
from shapely.geometry import LineString, MultiPoint, Point, Polygon, box
from shapely.ops import nearest_points, unary_union

from .copper import flatten, layer_role, polygons
from .files import gerber_texts, read_csv

OUTER = ("top", "bottom")


@dataclass
class Gap:
    """The shortest way between two nets on one layer, in mm. package: the chip whose pins it is between, if any."""
    nets: tuple[str, str]
    layer: str
    mm: float
    at: tuple[float, float]
    slot: bool = False
    package: str = ""

    def __str__(self) -> str:
        where = f"at the pins of {self.package}" if self.package else f"near ({self.at[0]:.1f}, {self.at[1]:.1f})"
        return f"{self.nets[0]} to {self.nets[1]} {self.mm:.2f} mm on the {self.layer} {where}"


def cutouts(archive: Path) -> list:
    """Holes and slots drawn inside the board's outline."""
    strokes = [p for name, text in gerber_texts(archive) if layer_role(name, text) == "outline" for p in polygons(flatten(GerberFile.from_string(text)))]
    filled = sorted((Polygon(p.exterior) for p in strokes), key=lambda p: p.area)
    return filled[:-1]


def net_copper(design) -> tuple[dict[tuple[str, str], object], list[str]]:
    """The copper of each net on each outer layer, by the pads on it, and the shorts between nets."""
    names, shorts = {}, []
    for pad in design.pads:
        piece = design.board.group_at(pad["x"], pad["y"], pad["side"])
        if piece is not None and pad["net"] and names.setdefault(piece, pad["net"]) != pad["net"]:
            shorts.append(f"{names[piece]} and {pad['net']} are joined at {pad['ref']}.{pad['pin']}")
    found = {}
    for (layer, shape), piece in zip(design.board.nodes, design.board.group):
        if layer in OUTER and piece in names:
            found.setdefault((names[piece], layer), []).append(shape)
    return {key: unary_union(shapes) for key, shapes in found.items()}, shorts


def copper_gaps(design, copper: dict, slots: list) -> Iterator[Gap]:
    """The shortest gap between each two nets on each layer. Gaps at the pins of a chip, of four pins or more, come separately:
    its maker sets those."""
    chips = {ref: MultiPoint([(p["x"], p["y"]) for p in design.pads if p["ref"] == ref]).envelope.buffer(0.6) for ref, pins in design.of.items() if len(pins) >= 4}
    slots = [*slots, *(Point(x, y).buffer(d / 2) for x, y, d in design.board.npth)]
    for layer in OUTER:
        nets = {net: shape for (net, side), shape in copper.items() if side == layer}
        for a, b in itertools.combinations(sorted(nets), 2):
            both = {ref: zone for ref, zone in chips.items() if {a, b} <= set(design.of[ref].values())}
            hidden = unary_union(list(both.values()))
            for package, one, other in (("", nets[a].difference(hidden), nets[b].difference(hidden)),
                                        *((ref, nets[a].intersection(z), nets[b].intersection(z)) for ref, z in both.items())):
                if one.is_empty or other.is_empty:
                    continue
                p, q = nearest_points(one, other)
                yield Gap((a, b), layer, p.distance(q), ((p.x + q.x) / 2, (p.y + q.y) / 2), any(s.intersects(LineString([p, q])) for s in slots), package)


# ---- in three dimensions ----

@dataclass
class Solid:
    """A box, or a cylinder along one axis, by its lowest corner and its size. z is 0 on top of the board."""
    ref: str
    low: tuple[float, float, float]
    size: tuple[float, float, float]
    axis: int | None = None  # 0, 1 or 2 for a cylinder
    metal: bool = False
    net: str = ""

    @property
    def high(self) -> tuple[float, ...]:
        return tuple(a + b for a, b in zip(self.low, self.size))

    def nearest(self, point) -> tuple[float, ...]:
        """The point in the solid that is nearest to a point."""
        found = [min(max(v, a), b) for v, a, b in zip(point, self.low, self.high)]
        if self.axis is not None:
            i, j = (n for n in range(3) if n != self.axis)
            middle = {n: self.low[n] + self.size[n] / 2 for n in (i, j)}
            away = math.hypot(point[i] - middle[i], point[j] - middle[j])
            radius = min(self.size[i], self.size[j]) / 2
            for n in (i, j):
                found[n] = middle[n] + (point[n] - middle[n]) * min(1.0, radius / away if away else 1.0)
        return tuple(found)


def read_bodies(path: Path) -> list[Solid]:
    found = []
    for number, row in enumerate(read_csv(path), 2):
        shape, axis = row["shape"].lower(), row.get("axis", "").lower()
        if shape not in ("box", "cylinder") or (shape == "cylinder" and axis not in ("x", "y", "z")) or row["surface"].lower() not in ("metal", "insulating"):
            raise ValueError(f"bodies.csv line {number}: unknown shape, axis or surface")
        size = tuple(float(row[f"d{n}_mm"]) for n in "xyz")
        if min(size) <= 0:
            raise ValueError(f"bodies.csv line {number}: a size isn't positive")
        found.append(Solid(row["ref"], tuple(float(row[f"{n}_mm"]) for n in "xyz"), size, "xyz".index(axis) if shape == "cylinder" else None,
                           row["surface"].lower() == "metal", row.get("net", "")))
    return found


def between(a: Solid, b: Solid) -> float:
    """The shortest distance between two solids. Going to and fro between two convex shapes ends at their nearest points."""
    p = tuple(v + s / 2 for v, s in zip(a.low, a.size))
    last = math.inf
    for _ in range(5000):
        q = b.nearest(p)
        p = a.nearest(q)
        now = math.dist(p, q)
        if last - now < 1e-7:
            break
        last = now
    return now


def to_copper(solid: Solid, copper, height: float) -> float:
    """The shortest distance from a solid to copper at this height. A cylinder is cut into slices, which is right to 0.02 mm at 10 mm across."""
    steps = 1 if solid.axis is None else 60
    levels = {solid.low[2] + solid.size[2] * n / steps for n in range(steps + 1)} | {min(max(height, solid.low[2]), solid.high[2])}
    best = math.inf
    for z in levels:
        (x0, y0, _), (x1, y1, _) = solid.low, solid.high
        if solid.axis == 2:
            slice_ = Point((x0 + x1) / 2, (y0 + y1) / 2).buffer(min(solid.size[:2]) / 2)
        else:
            if solid.axis is not None:
                across = 1 - solid.axis
                radius = min(solid.size[across], solid.size[2]) / 2
                half = math.sqrt(max(0.0, radius ** 2 - (z - solid.low[2] - solid.size[2] / 2) ** 2))
                middle = solid.low[across] + solid.size[across] / 2
                (x0, x1), (y0, y1) = ((middle - half, middle + half), (y0, y1)) if across == 0 else ((x0, x1), (middle - half, middle + half))
            slice_ = box(x0, y0, x1, y1)
        best = min(best, math.hypot(z - height, slice_.distance(copper)))
    return best


def bounding_box(solids: list[Solid], outline, thickness: float, below: float = 0.0) -> tuple[float, float, float]:
    """The size of the upright box around a board and its parts. below: what to leave under the board at least."""
    x0, y0, x1, y1 = outline.bounds
    low = [min([v, *(s.low[n] for s in solids)]) for n, v in enumerate((x0, y0, -thickness - below))]
    high = [max([v, *(s.high[n] for s in solids)]) for n, v in enumerate((x1, y1, 0.0))]
    return tuple(b - a for a, b in zip(low, high))
