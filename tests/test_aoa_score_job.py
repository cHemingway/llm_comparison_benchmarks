"""One command that prices, reviews and totals a job, with made-up reviewers and prices.

    uv run --with shapely --with gerbonara --with matplotlib --with pymupdf --with pytest pytest tests/test_aoa_score_job.py
"""

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]
sys.path[:0] = [str(ROOT / "benchmarks/aoa/scoring"), str(ROOT / "benchmarks/aoa/fixtures")]
pytest.importorskip("check_design")  # until the checklists are merged
import check_design  # noqa: E402
import cost  # noqa: E402
import score_job  # noqa: E402
from pcb_checks import checklist, review  # noqa: E402

LEFT = {"nrf5340": {"hfxo_crystal": ""}, "system": {"switch_speed": "", "switch_dc": ""}}


@pytest.fixture
def job(tmp_path, monkeypatch):
    """Two finished trials, and one whose model left no board."""
    items = {k: checklist.load(ROOT / f"benchmarks/aoa/scoring/checklist-{k}.json")["items"] for k in LEFT}
    script = {k: {"items": [{"id": i["id"], "answer": "n/a", "evidence": ""} for i in items[k] if i["id"] not in LEFT[k]], "left": LEFT[k]} for k in LEFT}
    (tmp_path / "result.json").write_text("{}")
    for name in ("a", "b", "empty"):
        (tmp_path / name / "verifier").mkdir(parents=True)
        agent = {"model_name": f"maker/model-{name}", "kwargs": {"reasoning_effort": "high"}}
        (tmp_path / name / "result.json").write_text(json.dumps({"config": {"agent": agent}}))
        (tmp_path / name / "verifier/reward.txt").write_text("0.0" if name == "empty" else "0.7")
        (tmp_path / name / "verifier/angles.json").write_text(json.dumps({"mean_error": 30.0 if name == "empty" else 5.0}))
        output = tmp_path / name / "artifacts/app/output"
        output.mkdir(parents=True)
        for file in score_job.NEEDED if name != "empty" else ():
            (output / file).write_text("")
        if name != "empty":
            (tmp_path / name / "hidden.json").write_text('{"marks": 0.2}')
    monkeypatch.setattr(check_design, "read", lambda output: None)
    monkeypatch.setattr(check_design, "answer", lambda *args: script)
    monkeypatch.setattr(review, "prepare", lambda output, design, notes, folder: (folder.mkdir(exist_ok=True), (folder / "facts.md").write_text("facts")))
    monkeypatch.setattr(cost.cost, "update_prices", lambda codes, prices, path: None)
    monkeypatch.setattr(cost.cost, "price", lambda output, prices, boards, marks: {"unit_usd": 32.5, "marks": 0.5, "missing": [], "library_unknown": []})
    return tmp_path


@pytest.fixture
def asked(monkeypatch):
    """Both reviewers say yes to everything, except that they split on trial b's switch speed."""
    calls = []

    def ask(reviewer, model, system, prompt, folder):
        calls.append((folder.parent.name, reviewer))
        split = folder.parent.name == "b" and reviewer == "codex"
        names = [n for left in LEFT.values() for n in left if f"- {n}:" in prompt]
        return json.dumps({"items": [{"id": n, "answer": "no" if split and n == "switch_speed" else "yes", "evidence": f"{reviewer} looked"} for n in names]})
    monkeypatch.setattr(review, "ask", ask)
    return calls


def run(monkeypatch, *args) -> int:
    monkeypatch.setattr(sys, "argv", ["score_job.py", *map(str, args)])
    try:
        score_job.main()
    except SystemExit as stop:
        return stop.code
    return 0


def read(path: Path) -> dict:
    return json.loads(path.read_text())


