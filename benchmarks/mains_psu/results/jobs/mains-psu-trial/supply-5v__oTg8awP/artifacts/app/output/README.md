# 230 V AC to +5 V 50 mA Non-Isolated Mains Power Supply

## 1. How It Works

This supply converts **230 V AC, 50 Hz** (`207–253 V AC` operating range) directly to a regulated **+5.00 V DC** output at **`0–50 mA` continuous (`0–50 °C` ambient)** while keeping the output `0V` terminal **connected directly to mains Neutral (`N`)**:

1. **Fusing, Surge Clamping & Inrush Limiting (`W1`, `W2`, `F1`, `RV1`, `R1`):**
   - Mains Line enters via bare `Ø1.2 mm` plated hole `W1` (`L`) through time-lag SMD fuse `F1` (`SST0630`, `630 mA`, `300 V AC`, `50 A` breaking capacity, melting $I^2t = 0.986\text{ A}^2\text{s}$).
   - Metal-oxide varistor `RV1` (`JVRS7S431KRF`, `275 V AC` / `430 V` varistor voltage, `1.2 kA` `8/20 µs` rating) sits across `L_FUSED` and `N`, clamping `±1 kV` IEC 61000-4-5 (`1.2/50 µs`, `2 Ω`) surges at worst-case `253 V AC` peaks (`±357.8 V`) to `<= 948 V` (`< 1,500 V`).
   - Flameproof UL94-V0 wirewound resistor `R1` (`SMW333RJT`, `33 Ω`, `3 W`, `500 V`, `75 J` short-time overload) limits cold-start capacitive inrush (`< 10.8 A` peak) and decouples `RV1` from the high-voltage reservoir during surges so `RV1` absorbs the surge energy while `C1`/`C2` stay within their surge voltage limits.

2. **Half-Wave Series-Diode Rectification & HV CLC Pi-Filter (`D1`, `D2`, `C1`, `L1`, `C2`, `C7`):**
   - Because output `0V` is tied directly to `N`, a full-wave bridge cannot be used (its negative DC rail swings to `-358 V` relative to `N`). Instead, half-wave rectification charges `C1` positive relative to `N`.
   - Two `1,000 V` `1 A` ultrafast rectifiers `D1` and `D2` (`US1M`) are connected **in series**, providing `2,000 V` combined PIV (`> 1,305 V` worst-case reverse voltage during a `-1 kV` surge at `-358 V` mains peak while `C1` holds `+357 V`) and preventing raw AC from reaching electrolytic `C1` if either diode fails short.
   - `C1` (`4.7 µF 450 V`), shielded inductor `L1` (`1.5 mH`), `C2` (`4.7 µF 450 V`), and high-voltage ceramic `C7` (`10 nF 1,000 V X7R 1206`) form a second-order HV CLC Pi-filter (`f_c = 1.89 kHz`) that holds `HV_BUS` above `284 V` at `207 V AC, 50 mA` (`-20%` capacitance) and provides `> 75 dB` differential-mode switching-noise attenuation for standalone **EN 55014-1** compliance.

3. **Off-Line High-Side Buck Stage (`U1`, `C3`, `R2`, `D3`, `L2`, `C4`, `C5`, `D4`):**
   - `U1` (`UCC28880DR`, `700 V` integrated power MOSFET + controller with `58 µA` typical no-load HV supply current) operates as a non-isolated high-side buck switch in discontinuous conduction mode (DCM), referenced to the switching node `SW` (`C3 = 100 nF 50 V` decouples internal `5 V` `VDD` to `SW`).
   - When `U1`'s internal MOSFET turns on (`I_LIMIT = 235 mA` typ), current ramps through `L2` (`MNR8065S152MT`, `1.5 mH`, `500 mA` saturation rating) into output capacitor `C4` (`330 µF 10 V`, low-Z) and HF ceramic `C5` (`100 nF 50 V`). When `U1` turns off, ultrafast `600 V` diode `D3` (`STTH1L06U`, `45 ns` $t_{rr}$) freewheels `L2` current from `N`.
   - Output `600 W` TVS diode `D4` (`SMBJ6.0A`) sits across `+5V` and `N` (`0V`), clamping the output below `~7–9 V` under any single-component feedback open-loop fault.

4. **Precision Zero-Bleeder Optocoupler + Low-Iq Shunt Regulator Feedback (`U2`, `U3`, `R3`–`R6`, `C6`):**
   - Output `+5V` is sensed directly relative to `N` (`0V`) by `1%` divider `R4` (`100 kΩ`) and `R5` (`100 kΩ`) feeding `U3` (`ATL431AIDBZR`, `2.500 V ± 1%`, `35 µA` max minimum cathode current).
   - `U3` drives optocoupler `U2` (`EL357N(C)(TA)-G`) through `R3` (`1 kΩ`), with `R6` (`27 kΩ`) bypassing the LED so `U3` receives `> 40 µA` bias current before the LED conducts, and `C6` (`10 nF`) providing Type-I loop compensation.
   - `U2`'s phototransistor pulls `FB_SW` up from `VDD_SW` against `R2` (`100 kΩ`), smoothly skipping PWM cycles at light/zero load (`f_sw ~ 92 Hz` at `0 mA` -> **`25.2 mW` no-load input power**) and holding `Vout` within **`4.81–5.21 V`** across all line, load, temperature, and component-tolerance extremes.

---

## 2. Key Engineering Choices and Rationale

