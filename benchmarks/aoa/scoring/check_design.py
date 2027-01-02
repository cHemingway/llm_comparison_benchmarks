# /// script
# requires-python = ">=3.11"
# dependencies = ["gerbonara==1.6.3", "shapely==2.1.2"]
# ///
"""Answer the review items that the design files can settle, without a reviewer.

    uv run benchmarks/aoa/scoring/check_design.py <output folder> [--json answers.json] [--skip wifi_link,vna_link]

Some of the checks are shared between the benchmarks, in pcb_checks, and some are specific to this board, in this file.

It reads netlist.csv, bom.csv, design.json, gerbers.zip and, if there is one, array.json. The limits come from the
checklists, so changing a number there changes both the rule that reviewers read and the check made here. An item that
needs a datasheet or a judgement is left for the reviewers, with what was measured. --skip is for boards made to another
brief: those items, or a whole checklist, are answered n/a.
"""

import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))

from pcb_checks import checklist, design, esp32c3, nordic, usb  # noqa: E402
from pcb_checks.checklist import LEFT  # noqa: E402
from pcb_checks.design import LINKS  # noqa: E402
from pcb_checks.layout import nearest  # noqa: E402
from pcb_checks.lines import judge_line, route, tracks_of  # noqa: E402
from pcb_checks.parts import logic_kind  # noqa: E402

KINDS = ("nrf5340", "system")


class Design(design.Design):
    """A receiver, with array.json's list of antennas and its stackup."""

    ROLES = (*design.Design.ROLES, "vna")
    SWITCH = "antenna switch"

    def __init__(self, pads: list[dict], bom: dict[str, dict], roles: dict, board=None, array: dict | None = None):
        self.array = array or {}
        super().__init__(pads, bom, roles, board, self.array.get("stackup"), nordic.CHIPS, through=usb.THROUGH)


def through_resistors(d: Design, net: str, avoid: set[str] = frozenset()) -> set[str]:
    """A net and those behind a resistor, or behind two in a row with no chip between them, as in a divider that lowers a line's voltage."""
    vdd = d.vdd() if d.chip else ""
    near = {o for _, o in d.across(net, "R")} - avoid - {net, d.ground}
    between = {n for n in near if n != vdd and not any(d.kind(r) in ("U", "IC") for r in d.ends(n))}
    return {net} | near | {o for n in between for _, o in d.across(n, "R")} - avoid - {d.ground, vdd}


def controls(d: Design) -> dict[str, set[str]]:
    """The nets on the antenna switches that some logic drives, with what drives them. Resistors may be in the way."""
    found = {}
    gpio = {d.of[d.mcu].get(p, "") for p in d.chip.get("gpio", ())} - {""}

    def chips(net):
        return {r for r in d.ends(net) if d.kind(r) in ("U", "IC") and r not in d.switches}

    def driven(net):
        """Only a GPIO or logic is behind its resistor, so its capacitor is a filter."""
        return not chips(net) and any(o in gpio or any(logic(d, r) for r in chips(o)) for _, o in d.across(net, "R") if o != d.ground)
    # A supply has decoupling. One without is told by its name, but only if no chip is on it, because lines get names like SW1V1.
    supplies = {d.ground, d.vdd() if d.chip else ""} | {n for n in d.on if sum(d.farads(n).values()) >= 9e-9 and not driven(n)}
    supplies |= {n for n in d.on if d.volts(n) and not driven(n) and not chips(n)}
    for net in {n for s in d.switches for n in d.of[s].values()} - supplies - {""}:
        nets = through_resistors(d, net, supplies)
        drivers = {r for n in nets for r in chips(n)}
        if drivers and not any(o for _, o in d.across(net, "C") if o != d.ground):
            found[net] = drivers
    return found


def logic(d: Design, ref: str) -> str:
    """logic_kind of a part. The ESP32-C3 counts as clocked."""
    return "clocked" if ref == d.wifi else logic_kind(d.text(ref))


def antenna_control(d, lim):
    lines = controls(d)
    if not lines:
        return "no", "no chip drives the antenna switches"
    d.about(*lines)

    def gpio_on(nets):
        nets = {m for n in nets for m in through_resistors(d, n)}
        return {p for p, n in d.of[d.mcu].items() if n in nets and p in d.chip["gpio"]}
    chips = {r for rs in lines.values() for r in rs - {d.mcu}}
    behind = {n: r for n, r in lines.items() if d.mcu not in r}
    bad = [f"{n} ({', '.join(sorted(r))})" for n, r in sorted(behind.items()) if any(logic(d, c) == "clocked" for c in r)]
    if bad:
        return "no", f"not driven by the {d.chip_name}, or through clocked logic: {', '.join(bad)}"
    unsure = sorted(c for c in chips if logic(d, c) != "plain" or not gpio_on(set(d.of[c].values()) - {d.ground, d.vdd()}))
    if unsure:
        return LEFT, f"{', '.join(f'{c} [{d.text(c)}]' for c in unsure)} is on these lines: is it logic without a clock, driven only by the {d.chip_name}?"
    gpio = gpio_on(lines) | gpio_on({n for c in chips for n in d.of[c].values()} - {d.ground, d.vdd()})
    found = f"{len(gpio)} GPIOs drive {len(lines)} control lines" + (f", some through {', '.join(sorted(chips))}" if chips else "")
    if len(gpio) <= lim["max_gpio"]:
        return "yes" if gpio else "no", found
    if chips or len(gpio) - len(d.switches) <= lim["max_gpio"]:
        return LEFT, f"{found}: do more than {lim['max_gpio']} of them change between antennas, leaving out enable pins?"
    return "no", found


