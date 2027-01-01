# Beacon R1 • 4.8 A LED driver

A single-board, non-isolated synchronous buck for an isolated 5.5–6.5 V LED module. At 12 V in and 6 V out the estimated operating point is 28.8 W delivered, 30.6 W drawn and 94% efficiency. Estimates and their limits are in [calculations.pdf](calculations.pdf). No physical board has been tested.

## Connections

All three headers mate vertically. View the board with the BEACON legend upright. Pin 1 has a rounded square pad and a white dot. See [pcb.pdf](pcb.pdf), page 1.

| Port | Type | Pin 1 | Pin 2 |
| --- | --- | --- | --- |
| J1, upper left | JST B2P-VH | +12 V, left | GND, right |
| J2, left | JST B2B-PH-K-S | PWM, right | GND, left |
| J3, lower right | JST B2P-VH | LED+, right | LED−, left |

Keep J1 at 10–14 V at the board, including ripple. Use a regulated source capable of at least 4 A and short paired leads. Observe polarity. The board assumes a protected DC supply and has no reverse-battery or automotive surge protection. Use properly rated VH contacts and wire. Both LED leads must return to J3. Grounding LED− bypasses the current shunt.

Drive J2 from push-pull logic referenced to J2 ground. High is 3.0–5.25 V. Low is 0–0.4 V. At 2 kHz, duty controls brightness. A steady high gives full current, and a low or disconnected cable turns off the gates. Once the stored energy has decayed there is no intentional DC supply path to the LED. The driver can sleep after about 13 ms low.

## How the circuit works

[The schematic](schematic.pdf) is one A3 sheet. TI's TPS92641 controls a pair of 30 V N-channel MOSFETs. Q2 replaces a continuously conducting freewheel rectifier during the low part of each switching cycle. L1 is deliberately large to limit ripple, winding loss and hot saturation risk. The output capacitor pair sits across the module. R5 therefore senses its charging current too and remains in the circuit during a short across J3.

R7 and R8 set the current command from VREF. R11 connects CS to a separate takeoff on R5. The controller returns to R5 through a local copper area on layer 3. Keep the clearances around those vias on layers 2 and 4 if modifying the board. Connecting them to the return planes elsewhere introduces load-dependent ground error. R1/C6 and R4/R6 set on-time. The output divider also determines open-load protection and bleeds the output down. R2 and R3 scale UDIM and give it a definite off state. SDIM has an internal pull-up and SDRV has no load.

C13 is beside Q1. C1–C4 feed the half bridge over broad copper. Q2 has a source via bank into the adjacent return plane. D1 charges C9 from VCC. The SW return to U1 follows the high-side gate route. CS runs above ground away from the switch copper. Only the short LG segment and the slow LED+ monitor need signal routing on the reverse.

## Order settings for 50 assemblies

