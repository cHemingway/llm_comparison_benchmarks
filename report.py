"""Write summary.md, the readable report, and its charts. Used by summarise.py.

summary.csv and stages.csv have every column at full precision, so this only shows what a person needs.
"""

import json
import os
import re
import statistics
from collections import Counter
from pathlib import Path
from urllib.parse import quote

from pcb_checks import headlines
from transcripts import load

MAX_LINKS = 10
# What earns full marks, shown beside what a design got. These are in benchmarks/aoa (score.py and cost.py) and benchmarks/mains_psu/scoring/limits.json too.
GOALS = {"Mean angle error": "2.0\u00b0", "Cost of each board": "$25.00",
         "Size": "3.0 cm\u00b3", "Cost of each, for 50": "$1.50", "Input power with no load": "40 mW", "Efficiency at 20 mA": "60%", "Efficiency at 50 mA": "70%"}
VIEWER = "viewer/?job=../jobs/"  # works in summary.md through a local web server. export_benchmark.py makes it a public link.
SUBSCRIPTION = {"CLAUDE_FORCE_OAUTH", "CODEX_FORCE_AUTH_JSON"}
# Five colours that stay distinct in every pairing, also for colour-blind readers.
COLOURS = ["#257de0", "#f47230", "#00b894", "#4a3aa7", "#b0204f"]
INK, MUTED, GRID = "#191919", "#666666", "#e4e4e4"


def reviews_in(rows: list[dict]) -> dict[str, str]:
    """{kind: title} of each review-<kind>.json that some trial has."""
    kinds = [c.removesuffix("_review") for c in rows[0] if c.endswith("_review")]
    return {k: f"{k.replace('_', ' ').capitalize()} review" for k in sorted(kinds)}


def was_capped(r: dict, kind: str) -> bool:
    """Whether a fatal fault in electrical.json lowered this review's score."""
    before = r.get(f"{kind}_uncapped")
    return before is not None and r[f"{kind}_review"] < before


# Formatting

def cell(value) -> str:
    if value in (None, ""):
        return "-"
    return str(value).replace("|", "\\|").replace("<", "&lt;").replace("\n", " ")


def link(label: str, path: str) -> str:
    for char in "\\[]|":
        label = label.replace(char, "\\" + char)
    target = path if path.startswith("file:") else quote(path, safe="/")
    return f"[{label.replace('<', '&lt;')}]({target})"


def table(columns: list[str], lines: list[list[str]], right: tuple[str, ...] = ()) -> str:
    rows = [columns, ["---:" if c in right else "---" for c in columns], *lines]
    return "\n".join("| " + " | ".join(line) + " |" for line in rows)


def details(summary: str, body: str) -> str:
    return f"<details>\n<summary>{summary}</summary>\n\n{body}\n\n</details>"


def minutes(seconds) -> str:
    if seconds is None:
        return "-"
    return f"{seconds:.0f} s" if seconds < 60 else f"{seconds / 60:.0f} min"


def money(value) -> str:
    return "-" if value is None else f"${value:.2f}"


def percent(value) -> str:
    return "-" if value is None else f"{value:.0%}"


def tokens(value) -> str:
    if value is None:
        return "-"
    return f"{value / 1e6:.1f}M" if value >= 1e6 else f"{value / 1e3:.0f}k"


def model_name(r: dict) -> str:
    """claude-opus-5-6 -> Claude Opus 5.6, gpt-6.3-astra -> GPT-6.3 Astra."""
    name = re.sub(r"(?<=\d)-(?=\d)", ".", (r["model"] or r["agent"] or "?").split("/")[-1])
    words = [w if w[:1].isdigit() else w.capitalize() for w in name.split("-")]
    return re.sub(r"^Gpt ", "GPT-", " ".join(words))


# What each trial is called

USUAL_EFFORT = "high"  # goes without saying in a label
EFFORTS = {"xhigh": "Extra high", "extra": "Extra high"}


def main_tool(used: list[str]) -> str:
    """The first tool an agent lists, without the parts of it that it used: "KiCad CLI 10.0.9" and "KiCad 10.0.9 (kicad-cli, pcbnew)" are KiCad 10.0.9."""
    return re.sub(r"^KiCad CLI\b", "KiCad", re.sub(r"\s*\(.*\)$", "", used[0])) if used else ""


