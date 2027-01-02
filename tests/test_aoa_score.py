"""The automatic checks on a board's copper.

    uv run --with gerbonara==1.6.3 --with shapely==2.1.2 --with numpy --with pytest pytest tests/test_aoa_score.py
"""

import csv
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]


@pytest.fixture
def score(monkeypatch):
    for folder in (ROOT / "benchmarks/aoa/fixtures", ROOT / "pcb_checks", ROOT / "benchmarks/aoa/receiver/tests"):
        monkeypatch.syspath_prepend(str(folder))
    monkeypatch.delitem(sys.modules, "score", raising=False)
    monkeypatch.setitem(sys.modules, "angle_score", type(sys)("angle_score"))
    import score
    score.angle_score.read_csv = lambda path: list(csv.DictReader(path.open(encoding="utf-8-sig", newline="")))
    yield score
    sys.modules.pop("score", None)


@pytest.mark.parametrize("second, in_bom, passes", [(("AE1", "2", "FEED_Y"), False, True), (("R9", "1", "OTHER"), False, False), (("AE1", "2", "GND"), True, False)])
def test_only_an_antenna_of_copper_may_join_nets(score, tmp_path, second, in_bom, passes):
    import make_boards
    make_boards.make(tmp_path)
    with (tmp_path / "netlist.csv").open(newline="") as f:
        first = next(csv.DictReader(f))
    place = [first["x_mm"], first["y_mm"], first["side"]]
    with (tmp_path / "netlist.csv").open("w", newline="") as f:
        csv.writer(f).writerows([["ref", "pin", "net", "x_mm", "y_mm", "side"], ["AE1", "1", "FEED_X", *place], [*second, *place]])
    (tmp_path / "bom.csv").write_text("ref,value\nU1,nRF5340\n" + ("AE1,chip antenna\n" if in_bom else ""))
    (tmp_path / "design.json").write_text("{}")
    (tmp_path / "array.json").write_text(json.dumps({"antennas": [{"name": "X1", "feed": ["AE1", "1"]}]}))
    assert score.run_checks(tmp_path)["copper matches netlist"]["passed"] == passes
