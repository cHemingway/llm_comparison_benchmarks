# M5-50 · 230 VAC to 5 V

M5-50 is a half-wave, high-side buck for 207–253 VAC, 50 Hz. The four nominal 1.60 mm plated wire holes are **L**, **N**, **+5V**, and **0V**. N and 0V share the same copper net. Fit the board in the specified closed insulating enclosure. Treat all four wires and the complete assembly as mains-live.

## Circuit

R1 and R2 limit inrush and surge current. Both are flameproof fusing types. F1 is the 300 VAC line fuse. D3 is the bidirectional differential surge clamp. D1 and D2 are redundant half-wave rectifiers so either rectifier can short without reversing the reservoir capacitor. C1, R3 and C2 form the input filter. C2, U1, and the freewheel diode share a short switching loop.

U1 operates in reduced current limit mode. U3 and the matched-value divider measure the output directly. U2 transfers the skip command to U1's floating feedback pin. This lets the 5 V rail regulate at no external load. D5 and Q1 form an independent output crowbar. L2 limits the initial SCR turn-on current slope.

The design uses the neutral-referenced high-side buck and optical feedback configuration from the [LinkSwitch-TN2 datasheet](https://www.power.com/sites/default/files/documents/linkswitch-tn2_family_datasheet.pdf). The [DER-507 application design](https://www.power.com/sites/default/files/documents/der-507.pdf) provides a comparison for half-wave input filtering and low-power buck operation.

## Fabrication and assembly

- Order 50 boards, 1.6 mm FR-4, two layers, 1 oz copper, with standard plated holes. The Gerbers contain one 50.50 × 36.50 mm outline. Use standard single-sided top SMT with through-hole assembly for C1 and R1–R3. The fabrication package includes top paste and both solder masks.
- Upload gerbers.zip, bom.csv and cpl.csv for a standard mixed SMT/THT order. Match ref, mpn and lcsc to the designator, manufacturer part number and LCSC part-number fields. Use the full manufacturer part numbers and confirm the placement preview against page 3 of pcb.pdf. The THT coordinates are body centres. C1 is a radial 550 V part on 5 mm pitch. J1–J4 are wire pads and are omitted from the assembly BOM.
- Form the taped axial leads of R1/R2 to 15.24 mm and R3 to 12.70 mm. Keep 0.65 mm nominal body stand-off and form before insertion. The four THT components are retained by their soldered leads. Install C1 upright with the case elevated 1.75–2.0 mm over the board and its positive lead toward D2. Hold the height in the soldering fixture, trim underside protrusion to 2 mm, and leave at least 2 mm above the vent. No components are stacked. Keep the capacitor vent and resistor bodies clear of enclosure features.
- Observe D1/D2/D4/D5 cathode bands, both capacitor polarities and U1/U2 pin 1. D3, F1, L1, L2 and the resistors are non-polar. After fitting the wires, keep exposed strands within the pad envelope and strain-relieve the insulation at the enclosure.
- The layout CSV files and assembly STEP share the lower-left board origin, with Y up. Body Z is measured from the top copper plane. The STEP contains component envelopes and leads. The 50.5 × 36.5 × 20.05 mm envelope includes the through-hole underside allowance and excludes enclosure wiring beyond the pads.
- The editable project and export sources are in /app/design. The DRC rules use functional voltage spacing. The net voltages cover settled operation at 253 VAC with a ringing allowance on the floating nets.

JLCPCB describes mixed assembly and part matching in its [PCB assembly guide](https://jlcpcb.com/pcb-assembly).

## Prototype verification before production release

1. Verify L1 winding insulation with the manufacturer or through application-specific pulse testing. Its catalogue datasheet gives inductance, saturation current and heating current. The required operating pulse is approximately 355 V and the positive-surge pulse can reach about 540 V. Confirm that the actual reservoir part and layout keep the drain and the winding within their tested stress bounds.
2. Measure rail voltage and ripple at 207, 230 and 253 VAC, at 0 and 50 °C, with 0, 20 and 50 mA loads. Include cold start into a 50 mA electronic load, a 100 Ω resistive load, and an open load. Confirm the turn-off delay and temperature estimates in the report.
3. Perform 1 kV IEC 61000-4-5 line-to-neutral pulses of both polarities and four starting phase angles, then recheck output regulation. Measure peak reservoir voltage and the clamp at the board. Verify fuse endurance at repeated energisation and during surge testing.
4. Fault-test the board in its final case. Prioritise drain-source short, TVS short, freewheel diode open, C1 short, output short and feedback loss. Observe crowbar current, fusing time, temperature, containment and post-fault condition.
5. Run an EN 55014-1 line and neutral LISN scan in the representative enclosure with production lead lengths. Test light load and full load. Take the appropriate quasi-peak and average measurements with the final appliance configuration.

The files are prepared for a prototype order. Regulation, surge survival, fault containment and emissions are engineering predictions pending tests.
