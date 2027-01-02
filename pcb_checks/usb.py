"""USB data, protection and supply, for any chip whose D+ and D- pins are in its table. The connector is a USB-C one, with contacts named A1 to B12.
data, protection and routing also take a USB-A or USB-B one, with pins 1 to 4."""

import itertools
import math
import re

from shapely.geometry import LineString, Point
from shapely.ops import unary_union

from .checklist import LEFT
from .design import Design
from .impedance import pair_impedance
from .layout import nearest
from .lines import Paths, mark_stretches, parts_of, tracks_of


def pin_names(pin: str) -> list[str]:
    """A USB connector pad such as A4B9 or A1B12 is two contacts."""
    return re.findall(r"[AB]\d{1,2}", pin.upper()) or [pin]


def connector_nets(d: Design, *contacts: str) -> set[str]:
    return {net for pin, net in d.of[d.usb].items() if set(pin_names(pin)) & set(contacts)}


def contacts(d: Design) -> dict[str, tuple[str, ...]]:
    """The connector's contacts for each line."""
    if {"A6", "A7", "B6", "B7"} & {name for pin in d.of[d.usb] for name in pin_names(pin)}:
        return {"D+": ("A6", "B6"), "D-": ("A7", "B7")}
    return {"D+": ("3",), "D-": ("2",)}


def pulls(d: Design, nets: set[str]) -> list[str]:
    """Resistors from these nets to anywhere else."""
    return [r for n in nets for r, o in d.across(n, "R") if o not in nets]


def line_to_usb(d: Design, net: str, max_ohm: float) -> set[str]:
    """The net and what lies beyond a small series resistor or a choke, and beyond protection parts that the line goes through."""
    found, queue = set(), [(net, True)]
    while queue:
        here, more = queue.pop()
        if here in found or here in ("", d.ground):
            continue
        found.add(here)
        beyond = [(o, False) for r, o in d.across(here, "R L FB") if d.kind(r) != "R" or (d.value(r) or 0) <= max_ohm] if more else []
        for ref in d.ends(here):
            pins = d.of[ref]
            for pair in next((pairs for pattern, pairs in d.through if re.search(pattern, d.text(ref), re.IGNORECASE)), ()):
                if here in (joined := {pins.get(p, "") for p in pair}):
                    beyond += [(o, more) for o in joined]
        queue += beyond
    return found | {net}


def unused(d: Design) -> bool:
    return d.net("VBUS") in ("", d.ground) and not d.net("D+") and not d.net("D-")


def data(d, lim):
    if unused(d) and not d.chip.get("usb_needed"):
        return "n/a", f"the {d.chip_name}'s USB isn't used"
    ends, state = contacts(d), []
    for name, other in (("D+", "D-"), ("D-", "D+")):
        nets = line_to_usb(d, d.net(name), lim["max_ohm"]) if d.net(name) else set()
        d.about(*sorted(nets))
        if nets & connector_nets(d, *ends[other]):
            return "no", f"{name} goes to the connector's {other}"
        joined = [c for c in ends[name] if nets & connector_nets(d, c)]
        if not joined:
            chips = sorted({r for n in nets for r in d.ends(n, d.mcu)})
            return (LEFT, f"{name} reaches {', '.join(chips)}, which may pass it on") if chips else ("no", f"{name} is open")
        if extra := pulls(d, nets):
            return "no", f"{', '.join(extra)} pulls {name}"
        state.append(len(joined))
    return "yes" if state == [len(ends["D+"]), len(ends["D-"])] else "partial", f"contacts joined: {state[0]} for D+, {state[1]} for D-"


def cc(d, lim):
    nets = [next(iter(connector_nets(d, c)), "") for c in ("A5", "B5")]
    if not all(nets) or nets[0] == nets[1]:
        return "no", "CC1 and CC2 are joined" if all(nets) else "a CC contact is open"
    if any(d.kind(r) in ("U", "IC") for n in nets for r in d.ends(n)) and not all(d.pull(n, d.ground) for n in nets):
        return LEFT, "the CC contacts go to a chip: is it a USB-C controller that provides 5.1 kohm?"
    ohms = [d.pull(n, d.ground) for n in nets]
    return "yes" if all(o and lim["min_ohm"] <= o <= lim["max_ohm"] for o in ohms) else "no", f"to ground: {ohms[0]} and {ohms[1]} ohm"


