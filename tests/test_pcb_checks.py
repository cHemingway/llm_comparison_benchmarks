"""uv run --with gerbonara==1.6.3 --with shapely==2.1.2 --with pytest pytest tests/test_pcb_checks.py"""

import math
import re
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from pcb_checks import copper, files, layout, parts, scoring, values  # noqa: E402
from pcb_checks.faults import BoardCopy  # noqa: E402

FROZEN = ROOT / "circuitgen/solartron/tests/copper.py"  # part of a task that has been run, so it stays as it was
ADDED = ("import math\n", """    poly = primitive.to_arc_poly()
    # An arc whose centre is its own start has no radius, and can't be approximated.
    for i, (start, arc) in enumerate(zip(poly.outline, poly.arc_centers)):
        if arc and math.dist(start, arc[1]) < 1e-9:
            poly.arc_centers[i] = None
    points = list(poly.approx""")
COPIES = sorted(ROOT.glob("*/*/tests/copper.py"))
SCRIPTS = ["aoa/scoring/check_design.py", "aoa/scoring/cost.py", "aoa/scoring/review_design.py", "aoa/scoring/review_score.py", "aoa/scoring/score_job.py", "circuitgen/board_facts.py", "circuitgen/electrical_checks.py", "circuitgen/review_design.py"]


def test_the_copies_are_found():
    assert FROZEN in COPIES


@pytest.mark.parametrize("copy", COPIES, ids=lambda p: p.relative_to(ROOT).as_posix())
def test_task_copies_match_the_library(copy):
    library = (ROOT / "pcb_checks/copper.py").read_text(encoding="utf-8")
    if copy == FROZEN:  # it can't read arcs with no radius, and otherwise has to match
        assert all(library.count(text) == 1 for text in ADDED)
        library = library.replace(ADDED[0], "").replace(ADDED[1], "    points = list(primitive.to_arc_poly().approx")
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
    assert len(parts.RP2350_PINS) == 61
    assert [p for p in range(62) if parts.rp2350_gpio(str(p))] == [*range(2, 6), *range(7, 11), *range(12, 20), 27, 28, 29, *range(31, 38), *range(40, 44)]


def test_the_two_value_readers_agree_on_ordinary_values():
    for text in ("100nF", "4u7", "4.7uF", "15pF", "2.2 uF", "10u 10V", "100NF", "10UF", "4U7", "100 NF", "10UF 10V", "100N"):
        assert values.farads(text) == pytest.approx(values.number(text, "C"))
    for text in ("4k7", "27R", "470", "5.1k", "1M", "100 k", "5.1 k", "22 R", "10m"):
        assert values.ohms(text) == pytest.approx(values.number(text, "R"))


def test_capital_units_keep_mega_and_milli_apart():
    assert values.number("10UH", "L") == pytest.approx(10e-6)
    assert values.number("1M", "R") == 1e6 and values.number("1m", "R") == pytest.approx(1e-3)
    assert values.number("100 NP0", "C") is None


def test_resistor_part_numbers():
    for text, ohms in {"0402WGF270JTCE": 27, "0805W8F2201T5E": 2200, "0603WAF510KT5E": 5.1, "0603WAF1002T5E": 10e3, "4D03WGJ0103T5E": 10e3,
                       "0402 27R": 27, "0603 4.7k": 4700, "1210R": 1210, "4x 100k": 100e3, "330 1/4W": 330}.items():
        assert values.ohms(text) == pytest.approx(ohms), text
    for text in ("0402", "0805XYZ1234", "RC0402FR-0727RL"):
        assert values.ohms(text) is None, text


def test_parts_that_need_a_person_have_no_pinout_or_voltage():
    for text in ("SN74LVC2G17DBVR", "74LVC3G14DC"):
        assert parts.find(parts.LOGIC, text) is None
    assert parts.find(parts.LOGIC, "SN74HCT14D") and parts.find(parts.LOGIC, "74LVC07APW")
    _, volts = parts.find(parts.REGULATORS, "TLV75801PDBVR")
    assert not re.search(volts, "TLV75801PDBVR") and re.search(volts, "TLV75533PDBVR").groups() == ("3", "3")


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
    sys.path.insert(0, str(ROOT / "circuitgen"))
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
    ("circuitgen", ["circuitgen/review_design.py", "circuitgen/electrical_checks.py", "circuitgen/board_facts.py", "summarise.py"]),
    ("aoa", ["aoa/scoring/score_job.py", "summarise.py"])])
def test_exported_readme_lists_every_scoring_step_in_order(config, scripts, tmp_path):
    subprocess.run([sys.executable, str(ROOT / "export_benchmark.py"), "--config", f"{config}/bench.yaml", "--out", str(tmp_path / "out")], cwd=ROOT, check=True)
    readme = (tmp_path / "out/README.md").read_text(encoding="utf-8").split("## Run it again")[1]
    places = [readme.index(f"uv run {s}") for s in scripts]
    assert places == sorted(places)


def test_solartron_cap_applies_to_the_review_with_the_fault_and_never_raises():
    sys.path.insert(0, str(ROOT / "circuitgen"))
    from electrical_checks import capped

    fatal = {"fatal": [{"review": "guide"}]}
    assert (capped(fatal, "guide", 0.9), capped(fatal, "guide", 0.3), capped(fatal, "guide", None)) == (0.5, 0.3, None)
    assert capped(fatal, "interface", 0.9) == 0.9
    assert capped({"fatal": [{"review": "both"}]}, "interface", 0.9) == 0.5