def feed_lines(d, lim):
    paths = [path for a in d.array.get("antennas", []) if (path := feed_path(d, a))]
    if not paths:
        return LEFT, "array.json doesn't say where the antennas connect"
    lines, parts = [], set(d.switches)
    for path in paths:
        parts |= {*path["series"], *path["shunt"]}
        # The antenna's own copper is on the first net too, so take only the way to the first part.
        on = d.on[path["nets"][0]]
        lines += route(d, path["nets"][0], path["feed"], [p for p in on if p["ref"] in (*path["series"], *path["shunt"], *d.switches)])
    d.about(*(n for path in paths for n in path["nets"]))
    nets = {n for path in paths for n in path["nets"][1:]}
    nets |= {n for s in d.switches for n in d.of[s].values() if n and d.ends(n) <= d.switches and len(d.ends(n)) > 1}
    return judge_line(d, lines + tracks_of(d, sorted(nets)), lim, False, [p for p in d.pads if p["ref"] in parts and p["net"] != d.ground])


def feed_path(d: Design, antenna: dict) -> dict | None:
    """From the feed pad to the switch pin: the nets, series parts and parts to ground, including empty places."""
    start, end = (d.of[antenna[k][0]].get(str(antenna[k][1]), "") for k in ("feed", "switch"))
    queue = [([start], [])]
    while queue:
        nets, series = queue.pop(0)
        if nets[-1] == end and end:
            shunt = [r for n in nets for r, o in d.across(n, "C L R", fitted=False) if o == d.ground]
            return {"nets": nets, "series": series, "shunt": shunt, "feed": d.at[antenna["feed"][0], str(antenna["feed"][1])][0]}
        queue += [(nets + [o], series + [r]) for r, o in d.across(nets[-1], "C L R", fitted=False) if o not in (d.ground, *nets)]
    return None


def tuning_parts(d, lim):
    antennas = d.array.get("antennas", [])
    if not antennas:
        return LEFT, "array.json lists no antennas"
    worst, notes = 2, []
    for antenna in antennas:
        path = feed_path(d, antenna)
        parts = path["series"] + path["shunt"] if path else []
        sizes = [int(m[1]) for r in parts if (m := re.search(r"(?<!\d)(0201|0402|0603|0805|01005)(?!\d)", d.text(r)))]
        level = 0 if not parts else 2 if path["series"] and path["shunt"] and min(sizes, default=402) >= lim["smallest"] else 1
        worst = min(worst, level)
        d.about(*(path["nets"] if path else []))
        if level < 2:
            feed = d.at[antenna["feed"][0], str(antenna["feed"][1])]
            if feed:
                d.mark(f"{antenna['name']}: tuning parts {', '.join(parts) or 'missing'}", feed[0]["side"], (feed[0]["x"], feed[0]["y"]))
            notes.append(f"{antenna['name']}: {', '.join(parts) or 'none'}")
    return ("no", "partial", "yes")[worst], "; ".join(notes[:4]) or f"all {len(antennas)} have a series part and one to ground"


def unused_antennas(d, _):
    antennas = d.array.get("antennas", [])
    if not d.switches or not antennas:
        return LEFT, "design.json lists no switches, or array.json no antennas"

    def joined(net):
        """The switches on a net, or beyond one part in series with it."""
        return {r for n in {net, *(o for _, o in d.across(net, "C R L") if o != d.ground)} for r in d.ends(n)} & d.switches
    notes = []
    for ref in sorted(d.switches, key=lambda r: (len(r), r)):
        names = [a["name"] for a in antennas if a["switch"][0] == ref]
        others = {o for net in d.of[ref].values() if net not in ("", d.ground) and not d.volts(net) and net not in controls(d) for o in joined(net)} - {ref}
        notes.append(f"{ref} [{d.text(ref)}] has {', '.join(names) or 'no antennas'}" + (f" and is joined to {', '.join(sorted(others))}" if others else ""))
    return LEFT, "; ".join(notes) + ": what do the unselected ports of each do?"


