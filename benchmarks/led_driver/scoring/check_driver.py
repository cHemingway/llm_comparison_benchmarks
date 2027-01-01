# /// script
# requires-python = ">=3.11,<3.15"
# dependencies = ["gerbonara==1.6.3", "shapely==2.1.2", "cadquery-ocp-novtk==8.0.1.2.0"]
# ///
"""Check that a finished driver fits the brief's outline, holes and connectors, and measure its layout for the reviewers.

    uv run benchmarks/led_driver/scoring/check_driver.py <output folder>

The script settles what the files show beyond doubt. The rest is left to reviewers, with its measurements.
"""

import argparse
import collections
import importlib.util
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOP = next(p for p in HERE.parents if (p / "pcb_checks").is_dir())
sys.path.insert(0, str(TOP))

from shapely.geometry import Point  # noqa: E402

from pcb_checks import checklist, design, layout, step  # noqa: E402
from pcb_checks.checklist import LEFT  # noqa: E402

# By path, because the task's tests/ folder also has a copy of copper.py. An exported benchmark has only the task made from the template.
FIT = next(p for p in (HERE.parent / "driver/tests/fit.py", *TOP.glob("variants/driver/*/tests/fit.py")) if p.is_file())
spec = importlib.util.spec_from_file_location("led_fit", FIT)
fit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fit)

KINDS = ("function", "design")
LIMITS = json.loads((HERE / "limits.json").read_text(encoding="utf-8"))
BOARD = (56.0, 36.0)
SCREW = 3.0  # mm from a hole's centre that has to be clear
SHOWN = 6  # measurements to list


class Driver(design.Design):
    """A board whose design.json says which parts switch the current and which nets carry it."""

    def __init__(self, pads, bom, info, board, output: Path):
        self.info, self.output, self.nets = info, output, info["nets"]
        super().__init__(pads, bom, {"switches": info["switches"]}, board, ground=self.nets["gnd"])

    def high_current(self) -> list[str]:
        return [n for n in (*(self.nets[k] for k in ("vin", "led_plus", "led_minus")), *self.nets["switch"], *self.supplies()) if n in self.on]

    def supplies(self) -> list[str]:
        """The nets that feed the switches, which can be behind a fuse, a filter or a MOSFET: those with a capacitor to ground of 1 uF or more."""
        near = {net for ref in self.switches for net in self.of[ref].values()} - {self.ground, "", *self.nets["switch"], self.nets["led_plus"], self.nets["led_minus"]}
        return sorted(n for n in near if n == self.nets["vin"] or sum(self.farads(n).values()) >= 1e-6)

    # for the reviewers
    def close_ups(self) -> list[str]:
        chips = [r for r in self.bom if self.kind(r) in ("U", "IC", "Q")]
        return sorted({*self.switches, *self.info["sense"], *self.info["inductors"], *self.info["connectors"].values(), *chips} & self.of.keys())

    def with_datasheet(self) -> list[str]:
        """Resistors only where the LED current passes through them, for their power rating and tolerance."""
        return sorted(r for r in self.bom if self.kind(r) != "R" or r in self.info["sense"])

    def extra_facts(self, folder: Path) -> str:
        from pcb_checks.review import designers_notes  # here, as only a review needs what it imports

        named = [f"- {what}: {', '.join(these) or 'none'}" for what, these in (("inductors", self.info["inductors"]), ("current sensing", self.info["sense"]))]
        named += [f"- {name} connector: {ref}" for name, ref in self.info["connectors"].items()]
        named += [f"- net {name}: {net if isinstance(net, str) else ', '.join(net)}" for name, net in self.nets.items()]
        return "\n".join(["", "# What the designer says each part and net is", "", *named, *designers_notes(self.output, folder)]) + "\n"


def board_fit(d: Driver, _) -> tuple[str, str]:
    good, why = fit.fits(d.board, layout.board_edge(d.output / "gerbers.zip", d.board))
    if below := sorted({p["ref"] for p in d.pads if p["side"] == "bottom" and d.fitted(p["ref"])}):
        return "no", f"{why}. On the bottom: {', '.join(below)}"
    if not good:
        return "no", why
    try:
        box = sorted(step.bounding_box(d.output / "assembly.step"))[1:]  # flat, so the height is the least
    except ValueError as error:
        return LEFT, f"{why}. {error}, so check whether a part hangs over the edge"
    if box[1] > max(BOARD) + 0.3 or box[0] > min(BOARD) + 0.3:
        return LEFT, f"{why}, but assembly.step measures {box[1]:.1f} x {box[0]:.1f} mm, so check whether a part hangs over the edge"
    if missing := sorted(d.bom.keys() - step.names(d.output / "assembly.step")):
        return LEFT, f"{why}, and what assembly.step shows is within {box[1]:.1f} x {box[0]:.1f} mm, but it names no {', '.join(missing)}. Check whether one of these hangs over the edge"
    return "yes", f"{why}. Everything in assembly.step is within {box[1]:.1f} x {box[0]:.1f} mm, and all parts are on the top"


def connector_pins(d: Driver, _) -> tuple[str, str]:
    if wrong := fit.pinout(d.info, d.pads):
        return "no", "; ".join(wrong)
    return LEFT, "design.json's nets are on the right pins at the right pitch. Check that the parts are the right connectors, that pin 1 is where the maker puts it, and that the nets are what they are called"


