"""What a reviewer of an RP2350 design is told: the chip's connections, and layout figures that are hard to judge from a picture."""

import collections
import math
import re
from pathlib import Path

from shapely.geometry import Point, box

from .copper import MM, GerberFile, layer_role
from .files import gerber_texts
from .layout import segments
from .rp2350 import RP2350_PINS

MAX_NEIGHBOURS = 14


def part_names(bom: list[dict]) -> dict[str, str]:
    parts = {}
    for line in bom:
        for ref in line.get("ref", "").replace(";", ",").split(","):
            parts[ref.strip()] = " ".join(v for k, v in line.items() if k in ("value", "mpn", "footprint") and v)
    return parts


def facts(design: dict, pads: list[dict], bom: list[dict]) -> str:
    mcu, parts = design["mcu"], part_names(bom)
    by_net = collections.defaultdict(list)
    for pad in pads:
        if pad["net"]:
            by_net[pad["net"]].append(pad)
    big = {net for net, items in by_net.items() if len(items) > 40}
    chip = sorted((p for p in pads if p["ref"] == mcu and p["pin"].isdigit()), key=lambda p: int(p["pin"]))
    lines = [f"# Connections of the RP2354A ({mcu})", "",
             "Distances are pad centre to pad centre in mm, straight line. Nearest parts first.", ""]
    passives, seen_pins = set(), set()
    for pad in chip:
        number = int(pad["pin"])
        if number in seen_pins or number > len(RP2350_PINS):
            continue
        seen_pins.add(number)
        others = sorted(
            ((math.dist((pad["x"], pad["y"]), (o["x"], o["y"])), o["ref"], o["pin"], o["side"])
             for o in by_net[pad["net"]] if o["ref"] != mcu))
        near = [f"{ref}.{pin} {d:.1f}{'' if side == pad['side'] else ' (' + side + ')'}" for d, ref, pin, side in others]
        passives.update(ref for d, ref, _, _ in others if d < 15 or pad["net"] not in big)
        more = f", and {len(near) - MAX_NEIGHBOURS} more" if len(near) > MAX_NEIGHBOURS else ""
        lines.append(f"- pin {number} {RP2350_PINS[number - 1]}: net `{pad['net'] or 'not connected'}`"
                     + (f" -> {', '.join(near[:MAX_NEIGHBOURS])}{more}" if near else ""))
    lines += ["", "# Parts on those nets, and what each of their pads connects to", ""]
    refs = collections.defaultdict(dict)
    for pad in pads:
        refs[pad["ref"]].setdefault(pad["pin"], pad["net"] or "-")
    usb = design.get("usb")
    second = {o["ref"] for ref in passives if len(refs[ref]) <= 4 for net in refs[ref].values() if net not in big
              for o in by_net[net]}
    for ref in sorted((passives | second | {usb}) - {mcu, None}):
        pins = refs[ref]
        shown = ", ".join(f"{pin}={net}" for pin, net in list(pins.items())[:12])
        lines.append(f"- {ref} [{parts.get(ref, 'not in BOM')}]: {shown}{' ...' if len(pins) > 12 else ''}")
    return "\n".join(lines) + "\n"


def tracks(archive: Path, board) -> dict[str, dict]:
    """For each net with a pad on it: length of drawn track, its widths and layers."""
    found = collections.defaultdict(lambda: {"length": 0.0, "widths": set(), "layers": set()})
    for name, text in gerber_texts(archive):
        if not text or (layer := layer_role(name, text)) not in board.copper:
            continue
        for item in GerberFile.from_string(text).objects:
            if type(item).__name__ not in ("Line", "Arc") or not item.polarity_dark:
                continue
            for line in segments(item):
                middle = Point((line.x1 + line.x2) / 2, (line.y1 + line.y2) / 2)
                length = math.dist((line.x1, line.y1), (line.x2, line.y2))
                group = next((board.group[i] for i in board.tree.query(middle, predicate="intersects")
                              if board.nodes[i][0] == layer), None)
                if length > 0.01 and group in board.names:
                    net = found[board.names[group]]
                    net["length"] += length
                    net["widths"].add(round(item.aperture.equivalent_width(MM), 2))
                    net["layers"].add(layer)
    return found


