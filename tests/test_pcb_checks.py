"""uv run --with gerbonara==1.6.3 --with shapely==2.1.2 --with pytest pytest tests/test_pcb_checks.py"""

import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

from boards import examples, made  # noqa: E402
from pcb_checks import crystal, decoupling, design, files, layout, mcu, rf, rp2350, scoring, usb, values  # noqa: E402

COPIES = sorted(ROOT.glob("*/*/tests/copper.py"))
SCRIPTS = ["aoa/scoring/check_design.py", "aoa/scoring/cost.py", "aoa/scoring/review_design.py", "aoa/scoring/review_score.py", "aoa/scoring/score_job.py", "circuitgen/board_facts.py", "circuitgen/electrical_checks.py", "circuitgen/review_design.py"]


def test_the_copies_are_found():
    assert ROOT / "circuitgen/solartron/tests/copper.py" in COPIES


@pytest.mark.parametrize("copy", COPIES, ids=lambda p: p.relative_to(ROOT).as_posix())
def test_task_copies_match_the_library(copy):
    assert copy.read_text(encoding="utf-8") == (ROOT / "pcb_checks/copper.py").read_text(encoding="utf-8")


@pytest.mark.parametrize("script", SCRIPTS)
def test_script_starts_from_another_folder(script, tmp_path):
    done = subprocess.run([sys.executable, str(ROOT / script), "--help"], cwd=tmp_path, capture_output=True, text=True)
    assert done.returncode == 0, done.stderr


def test_files_too_large_to_be_a_layer_are_not_read(tmp_path, monkeypatch):
    monkeypatch.setattr(files, "MAX_BYTES", 10)
    with zipfile.ZipFile(tmp_path / "gerbers.zip", "w") as z:
        z.writestr("folder/", "")
        z.writestr("small.gbr", "0123456789")
        z.writestr("large.gbr", "0123456789a")
    assert list(files.gerber_texts(tmp_path / "gerbers.zip")) == [("small.gbr", "0123456789")]


def test_weighted_mean():
    assert scoring.weighted_mean([(3, 1.0), (1, 0.0)]) == 0.75
    assert scoring.weighted_mean([]) is None


def test_rp2350_pins():
    assert len(rp2350.RP2350_PINS) == 61
    assert [p for p in range(62) if rp2350.rp2350_gpio(str(p))] == [*range(2, 6), *range(7, 11), *range(12, 20), 27, 28, 29, *range(31, 38), *range(40, 44)]


def test_board_size_is_to_the_middle_of_the_drawn_edge(tmp_path):
    sys.path.insert(0, str(ROOT / "aoa/fixtures"))
    import make_boards
    from pcb_checks.copper import Board

    make_boards.make(tmp_path)
    assert layout.board_size(tmp_path / "gerbers.zip", Board(tmp_path / "gerbers.zip")) == pytest.approx((160, 160, 25600), rel=1e-4)


def rp2354(**nets) -> design.Design:
    """An RP2354A with a crystal, a USB-C connector, a debug header, and a capacitor on two of its supply pins."""
    s = made.Spec()
    s.roles, s.chips = {"mcu": "U1", "usb": "J1"}, rp2350.CHIP
    pins = {pin: ["3V3", 3.0, 0.4 * i] for i, pin in enumerate(rp2350.CHIP["RP2350"]["vdd"])}
    pins |= {"21": ["XIN", -3.0, 0], "22": ["XOUT", -3.0, 0.4], "51": ["USB_N", 0, -3], "52": ["USB_P", 0.4, -3], "24": ["SWCLK", 0, 3], "25": ["SWD", 0.4, 3], "61": ["GND", 0, 0]}
    s.add("U1", "RP2354A", pins | {pin: [net, *pins[pin][1:]] for pin, net in nets.items()})
    s.add("Y1", "12MHz 10pF", {1: ("XIN", -5, 0), 2: ("GND", -6, 0), 3: ("XOUT", -5, 1), 4: ("GND", -6, 1)})
    s.lines += [("XIN", -3, 0, -5, 0, 0.12, "top"), ("XOUT", -3, 0.4, -5, 1, 0.12, "top")]
    s.vias.append((0, 0))
    for i, net in enumerate(("XIN", "XOUT")):
        s.two(f"C{i + 1}", "16pF", net, "GND", -7, i, -1.0)
    s.two("C3", "100nF", "3V3", "GND", 4.0, 0, 1.0)
    s.add("J1", "USB-C", {"A6": ("DP", 0, -9), "B6": ("DP", 1, -9), "A7": ("DM", 2, -9), "B7": ("DM", 3, -9)})
    s.two("R1", "27R", "USB_P", "DP", 0, -6, 1.0)
    s.two("R2", "27R", "USB_N", "DM", 0, -5, 1.0)
    s.add("J2", "debug", {1: ("SWCLK", 0, 9), 2: ("GND", 1, 9), 3: ("SWD", 2, 9), 4: ("3V3", 3, 9)})
    return s.design()


