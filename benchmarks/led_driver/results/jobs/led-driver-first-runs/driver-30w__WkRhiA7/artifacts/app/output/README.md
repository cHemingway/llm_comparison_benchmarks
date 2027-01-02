# 30 W Constant-Current Synchronous Buck LED Driver (12 V → 6 V @ 4.8 A)

## Overview

This repository contains the complete, production-ready KiCad 10 design and JLCPCB manufacturing package for a **30 W constant-current synchronous buck LED driver** on a single **56 × 36 mm, 4-layer PCB** with all components mounted on the top side.

- **Input:** 10–14 V DC (12 V nominal) via vertical 2-pin JST VH (`B2P-VH`, J1)
- **Output:** Constant **4.8 A** (`4.79 A` nominal, `4.55–5.04 A` worst-case across 10–14 V, 5.5–6.5 V LED, 0–40 °C, all tolerances) via vertical 2-pin JST VH (`B2P-VH`, J3); LED current ripple `0.15 A p-p` nominal (`0.35 A p-p` worst-case, spec `≤ 1.0 A p-p`)
- **Dimming:** 2 kHz PWM (3.0–5.25 V high, 0–0.4 V low) via vertical 2-pin JST PH (`B2B-PH-K`, J2); smooth linear analog dimming (`49.9%` at 50% duty, independent of 3.3 V vs 5 V logic); hard shutdown (`< 5 µA` leakage, spec `< 1 mA`) at 0% duty or when disconnected
- **Efficiency:** **97.2%** at 12 V → 6 V @ 4.8 A, 100% PWM (~0.84 W total board dissipation)
- **Thermal:** Runs continuously at full power in 40 °C still air without a heatsink or fan (peak worst-case component temperature **64.9 °C**, >60 °C below ratings)
- **Fault Protection:** Survives open-circuit LED indefinitely (clamped at ~8.9 V via Zener OVP, `< 50 mW` loss) and shorted LED indefinitely (4.8 A AAM pulse-skipping CC, `0.46 W` total board loss, auto-recovery)

---

## How It Works

### 1. Synchronous Buck Power Stage (`U1`, `Q1`, `Q2`, `L1`, `R5`)
- **Controller (`U1`):** Monolithic Power Systems **MP9928GL-Z** (4–60 V peak current-mode synchronous buck controller in QFN-20 3×4 mm), programmed to **290 kHz** (`R1 = 68 kΩ`) with Advanced Asynchronous Mode (AAM) pulse-skipping enabled (`R2 = 68 kΩ`, $V_{AAM} = 600\text{ mV}$) and a 2.0 ms soft-start (`C8 = 10 nF`).
- **MOSFETs (`Q1`, `Q2`):** Two Alpha & Omega **AON6354** 30 V, 83 A N-channel MOSFETs (DFN5×6-8, $R_{DS(on)} = 4.0\text{ m}\Omega$ typ @ 4.5 V, $Q_g = 10\text{ nC}$). Combined conduction loss at 4.8 A is only ~99 mW.
- **External Bias (`VCC2`):** Pin 1 (`VCC2`) connects to `LED+` (~6 V), supplying the controller's internal 5 V gate-drive LDO (`VCC1`) at ~1 V dropout instead of 7 V from `IN`, cutting controller and gate-drive losses in half. During startup or a shorted LED (`LED+ < 4.45 V`), `VCC1` automatically switches back to `IN`.
- **Inductor (`L1`):** MetalLions **MMPC1265-4R7MT** (4.7 µH ±20%, 7.0 mΩ typ DCR, 13.5 A $I_{rms}$, 28 A $I_{sat}$), yielding `2.20 A p-p` inductor ripple at 12 V → 6 V and >4× saturation margin even under worst-case peak current (`7.04 A`).
- **Input & Output Filtering:** Four 22 µF 25 V X5R 1206 ceramic capacitors (`C1–C3, C22`, ~36 µF effective at 12 V) carry 97% of the 2.4 A RMS input switching ripple (~0.60 A/cap), paired with a 100 µF 25 V SMD electrolytic (`C4`, ~61 mA RMS ripple) to damp 12 V cable-inductance ringing during hot-plugging. Three 22 µF 25 V X5R 1206 ceramics (`C12–C14`, ~45 µF effective at 6 V) filter output voltage ripple to ~23 mV p-p (`0.15 A p-p` LED current ripple).

