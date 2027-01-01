"""The LED driver benchmark: the task's own checks, the scoring scripts, and a whole job with made-up reviewers.

    uv run --with pytest --with shapely==2.1.2 --with gerbonara==1.6.3 --with cadquery-ocp-novtk --with matplotlib --with pymupdf pytest tests/test_led_driver.py
"""

import importlib.util
import json
import re
import shutil
import subprocess
import sys
import zipfile

import pytest
from test_mains_psu_scoring import ROOT, gerber, table, write_box

pymupdf = pytest.importorskip("pymupdf")
BENCHMARK = ROOT / "benchmarks/led_driver"
sys.path.insert(0, str(BENCHMARK / "scoring"))

import check_driver  # noqa: E402
import review_driver  # noqa: E402
import total_driver  # noqa: E402

import report  # noqa: E402
from pcb_checks import checklist, review  # noqa: E402

# by path, because mains_psu has scripts with these names too
spec = importlib.util.spec_from_file_location("led_score_job", BENCHMARK / "scoring/score_job.py")
score_job = importlib.util.module_from_spec(spec)
spec.loader.exec_module(score_job)
led_losses = total_driver.buck_losses

LISTS = check_driver.lists()
CORNERS = [(3, 3), (53, 3), (3, 33), (53, 33)]
XL9505 = {"kind": "buck", "high_ohm": 0.038, "low_ohm": 0.05, "hz": 200e3, "inductor": {"h": 33e-6, "ohm": 0.04}, "sense_ohm": 0.048, "input_ohm": 0,
          "output_ohm": 0, "supply_a": 0.0025, "gate_c": 0}
PADS = [("J1", "1", "VIN", 8, 14, "through"), ("J1", "2", "GND", 8, 10.04, "through"), ("J2", "1", "PWM", 8, 24, "through"), ("J2", "2", "GND", 8, 22, "through"),
        ("J3", "1", "LED+", 44, 26, "through"), ("J3", "2", "LED-", 44, 29.96, "through"),
        ("U1", "1", "VIN", 20, 14, "top"), ("U1", "2", "GND", 20, 10, "top"), ("U1", "3", "SW", 24, 14, "top"), ("U1", "4", "PWM", 20, 18, "top"),
        ("C1", "1", "VIN", 17, 14, "top"), ("C1", "2", "GND", 17, 10, "top"), ("L1", "1", "SW", 30, 14, "top"), ("L1", "2", "LED+", 38, 14, "top"),
        ("R1", "1", "LED-", 40, 30, "top"), ("R1", "2", "GND", 34, 30, "top")]
NETS = {"vin": "VIN", "gnd": "GND", "pwm": "PWM", "led_plus": "LED+", "led_minus": "LED-", "switch": ["SW"]}
TRACKS = {"VIN": [(8, 14, 20, 14, 2)], "SW": [(24, 14, 30, 14, 2)], "LED+": [(38, 14, 44, 26, 2)], "LED-": [(44, 29.96, 40, 30, 1)], "PWM": [(8, 24, 20, 18, 0.3)],
          "GND": [(8, 10.04, 20, 10, 2), (34, 30, 34, 20, 2), (34, 20, 26, 20, 2), (26, 20, 26, 10, 0.5), (26, 10, 20, 10, 2), (8, 22, 5, 16, 0.5), (5, 16, 8, 10.04, 0.5)]}


