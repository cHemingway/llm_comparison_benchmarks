# 230 V AC to +5 V / 50 mA Non-Isolated Power Supply

A compact, single-sided surface-mount (100% top-SMD) non-isolated off-line power supply designed for 230 V AC (207–253 V AC, 50 Hz) mains input and +5 V / 50 mA continuous output referenced directly to mains Neutral (`0V = N`).

> **WARNING — LIVE CIRCUIT:** There is **no galvanic isolation**. Every node on this PCB—including `+5V` and `0V`—is live at mains potential. The board must be mounted inside a closed, clean, dry insulating plastic enclosure (Pollution Degree 1, Overvoltage Category II) and never probed without an isolation transformer and differential probes.

---

## 1. How It Works

1. **Mains Input, Fusing & 1 kV Surge Protection (`F1`, `RV1`, `F2`, `R1A`, `R1B`):**
   - `F1` (`JFC2410-1100TS`, 1 A / 250 V AC time-lag ceramic SMD fuse, 50 A breaking capacity, $I^2t = 4.059\text{ A}^2\text{s}$) protects against shorts across the surge clamp `RV1` while easily surviving 1 kV surge pulses ($0.25\text{ A}^2\text{s} \ll 4.06\text{ A}^2\text{s}$).
   - `RV1` (`WLRSV3225-471K`, 300 V AC / 385 V DC, 700 A 8/20 µs, 15 J, 3225 SMD MOV) clamps IEC 61000-4-5 1 kV (1.2/50 µs, 2 Ω) surges of either polarity to $\le 930\text{ V}$ ($\ll 1500\text{ V}$), unlocking 0.5 mm functional air spacing downstream.
   - `F2` (`JFC2410-0200FS`, 200 mA / 250 V AC fast-acting SMD fuse, 50 A breaking, $I^2t = 0.062\text{ A}^2\text{s}$) together with anti-surge series resistors `R1A` + `R1B` ($2 \times 47\,\Omega = 94\,\Omega$, 2 W 2512) limits positive-surge peak current into `D1`/`C1` to $5.3\text{ A}$ (keeping `C1` $\le 429\text{ V} < 450\text{ V}$) while clearing any downstream short (`D1`, `C1`, `C2`, `C6`, or `U1` Drain–Source short via `D4`) on the very first mains half-cycle ($< 8\text{ ms}$) without fire.
2. **Half-Wave Rectifier & Conducted-EMI Pi Filter (`D1`, `C1`, `L1`, `R2`, `C2`, `C6`):**
   - `D1` (`M20A`, 2000 V / 1 A SMA) half-wave rectifies mains into the positive HV bus so that output `0V` connects directly to mains Neutral (`N`). Its 2000 V $V_{RRM}$ rating handles worst-case negative 1 kV surges ($1288\text{ V}$ reverse peak) with $> 700\text{ V}$ margin.
   - `C1` (2.2 µF / 450 V) – `L1` (1 mH || `R2` 1 kΩ HF damping) – `C2` (2.2 µF / 450 V || `C6` 10 nF / 630 V X7R) forms a differential-mode Pi filter giving **$-66.2\text{ dB}$ at 150 kHz** and **$-70.0\text{ dB}$ at 1 MHz** into a 50 µH / 50 Ω EN 55014-1 LISN, while holding minimum DC bus voltage at **282.1 V** under 207 V AC, $-20\%$ capacitance, and 50 mA load.
3. **High-Side Non-Isolated Buck Converter (`U1`, `C7`, `D2`, `L2`, `D3`, `C3`, `R3`, `R4`):**
   - `U1` (`LNK3204D-TL`, LinkSwitch-TN2 in SO-8C / SO-7 with omitted pin 3 for 1.94 mm HV creepage, 725 V MOSFET, 66 kHz with $\pm 4\text{ kHz}$ frequency jittering) operates in high-side buck mode with its Source pins (5–8) riding on the switch node (`SW`).
   - `C7 = 1 µF` on `BP/M` selects `LNK3204D`'s **reduced current limit** ($205\text{ mA}$ typ), ensuring **pure DCM** operation with the compact shielded 680 µH inductor `L2` (`CKNR8040Z-681MC`, 600 mA $I_{sat}$, 2.2 Ω DCR). Pure DCM eliminates freewheeling diode reverse-recovery losses and minimizes EMI.
   - `D2` (`MURS160`, 600 V, 50 ns, low-$V_F$ ~0.84 V @ 100 mA) freewheels inductor current from `N` to `SW`. Matched `D3` (`MURS160`) samples $+5\text{ V}$ onto `C3` (22 µF) relative to `SW`; `R3` (3.9 kΩ 1%) and `R4` (2.7 kΩ 1%) set the 2.00 V / 49 µA `FB` threshold, centering output voltage cleanly around 5.0 V across 0–50 mA.
4. **Output Filtering, Preload & Fail-Safe OVP (`C4`, `C5`, `D4`, `R5`):**
   - `C4` (100 µF / 16 V electrolytic) paralleled with `C5` (10 µF / 25 V 0805 MLCC) holds output ripple to **91.4 mVpp** at 50 mA and **43.0 mVpp** at no load ($\le 200\text{ mVpp}$ limit).
   - `R5` (4.7 kΩ 1%, ~1.1 mA) keeps no-load output voltage at **5.15 V** nominal (**5.46 V** absolute worst-case corner $\le 5.50\text{ V}$) with only **40.5 mW** total no-load input power.
   - `D4` (`SMAJ6.0A`, 6.0 V unidirectional 400 W TVS, JLCPCB Preferred Extended) draws $< 5\,\mu\text{A}$ normally, but clamps and shorts cleanly to blow `F2` if `U1` ever fails Drain-to-Source short, preventing 358 V from reaching `C4`, `C5`, `R5`, or the load.

