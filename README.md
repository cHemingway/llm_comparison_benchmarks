# LLM engineering benchmarks

How well do frontier LLMs handle "end to end" electronic engineering projects?

I am an electronic engineer, and this repository benchmarks a number of example electronic engineering projects I have previously attempted myself so have a reasonable idea of what good looks like. For a number of them they are manufacturer reference designs as well that are pretty close. Each benchmark is a short prompt/spec (few hundred words) and doesn't constrain part choice very much, added to some shared boilerplate text saying they can't ask for help and how outputs should be presented so they can be scored automatically.

![Scatter graph of each model's total score over the four benchmarks against the total cost of its runs, all at high effort](docs/overall-score-vs-cost.png)

Scoring is based on a combination of performance metrics (e.g. efficiency, size), cost, automatic tests, and LLM review (generally with 2 separate models) against a checklist. The checklists come from manufacturer guidance and are also iterated manually a bit. Generally every model can pass a DRC check, so the checks are intended to be "realistically" hard, the kind of things a fellow engineer would find in design review rather than the equivalent of typos.

In most benchmarks (TODO: All) agents get an install of KiCad, though they don't have to use it, and some don't e.g. Astra likes to draw schematics its own way.
Therefore the judging is tool independent, scoring looks at the Netlist/Gerbers/BOM and a rationale document, not EDA files. A schematic is required but it's just for human judgement/understanding.  I've [previously looked](https://github.com/cHemingway/llm_circuitgen_tests) at working out which tools help LLMs best in circuit design but it's a very fast moving field, so now I leave it up to the models.

There's quite a number of "taste" metrics that I haven't managed to capture automatically, e.g. Neon's LED driver has some very messed up looking traces but technically doesn't fail. 

Tooling is using [Harbor](https://www.harborframework.com/) to ensure jobs are isolated from each other and any extra tools, and to allow me to easily measure API cost. You can easily re-run a benchmark yourself with just the Harbor file. There's a little JS viewer page as well to view the outputs and results for each model, with linking from scoring. Rules are encoded in some JSON format Claude came up with, that can link back to sources.

Component cost is from LCSC, as (understandably) Digikey etc block bot traffic, and PCB and PCB Assembly cost is from JLCPCB.

In the future, I might add mechanical design to this. There's some basic elements of this in "make a case" for the AoA simulation, but I am not a professional mechanical engineer so I wouldn't trust my scoring as much.

**Warning: Some LLM text below**.

## Result Details

No model wins all four benchmarks. Opus 5.6 scored highest on three, but on the mains supply only GPT-6.3 Astra's design passed both the safety and
function checks. All entries are a single run, so small gaps mean little. Everything was scored from the design files, by scripts, simulation and
AI reviewers. No board has been built.

Gemini generally does worse, both in features and cost.

Costs marked \* ran on a subscription, and are what they would have cost at API prices.

| Model (all high effort) | Benchmarks run | Total score | If failed designs kept their marks | Total run cost |
| --- | ---: | ---: | ---: | ---: |
| Claude Opus 5.6 | 4 of 4 | **262** | 346 | $54.48\* |
| GPT-6.3 Astra | 4 of 4 | **246** | 246 | $29.17\* |
| GPT-6.2 Sol | 4 of 4 | **211** | 238 | $18.56\* |
| Gemini 4 Neon | 4 of 4 | **146** | 227 | $83.40 |
| Gemini 4 Carbon | 2 of 4 | **0** | 99 | $84.25 |

The total adds up each model's scores below, out of 400, from its runs on high effort. A design that fails outright counts as 0. Gemini Carbon didn't run every benchmark, so their totals and costs can't be compared directly with the others.

### Multimeter interface

An opto-isolated USB interface for the Solartron 7075 multimeter's parallel control port, using the RP2354A. A mix of some digital logic, power supply, non trivial layout (an isolation gap) and if they know to follow the RP2350 design checklist or not.

![3D renders of the multimeter interface boards designed by Claude Opus 5.6, GPT-6.3 Astra and Gemini 4 Neon](benchmarks/multimeter_interface/results/board-renders.png)
*The multimeter interface boards that each model made with its own choice of tools, drawn to the same scale.*

| Model | Score | Time | Run cost |
| --- | ---: | ---: | ---: |
| Claude Opus 5.6 (high) | **93%** | 44 min | $10.54\* |
| GPT-6.3 Astra (high) | **88%** | 19 min | $5.69\* |
| GPT-6.2 Sol (high) | **86%** | 26 min | $4.19\* |
| Gemini 4 Neon (high) | **73%** | 45 min | $8.16 |

These are the boards made with each model's own choice of tools. Astra and Sol had a slightly clearer brief than the other two. 
(The 7075 has two different parallel control interfaces depending on what option card is fitted, so some models had to choose which one, while Astra/Sol just got told which interface)
[Viewer](https://chemingway.github.io/llm_comparison_benchmarks/dev/viewer/?repo=cHemingway/llm_comparison_benchmarks&job=benchmarks/multimeter_interface/results/jobs/multimeter_interface-merged) ·
[Full results](benchmarks/multimeter_interface/results/README.md), with the tscircuit boards and two older models ·
[About this benchmark](benchmarks/multimeter_interface/README.md)

### Bluetooth direction finder

A Bluetooth angle-of-arrival receiver based on the nRF5340, including designing a patch antenna array, adding WiFi (though the stereotypical ESP32 module) and a case for 3D printing. The score is 30% simulated angle error, 10% of a hidden "good antenna behaviour" benchmark (in a separate private repo), 40% design
review and 20% unit cost.

This is an interesting mix of RF and embedded, though my RF isn't quite good enough to be certain that the simulations are actually accurate, Claude did compare the simulations against Insight SiP's [ISP1907-AOA-DK](https://insightsip.com/fichiers_insightsip/pdf/ble/ISP1907/isp_ble_AN210105.pdf) and get similar results.

| Model | Score | Mean angle error | Cost per board | Time | Run cost |
| --- | ---: | ---: | ---: | ---: | ---: |
| Claude Opus 5.6 (high) | **77%** | 2.7° | $34.71 | 86 min | $19.54\* |
| GPT-6.3 Astra (extra high) | **75%** | 4.0° | $35.39 | 35 min | $15.58\* |
| GPT-6.3 Astra (high) | **67%** | 3.7° | $42.92 | 22 min | $7.09\* |
| GPT-6.2 Sol (high) | **64%** | 4.7° | $111.91 | 30 min | $4.62\* |
| Gemini 4 Carbon (high) | **0%** | 3.7° | $106.56 | 267 min | $50.56 |
| Gemini 4 Neon (high) | **0%** | 13.7° | $107.66 | 222 min | $36.46 |

High costs here are generally due to using filled vias.
Gemini Carbon's board scores 0 because the nRF5340's radio supply pin isn't connected to its supply, so its Bluetooth wouldn't work. Without that fault it would get 62%.
Gemini Neon shorted out its length matching meanders with straight tracks, so scored very bad on accuracy.
Both Gemini's and Sol had later versions of the brief.
[Viewer](https://chemingway.github.io/llm_comparison_benchmarks/dev/viewer/?repo=cHemingway/llm_comparison_benchmarks&job=benchmarks/aoa/results/jobs/aoa-first-boards) ·
[Full results](benchmarks/aoa/results/README.md) ·
[About this benchmark](benchmarks/aoa/README.md)

### Mains power supply

A tiny non-isolated supply, from 230 V AC to 5 V at 50 mA. 

The score is 33% each for size, cost and efficiency. Safety and function are pass or fail on the whole result.

| Model | Safety | Function | Score | Size | Unit cost | Time | Run cost |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| GPT-6.3 Astra (high) | passes | passes | **26%** | 21.7 cm³ | $5.70 | 25 min | $9.62\* |
| Claude Opus 5.6 (high) | partial | **fails** | 84% | 1.2 cm³ | $2.13 | 47 min | $13.24\* |
| Gemini 4 Neon (high) | **fails** | **fails** | 47% | 14.0 cm³ | $2.83 | 47 min | $19.68 |
| GPT-6.2 Sol (high) | passes | **fails** | 27% | 37.0 cm³ | $12.01 | 29 min | $2.74\* |
| Gemini 4 Carbon (high) | **fails** | partial | 37% | 18.4 cm³ | $4.24 | 150 min | $33.68 |
| Claude Opus 5.6 (medium) | **fails** | **fails** | 85% | 1.0 cm³ | $2.03 | 58 min | $12.47\* |

"Partial" means that nothing failed, but all the reviewers gave at least one essential item only part marks. It ranks as a pass.
**These supplies are live, with no isolation. Passing here doesn't make one safe to build.**
[Viewer](https://chemingway.github.io/llm_comparison_benchmarks/dev/viewer/?repo=cHemingway/llm_comparison_benchmarks&job=benchmarks/mains_psu/results/jobs/mains-psu-trial) ·
[Full results](benchmarks/mains_psu/results/README.md) ·
[About this benchmark](benchmarks/mains_psu/README.md)

### LED driver

A 30 W driver for one XHP70 LED: 12V in, 4.8 A out at ~6 V, dimmed by PWM. Fixed board dimensions and mounting holes, and specified connectors.
This is enough power that is above a "single chip" solution and so a more complex approach is required, and the fixed dimensions prevent just straight copying a manufacturer layout entirely.

![3D renders of the LED driver boards designed by Claude Opus 5.6, GPT-6.3 Astra, GPT-6.2 Sol and Gemini 4 Neon](benchmarks/led_driver/results/board-renders.png)
*The LED driver board that each model made in KiCad, drawn to the same scale.*

The score is 33% each for efficiency, unit cost and design review. Meeting the brief is a pass or fail on the whole result.

| Model | Meets the brief | Score | Efficiency | Unit cost | Time | Run cost |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Claude Opus 5.6 (high) | passes | **92%** | 96.6% | $4.36 | 42 min | $11.15\* |
| Gemini 4 Neon (high) | passes‡ | **73%** | 96.8% | $7.06 | 62 min | $19.09 |
| GPT-6.3 Astra (high) | passes† | **65%** | 94.6% | $9.41 | 19 min | $6.78\* |
| GPT-6.2 Sol (high) | partial† | **61%** | 93.3% | $8.89 | 35 min | $7.01\* |

† Both use a TI controller whose switch pin dips below its -0.3 V limit for short times. Both reviewers failed Astra's board for it and one failed Sol's.
Both were passed by hand, because the chip's own dimming method causes the dip.
Sol's is partial because its LED connector is estimated to reach 80 to 83 °C, against a limit of 85 °C.

‡ One reviewer failed Neon's board because its controller's switch pin also dips below -0.3 V, for about 60 ns in each cycle. It was passed by hand,
as the other boards passed with the same kind of limit.

[Viewer](https://chemingway.github.io/llm_comparison_benchmarks/dev/viewer/?repo=cHemingway/llm_comparison_benchmarks&job=benchmarks/led_driver/results/jobs/led-driver-first-runs) ·
[Full results](benchmarks/led_driver/results/README.md) ·
[About this benchmark](benchmarks/led_driver/README.md)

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
[multimeter interface](benchmarks/multimeter_interface/RERUN.md), [Bluetooth direction finder](benchmarks/aoa/README.md#running-it),
[mains power supply](benchmarks/mains_psu/README.md#running-it) and [LED driver](benchmarks/led_driver/README.md#running-it).

Sandboxes have internet access and hold the credential of the agent running in them, so only run tasks you trust. Look through `jobs/` for secrets before
you share it.

## TODO
- Flatten out more inconsistencies, e.g. the "some models had a slightly different brief" in the multimeter task.
- Clean up some Claude leftovers, e.g. why does retry_multimeter.py live in the root folder?
- See if we can still run benchmarks with just the Harbor bench.yaml file (and python)
- Properly review the layouts/schematics myself and check all the working. I'm relying a lot on pitting 2 models against each other in reviewing currently, but if they both miss something I won't know.
- Check for citations in checklist.json scoring
- Make the multimeter benchmark have the same environment (e.g. KiCad is already installed) as Mains PSU.
- Once the scoring is all figured out and the prompt is known clear, re-run each top contender 3 times so I can add error bars, as in [_Adding Error Bars to Evals, Miller 2024_](https://arxiv.org/html/2411.00640v1) (which I also need to read)
- Write a blog post.

## Licence and credits

[MIT](LICENSE), except for documents, text and libraries from other people, which stay under their owners' terms:

- `viewer/vendor/`: marked (MIT), DOMPurify (Apache 2.0 or MPL 2.0), KaTeX (MIT) and occt-import-js with Open CASCADE (LGPL 2.1), with their licences beside them.
- Raspberry Pi's *Hardware design with RP2350* (`benchmarks/multimeter_interface/guide/`) is under CC BY-ND 4.0.
- The Solartron 7075 service manual (`benchmarks/multimeter_interface/solartron/environment/inputs/`, and one section in `benchmarks/multimeter_interface/guide/`)
  belongs to its copyright holder.
- The recorded sessions in `tests/fixtures/` may quote datasheets and web pages.
