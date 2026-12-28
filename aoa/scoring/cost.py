# /// script
# requires-python = ">=3.11"
# dependencies = ["gerbonara==1.6.3", "shapely==2.1.2"]
# ///
"""Price each finished board as JLCPCB would for 5: the bare board, assembly and parts.

    uv run aoa/scoring/cost.py jobs/<name>
    uv run aoa/scoring/cost.py --board <output folder>

Fees come from fabrication.json and parts from prices.json, so every board pays the same for the same thing. A part
that isn't in prices.json yet is looked up once at LCSC, and in JLCPCB's stock list for whether it is a basic part,
then kept there. Commit prices.json with the results, so that the scores can be worked out again.

Writes cost.json next to each trial's result: full marks at $25 or less a board, none at $40 or more. A part with no
price is listed under "missing", and one that isn't known to be basic or extended under "library_unknown". Run it again
or add them to prices.json by hand: until then there are no marks.
"""

import argparse
import collections
import csv
import datetime
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
AOA = HERE.parent
PRICES = HERE / "prices.json"
FEES = json.loads((HERE / "fabrication.json").read_text(encoding="utf-8"))
TESTS = next(AOA.glob("receiver/tests"), None) or next(AOA.parent.glob("variants/receiver/*/tests"))
sys.path.insert(0, str(TESTS))
from copper import Board  # noqa: E402

FULL, NONE = 25.0, 40.0  # dollars a board
LCSC = "https://wmsc.lcsc.com/ftps/wm/product/detail?productCode="
STOCK = "https://jlcsearch.tscircuit.com/components/list.json?full=true&search="


def read_csv(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8-sig") as f:
        return [{(k or "").strip().lower(): (v or "").strip() for k, v in row.items() if isinstance(v, str)}
                for row in csv.DictReader(f)]


def fetch(url: str) -> dict:
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=20) as reply:
        time.sleep(0.3)
        return json.load(reply)


def look_up(code: str) -> dict | None:
    """Price breaks from LCSC. None if it doesn't sell the part."""
    found = fetch(LCSC + code).get("result")
    if not found or not found.get("productPriceList"):
        return None
    return {"mpn": found["productModel"], "breaks": [[p["ladder"], p["usdPrice"]] for p in found["productPriceList"]],
            "source": f"LCSC {code}", "date": datetime.date.today().isoformat()}


def library(code: str) -> str | None:
    """"basic" for parts with no feeder fee in Economic assembly, which includes preferred ones, or "extended"."""
    for part in fetch(STOCK + code).get("components", []):
        if str(part.get("lcsc")) == code[1:] and "is_basic" in part:
            return "basic" if part["is_basic"] or part.get("is_preferred") else "extended"
    return None