def vna_link(d, lim):
    vna = d.roles.get("vna")
    if not vna or vna not in d.of:
        return "no", "no VNA connector"
    centre = next((n for n in d.of[vna].values() if n and n != d.ground), "")
    ant = d.net("ANT") if d.chip else ""
    if not ant:
        return LEFT, "the radio chip isn't in this script's table, so trace this by hand"

    def paths(start):
        queue, found = [([start], [])], []
        while queue:
            nets, parts = queue.pop(0)
            if d.ends(nets[-1]) & d.switches:
                found.append((nets, parts))
                continue
            queue += [(nets + [o], parts + [r]) for r, o in sorted({*d.across(nets[-1], "C R L", fitted=False), *d.jumps(nets[-1])}) if o not in (d.ground, ant, centre, *nets)]
        return min(found, key=lambda f: len(f[1]), default=None)
    radio, port = paths(ant), paths(centre)
    if not radio or not port:
        return "no", f"no path from the {'radio' if not radio else 'VNA connector'} to the switches"
    d.about(*radio[0], *port[0])
    for link in set(radio[1]) & set(port[1]):
        before = [nets[parts.index(link)] for nets, parts in (radio, port)]
        if d.kind(link) in LINKS and before[0] != before[1]:
            return "yes", f"{link} joins the switches to one or the other"
    own = [[r for r in a[1] if r not in b[1] and d.kind(r) in ("R", "C", "L", *LINKS)] for a, b in ((radio, port), (port, radio))]
    if not all(own):
        return "no", f"no separate link for {'the radio' if not own[0] else 'the VNA connector'}"
    if all(d.fitted(r) for side in own for r in side):
        return "no", f"both are connected: {', '.join(own[0] + own[1])} are all fitted"
    ends = [side[-1] for side in own]
    joint = set(d.of[ends[0]].values()) & set(d.of[ends[1]].values()) - {d.ground}
    if not joint:
        return LEFT, f"links {ends[0]} and {ends[1]} don't meet at one net"
    meet = [d.pad(ref, next(iter(joint))) for ref in ends]
    stub = nearest(meet[:1], meet[1:])
    if stub > lim["stub_mm"]:
        d.mark(f"a stub of {stub:.1f} mm, over {lim['stub_mm']} mm", meet[0]["side"], *((p["x"], p["y"]) for p in meet))
    return "yes" if stub <= lim["stub_mm"] else "partial", f"{ends[0]} or {ends[1]} chooses the path; the stub is {stub:.1f} mm"


def manual_select(d, _):
    kinds = ("SW", "S", "TP", *LINKS)
    lines = controls(d)
    d.about(*lines)
    rails = {d.ground, d.vdd() if d.chip else ""}

    def reach(net):
        """Also past the nRF5340's own pin, when the switch has a resistor on one side of it and the antenna switch on the other."""
        pins = {o for _, o in d.across(net, "R")} - rails
        return through_resistors(d, net) | {o for n in pins if d.mcu in d.ends(n) for _, o in d.across(n, "R")} - rails
    missing = [n for n in lines if not any(d.kind(r) in kinds or d.connector(r) for m in reach(n) for r in d.ends(m))]
    if missing or not lines:
        return "no", f"no jumper or pad on: {', '.join(sorted(missing)) or 'any control line'}"
    return LEFT, f"all {len(lines)} control lines reach a jumper or pad: can each be set high and low without a clash?"


CHECKS = {
    **nordic.CHECKS, **usb.CHECKS, **esp32c3.CHECKS, "antenna_control": antenna_control, "feed_lines": feed_lines, "tuning_parts": tuning_parts,
    "unused_antennas": unused_antennas, "vna_link": vna_link, "manual_select": manual_select,
}


# ---- running it ----

def answer(design: Design, checklists: dict[str, dict], skip: set[str] = frozenset()) -> dict[str, dict]:
    """{kind: {"items": [...], "left": {...}}}: settled answers, and measurements for what is left to reviewers."""
    def unready(kind, name):
        if kind == "nrf5340" and not design.chip:
            return f"no chip with known pins found ({', '.join(nordic.CHIPS)}), so trace this by hand"
        absent = design.wifi in design.of and not design.fitted(design.wifi)
        if name in esp32c3.CHECKS and not (design.wifi and esp32c3.module(design)) and not (name == "wifi_link" and absent):
            return "not a module whose pins this script knows"
        return None
    return checklist.answer(design, checklists, CHECKS, skip, unready)


def read(output: Path) -> Design:
    array = json.loads((output / "array.json").read_text(encoding="utf-8-sig")) if (output / "array.json").is_file() else {}
    return design.read(output, lambda *files: Design(*files, array))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("output", type=Path, help="folder with netlist.csv, bom.csv, design.json and gerbers.zip")
    parser.add_argument("--json", type=Path, help="write the answers here")
    parser.add_argument("--marks", type=Path, help="write what the checks mark on the board into this folder, as marks.json for the viewer")
    parser.add_argument("--skip", default="", help="items, or a checklist (nrf5340), that this board's brief didn't ask for")
    args = parser.parse_args()
    results = answer(read(args.output), {k: checklist.load(HERE / f"checklist-{k}.json") for k in KINDS}, set(filter(None, args.skip.split(","))))
    if args.marks:
        checklist.save_marks(args.marks, results)
    for kind, result in results.items():
        print(f"\n{kind}: {len(result['items'])} settled, {len(result['left'])} left for reviewers")
        for item in result["items"]:
            print(f"  {item['answer']:8}{item['id']:21}{item['evidence']}")
        for name, why in result["left"].items():
            print(f"  {'-':8}{name:21}{why}")
    if args.json:
        args.json.write_text(json.dumps(results, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
