# Solartron 7075 isolated USB interface

Revision A connects the RP2354A to **SKB on the 70754 Parallel BCD Interface Unit**. The board reads all 36 meter outputs and drives all 13 command inputs. It takes power from USB, with separate USB and meter ground domains.

## Fabrication and assembly

- The board is **133 × 58 mm**, rectangular, with four copper layers. Order 1.6 mm FR‑4, 1 oz outer copper, solder mask on both sides, and ENIG. The routing uses 0.15 mm minimum track width, 0.13 mm nominal minimum copper clearance, and 0.30 mm minimum via drill. Fabricate with the supplied plated and non-plated drill files.
- **J1**, the ITT Cannon DDMM-50P-E vertical 50-pin male D-sub, installs on the bottom and faces the meter. Its two 3.2 mm clearance holes on 61.11 mm centers take the jackscrew hardware. **J2**, the TE 5787834-1 vertical USB-B receptacle, installs on the top and faces outward. All other fitted parts install on the top. Source the two connectors by manufacturer part number. [ITT Cannon connector drawings](https://docs.rs-online.com/792c/0900766b813ec046.pdf) · [TE connector drawing and specifications](https://www.te.com/en/product-5787834-1.html)
- Use the two D-sub jackscrews with washers and spacers as required by the measured connector stack. The DD-50 has clearance flanges, so the screws can pass through the PCB and connector to reach the meter's screwlocks. Verify the original screwlock thread and engagement depth before selecting length. The PCB leaves the shell mechanically coupled to the meter and carries the meter logic return on J1 pin 37. USB shield connects to USB ground.
- Use a stencil for U1 and follow the assembly drawing for L1 polarity. The dot on L1 marks the 1.1 V output end. Specify **epoxy fill, planarization and copper capping (IPC‑4761 Type VII) for all 0.30 mm plated vias**. Keep component lead holes and jackscrew holes open. The fabrication note is included in the Gerber archive. The divided QFN paste pattern is in the paste Gerber. [Raspberry Pi hardware guide](https://datasheets.raspberrypi.com/rp2350/hardware-design-with-rp2350.pdf) · [Via-in-pad fabrication guidance](https://jlcpcb.com/help/article/via-in-pad-pofv-guide)

## Circuit operation

USB-B supplies the RP2354A through the 3.3 V regulator U2. The chip uses its internal flash and core switching regulator, with a 12 MHz crystal and USB ESD protection. SW1 is **BOOT**, SW2 is **RESET**, and the four top pads provide SWDIO, SWCLK, ground and 3.3 V. Hold BOOT while tapping RESET to enter the ROM USB bootloader. [RP2350-family datasheet](https://datasheets.raspberrypi.com/rp2350/rp2350-datasheet.pdf)

After USB configuration, GPIO6 enables U3 and the isolated 5 V-to-9 V converter PS1. U4 and U5 derive regulated 5 V and 2.5 V on the meter side. R8 provides the converter's minimum load. The optical link uses six TLP2361 optocouplers. Five carry host clock, parallel load, command latch, write data and command enable. One returns the serial readback. PS1 is the power crossing. A copper keepout separates the two domains on all four layers. The barrier is for functional noise isolation. [PS1 datasheet](https://www.lcsc.com/product-detail/C7500906.html) · [TLP2361 datasheet](https://datasheet.lcsc.com/datasheet/pdf/ecf1cd8277534c97a26aa40e285f7e10.pdf)

Each SKB output feeds a 10 kΩ series and 82 kΩ shunt network ahead of a 74LV165A parallel input. With Section 9's 6 kΩ source impedance, a 2.4 V high gives about 2.01 V before input leakage. A 6 V output gives at most about 5.36 V across nominal divider tolerance. U12–U16 latch the inputs together. U17–U18 latch the command word. U19–U20 use open-drain outputs and the meter's internal pull-ups, as shown in Diagram 9.2 of the service manual. Pin 39 is a contact-closure output. Pin 40 has a separate positive-pulse driver. The open-drain commands release while command enable is deasserted. [74LV165A datasheet](https://assets.nexperia.com/documents/data-sheet/74LV165A.pdf) · [SN74AHCT595 datasheet](https://www.ti.com/lit/ds/symlink/sn74ahct595.pdf) · [SN74LVC07A datasheet](https://www.ti.com/lit/ds/symlink/sn74lvc07a.pdf)

## Firmware interface

| RP2354A GPIO | Function | Host convention |
| --- | --- | --- |
| 0 | Shift clock | Idle low. A falling GPIO edge clocks the isolated chains. |
| 1 | Read parallel load | High loads the 165 inputs. Return low before shifting. |
| 2 | Command storage latch | Drive high, then low to latch the command word. |
| 3 | Command data | Drive the inverse of the bit to be written. |
| 4 | Command enable | High enables outputs. Hold low during initialization. |
| 5 | Read data | Read directly, without polarity inversion. |
| 6 | Isolated power enable | High turns on the isolated converter. |

Start with the isolated power disabled and GPIO4 low. After USB enumeration, enable power and let the secondary rails settle. Shift and latch an inactive command word before asserting GPIO4. Start clocking at 500 kHz. For a read, pulse GPIO1 high and release it, sample GPIO5 before the first shift edge, then collect 40 bits total. The wire order is four leading zeros followed by SKB pins 36 through 1. In triggered operation, use **PRINT LEVEL** on pin 34 with **DATA CAN CHANGE** on pin 35 and allow at least 100 µs for the older interface logic to settle after completion before acquiring the final reading. Pin 33's short PRINT pulse is also sampled with the other inputs.

For a write, transmit 16 bits most significant first and pulse the latch. Bits 0 through 12 map to SKB pins 38 through 50, respectively. Bits 13 through 15 are unused. A zero on the open-drain bits pulls an SKB input low. A one on bit 2 drives the positive pulse on pin 40. Use at least 100 µs for pulse sampling, then latch bit 2 low. The alternative is pulling pin 39 low briefly and returning it high. Perform command changes when pin 35 is low. The front panel or pin 38 must select remote operation as described in Section 9.

## Checks for the first build

- Test-fit J1 and the jack hardware on the specific 70754 unit before installing the assembled board. Confirm the top-wide key orientation, screw thread and depth, adjacent terminal clearance, and room for the USB plug. The supplied manual specifies the meter's overall height as 89 mm and does not dimension the SKB position relative to nearby fittings.
- With the meter disconnected, check ground isolation and both secondary rails. Confirm PS1 receives at least 4.5 V with the intended USB port and cable. Check ROM enumeration, core-rail startup, isolated USB current, and SAMPLE pulse amplitude and width. With the meter attached, confirm lockout releases at reset and verify a known reading in all intended modes.
- The function-command tables on manual pages 9.2 and 9.9 disagree about which of pins 42 and 43 selects AC versus resistance. Both pins are independently driven. Verify AC and resistance mapping on the actual unit before fixing the firmware's lookup table. Confirm the installed range-code and display-resolution links against pages 9.5–9.6.
- This release contains hardware design files. The embedded flash ships blank and needs acquisition firmware. No prototype measurements or fit test were performed.

## Files and verification

The editable KiCad project is in `/app/design`. KiCad 9.0.9 provides the schematic and footprint libraries, ERC, DRC and manufacturing plots. Freerouting 2.6.0 routed the board with pre-positioned isolation keepouts and critical local connections. ReportLab formats the assembly pages in `pcb.pdf`. The PDF is for review. Use `gerbers.zip` for fabrication. KiCad ERC and PCB DRC, including schematic parity, report zero violations and zero unconnected pads. All 618 pad centers were checked against the copper Gerbers, and all through-hole component pads were checked against the plated drill file.

`bom.csv` lists each fitted component separately. Empty LCSC entries indicate components sourced by MPN. `netlist.csv` comes from the final layout with the Gerber and drill origin at the lower-left corner, X to the right and Y upwards. It includes repeated pads for shared physical terminals and KiCad's single-pad `unconnected-…` nets. Unplated mechanical holes and paste-only apertures have no net and are omitted. `design.json` identifies the MCU, connectors, board sides and all barrier crossings.