def measurements(design: dict, pads: list[dict], bom: list[dict], board, archive: Path) -> str:
    """Layout figures that are hard to judge from a picture."""
    mcu, usb, parts = design["mcu"], design.get("usb"), part_names(bom)
    chip = {}
    for pad in pads:
        if pad["ref"] == mcu:
            chip.setdefault(pad["pin"], pad)
    nets_of = collections.defaultdict(set)
    for pad in pads:
        if pad["net"]:
            nets_of[pad["ref"]].add(pad["net"])
    board.names = {}
    for pad in pads:
        if pad["net"] and (group := board.group_at(pad["x"], pad["y"], pad["side"])) is not None:
            board.names[group] = pad["net"]
    drawn = tracks(archive, board)

    def track(net: str) -> str:
        if net not in drawn:
            return "no drawn track"
        t = drawn[net]
        return (f"{t['length']:.1f} mm of track in all, {'/'.join(f'{w:g}' for w in sorted(t['widths']))} mm wide, "
                f"on {', '.join(sorted(t['layers']))}")

    def beyond(net: str) -> set[str]:  # the far side of a series resistor
        return {n for ref, nets in nets_of.items() if ref != mcu and len(nets) == 2 and net in nets and ref.startswith("R")
                for n in nets - {net}}

    lines = ["", "# Measured from the copper", ""]
    for name, number in (("XIN", "21"), ("XOUT", "22"), ("USB_DM", "51"), ("USB_DP", "52")):
        net = chip[number]["net"]
        lines.append(f"- {name} (`{net}`): {track(net)}")
        for after in sorted(beyond(net)):
            lines.append(f"  - after the series resistor (`{after}`): {track(after)}")
    # The crystal's load capacitors: how near its body, and whether they lie along it or stick out from it.
    xin = chip["21"]["net"]
    sides = {xin} | {n for net in {chip["22"]["net"]} for n in {net} | beyond(net)}
    crystal = next((p["ref"] for p in pads if p["net"] == xin and re.match(r"[XY]\d", p["ref"])), None)
    if crystal:
        own = [p for p in pads if p["ref"] == crystal]
        body = box(min(p["x"] for p in own), min(p["y"] for p in own), max(p["x"] for p in own), max(p["y"] for p in own))
        for ref in sorted({p["ref"] for p in pads if p["net"] in sides and re.match(r"C\d", p["ref"])}):
            ends = [p for p in pads if p["ref"] == ref]
            signal = next(p for p in ends if p["net"] in sides)
            served = min(math.dist((signal["x"], signal["y"]), (p["x"], p["y"])) for p in own if p["net"] == signal["net"])
            away = [body.distance(Point(p["x"], p["y"])) for p in ends]
            lies = "lies along the crystal" if max(away) - min(away) < 0.3 else "points away from the crystal"
            lines.append(f"- Load capacitor {ref} (`{signal['net']}`): {served:.1f} mm from the crystal pad it serves, pad centre to pad centre, and {lies}")
    supply = re.compile(r"GND|VBUS|VUSB|VCC|SHIELD|\dV", re.IGNORECASE)
    after = set().union(*(beyond(chip[n]["net"]) for n in ("51", "52")))
    for net in sorted(nets_of[usb] - after - {chip["51"]["net"], chip["52"]["net"]} if usb else ()):
        if not supply.search(net) and any(net in nets and nets & after for nets in nets_of.values()):
            lines.append(f"  - at the USB connector, after the protection part (`{net}`): {track(net)}")

    centre = chip.get("61")
    if centre:
        x, y, half = centre["x"], centre["y"], 1.7  # the QFN-60's 3.4 mm square pad
        pad = box(x - half, y - half, x + half, y + half)
        copper = next((p for (layer, p) in board.nodes if layer == centre["side"] and p.contains(Point(x + 0.8, y + 0.8))), pad)
        near = [Point(hx, hy) for hx, hy, _ in board.holes if max(abs(hx - x), abs(hy - y)) < 3.5]
        inside = [h for h in near if pad.contains(h)]
        joined = [h for h in near if not pad.contains(h) and copper.buffer(0.2).intersects(h)]
        lines.append(f"- Centre pad (61): {len(inside)} vias inside the pad, {len(joined)} more beside it under the chip, on copper joined to it")

    lines += ["", "Nearest capacitor to each supply pin, pad centre to pad centre:", ""]
    caps = [p for p in pads if re.match(r"C\d", p["ref"])]
    for number in ("1", "11", "20", "30", "38", "45", "44", "53", "54", "6", "23", "39"):
        pin = chip[number]
        choices = sorted((math.dist((pin["x"], pin["y"]), (c["x"], c["y"])), c["ref"], c) for c in caps if c["net"] == pin["net"])
        if not choices:
            lines.append(f"- pin {number} {RP2350_PINS[int(number) - 1]}: none on its net")
            continue
        distance, ref, cap = choices[0]
        a, b = Point(pin["x"], pin["y"]), Point(cap["x"], cap["y"])
        direct = any(layer == pin["side"] == cap["side"] and p.intersects(a) and p.intersects(b) for layer, p in board.nodes)
        lines.append(f"- pin {number} {RP2350_PINS[int(number) - 1]}: {ref} [{parts.get(ref, '?')}] {distance:.1f} mm, "
                     + ("joined by copper on the same layer" if direct else "joined only through vias"))
    return "\n".join(lines) + "\n"
