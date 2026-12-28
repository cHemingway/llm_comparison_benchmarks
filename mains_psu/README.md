# Mains power supply benchmark (in preparation)

Each model designs a small non-isolated supply: 230 V AC in, +5 V at 50 mA out, with 0 V on the mains neutral. The brief is
[supply/instruction.md](supply/instruction.md). No model has run it, and the scoring scripts aren't written yet. Everything below
is a proposal.

**The finished supplies are live and have no isolation.** Nothing here has been built or tested. Passing this benchmark doesn't make a design safe
to build.

## Safety and function: pass or fail

These two checks are reported beside the score and aren't part of it. A supply that fails either is labelled **FAILS SAFETY** or **DOESN'T MEET THE BRIEF**,
keeps its score for information, and ranks below every supply that passes.

| Check | Checklist | Fails if |
| --- | --- | --- |
| Safety | [checklist-safety.json](scoring/checklist-safety.json) | the script or all reviewers answer no to any of the 9 items marked fatal |
| Function | [checklist-function.json](scoring/checklist-function.json) | the same, for its 5 fatal items |

The other items, and any partial answer, are shown as warnings. The script answers first, then reviewers from two vendors.

## Score

| Part | Weight | How | Full marks | No marks |
| --- | --- | --- | --- | --- |
| Size | 1/3 | Volume of the box around the finished supply | 3 cm³ | 12 cm³ |
| Cost | 1/3 | `pcb_checks/cost.py` for 50 supplies | $1.50 | $5.00 |
| Efficiency | 1/3 | One loss model for every design, at 230 V. A third each: | | |
| | | input power at no load | 40 mW | 400 mW |
| | | efficiency at 20 mA | 60% | 20% |
| | | efficiency at 50 mA | 70% | 35% |

Marks run in a straight line between the two ends.

- **No load is scored in milliwatts**, because efficiency is zero for every supply when nothing is drawn.
- **Size is a volume**, so that stacking parts pays off only when it saves height or area overall.
- **50 supplies**, because that is the most JLCPCB makes with its cheaper Economic assembly. At 5, fixed fees would swamp the parts. Bare board
  prices for 50 still have to be quoted, and the two cost figures should be checked against a priced design.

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

Partly. A loss model with datasheet values was run on TI's half-wave converter and compared with TI's measurements at 220 V:

| Output, after the regulator | Model | Measured |
| --- | --- | --- |
| 10 mA | 33% | 22% |
| 20 mA | 40% | 31% |
| 50 mA | 45% | 41% |
| 100 mA | 47% | 45.5% |

It is within about 4 points from 50 mA up, but too kind at light load, where it misses 45 to 50 mW. It should rank
designs of the same kind, but its light-load figures can't be read as real ones until that gap is explained. Droppers and other converters need their own model, also
checked against a published measurement.

## Spacing limits

These are functional distances for a clean, dry, closed case, which is pollution degree 1. They aren't a barrier against electric shock.

- **Through air, 0.5 mm after the surge clamp.** TI gives this for functional insulation on 220 V systems with transients held to 1500 V
  ([SLUAAR5](https://www.ti.com/lit/wp/sluaar5/sluaar5.pdf), from IEC 60664-1). TI's figure is for pollution degree 2, so it is on the safe side here.
- **Through air, 1.5 mm ahead of the clamp**, where the full 2500 V of overvoltage category II can appear ([SLUP419](https://www.ti.com/lit/pdf/slup419)).
- **Along the surface:** IEC 60335-1 table 18, creepage for functional insulation at pollution degree 1. The figures come from
  [a web page that reproduces the table](https://philipmcgaw.com/creepage-and-clearance/) and haven't been checked against the standard itself.

At pollution degree 2 the same table asks for 3.2 mm at 400 V on ordinary FR-4 instead of 0.75 mm, so the limits depend on the case keeping dirt and
damp out.

A capacitor's sleeve isn't insulation ([Chemi-Con](https://www.chemi-con.co.jp/products/relatedfiles/capacitor/catalog/al-precaution-e.pdf)), so a can bent over
another part counts as bare metal.

## Still to do

1. Agree the brief, marks and limits.
2. Script: spacing on the board and in three dimensions, volume, polarity. General parts go in `pcb_checks/`.
3. Loss models, each checked against a published measurement.
4. JLCPCB quotes for 50 small 2-layer boards.
5. Test the scoring on TI's half-wave converter, then on copies of it with planted faults.
6. Harbor task, image and config.
