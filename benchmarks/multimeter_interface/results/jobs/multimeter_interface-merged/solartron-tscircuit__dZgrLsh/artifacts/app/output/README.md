# Solartron 7075 USB interface

A 100 x 64 mm, 4-layer board that plugs into the 50-way D socket of the meter's parallel BCD interface and connects it to USB through an RP2354A. It reads every output of the interface and drives every command input. No firmware is included; everything needed to write it is below.

**It fits socket SKB on the 70754 Parallel BCD Interface Unit, the pinout in section 9 of the service manual (table on page 9.9). Do not plug it into the bare meter's own socket SK1.** SK1 is also 50-way but its pins differ and one carries +5 V. The board is marked with this warning.

## Check before ordering

1. **Your meter has the 70754 unit**, and its socket SKB is female.
2. **The jackpost thread on SKB.** I assumed 4-40 UNC. The manual does not say.
3. **Clearance behind the meter.** The board extends 9 mm above and 55 mm below the centre line of the D connector, and 50 mm either side. About 11 mm is left under it when mated. I scaled the socket's position from a drawing in the manual, so measure the real one.
4. **Stock.** The D connector (C5402574) had only about 70 in stock at LCSC when I looked.
5. **Part rotation.** `pick_and_place.csv` comes straight from tscircuit, which says it could not verify many rotations against JLCPCB's library. Check them in the assembly preview, above all U1-U18, X1 and L1. L1's dot goes to the end marked with a circle. "K" marks the cathode of each LED.

The board has not been built. The checks listed at the end are on the design files only.

## Ordering

`gerbers.zip`: 4 layers, 1.6 mm FR4, 1 oz outer copper. Smallest track 0.15 mm, smallest gap 0.13 mm, vias 0.3 mm hole in 0.5 mm pad. No impedance control or filled vias. Layer order: `F_Cu`, `In1_Cu` (ground), `In2_Cu` (supplies), `B_Cu`.

J1 is the only part on the underside. J1, J2, J3 and U4 are through-hole.

## Fitting

J1 faces the meter from the underside; J2 (USB-B) faces away from it. The jackscrews are the only fixing. For each: a 4-40 UNC x 1/2 inch screw from the top, through the board, a plain spacer about 5 mm long between board and connector flange, then the flange, into the jackpost on SKB. Without the spacers the screws would pull on the solder joints. The connector shell is not connected to anything on the board.

## How it works

| Block | Parts | Notes |
|---|---|---|
| USB | J2, F1, U3 | 0.5 A resettable fuse, ESD protection |
| Processor | U1, U2, X1, L1 | RP2354A with internal flash, 3.3 V regulator. SW1 = BOOT, SW2 = RESET, J3 = debug |
| Barrier | U13-U17, U4 | Five TLP2362 opto-isolators carry all signals; U4 (F0512S) is an isolated DC-DC converter |
| Meter-side supply | U4, U5 | 12 V regulated down to 5 V |
| Inputs | U6-U10, RN1-RN18 | 40 bits into 74HCT165 shift registers, 4.7k in series, 100k to ground |
| Commands | U11, U12 | 13 open-drain outputs from TPIC6B595 shift registers |

**Isolation.** SKB has a ground pin but no supply pin, so the meter side has to be powered from USB; that is why U4 is there. A 5 mm band without copper on any layer separates the sides, and only U4 and the five optos cross it. This is to break the ground loop from USB. It is **not** a safety barrier: do not rely on it if the meter's interface ground could be at a dangerous voltage.

U4 couples a little switching noise across the barrier through its internal capacitance (as any DC-DC does). If you see noise on the most sensitive ranges, that is the first thing to look at.

**Safe by default.** The command outputs pull low or let go, like the contact closures the manual describes. With the RP2354A unpowered, in reset or not yet programmed they are all released, so the front panel works normally.

## Writing the firmware

| Signal | GPIO | Pin | Use |
|---|---|---|---|
| MISO | 4 | 7 | data from the meter |
| LATCH | 5 | 8 | low = load inputs; rising edge = apply commands |
| SCK | 6 | 9 | SPI0 clock |
| MOSI | 7 | 10 | commands |
| CMD_EN_N | 8 | 12 | low = command outputs enabled |
| STAT LED | 16 | 27 | high = on |

SPI mode 0, most significant bit first, 1 MHz or less. One transfer is 5 bytes:

1. Pulse LATCH low for 2 us, then high. This captures all inputs **and applies the commands sent in the previous transfer.**
2. Transfer 5 bytes with LATCH high.
3. To apply new commands at once, pulse LATCH again.

After reset, send one transfer with the commands you want (normally all zeros), pulse LATCH, and only then take CMD_EN_N low.

**Received**, bit 7 first. Names are `BCDn_w` = weight w of the 10^n digit; the D-connector pin is in brackets.

