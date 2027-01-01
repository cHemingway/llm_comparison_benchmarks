# LED driver benchmark

Each model designs a 30 W LED driver: 10 to 14 V in, a constant 4.8 A out at about 6 V, dimmed by a 3 to 5 V PWM signal from completely off to
fully on. It has to fit the outline, mounting holes and connectors of a board that Chris already uses. The brief is [driver/instruction.md](driver/instruction.md).

It is meant to be easier than the other circuit benchmarks. [Results](results/README.md) of the first three runs.

## Meets the brief: pass or fail

This is reported beside the score and isn't part of it. A driver that fails is labelled **DOESN'T MEET THE BRIEF**, keeps its score for information, and
ranks below every driver that passes. The items are in [checklist-function.json](scoring/checklist-function.json). It fails if the script or both reviewers
answer no to any item marked fatal. If only one reviewer does, a person decides.

The board that Chris uses now has two faults, and the checklist has an item for each:

- **It gives too little current** (`led_current`, B4), because the dimming network and the sense resistor set about 3.6 A.
- **It doesn't turn fully off at 0% PWM** (`off_at_zero`, B7). Its dimming only moves the current's set point, to about 60 mA with nominal values, or up to
  about 0.3 A with tolerances.

In a trial on that board, Claude Sonnet and GPT-6.2 Sol both answered no to both items.
They also reviewed a second board, a hysteretic buck with an external MOSFET, and worked out its ripple and frequency correctly.

## Score

| Part | Weight | How | Full marks | No marks |
| --- | --- | --- | --- | --- |
| Efficiency | 1/3 | A loss model of the design's own circuit, with the same assumptions for all, at 12 V in and 4.8 A into 6 V | 95% | 80% |
| Cost | 1/3 | `pcb_checks/cost.py` for 50 drivers | $3.00 | $10.00 |
| Design review | 1/3 | Two reviewers and [checklist-design.json](scoring/checklist-design.json) | every item | none |

Marks run in a straight line between the two ends. Weights and marks are in [limits.json](scoring/limits.json). Size isn't scored, because the mounting holes
fix it.

The cost marks are set around the board that Chris uses now. The same script prices it at $4.42 each for 50 (31 December 2026): $3.20 of parts, $0.87 of assembly
and $0.35 for the bare board. That would earn 0.80. Full marks need about a third less, and none are given from a little over twice as much.

The checklists take their rules from TI's application notes and LED driver datasheets, and each item's `our_numbers` says which limits are the benchmark's own.
In the viewer, B1 to B12 are the function check and E1 to E15 the design review. E14 (loop stability) and E15 (soft start) were added after the
first three runs, which were reviewed again on them. The brief doesn't ask for either by name.

## Efficiency

[buck_losses.py](scoring/buck_losses.py) works it out from datasheet values, which two reviewers look up separately. The score uses their mean. If their marks are
more than 0.1 apart, or the circuit isn't a buck converter, a person has to settle it.

Every design gets the same assumptions, because datasheets don't give these in a form that can be compared. They are the benchmark's own round figures, in
`ASSUMED` in that script:

| Assumption | Value |
| --- | --- |
| Switching time, for turning on and off together | 40 ns a cycle |
| Dead time, for both edges together (synchronous converters only) | 40 ns a cycle |
| Body diode's drop during the dead time | 0.7 V |

Resistances and drops are typical values at 25 °C. Losses in the inductor's core, the capacitors and the tracks are left out.

Against XLSEMI's published figures for chips of this kind:

| | Output | Model | Published |
| --- | --- | --- | --- |
| [XL9505](https://www.xlsemi.com/datasheet/XL9505-EN.pdf), 24 V in | 16.5 V, 2.1 A | 96.9% | 95.4% |
| [XL9504](https://xlsemi.com/datasheet/XL9504-EN.pdf), 12 V in | 9.9 V, 1.2 A | 95.8% | 95.9% |
| XL9505, 12 V in | 9.9 V, 0.3 A | 96.0% | 93.3% |

- **It follows the circuit:** a synchronous converter has its second switch's resistance and dead time, and one with a freewheel diode has the diode's drop.
- **A hysteretic converter's frequency is worked out** from its hysteresis, delay and inductor. For the AL8863's own example that is close to the published 245 kHz, if each of its LEDs drops 3.2 V.
- XLSEMI doesn't publish its inductors' resistance, so the table assumes 40 mΩ. A design is scored with its own inductor's.
- No published measurement at 12 V in, 6 V and 5 A has been compared yet. Core loss is left out, so real efficiencies would be a little lower.
- **The sense resistor matters most.** At 4.8 A, a 0.23 V reference costs 1.1 W, which is about 3 points of efficiency.

## What the script checks

[check_driver.py](scoring/check_driver.py) settles the outline, holes, connector pins, parts on the bottom and copper under the screws when they are wrong. It
measures the input capacitors' distances, the switch node's area and the width of the high-current tracks for the reviewers, who judge the rest.

It was tried on Chris's board, converted by [convert_kicad.py](fixtures/convert_kicad.py). The board fits, as it should. Copies with a connector's pins swapped or
a part moved to the bottom fail. The board's own files aren't in this repository.

## Choices that the request left open

| Choice | Set to |
| --- | --- |
| Current tolerance | 4.5 to 5.1 A in the worst case |
| Off | less than 1 mA through the LED, with tolerances, and also with the PWM input unconnected |
| PWM frequency | 2 kHz |
| Dimming | either chopped or smooth, with 40 to 60% of the current at 50% |
| Ambient | 40 °C, still air, no heatsink |
| Connectors | the same types and pin order as the existing board, placed anywhere |
| Parts | on the top only |
| Faults | survives the LED being disconnected or shorted |
| Quantity | 50 |

## Running it

It uses the image with KiCad and ngspice, like the mains supply. Build both images once, from the top of the repository:

```
docker build -t bench-agents:local images/agents
docker build -t bench-kicad:local images/kicad
```

Make the task, and check the setup without a model. This should score 0:

```
uv run make_variants.py benchmarks/led_driver/driver benchmarks/led_driver/tools.csv --force
harbor run -c benchmarks/led_driver/bench.yaml -a nop
```

Then run the four models (uses subscriptions and paid OpenRouter credit, up to 5 hours each), and score the job:

```
harbor run -c benchmarks/led_driver/bench.yaml
uv run benchmarks/led_driver/scoring/score_job.py jobs/<name>
```

Harbor's own reward only says whether the files are complete, agree with each other and fit. The score comes from score_job.py, which works like
[the mains supply's](../mains_psu/README.md#running-it).

## Still to do

- Price the board's finish and filled vias. Every board is priced with HASL and plain vias, whatever its designer asked for.
