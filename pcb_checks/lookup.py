"""Reviewers look up the datasheet values that a loss model needs, each on their own, and their efficiencies are compared.

A person's losses.json in the trial's folder is used instead of theirs, if there is one.
"""

import json
from collections.abc import Callable
from pathlib import Path

from . import review as reviewing


def read_reply(reply: str, kinds: tuple[str, ...], efficiency: Callable[[dict], dict]) -> dict:
    """Checked by running it, so a missing value is an error here. A design that can't give the load by these values is an answer."""
    given = json.loads(reply[reply.index("{") : reply.rindex("}") + 1])
    if "unsupported" not in given:
        if given["losses"].get("kind") not in kinds:
            raise ValueError(f"kind must be {' or '.join(kinds)}")
        try:
            given["efficiency"] = efficiency(given["losses"])
        except ValueError as exc:
            given["cannot"] = str(exc)
    return given


def look_up(results: Path, system: str, thing: str, read: Callable[[str], dict], reviewers: dict[str, str]) -> list[str]:
    """Ask whoever hasn't answered yet. The review must have made its files already. thing: what the design is, such as supply."""
    folder, told = (results / "review-files").resolve(), []
    for reviewer, model in reviewers.items():
        target = results / f"losses-{reviewer}.json"
        if target.is_file():
            continue
        try:
            listing = ", ".join(sorted(p.name for p in folder.iterdir() if p.name != "facts.md"))
            prompt = f"{(folder / 'facts.md').read_text(encoding='utf-8')}\n\nFiles: {listing}\n\nGive the values for this {thing}."
            found = read(reviewing.ask(reviewer, model, system, prompt, folder))
        except Exception as exc:  # it can be asked again by running this again
            told.append(f"efficiency, {reviewer}: NOT DONE, {type(exc).__name__}: {exc}")
            continue
        target.write_text(json.dumps(found, indent=2, ensure_ascii=False), encoding="utf-8")
    return told


def compare(results: Path, efficiency: Callable[[dict], dict], agreement: float, figures: tuple[str, ...], load: str, reviewers: dict[str, str]) -> dict:
    """The mean of the reviewers' results, if their marks are close. If not, a person has to write losses.json.
    figures: what efficiency() gives besides the mark. load: the load in words."""
    if (own := results / "losses.json").is_file():
        return efficiency(json.loads(own.read_text(encoding="utf-8"))) | {"from": "losses.json"}
    files = {r: results / f"losses-{r}.json" for r in reviewers}
    if absent := [r for r, f in files.items() if not f.is_file()]:
        return {"mark": None, "needs": f"values from {', '.join(absent)}"}
    given = {r: json.loads(f.read_text(encoding="utf-8")) for r, f in files.items()}
    if odd := [f"{r}: {g['unsupported']}" for r, g in given.items() if "unsupported" in g]:
        return {"mark": None, "needs": f"a loss model for this circuit ({'; '.join(odd)})"}
    if short := {r: g["cannot"] for r, g in given.items() if "cannot" in g}:
        if len(short) == len(given):
            return {"mark": 0.0, "cannot": short, "from": f"the reviewers' values, by which it can't give {load}"}
        return {"mark": None, "needs": f"a person's losses.json, as it can't give the load by the values of {', '.join(short)}: {'; '.join(short.values())}"}
    found = {r: efficiency(g["losses"]) for r, g in given.items()}
    marks = {r: f["mark"] for r, f in found.items()}
    if max(marks.values()) - min(marks.values()) > agreement:
        return {"mark": None, "by": found, "needs": f"a person's losses.json, as the reviewers' marks are apart: {marks}"}
    mean = {k: round(sum(f[k] for f in found.values()) / len(found), 3) for k in (*figures, "mark")}
    return mean | {"by": found, "from": "the mean of the reviewers' values"}
