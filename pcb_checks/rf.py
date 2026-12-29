"""A radio's antenna pin: its matching network, and the RF line from there to the first antenna switch.

Each check takes the name of the antenna pin. A chip may have a "match", its maker's matching parts from the pin outwards: a C to ground or an
L in series, with limits in pF or nH. Without one it is C, L, C, to the checklist's limits, and the last C may be left out.
"""

import math

from shapely.geometry import LineString, Point
from shapely.ops import unary_union

from . import mcu
from .checklist import LEFT
from .copper import polygons
from .design import Design
from .layout import nearest
from .lines import judge_line, tracks_of


def matching(d: Design, pin: str) -> dict:
    """The matching parts from the antenna pin outwards (None where one is missing), and the nets from the pin to the RF line."""
    kinds = [k for k, *_ in d.chip.get("match") or [("C",), ("L",), ("C",)]]
    parts, nets = [], [d.net(pin)]
    for i, kind in enumerate(kinds):
        if kind == "C":  # the last place may be empty
            parts.append(next((r for r, o in d.across(nets[-1], "C", fitted=i < len(kinds) - 1) if o == d.ground), None))
            continue
        coil, beyond = next(((r, o) for r, o in d.across(nets[-1], "L") if o not in (d.ground, *nets)), (None, None))
        parts.append(coil)
        if not coil:
            return {"parts": parts + [None] * (len(kinds) - i - 1), "kinds": kinds, "nets": nets, "complete": False}
        nets.append(beyond)
    needed = parts if d.chip.get("match") else parts[:-1]
    return {"parts": parts, "kinds": kinds, "nets": nets, "complete": None not in needed}


def match(d, lim, pin):
    m = matching(d, pin)
    d.about(*m["nets"])
    listed = ", ".join(r or f"{'capacitor' if k == 'C' else 'inductor'} missing" for r, k in zip(m["parts"], m["kinds"]))
    if not m["complete"]:
        return "no", f"from {pin}: {listed}"
    limits = d.chip.get("match") or [("C", lim["c_min_pf"], lim["c_max_pf"]), ("L", lim["l_min_nh"], lim["l_max_nh"]), ("C", 0, lim["last_max_pf"])]
    values = [(d.value(r) or 0) * (1e12 if k == "C" else 1e9) if r and d.fitted(r) else 0 for r, k in zip(m["parts"], m["kinds"])]
    good = all(low - 1e-6 <= v <= high + 1e-6 for v, (_, low, high) in zip(values, limits))
    return "yes" if good and None not in m["parts"] else "partial", f"from {pin}: {listed}, with " + ", ".join(
        f"{v:g} {'pF' if k == 'C' else 'nH'}" for v, k in zip(values, m["kinds"]))


def match_ground(d, lim, pin, name):
    """Whether the first matching capacitor's ground joins the chip's ground pin of this name, and little else, on the chip's layer."""
    first = matching(d, pin)["parts"][0]
    if not first:
        return "no", "no first capacitor"
    end, own = d.pad(first, d.ground), d.at[d.mcu, name]
    d.about(d.net(pin))
    here = Point(end["x"], end["y"])
    piece = next((p for p in d.board.copper[end["side"]] if p.intersects(here)), None)
    joins = f"{first}'s ground should join {name} here, and little else"
    if not own or piece is None or not piece.intersects(Point(own[0]["x"], own[0]["y"])) or own[0]["net"] != d.ground:
        d.mark(joins, end["side"], (end["x"], end["y"]))
        return "no", f"{first}'s ground doesn't join {name} on the chip's layer"
    if not piece.intersects(mcu.die_box(d).buffer(-0.2)):
        return "no", f"{name} doesn't join the die pad on the chip's layer"
    rest = piece.difference(mcu.die_box(d).buffer(0.05)).difference(Point(own[0]["x"], own[0]["y"]).buffer(0.3))
    local = next((p for p in getattr(rest, "geoms", [rest]) if p.intersects(here)), None)
    if local is None:
        return LEFT, f"the copper at {name} couldn't be separated"
    vias = sum(local.intersects(Point(x, y)) for x, y, _ in d.board.holes)
    if vias or local.area > lim["local_mm2"]:
        d.mark(joins, end["side"], (end["x"], end["y"]))
    return "partial" if vias or local.area > lim["local_mm2"] else "yes", f"{first} joins {name}; its local copper is {local.area:.1f} mm2 with {vias} vias"


