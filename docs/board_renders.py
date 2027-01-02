# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow"]
# ///
"""Draw 3D renders of several KiCad boards side by side, for a README.

    uv run docs/board_renders.py OUT.png "Claude Opus 5.6=opus/leddrv.kicad_pcb" "GPT-6.3 Astra=astra/Beacon.kicad_pcb" --columns 2

It needs KiCad 10's kicad-cli. KiCad fits each board into its picture, so the boards are to the same scale only if their outlines are the same size.
"""

import argparse
import shutil
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

TOP, BOTTOM = (44, 51, 65), (17, 21, 30)
WIDTH = 2560


def render(cli: str, board: str, out: Path, size: tuple[int, int], zoom: float) -> Image.Image:
    # The quotes inside the angles are for kicad-cli, which otherwise reads the minus sign as an option.
    subprocess.run([cli, "pcb", "render", "--output", str(out), "--width", str(size[0]), "--height", str(size[1]), "--quality", "high",
                    "--perspective", "--background", "transparent", "--zoom", str(zoom), "--rotate", "'-35,0,20'", board],
                   check=True, stdout=subprocess.DEVNULL)
    return Image.open(out).convert("RGBA")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("out", type=Path)
    parser.add_argument("boards", nargs="+", metavar="NAME=BOARD.kicad_pcb")
    parser.add_argument("--columns", type=int, default=3)
    parser.add_argument("--zoom", type=float, default=0.95)
    parser.add_argument("--cell-height", type=int, default=800, help="pixels for each board, without its name")
    parser.add_argument("--font", help="a .ttf or .otf file for the names")
    parser.add_argument("--kicad-cli", default=shutil.which("kicad-cli") or "kicad-cli")
    args = parser.parse_args()

    label = 110
    cell = (WIDTH // args.columns, args.cell_height)
    rows = -(-len(args.boards) // args.columns)
    height = rows * (cell[1] + label)
    shade = Image.linear_gradient("L").resize((WIDTH, height))
    sheet = Image.composite(Image.new("RGB", shade.size, BOTTOM), Image.new("RGB", shade.size, TOP), shade)
    font = ImageFont.truetype(args.font, 52) if args.font else ImageFont.load_default(52)
    draw = ImageDraw.Draw(sheet)
    with tempfile.TemporaryDirectory() as folder:
        for index, item in enumerate(args.boards):
            name, board = item.split("=", 1)
            row, column = divmod(index, args.columns)
            # Centre a last row that isn't full.
            in_row = min(args.columns, len(args.boards) - row * args.columns)
            x = (WIDTH - in_row * cell[0]) // 2 + column * cell[0]
            y = row * (cell[1] + label)
            picture = render(args.kicad_cli, board, Path(folder) / f"{index}.png", cell, args.zoom)
            sheet.paste(picture, (x, y), picture)
            draw.text((x + cell[0] // 2, y + cell[1] + 20), name, font=font, fill=(238, 241, 246), anchor="mm")
    sheet.save(args.out, optimize=True)


if __name__ == "__main__":
    main()
