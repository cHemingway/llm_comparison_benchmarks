# /// script
# requires-python = ">=3.11"
# dependencies = ["gerbonara==1.6.3", "shapely==2.1.2"]
# ///
"""Measure each finished board, and estimate what its parts cost as a guide to how complex the design is.

    uv run benchmarks/multimeter_interface/scoring/board_facts.py jobs/<name>

Prices come from benchmarks/multimeter_interface/scoring/prices.json, so every board pays the same for the same part. Parts that aren't
in it yet are looked up at LCSC by the code in the BOM and added. The rest are listed, to be added by hand
with their source. The size comes from the outline in the Gerbers. Writes board-facts.json next to each trial's result, and summarise.py shows the totals.
Minimum order quantities, the bare board, assembly and shipping are left out.
"""

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PRICES = HERE / "prices.json"
TESTS = next(HERE.parent.glob("solartron/tests"), None) or next(ROOT.glob("variants/solartron/*/tests"))


def cost(output: Path, prices: dict) -> tuple[dict, list[str]]:
    rows = read_csv(output / "bom.csv")
    dsub = json.loads((output / "design.json").read_text(encoding="utf-8-sig"))["dsub"]
    names, refs = parts_list(rows, {plain(e["mpn"]): key for key, e in prices.items()})
    lines, missing = [], []
    for key, found in refs.items():
        if key not in prices:
            missing.append(f"{key} ({names[key]})")
            continue
        price = unit_price(prices[key], quantity := len(found))
        lines.append({"mpn": names[key], "refs": found, "quantity": quantity, "unit_usd": price,
                      "total_usd": round(price * quantity, 4), "source": prices[key]["source"]})
    lines.sort(key=lambda line: -line["total_usd"])
    total = sum(line["total_usd"] for line in lines)
    connector = sum(line["total_usd"] for line in lines if dsub in line["refs"])
    return {"total_usd": round(total, 2), "without_dsub_usd": round(total - connector, 2), "parts": sum(map(len, refs.values())),
            "different_parts": len(refs), "missing": missing, "lines": lines}, missing


def size(output: Path) -> dict:
    """Overall width and height and the area inside the outline, in mm."""
    archive = output / "gerbers.zip"
    width, height, area = board_size(archive, Board(archive))
    return {"width_mm": round(width, 1), "height_mm": round(height, 1), "area_cm2": round(area / 100, 1)}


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
    update_prices(codes, prices, PRICES, stock=False)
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
from copper import Board  # noqa: E402
from score import read_csv  # noqa: E402

from pcb_checks.cost import parts_list, plain, unit_price, update_prices  # noqa: E402
from pcb_checks.layout import board_size  # noqa: E402

if __name__ == "__main__":
    main()
