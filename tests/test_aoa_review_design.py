"""The reviewers' part of an AoA board's design review, with made-up reviewers in place of Claude and Codex.

    uv run --with shapely --with gerbonara --with matplotlib --with pymupdf --with pytest pytest tests/test_aoa_review_design.py
"""

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]
sys.path[:0] = [str(ROOT / "benchmarks/aoa/scoring"), str(ROOT / "benchmarks/aoa/fixtures")]
pytest.importorskip("check_design")  # until the checklists are merged
import check_design  # noqa: E402
import review_design  # noqa: E402
from pcb_checks import checklist, review  # noqa: E402


@pytest.fixture
def trial(tmp_path, monkeypatch):
    left = {"nrf5340": {"hfxo_crystal": "read its datasheet"}, "system": {"switch_speed": "", "switch_dc": ""}}
    items = {k: checklist.load(ROOT / f"benchmarks/aoa/scoring/checklist-{k}.json")["items"] for k in left}
    script = {k: {"items": [{"id": i["id"], "answer": "n/a", "evidence": ""} for i in items[k] if i["id"] not in left[k]], "left": left[k]} for k in left}
    (tmp_path / "netlist.csv").write_text("")
    monkeypatch.setattr(check_design, "read", lambda output: None)
    monkeypatch.setattr(check_design, "answer", lambda *args: script)
    monkeypatch.setattr(review, "prepare", lambda output, design, notes, folder: (folder.mkdir(exist_ok=True), (folder / "facts.md").write_text("the facts")))
    monkeypatch.setattr(sys, "argv", ["review_design.py", str(tmp_path)])
    return tmp_path


def reply(prompt: str, answer: str) -> str:
    names = [n for n in ("hfxo_crystal", "switch_speed", "switch_dc") if f"- {n}:" in prompt]
    return "Here it is: " + json.dumps({"items": [{"id": n, "answer": answer, "evidence": "e"} for n in names]})


def test_two_reviewers_make_one_score(trial, monkeypatch):
    monkeypatch.setattr(review, "ask", lambda reviewer, model, system, prompt, folder: reply(prompt, "yes" if reviewer == "claude" else "partial"))
    review_design.main()
    result = json.loads((trial / "review-system.json").read_text())
    assert result["score"] == 0.75 and result["final"] and result["agreement"] == 0
    assert [r["score"] for r in result["runs"]] == [1, 0.5] and result["title"] == "Receiver system review"
    rules = json.loads((trial / "rules-system.json").read_text())
    for run in result["runs"]:
        assert [i["id"] for i in run["items"]] == [i["id"] for i in rules["items"]]
        assert {i["id"] for i in run["items"] if i.get("by") != "script"} == {"switch_speed", "switch_dc"}


def test_only_finished_reviews_become_columns(trial, monkeypatch):
    import summarise
    monkeypatch.setattr(review, "ask", lambda reviewer, model, system, prompt, folder: reply(prompt, "yes"))
    review_design.main()
    assert set(k for k in summarise.extras(trial) if k.endswith("_review")) == {"nrf5340_review", "system_review"}


def test_no_score_until_both_have_answered_and_a_rerun_carries_on(trial, monkeypatch):
    asked = []

    def ask(reviewer, model, system, prompt, folder):
        asked.append(reviewer)
        if reviewer == "codex" and len(asked) <= 4:
            raise RuntimeError("no login")
        return reply(prompt, "yes")
    monkeypatch.setattr(review, "ask", ask)
    review_design.main()
    assert not (trial / "review-system.json").exists()
    review_design.main()
    assert json.loads((trial / "review-system.json").read_text())["score"] == 1
    assert asked.count("claude") == 2 and asked.count("codex") == 4


def test_a_missing_answer_is_an_error():
    with pytest.raises(ValueError, match="switch_dc"):
        review.read_reply('{"items": [{"id": "switch_speed", "answer": "yes"}]}', ["switch_speed", "switch_dc"])


def test_a_datasheet_without_text_becomes_pictures(tmp_path, monkeypatch):
    import io

    import pymupdf
    document = pymupdf.open()
    document.new_page()
    document.new_page()
    design = check_design.Design([{"ref": "Y1", "pin": "1", "net": "A", "x": 0.0, "y": 0.0, "side": "top"}], {"Y1": {"lcsc": "C3"}}, {})
    monkeypatch.setattr(review.cost, "fetch", lambda url: {"result": {"productModel": "X", "pdfUrl": "https://example.test/x.pdf"}})
    monkeypatch.setattr(review.urllib.request, "urlopen", lambda request, timeout: io.BytesIO(document.tobytes()))
    assert "datasheet-Y1-1.png onwards" in review.datasheets(design, tmp_path)
    assert sorted(p.name for p in tmp_path.iterdir()) == ["datasheet-Y1-1.png", "datasheet-Y1-2.png"]


def test_datasheets_become_text_and_a_missing_one_is_named(tmp_path, monkeypatch):
    import io

    import pymupdf
    document = pymupdf.open()
    document.new_page().insert_text((50, 50), "Switching time 500 ns max\n" * 40)
    bom = {"U1": {"lcsc": "C1"}, "U2": {"lcsc": "C2"}, "U3": {"lcsc": "C2"}, "U4": {"lcsc": "C4"}, "R1": {"lcsc": "C5"}}
    pads = [{"ref": r, "pin": "1", "net": "A", "x": 0.0, "y": 0.0, "side": "top"} for r in bom]
    design = check_design.Design(pads, bom, {"mcu": "U1", "switches": ["U2", "U3"]})
    monkeypatch.setattr(review.cost, "fetch", lambda url: {"result": {"productModel": "SKY" if url.endswith("C2") else "LDO", "pdfUrl": f"https://example.test/{url[-2:]}.pdf"}})

    def urlopen(request, timeout):
        if "C4" in request.full_url:
            raise OSError("HTTP Error 403")
        return io.BytesIO(document.tobytes())
    monkeypatch.setattr(review.urllib.request, "urlopen", urlopen)
    lines = review.datasheets(design, tmp_path)
    assert [p.name for p in tmp_path.iterdir()] == ["datasheet-U2.txt"]
    assert "Switching time 500 ns max" in (tmp_path / "datasheet-U2.txt").read_text()
    assert "U2, U3: LCSC sells C2 as SKY" in lines and "U4: LCSC sells C4 as LDO. Its datasheet couldn't be downloaded" in lines
    assert "U1" not in lines and "R1" not in lines
