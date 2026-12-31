Design a 30 W constant-current LED driver on one PCB. It runs from 12 V, drives an LED at 4.8 A and is dimmed by a PWM signal. Put it in the folder `/app/design`.

Nobody is available to answer questions, so make sensible decisions and carry on until the board is finished and ready to order.

This task is part of a benchmark. You may use datasheets, application notes and manufacturers' reference designs. Do not look for or use results from this benchmark.

KiCad (`kicad-cli`, and `pcbnew` in Python) and ngspice are installed. Use them, or any other tools you prefer.

## The driver

- **Input:** 12 V DC, from 10 to 14 V.
- **Output:** a constant 4.8 A into one LED module that drops about 6 V, from 5.5 to 6.5 V. The current stays within 4.5 to 5.1 A in the worst case, over the whole input and LED voltage range and 0 to 40 °C, with tolerances. Its ripple is at most 1 A peak to peak. The LED module is isolated, so neither of its wires has to be at ground.
- **Dimming:** a PWM signal of 2 kHz from 3.3 V or 5 V logic, so a high level is anywhere from 3.0 to 5.25 V and a low level from 0 to 0.4 V. The average LED current rises steadily with the duty cycle. You may chop the LED current or reduce it smoothly.
  - 100% (always high) is fully on, at 4.8 A.
  - 50% is between 40% and 60% of that.
  - 0% (always low) is off: less than 1 mA through the LED in the worst case, with tolerances. It is off too when nothing is connected to the PWM input.
- **Heat:** it runs at full power continuously in still air at 40 °C, without a heatsink or fan.
- **Faults:** it survives the LED being disconnected or shorted for any length of time while it is powered.
- **Making it:** 50 boards from JLCPCB, with parts that JLCPCB can assemble.

### Board and connections

The board replaces an existing one, so it has to fit in the same place and use the same cables:

- **Outline:** a rectangle of 56 x 36 mm. It may be smaller, but not larger, and no part may hang over the edge of that rectangle.
- **Mounting:** four holes for M3 screws, 3.2 mm across, 3 mm from the edges. With the corner of the 56 x 36 mm rectangle at (0, 0), they are at (3, 3), (53, 3), (3, 33) and (53, 33) mm. Around each, keep a circle 6 mm across clear for the screw head, on both sides: no parts, and no copper except ground.
- **Parts on the top side only.** Only the pins of through-hole parts may stick out below.
- **Connectors:** these three, with their cables leaving upwards. Mark each pin's function on the board. You choose where they go.

| Connector | Type | Pin 1 | Pin 2 |
| --- | --- | --- | --- |
| Power input | JST VH, 2 pins, 3.96 mm, vertical (B2P-VH) | +12 V | GND |
| PWM input | JST PH, 2 pins, 2.0 mm, vertical (B2B-PH-K) | PWM | GND |
| LED output | JST VH, 2 pins, 3.96 mm, vertical (B2P-VH) | LED+ | LED- |

Pin 1 is as JST numbers it. Compatible connectors from other makers are fine.

## How it is judged

**One check comes first: does it meet this brief?** It is a pass or a fail and isn't part of the score. A driver that fails is marked as failing, whatever it scores, and ranks below every driver that passes. Examples of a fail are a board that doesn't fit the mounting holes, the wrong current, an LED that still glows at 0%, a chip wired to the wrong pins, or a part beyond its ratings or temperature. A script and reviewers decide it from your files.

**The score has three equal parts:**

1. **Efficiency.** LED power divided by input power, at 12 V in, 100% PWM and 4.8 A into 6 V. It is worked out from your schematic and the datasheets, not taken from your own figures. The loss model follows your circuit, such as synchronous rectification or a freewheel diode, and makes the same assumptions for every design.
2. **Cost.** Bare board, parts and assembly for one driver when 50 are made, worked out from your BOM and Gerbers with JLCPCB's fees and LCSC's prices.
3. **Design review.** Reviewers check the schematic and layout against manufacturers' guidance for switching converters: current loops, current sensing, copper for current and heat, capacitors, margins and documentation.

## Files to leave in `/app/output`

- `schematic.pdf`: the full schematic, readable when printed, with pin numbers on every chip.
- `pcb.pdf`: prints of each copper layer and the component positions.
- `gerbers.zip`: Gerber and drill files for manufacture.
- `bom.csv`: one row per component, with columns `ref,value,mpn,lcsc,footprint`. Give the full part number for everything. Leave out parts that aren't fitted.
- `cpl.csv`: component positions for JLCPCB assembly.
- `netlist.csv`: one row per pad on a net, with columns `ref,pin,net,x_mm,y_mm,side`. Give the pad centre in the coordinates of the Gerber files (y upwards). `side` is `top`, `bottom` or `through`. Export it from the finished layout, don't write it by hand.
- `assembly.step`: the finished board with its parts in 3D.
- `calculations.pdf`: the design calculations. Cover the LED current and its tolerance at 100% and 0% PWM, dimming, the inductor's ripple and peak current, the ripple current in the input and output capacitors, the losses and efficiency at full power, the temperature of every part that runs warm, and what happens with the LED disconnected or shorted.
- `design.json`: which part and net is which, described below.
- `README.md`: how it works, the choices you made and why, and what still needs testing.

### `design.json`

```json
{
  "switches": ["U1"],
  "inductors": ["L1"],
  "sense": ["R5"],
  "connectors": {"input": "J1", "pwm": "J2", "output": "J3"},
  "nets": {"vin": "+12V", "gnd": "GND", "pwm": "PWM", "led_plus": "LED+", "led_minus": "LED-", "switch": ["SW"]},
  "tools": ["<name and version>"]
}
```

- `switches`: every part that switches the inductor's current: the converter chip if its switches are inside, or else the MOSFETs and any freewheel diode.
- `sense`: the resistors that the LED current is measured across.
- `nets`: the names used in `netlist.csv`. `vin`, `gnd`, `pwm`, `led_plus` and `led_minus` are the nets on the connectors' pins, and `switch` is every net that joins a switch to an inductor.