- Upload [gerbers.zip](gerbers.zip) as one 56 × 36 mm design. Select four layers, 1.6 mm FR-4, 1 oz outer copper, at least 0.5 oz inner, green mask, white top legend and ENIG. Use a standard stack with thin outer prepregs. From top to bottom use GTL, G1, G2 and GBL. Both internal plots are positive. GM1 is the routed profile. Keep the two Excellon files separate.
- Select **epoxy filled and copper capped vias (POFV)** for the six 0.20 mm holes under U1. Use the supplied top paste pattern with windowed exposed pads. Keep the three headers as plated component holes and all four 3.2 mm mounting holes unplated. See [JLCPCB four-layer options](https://jlcpcb.com/features/4-layer-pcb).
- Use top-side assembly including through-hole insertion and soldering of J1–J3. Let the assembler add panel rails, tooling and fiducials outside the finished edge. Avoid printing an order number on the top. Use [bom.csv](bom.csv) and [cpl.csv](cpl.csv). For JLC field mapping use ref as Designator, value as Comment, footprint as Footprint, lcsc as LCSC Part Number and mpn as Manufacturer Part Number. Select parts by code. There are 32 fitted positions and 22 distinct codes.
- **Source U1 before committing the production run.** The public stock check for [C475496](https://jlcpcb.com/partdetail/TexasInstruments-TPS92641PWPRNOPB/C475496) showed fewer than 50. Request the full quantity plus assembly attrition via [JLCPCB pre-order or global sourcing](https://jlcpcb.com/help/article/pcba-parts-sourcing-instruction). The same [TI order code is listed at Mouser](https://www.mouser.com/en/ProductDetail/Texas-Instruments/TPS92641PWPR-NOPB?qs=uuvYgmlZVOscwEPQnV0ABQ%3D%3D) and [DigiKey](https://www.digikey.com/en/products/detail/texas-instruments/TPS92641PWPR-NOPB/3881309). No stock has been reserved. Do not substitute TPS92640, which has a different pinout.
- Verify orientation in the assembly preview. U1 pin 1 faces upper left. Q1 and Q2 both have pin 1 at lower left with gates at lower right. D1 cathode faces up toward C9. J1 and J3 lock bars face the top and bottom edges respectively. J2 pin 1 faces right. Placements are body centers, so the connector pin-row midpoints are offset by 0.55 mm. Rotation is counterclockwise viewed from above in the design footprint convention. Library zero angles can vary.
- Gerbers, drills, placement data and [netlist.csv](netlist.csv) share a lower-left origin in mm with positive Y up. [assembly.step](assembly.step) uses the top laminate face at Z = 0. Its simplified package solids represent clearance, leads and orientation. Use vendor drawings for exact latch detail and mating-cable envelopes.

## First article and production checks

1. Inspect joints on R5, the Q3A thermal pads and the U1 PowerPAD. Check J1 polarity, resistance to ground and header orientation. Bring up with a current-limited source and a floating LED load rated for the power.
2. Sweep 10, 12 and 14 V with LED drops spanning 5.5–6.5 V at 0 and 40 °C. Check 4.5–5.1 A steady state and ≤1 A peak-to-peak ripple at the module. Verify loaded VREF, IADJ, CS error and R5 drop with Kelvin probes. The 4.532–5.089 A stack relies on the residual error budget in the calculations.
3. Exercise both logic families and extremes, including a 0.4 V low and an open J2. Measure below 1 mA after discharge at hot shutdown. Sweep duty from both directions. At 50% expect about 2.4 A. Check wake-up and short pulses.
4. Probe SW, gate-to-source voltages, BOOT and current for ringing, undershoot and cross conduction. TI's direct SW connection is used. In particular, verify allowable negative SW injection and HG excursions during freewheel intervals against TI guidance. This is an outstanding electrical qualification item.
5. Check open, short across J3, fault recovery and repeated PWM interruption under a short. Capture peak voltage and current. The LED itself may see a reconnection pulse from the capacitors. Disconnect power before servicing.
6. Soak in 40 °C still air with both faces exposed until temperatures stabilize. Check Q1, Q2, U1, R5, L1, ceramic capacitors and mated connectors. Keep the JST assemblies below 85 °C. Test the actual wiring, input transients and emissions. The thermal model assumes that the LED dissipates heat remotely.

## Sources and design files

- [TI TPS92641, SNVS902A](https://www.ti.com/lit/ds/symlink/tps92641.pdf), especially §§5–8 and 10, and [TI TPS92641EVM, SLVU823](https://www.ti.com/lit/ug/slvu823/slvu823.pdf), figure 1.
- [TI CSD17551Q3A, SLPS386B](https://www.ti.com/lit/ds/symlink/csd17551q3a.pdf), electrical data and land pattern in §7.
- [Sunltech SLB1890P](https://www.lcsc.com/product-detail/C2842791.html), [SART SMF25](https://www.lcsc.com/product-detail/C845320.html), [JST VH](https://www.lcsc.com/product-detail/C160315.html) and [JST PH](https://www.lcsc.com/product-detail/C131337.html).
- Parts checked against the [JLCPCB assembly catalogue mirror](https://yaqwsx.github.io/jlcparts/). Quantities and prices vary.
- The editable KiCad PCB, footprint generator, schematic drawing source and calculation scripts are in `/app/design`. The schematic source is Python vector drawing code. The netlist is exported by reloading the finished PCB and checking every pad against the top copper Gerber.
