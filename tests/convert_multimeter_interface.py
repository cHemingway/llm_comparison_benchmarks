# /// script
# requires-python = ">=3.11"
# ///
"""Turn llm_circuitgen_tests session exports into trajectories for test_stages.py.

    uv run tests/convert_multimeter_interface.py <clone of llm_circuitgen_tests>

Each session has a hand-made CSV (one row per API call: category, active time, tokens) and a
markdown export with the messages and tool inputs. A step is written per API call. The categories go
only into truth.json, never into the trajectory. Waits for the user are left out: timestamps are the
running total of the CSV's active time, which is what a Harbor trial with no user looks like.
"""

import csv
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

FIXTURES = Path(__file__).resolve().parent / "fixtures"
SESSIONS = {
    "skidl": ("skidl/stats/breakdown_calls.csv", "skidl/CONVERSATION.md"),
    "kicad": ("fable_5.2/session_calls.csv", "fable_5.2/CONVERSATION.md"),
    "konnect": ("konnect/calls.csv", "konnect/CONVERSATION.md"),
    "skidl-review": ("skidl/stats/review_breakdown_calls.csv", "skidl/REVIEW_CONVERSATION.md"),
}
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
CALL = re.compile(r"^<details><summary>🔧 (.*?)</summary>\s*\n(.*?)^</details>", re.MULTILINE | re.DOTALL)
HEADING = re.compile(r"^## (?:User|Claude) \(.*$", re.MULTILINE)


def export_events(markdown: str) -> list[tuple[str, str, str]]:
    """(kind, title or text, tool input) in order, where kind is user, text or call."""
    if "\n# Conversation\n" not in markdown:  # the review export lists titles only, which the CSV has too
        return []
    body = markdown[markdown.index("\n# Conversation\n") + 16 :]
    # Hide tool blocks first, so headings inside tool output aren't taken for messages.
    calls: list[tuple[str, str]] = []

    def hide(match: re.Match) -> str:
        source = match[2].split("\nresult:\n")[0]
        source = re.sub(r"^```\w*\n|\n```\s*$", "", source.strip())
        calls.append((match[1], source))
        return f"\n\x00{len(calls) - 1}\x00\n"

    body = CALL.sub(hide, body)
    events = []
    kind = "text"
    for part in re.split(r"(^## (?:User|Claude) \(.*$|\x00\d+\x00)", body, flags=re.MULTILINE):
        if part.startswith("\x00"):
            events.append(("call", *calls[int(part.strip("\x00"))]))
        elif HEADING.match(part):
            kind = "user" if part.startswith("## User") else "text"
        elif part.strip():
            events.append((kind, part.strip(), ""))
    return events


def normalise(row: dict) -> dict:
    """The CSVs name their columns, and write "Tool: what" or "Tool (what)", differently."""
    row = {k.removesuffix("_tokens"): v for k, v in row.items() if k != "thinking_tokens"}
    titles = (row.get("tools") or row.get("what") or "").split(" | ")
    titles = [re.sub(r"^konnect:(\w+).*", r"mcp__konnect__\1", t.strip()) for t in titles]
    row["tools"] = " | ".join(re.sub(r"^([\w-]+) \((.*)\)$", r"\1: \2", t.strip()) for t in titles)
    return row


def convert(name: str, rows: list[dict], events: list[tuple[str, str, str]]) -> None:
    clock = datetime(2026, 1, 1, tzinfo=timezone.utc)
    steps, truth = [], []
    position, matched, wanted = 0, 0, 0

    def add(source: str, message: str, category: str, row: dict | None, calls: list[dict]) -> None:
        nonlocal clock
        step = {"step_id": len(steps) + 1, "timestamp": clock.isoformat(), "source": source, "message": message}
        if calls:
            step["tool_calls"] = calls
        seconds = 0.0
        if row:
            seconds = float(row["active_s"])
            written = sum(int(v or 0) for k, v in row.items() if k.startswith("cache_write"))
            step["metrics"] = {
                "prompt_tokens": int(row["input"]) + written + int(row["cache_read"]),
                "cached_tokens": int(row["cache_read"]),
                "completion_tokens": int(row["output"]),
            }
        steps.append(step)
        truth.append({"category": category, "active_s": seconds})
        clock += timedelta(seconds=seconds)

    for row in rows:
        titles = [t.strip() for t in row["tools"].split(" | ") if t.strip()]
        message, calls = [], []
        for title in titles:
            if title.startswith("text: "):  # shortened; the full text comes from the export
                continue
            wanted += 1
            # Paths are shortened differently in the two files, so match those calls by tool alone.
            key = title.split("/")[0] if re.match(r"\w+: /", title) else title.rstrip(".… ")[:40]
            found = next((i for i in range(position, min(position + 60, len(events)))
                          if events[i][0] == "call" and events[i][1].startswith(key)), None)
            source = ""
            if found is not None:
                matched += 1
                for kind, text, _ in events[position:found]:
                    if kind == "user":
                        add("user", EMAIL.sub("[email]", text), row["category"], None, [])
                    elif kind == "text":
                        message.append(text)
                source = events[found][2]
                position = found + 1
                title = events[found][1]
            tool, _, description = title.partition(": ")
            arguments = {"description": description}
            if source:
                arguments["input"] = EMAIL.sub("[email]", source)
            calls.append({"tool_call_id": f"{len(steps)}-{len(calls)}", "function_name": tool, "arguments": arguments})
        if not titles and position < len(events) and events[position][0] == "text":
            message.append(events[position][1])
            position += 1
        add("agent", EMAIL.sub("[email]", "\n".join(message)), row["category"], row, calls)

    folder = FIXTURES / name
    (folder / "agent").mkdir(parents=True, exist_ok=True)
    trajectory = {"schema_version": "ATIF-v1.6", "agent": {"name": "claude-code"}, "steps": steps}
    (folder / "agent" / "trajectory.json").write_text(json.dumps(trajectory, indent=1, ensure_ascii=False), encoding="utf-8", newline="\n")
    (folder / "truth.json").write_text(json.dumps(truth), encoding="utf-8", newline="\n")
    print(f"{name}: {len(rows)} calls -> {len(steps)} steps, {matched}/{wanted} tool calls matched to the export, "
          f"{sum(t['active_s'] for t in truth) / 60:.1f} min")


def main() -> None:
    clone = Path(sys.argv[1])
    for name, (calls, export) in SESSIONS.items():
        with (clone / calls).open(newline="", encoding="utf-8") as f:
            rows = [normalise(row) for row in csv.DictReader(f)]
        convert(name, rows, export_events((clone / export).read_text(encoding="utf-8")))


if __name__ == "__main__":
    main()
