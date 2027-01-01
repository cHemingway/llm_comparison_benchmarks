"""The reviewers' part, with made-up reviewers in place of Claude and Codex.

    uv run --with pytest --with shapely==2.1.2 --with gerbonara==1.6.3 --with cadquery-ocp-novtk --with matplotlib --with pymupdf pytest tests/test_mains_psu_review.py
"""

import json
import re
import sys

import pytest
from test_mains_psu_scoring import mains_check, make, total  # noqa: F401  (make is a fixture)

pymupdf = pytest.importorskip("pymupdf")
import review_supply  # noqa: E402
from pcb_checks import review  # noqa: E402


@pytest.fixture
def board(make, monkeypatch):  # noqa: F811
    output = make([(5, 5, 25, 5, 1)], bodies=[("RV1", "cylinder", 10, 8, 2, 5, 3, 3, "x", "insulating", "")]).output
    for name, text in (("schematic.pdf", "schematic"), ("calculations.pdf", "Designed by Claude\n" + "The reservoir falls to 250 V.\n" * 10)):
        document = pymupdf.open()
        document.new_page().insert_text((50, 50), text)
        document.save(output / name)
    (output / "README.md").write_text("Made by GPT-6.3\nGlue RV1 down.")
    monkeypatch.setattr(review.cost, "fetch", lambda url: pytest.fail("no part here has an LCSC number"))
    return output


def answering(answers: dict, asked: list):
    """answers: by reviewer and item, for what isn't a yes."""
    def ask(reviewer, model, system, prompt, folder):
        asked.append((reviewer, system, prompt, sorted(p.name for p in folder.iterdir())))
        names = re.findall(r"^- (\w+): ", prompt[prompt.index("\nChecklist:"):], re.MULTILINE)
        return json.dumps({"items": [{"id": n, "answer": answers.get((reviewer, n), "yes"), "evidence": "e"} for n in names]})
    return ask


def test_preparing_asks_nobody(board, tmp_path, monkeypatch):
    monkeypatch.setattr(review, "ask", lambda *_: pytest.fail("a reviewer was asked"))
    monkeypatch.setattr(sys, "argv", ["review_supply.py", str(board), "--results", str(tmp_path / "r"), "--prepare"])
    review.command(review_supply.__doc__, review_supply.review)
    files = tmp_path / "r" / "review-files"
    assert {"facts.md", "bodies.png", "calculations.txt", "notes.txt", "near-RV1-top.png", "schematic-1.png"} >= {p.name for p in files.iterdir()} - {"board-top.png", "board-bottom.png"}
    facts = (files / "facts.md").read_text(encoding="utf-8")
    assert "BULK: 250 to 358 V" in facts and "cylinder along x" in facts and "RV1: no LCSC number" in facts
    assert (files / "notes.txt").read_text() == "Glue RV1 down."
    assert "Claude" not in (files / "calculations.txt").read_text() and "250 V" in (files / "calculations.txt").read_text()


def test_two_reviews_make_a_verdict(board, tmp_path, monkeypatch):
    asked, results = [], tmp_path / "r"
    monkeypatch.setattr(review, "ask", answering({("claude", "fuse"): "no", ("codex", "fuse"): "no", ("codex", "single_faults"): "no", ("codex", "stacking"): "partial"}, asked))
    review_supply.review(board, results)
    assert len(asked) == 4 and all("live, in a closed" in system for _, system, _, _ in asked)
    script = json.loads((results / "script.json").read_text())
    safety, function = (total.verdict(kind, script[kind], results) for kind in ("safety", "function"))
    assert safety["passes"] is False and safety["failed"] == ["fuse"]
    assert json.loads((results / "review-safety.json").read_text())["settle"] == {"single_faults": ["yes", "no"]}
    assert function["passes"] is True


def test_disagreement_waits_for_a_person(board, tmp_path, monkeypatch):
    asked, results = [], tmp_path / "r"
    monkeypatch.setattr(review, "ask", answering({("codex", "single_faults"): "no"}, asked))
    review_supply.review(board, results)
    script = json.loads((results / "script.json").read_text())
    assert total.verdict("safety", script["safety"], results) == {"passes": None, "failed": [], "needs": "single_faults"}
    (results / review.SETTLED).write_text('{"single_faults": "yes"}')
    review_supply.review(board, results)
    assert len(asked) == 4 and total.verdict("safety", script["safety"], results)["passes"] is True


def test_partial_needs_every_reviewer(board, tmp_path, monkeypatch):
    def verdict(who, results):
        monkeypatch.setattr(review, "ask", answering({(r, "surge_clamp"): "partial" for r in who} | {(r, "stacking"): "partial" for r in ("claude", "codex")}, []))
        review_supply.review(board, results)
        return total.verdict("safety", json.loads((results / "script.json").read_text())["safety"], results)
    assert verdict(["claude"], tmp_path / "one") == {"passes": True, "failed": []}
    assert verdict(["claude", "codex"], tmp_path / "both") == {"passes": True, "failed": [], "partial": ["surge_clamp"]}


def test_the_scripts_failure_stands(make, tmp_path, monkeypatch):  # noqa: F811
    supply = make([(5, 5, 5, 11.2, 2)])
    script = review_supply.checklist.answer(supply, mains_check.lists(), mains_check.CHECKS)
    assert total.verdict("safety", script["safety"], tmp_path)["failed"][0].startswith("board_spacing: ")


def test_one_item_is_asked_again(board, tmp_path, monkeypatch):
    asked, results = [], tmp_path / "r"
    with pytest.raises(ValueError, match="not reviewed in full"):
        review_supply.review(board, results, only={"single_faults"})
    monkeypatch.setattr(review, "ask", answering({(r, "single_faults"): "no" for r in ("claude", "codex")} | {("claude", "stacking"): "partial"}, asked))
    review_supply.review(board, results)
    before = {p.name: p.read_text(encoding="utf-8") for p in results.glob("*.json")}
    old = json.loads(before["review-safety-codex.json"])
    old["items"].append({"id": "dropped_rule", "answer": "no", "evidence": "e"})
    (results / "review-safety-codex.json").write_text(json.dumps(old))
    asked.clear()
    monkeypatch.setattr(review, "ask", answering({}, asked))
    scores, _ = review_supply.review(board, results, only={"single_faults"})
    assert len(asked) == 2 and all(p[p.index("\nChecklist:"):].count("\n- ") == 1 and "- single_faults: " in p for _, _, p, _ in asked)
    given = {r: {a["id"]: a["answer"] for a in json.loads((results / f"review-safety-{r}.json").read_text())["items"]} for r in ("claude", "codex")}
    assert given["claude"]["single_faults"] == given["codex"]["single_faults"] == "yes" and given["claude"]["stacking"] == "partial"
    assert "dropped_rule" not in given["codex"] and scores["safety"]["fatal"] == []
    assert all((results / n).read_text(encoding="utf-8") == before[n] for n in ("script.json", "marks.json", "review-function-claude.json"))
    with pytest.raises(ValueError, match="no such item"):
        review_supply.review(board, results, only={"typo"})
