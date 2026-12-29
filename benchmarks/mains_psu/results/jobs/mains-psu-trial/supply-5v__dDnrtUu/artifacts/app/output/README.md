# 230 V AC to 5 V / 50 mA supply (non-isolated)

**Nothing has been built or measured. All figures are calculated or simulated.**

**Danger:** every node, including +5V and 0V, is connected to the mains. The closed plastic case is the only shock protection.

| | |
|---|---|
| Finished size | 18.97 × 14.89 × 3.6 mm (0.8 mm board, 2.8 mm tallest part) = 1017 mm³ |
| Output, worst case | 4.58 to 5.44 V over 207-253 V, 0-50 mA and tolerances; ripple at most 112 mV |
| Input power at 230 V, no load | 23 mW |
| Efficiency at 230 V | 58 % at 20 mA, 62 % at 50 mA (54 % and 61 % if the IC uses smaller, faster pulses) |
| Cost at 50 off | about $1.90 each: $0.94 parts (JLCPCB prices read 2026-12-29), about $1 board and assembly (my estimate; get a quote) |

## How it works

`L - F1 - R1 - (D5 to N) - D1 - C1 - R2 - C2..C4 - U1 - L1 - +5V`

- **F1** opens on a hard short. **R1** (470 Ω, pulse rated) limits surge and inrush current. **D5** clamps the line behind R1 in both polarities, so everything after it stays well below 1500 V.
- **D1** rectifies one half cycle. That lets N connect straight to 0V.
- **C1, R2, C2-C4** are both the reservoir and the emission filter.
- **U1** (BP2525AHL, 650 V switch inside) is a high-side buck converter: its ground pin rides on the switch node. D2 is the freewheel diode.
- **D3, D4, C5** feed U1 from the output and also tell it the output voltage.
- **R4** is the minimum load. **D6** clamps the output if U1 fails.

## Main choices

- **Ceramic reservoir, no electrolytic.** Keeps the height at 2.8 mm. The bus falls to about 200 V each cycle, which the converter tolerates easily.
- **470 Ω in the line.** Allows a small TVS in place of a varistor and costs only 9 mW at full load.
- **C5 = 470 nF, C6/C7 = 100 µF.** My model showed that a larger C5 gives several hundred mV of ripple and a smaller one raises the no-load voltage. Do not change these without re-checking.
- **All parts on top, no hand-formed or stacked parts.** One assembly side and nothing below the board.

## Ordering

1. PCB: `gerbers.zip`, 2 layers, **0.8 mm**, 1 oz.
2. Assembly: top side, `bom.csv` and `cpl.csv`.
3. **Check every rotation in JLCPCB's preview**, above all U1, D1, D2, D3, D4 and D6. The file uses KiCad's rotation convention and JLCPCB's part library may differ. Page 4 of `pcb.pdf` shows the bar on the cathode side and the mark at U1 pin 1.
4. Stock on 2026-12-29 is lowest for L1 (892), D5 (1401) and R1 (1784); 50 boards need 50 of each.

## Wiring

Solder wires into the 1.1 mm holes, labelled on the underside: **L**, **N**, **+5V**, **0V**. N and 0V are the same net. Trim the wires flush with the underside: each 1 mm of protrusion adds 1 mm to the height. Keep any bare wire at L at least 1.5 mm from everything else.

## What has been checked

- KiCad: 0 rule violations, 0 unconnected items, 0 schematic/board differences.
- A separate script measured every net pair in 3D, including part terminals: 0 violations of your spacing rules. The tightest ones: L to other nets 1.52 mm (1.5 needed), across the rectifier 0.90 mm (0.85), neutral to the 358 V nets 0.68 mm (0.66), clamped line to neutral 0.53 mm (0.5).

## Still to test, most important first

1. **Surge**, 1 kV both polarities. R1 sees up to about 930 V against roughly 1 kV on its pulse chart, and in the most pessimistic TVS model U1 has only 8 V left of its 650 V.
2. **Single faults:** short C2, short D5, short U1 drain to source, open D2. In the first and third the current is about 3 times the fuse rating, so F1 takes about 0.4 s by its curve while R1 dissipates about 45 W. Confirm there is no flame.
3. **No-load voltage and ripple.** These depend on how U1 reduces its pulse size at light load, which the datasheet mentions but does not quantify. If it did not reduce it, no-load voltage could reach 5.7 V with all tolerances high.
4. **Conducted emissions.** Modelled margin is 14 dB with typical parts and 7 dB in the worst corner, up to 8 MHz.
5. **Temperature in the real case.** C6 and C7 are rated 85 °C; the pessimistic estimate is 82 °C at 50 °C ambient.
6. F1 is rated 250 V; the highest mains voltage is 253 V. This is common practice for 230 V equipment, but confirm it is acceptable to your approver.

## Files

These deliverables are in `/app/output`, with a copy in `/app/design/output`. KiCad project: `/app/design/kicad`. Models: `/app/design/sim`. Layout, export and checking scripts: `/app/design/layout` and `/app/design/tools`.
