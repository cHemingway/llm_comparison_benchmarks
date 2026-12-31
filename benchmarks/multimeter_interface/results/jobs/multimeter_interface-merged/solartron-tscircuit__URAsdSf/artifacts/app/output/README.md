# Solartron 7075 • 70754 SKB to USB • A1

This is a USB-powered hardware design for the **50-contact SKB socket on the fitted 70754**. It captures every output and controls all 13 input lines. All 50 contacts are used. The board carries an RP2354A with 2 MB of internal flash. Firmware and host software are outside this hardware release. A newly assembled board needs programming before it will communicate with the meter.

## Fabrication and fit

Order one **118 × 52 mm, four-layer, 1.6 mm FR-4** PCB per instrument. Use flat ENIG finish, 1 oz finished outer layers, 0.5 oz inner layers, green solder mask on both faces and tented vias. Use a process capable of 0.125 mm clearance, 0.15 mm lines, 0.25 mm plated drills and 0.09 mm solder mask webs. Prefer a stack with about 0.12 mm from L1 to L2 for the short full-speed USB pair. Confirm impedance with the fabricator if required. No controlled-impedance test or field solution has been performed.

| Order from top | Artwork | Content |
| --- | --- | --- |
| L1 | 7075-L1.GTL | Components and signals |
| L2 | 7075-L2.G1 | Split ground |
| L3 | 7075-L3.G2 | Split 5 V isolated and 3.3 V USB-side supplies |
| L4 | 7075-L4.GBL | Solder side and signals |

All copper files use positive images. The inner layers include explicit antipads. GKO is the profile centreline. GTS/GBS are mask openings, GTO/GBO are legends and GTP is the top stencil. The plated and unplated Excellon files are separate, in decimal mm. The lower left of the top view is (0,0), with positive Y up. The copper prints in pcb.pdf use that same view. Sheet 02 shows the actual underside, and sheet 07 is a 1:1 fit gauge when printed without scaling. Print both PDFs on A3.

