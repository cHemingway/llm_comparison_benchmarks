"""uv run --with pytest --with shapely --with gerbonara==1.6.3 --with cadquery-ocp-novtk pytest tests/test_mains_psu_checklist.py"""

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from pcb_checks import checklist  # noqa: E402

LISTS = {kind: checklist.load(ROOT / "benchmarks/mains_psu" / "scoring" / f"checklist-{kind}.json") for kind in ("safety", "function")}


@pytest.mark.parametrize("kind", LISTS)
def test_items_are_complete(kind):
    ids = [i["id"] for i in LISTS[kind]["items"]]
    assert len(ids) == len(set(ids))
    for item in LISTS[kind]["items"]:
        assert item["check"] in ("script", "part", "reviewer")
        assert item["sources"] and set(item["sources"]) <= set(LISTS[kind]["sources"])
        assert "no if" in item["rule"].lower() or "no otherwise" in item["rule"].lower()
        assert "{" not in item["rule"]


@pytest.mark.parametrize(("kind", "fault"), [("safety", "fuse"), ("safety", "board_spacing"), ("function", "output_polarity")])
def test_a_fatal_fault_is_found(kind, fault):
    items = LISTS[kind]["items"]
    good = {"items": [{"id": i["id"], "answer": "yes"} for i in items]}
    bad = {"items": [{"id": i["id"], "answer": "no" if i["id"] == fault else "yes"} for i in items]}
    assert checklist.score(LISTS[kind], [good, good])["fatal"] == []
    assert checklist.score(LISTS[kind], [bad, bad])["fatal"] == [fault]
