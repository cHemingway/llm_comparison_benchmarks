"""Controlled-impedance lines, such as RF tracks: their path, their impedance and the ground under them."""

import collections
import heapq
import math

from shapely.geometry import LineString, Point
from shapely.ops import unary_union

from .checklist import LEFT
from .design import Design
from .impedance import impedance


def parts_of(shape) -> list:
    """The straight pieces of a line cut by copper."""
    return [p for p in getattr(shape, "geoms", [shape]) if p.geom_type == "LineString" and not p.is_empty]


def tracks_of(d: Design, nets: list[str]) -> list[tuple]:
    return [t for t in d.board.tracks if t[0] in ("top", "bottom")
            and any(d.copper(n, t[0]).intersects(Point((t[1] + t[3]) / 2, (t[2] + t[4]) / 2)) for n in nets if n in d.on)]


def route(d: Design, net: str, start: dict, ends: list[dict]) -> list[tuple]:
    """The shortest way along a net's tracks from one pad to the nearest of the others."""
    lines = tracks_of(d, [net])
    spots = sorted({(round(x, 2), round(y, 2)) for t in lines for x, y in (t[1:3], t[3:5])})
    if not spots or start in ends:
        return []
    links = collections.defaultdict(list)
    for t in lines:
        line = LineString([t[1:3], t[3:5]])
        on_it = sorted((s for s in spots if line.distance(Point(s)) < 0.02), key=lambda s: line.project(Point(s)))
        for a, b in zip(on_it, on_it[1:]):
            links[a].append((b, t))
            links[b].append((a, t))
    first = min(spots, key=lambda s: math.dist(s, (start["x"], start["y"])))
    queue, done = [(0.0, first, ())], set()
    while queue:
        length, here, way = heapq.heappop(queue)
        if here in done:
            continue
        done.add(here)
        if any(math.dist(here, (p["x"], p["y"])) < 0.5 for p in ends):
            return list(way)
        for there, t in links[here]:
            heapq.heappush(queue, (length + math.dist(here, there), there, (*way, (t[0], *here, *there, t[5]))))
    return []


def follow(d: Design, lines: list[tuple], lim: dict, necks: list[dict]) -> dict:
    """Impedance along these tracks, sampled each 0.5 mm and leaving out what is close to the necks' pads."""
    lengths = collections.Counter()
    ohms, bare, vias = [], 0, []
    holes = d.ground_holes()
    drawn = {n: unary_union([LineString([t[1:3], t[3:5]]).buffer(t[5] / 2) for t in lines if t[0] == n]) for n in ("top", "bottom")}
    for layer, x1, y1, x2, y2, width in lines:
        length = math.dist((x1, y1), (x2, y2))
        if length < 0.05:
            continue
        ux, uy = (x2 - x1) / length, (y2 - y1) / length
        heights, ground = d.heights(layer), d.copper(d.ground, layer)
        count = max(1, round(length / 0.5))
        for i in range(count):
            t = (i + 0.5) * length / count
            x, y = x1 + ux * t, y1 + uy * t
            if any(math.dist((x, y), (p["x"], p["y"])) < lim.get("neck_mm", 0) for p in necks):
                continue
            gaps = []
            for sign in (1, -1):
                ray = LineString([(x, y), (x - sign * uy * (width / 2 + 3), y + sign * ux * (width / 2 + 3))])
                if drawn[layer].covers(LineString([(x, y), (x - sign * uy * (width / 2 + 0.1), y + sign * ux * (width / 2 + 0.1))])):
                    continue  # a bend: the line itself is on this side, so judge by the other
                # A shorted stub makes the line and ground one piece of copper, so look for the first gap along the ray.
                edge = width / 2
                for start, end in sorted(tuple(sorted(Point(x, y).distance(Point(c)) for c in (p.coords[0], p.coords[-1]))) for p in parts_of(ray.intersection(ground))):
                    if start > edge + 0.02:
                        gaps.append(start - edge)
                        break
                    edge = max(edge, end)
                else:
                    gaps.append(3.0)
            gaps = gaps or [3.0]
            depth = next((heights[n] for n in d.below(layer) if n in heights and d.solid(d.ground, n).contains(Point(x, y))), None)
            weight = length / count
            lengths["all"] += weight
            if depth is None:
                bare += weight
                continue
            ohms.append((sum(impedance(width, gap, *depth) for gap in gaps) / len(gaps), weight))
            side = max(gaps) < 3.0
            near = [min((math.dist(h, (x, y)) for h in holes if ((h[0] - x) * -uy + (h[1] - y) * ux) * sign > 0), default=99) for sign in (1, -1)]
            vias.append((side and max(near) <= lim.get("via_mm", 5) / math.sqrt(2), weight))
    total = lengths["all"]
    return {"mm": total, "bare": bare, "ohms": ohms, "guarded": sum(w for ok, w in vias if ok) / total if total else 0,
            "share": lambda low, high: sum(w for z, w in ohms if low <= z <= high) / total if total else 0}


def judge_line(d: Design, lines: list[tuple], lim: dict, guarded: bool, necks: list[dict] = ()):
    if not d.stackup:
        return LEFT, "no stackup to work out the impedance from"
    found = follow(d, lines, lim, necks)
    if found["mm"] < 0.5:
        return LEFT, "too little of the line is drawn as tracks, so measure it by hand"
    if not found["ohms"]:
        return "no", "no ground under the line"
    if guarded:  # rf_clear_below marks a gap in the ground, so don't take it off twice
        covered = found["mm"] - found["bare"]
        found["share"], full = (lambda low, high, share=found["share"]: share(low, high) * full), found["mm"] / covered
        found["guarded"] *= full
    share = lim["share_percent"] / 100
    good, fair = found["share"](lim["yes_min_ohm"], lim["yes_max_ohm"]), found["share"](lim["partial_min_ohm"], lim["partial_max_ohm"])
    middle = sorted(z for z, _ in found["ohms"])[len(found["ohms"]) // 2]
    text = f"{found['mm']:.0f} mm, middle value {middle:.0f} ohm, {good:.0%} within the limits, {found['bare']:.1f} mm without ground below"
    if guarded:
        text += f", {found['guarded']:.0%} with ground and vias on both sides"
    if good >= share and (guarded or found["bare"] < 0.01 * found["mm"]) and (not guarded or found["guarded"] >= share):
        return "yes", text
    return "partial" if fair >= share else "no", text
