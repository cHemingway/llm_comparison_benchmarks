"""Reading the files that a finished board comes with."""

import csv
import zipfile
from collections.abc import Iterator
from pathlib import Path


def read_csv(path: Path) -> list[dict]:
    """A table whose column names may have capitals or spaces around them."""
    with path.open(newline="", encoding="utf-8-sig") as f:
        return [{(k or "").strip().lower(): (v or "").strip() for k, v in row.items() if isinstance(v, str)}
                for row in csv.DictReader(f)]


def gerber_texts(archive: Path) -> Iterator[tuple[str, str]]:
    """Each file in gerbers.zip, as its name and text."""
    with zipfile.ZipFile(archive) as z:
        for info in z.infolist():
            yield info.filename, "" if info.is_dir() else z.read(info).decode("utf-8", "replace")