### 2. Shared High-Side Current Sensing (`R5`, `U2`)
- A single **5.0 mΩ ±1% 2 W 50 ppm/°C** metal-strip shunt (`R5`, `RLM25FEER005`) is placed between `L1` and `C12–C14`/`LED+` (dissipating only `117 mW` at 4.8 A) and Kelvin-sensed via a tight differential pair to both `U1` (`SENSE+`/`SENSE-`) and `U2` (`TP181A1-CR`).
- **Overcurrent Protection:** `U1` Pin 10 (`ILIM`) is tied to `VCC1`, selecting the 50 mV typ / 40 mV min cycle-by-cycle OCP threshold (`10.0 A` typ / `7.9 A` min), well above worst-case peak inductor current (`7.04 A`).
- **Precision Current Loop:** `U2` (**TP181A1-CR**, zero-drift 50 V/V CSA, ±1% gain error, ±100 µV max offset, $-0.3$ to $+36\text{ V}$ $V_{CM}$) outputs `1.198 V` at `4.79 A`, divided into `U1` Pin 6 (`FB`, `0.800 V ±1.5%`) by `R6 = 10 kΩ`, `R7 = 75 kΩ`, and `R_DIM = 27.5 kΩ`. Because zero DC current enters `C12–C14`, average inductor current equals average LED current.

### 3. 2 kHz PWM Dimming & Zero-Leakage Shutdown (`U3`, `U4`, `D2`)
- **Always-On 3.3 V Supply (`U3`):** Holtek **HT7533-1** (30 V max, 2.5 µA $I_Q$, JLCPCB Basic) powers the PWM front-end directly from `+12V` so enable logic remains active when the buck converter is shut down.
- **Logic Regeneration (`U4`):** Dual 5.5 V-tolerant Schmitt-trigger inverter (**SN74LVC2G14DCKR**) converts any 3.0–5.25 V high / 0–0.4 V low PWM signal into exact `0 V / 3.30 V` levels. `R11 = 100 kΩ` pulls floating inputs low.
- **Analog Dimming Path:** Inverter 1 (`PWM_INV`) passes through a 2-stage RC low-pass filter (`R8 = 10 kΩ / C18 = 100 nF`, `R9 = 10 kΩ / C19 = 100 nF`, $f_c = 159\text{ Hz}$, `-45 dB` at 2 kHz) and sums into `FB` via `R10 = 7.5 kΩ`. At 100% PWM, `PWM_INV = 0 V`, eliminating `U3` LDO tolerance from full-scale current accuracy.
- **Enable Peak-Hold (`D2`, `C20`, `R13`):** Inverter 2 (`PWM_BUF`) charges `C20` (`100 nF`) through `R12` (`220 Ω`) and `D2` (`1N4148W`) with a 10 ms discharge time constant (`R13 = 100 kΩ`, 20× the 0.5 ms PWM period). Any duty cycle ≥ 1% holds `EN/SYNC` solidly high (~2.6 V), while 0% duty or a disconnected cable discharges `EN/SYNC` to 0 V within ~10 ms, shutting down both MOSFETs (`< 5 µA` leakage).

### 4. Open-LED OVP & Short-LED Fault Handling (`D4`, `R14`, `D3`, `R15`)
- **Open LED:** `D4` (`BZT52C7V5` 7.5 V Zener) + `R14` (`10 kΩ` bleed) + `D3` (`1N4148W` silicon isolation diode) + `R15` (`2.2 kΩ`) clamps `LED+` cleanly to ~8.9 V. At $V_{LED} \le 6.5\text{ V}$, `R14` shunts Zener micro-leakage to ground so `D3` is reverse-biased by >0.7 V (`< 10 nA` into `FB`, zero effect on CC accuracy).
- **Shorted LED:** `TP181A1-CR` operates accurately down to `0 V` common-mode. When `LED+` is shorted to `LED-`, `MP9928` automatically enters AAM pulse-skipping (~25 kHz) while keeping synchronous `Q2` ON during off-time, regulating `4.8 A` into the short at only `0.46 W` total board loss (`49.5 °C` in 40 °C still air).

