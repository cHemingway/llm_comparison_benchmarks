"""uv run --with gerbonara==1.6.3 --with shapely==2.1.2 --with pytest pytest tests/test_aoa_check_design.py"""

import sys
from pathlib import Path

import pytest
from shapely.geometry import LineString, Point
from shapely.ops import unary_union

AOA = Path(__file__).resolve().parent.parent / "benchmarks/aoa"
sys.path[:0] = [str(AOA / "scoring"), str(AOA / "fixtures")]

import check_design  # noqa: E402  (puts pcb_checks on the path)
import review_board  # noqa: E402
from pcb_checks import checklist, crystal, decoupling, impedance, nordic, usb, values  # noqa: E402

LISTS = {k: checklist.load(AOA / "scoring" / f"checklist-{k}.json") for k in check_design.KINDS}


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


@pytest.mark.parametrize("name", review_board.VARIANTS)
def test_sound_variants_are_not_marked_down(name, good):
    assert answers(review_board.variant(name).design()) == good | review_board.VARIANTS[name][1]


# A missing part has no place, and a check of whole lengths only has nets.
NO_PLACE = {"a stub on one crystal track", "no 32 MHz crystal", "series capacitor in place of the matching inductor", "no place for the last matching part"}
PLACED = {"capacitor_placement", "hfxo_layout", "rf_match_layout", "rf_clear_below", "rf_line", "ground_plane", "feed_lines"}


def marks(design) -> dict[str, dict]:
    return {name: m for result in check_design.answer(design, LISTS).values() for name, m in result["marks"].items()}


def test_marks_on_the_good_board_are_only_its_nets():
    design = review_board.good().design()
    found = marks(design)
    assert {name: m["at"] for name, m in found.items() if name in PLACED and m["at"]} == {}
    assert found["rf_line"]["nets"] and design.ground not in {n for m in found.values() for n in m["nets"]}


@pytest.mark.parametrize("name", [n for n, (_, expected) in review_board.FAULTS.items() if n not in NO_PLACE and any(expected.get(i) in ("no", "partial") for i in PLACED)])
def test_a_layout_fault_is_marked_where_it_is(name):
    design = review_board.faulty(name).design()
    found, (x0, y0, x1, y1) = marks(design), design.board.outline.bounds
    wrong = [i for i in PLACED if review_board.FAULTS[name][1].get(i) in ("no", "partial")]
    assert any(found.get(i, {"at": []})["at"] for i in wrong)
    for place in (p for m in found.values() for p in m["at"]):
        assert 0 <= place["layer"] < len(design.layers())
        assert all(x0 <= x <= x1 and y0 <= y <= y1 for x, y in place["points"])


def test_every_scripted_check_has_a_fault_that_fails_it():
    caught = {k for _, expected in review_board.FAULTS.values() for k, v in expected.items() if v in ("no", "partial")}
    assert set(check_design.CHECKS) - caught == {"vregh_load", "usb_routing", "unused_antennas"}


def test_antennas_are_traced_to_their_switches_for_the_reviewers():
    spec = review_board.good()
    spec.add("U4", "SPDT", {"1": ("COMMON", 40, 40)})
    spec.roles["switches"].append("U4")
    left = check_design.answer(spec.design(), LISTS)["system"]["left"]["unused_antennas"]
    assert "has A1, A2, A3, A4 and is joined to U4; U4" in left and "has no antennas and is joined to U3" in left


def test_values():
    cases = {("2R2", "R"): 2.2, ("0R", "R"): 0, ("5.1k", "R"): 5100, ("1.5pF", "C"): 1.5e-12, ("4u7", "C"): 4.7e-6, ("10u 10V", "C"): 1e-5,
             ("3.9nH", "L"): 3.9e-9, ("180k 1%", "R"): 180e3, ("220Ω", "R"): 220, ("SMA", "R"): None}
    for (text, kind), value in cases.items():
        assert values.number(text, kind) == (None if value is None else pytest.approx(value))


def test_impedance_is_close_to_published_values():
    assert impedance.impedance(0.36, 5, 0.2104, 4.4) == pytest.approx(51, abs=2)  # JLCPCB 7628 microstrip
    assert impedance.impedance(3.0, 9, 1.6, 4.4) == pytest.approx(50.5, abs=2)  # the usual 3 mm on 1.6 mm FR4


