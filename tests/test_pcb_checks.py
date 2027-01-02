"""uv run --with gerbonara==1.6.3 --with shapely==2.1.2 --with pytest pytest tests/test_pcb_checks.py"""

import json
import math
import re
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

from boards import examples, made  # noqa: E402
from boards.broken import BoardCopy  # noqa: E402
from pcb_checks import checklist, copper, crystal, decoupling, design, files, layout, mcu, rf, rp2350, scoring, usb, values  # noqa: E402

FROZEN = ROOT / "benchmarks/multimeter_interface/solartron/tests/copper.py"  # part of a task that has been run, so it stays as it was
ADDED = ("import math\n", """    poly = primitive.to_arc_poly()
    # An arc whose centre is its own start has no radius, and can't be approximated.
    for i, (start, arc) in enumerate(zip(poly.outline, poly.arc_centers)):
        if arc and math.dist(start, arc[1]) < 1e-9:
            poly.arc_centers[i] = None
    points = list(poly.approx""")
NOTE = """

This file is in pcb_checks/, with a copy in the tests/ folder of each task that needs it: Harbor gives a task's scoring container only that folder.
Change the one in pcb_checks/ and copy it to the others. tests/test_pcb_checks.py checks that they match.
\"\"\"
"""
COPIES = sorted(ROOT.glob("benchmarks/*/*/tests/copper.py"))
SCRIPTS = ["benchmarks/aoa/scoring/check_design.py", "benchmarks/aoa/scoring/cost.py", "benchmarks/aoa/scoring/review_design.py", "benchmarks/aoa/scoring/review_score.py", "benchmarks/aoa/scoring/score_job.py", "benchmarks/multimeter_interface/scoring/board_facts.py", "benchmarks/multimeter_interface/scoring/electrical_checks.py", "benchmarks/multimeter_interface/scoring/review_design.py",
           "benchmarks/led_driver/scoring/check_driver.py", "benchmarks/led_driver/scoring/buck_losses.py", "benchmarks/led_driver/scoring/review_driver.py", "benchmarks/led_driver/scoring/score_job.py", "benchmarks/led_driver/fixtures/convert_kicad.py",
           "benchmarks/mains_psu/scoring/check_supply.py", "benchmarks/mains_psu/scoring/losses.py", "benchmarks/mains_psu/scoring/review_supply.py", "benchmarks/mains_psu/scoring/score_job.py", "benchmarks/mains_psu/scoring/total_supply.py"]


def test_the_copies_are_found():
    assert FROZEN in COPIES


@pytest.mark.parametrize("copy", COPIES, ids=lambda p: p.relative_to(ROOT).as_posix())
def test_task_copies_match_the_library(copy):
    library = (ROOT / "pcb_checks/copper.py").read_text(encoding="utf-8")
    if copy == FROZEN:  # it can't read arcs with no radius, and its first comment is shorter. Otherwise it has to match
        assert all(library.count(text) == 1 for text in ADDED)
        library = library.replace(ADDED[0], "").replace(ADDED[1], "    points = list(primitive.to_arc_poly().approx")
        library = library.replace(NOTE, '"""\n')
    assert copy.read_text(encoding="utf-8") == library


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
    sys.path.insert(0, str(ROOT / "benchmarks/aoa/fixtures"))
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
    answer, found = crystal.load(d, {"yes_pf": 2, "partial_pf": 5}, "XIN", "XOUT")
    assert answer == "yes" and "expected (yes within 2 pF, partial within 5 pF)" in found and "With 4 pF assumed for the pin and track on each side" in found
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


@pytest.mark.parametrize("drop, turn, protection, answer", [
    (4, None, (0, 0), "yes"), (10, None, (0, 0), "partial"), (20, None, (0, 0), "no"),
    (2, 3, (0, 0), "partial"), (2, 8, (0, 0), "no"), (4, None, (0, 5), "left")])
