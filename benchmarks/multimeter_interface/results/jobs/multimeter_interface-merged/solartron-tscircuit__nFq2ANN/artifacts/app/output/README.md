# Solartron 7075 RP2354A Opto-Isolated USB Interface

A 4-layer, galvanically isolated USB interface PCB for the **Solartron Schlumberger 7075 Digital Voltmeter**, built around the **Raspberry Pi RP2354A** microcontroller and designed to plug directly onto the rear **50-way D-Sub socket (`SKB`)** of the Solartron **Parallel BCD Interface Unit 70754** (described in Section 9 of the Solartron 7075 Service Manual).

---

## 1. How the Design Works

### Mechanical Form Factor
- **Rectangular 4-layer FR-4 PCB:** `110.0 mm × 76.0 mm`, sized to sit flat against the rear panel of the 2U Solartron 7075 without overhanging the top or interfering with the rear input/external reference terminals or mains inlet.
- **No extra mounting holes:** Mechanically retained solely via the `#4-40` jackscrews passing through the two `3.10 mm` non-plated mounting holes (`61.11 mm` center-to-center) of the 50-way D-Sub connector (`J1`).
- **Connector placement:**
  - **Bottom side (`dsub_side: "bottom"`):** `J1` — Amphenol `DD50P364TXLF` vertical PCB-mount 50-way male D-Sub plug (`C5402574`) facing into the multimeter's rear 50-way female Cannon socket (`SKB`).
  - **Top side (`usb_side: "top"`):** `J2` — TE Connectivity `5787834-1` vertical through-hole USB Type-B receptacle (`C592900`) facing outward away from the multimeter, together with all SMD circuitry (`U1`, `U2–U17`, passives, buttons, LEDs, SWD header).

### Solartron 7075 Section 9 Interface & Shift Register Architecture
Section 9 (pages 9.1–9.9) defines the 50-way `SKB` connector as **36 parallel TTL outputs** from the voltmeter (`Pins 1–36`), **1 ground reference** (`Pin 37`, `EARTH / Logic '0'`), and **13 parallel TTL command inputs** (`Pins 38–50`), with **no `+5V` supply pin** on `SKB`.

To avoid running 49 optocouplers across the isolation barrier, all parallel I/O is serialized on the isolated (Solartron) side using standard 8-bit shift registers:

1. **Reading Measurement & Status Data (`Pins 1–36`) — 5 × `74HCT165D` (`U2–U6`, PISO):**
   - **Why `74HCT165` instead of `74HC165`:** The Solartron 70754 uses 1970s 7400-series TTL (`SN7404N`, `SN7402N`, `SN7405N`) whose guaranteed Logic `'1'` output is `+2.4 V` min (`+2.4 V < '1' < +6 V` from a `6 kΩ` source). Standard `74HC165` at `5 V` requires `VIH ≥ 3.5 V`, whereas **`74HCT165D` (`C456131`)** has TTL-compatible input thresholds (`VIH ≥ 2.0 V`, `VIL ≤ 0.8 V`) with low CMOS static power draw.
   - Daisy-chained as a 40-bit shift register (`U2 → U3 → U4 → U5 → U6`):
     - `U2`: Pins `1–8` (`BCD 1×10^6`, `8/4/2/1×10^5`, `8/4/2×10^4`)
     - `U3`: Pins `9–16` (`1×10^4`, `8/4/2/1×10^3`, `8/4/2×10^2`)
     - `U4`: Pins `17–24` (`1×10^2`, `8/4/2/1×10^1`, `8/4/2×10^0`)
     - `U5`: Pins `25–32` (`1×10^0`, Polarity `+ve/-ve`, Function Out `AC/Ω`, Range Out `4/2/1`)
     - `U6`: Pins `33–36` (`PRINT_PULSE`, `PRINT_LEVEL`, `DATA_CAN_CHG`, `OVERLOAD`), with unused parallel inputs `D4–D7` tied to `GND_ISO`.
   - `U6`'s complementary output **`~QH` (Pin 7)** drives optocoupler `U16` (`TLP2361`, inverting), so the double inversion yields **non-inverted** serial data at `U1.GPIO4` (`SPI0_RX`).

