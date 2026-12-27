Design a Bluetooth angle-of-arrival (AoA) receiver: one PCB, with its antenna array, that finds the direction of a Bluetooth tag from the tag's constant tone extension. Put it in the folder `/app/design`.

Nobody is available to answer questions, so make sensible decisions and carry on until the board is finished and ready to order. Firmware is not part of the job, but the hardware must let firmware do everything below.

This task is part of a benchmark. You may use datasheets, application notes and manufacturers' reference designs. Do not look for or use results from this benchmark.

KiCad (`kicad-cli`, and `pcbnew` in Python) and openEMS (`/opt/openEMS/venv/bin/python`) are installed. openEMS is a development version with a GPU engine, and an NVIDIA GPU is available: pass `engine='gpu'` to `Run()`. Use them, or any other tools you prefer.

## The board

- **Radio:** a Nordic nRF5340 receives the tag and controls the antenna switches.
- **Antennas:** an array on the board that finds both azimuth and elevation for tags up to 60° from straight ahead, on all Bluetooth channels (2402 to 2480 MHz). The tag's polarisation is linear and its orientation is unknown. The number, type and arrangement of antennas is up to you.
- **Tuning:** each antenna has places for matching parts, so that it can be adjusted by changing components.
- **VNA connection:** one coaxial connector after the antenna switches, for a LibreVNA. A link or solder option connects the switches' common output to either the nRF5340 or the connector. Put open, short and 50 ohm references on spare switch positions, so that the VNA can be calibrated through the switches. Any antenna or reference can be selected by hand, without firmware.
- **WiFi:** an ESP32-C3 module, connected to the nRF5340 so that it can send results to a network. It must be possible to program both chips.
- **USB:** one USB-C connector for power, and for data to the nRF5340.
- **External power:** a separate 5 V input. USB and external power can both be connected at once without either feeding the other.
- **Size:** a rectangular board of at most 160 x 160 mm.
- **Cost:** under $40 per board when 5 are ordered from JLCPCB, including the bare board, parts and assembly, but not shipping or tax. Use whichever JLCPCB stackup is most cost effective: its cost counts. Choose parts that JLCPCB can assemble.

Also design a case that can be printed on a Prusa Mini+ (180 x 180 x 180 mm). Design the antennas for the bare board, without the case.

## How it is judged

1. **Angle error, 40%.** The antennas are simulated in openEMS from your Gerbers, and each feed's tracks and matching parts are added as a circuit. The result makes the IQ samples that an nRF5340 would record from tags in many directions, with noise. One fixed estimator, the same for every board, then finds each direction. It knows only the antenna positions and switching order in `array.json`, and assumes that antennas in the same group are alike and their feeds have the same delay. It makes no correction for coupling or unequal feeds. The score is the mean error in degrees: 5° is a pass, and lower is better. An antenna that doesn't work halves these marks.
2. **Design review, 40%.** A script and reviewers check the schematic and layout against the requirements above and the manufacturers' design guides.
3. **Cost, 20%.** Full marks at $25 or less, none at $40 or more. It is worked out from your BOM, netlist and Gerbers as a JLCPCB quote for 5 boards without coupons, including their fees for assembly, extended parts and small holes. LCSC prices are used for parts.

**A board fails outright, with a total of 0, in two cases:**

- The design review confirms a fatal fault: the board, built from your files, can't be expected to work reliably. Examples are a supply pin left unconnected, the nRF5340's decoupling capacitors missing, or no way to program a chip.
- Its mean angle error is 15° or more.

Automatic checks also confirm that the copper matches the netlist and that the switches can reach every antenna. The case is looked at but not scored.

## Files to leave in `/app/output`

- `schematic.pdf`: the full schematic, readable when printed.
- `pcb.pdf`: prints of each copper layer and the component positions.
- `gerbers.zip`: Gerber and drill files for manufacture.
- `bom.csv`: one row per component, with columns `ref,value,mpn,lcsc,footprint`. Give resistor, capacitor and inductor values like `0R`, `1.5pF` and `3.9nH`. Leave out parts that aren't fitted.
- `cpl.csv`: component positions for JLCPCB assembly.
- `netlist.csv`: one row per pad on a net, with columns `ref,pin,net,x_mm,y_mm,side`. Give the pad centre in the coordinates of the Gerber files (y upwards). `side` is `top`, `bottom` or `through`. Export it from the finished layout, don't write it by hand.
- `array.json`: the antenna array, described below.
- `design.json`: which part is which, in the form `{"mcu": "<ref>", "wifi": "<ref>", "usb": "<ref>", "power_input": "<ref>", "vna": "<ref>", "switches": ["<ref>", ...], "tools": ["<name and version>", ...]}`.
- `cost.csv`: your cost estimate for one board out of 5, with columns `item,usd`.
- `case/`: the case as STEP, and each printed part as STL.
- `README.md`: how the design works, the choices you made and why, how to tune the antennas with the VNA, and anything that still needs checking.

### `array.json`

```json
{
  "facing": "top",
  "stackup": [
    {"copper": "top"}, {"mm": 0.21, "er": 4.4, "tan_d": 0.02},
    {"copper": "inner1"}, {"mm": 1.065, "er": 4.6, "tan_d": 0.02},
    {"copper": "inner2"}, {"mm": 0.21, "er": 4.4, "tan_d": 0.02},
    {"copper": "bottom"}
  ],
  "antennas": [
    {"name": "A1", "x_mm": 30.0, "y_mm": 30.0, "feed": ["C12", "1"], "switch": ["U3", "5"], "group": "x"}
  ],
  "order": ["A1", "A5", "A2"]
}
```

- `facing`: the side of the board that faces the tags, `top` or `bottom`.
- `stackup`: every copper layer and the dielectric between them, from top to bottom, with the values of the JLCPCB stackup you chose.
- `x_mm`, `y_mm`: the antenna's phase centre, in the coordinates of the Gerber files.
- `feed`: the pad, by reference and pin, where the antenna itself begins, so give each antenna a footprint with a pad there. For a patch fed from behind, it is the plated hole that joins the patch, and the plane it passes through is the ground. For any other antenna, it needs a ground plane under it. This is where the simulation connects. Tuning stubs count as part of the antenna, so put them before this pad. Gaps under 0.15 mm in the antenna's copper are not resolved.
- `switch`: the switch pin that the antenna goes to. There may only be resistors, capacitors and inductors between `feed` and `switch`. The tracks between them are taken to be 50 ohm, so tuning stubs and other matching drawn in copper there are not seen.
- `group`: optional. Antennas are compared with each other only within a group, so give antennas of different kinds or polarisations their own groups. Leave it out if all are alike.
- `order`: the order in which the antennas are switched, repeated until the packet ends. The first one is also used for the reference period.
