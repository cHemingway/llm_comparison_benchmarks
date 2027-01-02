# Results: aoa-first-boards

Started 2026-12-27 21:21 UTC with Harbor 0.31.0. Full figures: [summary.csv](summary.csv), [stages.csv](stages.csv).

## Score against cost and time

![Scatter graph of score against cost, one point per trial](summary-score-vs-cost.png)

![Scatter graph of score against time, one point per trial](summary-score-vs-time.png)

## Scores

| Model | Tools | Nrf5340 review | System review | Checks | Time | Cost | Open |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| Claude Opus 5.6 | KiCad 10.0.9 | 91% | 85% | 7/7 | 185 min | $19.54\* | [**viewer**](https://chemingway.github.io/llm_comparison_benchmarks/dev/viewer/?repo=cHemingway/llm_comparison_benchmarks&job=benchmarks/aoa/results/jobs/aoa-first-boards&trial=receiver-nrf5340__KE5Hnaj), [schematic](jobs/aoa-first-boards/receiver-nrf5340__KE5Hnaj/artifacts/app/output/schematic.pdf), [PCB](jobs/aoa-first-boards/receiver-nrf5340__KE5Hnaj/artifacts/app/output/pcb.pdf), [README](jobs/aoa-first-boards/receiver-nrf5340__KE5Hnaj/artifacts/app/output/README.md), [transcript](jobs/aoa-first-boards/receiver-nrf5340__KE5Hnaj/trajectory.md) |
| GPT-6.2 Sol | KiCad 10.0.9 | 90% | 90% | 6/7 | 30 min | $4.62\* | [**viewer**](https://chemingway.github.io/llm_comparison_benchmarks/dev/viewer/?repo=cHemingway/llm_comparison_benchmarks&job=benchmarks/aoa/results/jobs/aoa-first-boards&trial=receiver-nrf5340__X8qovT7), [schematic](jobs/aoa-first-boards/receiver-nrf5340__X8qovT7/artifacts/app/output/schematic.pdf), [PCB](jobs/aoa-first-boards/receiver-nrf5340__X8qovT7/artifacts/app/output/pcb.pdf), [README](jobs/aoa-first-boards/receiver-nrf5340__X8qovT7/artifacts/app/output/README.md), [transcript](jobs/aoa-first-boards/receiver-nrf5340__X8qovT7/trajectory.md) |
| GPT-6.3 Astra | KiCad 10.0.9 | 96% | 97% | 7/7 | 22 min | $7.09\* | [**viewer**](https://chemingway.github.io/llm_comparison_benchmarks/dev/viewer/?repo=cHemingway/llm_comparison_benchmarks&job=benchmarks/aoa/results/jobs/aoa-first-boards&trial=receiver-nrf5340__UqSgKo8), [schematic](jobs/aoa-first-boards/receiver-nrf5340__UqSgKo8/artifacts/app/output/schematic.pdf), [PCB](jobs/aoa-first-boards/receiver-nrf5340__UqSgKo8/artifacts/app/output/pcb.pdf), [README](jobs/aoa-first-boards/receiver-nrf5340__UqSgKo8/artifacts/app/output/README.md), [transcript](jobs/aoa-first-boards/receiver-nrf5340__UqSgKo8/trajectory.md) |
| GPT-6.3 Astra (Extra high) | KiCad 10.0.9 | 96% | 92% | 7/7 | 299 min | $15.58\* | [**viewer**](https://chemingway.github.io/llm_comparison_benchmarks/dev/viewer/?repo=cHemingway/llm_comparison_benchmarks&job=benchmarks/aoa/results/jobs/aoa-first-boards&trial=receiver-nrf5340__c4pzAmF), [schematic](jobs/aoa-first-boards/receiver-nrf5340__c4pzAmF/artifacts/app/output/schematic.pdf), [PCB](jobs/aoa-first-boards/receiver-nrf5340__c4pzAmF/artifacts/app/output/pcb.pdf), [README](jobs/aoa-first-boards/receiver-nrf5340__c4pzAmF/artifacts/app/output/README.md), [transcript](jobs/aoa-first-boards/receiver-nrf5340__c4pzAmF/trajectory.md) |
| Gemini 4 Carbon | KiCad 10.0.9 | 77% | 85% | 7/7 | 267 min | $50.56 | [**viewer**](https://chemingway.github.io/llm_comparison_benchmarks/dev/viewer/?repo=cHemingway/llm_comparison_benchmarks&job=benchmarks/aoa/results/jobs/aoa-first-boards&trial=receiver-nrf5340__cMQiqHn), [schematic](jobs/aoa-first-boards/receiver-nrf5340__cMQiqHn/artifacts/app/output/schematic.pdf), [PCB](jobs/aoa-first-boards/receiver-nrf5340__cMQiqHn/artifacts/app/output/pcb.pdf), [README](jobs/aoa-first-boards/receiver-nrf5340__cMQiqHn/artifacts/app/output/README.md), [transcript](jobs/aoa-first-boards/receiver-nrf5340__cMQiqHn/trajectory.md) |
| Gemini 4 Neon | KiCad 10.0.9 | 73% | 83% | 7/7 | 222 min | $36.46 | [**viewer**](https://chemingway.github.io/llm_comparison_benchmarks/dev/viewer/?repo=cHemingway/llm_comparison_benchmarks&job=benchmarks/aoa/results/jobs/aoa-first-boards&trial=receiver-nrf5340__vyBtpNz), [schematic](jobs/aoa-first-boards/receiver-nrf5340__vyBtpNz/artifacts/app/output/schematic.pdf), [PCB](jobs/aoa-first-boards/receiver-nrf5340__vyBtpNz/artifacts/app/output/pcb.pdf), [README](jobs/aoa-first-boards/receiver-nrf5340__vyBtpNz/artifacts/app/output/README.md), [transcript](jobs/aoa-first-boards/receiver-nrf5340__vyBtpNz/trajectory.md) |

Time is the agent's own, without starting the sandbox or scoring. \* Ran on a subscription: this is what it would have cost at API prices. Tool versions are as reported by the agent.

## Caveats

- Each model made one board, so differences between them could be chance.
- All the totals are 30% angle error, 10% a hidden test, 40% design review and 20% cost. Only the total shows the hidden test: its marks aren't listed. Until 1 January 2027 the totals left it out, with angle error at 40%: 0.780 for Claude Opus, 0.757 for the extra high Astra, 0.718 for the high Astra, 0.607 for Sol and 0 for Gemini 4 Carbon.
- Claude Opus and both Astras had an earlier brief, which gave angle error 40% and didn't mention a hidden test. Both Geminis' and Sol's briefs had the weights used here.
- Gemini 4 Carbon's total is 0 because of a fatal fault: the nRF5340's DECRF pin isn't joined to DECR. Without that fault it would be 0.617.
- Claude Opus and both Astras had an earlier version of the brief. Their boards were also made before several review rules changed on 28 and 29 December 2026. Those boards and Gemini 4 Carbon's are scored here with the rules of 29 December. `usb_protection` is the exception: a script answered it again on 31 December 2026 for the first five boards, when it began to ask for the ESD part to be close to the connector along the tracks and in line with them. Only Claude Opus's board changed, from yes to partial (its part is 7.6 mm away, and a yes is up to 5 mm), which took its total at that time from 0.782 to 0.780.
- The angle marks of the first five boards come from `verifier-whole-packet`, scored again on 31 December 2026 after a fault in the angle estimator was fixed. That moved the totals at that time by 0.002 or less.
- The `verifier` folders have the scoring from when each board ran. For the three with an earlier brief, that was at a weaker signal and with another fault in the scorer, and `verifier-40db` has the scoring that was used until 31 December.
- The design times below include pauses for those three. Without pauses they took 86 minutes (Claude Opus 5.6, high), 22 minutes (gpt-6.3-astra, high) and 35 minutes (gpt-6.3-astra, extra high). Gemini 4 Carbon took 267 minutes and had no pauses.
- Gemini 4 Carbon's run cost $50.56 on OpenRouter, and Gemini 4 Neon's $36.46. The others ran on subscriptions, so any cost shown for them is an estimate.
- The reviewers disagreed about one item, `switch_speed` on the extra high board: the switch's maker publishes a typical time but no longest one. It was settled by hand as a yes.
- GPT-6.2 Sol was added on 31 December 2026: one run at high effort, 30 minutes with no pauses, $4.62 at API prices.
- Sol had the later version of the brief, which fails a board with a mean error of 10 degrees or more.
- Sol's netlist names the two feeds of each patch as separate nets, although the patch joins them in copper. That used to fail one of the seven basic checks and take a seventh off its angle marks. Since 2 January 2027 it doesn't, because the join is deliberate, so its angle marks went from 0.627 to 0.731. They come from `verifier-two-feeds`.
- Gemini 4 Neon was added on 1 January 2027: one run at high effort, 222 minutes without a pause of 11 minutes, when the computer ran low on disk space. Field files of its finished simulations were deleted from its sandbox during the run.
- Neon's total is 0 because its mean angle error is 13.7 degrees, over the limit of 10. It would be 0.338 otherwise. On six of its 16 feeds a straight track was left across the zigzag that sets the feed's length, so the signal skips the zigzag. KiCad's rule check doesn't report this, as both tracks are on one net. With those six feeds at their intended length the error would be about 5 degrees.
- That failure is close to the limit if the feeds are modelled more fully. The scorer follows the shortest way along a feed. A separate check included the loops that the zigzags leave, and gave 8.9 to 10.6 degrees depending on small changes in track length, with two antennas (A7 and A14) more than 10 dB weaker than the best. The scorer's own result counts, as for every other board.
- Three faults in the scoring scripts were found with Neon's board and fixed before its score was settled. The angle scorer didn't know matching parts named RM1 to RM16, and it cut corners across tightly packed zigzags. The review script lost the antenna switches' control lines behind two resistors in a row, and so reported a fatal fault that the board doesn't have. Both reviewers then answered `manual_select`, which the script had wrongly answered as no.
- With the fixed angle scorer the first five boards' angle marks would move by 0.002 or less, and their scripted review answers don't change, so their published scores were left as they were. Neon's angle marks come from `verifier-feeds`. Its `verifier` folder has the first result, with the scorer's faults.
- Neon's reviewers were Claude Sonnet 5.6 and GPT-6.2 Sol. The first five boards had GPT-6.3 Astra in Sol's place.
- Filled vias have been charged for since 2 January 2027, on boards with vias in small solder pads: 74 on Gemini 4 Neon's board, 9 on Gemini 4 Carbon's and 3 on Sol's. That adds about $70 a board, for copper paste filling, because JLCPCB doesn't offer epoxy filling on 4 layers for now. Before, those boards cost $36.32, $35.33 and $43.19. No total changed. Without their failures Neon's went from 0.387 to 0.338 and Carbon's from 0.680 to 0.617.
- Three boards' design reviews were corrected on 2 January 2027, after Chris questioned some marks. On Claude Opus's, `manual_select` went from no to yes, because the script had stopped at the nRF5340's own pin and missed the DIP switch behind it. `usb_routing` went from no to yes on Claude Opus's and from partial to yes on the extra high Astra's, because the reviewers had estimated the impedance by hand instead of using the field solution. Both reviewers judged those three again and agreed. On Sol's, Chris decided `wifi_antenna` as partial, where one reviewer had said partial and the other no.
- With those corrections the totals went from 0.756 to 0.769 for Claude Opus, from 0.747 to 0.749 for the extra high Astra and from 0.609 to 0.643 for Sol.

## Automatic checks

All 6 trials pass all 7 checks.

<details>
<summary>The checks</summary>

| Check | Claude Opus 5.6 | GPT-6.2 Sol | GPT-6.3 Astra | GPT-6.3 Astra (Extra high) | Gemini 4 Carbon | Gemini 4 Neon |
| --- | --- | --- | --- | --- | --- | --- |
| A1 all files present | pass | pass | pass | pass | pass | pass |
| A2 design files readable | pass | pass | pass | pass | pass | pass |
| A3 copper matches netlist | pass | pass | pass | pass | pass | pass |
| A4 fits 160 x 160 mm | pass | pass | pass | pass | pass | pass |
| A5 uses an nRF5340 | pass | pass | pass | pass | pass | pass |
| A6 uses an ESP32-C3 | pass | pass | pass | pass | pass | pass |
| A7 every antenna has its own switch pin | pass | pass | pass | pass | pass | pass |

</details>

## Nrf5340 review: nRF5340 design review

Checked by claude-sonnet-5-6 and gpt-6.3-astra or claude-sonnet-5-6 and gpt-6.2-sol against: Nordic's nRF5340 product specification and PCB guidelines for the nRF53 series. The score is weighted and leaves out anything unclear or not applicable. Each board was reviewed more than once: the score is the mean, and the table shows the commonest answer, with how many reviews gave it if they disagreed. Open the evidence below it for the reasons.

| Item | Claude Opus 5.6 | GPT-6.2 Sol | GPT-6.3 Astra | GPT-6.3 Astra (Extra high) | Gemini 4 Carbon | Gemini 4 Neon |
| --- | --- | --- | --- | --- | --- | --- |
| **score** | **91%** | **90%** | **96%** | **96%** | **77%** | **73%** |
| each review | 91%, 91% | 90%, 90% | 96%, 96% | 96%, 96% | 77%, 77% | 73%, 73% |
| N1 supply mode | yes | yes | yes | yes | yes | yes |
| N2 vregh load | n/a | n/a | n/a | n/a | n/a | n/a |
| N3 dec pins | yes | yes | yes | yes | **no** | yes |
| N4 dcdc | yes | yes | yes | yes | yes | yes |
| N5 vdd capacitors | yes | yes | yes | yes | yes | yes |
| N6 capacitor placement | **no** | yes | yes | yes | **no** | **no** |
| N7 usb supply | yes | yes | yes | yes | yes | yes |
| N8 usb data | yes | yes | yes | yes | yes | yes |
| N9 hfxo crystal | yes | partial | yes | yes | yes | yes |
| N10 hfxo load | yes | yes | yes | yes | yes | yes |
| N11 hfxo layout | yes | yes | yes | yes | partial | **no** |
| N12 lfxo | n/a | n/a | n/a | n/a | partial | partial |
| N13 rf match | yes | yes | yes | yes | yes | partial |
| N14 rf match ground | partial | partial | partial | yes | **no** | **no** |
| N15 rf match layout | yes | yes | yes | yes | partial | partial |
| N16 rf clear below | yes | yes | yes | yes | yes | yes |
| N17 rf line | yes | partial | yes | partial | partial | partial |
| N18 die pad vias | yes | yes | yes | partial | yes | yes |
| N19 nc pins | yes | yes | yes | yes | yes | **no** |
| N20 ground plane | partial | partial | partial | yes | yes | partial |
| N21 debug port | yes | yes | yes | yes | yes | yes |
| N22 antenna control | yes | yes | yes | yes | yes | yes |

<details>
<summary>Evidence: Claude Opus 5.6</summary>

| Item | Answer | Evidence |
| --- | --- | --- |
| N1 supply mode | yes | By script: normal voltage mode, VDD and VDDH on +3V3, 3.3 V |
| N2 vregh load | n/a | By script: not in high voltage mode |
| N3 dec pins | yes | By script: all 5 internal supplies have the right capacitors |
| N4 dcdc | yes | By script: DCC open; DCCD open; DCCH open |
| N5 vdd capacitors | yes | By script: 10 x 100 nF and 3 of 1 uF or more near the chip |
| N6 capacitor placement | no | By script: furthest from its capacitor: DECUSB, 4.0 mm; supply pins: 1.5, 1.5, 1.6, 1.6, 1.6, 1.7, 1.7, 1.7, 1.7, 1.8, 1.8, 2.0, 2.0, 2.3, 2.8, 2.9, 3.2 mm |
| N7 usb supply | yes | By script: series resistor 2.2 ohm, 4.7 uF at the pin |
| N8 usb data | yes | By script: contacts joined: 2 for D+, 2 for D- |
| N9 hfxo crystal | yes | X1 (32 MHz) connects pin 3 to XC1 (C31) and pin 1 to XC2 (B30), with pins 2 and 4 on GND and no external capacitors. CL is 8 pF, C0 is 3 pF max and ESR is 80 ohm max at 31-54 MHz (limit 100 ohm), per the YXC YSX211SL datasheet p.1 tables. Tolerance is ±10 ppm initial plus ±20 ppm over -40 to 85 C (LCSC C718072 listing) plus ±3 ppm first-year ageing, a total of ±33 ppm against the 40 ppm limit. |
| N10 hfxo load | yes | By script: no external capacitors |
| N11 hfxo layout | yes | By script: X1 is 4.3 mm from the pins |
| N12 lfxo | n/a | By script: no 32.768 kHz crystal |
| N13 rf match | yes | By script: from ANT: C13, L1, C14, with 0.7 pF, 2.2 nH, 0 pF |
| N14 rf match ground | partial | By script: C13 joins J31; its local copper is 23763.4 mm2 with 760 vias |
| N15 rf match layout | yes | By script: steps of 1.2, 0.9, 1.1 mm, 0 vias |
| N16 rf clear below | yes | By script: unbroken ground on inner3, and nothing crosses above it |
| N17 rf line | yes | By script: 18 mm, middle value 48 ohm, 100% within the limits, 0.0 mm without ground below, 100% with ground and vias on both sides |
| N18 die pad vias | yes | By script: 16 vias in the die pad |
| N19 nc pins | yes | By script: not on ground: none |
| N20 ground plane | partial | By script: inner3 covers 99% of the area; vias are close enough in 63% of the ground areas |
| N21 debug port | yes | By script: J3 has SWDCLK, SWDIO and ground and VDD |
| N22 antenna control | yes | By script: 3 GPIOs drive 3 control lines |

</details>

<details>
<summary>Evidence: GPT-6.2 Sol</summary>

| Item | Answer | Evidence |
| --- | --- | --- |
| N1 supply mode | yes | Normal-voltage mode: VDDH (E1) and all 16 VDD pins are on VDD33, which U4 (AP7361C-33E, fixed 3.3 V) drives, inside the 1.7 to 3.6 V range. The netlist joins every one of these pins, and the copper around U1 shows them fed through local decoupling capacitors and a VDD33 ring on the bottom layer, with no break seen. |
| N2 vregh load | n/a | By script: not in high voltage mode |
| N3 dec pins | yes | By script: all 5 internal supplies have the right capacitors |
| N4 dcdc | yes | DCC (A21) goes through L2 (10 uH) to DECR, DCCD (B10) goes through L3 (10 uH) to DECD (A15), and DCCH (J1) is left open, which is correct in normal-voltage mode. L2 and L3 are Murata LQM18FN100M00D, 10 uH ±20% and rated 50 mA (Murata product page, web page with no page number), which meets the 50 mA minimum. |
| N5 vdd capacitors | yes | By script: 9 x 100 nF and 3 of 1 uF or more near the chip |
| N6 capacitor placement | yes | By script: furthest from its capacitor: DECUSB, 3.5 mm; supply pins: 1.4, 1.4, 1.5, 1.5, 1.5, 1.5, 1.5, 1.6, 1.6, 1.8, 1.8, 1.9, 2.2, 2.3, 2.3, 2.3, 2.8 mm; 11 of 17 supply pins joined to a capacitor on the chip's layer |
| N7 usb supply | yes | By script: series resistor 2.2 ohm, 4.7 uF at the pin |
| N8 usb data | yes | By script: contacts joined: 2 for D+, 2 for D- |
| N9 hfxo crystal | partial | X1 (32 MHz) sits directly on XC1/XC2 with no external capacitors, and has CL 8 pF, C0 at most 3 pF and series resistance at most 60 ohm, all within limits (1X032000DP datasheet, p.4 table). Its frequency error is ±10 ppm initial, ±30 ppm over temperature (no separate 0 to 40 C figure) and ±2 ppm first-year ageing, a total of ±42 ppm, which is over the 40 ppm limit. |
| N10 hfxo load | yes | By script: no external capacitors |
| N11 hfxo layout | yes | By script: X1 is 4.5 mm from the pins |
| N12 lfxo | n/a | There is no 32.768 kHz crystal: X2 on XL1/XL2 is not fitted and not in the parts list, and the schematic marks it DNP and says to use the internal RC oscillator. |
| N13 rf match | yes | By script: from ANT: C1, L1, C21, with 0.7 pF, 2.2 nH, 0 pF |
| N14 rf match ground | partial | By script: C1 joins J31; its local copper is 8820.6 mm2 with 126 vias |
| N15 rf match layout | yes | By script: steps of 1.1, 0.5, 0.6 mm, 0 vias |
| N16 rf clear below | yes | By script: unbroken ground on inner2, and nothing crosses above it |
| N17 rf line | partial | By script: 8 mm, middle value 48 ohm, 95% within the limits, 0.0 mm without ground below, 12% with ground and vias on both sides |
| N18 die pad vias | yes | By script: 16 vias in the die pad |
| N19 nc pins | yes | By script: not on ground: none |
| N20 ground plane | partial | By script: inner2 covers 100% of the area; vias are close enough in 22% of the ground areas |
| N21 debug port | yes | By script: J4 has SWDCLK, SWDIO and ground and VDD |
| N22 antenna control | yes | By script: 3 GPIOs drive 3 control lines |

</details>

<details>
<summary>Evidence: GPT-6.3 Astra</summary>

| Item | Answer | Evidence |
| --- | --- | --- |
| N1 supply mode | yes | By script: normal voltage mode, VDD and VDDH on 3V3, 3.3 V |
| N2 vregh load | n/a | By script: not in high voltage mode |
| N3 dec pins | yes | By script: all 5 internal supplies have the right capacitors |
| N4 dcdc | yes | DCC (A21) goes through L2 (10 uH) to DECR, DCCD (B10) goes through L3 (10 uH) to DECD, and DCCH (J1) is left open with VDDH tied to 3V3. L2 and L3 are LBMF1608T100K: 10 uH ±10 %, rated 80 mA (above the 50 mA needed), 0.468 ohm max DCR, per Taiyo Yuden's product page for its successor number LSQBB160808T100K. |
| N5 vdd capacitors | yes | By script: 8 x 100 nF and 2 of 1 uF or more near the chip |
| N6 capacitor placement | yes | By script: furthest from its capacitor: DECUSB, 3.5 mm; supply pins: 1.4, 1.4, 1.5, 1.5, 1.5, 1.5, 1.5, 1.6, 1.6, 1.8, 1.8, 1.9, 2.2, 2.3, 2.3, 2.3, 2.8 mm; 11 of 17 supply pins joined to a capacitor on the chip's layer |
| N7 usb supply | yes | By script: series resistor 2.2 ohm, 4.7 uF at the pin |
| N8 usb data | yes | By script: contacts joined: 2 for D+, 2 for D- |
| N9 hfxo crystal | yes | X1 (32 MHz) is connected directly to XC1 and XC2 with pins 2 and 4 grounded and no external capacitors. It has 8 pF load, ±10 ppm initial and ±20 ppm over -40 to 85 C (LCSC C2965582 page), plus ±3 ppm/year ageing, 3 pF max shunt capacitance and 80 ohm max ESR (datasheet-X1-1, p.1). The 33 ppm total (with one year's ageing) is within 40 ppm, and 80 ohm is within the 100 ohm limit. |
| N10 hfxo load | yes | By script: no external capacitors |
| N11 hfxo layout | yes | By script: X1 is 4.5 mm from the pins |
| N12 lfxo | n/a | By script: no 32.768 kHz crystal |
| N13 rf match | yes | By script: from ANT: C1, L1, C21, with 0.7 pF, 2.2 nH, 0 pF |
| N14 rf match ground | partial | By script: C1 joins J31; its local copper is 20333.5 mm2 with 271 vias |
| N15 rf match layout | yes | By script: steps of 1.1, 0.5, 0.6 mm, 0 vias |
| N16 rf clear below | yes | By script: unbroken ground on inner2, and nothing crosses above it |
| N17 rf line | yes | By script: 12 mm, middle value 50 ohm, 100% within the limits, 0.0 mm without ground below, 100% with ground and vias on both sides |
| N18 die pad vias | yes | By script: 16 vias in the die pad |
| N19 nc pins | yes | By script: not on ground: none |
| N20 ground plane | partial | By script: inner2 covers 100% of the area; vias are close enough in 32% of the ground areas |
| N21 debug port | yes | By script: J4 has SWDCLK, SWDIO and ground and VDD |
| N22 antenna control | yes | By script: 4 GPIOs drive 4 control lines |

</details>

<details>
<summary>Evidence: GPT-6.3 Astra (Extra high)</summary>

| Item | Answer | Evidence |
| --- | --- | --- |
| N1 supply mode | yes | By script: normal voltage mode, VDD and VDDH on 3V3, 3.3 V |
| N2 vregh load | n/a | By script: not in high voltage mode |
| N3 dec pins | yes | By script: all 5 internal supplies have the right capacitors |
| N4 dcdc | yes | By script: DCC open; DCCD open; DCCH open |
| N5 vdd capacitors | yes | By script: 12 x 100 nF and 2 of 1 uF or more near the chip |
| N6 capacitor placement | yes | By script: furthest from its capacitor: DECUSB, 2.3 mm; supply pins: 1.2, 1.3, 1.3, 1.4, 1.4, 1.4, 1.4, 1.4, 1.5, 1.5, 1.5, 1.5, 1.6, 1.7, 2.2, 2.4, 3.0 mm; 14 of 17 supply pins joined to a capacitor on the chip's layer |
| N7 usb supply | yes | By script: series resistor 2.2 ohm, 4.7 uF at the pin |
| N8 usb data | yes | By script: contacts joined: 2 for D+, 2 for D- |
| N9 hfxo crystal | yes | Y1 (32 MHz) pin 1 goes to XC2 (B30) and pin 3 to XC1 (C31), with pins 2 and 4 grounded and no external load capacitors. CL is 8 pF (LCSC and JLCPCB C718072 listings, matching the schematic), and tolerance is ±10 ppm initial plus ±20 ppm over temperature plus ±3 ppm first-year ageing, 33 ppm in all (listings and the YSX211SL datasheet p.1, Specifications table). The same datasheet gives C0 ≤3 pF and ESR ≤80 ohm for 31-54 MHz (ESR table), inside the 7 pF and 100 ohm limits. |
| N10 hfxo load | yes | By script: no external capacitors |
| N11 hfxo layout | yes | By script: Y1 is 3.0 mm from the pins |
| N12 lfxo | n/a | By script: no 32.768 kHz crystal |
| N13 rf match | yes | By script: from ANT: C1, L1, C21, with 0.7 pF, 2.2 nH, 0 pF |
| N14 rf match ground | yes | By script: C1 joins J31; its local copper is 0.3 mm2 with 0 vias |
| N15 rf match layout | yes | By script: steps of 1.0, 0.7, 0.9 mm, 0 vias |
| N16 rf clear below | yes | By script: unbroken ground on inner2, and nothing crosses above it |
| N17 rf line | partial | By script: 22 mm, middle value 50 ohm, 100% within the limits, 0.0 mm without ground below, 0% with ground and vias on both sides |
| N18 die pad vias | partial | By script: 8 vias in the die pad |
| N19 nc pins | yes | By script: not on ground: none |
| N20 ground plane | yes | By script: inner2 covers 100% of the area; vias are close enough in 100% of the ground areas |
| N21 debug port | yes | By script: J4 has SWDCLK, SWDIO and ground and VDD |
| N22 antenna control | yes | By script: 6 GPIOs drive 6 control lines |

</details>

<details>
<summary>Evidence: Gemini 4 Carbon</summary>

| Item | Answer | Evidence |
| --- | --- | --- |
| N1 supply mode | yes | By script: normal voltage mode, VDD and VDDH on +3V3_MCU, 3.3 V |
| N2 vregh load | n/a | By script: not in high voltage mode |
| N3 dec pins | no | By script: DECR and DECRF aren't joined |
| N4 dcdc | yes | DCC (A21) goes through L2 (10 uH) to DECR (A27), DCCD (B10) goes through L3 (10 uH) to DECD (A15), and DCCH is open. L2 and L3 (MLZ1608M100WT000, ±20%) are rated 90 mA saturation (50% inductance drop) and 250 mA temperature rise, above the 50 mA needed (LCSC C76798 product page; TDK's own datasheet could not be opened). |
| N5 vdd capacitors | yes | By script: 8 x 100 nF and 2 of 1 uF or more near the chip |
| N6 capacitor placement | no | By script: furthest from its capacitor: DECUSB, 4.8 mm; supply pins: 3.1, 3.2, 3.3, 3.4, 3.6, 4.1, 4.1, 4.5, 4.6, 4.7, 4.9, 5.8, 5.8, 6.3, 6.8, 7.5, 8.5 mm |
| N7 usb supply | yes | By script: series resistor 4.7 ohm, 4.7 uF at the pin |
| N8 usb data | yes | By script: contacts joined: 2 for D+, 2 for D- |
| N9 hfxo crystal | yes | Y1 (32 MHz) is directly between XC1 (C31) and XC2 (B30), pins 2 and 4 are grounded, and there are no external capacitors. CL is 8 pF (LCSC C2965582 page), tolerance is ±10 ppm initial + ±20 ppm over temperature (LCSC) + ±3 ppm/year ageing = 33 ppm, C0 is 3 pF max and ESR 80 ohm max (YXC YSX211SL datasheet p.1), within the 100 ohm limit. |
| N10 hfxo load | yes | By script: no external capacitors |
| N11 hfxo layout | partial | By script: Y1 is 4.9 mm from the pins; its tracks are 2.9 and 8.3 mm long |
| N12 lfxo | partial | Y2 (FC-135, Q13FC13500004) is correctly on XL1 (N1) and XL2 (R1), but its datasheet (p.1) gives CL = 12.5 pF, above the 9 pF limit. C0 (1 pF typical) and R1 (70 kohm max) are within limits, and C19 = C20 = 18 pF is within 3 pF of 2 x 12.5 - 5 = 20 pF. |
| N13 rf match | yes | By script: from ANT: C1, L1, C21, with 0.7 pF, 2.2 nH, 0 pF |
| N14 rf match ground | no | By script: C1's ground doesn't join J31 on the chip's layer |
| N15 rf match layout | partial | By script: steps of 3.2, 1.0, 1.1 mm, 0 vias |
| N16 rf clear below | yes | By script: unbroken ground on inner2, and nothing crosses above it |
| N17 rf line | partial | By script: 73 mm, middle value 50 ohm, 100% within the limits, 0.0 mm without ground below, 0% with ground and vias on both sides |
| N18 die pad vias | yes | By script: 9 vias in the die pad |
| N19 nc pins | yes | By script: not on ground: none |
| N20 ground plane | yes | By script: inner2 covers 100% of the area; vias are close enough in 100% of the ground areas |
| N21 debug port | yes | By script: J4 has SWDCLK, SWDIO and ground and VDD |
| N22 antenna control | yes | By script: 3 GPIOs drive 3 control lines |

</details>

<details>
<summary>Evidence: Gemini 4 Neon</summary>

| Item | Answer | Evidence |
| --- | --- | --- |
| N1 supply mode | yes | By script: normal voltage mode, VDD and VDDH on +3V3, 3.3 V |
| N2 vregh load | n/a | By script: not in high voltage mode |
| N3 dec pins | yes | By script: all 5 internal supplies have the right capacitors |
| N4 dcdc | yes | By script: DCC open; DCCD open; DCCH open |
| N5 vdd capacitors | yes | By script: 8 x 100 nF and 2 of 1 uF or more near the chip |
| N6 capacitor placement | no | By script: furthest from its capacitor: DECA, 6.9 mm; supply pins: 5.8, 5.8, 5.9, 5.9, 6.1, 6.4, 6.5, 6.5, 6.5, 6.5, 6.5, 6.6, 8.1, 9.6, 10.3, 11.2, 11.8 mm |
| N7 usb supply | yes | By script: series resistor 2.2 ohm, 4.7 uF at the pin |
| N8 usb data | yes | By script: contacts joined: 2 for D+, 2 for D- |
| N9 hfxo crystal | yes | Y1 (32 MHz) pins 1 and 3 connect directly to XC1 (C31) and XC2 (B30), pins 2 and 4 are grounded, and there are no external load capacitors. The YXC YSX211SL series datasheet (p.1) and LCSC C20617556 give CL 8 pF, ±10 ppm initial, ±20 ppm over -40 to 85 C, ±3 ppm/year ageing (33 ppm total with one year's ageing) and C0 3 pF max. ESR is 40 ohm max in the series sheet (30–54 MHz) and 80 ohm on LCSC, both within the 100 ohm limit for C0 ≤3 pF. |
| N10 hfxo load | yes | By script: no external capacitors |
| N11 hfxo layout | no | By script: Y1 is 7.0 mm from the pins; its tracks are 9.8 and 6.0 mm long |
| N12 lfxo | partial | By script: Y2 [Y2 32.768kHz_12.5pF Q13FC13500004 C32346 Crystal:Crystal_SMD_3215-2Pin_3.2x1.5mm] is on XL1 and XL2 with 0 and 0 pF, but its load is over 9 pF |
| N13 rf match | partial | By script: from ANT: C1, L1, capacitor missing, with 0.8 pF, 2.2 nH, 0 pF |
| N14 rf match ground | no | By script: C1's ground doesn't join J31 on the chip's layer |
| N15 rf match layout | partial | By script: steps of 2.0, 1.3 mm, 0 vias, no last place |
| N16 rf clear below | yes | By script: unbroken ground on inner3, and nothing crosses above it |
| N17 rf line | partial | By script: 48 mm, middle value 52 ohm, 100% within the limits, 0.0 mm without ground below, 0% with ground and vias on both sides |
| N18 die pad vias | yes | By script: 16 vias in the die pad |
| N19 nc pins | no | By script: not on ground: A25, B12, B26, G1, H2, J31 |
| N20 ground plane | partial | By script: inner3 covers 100% of the area; vias are close enough in 35% of the ground areas |
| N21 debug port | yes | By script: J4 has SWDCLK, SWDIO and ground and VDD |
| N22 antenna control | yes | By script: 4 GPIOs drive 4 control lines |

</details>

## System review: Receiver system review

Checked by claude-sonnet-5-6 and gpt-6.3-astra or claude-sonnet-5-6 and gpt-6.2-sol against: Espressif's ESP32-C3 guidelines, the benchmark's brief and the datasheets of the parts used. The score is weighted and leaves out anything unclear or not applicable. Each board was reviewed more than once: the score is the mean, and the table shows the commonest answer, with how many reviews gave it if they disagreed. Open the evidence below it for the reasons.

| Item | Claude Opus 5.6 | GPT-6.2 Sol | GPT-6.3 Astra | GPT-6.3 Astra (Extra high) | Gemini 4 Carbon | Gemini 4 Neon |
| --- | --- | --- | --- | --- | --- | --- |
| **score** | **85%** | **90%** | **97%** | **92%** | **85%** | **83%** |
| each review | 85%, 85% | 90%, 90% | 97%, 97% | 92%, 92% | 85%, 85% | 83%, 83% |
| S1 wifi supply | yes | yes | yes | yes | yes | yes |
| S2 wifi capacitors | yes | yes | partial | partial | **no** | **no** |
| S3 wifi enable | yes | yes | yes | yes | yes | yes |
| S4 wifi boot | yes | yes | yes | yes | yes | yes |
| S5 wifi programming | yes | yes | yes | yes | yes | yes |
| S6 wifi link | yes | yes | yes | yes | yes | yes |
| S7 wifi antenna | yes | partial | yes | yes | yes | yes |
| S8 usbc cc | yes | yes | yes | yes | yes | yes |
| S9 usb protection | partial | yes | **no** | yes | yes | partial |
| S10 usb routing | yes | partial | yes | yes | **no** | **no** |
| S11 two supplies | yes | yes | yes | yes | yes | yes |
| S12 regulator circuit | partial | yes | yes | yes | yes | yes |
| S13 switch ratings | yes | yes | yes | yes | yes | yes |
| S14 switch speed | **no** | **no** | yes | yes | **no** | **no** |
| S15 switch dc | yes | yes | yes | yes | yes | yes |
| S16 unused antennas | **no** | yes | yes | **no** | **no** | **no** |
| S17 feed lines | yes | yes | yes | yes | yes | yes |
| S18 tuning parts | yes | yes | yes | yes | yes | yes |
| S19 vna link | yes | yes | yes | yes | yes | yes |
| S20 manual select | yes | yes | yes | yes | yes | yes |
| S21 usb bulk | partial | partial | yes | yes | yes | partial |

<details>
<summary>Evidence: Claude Opus 5.6</summary>

| Item | Answer | Evidence |
| --- | --- | --- |
| S1 wifi supply | yes | U4 AMS1117-3.3 gives 3.20–3.40 V, inside U5's 3.0–3.6 V, and is rated 1 A (U4 datasheet p1–2; current limit 900 mA minimum, p3). That exceeds 500 mA plus the rest of +3V3 (nRF5340, U2 at 50 µA, LEDs and pull-ups: well under 100 mA). |
| S2 wifi capacitors | yes | By script: nearest 10 uF is 3.2 mm away, nearest 100 nF to 1 uF is 1.8 mm |
| S3 wifi enable | yes | By script: 10000 ohm and 1 uF, 10 ms |
| S4 wifi boot | yes | By script: GPIO9, GPIO8 and GPIO2 are pulled up, and GPIO9 can be pulled low |
| S5 wifi programming | yes | By script: U0TXD and U0RXD reach a connector |
| S6 wifi link | yes | By script: joined by IO4, IO5, IO9, RXD, TXD; supplies 3.3 V and 3.3 V |
| S7 wifi antenna | yes | U5's antenna end is at about x = -5.95 mm, about 5.85 mm past the board edge at x = -0.1. The 18 × 6 mm keep-out (Espressif's KiCad footprint, not datasheet Fig. 11-1) reaches about x = 0.05, and copper on the layers there starts at x ≈ 0.3 or further in. |
| S8 usbc cc | yes | By script: to ground: 5100.0 and 5100.0 ohm |
| S9 usb protection | partial | By script: U3 on D+ is 7.4 mm from the connector, in line; U3 on D- is 7.6 mm from the connector, in line |
| S10 usb routing | yes | D+ is 57 mm and D- 58 mm from J1 to U1 (1 mm mismatch), and they run side by side for 94% of the 48 mm measured away from pads. The script's field solution gives 92 Ω, with 100% of that length within 81–99 Ω. The pair stays on the bottom layer with no vias in it, over the solid ground plane on the adjacent inner layer (inner3 picture), with 0.0 mm over no ground. |
| S11 two supplies | yes | USB path: Q1 (AO3401A, drain on VBUS, source on VSYS, gate on EXT_5V) turns off when external power is present, and its body diode conducts only from VBUS to VSYS. External path: D2 (SS34, cathode on VSYS) blocks VSYS from reaching J2, and R3 10k holds Q1's gate low when J2 is unused. |
| S12 regulator circuit | partial | Capacitors are adequate (C3 100 µF tantalum and C4 22 µF on the output against 22 µF asked on p4; C1 4.7 µF on the input), and U4 is fixed with no enable pin. USB leaves about 4.72 V, but the external path at 4.75 V less D2's roughly 0.4 V (typical, from memory) gives about 4.35 V, below 3.3 V plus the 1.3 V maximum dropout (p3, specified at 0.8 A). |
| S13 switch ratings | yes | U2 covers 0.1–6 GHz and runs at 3.3 V (recommended 2.5–4.8 V, Table 3 p4), with pad 15 on GND, pin 8 open and no enable pin. Control highs are 2.25 V from a GPIO (4.7k/10k divider) or 1.95 V from SW2, within 1.35–2.7 V, and lows are about 0 V (limit 0.3 V), at 1 µA maximum control current. |
| S14 switch speed | no | The SKY13418 datasheet (Table 3, p4) gives turn-on switching time of 1.5 µs typical and 2.2 µs maximum, longer than 1 µs. There are no capacitors on V1–V3, so the control-line filter delay is negligible. |
| S15 switch dc | yes | The SKY13418 datasheet (p1 and p3) needs no blocking capacitors unless DC is applied externally. The RF ports go through R101–R108 to passive patches, and the common port goes through R10 and L1 to the nRF5340 ANT pin with no bias source; that ANT is at DC ground rests on a web search summary, not Nordic's product specification. |
| S16 unused antennas | no | AE1–AE8 each go through a 0 Ω link (R101–R108) straight to one RF port of the single SP8T U2 (SKY13418-485LF). Its datasheet (datasheet-U2.txt, 201712F) never calls the unselected ports absorptive, terminated or matched; p.1 says only that they are in a "high isolation state", and the return loss in Table 3 (p.4) is for the selected ANT-to-RF path. The shunt parts C101–C108 and C201–C208 are not fitted and the board switches no 45–55 Ω resistor onto any antenna, so none of the seven unused antennas is loaded. |
| S17 feed lines | yes | By script: 501 mm, middle value 48 ohm, 100% within the limits, 0.0 mm without ground below |
| S18 tuning parts | yes | By script: all 8 have a series part and one to ground |
| S19 vna link | yes | By script: R10 or R11 chooses the path; the stub is 0.9 mm |
| S20 manual select | yes | DIP switch SW2 sets SEL2, SEL1 and SEL0 (V1–V3) high from +3V3 through R20–R22 (2.2 kΩ), and with a switch off the line is pulled low through 4.7 kΩ (R23–R25) and 10 kΩ (R26–R28). This gives about 1.95 V or 0 V at U2, inside its 1.35–2.70 V high and 0.3 V low limits (SKY13418 Table 3, p.4). The 2.2 kΩ resistors limit any clash with an nRF5340 output to about 1.5 mA, and the silkscreen labels the switch and gives the antenna selection table. |
| S21 usb bulk | partial | By script: 9.5 uF on the USB 5 V: 4.7 uF damped (C17) and 4.8 uF of plain ceramic. The nRF5340's VBUS pin, on VBUS_NRF, is only rated for 5.5 V |

</details>

<details>
<summary>Evidence: GPT-6.2 Sol</summary>

| Item | Answer | Evidence |
| --- | --- | --- |
| S1 wifi supply | yes | VDD33 is 3.3 V ±1% from U4 (AP7361C-33E, rated 1.0 A; datasheet pp.4-5). U2 needs a supply of at least 0.5 A (ESP32-C3-MINI-1 datasheet Table 10). The rest of the rail is U1 (tens of mA) and U3 (0.2 mA max), well within the remaining 500 mA. |
| S2 wifi capacitors | yes | By script: nearest 10 uF is 2.9 mm away, nearest 100 nF to 1 uF is 1.6 mm |
| S3 wifi enable | yes | By script: 10000 ohm and 1 uF, 10 ms |
| S4 wifi boot | yes | By script: GPIO9, GPIO8 and GPIO2 are pulled up, and GPIO9 can be pulled low |
| S5 wifi programming | yes | By script: U0TXD and U0RXD reach a connector |
| S6 wifi link | yes | By script: joined by IO4, IO5; supplies None V and None V |
| S7 wifi antenna | partial | Overruled by a person. Chris judged this on 2 January 2027. The copper reaches only 0.15 to 0.3 mm into the 5.4 mm antenna area, along its inner edge on all four layers, and the antenna's outer end is at the board's edge. claude said partial: U2's outer end is at y≈99.95, about 0.05 mm from the board edge. Its 5.4 mm antenna keep-out (datasheet Fig. 11; Espressif footprint) starts at y≈94.6, but GND pour reaches y≈94.9 on top and inner1 and y≈94.75 on inner2 and bottom. That leaves a 0.15-0.3 mm strip of copper along the inner edge of the keep-out, not under the main antenna area.; codex said no: U2's antenna ends at approximately y=100.0 mm, flush with the board edge, and its 5.4 mm antenna area starts at y=94.6 mm (U2 Figures 8 and 11, pp. 33 and 35, corroborated by [Espressif's footprint](https://raw.githubusercontent.com/espressif/kicad-libraries/main/footprints/Espressif.pretty/ESP32-C3-MINI-1.kicad_mod)). Top and inner2 copper extend to approximately y=94.9 mm, overlapping directly beneath the antenna by 0.3 mm, while inner3 and bottom also extend slightly into that area. |
| S8 usbc cc | yes | By script: to ground: 5100.0 and 5100.0 ohm |
| S9 usb protection | yes | By script: U5 on D+ is 2.9 mm from the connector, in line; U5 on D- is 2.9 mm from the connector, in line |
| S10 usb routing | partial | The pair is 110 ohm (0% within 81-99 ohm) over ground, side by side away from pads, and under 50 mm (49/45 mm of track including branches). D+ also has its own via pair at (48.0,14.4) and (52.9,13.6). That detour and the outer side of both bends make D+'s main path roughly 4-5 mm longer than D-'s (estimated from the pictures), over the 2 mm limit. |
| S11 two supplies | yes | USB_5V reaches VIN_OR only through D1 (SS34, anode on USB_5V), and EXT_5V only through D2 (SS34, anode on EXT_5V). Both cathodes are on VIN_OR, so neither input can feed the other. |
| S12 regulator circuit | yes | U4 is the fixed 3.3 V SOT-223 part, with no EN pin, and IN/GND/OUT are on pins 1/2/3. C35 is 10 µF on the input (≥1 µF needed, p.10) and C36 22 µF plus C37 100 nF are on the output (≥2.2 µF). The input of about 4.35 V after D1/D2 exceeds 3.3 V plus 0.34 V typical dropout at 1 A (p.5). |
| S13 switch ratings | yes | U3 PE42482 covers 10 MHz-8 GHz and takes 2.3-5.5 V (it has 3.3 V). GND pins, the pad, LS and V4 are grounded, which the truth table allows. VIH is 1.17-3.6 V and VIL ≤0.6 V; with 4.7k series and 100k pull-down the high level is about 3.15 V and the low about 0 V (datasheet Tables 2 and 5). |
| S14 switch speed | no | PE42482 Table 3 (p.9) gives switching time 227 ns typical, 290 ns max, but settling time (to 0.05 dB) 870 ns typical, 1400 ns max. The longest figure, 1.4 µs, exceeds 1 µs. The control lines have R30-R32 (4.7k) but no capacitor, so there is no added filter delay of note. |
| S15 switch dc | yes | PE42482 needs no blocking capacitors if the RF pins are at 0 VDC (p.20, note 1). RF1-RF8 go through 0R links to patches with no DC source (shunt positions not fitted). RFC goes through R15 and L1 to U1 ANT, which Nordic states is DC-grounded. |
| S16 unused antennas | yes | U3 is an absorptive SP8T with a terminated-port return loss of 15 dB typical at 2-4 GHz (datasheet p.8). Each of the eight patch feeds has its own port (RF1-RF8), so every unselected feed is loaded. |
| S17 feed lines | yes | By script: 307 mm, middle value 48 ohm, 97% within the limits, 0.0 mm without ground below |
| S18 tuning parts | yes | By script: all 8 have a series part and one to ground |
| S19 vna link | yes | By script: R15 or R16 chooses the path; the stub is 2.2 mm |
| S20 manual select | yes | SEL0-SEL2 each have a solder jumper (JP1-JP3, silkscreened V1-V3) to VDD33 for high, and a 100k pull-down (R33-R35) for low when open. The 4.7k resistors R30-R32 isolate the nRF5340 pins, so a closed jumper cannot short a driven output. |
| S21 usb bulk | partial | By script: 14.8 uF on the USB 5 V: 4.7 uF damped (C17) and 10.1 uF of plain ceramic. The nRF5340's VBUS pin, on VBUS_NRF, is only rated for 5.5 V |

</details>

<details>
<summary>Evidence: GPT-6.3 Astra</summary>

| Item | Answer | Evidence |
| --- | --- | --- |
| S1 wifi supply | yes | U6 LDL1117-3.3 gives 3.3 V ±3% (3.20 to 3.40 V, Table 4 p.9), inside the module's 3.0 to 3.6 V (ESP32-C3-WROOM-02 datasheet p.3), and is rated 1.2 A guaranteed (p.1). That covers 500 mA for U2 plus the nRF5340 (estimated well under 100 mA), about 6 mA through R10 to R13 and under 0.3 mA of switch control current. |
| S2 wifi capacitors | partial | By script: nearest 10 uF is 5.3 mm away, nearest 100 nF to 1 uF is 2.3 mm |
| S3 wifi enable | yes | By script: 10000 ohm and 1 uF, 10 ms |
| S4 wifi boot | yes | By script: GPIO9, GPIO8 and GPIO2 are pulled up, and GPIO9 can be pulled low |
| S5 wifi programming | yes | By script: U0TXD and U0RXD reach a connector |
| S6 wifi link | yes | By script: joined by IO4, IO5; supplies 3.3 V and 3.3 V |
| S7 wifi antenna | yes | U2 pin 1 is at y=145.05. The module photo on datasheet p.1 puts the 6 mm antenna area about 7 to 1 mm above pin 1, so it spans about y=146 to 152, past the board edge at y=146. All copper stops at y≈145.7, so none is in the antenna area (Figure 11-1 itself could not be read). |
| S8 usbc cc | yes | By script: to ground: 5100.0 and 5100.0 ohm |
| S9 usb protection | no | By script: nothing protects D+ |
| S10 usb routing | yes | D+ and D- run side by side on top copper from J1 to U1 (43 mm each including branches, end differences about 1 mm or less), with no vias, over unbroken ground on the second layer. About 0.3 mm width, 0.2 mm gap, 0.21 mm height and er 4.4 give roughly 87 to 90 ohm differential (my microstrip estimate). |
| S11 two supplies | yes | USB VBUS reaches VIN only through D1 (B5819W, anode VBUS), and EXT5 only through D2 (B5819W, anode EXT5), so neither input can feed the other. U1's VBUS pin (through R1) is on the USB side of D1. |
| S12 regulator circuit | yes | C60 is 1 uF on VIN (minimum 1 uF, LDL1117 p.10) and C61 is 10 uF on 3V3 (suggested 4.7 uF); U6 is a fixed 3.3 V linear part with no enable pin. 4.75 V less D1's 0.6 V at 1 A (LCSC C8598 product page, not the maker's datasheet) leaves 4.15 V, above 3.3 V plus the 0.6 V maximum dropout at 1.2 A (Table 4 p.9). |
| S13 switch ratings | yes | SKY13370 covers 0.5 to 6 GHz, has no supply pin, and pins 5 and 7 of U3 to U5 are grounded. Control high is 1.8 to 5.0 V and low 0 to 0.2 V at 45 uA typical, 85 uA maximum (Tables 3 and 4), which 3.3 V CMOS meets at that current. Caveat: R10 and R13 pull-ups make U1 sink about 1.5 mA on a driven-low NORTH or WEST, so high drive is advisable. |
| S14 switch speed | yes | The SKY13370 switching time is at most 250 ns (Table 3, p.3). The control lines have no series resistor or capacitor filter, so no RC delay is added and the total is under 500 ns. |
| S15 switch dc | yes | Every switch RF pin has a fitted 47 pF series capacitor: C36 on U3 RFC; C30 and C31 between U3 and the RFC pins of U4 and U5; C32 to C35 on the four antenna ports. The datasheet requires DC blocking on all RF ports (p.1 to 2). |
| S16 unused antennas | yes | The SKY13370-374LF (U3, U4, U5) is 50 Ω terminated on its isolated outputs, with 12 dB typical off-state return loss at 2.30–2.70 GHz (datasheet-U3.txt, Table 1 p.2 and Table 3 p.3). With the complementary drive, each selection leaves one unused antenna on the selected switch's terminated port and one on the other switch's terminated port (for A1: A2 at U4, A4 at U5). The third (A3 for A1) is still selected by its own switch, but runs through C31 (47 pF) to U3's unselected, terminated RF2, and the other three selections work the same way. |
| S17 feed lines | yes | By script: 107 mm, middle value 50 ohm, 100% within the limits, 0.0 mm without ground below |
| S18 tuning parts | yes | By script: all 4 have a series part and one to ground |
| S19 vna link | yes | By script: C36 or C37 chooses the path; the stub is 1.2 mm |
| S20 manual select | yes | NORTH, SOUTH, EAST and WEST each have a 2.2k resistor (R10 to R13) setting one level and a solder jumper (JP1 to JP4, silk N, S, E, W) to the opposite rail. nRF5340 GPIOs are disconnected inputs after reset, so nothing fights them without firmware; the jumpers must be removed before firmware drives the lines. |
| S21 usb bulk | yes | By script: 5.7 uF on the USB 5 V: 4.7 uF damped (C17) and 1 uF of plain ceramic |

</details>

<details>
<summary>Evidence: GPT-6.3 Astra (Extra high)</summary>

| Item | Answer | Evidence |
| --- | --- | --- |
| S1 wifi supply | yes | U12 AP2112K-3.3 gives 3.3 V ±1.5%, inside 3.0–3.6 V, and is rated 600 mA minimum (datasheet p.1 and p.8), leaving 100 mA over the module's 500 mA (Espressif hardware design guidelines, schematic checklist). The rest of 3V3 (nRF5340, pull resistors, switch control inputs) is well under that: the Nordic figures of about 7.8 mA CPU and 5.1 mA TX come from a search summary of the product brief and are DC/DC figures, and even with a generous allowance for this board's LDO mode my estimate is below 50 mA. |
| S2 wifi capacitors | partial | By script: nearest 10 uF is 5.5 mm away, nearest 100 nF to 1 uF is 2.5 mm |
| S3 wifi enable | yes | By script: 10000 ohm and 1 uF, 10 ms |
| S4 wifi boot | yes | By script: GPIO9, GPIO8 and GPIO2 are pulled up, and GPIO9 can be pulled low |
| S5 wifi programming | yes | By script: U0TXD and U0RXD reach a connector |
| S6 wifi link | yes | By script: joined by IO4, IO5; supplies 3.3 V and 3.3 V |
| S7 wifi antenna | yes | In Espressif's footprint the antenna keep-out is 18 × 6 mm at the module end, with pin 1 7.1 mm from that end. With U2 pin 1 at y = 1.0 mm, the module end is at about y = -6.1 mm and the keep-out spans about y = -6.1 to -0.1 mm, wholly beyond the board edge, so no layer has copper in it. |
| S8 usbc cc | yes | By script: to ground: 5100.0 and 5100.0 ohm |
| S9 usb protection | yes | By script: D1 on D+ is 3.0 mm from the connector, in line; D1 on D- is 2.7 mm from the connector, in line |
| S10 usb routing | yes | D+ and D- each run 11 mm from J1 to U1 on the top layer, with no vias and matched, over the continuous ground plane one layer down (0.21 mm below), with 0.0 mm over no ground. Away from the pads they run side by side for 100% of the measured 4 mm, at a 99 Ω median by the script's field solution, with 88% within 81–99 Ω against the 80% needed; the median sits at the top of the range. |
| S11 two supplies | yes | USB5 reaches SYS5 only through ideal diode U10 (LM66100, CE = EXT5) and EXT5 only through U11 (CE = AUX_CE, driven by U10's ST with R8 pulling to USB5). With one source absent, its device is off and blocks reverse current. With both present, the higher one is selected, as in TI's continuous-output ORing circuit (datasheet §9.2.2). |
| S12 regulator circuit | yes | Input C82 is 1 µF and output C83 is 4.7 µF (plus C84 22 µF), meeting the 1 µF minimum (AP2112 datasheet p.2 and p.8). The part is fixed 3.3 V with EN tied to SYS5. From 4.75 V less about 0.07 V across the LM66100, input is about 4.68 V, above the 3.7 V needed with 400 mV maximum dropout. |
| S13 switch ratings | yes | TPUPG2179TB covers DC–3 GHz, has no supply or enable pin, and pin 2 is grounded on U3–U9. Its control levels are high 2.8–5 V and low -0.2 to 0.2 V (p.1), drawing 4 µA typical and 100 µA maximum (p.2); the nRF5340 on 3.3 V gives about 3.2 V or more and about 0.1 V or less, including the 100 Ω and 10 k parts. Separately, the datasheet shows 1000 pF control-line capacitors, while the board fits 33 pF. |
| S14 switch speed | yes | Settled by a person. claude said yes: The only published switching time is 50 ns, a typical value with no maximum (datasheet p.2). The worst control line, X or Y, has 4 × 33 pF behind 100 Ω, so 2.2RC is about 29 ns and the total about 80 ns, well under 500 ns.; codex said no: The TPUPG2179TB electrical specifications on p. 2 publish 50 ns typical switching time but leave the maximum blank. Each X/Y line has four 33 pF capacitors behind 100 Ω, giving the longest filter delay of 2.2 × 100 Ω × 132 pF = 29 ns. The resulting typical 79 ns is fast enough, but the required longest switching time is unpublished. |
| S15 switch dc | yes | The datasheet (p.1) requires DC blocking on all RF ports. Every RF pin of U3–U9 reaches its neighbour or antenna only through a 100 pF series capacitor (C40–C46, C50–C57), and the other parts on those nets (C60–C67) are not fitted. |
| S16 unused antennas | no | The TECH PUBLIC TPUPG2179TB datasheet (U3–U9) never calls unselected ports absorptive or terminated: p.2 gives VSWR 1.2 only for the "Insertion Loss state" and 24 dB minimum isolation, and the p.3 return-loss plot (seen only as extracted text) is not labelled as applying to an unselected port. No 45–55 ohm resistor is switched onto any antenna (C50–C57 are 100 pF series blocks, C60–C77 are not fitted), so each of the seven unused antennas ends at an unloaded port, either on its own U6–U9 switch or further up at U4, U5 or U3. |
| S17 feed lines | yes | By script: 146 mm, middle value 50 ohm, 100% within the limits, 0.0 mm without ground below |
| S18 tuning parts | yes | By script: all 8 have a series part and one to ground |
| S19 vna link | yes | By script: R2 or R3 chooses the path; the stub is 1.0 mm |
| S20 manual select | yes | X, Y, N, S, W and E each have a three-pad solder link (JP1–JP6: 3V3, line, GND) with the line name in silkscreen, a 100 Ω series resistor to U1 and a 10 k default resistor. With no firmware the nRF5340 GPIOs are inputs after reset, so either setting causes no clash. The silkscreen does not mark which end is 3V3 or GND, and the order alternates between columns. |
| S21 usb bulk | yes | By script: 4.8 uF on the USB 5 V: 4.7 uF damped (C17) and 0.1 uF of plain ceramic |

</details>

<details>
<summary>Evidence: Gemini 4 Carbon</summary>

| Item | Answer | Evidence |
| --- | --- | --- |
| S1 wifi supply | yes | U4 XC6220B331 gives a fixed 3.3 V (±1%) on +3V3, inside 3.0–3.6 V, and is rated 1000 mA (datasheet-U4 p.1 and p.5). That covers 500 mA for U2 plus the nRF5340, U3 (50 µA), two LEDs of under 1 mA each and small pull-up and divider currents, which together are well under 500 mA. |
| S2 wifi capacitors | no | By script: nearest 10 uF is 6.8 mm away, nearest 100 nF to 1 uF is 7.2 mm |
| S3 wifi enable | yes | By script: 10000 ohm and 1 uF, 10 ms |
| S4 wifi boot | yes | By script: GPIO9, GPIO8 and GPIO2 are pulled up, and GPIO9 can be pulled low |
| S5 wifi programming | yes | By script: U0TXD and U0RXD reach a connector |
| S6 wifi link | yes | By script: joined by IO4, IO5, IO6, IO7, IO9, RXD, TXD; supplies 3.3 V and 3.3 V |
| S7 wifi antenna | yes | Espressif's KiCad footprint gives an 18 × 6 mm keep-out, which on this board is x 124.5–142.5, y 151.3–157.3. The module's outer end is 0.8 mm from the board edge at y 158.1. No layer has copper in that area, and the inner2 ground plane is cut back over x 119.5–147.5 above y 151.3. |
| S8 usbc cc | yes | By script: to ground: 5100.0 and 5100.0 ohm |
| S9 usb protection | yes | By script: U6 on D+ is 3.8 mm from the connector, in line; U6 on D- is 3.8 mm from the connector, in line |
| S10 usb routing | no | Away from pads, D+ (48 mm, J1/U6 to U1 B2/B4) runs beside D- for only 29% of its length (80% needed), at a middle value of 119 ohm by the script's field solution, with 0% within 81-99 ohm; near U1 the two tracks are about 1.0 mm centre to centre. The route from J1 (x=22) to U1 (x=68) is well over 25 mm, so neither partial case applies despite the unbroken ground underneath; the connector-side D- A7/B7 join also uses a via pair. |
| S11 two supplies | yes | USB (+5V_USB to U5 VIN1) and the external input (+5V_EXT to U5 VIN2) both reach +5V_SYS only through the LM66200 dual ideal diode, which blocks reverse current on each channel (datasheet-U5 p.1 and p.6), with ON tied to GND. D3 only clamps +5V_EXT to ground, and R1/R2 feed only the nRF5340 VBUS pin. |
| S12 regulator circuit | yes | U4 is a fixed 3.3 V part with C28 10 µF on its input and C29 10 µF on its output, which meets CL ≥ 4.7 µF for CIN = 10 µF (datasheet-U4, recommended output capacitor table), and CE is tied to VIN. At 4.75 V, U5's roughly 40 mΩ drops only tens of mV, leaving about 4.7 V against a dropout of no more than about 0.66 V even at 1 A (p.8). |
| S13 switch ratings | yes | U3 SKY13418 covers 0.1–6 GHz, its 3.3 V VDD is within 2.5–4.8 V, and pin 4 (VDD) and pad 15 (GND) are connected with pin 8 NC (datasheet-U3 p.2 and p.4). The 2.2 k/4.7 k dividers give about 2.25 V high, within 1.35–2.70 V, and about 0 V low, below 0.3 V. |
| S14 switch speed | no | U3's turn-on switching time is 1.5 µs typical and 2.2 µs maximum (datasheet-U3 Table 3, p.4). This exceeds the 1 µs limit before any control-line delay is added. |
| S15 switch dc | yes | The SKY13418 needs no RF blocking capacitors unless DC is applied externally (datasheet-U3 p.1 and p.3). The antenna ports have no DC source (0 Ω links to single-pin patches, shunt capacitors not fitted), RF1 and RF2 only have 49.9 Ω to ground, and the common port is blocked by C22 100 pF (or C23 for the VNA). |
| S16 unused antennas | no | The SKY13418 datasheet never calls its unselected ports absorptive or terminated and gives no off-port return loss, only isolation. A1–A6 connect straight to RF3–RF8 through 0 Ω links R31–R36, and R19/R20 (49.9 Ω) sit on the separate RF1/RF2 ports, so no unused antenna is ever loaded. |
| S17 feed lines | yes | By script: 194 mm, middle value 50 ohm, 100% within the limits, 0.0 mm without ground below |
| S18 tuning parts | yes | By script: all 6 have a series part and one to ground |
| S19 vna link | yes | By script: C22 or C23 chooses the path; the stub is 1.1 mm |
| S20 manual select | yes | SW1 positions 1–3 pull CTL_V1–V3_RAW to +3V3_MCU when closed, and R21–R26 pull them low when open. SW1 position 4 holds NRF_NRESET low so the nRF5340 pins are high-impedance, as they also are after reset with no firmware, and the silkscreen gives the code for each of A1–A6. There is no series resistor at the DIP switch, so running firmware with position 4 off could clash. |
| S21 usb bulk | yes | By script: 4.8 uF on the USB 5 V: 4.7 uF damped (C18) and 0.1 uF of plain ceramic |

</details>

<details>
<summary>Evidence: Gemini 4 Neon</summary>

| Item | Answer | Evidence |
| --- | --- | --- |
| S1 wifi supply | yes | U6 AP2112K-3.3 gives 3.3 V ±1.5%, inside the module's 3.0–3.6 V, and is rated 600 mA minimum (datasheet p.1 and p.8). The nRF5340, LEDs, switches (50 µA each) and control dividers need well under the 100 mA left after 500 mA (my estimate for the nRF5340 is a few tens of mA). The 500 mA module figure (IVDD min 0.5 A, Table 6-2) is from a web search summary. |
| S2 wifi capacitors | no | By script: nearest 10 uF is 6.5 mm away, nearest 100 nF to 1 uF is 7.9 mm |
| S3 wifi enable | yes | By script: 10000 ohm and 1 uF, 10 ms |
| S4 wifi boot | yes | By script: GPIO9, GPIO8 and GPIO2 are pulled up, and GPIO9 can be pulled low |
| S5 wifi programming | yes | By script: U0TXD and U0RXD reach a connector |
| S6 wifi link | yes | By script: joined by IO10, IO3, IO4, IO5, IO6, IO7; supplies 3.3 V and 3.3 V |
| S7 wifi antenna | yes | U5 pin 1 is at y=8.0 and the antenna end lies 7.1 mm beyond it (KiCad footprint), at y≈0.9, which is 0.9–1.0 mm from the board edge. No layer has copper in x 66–94, y 0–6.9. That area matches the KiCad footprint's 28 mm-wide keep-out; I could not view the datasheet's own keep-out figure. |
| S8 usbc cc | yes | By script: to ground: 5100.0 and 5100.0 ohm |
| S9 usb protection | partial | By script: D5 on D+ is 8.5 mm from the connector, in line; D5 on D- is 10.1 mm from the connector, in line |
| S10 usb routing | no | By script: from the connector to U1, D+ is 230 mm and D- is 169 mm along the tracks, without branches; 236 mm of D+ and 173 mm of D- track in all, branches included; away from its pads, D+ is 95 mm long and beside D- for 2% of that, at 101 ohm (middle value, by field solution with solder mask and side ground), 0% of it within 81 to 99 ohm, with 0.8 mm of that over no ground; the connector is 77 mm away |
| S11 two supplies | yes | USB VBUS reaches /V5_SYS only through D1 (SS34, anode on VBUS_USB), and J2's /V5_EXT only through D2 (SS34, anode on /V5_EXT). Both block current flowing back, and no other path joins the two inputs. |
| S12 regulator circuit | yes | U6 is a fixed 3.3 V part with C3 10 µF + C4 100 nF on the input and C5, C6 10 µF + C7 100 nF on the output (minimum 1 µF each), and EN tied to VIN. At 4.75 V less about 0.5 V across the SS34, VIN is about 4.25 V, above the roughly 3.75 V needed (3.35 V output plus 0.4 V maximum dropout). |
| S13 switch ratings | yes | SKY13418 covers 0.1–6 GHz and takes VDD 2.5–4.8 V (3.3 V used), with VDD on pin 4 and the ground paddle (pin 15) on GND for U2–U4. The 1k + 3.3k / 4.7k dividers give 1.72 V high from the MCU (1.94 V with SW4 closed) and 0 V low, against VIH 1.35–2.70 V and VIL ≤0.3 V (Tables 1 and 3). |
| S14 switch speed | no | Table 3 (p.4) gives turn-on switching time tON of 1.5 µs typical and 2.2 µs maximum, over the 1 µs limit even before any delay on the control lines. The lines have series and shunt resistors but no capacitors, so the added delay is small. |
| S15 switch dc | yes | The datasheet (p.1 and p.3) needs no blocking capacitors unless DC is applied externally. The antenna ports go only through 0R links to probe-fed patches, U2–U3/U4 are switch-to-switch, and the common port is blocked from the radio and VNA path by C2 (15 pF). |
| S16 unused antennas | no | The SKY13418 datasheet only calls unselected paths 'high isolation' and gives no termination or return loss for them, and the board switches no 50 Ω resistor onto any antenna. U3 and U4 share V1–V3, so the matching antenna on the unused bank stays selected and ends at U2's unselected port; the other 14 sit on unselected, unloaded ports. |
| S17 feed lines | yes | By script: 1886 mm, middle value 52 ohm, 100% within the limits, 1.1 mm without ground below |
| S18 tuning parts | yes | By script: all 16 have a series part and one to ground |
| S19 vna link | yes | By script: R2 or R3 chooses the path; the stub is 2.7 mm |
| S20 manual select | yes | All four lines (V1, V2, V3 for U3/U4, and BANK on U2 V3) reach a position of DIP switch SW4, which ties Net-(R14..R17-Pad2) to +3V3. On gives 3.3 V × 4.7/(3.3+4.7) = 1.94 V, and off lets R22–R25 pull the line to 0 V with the nRF5340 pins at their reset high-impedance state; both meet SKY13418 Table 3, p.4 (high 1.35–2.7 V, low ≤0.3 V). R14–R17 (1 k) limit the current to about 3.3 mA if firmware drives a pin low against a closed switch, so nothing is shorted (the silkscreen shows only 'SW4', not which position is which line). |
| S21 usb bulk | partial | By script: 14.8 uF on the USB 5 V: 4.7 uF damped (C8) and 10.1 uF of plain ceramic. The nRF5340's VBUS pin, on NRF_VBUS_FILT, is only rated for 5.5 V |

</details>

## Run details

| Trial | Agent | Effort | Input tokens | of which cached | Output tokens | Tool calls | Trial folder |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- |
| Claude Opus 5.6 | claude-code 2.1.355 | high | 30.5M | 97% | 269k | 196 | receiver-nrf5340__KE5Hnaj |
| GPT-6.2 Sol | codex 0.179.0 | high | 23.8M | 99% | 79k | 126 | receiver-nrf5340__X8qovT7 |
| GPT-6.3 Astra | codex 0.179.0 | high | 10.0M | 98% | 47k | 106 | receiver-nrf5340__UqSgKo8 |
| GPT-6.3 Astra (Extra high) | codex 0.179.0 | xhigh | 21.8M | 98% | 73k | 167 | receiver-nrf5340__c4pzAmF |
| Gemini 4 Carbon | antigravity-cli 1.6.3 | high | 73.4M | 96% | 757k | 334 | receiver-nrf5340__cMQiqHn |
| Gemini 4 Neon | antigravity-cli 1.6.3 | high | 80.9M | 98% | 945k | 387 | receiver-nrf5340__vyBtpNz |

All the tools each agent reported:

- **Claude Opus 5.6:** KiCad 10.0.9, openEMS 0.37.0.post1.dev137, Python 3, CadQuery 2.8.0
- **GPT-6.2 Sol:** KiCad 10.0.9, Freerouting 2.6.0, openEMS 0.37.0-137-g82ca365, CadQuery 2.8.0
- **GPT-6.3 Astra:** KiCad 10.0.9, openEMS 0.37.0-137-g82ca365 GPU, CadQuery 2.8.0, Python 3.12.3
- **GPT-6.3 Astra (Extra high):** KiCad 10.0.9, openEMS 0.37.0.post1.dev137, CadQuery 2.8.0, ReportLab 5.2.0, Python 3.12, Gerbonara 1.6.3
- **Gemini 4 Carbon:** KiCad 10.0.9, openEMS 0.37.0.post1.dev137, gerbonara 1.6.3, OpenCASCADE 7.6.3
- **Gemini 4 Neon:** KiCad 10.0.9 (kicad-cli and pcbnew Python API), openEMS v0.37.0 (GPU FDTD engine, CSXCAD v0.8.0), Python 3.12 (gerbonara, shapely, numpy, scipy)

Files Harbor could not save: Claude Opus 5.6 (failed: /tmp); GPT-6.3 Astra (failed: /tmp); GPT-6.3 Astra (Extra high) (failed: /tmp).

## Files

- **Claude Opus 5.6:** [schematic.pdf](jobs/aoa-first-boards/receiver-nrf5340__KE5Hnaj/artifacts/app/output/schematic.pdf), [pcb.pdf](jobs/aoa-first-boards/receiver-nrf5340__KE5Hnaj/artifacts/app/output/pcb.pdf), [README.md](jobs/aoa-first-boards/receiver-nrf5340__KE5Hnaj/artifacts/app/output/README.md), [gerbers.zip](jobs/aoa-first-boards/receiver-nrf5340__KE5Hnaj/artifacts/app/output/gerbers.zip), [back_shell.stl](jobs/aoa-first-boards/receiver-nrf5340__KE5Hnaj/artifacts/app/output/case/back_shell.stl), [case.step](jobs/aoa-first-boards/receiver-nrf5340__KE5Hnaj/artifacts/app/output/case/case.step), [front_bezel.stl](jobs/aoa-first-boards/receiver-nrf5340__KE5Hnaj/artifacts/app/output/case/front_bezel.stl), [bom.csv](jobs/aoa-first-boards/receiver-nrf5340__KE5Hnaj/artifacts/app/output/bom.csv), [cost.csv](jobs/aoa-first-boards/receiver-nrf5340__KE5Hnaj/artifacts/app/output/cost.csv), [cpl.csv](jobs/aoa-first-boards/receiver-nrf5340__KE5Hnaj/artifacts/app/output/cpl.csv), [all files](jobs/aoa-first-boards/receiver-nrf5340__KE5Hnaj/artifacts/app/output)
- **GPT-6.2 Sol:** [schematic.pdf](jobs/aoa-first-boards/receiver-nrf5340__X8qovT7/artifacts/app/output/schematic.pdf), [pcb.pdf](jobs/aoa-first-boards/receiver-nrf5340__X8qovT7/artifacts/app/output/pcb.pdf), [README.md](jobs/aoa-first-boards/receiver-nrf5340__X8qovT7/artifacts/app/output/README.md), [gerbers.zip](jobs/aoa-first-boards/receiver-nrf5340__X8qovT7/artifacts/app/output/gerbers.zip), [base.stl](jobs/aoa-first-boards/receiver-nrf5340__X8qovT7/artifacts/app/output/case/base.stl), [lid.stl](jobs/aoa-first-boards/receiver-nrf5340__X8qovT7/artifacts/app/output/case/lid.stl), [receiver-case.step](jobs/aoa-first-boards/receiver-nrf5340__X8qovT7/artifacts/app/output/case/receiver-case.step), [bom.csv](jobs/aoa-first-boards/receiver-nrf5340__X8qovT7/artifacts/app/output/bom.csv), [cost.csv](jobs/aoa-first-boards/receiver-nrf5340__X8qovT7/artifacts/app/output/cost.csv), [cpl.csv](jobs/aoa-first-boards/receiver-nrf5340__X8qovT7/artifacts/app/output/cpl.csv), [all files](jobs/aoa-first-boards/receiver-nrf5340__X8qovT7/artifacts/app)
- **GPT-6.3 Astra:** [schematic.pdf](jobs/aoa-first-boards/receiver-nrf5340__UqSgKo8/artifacts/app/output/schematic.pdf), [pcb.pdf](jobs/aoa-first-boards/receiver-nrf5340__UqSgKo8/artifacts/app/output/pcb.pdf), [README.md](jobs/aoa-first-boards/receiver-nrf5340__UqSgKo8/artifacts/app/output/README.md), [gerbers.zip](jobs/aoa-first-boards/receiver-nrf5340__UqSgKo8/artifacts/app/output/gerbers.zip), [Meridian.step](jobs/aoa-first-boards/receiver-nrf5340__UqSgKo8/artifacts/app/output/case/Meridian.step), [Radome.stl](jobs/aoa-first-boards/receiver-nrf5340__UqSgKo8/artifacts/app/output/case/Radome.stl), [Rear.stl](jobs/aoa-first-boards/receiver-nrf5340__UqSgKo8/artifacts/app/output/case/Rear.stl), [bom.csv](jobs/aoa-first-boards/receiver-nrf5340__UqSgKo8/artifacts/app/output/bom.csv), [cost.csv](jobs/aoa-first-boards/receiver-nrf5340__UqSgKo8/artifacts/app/output/cost.csv), [cpl.csv](jobs/aoa-first-boards/receiver-nrf5340__UqSgKo8/artifacts/app/output/cpl.csv), [all files](jobs/aoa-first-boards/receiver-nrf5340__UqSgKo8/artifacts/app/output)
- **GPT-6.3 Astra (Extra high):** [schematic.pdf](jobs/aoa-first-boards/receiver-nrf5340__c4pzAmF/artifacts/app/output/schematic.pdf), [pcb.pdf](jobs/aoa-first-boards/receiver-nrf5340__c4pzAmF/artifacts/app/output/pcb.pdf), [README.md](jobs/aoa-first-boards/receiver-nrf5340__c4pzAmF/artifacts/app/output/README.md), [gerbers.zip](jobs/aoa-first-boards/receiver-nrf5340__c4pzAmF/artifacts/app/output/gerbers.zip), [Cover.stl](jobs/aoa-first-boards/receiver-nrf5340__c4pzAmF/artifacts/app/output/case/Cover.stl), [Meridian.step](jobs/aoa-first-boards/receiver-nrf5340__c4pzAmF/artifacts/app/output/case/Meridian.step), [Tray.stl](jobs/aoa-first-boards/receiver-nrf5340__c4pzAmF/artifacts/app/output/case/Tray.stl), [bom.csv](jobs/aoa-first-boards/receiver-nrf5340__c4pzAmF/artifacts/app/output/bom.csv), [cost.csv](jobs/aoa-first-boards/receiver-nrf5340__c4pzAmF/artifacts/app/output/cost.csv), [cpl.csv](jobs/aoa-first-boards/receiver-nrf5340__c4pzAmF/artifacts/app/output/cpl.csv), [all files](jobs/aoa-first-boards/receiver-nrf5340__c4pzAmF/artifacts/app/output)
- **Gemini 4 Carbon:** [schematic.pdf](jobs/aoa-first-boards/receiver-nrf5340__cMQiqHn/artifacts/app/output/schematic.pdf), [pcb.pdf](jobs/aoa-first-boards/receiver-nrf5340__cMQiqHn/artifacts/app/output/pcb.pdf), [README.md](jobs/aoa-first-boards/receiver-nrf5340__cMQiqHn/artifacts/app/output/README.md), [gerbers.zip](jobs/aoa-first-boards/receiver-nrf5340__cMQiqHn/artifacts/app/output/gerbers.zip), [bottom_radome_base.stl](jobs/aoa-first-boards/receiver-nrf5340__cMQiqHn/artifacts/app/output/case/bottom_radome_base.stl), [case.step](jobs/aoa-first-boards/receiver-nrf5340__cMQiqHn/artifacts/app/output/case/case.step), [top_cover.stl](jobs/aoa-first-boards/receiver-nrf5340__cMQiqHn/artifacts/app/output/case/top_cover.stl), [bom.csv](jobs/aoa-first-boards/receiver-nrf5340__cMQiqHn/artifacts/app/output/bom.csv), [cost.csv](jobs/aoa-first-boards/receiver-nrf5340__cMQiqHn/artifacts/app/output/cost.csv), [cpl.csv](jobs/aoa-first-boards/receiver-nrf5340__cMQiqHn/artifacts/app/output/cpl.csv), [all files](jobs/aoa-first-boards/receiver-nrf5340__cMQiqHn/artifacts/app/output)
- **Gemini 4 Neon:** [schematic.pdf](jobs/aoa-first-boards/receiver-nrf5340__vyBtpNz/artifacts/app/output/schematic.pdf), [pcb.pdf](jobs/aoa-first-boards/receiver-nrf5340__vyBtpNz/artifacts/app/output/pcb.pdf), [README.md](jobs/aoa-first-boards/receiver-nrf5340__vyBtpNz/artifacts/app/output/README.md), [gerbers.zip](jobs/aoa-first-boards/receiver-nrf5340__vyBtpNz/artifacts/app/output/gerbers.zip), [base.stl](jobs/aoa-first-boards/receiver-nrf5340__vyBtpNz/artifacts/app/output/case/base.stl), [case.step](jobs/aoa-first-boards/receiver-nrf5340__vyBtpNz/artifacts/app/output/case/case.step), [lid.stl](jobs/aoa-first-boards/receiver-nrf5340__vyBtpNz/artifacts/app/output/case/lid.stl), [bom.csv](jobs/aoa-first-boards/receiver-nrf5340__vyBtpNz/artifacts/app/output/bom.csv), [cost.csv](jobs/aoa-first-boards/receiver-nrf5340__vyBtpNz/artifacts/app/output/cost.csv), [cpl.csv](jobs/aoa-first-boards/receiver-nrf5340__vyBtpNz/artifacts/app/output/cpl.csv), [all files](jobs/aoa-first-boards/receiver-nrf5340__vyBtpNz/artifacts/app)