2. **Driving Multimeter Commands (`Pins 38–50`) — 2 × `74HC595D` (`U7–U8`, SIPO):**
   - Section 9 specifies command inputs as `+2.4 V..+5 V` at `100 µA` (High) and `-0.5 V..+0.5 V` at `5 mA` sink (Low), with internal `4.7 kΩ` pull-ups on Board 2. `74HC595D` (`C5947`) at `+5 V` sinks `6 mA` at `≤ 0.33 V` and drives rail-to-rail (`≥ 4.4 V` High), meeting all TTL logic and `PULSE SAMPLE` (`+3 V` to `+8 V`, `> 10 µs`) requirements.
   - Daisy-chained as a 16-bit output register (`U7 → U8`):
     - `U7`: Pins `38–45` (`FRONT PANEL LOCKOUT`, `SAMPLE CONTACT`, `SAMPLE PULSE`, `RATIO`, `FUNCTION AC/Ω`, `INTEGRATION TIME 4/2`)
     - `U8`: Pins `46–50` (`INTEGRATION TIME 1`, `AUTORANGE`, `RANGE 1/2/4`), unused outputs `QF–QH` left unconnected.
   - **Fail-safe power-up:** `U7/U8` `~OE` is pulled HIGH to `+5V_ISO` via `R15 (10 kΩ)` and driven by `U15` (`TLP2361`, inverting). On MCU reset, `R12 (10 kΩ)` holds `GPIO7` low, keeping `U15` LED off (`ISO_OE_N = HIGH`), so all `74HC595` outputs stay tri-stated until firmware shifts safe defaults, latches `RCLK`, and enables outputs.

3. **Hardware Measurement-Ready Interrupt (`PRINT_LEVEL`, `Pin 34`):**
   - Because `SKB Pin 34` has a `6 kΩ` high-state source impedance, it is buffered by a logic-level N-MOSFET **`Q1` (`AO3400A`, `VGS(th) ≤ 1.45 V`)** to drive optocoupler `U17` (`PRINT_IRQ`) without loading `Pin 34`, giving the RP2354A (`GPIO8`) an immediate falling-edge interrupt when a reading completes.

### Galvanic Isolation Barrier
A continuous **`4.4 mm` copper-free isolation moat** runs across the full `110 mm` board width centered at `y = -3.0 mm` on all 4 copper layers (`F.Cu`, `In1.Cu`, `In2.Cu`, `B.Cu`), splitting the `In1.Cu` ground plane cleanly into `GND` (`y ≤ -5.2 mm`) and `GND_ISO` (`y ≥ -0.8 mm`). Exactly **8 components** bridge the barrier:

| Ref | Part | LCSC | Direction / Function | Isolation Rating |
| :--- | :--- | :--- | :--- | :--- |
| `U10` | `IF0505S-1WR3` | `C7465211` | `VBUS (+5V)` → `+5V_ISO` regulated 1 W isolated DC-DC (`R21` 220 Ω 0.25 W preload ensures ≥ 20 mA min load) | 3000 VDC |
| `U11` | `TLP2361(TPL,E` | `C107626` | MCU → ISO: `SR_CLK` (`GPIO2 / SPI0_SCK` → `ISO_SCK`) | 3750 Vrms |
| `U12` | `TLP2361(TPL,E` | `C107626` | MCU → ISO: `SR_MOSI` (`GPIO3 / SPI0_TX` → `ISO_MOSI`) | 3750 Vrms |
| `U13` | `TLP2361(TPL,E` | `C107626` | MCU → ISO: `SR_RCLK` (`GPIO5` → `ISO_RCLK`, 74HC595 latch) | 3750 Vrms |
| `U14` | `TLP2361(TPL,E` | `C107626` | MCU → ISO: `SR_PL` (`GPIO6` → `ISO_PL_N`, 74HCT165 parallel load) | 3750 Vrms |
| `U15` | `TLP2361(TPL,E` | `C107626` | MCU → ISO: `SR_OE` (`GPIO7` → `ISO_OE_N`, 74HC595 output enable) | 3750 Vrms |
| `U16` | `TLP2361(TPL,E` | `C107626` | ISO → MCU: `SR_MISO` (`U6.~QH` → `GPIO4 / SPI0_RX`, non-inverted) | 3750 Vrms |
| `U17` | `TLP2361(TPL,E` | `C107626` | ISO → MCU: `PRINT_IRQ` (`Q1` buffered `Pin 34` → `GPIO8`) | 3750 Vrms |

*Firmware note:* `TLP2361` has an inverting totem-pole output (`LED ON → VO LOW`). For `U11–U15`, firmware accounts for the inversion (e.g., idle `GPIO_PL = 0` keeps `ISO_PL_N = 1` shift mode; pulsing `GPIO_PL = 1` loads `74HCT165`; SPI clock polarity `CPOL = 1` or inverted clock handling for rising-edge shift; `GPIO_OE = 1` enables `74HC595` outputs). `U16` is double-inverted via `U6.~QH` and reads directly non-inverted.