def test_high_voltage_mode_with_the_esp32_on_the_chips_output():
    spec = review_board.good()
    spec.parts["U1"][2]["E1"][0] = "5V"
    found = answers(spec.design())
    assert found["vregh_load"] == "no"


def test_a_board_with_another_chip_is_left_to_reviewers_unless_skipped():
    spec = review_board.good()
    spec.parts["U1"][0] = "ESP32-S3"
    design = spec.design()
    assert not check_design.answer(design, LISTS)["nrf5340"]["items"]
    assert {i["answer"] for i in check_design.answer(design, LISTS, {"nrf5340"})["nrf5340"]["items"]} == {"n/a"}


def test_changing_a_limit_in_the_checklist_changes_the_answer():
    design = review_board.good().design()
    strict = {"nrf5340": {"items": [dict(i, limits={**i["limits"], "yes": 40, "partial": 20}) for i in LISTS["nrf5340"]["items"] if i["id"] == "die_pad_vias"]}}
    assert check_design.answer(design, strict)["nrf5340"]["items"][0]["answer"] == "no"


def test_chip_table_is_complete():
    keys = {"vdd", "pins", "gpio", "die_pad", "to_ground", "match_ground", "dec", "optional", "dcdc", "crystal_capacitors_inside", "usb_needed", "vbus_max", "match", "limits"}
    for chip in nordic.CHIPS.values():
        assert set(chip) == keys
        assert {n for names, _ in chip["dec"] for n in names} | set(chip["dcdc"]) <= set(chip["pins"])
        for item, limits in chip["limits"].items():
            assert set(limits) <= set(next(i for i in LISTS["nrf5340"]["items"] if i["id"] == item)["limits"])


def one_answer(design, item: str) -> str:
    one = {"nrf5340": {"items": [i for i in LISTS["nrf5340"]["items"] if i["id"] == item]}}
    result = check_design.answer(design, one)["nrf5340"]
    assert "check failed" not in str(result["left"]), result
    return result["items"][0]["answer"] if result["items"] else "left"


def nrf52833(**changed) -> check_design.Design:
    """The chip and the parts that hang on its pins, with no copper."""
    pins = {str(n): "" for n in range(1, 41)} | dict.fromkeys(("8", "9", "18", "30", "40"), "3V0") | dict.fromkeys(("25", "37", "41"), "GND")
    pins |= {"1": "DEC1", "27": "DEC3", "26": "DEC4", "38": "DEC4", "39": "DCC", "28": "XC1", "29": "XC2", "24": "ANT"}
    pins |= changed.pop("pins", {})
    parts = {"C1": ("100nF", "DEC1", "GND"), "C2": ("100pF", "DEC3", "GND"), "C3": ("1uF", "DEC4", "GND"), "L3": ("10uH 60mA", "DCC", "MID"), "L4": ("15nH 300mA", "MID", "DEC4"),
             "C4": ("1.0pF", "ANT", "GND"), "L1": ("4.7nH", "ANT", "M1"), "C5": ("1.2pF", "M1", "GND"), "L2": ("2.2nH", "M1", "RF"),
             "Y1": ("32MHz 8pF", "XC1", "XC2"), "C6": ("12pF", "XC1", "GND"), "C7": ("12pF", "XC2", "GND")} | changed
    parts = {ref: p for ref, p in parts.items() if p}
    pads = [{"ref": "U1", "pin": p, "net": n, "x": 0, "y": 0, "side": "top"} for p, n in pins.items()]
    pads += [{"ref": ref, "pin": str(i), "net": n, "x": 0, "y": 0, "side": "top"} for ref, p in parts.items() for i, n in enumerate(p[1:], 1)]
    bom = {ref: {"ref": ref, "value": p[0]} for ref, p in parts.items()} | {"U1": {"ref": "U1", "value": "nRF52833-QDAA"}}
    return check_design.Design(pads, bom, {"mcu": "U1"})