@pytest.fixture
def make(tmp_path):
    """A small driver that meets what a script can see. The rest changes one thing about it."""
    def build(size=(56, 36), holes=CORNERS, pads=PADS, tracks=(), nets=NETS, step=(56, 36, 12), modelled=None):
        out = tmp_path / "output"
        out.mkdir(exist_ok=True)
        w, h = size
        joined = [t for lines in TRACKS.values() for t in lines if t != (26, 20, 26, 10, 0.5)]
        copper = [*((x, y, x, y + 0.001, 1.5) for *_, x, y, side in pads if side != "bottom"), *joined, *tracks]
        below = [(26, 20, 26, 10, 0.5), *((x, y, x, y + 0.001, 1.5) for *_, x, y, side in pads if side != "top")]
        drilled = [*((x, y) for *_, x, y, side in pads if side == "through"), (26, 20), (26, 10)]
        drill = "M48\nMETRIC\nT1C{}\n%\nT1\n{}M30\n"
        with zipfile.ZipFile(out / "gerbers.zip", "w") as z:
            z.writestr("top.gbr", gerber("Copper,L1,Top", copper))
            z.writestr("bottom.gbr", gerber("Copper,L2,Bot", below))
            z.writestr("edge.gbr", gerber("Profile,NP", [(0, 0, w, 0, 0.1), (w, 0, w, h, 0.1), (w, h, 0, h, 0.1), (0, h, 0, 0, 0.1)]))
            z.writestr("board-PTH.drl", drill.format("0.800", "".join(f"X{x:.3f}Y{y:.3f}\n" for x, y in drilled)))
            z.writestr("board-NPTH.drl", drill.format("3.200", "".join(f"X{x:.3f}Y{y:.3f}\n" for x, y in holes)))
        table(out / "netlist.csv", "ref,pin,net,x_mm,y_mm,side", pads)
        values = {"C1": "10uF", "L1": "33uH", "R1": "0.048R"}
        table(out / "bom.csv", "ref,value,mpn,lcsc,footprint", [(r, values.get(r, ""), r, f"C{n}", "") for n, r in enumerate(dict.fromkeys(p[0] for p in pads), 1)])
        (out / "design.json").write_text(json.dumps({"switches": ["U1"], "inductors": ["L1"], "sense": ["R1"], "nets": nets, "tools": [],
                                                     "connectors": {"input": "J1", "pwm": "J2", "output": "J3"}}))
        for name in ("schematic.pdf", "pcb.pdf", "calculations.pdf"):
            document = pymupdf.open()
            document.new_page().insert_text((50, 50), "Designed by Claude\n" + "The LED current is 4.8 A.\n" * 10)
            document.save(out / name)
        (out / "cpl.csv").write_text("x")
        (out / "README.md").write_text("Made by Gemini\nIt is a buck converter.")
        write_box(out / "assembly.step", *step)
        with (out / "assembly.step").open("a") as f:  # as a board editor names the parts
            f.write("".join(f"/* '{ref}' */\n" for ref in modelled or {p[0] for p in pads}))
        return out
    return build


def answers(output) -> dict[str, tuple[str, str]]:
    found = checklist.answer(check_driver.read(output), LISTS, check_driver.CHECKS)
    return {i["id"]: (i["answer"], i["evidence"]) for r in found.values() for i in r["items"]} | {i: ("left", why) for r in found.values() for i, why in r["left"].items()}


def moved(**changes) -> list[tuple]:
    """PADS with some changed, given as J1_1=(net, x, y, side)."""
    return [(ref, pin, *changes.get(f"{ref}_{pin}", rest)) for ref, pin, *rest in PADS]


# ---- the checklists ----

def test_checklists_are_complete():
    items = [i for c in LISTS.values() for i in c["items"]]
    assert len({i["id"] for i in items}) == len({i["ref"] for i in items}) == len(items)
    for kind, found in LISTS.items():
        for item in found["items"]:
            assert item["check"] in ("script", "reviewer") and set(item["sources"]) <= set(found["sources"])
            assert "no if" in item["rule"].lower() or "no otherwise" in item["rule"].lower()
            assert "{" not in item["rule"] and (item["id"] in check_driver.CHECKS) == (item["check"] == "script")
            assert not item.get("fatal") or kind == "function"


# ---- what the script settles ----

def test_a_good_board(make):
    found = answers(make())
    assert "the board is 56.0 x 36.0 mm" in found["board_fit"][1]  # not 56.1, which is to the outside of the drawn line
    assert found["board_fit"][0] == "yes" and "no" not in {a for a, _ in found.values()}
    assert "the check failed" not in " ".join(why for _, why in found.values())
    assert "C1 (10 uF, top) from VIN: 3.0 mm to a switch's VIN pad and 3.0 mm to its GND pad" in found["input_loop"][1]
    assert "SW: tracks 6 mm at 2 mm wide on top" in found["current_copper"][1]


@pytest.mark.parametrize("change", [{"size": (60, 36)}, {"holes": [(3, 3), (53, 3), (3, 33), (52, 33)]}, {"holes": CORNERS[:3]},
                                    {"size": (54, 36)}, {"pads": moved(R1_2=("GND", 34, 30, "bottom"))}])
def test_a_board_that_does_not_fit(make, change):
    assert answers(make(**change))["board_fit"][0] == "no"


def test_a_part_over_the_edge_is_left_to_reviewers(make):
    assert answers(make(step=(60, 36, 12)))["board_fit"][0] == "left"


def test_a_part_with_no_3d_model_is_left_to_reviewers(make):
    answer, why = answers(make(modelled=["C1", "J1", "J2", "R1", "U1"]))["board_fit"]
    assert answer == "left" and "it names no J3, L1." in why


