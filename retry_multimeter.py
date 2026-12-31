# /// script
# requires-python = ">=3.11"
# dependencies = ["gerbonara==1.6.3", "shapely==2.1.2", "matplotlib", "pymupdf"]
# ///
"""Have a ChatGPT model do the multimeter reviews that Claude did, to compare the two.

    uv run retry_multimeter.py boards <work folder> <trial folder> [...]   # one guide and one interface review of each saved board
    uv run retry_multimeter.py broken <work folder>                        # copies of a board with known faults, as in review_broken.py
    uv run retry_multimeter.py compare <work folder> <trial folder> [...]  # each item, with Claude's answers. Asks nobody

review_design.py does the reviewing, with the same files, instructions and rules. The differences: the board's facts are also in the
message, and the reference PDF is also there as text and pictures, as codex may have no way to open a PDF. No web, as for Claude.
Faults in items that a script answers now are left out of broken. Finished reviews are kept, so run it again to carry on. It writes
only to the work folder.
"""

import json
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

TOP = Path(__file__).resolve().parent
BENCHMARK = TOP / "benchmarks" / "circuitgen"
MODEL, PRICE = "gpt-6.2-sol", {"fresh": 2.0, "cached": 0.1, "out": 10.0}  # US dollars per million tokens, developers.openai.com/api/docs/pricing
BY_SCRIPT = {"usb_resistors", "crystal_circuit", "decoupling_placement", "connector_mates"}
FIRST = ("Unchanged copy", "Clock optocoupler wired backwards", "Regulator output not connected to the 3.3 V rail")  # a control, and the two that Claude missed


def use_codex(review_design) -> None:
    from pcb_checks import review as reviewing

    def ask(model: str, system: str, user: str, folder: Path, timeout: int = 0) -> tuple[str, float]:
        before = folder.parent / review_design.stages.USAGE
        seen = len(before.read_text(encoding="utf-8").splitlines()) if before.is_file() else 0
        facts = (folder / "facts.md").read_text(encoding="utf-8")
        reply = reviewing.ask_codex(model, f"{system}\n\nfacts.md:\n\n{facts}\n\nreference.txt is the text of reference.pdf, and reference-*.png are its pages.\n\n{user}", folder, web=False)
        used = json.loads(before.read_text(encoding="utf-8").splitlines()[seen])
        cached = used.get("cached", 0)
        return reply, ((used.get("in", 0) - cached) * PRICE["fresh"] + cached * PRICE["cached"] + used.get("out", 0) * PRICE["out"]) / 1e6

    plain = review_design.prepare

    def prepare(output: Path, folder: Path, kind: str, reference: str) -> None:
        import pymupdf

        plain(output, folder, kind, reference)
        with pymupdf.open(folder / "reference.pdf") as document:
            (folder / "reference.txt").write_text("\n".join(f"--- page {n} ---\n{p.get_text()}" for n, p in enumerate(document, start=1)), encoding="utf-8")
            for n, page in enumerate(document, start=1):
                scale = 1600 / max(page.rect.width, page.rect.height)
                page.get_pixmap(matrix=pymupdf.Matrix(scale, scale)).save(folder / f"reference-{n:02}.png")

    review_design.stages.ask_claude_code, review_design.prepare = ask, prepare


def boards(work: Path, trials: list[Path]) -> None:
    import review_design

    use_codex(review_design)

    def one(job: tuple[Path, str]) -> None:
        trial, kind = job
        target = work / trial.name / f"review-{kind}.json"
        if target.is_file():
            return
        try:
            result = review_design.review(trial / "artifacts" / "app" / "output", kind, MODEL, 1)
        except Exception as exc:
            print(f"{trial.name} {kind}: NOT REVIEWED, {type(exc).__name__}: {exc}", flush=True)
            return
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(result, indent=2), encoding="utf-8")
        print(f"{trial.name} {kind}: {result['score']:.1%}, ${result['cost_usd']:.2f}", flush=True)

    with ThreadPoolExecutor(2) as pool:
        list(pool.map(one, [(t, k) for t in trials for k in review_design.REVIEWS]))


def broken(work: Path) -> None:
    sys.argv = [sys.argv[0], str(BENCHMARK / "results"), str(work), "--budget", "1000"]  # review_broken reads these when imported
    import review_broken

    use_codex(review_broken.review_design)
    review_broken.MODEL = MODEL
    jobs = [j for j in review_broken.JOBS if j[2] not in BY_SCRIPT]
    review_broken.JOBS[:] = sorted(jobs, key=lambda j: FIRST.index(j[1]) if j[1] in FIRST else len(FIRST))
    review_broken.main()


def compare(work: Path, trials: list[Path]) -> None:
    same = total = 0
    for trial in trials:
        for kind in ("guide", "interface"):
            if not (path := work / trial.name / f"review-{kind}.json").is_file():
                continue
            old, new = (json.loads(p.read_text(encoding="utf-8")) for p in (trial / f"review-{kind}.json", path))
            print(f"\n# {trial.name} {kind}: Claude {old['score']:.1%} {[r['score'] for r in old['runs']]} for ${old['cost_usd']:.2f}, {new['model']} {new['score']:.1%} for ${new['cost_usd']:.2f}")
            for item in new["runs"][0]["items"]:
                if item.get("by") == "script":
                    continue
                was = [next(i for i in r["items"] if i["id"] == item["id"]) for r in old["runs"]]
                given = [w["answer"] for w in was]
                agreed = item["answer"] == max(set(given), key=given.count)
                same, total = same + agreed, total + 1
                print(f"{'  ' if agreed else '! '}{item['id']} (weight {item['weight']}): Claude {'/'.join(given)}, retry {item['answer']}")
                if not agreed:
                    print(f"      claude: {was[0]['evidence']}\n      retry: {item['evidence']}")
    print(f"\n{same} of {total} the same as most of Claude's runs")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 3 or sys.argv[1] not in ("boards", "broken", "compare"):
        sys.exit(__doc__)
    command, work, trials = sys.argv[1], Path(sys.argv[2]).resolve(), [Path(t).resolve() for t in sys.argv[3:]]
    if work.is_relative_to(BENCHMARK):
        sys.exit("the work folder must be outside the benchmark")
    sys.path[:0] = [str(TOP), str(BENCHMARK / "scoring")]
    if command == "broken":
        broken(work)
    else:
        (boards if command == "boards" else compare)(work, trials)


if __name__ == "__main__":
    main()