@pytest.mark.parametrize("item, changed, expected", [
    ("dec_pins", {}, "yes"), ("dec_pins", {"C1": None}, "no"), ("dec_pins", {"C2": ("100nF", "DEC3", "GND")}, "partial"),
    ("dec_pins", {"pins": {"26": "DEC6"}}, "no"), ("dec_pins", {"pins": {"10": "VBUS"}}, "no"),
    ("dcdc", {}, "yes"), ("dcdc", {"L4": ("15nH", "MID", "3V0")}, "no"), ("dcdc", {"L3": ("1uH 60mA", "DCC", "MID")}, "partial"),
    ("hfxo_load", {}, "yes"), ("hfxo_load", {"C6": None, "C7": None}, "no"),
    ("rf_match", {}, "yes"), ("rf_match", {"L2": None}, "no"), ("rf_match", {"C5": None}, "no"), ("rf_match", {"L1": ("10nH", "ANT", "M1")}, "partial"),
    ("supply_mode", {}, "yes"), ("supply_mode", {"pins": {"18": ""}}, "no"),
])
def test_nrf52833(item, changed, expected):
    assert one_answer(nrf52833(**changed), item) == expected


def test_a_chip_beside_the_crystal_pins_is_not_a_crystal():
    design = nrf52833(U2=("ESP32-C3-MINI-1", "XL1", "XL2"), pins={"2": "XL1", "3": "XL2"})
    assert crystal.between(design, "XL1", "XL2") is None


@pytest.mark.parametrize("ref", ["U1", "U2"])
def test_a_main_chip_missing_from_the_bom_is_fatal(ref):
    spec = review_board.good()
    spec.empty.add(ref)
    assert answers(spec.design())["wifi_link"] == "no"
    assert next(i for i in LISTS["system"]["items"] if i["id"] == "wifi_link")["fatal"]


def high_voltage(**bigger):
    """The chip makes its own 3.3 V from 5 V, with Nordic's capacitors for that."""
    spec = review_board.good()
    spec.parts["U1"][2]["E1"][0] = "5V"
    for pin in review_board.VDD:
        spec.parts["U1"][2][pin][0] = "VDD_NRF"
    for ref in ("C2", "C16", "C8", "C9", "C10", "C11", "C12", "C13", "C14", "C15"):
        spec.parts[ref][2]["1"][0] = "VDD_NRF"
    x, y = review_board.place("E1")
    spec.two("C19", "4.7uF", "5V", "GND", x * 1.4, y * 1.4, -0.6)
    spec.power_vias.remove(("3V3", x, y))
    spec.lines += [("5V", x, y, x * 1.4, y * 1.4, 0.15, "top"), ("5V", x * 1.4, y * 1.4, -3, -10, 0.3, "bottom")]  # to D1
    spec.power_vias += [("5V", x * 1.4, y * 1.4), ("5V", -3, -10)]
    for ref, value in bigger.items():
        spec.parts[ref][0] = value
    return spec


def test_high_voltage_mode_needs_nordics_capacitors():
    assert answers(high_voltage(C2="2.2uF").design())["vdd_capacitors"] == "yes"
    assert answers(high_voltage().design())["vdd_capacitors"] == "partial"


def test_high_voltage_mode_with_a_second_supply_goes_to_reviewers():
    spec = high_voltage(C2="2.2uF")
    assert answers(spec.design())["supply_mode"] == "yes"
    spec.two("FB2", "600R", "VDD_NRF", "3V3", 10, 10, 1.0)
    assert answers(spec.design())["supply_mode"] == "left"
    del spec.parts["FB2"]
    spec.two("R61", "10k", "VDD_NRF", "EN", 10, 10, 1.0)  # a pull-up is no load on the ESP32-C3's supply
    assert answers(spec.design())["vregh_load"] == "yes"


@pytest.mark.parametrize("high, rail, expected", [
    ("3V6", "NRF_3V3", "yes"), ("3V5", "NRF_3V3", "partial"), ("3V3", "NRF_3V0", "yes"), ("3V3", "NRF_1V8", "yes"), ("5V", "NRF_3V6", "partial"),
    ("5V", "NRF_1V2", "partial"), ("2V5", "VDD_NRF", "yes"), ("2V4", "VDD_NRF", "no")])
def test_high_voltage_mode_leaves_room_for_the_regulator(high, rail, expected):
    assert one_answer(nrf52833(pins={"9": high} | dict.fromkeys(("8", "18", "30", "40"), rail)), "supply_mode") == expected


