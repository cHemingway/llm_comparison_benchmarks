"""Nordic's nRF52 and nRF53 radio chips: supplies, DC/DC converters and the antenna's matching network."""

import re

from shapely.geometry import LineString, MultiPoint, Point
from shapely.ops import unary_union

from . import crystal, mcu, usb
from .checklist import LEFT
from .decoupling import judge_decoupling
from .design import Design
from .layout import nearest
from .lines import judge_line, tracks_of
from .parts import NRF_PINS

# What the checks need to know about each chip. To cover another one, add Nordic's reference circuit here and its
# pins to NRF_PINS in parts.py.
#   dec: internal supply pins that share a net, and the capacitors that net needs
#   dcdc: each DC/DC output, the net its inductor leads to and the inductance
#   match: matching parts from ANT outwards, a C to ground or an L in series, with limits in pF or nH. None uses the checklist's.
#   usb_needed: the brief asks for this chip's USB, so leaving it unused is a fault
#   limits: replaces the checklist's numbers, which are for the nRF5340
CHIPS = {
    "nRF5340": {
        **NRF_PINS["nRF5340"], "match_ground": "J31",
        "dec": [(("DECN",), [100e-9]), (("DECA",), [1e-6]), (("DECD",), [1e-6]), (("DECR", "DECRF"), [1e-6, 2.2e-9]), (("DECUSB",), [4.7e-6])],
        "optional": (), "dcdc": {"DCC": ("DECR", 10e-6), "DCCD": ("DECD", 10e-6), "DCCH": ("VDD", 10e-6)},
        "crystal_capacitors_inside": True, "usb_needed": True, "match": None, "limits": {},
    },
    # nRF52833 product specification: QDAA circuit configurations 3, 5 and 6. The published parts list
    # doesn't say which net each capacitor is on, so that and the order of the matching parts are our reading of it.
    "nRF52833": {
        **NRF_PINS["nRF52833"], "match_ground": None,
        "dec": [(("DEC1",), [100e-9]), (("DEC3",), [100e-12]), (("DEC4", "DEC6"), [1e-6]), (("DEC5",), [820e-12]), (("DECUSB",), [4.7e-6])],
        "optional": ("DEC5",),  # not connected from build code Bxx
        "dcdc": {"DCC": ("DEC4", 10e-6)}, "crystal_capacitors_inside": False, "usb_needed": False,
        "match": [("C", 0.9, 1.1), ("L", 4.2, 5.2), ("C", 1.1, 1.3), ("L", 2.0, 2.4)],
        "limits": {"vdd_capacitors": {"yes_100nf": 2, "yes_1uf": 2, "partial_count": 2}, "capacitor_placement": {"pins": 4, "direct_pins": 2},
                   "die_pad_vias": {"yes": 9, "partial": 5}, "lfxo": {"load_pf": 12.5, "kohm": 100}},
    },
}


def supply_mode(d, lim):
    rail, high = d.vdd(), d.net("VDDH")
    loose = [p for p in d.chip["vdd"] if d.of[d.mcu].get(p, "") != rail or not rail]
    if loose or not high:
        return "no", f"not on the VDD rail: {', '.join(loose) or 'none'}; VDDH is on {high or 'nothing'}"
    if d.board and (cut := [p for net in {rail, high} for p in d.severed(net, [(d.mcu, p) for p in (*d.chip["vdd"], d.chip["pins"]["VDDH"])])]):
        return "no", f"the copper doesn't join {', '.join(cut)} to its supply"
    volts = d.volts(high)
    if volts is None:
        return LEFT, f"all VDD pins are joined, but the voltage of {high} can't be read from its name"
    if high == rail:
        return "yes" if 1.7 <= volts <= 3.6 else "no", f"normal voltage mode, VDD and VDDH on {rail}, {volts} V"
    if not 2.5 <= volts <= 5.5:
        return "no", f"VDDH is on {high}, {volts} V"
    chips = {r for n in d.fed(rail) for r in d.ends(n, d.mcu) if d.kind(r) in ("U", "IC", "Q", "D")}
    if chips:
        return LEFT, f"high voltage mode: does {', '.join(sorted(chips))} supply {rail} or only use it?"
    found = f"high voltage mode, VDDH on {high}, {volts} V, nothing else drives {rail}"
    # The chip makes VDD from VDDH, at 1.8 to 3.3 V as firmware sets it.
    made = d.volts(rail)
    if made is not None and not 1.8 <= made <= min(3.3, volts - lim["drop_v"] + 1e-9):
        return "partial", f"{found}, but it can't make {made} V from that"
    return "yes", found