def test_the_general_checks_work_on_an_rp2350():
    d = rp2354()
    assert d.chip_name == "RP2354"
    assert crystal.fast(d, {"overload": 3}, "XIN", "XOUT", 12)[0] == "left"  # only the datasheet's figures are left to read
    assert crystal.fast(d, {"overload": 3}, "XIN", "XOUT", 32)[0] == "no"
    assert crystal.load(d, {"yes_pf": 2, "partial_pf": 5}, "XIN", "XOUT")[0] == "yes"
    assert crystal.layout(d, {"yes_mm": 5, "partial_mm": 10, "match_mm": 1}, "XIN", "XOUT")[0] == "yes"
    assert usb.data(d, {"max_ohm": 33})[0] == "yes"
    assert usb.data(rp2354(**{"51": "USB_P", "52": "USB_N"}), {"max_ohm": 33})[0] == "no"
    assert mcu.debug_port(d, {})[0] == "yes"
    near = decoupling.decoupling(d, "U1", d.chip["vdd"], {"max_mm": 3.5, "via_mm": 3})
    assert near["capacitors"] == ["C3"] and near["no_ground_via"] == ["C3"]


def test_a_crystal_behind_a_series_resistor():
    s = made.Spec()
    s.roles, s.chips = {"mcu": "U1"}, rp2350.CHIP
    pins = {pin: ("3V3", 3.0, 0.4 * i) for i, pin in enumerate(rp2350.CHIP["RP2350"]["vdd"])}
    s.add("U1", "RP2354A", pins | {"21": ("XIN", -3.0, 0), "22": ("XOUT", -3.0, 0.4), "51": ("DM", 0, -3), "52": ("DP", 0.4, -3), "24": ("CK", 0, 3), "25": ("IO", 0.4, 3), "61": ("GND", 0, 0)})
    s.two("R1", "1k", "XOUT", "XTAL", -4.0, 0.4, -1.0)
    s.add("Y1", "12MHz ABM8-272-T3", {1: ("XIN", -6, 0), 2: ("GND", -7, 0), 3: ("XTAL", -6, 1), 4: ("GND", -7, 1)})
    s.two("C1", "15pF", "XIN", "GND", -8, 0, -1.0)
    s.two("C2", "15pF", "XTAL", "GND", -8, 1, -1.0)
    limits = {"min_ohm": 900, "max_ohm": 1100, "yes_pf": 4, "partial_pf": 8, "stray_pf": 6}
    d = s.design()
    assert crystal.placed(d, "XIN", "XOUT") == ("Y1", ["XIN", "XTAL"])
    assert rp2350.crystal_circuit(d, limits)[0] == "left"  # nothing says what load it is made for
    d.crystals = {"ABM8-272": 10e-12}
    assert rp2350.crystal_circuit(d, limits)[0] == "yes"
    assert crystal.fast(d, {"overload": 3}, "XIN", "XOUT", 12)[0] == "left"
    d.bom["R1"]["value"] = "10k"
    assert rp2350.crystal_circuit(d, limits)[0] == "partial"


def test_usb_on_a_type_b_socket_through_a_protection_part():
    def usb_board(plus="3", minus="2", ohms="27R"):
        s = made.Spec()
        s.roles, s.chips = {"mcu": "U1", "usb": "J1"}, rp2350.CHIP
        pins = {pin: ("3V3", 3.0, 0.4 * i) for i, pin in enumerate(rp2350.CHIP["RP2350"]["vdd"])}
        s.add("U1", "RP2354A", pins | {"21": ("XIN", -3, 0), "22": ("XOUT", -3, 0.4), "51": ("DM", 0, -3), "52": ("DP", 0.4, -3), "24": ("CK", 0, 3), "25": ("IO", 0.4, 3), "61": ("GND", 0, 0)})
        s.two("R1", ohms, "DP", "P1", 0.4, -5, 1.0)
        s.two("R2", ohms, "DM", "M1", 0, -6, 1.0)
        s.add("U2", "USBLC6-2SC6", {1: ("P1", 0, -9), 6: ("P2", 0, -10), 3: ("M1", 2, -9), 4: ("M2", 2, -10), 2: ("GND", 1, -9), 5: ("5V", 1, -10)})
        s.add("J1", "USB-B", {"1": ("5V", 0, -14), minus: ("M2", 1, -14), plus: ("P2", 2, -14), "4": ("GND", 3, -14)})
        return s.design()
    limits = {"min_ohm": 24, "max_ohm": 30, "yes_mm": 10}
    d = usb_board()
    assert usb.data(d, {"max_ohm": 33})[0] == "left"  # it may pass the line on
    d.through = [("USBLC6-2", (("1", "6"), ("3", "4")))]
    assert usb.data(d, {"max_ohm": 33}) == ("yes", "contacts joined: 1 for D+, 1 for D-")
    assert rp2350.usb_resistors(d, limits)[0] == "yes" and rp2350.usb_resistors(d, limits | {"yes_mm": 1})[0] == "partial"
    assert rp2350.usb_resistors(usb_board(ohms="0R"), limits)[0] == "no"
    swapped = usb_board(plus="2", minus="3")
    swapped.through = d.through
    assert usb.data(swapped, {"max_ohm": 33})[0] == "no"


