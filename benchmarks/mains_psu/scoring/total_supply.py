# /// script
# requires-python = ">=3.11"
# dependencies = ["gerbonara==1.6.3", "shapely==2.1.2", "cadquery-ocp-novtk==8.0.1.2.0"]
# ///
"""A supply's score from its size, cost and efficiency, with safety and function beside it as a pass or a fail.

    uv run benchmarks/mains_psu/scoring/total_supply.py <output folder> --losses <losses.json> [--results <folder>]

Weights, marks and limits are in limits.json. What isn't known yet is listed under "needs", and there is no score until it is. The reviewers'
answers are read from review-safety.json and review-function.json in the results folder, as pcb_checks/review.py writes them. Without
them the script's answers alone can fail a supply but never pass one.
"""

import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import check_supply  # noqa: E402  (puts pcb_checks on the path)
import losses  # noqa: E402
from check_supply import LIMITS  # noqa: E402
from pcb_checks import checklist, cost  # noqa: E402
from pcb_checks.files import read_csv  # noqa: E402
from pcb_checks.scoring import weighted_mean  # noqa: E402

PRICES = HERE / "prices.json"
HIDDEN_JOINTS = re.compile(r"QFN|DFN|BGA|LGA|\b[A-Z]*SON\b", re.IGNORECASE)  # packages that JLCPCB charges to X-ray
FAILS = {"safety": "FAILS SAFETY", "function": "DOESN'T MEET THE BRIEF"}


def mark(name: str, value: float) -> float:
    full, none = LIMITS["marks"][name]
    return round(min(1.0, max(0.0, (value - none) / (full - none))), 3)


def efficiency(parts: dict) -> dict:
    volts, hz = LIMITS["mains"]["volts"], LIMITS["mains"]["hz"]
    idle, some, most = (losses.power(parts, load, volts, hz) for load in (0, 0.02, 0.05))
    found = {"no_load_mw": idle["input_w"] * 1000, "efficiency_20ma": some["efficiency"], "efficiency_50ma": most["efficiency"]}
    marks = {k: mark(k, v) for k, v in found.items()}
    return {**{k: round(v, 3) for k, v in found.items()}, "marks": marks, "mark": round(sum(marks.values()) / len(marks), 3)}


def price(output: Path, prices: dict) -> dict:
    """The cost of one supply, with an allowance for each part formed by hand. Its mark is None until every price is known.
    A part that isn't on the list of JLCPCB's stock counts as an extended one, which adds at most $0.06 to each of 50 supplies."""
    boards = LIMITS["boards"]
    if str(boards) not in cost.FEES["bare"]:
        return {"mark": None, "needs": f"JLCPCB quotes for {boards} bare boards in pcb_checks/fabrication.json"}
    cost.update_prices({row.get("lcsc", "") for row in read_csv(output / "bom.csv")}, prices, PRICES)
    rows = read_csv(output / "bom.csv")
    result = cost.price(output, prices, boards, xray=any(HIDDEN_JOINTS.search(" ".join(row.values())) for row in rows))
    by_hand = sum(row.get("hand_formed", "").lower() == "yes" for row in rows)
    dollars = result["unit_usd"] + by_hand * LIMITS["hand_formed_usd"]
    known = not result["missing"]
    return result | {"formed_by_hand": by_hand, "with_hand_forming_usd": round(dollars, 2), "mark": mark("cost_usd", dollars) if known else None,
                     **({} if known else {"needs": f"prices for {', '.join(result['missing'])}"})}


def verdict(kind: str, script: dict, results: Path) -> dict:
    """Whether it passes, or None if reviewers still have to answer. A pass lists the fatal items that everyone called partial, if any."""
    sunk = {i["id"] for i in check_supply.lists()[kind]["items"] if i.get("fatal")}
    failed = [f"{i['id']}: {i['evidence']}" for i in script["items"] if i["answer"] == "no" and i["id"] in sunk]
    path = results / f"review-{kind}.json"
    review = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None
    if review:
        failed += [n for n in review["fatal"] if not any(f.startswith(f"{n}:") for f in failed)]
    unsettled = "a review" if review is None else ", ".join(review["settle"])
    if unsettled and not failed:
        return {"passes": None, "failed": [], "needs": unsettled}
    answers = [{a["id"]: a["answer"] for a in run["items"]} for run in (review or {}).get("runs", [])]
    partial = [] if failed else sorted(i for i in sunk if answers and all(a.get(i) == "partial" for a in answers))
    return {"passes": not failed, "failed": failed, **({"partial": partial} if partial else {})}


def score(size: float | None, cost_mark: float | None, efficiency_mark: float | None) -> float | None:
    marks = {"size": None if size is None else mark("size_cm3", size), "cost": cost_mark, "efficiency": efficiency_mark}
    if None in marks.values():
        return None
    return round(weighted_mean([(LIMITS["weights"][k], v) for k, v in marks.items()]), 3)


def rank(results: list[dict]) -> list[dict]:
    """Supplies that pass both checks first, whatever the others score."""
    return sorted(results, key=lambda r: (all(r[k]["passes"] for k in FAILS), r["score"] or 0), reverse=True)


def total(output: Path, power: dict, results: Path, prices: dict) -> dict:
    """power: what efficiency() gives, or its mark as None and what it needs."""
    supply = check_supply.read(output)
    script = checklist.answer(supply, check_supply.lists(), check_supply.CHECKS)
    checks = {kind: verdict(kind, script[kind], results) for kind in FAILS}
    size = check_supply.size(supply)
    size["mark"] = None if size["not_in_bodies"] else mark("size_cm3", size["size_cm3"])
    money = price(output, prices)
    needs = [f"{k}: {v['needs']}" for k, v in (*checks.items(), ("cost", money), ("efficiency", power)) if v.get("needs")]
    if size["not_in_bodies"]:
        needs.append(f"size: rows in bodies.csv for {', '.join(size['not_in_bodies'])}")
    if size.get("check"):
        needs.append(f"size: {size['check']}")
    return {"labels": [label for kind, label in FAILS.items() if checks[kind]["passes"] is False],
            "score": score(None if size["mark"] is None else size["size_cm3"], money["mark"], power["mark"]), "needs": needs,
            **checks, "size": size, "cost": money, "efficiency": power}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("output", type=Path)
    parser.add_argument("--losses", type=Path)
    parser.add_argument("--results", type=Path, help="where the reviews are and total.json goes, if not the output folder")
    args = parser.parse_args()
    results = args.results or args.output
    prices = json.loads(PRICES.read_text(encoding="utf-8")) if PRICES.is_file() else {}
    power = efficiency(json.loads(args.losses.read_text(encoding="utf-8"))) if args.losses else {"mark": None, "needs": "losses.json"}
    result = total(args.output, power, results, prices)
    (results / "total.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
