"""The number that sums up each check, and its goal.

    uv run --with pytest pytest tests/test_headlines.py
"""

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT))
import report  # noqa: E402
from pcb_checks import checklist, headlines  # noqa: E402

LISTS = sorted(ROOT.glob("benchmarks/*/scoring/checklist-*.json"))
RULE = {"id": "led_current", "headline": {"result": "worst-case range", "goal": "4.5–5.1 A"}}


@pytest.mark.parametrize("path", LISTS, ids=lambda p: f"{p.parts[-3]}-{p.stem}")
def test_every_item_says_what_sums_it_up(path):
    """A new item needs a headline: {"result", "goal"}, or null if no number can sum it up. pcb_checks/headlines.py explains it."""
    for item in checklist.load(path)["items"]:
        assert "headline" in item, item["id"]
        if item["headline"] is not None:
            assert set(item["headline"]) == {"result", "goal"}, item["id"]
            assert 0 < len(item["headline"]["goal"]) <= headlines.LONGEST, item["id"]
            assert "{" not in "".join(item["headline"].values()), item["id"]


def test_reviewers_are_asked_for_it():
    assert headlines.asked(RULE) == " Result to give: worst-case range. Goal: 4.5–5.1 A."
    assert headlines.asked({"id": "x", "headline": None}) == headlines.asked({"id": "x"}) == ""


@pytest.mark.parametrize("answer, expected", [
    ({"value": " 4.6–5.0\nA"}, {"value": "4.6–5.0 A"}), ({"value": "30%", "goal": "20–40%"}, {"value": "30%", "goal": "20–40%"}),
    ({"goal": "20–40%"}, {}), ({"value": None}, {}), ({"value": 4.8}, {}), ({"value": "x" * 41}, {}),
])
def test_only_short_text_counts_as_a_value(answer, expected):
    assert headlines.given(answer) == expected


def test_where_a_value_comes_from():
    said = {"id": "led_current", "answer": "yes", "evidence": "About 4.6 to 5.0 A."}
    saved = {"value": "4.6–5.0 A", "goal": "4.5–5.1 A", "evidence": headlines.fingerprint(said["evidence"])}
    shown = {"value": "4.6–5.0 A", "goal": "4.5–5.1 A"}
    assert headlines.of(RULE, said) is None
    assert headlines.of(RULE, said | {"value": "4.6–5.0 A"}) == shown
    assert headlines.of({"id": "led_current"}, said, saved) == shown  # a board reviewed before there were goals
    assert headlines.of(RULE, said | {"evidence": "Reviewed again."}, saved) is None
    assert headlines.of(RULE, said | {"value": "1", "answer": "n/a"}) is None


@pytest.mark.parametrize("item, limits, evidence, value", [
    ("decoupling_placement", {"max_mm": 3.5}, "supply pins: 1.3, 2.4, 5.0 mm; 8 of 11 supply pins joined", "2 of 3"),
    ("rf_match_layout", {}, "steps of 3.2, 1.0, 1.1 mm, 0 vias", "3.2 mm"),
    ("usb_protection", {}, "U3 on D+ is 7.4 mm from the connector, in line; U3 on D- is 7.6 mm from the connector, in line", "7.6 mm"),
    ("usb_protection", {}, "nothing protects D+", None),
    ("usbc_cc", {}, "to ground: 5100.0 and 5100.0 ohm", "5.1 kΩ"),
])
def test_a_script_s_value_is_read_from_its_evidence(item, limits, evidence, value):
    found = headlines.of({"limits": limits, "headline": {"goal": "g"}}, {"id": item, "answer": "yes", "by": "script", "evidence": evidence})
    assert (found or {}).get("value") == value


def test_published_values_belong_to_their_evidence():
    """A rescored board whose evidence changed has to have its viewer.json made again."""
    for path in ROOT.glob("benchmarks/*/results/jobs/*/viewer.json"):
        for trial in json.loads(path.read_text(encoding="utf-8"))["trials"]:
            assert trial["headlines"] == report.review_headlines(path.parent / trial["trial"], trial["reviews"]), trial["trial"]


def test_the_goals_shown_are_the_ones_scored():
    marks = json.loads((ROOT / "benchmarks/mains_psu/scoring/limits.json").read_text(encoding="utf-8"))["marks"]
    goals = report.GOALS
    assert [goals["Size"], goals["Cost of each, for 50"], goals["Input power with no load"], goals["Efficiency at 20 mA"], goals["Efficiency at 50 mA"]] == [
        f"{marks['size_cm3'][0]:.1f} cm³", f"${marks['cost_usd'][0]:.2f}", f"{marks['no_load_mw'][0]} mW", f"{marks['efficiency_20ma'][0]:.0%}", f"{marks['efficiency_50ma'][0]:.0%}"]
    assert "BEST, PASS, WORST = 2.0," in (ROOT / "benchmarks/aoa/receiver/tests/score.py").read_text(encoding="utf-8") and goals["Mean angle error"] == "2.0°"
    assert "FULL, NONE = 25.0," in (ROOT / "benchmarks/aoa/scoring/cost.py").read_text(encoding="utf-8") and goals["Cost of each board"] == "$25.00"
