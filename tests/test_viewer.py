"""What the report leaves for viewer/, and the links to it.

    uv run --with pytest --with pyyaml pytest tests/test_viewer.py
"""

import json
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1]))
import export_benchmark  # noqa: E402
import report  # noqa: E402
import summarise  # noqa: E402
import transcripts  # noqa: E402
import viewer_links  # noqa: E402

BRIEF = "Design a board.\n\n- `bom.csv`"


@pytest.mark.parametrize("steps", [
    [("user", BRIEF), ("agent", "Right."), ("user", "carry on")],
    [("system", "You are Codex"), ("user", "<environment_context>"), ("user", BRIEF), ("agent", "Right.")],
    [("user", f"<USER_REQUEST>\n{BRIEF}\n</USER_REQUEST>\n<ADDITIONAL_METADATA>the time</ADDITIONAL_METADATA>"), ("agent", "Right.")],
])
def test_the_brief_is_what_the_agent_was_asked(steps):
    assert transcripts.brief_of([{"source": s, "message": m} for s, m in steps]) == BRIEF


@pytest.fixture
def job(tmp_path, monkeypatch):
    monkeypatch.setattr(summarise, "ROOT", tmp_path)
    monkeypatch.setattr(export_benchmark, "ROOT", tmp_path)
    trial = tmp_path / "jobs/test/board__a"
    files = {
        "result.json": {"task_name": "x/board", "trial_name": "board__a", "config": {"agent": {"name": "a", "model_name": "m/some-model-1-2"}}},
        "review-guide.json": {"score": 0.5, "title": "T", "source": "S", "model": "M", "runs": [{"score": 0.5, "items": []}]},
        "agent/trajectory.json": {"steps": [{"source": "user", "message": BRIEF}, {"source": "agent", "message": "Done."}]},
        "artifacts/app/output/bom.csv": {},
    }
    for name, content in files.items():
        (trial / name).parent.mkdir(parents=True, exist_ok=True)
        (trial / name).write_text(json.dumps(content))
    (trial.parent / "config.json").write_text("{}")
    rows = [summarise.row(trial, files["result.json"])]
    columns = summarise.add_extras(rows)
    summarise.write_csv(tmp_path / "summary.csv", columns, rows)
    summarise.write_csv(tmp_path / "stages.csv", summarise.STAGE_COLUMNS, [])
    report.write(tmp_path, trial.parent, rows, [])
    return trial.parent


def test_the_index_lists_what_there_is(job):
    index = json.loads((job / "viewer.json").read_text())
    [trial] = index["trials"]
    assert (trial["trial"], trial["model"], trial["reviews"]) == ("board__a", "Some Model 1.2", ["guide"])
    assert trial["has"] == ["brief.md", "trajectory.md"]
    assert trial["outputs"] == ["artifacts/app/output/bom.csv"]
    assert (job / "board__a/brief.md").read_text() == BRIEF + "\n"


def test_published_rows_link_to_the_viewer(job, tmp_path, tmp_path_factory):
    assert "(viewer/?job=../jobs/test&trial=board__a)" in (tmp_path / "summary.md").read_text()
    here = "cHemingway/llm_comparison_benchmarks"  # tmp_path stands for this repository
    for out, repo, branch, where in ((tmp_path_factory.mktemp("published") / "results", "me/results", "main", "me/results&job=results"),
                             (tmp_path / "benchmarks/x/results", None, "dev", f"{here}&job=benchmarks/x/results")):
        out.mkdir(parents=True)
        export_benchmark.export_results(job, out, repo)
        assert f"[**viewer**]({viewer_links.VIEWERS[branch]}?repo={where}/jobs/test&trial=board__a)" in (out / "README.md").read_text()
        assert (out / "jobs/test/viewer.json").is_file()


def test_links_follow_their_branch():
    site, ours = viewer_links.SITE, "?repo=cHemingway/llm_comparison_benchmarks"
    for branch, viewer in viewer_links.VIEWERS.items():
        for old in (f"{site}viewer/", f"{site}dev/viewer/"):
            assert viewer_links.relink(f"[a]({old}) [b]({old}{ours}&ref=dev&job=x) [c]({old}{ours}&job=x)", branch) == \
                f"[a]({viewer}) [b]({viewer}{ours}&job=x) [c]({viewer}{ours}&job=x)"
    assert viewer_links.relink("viewer/?job=../jobs/x", "dev") == "viewer/?job=../jobs/x"


def test_working_files_are_left_out(job, tmp_path_factory):
    trial = job / "board__a"
    for name in ("artifacts/app/design/try.py", "artifacts/app/design/part.step", "artifacts/app/output/assembly.step", "review-raw/answer.json"):
        (trial / name).parent.mkdir(parents=True, exist_ok=True)
        (trial / name).write_text("x")
    out = tmp_path_factory.mktemp("published") / "results"
    out.mkdir()
    export_benchmark.export_results(job, out, None)
    there = out / "jobs/test/board__a"
    assert {p.name for p in (there / "artifacts/app").rglob("*") if p.is_file()} == {"bom.csv", "assembly.step"}
    assert not (there / "review-raw").exists()


