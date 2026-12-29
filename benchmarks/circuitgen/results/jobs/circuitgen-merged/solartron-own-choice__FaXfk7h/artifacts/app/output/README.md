# Solartron 7075 • 70754 parallel BCD adapter • R1

This is a USB-powered hardware design for the **SKB socket on the installed 70754**. J1 is the male DD-50 on the instrument face. J2 is the vertical USB Type B receptacle on the opposite face. U1 is an RP2354A with internal flash. The meter supplies no power to this board.

The fabrication package has passed the digital design checks below. There has been no physical fit test, assembly or powered bench test. The hardware requires application firmware for meter operation. No firmware is included.

## Ordering and assembly

- Order from **gerbers.zip**. Use a 134 × 48 mm rectangular four-layer FR-4 board, 1.6 mm finished thickness, 1 oz outer copper, 0.5 oz inner copper, ENIG, solder mask on both sides and tented signal vias. Use a process supporting 0.14 mm clearance, 0.16 mm track, 0.25 mm finished via holes with 0.50 mm lands, 0.4 mm QFN pitch and mask dams between the QFN pads. Keep the nine separate paste windows on the exposed ground pad. A 100 µm stencil is a reasonable starting point.
- Layer order from the USB side is **F.Cu / In1.Cu / In2.Cu / B.Cu**. L2 is the split return plane and L3 the split 3.3 V and isolated 5 V plane. L1 and L4 carry signals and local power. The archive includes top paste, both masks, both legends, the outline, job file and separate metric PTH and NPTH drills. Retain the two 3.10 mm mounting holes as unplated.
- Request a thin outer dielectric, approximately 0.11–0.13 mm to L2. The short USB full-speed pair uses 0.20 mm tracks and 0.20 mm edge spacing in its coupled section. Ask the shop to check the 90 ohm differential target against its actual stack. Connector breakout and the protection array separate the lines locally. The USB copper lengths are approximately 18.1 mm on D− and 14.8 mm on D+ including the MCU-side traces. No impedance measurement or USB compliance test has been made.
- Use **bom.csv** for the 79 fitted components. The eight bare service pads need no parts. LCSC codes are provided for 77 placements. Source J1 and PS1 by manufacturer number and verify stock before ordering. The [ITT Cannon catalogue](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/1364/d-sub_full_line_catalog.pdf) shows DD50P-0L2-K87 on printed page 10, contact order on 224 and vertical hole pattern on 274. The compact ordering spelling is DD50P0L2K87. Require straight PCB tails and open screw ears. A solder-cup, right-angle or high-density connector will not fit. Use [TE 5787834-1](https://www.te.com/en/product-5787834-1.html) for J2.
- The assembly drawings in **pcb.pdf** include actual-size fit templates. Print at 100% on A3 and measure the 100 mm line. Viewed from the USB side with the legend upright, J1 is at (37, 24) mm from the upper left. Its pin 1 is on the right. On the mating face pin 1 is upper left. The PCB extends 97 mm from the connector centre toward USB and 37 mm the other way. Check room on the particular rear panel, including controls, nearby cables, feet and clearance behind USB and converter leads.
- Reflow top SMT first. The file `/app/design/placement.csv` contains nominal SMT origins and KiCad rotations. Check machine zero angles, especially U1, U13–U19, Y1 and D1. Fit PS1 and J2 from the top and J1 from the bottom. Mount through the J1 flange and PCB using two screws on 61.11 mm centres. Confirm the actual jackpost thread, usable engagement and screw length before buying that hardware. No other mounting holes are needed.
- Only the optical channels and PS1 bridge the electrical domains. Keep USB shield, USB cable metal and ground-referenced tools clear of the meter chassis and jack hardware. The isolation is for noise control. No hazardous-voltage insulation or measurement-category rating is claimed. Never use the adapter as a protective isolation barrier.

## Signal path and power

The supplied *Solartron 7075 Service Manual*, section 9, pp. 9.1–9.9 and diagrams 9.1–9.3, defines the interface. This design connects directly to all 50 SKB contacts. The 70758G adaptor's pin numbers and missing least-significant digit do not apply.

**Host side.** J2 feeds the 3.3 V AP2112K and U4 load switch. D1 protects the USB port and R5/R6 terminate the data lines at U1. USB shield tabs connect to USB ground. U3 provides 1.1 V for all three DVDD pins using the external-core arrangement in [RP2350 datasheet](https://datasheets.raspberrypi.com/rp2350/rp2350-datasheet.pdf), Fig. 24. FB and PGND go to ground, LX is open, VIN and AVDD are powered. QSPI pads connect internally to the stacked 2 MB flash. The 12 MHz crystal, 15 pF capacitors and 1 kΩ series drive resistor follow the [Raspberry Pi hardware guide](https://datasheets.raspberrypi.com/rp2350/hardware-design-with-rp2350.pdf). Keep core operation within the fixed 1.1 V limits. See also the [U3 regulator](https://www.ti.com/lit/ds/symlink/tlv733p.pdf) and [U4 switch](https://www.ti.com/lit/ds/symlink/tps22919.pdf) data.

**Meter side.** U4 powers a [TRACO TMR 1-0511](https://www.tracopower.com/sites/default/files/products/datasheets/tmr1_datasheet.pdf) regulated 5 V, 1 W isolated converter. Its input pins are 1 negative and 2 positive. Its outputs are 4 positive and 6 negative. ISO_GND returns to SKB pin 37 only. [TLP2361](https://toshiba.semicon-storage.com/info/docget.jsp?did=14229&prodName=TLP2361) optocouplers carry five forward and two reverse signals. Every detector has a local 100 nF bypass. Nominal LED currents are about 4.6 mA from the MCU and 4 mA for the reverse channels.

**Readout.** U5–U9 are [Nexperia 74HCT165PW](https://assets.nexperia.com/documents/data-sheet/74HC_HCT165.pdf) registers. Their TTL thresholds suit the meter's 2.4 V minimum high and weak 6 kΩ source. Use the specified overvoltage-tolerant input family for the 6 V upper extreme. A generic HC part at 5 V can miss a TTL high. J1.33 also feeds [U12](https://assets.nexperia.com/documents/data-sheet/74AHC_AHCT14.pdf) via R4/R12, then U19. The divider puts 6 V at about 5.45 V even with zero source impedance, and 2.4 V through 6 kΩ at about 2.13 V. Verify the low-amplitude PRINT margin on the actual instrument. The independent falling IRQ catches the short 10–30 µs pulse. J1.34 provides the persistent ready level. REP suppresses PRINT, so use single sample for handshaking.

**Commands.** U10/U11 are [TI TPIC6C595](https://www.ti.com/lit/ds/symlink/tpic6c595.pdf) latched open-drain registers. Diagram 9.2 shows the meter's own pull-ups. A stored one sinks the commanded line. A zero releases it. Even 12 Ω at 5 mA drops only 60 mV. Pin 39 emulates a closure to pin 37. For pin 40, R1 and U12 invert a drain to deliver an idle-low, positive pulse. R2 holds outputs disabled by default. R8 and R9 hold POWER and ARM low during MCU reset. U12 also restores positive clock polarity and drives the shared clock through R3.

## Firmware handoff

TP1 through TP8 are BOOT, GND, RUN, GND, SWCLK, SWDIO, GND and 3V3 sense. To force the ROM loader, short TP1 to TP2, momentarily short TP3 to TP4, then release BOOT. The board has no separate debug header.

| GPIO | Signal | Firmware action |
| --- | --- | --- |
| 0 | READ | Input, true serial data from U5 Q7. |
| 1 | CAPTURE | High drives LOAD_N low. Return low to freeze all inputs. |
| 2 | CLOCK | Idle low. Rising edge shifts both chains. |
| 3 | WRITE | Drive the complement of the desired output register bit. |
| 5 | ARM | High enables the drains. Low releases them. |
| 6 | IRQ_N | Falling edge indicates a PRINT pulse. |
| 7 | POWER | High switches USB power to PS1. |
| 9 | COMMIT | Pulse high then low. The falling GPIO edge clocks the output latch. |

1. Start with POWER, ARM, COMMIT, CLOCK and CAPTURE low. Configure forward opto pins for 8 mA drive. Keep ARM low until firmware has written a known command. Only enable PS1 after USB configuration with a sufficient current allocation. Budget for a 500 mA-capable port, verify actual startup and running currents and release ARM before power-down or USB suspend. Check for at least 4.5 V at PS1 input under load.
2. Allow supplies to settle. A conservative starting clock is 100 kHz. With CLOCK low set WRITE, wait 5 µs, raise CLOCK, wait 5 µs and lower CLOCK. Shift 16 zero **register** bits (WRITE high), then pulse COMMIT high for 5 µs and return low. This leaves all commands released and SAMPLE low. Assert ARM only for intentional control.
3. To read, hold CLOCK low, pulse CAPTURE high for 5 µs, return low and wait 5 µs. Read GPIO0 before the first rising clock and before each subsequent rise. Read 40 bits, U5 first. A read changes the command shift contents. It leaves the latched outputs alone. Write a complete 16-bit word before every COMMIT.
4. Wait for pin 35 low before changing commands. Initiate a sample with either a contact closure or a positive pulse, never both. For example, hold the pulse bit set for 1 ms between commits and then clear it. Manual p. 9.4 requires over 10 µs and +3 to +8 V. In remote operation disable REP or explicitly request lockout. Use the low-to-high transition of pin 34 or IRQ_N to identify completion. Allow timeouts longer than the selected integration plus mode and range delays.

Each row below is shifted **left to right**. Entries are J1 pin numbers. A dash denotes a grounded input or unused output.

| Register | Bit 7 | 6 | 5 | 4 | 3 | 2 | 1 | 0 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Read U5 | 1 | 2 | 3 | 4 | 18 | 19 | 20 | 21 |
| Read U6 | 5 | 6 | 7 | 8 | 22 | 23 | 24 | 25 |
| Read U7 | 9 | 10 | 11 | 12 | 26 | 27 | 28 | 29 |
| Read U8 | 13 | 14 | 15 | 16 | – | 30 | 31 | 32 |
| Read U9 | – | – | – | 36 | 35 | 34 | 33 | 17 |
| Write U11 | – | – | – | 50 | 49 | 48 | 47 | 46 |
| Write U10 | 45 | 44 | 43 | 42 | 41 | 40 | 39 | 38 |

Pin 1 is the millions digit. Pins 2–25 form six BCD nibbles in descending decades, each weighted 8, 4, 2, 1. Pins 26/27 give sign, 28/29 function, 30–32 range and 36 overload. Check the meter's range-code and full-scale links against pp. 9.5–9.6 before converting to engineering units. Pin 38 locks out the front panel, 41 requests ratio, 44–46 select integration, 47 low enables autorange and 48–50 select commanded range.

**Manual discrepancy.** Page 9.2 assigns AC to 43 low and resistance to 42 low. The table on 9.9 reverses those labels. The board preserves each independently as FUNC42 and FUNC43. Verify these two modes with leads disconnected before enabling automatic function selection. Both released selects DC. Avoid commanded ranges until the input and overload protection are understood.

## Verification and project files

KiCad 7.0.11 supplied the footprint libraries, board database, zone filling, schematic netlist export, DRC and fabrication plots. The DD-50 and reduced-pad QFN-60 are custom footprints based on the connector drawing and RP2350 Fig. 148. Python builds the project, a local C++ grid router handles the remaining signals around the manually routed USB pair, and ReportLab and PyMuPDF produce the A3 prints. The editable single-sheet schematic and the three-sheet PDF use the same pin definitions. The project uses functional block symbols with passive pins. Connectivity checks do not establish electrical ratings.

- Open `/app/design/SKB.kicad_pro`. The native schematic, board, local symbols, footprints, scripts, fab files, DRC report and validation log are alongside it. To regenerate from the source definitions use `bash fab.sh` there with KiCad 7 Python bindings, g++, ReportLab and PyMuPDF. This overwrites generated files, including any direct edits to the KiCad design.
- KiCad reported zero DRC violations, unconnected pads and footprint errors. Eeschema and PCB connectivity agree on 99 nets and 383 connected pads. Every one of the 426 numbered top Gerber flashes, including unused lands, matched the layout. The smallest continuous empty strip across all layers measures 3.51 mm. Only PS1 and U13–U19 straddle it.
- **netlist.csv** is exported from the saved PCB. The absolute Gerber origin is the upper left corner, with positive X rightward and positive Y upward. Board Y values are negative. J2 pin 5 has two shield pads. Unassigned pins, paste apertures and mechanical holes have no net. TP1–TP8 are copper-only.
- For first bring-up, check for shorts and isolation with power off. Initially leave SKB disconnected. Check both MCU rails and USB enumeration. Exercise switched power, check the isolated 5 V rail against its own return, then verify the clock, output disable and both sample polarities with a fixture. Use isolated probes so the test setup preserves isolation. Compare known readings, sign, range, PRINT timing, overload indication and noise with the front panel before relying on automated measurements.