@pytest.mark.parametrize("crystal, capacitors, new, old", [
    ("32.768kHz", None, "left", "partial"), ("32.768kHz 7pF 70kohm", None, "left", "partial"), ("32.768kHz 12.5pF", None, "partial", "partial"),
    ("32.768kHz 12.5pF", ("20pF", "20pF"), "partial", "left"), ("32.768kHz 7pF 95kΩ", ("9pF", "9pF"), "partial", "left"),
    ("32.768kHz 7pF 110 kOhm", ("9pF", "9pF"), "partial", "partial"), ("32.768kHz 7pF", ("9pF", "9pF"), "left", "left"),
    ("32.768kHz 7pF", ("9pF", "15pF"), "partial", "partial"), ("32.768kHz 7pF", ("22pF", "22pF"), "partial", "partial"),
    ("32.768kHz 7pF 1.2pF", ("22pF", "22pF"), "left", "left")])
def test_32_khz_crystal(crystal, capacitors, new, old):
    """On the nRF5340, then on the nRF52833, which allows more and has no capacitors inside."""
    parts = {"X2": (crystal, "XL1", "XL2")} | {f"C6{i}": (c, f"XL{i + 1}", "GND") for i, c in enumerate(capacitors or ())}
    assert one_answer(nrf52833(pins={"2": "XL1", "3": "XL2"}, **parts), "lfxo") == old
    spec = review_board.good()
    for i, name in enumerate(("XL1", "XL2")):
        spec.parts["U1"][2][review_board.AQFN[name]][0] = name
        if capacitors:
            spec.two(f"C6{i}", capacitors[i], name, "GND", -8, -4 - i, 1.0)
    spec.two("X2", crystal, "XL1", "XL2", -6, -4, 1.0)
    assert answers(spec.design())["lfxo"] == new


@pytest.mark.parametrize("name, expected", [
    ("decoupling", "yes yes yes partial partial partial partial no no"), ("crystal", "yes partial partial partial no"), ("rf-path", "yes yes no no"),
    ("matching-ground", "yes partial no"), ("vna-link", "yes partial no")])
def test_example_pictures_match_the_checks(name, expected):
    """If this fails, a check or a limit changed: run draw_examples.py again and look at the pictures."""
    import draw_examples
    assert draw_examples.PICTURES[name].answers() == expected.split()


def test_vias_are_shared_out_so_that_as_many_capacitors_as_possible_have_one():
    places = {"C1": (0, 0), "C2": (2, 0), "C3": (4, 0)}
    near, far, only = (1, 0), (-2, 0), (6, 0)
    assert decoupling.own_vias(places, dict.fromkeys(places, [near, far, only]), 3) == set()  # C1 gives the near one to C2
    assert len(decoupling.own_vias(places, dict.fromkeys(places, [near, only]), 3)) == 1


def test_logic_families():
    design = check_design.Design([], {n: {"ref": n, "value": n} for n in (
        "74HC238", "SN74LVC1G04DBVR", "NC7SZ08", "74HC595", "74LVC1G74", "MCP23017", "74AHC1G4210", "FPGA", "CD74HC238E", "CD4017BE")}, {})
    assert [check_design.logic(design, n) for n in design.bom] == ["plain", "plain", "plain", "clocked", "clocked", "clocked", "", "", "plain", "clocked"]


def test_unused_usb_is_fine_only_where_the_brief_does_not_need_it():
    one = {"nrf5340": {"items": [i for i in LISTS["nrf5340"]["items"] if i["id"] in ("dec_pins", "usb_supply", "usb_data")]}}

    def found(design):
        return {i["id"]: i["answer"] for i in check_design.answer(design, one)["nrf5340"]["items"]}
    assert found(nrf52833(pins={"10": "GND"})) == {"dec_pins": "yes", "usb_supply": "n/a", "usb_data": "n/a"}
    spec = review_board.good()
    for name in ("VBUS", "D+", "D-"):
        spec.parts["U1"][2][review_board.AQFN[name]][0] = ""
    assert found(spec.design()) == {"dec_pins": "yes", "usb_supply": "no", "usb_data": "no"}


