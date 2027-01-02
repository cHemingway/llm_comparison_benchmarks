"""The price of made-up boards, worked out by hand from fabrication.json, with the AoA benchmark's marks.

    uv run --with shapely --with gerbonara --with pytest pytest tests/test_aoa_cost.py
"""

import csv
import json
import re
import sys
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "benchmarks/aoa/fixtures")]
import make_boards  # noqa: E402

from pcb_checks import cost as costing  # noqa: E402

PRICES = {"C1": {"mpn": "chip", "breaks": [[1, 6.0], [10, 5.0]], "library": "extended"},
          "C2": {"mpn": "resistor", "breaks": [[1, 0.01]], "library": "basic"}}


def price(output: Path, prices: dict) -> dict:
    return costing.price(output, prices, 5, (25.0, 40.0))


def board(folder: Path, pads: list[tuple], bom: list[tuple], drill: float = 0.3) -> Path:
    make_boards.make(folder, drill=drill)
    with (folder / "netlist.csv").open("w", newline="") as f:
        csv.writer(f).writerows([("ref", "pin", "net", "x_mm", "y_mm", "side"),
                                 *((ref, pin, "N", 0, 0, side) for ref, pin, side in pads)])
    with (folder / "bom.csv").open("w", newline="") as f:
        csv.writer(f).writerows([("ref", "value", "mpn", "lcsc", "footprint"),
                                 *((ref, "", "", code, "") for ref, code in bom)])
    return folder


SIMPLE = [("U1", 1, "bottom"), ("U1", 2, "bottom"), ("R1", 1, "bottom"), ("R1", 2, "bottom")]
BOM = [("U1", "C1"), ("R1", "C2")]


def test_simple_board(tmp_path):
    result = price(board(tmp_path, SIMPLE, BOM), PRICES)
    # 160 x 160 mm, 4 layers: 40.80. Assembly: 8.18 + 1.53 + one extended part 3.07 + 20 joints 0.032 + 8.20 + 0.45.
    assert result["bare_board_usd"] == pytest.approx(40.80 / 5, abs=0.01)
    assert result["assembly_usd"] == pytest.approx(21.462 / 5, abs=0.01)
    assert result["parts_usd"] == 6.01  # 5 of each, so not the price for 10
    assert result["marks"] == 1.0 and result["assembly_type"] == "economic"


def test_small_vias_cost_more(tmp_path):
    plain = price(board(tmp_path / "a", SIMPLE, BOM), PRICES)["unit_usd"]
    small = price(board(tmp_path / "b", SIMPLE, BOM, drill=0.2), PRICES)["unit_usd"]
    assert small - plain == pytest.approx(41.90 / 5, abs=0.02)


def test_both_sides_need_standard_assembly(tmp_path):
    result = price(board(tmp_path, [*SIMPLE, ("R2", 1, "top"), ("R2", 2, "top")], [*BOM, ("R2", "C2")]), PRICES)
    assert result["assembly_type"] == "standard" and result["unit_usd"] > 30


def test_through_hole_parts_are_soldered_by_hand(tmp_path):
    result = price(board(tmp_path, [*SIMPLE, ("J1", 1, "through"), ("J1", 2, "through")], [*BOM, ("J1", "C2")]),
                        PRICES)
    assert result["assembly_for_5"]["hand soldering"] == pytest.approx(3.58 + 10 * 0.0164, abs=0.01)


def test_part_without_a_price_gives_no_marks(tmp_path):
    result = price(board(tmp_path, SIMPLE, [("U1", "C9"), ("R1", "C2")]), PRICES)
    assert result["marks"] is None and "C9" in result["missing"][0]


def test_the_benchmark_chooses_how_many_are_made(tmp_path):
    with pytest.raises(SystemExit, match="no quotes for 7 boards, only for 5"):  # and not 0 marks for the board
        costing.price_trial(tmp_path, board(tmp_path, SIMPLE, BOM), PRICES, tmp_path / "prices.json", 7, (25.0, 40.0))


