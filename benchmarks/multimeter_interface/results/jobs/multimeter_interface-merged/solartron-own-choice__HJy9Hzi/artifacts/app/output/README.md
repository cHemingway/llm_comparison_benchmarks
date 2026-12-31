# Solartron 7075 Opto-Isolated USB Interface (RP2354A)

## 1. Overview

This board is a compact, 4-layer, galvanically isolated USB interface for the **Solartron Schlumberger 7075 Digital Voltmeter** fitted with the **Parallel BCD Interface Unit 70754** (`SKB` 50-way Cannon D-Sub rear connector, documented in Section 9 of the Solartron 7075 Service Manual).

Key architectural features:
- **Microcontroller:** Raspberry Pi **RP2354A** (`U1`, QFN-60 with 2 MB internal stacked QSPI flash — eliminating external flash while keeping full USB 1.1 device, hardware `SPI0`, and PIO support).
- **Mechanical Form Factor:** Rectangular **86.0 mm × 74.0 mm** 4-layer PCB that sits flat against the back of the Solartron 7075 (well within its 89 mm / 2U height).
  - **Bottom side (`B.Cu`):** Vertical PCB-mount **DD-50P** 50-way male D-Sub plug (`J1`, Amphenol `DD50P364TXLF`), mechanically secured to the multimeter via its two `#4-40` jackscrew mounting holes (`61.11 mm` center-to-center, Ø3.2 mm NPTH). No other board mounting holes are used, and **zero SMT components** are placed on the bottom side to avoid clearance or shorting risks against the multimeter rear panel.
  - **Top side (`F.Cu`):** Vertical PCB-mount **USB Type-B** receptacle (`J2`, TE `5787834-1`) facing outward, plus all SMT components, status LEDs, `RESET`/`BOOTSEL` switches, SWD debug header (`J3`), and the isolated DC-DC module (`PS1`).
- **Galvanic Isolation Barrier:** A continuous **copper-free isolation moat** separates the USB/RP2354A ground domain (`GND`, `+5V`, `+3V3`, `+1V1`) from the Solartron ground domain (`ISO_GND`, `ISO_5V`) on **all four copper layers** (`F.Cu`, `In1.Cu`, `In2.Cu`, `B.Cu`). Only five parts bridge the barrier:
  - `PS1`: Mornsun **B0505S-1WR3** 1 W 5 V-to-5 V isolated DC-DC converter (1500 VDC isolation; necessary because `SKB` provides `0 V` on pin 37 but no `+5 V` supply rail).
  - `U3`–`U6`: Four Broadcom **HCPL-0631-500E** dual 10 Mbps high-speed logic-output optocouplers (3750 Vrms isolation, 10 kV/µs CMR, 8 isolated channels total).

---

## 2. How the Design Works

### 2.1 Why High-Speed Optocouplers + 74HCT Shift Registers?

The Solartron 70754 `SKB` connector exposes **49 parallel 5 V TTL signals** plus `0 V` ground (pin 37):
- **36 staticised outputs** (pins 1–36): 25 bits of 6½-decade BCD measurement data, 2 polarity bits, 2 function bits, 3 range bits, `PRINT PULSE`, `PRINT LEVEL`, `DATA CAN CHANGE`, and `OVERLOAD`.
- **13 command inputs** (pins 38–50): `FRONT PANEL LOCKOUT`, `SAMPLE CONTACT`, `SAMPLE PULSE`, `RATIO`, 2 function bits, 3 integration time bits, `AUTORANGE`, and 3 range bits.

