"""What a board costs from its BOM, netlist and Gerbers: parts at LCSC's prices, and JLCPCB's fees with assembly.

Each benchmark keeps its own prices.json, so that every board pays the same for the same part. fabrication.json has the fees. A bare board's
price doesn't go up evenly with the number made, so it needs a quote for each quantity: 5 and 50 boards so far.
"""

import collections
import datetime
import json
import re
import sys
import time
import urllib.request
import zipfile
from pathlib import Path

from .copper import Board
from .files import read_csv
from .layout import board_size, vias_in_pads

FEES = json.loads((Path(__file__).resolve().parent / "fabrication.json").read_text(encoding="utf-8"))
LCSC = "https://wmsc.lcsc.com/ftps/wm/product/detail?productCode="
STOCK = "https://jlcsearch.tscircuit.com/components/list.json?full=true&search="

HIDDEN_JOINTS = re.compile(r"QFN|DFN|BGA|LGA|\b[A-Z]*SON\b", re.IGNORECASE)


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


def update_prices(codes: set[str], prices: dict, path: Path, stock: bool = True) -> None:
    """Look up the parts that prices hasn't got yet, add them and save it. stock: also whether JLCPCB counts them as basic."""
    for code in sorted(c for c in codes if re.fullmatch(r"C\d+", c)):
        for key, function in (("breaks", look_up), ("library", library))[:2 if stock else 1]:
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
    path.write_text("{\n" + lines + "\n}\n", encoding="utf-8", newline="\n")


def unit_price(entry: dict, quantity: int) -> float:
    """At the price break for this quantity. The smallest break if it is fewer than LCSC sells."""
    breaks = sorted(entry["breaks"])
    return next((price for least, price in reversed(breaks) if least <= quantity), breaks[0][1])


def parts_list(rows: list[dict], known: dict[str, str] | None = None) -> tuple[dict[str, str], dict[str, list[str]]]:
    """The different parts in a BOM, by LCSC code if they have one: each one's name, and where it is fitted.
    known: LCSC codes by plain part number, for rows that give no code."""
    names, refs = {}, collections.defaultdict(list)
    for row in rows:
        key = row.get("lcsc") or (known or {}).get(plain(row.get("mpn", ""))) or row.get("mpn") or row.get("value", "")
        names[key] = row.get("mpn") or row.get("value", "")
        refs[key] += [r for r in re.split(r"[,; ]+", row.get("ref", "")) if r]
    return names, refs


def plain(mpn: str) -> str:
    return re.sub(r"[^A-Z0-9]", "", mpn.upper())


def quotes(boards: int) -> dict:
    """JLCPCB's fees for this many bare boards."""
    if str(boards) not in FEES["bare"]:
        sys.exit(f"fabrication.json has no quotes for {boards} boards, only for {', '.join(FEES['bare'])}")
    return FEES["bare"][str(boards)]


def outer_copper(archive: Path) -> float:
    """The outer layers' thickness in um from the Gerber job file. 35, JLCPCB's normal 1 oz, if the design doesn't say."""
    with zipfile.ZipFile(archive) as z:
        for name in z.namelist():
            if name.lower().endswith(".gbrjob"):
                stack = json.loads(z.read(name)).get("MaterialStackup", [])
                found = [layer["Thickness"] * 1000 for layer in stack if layer.get("Type") == "Copper" and layer.get("Thickness")]
                if found:
                    return max(found[0], found[-1])
    return 35.0


def between(points: list[list[float]], x: float) -> float:
    """On the straight line through the two nearest points, carried on past the ends."""
    (a, low), (b, high) = next((pair for pair in zip(points, points[1:]) if x <= pair[1][0]), points[-2:])
    return low + (high - low) * (x - a) / (b - a)


