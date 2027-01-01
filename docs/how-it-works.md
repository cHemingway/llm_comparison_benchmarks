# How it works

Details of the scripts, viewer and sandboxes that all the benchmarks share. For what this is, the results and how to run it, see the
[README](../README.md). Each benchmark's scoring is in its own README. Run all commands from the top folder of the repository, in PowerShell.

- [Checks that spend no tokens](#checks-that-spend-no-tokens)
- [Running part of a benchmark](#running-part-of-a-benchmark)
- [Reports](#reports), the [viewer](#viewer) and the [stage breakdown](#stage-breakdown-uses-subscription-quota)
- [What is kept from a sandbox](#what-is-kept-from-a-sandbox), [what the container installs](#what-the-container-installs) and [cached sandboxes](#cached-sandboxes)
- [Adding tasks and variants](#adding-tasks-and-variants) and [the rules for a new benchmark](#adding-a-benchmark-the-rules)
- [Safety notes](#safety-notes)
- [Publishing results and sharing a benchmark](#sharing-one-benchmark)
- [What has been verified](#verified) and [what hasn't](#not-verified)

## Checks that spend no tokens

Config and credential presence (needs the credentials above; does not test that they work):

```powershell
harbor run -c benchmarks/example/bench.yaml --dry-run
```

Docker build and verifier, with no agent. Expected reward: **0**. No credentials needed, because
`-a` replaces the agent list:

```powershell
harbor run -c benchmarks/example/bench.yaml -a nop
```

Start all four sandboxes with their CLIs, without running them:

```powershell
harbor run -c benchmarks/example/bench.yaml --install-only
```

How agents authenticate:

```powershell
harbor agent auth claude-code
```

## Running part of a benchmark

Add `-k 3` to repeat each combination three times. `-a` drops the settings in `bench.yaml`
(including `env`), so to run a subset involving `claude-code` or `codex`, copy `bench.yaml` and delete
the agents you don't want.

## Reports

```powershell
uv run summarise.py
```

Reads the most recently started job in `jobs/`. Pass a job folder to pick another. It writes:

- `summary.md`: the report to read, with rounded figures, the mean and spread of any combination that was run more than once, graphs of score (the average of the reviews) against cost and time
  (`summary-score-vs-*.png`), checks, reviews, stages and links to each trial's files. Text in a `notes.md`
  in the job folder is shown after the scores, for caveats.
- `summary.csv`: one row per trial with every column, unrounded. The columns are described below.
- `trajectory.md` in each trial folder. Reasoning, tool calls and output are collapsed, and each is cut
  to 200 lines (first 100 and last 100; change with `--max-lines`). Token-like strings are masked here,
  but **not** in Harbor's raw files.
- `stages.csv`: see below.

Each run replaces these files, except for `trajectory.md` in other jobs.

The `collection` column shows artifacts Harbor failed to save or skipped, and a warning is printed. Such
a trial can still pass or fail normally, so check this before concluding an agent produced nothing.

- For Antigravity through OpenRouter, tokens and cost come from the adapter's log of every call
  (`agent/openrouter-usage.jsonl`), so they are what was charged, including searches and subagents.
- `agent_version` is the version of the agent CLI that ran, as Harbor recorded it, and `effort` the reasoning
  effort asked for in the config (blank if none was set). The summary also gives Harbor's version.
- `input_tokens` **includes** `cached_tokens`. Agents may count caching differently.
- `wall_s` is the whole trial (sandbox start, agent, verifier); `agent_s` is the agent alone.
- `cost_usd` for `claude-code` and `codex` is an estimate at API prices, not what your subscription is
  charged. It can be blank if a price is unknown.
- `tool_calls` comes from `agent/trajectory.json`, including subagents.

To browse trajectories and logs in a web page instead: `harbor view jobs`.

### Viewer

`viewer/` is a static page that shows one trial: its brief, the board, what else the model delivered, and each mark beside the rule it was given
for. Each row of the report links to it. It loads the files directly, from GitHub or from this repository's folder. For local results, start a web server in its top folder:

```powershell
uv run python -m http.server --bind 127.0.0.1
```

Then open `http://127.0.0.1:8000/viewer/?job=../jobs/<name>`. For published results, the link is
`<viewer>?repo=<owner>/<name>&job=<path to the job>&trial=<trial>`, where `<viewer>` is one of the two addresses below. With no job in the link,
it opens the circuit benchmark's results.

#### Two viewers

| Address | Page and results | Changes when |
| --- | --- | --- |
| `chemingway.github.io/llm_comparison_benchmarks/viewer/` | `main`, the one to share | `dev` is merged into `main` |
| `chemingway.github.io/llm_comparison_benchmarks/dev/viewer/` | `dev`, for new tests | `dev` changes |

- `&ref=<branch>` shows another branch's results. Results in another repository come from its `main` unless the link has a `ref`.
- Older links to `/viewer/` with `&ref=dev` go on to `/dev/viewer/`.
- Links to `benchmarks/circuitgen/results/jobs/circuitgen-merged`, the multimeter results' folder until 31 December 2026, open its new one.
- `.github/workflows/pages.yml` publishes both. It needs Settings > Pages > Source set to GitHub Actions, and `main` and `dev` allowed to
  deploy in Settings > Environments > github-pages.
- On `dev`, link to `/dev/viewer/`. After a merge into `main` the workflow runs `viewer_links.py`, which points `main`'s links at `/viewer/`, and
  then merges `main` back into `dev` with `dev`'s links, so that the next merge doesn't conflict.

- `summarise.py` writes `viewer.json` in the job, which lists what there is to show, and each trial's `brief.md`, taken from its transcript.
- `rules-<kind>.json` is the checklist as it was when `review-<kind>.json` was scored. `benchmarks/multimeter_interface/scoring/review_design.py` writes both, and
  so does the AoA one. `review-<kind>.json` has the same format in each: `runs`, with every answer, its weight and its evidence.
- `review-usage.jsonl` in a trial has the tokens and time of each question to a reviewer, for AoA and the mains supply, whether or not it gave a usable answer.
  The multimeter interface's has only the questions that got one. The nine boards that Claude reviewed alone have the same under `usage` in `review-<kind>.json`. `in` counts cached tokens too. It also has the cost at API prices, for Claude and for the OpenAI models listed in `pcb_checks/review.py`.
- A person's answers are in a trial's `settled.json`. `--settle` answers an item that the reviewers disagree on, and `--overrule` one that they agree on,
  with a reason. Every benchmark's scoring script takes both, from `pcb_checks/job.py`, and the results show what the reviewers had said.
- The PCB tab (`&show=board` in a link) draws `gerbers.zip`, with the parts, pins and nets of `netlist.csv` on top.
  Names in a review's evidence are links to them, and its markdown links to web pages work.
  A net is followed through the Gerbers' own copper and plated holes, so a break or a short shows up whatever the netlist says.
  `gerber.js` reads what the usual PCB tools export, and names any file it can't draw. Test it with `node --test tests/test_board.mjs`.
- The BOM tab adds each part's price, from `cost.json`, `total.json` or `board-facts.json`. If the model's `cost.csv` prices a part on a line of
  its own, that is shown too, and the row is red if the two are far apart. The AI reviewers aren't asked about prices. Test it with `node --test tests/test_prices.mjs`.
- The Fabrication tab (`&show=pcb`) is the model's `pcb.pdf`.
- Every check has a short ID, such as G4 (design guide) or A2 (automatic checks), which the report shows too. The
  reviews' IDs are each item's `ref` in the checklist: give a new item the next number, and don't reuse or renumber old ones. The automatic
  checks are numbered in the order of `checks.json`. `&check=G4` in the link opens that check.
- **3D** shows a design's STEP files, with the size of the box around each. Drag to turn, scroll or pinch to zoom, right-drag or use two fingers to move.
  [occt-import-js](https://github.com/kovacsv/occt-import-js) reads them in the browser (7.6 MB, loaded only when that tab is opened).
  A case's STEP file has no PCB in it, so `gerber3d.js` draws the PCB from its Gerbers, without the parts on it, if the trial has a `pcb-in-case.json`.
  That is written by hand: `model` is the STEP file, `x`, `y` and `z` are where the Gerbers' origin and the PCB's underside are in it, and `thickness`
  is the PCB's, all in mm. The PCB's top has to face +z. `summarise.py` then lists the file for the viewer.
- A file in Git LFS is read from `media.githubusercontent.com`, as GitHub gives only a pointer to it at its usual address.
- The Compare boards tab shows every board's answer to each check, and opens to each one's reason.
- An AoA board starts with its total, angle error and cost, which `summarise.py` takes from `total.json`, `angles.json` and `cost.json`. A mains supply
  starts with its score, both pass or fail checks, size, cost and efficiency, from `total.json`. A newer benchmark can put what to show in
  `total.json` itself, under `viewer`, as the LED driver's `total_driver.py` does.
- The Angle error tab (`&show=angles`) graphs an AoA board's error and antenna gain against angle, from `angle-detail.json`. Compare boards has the means of
  every board. `benchmarks/aoa/scoring/angle_detail.py <trial>` writes that file from the simulation that the scorer saved, `em.npz`, without changing
  any score. Run it before `summarise.py`, as `em.npz` is too big to publish.
- `marks.json` says which nets each scripted check is about, and the places that fail: "Show on board" highlights those tracks and puts a numbered
  mark at each place. The review scripts write it from what a check passes to `d.about(net)` and `d.mark(text, layer, (x, y))` in `pcb_checks`,
  so call these in a new check. To add it to a finished review, with no model and no change to the answers, use `check_design.py <output> --marks <trial>`
  for AoA, or `review_design.py jobs/<name> --marks` for the multimeter interface, then `summarise.py`.
- Each check shows its result beside its goal, such as "4.6–5.0 A / 4.5–5.1 A". Every checklist item has a `headline` for this, with the one
  `result` that sums it up and the `goal` that earns a yes, or `null` if no number can. Fill it in for each item of a new benchmark:
  `tests/test_headlines.py` fails without it. `pcb_checks/headlines.py` has the format, and how the number is read from a script's answer.
  Reviewers give theirs with their evidence. For boards reviewed before 1 January 2027, `values.json` has the numbers, which Claude read from the
  saved evidence without a new review. A figure under Total can have a `goal` too: what earns full marks.
- Two optional checklist fields help it: an item's `show` lists pins to mark besides those in the evidence, such as `mcu.21`, and `pins_of`
  says whose pins "VREG_AVDD (pin 46)" means. `mcu`, `dsub` and `usb` are the parts named in `design.json`.
- LaTeX maths in a README, brief or transcript is drawn: `$...$`, `$$...$$`, `\(...\)` and `\[...\]`. `maths.js` has the rules that keep prices and shell
  variables as they are. The browser draws the MathML that KaTeX makes, so there are no fonts to load. Test it with `node --test tests/test_maths.mjs`.
- `vendor/` has [marked](https://github.com/markedjs/marked) 18.4.5, [DOMPurify](https://github.com/cure53/DOMPurify) 3.5.2 and
  [KaTeX](https://github.com/KaTeX/KaTeX) 0.19.6, unchanged apart from the source map comments. Everything a model wrote goes through DOMPurify.

### Stage breakdown (uses subscription quota)

```powershell
uv run summarise.py --stages
```

A model reads a shortened copy of each trajectory, picks up the stages (research, schematic
capture, PCB layout, ...) and says where each starts. Time, tokens, cost and tool calls per stage are
then added up from the trajectory. The result is added to `summary.md` and `stages.csv`.

- Uses Claude Sonnet 5.6 on your Claude subscription, through the `claude` CLI (`CLAUDE_CODE_OAUTH_TOKEN` or a
  `claude` login). `--stage-model` takes another `claude-code/<model>`, or an OpenRouter model ID. The
  cost shown is at API prices and is not included in trial costs.
- **To compare trials, fix the stages:** `--stage-names "research,schematic,pcb"`, or a `.json` file of
  `{"name": "what it covers"}` such as `benchmarks/multimeter_interface/scoring/stages.json`. Only those names are then used. Without
  it, the model makes up names, and only tries to reuse earlier ones.
- Results are saved in each trial's `stages.json` and reused; `--redo` analyses again.
- Times are approximate. A `~` cost means the agent reported only a total, shared out by token count.

`tests/test_stages.py` checks the split against four sessions of `llm_circuitgen_tests` that were
labelled by hand, call by call. Every stage must be within 10% of the session's time:

```powershell
uv run tests/test_stages.py
```

That replays saved replies for free. `--live` asks the model again; add `--model` to compare models.
Share of time put in the right stage, with fixed stages (range over 2-3 runs per session):

| Model | skidl, 148 min | kicad, 78 min | konnect, 212 min | skidl-review, 38 min |
| --- | --- | --- | --- | --- |
| Claude Sonnet 5.6 (default) | 98-99% | 99-100% | 99% | 95-96% |
| Claude Haiku 5.5 | 98% | 94-97% | not run | 82-91% |
| DeepSeek V4 Flash (the old default), before the pin swap rule was added | 53-60% | 50-91% | not run | 53-91% |

## What is kept from a sandbox

The container is deleted after each trial. These are copied to `jobs/<job>/<trial>/artifacts/` first:

- `/app`, listed in the example's `task.toml`.
- `/tmp`, listed in `bench.yaml`, except agent config and credential folders.

Anything written elsewhere (for example the home folder) is lost, unless you add it to `artifacts`.
"Created or changed" means the file differs from everything in the task's `environment/` folder.

## What the container installs

`bench-agents:local`, built from `images/agents/Dockerfile`:

- **Base:** Ubuntu 24.04. Agents run as root.
- **Agents:** Claude Code 2.1.355, Codex 0.179.0, pi 1.11.0, Antigravity CLI 1.6.3, with Node 22 and npm (through nvm).
- **Tools:** Python 3.12 (`python3`), uv 0.11.29, build-essential (gcc, make), git, curl, jq, unzip,
  ripgrep, procps, ca-certificates.

There is no `pip` for the system Python; use `uv` for Python packages. Agents can also install system
packages with `apt-get update` then `apt-get install` (the example task allows public network access).
Put task-specific tools (for example CAD or electronics software) in that task's own Dockerfile.

## Cached sandboxes

`images/agents/Dockerfile` installs pinned CLIs (claude-code 2.1.355, codex 0.179.0, pi 1.11.0, antigravity 1.6.3) into the
image `bench-agents:local`. Every task starts `FROM` it, and `bench.yaml` sets `skip_install: true`.
In testing, agent setup takes about 1 s (about 250 s for claude-code and codex without it), and a
sandbox with a warm cache starts in about 5 s.

- **Upgrading:** change the `ARG` versions, then rebuild with the `docker build` command in the [README](../README.md#set-up). To pick up
  Ubuntu updates too, add `--pull --no-cache`.
- **What can remove it:** `docker image prune -a`, `docker system prune -a` or a Docker reset. Trials
  then fail at the build step; rebuild the image. Automatic build-cache trimming does not remove it.
  Anything a task's own Dockerfile adds is still in the build cache and may occasionally be rebuilt.

## Adding tasks and variants

```powershell
harbor init me/mytask -t -o benchmarks/mybench --no-solution
```

Copy a `bench.yaml` into `benchmarks/mybench/` and point its dataset at `./benchmarks/mybench`. Then start the task's Dockerfile with `FROM bench-agents:local` (install what the task needs after that), and add `instruction.md`, `tests/`, and `artifacts = ["/app"]` in `task.toml`
(the verifier runs in a separate container and only sees what is listed there). Keep `.sh` files with
LF line endings.

For variants, put `{{placeholders}}` in a template task's `instruction.md`, and point the dataset at
`./variants/mytask` instead, or the unfilled template gets benchmarked too. CSV header =
placeholder names, plus an optional `name` column:

```csv
name,function,example
nested,total_covered,60-180 90-120
```

```powershell
uv run make_variants.py benchmarks/mybench/mytask benchmarks/mybench/tools.csv
```

```powershell
harbor run -c benchmarks/mybench/bench.yaml
```

Only `instruction.md` is substituted.

## Safety notes

- Sandboxes have internet access and hold the credential of the agent running in them. Only run tasks you trust.
- That model login is the only credential a sandbox should get. Never give one a GitHub token, SSH key, git credentials or a folder of this computer.
  The ChatGPT and Claude logins can also bring the account's connectors, GitHub included, so every `bench.yaml` turns those off.
  Copy those lines into a new one. `tests/test_bench_access.py` checks them all.
- Look through `jobs/` for secrets before sharing it or using `harbor upload`.

## Verified

- `-a nop` scores 0; a temporary reference fix run with `-a oracle` scores 1.
- All four agent entries start with the pinned CLIs from `bench-agents:local` (`--install-only`).
- `make_variants.py` on a throwaway template; `summarise.py` on `nop`/`oracle` jobs.
- One real run (before the move to `bench-agents:local`), `pi` with `openrouter/z-ai/glm-5.4`: reward 1, 7699 input (6208 cached) and 540 output
  tokens, $0.0053, 3 tool calls (matches the trajectory). The OpenRouter key was not found in `jobs/`.

## Not verified

- **Codex token refresh.** The sandbox gets a copy of `auth.json`; if Codex refreshes the token there,
  you may have to run `codex login` again.
- **The example's `bench.yaml` as a whole.** Its older models (`claude-opus-5-5`, `gpt-6-sol`) and DeepSeek V4 Pro through pi
  have not been run. The circuit design benchmark has run Claude Code, Codex and Antigravity for up to 50 minutes a trial.
- **Stage times for Codex and Antigravity.** The labelled test sessions are all from Claude Code. The last
  step of a trajectory always counts as 0 s.

## Adding a benchmark: the rules

1. **One folder per benchmark.** Its config, task template, image, scoring scripts, reference documents and README
   go in `benchmarks/<benchmark>/`, with the scoring scripts in its `scoring/`. The root is only for tools that any benchmark can use.
2. **Root scripts don't depend on a benchmark.** They pick up files a benchmark leaves in a trial, if there are any:
   `verifier/checks.json`, `review-<kind>.json` (`title`, `source`, `model`, `score` and `runs`), `rules-<kind>.json`, `marks.json`, `board-facts.json`,
   `electrical.json` (`fatal`, `cap` and `not_checked`: a fatal fault caps its `review`, or every review if that is `both`),
   `source.json` for a run made elsewhere, and `notes.md` in the job for caveats. A job without them looks as it did before.
3. **Don't change a task after running it.** Harbor hashes the task folder, `tests/` included, so an edit there stops a
   job from being resumed and makes old and new scores differ. Put new measurements in a separate script that reads finished jobs.
4. **Old jobs must still work.** After changing a shared script, run `summarise.py` on a finished job. `summary.md` and
   `summary.csv` should differ only where you meant them to.
5. **Pin what a result depends on:** CLI, Harbor and package versions, and the commit of anything downloaded.
6. **Commit inputs, and only finished results.** `jobs/`, `variants/` and `summary*` in the root are ignored. Publish a finished
   job in its benchmark's `results/` folder with `export_benchmark.py --results-only`, which also checks for credentials. Only commit
   documents you may redistribute.
7. **Say what isn't comparable.** Reruns, changed briefs, rules set after seeing results and imported runs go in the
   job's `notes.md`, so they appear in the report, just after the scores. Put the
   ones that could change a reader's conclusion first, and keep them short.

## Sharing one benchmark

`export_benchmark.py` builds a standalone folder to hand to someone: the config, its tasks, the
Dockerfiles they build on, the summary scripts and a README with the commands to run it. With `--job` it
also has that job's files and summary. Home folder paths are replaced with `~`, and it stops if it finds
a credential or email address. Read the output before publishing it.

```powershell
uv run export_benchmark.py --config benchmarks/multimeter_interface/bench.yaml --out ../multimeter_interface-benchmark
```

```powershell
uv run export_benchmark.py --config benchmarks/multimeter_interface/bench.yaml --job jobs/<name> --out ../multimeter_interface-results
```

If the config's folder holds a task template and a CSV, the tasks are made from them first. With `--job`
they are left as they were when it ran. A config without its own README needs `--report`.

To publish results in a repo of their own, run `summarise.py` on the job, delete the old results folder there, then:

```powershell
uv run export_benchmark.py --results-only --job jobs/<name> --out benchmarks/<benchmark>/results
```

Results go in the benchmark's own `results/` folder: what the brief asked for and what scoring wrote. The agent's working files
(`/app/design`) are left out. PDFs, zips, STEP files and pictures there are kept in [Git LFS](https://git-lfs.com):
run `git lfs install` once before you commit or clone them.

After publishing or changing results, update the README's tables, and redraw its overall graph. This prints the figures for the first table:

```powershell
uv run docs/overall_chart.py
```

An export has the report, graphs, designs, reviews and readable transcripts, but not the raw agent logs. For another repo, add
`--repo <owner>/<name>`, so that the report's viewer links point to it.