def protection(d, lim):
    """ESD protection on each data line: how far it is from the connector along the tracks, and how far the line passes it by."""
    usb_c = "A6" in contacts(d)["D+"]
    power = connector_nets(d, *(("A4", "A9", "B4", "B9") if usb_c else ("1",))) - {""}
    power |= {n for p in power for _, n in d.across(p, "F L FB") if n not in ("", d.ground)}  # the part may be after a fuse or a bead
    chips = {r for r in d.of if d.kind(r) in ("U", "D", "IC", "TVS", "ESD") and r not in (d.mcu, d.wifi) and d.ground in d.of[r].values()}
    on = {r: set(d.of[r].values()) for r in chips}
    used, worst, seen, unread = set(), "yes", [], False
    for name, ends in contacts(d).items():
        start = connector_nets(d, *ends) - {""}
        nets = {m for n in start for m in line_to_usb(d, n, 0)}  # and beyond a part that the line goes through
        guards = {r for r in chips if on[r] & start}
        if not guards:
            return "no", f"nothing protects {name}"
        d.about(*sorted(nets))
        socket = [p for p in d.pads if p["ref"] == d.usb and p["net"] in start]
        beyond = [p for n in nets for p in d.on[n] if p["ref"] in (d.mcu, d.wifi) or d.kind(p["ref"]) in ("R", "L", "FB")]
        found = []
        for ref in guards:
            own = [p for p in d.pads if p["ref"] == ref and p["net"] in nets]
            way = Paths(d, nets, [(a, b) for a, b in itertools.combinations(own, 2)])
            there, line = way.way(socket, own), way.way(socket, beyond)
            off = way.off(line[1], own) if line else None
            if there is None or off is None:
                found.append((1, nearest(socket, own), ref, "its tracks couldn't be followed", LEFT))
                continue
            answer = "no" if off > lim["off_mm"] or there[0] > lim["far_mm"] else "partial" if off > lim["inline_mm"] or there[0] > lim["reach_mm"] else "yes"
            found.append((("yes", "partial", "no").index(answer), there[0], ref, "in line" if off <= lim["inline_mm"] else f"on a branch, {off:.1f} mm off the line", answer))
        _, away, ref, how, answer = min(found)
        used.add(ref)
        unread |= answer == LEFT
        worst = max(worst, answer if answer != LEFT else "yes", key=("yes", "partial", "no").index)
        seen.append(f"{ref} on {name} is {away:.1f} mm from the connector, {how}")
    covered = any(on[r] & power for r in used) or any(d.kind(r) in ("D", "TVS") and len(d.of[r]) == 2 and on[r] & power for r in chips)
    if not covered:
        seen.append("the 5 V isn't covered")
    if unread and worst != "no":
        return LEFT, "; ".join(seen)
    return "partial" if worst == "yes" and not covered else worst, "; ".join(seen)


