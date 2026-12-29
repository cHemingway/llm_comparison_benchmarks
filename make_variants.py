# /// script
# requires-python = ">=3.11"
# ///
"""Write one copy of a Harbor task per CSV row, filling {{placeholders}} in instruction.md.

    uv run make_variants.py benchmarks/mybench/mytask substitutions.csv [--out variants]

The CSV header names the placeholders. An optional "name" column names each variant
(otherwise the row number is used). Run the result with: harbor run -c benchmarks/mybench/bench.yaml
"""

import argparse
import csv
import re
import shutil
import sys
from pathlib import Path

PLACEHOLDER = re.compile(r"\{\{\s*([A-Za-z_]\w*)\s*\}\}")
TASK_NAME = re.compile(r'^(\[task\][^\[]*?^name\s*=\s*")([^"]+)(")', re.MULTILINE)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("task", type=Path, help="template task folder")
    parser.add_argument("csv", type=Path, help="CSV of substitutions")
    parser.add_argument("--out", type=Path, default=Path("variants"), help="default: variants/")
    parser.add_argument("--force", action="store_true", help="replace existing variants")
    args = parser.parse_args()

    instruction_file = args.task / "instruction.md"
    if not instruction_file.is_file():
        sys.exit(f"{instruction_file} not found")
    template = instruction_file.read_text(encoding="utf-8")
    wanted = set(PLACEHOLDER.findall(template))

    # utf-8-sig strips the byte-order mark Excel adds.
    with args.csv.open(newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        sys.exit("CSV has no data rows")
    columns = set(rows[0])
    if missing := wanted - columns:
        sys.exit(f"instruction.md uses placeholders with no CSV column: {sorted(missing)}")
    if unused := columns - wanted - {"name"}:
        sys.exit(f"CSV columns not used in instruction.md: {sorted(map(str, unused))}")

    out_root = args.out / args.task.resolve().name
    if out_root.resolve().is_relative_to(args.task.resolve()):
        sys.exit("--out must not be inside the template task")

    # Validate every row before writing anything.
    variants = []
    for number, row in enumerate(rows, start=1):
        if None in row or None in row.values():
            sys.exit(f"row {number}: wrong number of fields")
        slug = re.sub(r"[^A-Za-z0-9._-]+", "-", row.get("name") or f"{number:03d}").strip("-.")
        dest = out_root / f"{args.task.resolve().name}-{slug}"
        if not slug or dest in (d for d, _, _ in variants):
            sys.exit(f"row {number}: empty or duplicate name")
        if dest.exists() and not args.force:
            sys.exit(f"{dest} already exists (use --force)")
        variants.append((dest, slug, row))

    for dest, slug, row in variants:
        if dest.exists():
            shutil.rmtree(dest)
        shutil.copytree(args.task, dest, ignore=shutil.ignore_patterns("__pycache__"))
        text = PLACEHOLDER.sub(lambda m: row[m.group(1)], template)
        (dest / "instruction.md").write_text(text, encoding="utf-8", newline="\n")

        # Give each variant its own task name so results can be told apart.
        toml = dest / "task.toml"
        if toml.is_file():
            config = toml.read_bytes().decode("utf-8")
            config = TASK_NAME.sub(lambda m: f"{m[1]}{m[2]}-{slug.lower()}{m[3]}", config, count=1)
            toml.write_bytes(config.encode("utf-8"))
        print(dest)


if __name__ == "__main__":
    main()
