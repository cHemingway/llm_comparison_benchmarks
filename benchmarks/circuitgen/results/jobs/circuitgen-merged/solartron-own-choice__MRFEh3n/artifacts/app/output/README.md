# Solartron 7075 isolated USB interface (RP2354A)

A 98 x 67 mm, 4-layer board that plugs onto the 50-way D connector of the Solartron 7075, reads every
measurement and controls function, range, integration time and triggering over USB.

**Status:** the design is complete and passes KiCad's checks, but no board has been built or tested, and no
firmware has been written. Read "Check before ordering" first.

## Check before ordering

1. **Your meter needs the 70754 Parallel BCD Interface Unit.** The 50-way socket described in section 9 of the
   manual is **SKB on that unit**. The board carries the matching plug. The voltmeter's own connector, SK1, has
   different signals: do not plug this board into it.
2. **Fit around the connector.** I set the position from the photograph in the manual: SKB near the top edge of the
   unit, wide row (pins 1-17) uppermost. The board hangs down from it. It reaches 9 mm above the connector's centre
   line, 58 mm below, and 49 mm to each side. Measure that nothing on the rear panel is in the way.
3. **Jackscrew thread.** The manual does not give it. 4-40 is usual and M3 is possible; the 3.1 mm holes take either.
4. **Pins 42 and 43.** The manual contradicts itself: p. 9.2 says pin 43 low selects AC and pin 42 low selects ohms;
   p. 9.9 says the reverse. The board drives them separately, so firmware can settle it. Try each one on
   the real meter and read back the function outputs (pins 28 and 29).
5. **Stock of the D connector.** LCSC had 66 of DD50P364TXLF on 2026-12-23. Do not substitute DD50P**064**, which has
   solder cups. The other parts I rechecked that day had over 1,500 in stock.

## How it works

```
USB-B - fuse - ESD - RP2354A ==6 x TLP2361 optocoupler== shift registers - 50-way plug - meter
                 \-- 5 V ----== isolated 5 V converter ==-- meter-side supply
```

- **USB side:** USB-B socket J1, 500 mA resettable fuse, ESD protection, 3.3 V regulator and the RP2354A. The
  RP2354A has 2 MB of flash inside, so there is no flash chip. SW1 is BOOTSEL, SW2 is RESET, J2 is the debug port.
- **Barrier:** six optocouplers (U5-U10) and one isolated converter (U4). SKB has no supply pin, so the
  meter-side logic is powered from USB through U4. Nothing else crosses.
- **Reading:** five 74HCT165 registers take all 36 meter outputs. HCT parts are used because the meter's TTL
  only guarantees 2.4 V for a high.
- **Control:** two TPIC6B595 registers with open-drain outputs. They pull a line low or let go; the 4.7k
  pull-ups in the 70754 make the high level. SAMPLE PULSE (pin 40) needs a positive pulse, so Q2 drives it to 5 V.
- **Safe when off:** with USB unplugged, in reset, or with nOE high, every command line is released and the
  front panel works normally.

### RP2354A pins

| GPIO | Signal | Notes |
|---|---|---|
| 0 | MISO | SPI0 RX |
| 6 | SCK | SPI0 SCK |
| 7 | MOSI | SPI0 TX |
| 1 | LATCH | low = load inputs, rising edge = update outputs |
| 8 | nOE | low = command outputs enabled |
| 9 | nDRDY | low = PRINT level (pin 34) high, a new reading is ready |
| 25 | status LED | high = on |

Use SPI mode 0, 8 bits, MSB first, at 2 MHz or less.

### One transfer = 7 bytes

1. Pulse LATCH low for at least 1 us, then high. This captures the inputs **and** applies the commands sent in the
   previous transfer.
2. Exchange 7 bytes. The first five sent are ignored, the last two are the new commands.
3. To apply the new commands at once, pulse LATCH again.

Received bytes (bit 7 first; the number in brackets is the D connector pin):

| Byte | 7 | 6 | 5 | 4 | 3 | 2 | 1 | 0 |
|---|---|---|---|---|---|---|---|---|
| 0 | OVERLOAD (36) | 8e5 (2) | 8e1 (18) | PRINT LEVEL (34) | 1e6 (1) | DATA CAN CHANGE (35) | 4e1 (19) | 4e5 (3) |
| 1 | 4e0 (23) | 8e0 (22) | 1e1 (21) | 2e1 (20) | 2e5 (4) | 1e5 (5) | 8e4 (6) | 4e4 (7) |
| 2 | POL - (27) | POL + (26) | 1e0 (25) | 2e0 (24) | 2e4 (8) | 1e4 (9) | 8e3 (10) | 4e3 (11) |
| 3 | RANGE 2 (31) | RANGE 4 (30) | FUNC B (29) | FUNC A (28) | 2e3 (12) | 1e3 (13) | 8e2 (14) | 4e2 (15) |
| 4 | always 1 | always 1 | PRINT PULSE (33) | RANGE 1 (32) | 2e2 (16) | 1e2 (17) | always 0 | always 0 |
| 5, 6 | the two command bytes sent last time | | | | | | | |

