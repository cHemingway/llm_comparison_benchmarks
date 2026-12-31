"""Points this branch's published viewer links at its own viewer: /viewer/ on main, /dev/viewer/ on dev.

    python viewer_links.py main|dev    # in the repository's top folder

.github/workflows/pages.yml runs it after each merge into main.
"""

import re
import subprocess
import sys
from pathlib import Path

SITE = "https://chemingway.github.io/llm_comparison_benchmarks/"  # GitHub Pages of this repository
VIEWERS = {"main": f"{SITE}viewer/", "dev": f"{SITE}dev/viewer/"}
LINK = re.compile(re.escape(SITE) + r"(?:dev/)?viewer/(?:(\?repo=cHemingway/llm_comparison_benchmarks)&ref=(?:main|dev)(?=&))?")


def relink(text: str, branch: str) -> str:
    """The address says which branch, so a link's own ref goes."""
    return LINK.sub(lambda m: VIEWERS[branch] + (m[1] or ""), text)


def pages() -> list[Path]:
    """Every markdown file but the published jobs, which stay as the models and reviewers wrote them."""
    names = subprocess.run(["git", "ls-files", "-z", "*.md"], check=True, capture_output=True).stdout.decode().split("\0")
    return [Path(n) for n in names if n and "/results/jobs/" not in n]


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in VIEWERS:
        sys.exit(__doc__)
    for path in pages():
        old = path.read_bytes().decode("utf-8")
        if (new := relink(old, sys.argv[1])) != old:
            path.write_bytes(new.encode("utf-8"))
            print(path)