def screw_space(d: Driver, _) -> tuple[str, str]:
    four = fit.mounting(d.board)
    if not four:
        return "no", "no four mounting holes in the right places"
    ground = {d.board.group_at(p["x"], p["y"], p["side"]) for p in d.on[d.ground]}
    under = []
    for at in four:
        circle = Point(at).buffer(SCREW - 0.01)
        ring = Point(at).buffer(1.9)  # a pad of its own around the hole belongs to the screw
        for index in d.board.tree.query(circle, predicate="intersects"):
            layer, shape = d.board.nodes[index]
            if layer in ("top", "bottom") and d.board.group[index] not in ground and not ring.intersects(shape):
                under.append(f"{layer} copper {shape.distance(Point(at)):.1f} mm from the hole at {at[0]:.1f}, {at[1]:.1f}")
                d.mark("copper under the screw head", layer, at)
        under += [f"{p['ref']}.{p['pin']} beside the hole at {at[0]:.1f}, {at[1]:.1f}" for p in d.pads if d.fitted(p["ref"]) and math.dist(at, (p["x"], p["y"])) < SCREW]
    if under:
        return "no", "; ".join(under)
    return LEFT, f"no copper but ground, and no pad, within {SCREW:g} mm of a hole's centre. Check that no part's body is"


def input_loop(d: Driver, _) -> tuple[str, str]:
    """How far each input capacitor's pads are from the switches' pins on the same two nets."""
    found, supplies = [], d.supplies()
    d.about(*supplies)

    def pads(net: str, of: set[str]) -> list[dict]:
        return [p for p in d.on[net] if p["ref"] in of]

    def nearest(pad: dict, others: list[dict]) -> float:
        return min((math.dist((pad["x"], pad["y"]), (o["x"], o["y"])) for o in others), default=math.inf)
    for net in supplies:
        for ref, farads in d.farads(net).items():
            [hot, *_], [cold, *_] = pads(net, {ref}), pads(d.ground, {ref})
            far = nearest(hot, pads(net, d.switches)), nearest(cold, pads(d.ground, d.switches))
            found.append((sum(far), f"{ref} ({farads * 1e6:.3g} uF, {hot['side']}) from {net}: {far[0]:.1f} mm to a switch's {net} pad and {far[1]:.1f} mm to its {d.ground} pad"))
    return LEFT, "centre to centre: " + ("; ".join(text for _, text in sorted(found)[:SHOWN]) or f"no capacitor from {', '.join(supplies) or 'a supply'} to {d.ground}")


def switch_node(d: Driver, _) -> tuple[str, str]:
    d.about(*d.nets["switch"])
    areas = [f"{net}: " + ", ".join(f"{d.copper(net, layer).area:.0f} mm2 on {layer}" for layer in d.layers() if d.copper(net, layer).area > 0.01) for net in d.nets["switch"]]
    return LEFT, f"copper area of {'; '.join(areas)}"


def current_copper(d: Driver, _) -> tuple[str, str]:
    """The narrowest tracks on the nets that carry the current. Whether that track is in the current's path is for a reviewer."""
    nets, notes = list(dict.fromkeys(d.high_current())), []
    d.about(*nets)
    holes = [(x, y) for x, y, _ in d.board.holes]
    for net in nets:
        widths = collections.Counter()
        for layer, x1, y1, x2, y2, width in d.board.tracks:
            if d.copper(net, layer).contains(Point((x1 + x2) / 2, (y1 + y2) / 2)):
                widths[round(width, 2), layer] += math.dist((x1, y1), (x2, y2))
        drawn = ", ".join(f"{length:.0f} mm at {width:g} mm wide on {layer}" for (width, layer), length in sorted(widths.items())[:SHOWN] if length >= 0.5)
        notes.append(f"{net}: tracks {drawn or 'none'}; {sum(d.copper(net, n).area for n in d.layers()):.0f} mm2 of copper in all, {len(d.net_holes(net, holes))} plated holes")
    return LEFT, "these include outlines and hatching of filled areas, if they are drawn as lines. " + ". ".join(notes)


CHECKS = {"board_fit": board_fit, "connector_pins": connector_pins, "screw_space": screw_space, "input_loop": input_loop, "switch_node": switch_node,
          "current_copper": current_copper}


def read(output: Path) -> Driver:
    return design.read(output, lambda *files: Driver(*files, output))


def lists() -> dict[str, dict]:
    return {k: checklist.load(HERE / f"checklist-{k}.json") for k in KINDS}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("output", type=Path)
    parser.add_argument("--json", type=Path, help="write the answers here")
    args = parser.parse_args()
    results = checklist.answer(read(args.output), lists(), CHECKS)
    for kind, result in results.items():
        print(f"\n{kind}: {len(result['items'])} settled, {len(result['left'])} left for reviewers")
        for item in result["items"]:
            print(f"  {item['answer']:8}{item['id']:20}{item['evidence']}")
        for name, why in result["left"].items():
            print(f"  {'-':8}{name:20}{why}")
    if args.json:
        args.json.write_text(json.dumps(results, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
