# /// script
# requires-python = ">=3.11"
# dependencies = ["gerbonara==1.6.3", "shapely==2.1.2", "matplotlib"]
# ///
"""Draws the pass and fail examples in benchmarks/aoa/scoring/examples, from made-up boards that the real checks then judge.

    uv run benchmarks/aoa/fixtures/draw_examples.py

The general ones, such as decoupling, are in tests/boards/examples.py. The RF line, matching network and VNA are here.
A picture whose check a reviewer answers is marked so, and its answers are ours, by the rule.
"""

import copy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "scoring" / "examples"
sys.path[:0] = [str(HERE.parent / "scoring"), str(HERE)]

import check_design  # noqa: E402  (puts pcb_checks on the path)
import review_board as rb  # noqa: E402
from boards import examples  # noqa: E402
from boards.examples import Picture  # noqa: E402

from pcb_checks import checklist  # noqa: E402

LIMITS = {i["id"]: i.get("limits", {}) for k in check_design.KINDS for i in checklist.load(check_design.HERE / f"checklist-{k}.json")["items"]}


def judge(item):
    return lambda s: check_design.CHECKS[item](s.design(), LIMITS[item])[0]


def edited(*edits):
    s = copy.deepcopy(rb.good())
    for edit in edits:
        edit(s)
    return s


RF, MATCH, VNA = (7.6, -2.6, 19.4, 5), (1.7, 0.4, 5.6, 2.5), (16.5, -1.6, 29.5, 4.8)


def matching(*edits):
    """Without the capacitor beside it, which would be drawn over it."""
    return edited(rb.remove("C4"), lambda s: setattr(s, "lines", [n for n in s.lines if not (n[0] == "DECR" and n[2] == rb.place("G31")[1])]), *edits)


def links(x=21, *edits):
    """The VNA's link is this far along, joined to the line by a track."""
    return edited(rb.move("R21", x - 21, 0), rb.line("COMMON", x, rb.ANT_Y, x, rb.ANT_Y + 1, rb.WIDTH, "top"), *edits)


PICTURES = {
    **examples.pictures(LIMITS, {"decoupling": "capacitor_placement", "crystal": "hfxo_layout", "usb-pair": "usb_routing", "wifi-antenna": "wifi_antenna"}),
    "rf-path": Picture("Under the RF line", "rf_clear_below", "Blue: the RF line on top. Purple, dashed: another signal on a lower layer. Hatched: no ground.",
        judge("rf_clear_below"), RF, [
        ("Unbroken ground beneath", "", edited()),
        ("Tracks beyond the ground", "On the bottom layer: the ground shields them", rb.variant("tracks beyond the RF line's ground")),
        ("A track between the line and its ground", "On the second layer", rb.faulty("track between the RF line and its ground")),
        ("A slot in the ground", "Cut through every layer", rb.faulty("slot in the ground under the RF line"))]),
    "matching-ground": Picture("First matching capacitor's ground", "rf_match_ground", "Blue: the antenna signal. Orange: ground. Circles: vias.",
        judge("rf_match_ground"), MATCH, [
        ("Joins J31 and nothing else", "J31 joins the pad under the chip", matching()),
        ("Also has its own via", "", matching(rb.own_via)),
        ("Doesn't join J31", "", matching(rb.unjoined))], {"C1": ("first capacitor", "right")}),
    "vna-link": Picture("Choosing the radio or the VNA", "vna_link", "Blue: the RF line. The antenna switch is to the right, the radio to the left and the VNA above.",
        judge("vna_link"), VNA, [
        ("The two links are side by side", "Dashed: the empty place", links()),
        ("The other link is 6 mm along", "It leaves a stub on the line", links(27)),
        ("Both links fitted", "The VNA and radio load each other", links(21, rb.fit("R21")))], {"R20": ("to radio", "below"), "R21": ("to VNA", "right")}),
}


def main():
    OUT.mkdir(exist_ok=True)
    for name, picture in PICTURES.items():
        figure, found = examples.draw(picture)
        figure.savefig(OUT / f"{name}.png", metadata={"Software": None})
        print(name, *(f"\n  {answer:8}{label}" for label, answer in found))


if __name__ == "__main__":
    main()
