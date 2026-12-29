# Meridian · Bluetooth AoA receiver · Rev 1

**Aim the blank, patch side at the tag.** For the drawings and the coordinates below, look down on the components with USB at the top. West is left. The Gerber origin is the lower left, X increases rightwards and Y increases towards USB. The forward direction is out through the bottom of the PCB. Account for the change of viewpoint when displaying bearings.

## Order a first article

Use `gerbers.zip`, `jlc-bom.csv` and `cpl.csv` together. `bom.csv` has the same fitted parts in the requested analysis format. `schematic.pdf` has five A3 sheets. `pcb.pdf` has the four copper plots, legend and three enlarged assembly maps. All plots use the top view, including the patch layer.

- Five individual **100 × 100 mm** boards. Order green FR-4, 1.6 mm, four layers, JLC04161H-7628, 1 oz outer and 0.5 oz inner copper, ENIG, white top legend. Keep the dielectric construction in [JLCPCB's stackup](https://jlcpcb.com/features/4-layer-pcb). Substitution changes patch resonance. No copper balancing patterns or order codes in the radiating windows.
- Read GTL, G1, G2, GBL in sequence from the component side. Use both plated and non-plated drill files. Minimum track/space is 0.10/0.10 mm. Smallest hole is 0.20 mm. Tent vias on both sides. The split stencil apertures on the nRF die pad leave channels between paste deposits for the ground drills. Check EP paste, wicking and X-ray results on the first build.
- Single-sided top placement, 98 fitted parts, target JLCPCB Economic PCBA. No bottom parts. The assembly list includes the U.FL connector. J2, J4, J5, JP1–JP6 and AE1–AE8 are etched or plated features. C21, C60–C67, C70–C77 and R3 are open, with no paste. J1 has four plated shell slots. Confirm soldering of the shell tabs, including hand finishing if needed.
- The CPL gives mechanical centres in mm and counterclockwise rotations from the supplied footprints. Check the machine library orientation preview against PCB sheets 6–8 before release. In particular U1 A1 is northwest, U2 pin 1 southeast, U3 pin 1 southwest, U4 northwest, U5 southeast, U6/U7 northeast, U8/U9 southwest. J3's signal land is on its right. U2's antenna extends about 6.1 mm past the south edge. Its pick centre includes the antenna. Keep any tooling rails away from this projection.
- Estimated **$34.29 each** at five pieces. Sum the rows of `cost.csv` for one unit. Figures include $13.78 for parts at LCSC small-lot tiers with pack rounding. The estimate uses [published assembly rates](https://jlcpcb.com/help/article/pcb-assembly-price), including allowances for 14 extended loads, inspection, drilling and shell work. It excludes freight, taxes, printing, cables and tools. No coupons. This is a budget, subject to the live board price, library status, attrition, stock and assembly review. No purchase has been placed.

## Circuit and bring-up

J1 is a USB 2.0 full-speed Type-C sink with independent 5.1 kΩ Rd resistors, both data pin sets joined by polarity and D1 on the differential pair. USB5 supplies the nRF VBUS pin through R1 independently of the system rail. J2 accepts **regulated 5 V** on land 1, return on land 2. Both supplies share ground. Use a source capable of 5 V at 1 A for development. No PD negotiation. Observe the available USB current and enumeration limits before enabling WiFi.

U10 and U11 implement [TI LM66100 figure 17](https://datasheet.lcsc.com/datasheet/pdf/39b83f23e3c09cbb1160ebe5b0150c11.pdf?productCode=C2869734) using the status output of U10, R8 and the enable of U11 to maintain selection even for nearly equal input voltages. U10 senses EXT5. R6/R7 discharge disconnected inputs. U12 makes 3.3 V for both processors. Check for 3.3 V at J4.1 before attaching probes. Check the unpowered connector voltage and reverse current with each supply alone, then sweep the inputs past equality with both connected. Scope USB attach current, 3.3 V droop on WiFi bursts and regulator temperature at the intended duty cycle. This linear design is intended for intermittent result uploads. Keep WiFi quiet during direction finding.

U1 follows the normal-voltage USB topology in [Nordic's nRF5340 product specification](https://media.distrelec.com/Web/Downloads/_m/an/NRF5340-QKAA-R7_eng_man.pdf), circuit 2, with the regulators in LDO mode. VDDH is tied to VDD. Leave all DC/DC enables clear, including any automatic board initialization. DCC, DCCD and DCCH have no inductors. The DECR and DECRF bypass pair is shared. C1 returns via J31 and the die pad. To limit feeder and assembly costs the 0.7 pF and 2.2 nH radio match uses compact **0402** Murata lands in place of the reference 0201 packages. Check conducted sensitivity, output and harmonics on a first article. C21 is a spare shunt. Y1 uses the on-chip HFXO load capacitors. Configure for 8 pF CL using the factory trim and verify frequency. Use a calibrated LFRC or synthesized LF clock. P0.00 and P0.01 are in use.

| Interface | Connection and procedure |
|---|---|
| J4, north to south | 1 VTref, 2 SWCLK, 3 SWDIO, 4 active-low RESET, 5 GND. Use a 3.3 V SWD probe with the board powered. Program both application and network images through U1's debug port. |
| J5, west to east | 1 GND, 2 module TX, 3 module RX, 4 EN, 5 BOOT. Use an external 3.3 V USB-UART adapter with TX and RX crossed. Ground BOOT, pulse EN low, release EN then BOOT, and flash over UART0. Raise EN with BOOT free to run. |
| Result link | nRF P0.00 TX to ESP GPIO4 RX, nRF P0.01 RX from ESP GPIO5 TX. Assign UART1 via the ESP GPIO matrix. These pins are separate from the ROM programming port. |
| WiFi start | R26/C86 give EN a 10 ms time constant. IO2, IO8 and IO9 have pulls to 3.3 V. See the [WROOM-02 pin and boot tables](https://www.espressif.com/sites/default/files/documentation/esp32-c3-wroom-02_datasheet_en.pdf). |

## Array and switching

Each of four identical 28.08 mm square patches has an X probe displaced 7 mm east and a Y probe 7 mm south. The feeds on a given patch **are intentionally DC-connected through the patch**. RF coupling to the orthogonal modes differs. The corresponding series capacitors isolate the switch pins at DC. Keep the X and Y groups separate in the estimator. With a linearly polarised tag, use the energy and phase information from both groups. A single group can fade deeply.

The square gives independent horizontal and vertical baselines. Even at 2480 MHz, the maximum phase projection along either 60 mm baseline at 60° incidence is about 155°, below the first phase wrap. The bottom patches see the inner-1 ground across the core and one prepreg. Inner 2 is clear behind each patch, apart from the feed pads. The 0.37 mm top microstrips use the same ground through a single prepreg. From each probe to its series land the drawn lengths are 19.78 mm for X and 25.16 mm for Y. The detours in the north row equalize the Y lengths. Each path includes a leaf, a row selector and the common switch with DC blocking between stages.

Assign the six DFE bits, low to high, in the order below. Hand the pins to the network core, configure high drive, and initialize them to the reference pattern before enabling RADIO. Each pair must always be complementary. The [TPUPG2179TB truth table](https://datasheet.lcsc.com/datasheet/pdf/9ca05159504760bc1cabc5e131a5940f.pdf?productCode=C558452) connects RFC pin 5 to pin 1 when pin 4 alone is high, and to pin 3 when pin 6 alone is high. The 100 Ω resistors damp the control edges. Each switch has a 33 pF RF bypass on each control line. Start with 2 µs switch and sample slots. Check settling at the most distant switch before using 1 µs slots.

| DFE bit | nRF pin | Function high | Override |
|---|---|---|---|
| 0 | P0.13 | X | JP1 |
| 1 | P0.16 | Y | JP2 |
| 2 | P0.19 | North | JP3 |
| 3 | P0.21 | South | JP4 |
| 4 | P1.04 | West | JP5 |
| 5 | P1.06 | East | JP6 |

Use XNW for packet reception and the CTE reference. Load the eight-entry cycle in `array.json`, accounting for the radio's separate idle and reference entries. Only one complementary pair changes at each transition. See Nordic's RADIO direction finding section for SWITCHPATTERN sequencing. Correct the common CTE phase rotation before comparing antenna samples. The following route table uses switch pin numbers after the dot.

| Probe | DFE word | Path from common | Plated feed | Series | Probe-side / switch-side shunts |
|---|---|---|---|---|---|
| XNW | 0x15 | U3.1 → U4.1 → U6.1 | AE1 | C50 | C70 / C60 |
| XNE | 0x25 | U3.3 → U5.3 → U7.1 | AE3 | C52 | C72 / C62 |
| XSE | 0x29 | U3.3 → U5.1 → U9.3 | AE7 | C56 | C76 / C66 |
| XSW | 0x19 | U3.1 → U4.3 → U8.3 | AE5 | C54 | C74 / C64 |
| YSW | 0x1A | U3.1 → U4.3 → U8.1 | AE6 | C55 | C75 / C65 |
| YSE | 0x2A | U3.3 → U5.1 → U9.1 | AE8 | C57 | C77 / C67 |
| YNE | 0x26 | U3.3 → U5.3 → U7.3 | AE4 | C53 | C73 / C63 |
| YNW | 0x16 | U3.1 → U4.1 → U6.3 | AE2 | C51 | C71 / C61 |

## LibreVNA procedure

1. Remove the case. Disconnect power and move the 0402 zero-ohm link from R2 to R3. Never populate both. Ground J4.4 to J4.5 to hold U1 in reset. For quiet measurements hold J5.4 at ground as well.
2. Set all three jumper pairs using solder bridges or a contact fixture. On **both** JP1 and JP2 join middle to north for X or middle to south for Y. Do the same for JP3/4 to choose north or south, and JP5/6 to choose west or east. North is the USB end. Never bridge all three pads of a jumper. For example YNE uses south, north, south respectively. The weak defaults favour XNW. Use positive straps on every pair during measurement. Power the board via J2 and verify one high and one low per pair.
3. Calibrate port 1 at the end of the SMA cable. Use a short 50 Ω SMA to U.FL pigtail at J3. Account for the adapter with port extension or de-embedding. Keep the cable behind the board and support the board in air on low-density foam with the aperture unobstructed. Start at −20 dBm and sweep 2.2–2.7 GHz. Save complex S11 for each state using the same cable position.
4. S11 includes the path through C46 and three switches. Account for their loss and delay before synthesizing a match. Adjust each network on sheet 5, starting with all shunts open. Retain a series DC block if changing the series reactance. Use C0G capacitors or high-Q RF inductors for the shunts. Minimize worst-case reflection across 2402–2480 MHz and favour identical values within each group. Check all eight states again after changing either probe of a patch. Check relative phase with a distant, fixed transmitter.
5. Power down, remove all temporary straps, return the selector to R2 only, disconnect the VNA and release reset.

## Verification and remaining work

KiCad DRC reports no violations or unconnected pads. A second check parsed the exported copper and plated drills with Gerbonara, joined copper through the holes and compared all 389 netlisted pad entries across 70 nets. It also traced the eight DFE states to the listed probes. See `design/verify.txt`. This is a connectivity check. Component ratings, fabrication tolerances and RF performance still need physical validation.

The GPU openEMS model in `design/simulation` uses a finite 99.3 mm ground, nominal laminate losses and four square radiators with 50 Ω lumped probe ports. It models the bare board without the housing. The square's reflection symmetry supplies the second polarisation by exchanging axes. A separate ideal 50 Ω line and 100 pF series-block calculation predicts the following ranges at the leaf throws.

| MHz | Estimated return loss | Simple noiseless direction check |
|---|---|---|
| 2402 | 6.4–6.5 dB | 3.59° |
| 2440 | 16.1–16.4 dB | 3.13° |
| 2480 | 8.4–8.7 dB | 3.01° |

The direction check uses horizontal and vertical complex cross-products with the two polarisation groups combined by signal strength. It samples a 10° polar grid through 60°, 15° azimuth steps and linear polarisation in 10° steps, with solid-angle weighting. It omits receiver noise, real switch terminations, IQ timing errors, component scatter, routing outside the radiators, solder mask, cables and enclosure.

A second calculation in `design/simulation/terminations.py` tests the effect of reflective unused switch ports. It uses the simulated eight-port scattering matrix, estimated line delays, ideal isolation, 0.4 dB per closed switch and a reflection magnitude of 0.9 at unused throws. The common reflection phase is swept in 30° steps. For one complex sample per antenna with independent Gaussian noise at 20 dB SNR for an aligned broadside signal, the mean errors across that sweep were 3.91–5.35° at 2402 MHz, 3.81–5.21° at 2440 MHz and 3.85–4.74° at 2480 MHz. This tests sensitivity to one unknown switch characteristic. The actual off-state reflection, frequency drift and packet timing require bench data.

These are preliminary calculations, with no measured or official angle score. Inspect band-edge sensitivity in particular. Use the VNA first, then a turntable with multiple tag polarisations and channel frequencies. Check for board-to-board phase offsets, repeatability and changes with the cover fitted.

## Case

`case/Meridian.step` contains the assembled tray and cover. Print the two STL files individually as oriented, in unfilled PETG or PLA, 0.2 mm layers, no supports. Both fit the Prusa Mini+. The footprint is 118 × 112.4 mm. The plain tray base is the radome. Place the patch face down on the corner ledges. Align J1 with the wider opening and route any auxiliary leads through the narrower one. Fit the vented back with four 2.5 × 10 mm thread-forming screws into 2.06 mm pilots. Check printed tolerances before tightening. The CAD solids were checked for interference. No physical print or RF test in the case has been made.
