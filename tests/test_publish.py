"""What main's readers would trip over: broken links in the markdown files, and credentials in any tracked file.

    uv run --with pytest pytest tests/test_publish.py

Links to other sites aren't opened. The published jobs' own markdown is left out of the links, as the models wrote it.
"""

import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from transcripts import SECRET_PATTERNS  # noqa: E402

TRACKED = [n for n in subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, check=True, capture_output=True).stdout.decode().split("\0") if n]
OWN_VIEWER = "chemingway.github.io/llm_comparison_benchmarks/"


def anchors(path: Path) -> set[str]:
    """GitHub's names for a file's headings, without the numbers it adds to repeated ones."""
    headings = re.findall(r"^#+ (.*)$", path.read_text(encoding="utf-8"), re.MULTILINE)
    plain = [re.sub(r"\[([^]]*)\]\([^)]*\)", r"\1", h).strip().lower() for h in headings]
    return {re.sub(r"[^\w\- ]", "", h).replace(" ", "-") for h in plain}


def broken(page: Path, link: str) -> bool:
    url = urlsplit(link)
    if url.scheme:
        asked = parse_qs(url.query)
        if OWN_VIEWER not in link or "job" not in asked or "<" in link:
            return False
        return not ROOT.joinpath(asked["job"][0], *asked.get("trial", [])).is_dir()
    target = page.parent / unquote(url.path) if url.path else page
    return not target.exists() or (bool(url.fragment) and target.suffix == ".md" and url.fragment not in anchors(target))


def test_links():
    found = []
    for name in TRACKED:
        if name.endswith(".md") and "/results/jobs/" not in name:
            page = ROOT / name
            found += [f"{name}: {link}" for link in re.findall(r"\]\(<?([^)>\s]+)", page.read_text(encoding="utf-8")) if broken(page, link)]
    assert not found, "\n".join(found)


def test_no_credentials():
    found = []
    for name in set(TRACKED) - {"transcripts.py"}:  # the patterns match themselves
        data = (ROOT / name).read_bytes() if (ROOT / name).is_file() else b""
        if b"\0" not in data[:8000] and SECRET_PATTERNS.search(data.decode("utf-8", "replace")):
            found.append(name)
    assert not found, "\n".join(found)
