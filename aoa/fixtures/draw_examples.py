# /// script
# requires-python = ">=3.11"
# dependencies = ["gerbonara==1.6.3", "shapely==2.1.2", "matplotlib"]
# ///
"""Draws the pass and fail examples in aoa/scoring/examples, from made-up boards that the real checks then judge.

    uv run aoa/fixtures/draw_examples.py

A picture whose check a reviewer answers is marked so, and its answers are ours, by the rule.
"""

import copy
import sys
from pathlib import Path

from shapely.geometry import LineString, Point, box

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "scoring" / "examples"
sys.path[:0] = [str(HERE.parent / "scoring"), str(HERE)]

import check_design  # noqa: E402
import review_board  # noqa: E402
from pcb_checks.copper import polygons  # noqa: E402

INK, SOFT, SUPPLY, GROUND, OTHER, POUR = "#191919", "#666666", "#257de0", "#f47230", "#6a4ce2", "#fcebe1"
ANSWERS = {"yes": ("✓ yes", "#006c10"), "partial": ("◐ partial", "#8a5a00"), "no": ("✗ no", "#b3261e")}
LIMITS = {i["id"]: i.get("limits", {}) for k in check_design.KINDS for i in check_design.load(check_design.HERE / f"checklist-{k}.json")["items"]}


# ---- decoupling: a chip with two supply pins, and a capacitor for each ----

def supply_board(out=1.5, shared=False, ground_via=0.7, joined=True, plane=False, at_pin=False, pin_vias=False, cap_vias=False):
    """Power comes along a track from the regulator above, or through a plane on the third layer."""
    s = review_board.Spec()
    s.array = {"stackup": review_board.STACK}
    s.add("U9", "any chip", {"1": ("VDD", 3.0, 1.5), "2": ("VDD", 3.0, -1.5), "3": ("GND", 0, 0), "4": ("", -3.0, 1.5), "5": ("", -3.0, -1.5)})
    x = 3.0 + out
    for ref, y in (("C101", 1.5), ("C102", -1.5)):
        s.two(ref, "100nF", "VDD", "GND", x, y, 1.0)
        s.no_ground.append(("top", box(3.0, y - 0.75, x + 0.55, y + 0.75)))
        if joined:
            s.lines.append(("VDD", 3.0, y, x, y, 0.2, "top"))
        if pin_vias:
            s.lines.append(("VDD", 3.0, y, 3.7 if not joined else 2.2, y, 0.2, "top"))
            s.power_vias.append(("VDD", 3.7 if not joined else 2.2, y))
        if cap_vias:
            s.lines.append(("VDD", x, y, x, y - 0.7, 0.2, "top"))
            s.power_vias.append(("VDD", x, y - 0.7))
        if not shared:
            s.vias.append((x + 1.0 + ground_via, y))
    if shared:
        s.vias.append((x + 1.0 + ground_via, 0))
    if plane:
        s.planes.append(("VDD", "inner2", box(-6, -5, 14, 8)))
        s.add("U8", "regulator", {"1": ("VDD", 0, 6)})
        s.lines.append(("VDD", 0, 6, 1, 6, 0.2, "top"))
        s.power_vias.append(("VDD", 0, 6))
    else:
        along = 2.2 if at_pin else x
        s.add("U8", "regulator", {"1": ("VDD", along, 6)})
        s.lines.append(("VDD", along, 6, along, -1.5, 0.2, "top"))
        s.no_ground.append(("top", box(along - 0.35, -1.5, along + 0.35, 6.5)))
        if at_pin:
            s.lines += [("VDD", along, y, 3.0, y, 0.2, "top") for y in (1.5, -1.5)]
    return s


def judge_supply(s):
    return check_design.judge_decoupling(s.design(), "U9", {}, [("1",), ("2",)], LIMITS["capacitor_placement"] | {"pins": 2, "direct_pins": 2})[0]


def judge(item):
    return lambda s: check_design.CHECKS[item](s.design(), LIMITS[item])[0]


def edited(*edits):
    s = copy.deepcopy(review_board.good())
    for edit in edits:
        edit(s)
    return s


