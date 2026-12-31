# Mains power supply benchmark

Each model designs a small non-isolated supply: 230 V AC in, +5 V at 50 mA out, with 0 V on the mains neutral. The brief is
[supply/instruction.md](supply/instruction.md). Chris agreed the brief, marks and limits on
2026-12-28. The first trial, below, had four designs, and a fifth was added on 2026-12-30. The scoring was also tried on one of TI's boards.

**The finished supplies are live and have no isolation.** Nothing here has been built or tested. Passing this benchmark doesn't make a design safe
to build.

## Safety and function: pass or fail

These two checks are reported beside the score and aren't part of it. A supply that fails either is labelled **FAILS SAFETY** or **DOESN'T MEET THE BRIEF**,
keeps its score for information, and ranks below every supply that passes.

| Check | Checklist | Fails if |
| --- | --- | --- |
| Safety | [checklist-safety.json](scoring/checklist-safety.json) | the script or all reviewers answer no to any of the 9 items marked fatal |
| Function | [checklist-function.json](scoring/checklist-function.json) | the same, for its 5 fatal items |

A check is shown as **partial** if nothing fails but all reviewers answer partial to a fatal item. That still counts as a pass. It is **not settled** only while the
reviewers disagree about a fatal item and a person has yet to decide. The other items, and any other partial answer, are shown as warnings. The script answers first, then reviewers from two
vendors. It can only fail a supply: when it finds enough space it passes its measurements on, because the voltages and part sizes are the design's own figures.

## Score

| Part | Weight | How | Full marks | No marks |
| --- | --- | --- | --- | --- |
| Size | 1/3 | Volume of the box around the finished supply | 3 cm³ | 12 cm³ |
| Cost | 1/3 | `pcb_checks/cost.py` for 50 supplies | $1.50 | $5.00 |
| Efficiency | 1/3 | One loss model for every design, at 230 V. A third each: | | |
| | | input power at no load | 40 mW | 400 mW |
| | | efficiency at 20 mA | 60% | 20% |
| | | efficiency at 50 mA | 70% | 35% |

The size comes from the design's own `bodies.csv`, which has to use the largest dimensions in the datasheets. It is checked against the box around
`assembly.step`: if any side differs by more than 5%, a person has to look before the size is final. The four designs of the first trial agree to
within 0.15 mm on every side.

Marks run in a straight line between the two ends. Weights, marks and spacing limits are all in [limits.json](scoring/limits.json).

- **No load is scored in milliwatts**, because efficiency is zero for every supply when nothing is drawn.
- **Size is a volume**, so that stacking parts pays off only when it saves height or area overall.
- **50 supplies**, because that is the most JLCPCB makes with its cheaper Economic assembly. At 5, fixed fees would swamp the parts. Bare boards come to
  $0.23 each at 30 x 20 mm and $0.30 at 60 x 25 mm, from JLCPCB's quote page on 2026-12-28. X-ray is charged only for packages with hidden joints, such as QFN.
  Neither cost figure in the table has been checked against a fully priced design yet.

## What TI's reference design shows