def match_layout(d, lim, pin):
    m = matching(d, pin)
    if not m["complete"]:
        return "no", "the matching network isn't complete"
    d.about(*m["nets"])
    chip = d.at[d.mcu, d.chip["pins"][pin]]
    pads, steps, at, last = [], [], chip, 0
    for ref, kind in zip(m["parts"], m["kinds"]):
        if ref:
            near = d.pad(ref, m["nets"][last])
            steps.append(nearest([near], at))
            if steps[-1] > lim["yes_mm"]:
                d.mark(f"{steps[-1]:.1f} mm to {ref}, over {lim['yes_mm']} mm", near["side"], *min(([(p["x"], p["y"]), (near["x"], near["y"])] for p in at), key=lambda ends: math.dist(*ends)))
            last += kind == "L"
            at = [d.pad(ref, m["nets"][last])]
            pads += [near, *at]
    near = LineString([(p["x"], p["y"]) for p in pads]).buffer(0.5)
    vias = [(x, y) for x, y, _ in d.board.holes for n in m["nets"] if d.copper(n, pads[0]["side"]).intersects(Point(x, y)) and near.contains(Point(x, y))]
    for via in vias:
        d.mark("a via in the matching network", pads[0]["side"], via)
    whole = None not in m["parts"]
    found = "steps of " + ", ".join(f"{s:.1f}" for s in steps) + f" mm, {len(vias)} vias" + ("" if whole else ", no last place")
    if vias or len({p["side"] for p in (*pads, chip[0])}) > 1:
        return "no", found
    return next((level for level in ("yes", "partial") if max(steps) <= lim[f"{level}_mm"] and (level == "partial" or whole)), "no"), found


def line_nets(d: Design, pin: str) -> list[str]:
    """The RF line: from the end of the matching network through series parts to the first switch."""
    m = matching(d, pin)
    if not m["complete"]:
        return []
    queue = [[m["nets"][-1]]]
    while queue:
        nets = queue.pop(0)
        if d.ends(nets[-1]) & d.switches:
            return nets
        queue += [nets + [o] for _, o in d.across(nets[-1], "C R L") + d.jumps(nets[-1]) if o not in (d.ground, *nets, *m["nets"])]
    return m["nets"][-1:]


def under(d: Design, pin: str) -> dict:
    """What lies under the RF path. path: its copper and parts. side: its layer. nets: on it. solid: the first layer with unbroken ground
    under all of it, or None. crossings: other copper under it, as (layer, whether it is above that ground, group, the part under the path)."""
    nets = [*matching(d, pin)["nets"][:-1], *line_nets(d, pin)]
    side = d.at[d.mcu, d.chip["pins"][pin]][0]["side"]
    path = unary_union([d.copper(n, side) for n in nets])
    parts = [r for n in nets for r, o in d.across(n, "C L R", fitted=False) + d.jumps(n) if o in (*nets, d.ground)]
    path = path.union(unary_union([LineString([(p["x"], p["y"]) for p in d.pads if p["ref"] == r and p["net"] in (*nets, d.ground)]).buffer(0.2) for r in set(parts)]))
    solid, crossings = None, []
    own = {d.board.group_at(p["x"], p["y"], p["side"]) for n in (*nets, d.ground) for p in d.on[n]}
    for layer in d.below(side):
        for (where, piece), group in zip(d.board.nodes, d.board.group):
            if where == layer and group not in own and piece.intersects(path):
                crossings.append((layer, solid is None, group, piece.intersection(path)))
        if solid is None and path.difference(d.solid(d.ground, layer)).area <= 0.01 * path.area:
            solid = layer
    return {"path": path, "side": side, "nets": nets, "solid": solid, "crossings": crossings}


def mark_crossings(d: Design, crossings: list[tuple]) -> None:
    names = {d.board.group_at(p["x"], p["y"], p["side"]): p["net"] for p in d.pads if p["net"]}
    for layer, _, group, where in crossings:
        for piece in polygons(where):
            at = piece.representative_point()
            d.mark(f"{names.get(group) or 'other copper'} crosses under the line", layer, (at.x, at.y))


def clear_below(d, _, pin):
    if not line_nets(d, pin):
        return "no", f"no RF line from {pin}"
    found = under(d, pin)
    d.about(*found["nets"])
    if not found["solid"]:
        gaps = {layer: found["path"].difference(d.solid(d.ground, layer)) for layer in d.below(found["side"])}
        layer = min(gaps, key=lambda n: gaps[n].area, default=None)  # the one that comes closest to being a ground plane
        for piece in sorted(polygons(gaps[layer]), key=lambda p: -p.area)[:12] if gaps else ():
            at = piece.representative_point()
            d.mark("no ground here under the line", layer, (at.x, at.y))
        return "no", "no layer has unbroken ground under the whole path"
    crossings = [c for c in found["crossings"] if c[1]]
    mark_crossings(d, crossings)
    if between := {g: layer for layer, _, g, _ in crossings}:
        return "no", f"{len(between)} other nets cross between the line and its ground, on {', '.join(sorted(set(between.values())))}"
    return "yes", f"unbroken ground on {found['solid']}, and nothing crosses above it"


def line(d, lim, pin):
    nets = line_nets(d, pin)
    d.about(*nets)
    parts = {r for n in nets for r, _ in d.across(n, fitted=False)} | d.switches
    return judge_line(d, tracks_of(d, nets), lim, True, [p for p in d.pads if p["ref"] in parts and p["net"] in nets]) if nets else ("no", f"no RF line from {pin}")
