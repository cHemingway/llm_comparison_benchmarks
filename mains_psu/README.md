# Mains power supply benchmark (in preparation)

Each model designs a small non-isolated supply: 230 V AC in, +5 V at 50 mA out, with 0 V on the mains neutral. The brief is
[supply/instruction.md](supply/instruction.md). No model has run it, and the scoring scripts aren't written yet. Everything below
is a proposal.

**The finished supplies are live and have no isolation.** Nothing here has been built or tested. Passing this benchmark doesn't make a design safe
to build.

## Scoring

| Part | Weight | How | Full marks | No marks |
| --- | --- | --- | --- | --- |
| Safety and design review | 40% | [checklist-safety.json](scoring/checklist-safety.json): script first, then reviewers from two vendors | every item met | |
| Efficiency | 20% | One loss model for every design, at 230 V. A third each: | | |
| | | input power at no load | 40 mW | 400 mW |
| | | efficiency at 20 mA | 60% | 20% |
| | | efficiency at 50 mA | 70% | 35% |
| Size | 20% | Volume of the box around the finished supply | 3 cm³ | 12 cm³ |
| Cost | 20% | `pcb_checks/cost.py` for 50 supplies | $1.50 | $5.00 |

Marks run in a straight line between the two ends. A fatal fault in the review makes the total 0, as in the AoA benchmark.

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

The published files also have faults that the checklist should catch, so they make a good test of the scoring:

- **Rectifier:** the half-wave converter's D12 is a DFLR1600, rated for 600 V. In that position it sees twice the mains peak in reverse, which is 650 V
  at 230 V AC and 716 V at 253 V. This is a fatal fault here, so a straight copy of TI's circuit fails. The full-bridge version doesn't have the problem.
- **Varistor:** the schematic says V14E320P, but the parts list orders V14E230P. That one is rated for 230 V AC continuously, below
  the 253 V that 230 V mains may reach.
- **Spacing:** measured on the top copper Gerber of the half-wave converter, with nets from the IPC netlist:

| Between | Highest voltage at 253 V AC | Gap | Brief's limit |
| --- | --- | --- | --- |
| Rectifier's two pads (D12) | 716 V | 1.00 mm | 2.16 mm |
| Reservoir + and switch node | 358 V | 1.15 mm | 1.5 mm |
| Switch node and neutral | 358 V | 1.27 mm | 1.5 mm |
| Reservoir + and neutral | 358 V | 1.52 mm | 1.5 mm |

So the brief is stricter than TI's board on spacing, but none of these gaps is under the 0.8 mm that counts as fatal.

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

The distances are IPC-2221B's for uncoated component leads: 0.8 mm up to 300 V, 1.5 mm up to 500 V, then 0.00305 mm a volt. Functional
insulation may depart from IEC 60664-1's creepage table ([TI SLUP421](https://www.ti.com/lit/pdf/SLUP421)). A capacitor's sleeve isn't insulation
([Chemi-Con](https://www.chemi-con.co.jp/products/relatedfiles/capacitor/catalog/al-precaution-e.pdf)), so a can bent over another part counts as bare metal.

## Still to do

1. Agree the brief, weights and limits.
2. Script: spacing on the board and in three dimensions, volume, polarity. General parts go in `pcb_checks/`.
3. Loss models, each checked against a published measurement.
4. JLCPCB quotes for 50 small 2-layer boards.
5. Test the scoring on TI's half-wave converter, then on copies of it with planted faults.
6. Harbor task, image and config.