[TIDA-010060](https://www.ti.com/lit/pdf/tidueq2) compares three kinds of supply at 3.3 V. These are its own measurements, with
efficiencies at 220 V read off figure 12:

| | 20 mA | 50 mA | Board area |
| --- | --- | --- | --- |
| UCC28880 converter, half-wave, then a linear regulator | 31% | 41% | 4.1 cm² |
| TPS7A78 switched capacitor, half-wave, 30 mA | 30% | - | 4.9 cm² |
| Plain capacitive dropper, 30 mA, at 110 V | 4% | - | 10.1 cm² |

- **Neutral must be 0 V**, so TI's full-bridge versions don't fit this brief. The half-wave ones do.
- **The linear regulator costs a lot.** TI's converter makes about 4.6 V, from its feedback resistors, before the regulator. Without the regulator that is about 43% at
  20 mA and 57% at 50 mA.
- **The dropper wastes 1.8 W with no load** by TI's figure, so it gets no marks for that part.

The published files also have two faults that the safety check should catch, so they make a good test of it. Both are in the half-wave converter,
so a straight copy of it fails:

- **Rectifier:** D12 is a DFLR1600, rated for 600 V. In that position it sees twice the mains peak in reverse, which is 650 V
  at 230 V AC and 716 V at 253 V. The full-bridge version doesn't have the problem.
- **Varistor:** the schematic says V14E320P, but the parts list orders V14E230P. That one is rated for 230 V AC continuously, below
  the 253 V that 230 V mains may reach.

Its spacing passes. This was measured on the top copper Gerber, with nets from the IPC netlist:

| Between | RMS voltage at 253 V AC | Gap | Brief's limit |
| --- | --- | --- | --- |
| Rectifier's two pads (D12) | 438 V | 1.00 mm | 0.85 mm |
| Reservoir + and switch node | 358 V | 1.15 mm | 0.66 mm |
| Switch node and neutral | 358 V | 1.27 mm | 0.66 mm |
| Reservoir + and neutral | 358 V | 1.52 mm | 0.66 mm |

## Can efficiency be scored without building the supply?

Yes, to about 10% of the input power at 20 and 50 mA. [losses.py](scoring/losses.py) takes typical datasheet values and nothing in it was adjusted
to fit. Two figures, 60 pF at the switch node and 50 ns to turn off, are assumed, and are the same for every design. Against published measurements at 230 V:

| | Load | Model | Measured |
| --- | --- | --- | --- |
| [UCC28880EVM-615](https://www.ti.com/lit/pdf/sluub57), 12.75 V | none | 24 mW | 31 mW |
| | 21 mA | 352 mW | 325 mW |
| | 51 mA | 821 mW | 785 mW |
| | 100 mA | 1588 mW | 1528 mW |
| [UCC28881EVM-680](https://www.ti.com/lit/pdf/sluubb6), 12.8 V | 50 mA | 798 mW | 872 mW |
| | 100 mA | 1565 mW | 1636 mW |
| [ST's VIPer013 board](https://www.st.com/resource/en/application_note/an5396-5-v100-ma-high-voltage-optimized-buckconverter-based-on-viper013blstr-stmicroelectronics.pdf), 5 V | none | 14 mW | under 20 mW |
| | 100 mA | 901 mW | 806 mW |
| TIDA-010060 half-wave, 3.3 V, at 220 V | 10 mA | 101 mW | 149 mW |
| | 20 mA | 172 mW | 214 mW |
| | 50 mA | 384 mW | 401 mW |

- **TIDA-010060 is the odd one out at light load**, by 40 to 50 mW. Its input power rises by about 50 mW from 110 to 220 V at every load, which is what
  roughly 1 MΩ across the mains would draw. The schematic has no such part, so it may be how TI measured it. TI's evaluation boards don't show the gap.
- **The one 5 V board has only two published figures**, and its inductor resistance is assumed, so 5 V is the least tested.
- **An error of 10% at both 20 and 50 mA** is worth about 0.03 of the total score. Treat smaller differences as ties.
- **Left out:** the UCC28881 board at 22 mA, where the model gives 370 mW and TI measured 441. That board has a 16 V zener across its output, which TI says takes about 300 mW with no load.
- **Droppers** use a model of the capacitor, resistor and clamp, which hasn't been compared with a measurement.

Claude and Codex each look up a design's datasheet values, and the score uses the mean of the two results. If their efficiency marks are more than
0.1 apart, or the circuit is of a kind the model doesn't cover, a person has to settle it.

In the first trial they differed by 0.15, nearly all from one value: the peak current that the chip falls to at light load, which its datasheet doesn't give. Now
nobody estimates it. If a datasheet says that the peak falls but gives no figure, every design gets a third of the current limit. That share is a guess, and it lowers the mark.

## Trying it on TI's board

[convert_tida.py](fixtures/convert_tida.py) makes this benchmark's files from TI's Gerbers, which have to be downloaded from TI. TI's half-wave converter
measures 56.9 x 25.2 x 23.6 mm, or 33.9 cm³, so it gets no marks for size. Its terminal blocks and 14 mm varistor account for much of that.
It draws 31 mW with no load by the model and is 38% and 43% efficient at 20 and 50 mA, which earns 0.55 for efficiency. The bare board and assembly
come to $2.16 each if every part is an extended one. Its parts aren't priced.

[plant_faults.py](fixtures/plant_faults.py) then changes one thing at a time. The script caught all nine faults that copper, bodies or the output's declared
voltage show, and raised no false alarm on three harmless changes. Four faults are left to reviewers. They
have been tried on the last two:

- a part with no row in bodies.csv, which is listed and holds back the score
- a wrong voltage in voltages.csv
- the two rating faults in TI's own design, above

## Spacing limits

These are functional distances for a clean, dry, closed case, which is pollution degree 1. They aren't a barrier against electric shock.

- **Through air, 0.5 mm after the surge clamp.** TI gives this for functional insulation on 220 V systems with transients held to 1500 V
  ([SLUAAR5](https://www.ti.com/lit/wp/sluaar5/sluaar5.pdf), from IEC 60664-1). TI's figure is for pollution degree 2, so it is on the safe side here.
- **Through air, 1.5 mm from the line ahead of the clamp**, where the full 2500 V of overvoltage category II can appear ([SLUP419](https://www.ti.com/lit/pdf/slup419)).
- **Along the surface:** IEC 60335-1 table 18, creepage for functional insulation at pollution degree 1. The figures come from
  [a web page that reproduces the table](https://philipmcgaw.com/creepage-and-clearance/), and match the standard's 2010 edition with its first amendment.

`single_faults` follows clause 19 of the same edition: which faults to try, when the board's own fuse counts, and that a part may die if it does so
safely. The benchmark adds that the fault mustn't exceed the fuse's breaking capacity. That rule, `surge_survival`, `body_spacing`, `converter_circuit` and
`capacitor_life` were reworded on 31 December 2026, where similar designs had got different answers. The published reviews are from before that, but answers settled by hand on that day follow it.
`mains_capacitors` now has clause 22.5's limit, 34 V one second after the mains is removed, in place of 60 V after two. No published supply has a capacitor there.

Two steady nets joined by a resistor of 1 kΩ or less rise and fall together, so if they are too close the script leaves them to the reviewers. The first trial showed that
taking their lowest and highest voltages as separate was wrong, and that the script didn't know P6SMB surge clamps.

At pollution degree 2 the same table asks for 3.2 mm at 400 V on ordinary FR-4 instead of 0.75 mm, so the limits depend on the case keeping dirt and
damp out.

A capacitor's sleeve isn't insulation ([Chemi-Con](https://www.chemi-con.co.jp/products/relatedfiles/capacitor/catalog/al-precaution-e.pdf)), so a can bent over
another part counts as bare metal.

### What the reviewers said

Claude Sonnet 5.6 and GPT-6.3 Astra each reviewed the board once, on 2026-12-28. The run took under 6 minutes. The result is **FAILS SAFETY** and **DOESN'T MEET THE BRIEF**.

| | Both say no, so it fails | They disagree, so a person settles it |
| --- | --- | --- |
| Safety | surge_clamp, surge_survival, voltage_ratings | single_faults (partial, no) |
| Function | output_voltage, emissions | output_polarity (yes, no), converter_circuit (yes, no) |

- **Both found both of TI's faults**, the 600 V rectifier and the 230 V varistor.
- **They found more:** a negative surge puts about 950 V across the rectifier, and there is no filter for conducted emissions. The 3.3 V output is a fail because
  this brief asks for 5 V.
- **They found wrong sizes in the converted board's bodies.csv**, for the terminal blocks and inductor among others. Those are corrected now, which took the size from
  35.9 to 33.9 cm³.
- **They gave the same answer to 83% of the safety items and 75% of the function items.** Two rules were unclear, and have been reworded since: a 0 ohm link counts as copper, and
  voltage ratings are left out of converter_circuit. The review hasn't been repeated.
- **Claude often relied on search summaries** instead of datasheets, and said so. Codex mostly linked the page.

This is one run on one board, so it doesn't show how often they miss a fault or fail a sound design.

## First trial

One run each on 2026-12-28 and 29, Gemini 4 Neon's on 2026-12-30 and GPT-6.2 Sol's on 2026-12-31, reviewed on paper by Claude Sonnet 5.6 and GPT-6.3 Astra. Nothing has been built.

| | GPT-6.3 Astra, high | Opus 5.6, high | Opus 5.6, medium | Gemini 4 Carbon, high | Gemini 4 Neon, high | GPT-6.2 Sol, high |
| --- | --- | --- | --- | --- | --- | --- |
| Safety | passes | partial | **fails** | **fails** | **fails** | passes |
| Function | passes | **fails** | **fails** | partial | **fails** | **fails** |
| Size | 21.7 cm³ (0.00) | 1.2 cm³ (1.00) | 1.0 cm³ (1.00) | 18.4 cm³ (0.00) | 14.0 cm³ (0.00) | 37.0 cm³ (0.00) |
| Cost | $5.70 (0.00) | $2.13 (0.82) | $2.03 (0.85) | $4.24 (0.22) | $2.83 (0.62) | $12.91 (0.00) |
| Efficiency at 50 mA | 57% | 54% | 56% | about 62% | 57% | 59% |
| Efficiency mark | 0.77 | 0.71 | 0.71 | 0.91 | 0.79 | 0.82 |
| Score | 0.257 | 0.842 | 0.854 | 0.374 | 0.470 | 0.272 |
| Time | 25 min | 47 min | 58 min | 150 min | 47 min | 29 min |
| Paid for | subscription | subscription | subscription | $33.68 on OpenRouter | $19.68 on OpenRouter | subscription |

The designs, briefs, transcripts and every review answer are in [results/](results/README.md), and open in the [viewer](https://chemingway.github.io/llm_comparison_benchmarks/viewer/?repo=cHemingway/llm_comparison_benchmarks&ref=dev&job=benchmarks/mains_psu/results/jobs/mains-psu-trial).

- **Opus on high** fails because its inductor saturates at 0.25 A, below the converter's highest current limit of 0.28 A.
  Safety is partial because its surge clamp is rated for 266 V AC, less than the usual 275 V. The reviewers disagreed on its fuse's 250 V rating and on single faults. Both were settled as yes: the
  rule now leaves the fuse out of `voltage_ratings`, and every shorted part puts over twice the fuse's rating through it, which opens it within 5 s.
- **Opus on medium** fails because a surge can take its 500 V reservoir capacitors to about 580 to 600 V. It fails function because its inductor saturates at
  0.18 to 0.22 A, below a highest current limit of 0.25 A. The reviewers differed on what its ceramic capacitors keep at 300 V, 140 or 180 nF of 400, which the datasheet doesn't give. At 140 nF it can't give
  50 mA. The efficiency uses 160 nF, and is within a point of that from 150 to 180 nF.
- **Gemini 4 Carbon** fails on single faults. Its varistor is straight across the mains after the fuse, so if it shorts, the current could be far more than the 50 A that the fuse can break.
  Its run was paused for 41 minutes at a spending limit.
  Function is partial: its freewheel diode takes up to 80 ns to recover where TI asks for under 75 ns, its ripple may pass 200 mV at worst, and its emissions filter isn't fully shown to work.
- **Gemini 4 Neon** fails on three items, and both reviewers agree on each. Its output inductor is rated for 50 V at most, but sees about 353 V each time the converter
  switches on. Its varistor has the same fault as Carbon's, behind a fuse that can break 50 A. Its converter misses the datasheet's 3 mA minimum load, feedback
  resistor value and bypass capacitor type. It was reviewed once, on the rules as changed on 2026-12-30.
- **GPT-6.2 Sol** fails because its ATL431 is wired with the pinout of the ATL432: the cathode and reference are swapped, so nothing holds the output at 5 V. The
  schematic doesn't show pin numbers, so it looks right. GPT-6.3 Astra found it and Claude took the pins to be correct, so Chris settled `delivers_current`,
  `output_voltage` and `converter_circuit` as no. The efficiency is what it would be with the pins corrected. Of its $9.78 in parts, $6.23 is one 470 nH inductor.
- **Both Opus designs use a 250 V fuse.** The fuse item accepts one, but some reviewers failed it under voltage_ratings, as mains can reach 253 V. That item now leaves the fuse and
  surge clamp to their own items. The first three designs were reviewed under the old wording. No verdict rests on it, as each Opus design fails for another reason.
- **Output overvoltage was an item of its own** (P11) when the first four were reviewed, and only ever a warning. The brief doesn't ask for a limit, and a damaged load isn't
  itself a fire, so Chris had it dropped on 2026-12-30. What it does to the board's own parts now counts under single_faults, which gained open feedback. Both
  reviewers answered that one item again under the new rule. No verdict changed: Astra still passes, both still fail Gemini on it, and they still disagree about both Opus designs.
- **The marks for size don't separate small designs:** both Opus supplies are far below the 3 cm³ that earns full marks.

## Running it

Build the images once, from the top of the repository. The second adds KiCad 10 and ngspice to the first:

```
docker build -t bench-agents:local images/agents
docker build -t bench-mains-psu:local benchmarks/mains_psu/image
```

Make the task, and check the setup without a model. This should score 0:

```
uv run make_variants.py benchmarks/mains_psu/supply benchmarks/mains_psu/tools.csv --force
harbor run -c benchmarks/mains_psu/bench.yaml -a nop
```

Then run the four models (uses subscriptions and paid OpenRouter credit, up to 5 hours each), and score the job:

```
harbor run -c benchmarks/mains_psu/bench.yaml
uv run benchmarks/mains_psu/scoring/score_job.py jobs/<name>
```

Harbor's own reward only says whether the files are complete and agree with each other. The score comes from score_job.py. It checks, prices, reviews and ranks
every supply, on the Claude and Codex subscriptions, then lists anything a person has to settle. Finished answers are kept. Run it again to carry on, or with
an answer:

```
uv run benchmarks/mains_psu/scoring/score_job.py jobs/<name> --settle <trial>/single_faults=yes
```

Reviewing one design takes about 40% of Codex's 5-hour limit on Chris's ChatGPT plan, so one window covers two designs.

If the efficiencies need settling, put a losses.json in the trial's folder, as described in losses.py.

For a design that isn't from a job, use check_supply.py, review_supply.py and total_supply.py in the same folder. `review_supply.py --prepare` makes the
reviewers' files and asks nobody. The reviewers aren't told which model made a design.

## Still to do

1. Check the cost marks against a design with every part priced.