def vregh_load(d, _):
    rail = d.vdd()
    if d.net("VDDH") in ("", rail):
        return "n/a", "not in high voltage mode"
    reach = d.fed(rail)
    if d.wifi and any(d.wifi in d.ends(n) for n in reach):
        return "no", f"the ESP32-C3 is on {rail}, the {d.chip_name}'s own output"
    chips = sorted({r for n in reach for r in d.ends(n, d.mcu) if d.kind(r) in ("U", "IC")})
    return (LEFT, f"on the {d.chip_name}'s output: {', '.join(chips)}") if chips else ("yes", f"nothing else is on {rail}")


def dec_groups(d: Design) -> list[tuple]:
    """The internal supplies that this board has to decouple."""
    return [(names, needs) for names, needs in d.chip["dec"]
            if not (names == ("DECUSB",) and usb.unused(d)) and not (names[0] in d.chip["optional"] and len(d.ends(d.net(names[0]))) < 2)]


def dec_pins(d, lim):
    wrong, off, taken = [], [], {}
    supplies = {d.ground, d.vdd(), d.net("VDDH"), d.net("VBUS")}
    outputs = {d.net(n) for n in d.chip["dcdc"]}
    far = lim["tolerance_percent"] / 100
    for names, needs in dec_groups(d):
        name, nets = " and ".join(names), {d.net(n) for n in names}
        if len(nets) > 1:
            wrong.append(f"{name} aren't joined")
            continue
        net = nets.pop()
        strangers = [taken[net]] if net in taken else []
        strangers += [f"pin {p}" for p, n in d.of[d.mcu].items() if n == net and p not in {d.chip["pins"][n] for n in names}] if net else []
        strangers += [r for r in d.ends(net, d.mcu) if d.kind(r) not in ("C", "TP", "L")]
        strangers += [r for r, o in d.across(net, "L") if not outputs & {o, *(n for _, n in d.across(o, "L"))}]
        if not net or net in supplies or strangers:
            wrong.append(f"{name} is on {net or 'nothing'} with {', '.join(strangers) or 'a supply'}")
            continue
        taken[net] = name
        values = d.farads(net).values()
        if len(d.caps(net)) < len(needs):
            wrong.append(f"{name} has {len(d.caps(net))} capacitors of {len(needs)}")
        elif len(needs) == 1:
            if abs(sum(values) / needs[0] - 1) > far:
                off.append(f"{name} has {sum(values) * 1e9:g} nF, not {needs[0] * 1e9:g}")
        else:
            off += [f"{name} has no {need * 1e9:g} nF" for need in needs if not any(abs(v / need - 1) <= far for v in values)]
    return "no" if wrong else "partial" if off else "yes", "; ".join(wrong + off) or f"all {len(dec_groups(d))} internal supplies have the right capacitors"


def dcdc(d, lim):
    wrong, off, seen, unrated = [], [], [], []
    for name, (target, wanted) in d.chip["dcdc"].items():
        net, goal = d.net(name), d.vdd() if target == "VDD" else d.net(target)
        # Without its inductor an output is open.
        if not [r for r in d.ends(net, d.mcu) if d.kind(r) != "TP" and (d.fitted(r) or d.kind(r) not in ("R", "L", "C", "FB"))]:
            seen.append(f"{name} open")
            continue
        used, here = [], net
        while here != goal:  # Nordic puts two inductors in series on some chips
            step = [(r, o) for r, o in d.across(here, "L") if r not in used]
            if len(step) != 1 or {r for r in d.ends(here, d.mcu) if d.kind(r) != "TP"} - {step[0][0], *used}:
                break
            used.append(step[0][0])
            here = step[0][1]
        if here != goal or not used:
            wrong.append(f"{name} goes to {', '.join(sorted(d.ends(net, d.mcu)))}")
        elif name == "DCCH" and d.net("VDDH") == d.vdd():
            wrong.append("DCCH is used in normal voltage mode")
        else:
            good = abs(sum(d.value(r) or 0 for r in used) / wanted - 1) <= lim["tolerance_percent"] / 100
            needs = lim["high_ma"] if name == "DCCH" else lim["min_ma"]
            ratings = [float(m[1]) * (1 if m[2].lower() == "ma" else 1000) for r in used if (m := re.search(r"(\d+(?:\.\d+)?)\s*(mA|A)\b", d.text(r), re.IGNORECASE))]
            good = good and min(ratings, default=needs) >= needs
            unrated += used if len(ratings) < len(used) else []
            (seen if good else off).append(f"{name} through {', '.join(f'{r}, {d.text(r)}' for r in used)}")
    if wrong:
        return "no", "; ".join(wrong)
    if unrated and not off:
        return LEFT, "; ".join(seen) + f": connected correctly, so check that {', '.join(unrated)} can carry {lim['min_ma']} mA ({lim['high_ma']} mA on DCCH)"
    return "partial" if off else "yes", "; ".join(off + seen)