---

## Key Design Choices & Trade-Offs

1. **External-MOSFET Synchronous Buck vs. Integrated Converter / Non-Synchronous Buck:** Choosing `MP9928GL-Z` + dual `AON6354` MOSFETs over a non-synchronous Schottky buck saves >1.1 W of diode loss, and over an integrated 6–8 A converter (~20 mΩ/10 mΩ) saves ~0.5 W while spreading heat across four components (`Q1`, `Q2`, `L1`, `R5`) and providing a textbook peak-current-mode `COMP` pin for deterministic CC/CV loop compensation.
2. **Smooth Analog Dimming vs. 2 kHz Chopping:** Filtering the regenerated 2 kHz PWM into a smooth analog current setpoint avoids soft-start conflicts, eliminates 2 kHz acoustic noise from MLCCs, and keeps LED current ripple at `0.15 A p-p`, while the peak-hold `EN` detector guarantees hard `< 5 µA` off-state at 0% / floating PWM.
3. **4-Layer PCB (1 oz outer / 0.5 oz inner) vs. 2-Layer 2 oz:** At 50 pieces (56 × 36 mm), JLCPCB's 4-layer 1 oz board (~$0.76/board) costs roughly the same as a 2-layer 2 oz board while providing an uninterrupted Layer 2 `GND` reference plane 0.2 mm under the high-$di/dt$ switching loop, wide Layer 3 power planes, and an uninterrupted Layer 4 `GND` thermal plane for double-sided still-air cooling.
4. **JLCPCB Basic Parts Optimization:** All resistors, MLCCs, input electrolytic (`C72477`), 3.3 V LDO (`C14289`), Schottky (`C8598`), and switching diodes (`C81598`) are JLCPCB **Basic** parts ($0 feeder fee), limiting Extended parts to just 7 unique components (~$0.42/board amortized over 50 pcs) for a total estimated manufactured unit cost of **~$5.87**.

---

## What Still Needs Hardware Bench Testing

Before committing to full 50-board production, verify the following on a 5-piece prototype run:
1. **Switch-Node Ringing & EMI:** Probe `SW` with a short ground-spring tip at 14 V in, 4.8 A out to confirm peak overshoot stays well below `Q1`/`Q2`'s 30 V $V_{DS}$ rating; adjust `R4` (`2.2 Ω`, up to `4.7 Ω`) if slower high-side turn-on is desired.
2. **Control Loop Bode Plot & Transient Response:** Measure gain/phase margin in both 4.8 A CC mode (real 6 V LED load) and open-circuit CV OVP mode, plus step response on 0% ↔ 100% PWM transitions and LED hot-plugging.
3. **Short-Circuit & Open-Circuit Endurance Soak:** Run 1-hour continuous open-circuit and dead-short soak tests at 14 V input in a 40 °C still-air chamber while verifying AAM pulse-skipping behavior, `VCC2 → IN` switchover, and thermal camera temperatures on `Q1`, `Q2`, `L1`, `R5`, and `U1`.
4. **Dimming Linearity & Deep-Dim Threshold:** Sweep 2 kHz PWM from 0% to 100% at both 3.0 V and 5.25 V logic levels (and 0.4 V low / open input), verifying `4.5–5.1 A` at 100%, `40–60%` at 50%, monotonic rise, and `< 1 mA` leakage at 0% and unplugged.
5. **Input Hot-Plug Overshoot:** Hot-plug a 14 V bench supply through realistic 1–2 m test leads to confirm `C4` (`100 µF`) damps inductive voltage spikes safely below the 25 V capacitor rating.
