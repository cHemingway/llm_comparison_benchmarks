"""The task's own checks, and scoring a whole job with made-up reviewers.

    uv run --with pytest --with shapely==2.1.2 --with gerbonara==1.6.3 --with cadquery-ocp-novtk --with matplotlib --with pymupdf pytest tests/test_mains_psu_job.py
"""

import importlib.util
import json
import shutil
import subprocess
import sys

import pytest
from test_mains_psu_review import answering, board  # noqa: F401  (board is a fixture)
from test_mains_psu_scoring import BENCHMARK, TIDA, make, table, write_box # noqa: F401

import check_supply  # noqa: E402
import read_losses  # noqa: E402
import total_supply  # noqa: E402
from pcb_checks import review  # noqa: E402

# by path, because AoA has a score_job.py too
spec = importlib.util.spec_from_file_location("mains_score_job", BENCHMARK / "scoring/score_job.py")
score_supplies = importlib.util.module_from_spec(spec)
spec.loader.exec_module(score_supplies)


def finish(output):
    """Add what the small test board lacks as a finished design."""
    table(output / "bom.csv", "ref,value,mpn,lcsc,footprint,hand_formed", [("RV1", "", "RV1", "C1", "", "no"), ("F1", "", "F1", "C2", "", "no")])
    with (output / "bodies.csv").open("a") as f:
        f.write("F1,box,20,8,0,2,2,2,,insulating,\n")
    for name in ("pcb.pdf", "cpl.csv"):
        (output / name).write_text("x")
    write_box(output / "assembly.step", *check_supply.size(check_supply.read(output))["box_mm"])


def check(output, tmp_path) -> dict:
    results = tmp_path / "verifier"
    results.mkdir(exist_ok=True)
    done = subprocess.run([sys.executable, str(BENCHMARK / "supply/tests/score.py"), str(output), str(results)], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    return {k: v["passed"] for k, v in json.loads((results / "checks.json").read_text()).items()} | {"reward": float((results / "reward.txt").read_text())}


def test_the_tasks_own_checks(board, tmp_path):  # noqa: F811
    finish(board)
    assert check(board, tmp_path)["reward"] == 1
    (board / "calculations.pdf").unlink()
    table(board / "voltages.csv", "net,min_v,max_v,kind", [("L", -358, 358, "mains")])
    found = check(board, tmp_path)
    assert [k for k, v in found.items() if v is False] == ["all files present", "every net has a voltage"] and found["reward"] == 0.75


def test_no_output_scores_nothing(tmp_path):
    assert check(tmp_path / "nothing", tmp_path)["reward"] == 0


@pytest.fixture
def job(board, tmp_path, monkeypatch):  # noqa: F811
    """a and b are the same good board, and c has none."""
    finish(board)
    top = tmp_path / "job"
    for name in "abc":
        (top / name).mkdir(parents=True)
        (top / name / "result.json").write_text(json.dumps({"config": {"agent": {"model_name": f"x/model-{name}"}}}))
    keep = ("job", "verifier")
    for name in "ab":
        shutil.copytree(board, top / name / "artifacts/app/output", ignore=lambda folder, names: [n for n in names if n in keep])
    monkeypatch.setattr(review.cost, "fetch", lambda url: (_ for _ in ()).throw(OSError("offline")))
    monkeypatch.setattr(total_supply.cost, "update_prices", lambda codes, prices, path: prices.update(
        {c: {"breaks": [[1, 0.1]], "library": "basic"} for c in codes}))
    return top


def asker(monkeypatch, answers: dict, losses=lambda reviewer: TIDA) -> list:
    asked = []
    ordinary = answering(answers, asked)

    def ask(reviewer, model, system, prompt, folder):
        if "Give the values for this supply" in prompt:
            asked.append((reviewer, "losses"))
            return json.dumps({"losses": losses(reviewer), "sources": {}})
        return ordinary(reviewer, model, system, prompt, folder)
    monkeypatch.setattr(review, "ask", ask)
    return asked


def run(monkeypatch, *args) -> int:
    monkeypatch.setattr(sys, "argv", ["score_job.py", *map(str, args)])
    try:
        score_supplies.main()
    except SystemExit as stop:
        return stop.code
    return 0


def test_a_job_is_scored_and_ranked(job, monkeypatch, capsys):
    asked = asker(monkeypatch, {})
    assert run(monkeypatch, job) == 0
    lines = [line.split() for line in capsys.readouterr().out.splitlines() if line[:2] in ("a ", "b ", "c ")]
    assert [line[0] for line in lines][-1] == "c" and "MEET" in lines[-1] and "passes" in lines[0]
    assert len(asked) == 12
    result = json.loads((job / "a/total.json").read_text())
    assert result["labels"] == [] and result["score"] == pytest.approx(
        (result["size"]["mark"] + result["cost"]["mark"] + result["efficiency"]["mark"]) / 3, abs=0.002)
    assert run(monkeypatch, job) == 0 and len(asked) == 12  # nothing is asked twice


def test_settling(job, monkeypatch, capsys):
    asker(monkeypatch, {("codex", "single_faults"): "no"})
    assert run(monkeypatch, job / "a") == 1
    shown = capsys.readouterr().out
    assert "settle a/single_faults:" in shown and "safety not settled" in shown
    assert run(monkeypatch, job / "a", "--settle", "single_faults=no") == 0
    assert json.loads((job / "a/total.json").read_text())["labels"] == ["FAILS SAFETY"]
    assert run(monkeypatch, job / "a", "--settle", "fuse=no") == 2


def test_efficiencies_that_differ_need_a_person(job, monkeypatch, capsys):
    asker(monkeypatch, {}, lambda reviewer: TIDA if reviewer == "claude" else TIDA | {"bias_a": 1e-3})
    assert run(monkeypatch, job / "a") == 1
    assert "a person's losses.json" in capsys.readouterr().out
    (job / "a/losses.json").write_text(json.dumps(TIDA))
    assert run(monkeypatch, job / "a") == 0


def test_a_reply_that_the_model_cannot_use_is_an_error():
    with pytest.raises(KeyError):
        read_losses.read_reply(json.dumps({"losses": {k: v for k, v in TIDA.items() if k != "inductor"}, "sources": {}}))
    assert read_losses.read_reply('{"unsupported": "flyback"}') == {"unsupported": "flyback"}


def test_a_peak_current_the_datasheet_leaves_out_is_the_same_for_all():
    given = TIDA | {"limit_a": 0.24}
    marks = [total_supply.efficiency(given | extra)["mark"] for extra in ({"least_a": "not stated"}, {"least_a": 0.08}, {})]
    assert marks[0] == marks[1] != marks[2]


def test_a_supply_that_cannot_give_the_load(tmp_path):
    weak = TIDA | {"reservoir_f": 1e-8}
    for reviewer, values in (("claude", TIDA), ("codex", weak)):
        (tmp_path / f"losses-{reviewer}.json").write_text(json.dumps(read_losses.read_reply(json.dumps({"losses": values}))))
    found = read_losses.efficiency(tmp_path)
    assert found["mark"] is None and "codex" in found["needs"] and "runs empty" in found["needs"]
    shutil.copy(tmp_path / "losses-codex.json", tmp_path / "losses-claude.json")
    assert read_losses.efficiency(tmp_path)["mark"] == 0
