"""The record of what each question to a reviewer used, with a made-up claude and codex.

    uv run --with shapely --with gerbonara --with matplotlib --with pymupdf --with pytest pytest tests/test_review_usage.py
"""

import json
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1]))
import stages  # noqa: E402
from pcb_checks import review  # noqa: E402


def saved(folder: Path) -> list[dict]:
    return [json.loads(line) for line in (folder.parent / stages.USAGE).read_text().splitlines()]


@pytest.fixture
def folder(tmp_path):
    (tmp_path / "review-files").mkdir()
    return tmp_path / "review-files"


def test_codex(folder, monkeypatch):
    events = [{"type": "thread.started"}, {"type": "turn.completed", "usage": {"input_tokens": 100, "cached_input_tokens": 60, "output_tokens": 7}}]

    def run(command, **_):
        if "--output-last-message" in command:
            Path(command[command.index("--output-last-message") + 1]).write_text("the reply")
        return subprocess.CompletedProcess(command, 0, "not json\n" + "\n".join(map(json.dumps, events)), "")

    monkeypatch.setattr(review.shutil, "which", lambda name: name)
    monkeypatch.setattr(review.subprocess, "run", run)
    assert review.ask_codex("gpt", "prompt", folder) == "the reply"
    assert review.ask_codex("gpt", "prompt", folder) == "the reply"
    assert review.ask_codex("gpt-6.2-sol", "prompt", folder) == "the reply"
    first, _, priced = saved(folder)
    assert first["cost_usd"] is None and priced["cost_usd"] == pytest.approx((40 * 2 + 60 * 0.1 + 7 * 10) / 1e6)
    assert (first["model"], first["in"], first["cached"], first["out"]) == ("gpt", 100, 60, 7)


def test_claude(folder, monkeypatch):
    used = {"big": {"inputTokens": 5, "cacheReadInputTokens": 50, "cacheCreationInputTokens": 20, "outputTokens": 9}, "small": {"inputTokens": 1, "outputTokens": 1}}
    reply = json.dumps({"result": "the reply", "total_cost_usd": 0.5, "modelUsage": used})
    monkeypatch.setattr(stages.subprocess, "run", lambda command, **_: subprocess.CompletedProcess(command, 0, reply, ""))
    assert stages.ask_claude_code("sonnet", "system", "user", folder=folder) == ("the reply", 0.5)
    assert [(u["in"], u["cached"], u["out"], u["cost_usd"]) for u in saved(folder)] == [(76, 50, 10, 0.5)]