def update_prices(codes: set[str], prices: dict) -> None:
    for code in sorted(c for c in codes if re.fullmatch(r"C\d+", c)):
        for key, function in (("breaks", look_up), ("library", library)):
            if key in prices.get(code, {}):
                continue
            for attempt in range(3):  # JLCPCB's stock list fails now and then
                try:
                    found = function(code)
                    break
                except (OSError, ValueError, KeyError) as exc:
                    print(f"{code}: {type(exc).__name__}: {exc}")
                    found = None
                    time.sleep(2 * attempt)
            if found and key == "breaks":
                prices[code] = found
            elif found and code in prices:
                prices[code]["library"] = found
    lines = ",\n".join(f"  {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in sorted(prices.items()))
    PRICES.write_text("{\n" + lines + "\n}\n", encoding="utf-8", newline="\n")


def unit_price(entry: dict, quantity: int) -> float:
    """At the price break for this quantity. The smallest break if it is fewer than LCSC sells."""
    breaks = sorted(entry["breaks"])
    return next((price for least, price in reversed(breaks) if least <= quantity), breaks[0][1])


def bare_board(board: Board, boards: int) -> tuple[float, dict]:
    x0, y0, x1, y1 = board.outline.bounds
    # The outline is measured to the outside of the drawn line, which is usually 0.05 to 0.4 mm wide.
    width, height = round(x1 - x0 - 0.1), round(y1 - y0 - 0.1)
    layers = max(2, len(board.copper) + len(board.copper) % 2)
    if str(layers) not in FEES["bare"]:
        raise ValueError(f"no price for {layers} layers")
    fees = FEES["bare"][str(layers)]
    area = width * height / 100 * boards
    if width <= 100 and height <= 100 and "up_to_100x100" in fees:
        cost = fees["up_to_100x100"]
    else:
        (a, low), (b, high) = fees["quotes"] if len(fees["quotes"]) > 1 else ((0, 0), fees["quotes"][0])
        cost = fees["fixed"] + max(0, low + (high - low) * (area - a) / (b - a))
    hole = min((d for _, _, d in board.holes), default=1.0)
    extra = next((step["adds"] for step in FEES["small_holes"] if hole < step["below_mm"]), 0.0)
    return cost + extra, {"width_mm": width, "height_mm": height, "layers": layers,
                          "smallest_plated_hole_mm": round(hole, 3), "small_hole_fee": extra}


def price(output: Path, prices: dict) -> dict:
    boards = FEES["boards"]
    bare, facts = bare_board(Board(output / "gerbers.zip"), boards)
    count, names = collections.Counter(), {}
    refs = set()
    for row in read_csv(output / "bom.csv"):
        found = [r for r in re.split(r"[,; ]+", row.get("ref", "")) if r]
        key = row.get("lcsc") or row.get("mpn") or row.get("value", "")
        count[key] += len(found)
        names[key] = row.get("mpn") or row.get("value", "")
        refs.update(found)
    pads = [p for p in read_csv(output / "netlist.csv") if p["ref"] in refs]
    through = [p for p in pads if p["side"].lower() == "through"]
    surface = [p for p in pads if p["side"].lower() != "through"]
    # A part with both kinds of pad, such as many USB-C connectors, is placed by machine.
    machine = {p["ref"] for p in surface}
    by_hand = [p for p in through if p["ref"] not in machine]
    kind = "standard" if len({p["side"].lower() for p in surface}) > 1 else "economic"
    fees, both = FEES[kind], FEES["both"]

    missing = [f"{k} ({names[k]})" for k in count if k not in prices]
    guessed = [k for k in count if k in prices and "library" not in prices[k]]
    basic = sum(prices.get(k, {}).get("library") == "basic" for k in count)
    assembly = {
        "setup and stencil": fees["setup"] + fees["stencil"] + fees.get("other", 0),
        "loading parts": basic * fees["basic_part"] + (len(count) - basic) * fees["extended_part"],
        "joints": boards * (len(pads) - len(by_hand)) * both["smt_joint"],
        "hand soldering": both["hand_labour"] + boards * len(by_hand) * both["hand_joint"] if by_hand else 0.0,
        "x-ray and placement check": boards * both["xray_per_board"] + both["placement_check"],
    }
    parts = {k: unit_price(prices[k], n * boards) * n for k, n in count.items() if k in prices}
    total = (bare + sum(assembly.values())) / boards + sum(parts.values())
    marks = None if missing or guessed else round(min(1.0, max(0.0, (NONE - total) / (NONE - FULL))), 3)
    return {"unit_usd": round(total, 2), "marks": marks, "missing": missing, "library_unknown": guessed,
            "bare_board_usd": round(bare / boards, 2), "assembly_usd": round(sum(assembly.values()) / boards, 2),
            "parts_usd": round(sum(parts.values()), 2), "assembly_type": kind, "different_parts": len(count),
            "basic_parts": basic, **facts, "assembly_for_5": {k: round(v, 2) for k, v in assembly.items()},
            "parts": {f"{k} {names[k]}".strip(): round(v, 4) for k, v in sorted(parts.items(), key=lambda i: -i[1])}}


def price_trial(trial: Path, output: Path, prices: dict) -> dict:
    """Price one board and write its cost.json. New parts are looked up and added to prices."""
    if absent := [f for f in ("bom.csv", "netlist.csv", "gerbers.zip") if not (output / f).is_file()]:
        result = {"error": f"missing {', '.join(absent)}", "marks": 0.0}
    else:
        try:
            update_prices({row.get("lcsc", "") for row in read_csv(output / "bom.csv")}, prices)
            result = price(output, prices)
        except Exception as exc:  # an unreadable board gets no marks, and the others are still priced
            result = {"error": f"{type(exc).__name__}: {exc}", "marks": 0.0}
    (trial / "cost.json").write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    return result


def describe(result: dict) -> str:
    return result.get("error") or (
        f"${result['unit_usd']:.2f} a board, marks {result['marks']}"
        + (f", no price for {', '.join(result['missing'])}" if result["missing"] else "")
        + (f", not known if basic: {', '.join(result['library_unknown'])}" if result["library_unknown"] else ""))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("job", type=Path, help="job folder, or one board's output folder with --board")
    parser.add_argument("--board", action="store_true")
    args = parser.parse_args()
    trials = [(args.job, args.job)] if args.board else [
        (t.parent, t.parent / "artifacts" / "app" / "output") for t in sorted(args.job.glob("*/result.json"))]
    prices = json.loads(PRICES.read_text(encoding="utf-8"))
    for trial, output in trials:
        print(f"{trial.name}: {describe(price_trial(trial, output, prices))}")


if __name__ == "__main__":
    main()
