# Bluetooth 5.1 Angle-of-Arrival (AoA) Receiver

Complete 4-layer hardware design, manufacturing files, openEMS electromagnetic verification, and 3D-printable enclosure for a 2.4 GHz Bluetooth 5.1 Constant Tone Extension (CTE) Angle-of-Arrival (AoA) receiver capable of estimating both azimuth and elevation up to 60° off-boresight across all BLE channels (`2402–2480 MHz`) for linearly polarized tags of arbitrary orientation.

---

## 1. System Architecture

| Subsystem | Key Component(s) | Summary |
| :--- | :--- | :--- |
| **BLE 5.1 AoA Radio / MCU** | `U1` — Nordic `nRF5340-QKAA-R` (aQFN-94) | Dual-core Cortex-M33 BLE 5.1 AoA receiver (`XC1/XC2` 32 MHz ±10 ppm `Y1`, `XL1/XL2` 32.768 kHz `Y2`, Nordic reference `0.8 pF` `C1` + `2.2 nH` `L1` harmonic/matching network). Controls 4 RF switch address lines (`MCU_SW_V1`, `MCU_SW_V2`, `MCU_SW_V3`, `MCU_SW_BANK`). |
| **16-Element Antenna Array** | `AE1–AE16` (`F.Cu`) | 160 × 160 mm 4×4 alternating X/Y-polarized checkerboard of probe-fed `27.54 × 27.54 mm` square microstrip patches on `36.0 mm` pitch (`0.293 λ` at 2.441 GHz). Group `"x"` (8 X-pol patches) and group `"y"` (8 Y-pol patches) guarantee full azimuth/elevation coverage with zero polarization blind spots for any linearly polarized tag. |
| **16-Way RF Switch Tree** | `U2, U3, U4` — 3× Skyworks `SKY13418-485LF` (SP8T) | Balanced 2-tier SP8T tree: root `U2` selects Left bank (`U3`, 8 antennas) vs. Right bank (`U4`, 8 antennas) via `SW_BANK`; `U3` and `U4` share `SW_V1–V3`. Total path insertion loss ~1.4 dB, >25 dB isolation per stage. |
| **Per-Antenna Tuning** | `CM{1..16}A`, `RM{1..16}`, `CM{1..16}B` | 3-element 0402 Pi-matching network right at each antenna feed PTH (`RM1–RM16` fitted `0R` by default; `CM*A`/`CM*B` DNP pads ready for shunt C/L VNA tuning). |
| **VNA Port & Manual Override** | `J3` (SMA edge-launch), `R2`/`R3`, `SW4` (4-pos DIP) | `C2` (15 pF DC block) feeds a 0402 0R solder link: `R2` (fitted) routes to `nRF5340`, `R3` (DNP) routes to `J3` for a LibreVNA. `SW4` + `R14–R25` resistor dividers (`1 kΩ` MCU isolation, `3.3 kΩ / 4.7 kΩ` level shift to `1.8 V` switch logic) allow selecting any of the 16 antennas manually without firmware. |
| **WiFi Network Uplink** | `U5` — `ESP32-C3-WROOM-02-N4` | Connected to `nRF5340` via both UART (`NRF_TX_ESP_RX`, `ESP_TX_NRF_RX`) and 4-wire SPI (`SPI_SCK/MOSI/MISO/CSN`). Placed at bottom-center with an all-layer copper keepout (`28 × 11 mm`) under its PCB antenna. |
| **USB & Dual Power Input** | `J1` (USB-C), `J2` (5 V JST-PH), `D1/D2` (`SS34`), `U6` (`AP2112K-3.3`) | USB-C data (`D+/D-` with `D5` `SRV05-4` ESD protection & `R4/R5` 5.1 kΩ CC pulldowns) routes directly to `nRF5340`. `VBUS_USB` and `V5_EXT` are diode-OR'd via `D1`/`D2` (40 V / 3 A Schottky) so both sources can be plugged in simultaneously with zero back-feeding, feeding `U6` (600 mA 3.3 V LDO). |
| **Programming Interfaces** | `J4` (SWD), `J5` (ESP UART0), `SW1–SW3` | `J4` exposes `nRF5340` SWDIO/SWDCLK/RESET/3V3/GND (plus USB-C DFU). `J5` exposes `ESP32-C3` TXD0 (with `R13` 510 Ω damping)/RXD0/EN/BOOT/3V3/GND, paired with `SW2` (Reset) and `SW3` (Boot) tactile switches. |