def test_kicads_nets_for_open_pins_are_no_nets(tmp_path, monkeypatch):
    monkeypatch.setattr(check_design.design, "Board", lambda path: type("Empty", (), {})())
    monkeypatch.setattr(check_design.design, "read_tracks", lambda path: [])
    (tmp_path / "netlist.csv").write_text("ref,pin,net,x_mm,y_mm,side\nU5,13,unconnected-(U5-D+-Pad13),0,0,top\nU5,8,3V3,0,0,top\n", encoding="utf-8")
    (tmp_path / "bom.csv").write_text("ref,value,mpn,lcsc,footprint\nU5,nRF52833,,,\n", encoding="utf-8")
    (tmp_path / "design.json").write_text('{"mcu": "U5"}', encoding="utf-8")
    assert check_design.read(tmp_path).of["U5"] == {"13": "", "8": "3V3"}


def test_pair_impedance():
    pair = impedance.pair_impedance
    # Far apart, each track is a plain microstrip.
    assert pair(0.36, 6, 2, 0.2104, 4.4, mask=False) / 2 == pytest.approx(impedance.impedance(0.36, 5, 0.2104, 4.4), rel=0.02)
    # A pilot board's pair, against a separate 2D field solution: 100 to 103 ohm bare, about 94 with solder mask.
    assert pair(0.2, 0.15, 0.2, 0.21, 4.4, mask=False) == pytest.approx(101.5, abs=2.5)
    assert pair(0.2, 0.15, 0.2, 0.21, 4.4) == pytest.approx(94, abs=2.5)


def without_usb_tracks():
    spec = review_board.good()
    spec.lines = [entry for entry in spec.lines if not entry[0].startswith("USB_")]
    return spec


def test_usb_pair_is_measured_from_the_tracks():
    spec = without_usb_tracks()
    spec.lines += [("USB_P", -8, -15, -8, -25, 0.2, "top"), ("USB_N", -7.5, -15, -7.65, -15, 0.2, "top"), ("USB_N", -7.65, -15, -7.65, -25, 0.2, "top")]
    pair = usb.pair_along(spec.design())
    assert pair["middle"] == pytest.approx(93, abs=3)
    assert pair["beside"] == pytest.approx(10, abs=0.5) and pair["bare"] < 0.5
    spec.lines = [(*line[:5], 0.12, line[6]) if line[0].startswith("USB") else line for line in spec.lines]
    assert usb.pair_along(spec.design())["middle"] > 105
    assert usb.pair_along(without_usb_tracks().design()) is None


def test_ends_of_the_usb_pair_are_left_out():
    spec = without_usb_tracks()
    # 2 mm apart at the connector, then side by side.
    spec.parts["J1"][2]["A7"][1:] = [-6.0, -15]
    spec.lines += [("USB_P", -8, -15, -8, -25, 0.2, "top"), ("USB_N", -6, -15, -6, -16.5, 0.2, "top"), ("USB_N", -6, -16.5, -7.65, -16.5, 0.2, "top"),
                   ("USB_N", -7.65, -16.5, -7.65, -25, 0.2, "top")]
    whole, middle = (usb.pair_along(spec.design(), neck) for neck in (0, 2))
    assert whole["beside"] / whole["mm"] < 0.9
    assert middle["beside"] == pytest.approx(middle["mm"]) and middle["mm"] == pytest.approx(8, abs=0.5)


@pytest.mark.parametrize("count, answer", [(9, "yes"), (8, "partial"), (2, "partial"), (1, "no")])
def test_vias_under_the_chip(count, answer):
    spec = review_board.good()
    review_board.fewer_pad_vias(count)(spec)
    assert one_answer(spec.design(), "die_pad_vias") == answer


def bulk(*edits):
    spec = review_board.good()
    for edit in edits:
        edit(spec)
    system = {"system": {"items": [i for i in LISTS["system"]["items"] if i["id"] == "usb_bulk"]}}
    result = check_design.answer(spec.design(), system)["system"]
    assert "check failed" not in str(result["left"]), result
    return (result["items"][0]["answer"], result["items"][0]["evidence"]) if result["items"] else (check_design.LEFT, result["left"]["usb_bulk"])


