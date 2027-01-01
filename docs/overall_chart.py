# /// script
# requires-python = ">=3.11"
# dependencies = ["matplotlib"]
# ///
"""Draw overall-score-vs-cost.png for the README: each model's total score over the benchmarks against the total cost of its runs.

    uv run docs/overall_chart.py

It reads the published results and prints the figures for the README's table. One run counts per model and benchmark: high effort, and in
the circuit benchmark the board made with the model's own choice of tools. A design that fails outright counts as 0.
"""

import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parent.parent
NAMES = {"claude-opus-5-6": ("Claude Opus 5.6", "#257de0"), "gpt-6.3-astra": ("GPT-6.3 Astra", "#f47230"),
         "gpt-6.2-sol": ("GPT-6.2 Sol", "#c2338b"),
         "gemini-4-carbon": ("Gemini 4 Carbon", "#00b894"), "gemini-4-neon": ("Gemini 4 Neon", "#4a3aa7")}
BENCHMARKS = ("multimeter_interface", "aoa", "mains_psu", "led_driver")
INK, MUTED, GRID = "#191919", "#666666", "#e4e4e4"


def score(benchmark: str, row: dict, trial: Path) -> tuple[float, float]:
    """A run's score, and what it would be if a design that fails outright kept its marks."""
    if benchmark == "multimeter_interface":
        mark = (float(row["guide_review"]) + float(row["interface_review"])) / 2
        return mark, mark
    total = json.loads((trial / "total.json").read_text(encoding="utf-8"))
    if benchmark == "aoa":
        return total["total"], total["without_failing"]
    failed = any(total.get(check, {}).get("passes") is False for check in ("safety", "function"))
    return 0 if failed else total["score"], total["score"]


def totals() -> dict[str, dict]:
    found = {}
    for benchmark in BENCHMARKS:
        results = ROOT / "benchmarks" / benchmark / "results"
        for row in csv.DictReader((results / "summary.csv").open(encoding="utf-8")):
            if row["effort"] != "high" or (benchmark == "multimeter_interface" and "own-choice" not in row["task"]):
                continue
            [trial] = results.glob(f"jobs/*/{row['trial']}")
            model = found.setdefault(row["model"].split("/")[-1], {"cost": 0, "score": 0, "kept": 0, "benchmarks": []})
            if benchmark in model["benchmarks"]:
                raise SystemExit(f"{row['model']} has two runs in {benchmark}: choose one, or take their mean")
            counted, kept = score(benchmark, row, trial)
            model["benchmarks"].append(benchmark)
            model["cost"] += float(row["cost_usd"])
            model["score"] += counted * 100
            model["kept"] += kept * 100
    return found


def draw(models: dict[str, dict], path: Path) -> None:
    plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Helvetica", "Arial", "DejaVu Sans"], "font.size": 10})
    fig, ax = plt.subplots(figsize=(8.4, 5.2))
    white = {"facecolor": "white", "edgecolor": "none", "pad": 1}  # so that the grid doesn't cross the labels
    for key, m in models.items():
        name, colour = NAMES[key]
        if m["kept"] > m["score"]:
            ax.plot([m["cost"]] * 2, [m["score"], m["kept"]], color=colour, linewidth=1.5, linestyle=":", zorder=2)
            ax.plot(m["cost"], m["kept"], "o", markersize=9, color="white", markeredgecolor=colour, markeredgewidth=2, zorder=3)
        ax.plot(m["cost"], m["score"], "o", markersize=11, color=colour, markeredgecolor="white", markeredgewidth=1.5, zorder=4, clip_on=False)
        count = len(m["benchmarks"])
        ax.annotate(name, (m["cost"], m["score"]), (11, 5), textcoords="offset points", va="center", color=INK, fontsize=10, bbox=white)
        ax.annotate(f"all {count} benchmarks" if count == len(BENCHMARKS) else f"only {count} of {len(BENCHMARKS)} benchmarks", (m["cost"], m["score"]), (11, -7),
                    textcoords="offset points", va="center", color=MUTED, fontsize=9, bbox=white)
    ax.set_xlim(0, max(m["cost"] for m in models.values()) * 1.3)
    most = 100 * len(BENCHMARKS)
    ax.set_ylim(-0.04 * most, most)
    ax.set_yticks(range(0, most + 1, 50))
    ax.xaxis.set_major_formatter("${x:.0f}")
    ax.set_xlabel("Total cost of the runs (US$, at API prices for subscriptions)", color=MUTED)
    ax.set_title(f"Total score, out of {most}. Up and to the left is better", loc="left", color=INK, fontsize=11)
    ax.grid(color=GRID, linewidth=0.8)
    ax.tick_params(length=0, colors=MUTED)
    ax.spines[:].set_visible(False)
    fig.suptitle("Total score against total cost, all at high effort", x=0.01, ha="left", color=INK, fontsize=13, fontweight="bold")
    key = [Line2D([], [], marker="o", linestyle="", color=MUTED, markersize=9, label="failed designs count as 0"),
           Line2D([], [], marker="o", linestyle="", color="white", markeredgecolor=MUTED, markeredgewidth=2, markersize=8, label="if they kept their marks")]
    fig.legend(handles=key, loc="lower left", ncols=2, frameon=False, labelcolor=INK, handletextpad=0.2, columnspacing=1.4)
    fig.tight_layout(rect=(0, 0.06, 1, 0.98))
    fig.savefig(path, dpi=200, facecolor="white")


if __name__ == "__main__":
    models = totals()
    for key, m in sorted(models.items(), key=lambda item: -item[1]["score"]):
        print(f"{NAMES[key][0]}: {m['score']:.0f} of {100 * len(BENCHMARKS)} ({m['kept']:.0f} with failed designs' marks), ${m['cost']:.2f}, {', '.join(m['benchmarks'])}")
    draw(models, Path(__file__).with_name("overall-score-vs-cost.png"))
