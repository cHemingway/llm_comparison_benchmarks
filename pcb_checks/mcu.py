"""Checks for any chip whose supply, ground and debug pins are in its table."""

import math

from shapely.geometry import MultiPoint, Point, box
from shapely.ops import unary_union

from .checklist import LEFT
from .design import Design


def die_box(d: Design):
    """The die pad, taken to end just inside the inner row of pins."""
    pads = [p for p in d.pads if p["ref"] == d.mcu]
    pins = [p for p in pads if p["pin"] not in d.chip["die_pad"]]
    x, y = ((min(p[a] for p in pins) + max(p[a] for p in pins)) / 2 for a in "xy")
    # Vias in the footprint can have the die pad's number too, so take the most central of them.
    centre = min((p for p in pads if p["pin"] in d.chip["die_pad"]), key=lambda p: math.dist((p["x"], p["y"]), (x, y)))
    half = min(max(abs(p["x"] - centre["x"]), abs(p["y"] - centre["y"])) for p in pins) - 0.35
    return box(centre["x"] - half, centre["y"] - half, centre["x"] + half, centre["y"] + half)


def die_pad_vias(d, lim):
    pad = next((p for p in d.pads if p["ref"] == d.mcu and p["pin"] in d.chip["die_pad"]), None)
    if not pad or pad["net"] != d.ground:
        return "no", "the die pad isn't on ground"
    count = sum(die_box(d).contains(Point(h)) for h in d.ground_holes())
    return "yes" if count >= lim["yes"] else "partial" if count >= lim["partial"] else "no", f"{count} vias in the die pad"


def debug_port(d, _):
    clock, data, supply = d.net("SWDCLK"), d.net("SWDIO"), d.vdd()

    def reach(net):
        return {r for n in {net, *(o for _, o in d.across(net, "R"))} for r in d.ends(n, d.mcu) if d.connector(r) or d.kind(r) == "TP"} if net else set()
    both = {r for r in reach(clock) & reach(data) if d.kind(r) not in ("TP",)}
    for ref in sorted(both):
        nets = set(d.of[ref].values())
        if d.ground in nets:
            return "yes" if supply in nets else "partial", f"{ref} has SWDCLK, SWDIO and ground" + (" and VDD" if supply in nets else " but not VDD")
    if reach(clock) and reach(data):
        return LEFT, f"only on pads ({', '.join(sorted(reach(clock) | reach(data)))}): are they grouped and labelled?"
    beyond = [{r for n in {net, *(o for _, o in d.across(net, "R"))} for r in d.ends(n, d.mcu) if d.kind(r) != "R"} if net else set() for net in (clock, data)]
    if all(beyond):
        return LEFT, f"SWDCLK and SWDIO reach {', '.join(sorted(beyond[0] | beyond[1]))}: can a debugger be connected there?"
    return "no", "SWDCLK or SWDIO isn't brought out"


def ground_plane(d: Design, lim: dict, refs: set[str]) -> tuple[str, str]:
    """Whether one layer is ground under all of these parts, and vias join the ground areas often enough."""
    area = MultiPoint([(p["x"], p["y"]) for p in d.pads if p["ref"] in refs]).envelope
    lone = unary_union([Point(x, y).buffer(width / 2 + 0.8) for x, y, width in d.board.holes])  # a pin's pad with no track on it isn't one
    best, plane, cut = 0.0, None, {}
    for layer in d.layers():
        ground = d.copper(d.ground, layer).buffer(0.6).buffer(-0.6)
        cover = ground.intersection(area).area / area.area
        own = d.copper(d.ground, layer)
        tracks = [p for p in d.board.copper[layer] if p.intersects(area) and not p.intersects(own) and max(p.bounds[2] - p.bounds[0], p.bounds[3] - p.bounds[1]) > 1.2 and not p.within(lone)]
        cut[layer] = tracks
        if not tracks and cover > best:
            best, plane = cover, layer
    if best < lim["cover_percent"] / 100:
        nearly = min(cut, key=lambda n: sum(p.intersection(area).area for p in cut[n]) or math.inf)  # the layer with the least in the way
        names = {(n, d.board.group_at(p["x"], p["y"], p["side"])): p["net"] for p in d.pads for n in d.layers() if p["net"]}
        for track in sorted(cut[nearly], key=lambda p: -p.intersection(area).area)[:20]:
            at = track.intersection(area).representative_point()
            group = next(g for (n, p), g in zip(d.board.nodes, d.board.group) if n == nearly and p is track)
            d.mark(f"{names.get((nearly, group)) or 'other copper'} cuts the ground area", nearly, (at.x, at.y))
        return "no", f"ground without tracks covers at most {best:.0%} of the area" if best else "tracks cross the area on every layer"
    holes = MultiPoint(d.ground_holes())
    x0, y0, x1, y1 = d.board.outline.bounds
    copper, points, bare = [d.copper(d.ground, n) for n in d.layers()], [], []
    for i in range(int((x1 - x0) / 2)):
        for j in range(int((y1 - y0) / 2)):
            point = Point(x0 + 1 + 2 * i, y0 + 1 + 2 * j)
            if sum(c.contains(point) for c in copper) >= 2:
                points.append(holes.distance(point) <= lim["via_mm"] / math.sqrt(2))
                if not points[-1] and all(point.distance(b) > 10 for b in bare):
                    bare.append(point)
    share = sum(points) / len(points) if points else 0
    for point in bare[:20] if share < lim["via_share_percent"] / 100 else ():
        d.mark(f"the nearest ground via is {holes.distance(point):.1f} mm away", plane, (point.x, point.y))
    return "yes" if share >= lim["via_share_percent"] / 100 else "partial", f"{plane} covers {best:.0%} of the area; vias are close enough in {share:.0%} of the ground areas"
