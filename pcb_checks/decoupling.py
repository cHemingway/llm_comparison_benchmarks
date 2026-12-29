"""How any chip's supply pins are decoupled. The limits are each benchmark's own, because they depend on the kind of board."""

import math

from shapely.geometry import MultiPoint, Point

from .copper import polygons
from .design import Design


def own_vias(places: dict[str, tuple[float, float]], holes: dict[str, list[tuple[float, float]]], reach: float) -> set[str]:
    """The capacitors left without a via when each via serves one of them, sharing them out as well as possible.
    places: where each capacitor's pad is. holes: the vias on that pad's net."""
    near = {ref: sorted((h for h in holes[ref] if math.dist(h, at) <= reach), key=lambda h: math.dist(h, at)) for ref, at in places.items()}
    taken = {}

    def serve(ref, tried):
        for hole in near[ref]:
            if hole not in tried:
                tried.add(hole)
                if hole not in taken or serve(taken[hole], tried):
                    taken[hole] = ref
                    return True
        return False
    return {ref for ref in sorted(places) if not serve(ref, set())}


def group(pins: str | tuple[str, ...]) -> tuple[str, ...]:
    return (pins,) if isinstance(pins, str) else tuple(pins)


def decoupling(d: Design, chip: str, supply: list[str | tuple[str, ...]], lim: dict) -> dict:
    """How a chip's supply pins are decoupled. Each pin needs a capacitor near it. Where the maker lets joined pins share one, give them
    as a tuple: a capacitor near any of them will do.
    Returns {pin: (mm to its nearest capacitor, whether one within reach is joined to it on the chip's own layer)} by the pins as given,
    and the capacitors within reach that lack a ground via, or a power via to a plane below, of their own."""
    pieces = {}

    def copper(pad):
        """The piece of copper that a pad is on, on its own layer."""
        key = pad["net"], pad["side"]
        if key not in pieces:
            pieces[key] = polygons(d.copper(*key))
        return next((p for p in pieces[key] if p.distance(Point(pad["x"], pad["y"])) < 0.05), None)
    pins, used = {}, {}
    for given in supply:
        found = []
        for pin in group(given):
            for pad in d.at.get((chip, pin), []):
                for ref in d.caps(pad["net"]):
                    own = d.pad(ref, pad["net"])
                    away = math.dist((pad["x"], pad["y"]), (own["x"], own["y"]))
                    joined = away <= lim["max_mm"] and own["side"] == pad["side"] and copper(pad) is not None and copper(pad) is copper(own)
                    found.append((away, joined))
                    if away <= lim["max_mm"]:
                        used[ref] = own
        pins[given] = min((f[0] for f in found), default=math.inf), any(f[1] for f in found)

    # Vias under the chip are its own ground, so they don't count for a capacitor.
    body = MultiPoint([(p["x"], p["y"]) for p in d.pads if p["ref"] == chip]).envelope
    near = [(x, y) for x, y, _ in d.board.holes if body.distance(Point(x, y)) <= 3 * max(lim["max_mm"], lim["via_mm"]) and not body.covers(Point(x, y))]
    holes = {net: d.net_holes(net, near) for net in {d.ground, *(p["net"] for p in used.values())}}

    def plane(pad):
        """Another layer where this net fills most of the area around the pad."""
        around = Point(pad["x"], pad["y"]).buffer(lim["via_mm"])
        return any(d.copper(pad["net"], n).intersection(around).area >= around.area / 2 for n in d.layers() if n != pad["side"])
    grounds = {ref: d.pad(ref, d.ground) for ref in used}
    powers = {ref: pad for ref, pad in used.items() if plane(pad)}
    return {"pins": pins, "capacitors": sorted(used), "planes": sorted(powers)} | {
        name: sorted(own_vias({r: (p["x"], p["y"]) for r, p in pads.items()}, {r: holes[p["net"]] for r, p in pads.items()}, lim["via_mm"]))
        for name, pads in (("no_ground_via", grounds), ("no_power_via", powers))}