---

## 2. Key Design Choices & Trade-offs

1. **4×4 Alternating X/Y Checkerboard Patch Array (`160 × 160 mm`):**
   - A linearly polarized tag of unknown orientation can be orthogonal to any single-polarization array, causing >20 dB fades and catastrophic angle errors. Placing 8 X-pol (`group: "x"`) and 8 Y-pol (`group: "y"`) patches in a 4×4 checkerboard provides full 2D aperture (`108 × 108 mm` phase-center span) in *both* orthogonal polarizations simultaneously, while avoiding the narrow axial-ratio bandwidth and high-elevation depolarization of truncated-corner circularly polarized patches on thin FR-4.
   - `36.0 mm` pitch (`0.293 λ` center-to-center; `50.9 mm` = `0.41 λ` diagonal spacing within each polarization group) completely eliminates grating lobes up to 60° off-boresight while leaving generous `8.2 mm` copper-free corridors between patches.
2. **JLCPCB `JLC04161H-3313` 4-Layer Stackup + Single-Sided Bottom SMT:**
   - Using `JLC04161H-3313` (`0.0994 mm` 3313 prepreg εr=4.1, `1.265 mm` core εr=4.6, `0.0994 mm` prepreg εr=4.1) achieves two major advantages simultaneously:
     1. Patches on `F.Cu` radiate against `In2.Cu` GND across a thick **`1.364 mm`** combined substrate (wider impedance bandwidth and higher radiation efficiency than the `1.275 mm` 7628 stackup).
     2. 50 Ω RF microstrip lines on `B.Cu` referenced to `In2.Cu` GND across the thin `0.0994 mm` prepreg are compact **`0.16 mm`** traces, enabling tight serpentine length-matching meanders and low inter-trace coupling.
   - Placing **all 95 fitted components on the Bottom (`B.Cu`)** keeps the `F.Cu` antenna face completely clean and qualifies the board for **JLCPCB Single-Sided Economic PCBA** with zero hand-soldered through-hole parts and zero small-hole fees (all drills `≥ 0.30 mm`).
3. **100% Patch-Clear `In1.Cu` Architecture & Exact Length Matching:**
   - 16 explicit `In1.Cu` keepout rule areas clear **100% of `In1.Cu` copper, tracks, and stray vias** underneath all 16 `F.Cu` patches; ONLY the 16 intentional `AE1–AE16` Pin 1 probe-feed PTHs pass through `In2.Cu`. All digital routing and the `+3V3` corridor power plane stay strictly inside the `8.2 mm` corridors and `12.1 mm` perimeter margins.
   - All 8 X-pol feeds (`SW_ANT1,3,6,8,9,11,14,16`) are length-matched on `B.Cu` to **`141.3 mm`** (`< 0.3 mm` spread) and all 8 Y-pol feeds (`SW_ANT2,4,5,7,10,12,13,15`) to **`118.6 mm`** (`< 0.05 mm` spread), guaranteeing identical phase delay within each group without software calibration.
