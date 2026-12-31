# Circuit design benchmark: three models, with tscircuit and with tools of their own choice

Each model gets the same brief: design an RP2354A USB interface that plugs into a Solartron 7075
multimeter, from the multimeter's scanned service manual to Gerbers. It is based on
[llm_circuitgen_tests](https://github.com/cHemingway/llm_circuitgen_tests), which compared design tools
using one model. This compares models instead.

| Model | Effort | Agent | Billing |
| --- | --- | --- | --- |
| Claude Opus 5.6 | high | Claude Code | Claude subscription |
| GPT-6.3 Astra | high | Codex | ChatGPT subscription |
| Gemini 4 Neon | high | Antigravity CLI | OpenRouter, per token |

GPT-6.2 Sol was added later with one own-choice run, on high effort through Codex. It isn't in `bench.yaml`.

There are two tasks: `solartron-tscircuit` says to use tscircuit with its own autorouter (the published results came before the
router was named), and `solartron-own-choice` lets the model
pick. No circuit design tools are installed in either, so the sandbox doesn't steer the choice.

Each agent uses its own web search and can look at PDFs and images. Antigravity needs help for that with an
OpenRouter key: `images/agents/antigravity-openrouter/adapter.py` runs beside it in the sandbox, passes images
and PDF pages on in a form OpenRouter accepts, and sends its searches to Google through OpenRouter. It also
logs the exact cost of each call.

The brief says that the multimeter has its 70754 interface unit fitted and that the board plugs into that
unit (SKB). The first version didn't, and Astra designed for the multimeter's own socket (SK1) instead.

## Results

**[Read the report](results/README.md)**, with graphs, checks, reviews and links to every board's schematic, layout and transcript, or
[open the boards in the viewer](https://chemingway.github.io/llm_comparison_benchmarks/dev/viewer/?repo=cHemingway/llm_comparison_benchmarks&job=benchmarks/circuitgen/results/jobs/circuitgen-merged).
The agents' working files (`/app/design`) aren't scored, so they are only in the earlier home of these results,
[circuitgen_benchmarks](https://github.com/cHemingway/circuitgen_benchmarks).

## Scoring

The scripts, checklists and price list named below are in `scoring/`.

- **Reward:** the share of ten automatic checks passed, such as copper that matches the netlist, an
  intact isolation barrier and a D-sub that isn't mirrored. A good board should pass them all.
- **Reviews:** the main quality scores. Two reviewers, Claude Sonnet 5.6 and GPT-6.2 Sol, each check a board once against two weighted
  checklists and give evidence for each answer. They aren't told which model made the board or with which tools, and don't see each other's
  answers. The score is the mean, and a person settles any item where one says yes and the other no. The nine published boards were
  reviewed before Sol was added, by Claude alone.
  - Each found faults that the other missed: of 19 known faults put into copies of a board, Sol found 18 and Claude 17.
  - *Guide* (`checklist-guide.json`): the RP2354A circuit and layout, against Raspberry Pi's *Hardware design
    with RP2350*. The brief doesn't mention the guide, so finding it is part of the test.
  - *Interface* (`checklist-interface.json`): whether the board would really work with the multimeter, against
    section 9 of its manual: every signal, the drive levels, the isolated supply and the serial chain.
  - The rules for layout say what earns a yes, a partial and a no. A person set them after looking at the first six
    boards, so they weren't fixed in advance. The reviewer gets track lengths, via counts and capacitor
    distances measured from the Gerbers.
  - A script answers five guide items: decoupling placement, crystal circuit, crystal layout, USB resistors and USB protection. It uses the same checks in
    `pcb_checks` as the AoA benchmark, with this benchmark's limits from `checklist-guide.json`. It also fails USB routing when the socket is
    over 50 mm away. In the interface review it answers whether the D-sub mates: a jackscrew has to fit through the board on each side.
    `review_design.py jobs/<name> --rescore` puts its answers, and a person's from `settled.json`, into finished reviews without calling a model.
  - The asking, pictures, scoring and `settled.json` are shared with the other benchmarks, in `pcb_checks/review.py`. What differs here: a reference
    document in place of datasheets, and no web. `--reviewer codex=<model>` or `claude=<model>` changes a reviewer, and `--settle` takes a person's answer.
  - The USB protection rule is shared with the AoA benchmark, and a test keeps the two the same. ESD diodes have to be close to the connector and
    in line with D+ and D-. The distances are this benchmark's own. They are the same for a
    USB-B socket, because the diodes can go on the other side of the board.
- **Parts cost and board size:** shown beside the scores but not part of them. The cost is an estimate for one
  board from `prices.json`, mostly LCSC prices, and hints at how complex the design is.
- **Stages:** time, tokens and cost for schematic and research, PCB, and other work. Claude Sonnet 5.6
  decides which stage each step belongs to; the figures are then added up from the logs.

## Electrical checks

The ten checks compare a board's files with each other, so a board with no power can pass them all, and a fault like that costs
only a few points in a review. `electrical_checks.py` follows the connections in the copper instead: power to every chip, USB data, and
each multimeter signal through the shift registers and isolators to the MCU. It runs after the reviews and calls no model:

```powershell
uv run benchmarks/circuitgen/scoring/electrical_checks.py jobs/<name>
```

- **A fatal fault caps its review at 50%.** In the AoA benchmark it fails the board instead (`benchmarks/aoa/scoring/REVIEW.md`). Faults in the whole board, such as a bridged isolation
  barrier, cap both reviews. The script alone decides what is fatal, and the reviewers have no say.
- **Fatal means that the board, built from its files, can't be expected to work reliably.** Marginal faults are left to the reviews.
- **Limits, set so that ordinary good designs pass:**
  - Fewer than 4 capacitors within 10 mm of the MCU's supply pins. Raspberry Pi's guide has 11, and the saved boards
    have 8 to 15.
  - A crystal marked other than 12 MHz, which the chip's USB loader assumes, or one loaded with over 3 times the capacitance it is made for.
  - Meter inputs that need more than 2.4 V for a high, the least that the meter promises. That rules out plain CMOS on a 5 V supply.
  - The MCU, D-sub or USB socket missing from the BOM.
- **Our choices, to challenge first:** the 2.4 V rule, since the interface checklist calls that fault "partial"; any lost digit or
  polarity bit is fatal, a lost status output isn't, and up to two undriven command pins aren't. Copper pieces closer than 0.05 mm
  count as impossible to make.
- **Parts it has no pinout for** are listed as not checked and never cap a score, so look at those by hand. The pinouts are in
  `known_parts.py`, which covers the published boards and grows when a new one uses another part. `PINOUTS.md` lists the source each one was checked against.
- It writes `electrical.json` beside each result. Run `summarise.py` afterwards: the report's scores, graphs and averages then use the
  capped scores, and it lists the fatal faults. `summary.csv` also has the scores before the cap (`guide_uncapped`, `interface_uncapped`).

`break_boards.py` tests it: 43 faults, 8 harmless changes and 3 marginal designs on copies of two saved boards. Run it after changing either set of checks:

```powershell
uv run benchmarks/circuitgen/scoring/break_boards.py benchmarks/circuitgen/results <work folder>
```

`review_broken.py` shows the reviewer 22 of those faults, all of which pass the ten checks, and two unbroken controls. It costs about
$16 at API prices:

```powershell
uv run benchmarks/circuitgen/scoring/review_broken.py benchmarks/circuitgen/results <work folder>
```

## Earlier boards

`add_earlier.py` adds two boards from
[llm_circuitgen_tests](https://github.com/cHemingway/llm_circuitgen_tests) to a finished job, so they get the same checks,
reviews and price list: Claude Opus 5.5 with tscircuit and Claude Fable 5.2 with KiCad. It is optional, and leaves the
job's own trials alone.

```powershell
uv run benchmarks/circuitgen/scoring/add_earlier.py jobs/<name>
```

Run it before `review_design.py` and `board_facts.py`. The report marks these boards †, and the graphs show them hollow.

- **They ran under different conditions:** a person was present, the brief named the tool and was shorter, and the agent
  and effort setting differed. Compare them loosely.
- **Time and cost** are copied from that repository's README, not measured here (`earlier/boards.json`).
- **The tscircuit board is the original design,** commit `479aeb3`, because that is what the $59.32 paid for. The one
  there now was improved afterwards, in response to review comments.
- **The netlists were made for this benchmark,** as those runs weren't asked for one. Fable's comes from its KiCad board
  file. The tscircuit one comes from rebuilding the circuit with its pinned version, with routing off. Both match the
  published Gerbers: every pad is on copper, with no open or shorted nets.

## Limits

- The netlist comes from the agent, so a part whose footprint has the wrong pin numbers can go unnoticed.
- Each model runs in a different agent, so results are for the pair, not the model alone.
- The published results have one run per combination, which shows what can happen but isn't a reliable ranking.
  `bench.yaml` now runs each model three times with its own choice of tools, for a mean and spread, and once with tscircuit.
  [RERUN.md](RERUN.md) has the plan, cost and commands.
- The reviewer is a Claude model and so is one of the contestants. Check its evidence before relying
  on small differences.
- The sandbox has internet access and the earlier designs are online. The brief forbids using them, but
  nothing enforces it: search the trajectories for `llm_circuitgen_tests` before trusting a result.
- A run stopped by a subscription's usage limit says nothing about the model. Run it again.
