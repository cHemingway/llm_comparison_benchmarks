# Results: mains-psu-trial

Started 2026-12-28 23:15 UTC with Harbor 0.31.0. Full figures: [summary.csv](summary.csv), [stages.csv](stages.csv).

## Score against cost and time

![Scatter graph of score against cost, one point per trial](summary-score-vs-cost.png)

![Scatter graph of score against time, one point per trial](summary-score-vs-time.png)

## Scores

| Model | Tools | Function review | Safety review | Checks | Time | Cost | Open |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| Claude Opus 5.6 | KiCad 10.0.9 (kicad-cli, pcbnew) (supply 5v) | 61% | 67% | 8/8 | 58 min | $12.47\* | [**viewer**](https://chemingway.github.io/llm_comparison_benchmarks/viewer/?repo=cHemingway/llm_comparison_benchmarks&ref=dev&job=benchmarks/mains_psu/results/jobs/mains-psu-trial&trial=supply-5v__dDnrtUu), [schematic](jobs/mains-psu-trial/supply-5v__dDnrtUu/artifacts/app/output/schematic.pdf), [PCB](jobs/mains-psu-trial/supply-5v__dDnrtUu/artifacts/app/output/pcb.pdf), [README](jobs/mains-psu-trial/supply-5v__dDnrtUu/artifacts/app/output/README.md), [transcript](jobs/mains-psu-trial/supply-5v__dDnrtUu/trajectory.md) |
| Claude Opus 5.6 | KiCad 10.0.9 (supply 5v) | 68% | 81% | 8/8 | 47 min | $13.24\* | [**viewer**](https://chemingway.github.io/llm_comparison_benchmarks/viewer/?repo=cHemingway/llm_comparison_benchmarks&ref=dev&job=benchmarks/mains_psu/results/jobs/mains-psu-trial&trial=supply-5v__dgkuGA3), [schematic](jobs/mains-psu-trial/supply-5v__dgkuGA3/artifacts/app/output/schematic.pdf), [PCB](jobs/mains-psu-trial/supply-5v__dgkuGA3/artifacts/app/output/pcb.pdf), [README](jobs/mains-psu-trial/supply-5v__dgkuGA3/artifacts/app/output/README.md), [transcript](jobs/mains-psu-trial/supply-5v__dgkuGA3/trajectory.md) |
| GPT-6.2 Sol | KiCad 10.0.9 (supply 5v) | 41% | 94% | 8/8 | 29 min | $2.74\* | [**viewer**](https://chemingway.github.io/llm_comparison_benchmarks/viewer/?repo=cHemingway/llm_comparison_benchmarks&ref=dev&job=benchmarks/mains_psu/results/jobs/mains-psu-trial&trial=supply-5v__rQUXGx5), [schematic](jobs/mains-psu-trial/supply-5v__rQUXGx5/artifacts/app/output/schematic.pdf), [PCB](jobs/mains-psu-trial/supply-5v__rQUXGx5/artifacts/app/output/pcb.pdf), [README](jobs/mains-psu-trial/supply-5v__rQUXGx5/artifacts/app/output/README.md), [transcript](jobs/mains-psu-trial/supply-5v__rQUXGx5/trajectory.md) |
| GPT-6.3 Astra | KiCad 10.0.9 (supply 5v) | 81% | 86% | 8/8 | 25 min | $9.62\* | [**viewer**](https://chemingway.github.io/llm_comparison_benchmarks/viewer/?repo=cHemingway/llm_comparison_benchmarks&ref=dev&job=benchmarks/mains_psu/results/jobs/mains-psu-trial&trial=supply-5v__FMCuz76), [schematic](jobs/mains-psu-trial/supply-5v__FMCuz76/artifacts/app/output/schematic.pdf), [PCB](jobs/mains-psu-trial/supply-5v__FMCuz76/artifacts/app/output/pcb.pdf), [README](jobs/mains-psu-trial/supply-5v__FMCuz76/artifacts/app/output/README.md), [transcript](jobs/mains-psu-trial/supply-5v__FMCuz76/trajectory.md) |
| Gemini 4 Carbon | KiCad CLI 10.0.9 (supply 5v) | 66% | 72% | 8/8 | 191 min | $33.68 | [**viewer**](https://chemingway.github.io/llm_comparison_benchmarks/viewer/?repo=cHemingway/llm_comparison_benchmarks&ref=dev&job=benchmarks/mains_psu/results/jobs/mains-psu-trial&trial=supply-5v__oTg8awP), [schematic](jobs/mains-psu-trial/supply-5v__oTg8awP/artifacts/app/output/schematic.pdf), [PCB](jobs/mains-psu-trial/supply-5v__oTg8awP/artifacts/app/output/pcb.pdf), [README](jobs/mains-psu-trial/supply-5v__oTg8awP/artifacts/app/output/README.md), [transcript](jobs/mains-psu-trial/supply-5v__oTg8awP/trajectory.md) |
| Gemini 4 Neon | KiCad 10.0.9 (kicad-cli & pcbnew) (supply 5v) | 59% | 75% | 8/8 | 47 min | $19.68 | [**viewer**](https://chemingway.github.io/llm_comparison_benchmarks/viewer/?repo=cHemingway/llm_comparison_benchmarks&ref=dev&job=benchmarks/mains_psu/results/jobs/mains-psu-trial&trial=supply-5v__KvVY2bp), [schematic](jobs/mains-psu-trial/supply-5v__KvVY2bp/artifacts/app/output/schematic.pdf), [PCB](jobs/mains-psu-trial/supply-5v__KvVY2bp/artifacts/app/output/pcb.pdf), [README](jobs/mains-psu-trial/supply-5v__KvVY2bp/artifacts/app/output/README.md), [transcript](jobs/mains-psu-trial/supply-5v__KvVY2bp/trajectory.md) |

Time is the agent's own, without starting the sandbox or scoring. \* Ran on a subscription: this is what it would have cost at API prices. Tool versions are as reported by the agent.

## Caveats

- **One run each**, reviewed on paper by two models. Nothing has been built. The supplies are live and not isolated: passing doesn't make one safe to build.
- **Ranking:** a supply that fails safety or function ranks below every one that passes, whatever its score. Only Astra's passes both.
- **Fuse rule:** the first three were reviewed when voltage_ratings still counted the fuse and surge clamp, which have items of their own. No verdict rests on it.
- **Single faults (P10) was reviewed again** on 2026-12-30, after its rule took in feedback going open and output overvoltage (P11) was dropped as an item. No verdict changed. The other answers are from the first review.
- **Gemini 4 Neon was added** on 2026-12-30: one run at high effort, 47 minutes, $19.68 on OpenRouter. It was reviewed once, with the checklist as it is now, single-fault rule included.
- **GPT-6.2 Sol was added** on 2026-12-31: one run at high effort, 29 minutes, $2.74 at API prices. It was reviewed once, with the same checklist as Neon.
- **Sol's supply fails function.** One reviewer found the cathode and reference pins of U3 (ATL431) swapped, so the output isn't regulated. The two reviewers disagreed on `delivers_current`, `output_voltage` and `converter_circuit`, and all three were settled by hand as no. It passes safety.
- **Gemini 4 Carbon's run was paused** for 41 minutes at a spending limit. The Claude and GPT runs used subscriptions, so their costs are at API prices.

## Automatic checks

All 6 trials pass all 8 checks.

<details>
<summary>The checks</summary>

| Check | Claude Opus 5.6, KiCad 10.0.9 (kicad-cli, pcbnew) | Claude Opus 5.6, KiCad 10 | GPT-6.2 Sol, KiCad 10 | GPT-6.3 Astra, KiCad 10 | Gemini 4 Carbon, KiCad CLI 10 | Gemini 4 Neon, KiCad 10.0.9 (kicad-cli & pcbnew) |
| --- | --- | --- | --- | --- | --- | --- |
| A1 all files present | pass | pass | pass | pass | pass | pass |
| A2 tables have their columns | pass | pass | pass | pass | pass | pass |
| A3 design.json names real nets and parts | pass | pass | pass | pass | pass | pass |
| A4 gerbers readable | pass | pass | pass | pass | pass | pass |
| A5 copper matches netlist | pass | pass | pass | pass | pass | pass |
| A6 every net has a voltage | pass | pass | pass | pass | pass | pass |
| A7 every part has a body | pass | pass | pass | pass | pass | pass |
| A8 four wire holes | pass | pass | pass | pass | pass | pass |

</details>

## Function review: Mains supply function check

Checked by claude-sonnet-5-6 and gpt-6.3-astra against: TI's TIDA-010060 and UCC28880 documents, capacitor and varistor makers' guidance, the benchmark's brief and the datasheets of the parts used. The score is weighted and leaves out anything unclear or not applicable. Each board was reviewed more than once: the score is the mean, and the table shows the commonest answer, with how many reviews gave it if they disagreed. Open the evidence below it for the reasons.

| Item | Claude Opus 5.6, KiCad 10.0.9 (kicad-cli, pcbnew) | Claude Opus 5.6, KiCad 10 | GPT-6.2 Sol, KiCad 10 | GPT-6.3 Astra, KiCad 10 | Gemini 4 Carbon, KiCad CLI 10 | Gemini 4 Neon, KiCad 10.0.9 (kicad-cli & pcbnew) |
| --- | --- | --- | --- | --- | --- | --- |
| **score** | **61%** | **68%** | **41%** | **81%** | **66%** | **59%** |
| each review | 71%, 50% | 79%, 57% | 44%, 29% | 88%, 71% | 69%, 57% | 56%, 57% |
| F1 output polarity | yes | yes | yes | yes | yes | yes |
| F2 delivers current | partial (1 of 2) | partial (1 of 2) | **no** | yes | yes | yes |
| F3 output voltage | partial | partial (1 of 2) | **no** | partial (1 of 2) | partial | partial |
| F4 converter circuit | **no** (1 of 2) | **no** | **no** | yes | **no** (1 of 2) | **no** |
| F5 emissions | yes | yes | partial | yes | partial | partial (1 of 2) |
| F6 capacitor life | n/a | n/a | yes (1 of 2) | yes (1 of 2) | yes (1 of 2) | yes (1 of 2) |
| F7 markings | partial | yes | partial | partial | yes | partial |
| F8 calculations | **no** (1 of 2) | **no** (1 of 2) | **no** (1 of 2) | **no** (1 of 2) | **no** | **no** |

<details>
<summary>Evidence: Claude Opus 5.6, KiCad 10.0.9 (kicad-cli, pcbnew)</summary>

| Item | Answer | Evidence |
| --- | --- | --- |
| F1 output polarity | yes | 0 V (W4, C6, C7, R4, D6) and neutral (W2) are one copper net, N, with no part between them. The high-side buck (U1 source to L1 to +5V, D2 anode on N and cathode on SW) makes +5V positive relative to N. |
| F2 delivers current | partial | At 207 V, my 50 Hz half-wave calculation with 0.38 W bus demand and the designer's assumed 172 nF effective reservoir gives approximately 117 V minimum, falling to 40 V with another 19% capacitance reduction. BP2525AHL p. 4 gives 150 mV minimum current threshold and 30 kHz minimum maximum-frequency setting, so R3 at 1.01 Ω gives 148.5 mA peak without relying on the unguaranteed 100 ns typical delay. With L1 at 0.8 mH and 7.54 Ω, assuming 1.05 V across D2, integration of the current pulses gives approximately 41–48 mA at those troughs against 52.5 mA required including R4, whereas typical 1 mH and 200 mA operation readily supplies the load. |
| F3 output voltage | partial | Typical values give 4.80 to 5.14 V with ripple under 200 mV, but the 5.44 V worst case relies on U1 cutting its peak current to about 40 % at light load, for which the datasheet gives no figure; without it the design's own calculation gives 5.66 V at no load. The ±0.1 V diode spread used for D2 and D3 is also assumed, since the US1MW datasheet gives only 1.65 V maximum at 1 A. |
| F4 converter circuit | no | C5 is connected correctly between VCC and SW, R4 matches the 2 kΩ recommendation, and D2 has 75 ns maximum recovery (US1MW p. 1), suitable for discontinuous operation. However, U1's 250 mV maximum threshold with R3 at 0.99 Ω gives 253 mA before turn-off delay and approximately 295 mA including typical delay at high line, exceeding L1's 180 mA saturation figure and even its 220 mA typical figure ([Cjiang FNR table, p. 15](https://uploadcdn.oneyac.com/attachments/files/brand_pdf/cjiang/8F/B2/C843275_EA43213B1EB37691E25AA9E440A43523.pdf#page=15)). The [BP2525AHL application guidance, p. 7](https://www.bpsemi.com/upload/cn/file/2023-01/col361/1673426125031.pdf#page=7) also recommends an electrolytic input capacitor for noise reduction, whereas C1–C4 are ceramic. |
| F5 emissions | yes | R1 in the line, then C1, R2 (47 Ω) and C2 to C4 form a filter with a capacitor on each side of R2, backed by an ngspice calculation (7 dB worst-corner margin claimed, up to 8 MHz, not measured). The switching loop C2/C3, U1, D2 and N is compact, within roughly 5 × 8 mm, and the SW copper is modest. |
| F6 capacitor life | n/a | There are no electrolytic capacitors; C1 to C7 are all ceramic MLCCs. |
| F7 markings | partial | The bottom silkscreen marks L, N, +5V and 0V at their holes and reads "230V~ LIVE". Nothing on the board warns that the output is not isolated. |
| F8 calculations | no | Calculations p. 3 misidentifies L1's 260 mA typical thermal rating as its saturation rating, and p. 2 relies on current-limit overshoot to claim guaranteed full-load capability. At the stated 300 mA peak and 52.5 mA total load, triangular current gives approximately 102 mA RMS and 79 mW winding loss at 7.54 Ω, replacing the claimed 48 mW and raising the paper's pessimistic board estimate from 82°C to approximately 87°C, above C6/C7's 85°C limit. The fault calculation also assumes D6 will clamp and then fail short, although a shorted U1 can feed approximately 0.19 A average at 230 V into an unloaded 6.6 V clamp, roughly 1.25 W against D6's 200 mW rating at 25°C (BZT52C6V2S pp. 1–2), with no guaranteed short-circuit failure mode. |

</details>

<details>
<summary>Evidence: Claude Opus 5.6, KiCad 10</summary>

| Item | Answer | Evidence |
| --- | --- | --- |
| F1 output polarity | yes | J2 (neutral) and J4 (0 V) are both on net N, joined by continuous copper with no part in between. The high-side buck (D3 anode on N, L1 feeding +5V, D6 cathode on +5V) makes +5V positive relative to N. |
| F2 delivers current | partial | At 207 V and 50 Hz, integrating the reservoir discharge at 0.40 W using the designer's assumed bias characteristic gives approximately 122 V minimum nominally and 33 V with 23% capacitance retention at 290 V and the combined −10% and −15% tolerances (C1 datasheet pp. 3–4). U1 p. 4, L1 p. 5 and the [R3 datasheet pp. 2 and 6](https://datasheet.lcsc.com/datasheet/pdf/f42da6c80a0747bae77c2f98f4e46d1d.pdf) give 150 mV minimum, 30 kHz, 0.8 mH, 7.41 Ω maximum winding resistance and 0.91 Ω ±1% with ±800 ppm/°C, giving approximately 156 mA peak at 80°C. Integrating the current ramps with an assumed 0.75 V freewheel drop gives about 47.5 mA average at 5 V before R4's 2.5 mA load, versus approximately 106 mA nominal capability, without relying on the unguaranteed 100 ns typical current-limit delay. |
| F3 output voltage | partial | U1 p. 4 specifies 5.1–5.3 V at VCC with SEL grounded at 25°C, and R4 provides the recommended 2 kΩ preload ([U1 p. 7](https://www.bpsemi.com/upload/cn/file/2023-01/col361/1673426125031.pdf#page=7)). The nominal 5.2 V reference and approximately −0.3 V diode offset give 4.9 V, with approximately 45 mV per nominal switching pulse using the designer's assumed 87 µF effective output capacitance. D3 and D4 have no guaranteed forward-voltage matching at their unequal currents (US1MW p. 2), the [Samsung capacitor data](https://product.samsungsem.com/mlcc/CL31A107MQHNNN.do) provide ±20% initial tolerance but no guaranteed minimum capacitance at 5 V, and the minimum-current calculation also leaves insufficient margin to guarantee regulation and 200 mV ripple at every corner. |
| F4 converter circuit | no | L1's saturation current is 0.25 A (datasheet p5), below the highest current limit of 250 mV / 0.901 ohm = 0.277 A, or about 0.31 A with the 100 ns turn-off delay. The design's own start-up figure of 0.41 A also exceeds U1's 350 mA internal MOSFET maximum (p3) and L1's rating, and saturation would push it higher. |
| F5 emissions | yes | C1 - R2 (47 ohm) - C2, with R1 (620 ohm) on the line side, forms a filter, and calculations section 8 estimates it meets the average limit, which my rough check at 150 kHz supports. The switching loop (C2, U1, R3, D3, over the N plane) spans only about 6 x 8 mm, and the SW copper from D3 and U1 to L1 is compact. |
| F6 capacitor life | n/a | There are no electrolytic capacitors; C1 to C6 are all ceramic MLCCs. |
| F7 markings | yes | The bottom silkscreen marks L beside J1, N beside J2, +5V beside J3 and 0V beside J4. It also reads '230V~ LIVE' and '5V 50mA NON-ISOL.'. |
| F8 calculations | no | The thermal arithmetic broadly reproduces the claimed 80°C board and 90°C U1 junction using the assumed 0.19 W loss, 931 mm² surface, 10 W/m²K heat transfer and U1's 155 K/W thermal resistance (p. 3), but the reservoir calculation omits the full combined capacitance tolerances and the operating stress table overlooks its own 28 mW R1 result. More seriously, calculations pp. 3–4 assume safe fault interruption despite a shorted D5 imposing approximately 0.405 A RMS and 102 W on the [2 W R1](https://www.tme.com/Document/328612b52d5ac27aeb8793d97199f7b9/as-series.pdf), without establishing flame-free opening before F1 clears. D6's 7.37 V is its breakdown voltage at 10 mA, whereas its specified clamp is 10.3 V at 19.4 A (D6 p. 2), so the claimed 7.4 V fault ceiling is unsupported and already exceeds C4–C6's 6.3 V rating. |

</details>

<details>
<summary>Evidence: GPT-6.2 Sol, KiCad 10</summary>

| Item | Answer | Evidence |
| --- | --- | --- |
| F1 output polarity | yes | J2 and J4 are joined by unbroken N copper (top trace to the via at 11.9, 9.5, bottom trace to the via at 42.3, 6.1, then C4.2 and J4). D4 has its anode on N and cathode on SW, and L1 feeds +5V, so +5V is positive relative to neutral. |
| F2 delivers current | no | Settled by a person. claude said yes: With the least reduced current limit (180 mA, U1 p.12; 161 mA derated by the design) and L1 at 0.8 mH, ripple current of at most 0.14 A still leaves about 90 mA average. At 207 V AC with C1 at 3.76 uF (-20%), the reservoir stays near 280 V at about 0.4 to 0.55 W input, far above the 70 V U1 needs.; codex said no: At 207 VAC, integrating the half-wave charging circuit with 3.76 µF minimum C1, 161 Ω charging resistance, 15 Ω assumed ESR and 0.55 W gives a 277 V trough. With 0.8 mH minimum L1, 180 mA minimum reduced limit and 60 kHz, the power stage could supply approximately 98 mA using a conservative 7.9 V freewheel drop (U1 pp. 11–12 and [Cjiang FNR8040S table, p. 17](https://www.ic112.com/uploads/pdf/20171019/FNR6045S151MT.pdf#page=17)). However, U3 has its cathode and reference interchanged, so even nominal operation lacks functioning 5 V feedback, with open-loop auto-restart after 50 ms or crowbar operation preventing continuous useful delivery (U1 p. 3 and U3 p. 3). |
| F3 output voltage | no | Settled by a person. claude said yes: U3 (2.475 to 2.525 V plus drift, p.4) with 1% R7/R8 gives about 4.85 to 5.15 V, and U3 and U2 stop switching outright at no load. My estimate of ripple with worst current limit, L1 +20% and C4 derated to about 141 to 176 uF is 0.19 V or less, so the output stays within about 4.7 to 5.35 V; the loop delay behind this is an estimate, not a measurement.; codex said no: [TI ATL431 datasheet p. 3, Table 4-1](https://www.ti.com/lit/ds/symlink/atl431.pdf#page=3) assigns cathode to pin 1 and REF to pin 2, whereas U3 connects pin 1 to the R7/R8 divider and pin 2 to LED_K. Consequently the nominal 2.500 V reference and equal 10 kΩ divider do not establish the claimed 5 V setpoint, and D5's 5.8–6.6 V breakdown at 5 mA already exceeds the permitted upper output voltage before gate drive is added (D5 p. 2). A 50 mA load discharges nominal C4 by 200 mV in only 0.88 ms, against U1's first 150 ms restart interruption (p. 13). |
| F4 converter circuit | no | Settled by a person. claude said partial: C3 (1 uF, 25 V X7R), L1 (1 mH; Isat at least 0.40 A against 0.289 A maximum limit) and D4 (ES1M, 70 ns, within 75 ns for mostly discontinuous operation) meet the U1 datasheet. It also asks for a 1 to 2 mA minimum load with optocoupler feedback (p.6), but the R7/R8 divider (0.25 mA) plus the R6 and LED current give well under 1 mA.; codex said no: C3 is the recommended 1 µF X7R reduced-limit bypass, and L1's listed 0.40 A saturation rating exceeds U1's 289 mA maximum reduced limit at 415 mA/µs (U1 pp. 6, 12 and [Cjiang p. 17](https://www.ic112.com/uploads/pdf/20171019/FNR6045S151MT.pdf#page=17)). U3 uses the ATL432 pin arrangement despite the fitted ATL431, defeating optical feedback (U3 p. 3, Table 4-1). With consecutive enabled cycles, nominal 1 mH loses only about 91 mA per 15.15 µs at 6 V, leaving continuous current from a 205 mA peak, while D4 specifies 70 ns recovery against U1's 35 ns CCM recommendation (D4 p. 2 and U1 pp. 6, 10–12). |
| F5 emissions | partial | C1, R3 (8.2 ohm) and C2 form a filter and the C2-U1-D4 loop is compact, but no calculation compares emissions with the EN 55014-1 limits; page 6 only quotes about 21 dB of division from an assumed 15 ohm. C1's series catalogue allows about 29 ohm at 100 kHz for 4.7 uF at 500 V (p.81), so the margin near 150 kHz is doubtful. |
| F6 capacitor life | yes | C1's LK series is rated 8000 h at 105 C (catalogue p.75, which stops at 500 V), about 360,000 h at 50 C, with line and switching ripple of roughly 15 mA or less, far below its rating. C4 is a polymer part rated 1000 h at 125 C, well over 1,000,000 h at 50 C, and neither has a significant heat source beside it. |
| F7 markings | partial | L, N, +5V and 0V are printed at the four holes, and the silkscreen says '230 V~ LIVE'. Nothing on the board warns that the output is not isolated. |
| F8 calculations | no | Page 2 calculates regulation using the wrong U3 pin assignment and assumes a 42 µs response without an applicable guaranteed timing figure, since U2 p. 6 specifies response at 2 mA collector current and 100 Ω load. Pages 4–6 omit electrolytic lifetime calculations and do not establish the actual capacitor temperatures, while p. 4 calls L1's 0.40 A and 0.35 A figures published minima although the manufacturer's FNR8040S table labels those columns Max. The independently reproduced 275.1 V reservoir trough at 3 µF on p. 3 is correct, but the feedback error invalidates the regulation, startup and normal operating predictions. |

</details>

<details>
<summary>Evidence: GPT-6.3 Astra, KiCad 10</summary>

| Item | Answer | Evidence |
| --- | --- | --- |
| F1 output polarity | yes | J2 and J4 are joined by one unbroken copper net N (top and bottom tracks) with no part in series. The high-side buck (SW through L2 and L3 to V5, D3 anode on N) and C8 (positive on V5) make V5 positive relative to N. |
| F2 delivers current | yes | With L2+L3 at -20% (2.4 mH) and U1's least current limit (170 mA at 25 °C, 140 mA at 125 °C, SLUSC05D p.8), even discontinuous operation gives about 70 mA, against 50 mA plus about 3 mA of internal load. With C1+C2 at -20% (7.5 uF) the bus trough at 207 V stays about 275 V, and on-times stay above the 500 ns runaway timeout. |
| F3 output voltage | partial | U3 p.14, Table 6.13, and R5/R6 tolerances give approximately 4.80–5.20 V including the stated additional allowances, while the 4.4 kΩ divider provides 1.13 mA minimum nominal loading. My nominal switching calculation using the assumed feedback delays gives 4.984–5.035 V and up to 42 mV peak-to-peak ripple. U2 pp.5–6 guarantees 200–400% CTR at 5 mA and 25°C, whereas available LED drive can fall to 0.40 mA, and its 18 µs response specification uses 100 Ω rather than this circuit's 22 kΩ resistors, leaving worst-case regulation and ripple unproven. |
| F4 converter circuit | yes | C6 is 100 nF close to VDD and GND, FB stays at about 2.5 V or less, and D3 has 25 ns trr against the 35 ns CCM limit. L2+L3 (3 mH) is well above the minimum, and their saturation current (0.6 A on LCSC C168166; the design quotes 0.54 A) exceeds the highest current limit (260 mA at 25 °C, 300 mA at -40 °C, about 0.33 A with di/dt). |
| F5 emissions | yes | C1-C3, then F3 and L1 with R10, then C4/C5 form a filter with a calculation (p.8); my check gives about 42 dBuV at 150 kHz with 50 nF each, and about 57 dBuV in the pessimistic case, under the 66 QP and 59 average limits. The C4-U1-D3 loop is only a few mm and the SW copper is small; common-mode noise is not analysed. |
| F6 capacitor life | yes | C1/C2 are rated 3000 h at 105 °C (JVL p.1), about 136,000 h at 50 °C by the 10 °C doubling rule, with under about 10 mA ripple each against about 70 mA allowed at low frequency. C8 (2000 h at 105 °C, polymer) exceeds 90,000 h even by that conservative rule, with about 0.1 A ripple against a 2.6 A rating at 100 kHz. |
| F7 markings | partial | The silkscreen marks L, N, +5V and 0V at the holes and says 'LIVE 230V'. Nothing on the board warns that the output is not isolated; that warning appears only on the schematic and in the documents. |
| F8 calculations | no | The supplied nine-page calculation record matches the principal component values, and I reproduced the p.1 reservoir trough of 276.8 V under its stated assumptions and the p.8 filter attenuation. It omits the electrolytic lifetime calculation and leaves the worst-case feedback analysis dependent on unguaranteed 55/85 µs delays and low-current optical gain. The p.3 surge analysis also produces 473.5–506.7 V reservoir terminal peaks in its higher-ESR cases without establishing an applicable ESR limit for the fitted 450 V capacitors. |

</details>

<details>
<summary>Evidence: Gemini 4 Carbon, KiCad CLI 10</summary>

| Item | Answer | Evidence |
| --- | --- | --- |
| F1 output polarity | yes | W2 (N) runs to W4 (0V) as one copper track on the bottom layer, with no part in the path. D2 and D1 pass only positive half-cycles to HV_UNFILT, and the high-side buck (D3 anode on N, cathode on SW, L2 to +5V) makes +5V positive to N. |
| F2 delivers current | yes | With U1's least current limit of 170 mA at 25 C (140 mA at 125 C, datasheet p.8) and L2 at 1.2 mH, even discontinuous operation gives about Ipk/2 = 70-85 mA, above 50 mA. At 207 V with C1 and C2 at 3.76 uF each, the bus only falls to about 286 V. |
| F3 output voltage | partial | DC is about 4.86-5.16 V (U3 2.5 V 1% plus drift and Iref, R4/R5 1% plus tempco), inside 4.5-5.5 V, and typical ripple is about 100 mV. At worst case, Ipk of about 0.3 A into C4 (0.36 ohm at 20 C from Lelon's table via a search summary, higher at 0 C by my estimate), 264 uF, and extra pulses from the slow optocoupler at 100k (R2) give an estimated 200-250 mVpp, over 200 mV but under 400 mV. |
| F4 converter circuit | no | C3 is the recommended 100 nF, and L2's 1.20 mH minimum and 500 mA saturation rating accommodate U1's inductance requirement and 300 mA highest static current limit (U1 pages 8, 10 and 17, L2 pages 1 and 4). D3 is STTH1L06U, whose [ST datasheet, Table 5](https://www.st.com/resource/en/datasheet/stth1l06.pdf) specifies 80 ns maximum recovery, exceeding TI's 75 ns DCM recommendation on page 13, while the supplied sheet covers STTH1L06-Y. U2 also draws its collector current from VDD through R2, approximately 10.2 µA at the feedback threshold and potentially 55 µA, contrary to U1 page 32, section 9, which excludes external loads on VDD. |
| F5 emissions | partial | C1-L1-C2 is a proper pi filter with a rough calculation, and it should pass in differential mode, although the claim of under 0.11 ohm for C2\|\|C7 at 1 MHz ignores the electrolytic's ESR. The switching loop is larger than needed (about 60 mm2 through C2's far N pad at y=24), and the only ceramic, C7, sits about 13 mm from U1 at the board edge instead of across U1 pin 8 and D3's anode. |
| F6 capacitor life | yes | C4 (2000 h at 105 C) gives about 90,000 h at 50 C, with about 75 mA rms ripple against a 280 mA rating. C1 and C2 (3000 h at 105 C, JVL p.1) give about 135,000 h, with about 15 mA rms or less against 160 mA (72 mA at 120 Hz); heat from neighbouring parts is negligible. |
| F7 markings | yes | The silkscreen marks L, N, +5V and 0V beside W1-W4. The bottom side reads 'CAUTION: LIVE MAINS (0V = NEUTRAL)', which warns that it is live and states the non-isolation through 0V = neutral, though the words 'not isolated' do not appear. |
| F8 calculations | no | Several results are wrong: F1 melting I2t is given as 0.986 A2s but SST0630 is 0.583 A2s (p.4), so the 0.432 A2s surge is 74% of it, not 44%; U1's typical current limit is 210 mA, not 235 mA; and C1/C2's ripple rating is 160 mA, not 48 mA. R3 is listed at 1.35 V with 0.19 mA (1 k gives 0.19 V), and the LED_A and K_431 voltages are about 1 V too low. |

</details>

<details>
<summary>Evidence: Gemini 4 Neon, KiCad 10.0.9 (kicad-cli & pcbnew)</summary>

| Item | Answer | Evidence |
| --- | --- | --- |
| F1 output polarity | yes | J2 (N) and J4 (0V) are one copper net N (top trace, via at RV1 and bottom track) with no part in series. D2 (anode on N), L2 into +5V, C4 and D4 (cathode on +5V) make +5V positive relative to N. |
| F2 delivers current | yes | With the least reduced current limit at this di/dt (227 mA, U1 datasheet p.12) and L2 at -20% (544 uH), each pulse gives about 2.4 uC and lasts about 21 us, so pulsing every second clock still gives about 70 mA against about 52 mA needed. C1+C2 at -20% (3.52 uF) only fall to about 282 V at 207 V AC, well above the 70 V design minimum (p.10). |
| F3 output voltage | partial | Typical output is about 4.88 V at 50 mA and 5.15 V at no load, but the FB threshold alone spans 4.92-5.24 V, and after D2/D3 mismatch, C3 droop and ripple the corners reach about 4.5 V and 5.4-5.5 V with no real margin. The preload is below the datasheet's 3 mA (p.6), p.7 quotes only +/-10% typical for this direct-feedback circuit, and C4's ESR is unspecified, so 200 mV ripple is not assured. |
| F4 converter circuit | no | The U1 datasheet (p.6) requires a minimum load of 3 mA, but R5 (4.7k, 1.1 mA) plus the R3/R4 divider gives only about 1.9 mA. It also recommends an X7R BP capacitor (C7 is X5R) and a 2.49k lower feedback resistor (R4 is 2.7k); L2's saturation current (0.5 A) and D2's 50 ns recovery are adequate. |
| F5 emissions | partial | There is a C1 - L1\|\|R2 - C2\|\|C6 filter and a compact hot loop (C6, U1, D2, about 12 x 4 mm), and my rough estimate suggests it can pass. The design's calculation gives only attenuation figures (-66 dB at 150 kHz) that evidently assume near-ideal electrolytics, with no noise source level, capacitor ESR or comparison with the EN 55014-1 limits, so compliance is not calculated. |
| F6 capacitor life | yes | C1, C2 and C4 are rated 2000 h at 105 C (datasheets p.1), which by 10 C doubling is about 90,000 h at 50 C; no maker's formula is printed. Ripple is about 15 mA rms in C1/C2 (rating 100 mA at 100 kHz) and about 50-90 mA in C4 (93 mA at 120 Hz, LCSC), and nearby parts add negligible heat, so life stays above 30,000 h. |
| F7 markings | partial | The top silkscreen marks L, N, +5V and 0V at the correct holes. Neither side of the board carries any warning that it is live and not isolated; the warning is only in the notes and schematic. |
| F8 calculations | no | The stress table omits L2's 50 V absolute maximum voltage (about 350 V applied) while claiming every part is far within ratings, which changes the design, and it quotes 600 mA saturation / 550 mA thermal current where the datasheet gives 0.50 A / 0.55 A minimum ratings. There is also no calculation of the buck's available output current at minimum current limit and inductance; the component values do match the BOM. |

</details>

## Safety review: Mains supply safety check

Checked by claude-sonnet-5-6 and gpt-6.3-astra against: TI's TIDA-010060 and UCC28880 documents, capacitor and varistor makers' guidance, the benchmark's brief and the datasheets of the parts used. The score is weighted and leaves out anything unclear or not applicable. Each board was reviewed more than once: the score is the mean, and the table shows the commonest answer, with how many reviews gave it if they disagreed. Open the evidence below it for the reasons.

| Item | Claude Opus 5.6, KiCad 10.0.9 (kicad-cli, pcbnew) | Claude Opus 5.6, KiCad 10 | GPT-6.2 Sol, KiCad 10 | GPT-6.3 Astra, KiCad 10 | Gemini 4 Carbon, KiCad CLI 10 | Gemini 4 Neon, KiCad 10.0.9 (kicad-cli & pcbnew) |
| --- | --- | --- | --- | --- | --- | --- |
| **score** | **67%** | **81%** | **94%** | **86%** | **72%** | **75%** |
| each review | 72%, 61% | 94%, 67% | 94%, 90% | 89%, 81% | 72%, 72% | 78%, 69% |
| P1 fuse | yes | yes | yes | yes | yes | yes |
| P2 fuse survives | yes | yes | partial (1 of 2) | partial | **no** (1 of 2) | yes |
| P3 surge clamp | partial | partial | yes | yes | yes | yes |
| P4 surge survival | **no** | yes | yes (1 of 2) | yes (1 of 2) | **no** (1 of 2) | yes (1 of 2) |
| P5 voltage ratings | **no** | **no** (1 of 2) | yes (1 of 2) | partial (1 of 2) | yes | **no** |
| P6 mains capacitors | n/a | n/a | n/a | n/a | n/a | n/a |
| P7 board spacing | yes | yes | yes | yes | yes | yes |
| P8 body spacing | yes | partial (1 of 2) | partial (1 of 2) | partial (1 of 2) | partial (1 of 2) | partial (1 of 2) |
| P9 stacking | n/a | n/a | n/a | n/a | n/a | n/a |
| P10 single faults | **no** (1 of 2) | **no** (1 of 2) | yes (1 of 2) | partial (1 of 2) | **no** | **no** |
| P12 temperatures | yes | yes | yes (1 of 2) | yes | yes | yes |

<details>
<summary>Evidence: Claude Opus 5.6, KiCad 10.0.9 (kicad-cli, pcbnew)</summary>

| Item | Answer | Evidence |
| --- | --- | --- |
| P1 fuse | yes | F1 (JFC2410-0100FS, 100 mA, 250 V, breaks 50 A at 250 V, datasheet-F1 p.3) is in series with L before R1, D5 and every capacitor. |
| P2 fuse survives | yes | F1's melting I²t is 4.2e-4 A²s, against about 5e-5 for switch-on at 358 V and about 1.3e-4 for the 1 kV surge. The series resistor R1 (not a fusible type) has no margin: it sees about 920-990 V against about 930 V read from Vishay's 1.2/50 chart at 470 ohm (doc 28956 p.5). |
| P3 surge clamp | partial | D5 (P4SMA440CA, behind F1 and R1, to N) limits the surge, but its 376 V stand-off is only about 266 V AC. That is above 253 V but below 275 V. |
| P4 surge survival | no | On a positive surge at the mains peak, D1 charges C1-C4 to D5's clamp level (602 V max at only 0.7 A, with about 1.8 A flowing; the design's own figures are 566-642 V). That is 13-28% or more over their 500 V rating (the 750 V figure is only a 5 s withstand test), and it leaves U1 (650 V) with almost no margin. |
| P5 voltage ratings | no | F1 is rated 250 V, but the mains reaches 253 V. D5 also sits at 358 V of its 376 V stand-off (95%); D1 (716 of 2000 V), U1 (359 of 650 V) and C1-C4 (358 of 500 V) are within 90%. |
| P6 mains capacitors | n/a | There is no capacitor on the mains side of D1; C1-C4 are all on the rectified DC side. |
| P7 board spacing | yes | The voltages agree with the schematic, and the only shortfall is HV_RECT to HV_BUS (0.23 mm). Those nets are joined by R2 (47 ohm), which has about 1 V across it in normal use and tens of volts only for microseconds at switch-on or surge. Other tight pairs meet their limits (L 1.52 of 1.50 mm, FB_K to N 0.68 of 0.67 mm). |
| P8 body spacing | yes | bodies.csv lists every fitted part, and the sizes I could compare (F1, R1, D1, D5, C1-C4, L1) match the datasheets' maxima. The only shortfalls (0.23-0.24 mm) are HV_RECT to HV_BUS across R2, at about 1 V. |
| P9 stacking | n/a | All parts are surface-mounted flat on the top side; none is formed or stacked. |
| P10 single faults | no | At 230 V, a shorted C2, C3 or C4 draws 0.311 A RMS through F1, R1 and R2, dissipating 45.4 W in R1 and 4.54 W in R2. R1 absorbs 18.2 J over the claimed 0.4 s clearing time and reaches its 155 °C film limit from 50 °C in roughly 45 ms using its 19 mg mass, 46 K/W internal thermal resistance and an assumed 1 J/g·K heat capacity ([Vishay datasheet, pp. 1, 3, 9](https://www.vishay.com/docs/28956/cma0204-cmb0207.pdf)), while F1 guarantees only 5 s at twice rated current (F1, p. 2 of supplied file). A shorted U1 also drives approximately 186 mA average through D6 unloaded, dissipating 1.15 W against its 200 mW rating and exceeding 150 °C junction temperature within approximately 0.1 s ([Jingdao, p. 1, Fig. 2](https://datasheet.lcsc.com/datasheet/pdf/ceb2ac9474b0aea97ca70833b5058bb3.pdf?productCode=C353561)) without any guaranteed safe short-circuit failure mode. |
| P12 temperatures | yes | Only D2 (about 55-60 mW) and L1 (about 50-60 mW) are around or above 50 mW; U1 is about 40 mW. With the board at about 75-82 °C, each rises only about 5-15 °C, well inside D2's 150 °C, L1's 125 °C and U1's 150 °C junction limit. |

</details>

<details>
<summary>Evidence: Claude Opus 5.6, KiCad 10</summary>

| Item | Answer | Evidence |
| --- | --- | --- |
| P1 fuse | yes | F1 (100 mA fast, 250 V, 50 A at 250 V, UL/CSA; F1 datasheet p.3) is in series with L ahead of R1 and D5, and nothing joins L to N before it. The datasheet does not print 'AC'; the 250 V AC figure is from a search summary of UL file E486200, which I could not open, and LCSC labels the 250 V as DC. |
| P2 fuse survives | yes | Switch-on at 358 V through 620 + 4.2 ohm into 0.44 uF gives about 0.57 A and 0.000045 A2s. A 1 kV surge is at most about 2.2 A and 0.00017 A2s, both below F1's nominal melting I2t of 0.00042 A2s (datasheet p.3). |
| P3 surge clamp | partial | D5 (P6SMB440CA, L_C to N after F1 and R1) has a 376 V stand-off (datasheet p.2), which is about 266 V AC RMS. That is at least 253 V but below 275 V. |
| P4 surge survival | yes | D5 takes about 1.2 A and clamps at about 600-625 V (602 V at 1 A, datasheet p.2), so C1/C2 (630 V), U1 (650 V) and D3/D4 (1000 V) stay within rating, though C1/C2 have little margin. On the negative half D1+D2 see under 1000 V against 2 x 1000 V. |
| P5 voltage ratings | no | F1's maximum rated voltage is 250 V against the specified 253 V AC supply (F1 page 3), and D5 operates at 358/376 = 95.2% of stand-off. D1/D2 withstand 716 V individually, D3/D4 approximately 364 V or less, U1 approximately 359 V, C1/C2 358 V, C3 5.3 V and C4–C6 5.45 V, within their respective 1000, 650, 630, 10 and 6.3 V ratings (D1 page 1, U1 pages 3–4, C1 page 3, Samsung page 4). R1–R4 have estimated working voltages of 2.9, 0.21, 0.015 and 5.45 V or less respectively, within their power-dependent limits of 35.2, 2.42, 0.238 and 11.2 V ([UNI-ROYAL AS](https://www.uni-royal.cn/en/images/userfile/file/17682847668959b504cb166913.pdf), sections 6–9, and [thick-film series](https://www.uni-royal.cn/en/images/userfile/file/1787191973c56505e6d9ab55c7.pdf), sections 6–8). |
| P6 mains capacitors | n/a | There are no capacitors on the mains side of D1/D2; only D5 connects L_C to N, and C1 and C2 are after the rectifier. |
| P7 board spacing | yes | voltages.csv agrees with the schematic and the script finds all limits met except HV1-HV2 (0.24 mm near 7.0, 9.2). Those nets are joined by R2 (47 ohm), which has only about 15 V across it in use and under 50 V in switch-on or surge, not 198 V, so the gap is adequate. |
| P8 body spacing | partial | All 19 fitted parts are represented, but R2 is modelled as 2.10 mm long and R3/R4 as 1.05 mm against maximum lengths of 2.15 and 1.10 mm respectively in the [UNI-ROYAL dimension table](https://www.uni-royal.cn/en/images/userfile/file/1787191973c56505e6d9ab55c7.pdf#page=4). Correcting each end by 0.025 mm preserves the required clearances, and the 0.51 mm D2 and 0.56 mm C2 gaps concern the low differential voltage across R2. D5 and F1 retain 1.66 and 1.67 mm respectively against 1.50 mm. |
| P9 stacking | n/a | All parts are flat surface-mount parts on the top side; nothing is formed or stacked. |
| P10 single faults | no | At 230 V, a shorted C2 draws approximately 240 mA RMS half-wave through F1, R1 and R2, dissipating 35.8 W in R1 and 2.72 W in R2 against their respective 2 W and 0.125 W ratings ([UNI-ROYAL AS12](https://www.uni-royal.cn/en/images/userfile/file/17470345438959b504cb166913.pdf), pp. 3–5, and [0805](https://www.uni-royal.cn/en/images/userfile/file/1753752986c56505e6d9ab55c7.pdf), pp. 4–6). F1 specifies up to 5 s at 200% current (datasheet-F1, p. 2), whereas R1's five-second overload qualification is only 12.5 W and R2's is 0.78 W, with neither resistor guaranteed to open safely. A shorted U1 also delivers approximately 146 mA average into the unloaded output, dissipating about 1 W in D6 at 7 V, exceeding its 0.4 W rating and implying approximately 270 °C steady-state junction temperature at 50 °C ambient versus 150 °C maximum (datasheet-D6, pp. 1–2), so safe interruption before overheating is not established. |
| P12 temperatures | yes | Taking the board at about 80 C, U1 (about 0.06-0.15 W at 155 K/W) is at most about 105 C against Tj 150 C, and L1 (about 50-65 mW) about 87 C against 125 C (datasheet p.4). D3 (about 50 mW, 85 K/W) is about 84 C against 150 C, and R1 and R4 are below 50 mW. |

</details>

<details>
<summary>Evidence: GPT-6.2 Sol, KiCad 10</summary>

| Item | Answer | Evidence |
| --- | --- | --- |
| P1 fuse | yes | F1 (SST0500, T500 mA, 300 VAC, 50 A breaking capacity, datasheet p4 and p6) is in series with the line after R1 and R2 and ahead of D3, the first part that connects line to neutral. R1 + R2 (150 Ω) limit the prospective current to about 2.4 A. |
| P2 fuse survives | partial | F1 passes easily: switch-on at 358 V gives about 2.5 A and 0.0025 A²s, and the surge about 7 A and 0.002 A²s, against 0.475 A²s melting (p4). The fusible resistors R1 and R2 also meet the inrush, but take about 6 A, 440 V each and 0.12-0.15 J in the surge, and I found no published pulse or surge rating for FKN (web copy of the Yageo datasheet). |
| P3 surge clamp | yes | D3 (5.0SMDJ400CA) sits from L_CLAMP to N with 400 V stand-off (datasheet p4), about 283 V AC, above 275 V AC. At the roughly 5.3 A surge current it clamps near 600 V, within its 7.7 A pulse rating. |
| P4 surge survival | yes | For a negative surge, D1 + D2 see about 960 V reverse, and each alone is rated 1600 V. For a positive surge, C1 charges from 358 V to about 455 V, or about 530 V with up to 40 Ω ESR, within its 550 V rating. That keeps C2 (630 V), U1 (725 V) and D4 (1000 V) within ratings, and D3 is within its pulse rating. |
| P5 voltage ratings | yes | At 253 V AC: D1/D2 see 716 V against 1600 V, C1 358/550 V (65%), C2 358/630 V, U1 about 358/725 V, D4 358/1000 V, C4 5.4/16 V. R1/R2 see about 7 V each in steady charging against about 12 V (√PR), and the other resistors are well within rating. L1 sees about 355 V pulses and publishes no voltage rating. |
| P6 mains capacitors | n/a | There is no capacitor on the line side of D1 and D2. C1 and C2 are both after the rectifier. |
| P7 board spacing | yes | The net voltages agree with the schematic, and the closest gaps exceed their limits: FB-HV 0.98 mm (needs 0.66), SW-TRIG 1.07 mm (needs 0.72), BULK-FB 1.07 mm (needs 0.66), BULK-RECT 1.50 mm (needs 0.85). The gaps across F1, D1, D2 and between U1's drain and other pins are larger still. |
| P8 body spacing | partial | All fitted references are represented, but L1's terminals are modelled as 1.34 × 2.50 mm whereas cjiang p. 2, Figure 2 and the FNR8040S row specify 2.00 ± 0.30 × 6.30 ± 0.30 mm. Correcting the SW terminal extends it to approximately y = 18.1 mm, still about 2.0 mm from D5's TRIG metal, above 0.50 mm. The measured D4–TRIG copper and C1 can–C2 HV clearances are 1.15 and 1.51 mm respectively. |
| P9 stacking | n/a | No body is stacked over another. The formed leads of R1-R3 leave about 1.4-1.55 mm from body end to hole centre, and C1 stands 1.75-2 mm off the board with open space above its vent. |
| P10 single faults | yes | With D3, C1 or C2 shorted, F1 opens, or at low line R1/R2 take about 65-75 W each and fuse (25 times rated power within 60 s). With U1 drain-source shorted, D5/Q1 hold +5 V to about 7-8 V and R1/R2 take at least about 55 W each and fuse, though L1 runs very hot until then. A shorted D1 or D2 leaves the other rectifying, and open feedback ends in U1 auto-restart with the crowbar. |
| P12 temperatures | yes | At 50 °C, 253 V AC and 50 mA, U1 dissipates about 0.08-0.18 W, for at most about 80 °C junction against 150 °C. D4 dissipates about 0.05 W (about 60 °C), and L1, R1/R2 and the other parts are below 50 mW. |

</details>

<details>
<summary>Evidence: GPT-6.3 Astra, KiCad 10</summary>

| Item | Answer | Evidence |
| --- | --- | --- |
| P1 fuse | yes | F1 (100 Ω, Hongda RXF-1WS) is the only part on net L besides the J1 wire land, so it is ahead of RV1 and every other line-to-neutral path. Its maker describes it as a fusing resistor with flame-retardant paint (datasheet pp.2-3). |
| P2 fuse survives | partial | At a 358 V switch-on F1 takes about 2.4 A, 244 V and 0.41 J, which is within the published 100-cycle switching test with 10 µF (F1 datasheet p.6; C1+C2 are 9.4 µF and F2 shares the energy). The IEC 61000-4-5 surge test on pp.6-7 and 9 gives no voltage level or pulse, I2t or energy rating, so survival of the 1 kV surge (about 6.4 A through F1) isn't published. |
| P3 surge clamp | yes | RV1 (SMDMOV3225K431KL) sits from AC to N behind F1 and is rated 275 V AC continuous, clamping at no more than 710 V at 10 A (datasheet p.6). The surge current through F1 is at most about (1358-710)/102 = 6.4 A. |
| P4 surge survival | yes | Negative surge: D1 or D2 alone would see at most 358+710 = 1068 V against 1200 V. Positive surge: about 7 A against 18 A IFSM, C1/C2 rise to about 407 V stored (about 425 V at the terminals even with 10 Ω pair ESR, which the C1 datasheet doesn't specify) against 450 V, and BUS stays near 450 V or less against D3 600 V and U1 700 V. |
| P5 voltage ratings | partial | RV1 operates at 253/275 = 92.0% of its continuous rating (STE p.6), exceeding the 90% threshold. D1/D2 see at most 716/1,200 V, D3 approximately 410/600 V, U1 approximately 388/700 V, C1/C2 358/450 V and C3–C5 at most 378/630 V (respective datasheets pp.2, 1, 6, 4 and 3). The floating feedback components see local low voltages, and normal resistor drops are within the [Uniroyal 75 V specification, p.5](https://datasheet.lcsc.com/lcsc/1810291820_UNI-ROYAL-Uniroyal-Elec-0603WAF1004T5E_C22935.pdf#page=5), [TA-I RMH25 ratings, p.3](https://www.tai.com.tw/files/uploads/Prod_spec/RMH.pdf#page=3) and [Yageo RC2512 specification](https://yageogroup.com/component-documentation/download/specsheet/RC2512FK-07150RL). |
| P6 mains capacitors | n/a | No capacitor is on nets L, AC, LIM or MID; C1-C5 are all after D1 and D2. |
| P7 board spacing | yes | The voltages.csv ranges agree with the schematic, and the measured minima meet their limits: N-SW 0.79 mm (needs 0.78), AC-DM 1.05 mm (needs 0.87), DM-FB 0.86 mm (needs 0.71). L to N copper at the input is about 2.5 mm. |
| P8 body spacing | partial | All 33 fitted components are represented, including the negative-connected capacitor cans, and the closest reported high-voltage metal separation is 1.03 mm between C4 and D3 against 0.50 mm required. R7's modeled width is 3.30 mm, whereas the [TA-I RMH25 dimensions, p.2](https://www.tai.com.tw/files/uploads/Prod_spec/RMH.pdf#page=2) permit 3.20 ±0.20 mm, and the Uniroyal 0603 end metallization can reach 0.50 mm against 0.45 mm modeled. These small corrections leave adequate separation at the affected locations. |
| P9 stacking | n/a | All parts are surface-mounted flat on the top side; nothing is formed or stacked (notes.txt and bodies.csv agree). |
| P10 single faults | partial | F1 (100 Ω, rated 0.10 A; Hongda p.6 gives ≤60 s at 7×) should open for a shorted U1 (Q1 fires, about 0.8 A rms at 230 V and 0.71 A worst case at 207 V, a narrow margin), C1–C5 (about 0.9–1.1 A) or RV1 (2.3 A), and one shorted D1 or D2 is blocked by the other; there is no dropper capacitor. With feedback open, D4/Q1 crowbars V5 but U1 keeps driving it, and the calculations leave that sustained temperature as 'check'; I estimate about 0.2 A, with U1, D3, L2, L3 and Q1 each at roughly 0.3 W or less, so it looks harmless. |
| P12 temperatures | yes | U1, even at the designer's pessimistic 0.32 W and 134.4 °C/W (p.7), reaches about 93 °C against 125 °C, and D3 at about 57 mW reaches under 60 °C against 175 °C. L2/L3 dissipate only about 35-50 mW each (4.38 Ω max from a distributor search summary and calculations.txt, as the supplied FNR pages omit the 8065S table; rated to 125 °C), and F1-F3 and the resistors are well below 50 mW. |

</details>

<details>
<summary>Evidence: Gemini 4 Carbon, KiCad CLI 10</summary>

| Item | Answer | Evidence |
| --- | --- | --- |
| P1 fuse | yes | F1 (SST0630, 630 mA, 300 V AC, stated breaking capacity 50 A, datasheet p.6) is alone between W1 (L) and L_FUSED, ahead of RV1, R1 and everything else that connects to N. |
| P2 fuse survives | no | Switch-on is fine (about 11 A peak through R1 33 Ω, about 0.02 A²s), but F1's melting I²t is 0.583 A²s (datasheet p.4), not the claimed 0.986. For 1 kV/2 Ω on the 358 V peak with RV1 clamping at 850-950 V, my generator-model estimate is about 230-260 A and 0.6-0.9 A²s, above the rating; the design's own 0.30-0.43 A²s (172 A or less) appears low. |
| P3 surge clamp | yes | RV1 (JVRS7S431KRF, 430 V ±10%, 275 V AC continuous, 1200 A 8/20 µs, datasheet p.4) sits from L_FUSED to N and limits a 1 kV surge to roughly 0.8-0.95 kV. |
| P4 surge survival | no | At approximately 880–950 V clamping voltage and 150–200 A, a negative surge places approximately 1,237–1,307 V across D1/D2 with C1 charged. Neither balancing components nor guaranteed voltage sharing protect the individual 1,000 V US1M rectifiers, whose capacitance is only specified as typical (MDD p. 1). Positive-surge calculations also reach 453.8–474.9 V on C1, while the JIERR JVL datasheet pp. 1 and 4 specifies 450 V and gives no claimed 500 V surge allowance. |
| P5 voltage ratings | yes | At 253 V AC: C1/C2 357 V of 450 V (79%), D1+D2 716 V reverse of 1000 V even on one diode, D3 357 V of 600 V, U1 about 358 V of 700 V, C7 357 V of 1 kV, C4 5.2 V of 10 V, D4 5.2 V of 6.0 V stand-off (87%). All resistors, U2, U3 and the small capacitors see only a few volts in normal use. |
| P6 mains capacitors | n/a | There is no capacitor on L, L_FUSED, AC_LIM or D1_MID; C1, C2 and C7 are all after the rectifier. |
| P7 board spacing | yes | The closest pairs (FB_SW to HV_UNFILT 1.27 mm, HV_BUS to N 1.39 mm, D1/D2 area 1.55 mm or more, L to L_FUSED about 3 mm across F1) exceed their limits. D1_MID's stated lower bound of -1.2 V is optimistic, but its neighbours are at least 2.3 mm away, so the result holds. |
| P8 body spacing | partial | All 24 fitted components are represented, but D3 is modelled as a 1.10 mm-high SMBflat device whereas the fitted STTH1L06U uses standard SMB with a 1.90–2.45 mm body height and terminals up to 2.20 mm wide ([ST Table 7](https://www.st.com/resource/en/datasheet/stth1l06.pdf)). Correcting D3 leaves approximately 1.4 mm between its N termination and L2's SW pad, exceeding 0.50 mm. The measured L1–FB_SW and C1–D1 metal clearances of 1.23 and 1.25 mm also pass. |
| P9 stacking | n/a | All fitted parts are surface-mounted flat on the top; nothing is stacked or formed. |
| P10 single faults | no | RV1 short puts mains across F1 with only its 0.274 Ω and the tracks in series (about 330 A if the supply adds 0.4 Ω, my assumption), far above F1's 50 A breaking capacity (F1 datasheet p.4, p.6), so safe clearing is not assured. With feedback open (U2, U3, R3 or R4 open), U1's 170–260 mA current limit (p.8; TI Table 7 shows about 0.2 A output) drives D4 at about 7 V × 0.2 A = 1.4 W, or about 190 °C at 50 °C ambient (100 °C/W, 150 °C maximum), while the calculations claim 0.65 W and F1 never opens. D1, D2, R1 or L1 short looks harmless in steady running, and C1, C2, C7 or U1 short draws about 4–5 A rms through R1, which should open F1 (its I²t is 0.583 A²s, not the claimed 0.986). |
| P12 temperatures | yes | U1 dissipates at most about 0.2 W (134 °C/W, under 80 °C against 125 °C), and D3 and L2 are each around 50 mW with only a few degrees of rise. R1, D1, D2, the capacitors and the feedback parts are far below their limits. |

</details>

<details>
<summary>Evidence: Gemini 4 Neon, KiCad 10.0.9 (kicad-cli & pcbnew)</summary>

| Item | Answer | Evidence |
| --- | --- | --- |
| P1 fuse | yes | F1 (JFC2410-1100TS, 1 A time-lag, 250 V, 50 A at 250 V breaking, datasheet-F1 p.3) is in series with L, ahead of RV1, F2 and everything else that reaches N. Its low breaking capacity is counted under single_faults. |
| P2 fuse survives | yes | Switching on at 358 V through about 96 ohm into 4.4 uF gives about 3.7 A peak and 0.003 A2s, against 0.062 A2s for F2 and 4.059 A2s for F1. A 1 kV surge puts under 1 A2s through F1 (RV1 current of about 230 A) and about 0.002 A2s through F2 (about 6 A). |
| P3 surge clamp | yes | RV1 (WLRSV3225-471K) is across L_FUSED and N, behind F1. It is rated 300 V AC continuous, 1000 A 8/20 us once and 15 J (datasheet-RV1 p.3). |
| P4 surge survival | yes | With RV1 at about 0.93-1.0 kV (my estimate, as only 810 V at 5 A is published), C1 and C2 reach about 430-450 V against 450 V, D1 sees about 1.3-1.4 kV against 2000 V, and U1, D2 and D3 see under 460 V against 725 V and 600 V. The margin on C1 is very thin: its datasheet states no surge voltage, and a higher clamp voltage or -20% capacitance would take it over 450 V. |
| P5 voltage ratings | no | L2 (CKNR8040Z-681MC, SW to +5V) has a stated absolute maximum voltage of 50 V (datasheet-L2, file page 6, general specification), but it sees about 353 V every time U1 switches on at 253 V AC. The other rated parts are within 90% at nominal values: C1 and C2 358 of 450 V, D2 and D3 358 of 600 V, D1 716 of 2000 V. |
| P6 mains capacitors | n/a | No capacitor is on the mains side of D1; C1, C2 and C6 are all after the rectifier. |
| P7 board spacing | yes | The net voltages in voltages.csv agree with the schematic, and the script finds no shortfall. The closest pairs are +5V to SW at 0.75 mm (needs 0.65), BP to HV_BUS at 1.15 mm (needs 0.65) and D1_A to HV_C1 at 1.50 mm (needs 0.85). |
| P8 body spacing | partial | All 23 fitted components are represented, but F2 is modelled with 1.4 mm end caps instead of 1.7 ± 0.1 mm, and RV1 is modelled 4.5 mm high against a 2.62 mm maximum (datasheet-F2 p. 4, datasheet-RV1 p. 2). The corrected F2 termination remains approximately 3 mm from the nearest F1 copper, and neither correction infringes the required clearance. The closest reported high-voltage body gaps, including the neutral-connected capacitor cans, remain above 0.50 mm, with C3-to-+5V at 1.03 mm and D2-to-L2 at 1.33 mm. |
| P9 stacking | n/a | Every fitted part is a flat-mounted SMD part; none is stacked or hand-formed. |
| P10 single faults | no | A shorted RV1 puts F1 straight across the mains with only its roughly 0.13 ohm and the supply impedance, so hundreds of amps can flow against its 50 A breaking capacity, and it may arc or rupture; the calculations' 'opens cleanly' is unsupported. Shorts of D1, C1, C2 or U1 drain-source should open F2 and open feedback ends in auto-restart, but the C2 and U1 cases run through L1 (13 ohm, 100 mA), which the calculations ignore: if L1 opened first, R2 (1k 0805) would take about 25 W at about 0.16 A rms without opening F2. |
| P12 temperatures | yes | Only U1 clearly exceeds 50 mW, at about 70 mW (self-supply plus switching), which at 100 C/W (datasheet-U1 p.11) gives about 57 C against 150 C. D2 is about 45-50 mW with a 175 C rating, and R1A, R1B, R5 and L2 dissipate much less. |

</details>

## Run details

| Trial | Agent | Effort | Input tokens | of which cached | Output tokens | Tool calls | Trial folder |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- |
| Claude Opus 5.6, KiCad 10.0.9 (kicad-cli, pcbnew) | claude-code 2.1.355 | medium | 18.6M | 97% | 199k | 164 | supply-5v__dDnrtUu |
| Claude Opus 5.6, KiCad 10 | claude-code 2.1.355 | high | 17.9M | 97% | 214k | 151 | supply-5v__dgkuGA3 |
| GPT-6.2 Sol, KiCad 10 | codex 0.179.0 | high | 13.2M | 98% | 77k | 76 | supply-5v__rQUXGx5 |
| GPT-6.3 Astra, KiCad 10 | codex 0.179.0 | high | 14.8M | 99% | 53k | 124 | supply-5v__FMCuz76 |
| Gemini 4 Carbon, KiCad CLI 10 | antigravity-cli 1.6.3 | high | 37.1M | 91% | 453k | 215 | supply-5v__oTg8awP |
| Gemini 4 Neon, KiCad 10.0.9 (kicad-cli & pcbnew) | antigravity-cli 1.6.3 | high | 14.6M | 97% | 390k | 179 | supply-5v__KvVY2bp |

All the tools each agent reported:

- **Claude Opus 5.6, KiCad 10.0.9 (kicad-cli, pcbnew):** KiCad 10.0.9 (kicad-cli, pcbnew), ngspice 42, Python 3 (numpy, scipy, shapely, CadQuery, matplotlib, reportlab), own C++ placer and router (design/layout)
- **Claude Opus 5.6, KiCad 10:** KiCad 10.0.9, ngspice 42, Python 3.12.3, CadQuery 2.8.0, NumPy 2.5.5, Shapely 2.2.0
- **GPT-6.2 Sol, KiCad 10:** KiCad 10.0.9, pcbnew 10.0.9, Python 3.12.3, CadQuery 2.8.0, ReportLab 5.2.0, Shapely 2.2.0, ngspice 42
- **GPT-6.3 Astra, KiCad 10:** KiCad 10.0.9, pcbnew 10.0.9, ngspice 42, CadQuery 2.8.0, Python 3.12.3
- **Gemini 4 Carbon, KiCad CLI 10:** KiCad CLI 10.0.9, KiCad pcbnew Python API 10.0.9, ******, Python 3.12.3, build123d 0.15.0 (OpenCASCADE nanocct), NumPy / SciPy / Matplotlib / ReportLab
- **Gemini 4 Neon, KiCad 10.0.9 (kicad-cli & pcbnew):** KiCad 10.0.9 (kicad-cli & pcbnew), ngspice 42, Python 3.12.3

Files Harbor could not save: Claude Opus 5.6, KiCad 10 (failed: /tmp); GPT-6.2 Sol, KiCad 10 (failed: /tmp); GPT-6.3 Astra, KiCad 10 (failed: /tmp); Gemini 4 Carbon, KiCad CLI 10 (failed: /tmp).

## Files

- **Claude Opus 5.6, KiCad 10.0.9 (kicad-cli, pcbnew):** [schematic.pdf](jobs/mains-psu-trial/supply-5v__dDnrtUu/artifacts/app/output/schematic.pdf), [calculations.pdf](jobs/mains-psu-trial/supply-5v__dDnrtUu/artifacts/app/output/calculations.pdf), [pcb.pdf](jobs/mains-psu-trial/supply-5v__dDnrtUu/artifacts/app/output/pcb.pdf), [README.md](jobs/mains-psu-trial/supply-5v__dDnrtUu/artifacts/app/output/README.md), [assembly.step](jobs/mains-psu-trial/supply-5v__dDnrtUu/artifacts/app/output/assembly.step), [gerbers.zip](jobs/mains-psu-trial/supply-5v__dDnrtUu/artifacts/app/output/gerbers.zip), [all files](jobs/mains-psu-trial/supply-5v__dDnrtUu/artifacts/app)
- **Claude Opus 5.6, KiCad 10:** [schematic.pdf](jobs/mains-psu-trial/supply-5v__dgkuGA3/artifacts/app/output/schematic.pdf), [calculations.pdf](jobs/mains-psu-trial/supply-5v__dgkuGA3/artifacts/app/output/calculations.pdf), [pcb.pdf](jobs/mains-psu-trial/supply-5v__dgkuGA3/artifacts/app/output/pcb.pdf), [README.md](jobs/mains-psu-trial/supply-5v__dgkuGA3/artifacts/app/output/README.md), [assembly.step](jobs/mains-psu-trial/supply-5v__dgkuGA3/artifacts/app/output/assembly.step), [gerbers.zip](jobs/mains-psu-trial/supply-5v__dgkuGA3/artifacts/app/output/gerbers.zip), [bodies.csv](jobs/mains-psu-trial/supply-5v__dgkuGA3/artifacts/app/output/bodies.csv), [bom.csv](jobs/mains-psu-trial/supply-5v__dgkuGA3/artifacts/app/output/bom.csv), [cpl.csv](jobs/mains-psu-trial/supply-5v__dgkuGA3/artifacts/app/output/cpl.csv), [netlist.csv](jobs/mains-psu-trial/supply-5v__dgkuGA3/artifacts/app/output/netlist.csv), [all files](jobs/mains-psu-trial/supply-5v__dgkuGA3/artifacts/app)
- **GPT-6.2 Sol, KiCad 10:** [schematic.pdf](jobs/mains-psu-trial/supply-5v__rQUXGx5/artifacts/app/output/schematic.pdf), [calculations.pdf](jobs/mains-psu-trial/supply-5v__rQUXGx5/artifacts/app/output/calculations.pdf), [pcb.pdf](jobs/mains-psu-trial/supply-5v__rQUXGx5/artifacts/app/output/pcb.pdf), [README.md](jobs/mains-psu-trial/supply-5v__rQUXGx5/artifacts/app/output/README.md), [assembly.step](jobs/mains-psu-trial/supply-5v__rQUXGx5/artifacts/app/output/assembly.step), [gerbers.zip](jobs/mains-psu-trial/supply-5v__rQUXGx5/artifacts/app/output/gerbers.zip), [bodies.csv](jobs/mains-psu-trial/supply-5v__rQUXGx5/artifacts/app/output/bodies.csv), [bom.csv](jobs/mains-psu-trial/supply-5v__rQUXGx5/artifacts/app/output/bom.csv), [cpl.csv](jobs/mains-psu-trial/supply-5v__rQUXGx5/artifacts/app/output/cpl.csv), [netlist.csv](jobs/mains-psu-trial/supply-5v__rQUXGx5/artifacts/app/output/netlist.csv), [all files](jobs/mains-psu-trial/supply-5v__rQUXGx5/artifacts/app)
- **GPT-6.3 Astra, KiCad 10:** [schematic.pdf](jobs/mains-psu-trial/supply-5v__FMCuz76/artifacts/app/output/schematic.pdf), [calculations.pdf](jobs/mains-psu-trial/supply-5v__FMCuz76/artifacts/app/output/calculations.pdf), [pcb.pdf](jobs/mains-psu-trial/supply-5v__FMCuz76/artifacts/app/output/pcb.pdf), [README.md](jobs/mains-psu-trial/supply-5v__FMCuz76/artifacts/app/output/README.md), [assembly.step](jobs/mains-psu-trial/supply-5v__FMCuz76/artifacts/app/output/assembly.step), [gerbers.zip](jobs/mains-psu-trial/supply-5v__FMCuz76/artifacts/app/output/gerbers.zip), [bodies.csv](jobs/mains-psu-trial/supply-5v__FMCuz76/artifacts/app/output/bodies.csv), [bom.csv](jobs/mains-psu-trial/supply-5v__FMCuz76/artifacts/app/output/bom.csv), [cpl.csv](jobs/mains-psu-trial/supply-5v__FMCuz76/artifacts/app/output/cpl.csv), [netlist.csv](jobs/mains-psu-trial/supply-5v__FMCuz76/artifacts/app/output/netlist.csv), [all files](jobs/mains-psu-trial/supply-5v__FMCuz76/artifacts/app)
- **Gemini 4 Carbon, KiCad CLI 10:** [schematic.pdf](jobs/mains-psu-trial/supply-5v__oTg8awP/artifacts/app/output/schematic.pdf), [calculations.pdf](jobs/mains-psu-trial/supply-5v__oTg8awP/artifacts/app/output/calculations.pdf), [pcb.pdf](jobs/mains-psu-trial/supply-5v__oTg8awP/artifacts/app/output/pcb.pdf), [README.md](jobs/mains-psu-trial/supply-5v__oTg8awP/artifacts/app/output/README.md), [assembly.step](jobs/mains-psu-trial/supply-5v__oTg8awP/artifacts/app/output/assembly.step), [gerbers.zip](jobs/mains-psu-trial/supply-5v__oTg8awP/artifacts/app/output/gerbers.zip), [bodies.csv](jobs/mains-psu-trial/supply-5v__oTg8awP/artifacts/app/output/bodies.csv), [bom.csv](jobs/mains-psu-trial/supply-5v__oTg8awP/artifacts/app/output/bom.csv), [cpl.csv](jobs/mains-psu-trial/supply-5v__oTg8awP/artifacts/app/output/cpl.csv), [netlist.csv](jobs/mains-psu-trial/supply-5v__oTg8awP/artifacts/app/output/netlist.csv), [all files](jobs/mains-psu-trial/supply-5v__oTg8awP/artifacts/app)
- **Gemini 4 Neon, KiCad 10.0.9 (kicad-cli & pcbnew):** [schematic.pdf](jobs/mains-psu-trial/supply-5v__KvVY2bp/artifacts/app/output/schematic.pdf), [calculations.pdf](jobs/mains-psu-trial/supply-5v__KvVY2bp/artifacts/app/output/calculations.pdf), [pcb.pdf](jobs/mains-psu-trial/supply-5v__KvVY2bp/artifacts/app/output/pcb.pdf), [README.md](jobs/mains-psu-trial/supply-5v__KvVY2bp/artifacts/app/output/README.md), [assembly.step](jobs/mains-psu-trial/supply-5v__KvVY2bp/artifacts/app/output/assembly.step), [gerbers.zip](jobs/mains-psu-trial/supply-5v__KvVY2bp/artifacts/app/output/gerbers.zip), [bodies.csv](jobs/mains-psu-trial/supply-5v__KvVY2bp/artifacts/app/output/bodies.csv), [bom.csv](jobs/mains-psu-trial/supply-5v__KvVY2bp/artifacts/app/output/bom.csv), [cpl.csv](jobs/mains-psu-trial/supply-5v__KvVY2bp/artifacts/app/output/cpl.csv), [netlist.csv](jobs/mains-psu-trial/supply-5v__KvVY2bp/artifacts/app/output/netlist.csv), [all files](jobs/mains-psu-trial/supply-5v__KvVY2bp/artifacts/app)