def tools(job: Path, r: dict) -> list[str]:
    """What the agent says it used, from its design.json, main tool first."""
    listed = load(job / r["trial"] / "artifacts" / "app" / "output" / "design.json").get("tools")
    # Drop the packaging part of a version, as in 7.0.11+dfsg-1build4.
    return [re.sub(r"(\d)\+\S+", r"\1", str(t)) for t in listed] if isinstance(listed, list) else []


def describe(job: Path, rows: list[dict]) -> list[dict]:
    """rows with names for people: model, task, main tool, and a label that tells the trials apart.

    A label is the model, and its effort if that isn't the usual one. The tool is added only if the trials used different ones."""
    short = [(r["task"] or "").split("/")[-1] for r in rows]
    shared = os.path.commonprefix(sorted(set(short))) if len(set(short)) > 1 else ""
    shared = shared[: shared.rfind("-") + 1]
    described = []
    for r, task in zip(rows, short):
        name, used = task.removeprefix(shared).replace("-", " "), tools(job, r)
        main = main_tool(used)
        named = not main or name.lower() in main.lower()
        described.append({**r, "source": load(job / r["trial"] / "source.json"), "name": model_name(r), "used": used, "task_name": name,
                          "tooling": (main or name) if named or len(set(short)) == 1 else f"{main} ({name})",
                          "tool": re.sub(r"( \d+)[\d.]*$", r"\1", main) if main and not named else name})
    described.sort(key=lambda r: (bool(r["source"]), r["name"], r["task_name"], r["trial"] or ""))
    varied = len({r["tool"] for r in described}) > 1
    for r in described:
        effort = "" if r["effort"] in (None, "", USUAL_EFFORT) else f" ({EFFORTS.get(r['effort'], r['effort'].capitalize())})"
        r["model_effort"] = r["name"] + effort
        r["title"] = r["model_effort"] + (f", {r['tool']}" if varied else "")
        r["point"] = r["tool"] if varied else r["title"]  # its name in a chart whose colours show the model
    for group in combinations(described):
        for number, r in enumerate(group, start=1):
            r["run"], r["of"] = number, len(group)
            r["label"] = r["title"] + (f", run {number}" if len(group) > 1 else "")
    return described


def combinations(rows: list[dict]) -> list[list[dict]]:
    """The trials of each model on each task. Imported runs are kept apart from the ones made here."""
    groups = {}
    for r in rows:
        groups.setdefault((r["name"], r["agent"], r["effort"], r["task_name"], bool(r["source"])), []).append(r)
    return list(groups.values())


# Sections

def on_subscription(job: Path, r: dict) -> bool:
    agent = (load(job / r["trial"] / "result.json").get("config") or {}).get("agent") or {}
    return bool(SUBSCRIPTION & set(agent.get("env") or {}))


def board_size(r: dict) -> str:
    if r["board_area_cm2"] is None:
        return "-"
    return f"{r['board_width_mm']:.0f} x {r['board_height_mm']:.0f} mm ({r['board_area_cm2']:.0f} cm²)"