---

## 2. Key Design Choices & Trade-Offs

| Choice | Rationale |
|---|---|
| **LNK3204D-TL (`C567600`) over capacitive dropper / VIPer01 / LNK304** | Capacitive dropper fails on both size (large X2 cap) and efficiency (~0.5 W no-load). `LNK3204D` halves quiescent bias current vs `LNK304` (75/113 µA vs 160/260 µA), has ±1.5% $V_{FB}$ accuracy, 725 V MOSFET, built-in pin-3 skip in SO-8C, and >2,400 pcs in stock on JLCPCB at ~$0.51 (vs limited stock / ~$1.50 for VIPer01). |
| **100% Single-Sided Top-SMD (Zero THT, Zero Stacking)** | Eliminates the 2 mm bottom-lead bounding-box penalty, eliminates JLCPCB THT & double-sided SMT assembly fees, and avoids $0.30/part hand-forming charges. Total upright box is **50.0 × 22.0 × 12.6 mm = 13.86 cm³** at ~$2.97/unit (qty 50). |
| **Dual Fusing (`F1` + `F2`) + Dual Anti-Surge Resistors (`R1A`, `R1B`)** | Separates the high-$I^2t$ surge path (`F1` + `RV1`) from downstream fault protection (`F2` + `R1A/R1B`), preventing any thick-film resistor fire during single-point shorts while keeping `C1`/`C2` strictly $< 450\text{ V}$ during a +1 kV surge. |
| **Low-$V_F$ Matched `MURS160` Diodes (`D2`, `D3`)** | At 5 V output, `D2` conducts ~98.5% of the pulse. Using `MURS160` (~0.84 V @ 100 mA, 50 ns) instead of standard `ES1J`/`US1J` (~1.15 V) saves ~15 mW at 50 mA (+3% efficiency), and using the same part for `D3` cancels temperature drift. |
| **450 V SMD Electrolytics (`C1`, `C2`, Ø6.3 × 10.5 mm)** | Smallest XY footprint (6.8 × 6.8 mm) with full 450 V DC rating (keeping even +1 kV surge peaks at 429 V below WVDC) and upright top-vent orientation (>100 mm clear). |

---

## 3. Assembly Notes (Stacked / Hand-Formed Parts)

- **No stacked or hand-formed parts are used (`hand_formed = no` for every BOM row).**
- All 23 components are standard top-side SMD parts assembled directly by JLCPCB SMT pick-and-place.
- After PCBA delivery, solder the four flying wires into the 1.2 mm plated through-holes marked **`L`**, **`N`**, **`+5V`**, and **`0V`** on the top silkscreen (`J1`–`J4`), then mount the board inside its closed insulating plastic enclosure with adequate clearance to the enclosure walls.

---

## 4. Verification Status & What Still Needs Bench Testing

### Completed in Simulation & Automated Checks
- **ngspice transient & AC:** Verified steady-state regulation, ripple, and efficiency at 0 / 20 / 50 mA across 207–253 V AC; cold startup into 50 mA at 207 V AC ($-20\%$ caps); IEC 61000-4-5 1 kV / 2 Ω surges in both polarities; Pi-filter attenuation into a 50 µH / 50 Ω LISN.
- **KiCad 10 ERC & DRC:** **0 ERC errors, 0 ERC warnings**; **0 DRC errors, 0 DRC warnings, 0 unconnected pads** with custom HV clearance rules (`psu.kicad_dru`).
- **3D Spacing Audit:** Checked all 109 metal solids (every pad, exposed terminal, and capacitor can) against the air and surface clearance tables — **0 violations**.

### Still Needed on Physical Prototypes
1. **EN 55014-1 Conducted Emissions Pre-Compliance:** Measure QP and AV emissions (150 kHz–30 MHz) on a real LISN at 230 V AC / 50 mA; fine-tune `R2` (damping) or `C6` if any high-frequency resonance appears from wiring parasitics.
2. **IEC 61000-4-5 Surge Qualification:** Apply $\pm 1\text{ kV}$ (1.2/50 µs, 2 Ω) pulses at 0°, 90°, 180°, and 270° mains phase angles (5 pulses per polarity/phase) and confirm `F1`, `F2`, `RV1`, `D1`, `C1`, `C2`, and `U1` survive with no degradation.
3. **Thermal & Worst-Case Load/Line Chamber Test:** Soak at 0 °C and 50 °C ambient across 207–253 V AC and 0–50 mA (including cold start at 0 °C into 50 mA) to confirm $4.50\text{ V} \le V_{OUT} \le 5.50\text{ V}$, ripple $\le 200\text{ mV}_{pp}$, and real no-load/20 mA/50 mA power meter readings.
4. **Destructive Single-Fault Bench Verification:** Empirically short `RV1`, `D1`, `C1`, `U1` (D–S), and open `R3` / `D3` on sacrificial boards inside a fire-test cheesecloth enclosure to confirm clean fusing of `F1`/`F2` and zero ignition.
