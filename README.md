# LLM engineering benchmarks

How well do frontier LLMs handle long engineering jobs? Each model gets a brief, a sandbox and no help, and works for anything from
20 minutes to over 4 hours until it has a finished design. The tasks so far are electronic: whole circuit boards, from the brief to Gerbers. Mechanical
engineering tasks are planned.

**[Open the results viewer](https://chemingway.github.io/llm_comparison_benchmarks/viewer/)** to see each model's brief, schematic and board
beside its marks. It opens on the multimeter interface, and the links below open the other two.

![3D renders of the multimeter interface boards designed by Claude Opus 5.6, GPT-6.3 Astra and Gemini 4 Neon](benchmarks/circuitgen/results/board-renders.png)

*The multimeter interface boards that each model made with its own choice of tools, drawn to the same scale.*

## Results

No model wins all three benchmarks. Opus 5.6 scored highest on two, but on the mains supply only GPT-6.3 Astra's design passed both the safety and
function checks. Most entries are a single run, so small gaps mean little. Everything was scored from the design files, by scripts, simulation and
AI reviewers. No board has been built.

Costs marked \* ran on a subscription, and are what they would have cost at API prices.

![Scatter graph of each model's total score over the three benchmarks against the total cost of its runs, all at high effort](docs/overall-score-vs-cost.png)

| Model (all high effort) | Benchmarks run | Total score | If failed designs kept their marks | Total run cost |
| --- | ---: | ---: | ---: | ---: |
| GPT-6.3 Astra | 3 of 3 | **186** | 186 | $22.39\* |
| Claude Opus 5.6 | 3 of 3 | **169** | 253 | $43.32\* |
| GPT-6.2 Sol | 3 of 3 | **148** | 175 | $11.55\* |
| Gemini 4 Neon | 2 of 3 | **74** | 121 | $27.84 |
| Gemini 4 Carbon | 2 of 3 | **0** | 109 | $84.25 |

The total adds up each model's scores below, out of 300, from its runs on high effort. A design that fails outright counts as 0: Opus's, Sol's and
Gemini 4 Neon's mains supplies, and both of Gemini 4 Carbon's designs. Neither Gemini model ran every benchmark, so their totals and costs can't be
compared directly with the others.

### Multimeter interface

A USB interface, built around an RP2354A, that plugs into a Solartron 7075 multimeter. The score is the average of two design reviews.

| Model | Score | Time | Run cost |
| --- | ---: | ---: | ---: |
| Claude Opus 5.6 (high) | **91%** | 44 min | $10.54\* |
| GPT-6.3 Astra (high) | **88%** | 19 min | $5.69\* |
| GPT-6.2 Sol (high) | **87%** | 26 min | $4.19\* |
| Gemini 4 Neon (high) | **74%** | 45 min | $8.16 |

These are the boards made with each model's own choice of tools. Astra and Sol had a clearer brief than the other two.
[Viewer](https://chemingway.github.io/llm_comparison_benchmarks/viewer/?repo=cHemingway/llm_comparison_benchmarks&ref=dev&job=benchmarks/circuitgen/results/jobs/circuitgen-merged) ·
[Full results](benchmarks/circuitgen/results/README.md), with the tscircuit boards and two older models ·
[About this benchmark](benchmarks/circuitgen/README.md)

### Bluetooth direction finder

A Bluetooth angle-of-arrival receiver around the nRF5340, with an antenna array, WiFi and a case. The score is 40% simulated angle error, 40% design
review and 20% unit cost.

| Model | Score | Mean angle error | Cost per board | Time | Run cost |
| --- | ---: | ---: | ---: | ---: | ---: |
| Claude Opus 5.6 (high) | **78%** | 2.7° | $34.71 | 86 min | $19.54\* |
| GPT-6.3 Astra (extra high) | **76%** | 4.0° | $35.39 | 35 min | $15.58\* |
| GPT-6.3 Astra (high) | **72%** | 3.7° | $42.92 | 22 min | $7.09\* |
| GPT-6.2 Sol (high) | **61%** | 4.7° | $43.19 | 30 min | $4.62\* |
| Gemini 4 Carbon (high) | **0%** | 3.7° | $35.33 | 267 min | $50.56 |

Gemini's board scores 0 because the nRF5340's radio supply pin isn't connected to its supply, so its Bluetooth wouldn't work. Without that fault it would get 72%.
Gemini and Sol had later versions of the brief.
[Viewer](https://chemingway.github.io/llm_comparison_benchmarks/viewer/?repo=cHemingway/llm_comparison_benchmarks&ref=dev&job=benchmarks/aoa/results/jobs/aoa-first-boards) ·
[Full results](benchmarks/aoa/results/README.md) ·
[About this benchmark](benchmarks/aoa/README.md)

### Mains power supply

A tiny non-isolated supply, from 230 V AC to 5 V at 50 mA. The score is a third each for size, cost and efficiency. Safety and function are pass or fail,
and a design that fails either ranks below every one that passes.

| Model | Safety | Function | Score | Size | Unit cost | Time | Run cost |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| GPT-6.3 Astra (high) | passes | passes | **26%** | 21.7 cm³ | $5.70 | 25 min | $9.62\* |
| Claude Opus 5.6 (high) | not settled | **fails** | 84% | 1.2 cm³ | $2.13 | 47 min | $13.24\* |
| Gemini 4 Neon (high) | **fails** | **fails** | 47% | 14.0 cm³ | $2.83 | 47 min | $19.68 |
| GPT-6.2 Sol (high) | passes | **fails** | 27% | 37.0 cm³ | $12.91 | 29 min | $2.74\* |
| Gemini 4 Carbon (high) | **fails** | not settled | 37% | 18.4 cm³ | $4.24 | 150 min | $33.68 |
| Claude Opus 5.6 (medium) | **fails** | not settled | none | 1.0 cm³ | $2.03 | 58 min | $12.47\* |

"Not settled" means that the reviewers disagreed. Opus on medium has no score because its efficiency isn't settled either.
**These supplies are live, with no isolation. Passing here doesn't make one safe to build.**
[Viewer](https://chemingway.github.io/llm_comparison_benchmarks/viewer/?repo=cHemingway/llm_comparison_benchmarks&ref=dev&job=benchmarks/mains_psu/results/jobs/mains-psu-trial) ·
[Full results](benchmarks/mains_psu/results/README.md) ·
[About this benchmark](benchmarks/mains_psu/README.md)

## What is in the repository

| Folder or file | What it has |
| --- | --- |
| `benchmarks/` | One folder per benchmark: the task, the models to compare (`bench.yaml`), its image, scoring and results |
| `benchmarks/example/` | A small coding task to test the setup with |
| `pcb_checks/` | Checks of a finished PCB that the circuit benchmarks share |
| `viewer/` | The web page that shows the results |
| `images/` | Docker images that the benchmarks build on, with the agent CLIs |
| `tests/` | Tests of the scripts and checks |
| `docs/` | [How it works](docs/how-it-works.md): reports, the viewer, sandboxes, and adding or publishing a benchmark |
| `*.py` in the top folder | Make task variants, summarise a job, and export a benchmark or its results |

## Set up

The benchmarks run in Docker sandboxes with [Harbor](https://docs.harborframework.com) 0.31.0. The commands are for PowerShell on Windows, from the top folder of this repository.

```powershell
winget install Docker.DockerDesktop
winget install astral-sh.uv
uv tool install harbor==0.31.0
```

Harbor's version is pinned because the two subscription logins rely on settings (`CLAUDE_FORCE_OAUTH`, `CODEX_FORCE_AUTH_JSON`) that its docs don't list.
Docker Desktop must be running with the WSL2 backend, and Claude Code and Codex must be installed on Windows for their logins. `uv run` provides Python.

Set up the credentials, then open a new terminal:

```powershell
pwsh -ExecutionPolicy Bypass -File set-bench-credentials.ps1
```

This runs `claude setup-token` (saved as `CLAUDE_CODE_OAUTH_TOKEN`), runs `codex login` if there is no `~/.codex/auth.json`, asks for
`OPENROUTER_API_KEY`, and sets `HARBOR_TELEMETRY=0`.

Build the image with the agent CLIs, which takes a few minutes:

```powershell
docker build -t bench-agents:local images/agents
```

The published PDFs, zips, STEP files and pictures are in [Git LFS](https://git-lfs.com), so run `git lfs install` once before you clone.

## Run

First check the setup without a model. The expected reward is 0:

```powershell
harbor run -c benchmarks/example/bench.yaml -a nop
```

Then run the example. **This is paid, or uses your subscriptions.** The first command is the cheapest test, with one agent on OpenRouter. The second runs all four agents:

```powershell
harbor run -c benchmarks/example/bench.yaml -a pi -m openrouter/z-ai/glm-5.4 --ak skip_install=true
harbor run -c benchmarks/example/bench.yaml
```

Make a report of the latest job, as `summary.md` in its folder in `jobs/`:

```powershell
uv run summarise.py
```

The real benchmarks take hours. Each has its own image, scoring and commands:
[multimeter interface](benchmarks/circuitgen/RERUN.md), [Bluetooth direction finder](benchmarks/aoa/README.md#running-it) and
[mains power supply](benchmarks/mains_psu/README.md#running-it).

Sandboxes have internet access and hold the credential of the agent running in them, so only run tasks you trust. Look through `jobs/` for secrets before
you share it.

## Licence and credits

[MIT](LICENSE), except for documents, text and libraries from other people, which stay under their owners' terms:

- `viewer/vendor/`: marked (MIT), DOMPurify (Apache 2.0 or MPL 2.0), KaTeX (MIT) and occt-import-js with Open CASCADE (LGPL 2.1), with their licences beside them.
- Raspberry Pi's *Hardware design with RP2350* (`benchmarks/circuitgen/guide/`) is under CC BY-ND 4.0.
- The Solartron 7075 service manual (`benchmarks/circuitgen/solartron/environment/inputs/`, and one section in `benchmarks/circuitgen/guide/`)
  belongs to its copyright holder.
- The recorded sessions in `tests/fixtures/` may quote datasheets and web pages.
