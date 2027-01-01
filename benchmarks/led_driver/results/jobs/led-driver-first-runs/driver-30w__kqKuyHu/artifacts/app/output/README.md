# 30 W PWM LED driver

Revision 1.0 is a 56 × 36 mm, four-layer synchronous buck for a floating 5.5–6.5 V LED module. Nominal current is 4.8 A from a 10–14 V DC supply. The reference point is 28.8 W into a 6 V module.

| Connector | Pin 1 | Pin 2 | Header |
|---|---|---|---|
| J1 power | +12 V | GND | JST B2P-VH(LF)(SN), vertical |
| J2 dimming | PWM | GND | JST B2B-PH-K-S(LF)(SN), vertical |
| J3 LED | LED+ | LED− | JST B2P-VH(LF)(SN), vertical |

LED− is the shunt high side. Keep the LED module floating and bring both LED wires back to J3. The PWM source shares ground with J2 and drives a 2 kHz logic signal. Leaving J2 open holds the driver off.

## Circuit and layout

The TPS92640 controls a pair of synchronous N-channel MOSFETs. A TL431BQ reference and a precision divider set the current command. R5 senses the LED return with a dedicated trace to CS. The output divider sets the open-circuit threshold and provides on-time feed-forward. A comparator folds the command back during a terminal short. The output capacitor is damped through R18 to reduce the effect of LED cable inductance.

The input ceramic bank sits beside the switching stage. C4 closes the shortest commutation loop. The switch copper runs directly to the inductor and transient catch diode. Stitched ground copper and 2 oz outer copper spread heat. The TPS92640 thermal vias are outside its paste openings. All fitted parts are on top.

## JLCPCB order

- 50 pieces, four-layer rigid FR-4, 1.6 mm finished thickness, **2 oz outer copper**, 0.5 oz inner copper, green solder mask and lead-free HASL. Use the standard non-impedance-controlled fabrication option and the supplied separate plated and non-plated drill files.
- Use top-side mixed-technology assembly. J1–J3 are through-hole parts in the placement file. All other fitted parts are SMT. The grouped JLCPCB import BOM is in [jlc-bom.csv](/app/design/jlc-bom.csv).
- The controller had the tightest catalog availability, with 58 units in the checked JLCPCB snapshot. Reserve it with the assembly order and check the catalog quantities and the placement preview at checkout.
- The placement CSV uses millimeters, lower-left board origin and positive counterclockwise rotations as viewed from top. The connector centroids are on the pin-row midpoints. Confirm pin 1 and cathode orientation in the assembly preview. The netlist CSV uses the same lower-left, y-up origin as the Gerbers and drills.
- The STEP file uses dimensioned mechanical package models with connector pins and shrouds. Model details such as plastic keying are approximate.

## Verification and first articles

KiCad ERC, DRC and schematic-to-layout parity passed. The release script checks the BOM and placement references, pad nets, outline and screw drills against the exported files. The analytical estimates and a reduced-order ngspice PWM check are in [calculations.pdf](/app/output/calculations.pdf). The ngspice model represents the power stage and an idealized current loop.

Bench testing is pending. Measure the four-wire LED current and ripple over the input, LED voltage and temperature corners. Check 0%, 50%, 100% and a duty-cycle sweep with the installed harness. Capture the powered-open, short and recovery transients. Soak a fully loaded board at 40 °C in still air and measure the inductor, shunt, FETs, controller and output connector temperatures.

The editable [KiCad project](/app/design/driver.kicad_pro), [schematic](/app/design/driver.kicad_sch) and [PCB](/app/design/driver.kicad_pcb) are in `/app/design`. The release script uses KiCad and Python with ReportLab, NumPy and pypdf. The saved STEP models let it export the assembly without regenerating package geometry.