@pytest.mark.parametrize("pads", [moved(J1_1=("GND", 8, 14, "through"), J1_2=("VIN", 8, 10.04, "through")), moved(J3_2=("LED-", 44, 31.08, "through"))])
def test_wrong_connector_pins(make, pads):
    assert answers(make(pads=pads))["connector_pins"][0] == "no"


def test_copper_under_a_screw(make):
    assert answers(make(tracks=[(53, 5.5, 44, 10, 0.5)]))["screw_space"][0] == "no"
    assert answers(make(tracks=[(53, 6.5, 44, 10, 0.5)]))["screw_space"][0] == "left"


# ---- the task's own checks ----

def check(output, tmp_path) -> dict:
    results = tmp_path / "verifier"
    results.mkdir(exist_ok=True)
    done = subprocess.run([sys.executable, str(BENCHMARK / "driver/tests/score.py"), str(output), str(results)], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    return {k: v["passed"] for k, v in json.loads((results / "checks.json").read_text()).items()} | {"reward": float((results / "reward.txt").read_text())}


def test_the_tasks_own_checks(make, tmp_path):
    assert check(make(), tmp_path)["reward"] == 1
    output = make(size=(60, 36), nets=NETS | {"switch": ["LX"]})
    (output / "README.md").unlink()
    assert [k for k, v in check(output, tmp_path).items() if v is False] == ["all files present", "design.json names real nets and parts", "outline and mounting holes"]
    assert check(tmp_path / "nothing", tmp_path)["reward"] == 0


# ---- efficiency ----

@pytest.mark.parametrize(("change", "volts", "led", "amps", "measured"), [  # XLSEMI's datasheets, with a typical 40 milliohm for the inductor, which they don't give
    ({}, 24, 16.5, 2.1, 0.954), ({"high_ohm": 0.068}, 12, 9.9, 1.2, 0.959)])
def test_losses_are_near_measurements(change, volts, led, amps, measured):
    assert led_losses.power(XL9505 | {"sense_ohm": 0.23 / amps} | change, volts, led, amps)["efficiency"] == pytest.approx(measured, abs=0.015)


def test_losses():
    power = led_losses.power(XL9505)
    assert power["lost_w"]["sensing"] == pytest.approx(0.048 * 4.8 ** 2) and power["input_w"] == pytest.approx(28.8 + sum(power["lost_w"].values()))
    diode = {k: v for k, v in XL9505.items() if k != "low_ohm"} | {"diode": {"drop": 0.5}}
    assert led_losses.power(diode)["efficiency"] < power["efficiency"]
    with pytest.raises(ValueError, match="isn't enough"):
        led_losses.power(XL9505 | {"input_ohm": 2})


def test_a_hysteretic_converter_sets_its_own_frequency():
    """The AL8863's datasheet has six LEDs at 3 A from 40 V with 47 uH, at about 245 kHz. It doesn't give their voltage, so 3.2 V each is a guess."""
    al8863 = {"kind": "buck", "high_ohm": 0.02, "diode": {"drop": 0.5}, "hysteresis": {"volts": 0.026, "delay_s": 100e-9}, "inductor": {"h": 47e-6, "ohm": 0.04},
              "sense_ohm": 0.033, "input_ohm": 0, "output_ohm": 0, "supply_a": 0.0006, "gate_c": 14e-9}
    assert led_losses.power(al8863, 40, 19.2, 3.0)["hz"] == pytest.approx(245e3, rel=0.05)


# ---- a job ----

@pytest.fixture
def job(make, tmp_path, monkeypatch):
    """a is a good board, and b has none."""
    top = tmp_path / "job"
    for name in "ab":
        (top / name).mkdir(parents=True)
        (top / name / "result.json").write_text(json.dumps({"config": {"agent": {"model_name": f"x/model-{name}"}}}))
    shutil.copytree(make(), top / "a/artifacts/app/output")
    monkeypatch.setattr(review.cost, "fetch", lambda url: (_ for _ in ()).throw(OSError("offline")))
    monkeypatch.setattr(total_driver.cost, "update_prices", lambda codes, prices, path: prices.update({c: {"breaks": [[1, 0.1]], "library": "basic"} for c in codes}))
    return top


def asker(monkeypatch, given: dict, values=lambda reviewer: XL9505) -> list:
    """given: by reviewer and item, for what isn't a yes."""
    asked = []

    def ask(reviewer, model, system, prompt, folder):
        asked.append((reviewer, model, prompt))
        if "Give the values for this driver" in prompt:
            return json.dumps({"losses": values(reviewer), "sources": {}})
        names = re.findall(r"^- (\w+): ", prompt[prompt.index("\nChecklist:"):], re.MULTILINE)
        return json.dumps({"items": [{"id": n, "answer": given.get((reviewer, n), "yes"), "evidence": "e"} for n in names]})
    monkeypatch.setattr(review, "ask", ask)
    return asked


def run(monkeypatch, *args) -> int:
    monkeypatch.setattr(sys, "argv", ["score_job.py", *map(str, args)])
    try:
        score_job.main()
    except SystemExit as stop:
        return stop.code
    return 0


def test_a_job_is_scored_and_ranked(job, monkeypatch, capsys):
    asked = asker(monkeypatch, {("claude", "markings"): "no", ("codex", "markings"): "no"})
    assert run(monkeypatch, job) == 0
    lines = [line for line in capsys.readouterr().out.splitlines() if line[:2] in ("a ", "b ")]
    assert "meets the brief" in lines[0] and total_driver.FAILS in lines[1]
    assert len(asked) == 6 and {m for _, m, _ in asked} == set(review_driver.REVIEWERS.values())
    result = json.loads((job / "a/total.json").read_text())
    assert result["passes"] is True and 0.9 < result["design"]["mark"] < 1
    assert result["score"] == pytest.approx(sum(result[k]["mark"] for k in ("efficiency", "cost", "design")) / 3, abs=0.001)
    assert report.overall_result(job / "a")["total"] == result["score"]
    assert report.overall_result(job / "b") | {"figures": []} == {"total": 0.0, "failed": ["no complete design"], "without_failing": None, "figures": []}
    assert run(monkeypatch, job) == 0 and len(asked) == 6  # nothing is asked twice


def test_reviewers_are_not_told_whose_design_it_is(job, monkeypatch):
    asker(monkeypatch, {})
    run(monkeypatch, job / "a")
    files = job / "a/review-files"
    assert (files / "notes.txt").read_text() == "It is a buck converter."
    assert "Claude" not in (files / "calculations.txt").read_text() and "4.8 A" in (files / "calculations.txt").read_text()
    assert "current sensing: R1" in (files / "facts.md").read_text(encoding="utf-8")


def test_the_reference_boards_faults_fail(job, monkeypatch, capsys):
    """Too little current, and an LED that isn't off at 0%: either fails a driver once both reviewers see it, or a person agrees."""
    asker(monkeypatch, {(r, "led_current"): "no" for r in ("claude", "codex")} | {("codex", "off_at_zero"): "no"})
    run(monkeypatch, job / "a")
    assert "settle a/off_at_zero:" in capsys.readouterr().out
    assert run(monkeypatch, job / "a", "--settle", "off_at_zero=no") == 0
    result = json.loads((job / "a/total.json").read_text())
    assert sorted(result["viewer"]["failed"]) == ["led_current", "off_at_zero"] and result["score"] > 0


def test_a_person_can_overrule_what_both_reviewers_said(job, monkeypatch):
    asker(monkeypatch, {("claude", "ratings"): "no", ("codex", "ratings"): "no"})
    run(monkeypatch, job / "a")
    assert json.loads((job / "a/total.json").read_text())["function"]["passes"] is False
    assert run(monkeypatch, job / "a", "--settle", "ratings=yes") == 2
    assert run(monkeypatch, job / "a", "--overrule", "ratings=yes") == 2
    run(monkeypatch, job / "a", "--overrule", "ratings=yes: the dip is brief")
    review = json.loads((job / "a/review-function.json").read_text())
    [item] = [i for i in review["runs"][0]["items"] if i["id"] == "ratings"]
    assert item["answer"] == "yes" and item["evidence"].startswith("Overruled by a person. the dip is brief claude said no")
    assert not any("ratings" in f for f in json.loads((job / "a/total.json").read_text())["function"]["failed"])


def test_efficiencies_that_differ_need_a_person(job, monkeypatch, capsys):
    asker(monkeypatch, {}, lambda reviewer: XL9505 if reviewer == "claude" else XL9505 | {"sense_ohm": 0.2})
    assert run(monkeypatch, job / "a") == 1
    assert "a person's losses.json" in capsys.readouterr().out
    (job / "a/losses.json").write_text(json.dumps(XL9505))
    assert run(monkeypatch, job / "a") == 0