def results(job: Path, rows: list[dict]) -> list[str]:
    checks = {r["trial"]: load(job / r["trial"] / "verifier" / "checks.json") for r in rows}
    titles = reviews_in(rows)
    reviews = [k for k in titles if any(r[f"{k}_review"] is not None for r in rows)]
    subscription = {r["trial"] for r in rows if on_subscription(job, r)}
    failed = any(r["error"] for r in rows)
    priced = any(r["bom_usd"] is not None for r in rows)
    columns = ["Model", "Tools", *(titles[k] for k in reviews), "Checks" if any(checks.values()) else "Reward",
               *(["Parts cost", "Board size"] if priced else []), "Time", "Cost", *(["Error"] if failed else []), "Open"]

    def score(r: dict) -> str:
        if found := checks[r["trial"]]:
            return f"{sum(bool(c.get('passed')) for c in found.values())}/{len(found)}"
        return f"{r['reward']:.2f}" if isinstance(r["reward"], (int, float)) else cell(r["reward"])

    def review(r: dict, kind: str) -> str:
        return percent(r[f"{kind}_review"]) + (" ‡" if was_capped(r, kind) else "")

    def links(r: dict) -> str:
        files = {p.rsplit("/", 1)[-1].lower(): p for p in reversed((r["artifacts"] or "").split(";")) if p}
        found = [link(label, files[name]) for label, name in
                 (("schematic", "schematic.pdf"), ("PCB", "pcb.pdf"), ("README", "readme.md")) if name in files]
        found += [link("transcript", r["trajectory"])] if r["trajectory"] else []
        found.insert(0, f"[**viewer**]({VIEWER}{quote(job.name)}&trial={quote(r['trial'])})")
        return ", ".join(found + ([f"[source]({r['source']['url']})"] if r["source"] else [])) or "-"

    lines = [[cell(r["model_effort"]) + (f", run {r['run']}" if r["of"] > 1 else "") + (" †" if r["source"] else ""), cell(r["tooling"]), *(review(r, k) for k in reviews), score(r),
              *([f"{money(r['bom_usd'])} ({money(r['bom_without_dsub_usd'])})" if r["bom_usd"] is not None else "-", board_size(r)] if priced else []),
              minutes(r["agent_s"]), money(r["cost_usd"]) + ("\\*" if r["trial"] in subscription and r["cost_usd"] else ""),
              *([cell(r["error"])] if failed else []), links(r)] for r in rows]
    parts = [table(columns, lines, tuple(c for c in columns if c not in ("Model", "Tools", "Error", "Open")))]
    notes = ["Time is the agent's own, without starting the sandbox or scoring."]
    if priced:
        notes.append("Parts cost is an estimate for one board, a guide to how complex the design is. In brackets: without the "
                     "50-way connector, whose price depends mostly on the supplier.")
    if subscription:
        notes.append("\\* Ran on a subscription: this is what it would have cost at API prices.")
    for name, url, note in dict.fromkeys((s["name"], s["project"], s["note"]) for r in rows if (s := r["source"])):
        notes.append(f"† From [{name}]({url}), not run here. {note}")
    if any(was_capped(r, k) for r in rows for k in reviews):
        notes.append("‡ Capped, because the electrical checks found a fault that means the board can't work. The graphs and averages "
                     "use the capped score.")
    if any(r["used"] for r in rows):
        notes.append("Tool versions are as reported by the agent.")
    return parts + [" ".join(notes)]


def spread(values: list, show) -> str:
    """The mean, and the lowest and highest in brackets."""
    known = [v for v in values if isinstance(v, (int, float))]
    if not known:
        return "-"
    low, high = show(min(known)), show(max(known))
    return show(statistics.mean(known)) + (f" ({low} to {high})" if low != high else "")


def combination_section(rows: list[dict]) -> list[str]:
    """The mean and spread of each combination of model and task, if any was run more than once."""
    groups = combinations(rows)
    if all(len(group) == 1 for group in groups):
        return []
    titles = reviews_in(rows)
    kinds = [k for k in titles if any(r[f"{k}_review"] is not None for r in rows)]
    several = len(kinds) > 1
    columns = ["Model", "Tools", "Runs", *(["Average score"] if several else []), *(titles[k] for k in kinds), "Reward", "Time", "Cost"]
    lines, short = [], False
    for group in groups:
        # A run without a score says how often a model fails, so it is counted here even though no mean can include it.
        scored = sum((overall(r, kinds) if kinds else r["reward"]) is not None for r in group)
        short |= scored < len(group)
        lines.append([cell(group[0]["model_effort"]) + (" †" if group[0]["source"] else ""), cell(group[0]["task_name"]),
                      str(len(group)) if scored == len(group) else f"{len(group)}, {scored} scored",
                      *([spread([overall(r, kinds) for r in group], percent)] if several else []),
                      *(spread([r[f"{k}_review"] for r in group], percent) for k in kinds),
                      spread([r["reward"] for r in group], lambda v: f"{v:.2f}"),
                      spread([r["agent_s"] for r in group], minutes), spread([r["cost_usd"] for r in group], money)])
    notes = ["The mean of the runs, with the lowest and highest in brackets if they differ. Time and cost are as in the table of scores below."]
    if several:
        notes.append("The average score is the plain average of a run's reviews.")
    if short:
        notes.append("Runs without a score are left out of the score means, so read those together with the number scored.")
    return ["## Mean and spread", table(columns, lines, tuple(columns[3:])), " ".join(notes)]


def overall(r: dict, kinds: list[str]) -> float | None:
    """The plain average of a trial's reviews, or None if it is missing one that others have."""
    scores = [r[f"{k}_review"] for k in kinds]
    return sum(scores) / len(scores) if scores and None not in scores else None