* J1 is an [Amphenol L717DD50PU](https://www.amphenol-cs.com/product/l717dd50pu.html) straight male DD50 on the **bottom**, centred at (38,28). The wide row has pins 1–17, then 18–33, then 34–50. Pin 1 is on the right in the top copper view and on the left looking into the plug. Use the plug variant with clear flange holes. The only NPTHs are the two 3.4 mm jackscrew passages, 61.10 mm apart.
* J2 is the [TE 5787834-1](https://www.te.com/en/product-5787834-1.html) vertical type B socket on the **top**. Both shell tabs go to USB ground. The layout uses the [TE-specific vertical hole pattern](https://raw.githubusercontent.com/KiCad/kicad-footprints/master/Connector_USB.pretty/USB_B_TE_5787834_Vertical.kicad_mod). J2.5 and J2.6 identify the two physical shield tabs.
* **Before ordering hardware**, use the gauge to check the envelope on the actual rear panel. From the SKB centre the board extends 38 mm left, 80 mm right, 24 mm up and 28 mm down, viewed with row 1 uppermost from the USB side. Verify socket gender, orientation, thread, usable engagement and flange spacing. Obtain two through-jackscrews matching that instrument and use rigid spacers under the PCB at the ears if the flange has a gap. Fasteners and spacers are mechanical accessories, excluded from the PCB BOM. Check solder tails clear the chassis and the USB shield cannot touch it.
* Reflow the top SMT first. U1 needs a soldered centre pad, with four paste windows and nearby ground vias. Inspect the 0.4 mm pitch pins and centre joint. OK1 and OK2 face the opposite direction to OK3–OK7. Fit PS1 pin 1 toward USB, with no pins 3 or 5. Hand-solder J1, J2, J3, J4 and PS1. Use the assembly drawings for parts without screen labels.
* The BOM uses ohms for bare resistor numbers. Blank LCSC fields mean source by exact MPN. Verify package and stock at purchase. In particular, use Nexperia's overvoltage-tolerant **HCT** input registers and the PW TSSOP version of both output registers. The design folder includes smt-placement.csv for the 77 SMT parts. Rotation is CCW from pin 1 upper left for ICs, lower left for the crystal and left for two-terminal parts. Match the supplied pin-1 coordinates to the assembly service's library.

## Electrical operation

The supplied Solartron service manual, section 9, is the source for the interface. SKB pin 37 is the only meter logic return. Neither it nor any command or measurement net is tied to USB ground. The board provides functional noise isolation only. Do not rely on it as a protective insulation barrier for hazardous voltages. Grounded scopes, shield contact with the instrument or other cables can bypass it. Capacitive coupling through the converter and optical parts remains possible.

U2 generates 3.3 V from VBUS. U3 generates 1.1 V from that rail for DVDD. This uses the external-core arrangement in the [RP2350 family datasheet](https://datasheets.raspberrypi.com/rp2350/rp2350-datasheet.pdf), §6.3, Fig. 24. FB and PGND go to USB ground, VIN and AVDD get 3.3 V, and LX is open. Set VREG.HIZ after reset. The [hardware design guide](https://datasheets.raspberrypi.com/rp2350/hardware-design-with-rp2350.pdf) informed the 12 MHz ABM8 clock, 15 pF loads, 1 kΩ drive resistor and 27 Ω USB series resistors. D1 and D2 provide low-capacitance ESD suppression.

The [TPS22919](https://www.ti.com/lit/ds/symlink/tps22919.pdf) load switch defaults off. After USB configuration GP0 enables [PS1](https://www.tracopower.com/products/tmr1.pdf), a regulated 5 V to 5 V isolated 1 W converter with no minimum load. It needs at least 4.5 V at its input. Allow for cable and switch drop. L2 and L3 have a 3.2 mm plane gap. Only PS1 and seven [TLP2361 optocouplers](https://www.lcsc.com/product-detail/C107626.html) bridge the domains. The 470 Ω forward and 910 Ω return resistors target about 3.8 mA at 1.5 V LED drop.

Meter output highs can be as low as 2.4 V or as high as 6 V from a 6 kΩ source. [74HCT165PW](https://www.nexperia.com/product/74HCT165PW) provides TTL thresholds and inputs tolerant to 15 V. The weak meter lines drive logic inputs only. U12, a [74AHCT04](https://www.nexperia.com/product/74AHCT04PW), buffers the two optical return LEDs and supplies the positive SAMPLE pulse. [TPIC6C595](https://www.ti.com/lit/ds/symlink/tpic6c595.pdf) outputs sink or release the low-true lines. The meter supplies the high state through its own 4.7 kΩ resistors on PCB 22, diagram 9.2 and parts list 9.19. Pin 39 has its own contact-sensing network. R17 holds the local trigger inverter input high when released.

## Firmware contract

J3 pins 1–6 are 3V3 reference, SWCLK, GND_USB, SWDIO, RUN and GND_USB. For USB ROM boot, short J4 during a reset via J3 pins 5–6, then release J4. Leave J4 open for normal boot. Avoid powering the board through the debug header.

| GPIO | MCU net | Operation |
| --- | --- | --- |
| 0 | ISO_ON | High enables meter-side power |
| 1 | READ | U9 serial Q7, true polarity |
| 2 | IRQ | True PRINT pulse from SKB 33, rising-edge interrupt |
| 3 | LOAD | High asserts parallel load on all five receivers |
| 4 | SHIFT | Falling MCU edge clocks both chains |
| 5 | TX | Inverted at DIN, so drive low to shift a one |
| 6 | LATCH | Falling MCU edge copies command bits to output latches |
| 7 | DRIVE | High enables the sinks |

Start with DRIVE and ISO_ON low. Use 8 mA GPIO drive strength for the LED channels. Set SHIFT and LATCH high, LOAD low. Configure USB for sufficient bus current before enabling PS1. Allow the rails to settle and ignore startup IRQ edges. Start at 50 kHz with at least 2 µs of data setup and hold. Load and latch a zero command with DRIVE low before enabling outputs. Disable DRIVE before removing isolated power. Verify suspend current and shut down PS1 on USB suspend.

**Read.** Pulse LOAD high for at least 2 µs then low, wait 2 µs, and read the first bit before the first clock. Sample 40 bits, returning SHIFT high after each falling edge. Four leading zeros precede SKB 36 down to SKB 1. In a 40-bit MSB-first accumulator, bit n−1 is SKB pin n. The clock also shifts the command registers. Keep LATCH stable during reads and always shift a complete new command before latching.

| SKB | Meaning |
| --- | --- |
| 1 | Millions bit |
| 2–25 | Six BCD decades from 10⁵ to 10⁰, each in 8, 4, 2, 1 order |
| 26, 27 | Positive and negative flags |
| 28, 29 | Function, DC 11, AC 01, ohms 10, check 00 |
| 30–32 | Range weights 4, 2, 1. Select the decoding table for the fitted links on pp. 9.5–9.6 |
| 33–36 | PRINT pulse, PRINT level, active-low DATA CAN CHANGE, overload |

**Write.** Send bits 15 through 0 and pulse LATCH high to low to high. A stored one sinks its command line, except bit 2 which produces a positive SAMPLE via U12. The zero word releases all commands. With drives enabled, bit 9 set explicitly selects autorange.

| Command bits | SKB pins in the same order | Function |
| --- | --- | --- |
| 15–13 | — | Shift zeros |
| 12–10 | 50, 49, 48 | Range 4, 2, 1 |
| 9 | 47 | Low enables autoranging |
| 8–6 | 46, 45, 44 | Integration 1, 2, 4 |
| 5, 4 | 43, 42 | Function per p. 9.2 |
| 3 | 41 | Ratio |
| 2 | 40 | Positive SAMPLE pulse |
| 1 | 39 | Contact SAMPLE to pin 37 |
| 0 | 38 | Front panel lockout |

Follow pp. 9.2–9.9 for remote enable, range and timing. The connection table's AC/ohms wording conflicts with the dedicated function table, so retain raw 42/43 control and verify with the display. Use just one SAMPLE method. A 1 ms assertion of bit 2 followed by a second latch with that bit clear exceeds the >10 µs requirement on p. 9.4. Capture after PRINT and respect pin 35 before changing commands. PRINT_P lasts 10–30 µs, so use IRQ instead of relying on the shifted pulse bit. REP suppresses both PRINT signals. Integration can take 10 s plus settling and ranging delays.

## Verification and reproduction

The design is a fabrication candidate. It has not been assembled, fitted to a particular meter or bench-tested. On the first board check isolation and continuity unpowered, then check 3.3 V, 1.1 V, ROM enumeration and the switched 5 V with SKB disconnected. Check startup for spurious pulses and lockout. Exercise all bits with a logic fixture using pull-ups for open drains. Confirm the shared clock has clean edges at the remote registers, then compare a known low-voltage reading in LOCAL before trying remote commands. Measure noise against a disconnected baseline.

The reproducible source is in /app/design. **tscircuit 0.0.3386** renders the components, nets, library 0402/0603 lands and custom footprints in board.tsx to source.json. extract.py joins physical pad ports to source nets and checks them against the declarations. A C++17 grid router handles the outer layers around the fixed USB geometry. copper.py adds the split planes and two paddle ground spokes. fab.py exports finished.json, RS-274X, drills and CSV data. ReportLab prints the assembly, schematic and copper directly from the same model. Gerbonara reads the CAM back independently and Shapely and NetworkX check connectivity.

The final run covered 82 parts, 424 lands including 44 unconnected lands, 380 entries on 99 named nets, 242 vias, 68 through pads and two NPTHs. Every named net formed one connected copper group with no shorts. Minimum computed copper separation was 0.141 mm at the QFN corners. These geometric checks cannot verify assembly tolerances, component behaviour or the meter's installed options.

For a rebuild use Node 22.24.0, Python 3.12, g++ 13 and DejaVu Sans fonts on Linux. In /app/design run the following commands.

```sh
npm ci --legacy-peer-deps
uv venv --python 3.12 .venv
. .venv/bin/activate
uv pip install -r requirements.txt
./build.sh
```

The PDFs and CAM are regenerated in /app/output. Keep this README with them.
