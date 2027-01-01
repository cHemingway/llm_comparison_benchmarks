# /// script
# requires-python = ">=3.11"
# dependencies = ["gerbonara==1.6.3", "shapely==2.1.2", "cadquery-ocp-novtk==8.0.1.2.0", "matplotlib", "pymupdf"]
# ///
"""Put the questions that codex answered in finished AoA and mains supply reviews to another model, to compare the two.

    uv run retry_reviews.py ask <trial folder> --out <folder> --model gpt-6.2-sol [--files <review-files>] [--losses] [--prepare]
    uv run retry_reviews.py compare <trial folder> <retry folder> [...]

ask repeats each question with the rules, script measurements and items of the finished review, and writes only to --out: it never changes
the trial. --files uses the pictures and datasheets that the first reviewer had, instead of making them again. --losses also repeats a mains
supply's efficiency look-up. --prepare makes the files and asks nobody. An answer that is already in --out is kept.
compare lists each item with both answers and the evidence where they differ. It asks nobody.
"""

import argparse
import json
import shutil
import sys
from pathlib import Path

TOP = Path(__file__).resolve().parent
KINDS = {"mains_psu": ("safety", "function"), "aoa": ("nrf5340", "system")}


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def benchmark(trial: Path) -> str:
    return "mains_psu" if (trial / "rules-safety.json").is_file() else "aoa"


def ask(trial: Path, out: Path, model: str, files: Path | None, losses: bool, only_prepare: bool) -> None:
    name = benchmark(trial)
    sys.path[:0] = [str(TOP), str(TOP / "benchmarks" / name / "scoring")]
    from pcb_checks import headlines
    from pcb_checks import review as reviewing

    if name == "mains_psu":
        from check_supply import read
        from review_supply import SYSTEM
    else:
        from check_design import read
        from review_design import SYSTEM

    script, folder = load(trial / "script.json"), (out / "review-files").resolve()
    out.mkdir(parents=True, exist_ok=True)
    asked = {k: [i["id"] for i in load(trial / f"review-{k}-codex.json")["items"]] for k in KINDS[name]}
    notes = {i: script[k]["left"].get(i, "needs a datasheet or a judgement") for k, items in asked.items() for i in items}
    if files and not folder.exists():
        shutil.copytree(files, folder)
        if absent := [i for i in notes if f"- {i}: " not in (folder / "facts.md").read_text(encoding="utf-8")]:
            shutil.rmtree(folder)
            raise SystemExit(f"{files} has no measurements for {', '.join(absent)}: leave out --files to make them again")
    elif not folder.exists():
        output = trial / "artifacts" / "app" / "output"
        reviewing.prepare(output, read(output), notes, folder)
    if only_prepare:
        print(f"files are in {folder}")
        return

    board = (folder / "facts.md").read_text(encoding="utf-8")
    listing = ", ".join(sorted(p.name for p in folder.iterdir() if p.name != "facts.md"))
    for kind, items in asked.items():
        target, rules = out / f"review-{kind}-codex.json", load(trial / f"rules-{kind}.json")
        if target.is_file() or not items:
            continue
        lines = "\n".join(f"- {i['id']}: {i['rule']}{headlines.asked(i)}" for i in rules["items"] if i["id"] in items)
        reply = reviewing.ask("codex", model, SYSTEM, f"{board}\n\nFiles: {listing}\n\n{rules['notes']}\n\nChecklist:\n{lines}", folder)
        answers = reviewing.read_reply(reply, items)
        target.write_text(json.dumps({"reviewer": "codex", "model": model, "items": answers}, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"{trial.name} {kind}: done", flush=True)
    if losses and name == "mains_psu":
        import read_losses

        print("\n".join(read_losses.look_up(out, {"codex": model})) or f"{trial.name} efficiency: done", flush=True)


def compare(trial: Path, out: Path) -> tuple[int, int]:
    same = total = 0
    print(f"\n# {trial.name}, {out}")
    for kind in KINDS[benchmark(trial)]:
        if not (out / f"review-{kind}-codex.json").is_file():
            continue
        fatal = {i["id"] for i in load(trial / f"rules-{kind}.json")["items"] if i.get("fatal")}
        old, claude, new = ({a["id"]: a for a in load(p)["items"]} for p in (
            trial / f"review-{kind}-codex.json", trial / f"review-{kind}-claude.json", out / f"review-{kind}-codex.json"))
        for item, answer in new.items():
            total += 1
            agreed = answer["answer"] == old[item]["answer"]
            same += agreed
            print(f"{'  ' if agreed else '! '}{kind}/{item}{' (fatal)' if item in fatal else ''}: first {old[item]['answer']}, retry {answer['answer']}, "
                  f"claude {claude.get(item, {}).get('answer')}")
            if not agreed:
                print(f"      first: {old[item]['evidence']}\n      retry: {answer['evidence']}\n      claude: {claude.get(item, {}).get('evidence')}")
    print(f"{same} of {total} the same")
    return same, total


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    one = commands.add_parser("ask")
    one.add_argument("trial", type=Path)
    one.add_argument("--out", type=Path, required=True)
    one.add_argument("--model", required=True)
    one.add_argument("--files", type=Path)
    one.add_argument("--losses", action="store_true")
    one.add_argument("--prepare", action="store_true")
    two = commands.add_parser("compare")
    two.add_argument("folders", type=Path, nargs="+", help="a trial, its retry, the next trial, its retry")
    args = parser.parse_args()
    if args.command == "ask":
        if args.out.resolve().is_relative_to(args.trial.resolve()):
            parser.error("--out must be outside the trial")
        ask(args.trial, args.out, args.model, args.files, args.losses, args.prepare)
    else:
        if len(args.folders) % 2:
            parser.error("give each trial with its retry")
        found = [compare(*pair) for pair in zip(args.folders[::2], args.folders[1::2])]
        print(f"\nin all, {sum(s for s, _ in found)} of {sum(t for _, t in found)} the same")


if __name__ == "__main__":
    main()