def bare_board(archive: Path, boards: int, pads: list[dict] = ()) -> tuple[float, dict]:
    """pads: those of the fitted parts, to find vias in them."""
    board = Board(archive)
    width, height, _ = (round(side) for side in board_size(archive, board))
    layers = max(2, len(board.copper) + len(board.copper) % 2)
    quoted = quotes(boards)
    if str(layers) not in quoted["layers"]:
        raise ValueError(f"no price for {layers} layers")
    fees = quoted["layers"][str(layers)]
    area = width * height / 100 * boards
    if width <= 100 and height <= 100 and "up_to_100x100" in fees:
        cost = fees["up_to_100x100"]
    else:
        (a, low), (b, high) = fees["quotes"] if len(fees["quotes"]) > 1 else ((0, 0), fees["quotes"][0])
        cost = fees["fixed"] + max(0, low + (high - low) * (area - a) / (b - a))
    hole = min((d for _, _, d in board.holes), default=1.0)
    extra = next((step["adds"] for step in fees.get("small_holes", quoted["small_holes"]) if hole < step["below_mm"]), 0.0)
    copper, heavy = outer_copper(archive), 0.0
    if "heavy_copper" in quoted and copper > quoted["heavy_copper"]["above_um"]:
        heavy = quoted["heavy_copper"]["adds"]
    in_pads = vias_in_pads(archive, board, pads)
    # None if it wasn't quoted for this many boards and layers, so that it isn't taken for free.
    filling = 0.0 if not in_pads else round(between(fees["filled_vias"], area), 2) if "filled_vias" in fees else None
    return cost + extra + heavy + (filling or 0.0), {"width_mm": width, "height_mm": height, "layers": layers,
                          "smallest_plated_hole_mm": round(hole, 3), "small_hole_fee": extra,
                                  "outer_copper_um": round(copper, 1), "heavy_copper_fee": heavy,
                          "vias_in_small_pads": len(in_pads), "filled_via_fee": filling}


def hidden_joints(rows: list[dict]) -> bool:
    """Whether a BOM has a package that JLCPCB charges to X-ray."""
    return any(HIDDEN_JOINTS.search(" ".join(row.values())) for row in rows)


def xray_fee(boards: int) -> float:
    """At the price for this many boards."""
    return boards * next(fee for least, fee in reversed(FEES["both"]["xray_per_board"]) if least <= boards)


def price(output: Path, prices: dict, boards: int, marks: tuple[float, float] | None = None, xray: bool = True) -> dict:
    """What one board costs when this many are made. marks: the price that earns full marks, and the one that earns none.
    xray: whether it is charged, which JLCPCB does for parts whose joints can't be seen, such as QFN and BGA."""
    names, placed = parts_list(read_csv(output / "bom.csv"))
    count = {key: len(refs) for key, refs in placed.items()}
    refs = {ref for found in placed.values() for ref in found}
    pads = [p for p in read_csv(output / "netlist.csv") if p["ref"] in refs]
    bare, facts = bare_board(output / "gerbers.zip", boards, pads)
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
        "setup and stencil": fees["setup"] + fees["stencil"] + fees.get("other", 0) + boards * fees.get("per_board", 0),
        "loading parts": basic * fees["basic_part"] + (len(count) - basic) * fees["extended_part"],
        "joints": boards * (len(pads) - len(by_hand)) * both["smt_joint"],
        "hand soldering": both["hand_labour"] + boards * len(by_hand) * both["hand_joint"] if by_hand else 0.0,
        "x-ray and placement check": (xray_fee(boards) if xray else 0.0) + both["placement_check"],
    }
    parts = {k: unit_price(prices[k], n * boards) * n for k, n in count.items() if k in prices}
    total = (bare + sum(assembly.values())) / boards + sum(parts.values())
    if marks and not (missing or guessed):
        full, none = marks
        earned = round(min(1.0, max(0.0, (none - total) / (none - full))), 3)
    else:
        earned = None
    return {"unit_usd": round(total, 2), "marks": earned, "missing": missing, "library_unknown": guessed,
            "bare_board_usd": round(bare / boards, 2), "assembly_usd": round(sum(assembly.values()) / boards, 2),
            "parts_usd": round(sum(parts.values()), 2), "assembly_type": kind, "different_parts": len(count),
            "basic_parts": basic, **facts, f"assembly_for_{boards}": {k: round(v, 2) for k, v in assembly.items()},
            "parts": {f"{k} {names[k]}".strip(): round(v, 4) for k, v in sorted(parts.items(), key=lambda i: -i[1])}}


def price_trial(trial: Path, output: Path, prices: dict, path: Path, boards: int, marks: tuple[float, float]) -> dict:
    """Price one board and write its cost.json. New parts are looked up and added to prices."""
    if absent := [f for f in ("bom.csv", "netlist.csv", "gerbers.zip") if not (output / f).is_file()]:
        result = {"error": f"missing {', '.join(absent)}", "marks": 0.0}
    else:
        try:
            update_prices({row.get("lcsc", "") for row in read_csv(output / "bom.csv")}, prices, path)
            result = price(output, prices, boards, marks)
        except Exception as exc:  # an unreadable board gets no marks, and the others are still priced
            result = {"error": f"{type(exc).__name__}: {exc}", "marks": 0.0}
    (trial / "cost.json").write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    return result


def describe(result: dict) -> str:
    return result.get("error") or (
        f"${result['unit_usd']:.2f} a board, marks {result['marks']}"
        + (f", no price for {', '.join(result['missing'])}" if result["missing"] else "")
        + (f", not known if basic: {', '.join(result['library_unknown'])}" if result["library_unknown"] else ""))
