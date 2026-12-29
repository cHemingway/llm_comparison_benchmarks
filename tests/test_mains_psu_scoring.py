"""uv run --with pytest --with shapely==2.1.2 --with gerbonara==1.6.3 --with cadquery-ocp-novtk pytest tests/test_mains_psu_scoring.py"""

import csv
import json
import math
import sys
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
BENCHMARK = ROOT / "benchmarks/mains_psu"
sys.path[:0] = [str(ROOT), str(BENCHMARK / "scoring")]

import check_supply as mains_check  # noqa: E402
import losses  # noqa: E402
import total_supply as total  # noqa: E402
from pcb_checks import cost, spacing  # noqa: E402

TIDA = json.loads((BENCHMARK / "fixtures" / "losses-tida.json").read_text(encoding="utf-8"))
VOLTS = {"L": (-358, 358, "mains"), "N": (0, 0, "steady"), "BULK": (250, 358, "steady"), "OUT": (4.8, 5.2, "steady")}
PADS = {"L": [(5, 15)], "N": [(5, 5), (25, 5)], "BULK": [(15, 15)], "OUT": [(25, 15)]}


def gerber(function: str, tracks: list[tuple]) -> str:
    lines = [f"%TF.FileFunction,{function}*%", "%FSLAX46Y46*%", "%MOMM*%", "G01*"]
    for n, (x0, y0, x1, y1, width) in enumerate(tracks, 10):
        lines += [f"%ADD{n}C,{width:.6f}*%", f"D{n}*", f"X{round(x0 * 1e6)}Y{round(y0 * 1e6)}D02*", f"X{round(x1 * 1e6)}Y{round(y1 * 1e6)}D01*"]
    return "\n".join([*lines, "M02*"])


def table(path: Path, header: str, rows) -> None:
    with path.open("w", newline="") as f:
        csv.writer(f).writerows([header.split(","), *rows])


@pytest.fixture
def make(tmp_path):
    """A 30 x 20 mm board with round pads 3 mm across. tracks: x0, y0, x1, y1, width on top. bodies: rows of bodies.csv."""
    def build(tracks=(), bodies=(), volts=(), parts=("RV1",), slots=()):
        pads = [(net, x, y) for net, at in PADS.items() for x, y in at]
        copper = [(x, y, x, y + 0.001, 3.0) for _, x, y in pads]
        edge = [(0, 0, 30, 0, 0.1), (30, 0, 30, 20, 0.1), (30, 20, 0, 20, 0.1), (0, 20, 0, 0, 0.1), *slots]
        drill = "M48\nMETRIC\nT1C1.000\n%\nT1\n" + "".join(f"X{x}.0Y{y}.0\n" for _, x, y in pads) + "M30\n"
        with zipfile.ZipFile(tmp_path / "gerbers.zip", "w") as z:
            z.writestr("top.gbr", gerber("Copper,L1,Top", [*copper, *tracks]))
            z.writestr("bottom.gbr", gerber("Copper,L2,Bot", copper))
            z.writestr("edge.gbr", gerber("Profile,NP", edge))
            z.writestr("holes.drl", drill)
        table(tmp_path / "netlist.csv", "ref,pin,net,x_mm,y_mm,side", [(f"H{n}", 1, net, x, y, "through") for n, (net, x, y) in enumerate(pads)])
        table(tmp_path / "bom.csv", "ref,value,mpn,lcsc,footprint,hand_formed", [(p, "", "", "", "", "no") for p in parts])
        table(tmp_path / "voltages.csv", "net,min_v,max_v,kind", [(n, *v) for n, v in (VOLTS | dict(volts)).items()])
        table(tmp_path / "bodies.csv", "ref,shape,x_mm,y_mm,z_mm,dx_mm,dy_mm,dz_mm,axis,surface,net", bodies)
        (tmp_path / "design.json").write_text(json.dumps({"line": "L", "neutral": "N", "output": "OUT", "fuse": "F1"}))
        return mains_check.read(tmp_path)
    return build