def test_usb_protection_is_close_and_in_line(drop, turn, protection, answer):
    """drop: from a USB-B socket to the part. turn: the length of a branch to it. protection: where its pads are, off the ends of the tracks."""
    s = made.Spec()
    s.roles, s.chips = {"mcu": "U1", "usb": "J1"}, rp2350.CHIP
    s.add("U1", "RP2354A", {"51": ("DM", 4, 40), "52": ("DP", 0, 40), "61": ("GND", 8, 40)})
    s.add("J1", "USB-B", {"1": ("5V", -4, 0), "2": ("DM", 4, 0), "3": ("DP", 0, 0), "4": ("GND", 8, 0)})
    across = turn or 0
    pads = {name: (x + side * across + protection[0], drop + protection[1]) for name, x, side in (("DP", 0, -1), ("DM", 4, 1))}
    s.add("U2", "USBLC6-2SC6", {1: ("DP", *pads["DP"]), 3: ("DM", *pads["DM"]), 2: ("GND", 2, drop), 5: ("FUSED", 2, drop + 1)})
    s.two("F1", "500mA", "5V", "FUSED", -4, 3, 1.0)  # it still covers the 5 V from after the fuse
    for name, x, side in (("DP", 0, -1), ("DM", 4, 1)):
        if protection == (0, 0):
            s.lines += [(name, x, 0, x, 40, 0.2, "top")] + ([(name, x, drop, x + side * turn, drop, 0.2, "top")] if turn else [])
    assert usb.protection(s.design(), checklist.SHARED["usb_protection"]["limits"])[0] == answer


@pytest.mark.parametrize("name", checklist.SHARED)
def test_benchmarks_share_a_rule_and_keep_their_own_weight_and_source(name):
    aoa, meter = (next(i for i in checklist.load(ROOT / "benchmarks" / path)["items"] if i["id"] == name)
                  for path in ("aoa/scoring/checklist-system.json", "multimeter_interface/scoring/checklist-guide.json"))
    assert aoa["limits"] == meter["limits"] and aoa["headline"] == meter["headline"]
    assert meter["rule"].endswith(aoa["rule"]) and "{" not in aoa["rule"]
    assert "sources" in aoa and "show" in meter and "shared" not in aoa


@pytest.mark.parametrize("text, holes, answer", [
    ("male vertical DB-25", [(-30.55, 0), (30.55, 0)], "yes"), ("female vertical DB-25", [(-30.55, 0), (30.55, 0)], "no"),
    ("DB-25", [(-30.55, 0), (30.55, 0)], "left"), ("male vertical DB-25", [], "no"), ("male vertical DB-25", [(-30.55, 0)], "no")])
def test_connector_mates_needs_only_holes_for_the_jackscrews(text, holes, answer, monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "benchmarks/multimeter_interface/scoring"))
    monkeypatch.delitem(sys.modules, "review_design", raising=False)
    import review_design

    s = made.Spec()
    s.roles = {"dsub": "J1"}
    s.add("J1", text, {i + 1: ("GND", 2.77 * (i - 6), -1.42) if i < 13 else ("GND", 2.77 * (i - 18.5), 1.42) for i in range(25)})
    d = s.design()
    d.board.npth = [(x, y, 3.1) for x, y in holes]
    limits = next(i["limits"] for i in json.loads((ROOT / "benchmarks/multimeter_interface/scoring/checklist-interface.json").read_text(encoding="utf-8"))["items"] if i["id"] == "connector_mates")
    assert review_design.connector_mates(d, limits)[0] == answer


def test_a_persons_answer_is_read_alike_with_or_without_evidence(tmp_path):
    from pcb_checks import review

    assert review.read_settled(tmp_path) == {}
    (tmp_path / review.SETTLED).write_text('{"a": "yes", "b": {"answer": "no", "evidence": "measured by hand"}}')
    settled = review.read_settled(tmp_path)
    assert review.by_person("a", settled["a"], "one said no") == {"id": "a", "answer": "yes", "evidence": "Settled by a person. one said no", "by": "person"}
    assert review.by_person("b", settled["b"], "one said yes")["evidence"] == "measured by hand"


@pytest.fixture
def multimeter_interface_review(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "benchmarks/multimeter_interface/scoring"))
    monkeypatch.delitem(sys.modules, "review_design", raising=False)  # the AoA benchmark's has the same name
    import review_design
    yield review_design
    sys.modules.pop("review_design", None)


def test_rescoring_keeps_the_reviewers_other_answers(multimeter_interface_review):
    rules = {"title": "t", "source": "s", "items": [{"id": "a", "weight": 1}, {"id": "b", "weight": 3}, {"id": "c", "weight": 4}]}
    given = [{"id": i, "answer": "yes", "evidence": "seen"} for i in "abc"]
    found = multimeter_interface_review.scored(rules, [{"reviewer": "x", "model": "x", "items": given}] * 2, [{"id": "b", "answer": "no", "evidence": "measured", "by": "script"}],
                                     {"c": {"answer": "unclear", "evidence": "looked"}})
    items = found["runs"][0]["items"]
    assert found["score"] == 0.25 and len(found["runs"]) == 2 and found["runs"][0]["unclear"] == 1
    assert "by" not in items[0] and [i["by"] for i in items[1:]] == ["script", "person"]


