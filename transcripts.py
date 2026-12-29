"""Read ATIF trajectories and export them to markdown. Used by summarise.py."""

import itertools
import json
import os
import re
from pathlib import Path

MAX_LINES = 200  # per tool call or output: the first half and the last half are kept
MAX_LINE_CHARS = 2000

# Agents can print their own environment, so mask anything that looks like a credential.
SECRET_PATTERNS = re.compile(
    r"sk-(?:ant|or|proj)-[A-Za-z0-9_-]{16,}|\bsk-[A-Za-z0-9]{32,}"
    r"|\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}"
    r'|(?<="refresh_token": ")[^"]+'
)
SECRET_VARS = ("CLAUDE_CODE_OAUTH_TOKEN", "OPENROUTER_API_KEY", "OPENAI_API_KEY", "ANTHROPIC_API_KEY")


def redact(text: str) -> str:
    for name in SECRET_VARS:
        value = os.environ.get(name, "")
        if len(value) > 12:
            text = text.replace(value, "[redacted]")
    return SECRET_PATTERNS.sub("[redacted]", text)


def load(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def trajectory_paths(trial: Path) -> list[Path]:
    """One per single-step trial; one per step for multi-step tasks."""
    return [*trial.glob("agent/trajectory.json"), *sorted(trial.glob("steps/*/agent/trajectory.json"))]


def chain(path: Path) -> list[dict]:
    """A trajectory followed by its continuation files."""
    found, seen = [], set()
    while path not in seen:
        seen.add(path)
        if not (trajectory := load(path)):
            break
        found.append(trajectory)
        if not (ref := trajectory.get("continued_trajectory_ref")):
            break
        path = path.parent / ref
    return found


def add_antigravity_tokens(path: Path, steps: list[dict]) -> None:
    """Harbor leaves tokens per step out of Antigravity's trajectory.json, but has them in a file beside it."""
    try:
        lines = (path.parent / "trajectory.atif.jsonl").read_text(encoding="utf-8").splitlines()
        records = [r["step"] for r in map(json.loads, lines) if r.get("type") == "step"]
    except (OSError, ValueError, KeyError):
        return
    if [(r.get("step_id"), r.get("source")) for r in records] != [(s.get("step_id"), s.get("source")) for s in steps]:
        return
    for step, record in zip(steps, records):
        if (found := record.get("metrics")) and not step.get("metrics"):
            step["metrics"] = {"prompt_tokens": found.get("input_tokens"), "completion_tokens": found.get("output_tokens"),
                               "cached_tokens": found.get("cache_read_tokens")}


def main_steps(trial: Path) -> list[dict]:
    """The top-level agent's steps, each with its subagent trajectories under "_subagents"."""
    steps = []
    for path in trajectory_paths(trial):
        for trajectory in chain(path):
            children = {c.get("trajectory_id"): c for c in trajectory.get("subagent_trajectories") or []}
            if (trajectory.get("agent") or {}).get("name") == "antigravity-cli":
                add_antigravity_tokens(path, trajectory.get("steps") or [])
            own = [s for s in trajectory.get("steps") or [] if not s.get("is_copied_context")]
            for step in own:
                step["_subagents"] = []
                for result in (step.get("observation") or {}).get("results") or []:
                    for ref in result.get("subagent_trajectory_ref") or []:
                        child = children.pop(ref.get("trajectory_id"), None)
                        if child is None and ref.get("trajectory_path"):
                            child = load(path.parent / ref["trajectory_path"])
                        if child:
                            step["_subagents"].append(child)
            if own and children:  # subagents no step points at
                own[-1]["_subagents"].extend(children.values())
            steps.extend(own)
    return steps


def all_steps(step: dict):
    """A step and, recursively, every step of the subagents it started."""
    yield step
    for child in step.get("_subagents") or []:
        for inner in child.get("steps") or []:
            if not inner.get("is_copied_context"):
                yield from all_steps(inner)


def text_of(content) -> str:
    """Message or tool output, which ATIF allows to be a string or a list of parts."""
    if content is None:
        return ""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(
            part.get("text") or f"[{part.get('type', 'part')}: {(part.get('source') or {}).get('path', '')}]"
            for part in content
        )
    return json.dumps(content, indent=2)


def truncate(text: str, max_lines: int) -> str:
    lines = [
        line if len(line) <= MAX_LINE_CHARS else f"{line[:MAX_LINE_CHARS]} [... {len(line) - MAX_LINE_CHARS} more characters]"
        for line in text.splitlines()
    ]
    if len(lines) > max_lines:
        head = (max_lines + 1) // 2
        tail = max_lines - head
        lines = [*lines[:head], f"[... {len(lines) - max_lines} lines omitted ...]", *lines[len(lines) - tail:]]
    return "\n".join(lines)


def fenced(text: str, language: str = "") -> str:
    longest = max((len(run) for run in re.findall(r"`{3,}", text)), default=2)
    fence = "`" * (longest + 1)
    return f"{fence}{language}\n{text}\n{fence}"


def escape_html(text: str) -> str:
    """Stop raw HTML in a model's message from changing the page, leaving code spans alone."""
    parts = re.split(r"(```.*?```|`[^`\n]*`)", text, flags=re.DOTALL)
    return "".join(p if i % 2 else re.sub(r"<(?=[A-Za-z/!?])", "&lt;", p) for i, p in enumerate(parts))


def details(summary: str, body: str) -> str:
    summary = summary.replace("&", "&amp;").replace("<", "&lt;")
    return f"<details>\n<summary>{summary}</summary>\n\n{body}\n\n</details>"


def render_arguments(arguments, max_lines: int) -> str:
    if not isinstance(arguments, dict):
        return fenced(truncate(redact(text_of(arguments)), max_lines))
    short, long = {}, []
    for key, value in arguments.items():
        if isinstance(value, str) and "\n" in value:
            long.append(f"`{key}`:\n\n{fenced(truncate(redact(value), max_lines))}")
        else:
            short[key] = value
    if short:
        long.insert(0, fenced(truncate(redact(json.dumps(short, indent=2)), max_lines), "json"))
    return "\n\n".join(long)


def one_line(text: str, limit: int) -> str:
    text = " ".join(text.split())
    return text if len(text) <= limit else text[: limit - 3] + "..."


def render_steps(steps: list[dict], max_lines: int) -> list[str]:
    out = []
    for number, step in enumerate(steps, start=1):
        out.append(f"### {number}. {step.get('source', '?')}")
        if reasoning := step.get("reasoning_content"):
            out.append(details("Reasoning", fenced(truncate(redact(reasoning), max_lines))))
        if message := text_of(step.get("message")).strip():
            message = redact(message)
            if step.get("source") == "agent":
                out.append(escape_html(message))
            else:  # instructions and system prompts: show exactly as sent
                block = fenced(truncate(message, max_lines))
                out.append(details("System prompt", block) if step.get("source") == "system" else block)

        results = list((step.get("observation") or {}).get("results") or [])
        for call in step.get("tool_calls") or []:
            name = call.get("function_name", "tool")
            arguments = call.get("arguments")
            hint = next((v for v in arguments.values() if isinstance(v, str)), "") if isinstance(arguments, dict) else ""
            out.append(details(f"Call: {name} {one_line(redact(hint), 100)}", render_arguments(arguments, max_lines)))
            for result in [r for r in results if r.get("source_call_id") == call.get("tool_call_id")]:
                results.remove(result)
                out.append(render_result(result, f"Output: {name}", max_lines))
        out.extend(render_result(result, "Observation", max_lines) for result in results)

        for child in step.get("_subagents") or []:
            inner = [s for s in child.get("steps") or [] if not s.get("is_copied_context")]
            body = "\n\n".join(render_steps(inner, max_lines))
            out.append(details(f"Subagent: {(child.get('agent') or {}).get('name', '')} ({len(inner)} steps)", body))
    return out


def render_result(result: dict, title: str, max_lines: int) -> str:
    text = redact(text_of(result.get("content")))
    if not text:
        return ""
    return details(f"{title} ({len(text.splitlines())} lines)", fenced(truncate(text, max_lines)))


def brief_of(steps: list[dict]) -> str:
    """The brief as the agent got it: the last user message before its first reply. Agents put their own context before it."""
    before = itertools.takewhile(lambda s: s.get("source") != "agent", steps)
    messages = [text_of(s.get("message")).strip() for s in before if s.get("source") == "user"]
    text = messages[-1] if messages else ""
    wrapped = re.search(r"<USER_REQUEST>(.*?)</USER_REQUEST>", text, re.DOTALL)  # Antigravity's
    return redact(wrapped[1].strip() if wrapped else text)


def export_markdown(trial: Path, heading: str, max_lines: int = MAX_LINES) -> Path | None:
    """Write trajectory.md into the trial folder, and brief.md for the viewer. Returns None if there is no trajectory."""
    steps = main_steps(trial)
    if not steps:
        return None
    if brief := brief_of(steps):
        (trial / "brief.md").write_text(brief + "\n", encoding="utf-8", errors="replace")
    blocks = [f"# {heading}", *render_steps(steps, max_lines)]
    target = trial / "trajectory.md"
    target.write_text("\n\n".join(b for b in blocks if b) + "\n", encoding="utf-8", errors="replace")
    return target
