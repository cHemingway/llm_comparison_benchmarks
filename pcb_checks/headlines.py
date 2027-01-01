"""A check's result beside its goal, such as "4.6–5.0 A / 4.5–5.1 A", which viewer/ shows without opening the check.

Each item of a checklist has a headline, which a new benchmark fills in when it writes the item:
    "headline": {"result": "lowest to highest LED current with the worst tolerances", "goal": "{worst_low}–{worst_high} A"}
Sum the item up in one number if you can: result says which one, and goal is what earns a yes, with the item's limits in braces as in its rule.
If several things decide an item, pick the one that decides it most often. Use null only for an item that no number can sum up, such as a pinout.

A reviewer gives the number as "value" beside its evidence, and the goal too if that depends on a part. For an item that a script answers, add
how to read the number from its evidence to SCRIPT below.
Boards that were reviewed before this have a values.json: {"<kind>": {"<item>": {"value", "goal", "evidence": <its fingerprint>}}}. An entry counts
only while the evidence that it was taken from is the one shown.
"""

import hashlib
import json
import re
from collections.abc import Callable
from pathlib import Path

VALUES = "values.json"
LONGEST = 40  # characters of a value or a goal

ASK = """Some items end with a result to give. For those, add "value" to your answer: that figure alone, in the goal's units, as short as
"4.6–5.2 A". If the goal depends on a part's datasheet, add "goal" too: what it comes to here, such as "30–50%". Leave them out if you
have no figure."""


def numbers(pattern: str, text: str) -> list[float]:
    return [float(n) for n in re.findall(pattern, text)]


def figure(pattern: str, shown: str) -> Callable[[str, dict], str | None]:
    """What the pattern's groups find, written as in shown."""
    return lambda text, _: shown.format(*found.groups()) if (found := re.search(pattern, text)) else None


def most(pattern: str, unit: str) -> Callable[[str, dict], str | None]:
    """The largest number that the pattern finds."""
    return lambda text, _: f"{max(found):g} {unit}" if (found := numbers(pattern, text)) else None


def supply_pins(text: str, limits: dict) -> str | None:
    listed = re.search(r"supply pins: ([\d., ]+) mm", text)
    found = numbers(r"[\d.]+", listed[1]) if listed else []
    return f"{sum(mm <= limits['max_mm'] for mm in found)} of {len(found)}" if found else None


def crystal_load(text: str, _: dict) -> tuple[str, str] | None:
    found = re.search(r"([\d.]+) pF each, where ([\d.]+) pF is expected \(yes within ([\d.]+) pF", text)
    return (f"{found[1]} pF", f"{found[2]} ± {found[3]} pF") if found else None


def cc_resistors(text: str, _: dict) -> str | None:
    found = re.search(r"to ground: ([\d.]+) and ([\d.]+) ohm", text)
    return f"{'/'.join(dict.fromkeys(f'{float(o) / 1000:g}' for o in found.groups()))} kΩ" if found else None


# By item, how to read the value from what a script wrote. The checks are in pcb_checks and in each benchmark's scoring folder.
SCRIPT = {
    "board_fit": figure(r"board is ([\d.]+) x ([\d.]+) mm", "{} × {} mm"),
    "capacitor_placement": most(r"furthest from its capacitor: \w+, ([\d.]+) mm", "mm"),
    "connector_mates": figure(r"each side, ([\d.]+) mm apart", "{} mm apart"),
    "crystal_circuit": crystal_load,
    "crystal_layout": most(r"is ([\d.]+) mm from the pins", "mm"),
    "decoupling_placement": supply_pins,
    "die_pad_vias": figure(r"(\d+) vias in the die pad", "{} vias"),
    "antenna_control": figure(r"(\d+) GPIOs drive", "{} GPIOs"),
    "feed_lines": figure(r"middle value ([\d.]+) ohm, ", "{} Ω"),
    "ground_plane": figure(r"close enough in (\d+)%", "{}%"),
    "hfxo_layout": most(r"is ([\d.]+) mm from the pins", "mm"),
    "rf_line": figure(r"middle value ([\d.]+) ohm, ", "{} Ω"),
    "rf_match": figure(r"with [\d.]+ pF, ([\d.]+) nH", "{} nH"),
    "rf_match_ground": figure(r"local copper is (0\.\d+|\d+)[\d.]* mm2", "{} mm²"),
    "rf_match_layout": lambda text, _: f"{max(numbers(r'[\d.]+', found[1])):g} mm" if (found := re.search(r"steps of ([\d., ]+) mm", text)) else None,
    "supply_mode": figure(r"^normal voltage mode.* ([\d.]+) V$", "{} V"),
    "usb_protection": most(r"is ([\d.]+) mm from the connector", "mm"),
    "usb_resistors": most(r"and ([\d.]+) mm from its pin", "mm"),
    "usb_supply": figure(r"series resistor ([\d.]+) ohm", "{} Ω"),
    "usbc_cc": cc_resistors,
    "vdd_capacitors": figure(r"(\d+) x 100 nF", "{}"),
    "vna_link": figure(r"stub is ([\d.]+) mm", "{} mm"),
    "wifi_capacitors": most(r"is ([\d.]+) mm", "mm"),
    "wifi_enable": figure(r"([\d.]+) ms", "{} ms"),
}


def asked(item: dict) -> str:
    """What a reviewer is told about an item's result, after its rule."""
    wanted = item.get("headline")
    return f" Result to give: {wanted['result']}. Goal: {wanted['goal']}." if wanted else ""


def given(answer: dict) -> dict[str, str]:
    """The value and goal in a reviewer's answer, without any that isn't short text."""
    found = {k: " ".join(answer[k].split()) for k in ("value", "goal") if isinstance(answer.get(k), str)}
    return {k: v for k, v in found.items() if 0 < len(v) <= LONGEST} if found.get("value") else {}


def fingerprint(evidence: str) -> str:
    return hashlib.sha256(evidence.encode()).hexdigest()[:12]


def of(rule: dict, item: dict, saved: dict | None = None) -> dict[str, str] | None:
    """An answer's value and goal, or None if it doesn't have both. saved: its entry in values.json."""
    if item["answer"] == "n/a":
        return None
    found = given(item)
    if not found and item.get("by") == "script" and item["id"] in SCRIPT:
        read = SCRIPT[item["id"]](item["evidence"], rule.get("limits", {}))
        found = {"value": read} if isinstance(read, str) else dict(zip(("value", "goal"), read or ()))
    goal = found.get("goal") or (rule.get("headline") or {}).get("goal")
    if found.get("value") and goal:
        return {"value": found["value"], "goal": goal}
    return {k: saved[k] for k in ("value", "goal")} if saved and saved["evidence"] == fingerprint(item["evidence"]) else None


def of_review(folder: Path, kind: str, answers: dict[str, dict]) -> dict[str, dict]:
    """By item, the value and goal of the answers that are shown for a board's review."""
    def read(name: str) -> dict:
        return json.loads((folder / name).read_text(encoding="utf-8")) if (folder / name).is_file() else {}

    rules, saved = {i["id"]: i for i in read(f"rules-{kind}.json").get("items", [])}, read(VALUES).get(kind, {})
    found = {name: of(rules.get(name, {}), item, saved.get(name)) for name, item in answers.items()}
    return {name: f for name, f in found.items() if f}
