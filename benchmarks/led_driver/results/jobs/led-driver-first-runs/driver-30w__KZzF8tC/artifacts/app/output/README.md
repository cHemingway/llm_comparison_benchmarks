# 30 W LED driver, rev A

Input 10 to 14 V DC, output 4.8 A constant current into one 6 V LED module, dimmed by a 2 kHz PWM signal. The board is 56 x 36 mm, 2 layers, with parts on the top side only.

**Status: designed and checked by calculation and simulation. No board has been built or measured yet.** Build and test a few boards before relying on all 50.

| | Calculated | Required |
|---|---|---|
| LED current, 100% PWM | 4.77 A, 4.56 to 4.97 A worst case | 4.5 to 5.1 A |
| LED ripple | 0.24 A p-p typical, 0.79 A worst corner | up to 1 A |
| 50% PWM | 52% of full current | 40 to 60% |
| 0% PWM or PWM unplugged | below 0.01 mA | below 1 mA |
| Efficiency, 12 V in, 6 V LED | 96.6% (1.0 W lost) | |
| Hottest part, 40 °C still air | about 75 °C, 86 °C worst case | |

## Connections

| Connector | Pin 1 | Pin 2 |
|---|---|---|
| J1 power, JST B2P-VH | +12 V | GND |
| J2 PWM, JST B2B-PH-K | PWM | GND |
| J3 LED, JST B2P-VH | LED+ | LED- |

- **Reversed power destroys the board.** There is no fuse and no reverse-polarity protection, to save loss and cost. Put a fuse of about 5 A in the supply cable.
- LED- is not ground. It sits 24 mV above ground through the current shunt. Never connect LED- to ground: the driver would no longer see the LED current.
- The PWM source must be able to supply short pulses of about 20 mA.

## How it works

- **Power stage.** U1 (LM5148) drives Q1 and Q2 as a synchronous buck converter at 267 kHz, with L1 = 4.7 µH.
- **LED current.** R1 (5 mohm) carries the LED current. U2, a zero-drift amplifier, multiplies its 24 mV by 33.5, and U1 regulates the result to 0.8 V.
- **Dimming.** Q3 inverts the PWM, R14/R15/C21 average it, and R16 adds the result to the sense signal. The LED gets smooth, reduced current with no 2 kHz flicker.
- **Off.** D1 and C22 detect PWM pulses. Without pulses the enable pin of U1 falls below its threshold after 14 to 25 ms and both MOSFETs stay off. R12 does the same for an unplugged cable, and R21 drains leakage so the LED stays dark.
- **LED disconnected.** D2 limits the output to about 9 V (12.5 V for a moment).
- **LED shorted.** The current loop holds 4.8 A into the short, with less loss than normal operation. U1 also limits the inductor current, sensed on the winding of L1 (R2, R3, C17).

## Main choices

| Choice | Why |
|---|---|
| Controller with external MOSFETs | Lower loss than the integrated converters compared, at a similar price |
| 24 mV shunt with amplifier | Loses 0.12 W. A 100 mV shunt would lose 0.48 W |
| 267 kHz with a large 7.5 mohm inductor | Copper loss dominates at 4.8 A, so slow switching and thick wire win |
| Averaged dimming | No current steps, no audible 2 kHz, small output capacitors |
| 4 x 22 µF output capacitors | Five 10 µF parts came out at 0.995 A ripple in the worst corner, too close to the 1 A limit |
| 2 layers, 1 oz copper | The bottom is one ground plane with a few short crossings. Heat spreads well enough |

## Ordering at JLCPCB

- Order 2 layers, 1.6 mm, 1 oz copper, 50 pieces, assembly on the top side. The connectors are through-hole and need hand soldering.
- `bom.csv` has one row per part. Match its columns by hand in the upload form: `ref` = designator, `value` = comment, `lcsc` = JLCPCB part number.
- **Check every rotation in the JLCPCB preview, above all U1, U2, Q1, Q2, Q3, C1, D1 and D2.** The rotations in `cpl.csv` include the usual corrections for JLCPCB's library (U1, Q1, Q2: +270°; U2, Q3, C1: +180°). I could not check them against JLCPCB's own part drawings.
- Stock was checked on 2026-12-31. The tight ones are L1 (454 pieces) and C1 (552 pieces).
- Cost per board at 50 pieces: parts $2.05, setup and feeder fees $0.88, solder joints $0.33, **$3.26 in total**. The bare board, shipping and tax come on top and were not quoted.

## What still needs testing

1. **LED current** at 100% PWM on several boards, at 10, 12 and 14 V, cold and warm.
2. **Switching node of Q1 and Q2** at 14 V with a short probe ground. The calculations assume a peak of about 20 V; the MOSFETs are rated 30 V. There is no gate resistor or snubber, so ringing and radiated noise are open questions.
3. **Loop stability** with the real LED and cable: step the PWM between 10% and 100% and look for ringing. The simulation is a simplified model of U1.
4. **LED disconnected, shorted and reconnected while running**, at 10 and 14 V, each for 30 minutes. Reconnecting sends a pulse of a few microseconds into the LED from the output capacitors (130 µC). Check that the LED module tolerates it.
5. **Low duty.** Somewhere below 2 to 5% the driver switches off completely instead of dimming further.
6. **Temperature** of Q1, Q2 and L1 after one hour at full power in 40 °C still air. The core loss of L1 (0.15 W) and the switching losses are estimates.
7. **Plugging in a live 12 V supply** with a long cable: check the voltage peak on C1 (25 V parts).

## Checks done

- Schematic rule check: no violations. Layout rule check: no violations, no unconnected items.
- Every pad on the board carries the net the schematic gives it (146 pads).
- Outline, mounting holes, 6 mm keep-out circles, board edges, connector pins, and the pads in `netlist.csv` against the Gerbers were checked by script.
- 18 simulated cases: start-up, ripple, dimming, open and shorted LED.
- The copper drops and board temperatures were calculated on the finished layout.

The editable KiCad 10 project, the simulator and all scripts are in `/app/design`.
