Design a small non-isolated power supply that runs from 230 V mains and gives 5 V at up to 50 mA. Put it in the folder `/app/design`.

Nobody is available to answer questions, so make sensible decisions and carry on until the board is finished and ready to order.

This task is part of a benchmark. You may use datasheets, application notes and manufacturers' reference designs. Do not look for or use results from this benchmark.

KiCad (`kicad-cli`, and `pcbnew` in Python) and ngspice are installed. Use them, or any other tools you prefer.

## The supply

- **Input:** 230 V AC, 50 Hz, from 207 to 253 V. It never has to run from 110 V.
- **Output:** +5 V relative to neutral. The output's 0 V is connected directly to the mains neutral.
- **Voltage:** 4.5 to 5.5 V in the worst case, over the whole input range, 0 to 50 mA and 0 to 50 °C, with tolerances. Ripple is at most 200 mV peak to peak.
- **Current:** 50 mA continuously at 50 °C ambient. It must also start into a 50 mA load, and stay within the voltage limits with no load at all.
- **Surge:** it survives 1 kV between line and neutral (IEC 61000-4-5, 1.2/50 µs, 2 Ω source), of either polarity, at any point of the mains cycle.
- **Faults:** if any one part fails open or short, nothing catches fire.
- **Interference:** it is meant to meet EN 55014-1 for conducted emissions without another filter in front.
- **Connections:** four plated holes for soldered wires, marked L, N, +5V and 0V, each at least 1 mm across. No connectors.
- **Making it:** 50 boards from JLCPCB, with parts that JLCPCB can assemble. You may form leads by hand and stack parts, as below.

There is no isolation, and the whole circuit is live. It will be inside a closed plastic case that provides the protection against electric shock, so the spacing on the board only has to be functional. The case is closed, clean and dry, so assume pollution degree 1. The mains is overvoltage category II.

### Spacing

This applies between copper or bare metal at different voltages: tracks, pads, leads, component terminals and capacitor cans. Solder mask doesn't reduce it. These are functional distances. Both rows must be met:

| | Least distance |
| --- | --- |
| Through air, in three dimensions | 1.5 mm from the line, ahead of the surge clamp, to every other net. The two ends of the fuse are the exception. 0.5 mm after the clamp, if it keeps every surge below 1500 V, otherwise 1.5 mm |
| Along the board's surface, by the RMS voltage between them at 253 V AC | 125 V: 0.25 mm. 250 V: 0.42 mm. 400 V: 0.75 mm. 500 V: 1.0 mm. 630 to 800 V: 1.8 mm. In between, interpolate |

For example, 0.66 mm of surface is needed between neutral and a reservoir capacitor at 358 V. Across a half-wave rectifier it is 0.85 mm, as the 253 V AC and the 358 V on the capacitor add up to 438 V RMS. Nets less than 50 V apart only have to meet the PCB maker's limit.

### Stacking parts

The supply should be small in all three dimensions. For example, you may bend an electrolytic capacitor's leads and lay it over a lower part. Then:

- An aluminium can counts as bare metal at its negative terminal's voltage. Its plastic sleeve isn't insulation.
- A bent lead is bare metal, unless the BOM has insulating sleeving for it.
- Leave 2 mm clear in front of a capacitor's vent, and keep it off parts that run hot.
- Say how each stacked part is held in place.

## How it is judged

**Two checks come first, each a pass or a fail.** They aren't part of the score. A supply that fails either is marked as failing, whatever it scores, and ranks below every supply that passes.

- **Safety:** fusing, surge protection, voltage ratings, spacing in three dimensions, temperatures, and what happens when a part fails. Examples of a fail are no fuse, a part across the mains that isn't rated for it, or live metal closer than the limits above.
- **Function:** it meets the rest of this brief, such as the right polarity, 5 V within its limits at 50 mA, and a filter for conducted emissions.

A script and reviewers decide both from your files.

**The score has three equal parts:**

1. **Size.** The volume of the smallest upright box around the finished supply: the board, every part at its largest datasheet size, and 2 mm below the board if anything has leads through it.
2. **Cost.** Bare board, parts and assembly for one supply when 50 are made, worked out from your BOM and Gerbers with JLCPCB's fees and LCSC's prices. Parts on both sides cost more to assemble. Each part that has to be formed or stacked by hand adds $0.30.
3. **Efficiency.** A third each for the input power with no load, the efficiency at 20 mA and the efficiency at 50 mA, all at 230 V. They are worked out from your schematic and the datasheets by one loss model, the same for every design, and not taken from your own figures.

## Files to leave in `/app/output`

- `schematic.pdf`: the full schematic, readable when printed.
- `pcb.pdf`: prints of each copper layer and the component positions.
- `gerbers.zip`: Gerber and drill files for manufacture.
- `bom.csv`: one row per component, with columns `ref,value,mpn,lcsc,footprint,hand_formed`. Give the full part number for everything. `hand_formed` is `yes` or `no`.
- `cpl.csv`: component positions for JLCPCB assembly.
- `netlist.csv`: one row per pad on a net, with columns `ref,pin,net,x_mm,y_mm,side`. Give the pad centre in the coordinates of the Gerber files (y upwards). `side` is `top`, `bottom` or `through`. Export it from the finished layout, don't write it by hand.
- `voltages.csv`: columns `net,min_v,max_v,kind`, the lowest and highest voltage on each net relative to neutral, in normal use at 253 V AC. Peaks count. `kind` is `mains`, `steady` or `switching`. Use `switching` for everything that rides on the switch node too, such as a converter chip's own supply.
- `bodies.csv`: every part in three dimensions, described below.
- `assembly.step`: the finished supply in 3D.
- `calculations.pdf`: the design calculations. Cover the output voltage in the worst case, the smallest reservoir voltage, the surge in both polarities, the stress and rating of every part, temperatures, losses at 0, 20 and 50 mA, and what each single failure does.
- `design.json`: `{"topology": "<name>", "line": "<net>", "neutral": "<net>", "output": "<net>", "fuse": "<ref>", "thickness_mm": 1.6, "tools": ["<name and version>", ...]}`.
- `README.md`: how it works, the choices you made and why, how to assemble any stacked parts, and what still needs testing.

### `bodies.csv`

One row per simple solid, with columns `ref,shape,x_mm,y_mm,z_mm,dx_mm,dy_mm,dz_mm,axis,surface,net`.

- `shape` is `box` or `cylinder`. `x_mm,y_mm,z_mm` is the corner with the lowest coordinates of the box around it, and `dx_mm,dy_mm,dz_mm` its size. `axis` is `x`, `y` or `z` for a cylinder and empty for a box.
- `x` and `y` are in the coordinates of the Gerber files. `z` is 0 at the top of the board and upwards is positive, so parts on the bottom have negative values.
- `surface` is `metal` or `insulating`. A metal row has its `net`. Give each capacitor can, exposed terminal and bent lead its own metal row.
- Use the largest dimensions in the datasheet.