@pytest.mark.parametrize("name, count", [("multimeter_interface", 30), ("aoa", 43)])
def test_every_check_has_its_own_ref(name, count):
    folder = Path(__file__).parents[1] / "benchmarks" / name / "scoring"
    refs = [i["ref"] for p in sorted(folder.glob("checklist-*.json")) for i in json.loads(p.read_text(encoding="utf-8"))["items"]]
    assert len(refs) == len(set(refs)) == count
    assert not [r for r in refs if not re.fullmatch(r"[B-Z]\d+", r)]  # A is for the automatic checks


def described(job, *trials):
    """(label, tools) of each trial, given as (model, effort, what it says it used)."""
    rows = []
    for i, (model, effort, tool) in enumerate(trials):
        output = job / f"t{i}/artifacts/app/output"
        output.mkdir(parents=True)
        (output / "design.json").write_text(json.dumps({"tools": [tool]}))
        rows.append({"trial": f"t{i}", "task": "x/board", "agent": "a", "model": model, "effort": effort})
    return {r["trial"]: (r["label"], r["tooling"]) for r in report.describe(job, rows)}


def test_labels_name_the_model_and_an_unusual_effort(tmp_path):
    found = described(tmp_path, ("m/claude-opus-5-6", "high", "KiCad 10.0.9"), ("m/claude-opus-5-6", "medium", "KiCad 10.0.9 (kicad-cli, pcbnew)"),
                      ("m/gpt-6.3-astra", "xhigh", "KiCad CLI 10.0.9"))
    assert [label for label, _ in found.values()] == ["Claude Opus 5.6", "Claude Opus 5.6 (Medium)", "GPT-6.3 Astra (Extra high)"]
    assert {tools for _, tools in found.values()} == {"KiCad 10.0.9"}


def test_labels_name_tools_that_differ_and_runs(tmp_path):
    found = described(tmp_path, ("m/some-1", "high", "KiCad 10.0.9"), ("m/some-1", "medium", "KiCad 9.0.9"), ("m/some-1", "medium", "KiCad 9.0.9"))
    assert [label for label, _ in found.values()] == ["Some 1, KiCad 10", "Some 1 (Medium), KiCad 9, run 1", "Some 1 (Medium), KiCad 9, run 2"]


def test_the_total_and_its_figures(tmp_path):
    assert report.overall_result(tmp_path) is None
    (tmp_path / "again").mkdir()
    files = {"total.json": {"total": 0.0, "failed": ["fatal fault: lfxo"], "without_failing": 0.7, "parts": {"angle": 0.928, "review": None, "cost": 0, "other": 0.5}, "angle_from": "again"},
             "again/angles.json": {"mean_error": 2.71}, "cost.json": {"unit_usd": 34.71}}
    for name, content in files.items():
        (tmp_path / name).write_text(json.dumps(content))
    found = report.overall_result(tmp_path)
    assert (found["total"], found["failed"]) == (0.0, ["fatal fault: lfxo"])
    assert [f["value"] for f in found["figures"]] == ["2.7\u00b0", "93%", "$34.71", "0%"]


def test_a_supply_that_fails_keeps_its_score(tmp_path):
    found = {"labels": ["FAILS SAFETY"], "score": 0.374, "safety": {"passes": False, "failed": ["single_faults", "board_spacing: 0.2 mm"]},
             "function": {"passes": None, "failed": []}, "size": {"size_cm3": 18.425, "mark": 0.0}, "cost": {"with_hand_forming_usd": 4.24, "mark": 0.217},
             "efficiency": {"no_load_mw": 23.4, "efficiency_20ma": 0.574, "efficiency_50ma": 0.624, "mark": 0.906}}
    (tmp_path / "total.json").write_text(json.dumps(found))
    result = report.overall_result(tmp_path)
    assert result["total"] == 0.374 and result["failed"] == ["single_faults", "board_spacing"]
    assert [f["value"] for f in result["figures"]] == ["Fails", "Not settled", "18.4 cm\u00b3", "0%", "$4.24", "22%", "23 mW", "57%", "62%", "91%"]
    (tmp_path / "total.json").write_text(json.dumps(found | {"function": {"passes": True, "failed": [], "partial": ["output_voltage"]}}))
    assert report.overall_result(tmp_path)["figures"][1]["value"] == "Partial"
    (tmp_path / "total.json").write_text(json.dumps(found | {"score": None, "efficiency": {"mark": None, "needs": "x"}}))
    assert report.overall_result(tmp_path)["total"] is None
