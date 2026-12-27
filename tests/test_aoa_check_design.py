"""uv run --with gerbonara==1.6.3 --with shapely==2.1.2 --with pytest pytest tests/test_aoa_check_design.py"""

import sys
from pathlib import Path

import pytest

AOA = Path(__file__).resolve().parent.parent / "aoa"
sys.path[:0] = [str(AOA), str(AOA / "fixtures")]

import check_design  # noqa: E402
import review_board  # noqa: E402

LISTS = {k: check_design.load(AOA / f"checklist-{k}.json") for k in check_design.KINDS}


def answers(design) -> dict[str, str]:
    found = {}
    for result in check_design.answer(design, LISTS).values():
        assert not [w for w in result["left"].values() if "check failed" in w], result["left"]
        found |= {i["id"]: i["answer"] for i in result["items"]} | dict.fromkeys(result["left"], "left")
    return found


@pytest.fixture(scope="module")
def good():
    return answers(review_board.good().design())


def test_good_board_has_no_faults(good):
    assert {k: v for k, v in good.items() if v in ("no", "partial")} == {}


def test_every_check_belongs_to_an_item_and_says_so():
    checks = {i["id"]: i["check"] for c in LISTS.values() for i in c["items"]}
    assert set(check_design.CHECKS) <= set(checks)
    assert {k for k, v in checks.items() if v == "script"} <= set(check_design.CHECKS)


def test_scripted_items_are_settled_on_the_good_board(good):
    scripted = {i["id"] for c in LISTS.values() for i in c["items"] if i["check"] == "script"}
    assert {k for k in scripted if good[k] != "yes"} == set()


@pytest.mark.parametrize("name", review_board.FAULTS)
def test_fault_is_caught_and_blames_nothing_else(name, good):
    expected = review_board.FAULTS[name][1]
    found = answers(review_board.faulty(name).design())
    assert {k: found[k] for k in expected} == expected
    others = {k: (good[k], found[k]) for k in good if k not in expected and found[k] in ("no", "partial")}
    assert others == {}


def test_every_scripted_check_has_a_fault_that_fails_it():
    caught = {k for _, expected in review_board.FAULTS.values() for k, v in expected.items() if v in ("no", "partial")}
    assert set(check_design.CHECKS) - caught == {"vregh_load", "usb_routing", "vna_references"}


def test_values():
    cases = {("2R2", "R"): 2.2, ("0R", "R"): 0, ("5.1k", "R"): 5100, ("1.5pF", "C"): 1.5e-12, ("4u7", "C"): 4.7e-6, ("10u 10V", "C"): 1e-5,
             ("3.9nH", "L"): 3.9e-9, ("180k 1%", "R"): 180e3, ("220Ω", "R"): 220, ("SMA", "R"): None}
    for (text, kind), value in cases.items():
        assert check_design.number(text, kind) == (None if value is None else pytest.approx(value))


def test_impedance_is_close_to_published_values():
    assert check_design.impedance(0.36, 5, 0.2104, 4.4) == pytest.approx(51, abs=2)  # JLCPCB 7628 microstrip
    assert check_design.impedance(3.0, 9, 1.6, 4.4) == pytest.approx(50.5, abs=2)  # the usual 3 mm on 1.6 mm FR4


def test_high_voltage_mode_with_the_esp32_on_the_chips_output():
    spec = review_board.good()
    spec.parts["U1"][2]["E1"][0] = "5V"
    found = answers(spec.design())
    assert found["vregh_load"] == "no"


def test_a_board_with_another_chip_is_left_to_reviewers_unless_skipped():
    spec = review_board.good()
    spec.parts["U1"][0] = "nRF52833"
    design = spec.design()
    assert not check_design.answer(design, LISTS)["nrf5340"]["items"]
    assert {i["answer"] for i in check_design.answer(design, LISTS, {"nrf5340"})["nrf5340"]["items"]} == {"n/a"}


def test_changing_a_limit_in_the_checklist_changes_the_answer():
    design = review_board.good().design()
    strict = {"nrf5340": {"items": [dict(i, limits={**i["limits"], "yes": 40, "partial": 20}) for i in LISTS["nrf5340"]["items"] if i["id"] == "die_pad_vias"]}}
    assert check_design.answer(design, strict)["nrf5340"]["items"][0]["answer"] == "no"