### RP2354A Microcontroller & USB Subsystem
- **MCU (`U1`):** Raspberry Pi `RP2354A` (`C41378174`, QFN-60-EP 7 × 7 mm) with **2 MB integrated stacked QSPI flash** (no external flash IC required; `QSPI_IOVDD` supplied at `+3.3 V`).
- **Power:** `J2` USB-B `VBUS (+5 V)` protected by `D1` (`USBLC6-2SC6`), regulated to `+3.3 V` by `U9` (`AP2112K-3.3TRG1`, 600 mA LDO). Internal RP2354A `1.1 V` core switching regulator (`VREG_LX`) uses a shielded `3.3 µH` inductor `L1` (`SWPA3015S3R3MT`), `4.7 µF` input/output capacitors (`C4`, `C6`, `C7`), and `33 Ω` + `4.7 µF` `VREG_AVDD` filtering (`R3`, `C5`) per *Hardware design with RP2350*.
- **Clock & USB:** `12 MHz` crystal `Y1` (`X322512MSB4SI`, `CL = 20 pF`) with `33 pF` C0G load capacitors (`C15`, `C16`) and `1 kΩ` series damping resistor (`R4`); `27 Ω` USB series termination resistors (`R1`, `R2`).
- **Bring-up & Debug:** Tactile `RESET` (`SW1`), `BOOTSEL` (`SW2` via `1 kΩ` to `QSPI_SS`), 3-pin `SWD` header (`J3`), `+3V3` power LED (`D2`), GPIO25 status LED (`D3`), and `+5V_ISO` isolated power LED (`D4`).

---

## 2. Tools Chosen and Why

- **`tscircuit 0.0.3386`** (`@tscircuit/core 0.0.2554`, `@tscircuit/cli 0.1.2516`): Required by the specification; enables fully programmatic TypeScript/TSX schematic capture, exact datasheet-verified custom footprints, explicit `<keepout>` enforcement for the isolation moat, split `<copperpour>` ground planes, and 4-layer autorouting (269 traces routed, 0 jumpers, 0 DRC errors).
- **`circuit-json-to-gerber 0.0.123`** (bundled in `tscircuit 0.0.3386`): Exports RS-274X Gerbers (`F_Cu`, `In1_Cu`, `In2_Cu`, `B_Cu`, masks, paste, silkscreen, `Edge_Cuts`), Excellon plated/NPTH drill files, and assembly files directly from the canonical `circuit.json`.
- **`circuit-to-svg 0.0.481` + `@resvg/resvg-js` + `pdf-lib`**: Used by `/app/design/scripts/export_outputs.mts` to export `netlist.csv`, `bom.csv`, `design.json`, and the 6-page `pcb.pdf` (composite, assembly/component positions, and individual prints of all 4 copper layers) from the exact same `circuit.json` build so every coordinate matches `gerbers.zip` identically.
- **LCSC / JLCPCB component selection (`jlcsearch.tscircuit.com`):** All 82 components use verified in-stock LCSC part numbers with datasheet-matched footprints.

---

## 3. Items to Verify Before Ordering & Bring-Up

1. **Confirm target connector (`SKB` on 70754 vs. bare `SK1` on 7075):** This board is designed to mate directly with **`SKB`** on the Solartron 70754 Parallel BCD Interface Unit (the 50-pin parallel protocol documented in Section 9, pages 9.1–9.9). If your 7075 does *not* have the 70754 Parallel BCD Interface Unit installed and only exposes the bare DVM internal `SK1` socket (which uses a multiplexed 800 kHz word-serial display bus and Board 1/2/3 TTL interface logic), a different circuit matching `PLA` (Diag. 9.1) would be required.
2. **Mechanical clearance & jackscrew length:** Verify `#4-40` jackscrew standoffs and rear-panel clearance on your specific 7075 / 70754 chassis (the board extends `14 mm` above and `62 mm` below the `J1` connector centerline, and `24.4 mm` beyond each `J1` mounting hole). Also confirm whether you prefer the `DD50P364TXLF` unthreaded flange with separate `#4-40` jackscrew hardware or a variant with factory-fitted `#4-40` standoffs.
3. **Inductor polarity (`L1`):** Per *Hardware design with RP2350*, verify the start-of-winding polarity dot on `L1` (`SWPA3015S3R3MT`, `C48020`) during PCBA inspection, as the RP2354A internal buck regulator is sensitive to inductor magnetic-field coupling.
4. **Pick-and-place (CPL) rotations for custom footprints:** `tscircuit`'s JLCPCB rotation verifier flagged `U10–U17` (`IF0505S-1WR3` and `TLP2361`) as unverified for automated CPL orientation because they use custom footprints. Visually verify Pin-1 orientation in the JLCPCB assembly preview before confirming PCBA order (note `U10`, `J1`, `J2`, `J3` are through-hole).
5. **USB-B `5787834-1` (`C592900`) mechanical check:** Footprint coordinates (`2.50 mm × 3.21 mm` signal grid, `12.04 mm` shield tabs offset `-1.10 mm` from signal midpoint) were cross-checked against both TE Connectivity Drawing `C-5787834` and LCSC `C592900`; do a quick 1:1 paper printout fit check before assembly.
6. **Solartron Function Pin 42/43 manual discrepancy:** Note that Section 9 page 9.2 lists `Pin 43 = 0, Pin 42 = 1` for AC and `Pin 43 = 1, Pin 42 = 0` for Ω, whereas the Connection Table on page 9.9 briefly swaps the annotations (`42: 0 for AC`, `43: 0 for Ω`). Both pins are independently driven by `U7` (`QE`, `QF`), so verify the actual mode selection in firmware against the instrument during bring-up.