def test_usb_bulk_capacitance():
    remove, value, net, each = review_board.remove, review_board.value, review_board.net, review_board.each
    own = remove("C17")  # the nRF5340's own, which R1 damps
    assert bulk(own)[0] == "yes"
    assert bulk(own, value("C54", "4.7uF"))[0] == "partial"  # less than the ceramic
    assert bulk(own, remove("C54"))[0] == "partial"  # the VBUS pin can't take the overshoot
    assert bulk(own, remove("C53", "C54"))[0] == "no"
    # 10 uF and 4.7 ohm, with the resistor on either side of the capacitor.
    series = lambda s: s.two("R60", "4.7R", "DAMP", "GND", 12, -13, 1.0)  # noqa: E731
    assert bulk(own, remove("C54"), net("C53", 2, "DAMP"), series)[0] == "yes"
    series = lambda s: s.two("R60", "4.7R", "5V", "DAMP", 12, -13, 1.0)  # noqa: E731
    assert bulk(own, remove("C54"), net("C53", 1, "DAMP"), series)[0] == "yes"
    # Behind the other input's diode it doesn't help USB.
    assert bulk(own, net("C54", 1, "VIN"))[0] == "partial"
    # Without the nRF5340's pin on it, a reviewer looks up what the other parts take.
    answer, evidence = bulk(own, remove("C54"), net("U1", "A5", ""))
    assert answer == check_design.LEFT and "18 V" in evidence and "U5" in evidence
    # A switch passes the 5 V on, and the capacitors are behind it.
    switch = lambda s: s.add("U9", "TPS2116", {1: ("5V", 12, -13), 2: ("GND", 13, -13), 3: ("5V_OUT", 14, -13)}, "SOT")  # noqa: E731
    assert bulk(own, net("C53", 1, "5V_OUT"), net("C54", 1, "5V_OUT"), switch)[0] == check_design.LEFT
    assert bulk(each(own, lambda s: s.parts["C54"].__setitem__(1, "custom")))[0] == check_design.LEFT


@pytest.mark.parametrize("length, answer", [(0, "yes"), (4, "no")])
def test_connector_pads_are_not_tracks(length, answer):
    """A through-hole pin of another net inside the ground area, alone and with a track on it."""
    design = review_board.good().design()
    assert one_answer(design, "ground_plane") == "yes"
    x, y = 5.0, 0.5
    pad = unary_union([Point(x, y).buffer(0.85), LineString([(x, y), (x + length, y)]).buffer(0.1)])
    design.board.holes.append((x, y, 1.0))
    design.board.copper = {n: [p.difference(pad.buffer(0.2)) for p in items] + [pad] for n, items in design.board.copper.items()}
    design.board._connect()
    design._pieces.clear()
    assert one_answer(design, "ground_plane") == answer


def test_usb_protection_ignores_capacitance():
    spec = review_board.good()
    for ref in [r for r in spec.parts if r.startswith("C")]:
        del spec.parts[ref]
    system = {"system": {"items": [i for i in LISTS["system"]["items"] if i["id"] == "usb_protection"]}}
    assert check_design.answer(spec.design(), system)["system"]["items"][0]["answer"] == "yes"


def test_usb_through_a_protection_part():
    """Each line goes in at one pin of a USBLC6 and out at the pin it is joined to inside, on a net of its own."""
    spec = review_board.good()
    spec.parts["U4"][2] |= {"6": ["CHIP_N", -8, -11], "4": ["CHIP_P", -6, -11]}
    review_board.net("U1", "B2", "CHIP_P")(spec)
    review_board.net("U1", "B4", "CHIP_N")(spec)
    design = spec.design()
    assert one_answer(design, "usb_data") == "yes"
    system = {"system": {"items": [i for i in LISTS["system"]["items"] if i["id"] == "usb_routing"]}}
    assert "the connector is" not in str(check_design.answer(design, system))  # so not measured to the ESP32


def test_die_pad_vias_that_are_pads_of_the_chip():
    """Some footprints list each via as a through pad with the die pad's number, before the pad itself."""
    design = review_board.good().design()
    chip = next(p for p in design.pads if p["ref"] == design.mcu and p["pin"] in design.chip["die_pad"])
    expected = one_answer(design, "die_pad_vias")
    design.pads.insert(0, chip | {"x": chip["x"] + 1.8, "y": chip["y"] - 1.8, "side": "through"})
    assert one_answer(design, "die_pad_vias") == expected == "yes"