def usb(gap=0.15, spread=0.0, slot=False, short=False):
    """D+ and D- from a connector on the left to the chip on the right."""
    s = review_board.Spec()
    s.array = {"stackup": review_board.STACK}
    end = 9 if short else 32
    for net, side in (("USB_P", 1), ("USB_N", -1)):
        y, wide = side * (0.1 + gap / 2), side * (0.1 + gap / 2 + spread)
        s.add(f"J{net}", "ends", {"1": (net, 0, side * 0.8), "2": (net, end, side * 0.6), "3": ("", 0, 0)})
        s.lines += [(net, 0, side * 0.8, 1.5, wide, 0.2, "top"), (net, 1.5, wide, end - 1.5, wide if spread else y, 0.2, "top"), (net, end - 1.5, wide if spread else y, end, side * 0.6, 0.2, "top")]
    if slot:
        s.no_ground += [("inner1", box(14, -4, 16, 4))]
    return s


def antenna(inside=0.0, below=False, beside=False):
    """An ESP32-C3 module at the board's top edge. Only drawn, never judged."""
    return {"inside": inside, "below": below, "beside": beside}


RF, XTAL, MATCH, VNA = (7.6, -2.6, 19.4, 5), (2.4, 2.45, 12.2, 6.0), (1.7, 0.4, 5.6, 2.5), (16.5, -1.6, 29.5, 4.8)
rb = review_board


def matching(*edits):
    """Without the capacitor beside it, which would be drawn over it."""
    return edited(rb.remove("C4"), lambda s: setattr(s, "lines", [n for n in s.lines if not (n[0] == "DECR" and n[2] == rb.place("G31")[1])]), *edits)


def links(x=21, *edits):
    """The VNA's link is this far along, joined to the line by a track."""
    return edited(rb.move("R21", x - 21, 0), rb.line("COMMON", x, rb.ANT_Y, x, rb.ANT_Y + 1, rb.WIDTH, "top"), *edits)


PICTURES = {
    "decoupling": ("Decoupling capacitors", "capacitor_placement", judge_supply, (-1.0, -3.1, 11.8, 3.1), [
        ("Short tracks, a ground via each", "Power comes along the track from above", supply_board()),
        ("Power reaches the pin first", "The order is not scored", supply_board(at_pin=True)),
        ("Power plane below, a power via each", "The pale blue area is the plane", supply_board(plane=True, cap_vias=True)),
        ("Two capacitors share a ground via", "", supply_board(shared=True)),
        ("Ground via 3.2 mm away", "Over the 3 mm limit", supply_board(ground_via=3.2)),
        ("Joined only through the power plane", "No track from pin to capacitor", supply_board(out=2.4, joined=False, plane=True, pin_vias=True, cap_vias=True)),
        ("Power plane, vias only at the pins", "The capacitors have none of their own", supply_board(plane=True, pin_vias=True)),
        ("Power plane, no power vias at all", "Nothing joins the pins to power", supply_board(plane=True)),
        ("Capacitors 6 mm away", "Over the 3.5 mm limit", supply_board(out=6.0))]),
    "crystal": ("32 MHz crystal", "hfxo_layout", judge("hfxo_layout"), XTAL, [
        ("Close, with nothing beneath", "Tracks of similar length, on one layer", edited()),
        ("A signal crosses on the next layer", "", edited(rb.line("CTL1", 4.0, 3.6, 9.0, 3.6, 0.15, "inner1"))),
        ("A stub on one track", "Uneven tracks give uneven capacitance", rb.faulty("a stub on one crystal track")),
        ("Crystal 7 mm away", "Over the 5 mm limit", edited(rb.no_line("XC1"), rb.no_line("XC2"), rb.move("X1", 4.5, 0), rb.line("XC1", *rb.place(rb.AQFN["XC1"]), 9.7, 3.0, 0.12, "top"), rb.line("XC2", *rb.place(rb.AQFN["XC2"]), 9.7, 4.2, 0.12, "top"))),
        ("7 mm away and crossed", "", edited(rb.no_line("XC1"), rb.no_line("XC2"), rb.move("X1", 4.5, 0), rb.line("XC1", *rb.place(rb.AQFN["XC1"]), 9.7, 3.0, 0.12, "top"), rb.line("XC2", *rb.place(rb.AQFN["XC2"]), 9.7, 4.2, 0.12, "top"), rb.line("CTL1", 8.5, 3.6, 12.0, 3.6, 0.15, "inner1")))]),
    "rf-path": ("Under the RF line", "rf_clear_below", judge("rf_clear_below"), RF, [
        ("Unbroken ground beneath", "", edited()),
        ("Tracks beyond the ground", "On the bottom layer: the ground shields them", rb.variant("tracks beyond the RF line's ground")),
        ("A track between the line and its ground", "On the second layer", rb.faulty("track between the RF line and its ground")),
        ("A slot in the ground", "Cut through every layer", rb.faulty("slot in the ground under the RF line"))]),
    "matching-ground": ("First matching capacitor's ground", "rf_match_ground", judge("rf_match_ground"), MATCH, [
        ("Joins J31 and nothing else", "J31 joins the pad under the chip", matching()),
        ("Also has its own via", "", matching(rb.own_via)),
        ("Doesn't join J31", "", matching(rb.unjoined))]),
    "vna-link": ("Choosing the radio or the VNA", "vna_link", judge("vna_link"), VNA, [
        ("The two links are side by side", "Dashed: the empty place", links()),
        ("The other link is 6 mm along", "It leaves a stub on the line", links(27)),
        ("Both links fitted", "The VNA and radio load each other", links(21, rb.fit("R21")))]),
    "usb-pair": ("USB data pair", "usb_routing", ["yes", "partial", "partial", "no"], (-1, -3.2, 33, 3.2), [
        ("Side by side, 90 ohm", "The ends may spread", usb()),
        ("Crosses a gap in the ground", "", usb(slot=True)),
        ("Tracks 1.5 mm apart for 9 mm", "Short enough to matter little", usb(spread=0.65, short=True)),
        ("Tracks 1.5 mm apart for 32 mm", "", usb(spread=0.65))]),
    "wifi-antenna": ("ESP32-C3 module's antenna", "wifi_antenna", ["yes", "yes", "partial", "no"], (-13, -14, 13, 9), [
        ("Antenna past the board's edge", "", antenna(inside=-6)),
        ("At the edge, keep-out area clear", "Dashed: the datasheet's keep-out area", antenna()),
        ("At the edge, copper in the keep-out area", "None directly below the antenna", antenna(beside=True)),
        ("Copper below the antenna", "", antenna(below=True))]),
}


