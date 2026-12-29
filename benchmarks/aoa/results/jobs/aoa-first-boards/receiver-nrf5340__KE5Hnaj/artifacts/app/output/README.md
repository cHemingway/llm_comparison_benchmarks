# Bluetooth angle-of-arrival receiver

One 160 x 160 mm, 4-layer board. It receives the constant tone extension (CTE) of a Bluetooth tag on eight antennas and gives firmware the IQ data to compute azimuth and elevation up to 60° from straight ahead. The antennas are on the top side, which faces the tag. All parts are on the bottom side.

## How it works

```
8 patches (top) -> pi matching -> eight equal 50 ohm feeds -> SP8T switch U2 -> 0R link R10 -> nRF5340 U1
                                                                             \-> R11 (not fitted) -> SMA J4 (LibreVNA)
nRF5340 -- USB data --> USB-C J1          nRF5340 -- UART --> ESP32-C3 module U5 -> WiFi
USB-C 5 V or external 5 V (J2) -> 3.3 V regulator U4
```

| Block | Choice | Why |
|---|---|---|
| Antennas | 8 circularly polarised patches on a 128 mm circle, all identical and turned the same way | A circularly polarised patch receives a linear tag at any orientation. Identical elements keep phase differences down to geometry. |
| Radio | nRF5340 (QKAA), Nordic reference circuit no. 2 | Runs the CTE receiver. The DC/DC inductors are left out: the converters stay off. |
| Switch | SKY13418-485LF, one SP8T | One switch gives every antenna the same path. |
| WiFi | ESP32-C3-WROOM-02-N4 | Certified module. Its antenna hangs 6 mm over the board edge, as Espressif recommends. |
| Board | JLC04161H-7628, 1.6 mm, lead-free HASL | JLCPCB's standard, cheapest 4-layer build. L1 to L3 gives the patches 1.28 mm of height. |

### Antennas

* Patch 28.5 x 28.5 mm, two opposite corners cut by 3.7 mm, fed 7.5 mm from the centre by a plated hole.
* The patches are on L1. L2 is empty under them and L3 is the ground plane. The plane separates the patches from the parts and feeds on L4.
* Simulated on the board copper with openEMS (0.5 mm mesh): reflection -14.6 / -17.4 / -14.8 dB worst case at 2402 / 2441 / 2480 MHz, coupling -20 dB or lower.
* Feeds: 69.5 mm each, equal within 0.02 mm. The matching networks have the same layout on all eight.
* The two ground vias at each patch centre sit where the patch voltage is zero. They ground the matching parts.

### Expected angle error

My own estimator uses only positions, order and one phase reference. Averaged over 0 to 60° elevation, all azimuths, six tag polarisations and three channels:

| Case | Mean error |
|---|---|
| No noise | 3.0° |
| 20 dB signal-to-noise ratio | about 3.7° |

These figures use the simulated antenna array with ideal, equal feeds. A different estimator will give different numbers. Errors are largest near 60°, and rise to about 6° at 15 dB.

The switching order in `array.json` walks round the circle (A1, A3, A5, A7, A8, A6, A4, A2). In my test with noise at 20 dB it gave the lowest error of four orders (3.7° against 4.0 to 4.2°).

### Power

* USB: VBUS -> Q1 (P-channel MOSFET) -> 5 V rail. External: J2 -> D2 (Schottky) -> 5 V rail.
* External 5 V turns Q1 off. Q1's body diode and D2 both point into the rail, so neither input can feed the other.
* External supply: 5 V ±5 %, 1 A. D1 clamps spikes and D2 blocks reversed polarity. **Do not use more than 5.5 V.**
* U4 is good for the ESP32-C3's 345 mA WiFi peaks. C3 is tantalum because the AMS1117 needs its series resistance.

## Notes for firmware

| Signal | nRF5340 pin | Notes |
|---|---|---|
| SEL2 / SEL1 / SEL0 | P0.24 / P0.26 / P0.28 | Antenna number minus 1, in binary (SEL2 = 4). Use as DFEGPIO. |
| MANUAL | P1.08 | High: SW2 is selecting the antenna, leave SEL as inputs. |
| UART TX / RX to ESP32-C3 | P0.00 / P0.01 | ESP pins IO20 / IO21 |
| RTS / CTS | P0.13 / P0.16 | ESP pins IO4 / IO5 |
| ESP_EN / ESP_BOOT | P1.02 / P0.09 | **Open drain only** (pull-ups are on the board) |
| Status LED | P0.19 | High = on |