@pytest.mark.parametrize("model, reviewer", [("claude-sonnet-5-6", "claude"), ("gpt-6.2-sol", "codex")])
def test_either_vendors_model_can_review_the_multimeter(model, reviewer, multimeter_interface_review, monkeypatch):
    import pymupdf

    def prepare(output, folder, kind, reference):
        (folder / "facts.md").write_text("U1 is there")
        with pymupdf.open() as document:
            document.new_page().insert_text((50, 50), "the guide")
            document.save(folder / "reference.pdf")

    def ask(who, name, system, prompt, folder, web, timeout):
        multimeter_interface_review.stages.save_usage(folder, name, {"in": 1}, 0.5, 1)
        assert (who, name, web) == (reviewer, model, False)
        codex = who == "codex"  # which may be unable to open the PDF or read a file
        assert ("U1 is there" in prompt) == ("reference-01.png" in prompt) == (folder / "reference.txt").is_file() == codex
        return json.dumps({"items": [{"id": i["id"], "answer": "yes", "evidence": "seen"} for i in rules["items"]]})

    rules = multimeter_interface_review.checklist.load(multimeter_interface_review.HERE / "checklist-guide.json")
    script = [{"id": rules["items"][0]["id"], "answer": "no", "evidence": "measured", "by": "script"}]
    monkeypatch.setattr(multimeter_interface_review, "by_script", lambda *_: (script, {}))
    monkeypatch.setattr(multimeter_interface_review, "prepare", prepare)
    monkeypatch.setattr(multimeter_interface_review.reviewing, "ask", ask)
    found = multimeter_interface_review.review(Path("unused"), "guide", model, 2)
    assert found["cost_usd"] == 1 and len(found["usage"]) == len(found["runs"]) == 2
    assert [i["answer"] for i in found["runs"][0]["items"]].count("no") == 1 and found["score"] < 1


@pytest.fixture
def two_reviewers(multimeter_interface_review, monkeypatch, tmp_path):
    """A trial with a script that settles the first item of each review, and reviewers who disagree on the last guide item."""
    given, asked = {"claude": "yes", "codex": "no"}, []

    def ask(output, kind, model, runs, rules, script, measured):
        reviewer = "claude" if model.startswith("claude") else "codex"
        asked.append((kind, reviewer))
        if given[reviewer] == "fail":
            raise RuntimeError("limit reached")
        left = [i["id"] for i in rules["items"][1:]]
        items = [{"id": i, "answer": given[reviewer] if kind == "guide" and i == left[-1] else "yes", "evidence": "seen"} for i in left]
        return [{"reviewer": reviewer, "model": model, "items": items}], [{"model": model}]

    def answer(board, checklists, checks):
        return {k: {"items": [{"id": c["items"][0]["id"], "answer": "yes", "evidence": "measured"}], "left": {}, "marks": {}} for k, c in checklists.items()}

    monkeypatch.setattr(multimeter_interface_review, "ask", ask)
    monkeypatch.setattr(multimeter_interface_review, "read_board", lambda output: None)
    monkeypatch.setattr(multimeter_interface_review.checklist, "answer", answer)
    trial = tmp_path / "job/a"
    trial.mkdir(parents=True)
    (trial / "result.json").write_text("{}")

    def run(*options):
        monkeypatch.setattr(sys, "argv", ["review_design.py", str(trial.parent), *options])
        multimeter_interface_review.main()
        return {k: json.loads(f.read_text(encoding="utf-8")) for k in multimeter_interface_review.REVIEWS if (f := trial / f"review-{k}.json").is_file()}

    return run, trial, given, asked


def test_both_reviewers_answer_and_a_person_settles_what_they_disagree_on(two_reviewers, capsys):
    run, trial, _, asked = two_reviewers
    found = run()
    [item] = found["guide"]["settle"]
    assert sorted(asked) == [("guide", "claude"), ("guide", "codex"), ("interface", "claude"), ("interface", "codex")]
    assert found["interface"]["final"] and not found["guide"]["final"] and found["guide"]["score"] < 1
    assert f"settle a/{item}:" in capsys.readouterr().out and len((trial / "review-usage.jsonl").read_text().splitlines()) == 4
    found = run("--settle", f"a/{item}=yes")
    assert found["guide"]["final"] and found["guide"]["score"] == 1 and found["guide"]["settled"] == {item: "yes"} and len(asked) == 4
    assert run("--rescore") == found and len(asked) == 4
    agreed = next(i["id"] for i in json.loads((trial / "review-interface-claude.json").read_text(encoding="utf-8"))["items"])
    found = run("--overrule", f"a/{agreed}=no: it doesn't fit")
    assert found["interface"]["settled"] == {agreed: "no"} and found["interface"]["score"] < 1 and len(asked) == 4


