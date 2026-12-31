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


def stretches(samples: list[tuple]) -> list[tuple]:
    """Joins samples along tracks, (fault or None, value, layer, start, end), into (fault, values, layer, points) where neighbours share a fault."""
    found = []
    for fault, value, layer, start, end in samples:
        last = found[-1] if found else None
        if last and fault and last[0] == fault and last[2] == layer and math.dist(last[3][-1], start) < 0.05:
            last[1].append(value)
            last[3].append(end)
        else:
            found.append((fault, [value], layer, [start, end]))
    return [f for f in found if f[0]]


def mark_stretches(d: Design, samples: list[tuple], most: int = 20) -> None:
    """Mark the longest stretches with a fault. A value is an impedance, or None."""
    def length(points):
        return sum(math.dist(a, b) for a, b in zip(points, points[1:]))
    for fault, values, layer, points in sorted(stretches(samples), key=lambda f: -length(f[3]))[:most]:
        ohms = sorted(v for v in values if v is not None)
        size = f"{ohms[0]:.0f}" + (f" to {ohms[-1]:.0f}" if round(ohms[-1]) > round(ohms[0]) else "") + " ohm, " if ohms else ""
        d.mark(f"{size}{fault}, for {length(points):.1f} mm", layer, *points)


def follow(d: Design, lines: list[tuple], lim: dict, necks: list[dict]) -> dict:
    """Impedance along these tracks, sampled each 0.5 mm and leaving out what is close to the necks' pads."""
    lengths = collections.Counter()
    ohms, bare, vias, samples = [], 0, [], []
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
            ends = [(x + ux * s * weight / 2, y + uy * s * weight / 2) for s in (-1, 1)]
            if depth is None:
                bare += weight
                samples.append((None, False, layer, *ends))
                continue
            ohms.append((sum(impedance(width, gap, *depth) for gap in gaps) / len(gaps), weight))
            side = max(gaps) < 3.0
            near = [min((math.dist(h, (x, y)) for h in holes if ((h[0] - x) * -uy + (h[1] - y) * ux) * sign > 0), default=99) for sign in (1, -1)]
            vias.append((side and max(near) <= lim.get("via_mm", 5) / math.sqrt(2), weight))
            samples.append((ohms[-1][0], vias[-1][0], layer, *ends))
    total = lengths["all"]
    return {"mm": total, "bare": bare, "ohms": ohms, "samples": samples, "guarded": sum(w for ok, w in vias if ok) / total if total else 0,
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

    def fault(z, beside):
        if z is None:
            return "no ground below"
        if not lim["yes_min_ohm"] <= z <= lim["yes_max_ohm"]:
            return f"outside {lim['yes_min_ohm']} to {lim['yes_max_ohm']} ohm"
        return "without ground and vias close by on both sides" if guarded and not beside else None
    mark_stretches(d, [(fault(z, beside), z, *place) for z, beside, *place in found["samples"]])
    share = lim["share_percent"] / 100
    good, fair = found["share"](lim["yes_min_ohm"], lim["yes_max_ohm"]), found["share"](lim["partial_min_ohm"], lim["partial_max_ohm"])
    middle = sorted(z for z, _ in found["ohms"])[len(found["ohms"]) // 2]
    text = f"{found['mm']:.0f} mm, middle value {middle:.0f} ohm, {good:.0%} within the limits, {found['bare']:.1f} mm without ground below"
    if guarded:
        text += f", {found['guarded']:.0%} with ground and vias on both sides"
    if good >= share and (guarded or found["bare"] < 0.01 * found["mm"]) and (not guarded or found["guarded"] >= share):
        return "yes", text
    return "partial" if fair >= share else "no", text


class Paths:
    """The ways along these nets' tracks on every layer, through their vias, to measure from pad to pad. joined: pads that a part joins inside it."""

    def __init__(self, d: Design, nets: set[str], joined: list[tuple[dict, dict]] = ()):
        self.links = collections.defaultdict(dict)
        self.pads = [p for n in nets for p in d.on.get(n, ())]
        lines = [t for t in d.board.tracks if math.dist(t[1:3], t[3:5]) > 1e-6
                 and any(d.copper(n, t[0]).intersects(Point((t[1] + t[3]) / 2, (t[2] + t[4]) / 2)) for n in nets if n in d.on)]
        shapes = [LineString([t[1:3], t[3:5]]) for t in lines]
        # A place is where a track ends, or passes a pad or a via. A pad of unknown size reaches a track that ends on it.
        spots = collections.defaultdict(set)
        for t in lines:
            spots[t[0]] |= {(t[1], t[2]), (t[3], t[4])}
        stacks = [((p["x"], p["y"]), (p["side"],) if p["side"] != "through" else tuple(d.layers()), 0.9, self.key(p)) for p in self.pads]
        stacks += [((x, y), tuple(d.layers()), size / 2 + 0.15, None) for x, y, size in d.board.holes]
        for (x, y), layers, reach, key in stacks:
            near = []
            for t, shape in zip(lines, shapes):
                if t[0] in layers and (away := shape.distance(Point(x, y))) < t[5] / 2 + 0.05:
                    at = shape.interpolate(shape.project(Point(x, y)))
                    spots[t[0]].add((at.x, at.y))
                    near.append((t[0], at.x, at.y))
                elif t[0] in layers and away < reach:
                    near += [(t[0], *e) for e in (t[1:3], t[3:5]) if math.dist(e, (x, y)) < reach]
            middle = key or ("via", x, y)
            for place in near:
                self.link(middle, self.place(*place), math.dist(place[1:], (x, y)) if key else 0.0)
        for t, shape in zip(lines, shapes):
            on_it = sorted((s for s in spots[t[0]] if shape.distance(Point(s)) < t[5] / 2), key=lambda s: shape.project(Point(s)))
            for a, b in zip(on_it, on_it[1:]):
                self.link(self.place(t[0], *a), self.place(t[0], *b), math.dist(a, b))
        for a, b in joined:
            self.link(self.key(a), self.key(b), 0.0)

    @staticmethod
    def place(layer: str, x: float, y: float) -> tuple:
        return layer, round(x, 2), round(y, 2)

    @staticmethod
    def key(pad: dict) -> tuple:
        return "pad", pad["ref"], pad["pin"], pad["x"], pad["y"]

    def link(self, a: tuple, b: tuple, length: float) -> None:
        if a != b:
            self.links[a][b] = self.links[b][a] = min(length, self.links[a].get(b, math.inf))

    def reach(self, starts: list[tuple]) -> tuple[dict[tuple, float], dict[tuple, tuple]]:
        """How far each place is along the tracks from the nearest of these, and the place before it on the way."""
        far, before, queue = dict.fromkeys(starts, 0.0), {}, [(0.0, s) for s in starts]
        heapq.heapify(queue)
        while queue:
            length, here = heapq.heappop(queue)
            if length > far[here]:
                continue
            for there, step in self.links[here].items():
                if length + step < far.get(there, math.inf):
                    far[there], before[there] = length + step, here
                    heapq.heappush(queue, (length + step, there))
        return far, before

    def way(self, starts: list[dict], ends: list[dict]) -> tuple[float, list[tuple]] | None:
        """The shortest way from one of these pads to one of the others: its length and the places on it."""
        far, before = self.reach([self.key(p) for p in starts])
        there = min((k for p in ends if (k := self.key(p)) in far), key=far.get, default=None)
        if there is None:
            return None
        places = [there]
        while places[-1] in before:
            places.append(before[places[-1]])
        return far[there], places

    def off(self, places: list[tuple], pads: list[dict]) -> float | None:
        """How far the nearest of these pads is from a way, along the tracks that branch off it."""
        far, _ = self.reach(places)
        return min((far[k] for p in pads if (k := self.key(p)) in far), default=None)
