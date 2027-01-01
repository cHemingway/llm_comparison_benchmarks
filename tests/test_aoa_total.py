"""How the parts of an AoA board's score go together.

    uv run --with pytest pytest tests/test_aoa_total.py
"""

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "benchmarks/aoa/scoring"))
import total  # noqa: E402

GOOD = {"score": 0.9, "fatal": [], "settle": {}, "final": True}


def test_weights():
    result = total.total(0.7, 5.0, [GOOD, {**GOOD, "score": 0.7}], 0.5, 0.6)
    assert result["total"] == pytest.approx(0.3 * 0.7 + 0.1 * 0.6 + 0.4 * 0.8 + 0.2 * 0.5)
    assert result["failed"] == []


def test_pilot_runs_have_no_hidden_test():
    result = total.total(0.7, 5.0, [GOOD, {**GOOD, "score": 0.7}], 0.5, weights=total.WITHOUT_HIDDEN)
    assert result["total"] == pytest.approx(0.4 * 0.7 + 0.4 * 0.8 + 0.2 * 0.5) and "hidden" not in result["parts"]
    assert all(sum(w.values()) == pytest.approx(1) for w in (total.WEIGHTS, total.WITHOUT_HIDDEN))


def test_a_fatal_fault_fails_the_board_and_keeps_its_parts():
    result = total.total(1.0, 2.0, [GOOD, {**GOOD, "fatal": ["wifi_supply"]}], 1.0, 1.0)
    assert result["total"] == 0
    assert result["failed"] == ["fatal fault: wifi_supply"]
    assert result["without_failing"] == pytest.approx(0.96) and result["parts"]["review"] == pytest.approx(0.9)


@pytest.mark.parametrize("error, fails", [(9.9, False), (10.0, True), (30.0, True)])
def test_useless_direction_finding_fails(error, fails):
    assert bool(total.total(0.0, error, [GOOD, GOOD], 1.0, 1.0)["failed"]) == fails


@pytest.mark.parametrize("reviews, cost, hidden", [
    ([GOOD, GOOD], None, 1.0), ([GOOD, GOOD], 1.0, None), ([GOOD, {**GOOD, "final": False}], 1.0, 1.0),
    ([GOOD, {**GOOD, "score": None}], 1.0, 1.0)])
def test_no_total_until_everything_is_known(reviews, cost, hidden):
    assert total.total(0.7, 5.0, reviews, cost, hidden)["total"] is None


def test_reads_a_trial_folder(tmp_path, monkeypatch):
    (tmp_path / "verifier").mkdir()
    (tmp_path / "verifier/reward.txt").write_text("0.7000\n")
    for name, content in {"verifier/angles.json": {"mean_error": 5.0}, "cost.json": {"marks": 0.5}, "hidden.json": {"marks": 0.2},
                          "review-nrf5340.json": GOOD, "review-system.json": GOOD}.items():
        (tmp_path / name).write_text(json.dumps(content))
    monkeypatch.setattr(sys, "argv", ["total.py", str(tmp_path)])
    total.main()
    assert json.loads((tmp_path / "total.json").read_text())["total"] == pytest.approx(0.69)
    assert "hidden" not in (tmp_path / "total.json").read_text()

    (tmp_path / "verifier-new").mkdir()
    (tmp_path / "verifier-new/reward.txt").write_text("1.0")
    (tmp_path / "verifier-new/angles.json").write_text('{"mean_error": 2.0}')
    monkeypatch.setattr(sys, "argv", ["total.py", str(tmp_path), "--angles", "verifier-new"])
    total.main()
    result = json.loads((tmp_path / "total.json").read_text())
    assert result["total"] == pytest.approx(0.78) and result["angle_from"] == "verifier-new"

    monkeypatch.setattr(sys, "argv", ["total.py", str(tmp_path), "--angles", "verifier-new", "--no-hidden"])
    total.main()
    assert json.loads((tmp_path / "total.json").read_text())["total"] == pytest.approx(0.86)