def test_a_failed_reviewer_is_asked_again_and_the_other_is_not(two_reviewers, capsys):
    run, _, given, asked = two_reviewers
    given["codex"] = "fail"
    assert run("--only", "guide") == {} and "guide, codex: NOT REVIEWED" in capsys.readouterr().out
    assert run("--only", "guide", "--rescore") == {} and len(asked) == 2  # which never asks anyone
    given["codex"] = "yes"
    assert run("--only", "guide")["guide"]["final"] and asked[2:] == [("guide", "codex")]


def test_a_review_by_claude_alone_is_kept_until_redone(two_reviewers, capsys):
    run, trial, _, asked = two_reviewers
    for kind in ("guide", "interface"):
        (trial / f"review-{kind}.json").write_text('{"score": 0.5, "runs": []}')
    assert run()["guide"] == {"score": 0.5, "runs": []} and not asked and "already reviewed" in capsys.readouterr().out
    assert len(run("--redo")["guide"]["runs"]) == 2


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
    names = {p.stem for folder in ("benchmarks/aoa/scoring", "benchmarks/multimeter_interface/scoring") for p in (ROOT / folder).glob("*.py")} - {p.stem for p in (ROOT / "pcb_checks").glob("*.py")}
    for path in (ROOT / "pcb_checks").glob("*.py"):
        imported = {word for line in path.read_text(encoding="utf-8").splitlines() if line.startswith(("import ", "from ")) for word in line.replace(",", " ").split()[1:]}
        assert not imported & names, path.name


def test_values_are_read_in_their_usual_forms():
    for texts, farads in ((("100nF", "100NF", "100 NF", "100N", "0402 100nF"), 100e-9), (("4u7", "4.7uF", "4U7", "4.7 µF"), 4.7e-6), (("10u 10V", "10UF 10V", "10UF"), 10e-6), (("15pF", "15 pF"), 15e-12)):
        for text in texts:
            assert values.number(text, "C") == pytest.approx(farads), text
    for text, ohms in {"4k7": 4700, "27R": 27, "27 Ohm": 27, "10kΩ": 10e3, "470": 470, "5.1k": 5100, "1M": 1e6, "100 k": 100e3, "22 R": 22, "10m": 0.01, "330 1/4W": 330}.items():
        assert values.number(text, "R") == pytest.approx(ohms), text


def test_capital_units_keep_mega_and_milli_apart():
    assert values.number("10UH", "L") == pytest.approx(10e-6)
    assert values.number("1M", "R") == 1e6 and values.number("1m", "R") == pytest.approx(1e-3)
    assert values.number("100 NP0", "C") is None


def test_resistor_part_numbers_packages_and_arrays():
    for text, ohms in {"0402WGF270JTCE": 27, "0805W8F2201T5E": 2200, "0603WAF510KT5E": 5.1, "0603WAF1002T5E": 10e3, "4D03WGJ0103T5E": 10e3,
                       "0402 27R": 27, "0603 4.7k": 4700, "1210R": 1210, "4x 100k": 100e3, "4 x 100k": 100e3, "4x100k": 100e3}.items():
        assert values.number(text, "R") == pytest.approx(ohms), text
    for text in ("0402", "0805XYZ1234", "RC0402FR-0727RL"):
        assert values.number(text, "R") is None, text