4. **Verification Results (Actual Gerbers in openEMS GPU + KiCad 10 ERC/DRC):**
   - **KiCad 10 ERC:** 0 errors. **KiCad 10 DRC:** 0 errors, 0 unconnected items across all 144 footprints and 89 active nets.
   - **Actual-Gerber 16-Port openEMS GPU Simulation** (including `F.Cu` `27.54 × 27.54 mm` patches, `In1.Cu` corridor plane, `In2.Cu` GND with `U5` cutout, and routed `B.Cu` feed delays):
     - Mean S11 across 16 antennas: **`-15.4 dB`** (2402 MHz), **`-15.3 dB`** (2426 MHz), **`-11.4 dB`** (2441 MHz), **`-7.6 dB`** (2460 MHz), **`-5.2 dB`** (2480 MHz); worst-case mutual coupling **`max|Sij| = -13.9 dB`**.
     - Calibration-free BLE CTE AoA mean angular error (0°–60° elevation, all azimuths, all linear polarizations `0°–150°`, all BLE channels `2402–2480 MHz`, using only `array.json`):
       - **2 µs slots (37 samples):** **`3.24°`** (35 dB SNR) / **`3.30°`** (20 dB SNR) / **`3.48°`** (15 dB SNR)
       - **1 µs slots (74 samples):** **`3.24°`** (35 dB SNR) / **`3.28°`** (20 dB SNR) / **`3.36°`** (15 dB SNR)
       - **Per-channel noiseless mean error:** `2402 MHz: 2.38°`, `2426 MHz: 2.44°`, `2441 MHz: 2.72°`, `2460 MHz: 3.72°`, `2480 MHz: 4.98°`
5. **3D-Printable Prusa Mini+ Enclosure (`output/case/`):**
   - Two-piece `168 × 168 × 22 mm` enclosure (`base.stl` `168 × 168 × 18.0 mm`, `lid.stl` `168 × 168 × 6.4 mm`, assembly `case.step`) fitting comfortably within the Prusa Mini+ `180 × 180 × 180 mm` build volume with zero supports required.
   - Includes 4× M3 mounting bosses aligned with PCB holes `(6,6), (154,6), (154,154), (6,154)`, bottom-edge cutouts for `J2` (5 V), `J1` (USB-C), and `J3` (SMA VNA), rear service windows for `SW4`, `SW1–SW3`, `J4`, `J5`, and `U5` WiFi antenna clearance, and a `144 × 144 mm` open top bezel aperture keeping all 16 patches unobstructed in free space.

---

## 3. VNA Antenna Tuning Procedure (LibreVNA)

### Step 1 — Reconfigure the RF Common Output to the VNA Port (`J3`)
1. Power off the board.
2. Desolder the 0402 `0R` jumper **`R2`** (disconnects `U1` nRF5340 radio path) and solder a `0R` 0402 resistor onto **`R3`** (connects `C2` / switch tree common `RF_SW_COM` directly to the edge-launch SMA connector **`J3`**).
3. Calibrate your **LibreVNA** (`SOL` 1-port calibration from `2.30–2.60 GHz`) at the end of the SMA coax cable, then connect Port 1 to **`J3`**.
4. Power the board via **`J1`** (USB-C) or **`J2`** (5 V external) so the 3.3 V rail powers `U2, U3, U4` and the `SW4` divider pull-ups. Leave `U1` unprogrammed or hold `SW1` (or pull `J4` RESET low) so MCU GPIOs are Hi-Z.

### Step 2 — Select Each Antenna Manually with `SW4` (No Firmware Required)
`SW4` is a 4-position SPST DIP switch (`OFF = 0` via `4.7 kΩ` pulldown `R22–R25`; `ON = 1` drives `1.94 V` nominal `HIGH` to `SKY13418-485LF` logic inputs). Pin mapping:
- **DIP 1 (SW4 pin 8):** `SW_V1` (U3/U4 pin 7)
- **DIP 2 (SW4 pin 7):** `SW_V2` (U3/U4 pin 6)
- **DIP 3 (SW4 pin 6):** `SW_V3` (U3/U4 pin 5)
- **DIP 4 (SW4 pin 5):** `SW_BANK` (U2 pin 5: `0` = Left bank `U3`, `1` = Right bank `U4`)