# ---- drawing ----

def colour(net):
    return GROUND if net == "GND" else OTHER if net.startswith("CTL") else SUPPLY


def fill(ax, shape, **style):
    from matplotlib.patches import PathPatch
    from matplotlib.path import Path as Outline
    for p in polygons(shape):
        rings = [p.exterior, *p.interiors]
        ax.add_patch(PathPatch(Outline.make_compound_path(*[Outline(list(r.coords), closed=True) for r in rings]), **style))


def draw_board(ax, s, view):
    d = s.design()
    window = box(*view)
    power = "U9" in s.parts  # elsewhere the power plane is beside the point
    for net, layer, shape in s.planes if power else ():
        fill(ax, shape.intersection(window), fc="#dbe9fb", ec="none", zorder=0)
    fill(ax, d.copper("GND", "top").intersection(window), fc=POUR, ec="none", alpha=0.75, zorder=1)
    for layer, shape in s.no_ground:
        if layer == "inner1" and shape.area > 5:
            fill(ax, shape.intersection(window), fc="white", ec=INK, hatch="////", lw=0.8, zorder=1.5)
    for net, x1, y1, x2, y2, width, layer in s.lines:
        part = LineString([(x1, y1), (x2, y2)]).buffer(max(width, (view[2] - view[0]) / 110) / 2, cap_style="flat").intersection(window)
        if layer == "top":
            fill(ax, part, fc=colour(net), ec="none", zorder=3)
        else:
            fill(ax, part, fc="white", ec=colour(net), lw=1.2, ls=(0, (3, 1.5)), zorder=2)
    if s.join_j31 and "C1" in s.parts:
        a, b = rb.place("J31"), s.parts["C1"][2]["2"][1:]
        fill(ax, LineString([a, b]).buffer(0.06).union(LineString([a, (2.2, a[1])]).buffer(0.06)).intersection(window), fc=GROUND, ec="none", zorder=3)
    size = (view[2] - view[0]) / 60
    for ref, (value, _, pins) in s.parts.items():
        spots = [(net, x, y) for net, x, y in pins.values() if window.contains(Point(x, y))]
        if len(pins) == 2 and len(spots) == 2 or ref == "X1" and spots:
            pad = min(0.28, max(0.12, 0.3 * max(abs(spots[0][1] - spots[1][1]), abs(spots[0][2] - spots[1][2]))))
            xs, ys = [p[1] for p in spots], [p[2] for p in spots]
            body = box(min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad)
            empty = ref in s.empty
            fill(ax, body, fc="none" if empty else "white", ec=SOFT if empty else INK, ls="--" if empty else "-", lw=1, zorder=4)
            for net, x, y in spots:
                fill(ax, box(x - pad, y - pad, x + pad, y + pad), fc=colour(net), ec=INK, lw=0.6, alpha=0.45 if empty else 1, zorder=5)
            if ref in NAMES:
                x0, y0, x1, y1 = body.bounds
                name, side = NAMES[ref]
                if side == "right":
                    ax.text(x1 + size, (y0 + y1) / 2, name, ha="left", va="center", fontsize=8, color=INK, zorder=8)
                elif side == "inside":
                    ax.text((x0 + x1) / 2, (y0 + y1) / 2, name, ha="center", va="center", fontsize=8, color=INK, zorder=8)
                else:
                    ax.text((x0 + x1) / 2, y0 - size if side == "below" else y1 + size, name, ha="center", va="top" if side == "below" else "bottom", fontsize=8, color=INK, zorder=8)
        elif ref[0] == "U" and spots:
            for net, x, y in spots:
                if ref != "U9" and net and not (abs(x) < 0.5 and abs(y) < 0.5):
                    fill(ax, box(x - 0.09, y - 0.07, x + 0.09, y + 0.07), fc=colour(net), ec=INK, lw=0.4, zorder=5)
                elif ref == "U9" and net == "VDD":
                    fill(ax, box(x - 0.35, y - 0.16, x + 0.25, y + 0.16), fc=SUPPLY, ec=INK, lw=0.6, zorder=5)
        elif spots:
            for net, x, y in (p for p in spots if p[0]):
                fill(ax, Point(x, y).buffer(size * 0.8), fc=colour(net), ec=INK, lw=0.6, zorder=5)
    if "U1" in s.parts or "U9" in s.parts:
        body = box(-3.2, -3.2, 3.2, 3.2)
        ax.add_patch(plt_rect(body.intersection(window).bounds, fc="#e4e4e4", ec=INK, lw=1, alpha=0.55, zorder=2.5))
        x0, y0, x1, y1 = body.intersection(window).bounds
        if x1 - x0 > 1.2:
            ax.text(x0 + 0.15 * (x1 - x0), (y0 + y1) / 2, "chip", rotation=90, ha="center", va="center", fontsize=8.5, color=SOFT, zorder=6)
    small = 0.12 if view[2] - view[0] < 6 else 0.24 if view[2] - view[0] < 20 else 0.4
    for net, x, y in [*(("GND", *v) for v in s.vias), *(s.power_vias if power else ())]:
        if window.buffer(-small).contains(Point(x, y)):
            fill(ax, Point(x, y).buffer(small), fc=colour(net), ec=INK, lw=0.7, zorder=7)
            fill(ax, Point(x, y).buffer(small * 0.4), fc="white", ec=INK, lw=0.4, zorder=7.1)