* P0.00 and P0.01 are also the 32.768 kHz crystal pins. No such crystal is fitted: use the calibrated RC oscillator (LFRC). Set the 32 MHz crystal's internal load capacitors for 8 pF.
* The switch settles in 2.2 µs at most (1.5 µs typical). Use 2 µs switch slots and take samples late in the sample slot. 1 µs slots are too short for this switch.
* Keep all three DC/DC converters disabled.

### Programming

* **nRF5340:** J3, 10-pin 1.27 mm Cortex debug connector (J-Link or a Nordic development kit). SW1 is reset.
* **ESP32-C3:** J5 with a 3.3 V USB-UART adapter. Hold SW4 (BOOT), tap SW3 (RESET), then flash. The nRF5340 can also do this itself through the same lines.

## Tuning the antennas with a LibreVNA

1. Move the 0R link from R10 to R11. It is the next pair of pads.
2. Power the board, because the switch needs 3.3 V. Hold the nRF5340 in reset with SW1, or use firmware that respects MANUAL.
3. Set SW2-4 (MAN) on. Choose the antenna with SW2-1 to SW2-3 (weights 4, 2, 1); the table is printed on the board. All off = A1.
4. Calibrate the VNA at the end of its cable. The path to the antenna adds about 80 mm of line and the switch, roughly 1 to 1.5 dB each way. That makes S11 look 2 to 3 dB better than it is.
5. For a truer reference, remove R10x of one antenna and use port extension to move the reference to its open pads.
6. Aim for the S11 dip centred on 2440 MHz.

| What you see | What to do |
|---|---|
| Good match, centred | Nothing. 0R in R10x, C10x and C20x empty. |
| Dip too high in frequency | Fit a small capacitor at C10x (0.3 to 1 pF). |
| Dip too low, or wrong depth | Change R10x to an inductor or capacitor, and use C20x. Work it out from the Smith chart. |

**Fit the same values on all eight antennas.** Different values shift the phase and cost more accuracy than a slightly poor match. Return the link to R10 when finished.

## Ordering at JLCPCB

* Upload `gerbers.zip`, `bom.csv` and `cpl.csv`. 5 boards, 4 layers, 1.6 mm, **stackup JLC04161H-7628**, lead-free HASL, Economic assembly on the bottom side.
* Ask for **no copper thieving or balancing** on L1 and L2. Extra copper near the patches detunes them.
* Estimated cost: **$31.66 per board** (`cost.csv`), without shipping and tax.
* ENIG adds about $2.8 per board. It gives flatter pads for U1 and U2.
* The ESP32-C3 module and the USB-C connector overhang the board edge. JLCPCB may add a process rail; accept it.

## Case

`case/` holds a back shell, a front bezel (172 x 166 mm, for a Prusa Mini+) and a STEP file of both. The front is open over the antennas, so the case should not detune them. Use four M2.5 x 10 to 12 mm self-tapping screws. The printed parts have not been test-fitted.

## Checks done

* KiCad: electrical and design rule checks show no errors. The remaining warnings are silkscreen at the connector edges.
* Copper read back from the Gerbers with a second program: 62 nets, no opens, no shorts.
* openEMS model of the array built from the finished board copper, including the ground vias.

## Still to check

* **Part rotations:** check every part in JLCPCB's placement viewer, above all U1, U2, U3, U4, Q1, C3 and U5. The angles in `cpl.csv` follow common rules and were not checked against JLCPCB's library.
* **Prices and stock:** checked in December 2026. Check U1 and U2 again before ordering.
* **Antenna frequency:** er varies between batches. A 0.25 mm patch size error moves the resonance about 20 MHz. Measure one board before building more.
* **nRF5340 radio match:** values are Nordic's. Check output power and sensitivity on the first board.
* **WiFi interference:** WiFi shares the 2.4 GHz band. Schedule WiFi transmissions outside the CTE reception.
* **Regulator heat:** about 0.7 W during long WiFi transmissions.
* No hardware has been built or measured.

## Source files

`/app/design`: `kicad/` (project), `scripts/` (`gen_sch.py`, `gen_fp.py`, `build.sh`, `export.py`, `cost.py`, `case.py`, `gerber_check.py`), `em/` (openEMS models and estimator).