def chart(rows: list[dict], key: str, scale: float, axis: str, title: str, path: Path) -> bool:
    """A point per trial: the average of its reviews, or its reward if there are none. False if there is too little to plot."""
    kinds = [k for k in reviews_in(rows) if any(r[f"{k}_review"] is not None for r in rows)]
    rows = [{**r, "score": overall(r, kinds) if kinds else r["reward"]} for r in rows]
    rows = [r for r in rows if isinstance(r["score"], (int, float)) and r[key] is not None]
    if len(rows) < 2:
        return False
    runs, rows = rows, [{**g[0], "score": statistics.mean(r["score"] for r in g), key: statistics.mean(r[key] for r in g),
                         "point": g[0]["point"] if len(g) == 1 or g[0]["point"] == g[0]["title"] else g[0]["task_name"]} for g in combinations(rows)]
    repeated = len(runs) > len(rows)
    measure = "Reward" if not kinds else f"{kinds[0].capitalize()} review" if len(kinds) == 1 else f"Average of {' and '.join(kinds)} reviews"
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.ticker import LogLocator, NullLocator

    plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Helvetica", "Arial", "DejaVu Sans"], "font.size": 10})
    names, tasks = list(dict.fromkeys(r["name"] for r in rows)), list(dict.fromkeys(r["task_name"] for r in rows))
    # More than five colours can't all be told apart, so then only the labels name the models.
    colour = dict(zip(names, COLOURS)) if len(names) <= len(COLOURS) else dict.fromkeys(names, COLOURS[0])
    shape = {t: "osD^v"[i % 5] for i, t in enumerate(tasks)}
    fig, ax = plt.subplots(figsize=(8.4, 5.2))
    points = [(r[key] / scale, r["score"] * 100, r) for r in rows]
    single = [(r[key] / scale, r["score"] * 100, r) for r in runs]  # the same as points if nothing was repeated
    nearest, furthest = min(p[0] for p in single), max(p[0] for p in single)
    wide = nearest > 0 and furthest / nearest > 8  # too spread out for an even scale
    counts = Counter((r["name"], r["task_name"], bool(r["source"])) for r in runs)
    for x, y, r in single:
        if counts[r["name"], r["task_name"], bool(r["source"])] > 1:  # small and pale, under the mean but over its label
            ax.plot(x, y, shape[r["task_name"]], markersize=5, zorder=2.5, clip_on=False, color=colour[r["name"]], alpha=0.45, markeredgewidth=0)
    for x, y, r in points:
        # Colour is always the model. Imported runs are hollow, so they don't read as part of the comparison.
        own = colour[r["name"]]
        style = {"color": "white", "markeredgecolor": own, "markeredgewidth": 2.2} if r["source"] else {"color": own, "markeredgecolor": "white", "markeredgewidth": 1.5}
        ax.plot(x, y, shape[r["task_name"]], markersize=10, zorder=3, clip_on=False, **style)
        same = [p[0] for p in points if p[2]["name"] == r["name"]]
        left = len(same) == 2 and x == min(same) and same[0] != same[1]  # labels point away from each other
        text = r["point"] if len(names) <= len(COLOURS) else r["title"]
        ax.annotate(text, (x, y), (-9 if left else 11 if r["source"] else 9, 0), textcoords="offset points", va="center",
                    ha="right" if left else "left", color=MUTED, fontsize=9, zorder=2,
                    bbox={"facecolor": "white", "edgecolor": "none", "pad": 1})
    ax.set_xlabel(axis + (", log scale" if wide else ""), color=MUTED)
    ax.set_title(measure, loc="left", color=INK, fontsize=11)
    if wide:
        ax.set_xscale("log")
        ax.set_xlim(nearest * 0.55, furthest * 2)
        ax.xaxis.set_major_locator(LogLocator(subs=(1, 2, 5)))
        ax.xaxis.set_major_formatter("{x:g}")
        ax.xaxis.set_minor_locator(NullLocator())
    else:
        ax.set_xlim(0, furthest * 1.22)
    ax.set_ylim(max(0, (min(p[1] for p in single) // 10) * 10 - 5), 103)
    ax.yaxis.set_major_formatter("{x:.0f}%")
    ax.grid(color=GRID, linewidth=0.8)
    ax.tick_params(length=0, colors=MUTED)
    ax.spines[:].set_visible(False)
    models, others = [], []  # the key: colours on one line, shapes on the next
    if 1 < len(names) <= len(COLOURS):
        models = [Line2D([], [], marker="o", linestyle="", color=colour[n], markersize=9, label=n) for n in names]
    if len(tasks) > 1:
        others = [Line2D([], [], marker=shape[t], linestyle="", color=MUTED, markersize=8, label=t) for t in tasks]
    if any(r["source"] for r in rows):
        others.append(Line2D([], [], marker="o", linestyle="", color="white", markeredgecolor=MUTED, markeredgewidth=1.5, markersize=9, label="hollow: earlier run"))
    if repeated:
        others.append(Line2D([], [], marker="o", linestyle="", color=MUTED, alpha=0.45, markeredgewidth=0, markersize=5, label="small: single runs, large: their mean"))
    fig.suptitle(title, x=0.01, ha="left", color=INK, fontsize=13, fontweight="bold")
    lines = [line for line in (others, models) if line]  # from the bottom up
    for number, line in enumerate(lines):
        fig.legend(handles=line, loc="lower left", ncols=len(line), frameon=False, labelcolor=INK,
                   handletextpad=0.2, columnspacing=1.4, bbox_to_anchor=(0.0, 0.055 * number))
    fig.tight_layout(rect=(0, 0.06 * len(lines), 1, 0.98))
    fig.savefig(path, dpi=200, facecolor="white")
    plt.close(fig)
    return True


def charts(root: Path, rows: list[dict]) -> list[str]:
    parts = []
    for key, scale, axis, word in (("cost_usd", 1, "Cost (US$, at API prices for subscriptions)", "cost"),
                                   ("agent_s", 60, "Agent time (minutes)", "time")):
        path = root / f"summary-score-vs-{word}.png"
        path.unlink(missing_ok=True)
        if chart(rows, key, scale, axis, f"Score against {word}: up and to the left is better", path):
            points = "the mean and each run of every combination" if any(r["of"] > 1 for r in rows) else "one point per trial"
            parts.append(f"![Scatter graph of score against {word}, {points}]({path.name})")
    return ["## Score against cost and time", *parts] if parts else []


def checks_file(folder: Path) -> str:
    """Where a trial's checks.json is, from its folder. In the folder that its total was worked out from, if the trial was scored again."""
    again = f"{load(folder / 'total.json').get('angle_from', 'verifier')}/checks.json"
    return again if (folder / again).is_file() else "verifier/checks.json"


def check_section(job: Path, rows: list[dict]) -> list[str]:
    """The verifier's checks.json, one column per trial."""
    checked = [(r, c) for r in rows if (c := load(job / r["trial"] / checks_file(job / r["trial"])))]
    if not checked:
        return []
    names = list(dict.fromkeys(name for _, c in checked for name in c))
    lines = [[f"A{number} {cell(name)}"] + [{True: "pass", False: "**fail**"}.get((c.get(name) or {}).get("passed"), "-") for _, c in checked]
             for number, name in enumerate(names, 1)]  # as in viewer/
    body = table(["Check", *(cell(r["label"]) for r, _ in checked)], lines)
    if all((c.get(name) or {}).get("passed") for _, c in checked for name in names):
        return ["## Automatic checks", f"All {len(checked)} trials pass all {len(names)} checks.", details("The checks", body)]
    return ["## Automatic checks", body]


def electrical_section(job: Path, rows: list[dict]) -> list[str]:
    """The fatal faults in electrical.json, and what they did to the reviews."""
    found = {r["trial"]: load(job / r["trial"] / "electrical.json") for r in rows}
    if not any(found.values()):
        return []

    def effect(r: dict) -> str:
        changed = [f"{k.replace('_', ' ')} {percent(r[f'{k}_uncapped'])} to {percent(r[f'{k}_review'])}" for k in reviews_in(rows) if was_capped(r, k)]
        return cell(", ".join(changed))

    lines = []
    for r in rows:
        if checks := found[r["trial"]]:
            faults = "<br>".join(f"**{cell(f['check'])}:** {cell(f['detail'])}" for f in checks["fatal"]) or "none"
            lines.append([cell(r["label"]), faults, effect(r), cell(", ".join(checks["not_checked"]))])
        else:
            lines.append([cell(r["label"]), "**not run**", "-", "-"])
    cap = percent(next(c["cap"] for c in found.values() if c))
    return ["## Electrical checks", "A script follows the copper to find faults that mean the board can't work. Each fatal fault caps the "
            f"review it belongs to at {cap}. Parts not checked are ones the script has no pinout for, and they don't affect the score.",
            table(["Trial", "Fatal faults", "Capped", "Parts not checked"], lines)]


def agreed(runs: list[dict]) -> dict[str, dict]:
    """Each item's commonest answer over the reviews (the lower one if tied), with evidence from a review that gave it."""
    order, found = ["no", "partial", "yes", "n/a", "unclear"], {}
    for name in dict.fromkeys(i["id"] for run in runs for i in run["items"]):
        items = [i for run in runs for i in run["items"] if i["id"] == name]
        given = [i["answer"] for i in items]
        answer = min(set(given), key=lambda a: (-given.count(a), order.index(a)))
        found[name] = {**next(i for i in items if i["answer"] == answer), "votes": (given.count(answer), len(given))}
    return found


def shown(item: dict | None) -> str:
    if not item:
        return "-"
    votes, of = item["votes"]
    return (f"**{item['answer']}**" if item["answer"] == "no" else item["answer"]) + (f" ({votes} of {of})" if votes < of else "")


def review_section(job: Path, rows: list[dict], kind: str, title_of: str) -> list[str]:
    reviewed = [(r, v) for r in rows if (v := load(job / r["trial"] / f"review-{kind}.json")).get("runs")]
    if not reviewed:
        return []

    refs = {i["id"]: i["ref"] for r, _ in reviewed for i in load(job / r["trial"] / f"rules-{kind}.json").get("items", []) if "ref" in i}

    def title(item: str) -> str:
        return cell(f"{refs.get(item, '')} {item.replace('_', ' ')}".strip())

    answers = [agreed(review["runs"]) for _, review in reviewed]
    lines = [["**score**", *(f"**{percent(r[f'{kind}_review'])}**" for r, _ in reviewed)]]
    if any(was_capped(r, kind) for r, _ in reviewed):
        lines.append(["before the cap", *(percent(review["score"]) for _, review in reviewed)])
    repeated = any(len(review["runs"]) > 1 for _, review in reviewed)
    if repeated:
        lines.append(["each review", *(", ".join(percent(run["score"]) for run in review["runs"]) for _, review in reviewed)])
    lines += [[title(name)] + [shown(found.get(name)) for found in answers]
              for name in dict.fromkeys(name for found in answers for name in found)]
    parts = [f"## {title_of}: {reviewed[0][1]['title']}",
             f"Checked by {' or '.join(dict.fromkeys(v['model'] for _, v in reviewed))} against: {reviewed[0][1]['source']}. The score is weighted and leaves out "
             "anything unclear or not applicable. " + ("Each board was reviewed more than once: the score is the mean, and the table "
             "shows the commonest answer, with how many reviews gave it if they disagreed. " if repeated else "")
             + "Open the evidence below it for the reasons.",
             table(["Item", *(cell(r["label"]) for r, _ in reviewed)], lines)]
    for (r, _), items in zip(reviewed, answers):
        body = table(["Item", "Answer", "Evidence"], [[title(i["id"]), i["answer"], cell(("By script: " if i.get("by") == "script" else "") + i["evidence"])] for i in items.values()])
        parts.append(details(f"Evidence: {cell(r['label'])}", body))
    return parts


def parts_section(job: Path, rows: list[dict]) -> list[str]:
    """What the parts cost, and the dearest ones."""
    priced = [(r, v) for r in rows if (v := load(job / r["trial"] / "board-facts.json")).get("lines")]
    if not priced:
        return []

    def dearest(lines: list[dict]) -> str:
        return ", ".join(f"{cell(i['mpn'])}{f' x{i['quantity']}' if i['quantity'] > 1 else ''} {money(i['total_usd'])}" for i in lines[:6])

    body = table(["Board", "Total", "Without D-sub", "Parts", "Different parts", "Dearest"],
                 [[cell(r["label"]), money(v["total_usd"]) + (f" (no price for {len(v['missing'])})" if v["missing"] else ""),
                   money(v["without_dsub_usd"]), str(v["parts"]), str(v["different_parts"]), dearest(v["lines"])] for r, v in priced],
                 ("Total", "Without D-sub", "Parts", "Different parts"))
    return ["## Parts cost", "Estimated from the BOM for one board, at single-board quantities and mostly at LCSC prices. The same part costs the "
            "same on every board. The bare board, assembly, shipping and minimum order quantities are left out. Prices and their "
            "sources are in `benchmarks/multimeter_interface/scoring/prices.json`.", body]


def stage_section(rows: list[dict], stage_rows: list[dict]) -> list[str]:
    if not stage_rows:
        return []
    by_trial = {r["trial"]: [s for s in stage_rows if s["trial"] == r["trial"]] for r in rows}
    names = list(dict.fromkeys(s["stage"] for r in rows for s in by_trial[r["trial"]]))

    def show(s: dict) -> str:
        return f"{minutes(s['time_s'])}, {'~' if s['cost_estimated'] and s['cost_usd'] is not None else ''}{money(s['cost_usd'])}"

    if len(names) <= 6:
        lines = [[cell(r["label"])] + [next((show(s) for s in by_trial[r["trial"]] if s["stage"] == n), "-") for n in names]
                 for r in rows if by_trial[r["trial"]]]
        body = table(["Trial", *(cell("PCB" if n == "pcb" else n.capitalize()) for n in names)], lines)
    else:
        body = table(["Trial", "Stage", "Time and cost"],
                     [[cell(r["label"]), cell(s["stage"]), show(s)] for r in rows for s in by_trial[r["trial"]]])
    return ["## Stages", body, "Stage boundaries are chosen by a model, so times are approximate. "
            "`~` marks a cost shared out by token count. `stages.csv` has the tokens and steps."]


def run_section(rows: list[dict]) -> list[str]:
    columns = ["Trial", "Agent", "Effort", "Input tokens", "of which cached", "Output tokens", "Tool calls", "Trial folder"]
    lines = [[cell(r["label"]), cell(f"{r['agent']} {r['agent_version'] or ''}".strip()), cell(r["effort"]), tokens(r["input_tokens"]),
              percent(r["cached_tokens"] / r["input_tokens"]) if r["input_tokens"] and r["cached_tokens"] is not None else "-",
              tokens(r["output_tokens"]), cell(r["tool_calls"]), cell(r["trial"])] for r in rows]
    parts = ["## Run details", table(columns, lines, ("Input tokens", "of which cached", "Output tokens", "Tool calls"))]
    if any(r["used"] for r in rows):
        parts.append("All the tools each agent reported:\n\n" + "\n".join(
            f"- **{cell(r['label'])}:** {cell(', '.join(r['used']))}" for r in rows if r["used"]))
    if missing := [f"{cell(r['label'])} ({cell(r['collection'])})" for r in rows if r["collection"]]:
        parts.append("Files Harbor could not save: " + "; ".join(missing) + ".")
    return parts


def file_section(rows: list[dict]) -> list[str]:
    def links(paths: str) -> str:
        items = paths.split(";")
        found = [link(p.rsplit("/", 1)[-1], p) for p in items[:MAX_LINKS]]
        if len(items) > MAX_LINKS:
            found.append(link(f"+{len(items) - MAX_LINKS} more", os.path.commonpath(items).replace("\\", "/")))
        return ", ".join(found)

    lines = []
    for r in rows:
        if r["artifacts"]:
            lines.append(f"- **{cell(r['label'])}:** {links(r['artifacts'])}")
        if r["working_files"]:
            lines.append(f"- **{cell(r['label'])}, scratch files:** {links(r['working_files'])}")
    return ["## Files", "\n".join(lines)] if lines else []


def shown_figures(figures: list[tuple]) -> list[dict]:
    return [{"name": n, "value": percent(v) if isinstance(v, float | int) else v, **({"goal": GOALS[n]} if n in GOALS else {})} for n, v in figures if v is not None]


def overall_result(folder: Path) -> dict | None:
    """A trial's total and what it was measured at, for viewer/, from the total.json that its benchmark wrote, if it writes one."""
    found = load(folder / "total.json")
    if "viewer" in found:  # the benchmark has made it already
        return found["viewer"]
    if "labels" in found:
        return supply_result(found)
    if "without_failing" not in found:
        return None
    parts, error = found["parts"], load(folder / found.get("angle_from", "verifier") / "angles.json").get("mean_error")
    each = load(folder / "cost.json").get("unit_usd")
    figures = [("Mean angle error", None if error is None else f"{error:.1f}\u00b0"), ("Angle marks", parts.get("angle")),
               ("Design review marks", parts.get("review")), ("Cost of each board", None if each is None else money(each)), ("Cost marks", parts.get("cost"))]
    return {"total": found["total"], "failed": found["failed"], "without_failing": found["without_failing"],
            "figures": shown_figures(figures)}


def supply_result(found: dict) -> dict:
    """The same for the mains benchmark. A supply that fails keeps its score, and ranks below those that pass."""
    size, cost, power = found["size"], found["cost"], found["efficiency"]
    failed = [name.split(":")[0] for kind in ("safety", "function") for name in found[kind]["failed"]]
    state = {True: "Passes", False: "Fails", None: "Not settled"}
    checks = [(kind.capitalize(), "Partial" if found[kind].get("partial") else state[found[kind]["passes"]]) for kind in ("safety", "function")]
    figures = [*checks,
               ("Size", f"{size['size_cm3']:.1f} cm\u00b3" if "size_cm3" in size else None), ("Size of the STEP file", f"{size['step_cm3']:.1f} cm\u00b3" if "step_cm3" in size else None), ("Size marks", size["mark"]),
               ("Cost of each, for 50", money(cost["with_hand_forming_usd"]) if "with_hand_forming_usd" in cost else None), ("Cost marks", cost["mark"]),
               ("Input power with no load", f"{power['no_load_mw']:.0f} mW" if "no_load_mw" in power else None),
               ("Efficiency at 20 mA", power.get("efficiency_20ma")), ("Efficiency at 50 mA", power.get("efficiency_50ma")),
               ("Efficiency marks", power["mark"])]
    return {"total": found["score"], "failed": failed, "without_failing": None,
            "figures": shown_figures(figures)}


def review_headlines(folder: Path, kinds: list[str]) -> dict[str, dict]:
    """Each check's result and goal, for the answers that the viewer shows."""
    return {k: headlines.of_review(folder, k, agreed(load(folder / f"review-{k}.json").get("runs", []))) for k in kinds}


def viewer_index(job: Path, rows: list[dict]) -> dict:
    """What viewer/ needs to know about a job, as a web page can't list a folder. Paths are from the trial's folder."""
    subscription = {r["trial"] for r in rows if on_subscription(job, r)}

    def trial(r: dict) -> dict:
        folder = job / r["trial"]
        inside = [p.split(f"{job.name}/{r['trial']}/", 1)[-1] for p in (r["artifacts"] or "").split(";") if p]
        reviews = [k for k in reviews_in(rows) if (folder / f"review-{k}.json").is_file()]
        return {
            "trial": r["trial"], "label": r["label"], "model": r["name"], "tools": r["tooling"], "effort": r["effort"],
            "source": r["source"] or None, "agent_s": r["agent_s"], "cost_usd": r["cost_usd"], "subscription": r["trial"] in subscription,
            "error": r["error"] or None, "result": overall_result(folder),
            "reviews": reviews, "headlines": review_headlines(folder, reviews), "checks": checks_file(folder),
            "has": [n for n in ("brief.md", "trajectory.md", "verifier/checks.json", "electrical.json", "marks.json", "angle-detail.json", "pcb-in-case.json",
                                "cost.json", "board-facts.json", "total.json") if (folder / n).is_file()],
            "outputs": [p for p in inside if "/output/" in p],
        }

    return {"job": job.name, "trials": [trial(r) for r in rows]}


def write(root: Path, job: Path, rows: list[dict], stage_rows: list[dict]) -> None:
    rows = describe(job, rows)
    lock, notes = load(job / "lock.json"), job / "notes.md"  # notes: caveats written by hand
    version = (lock.get("harbor") or {}).get("version") or "unknown"
    started = (lock.get("created_at") or "unknown")[:16].replace("T", " ")
    (job / "viewer.json").write_text(json.dumps(viewer_index(job, rows), indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    parts = [f"# Results: {job.name}", f"Started {started} UTC with Harbor {version}. Full figures: "
             f"{link('summary.csv', 'summary.csv')}, {link('stages.csv', 'stages.csv')}."]
    parts += charts(root, rows)
    parts += combination_section(rows)
    parts += ["## Scores", *results(job, rows)]
    parts += ["## Caveats", notes.read_text(encoding="utf-8").strip()] if notes.is_file() else []
    parts += check_section(job, rows) + electrical_section(job, rows)
    for kind, title in reviews_in(rows).items():
        parts += review_section(job, rows, kind, title)
    parts += parts_section(job, rows)
    parts += stage_section(rows, stage_rows) + run_section(rows) + file_section(rows)
    (root / "summary.md").write_text("\n\n".join(parts) + "\n", encoding="utf-8")