def test_look_up_keeps_what_it_finds(tmp_path, monkeypatch):
    def fetch(url):
        if "lcsc.com" in url:
            return {"result": {"productModel": "X", "productPriceList": [{"ladder": 1, "usdPrice": 0.5}]}}
        return {"components": [{"lcsc": 77, "is_basic": False, "is_preferred": True}]}
    monkeypatch.setattr(costing, "fetch", fetch)
    prices = {}
    costing.update_prices({"C77", ""}, prices, tmp_path / "prices.json")
    saved = json.loads((tmp_path / "prices.json").read_text())
    assert saved["C77"]["breaks"] == [[1, 0.5]] and saved["C77"]["library"] == "basic"


def test_part_not_known_to_be_basic_gives_no_marks(tmp_path):
    prices = {**PRICES, "C2": {k: v for k, v in PRICES["C2"].items() if k != "library"}}
    result = price(board(tmp_path, SIMPLE, BOM), prices)
    assert result["marks"] is None and result["library_unknown"] == ["C2"]


def test_failed_lookup_is_tried_again(tmp_path, monkeypatch):
    calls = []

    def library(code):
        calls.append(code)
        if len(calls) < 3:
            raise OSError("HTTP Error 500")
        return "basic"
    monkeypatch.setattr(costing, "library", library)
    monkeypatch.setattr(costing.time, "sleep", lambda seconds: None)
    prices = {"C77": {"breaks": [[1, 0.5]]}}
    costing.update_prices({"C77"}, prices, tmp_path / "prices.json")
    assert prices["C77"]["library"] == "basic"


def test_heavy_copper_costs_more(tmp_path):
    archive = board(tmp_path, SIMPLE, BOM) / "gerbers.zip"
    plain, _ = costing.bare_board(archive, 50)
    layers = [{"Type": "Copper", "Thickness": um / 1000} for um in (70, 15.2, 15.2, 70)]
    with zipfile.ZipFile(archive, "a") as z:
        z.writestr("board-job.gbrjob", json.dumps({"MaterialStackup": layers}))
    heavy, facts = costing.bare_board(archive, 50)
    assert heavy - plain == pytest.approx(39.80) and facts["outer_copper_um"] == 70


def opened(folder: Path, size: float, hole: tuple[float, float], pins: int = 2) -> Path:
    """A part with pads of this size round the first of them, which has a via at this place from its middle."""
    board(folder, SIMPLE, BOM)
    with zipfile.ZipFile(folder / "gerbers.zip") as z:
        drill = next(z.read(n).decode() for n in z.namelist() if n == "drill.drl")
    x, y = (float(n) for n in re.search(r"X([-\d.]+)Y([-\d.]+)", drill).groups())
    x, y = x - hole[0], y - hole[1]
    around = [(x, y), (x + 9, y), (x - 9, y), (x, y + 9), (x, y - 9)][:pins]
    with (folder / "netlist.csv").open("w", newline="") as f:
        csv.writer(f).writerows([("ref", "pin", "net", "x_mm", "y_mm", "side"), *(("R1", i, "N", a, b, "bottom") for i, (a, b) in enumerate(around))])
    flashes = "".join(f"X{round(a * 1e6)}Y{round(b * 1e6)}D03*\n" for a, b in around)
    with zipfile.ZipFile(folder / "gerbers.zip", "a") as z:
        z.writestr("board-B_Mask.gbs", f"%TF.FileFunction,Soldermask,Bot*%\n%FSLAX46Y46*%\n%MOMM*%\n%ADD10R,{size}X{size}*%\nD10*\n{flashes}M02*\n")
    return folder


@pytest.mark.parametrize("size, hole, pins, count", [
    (0.6, (0, 0), 2, 1), (0.6, (0.25, 0), 2, 1), (0.6, (0.4, 0), 2, 0),  # in the pad, over its edge, and beside it
    (3.0, (0, 0), 2, 0), (0.6, (0, 0), 5, 0),  # a large pad, and the one under a chip
])
def test_vias_in_small_pads_are_filled(tmp_path, size, hole, pins, count):
    folder = opened(tmp_path, size, hole, pins)
    result = price(folder, PRICES)
    assert result["vias_in_small_pads"] == count
    assert result["filled_via_fee"] == (pytest.approx(356.68) if count else 0)
    assert result["bare_board_usd"] == pytest.approx((40.80 + (356.68 if count else 0)) / 5, abs=0.01)


def test_filling_that_was_not_quoted_is_not_called_free(tmp_path):
    assert costing.price(opened(tmp_path, 0.6, (0, 0)), PRICES, 50)["filled_via_fee"] is None