# ---- distances ----

def test_distances_between_solids():
    box = spacing.Solid("a", (0, 0, 0), (2, 2, 2))
    assert spacing.between(box, spacing.Solid("b", (5, 6, 2), (1, 1, 1))) == pytest.approx(5)
    can = spacing.Solid("c", (0, 0, 3), (10, 6, 6), 0)  # lying along x, 3 mm up
    assert spacing.between(box, can) == pytest.approx(math.hypot(1, 4) - 3, abs=0.01)
    crossed = spacing.Solid("d", (0, -10, 10), (2, 30, 2), 1)
    assert spacing.between(can, crossed) == pytest.approx(1, abs=0.01)


def test_a_lying_can_is_nearest_along_its_side():
    copper = spacing.box(0, 10, 10, 12)
    can = spacing.Solid("c", (0, 0, 0), (10, 6, 6), 0)
    assert spacing.to_copper(can, copper, 0.0) == pytest.approx(math.hypot(7, 3) - 3, abs=0.02)


def test_voltages_between_nets():
    line, bulk, neutral, switch = VOLTS["L"], VOLTS["BULK"], VOLTS["N"], (-1, 358, "switching")
    assert mains_check.rms(line, neutral) == pytest.approx(253, abs=1)
    assert mains_check.rms(line, bulk) == pytest.approx(438, abs=1)
    assert mains_check.rms(bulk, neutral) == 358
    assert mains_check.rms(line, line) == 0
    assert mains_check.rms(switch, (4, 363, "switching")) == 5
    assert mains_check.rms(switch, bulk) == 359


@pytest.mark.parametrize(("volts", "least"), [(60, 0.25), (250, 0.42), (358, 0.658), (438, 0.845), (700, 1.8), (1600, 3.6)])
def test_distance_along_the_surface(volts, least):
    assert mains_check.surface_limit(volts) == pytest.approx(least, abs=0.002)


# ---- a board ----

def test_a_good_board_is_left_to_reviewers(make):
    d = make([(5, 5, 25, 5, 1)])  # neutral's two pads joined
    for check in mains_check.CHECKS.values():
        assert check(d, {})[0] == mains_check.LEFT


def test_line_to_neutral_needs_more_ahead_of_the_clamp(make):
    assert mains_check.board_spacing(make([(5, 5, 5, 11.2, 2)]), {})[0] == "no"  # 1.3 mm from the line's pad
    assert mains_check.board_spacing(make([(15, 5, 15, 11.2, 2), (5, 5, 15, 5, 1)]), {})[0] == mains_check.LEFT  # the same from the reservoir's
    assert mains_check.board_spacing(make([(15, 5, 15, 11.2, 2), (5, 5, 15, 5, 1)], parts=("C1",)), {})[0] == "no"  # with no clamp


def add_part(supply, ref, value, mpn, nets):
    supply.bom[ref] = {"ref": ref, "value": value, "mpn": mpn}
    supply._index([*supply.pads, *({"ref": ref, "pin": str(n), "net": net, "x": 0, "y": 0, "side": "top"} for n, net in enumerate(nets, 1))])


@pytest.mark.parametrize("mpn", ["P6SMB440CA", "SMBJ350CA", "P6KE440CA", "SMF350A", "1.5SMC440CA", "V14E320P MOV"])
def test_the_surge_clamp_is_recognised(make, mpn):
    d = make([(15, 5, 15, 11.2, 2), (5, 5, 15, 5, 1)], parts=("C1",))
    add_part(d, "D5", "", mpn, ("BULK", "N"))
    assert d.clamps() == ["D5"] and mains_check.board_spacing(d, {})[0] == mains_check.LEFT


def test_a_clamp_on_the_output_is_not_a_surge_clamp(make):
    d = make(parts=("C1",))
    add_part(d, "D6", "", "SMF6.0A", ("OUT", "N"))
    assert d.clamps() == []