def vdd_capacitors(d, lim):
    chip = [p for p in d.pads if p["ref"] == d.mcu]
    edge = MultiPoint([(p["x"], p["y"]) for p in chip]).envelope

    def near(net):
        return {r: v for r, v in d.farads(net).items() if any(edge.distance(Point(p["x"], p["y"])) <= lim["reach_mm"] for p in d.pads if p["ref"] == r)}
    values = near(d.vdd())
    small = sum(0.08e-6 <= v < 0.5e-6 for v in values.values())
    large = [v for v in values.values() if v >= 0.8e-6]
    extra = True
    if d.net("VDDH") not in ("", d.vdd()):
        extra = sum(near(d.net("VDDH")).values()) >= 4.2e-6 and any(v >= 1.9e-6 for v in large)
    found = f"{small} x 100 nF and {len(large)} of 1 uF or more near the chip" + ("" if extra else "; the high voltage mode capacitors fall short")
    if small >= lim["yes_100nf"] and len(large) >= lim["yes_1uf"] and extra:
        return "yes", found
    count = sum(v >= lim["smallest_nf"] * 0.99e-9 for v in values.values())
    return "partial" if count >= lim["partial_count"] else "no", f"{found}, {count} capacitors in all"


def capacitor_placement(d, lim):
    pin = d.chip["pins"]
    # Joined pins that share one capacitor only need it beside one of them.
    dec = {tuple(pin[n] for n in g): " and ".join(g) for names, needs in dec_groups(d) for g in ([(n,) for n in names] if len(needs) > 1 else [names])}
    return judge_decoupling(d, d.mcu, dec, [(p,) for p in (*d.chip["vdd"], pin["VDDH"])], lim)


def usb_supply(d, lim):
    """VBUS, which Nordic wants straight from the connector through a small resistor."""
    if usb.unused(d) and not d.chip["usb_needed"]:
        return "n/a", f"the {d.chip_name}'s USB isn't used"
    net, source = d.net("VBUS"), usb.connector_nets(d, "A4", "A9", "B4", "B9") - {""}
    while more := {o for n in source for _, o in d.across(n, "FB F L") if o != d.ground} - source:
        source |= more
    total = sum(d.farads(net).values())
    if not net or net == d.ground or not total:
        return "no", f"VBUS is on {net or 'nothing'} with {total * 1e6:g} uF"
    series = [(r, o) for r, o in d.across(net, "R FB") if o in source]
    if net not in source and not series:
        return "partial" if d.volts(net) == 5.0 or d.ends(net) & {r for s in source for r in d.ends(s)} else "no", f"VBUS is on {net}, not directly from the connector"
    if d.roles.get("power_input") and source & set(d.of[d.roles["power_input"]].values()) - {d.ground}:
        return "partial", "the external input feeds the same net"
    ohms = d.value(series[0][0]) if series and net not in source else None
    good = ohms is not None and lim["min_ohm"] <= ohms <= lim["max_ohm"] and total >= 4.2e-6
    if total < lim["partial_uf"] * 0.8e-6:
        return "no", f"only {total * 1e6:g} uF on VBUS"
    return "yes" if good else "partial", f"series resistor {ohms if ohms is not None else 'missing'} ohm, {total * 1e6:g} uF at the pin"