NAMES = {"C1": ("first capacitor", "right"), "X1": ("crystal", "inside"), "R20": ("to radio", "below"), "R21": ("to VNA", "right")}


def plt_rect(bounds, **style):
    from matplotlib.patches import Rectangle
    x0, y0, x1, y1 = bounds
    return Rectangle((x0, y0), x1 - x0, y1 - y0, **style)


def draw_antenna(ax, how, view):
    """The board ends at y = 0, less how far inside it the module sits. Up is off the board."""
    edge, bottom = how["inside"], view[1]
    ax.add_patch(plt_rect((-12, bottom, 12, edge), fc="#dfeadf", ec=INK, lw=1.2, zorder=0))
    pours = [box(-12, bottom + 0.4, 12, -6.5)]
    if how["beside"]:
        pours += [box(-11.6, -6.5, -7.5, edge - 0.5)]
    if how["below"]:
        pours = [box(-11.6, bottom + 0.4, 11.6, edge - 0.5)]
    for pour in pours:
        fill(ax, pour.intersection(box(-11.6, bottom + 0.4, 11.6, 9)), fc="#f7c3a4", ec="none", zorder=1)
    ax.add_patch(plt_rect((-11.4, -6.2, 11.4, 5.5), fc="none", ec=SOFT, ls="--", lw=1, zorder=3))
    ax.add_patch(plt_rect((-6.6, -13, 6.6, 0), fc="none" if how["below"] else "white", ec=INK, lw=1.2, alpha=1, zorder=2))
    xs = [-5.5, -5.5, -3.5, -3.5, -1.5, -1.5, 0.5, 0.5, 2.5, 2.5, 4.5, 4.5]
    ax.plot(xs, [-5.2, -1, -1, -4.2, -4.2, -1, -1, -4.2, -4.2, -1, -1, -4.2], color=SUPPLY, lw=2, zorder=4)
    ax.add_patch(plt_rect((-5.8, -12.4, 5.8, -6.2), fc="#d0d0d0", ec=SOFT, lw=0.8, zorder=4))
    ax.text(0, -9.3, "module", ha="center", va="center", fontsize=8.5, color=SOFT, zorder=5)
    ax.text(-11.1, edge + 0.4, "board edge", fontsize=7.5, color=SOFT, va="bottom", zorder=5)