Two electrical subtleties in Section 9 (pages 9.1–9.17) drove the isolated-side logic selection:
1. **TTL Output Thresholds (`V_OH min = 2.4 V`):** The Solartron 70754 uses standard 7400-series TTL (`SN7404N` outputs), whose logic-high voltage can be as low as `2.4 V`–`3.4 V`. Standard 5 V CMOS (`74HC165`, `V_IH min = 3.5 V`) cannot reliably read 2.4 V TTL highs. This design therefore uses **`74HCT165D`** (TTL-compatible inputs: `V_IH min = 2.0 V`, `V_IL max = 0.8 V`).
2. **TTL Input Sink Current (`5 mA` at `< 0.5 V`):** The Solartron 70754 inputs have 4.7 kΩ pull-ups and standard TTL gates requiring up to 5 mA sink at `< 0.5 V`. **`74HCT595D`** at 5 V sinks 6 mA at `V_OL ≤ 0.33 V` (and drives rail-to-rail `> 4.4 V` high), driving all 13 command pins directly—including both `CONTACT SAMPLE` (pin 39, active-low) and `PULSE SAMPLE` (pin 40, positive `> 10 µs` pulse).
3. **Back-Powering & Overvoltage Protection:** All 36 Solartron output lines (pins 1–36) pass through **9× `4 × 1 kΩ` resistor arrays (`RN1`–`RN9`)** before entering the `74HCT165` inputs. This protects against ESD-diode back-powering if the Solartron is powered on while USB is unplugged, and safely limits current if an output approaches the 6 V upper bound of the manual specification.
4. **High-Speed Optical Isolation:** Using **10 Mbps `HCPL-0631`** logic optocouplers instead of slow phototransistor optocouplers (`PC817`) provides crisp `< 50 ns` edges (meeting `74HCT` `Δt/Δv ≤ 500 ns` clock rise-time requirements without extra Schmitt triggers) and supports **1–5 MHz hardware SPI**, completing a full 40-bit read + 16-bit write in **< 50 µs**—fast enough to keep up effortlessly even in the Solartron's 1 ms (`3 × 9's`) integration mode.

### 2.2 Isolated Power Budget (`PS1`: `B0505S-1WR3`)

- Rated output: `5 V`, `200 mA max`, `20 mA min` load for tight regulation.
- Steady-state isolated load: 3× `HCPL-0631` detector stages (~20 mA) + `ISO_PWR` LED `D4` (~3 mA) + `1 kΩ` preload resistor `R10` (5 mA) + 7× `74HCT` quiescent (< 1 mA) ≈ **29 mA** (safely above the 20 mA minimum load).
- Peak load (all 13 TTL command inputs asserted LOW simultaneously ≈ 55–65 mA + opto pull-ups): **~110 mA**, comfortably below the 200 mA limit.
- Filtered with `4.7 µF` (`C19`) on the USB `+5V` input and `10 µF` (`C20`) + `100 nF` (`C21`) on `ISO_5V`, plus dedicated `100 nF` decoupling at every IC (`C22`–`C32`).

### 2.3 Signal Mapping Across the Isolation Barrier

All 6 forward optocoupler LEDs (`U3`–`U5`) are driven active-low from `+3V3` through `220 Ω` (`I_F ≈ 7.7 mA`, non-inverting logic because `HCPL-0631` is inverting). When the RP2354A is in reset (GPIOs Hi-Z), all forward LEDs are OFF and all isolated control lines default **HIGH**—crucially keeping `ISO_595_OE_N` **HIGH** (74HCT595 outputs safely Hi-Z) until firmware shifts in valid command defaults and latches `RCLK`.

| RP2354A Pin | Signal (USB Side) | Isolator | Signal (Solartron Side) | Function |
| :--- | :--- | :--- | :--- | :--- |
| `GPIO0` (Pin 2, `SPI0 RX`) | `MCU_MISO` | `U6` Ch1 (Rev) | `ISO_MISO` | Serial data from `U13` (`74HCT165` `Q7`) |
| `GPIO1` (Pin 3, IRQ) | `MCU_PRINT_RDY_N` | `U6` Ch2 (Rev) | `SKB_34_PRINT_LVL` (via `Q1` `AO3400A`) | Active-low hardware interrupt when `PRINT LEVEL` (pin 34) goes HIGH |
| `GPIO2` (Pin 4, `SPI0 SCK`) | `MCU_SCK` | `U3` Ch1 (Fwd) | `ISO_SCK` | Shared SPI shift clock (`74HCT595 SRCLK` & `74HCT165 CP`) |
| `GPIO3` (Pin 5, `SPI0 TX`) | `MCU_MOSI` | `U3` Ch2 (Fwd) | `ISO_MOSI` | Serial data into `U7` (`74HCT595 SER`) |
| `GPIO4` (Pin 7) | `MCU_595_RCLK` | `U4` Ch1 (Fwd) | `ISO_595_RCLK` | Output storage register latch for `U7`, `U8` |
| `GPIO5` (Pin 8) | `MCU_595_OE_N` | `U4` Ch2 (Fwd) | `ISO_595_OE_N` | Active-low output enable for `U7`, `U8` (defaults HIGH/Hi-Z) |
| `GPIO6` (Pin 9) | `MCU_165_PL_N` | `U5` Ch1 (Fwd) | `ISO_165_PL_N` | Active-low parallel load snapshot for `U9`–`U13` |
| `GPIO7` (Pin 10) | `MCU_595_SRCLR_N` | `U5` Ch2 (Fwd) | `ISO_595_SRCLR_N` | Active-low shift register clear for `U7`, `U8` |
| `GPIO25` (Pin 37) | Activity LED `D3` | — | — | Blue status/activity LED via `R8` (`1 kΩ`) |

*Note on `U6` (`HCPL-0631` reverse channel):* `U6` detector `VCC` (pin 8) is powered from USB `+5V` (within its `4.5–5.5 V` operating range), while its open-collector outputs `VO1`/`VO2` are pulled up via `1 kΩ` (`R23`, `R24`) to **`+3V3`**, providing clean `0–3.3 V` logic levels directly to the RP2354A. On the isolated input of `U6` Ch2, `Q1` (`AO3400A` logic-level NMOS, `V_GS(th) ≈ 1.0 V`) buffers `SKB` pin 34 (`PRINT LEVEL`) so TTL `V_OH = 2.4–3.4 V` cleanly switches the optocoupler LED without partial conduction.

### 2.4 Shift Register Bit Map (`J1` DD-50P Pins 1–50)

- **PISO Chain (`U9` → `U10` → `U11` → `U12` → `U13` → `ISO_MISO`, 40 bits total):**
  - `U13` (first byte clocked out): `D0..D3` = `SKB` pins 33 (`PRINT_PULSE`), 34 (`PRINT_LEVEL`), 35 (`DATA_CAN_CHG`), 36 (`OVERLOAD`); `D4..D7` = `ISO_GND` (0).
  - `U12`: `D0..D7` = `SKB` pins 25 (`1×10⁰`), 26 (`POL_POS`), 27 (`POL_NEG`), 28 (`FUNC_OUT_AC`), 29 (`FUNC_OUT_OHM`), 30–32 (`RANGE_OUT 4,2,1`).
  - `U11`: `D0..D7` = `SKB` pins 17–24 (`1×10²`, `8..1×10¹`, `8..2×10⁰`).
  - `U10`: `D0..D7` = `SKB` pins 9–16 (`1×10⁴`, `8..1×10³`, `8..2×10²`).
  - `U9` (last byte clocked out): `D0..D7` = `SKB` pins 1–8 (`1×10⁶`, `8..1×10⁵`, `8..2×10⁴`).
- **SIPO Chain (`ISO_MOSI` → `U7` → `U8`, 16 bits total):**
  - `U7` (`QA..QH`): `SKB` pins 38 (`CMD_LOCKOUT`), 39 (`CMD_SMP_CONT`), 40 (`CMD_SMP_PLS`), 41 (`CMD_RATIO`), 42–43 (`CMD_FUNC 0,1`), 44–45 (`CMD_INT 4,2`).
  - `U8` (`QA..QE`): `SKB` pins 46 (`CMD_INT 1`), 47 (`CMD_AUTORANGE`), 48–50 (`CMD_RANGE 1,2,4`); `QF..QH` unused.
- **Ground:** `J1` pin 37 (`EARTH/Logic '0'`) connects directly to `ISO_GND`.

### 2.5 RP2354A Minimal System

Follows Raspberry Pi's *Hardware Design with RP2350* guidelines:
- Internal core SMPS: `L1` (`3.3 µH` shielded Sunlord `SWPA3015S3R3MT`, `I_sat = 1.81 A`, `DCR = 104 mΩ`), `4.7 µF` `VREG_VIN` (`C5`) and `+1V1` (`C7`) capacitors, `33 Ω` + `4.7 µF` RC filter on `VREG_AVDD` (`R4`, `C6`), plus `100 nF` decoupling on every `IOVDD`/`DVDD` pin (`C8`–`C15`).
- Clock: `12 MHz` SMD 3225 crystal (`Y1`, `X322512MSB4SI`, `C_L = 20 pF`) with `30 pF` C0G load capacitors (`C16`, `C17`) and `1 kΩ` `XOUT` damping resistor (`R5`).
- USB: `500 mA` PTC polyfuse (`F1`), `USBLC6-2SC6` ESD array (`D1`), and `27 Ω` series termination resistors (`R1`, `R2`).
- Power: `AP2112K-3.3` 600 mA LDO (`U2`) + green `+3V3` power LED (`D2`).
- Commissioning: `RESET` (`SW1`), `BOOTSEL` (`SW2` via `1 kΩ` `R7` on `~QSPI_SS`), and 3-pin SWD header (`J3`).

---

## 3. Tools Chosen and Why

- **KiCad 9.0.9** (`kicad-cli`, `pcbnew` Python API, official KiCad 9 symbol & footprint libraries): Industry-standard open-source EDA with native `MCU_RaspberryPi:RP2354A` symbol support, comprehensive ERC/DRC engines, Gerber X2 / Excellon drill export, and clean multi-sheet PDF plotting.
- **Freerouting 2.0.1** (via Specctra DSN/SES): High-quality push-and-shove topological autorouter that natively respects our 4-layer copper keepout moat (`Y = 29.2–30.8 mm`) and QFN-60 0.4 mm escape rules, achieving **0 DRC violations and 0 unconnected pads**.
- **Python 3.12 (`pcbnew` API & verification scripts)**: Used to generate reproducible schematics and placement, extract `netlist.csv` and `bom.csv` directly from the finished KiCad design, and programmatically cross-verify every single pad coordinate in `netlist.csv` against the exported Gerber flash coordinates (`<= 0.002 mm`) as well as verifying zero copper crossings across the galvanic isolation moat.

---

## 4. Verification Summary

- **Schematic ERC (`kicad-cli sch erc --severity-all`):** **0 errors, 0 warnings.**
- **PCB DRC (`kicad-cli pcb drc --severity-all`):** **0 violations, 0 unconnected pads, 0 footprint errors.**
- **Galvanic Isolation Verification:** Verified on both the schematic netlist graph (0 net overlap between USB and isolated domains excluding `PS1`, `U3`–`U6`) and the finished 4-layer PCB copper (0 tracks, 0 vias, and 0 zone copper inside the `Y = 29.2–30.8 mm` moat).
- **Gerber / Netlist Coordinate Match:** All 460 pad-on-net entries in `netlist.csv` match actual Gerber pad flashes in `gerbers.zip` within `≤ 0.002 mm` (bottom-left origin `(0, 0)`, board `86.0 × 74.0 mm`, Y upwards).

---

## 5. Items to Check Before Ordering

1. **Connector Target Confirmation (`SKB` vs `SK1`):** This board is designed to mate directly with the **50-way Cannon socket `SKB`** on the **Parallel BCD Interface Unit 70754** described in Section 9 (pages 9.1–9.10). Confirm that your Solartron 7075 has the 70754 unit installed (if instead you intended to plug into the mainframe's internal `SK1` socket without a 70754 fitted, the signal pinout and dynamic multiplexed BCD protocol differ completely).
2. **D-Sub Mechanical Clearance & Jackscrew Hardware:** Verify physical clearance around `SKB` on your specific 70754 rear housing (`86 × 74 mm` board extends `~10 mm` beyond the `66.9 mm` DD-50P flange horizontally and `~55 mm` above the `SKB` centerline vertically — rotate or confirm clearance relative to the mains inlet/rear terminals before fabrication). Also verify `#4-40` UNC vs metric/BA thread of the captive jackscrew sockets on your 70754 `SKB` flange and choose matching jackscrew hardware for `J1` (`DD50P364TXLF` has unthreaded Ø3.05 mm flange holes).
3. **Distributor Sourcing for Non-LCSC Connectors:** `J1` (Amphenol `DD50P364TXLF`) and `J2` (TE `5787834-1`) were selected from standard manufacturer/KiCad library footprints and are stocked at Mouser/DigiKey/RS/Farnell; all remaining 94 components have verified LCSC part numbers in `bom.csv`.
4. **4-Layer PCB Fab Stackup:** Order as a standard 4-layer FR-4 PCB (`1.6 mm` thickness, `1 oz` outer / `0.5 oz` inner copper, `≥ 5 mil / 0.127 mm` trace/space, `0.25 mm` min via drill — standard capability at JLCPCB, PCBWay, Eurocircuits, etc.).
5. **Firmware Bring-Up Sequence:** On boot, keep `GPIO5` (`MCU_595_OE_N`) HIGH while shifting safe idle defaults into `U7`/`U8` (e.g., `LOCKOUT=1`, `SMP_CONT=1`, `SMP_PLS=0`, `RATIO=1`, desired mode/rate/range), pulse `GPIO4` (`MCU_595_RCLK`), and only then drive `GPIO5` LOW to enable the Solartron command outputs.
