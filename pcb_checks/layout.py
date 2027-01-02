"""Measurements on a board's pads and Gerber files that don't depend on what the board does."""

import math
import re
from pathlib import Path

from shapely.geometry import Point, Polygon

from .copper import ARC_ERROR, MM, Board, GerberFile, flatten, layer_role, polygons
from .files import gerber_texts

SMALL_PAD = 4.0  # mm2. Larger ones, such as tabs and connector shells, have solder to spare


def segments(item) -> list:
    """A drawn line or arc, in mm, as straight lines. An arc's ends stay exactly where they were."""
    line = item.converted(MM)
    if type(line).__name__ == "Line" or math.hypot(line.cx, line.cy) < 1e-6:
        return [line]
    pieces = line.approximate(max_error=ARC_ERROR, unit=MM)
    pieces[-1].x2, pieces[-1].y2 = line.x2, line.y2
    return pieces


def read_tracks(archive: Path) -> list[tuple]:
    """Every line drawn in copper: layer, x1, y1, x2, y2, width. Arcs come as short straight lines."""
    found = []
    for name, text in gerber_texts(archive):
        layer = layer_role(name, text) if text else None
        if not layer or layer in ("outline", "drill", "npth"):
            continue
        for item in GerberFile.from_string(text).objects:
            if type(item).__name__ in ("Line", "Arc") and item.polarity_dark:
                width = item.aperture.equivalent_width(MM)
                found += [(layer, line.x1, line.y1, line.x2, line.y2, width) for line in segments(item)]
    return found


def board_edge(archive: Path, board: Board) -> Polygon:
    """The board's shape. Its edge is the middle of the drawn line, and board.outline is measured to the outside of that line."""
    width = 0.0
    for name, text in gerber_texts(archive):
        if text and layer_role(name, text) == "outline":
            width = max((i.aperture.equivalent_width(MM) for i in GerberFile.from_string(text).objects if hasattr(i, "aperture")), default=0.0)
    return board.outline.buffer(-width / 2, join_style="mitre")


def board_size(archive: Path, board: Board) -> tuple[float, float, float]:
    """The board's width and height in mm, and the area inside its edge in mm2."""
    edge = board_edge(archive, board)
    x0, y0, x1, y1 = edge.bounds
    return x1 - x0, y1 - y0, edge.area


def nearest(pads: list[dict], others: list[dict]) -> float:
    """The shortest distance between a pad of one group and a pad of the other, centre to centre."""
    return min((math.dist((a["x"], a["y"]), (b["x"], b["y"])) for a in pads for b in others), default=math.inf)


def too_close(board, used: set, limit: float) -> str | None:
    """Two pieces of copper with pads on them that nearly touch. Stray slivers with no pad don't matter."""
    shapes = [p for _, p in board.nodes]
    if not shapes:
        return None
    left, right = board.tree.query(shapes, predicate="dwithin", distance=limit)
    for i, j in zip(left, right):
        (a, p), (b, q) = board.nodes[i], board.nodes[j]
        if i < j and a == b and board.group[i] != board.group[j] and {board.group[i], board.group[j]} <= used:
            at = p.intersection(q.buffer(limit + 0.001)).representative_point()
            return f"separate pieces of {a} copper only {p.distance(q):.3f} mm apart near ({at.x:.1f}, {at.y:.1f})"
    return None


def mask_openings(archive: Path) -> dict:
    """Where the solder mask is open on the top and bottom, for the sides that have a file."""
    openings = {}
    for name, text in gerber_texts(archive):
        low = Path(name).name.lower()
        function = re.search(r"TF\.FileFunction,Soldermask,(Top|Bot)", text)
        side = function[1].lower() if function else "top" if re.search(r"f[_.]mask|\.gts$", low) else "bot" if re.search(r"b[_.]mask|\.gbs$", low) else None
        if side:
            openings["top" if side == "top" else "bottom"] = flatten(GerberFile.from_string(text))
    return openings


def vias_in_pads(archive: Path, board: Board, pads: list[dict]) -> list[tuple[str, str]]:
    """The part and pin of each plated hole that is mostly inside a small surface pad's mask opening. Without filling it would drain the solder.
    The pad under a chip's middle doesn't count, as it normally has vias. pads: netlist rows of the fitted parts."""
    places = {}
    for pad in pads:
        places.setdefault(pad["ref"], []).append((Point(float(pad["x_mm"]), float(pad["y_mm"])), pad))
    pins = [at for found in places.values() for at, pad in found if pad["side"].lower() == "through"]
    vias = [Point(x, y).buffer(d / 2) for x, y, d in board.holes if not any(at.distance(Point(x, y)) < 0.05 for at in pins)]
    openings = {side: polygons(shape) for side, shape in mask_openings(archive).items()} if vias and pads else {}
    found = {}
    for ref, own in places.items():
        middle = Point(sum(at.x for at, _ in own) / len(own), sum(at.y for at, _ in own) / len(own))
        for at, pad in own:
            for opening in openings.get(pad["side"].lower(), []):
                if opening.area >= SMALL_PAD or not opening.contains(at) or len(own) > 4 and opening.contains(middle):
                    continue
                for i, via in enumerate(vias):
                    if via.intersects(opening) and via.intersection(opening).area > via.area / 2:
                        found.setdefault((i, pad["side"]), (ref, pad["pin"]))
    return sorted(found.values())


def mask_covers(archive: Path, pads: list[dict]) -> tuple[list[str], bool]:
    """The pads that the solder mask covers, and whether a mask file was missing."""
    openings, covered = mask_openings(archive), []
    for pad in pads:
        sides = [s for s in (("top", "bottom") if pad["side"] == "through" else (pad["side"],)) if s in openings]
        if sides and not any(openings[s].distance(Point(pad["x"], pad["y"])) < 0.05 for s in sides):
            covered.append(f"{pad['ref']}.{pad['pin']}")
    return covered, len(openings) < 2