NOTES = {"decoupling": "Blue: supply. Orange: ground. Circles: vias. The limits are for a four-layer embedded board.",
         "crystal": "Blue: the crystal's tracks. Purple, dashed: another signal on the layer below.",
         "rf-path": "Blue: the RF line on top. Purple, dashed: another signal on a lower layer. Hatched: no ground.",
         "matching-ground": "Blue: the antenna signal. Orange: ground. Circles: vias.",
         "vna-link": "Blue: the RF line. The antenna switch is to the right, the radio to the left and the VNA above.",
         "usb-pair": "Blue: D+ and D-. Hatched: no ground on the layer below. Reviewers answer this one.",
         "wifi-antenna": "Blue: the antenna. Orange: copper on any layer. Reviewers answer this one."}


def answers(name):
    judged, panels = PICTURES[name][2], PICTURES[name][4]
    return judged if isinstance(judged, list) else [judged(board) for *_, board in panels]


def draw(name):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9.5, "text.color": INK, "hatch.linewidth": 0.6})
    title, item, _, view, panels = PICTURES[name]
    wide, tall = view[2] - view[0], view[3] - view[1]
    across, rows = 4.1, (len(panels) + 1) // 2
    each = across * tall / wide + 0.95
    height = rows * each + 0.75
    figure = plt.figure(figsize=(2 * across + 0.6, height), dpi=130)
    figure.text(0.2 / (2 * across + 0.6), 1 - 0.3 / height, f"{title} ({item})", fontsize=13, fontweight="bold", va="center")
    figure.text(0.2 / (2 * across + 0.6), 1 - 0.56 / height, NOTES[name], fontsize=8.6, color=SOFT, va="center")
    given = answers(name)
    for i, ((label, note, board), answer) in enumerate(zip(panels, given)):
        left, top = 0.2 + (i % 2) * (across + 0.2), height - 0.75 - (i // 2) * each
        ax = figure.add_axes((left / (2 * across + 0.6), (top - each + 0.1) / height, across / (2 * across + 0.6), across * tall / wide / height))
        ax.set_xlim(view[0], view[2])
        ax.set_ylim(view[1], view[3])
        ax.set_xticks([])
        ax.set_yticks([])
        for side in ax.spines.values():
            side.set_color("#d0d0d0")
        (draw_antenna if isinstance(board, dict) else draw_board)(ax, board, view)
        x = left / (2 * across + 0.6)
        figure.text(x, (top - 0.17) / height, ANSWERS[answer][0], color=ANSWERS[answer][1], fontweight="bold", fontsize=10.5, va="center")
        figure.text(x, (top - 0.42) / height, label, fontweight="bold", va="center", fontsize=9.5)
        figure.text(x, (top - 0.63) / height, note, color=SOFT, fontsize=8.4, va="center")
    return figure, [(label, answer) for (label, *_), answer in zip(panels, given)]


def main():
    OUT.mkdir(exist_ok=True)
    for name in PICTURES:
        figure, found = draw(name)
        figure.savefig(OUT / f"{name}.png", metadata={"Software": None})
        print(name, *(f"\n  {answer:8}{label}" for label, answer in found))


if __name__ == "__main__":
    main()
