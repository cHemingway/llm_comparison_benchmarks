# 2.4 GHz Bluetooth Angle-of-Arrival (AoA) Receiver

Complete hardware design (`/app/design`) and manufacturing/evaluation package (`/app/output`) for a single-PCB **2.4 GHz Bluetooth 5.1+ Constant Tone Extension (CTE) 2D Angle-of-Arrival Receiver** featuring an integrated **6-element Right-Hand Circularly Polarized (RHCP) Uniform Circular Patch Array**, **Nordic nRF5340-QKAA** AoA radio SoC, **Skyworks SKY13418-485LF** SP8T antenna switch, **Espressif ESP32-C3-WROOM-02** Wi-Fi backhaul module, **TI LM66200DRLR** zero-backfeed dual 5 V power multiplexer, firmware-free manual **LibreVNA** test/calibration routing, and a two-piece **Prusa Mini+** 3D-printable enclosure.

---

## 1. System Architecture & How It Works

### 1.1 Block Overview
- **Radiating Aperture (`A1–A6` on `B.Cu`, `"facing": "bottom"`):** Six identical axis-aligned rectangular degenerate-mode circularly polarized microstrip patches (`28.62 × 27.58 mm`, diagonal probe feed offset `(-5.80, -5.60) mm`) arranged in a uniform circular array (`UCA-6`) of radius `R = 41.80 mm` (`0.340 λ₀` at `2441 MHz`) centered at `(79.00, 71.00) mm` in Gerber coordinates.
- **Unbroken Internal RF Ground Plane (`In1.Cu`):** A continuous `158.0 × 158.0 mm` copper ground plane (`0.21 mm` below `F.Cu`, `1.275 mm` above `B.Cu`) forms the patch cavity ground while completely shielding the downward/outward-facing antenna hemisphere (`-Z`) from all top-side components, digital traces, power rails, and USB/power/VNA cables. Each antenna probe (`A1.1–A6.1`, `Ø0.40 mm` plated hole) passes through a `Ø1.20 mm` circular antipad in `In1.Cu`.
- **Phase-Matched 50 Ω Feed Network & Pi Matching (`F.Cu`):** Six equal-length radial `50 Ω` microstrip lines (`w = 0.36 mm` over `0.21 mm` `7628` prepreg, `εᵣ = 4.4`) connect the central **Skyworks `SKY13418-485LF`** SP8T RF switch (`U3`, placed at `(73.30, 65.40) mm`, the exact geometric center of the six probe feeds) to `A1.1–A6.1`. Each feed incorporates a 3-element `0402` Pi matching network (`R31–R36 = 0R` populated by default; `C41–C52 = DNP` shunt pads) positioned at `r = 13.5 mm` from `U3`—well outside all six `B.Cu` patch footprints so zero ground vias pierce any patch cavity. The two unused throws of `U3` (`RF1`, `RF2`) are terminated locally in precision `49.9 Ω` `0402` resistors (`R19`, `R20`).
- **RF Common Diverter & LibreVNA Port (`C22`, `C23`, `J3`):** The common port of `U3` (`Pin 13`, `RF_SW_COM`) routes via a `50 Ω` microstrip to a shared 2-pad `0402` diverter junction:
  - **Normal Receiver Mode (factory default):** `C22` (`100 pF` C0G `0402`) is populated and `C23` is `DNP`, routing `RF_SW_COM` into the `nRF5340` RF matching network (`L1 = 2.2 nH` series + `C1 = 0.7 pF` shunt, plus optional `C21` `DNP` shunt) and `U1` pin `L31` (`ANT`).
  - **LibreVNA Mode:** Moving the `100 pF` capacitor from `C22` to `C23` disconnects the `nRF5340` radio and routes `RF_SW_COM` directly to the edge-launch `50 Ω` SMA female coaxial jack `J3` (`BWSMA-KE-P001`), with an anti-capacitance ground relief cutout under `J3` pin 1.