def pair_along(d: Design, neck: float = 0.0, reach: float = 1.0) -> dict | None:
    """Where D+ and D- run side by side, no more than reach apart, and the impedance there, sampled each 0.25 mm.
    What is within neck mm of a pad on these nets is left out. Without a stackup there is no impedance, and nothing about the ground."""
    plus, minus = ([m for n in connector_nets(d, *c) - {""} for m in line_to_usb(d, n, 33)] for c in contacts(d).values())
    pads = [(p["x"], p["y"]) for n in (*plus, *minus) for p in d.on[n]]
    total = beside = bare = 0.0
    ohms, samples = [], []
    for layer, x1, y1, x2, y2, width in tracks_of(d, plus):
        length = math.dist((x1, y1), (x2, y2))
        if length < 0.05:
            continue
        ux, uy = (x2 - x1) / length, (y2 - y1) / length
        other = unary_union([d.copper(n, layer) for n in minus if n in d.on])
        ground, heights = d.copper(d.ground, layer), d.heights(layer)
        count = max(1, round(length / 0.25))
        for i in range(count):
            x, y = x1 + ux * (i + 0.5) * length / count, y1 + uy * (i + 0.5) * length / count
            if any(math.dist((x, y), p) < neck for p in pads):
                continue
            total += length / count
            ends = [(x + ux * s * length / count / 2, y + uy * s * length / count / 2) for s in (-1, 1)]
            samples.append(("not beside D-", None, layer, *ends))

            def hits(sign, copper, far):
                """Where copper starts and ends along a ray to one side."""
                ray = LineString([(x, y), (x - sign * uy * far, y + sign * ux * far)])
                return sorted(tuple(sorted(Point(x, y).distance(Point(c)) for c in (p.coords[0], p.coords[-1]))) for p in parts_of(ray.intersection(copper)))
            sides = [(hits(s, other, width / 2 + reach), s) for s in (1, -1)]
            sides = [(h[0], s) for h, s in sides if h]
            if not sides:
                continue
            (start, end), sign = min(sides)
            if any(a < start for a, _ in hits(sign, ground, start)):
                continue  # ground runs between them
            beside += length / count
            if not heights:
                samples.pop()
                continue
            depth = next((heights[n] for n in d.below(layer) if n in heights and d.solid(d.ground, n).contains(Point(x, y))), None)
            if depth is None:
                samples[-1] = ("no ground below", None, layer, *ends)
                bare += length / count
                continue
            own = next((a - width / 2 for a, _ in hits(-sign, ground, width / 2 + 2)), 2.0)
            mate = next((a - end for a, _ in hits(sign, ground, end + 2) if a > end), 2.0)
            shape = (round(width, 2), round(max(start - width / 2, 0.05), 2), round(max((own + mate) / 2, 0.05), 1 if own + mate > 1 else 2), round(depth[0], 3), round(depth[1], 2))
            ohms.append((pair_impedance(*shape), length / count))
            samples[-1] = (None, ohms[-1][0], layer, *ends)
    if not total:
        return None
    return {"mm": total, "beside": beside, "bare": bare, "ohms": ohms, "samples": samples, "middle": sorted(z for z, _ in ohms)[len(ohms) // 2] if ohms else None}


def way_to(d: Design, name: str, host: str) -> float | None:
    """How long a line is from the connector to a chip, through small parts in series and without its branches, or None if its tracks can't be followed."""
    start = connector_nets(d, *contacts(d)[name]) - {""}
    nets = {m for n in start for m in line_to_usb(d, n, 33)}
    pads = [p for n in nets for p in d.on[n]]
    joined = [(a, b) for a, b in itertools.combinations(pads, 2) if a["ref"] == b["ref"] and a["ref"] not in (d.usb, d.mcu, d.wifi)]
    way = Paths(d, nets, joined).way([p for p in pads if p["ref"] == d.usb], [p for p in pads if p["ref"] == host])
    return way and way[0]


def routing(d, lim):
    near = {m for n in connector_nets(d, *contacts(d)["D+"]) - {""} for m in line_to_usb(d, n, 33)}
    if not any(d.ends(n, d.usb) for n in near):
        return "no", "nothing is connected to the connector's D+"
    host = d.mcu if set(d.of[d.mcu].values()) & near or not d.wifi else d.wifi
    lengths = []
    for ends in contacts(d).values():
        nets = {m for n in connector_nets(d, *ends) - {""} for m in line_to_usb(d, n, 33)}
        d.about(*sorted(nets))
        lengths.append(sum(math.dist((x1, y1), (x2, y2)) for layer, x1, y1, x2, y2, _ in d.board.tracks
                           if any(d.copper(n, layer).intersects(Point((x1 + x2) / 2, (y1 + y2) / 2)) for n in nets)))
    pair = pair_along(d, lim["neck_mm"])
    if not pair or not pair["ohms"]:  # a very short route may be all ends
        whole = pair_along(d)
        pair = whole if not pair or whole and whole["ohms"] else pair
    straight = nearest([p for p in d.pads if p["ref"] == d.usb], [p for p in d.pads if p["ref"] == host])
    ways = [way_to(d, name, host) for name in contacts(d)]
    found = f"{lengths[0]:.0f} mm of D+ and {lengths[1]:.0f} mm of D- track in all, branches included"
    if all(ways):
        found = f"from the connector to {host}, D+ is {ways[0]:.0f} mm and D- is {ways[1]:.0f} mm along the tracks, without branches; {found}"
    if pair:
        mark_stretches(d, [(fault or (None if lim["min_ohm"] <= z <= lim["max_ohm"] else f"outside {lim['min_ohm']} to {lim['max_ohm']} ohm"), z, *place)
                           for fault, z, *place in pair["samples"]])
        found += f"; away from its pads, D+ is {pair['mm']:.0f} mm long and beside D- for {pair['beside'] / pair['mm']:.0%} of that"
    if pair and pair["ohms"]:
        inside = sum(w for z, w in pair["ohms"] if lim["min_ohm"] <= z <= lim["max_ohm"]) / pair["beside"]
        found += (f", at {pair['middle']:.0f} ohm (middle value, by field solution with solder mask and side ground)"
                  f", {inside:.0%} of it within {lim['min_ohm']} to {lim['max_ohm']} ohm, with {pair['bare']:.1f} mm of that over no ground")
    return ("no", f"{found}; the connector is {straight:.0f} mm away") if straight > lim["max_mm"] else (LEFT, f"{found}: judge its length matching, spacing, vias and ground")


def two_supplies(d, _):
    source = connector_nets(d, "A4", "A9", "B4", "B9") - {"", d.ground}
    given = d.roles.get("power_input")
    if not given or given not in d.of:
        return "no", "no external 5 V input"
    external = set(d.of[given].values()) - {"", d.ground}

    def spread(nets):
        found = set(nets)
        while more := {o for n in found for _, o in d.across(n, "R L FB F") if o != d.ground} - found:
            found |= more
        return found
    if spread(source) & spread(external):
        return "no", "the two inputs are joined with nothing to block current flowing back"
    parts = [sorted({r for n in spread(nets) for r in d.ends(n) if d.kind(r) in ("D", "Q", "U", "IC")}) for nets in (source, external)]
    return LEFT, f"USB 5 V goes to {', '.join(parts[0])}; the external input to {', '.join(parts[1])}: does each block current flowing back?"


THROUGH = [(r"USBLC6-2", (("1", "6"), ("3", "4")))]  # ESD parts that D+ and D- can go in and out of, for a Design's through
POLAR = re.compile(r"electrolytic|tantal|alumin|(?<!non-)(?<!non)polari[sz]ed|\bCP_|\bradial", re.IGNORECASE)  # their own resistance damps them
CERAMIC = re.compile(r"ceramic|MLCC|X[5678][RST]|C0G|NP0|(?<!\d)(?:01005|0201|0402|0603|0805|1206|1210|1812|2220)(?!\d)", re.IGNORECASE)


def bulk(d, lim):
    """Capacitance that damps the ringing of the cable's inductance when USB is plugged in."""
    start = connector_nets(d, "A4", "A9", "B4", "B9") - {"", d.ground}
    # Another input's capacitors are behind its own diode, so USB never charges them.
    rails, queue = set(), list(start)
    others = set(d.of.get(d.roles.get("power_input"), {}).values()) - start
    while queue:
        if (net := queue.pop()) in rails | others | {"", d.ground}:
            continue
        rails.add(net)
        d.about(net)
        queue += [o for r in d.ends(net) if d.fitted(r) and d.kind(r) in ("D", "Q", "F", "FB", "L") and len(d.of[r]) in (2, 3) for o in d.of[r].values()]

    def small(net):
        """Where resistors that can damp a capacitor lead from a net."""
        return {o for r, o in d.across(net, "R") if lim["min_ohm"] <= (d.value(r) or 0) <= lim["max_ohm"]}
    direct = {r for n in rails for r in d.caps(n)}
    in_series = {r for n in rails for o in small(n) - rails - {d.ground} for r in d.caps(o)}
    in_series |= {r for n in rails for r, o in d.across(n, "C") if o not in rails and d.ground in small(o)}
    if unread := sorted(r for r in direct | in_series if d.value(r) is None):
        return LEFT, f"no value could be read for {', '.join(unread)} on the USB 5 V"
    polar = {r for r in direct if POLAR.search(d.text(r))}
    uf = {r: d.value(r) * 1e6 for r in direct | in_series}
    if unclear := sorted(r for r in direct - polar if uf[r] >= lim["min_uf"] and not CERAMIC.search(d.text(r))):
        return LEFT, f"is {', '.join(unclear)} on the USB 5 V ceramic or electrolytic?"
    damped, bare = (sum(uf[r] for r in refs) for refs in (polar | in_series, direct - polar))
    found = f"{damped + bare:.3g} uF on the USB 5 V: {damped:.3g} uF damped ({', '.join(sorted(polar | in_series)) or 'none'}) and {bare:.3g} uF of plain ceramic"
    if damped + bare < lim["min_uf"]:
        known = {d.mcu, d.wifi, d.usb}
        beyond = sorted({r for n in rails for r in d.ends(n) if d.kind(r) in ("U", "IC", "Q") and r not in known and not re.search(r"ESD|TVS|USBLC", d.text(r), re.IGNORECASE)
                         and any(o not in rails | {"", d.ground} and (d.volts(o) or 5) > 4 for o in d.of[r].values())})
        return (LEFT, f"{found}. {', '.join(beyond)} may pass the 5 V on: what is behind it?") if beyond else ("no", found)
    if damped >= max(bare, lim["min_uf"]):
        return "yes", found
    if own := {d.net("VBUS")} & {n for rail in rails for n in line_to_usb(d, rail, lim["max_ohm"])} - {"", d.ground}:
        if (rated := d.chip.get("vbus_max", math.inf)) < lim["survive_v"]:
            return "partial", f"{found}. The {d.chip_name}'s VBUS pin, on {own.pop()}, is only rated for {rated} V"
    loads = sorted(r for r in {r for n in rails for r in d.ends(n)} if d.fitted(r) and d.kind(r) not in ("R", "J") and r != d.usb)
    return LEFT, f"{found}. Is everything on it rated for {lim['survive_v']} V or more: {', '.join(loads)}?"


CHECKS = {"usb_data": data, "usbc_cc": cc, "usb_protection": protection, "usb_routing": routing, "two_supplies": two_supplies, "usb_bulk": bulk}