"4e5" is the BCD weight 4 x 10^5. The fixed bits in byte 4 and the echoed bytes 5 and 6 let firmware check the link.
PRINT LEVEL and DATA CAN CHANGE are opposites; if both read 0, the meter is off or disconnected.

Command bytes, **1 = pull the line low** (SAMPLE PULSE: 1 = 5 V):

| Byte | 7 | 6 | 5 | 4 | 3 | 2 | 1 | 0 |
|---|---|---|---|---|---|---|---|---|
| 5 | RANGE 4 (50) | - | - | - | RANGE 2 (49) | RANGE 1 (48) | AUTORANGE (47) | INTEG 1 (46) |
| 6 | FUNC A (42) | FUNC B (43) | INTEG 4 (44) | INTEG 2 (45) | RATIO (41) | SAMPLE PULSE (40) | SAMPLE CONTACT (39) | LOCKOUT (38) |

- Integration time as levels on pins 44, 45, 46: 011 = 1 ms, 100 = 20 ms, 101 = 100 ms, 110 = 1 s, 111 = 10 s.
- Pin 47 low = autorange; high = the range set on pins 48-50. Pin 38 low = front panel locked out.
- Trigger with pin 39 low, or a pulse longer than 10 us on pin 40.
- **At power-up the command registers hold random data.** Keep nOE high until one full command word has been latched.

## Mechanics and assembly

- J3 (plug) is on the bottom, facing the meter. J1 (USB-B) and all other parts are on the top.
- Two screws of about 12 mm go through the board and the connector flange into SKB's jack sockets. They are the
  only fixing. By my estimate the board sits about 11.5 mm from the panel. The flange is about 5.4 mm below the
  board, so tighten gently or put 5 mm spacers on the screws between board and flange.
- Trim the leads of U4, J1 and J2 on the meter side, and insulate them if the panel is close.
- **Fit L1 the right way round.** Raspberry Pi specifies this exact inductor because its winding direction affects
  the core regulator. Its dot follows their reference layout; check it against their hardware design guide.
- Board: 98 x 67 x 1.6 mm, 4 layers. Order of copper: `F_Cu`, `GND_Cu` (g1), `PWR_Cu` (g2), `B_Cu`. Smallest track
  0.15 mm, smallest gap 0.13 mm, smallest hole 0.25 mm. No controlled impedance.
- Space is tight round U1: C5 has no printed reference (it is beside C4, same value), and the C9 label sits nearer to
  C11 (also the same value). Page 7 of `pcb.pdf` shows every body with its reference.
- For machine assembly, `/app/design/assembly/positions.csv` has the placements. Check the rotations in the
  assembler's preview, as their zero angle often differs from KiCad's.
- First test without the meter: 3.3 V on C3, about 5 V on C28, D2 lit. To load firmware, hold BOOTSEL, press RESET,
  release BOOTSEL.

## Tools

- **KiCad 10.0.9** because it is free, scriptable, has the RP2354A and most other parts in its library, and
  checks the layout against the schematic. The schematic and placement are generated by the Python scripts in
  `/app/design/scripts`.
- **My own router** (`router.py`). Freerouting could not finish this board, so I wrote a small two-layer grid router.
- The copper round the RP2354A's core regulator, crystal and decoupling follows Raspberry Pi's published RP2350A
  minimal board. No existing design of this meter interface was looked for or used.
- Parts come from KiCad's library where it has them. I drew four parts from their datasheets: the 50-way plug, the
  vertical USB-B socket, the isolated converter and the TPIC6B595 symbol. Every part has an LCSC number.
- `scripts/build.sh` rebuilds everything, and stops if the design rule check finds anything.

## What was checked

| Check | Result |
|---|---|
| KiCad electrical rules | 0 errors, 1 warning (Q1's symbol differs from the library copy; cause not found, its pins are right) |
| KiCad design rules, with schematic comparison | 0 violations, 0 unconnected |
| Isolation rule itself | a deliberately misplaced track was caught |
| Board against schematic, pad by pad | 585 pads, 0 differences |
| Copper gap across the barrier, measured on each layer | 3.68 mm at U4, 4.8 mm elsewhere by rule |
| `netlist.csv` against the Gerber and drill files | 550 pads, 0 differences |

## Limits and remaining doubts

- **The isolation is for noise, not for safety.** Do not rely on it to protect people or the computer from mains or
  high voltage. The meter-side ground is the meter's logic earth.
- U4 passes some switching noise through its internal capacitance. If readings become noisier with the
  board fitted, look there first.
- The pinout of 5 V isolated converters varies between makers. Replace U4 only with one that has the same pins.
- Compare the plug, USB socket and U4 with a 1:1 print of the board before soldering.