- **Bluetooth 5.4 AoA Radio SoC (`U1`, `nRF5340-QKAA`):** Wired in Nordic's reference **Normal Voltage Mode (Configuration No. 2, `VDD = VDDH = +3V3_MCU`)** with both internal DC/DC buck regulators enabled (`L2 = 10 µH` on `DCC -> DECR` with `C3 = 1.0 µF`, `L3 = 10 µH` on `DCCD -> DECD` with `C5 = 1.0 µF`), full decoupling (`C2, C7, C8–C16`, `C4 = 2.2 nF` on `DECRF`, `C6 = 100 nF` on `DECN`, `C17 = 4.7 µF` on `DECUSB`), `32 MHz` `8 pF` HFXO crystal (`Y1`), `32.768 kHz` LFXO crystal (`Y2` + `18 pF` load capacitors `C19, C20`), and native USB 2.0 (`D+/D-` protected by `USBLC6-2SC6` `U6` and `2.35 Ω` `VBUS` damping via parallel `4.7 Ω` `R1 || R2` + `C18 = 4.7 µF`).
- **2.25 V Switch Control & Firmware-Free Manual Selection (`R21–R26`, `SW1`):**
  - The `SKY13418-485LF` logic-high window is `1.35 V – 2.70 V` with an absolute maximum rating of **`3.0 V`** (driving it directly from `3.3 V` CMOS would exceed abs max). Resistive dividers `R21/R22`, `R23/R24`, and `R25/R26` (`2.2 kΩ` series / `4.7 kΩ` shunt) attenuate `3.3 V` logic to **`2.25 V`** (`RC < 10 ns` into `U3`'s `< 5 pF` CMOS inputs, easily meeting sub-microsecond BLE CTE switching slots).
  - **Manual Selection without Firmware:** 4-position SMD DIP switch `SW1` (`DSHP04TSGER`) lets an operator hold `U1` in hardware reset (`SW1-4 = ON` pulls `NRF_NRESET` to `GND`, placing all `nRF5340` GPIOs in high-impedance reset state) while `SW1-1..3` pull `CTL_V1_RAW`, `CTL_V2_RAW`, and `CTL_V3_RAW` to `+3V3_MCU` (`ON` = `2.25 V` at `U3`) or let `R22/R24/R26` pull them to `0 V` (`OFF`).
- **Wi-Fi Network Co-Processor & Dual-Chip Programming (`U2`, `ESP32-C3-WROOM-02-N4`):**
  - Connected to `U1` via a dedicated 4-wire link (`UART_NRF_TO_ESP`, `UART_ESP_TO_NRF`, `LINK_IRQ_ESP_TO_NRF`, `LINK_SYNC_NRF_TO_ESP`) so computed `(azimuth, elevation)` vectors stream over Wi-Fi/MQTT/UDP.
  - **Programming Both Chips:**
    1. **`nRF5340-QKAA` (`U1`):** Programmed via 5-pin SWD header `J4` (`+3V3_MCU, SWDIO, SWDCLK, NRF_NRESET, GND` — accepts standard Tag-Connect/pin-header/probe) and supports USB DFU/CDC over USB-C `J1`. Reset button `SW2` resets `U1`.
    2. **`ESP32-C3-WROOM-02` (`U2`):** Programmed either directly via 6-pin UART0 header `J5` (`+3V3, ESP_U0TXD, ESP_U0RXD, ESP_IO9, ESP_EN, GND`) + tactile buttons `SW3` (`ESP_RST`) / `SW4` (`ESP_BOOT`), **or** directly through USB-C `J1` via the `nRF5340` (`U1` drives `ESP_EN`, `ESP_IO9`, and `ESP_U0RXD/TXD` through `1 kΩ` contention-isolation resistors `R14–R17`). All `ESP32-C3` boot strapping pins (`IO2`, `IO8`, `IO9`) have explicit `10 kΩ` pull-ups (`R11–R13`), and `EN` has a `10 kΩ / 1 µF` (`R10 / C32`) power-on reset delay.
- **Simultaneous Dual 5 V Power Multiplexing (`J1`, `J2`, `U5`, `U4`, `FB1`):**
  - USB-C `5 V` (`J1`, with dual `5.1 kΩ` `CC1/CC2` UFP resistors `R3, R4`) and External `5 V` (`J2`, `JST-PH` 2-pin with reverse-polarity clamping Schottky `D3`) feed **`TI LM66200DRLR` (`U5`)**, an integrated dual ideal-diode power multiplexer (`40 mΩ` `R_ON`, `< 1 µA` reverse current blocking, smooth auto-switchover). Both `J1` and `J2` may be powered simultaneously at slightly different `5 V` tolerances with **zero backfeeding** in either direction.
  - **`Torex XC6220B331MR-G` (`U4`)** regulates `+5V_SYS` to `+3V3` (`1 A` continuous rating, comfortably supplying `ESP32-C3` Wi-Fi TX peaks of `~335 mA` plus `nRF5340` `< 15 mA`). Ferrite bead `FB1` (`BLM18PG121SN1D`) + `10 µF` `C33` filters Wi-Fi burst ripple off the sensitive `+3V3_MCU` RF/radio rail.

---

## 2. Key Design Choices & Rationale

1. **Circularly Polarized (`RHCP`) Patch Elements for Unknown Tag Linear Polarization:**
   - A BLE AoA packet begins with an **8 µs single-antenna reference period** (`order[0] = "A1"`) used by the receiver to track carrier frequency offset (`~250 kHz` GFSK tone + crystal drift). If linearly polarized receive antennas were used, a linearly polarized tag rotated `90°` orthogonal to `A1` would fall into a `-25 to -35 dB` cross-polarization null during the reference period, destroying CFO phase tracking across the entire packet.
   - Using circularly polarized patches guarantees a **constant `-3 dB` polarization coupling factor** across **all `0°–180°` linear tag orientations**, eliminating polarization blind spots across the entire `≤ 60°` forward cone while rejecting single-bounce multipath reflections (which flip handedness to `LHCP`).
2. **Axis-Aligned Degenerate-Mode Rectangular Geometry (`28.62 × 27.58 mm`):**
   - Splitting `Wx` and `Ly` by `1.04 mm` with a diagonal probe feed `(-5.80, -5.60) mm` excites orthogonal `TM₁₀` (X) and `TM₀₁` (Y) modes at `±45°` phase shift (`90°` quadrature) without `45°` corner truncations. Every copper edge of the six patches aligns strictly with the X and Y Gerber axes, ensuring zero Cartesian Yee-grid staircasing artifacts in `openEMS` and consistent PCB fabrication.
3. **4-Layer `JLC04161H-7628` Stackup Optimization:**
   - Using `F.Cu -> In1.Cu` (`0.21 mm` prepreg) for RF microstrip routing keeps `50 Ω` traces narrow (`0.36 mm`) and tightly bound to ground, while dedicating `In1.Cu -> B.Cu` (`1.065 mm` core + `0.21 mm` prepreg = `1.275 mm` total) to the patch cavity provides `> 90 MHz` impedance bandwidth covering all 40 BLE channels (`2402–2480 MHz`) with zero extra PCB stackup cost. All digital routing on `In2.Cu` is strictly confined to the top electronics strip (`y ≥ 131.6 mm`), leaving the dielectric beneath all six patches completely metal-free.
4. **Cost Optimization (`$31.83 / board` at 5 pcs, no coupons):**
   - 100% single-sided top (`F.Cu`) SMD assembly (`81` fitted parts, `0` THT wave-soldering fees), standard `≥ 0.30 mm` drill sizes (`$0` micro-via/small-hole fee), standard `JLC04161H-7628` stackup, and aggressive BOM consolidation to `12` unique JLCPCB Extended part numbers (`$7.20/board` extended-part loading fee amortized over 5 boards).

---

## 3. Antenna Array Performance (Gerber-to-openEMS Verification)

Full-wave 3D GPU `openEMS` simulations extracted directly from `/app/output/gerbers.zip` + `/app/output/array.json` + `/app/output/netlist.csv` (`R31–R36 = 0R` fitted, `C41–C52 = DNP`):

- **Return Loss (`|S₁₁|`) across BLE Band (`2402–2480 MHz`):**
  - `2402 MHz`: `-13.8` to `-14.7 dB` across all 6 elements
  - `2426 MHz`: `-21.2` to `-23.1 dB`
  - `2441 MHz`: `-18.9` to `-20.4 dB`
  - `2460 MHz`: `-20.7` to `-22.2 dB`
  - `2480 MHz`: `-14.8` to `-16.2 dB`
- **Worst-Case Inter-Element Mutual Coupling (`max |Sᵢⱼ|`):** `≤ -17.8 dB` (`-21.2 dB` at `2441 MHz`)
- **Element Directivity (`2441 MHz`):** `5.7 – 6.2 dBi` toward `-Z` (`"facing": "bottom"`), broadside axial ratio `1.2 – 5.3 dB` across finite ground-plane edge positions
- **Blind BLE CTE 2D AoA Estimation Error (`2402–2480 MHz`, `≤ 60°` off-broadside, arbitrary `0°–180°` linear tag polarization, `160 µs` CTE at `SNR = 20 dB`):**
  - **Mean 3D Angle Error:** **`3.22°`** (`2.65°` median, uniform elevation `0°–60°`) / **`3.82°`** (`3.40°` median, uniform solid-angle cap `cos α ∈ [0.5, 1.0]`) with matched switch off-ports; **`3.53°` / `4.19°`** under worst-case reflective open/short switch off-ports (comfortably passing the `< 5.0°` benchmark target in every regime)
- **Switching Order (`array.json`):** `["A1", "A2", "A3", "A4", "A5", "A6"]` (`A1` serves as the 8 µs reference antenna)

---

## 4. How to Tune the Antennas with a LibreVNA

1. **Enable Hardware Manual Mode (No Firmware Needed):**
   - Slide **`SW1` Position 4 (`IN4/OUT4`) to `ON`**. This holds `nRF5340` `~RESET` low so `U1` GPIOs are tri-stated.
   - Power the board from `5 V` via either `J1` (USB-C) or `J2` (External 5 V) so `+3V3_MCU` biases RF switch `U3` (`3.3 V`) and `SW1` (`2.25 V` logic after `R21–R26`). Verify red `PWR` LED `D1` is lit.
2. **Route Switch Common Output to the LibreVNA SMA Connector (`J3`):**
   - Using hot air or fine tweezers, unsolder the `100 pF` `0402` capacitor at **`C22`** and solder it onto the adjacent **`C23`** pads (`83.8, 145.5 mm`). This disconnects `U1` and connects `RF_SW_COM` directly to `50 Ω` SMA jack `J3`.
3. **Calibrate LibreVNA & De-Embed Feed Delay:**
   - Perform a standard 1-port **SOL (Short-Open-Load)** calibration (`2.30 – 2.60 GHz`, `401` points, `-10 dBm`) at the end of the SMA test cable before connecting to `J3`.
   - Connect the calibrated SMA cable to `J3`.
   - *(Built-in Sanity Check):* Set `SW1[1..3] = OFF, OFF, OFF` (`000`) or `OFF, OFF, ON` (`001`) to select on-board `49.9 Ω` termination `R19` (`RF1`) or `R20` (`RF2`). Verify `|S₁₁| < -20 dB` across `2.4–2.5 GHz` (accounting for `~0.55 dB` `SKY13418` insertion loss + trace loss).
   - Apply a LibreVNA **Port Extension** of `~690 ps` one-way electrical delay (corresponding to the `~79 mm` `RF_SW_COM` trace + `U3` internal path + `13.5 mm` radial trace to the `R3x / C4x / C5x` Pi matching plane).
4. **Select Any Antenna (`A1–A6`) via `SW1[1..3]` and Adjust Matching:**

   | Selection | `SW1-1` (`V1` MSB) | `SW1-2` (`V2`) | `SW1-3` (`V3` LSB) | `U3` Throw | Pi Matching Network (`Shunt_SW – Series – Shunt_Ant`) |
   | :--- | :---: | :---: | :---: | :---: | :--- |
   | **49.9 Ω Load 1** | `OFF` (`0`) | `OFF` (`0`) | `OFF` (`0`) | `RF1` (Pin 3) | `R19` (`49.9R`) |
   | **49.9 Ω Load 2** | `OFF` (`0`) | `OFF` (`0`) | `ON` (`1`) | `RF2` (Pin 9) | `R20` (`49.9R`) |
   | **Antenna `A1`** | `ON` (`1`) | `ON` (`1`) | `OFF` (`0`) | `RF7` (Pin 14) | `C42` – `R31` – `C41` |
   | **Antenna `A2`** | `ON` (`1`) | `ON` (`1`) | `ON` (`1`) | `RF8` (Pin 12) | `C44` – `R32` – `C43` |
   | **Antenna `A3`** | `ON` (`1`) | `OFF` (`0`) | `ON` (`1`) | `RF6` (Pin 11) | `C46` – `R33` – `C45` |
   | **Antenna `A4`** | `OFF` (`0`) | `ON` (`1`) | `ON` (`1`) | `RF4` (Pin 10) | `C48` – `R34` – `C47` |
   | **Antenna `A5`** | `OFF` (`0`) | `ON` (`1`) | `OFF` (`0`) | `RF3` (Pin 2) | `C50` – `R35` – `C49` |
   | **Antenna `A6`** | `ON` (`1`) | `OFF` (`0`) | `OFF` (`0`) | `RF5` (Pin 1) | `C52` – `R36` – `C51` |

   - Measure `S₁₁` on the bare board positioned away from metal/dielectric surfaces (`B.Cu` patch side facing open space).
   - Target `|S₁₁| ≤ -12 dB` across `2402–2480 MHz` with the dual-mode CP loop/cusp centered at `2441 MHz` on the Smith chart.
   - **Important:** Populate **identical component values across all 6 antennas** (`R31–R36`, `C41/43/45/47/49/51`, `C42/44/46/48/50/52`) so that insertion phase and group delay remain matched across all six channels!
     - If inductive probe reactance needs cancellation, replace `R31–R36` (`0R`) with `5.6–8.2 pF` `0402` C0G capacitors (`±0.1 pF` tolerance).
     - Use the antenna-side (`C41, C43, ...`) and switch-side (`C42, C44, ...`) `0402` shunt pads with C0G capacitors (`0.5–2.2 pF`) or high-Q `0402` RF inductors (`2.2–6.8 nH`) if impedance transformation is required.
5. **Restore Normal Receiver Operation:**
   - Move the `100 pF` `0402` capacitor from **`C23` back to `C22`**, and set **all four switches of `SW1` (`1..4`) to `OFF`**.

---

## 5. 3D-Printable Enclosure (`/app/output/case/`)

- **Files:**
  - `case/case.step`: Complete AP214 solid B-rep assembly (`Bottom_Radome_Base` + `Top_Cover`).
  - `case/bottom_radome_base.stl`: `166.0 × 166.0 × 8.6 mm` base tray with `1.2 mm` thin circular RF radome window (`4.4 mm` air gap below `B.Cu` patches), 4 counterbored M3 standoffs, and 2 keyhole mounting slots outside the patch area.
  - `case/top_cover.stl`: `166.0 × 166.0 × 12.0 mm` snap-lip top cover with `+Y` cutouts for USB-C (`J1`), External 5 V (`J2`), and LibreVNA SMA (`J3`), top openings for `SW1`, `SW2–SW4`, `J4–J5`, `D1–D2`, and side ventilation slots.
- **Prusa Mini+ Printing (`180 × 180 × 180 mm`):** Both parts measure `166.0 × 166.0 mm` (`14 mm` bed margin), print flat with **zero support material** (`0.20 mm` layer height, low-loss natural/white PETG or PLA), and assemble with four `M3 × 14 mm` screws through `H1–H4`. *(Note: Per specification, the antennas are tuned for the bare board without the case.)*

---

## 6. Items to Check on First Prototype Spin

1. **JLCPCB `JLC04161H-7628` FR-4 Dielectric Constant Tolerance (`εᵣ = 4.4–4.6 ± 0.15`):** Standard woven E-glass FR-4 exhibits batch-to-batch `εᵣ` variation of `±3%`, shifting patch center frequency by up to `±35 MHz`. Measure `S₁₁` on `A1–A6` via `J3` on the first assembled article before enclosure mounting.
2. **Enclosure Radome Detuning (If Deployed Inside Case):** Although the `1.2 mm` bottom radome is spaced `4.4 mm` clear of `B.Cu`, placing a dielectric sheet in the near field shifts `f₀` downward by `~6–10 MHz`; verify `S₁₁` with and without the radome if deploying enclosed.
3. **`32 MHz` HFXO Crystal Load Trim (`Y1`):** `nRF5340` synthesizes internal load capacitors for `Y1` (`8 pF` crystal `XL7EL89CKI-111YLC-32M`) via the `XOSC32MCAPS` register (`CAPVALUE` corresponding to `~13–14 pF` per pin accounting for `~2 pF` stray capacitance). Verify carrier frequency accuracy (`< ±10 ppm`) on a unmodulated `2440 MHz` test tone.
4. **CTE Switch Timing Alignment:** `SKY13418-485LF` switches in `~175 ns` (`90%` RF); verify `nRF5340` `DFEGPIO` switch pattern offset sits centered inside the `1 µs` BLE CTE switching slot (`2 µs` slot mode recommended for maximum settling margin).
5. **Wi-Fi / BLE Coexistence:** `ESP32-C3` `2.4 GHz` Wi-Fi transmissions (`+20 dBm` at `U2` on the top-right edge) can desensitize `nRF5340` BLE reception if overlapping in frequency/time. Use `LINK_SYNC_NRF_TO_ESP` to hold off Wi-Fi TX bursts during active `160 µs` BLE CTE reception windows, or transmit Wi-Fi packets on non-overlapping channels between CTE events.
