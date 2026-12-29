# Meridian • Bluetooth direction receiver

Revision A is a 146 × 146 mm four-layer board. **Point the patch side toward the tags.** All placed parts are on the opposite face. The USB connector is on the left when looking at the parts with the ESP antenna at the top. North, south, east and west below refer to this parts view. The fabrication origin is the lower left corner of this view, with y increasing upwards.

This is an unbuilt design. The manufacturing data passed KiCad DRC, connectivity and export checks. The antenna results are simulations. No firmware, physical measurements, binding assembly quote or purchase is included.

## Ordering five

- Use `gerbers.zip` as one design, 1.6 mm nominal FR-4, **JLC04161H-7628**, 1 oz outer and 0.5 oz inner copper, green mask, ENIG, tented vias on both sides. Keep copper artwork at 1:1. The two Excellon files are metric with the same origin as the plots. G1 is ground and G2 is the partial power plane. Do not fill the empty regions in G2. The patches rely on those clearances.
- Select single-sided **Standard** assembly on top with the enclosed `bom.csv` and `cpl.csv`. Map ref, value, footprint and lcsc to designator, comment, footprint and JLCPCB part number. Have the assembler add process rails if needed, with clearance for the module extending about 6.2 mm beyond the north edge. Depanel to the single rectangular outline. Solder the four USB shell tabs as well as its signal pins.
- Check the placement preview against the first three pages of `pcb.pdf`. Critical orientations are marked there, especially U3–U5, D1/D2 and U6. U2 uses the centre of its castellated pad rows. J1 uses the body centre, with its contacts 6.695 mm from the left edge and the mouth overhanging the edge by about 1 mm. Align the shell slots and plastic pegs. Do not centre U2 by its overall outline. The U.FL signal land faces south.
- Request inspection of U1 and the switch paddles. U1 uses a segmented paste aperture and tented ground vias between windows. No signal via occupies a peripheral aQFN land. The smallest plated drill is 0.25 mm. Confirm the manufacturer's tenting and paste process before committing the batch.
- `cost.csv` sums to **$38.12 per board** at five, excluding shipping, tax, case, cables and programming fixtures. It includes 21 distinct feeder loads and 55 fitted parts per board. The bare board, rail, attrition, small-hole and inspection prices are allowances. Confirm the final cart total below $200 and check inventory. The margin is narrow. See [JLCPCB assembly pricing](https://jlcpcb.com/blog/reduce-pcb-assembly-cost-prototype), [four-layer options](https://jlcpcb.com/features/4-layer-pcb), [U1](https://jlcpcb.com/partdetail/NordicSemicon-NRF5340_QKAAR7/C3606967), [U2](https://jlcpcb.com/partdetail/ESP32-C3-WROOM-02-N4/C2934560) and [switches](https://jlcpcb.com/partdetail/SkyworksSolutions-SKY13370374LF/C105628).
- J2 is a pair of plated wire lands, J4 and J5 are pogo targets, JP1–JP4 are bare bridge pads, and A1–A4 are plated antenna probes. None needs a purchased component. C21, C37 and C42–C49 start empty. The netlist includes pads at unpopulated positions.

## Power and initial programming

Supply a regulated 5 V with a 1 A capable source for bring-up. J2 pin 1 is +5 V and pin 2 is ground. On USB, CC1 and CC2 each have 5.1 kΩ to ground. D1 and D2 isolate the two inputs. Whichever source has the higher voltage after diode drop supplies U6. Grounds are common and there is normal Schottky reverse leakage. VBUS sensing and DECUSB are separate from the external supply. USB data runs directly to U1. Use USB power within the host's current allowance and keep Wi-Fi idle until the power budget permits it. There is no USB PD negotiation or dedicated external ESD protection.

1. Check resistance to ground with power off. Apply current-limited 5 V and verify 3.3 V at J4. Test each input alone and together. Confirm USB enumeration with the intended firmware, check the unpowered input for backfeed and scope 3V3 during Wi-Fi transmit bursts. Check regulator temperature inside the enclosure.
2. For U1, J4 has 1.68 mm pitch. From left to right the pads are VTref, RESET, SWDIO, SWDCLK and GND. Use a 3.3 V SWD probe and the Nordic dual-core programming flow. Configure normal VDD mode with VDDH tied to VDD. L2 and L3 support the radio and main converters. Leave the high-voltage converter off. Use calibrated LFRC and set the internal 32 MHz crystal loading for 8 pF with the device trim. Verify carrier accuracy.
3. For U2, J5 has 2.4 mm pitch. Left to right the pads are EN, BOOT (IO9), GND, RX0, TX0 and 3V3. Cross RX and TX with a 3.3 V USB-UART adapter. Use board power. Hold BOOT low, pulse EN low, release EN and then BOOT. IO8 and IO2 have pull-ups. Flash through the ROM downloader and pulse EN again for normal boot. Both programming connectors expose the live 3V3 rail for reference.
4. Use a separate runtime UART. U1 P0.19 transmits to ESP IO5 on TX_N. ESP IO4 transmits to U1 P0.21 on TX_E. Route those ESP functions through the GPIO matrix. Buffer measurements, then transmit results with Wi-Fi outside the BLE capture intervals to avoid local desensitisation.

## Receiving and selecting antennas

Four identically oriented 27.35 × 28.60 mm patches on the bottom use the first inner layer as their backplane. The core and bottom prepreg provide about 1.29 mm of height. A diagonal probe offset of 5.6 mm east and 5.6 mm south excites both orthogonal modes. Their frequency separation gives elliptical polarisation that approaches circular near midband. This mitigates deep nulls for linearly polarised tags of unknown roll. Polarisation and gain vary with frequency and incidence.

The mechanical pitch is 60 mm in each dimension, below half a free-space wavelength at 2480 MHz. The wider ground margin reduced edge effects compared with an initial 100 mm design. The phase centres in `array.json` are fitted to the simulated embedded vector patterns. They differ slightly from the geometric centres. The latter lie at x = 43 or 103 mm and y = 103 or 43 mm. Each antenna's feed pad is the actual hole on the netlist, distinct from its phase centre.

Each path includes two [SKY13370-374LF switches](https://www.skyworksinc.com/-/media/skyworks/documents/products/501-600/sky13370_374lf_201408g.pdf). Inactive throws are terminated. Each antenna leg has 34.838 mm of track, each interstage leg has 14.676 mm, and all paths have the same number and type of series blocks. The nominal 50 Ω runs use 0.36 mm traces, a nearby ground plane and approximately 0.31 mm coplanar clearance. There are short narrower escapes. L1, C1 and the C21 option match U1. C36 connects it to the common port.

Drive the four DFE outputs from U1's radio switching peripheral with the necessary application-to-network core GPIO ownership settings. In the table, high means 3.3 V. Drive the other two control lines low. Use the same pattern for the reference and A1, then step A2, A4, A3, A1 and repeat. Prefer 2 µs switch and sample slots for bring-up. Verify switch settling and antenna index against a test CTE. The specified switch rise/fall time is at most 250 ns. Estimate and remove carrier offset from the reference samples before comparing antenna phases.

| Antenna | High outputs | Hand selection with power off | Path from U3 | Series | Optional shunts |
|---|---|---|---|---|---|
| A1 NW | NORTH + WEST | All open | RF1 through C30 to U4 RF1 | C32 | C42, C43 |
| A2 NE | NORTH + EAST | Close JP3 and JP4 | RF1 through C30 to U4 RF2 | C33 | C44, C45 |
| A4 SE | SOUTH + EAST | Close all four | RF2 through C31 to U5 RF1 | C35 | C48, C49 |
| A3 SW | SOUTH + WEST | Close JP1 and JP2 | RF2 through C31 to U5 RF2 | C34 | C46, C47 |

| Control | U1 pin | Bias | Bridge |
|---|---|---|---|
| NORTH | P0.26 | High | JP1 to ground |
| SOUTH | P0.24 | Low | JP2 to 3V3 |
| EAST | P1.08 | Low | JP3 to 3V3 |
| WEST | P1.04 | High | JP4 to ground |

## LibreVNA procedure

1. Remove power and work on the bare board. Keep U1 unprogrammed or held in reset with J4 pin 2 grounded. The bridges directly force GPIO levels. **Remove all four bridges before enabling GPIO outputs.**
2. Move the 47 pF capacitor from C36 to C37. Only one position may be populated. This keeps a DC block between U3 and the test cable. Leave C30–C35 in place. Use a 50 Ω U.FL-to-SMA pigtail from J3 to the LibreVNA.
3. Calibrate one port at the cable end, accounting for the pigtail by measurement or port extension. Start with a low level such as −20 dBm. Support the board away from metal with the patches unobstructed. Select a table row before powering it. The 2.2 kΩ biases set the default without software.
4. Sweep about 2.25–2.65 GHz and save S11 for each state. Power down before changing straps. Check for both modes and compare the traces over 2402–2480 MHz. The measurement includes two switches, connectors, capacitors and transmission lines. De-embed these to the tuning plane before deriving matching values. A good return loss at J3 alone does not prove radiation efficiency.
5. Change the series C and optional shunts in the table. The even shunt is switch-side and the odd one patch-side. Use high-Q RF parts and retain capacitive DC isolation. Aim for similar complex responses, especially phase, across all four paths. Recheck all states after each change. Restore C36, empty C37, remove the straps and release reset. Check angle with known tag locations, frequencies and rolls, first bare and then enclosed.

## Verification and remaining risks

KiCad 10.0.9 reports no DRC violations and no unconnected pads. The release script compared all 241 connected pad coordinates and nets against the top Gerber X2 flashes. It also checked each antenna-to-switch path through its fitted series part. The PDF schematic is generated from the design's pin assignments and uses named nets across sheets. Source, board-specific footprints, solver data and regeneration instructions are in `/app/design`.

The GPU openEMS study modelled a 146 mm finite ground, four rectangular conductors and a homogeneous effective dielectric with relative permittivity 4.56 and loss tangent 0.02. Each simulation excited one ideal 50 Ω lumped feed and terminated the others. At 10 MHz intervals from 2402 to 2472 MHz, modelled return loss exceeded 11 dB on each port and pairwise coupling stayed below −24 dB. The phase-centre fit uses 2402, 2440 and 2480 MHz. The model omits actual via barrels, mask, backside electronics, trace and switch parasitics, process spread, enclosure and tag multipath.

A noise-free check with a simple adjacent-baseline phase estimator on those same patterns gave mean errors of 3.32°, 2.78° and 3.01° respectively. It sampled tilt in 10° increments through 60°, azimuth in 15° increments and linear roll in 10° increments with equal grid weights. At 60° alone the means were 7.05°, 5.96° and 7.32°. This is an in-model diagnostic. The complete Gerber-based noisy IQ evaluation was not run. Confirm RF matching, polarisation, actual phase centres, sensitivity, switch transients, conducted radio performance and coexistence on first articles. FR-4 variation can shift resonances enough to require a dimensional change.

## Enclosure

`case/Meridian.step` contains both assembled halves. The STLs are already oriented flat for printing. Each fits within 151.6 × 158.6 mm on a Prusa Mini+. Use plain unfilled PETG or PLA, 0.2 mm layers and three perimeters. Keep metal, conductive filament and foil off the front. Put the board patch-side down on the four bosses in the radome, pass the USB mouth and optional power wires through their side slots and fit the vented rear. Use four M2.5 × 16 mm thread-forming screws for plastic in the 2.1 mm pilots. Check the pilot fit on a coupon and avoid overtightening. Remove the rear for bench access. CAD solids were checked, but print tolerances and cable fit have not been physically tested.

## Design references

The radio section adapts [Nordic's nRF5340 QKAA layout, configuration 2](https://nsscprodmedia.blob.core.windows.net/prod/software-and-other-downloads/reference-layouts/nrf5340/nrf5340-xxaa-reference-layout-1_3.zip) and the [product specification](https://media.distrelec.com/Web/Downloads/_m/an/NRF5340-QKAA-R7_eng_man.pdf). Unused GPIO escapes, NFC and the LF crystal were removed. The board retains the local decoupling and high-frequency crystal geometry. Other references include the [ESP32-C3-WROOM-02 datasheet](https://www.espressif.com/sites/default/files/documentation/esp32-c3-wroom-02_datasheet_en.pdf), [LDL1117 datasheet](https://www.st.com/resource/en/datasheet/ldl1117.pdf) and [YXC crystal specification](https://xonstorage.z8.web.core.windows.net/pdf/yangxing_xl7el89cki111ylc32m_apr22_xonlink.pdf).
