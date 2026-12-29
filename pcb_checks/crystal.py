"""A crystal and its capacitors, on any chip whose crystal pins are in its table."""

import re

from shapely.geometry import LineString, MultiPoint, Point
from shapely.ops import unary_union

from .checklist import LEFT
from .design import Design
from .layout import nearest
from .lines import tracks_of


def beyond(d: Design, name: str) -> list[str]:
    """The net on a pin, and those past a resistor that limits the crystal's drive."""
    net = d.net(name)
    return [net, *(o for _, o in d.across(net, "R") if o not in ("", d.ground, d.vdd()))]


def placed(d: Design, a: str, b: str) -> tuple[str | None, list[str]]:
    """The crystal or oscillator joined to both of these pins, and the net it is on at each side."""
    for one in beyond(d, a):
        for two in beyond(d, b):
            for r in sorted(d.ends(one, d.mcu) & d.ends(two, d.mcu)):
                if d.kind(r) in ("X", "Y", "XTAL") or (d.kind(r) in ("U", "Q") and re.search(r"\d\s*[Mk]Hz|32[.,]?768", d.text(r), re.IGNORECASE)):
                    return r, [one, two]
    return None, [d.net(a), d.net(b)]


def between(d: Design, a: str, b: str) -> str | None:
    return placed(d, a, b)[0]


def rated(d: Design, ref: str) -> float | None:
    """The load capacitance a crystal is made for, in pF."""
    text = d.text(ref)
    if known := next((v for name, v in d.crystals.items() if name in text.upper()), None):
        return known * 1e12
    match = re.search(r"(\d+(?:\.\d+)?)\s*pF", text, re.IGNORECASE)
    return float(match[1]) if match else None


def fast(d: Design, lim: dict, a: str, b: str, mhz: float) -> tuple[str, str]:
    """Whether a crystal of this frequency is there, without capacitors that overload it. One that doesn't give its load is taken to be made
    for lim's unrated_pf, if there is one."""
    ref, nets = placed(d, a, b)
    if not ref or nets[0] == nets[1]:
        return "no", f"no crystal between {a} and {b}"
    speeds = re.findall(r"(\d+(?:\.\d+)?)\s*MHz", d.text(ref), re.IGNORECASE)
    if speeds and mhz not in map(float, speeds):
        return "no", f"{ref} is {speeds[0]} MHz, not {mhz:g} MHz"
    made_for = rated(d, ref) or lim.get("unrated_pf")
    load = max(sum(d.farads(n).values()) for n in nets) * 1e12 / 2 + 2
    if made_for and load > lim["overload"] * made_for:
        return "no", f"{ref} is made for {made_for:g} pF and its capacitors load it with {load:g} pF"
    return LEFT, f"{ref} [{d.text(ref)}] is connected correctly: read its load, tolerance and resistance from the datasheet"


def load(d: Design, lim: dict, a: str, b: str) -> tuple[str, str]:
    """Whether its capacitors are equal and suit the load it is made for, with lim's stray_pf (or 4 pF) on each side from the pin and tracks."""
    ref, nets = placed(d, a, b)
    values = [sum(d.farads(n).values()) * 1e12 for n in nets]
    if values == [0, 0]:
        return ("yes", "no external capacitors") if d.chip.get("crystal_capacitors_inside") else ("no", f"no capacitors, and the {d.chip_name} has none inside")
    if abs(values[0] - values[1]) > 0.1 * max(values):
        return "no", f"unequal: {values[0]:g} and {values[1]:g} pF"
    made_for = rated(d, ref) if ref else None
    if not made_for:
        return LEFT, f"two of {values[0]:g} pF: compare with the crystal's load capacitance"
    stray = lim.get("stray_pf", 4)
    expected = 2 * made_for - stray
    away = abs(values[0] - expected)
    found = (f"{values[0]:g} pF each, where {expected:g} pF is expected (yes within {lim['yes_pf']:g} pF, partial within {lim['partial_pf']:g} pF). "
             f"With {stray:g} pF assumed for the pin and track on each side ({stray / 2:g} pF across the crystal), the load is {(values[0] + stray) / 2:g} pF and the crystal needs {made_for:g} pF")
    return "yes" if away <= lim["yes_pf"] else "partial" if away <= lim["partial_pf"] else "no", found