- **High-Side Buck (`UCC28880DR`) + Optocoupler/`ATL431` vs. Diode-Sensed Buck (`LNK320x` / `VIPer`):** Standard diode-sensed non-isolated buck converters suffer `±8–12%` cross-regulation drift between `0 mA` and `50 mA` unless a `5–10 mA` dummy preload resistor wastes `25–50 mW` continuously. Pairing `UCC28880DR` (`58 µA` HV bias) with `ATL431AIDBZR` (`35 µA` min bias) + `EL357N` achieves **both** ultra-low no-load power (`25.2 mW`) and precision `±1.5%` typical / `±4%` worst-case output regulation from `0.0 mA` to `50.0 mA` with zero dummy load.
- **Dual Series `1,000 V` Rectifiers (`D1 + D2`):** During a `-1 kV` surge on a `-358 V` negative mains peak while `C1` is charged to `+357 V`, peak inverse voltage across the rectifier reaches `1,305 V` — exceeding a single `1,000 V` diode. Two series `US1M` diodes provide `2,000 V` PIV (`652 V` max each) and single-fault short protection for electrolytic `C1`.
- **Coordinated Surge & Fault Protection (`F1 = 630 mA`, `RV1 = 275 VAC`, `R1 = 33 Ω 3 W` WW, `C1 = C2 = 4.7 µF 450 V`):** Raising `R1` to `33 Ω` (flameproof `SMW333RJT`) and `C1, C2` to `4.7 µF 450 V` limits reservoir surge overshoot to `<= 451 V` (`< 500 V` surge rating) while keeping surge $\int i^2 dt = 0.432\text{ A}^2\text{s} < 0.986\text{ A}^2\text{s}$ (`F1` survives surges without nuisance blowing, yet clears hard shorts cleanly while `R1` safely absorbs `< 12 J << 75 J` rating).
- **100% Single-Sided Top-Layer Automated SMT (`46.5 × 30.0 × 1.6 mm`):** Placing all 24 components as standard SMD parts on `F.Cu` (`hand_formed = no` for every part) qualifies for **JLCPCB Single-Sided Economic PCBA**, incurs **$0.00 in hand-forming/stacking fees**, and eliminates through-hole component leads below the board (avoiding the `+2.0 mm` bottom bounding-box height penalty, yielding a total 3D envelope of `46.5 × 30.0 × 13.1 mm = 18.3 cm³`).
- **Generous 3D & Surface Functional Spacing:** Net `L` ahead of `F1` has **`3.54 mm`** minimum 3D/surface clearance to all other nets (`>= 1.50 mm` required). Every other net pair on the entire PCB maintains **`>= 0.67 mm`** 3D air clearance (`>= 0.50 mm` required) and **`>= 1.23 mm`** HV surface creepage (`+0.56 mm` above the interpolated RMS creepage requirement).

---

## 3. Assembly Instructions

- **No Stacked or Hand-Formed Parts:** Every component in `bom.csv` has `hand_formed = no`. All 24 components (`C1`–`C7`, `D1`–`D4`, `F1`, `L1`, `L2`, `R1`–`R6`, `RV1`, `U1`–`U3`) are standard top-side (`F.Cu`) surface-mount parts assembled in a single automated reflow pass by JLCPCB using `gerbers.zip`, `bom.csv`, and `cpl.csv`.
- **Wire Termination (`W1`–`W4`):** Solder insulated mains input wires (`L`, `N`) and DC output wires (`+5V`, `0V`) into the four `Ø1.2 mm` bare plated through-holes marked **`L`**, **`N`**, **`+5V`**, and **`0V`** on both top and bottom silkscreens. Trim any protruding wire conductor flush (`<= 1.5 mm`) and maintain `>= 1.5 mm` air clearance around the soldered `L` joint (`W1`).
- **Enclosure Mounting:** Because the circuit is non-isolated (`0V = N`, whole board live at mains potential), install the finished assembly inside its closed, clean, dry insulating plastic enclosure (Pollution Degree 1, Overvoltage Category II), leaving at least **`2.0 mm` clear airspace above the top vents** of electrolytic capacitors `C1, C2` (`z >= 13.5 mm` above `F.Cu`) and `C4` (`z >= 10.0 mm`).

---

## 4. Remaining Physical Bench Verification Before Volume Release

1. **Conducted EMI Compliance Scan (EN 55014-1):** Measure Line and Neutral conducted emissions (`150 kHz – 30 MHz`, Quasi-Peak and Average detectors via CISPR 16-1-2 `50 Ω // 50 µH` V-AMN LISN) at `230 V AC` (`0 mA` and `50 mA` loads) inside the final plastic case to confirm physical parasitic capacitances match the simulated `> 11 dB` margin.
2. **IEC 61000-4-5 Differential Surge Testing:** Apply `±1.0 kV` (`1.2/50 µs` open-circuit, `2 Ω` source impedance) differential surges between `L` and `N` at `0°, 90°, 180°, and 270°` mains phase angles (`253 V AC` input, 5 strikes per polarity/angle) and verify zero fuse opening, zero diode degradation, and continuous `+5 V` regulation.
3. **Environmental Corner & Thermal Soak Testing:** Verify cold start into `50 mA` at `0 °C` and `207 V AC`, no-load regulation at `50 °C` and `253 V AC`, and continuous `50 mA` thermal soak at `50 °C` ambient inside the sealed plastic enclosure using thermocouples/IR camera on `U1`, `D3`, `L2`, `R1`, and `C1`/`C2`.
4. **Destructive Single-Fault Safety Tests:** Induce physical short-circuits (`C1`, `D1`, `U1` drain-to-SW, `D3`) and open-circuits (`R5` lower divider, `U2` optocoupler) at `253 V AC` over tissue paper / cheesecloth to confirm clean non-flaming fault containment (`F1` clearing or `D4` clamping without smoke, flame, or charring).
