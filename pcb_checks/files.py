"""Reading the files that a finished board comes with."""

import csv
import zipfile
from collections.abc import Iterator
from pathlib import Path

MAX_BYTES = 50_000_000  # unpacked, the same limit as Board in copper.py. A small zip can unpack to far more


def read_csv(path: Path) -> list[dict]:
    """A table whose column names may have capitals or spaces around them."""
    with path.open(newline="", encoding="utf-8-sig") as f:
        return [{(k or "").strip().lower(): (v or "").strip() for k, v in row.items() if isinstance(v, str)}
                for row in csv.DictReader(f)]


def gerber_texts(archive: Path) -> Iterator[tuple[str, str]]:
    """Each file in gerbers.zip, as its name and text. Files too large to be a real layer are left out, as Board does."""
    with zipfile.ZipFile(archive) as z:
        for info in z.infolist():
            if not info.is_dir() and info.file_size <= MAX_BYTES:
                yield info.filename, z.read(info).decode("utf-8", "replace")
