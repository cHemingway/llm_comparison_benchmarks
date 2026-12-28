"""uv run --with gerbonara==1.6.3 --with shapely==2.1.2 --with pytest pytest tests/test_pcb_checks.py"""

import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from pcb_checks import files, parts, scoring, values  # noqa: E402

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
    assert len(parts.RP2350_PINS) == 61
    assert [p for p in range(62) if parts.rp2350_gpio(str(p))] == [*range(2, 6), *range(7, 11), *range(12, 20), 27, 28, 29, *range(31, 38), *range(40, 44)]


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