@pytest.mark.parametrize(("ohms", "answer"), [("47", mains_check.LEFT), ("1M", "no")])
def test_nets_joined_by_a_small_resistor_are_left_to_reviewers(make, ohms, answer):
    d = make([(15, 5, 15, 11.95, 2), (5, 5, 15, 5, 1)], volts={"N": (0, 0, "steady")})  # 0.55 mm, too little for 358 V
    add_part(d, "R2", ohms, "", ("BULK", "N"))
    found, why = mains_check.board_spacing(d, {})
    assert found == answer and ("joined by R2" in why) == (answer == mains_check.LEFT)


def test_a_slot_is_left_to_reviewers(make):
    tracks = [(15, 5, 15, 11.95, 2), (5, 5, 15, 5, 1)]  # 0.55 mm: enough through air only
    assert mains_check.board_spacing(make(tracks), {})[0] == "no"
    answer, why = mains_check.board_spacing(make(tracks, slots=[(12, 13.22, 18, 13.22, 0.3)]), {})
    assert answer == mains_check.LEFT and "slot" in why


def test_a_can_over_another_net(make):
    def can(z):
        return [("C1", "cylinder", 10, 12, z, 10, 6, 6, "x", "metal", "N")]
    assert mains_check.body_spacing(make(bodies=can(0.4)), {})[0] == "no"
    assert mains_check.body_spacing(make(bodies=can(0.6)), {})[0] == mains_check.LEFT


def test_polarity(make):
    assert mains_check.output_polarity(make(volts={"OUT": (-5.2, -4.8, "steady")}), {})[0] == "no"
    d = make([(5, 5, 25, 5, 1)])
    assert "one piece" in mains_check.output_polarity(d, {})[1]


def test_size_is_the_box_around_everything(make):
    d = make(bodies=[("RV1", "box", 28, 5, 0, 4, 4, 8.4, "", "insulating", "")])
    assert mains_check.size(d)["box_mm"] == pytest.approx([32, 20, 10], abs=0.15)
    assert mains_check.size(d)["not_in_bodies"] == []


# ---- losses, against published measurements ----

UCC28880EVM = TIDA | {"output_v": 12.75, "preload_a": 62e-6, "rectifier": {"wave": "half", "drop": 1.5}, "series_ohm": 10.5, "reservoir_f": 9.4e-6,
                      "inductor": {"h": 2.2e-3, "ohm": 3.2}}
del UCC28880EVM["regulator"]
UCC28881EVM = UCC28880EVM | {"output_v": 12.8, "preload_a": 98e-6, "reservoir_f": 20e-6, "bias_a": 1e-4, "limit_a": 0.44, "rds_ohm": 14,
                             "inductor": {"h": 1e-3, "ohm": 1.2}}


@pytest.mark.parametrize(("parts", "amps", "watts"), [  # TI SLUUB57 table 6 and SLUUBB6, both at 230 V AC
    (UCC28880EVM, 0.021, 0.325), (UCC28880EVM, 0.051, 0.785), (UCC28880EVM, 0.100, 1.528), (UCC28881EVM, 0.050, 0.872), (UCC28881EVM, 0.100, 1.636)])
def test_losses_match_measurements(parts, amps, watts):
    assert losses.power(parts, amps)["input_w"] == pytest.approx(watts, rel=0.10)


def test_a_dropper_draws_the_same_at_any_load():
    d = {"kind": "dropper", "output_v": 5, "preload_a": 0, "rectifier": {"wave": "half", "drop": 0.8}, "series_ohm": 220, "series_f": 1.5e-6, "clamp_v": 5.1}
    idle, full = losses.power(d, 0)["input_w"], losses.power(d, 0.04)["input_w"]
    assert idle == pytest.approx(full, rel=0.01)
    current = 2 * math.pi * 50 * 1.5e-6 * 230  # RMS, nearly all of the mains across the capacitor
    assert losses.power(d, 0)["lost_w"]["series resistance"] == pytest.approx(current ** 2 * 220, rel=0.05)
    with pytest.raises(ValueError, match="passes only"):
        losses.power(d, 0.06)


