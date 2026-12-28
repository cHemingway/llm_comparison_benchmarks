"""A crystal and its capacitors, on any chip whose crystal pins are in its table."""

import re

from shapely.geometry import LineString, MultiPoint, Point
from shapely.ops import unary_union

from .checklist import LEFT
from .design import Design
from .layout import nearest
from .lines import tracks_of


def between(d: Design, a: str, b: str) -> str | None:
    """The crystal or oscillator joined to both of these pins."""
    return next((r for r in sorted(d.ends(d.net(a), d.mcu) & d.ends(d.net(b), d.mcu)) if d.kind(r) in ("X", "Y", "XTAL") or (d.kind(r) in ("U", "Q") and re.search(r"\d\s*[Mk]Hz|32[.,]?768", d.text(r), re.IGNORECASE))), None)


def fast(d: Design, lim: dict, a: str, b: str, mhz: float) -> tuple[str, str]:
    """Whether a crystal of this frequency is there, without capacitors that overload it."""
    ref = between(d, a, b)
    if not ref or d.net(a) == d.net(b):
        return "no", f"no crystal between {a} and {b}"
    match = re.search(r"(\d+(?:\.\d+)?)\s*MHz", d.text(ref), re.IGNORECASE)
    if match and float(match[1]) != mhz:
        return "no", f"{ref} is {match[0]}"
    rated = re.search(r"(\d+(?:\.\d+)?)\s*pF", d.text(ref), re.IGNORECASE)
    load = max(sum(d.farads(d.net(n)).values()) for n in (a, b)) * 1e12 / 2 + 2
    if rated and load > lim["overload"] * float(rated[1]):
        return "no", f"{ref} is made for {rated[0]} and its capacitors load it with {load:g} pF"
    return LEFT, f"{ref} [{d.text(ref)}] is connected correctly: read its load, tolerance and resistance from the datasheet"


def load(d: Design, lim: dict, a: str, b: str) -> tuple[str, str]:
    """Whether its capacitors are equal and suit the load it is made for, with 4 pF on each side from the pin and tracks."""
    values = [sum(d.farads(d.net(n)).values()) * 1e12 for n in (a, b)]
    if values == [0, 0]:
        return ("yes", "no external capacitors") if d.chip.get("crystal_capacitors_inside") else ("no", f"no capacitors, and the {d.chip_name} has none inside")
    if abs(values[0] - values[1]) > 0.1 * max(values):
        return "no", f"unequal: {values[0]:g} and {values[1]:g} pF"
    ref = between(d, a, b)
    match = re.search(r"(\d+(?:\.\d+)?)\s*pF", d.text(ref) if ref else "", re.IGNORECASE)
    if not match:
        return LEFT, f"two of {values[0]:g} pF: compare with the crystal's load capacitance"
    away = abs(values[0] - (2 * float(match[1]) - 4))
    return ("yes" if away <= lim["yes_pf"] else "partial" if away <= lim["partial_pf"] else "no"), f"{values[0]:g} pF each for a {match[0]} crystal, {away:.1f} pF out"


def layout(d: Design, lim: dict, a: str, b: str) -> tuple[str, str]:
    """Whether it is close to the chip, on one layer, with equal tracks and no other signal near them."""
    ref = between(d, a, b)
    if not ref:
        return "no", f"no crystal between {a} and {b}"
    nets = [d.net(a), d.net(b)]
    pads = [d.pad(ref, n) for n in nets]
    far = max(nearest([p], d.at[d.mcu, d.chip["pins"][n]]) for p, n in zip(pads, (a, b)))
    own = [d.copper(n, pads[0]["side"]) for n in nets]
    faults = []
    if pads[0]["side"] != d.at[d.mcu, d.chip["pins"][a]][0]["side"] or any(c.intersects(Point(x, y)) for c in own for x, y, _ in d.board.holes):
        faults.append("changes layer")
    body = MultiPoint([(p["x"], p["y"]) for p in d.pads if p["ref"] == ref]).envelope.buffer(0.01)
    side = pads[0]["side"]
    for layer in (side, *d.below(side)[:1]):
        quiet = unary_union([d.copper(d.ground, layer), *(d.copper(n, layer) for n in nets)])
        if any(p.intersects(body) and not p.intersects(quiet) for p in d.board.copper[layer]):
            faults.append(f"another signal crosses it on {layer}")
    # Both sides need the same stray capacitance, and that goes with the length of track, branches included.
    lengths = [unary_union([LineString([t[1:3], t[3:5]]) for t in tracks_of(d, [n])]).length for n in nets]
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
