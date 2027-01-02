"""Answering a checklist: by script where the design files settle an item, then by reviewers, and the score they make together."""

import itertools
import json
import statistics
from pathlib import Path

from .scoring import NO_POINTS, POINTS, weighted_mean

LEFT = "left"  # a check's answer when the item is for the reviewers


SHARED = json.loads((Path(__file__).resolve().parent / "rules.json").read_text(encoding="utf-8"))


def with_shared(item: dict) -> dict:
    """An item marked "shared", with its rule, limits and headline from rules.json, so that every benchmark with it judges it alike. A rule of its own goes first."""
    if not item.get("shared"):
        return item
    common = SHARED[item["id"]]
    rules = [item["rule"], common["rule"]] if "rule" in item else [common["rule"]]
    return common | {k: v for k, v in item.items() if k != "shared"} | {"rule": " ".join(rules)}


def load(path: Path) -> dict:
    """A checklist, with each item's limits written into its rule and its headline (headlines.py says what that is)."""
    checklist = json.loads(Path(path).read_text(encoding="utf-8"))
    checklist["items"] = [with_shared(item) for item in checklist["items"]]
    for item in checklist["items"]:
        if "limits" in item:
            item["rule"] = item["rule"].format(**item["limits"])
            if item.get("headline"):
                item["headline"] = {k: text.format(**item["limits"]) for k, text in item["headline"].items()}
    return checklist


def answer(design, checklists: dict[str, dict], checks: dict, skip: set[str] = frozenset(), unready=lambda kind, item: None) -> dict[str, dict]:
    """What checks can settle on a board: {kind: {"items": [...], "left": {...}, "marks": {...}}}, with measurements for what is left to
    reviewers, and by item the nets and places on the board that its check was about.

    checks: a function of the design and the item's limits for each item id, which returns the answer, or LEFT, and the evidence.
    unready: why the checks can't be used for an item on this board, if they can't. skip: items and kinds the brief didn't ask for."""
    results = {}
    for kind, checklist in checklists.items():
        items, left, marks = [], {}, {}
        for item in checklist["items"]:
            name = item["id"]
            design.start_marks()
            if name in skip or kind in skip:
                given = "n/a", "not part of this board's brief"
            elif why := unready(kind, name):
                given = LEFT, why
            elif name not in checks:
                given = LEFT, "needs a datasheet or a judgement"
            else:
                try:
                    given = checks[name](design, item.get("limits", {}) | design.chip.get("limits", {}).get(name, {}))
                except Exception as exc:  # leave it to a person rather than mark a board down for our fault
                    given = LEFT, f"the check failed: {type(exc).__name__}: {exc}"
            if any(design.marks.values()):
                marks[name] = design.marks
            if given[0] == LEFT:
                left[name] = given[1]
            else:
                items.append({"id": name, "answer": given[0], "evidence": given[1]})
        results[kind] = {"items": items, "left": left, "marks": marks}
    return results


def save_marks(folder: Path, results: dict[str, dict]) -> None:
    """What answer() marked, as marks.json, which viewer/ draws on the board."""
    marks = {kind: result.get("marks", {}) for kind, result in results.items()}
    (folder / "marks.json").write_text(json.dumps(marks, indent=1) + "\n", encoding="utf-8", newline="\n")


def score(checklist: dict, reviews: list[dict], script: dict | None = None) -> dict:
    """The weighted score, and the items a person must settle before it is final. The script's answers stand:
    reviewers only need to answer what it left. What a fatal fault does to the score is each benchmark's own rule: here
    they are only listed."""
    if not reviews:
        raise ValueError("no reviews")
    settled = {a["id"]: a["answer"] for a in script["items"]} if script else {}
    answers = [{a["id"]: a["answer"] for a in review["items"]} | settled for review in reviews]
    counted, settle, fatal = [], {}, []
    for item in checklist["items"]:
        given = [a.get(item["id"]) for a in answers]
        if bad := [g for g in given if g not in (*POINTS, *NO_POINTS)]:
            raise ValueError(f"{item['id']}: no usable answer ({bad[0]})")
        points = [POINTS[g] for g in given if g in POINTS]
        sunk = bool(item.get("fatal")) and "no" in given
        # yes against no, n/a against an answer, nobody could tell, or only some say that a fatal fault is there
        if (sunk and set(given) != {"no"}) or (points and max(points) - min(points) == 1) or ("n/a" in given and set(given) != {"n/a"}) or set(given) == {"unclear"}:
            settle[item["id"]] = given
        if not points:
            continue
        counted.append((item["weight"], statistics.mean(points)))
        if sunk and set(given) == {"no"}:
            fatal.append(item["id"])
    share = weighted_mean(counted)
    return {"score": None if share is None else round(share, 3), "fatal": fatal, "settle": settle, "final": not settle}


def agreement(reviews: list[dict]) -> float | None:
    """The share of items on which two reviewers gave the same answer, averaged over every pair."""
    answers = [{a["id"]: a["answer"] for a in review["items"]} for review in reviews]
    same = [a[i] == b[i] for a, b in itertools.combinations(answers, 2) for i in a.keys() & b.keys()]
    return round(statistics.mean(same), 3) if same else None
