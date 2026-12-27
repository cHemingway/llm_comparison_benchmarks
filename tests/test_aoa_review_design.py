"""The reviewers' part of an AoA board's design review, with made-up reviewers in place of Claude and Codex.

    uv run --with shapely --with gerbonara --with matplotlib --with pymupdf --with pytest pytest tests/test_aoa_review_design.py
"""

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]
sys.path[:0] = [str(ROOT / "aoa"), str(ROOT / "aoa/fixtures")]
pytest.importorskip("check_design")  # until the checklists are merged
import check_design  # noqa: E402
import review_design  # noqa: E402
import review_score  # noqa: E402


@pytest.fixture
def trial(tmp_path, monkeypatch):
    left = {"nrf5340": {"hfxo_crystal": "read its datasheet"}, "system": {"switch_speed": "", "switch_dc": ""}}
    items = {k: review_score.load(ROOT / f"aoa/checklist-{k}.json")["items"] for k in left}
    script = {k: {"items": [{"id": i["id"], "answer": "n/a", "evidence": ""} for i in items[k] if i["id"] not in left[k]], "left": left[k]} for k in left}
    (tmp_path / "netlist.csv").write_text("")
    monkeypatch.setattr(check_design, "read", lambda output: None)
    monkeypatch.setattr(check_design, "answer", lambda *args: script)
    monkeypatch.setattr(review_design, "prepare", lambda output, design, notes, folder: folder.mkdir(exist_ok=True))
    monkeypatch.setattr(sys, "argv", ["review_design.py", str(tmp_path)])
    return tmp_path


def reply(prompt: str, answer: str) -> str:
    names = [n for n in ("hfxo_crystal", "switch_speed", "switch_dc") if f"- {n}:" in prompt]
    return "Here it is: " + json.dumps({"items": [{"id": n, "answer": answer, "evidence": "e"} for n in names]})


def test_two_reviewers_make_one_score(trial, monkeypatch):
    monkeypatch.setattr(review_design, "ask", lambda reviewer, model, prompt, folder: reply(prompt, "yes" if reviewer == "claude" else "partial"))
    review_design.main()
    result = json.loads((trial / "review-system.json").read_text())
    assert result["score"] == 0.75 and result["final"] and result["agreement"] == 0


def test_no_score_until_both_have_answered_and_a_rerun_carries_on(trial, monkeypatch):
    asked = []

    def ask(reviewer, model, prompt, folder):
        asked.append(reviewer)
        if reviewer == "codex" and len(asked) <= 4:
            raise RuntimeError("no login")
        return reply(prompt, "yes")
    monkeypatch.setattr(review_design, "ask", ask)
    review_design.main()
    assert not (trial / "review-system.json").exists()
    review_design.main()
    assert json.loads((trial / "review-system.json").read_text())["score"] == 1
    assert asked.count("claude") == 2 and asked.count("codex") == 4


def test_a_missing_answer_is_an_error():
    with pytest.raises(ValueError, match="switch_dc"):
        review_design.read_reply('{"items": [{"id": "switch_speed", "answer": "yes"}]}', ["switch_speed", "switch_dc"])
