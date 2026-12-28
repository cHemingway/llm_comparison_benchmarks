"""uv run --with pytest --with shapely --with gerbonara pytest tests/test_mains_psu_checklist.py"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from pcb_checks import checklist  # noqa: E402

SAFETY = checklist.load(ROOT / "mains_psu" / "scoring" / "checklist-safety.json")


def test_items_are_complete():
    ids = [i["id"] for i in SAFETY["items"]]
    assert len(ids) == len(set(ids))
    for item in SAFETY["items"]:
        assert item["weight"] in (1, 2, 3)
        assert item["check"] in ("script", "part", "reviewer")
        assert item["sources"] and set(item["sources"]) <= set(SAFETY["sources"])
        assert "no if" in item["rule"].lower() or "no otherwise" in item["rule"].lower()
        assert "{" not in item["rule"]


def test_a_fatal_fault_is_found():
    good = {"items": [{"id": i["id"], "answer": "yes"} for i in SAFETY["items"]]}
    unfused = {"items": [{"id": i["id"], "answer": "no" if i["id"] == "fuse" else "yes"} for i in SAFETY["items"]]}
    assert checklist.score(SAFETY, [good, good])["score"] == 1
    assert checklist.score(SAFETY, [unfused, unfused])["fatal"] == ["fuse"]