| Antenna | Group | Patch Center `(x, y)` mm | Leaf Switch & Port | DIP 4 (`BANK`) | DIP 3 (`V3`) | DIP 2 (`V2`) | DIP 1 (`V1`) | Matching Network |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **A1** | `x` | `(26.0, 26.0)` | `U3` RF3 (Pin 2) | `0` | `0` | `1` | `0` | `CM1A / RM1 / CM1B` |
| **A2** | `y` | `(62.0, 26.0)` | `U3` RF7 (Pin 14) | `0` | `0` | `1` | `1` | `CM2A / RM2 / CM2B` |
| **A3** | `x` | `(98.0, 26.0)` | `U4` RF6 (Pin 11) | `1` | `1` | `0` | `1` | `CM3A / RM3 / CM3B` |
| **A4** | `y` | `(134.0, 26.0)` | `U4` RF4 (Pin 10) | `1` | `1` | `1` | `0` | `CM4A / RM4 / CM4B` |
| **A5** | `y` | `(26.0, 62.0)` | `U3` RF1 (Pin 3) | `0` | `0` | `0` | `0` | `CM5A / RM5 / CM5B` |
| **A6** | `x` | `(62.0, 62.0)` | `U3` RF5 (Pin 1) | `0` | `0` | `0` | `1` | `CM6A / RM6 / CM6B` |
| **A7** | `y` | `(98.0, 62.0)` | `U4` RF8 (Pin 12) | `1` | `1` | `1` | `1` | `CM7A / RM7 / CM7B` |
| **A8** | `x` | `(134.0, 62.0)` | `U4` RF2 (Pin 9) | `1` | `1` | `0` | `0` | `CM8A / RM8 / CM8B` |
| **A9** | `x` | `(26.0, 98.0)` | `U3` RF2 (Pin 9) | `0` | `1` | `0` | `0` | `CM9A / RM9 / CM9B` |
| **A10** | `y` | `(62.0, 98.0)` | `U3` RF8 (Pin 12) | `0` | `1` | `1` | `1` | `CM10A / RM10 / CM10B` |
| **A11** | `x` | `(98.0, 98.0)` | `U4` RF5 (Pin 1) | `1` | `0` | `0` | `1` | `CM11A / RM11 / CM11B` |
| **A12** | `y` | `(134.0, 98.0)` | `U4` RF1 (Pin 3) | `1` | `0` | `0` | `0` | `CM12A / RM12 / CM12B` |
| **A13** | `y` | `(26.0, 134.0)` | `U3` RF4 (Pin 10) | `0` | `1` | `1` | `0` | `CM13A / RM13 / CM13B` |
| **A14** | `x` | `(62.0, 134.0)` | `U3` RF6 (Pin 11) | `0` | `1` | `0` | `1` | `CM14A / RM14 / CM14B` |
| **A15** | `y` | `(98.0, 134.0)` | `U4` RF7 (Pin 14) | `1` | `0` | `1` | `1` | `CM15A / RM15 / CM15B` |
| **A16** | `x` | `(134.0, 134.0)` | `U4` RF3 (Pin 2) | `1` | `0` | `1` | `0` | `CM16A / RM16 / CM16B` |

*(Note: verify `V1/V2/V3` bit ordering against the Skyworks `SKY13418-485LF` Table 4 truth table: `V1` is MSB `(RF1=000, RF2=001, RF3=010, RF4=011, RF5=100, RF6=101, RF7=110, RF8=111)` with `V1=DIP1, V2=DIP2, V3=DIP3`.)*

### Step 3 — Measure & Tune
1. With the board suspended in free space (patches unobstructed, `> 30 cm` from metal surfaces), record `S11` across `2402–2480 MHz` for each antenna `A1–A16`.
2. Use the LibreVNA **Port Extension** feature to de-embed the electrical delay of the common path + switch + feed track (~`1.5 ns` for Y-pol, ~`1.7 ns` for X-pol) so the Smith chart displays the impedance directly at the `CM{k}A / RM{k} / CM{k}B` matching pads.
3. Because FR-4 εr varies ±5% lot-to-lot, if the center resonance sits slightly low or high of `2441 MHz`, populate matching values on `CM{k}A` (antenna-side shunt), `RM{k}` (series L or C replacing `0R`), and `CM{k}B` (switch-side shunt). **Important for calibration-free AoA:** apply identical matching component values to all 8 antennas within group `"x"` (and identical values within group `"y"`) so relative phase delays remain matched across the group.
4. When tuning is complete, remove **`R3`**, refit **`R2` (`0R`)**, and set all 4 switches on **`SW4` to `OFF`** so `nRF5340` has sole control of `U2, U3, U4`.

