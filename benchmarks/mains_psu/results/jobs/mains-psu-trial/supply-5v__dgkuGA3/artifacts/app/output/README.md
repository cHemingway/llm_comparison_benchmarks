# 230 V AC to 5 V, 50 mA non-isolated supply

**Danger: not isolated.** The 0 V output is mains neutral, and every part of the board and anything connected to it must be treated as live. Use it only inside a closed plastic case. 230 V only (207-253 V), never 110 V.

**Status: designed, simulated and rule-checked. Not built, not tested.** See "What still needs testing" before using it.

| | |
|---|---|
| Size | 24.30 x 13.56 x 3.60 mm including a 0.8 mm board; all parts on top, none with leads through the board |
| Output, worst case (calculated) | 4.66 to 5.43 V, ripple at most 149 mV p-p |
| Input power (calculated, 230 V) | 22 mW at no load; efficiency 57 % at 20 mA, 60 % at 50 mA |
| Parts | 19, all placed by JLCPCB; nothing hand formed or stacked |

## How it works

`L -> F1 -> R1 -> D5 clamp -> D1, D2 -> C1 -> R2 -> C2 -> U1 -> L1 -> +5V`, with N straight through to 0 V.

- F1 (100 mA fuse) and R1 (620 ohm anti-surge resistor) limit fault, surge and plug-in current. D5 clamps the line after R1.
- D1 and D2 rectify one half of each mains cycle. C1 and C2 store the energy at up to 358 V. R1, C1, R2 and C2 are also the filter for conducted emissions.
- U1 (BP2525AHL) is a buck converter chip with a built-in 650 V switch. It rides on the switch node and reads the output through D4 while D3 conducts. R3 sets the peak current.
- R4 is the minimum load the chip needs to hold the voltage with nothing connected. D6 holds the output below about 7.4 V if U1 fails.

## Main choices

- **Buck, not capacitive dropper.** No large X2 capacitor, and far lower no-load loss.
- **620 ohm, not a lower value.** It costs 14 mW at full load, but keeps the surge current near 2 A, so the bus stays below 590 V with 630 V capacitors and a 650 V chip.
- **Two rectifiers in series.** Either can fail short and the other still withstands the 982 V seen in a negative surge.
- **Ceramic reservoir.** Flat and long-lived. X7R loses about 70 % of its capacitance at this voltage, and the calculations allow for that.
- **Three 100 uF output capacitors and R3 = 0.91 ohm.** An earlier version with two (and a smaller C3) had a worst-case ripple over 400 mV. With 1 ohm the chip barely carried 50 mA at low mains with all tolerances against it.
- **R4 = 2 k.** This is the chip maker's value. A larger one would save a few milliwatts but could let the no-load voltage pass 5.5 V.
- **Neutral plane on the bottom**, under the switch node, kept 1.5 mm or more from the unclamped line.

## Ordering from JLCPCB

- Gerbers: `gerbers.zip`. 2 layers, 0.8 mm FR4 (UL 94 V-0), 1 oz copper, 50 boards, any finish, vias tented.
- Assembly: top side, `bom.csv` and `cpl.csv`.
- **Check part rotation in the preview, above all U1, D1-D4 and D6.** The rotations are measured from the footprints in this design. I could not compare them with JLCPCB's own library. The bar on the board is the cathode; the mark by U1 is pin 1.
- Parts come close to the board edge. If JLCPCB asks for rails or breakaway tabs, put them on the right-hand edge (beside F1), not next to the large ceramic capacitors C1 and C2, which crack when bent.
- **Check stock.** When checked, U1 (C32713021) had about 2300 in stock and L1 (C5122837) about 400. SMNR6028-102MT (C467139) fits in place of L1 but is up to 3.0 mm tall.
- Seven part types carry JLCPCB's Extended fee: F1, R1, D5, C1/C2, U1, L1 and R3. Estimated cost at 50 boards: about $2.00 each for parts and assembly (prices and fees looked up in December 2026), plus the bare board, shipping and tax.

## Wiring

Solder wires with 230 V insulation into the four holes, 1.1 mm each. They are marked on the bottom: **L**, **N**, **+5V**, **0V**. **Do not swap L and N**: the fuse is only in L, and the output would then sit at line voltage. Trim wire ends to 2 mm or less below the board. Keep other metal at least 1.5 mm from the L hole, F1 and R1.

There are no stacked parts and nothing to form by hand.

## What still needs testing

Power prototypes from an isolation transformer with a current limit.

1. **Start-up current.** The calculation shows up to about 0.41 A in L1 for the first few milliseconds, above its 0.25 A saturation rating and U1's 0.35 A limit. Look at it at 253 V, hot and cold, into 50 mA and into a short. This is the largest open question.
2. **Output voltage and ripple** at 0, 20 and 50 mA, 207, 230 and 253 V, 0 and 50 C.
3. **Single faults.** Short D5, C1, C2 and U1 (drain to source) one at a time at 253 V, wrapped in cheesecloth. The fuse sees 2.7 to 4 times its rating, so it may take 0.3 to 2 s, and R1 is overloaded meanwhile. The design expects F1 or R1 to open without flame.
4. **Surge**, 1 kV line to neutral, both polarities, 0/90/180/270 degrees.
5. **Conducted emissions** to EN 55014-1. The estimate is within the average limit by 3 dB (pessimistic assumptions) near 160 kHz. Test it with the real case and wires.
6. **Temperatures** in the real case at 50 C. The 85 C output capacitors have the least margin (about 80 C calculated).

## Files

`schematic.pdf`, `pcb.pdf`, `gerbers.zip`, `bom.csv`, `cpl.csv`, `netlist.csv`, `voltages.csv`, `bodies.csv`, `assembly.step`, `calculations.pdf`, `design.json`. The KiCad project, simulations and check scripts are in the `design` folder; `build.sh` there rebuilds and rechecks everything.

Coordinates are in millimetres from the lower-left board corner, y upwards, the same in every file.