def test_scores_a_job_and_lists_what_to_settle(job, asked, monkeypatch, capsys):
    assert run(monkeypatch, job) == 1
    shown = capsys.readouterr().out
    assert read(job / "a/total.json")["total"] == pytest.approx(0.3 * 0.7 + 0.1 * 0.2 + 0.4 + 0.2 * 0.5)
    assert read(job / "b/total.json")["total"] is None
    assert read(job / "empty/total.json")["total"] == 0 and "empty" not in {name for name, _ in asked}
    assert "settle b/switch_speed:" in shown and "codex says no: codex looked" in shown and "settle a/" not in shown
    assert "model-b high" in shown and "($32.50)" in shown and "from verifier/" in shown and "the rule: Each antenna switch" in shown


def test_settling_finishes_the_job_without_asking_again(job, asked, monkeypatch, capsys):
    run(monkeypatch, job)
    before = len(asked)
    assert run(monkeypatch, job, "--settle", "b/switch_speed=yes") == 0
    assert len(asked) == before
    assert read(job / "b/total.json")["total"] == pytest.approx(0.73)
    assert "settled by hand: switch_speed=yes" in capsys.readouterr().out
    assert read(job / "b/review-system.json")["settled"] == {"switch_speed": "yes"}
    for one in read(job / "b/review-system.json")["runs"]:
        [item] = [i for i in one["items"] if i["id"] == "switch_speed"]
        assert (item["answer"], item["by"]) == ("yes", "person") and "codex said no: codex looked" in item["evidence"]
    assert read(job / "b/review-system-codex.json")["items"][0]["answer"] == "no"  # what the reviewer said is kept
    assert run(monkeypatch, job) == 0  # and it stays settled
    assert run(monkeypatch, job, "--settle", "b/switch_speed=no") == 0  # a person may change their mind
    assert read(job / "b/total.json")["total"] < 0.73


@pytest.mark.parametrize("text", ["b/switch_dc=yes", "b/switch_speed=maybe", "c/switch_speed=yes", "switch_speed=yes"])
def test_a_wrong_settlement_is_refused(job, asked, monkeypatch, text):
    run(monkeypatch, job)
    assert run(monkeypatch, job, "--settle", text) == 2
    assert not (job / "b/settled.json").exists()


def test_a_failed_review_is_asked_for_again(job, asked, monkeypatch, capsys):
    works = review.ask

    def limited(reviewer, model, system, prompt, folder):
        if reviewer == "codex":
            raise RuntimeError("usage limit")
        return works(reviewer, model, system, prompt, folder)
    monkeypatch.setattr(review, "ask", limited)
    assert run(monkeypatch, job / "a") == 1
    assert "usage limit" in capsys.readouterr().out and not (job / "a/total.json").exists()
    monkeypatch.setattr(review, "ask", works)
    assert run(monkeypatch, job / "a") == 0
    assert asked.count(("a", "claude")) == 2 and asked.count(("a", "codex")) == 2


def test_the_hidden_test_must_have_been_run(job, asked, monkeypatch, capsys):
    (job / "a/hidden.json").unlink()
    assert run(monkeypatch, job / "a") == 1
    assert "no hidden.json" in capsys.readouterr().out and read(job / "a/total.json")["total"] is None
    assert run(monkeypatch, job / "a", "--no-hidden") == 0  # a pilot run: angle error is 40%
    assert read(job / "a/total.json")["total"] == pytest.approx(0.78) and "hidden" not in capsys.readouterr().out.split("trial ")[1]


def test_other_angle_scores_can_be_used(job, asked, monkeypatch):
    (job / "a/again").mkdir()
    (job / "a/again/reward.txt").write_text("1.0")
    (job / "a/again/angles.json").write_text('{"mean_error": 2.0}')
    assert run(monkeypatch, job / "a", "--angles", "again") == 0
    assert read(job / "a/total.json")["parts"]["angle"] == 1


def test_output_with_symbols_can_be_redirected(job, asked, monkeypatch):
    import io
    piped = io.TextIOWrapper(io.BytesIO(), encoding="cp1252")  # as Python opens it on Windows
    answer = review.ask
    monkeypatch.setattr(review, "ask", lambda *args: answer(*args).replace("looked", "measured 50 \u03a9"))
    monkeypatch.setattr(sys, "stdout", piped)
    assert run(monkeypatch, job) == 1
    piped.flush()
    assert "50 \u03a9" in piped.buffer.getvalue().decode()