# ---- the total ----

def test_a_failing_supply_ranks_below_every_passing_one(tmp_path):
    script = {"items": [{"id": "board_spacing", "answer": "no", "evidence": "too close"}]}
    assert total.verdict("safety", script, tmp_path)["passes"] is False
    assert total.verdict("safety", {"items": []}, tmp_path)["passes"] is None
    (tmp_path / "review-safety.json").write_text(json.dumps({"fatal": [], "settle": {}}))
    assert total.verdict("safety", {"items": []}, tmp_path)["passes"] is True
    (tmp_path / "review-safety.json").write_text(json.dumps({"fatal": ["fuse"], "settle": {}}))
    assert total.verdict("safety", {"items": []}, tmp_path)["failed"] == ["fuse"]

    def one(safe, points):
        return {"safety": {"passes": safe}, "function": {"passes": True}, "score": points}
    assert [r["score"] for r in total.rank([one(False, 0.9), one(True, 0.2), one(True, 0.4)])] == [0.4, 0.2, 0.9]
    assert total.score(3, 1.0, 0.4) == pytest.approx(0.8)
    assert total.score(3, None, 0.4) is None
    assert total.mark("no_load_mw", 220) == 0.5


def test_cost_waits_for_quotes_and_prices(make, monkeypatch):
    d = make()
    monkeypatch.setattr(total.cost, "update_prices", lambda *_: None)
    with monkeypatch.context() as m:
        m.setitem(cost.FEES, "bare", {"5": cost.FEES["bare"]["5"]})
        assert "quotes for 50" in total.price(d.output, {})["needs"]
    assert "prices for" in total.price(d.output, {})["needs"]
    known = {"RV1": {"breaks": [[1, 0.1]], "library": "basic"}}
    table(d.output / "bom.csv", "ref,value,mpn,lcsc,footprint,hand_formed", [("RV1", "", "RV1", "", "", "yes")])
    priced = total.price(d.output, known)
    assert priced["mark"] is not None and priced["with_hand_forming_usd"] == pytest.approx(priced["unit_usd"] + 0.30)
    assert priced["bare_board_usd"] == pytest.approx((9.10 + 2.50) / 50, abs=0.01)  # 30 x 20 mm, as quoted
    table(d.output / "bom.csv", "ref,value,mpn,lcsc,footprint,hand_formed", [("RV1", "", "RV1", "", "QFN-16", "no")])
    assert total.price(d.output, known)["unit_usd"] == pytest.approx(priced["unit_usd"] + 0.82, abs=0.02)  # an X-ray


def write_box(path: Path, *size: float) -> None:
    from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
    from OCP.STEPControl import STEPControl_StepModelType, STEPControl_Writer

    writer = STEPControl_Writer()
    writer.Transfer(BRepPrimAPI_MakeBox(*size).Shape(), STEPControl_StepModelType.STEPControl_AsIs)
    writer.Write(str(path))


@pytest.mark.parametrize(("height", "agrees"), [(9.9, True), (6, False)])
def test_the_step_file_has_the_size_of_the_bodies(make, height, agrees):
    d = make(bodies=[("RV1", "box", 28, 5, 0, 4, 4, 8.4, "", "insulating", "")])
    write_box(d.output / "assembly.step", 32, 20, height)
    found = mains_check.size(d)
    assert found["step_mm"] == pytest.approx([32, 20, height], abs=0.01) and found["step_cm3"] == pytest.approx(0.64 * height, abs=0.01)
    assert ("check" not in found) == agrees


def test_a_step_file_that_cant_be_measured_is_left_to_a_person(make):
    d = make()
    (d.output / "assembly.step").write_text("no solid")
    assert "can't be read" in mains_check.size(d)["check"]
