# Bluetooth CTE angle-of-arrival receiver

100 × 100 mm, four-layer PCB with top-side assembly and a bottom-facing receive array. The nRF5340 receives and samples the CTE and drives the RF switch directly. An ESP32-C3-MINI-1 handles the network link over a 3.3 V UART. The editable KiCad project is `/app/design/receiver.kicad_pro`.

## Order configuration

- Order five boards using JLC04161H-7628, 1.6 mm nominal, FR-4, 1 oz outer and 0.5 oz inner copper, green solder mask and OSP. Select the 0.20 mm minimum via option. L2 is the ground reference for the RF lines and the patches. Use the stated stackup without automatic artwork resizing. [JLCPCB stackups](https://jlcpcb.com/impedance)
- Upload `gerbers.zip` and select Standard PCBA, top side only. JLCPCB lists the ESP32-C3-MINI-1-N4 as Standard Only. The BOM has one row per fitted part. If the uploader asks for mappings, use `ref` for designator, `value` for comment, and `lcsc` for JLCPCB part number. The CPL coordinates use millimetres and the same origin as the Gerbers and drills. Confirm that the placement preview aligns the IC pin-1 marks, diode cathodes and both edge connectors.
- The Nordic exposed ground pad keeps the vendor's 16-aperture paste pattern and plated ground array. Use X-ray inspection on the leadless ICs. The mounting and debug alignment holes are in the NPTH drill file. OSP gives a planar surface for the fine-pitch pads at lower fabrication cost. Assemble the boards in the same order. Lightly tin the service pads if stored boards make intermittent pogo contact. [Nordic layout and circuit files](https://www.nordicsemi.com/products/nrf5340/downloads)
- The per-board estimate is **$38.82** for five boards before shipping and tax. It uses Standard PCBA single-side fees, LCSC small-quantity prices, and the drill and fixture allowances in `cost.csv`. Confirm live stock and the fabrication charges in the order preview. This is a budget estimate. [JLCPCB assembly fees](https://jlcpcb.com/help/article/pcb-assembly-price) · [JLCPCB module assembly class](https://jlcpcb.com/partdetail/ESP32-C3-MINI-1-N4/C2838502)

## RF and CTE operation

Four 27.38 mm square patches use 54 mm pitch in X and Y. Two orthogonal plated probes per patch give independent X and Y polarisation groups. The pitch is below half a free-space wavelength at the high end of the band. Each group spans both board axes, so either group can constrain azimuth and elevation. The two groups reduce sensitivity to tag orientation. Estimate direction with an independent complex amplitude for each group and weight the groups by received signal strength.

The bottom copper is the receive face. Positions in `array.json` use the plotted copper coordinates, with the origin at the lower-left corner as viewed from the component side and y increasing upwards. The square centres are (23, 77), (77, 77), (23, 23) and (77, 23) mm. The 1.2754 mm patch dielectric uses the core and bottom prepreg. There is a copper keepout on L3 under each patch. The top-side RF paths use L2 as their immediate ground reference. The antenna-to-switch track centreline lengths, excluding the identical series-pad spans, are approximately 45.01 mm for X and 45.27 mm for Y.

Use **2 µs CTE switching and sample slots**. Route nRF DFE outputs to P0.19, P0.21 and P1.04 for V1, V2 and V3. The switch is operated with LS and V4 grounded. Its datasheet specifies a 227 ns typical switching time and a 1.4 µs maximum settling time to within 0.05 dB. The three manual links have pull-downs and series isolation from the MCU. Keep JP1–JP3 open for firmware control. [PE42482 datasheet](https://www.psemi.com/pdf/datasheets/pe42482ds.pdf) · [nRF5340 product specification](https://docs.nordicsemi.com/r/bundle/ps_nrf5340/)

| CTE order | Feed | Switch RF port | V3 V2 V1 | Series / shunt |
|---:|---|---:|:---:|---|
| 1, reference | X1 | RF5 | 001 | R21 / C41 |
| 2 | Y4 | RF1 | 000 | R28 / C48 |
| 3 | X4 | RF2 | 100 | R27 / C47 |
| 4 | Y1 | RF6 | 101 | R22 / C42 |
| 5 | X2 | RF4 | 110 | R23 / C43 |
| 6 | Y3 | RF7 | 011 | R26 / C46 |
| 7 | X3 | RF8 | 111 | R25 / C45 |
| 8 | Y2 | RF3 | 010 | R24 / C44 |

An X-polarised reference can be weak for particular tag orientations. On hardware, qualify the tone reference by its IQ magnitude and use a later packet with a stronger reference when needed. Buffer measurements and schedule Wi-Fi transmissions away from CTE capture. The network radio shares the 2.4 GHz band with the receiver.

## VNA setup and tuning

1. Power off. Move the 0R link from R15 to R16. R16 sends the switch common port to J3, the U.FL connector. The factory configuration uses R15 for the nRF5340. Fit only one link.
2. Connect the LibreVNA through a 50 Ω SMA-to-U.FL pigtail and perform a one-port calibration. Calibrate at the end of the test cable if standards are available there. Otherwise calibrate at the SMA plane and characterise the pigtail or apply port extension. Disable any DC bias on the VNA port.
3. Hold the Nordic nRESET low through J4 pins 3 and 5. Apply 5 V at J2. Open JP1, JP2 and JP3 for RF1. Close the corresponding links for logic 1 in the table and leave the other links open. JP1 drives V1, JP2 drives V2 and JP3 drives V3. This procedure works on a blank board.
4. With the bare board clear of metal, sweep approximately 2.30–2.60 GHz, save complex S11 for all eight selections, and compare responses within each polarisation group. The initial series parts are 0R and all eight shunt positions are empty. Adjust each series part with an RF inductor or C0G capacitor and use the corresponding shunt position as needed. Use the measured impedance, accounting for the switch and cable. Check both band edges and keep group delay and loss consistent within each group.
5. Open the manual links, remove the reset short and restore R15. Switch through all eight feeds during receiver bring-up.

## Power and programming

- J1 is a USB 2.0 device port wired to the nRF5340. The 5.1 kΩ CC resistors advertise a sink. USB VBUS is sensed before diode D1. J2 is a JST-PH-compatible input with pin 1 at regulated +5 V and pin 2 at ground. D1/D2 provide source isolation, and U4 generates the 3.3 V rail. Use a 5 V source with at least 0.7 A available for Wi-Fi bursts. For bench USB data on a low-current host, also supply 5 V at J2.
- J4 is a no-legs Tag-Connect TC2030 SWD landing pattern. Pin 1 is VTref, 2 SWDIO, 3 nRESET, 4 SWDCLK, 5 ground and 6 unused. Power the target locally and program both Nordic cores over SWD. Configure the internal 32 MHz load capacitors for the 8 pF crystal and use the calibrated LF RC oscillator for the default assembly. X2 is an optional LF crystal position. [Tag-Connect Cortex pinout](https://www.tag-connect.com/product/tc2030-ctx-etm) · [Nordic oscillator guide](https://docs.nordicsemi.com/r/bundle/ps_nrf5340/page/chapters/oscillators/doc/oscillators.html)
- J5 is a 2 mm pitch, six-pad service row. From pin 1 it carries GND, 3V3 reference, ESP TX, ESP RX, IO9 and EN. Connect a 3.3 V UART with TX and RX crossed and ground shared. Hold IO9 low, pulse EN low, release EN and use the ESP ROM UART downloader. Release IO9 for normal boot. J5 is for temporary pogo contacts or wires. The runtime link uses Nordic P1.06 TX to ESP GPIO4 and ESP GPIO5 to Nordic P1.08 RX. [ESP32-C3-MINI-1 datasheet](https://documentation.espressif.com/esp32-c3-mini-1_datasheet_en.pdf)

## Enclosure

`case/receiver-case.step` contains the assembled base and lid. Each STL is already oriented flat-side down. The largest part is 110 × 110 mm and fits a Prusa Mini+ bed. Use ordinary unfilled PLA or PETG and four short M2.5 thread-forming screws for the PCB plus four for the lid. The bosses place the patch copper approximately 5.6 mm above the inside of the floor. The service lid opens onto J3, J4, J5 and the RF jumpers. Use the bare PCB for antenna tuning and check performance again after installing it in the case.

## Verification and first articles

KiCad reported zero error-level DRC violations, zero missing connections and zero schematic-to-PCB parity issues. The eight-port openEMS GPU screening model used the selected patch dimensions and stack dielectric, a finite ground plane and 50 Ω terminations. At 2402, 2440 and 2480 MHz it gave mean direction errors of 3.59°, 3.01° and 2.58° in an independent group-based fit at 20 dB simulated SNR over 0–60° incidence and multiple linear polarisations. The model omitted fabricated launch and matching parasitics, production Gerber details, the enclosure and Wi-Fi transmissions. The simulation is a design check, with no measured angle result yet.

On the first boards, verify the diode-OR power states, USB enumeration in both orientations, the ESP transmit-burst rail and both programming interfaces. Then measure every antenna state, check switch settling and verify the receive cone across the band on the bare board. Layout, simulation scripts and the DRC report are in `/app/design`.