def matching(d: Design) -> dict:
    """The matching parts from ANT outwards (None where one is missing), and the nets from ANT to the RF line."""
    kinds = [k for k, *_ in d.chip["match"] or [("C",), ("L",), ("C",)]]
    parts, nets = [], [d.net("ANT")]
    for i, kind in enumerate(kinds):
        if kind == "C":  # the last place may be empty
            parts.append(next((r for r, o in d.across(nets[-1], "C", fitted=i < len(kinds) - 1) if o == d.ground), None))
            continue
        coil, beyond = next(((r, o) for r, o in d.across(nets[-1], "L") if o not in (d.ground, *nets)), (None, None))
        parts.append(coil)
        if not coil:
            return {"parts": parts + [None] * (len(kinds) - i - 1), "kinds": kinds, "nets": nets, "complete": False}
        nets.append(beyond)
    needed = parts if d.chip["match"] else parts[:-1]
    return {"parts": parts, "kinds": kinds, "nets": nets, "complete": None not in needed}


def rf_match(d, lim):
    m = matching(d)
    listed = ", ".join(r or f"{'capacitor' if k == 'C' else 'inductor'} missing" for r, k in zip(m["parts"], m["kinds"]))
    if not m["complete"]:
        return "no", f"from ANT: {listed}"
    limits = d.chip["match"] or [("C", lim["c_min_pf"], lim["c_max_pf"]), ("L", lim["l_min_nh"], lim["l_max_nh"]), ("C", 0, lim["last_max_pf"])]
    values = [(d.value(r) or 0) * (1e12 if k == "C" else 1e9) if r and d.fitted(r) else 0 for r, k in zip(m["parts"], m["kinds"])]
    good = all(low - 1e-6 <= v <= high + 1e-6 for v, (_, low, high) in zip(values, limits))
    return "yes" if good and None not in m["parts"] else "partial", f"from ANT: {listed}, with " + ", ".join(
        f"{v:g} {'pF' if k == 'C' else 'nH'}" for v, k in zip(values, m["kinds"]))


def rf_match_ground(d, lim):
    name = d.chip["match_ground"]
    if not name:
        return "n/a", f"Nordic asks for no such pin on the {d.chip_name}"
    first = matching(d)["parts"][0]
    if not first:
        return "no", "no first capacitor"
    end, j31 = d.pad(first, d.ground), d.at[d.mcu, name]
    here = Point(end["x"], end["y"])
    piece = next((p for p in d.board.copper[end["side"]] if p.intersects(here)), None)
    if not j31 or piece is None or not piece.intersects(Point(j31[0]["x"], j31[0]["y"])) or j31[0]["net"] != d.ground:
        return "no", f"{first}'s ground doesn't join {name} on the chip's layer"
    if not piece.intersects(mcu.die_box(d).buffer(-0.2)):
        return "no", f"{name} doesn't join the die pad on the chip's layer"
    rest = piece.difference(mcu.die_box(d).buffer(0.05)).difference(Point(j31[0]["x"], j31[0]["y"]).buffer(0.3))
    local = next((p for p in getattr(rest, "geoms", [rest]) if p.intersects(here)), None)
    if local is None:
        return LEFT, f"the copper at {name} couldn't be separated"
    vias = sum(local.intersects(Point(x, y)) for x, y, _ in d.board.holes)
    return "partial" if vias or local.area > lim["local_mm2"] else "yes", f"{first} joins {name}; its local copper is {local.area:.1f} mm2 with {vias} vias"


def rf_match_layout(d, lim):
    m = matching(d)
    if not m["complete"]:
        return "no", "the matching network isn't complete"
    chip = d.at[d.mcu, d.chip["pins"]["ANT"]]
    pads, steps, at, last = [], [], chip, 0
    for ref, kind in zip(m["parts"], m["kinds"]):
        if ref:
            near = d.pad(ref, m["nets"][last])
            steps.append(nearest([near], at))
            last += kind == "L"
            at = [d.pad(ref, m["nets"][last])]
            pads += [near, *at]
    near = LineString([(p["x"], p["y"]) for p in pads]).buffer(0.5)
    vias = [1 for x, y, _ in d.board.holes for n in m["nets"] if d.copper(n, pads[0]["side"]).intersects(Point(x, y)) and near.contains(Point(x, y))]
    whole = None not in m["parts"]
    found = "steps of " + ", ".join(f"{s:.1f}" for s in steps) + f" mm, {len(vias)} vias" + ("" if whole else ", no last place")
    if vias or len({p["side"] for p in (*pads, chip[0])}) > 1:
        return "no", found
    return next((level for level in ("yes", "partial") if max(steps) <= lim[f"{level}_mm"] and (level == "partial" or whole)), "no"), found