def joined_to_capacitor(d: Design, chip: str, pins: str | tuple[str, ...]) -> bool:
    """Whether copper on any layer joins one of these pins to a capacitor."""
    def piece(pad):
        return d.board.group_at(pad["x"], pad["y"], pad["side"])
    pads = [pad for pin in group(pins) for pad in d.at.get((chip, pin), [])]
    return any(piece(pad) in (None, *(piece(d.pad(ref, pad["net"])) for ref in d.caps(pad["net"]))) for pad in pads)


def judge_decoupling(d: Design, chip: str, supply: list[str | tuple[str, ...]], lim: dict, must: dict[str, str | tuple[str, ...]] | None = None) -> tuple[str, str]:
    """The answer for any chip. supply: its supply pins, as decoupling() takes them, of which lim's pins must be close to a capacitor and
    direct_pins joined to it on their layer. must: other pins, by name, that each have to be, such as an internal regulator's output."""
    must = must or {}
    result = decoupling(d, chip, [*must.values(), *supply], lim)
    pins = result["pins"]
    named = {g: name for name, g in must.items()}

    def spot(pin, text):
        for pad in d.at.get((chip, pin), [])[:1]:
            d.mark(text, pad["side"], (pad["x"], pad["y"]))
    for given in [*must.values(), *supply]:
        if pins[given][0] > lim["max_mm"]:
            nearest = "no capacitor on its net" if math.isinf(pins[given][0]) else f"{pins[given][0]:.1f} mm to its nearest capacitor"
            spot(group(given)[0], f"{named.get(given) or 'supply pin ' + ' and '.join(group(given))}: {nearest}")
    worst = max(must.values(), key=lambda g: pins[g][0], default=None)
    found = (f"furthest from its capacitor: {next(name for name, g in must.items() if g == worst)}, {pins[worst][0]:.1f} mm; " if must else "") + "supply pins: " + ", ".join(f"{s:.1f}" for s in sorted(pins[g][0] for g in supply)) + " mm"
    if must and pins[worst][0] > lim["max_mm"] or sum(pins[g][0] <= lim["max_mm"] for g in supply) < lim["pins"]:
        return "no", found
    nets = {d.of[chip].get(p, "") for g in supply for p in group(g)} - {""}
    if cut := [p for net in sorted(nets) for p in d.severed(net, [(chip, p) for g in supply for p in group(g)])]:
        for pin in cut:
            spot(pin, f"pin {pin} isn't joined to its supply")
        return "no", f"{found}; the copper doesn't join {', '.join(cut)} to its supply"
    if cut := [name for name, g in must.items() if not joined_to_capacitor(d, chip, g)]:
        for name in cut:
            spot(group(must[name])[0], f"{name} isn't joined to a capacitor")
        return "no", f"{found}; the copper doesn't join {', '.join(cut)} to a capacitor"
    short = []
    if loose := [name for name, g in must.items() if not pins[g][1]]:
        for name in loose:
            spot(group(must[name])[0], f"{name} isn't joined to a capacitor on this layer")
        short.append(f"{', '.join(loose)} not joined to a capacitor on the chip's layer")
    direct = sum(pins[g][1] for g in supply)
    found += f"; {direct} of {len(supply)} supply pins joined to a capacitor on the chip's layer"
    if direct < lim["direct_pins"]:
        for g in supply:
            if not pins[g][1] and pins[g][0] <= lim["max_mm"]:
                spot(group(g)[0], f"supply pin {' and '.join(group(g))} isn't joined to a capacitor on this layer")
        short.append("too few supply pins joined that way")
    for key, kind in (("no_ground_via", "ground"), ("no_power_via", "power")):
        for ref in result[key]:
            pad = d.pad(ref, d.ground) if kind == "ground" else next(p for p in d.pads if p["ref"] == ref and p["net"] != d.ground)
            d.mark(f"{ref} has no {kind} via of its own within {lim['via_mm']} mm", pad["side"], (pad["x"], pad["y"]))
        if result[key]:
            short.append(f"no {kind} via of its own within {lim['via_mm']} mm: {', '.join(result[key])}")
    return ("partial", f"{found}; {'; '.join(short)}") if short else ("yes", found)