def test_rescoring_keeps_the_reviewers_other_answers(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "circuitgen"))
    monkeypatch.delitem(sys.modules, "review_design", raising=False)  # the AoA benchmark's has the same name
    import review_design

    items = [{"id": "a", "weight": 1}, {"id": "b", "weight": 3}]
    found = review_design.grade([{"id": "a", "answer": "yes", "evidence": "seen"}, {"id": "b", "answer": "yes", "evidence": "seen"},
                                 {"id": "b", "answer": "no", "evidence": "measured", "by": "script"}], items)
    assert found["score"] == 0.25 and "by" not in found["items"][0] and found["items"][1]["by"] == "script"


def test_the_rf_checks_work_on_another_makers_radio():
    s = made.Spec()
    s.roles, s.chips = {"mcu": "U1"}, {"RADIO1": {"vdd": ("1",), "pins": {"RF_OUT": "2"}}}
    s.add("U1", "RADIO1", {"1": ("3V3", 0, 3), "2": ("RF", 3, 0), "61": ("GND", 0, 0)})
    s.two("C1", "1pF", "RF", "GND", 4, 0, 1.0)
    s.two("L1", "3.9nH", "RF", "LINE", 5.5, 0, 1.0)
    limits = {"c_min_pf": 0.8, "c_max_pf": 1.2, "l_min_nh": 3, "l_max_nh": 4, "last_max_pf": 1}
    assert rf.matching(s.design(), "RF_OUT")["parts"] == ["C1", "L1", None]
    assert rf.match(s.design(), limits, "RF_OUT")[0] == "partial"  # no place for the last capacitor
    s.two("C2", "0.5pF", "LINE", "GND", 7, 0, 1.0)
    assert rf.match(s.design(), limits, "RF_OUT")[0] == "yes"
    assert rf.match(s.design(), limits | {"l_max_nh": 3.5}, "RF_OUT")[0] == "partial"


def test_the_general_example_boards_need_no_benchmark():
    ids = {"decoupling": "d", "crystal": "c", "usb-pair": "u", "wifi-antenna": "w"}
    limits = {"d": {"max_mm": 3.5, "via_mm": 3}, "c": {"yes_mm": 5, "partial_mm": 10, "match_mm": 1}}
    found = examples.pictures(limits, ids)
    assert found["decoupling"].answers() == "yes yes yes partial partial partial partial no no".split()
    assert found["crystal"].answers() == "yes partial partial partial no".split()


def test_the_library_does_not_import_a_benchmark():
    names = {p.stem for folder in ("aoa/scoring", "circuitgen") for p in (ROOT / folder).glob("*.py")} - {p.stem for p in (ROOT / "pcb_checks").glob("*.py")}
    for path in (ROOT / "pcb_checks").glob("*.py"):
        imported = {word for line in path.read_text(encoding="utf-8").splitlines() if line.startswith(("import ", "from ")) for word in line.replace(",", " ").split()[1:]}
        assert not imported & names, path.name


def test_the_two_value_readers_agree_on_ordinary_values():
    for text in ("100nF", "4u7", "4.7uF", "15pF", "2.2 uF", "10u 10V"):
        assert values.farads(text) == pytest.approx(values.number(text, "C"))
    for text in ("4k7", "27R", "470", "5.1k", "1M"):
        assert values.ohms(text) == pytest.approx(values.number(text, "R"))


def test_solartron_cap_applies_to_the_review_with_the_fault_and_never_raises():
    sys.path.insert(0, str(ROOT / "circuitgen"))
    from electrical_checks import capped

    fatal = {"fatal": [{"review": "guide"}]}
    assert (capped(fatal, "guide", 0.9), capped(fatal, "guide", 0.3), capped(fatal, "guide", None)) == (0.5, 0.3, None)
    assert capped(fatal, "interface", 0.9) == 0.9
    assert capped({"fatal": [{"review": "both"}]}, "interface", 0.9) == 0.5