def layout(d: Design, lim: dict, a: str, b: str) -> tuple[str, str]:
    """Whether it is close to the chip, on one layer, with equal tracks and no other signal near them. A series resistor's two nets count as one."""
    ref, nets = placed(d, a, b)
    if not ref:
        return "no", f"no crystal between {a} and {b}"
    sides = [{n, d.net(name)} for n, name in zip(nets, (a, b))]
    both = sides[0] | sides[1]
    d.about(*sorted(both))
    pads = [d.pad(ref, n) for n in nets]
    away = [nearest([p], d.at[d.mcu, d.chip["pins"][n]]) for p, n in zip(pads, (a, b))]
    far = max(away)
    for pad, mm, name in zip(pads, away, (a, b)):
        if mm > lim["yes_mm"]:
            pin = d.at[d.mcu, d.chip["pins"][name]][0]
            d.mark(f"{mm:.2f} mm from {name}, over {lim['yes_mm']} mm", pad["side"], (pin["x"], pin["y"]), (pad["x"], pad["y"]))
    own = [d.copper(n, pads[0]["side"]) for n in both]
    faults = []
    if pads[0]["side"] != d.at[d.mcu, d.chip["pins"][a]][0]["side"] or any(c.intersects(Point(x, y)) for c in own for x, y, _ in d.board.holes):
        faults.append("changes layer")
        for x, y in {(x, y) for c in own for x, y, _ in d.board.holes if c.intersects(Point(x, y))}:
            d.mark("a via on the crystal's track", pads[0]["side"], (x, y))
    body = MultiPoint([(p["x"], p["y"]) for p in d.pads if p["ref"] == ref]).envelope.buffer(0.01)
    side = pads[0]["side"]
    for layer in (side, *d.below(side)[:1]):
        quiet = unary_union([d.copper(d.ground, layer), *(d.copper(n, layer) for n in both)])
        crossing = [p for p in d.board.copper[layer] if p.intersects(body) and not p.intersects(quiet)]
        for piece in crossing:
            at = piece.intersection(body).representative_point()
            d.mark("another signal crosses the crystal", layer, (at.x, at.y))
        if crossing:
            faults.append(f"another signal crosses it on {layer}")
    # Both sides need the same stray capacitance, and that goes with the length of track, branches included.
    lengths = [unary_union([LineString([t[1:3], t[3:5]]) for t in tracks_of(d, sorted(n))]).length for n in sides]
    if all(lengths) and abs(lengths[0] - lengths[1]) > lim["match_mm"]:
        faults.append(f"its tracks are {lengths[0]:.1f} and {lengths[1]:.1f} mm long")
    found = f"{ref} is {far:.1f} mm from the pins" + "".join(f"; {f}" for f in faults)
    if far <= lim["yes_mm"] and not faults:
        return "yes", found
    return "partial" if far <= lim["partial_mm"] and len(faults) <= (far <= lim["yes_mm"]) else "no", found


def slow(d: Design, lim: dict, a: str, b: str) -> tuple[str, str]:
    """A 32.768 kHz crystal, which a board may do without."""
    ref = between(d, a, b)
    if ref:
        text, outside = d.text(ref), [sum(d.farads(d.net(n)).values()) * 1e12 for n in (a, b)]
        found = f"{ref} [{text}] is on {a} and {b} with {outside[0]:g} and {outside[1]:g} pF"
        faults = []
        if outside == [0, 0] and not d.chip.get("crystal_capacitors_inside"):
            faults.append(f"the {d.chip_name} has no capacitors inside")
        elif abs(outside[0] - outside[1]) > 0.1 * max(outside):
            faults.append("they aren't equal")
        # A text with two figures may give the shunt capacitance too, so only a lone one is sure to be the load.
        rated = re.findall(r"(\d+(?:\.\d+)?)\s*pF", text, re.IGNORECASE)
        if len(rated) == 1:
            load = float(rated[0])
            if load > lim["load_pf"]:
                faults.append(f"its load is over {lim['load_pf']} pF")
            if any(outside) and max(abs(c - (2 * load - 5)) for c in outside) > lim["margin_pf"]:
                faults.append(f"it needs about {2 * load - 5:g} pF each")
        resistance = re.search(r"(\d+(?:\.\d+)?)\s*k\s*(?:ohms?|[Ω\u2126])", text, re.IGNORECASE)
        if resistance and float(resistance[1]) > lim["kohm"]:
            faults.append(f"its resistance is over {lim['kohm']} kohm")
        if faults:
            return "partial", f"{found}, but {' and '.join(faults)}"
        return LEFT, f"{found}: read its load capacitance, shunt capacitance (up to {lim['shunt_pf']} pF) and series resistance (up to {lim['kohm']} kohm) from the datasheet"
    stray = [r for r in d.bom if re.search(r"32[.,]?768", d.text(r))]
    return ("no", f"{stray[0]} isn't between {a} and {b}") if stray else ("n/a", "no 32.768 kHz crystal")