def test_a_design_by_its_copper_follows_breaks_and_shorts_and_not_the_netlist():
    def pad(ref, pin, net, x):
        return {"ref": ref, "pin": pin, "net": net, "x": x, "y": 0.0, "side": "top"}

    class Copper:
        """Pieces 10 mm wide, and no copper from 50 mm on."""
        def group_at(self, x, y, side):
            return int(x // 10) if x < 50 else None
    pads = [pad("U1", "1", "A", 1), pad("U1", "2", "A", 11), pad("U2", "1", "B", 2), pad("U3", "1", "GND", 21), pad("U3", "1", "GND", 31), pad("U4", "1", "GND", 32),
            pad("U5", "1", "GND", 60), pad("U6", "1", "", 41)]
    d = design.Design(pads, {}, {}, Copper())
    wired = d.by_copper()
    assert wired.of["U1"]["1"] != wired.of["U1"]["2"]  # one net, broken
    assert wired.of["U1"]["1"] == wired.of["U2"]["1"]  # two nets, shorted
    assert wired.of["U3"]["1"] == wired.of["U4"]["1"] == wired.ground  # joined by two pads of one pin
    assert wired.of["U5"]["1"] != wired.ground and wired.of["U6"]["1"]
    assert wired.pins_on(wired.ground) == [("U3", "1"), ("U4", "1")]
    assert d.of["U1"] == {"1": "A", "2": "A"} and d.ground == "GND"


def test_a_resistor_array_is_four_resistors():
    pads = [{"ref": "RN1", "pin": str(n), "net": net, "x": 0.0, "y": 0.0, "side": "top"} for n, net in enumerate("ABCDEFGH", 1) if net != "F"]  # an open pin with no row
    d = design.Design(pads, {"RN1": {"value": "4x 22R"}}, {})
    assert d.across("A") == [("RN1", "H")] and d.across("E", "R") == [("RN1", "D")] and d.across("C") == [] and d.across("A", "C") == []
    assert d.value("RN1") == 22
    assert design.Design(pads, {}, {}).across("A") == []  # not in the BOM, so not fitted


def test_parts_that_need_a_person_have_no_pinout_or_voltage():
    sys.path.insert(0, str(ROOT / "benchmarks/multimeter_interface/scoring"))
    import known_parts
    from pcb_checks import parts

    for text in ("SN74LVC2G17DBVR", "74LVC3G14DC"):
        assert parts.find(known_parts.LOGIC, text) is None
    assert parts.find(known_parts.LOGIC, "SN74HCT14D") and parts.find(known_parts.LOGIC, "74LVC07APW")
    _, volts = parts.find(known_parts.REGULATORS, "TLV75801PDBVR")
    assert not re.search(volts, "TLV75801PDBVR") and re.search(volts, "TLV75533PDBVR").groups() == ("3", "3")
    pins, volts = parts.find(known_parts.REGULATORS, "AP2204K-5.0TRG1")
    assert pins == ("1", "2", "5", "3") and re.search(volts, "AP2204K-5.0TRG1").groups() == ("5", "0") and not re.search(volts, "AP2204K-ADJTRG1")
    assert parts.find(known_parts.SWITCHES, "TPS22918DBVR") == ("1", "2", "6", "3")


GERBER = "%FSLAX46Y46*%\n%MOMM*%\n%LPD*%\nG75*\n%ADD10C,0.2*%\nD10*\n"


def board(path, body):
    with zipfile.ZipFile(path / "gerbers.zip", "w") as z:
        z.writestr("board-F_Cu.gbr", GERBER + body + "M02*\n")
    return path / "gerbers.zip"


def test_curved_tracks_have_their_real_length(tmp_path):
    tracks = layout.read_tracks(board(tmp_path, "X3000000Y0D02*\nG03X0Y3000000I-3000000J0D01*\n"))
    assert sum(math.dist(t[1:3], t[3:5]) for t in tracks) == pytest.approx(1.5 * math.pi, rel=0.01)
    assert tracks[0][1:3] == (3, 0) and tracks[-1][3:5] == (0, 3) and all(a[3:5] == b[1:3] for a, b in zip(tracks, tracks[1:]))
    assert all(math.hypot(*t[1:3]) == pytest.approx(3, abs=0.001) for t in tracks)


def test_an_arc_with_no_radius_does_not_stop_the_board_from_being_read(tmp_path):
    region = "G36*\nX0Y0D02*\nG01X5000000Y0D01*\nG03X5000000Y0I0J0D01*\nG01X5000000Y5000000D01*\nX0Y5000000D01*\nX0Y0D01*\nG37*\n"
    archive = board(tmp_path, region + "X9000000Y0D02*\nG03X9000000Y0I0J0D01*\n")
    assert sum(p.area for p in copper.Board(archive).copper["top"]) == pytest.approx(25 + math.pi * 0.01, abs=0.01)
    assert layout.read_tracks(archive)


def test_two_drills_on_one_copy_keep_their_sizes():
    copy = BoardCopy.__new__(BoardCopy)
    copy.roles, copy.files = {"npth": "n.drl"}, {"n.drl": "M48\nMETRIC\nT1C0.800\n%\nT1\nX0.0Y0.0\nM30\n"}
    copy.drill("npth", 1, 1, 3.2)
    copy.drill("npth", 2, 2, 1.0)
    holes = {(o.x, o.y): o.aperture.diameter for o in copper.ExcellonFile.from_string(copy.files["n.drl"]).objects}
    assert holes == {(0, 0): 0.8, (1, 1): 3.2, (2, 2): 1.0}


def test_board_facts_carries_on_after_an_incomplete_board(tmp_path, monkeypatch):
    sys.path.insert(0, str(ROOT / "benchmarks/multimeter_interface/scoring"))
    import board_facts

    for name in ("a", "b"):
        output = tmp_path / name / "artifacts/app/output"
        output.mkdir(parents=True)
        (tmp_path / name / "result.json").write_text("{}")
        (output / "bom.csv").write_text("ref,lcsc\n")
        (output / "design.json").write_text("{}")
    figures = {"width_mm": 1.0, "height_mm": 1.0, "area_cm2": 0.01}
    monkeypatch.setattr(board_facts, "PRICES", tmp_path / "prices.json")
    monkeypatch.setattr(board_facts, "cost", lambda output, prices: ({"total_usd": 1, "without_dsub_usd": 1, "parts": 1}, []))
    monkeypatch.setattr(board_facts, "size", lambda output: figures if "/b/" in output.as_posix() else {}["no outline"])
    monkeypatch.setattr(sys, "argv", ["board_facts.py", str(tmp_path)])
    board_facts.main()
    assert not (tmp_path / "a/board-facts.json").exists() and (tmp_path / "b/board-facts.json").is_file()


@pytest.mark.parametrize("config, scripts", [
    ("multimeter_interface", ["benchmarks/multimeter_interface/scoring/review_design.py", "benchmarks/multimeter_interface/scoring/electrical_checks.py", "benchmarks/multimeter_interface/scoring/board_facts.py", "summarise.py"]),
    ("aoa", ["benchmarks/aoa/scoring/score_job.py", "summarise.py"])])
def test_exported_readme_lists_every_scoring_step_in_order(config, scripts, tmp_path):
    subprocess.run([sys.executable, str(ROOT / "export_benchmark.py"), "--config", f"benchmarks/{config}/bench.yaml", "--out", str(tmp_path / "out")], cwd=ROOT, check=True)
    readme = (tmp_path / "out/README.md").read_text(encoding="utf-8").split("## Run it again")[1]
    places = [readme.index(f"uv run {s}") for s in scripts]
    assert places == sorted(places)
    assert readme.count("uv run ") == len(scripts)


def test_solartron_cap_applies_to_the_review_with_the_fault_and_never_raises():
    sys.path.insert(0, str(ROOT / "benchmarks/multimeter_interface/scoring"))
    from electrical_checks import capped

    fatal = {"fatal": [{"review": "guide"}]}
    assert (capped(fatal, "guide", 0.9), capped(fatal, "guide", 0.3), capped(fatal, "guide", None)) == (0.5, 0.3, None)
    assert capped(fatal, "interface", 0.9) == 0.9
    assert capped({"fatal": [{"review": "both"}]}, "interface", 0.9) == 0.5


def test_usb_pair_is_followed_without_a_stackup():
    """Half of D+ has D- beside it. The impedance and the ground can't be known, so nothing is said or marked about them."""
    s = made.Spec()
    s.roles, s.chips = {"mcu": "U1", "usb": "J1"}, rp2350.CHIP
    s.add("U1", "RP2354A", {"51": ("DM", 0.5, 40), "52": ("DP", 0, 40), "61": ("GND", 8, 40)})
    s.add("J1", "USB-B", {"1": ("5V", -4, 0), "2": ("DM", 5, 0), "3": ("DP", 0, 0), "4": ("GND", 8, 0)})
    s.lines += [("DP", 0, 0, 0, 40, 0.2, "top"), ("DM", 5, 0, 5, 20, 0.2, "top"), ("DM", 5, 20, 0.5, 20, 0.2, "top"), ("DM", 0.5, 20, 0.5, 40, 0.2, "top")]
    d = s.design()
    d.stackup = []
    d.start_marks()
    answer, found = usb.routing(d, checklist.SHARED["usb_routing"]["limits"])
    assert answer == "left" and re.search(r"beside D- for (49|50|51)% of that:", found) and "ohm" not in found
    assert "no ground" not in json.dumps(getattr(d, "marks", []), default=str)
