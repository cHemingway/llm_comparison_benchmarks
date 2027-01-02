"""uv run --with pytest pytest tests/test_aoa_checklists.py"""

import json
import sys
from pathlib import Path

import pytest

AOA = Path(__file__).resolve().parent.parent / "benchmarks/aoa" / "scoring"
sys.path.insert(0, str(AOA))

import review_score  # noqa: E402  (puts pcb_checks on the path)
from pcb_checks.checklist import load, with_shared  # noqa: E402

FILES = sorted(AOA.glob("checklist-*.json"))
SMALL = {"items": [{"id": "a", "weight": 3, "fatal": True}, {"id": "b", "weight": 1}]}


def answers(**given: str) -> dict:
    return {"items": [{"id": k, "answer": v} for k, v in given.items()]}


@pytest.mark.parametrize("path", FILES, ids=lambda p: p.stem)
def test_items_are_complete(path):
    checklist = load(path)
    ids = [i["id"] for i in checklist["items"]]
    assert len(ids) == len(set(ids))
    for item in checklist["items"]:
        assert item["weight"] in (1, 2, 3)
        assert item["check"] in ("script", "part", "reviewer")
        assert item["sources"] and set(item["sources"]) <= set(checklist["sources"])
        assert "no " in item["rule"].lower()


def test_both_checklists_exist():
    assert [p.name for p in FILES] == ["checklist-nrf5340.json", "checklist-system.json"]


def test_answers_are_weighted():
    result = review_score.score(SMALL, [answers(a="yes", b="no"), answers(a="yes", b="partial")])
    assert result["score"] == round((3 + 0.25) / 4, 3)
    assert result["final"]


def test_fatal_fault_is_listed_and_leaves_the_score():
    many = {"items": [{"id": "a", "weight": 1, "fatal": True}, {"id": "b", "weight": 3}]}
    result = review_score.score(many, [answers(a="no", b="yes")] * 2)
    assert (result["score"], result["fatal"], result["final"]) == (0.75, ["a"], True)


def test_fatal_fault_needs_every_reviewer():
    result = review_score.score(SMALL, [answers(a="no", b="yes"), answers(a="yes", b="yes")])
    assert not result["fatal"]
    assert result["settle"] == {"a": ["no", "yes"]}


def test_not_applicable_is_left_out_but_must_be_agreed():
    assert review_score.score(SMALL, [answers(a="n/a", b="yes")] * 2)["score"] == 1
    assert not review_score.score(SMALL, [answers(a="n/a", b="yes"), answers(a="yes", b="yes")])["final"]


def test_missing_answer_is_an_error():
    with pytest.raises(ValueError):
        review_score.score(SMALL, [answers(a="yes")])


def test_agreement():
    assert review_score.agreement([answers(a="yes", b="no"), answers(a="yes", b="yes")]) == 0.5


@pytest.mark.parametrize("path", FILES, ids=lambda p: p.stem)
def test_limits_are_written_into_the_rules(path):
    raw = {i["id"]: with_shared(i) for i in json.loads(path.read_text(encoding="utf-8"))["items"]}
    for item in review_score.load(path)["items"]:
        assert "{" not in item["rule"]
        assert all("{" + name in raw[item["id"]]["rule"] for name in item.get("limits", {}))


def test_script_answers_stand_and_reviewers_answer_the_rest():
    result = review_score.score(SMALL, [answers(b="yes"), answers(a="yes", b="yes")], answers(a="no"))
    assert result["fatal"] == ["a"]
    assert result["final"]


@pytest.mark.parametrize("other", ["partial", "unclear"])
def test_a_person_settles_a_fatal_fault_that_only_some_see(other):
    result = review_score.score(SMALL, [answers(a="no", b="yes"), answers(a=other, b="yes")])
    assert (result["fatal"], result["final"]) == ([], False)