---

## 4. Programming & Firmware Bring-Up

- **nRF5340 (`U1`):** Connect an SWD debugger (e.g., J-Link / nRF5340 DK) to **`J4`** (Pin 1 = `+3V3`, Pin 2 = `GND`, Pin 3 = `SWDIO`, Pin 4 = `SWDCLK`, Pin 5 = `NRF_RESET`, Pin 6 = `GND`). After flashing a bootloader, firmware updates and runtime telemetry also work over **`J1`** (USB-C).
  - Switch control GPIOs: `P0.13` (`AL5`) -> `MCU_SW_V1`, `P0.16` (`AL9`) -> `MCU_SW_V2`, `P0.19` (`AL13`) -> `MCU_SW_V3`, `P0.21` (`AL15`) -> `MCU_SW_BANK`. Set `SW4` DIP 1–4 all **OFF** during normal firmware operation.
  - WiFi bridge GPIOs (`U1` <-> `U5`): UART `P1.04` (`AL19`) -> `NRF_TX_ESP_RX`, `P1.06` (`AL21`) -> `ESP_TX_NRF_RX`; SPI `P1.08` (`AL23`) -> `SPI_SCK`, `P0.24` (`AL27`) -> `SPI_MOSI`, `P0.26` (`AL29`) -> `SPI_MISO`, `P0.28` (`AE31`) -> `SPI_CSN`.
  - Status LED: `D4` (green) driven active-high from `P0.29` (`U31`) via `R8` (`1 kΩ`).
- **ESP32-C3 (`U5`):** Connect a 3.3 V USB-UART adapter to **`J5`** (Pin 1 = `+3V3`, Pin 2 = `GND`, Pin 3 = `ESP_TXD0`, Pin 4 = `ESP_RXD0`, Pin 5 = `ESP_EN`, Pin 6 = `ESP_BOOT`). Hold **`SW3` (BOOT)**, tap **`SW2` (RESET)**, release **`SW3`**, and flash via `esptool.py`.

---

## 5. Checklist Before Ordering from JLCPCB

1. **Stackup selection:** Explicitly select **`JLC04161H-3313`** (4-layer, 1.6 mm, 1 oz outer / 0.5 oz inner, green soldermask, HASL lead-free) in the JLCPCB order form; do not substitute the 7628 stackup without re-tuning the patches.
2. **CPL rotation visual verification:** Inspect `cpl.csv` in JLCPCB's online 3D assembly preview before checkout, specifically verifying Pin-1 orientation of bottom-mounted asymmetric parts (`U1` aQFN-94, `U2–U4` QFN-14, `U5` ESP32-C3, `U6` SOT-23-5, `D1/D2` SMA diodes, `D5` SOT-23-6, `J1` USB-C, `J2` JST-PH, `J3` SMA, `Y1/Y2` crystals).
3. **Live LCSC stock & cost:** Verify current LCSC stock and feeder fees for extended parts (`C3015611`, `C2934560`, `C150871`, `C496550`, `C54950`, `C295747`, `C165948`, `C41417363`, `C20617556`, `C88902`, `C502021`). Estimated cost for 5 boards is **`$31.90/board`** (see `cost.csv`).
4. **Upper BLE band edge (`2480 MHz`) verification:** Simulated bare-board resonance is centered around `2415–2430 MHz` (`-15.4 dB` at 2402 MHz, `-11.4 dB` at 2441 MHz, `-5.2 dB` at 2480 MHz). Measure actual JLCPCB FR-4 εr on the first prototype with the LibreVNA; if `2480 MHz` return loss sits above `-7 dB`, use the `CM*A / RM* / CM*B` matching network to center the match on `2441 MHz`.
