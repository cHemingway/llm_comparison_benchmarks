"""Every benchmark's config gives the sandbox a model login and nothing else: no connectors, folders or other credentials.

    uv run --with pyyaml --with pytest pytest tests/test_bench_access.py
"""

import tomllib
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).parents[1]
CONFIGS = sorted(ROOT.glob("benchmarks/*/bench.yaml"))
TASKS = sorted(ROOT.glob("benchmarks/*/*/task.toml"))
# The computer's own variables that a config may pass on. Each is a login to a model.
LOGINS = {"${CLAUDE_CODE_OAUTH_TOKEN}", "${OPENROUTER_API_KEY}"}


def name(path: Path) -> str:
    return path.relative_to(ROOT / "benchmarks").parent.as_posix()


@pytest.mark.parametrize("path", CONFIGS, ids=name)
def test_config(path):
    config = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert "environment" not in config  # where Harbor takes extra mounts and variables
    for agent in config["agents"]:
        env = agent.get("env", {})
        assert {v for v in env.values() if "$" in v} <= LOGINS
        assert not {"mcp_servers", "skills"} & agent.keys()
        if agent["name"] == "claude-code":
            assert env["ENABLE_CLAUDEAI_MCP_SERVERS"] == "false"
        if agent["name"] == "codex":
            assert agent["kwargs"]["config"]["features"] == {"apps": False, "plugins": False, "remote_plugin": False}


@pytest.mark.parametrize("path", TASKS, ids=name)
def test_task(path):
    environment = tomllib.loads(path.read_text(encoding="utf-8")).get("environment", {})
    assert not environment.get("env") and not environment.get("mcp_servers") and "mounts" not in environment
    assert not list(path.parent.glob("environment/docker-compose*"))  # could mount a folder
