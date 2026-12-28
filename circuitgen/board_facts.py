# /// script
# requires-python = ">=3.11"
# dependencies = ["gerbonara==1.6.3", "shapely==2.1.2"]
# ///
"""Measure each finished board, and estimate what its parts cost as a guide to how complex the design is.

    uv run circuitgen/board_facts.py jobs/<name>

Prices come from circuitgen/prices.json, so every board pays the same for the same part. Parts that aren't
in it yet are looked up at LCSC by the code in the BOM and added. The rest are listed, to be added by hand
with their source. The size comes from the outline in the Gerbers. Writes board-facts.json next to each trial's result, and summarise.py shows the totals.
Minimum order quantities, the bare board, assembly and shipping are left out.
"""

import argparse
import collections
import datetime
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PRICES = HERE / "prices.json"
TESTS = next(HERE.glob("solartron/tests"), None) or next(ROOT.glob("variants/solartron/*/tests"))
LCSC = "https://wmsc.lcsc.com/ftps/wm/product/detail?productCode="


def plain(mpn: str) -> str:
    return re.sub(r"[^A-Z0-9]", "", mpn.upper())


def look_up(code: str) -> dict | None:
    request = urllib.request.Request(LCSC + code, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=20) as reply:
        found = json.load(reply).get("result")
    time.sleep(0.3)
    if not found or not found.get("productPriceList"):
        return None
    return {"mpn": found["productModel"], "breaks": [[p["ladder"], p["usdPrice"]] for p in found["productPriceList"]],
            "source": f"LCSC {code}", "date": datetime.date.today().isoformat()}


def unit_price(entry: dict, quantity: int) -> float:
    """At the price break for this quantity. The smallest break if it is fewer than LCSC sells."""
    breaks = sorted(entry["breaks"])
    return next((price for least, price in reversed(breaks) if least <= quantity), breaks[0][1])


def cost(output: Path, prices: dict) -> tuple[dict, list[str]]:
    rows = read_csv(output / "bom.csv")
    dsub = json.loads((output / "design.json").read_text(encoding="utf-8-sig"))["dsub"]
    by_mpn = {plain(e["mpn"]): key for key, e in prices.items()}
    count, names, refs = collections.Counter(), {}, collections.defaultdict(list)
    for row in rows:
        found = [r.strip() for r in re.split(r"[,; ]+", row.get("ref", "")) if r.strip()]
        key = row.get("lcsc") or by_mpn.get(plain(row.get("mpn", ""))) or row.get("mpn") or row.get("value", "")
        count[key] += len(found)
        names[key] = row.get("mpn") or row.get("value", "")
        refs[key] += found
    lines, missing = [], []
    for key, quantity in count.items():
        if key not in prices:
            missing.append(f"{key} ({names[key]})")
            continue
        price = unit_price(prices[key], quantity)
        lines.append({"mpn": names[key], "refs": refs[key], "quantity": quantity, "unit_usd": price,
                      "total_usd": round(price * quantity, 4), "source": prices[key]["source"]})
    lines.sort(key=lambda line: -line["total_usd"])
    total = sum(line["total_usd"] for line in lines)
    connector = sum(line["total_usd"] for line in lines if dsub in line["refs"])
    return {"total_usd": round(total, 2), "without_dsub_usd": round(total - connector, 2), "parts": sum(count.values()),
            "different_parts": len(count), "missing": missing, "lines": lines}, missing


def size(output: Path) -> dict:
    """Overall width and height and the area inside the outline, in mm."""
    archive = output / "gerbers.zip"
    outline, width = Board(archive).outline, 0.0
    for name, text in gerber_texts(archive):
        if text and layer_role(name, text) == "outline":
            width = max((i.aperture.equivalent_width(MM) for i in GerberFile.from_string(text).objects if hasattr(i, "aperture")), default=0.0)
    edge = outline.buffer(-width / 2, join_style="mitre")  # the edge is the middle of the drawn line
    x0, y0, x1, y1 = edge.bounds
    return {"width_mm": round(x1 - x0, 1), "height_mm": round(y1 - y0, 1), "area_cm2": round(edge.area / 100, 1)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("job", type=Path, help="job folder")
    args = parser.parse_args()
    prices = json.loads(PRICES.read_text(encoding="utf-8")) if PRICES.is_file() else {}
    boards = [(t.parent, t.parent / "artifacts" / "app" / "output") for t in sorted(args.job.glob("*/result.json"))]
    boards = [(trial, output) for trial, output in boards if (output / "bom.csv").is_file() and (output / "design.json").is_file()]
    if not boards:
        sys.exit(f"no boards with a BOM in {args.job}")
    codes = {row.get("lcsc", "") for _, output in boards for row in read_csv(output / "bom.csv")}
    for code in sorted(c for c in codes if re.fullmatch(r"C\d+", c) and c not in prices):
        try:
            entry = look_up(code)
        except (OSError, ValueError) as exc:
            print(f"{code}: {exc}")
            continue
        if entry:
            prices[code] = entry
    PRICES.write_text("{\n" + ",\n".join(f"  {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in sorted(prices.items())) + "\n}\n",
                      encoding="utf-8", newline="\n")
    for trial, output in boards:
        try:
            result, missing = cost(output, prices)
            result = {**size(output), **result}
        except Exception as exc:  # one incomplete board shouldn't stop the others
            (trial / "board-facts.json").unlink(missing_ok=True)  # an earlier result may no longer hold
            print(f"{trial.name}: NOT MEASURED, {type(exc).__name__}: {exc}")
            continue
        (trial / "board-facts.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
        print(f"{trial.name}: ${result['total_usd']:.2f}, ${result['without_dsub_usd']:.2f} without the D-sub, {result['parts']} parts, "
              f"{result['width_mm']:g} x {result['height_mm']:g} mm, {result['area_cm2']:g} cm2"
              + (f"\n  no price for: {', '.join(missing)}" if missing else ""))


sys.path[:0] = [str(TESTS), str(ROOT)]
from copper import MM, Board, GerberFile, layer_role  # noqa: E402
from score import read_csv  # noqa: E402

from pcb_checks.files import gerber_texts  # noqa: E402

if __name__ == "__main__":
    main()