def rf_nets(d: Design) -> list[str]:
    """The RF line: from the end of the matching network through series parts to the first switch."""
    m = matching(d)
    if not m["complete"]:
        return []
    queue = [[m["nets"][-1]]]
    while queue:
        nets = queue.pop(0)
        if d.ends(nets[-1]) & d.switches:
            return nets
        queue += [nets + [o] for _, o in d.across(nets[-1], "C R L") + d.jumps(nets[-1]) if o not in (d.ground, *nets, *m["nets"])]
    return m["nets"][-1:]


def rf_clear_below(d, _):
    if not rf_nets(d):
        return "no", "no RF line from ANT"
    nets = [*matching(d)["nets"][:-1], *rf_nets(d)]
    side = d.at[d.mcu, d.chip["pins"]["ANT"]][0]["side"]
    path = unary_union([d.copper(n, side) for n in nets])
    parts = [r for n in nets for r, o in d.across(n, "C L R", fitted=False) + d.jumps(n) if o in (*nets, d.ground)]
    path = path.union(unary_union([LineString([(p["x"], p["y"]) for p in d.pads if p["ref"] == r and p["net"] in (*nets, d.ground)]).buffer(0.2) for r in set(parts)]))
    solid, crossings, seen = None, [], []
    own = {d.board.group_at(p["x"], p["y"], p["side"]) for n in (*nets, d.ground) for p in d.on[n]}
    for layer in d.below(side):
        for (where, piece), group in zip(d.board.nodes, d.board.group):
            if where == layer and group not in own and piece.intersects(path):
                crossings.append((layer, solid is None, group))
        ground = d.solid(d.ground, layer)
        if solid is None and path.difference(ground).area <= 0.01 * path.area:
            solid = layer
            seen.append(f"unbroken ground on {layer}")
    if not solid:
        return "no", "no layer has unbroken ground under the whole path"
    between = {g: layer for layer, before, g in crossings if before}
    if between:
        return "no", f"{len(between)} other nets cross between the line and its ground, on {', '.join(sorted(set(between.values())))}"
    return "yes", f"{seen[0]}, and nothing crosses above it"


def rf_line(d, lim):
    nets = rf_nets(d)
    parts = {r for n in nets for r, _ in d.across(n, fitted=False)} | d.switches
    return judge_line(d, tracks_of(d, nets), lim, True, [p for p in d.pads if p["ref"] in parts and p["net"] in nets]) if nets else ("no", "no RF line from ANT")


def nc_pins(d, lim):
    if not d.chip["to_ground"]:
        return "n/a", f"the {d.chip_name} has no such pins"
    loose = [p for p in d.chip["to_ground"] if d.of[d.mcu].get(p) != d.ground]
    return "yes" if not loose else "partial" if len(loose) <= lim["partial_missing"] else "no", f"not on ground: {', '.join(loose) or 'none'}"


def ground_plane(d, lim):
    refs = {d.mcu, crystal.between(d, "XC1", "XC2"), *matching(d)["parts"]}
    return mcu.ground_plane(d, lim, refs | {r for names, _ in dec_groups(d) for n in (*names, "VDDH") for r in d.caps(d.net(n))})


CHECKS = {
    "supply_mode": supply_mode, "vregh_load": vregh_load, "dec_pins": dec_pins, "dcdc": dcdc, "vdd_capacitors": vdd_capacitors,
    "capacitor_placement": capacitor_placement, "usb_supply": usb_supply,
    "hfxo_crystal": lambda d, lim: crystal.fast(d, lim, "XC1", "XC2", 32), "hfxo_load": lambda d, lim: crystal.load(d, lim, "XC1", "XC2"),
    "hfxo_layout": lambda d, lim: crystal.layout(d, lim, "XC1", "XC2"), "lfxo": lambda d, lim: crystal.slow(d, lim, "XL1", "XL2"),
    "rf_match": rf_match, "rf_match_ground": rf_match_ground, "rf_match_layout": rf_match_layout, "rf_clear_below": rf_clear_below, "rf_line": rf_line,
    "die_pad_vias": mcu.die_pad_vias, "nc_pins": nc_pins, "ground_plane": ground_plane, "debug_port": mcu.debug_port,
}