| Byte | 7 | 6 | 5 | 4 | 3 | 2 | 1 | 0 |
|---|---|---|---|---|---|---|---|---|
| 0 | BCD1_8 (18) | BCD5_8 (2) | DATA_CAN_CHANGE_N (35) | BCD1_2 (20) | BCD5_4 (3) | BCD1_4 (19) | PRINT_LEVEL (34) | BCD6_1 (1) |
| 1 | BCD5_2 (4) | BCD5_1 (5) | BCD4_8 (6) | BCD4_4 (7) | BCD0_4 (23) | BCD0_8 (22) | BCD1_1 (21) | OVERLOAD (36) |
| 2 | BCD4_2 (8) | BCD4_1 (9) | BCD3_8 (10) | BCD3_4 (11) | POL_NEG (27) | POL_POS (26) | BCD0_1 (25) | BCD0_2 (24) |
| 3 | BCD3_2 (12) | BCD3_1 (13) | BCD2_8 (14) | BCD2_4 (15) | RANGE_OUT_2 (31) | RANGE_OUT_4 (30) | FUNC_OUT_OHM_N (29) | FUNC_OUT_AC_N (28) |
| 4 | 0 | LOOPBACK | 1 | 0 | BCD2_1 (17) | PRINT_PULSE (33) | BCD2_2 (16) | RANGE_OUT_1 (32) |

**Sent.** Bytes 0-2 are ignored. A 1 pulls that input to logic 0. For range and integration time work out the code from section 9, then send its complement.

| Byte | 7 | 6 | 5 | 4 | 3 | 2 | 1 | 0 |
|---|---|---|---|---|---|---|---|---|
| 3 | RANGE_CMD_4 (50) | RANGE_CMD_2 (49) | RANGE_CMD_1 (48) | AUTORANGE (47) | FUNC_AC (42) | LOOPBACK | - | - |
| 4 | INT_CMD_1 (46) | INT_CMD_2 (45) | INT_CMD_4 (44) | FUNC_OHM (43) | PANEL_LOCKOUT (38) | SAMPLE_CONTACT (39) | SAMPLE_PULSE (40) | RATIO (41) |

- **Take a reading:** set SAMPLE_PULSE to 1, apply, wait over 1 ms, set it back to 0 and apply. The meter triggers on the rising edge, so expect one stray sample when the USB supply comes up. SAMPLE_CONTACT is the alternative.
- **Know when to read:** poll PRINT_LEVEL and DATA_CAN_CHANGE_N. PRINT_PULSE may be too short to catch by polling. Read twice and compare, in case the data changed between.
- **Test the chain:** byte 4 always has bit 7 = 0, bit 5 = 1, bit 4 = 0. LOOPBACK reads 0 when sent as 1 with outputs enabled, otherwise 1. This works without a meter.
- **Is a meter there?** PRINT_LEVEL and DATA_CAN_CHANGE_N are always opposite with a live meter; both read 0 with nothing connected.

## Bringing up the first board

1. Power it from USB with no meter attached. PWR and LED2 should light. Check 3.3 V across C2, 1.1 V across C7, 5 V across C5.
2. Hold BOOT and tap RESET: a USB drive should appear.
3. Check with a multimeter that nothing connects J1 pin 37 to the USB shell.
4. Run the chain test, then plug into the meter.
5. After ten minutes, feel U5. I estimate 0.3 W, 0.45 W at worst, so warm is normal and too hot to touch is not.

## Tools

- **tscircuit 0.0.3386**, as requested: schematic, layout, copper pours, Gerbers. Parts were imported by LCSC number with tscircuit's own importer.
- **tscircuit's capacity autorouter** found the signal tracks. By default it put signals and supply tracks on the inner layers, so `router.ts` limits it to the outer two, connects supplies to the planes first, and lays the crystal tracks by hand.
- **gerber-to-svg** draws the copper pages of `pcb.pdf` from the Gerbers, and is also behind the bare-board test. It shares no code with tscircuit, so it shows what the factory will see.
- **pdfkit** makes the PDFs. tscircuit's own schematic PDF is a low-resolution bitmap.

To regenerate from `/app/design` (needs Node, Bun and Python 3): `npm install`, `npm run build`, `npm run export`, `npm run check`. The routing is kept in `routes.json` and is only recomputed if the placement, netlist or `router.ts` changes.

I changed two imported footprints. The opto-isolator pads were shortened, because as supplied they left only 4.3 mm across the barrier. The D connector's 0.79 mm holes, drawn as ovals that came out malformed in the drill file, are now round 0.9 mm holes.

## Checks run

| Check | Result |
|---|---|
| tscircuit build, all built-in checks | 0 errors. Warnings remain: J2 and J3 "not facing the board edge" (they are vertical), non-standard sheet sizes, some tracks at odd angles |
| tscircuit shorts check | none |
| Separate clearance and connection check on the layout | 133 nets, none open, smallest gap 0.13 mm |
| Bare-board test on the finished Gerbers and drill file against `netlist.csv` | no opens or shorts; 523 pads and 667 holes in place |
| Isolation band | 5 mm clear on all four layers; no net on both sides |
| Does the bare-board test catch faults? | yes: a wrong net, a missing plane and a bridged barrier were each detected |
| All 50 connector pins against the manual, page 9.9 | match |

Not done: circuit simulation, a thermal test, or a 3D fit check against a real meter.
