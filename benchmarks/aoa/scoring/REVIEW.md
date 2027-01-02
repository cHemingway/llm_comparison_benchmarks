# The AoA receiver's design review

The review is 40% of a board's total. Two checklists each make half of it, so 20% each:

| Checklist | Covers | Items | Weight | Script settles | Script, then reviewers | Reviewers only |
| --- | --- | --- | --- | --- | --- | --- |
| [checklist-nrf5340.json](checklist-nrf5340.json) | supply, clocks, matching network, USB, ground, debug and antenna control of the nRF5340 | 22 | 48 | 17 | 5 | 0 |
| [checklist-system.json](checklist-system.json) | ESP32-C3, power, USB-C, antenna switches, VNA connection | 21 | 46 | 10 | 6 | 5 |

The antennas' performance and the board's cost are scored elsewhere, so no item covers them.

## Scoring

1. Each item earns its weight for *yes*, half for *partial* and nothing for *no*. *n/a* items are left out, and only
   some items allow it.
2. The script's answers stand. At least two reviewers from different vendors answer every item that it leaves, without seeing each other's answers or which model
   made the board. An item's points are the average of theirs.
3. **A person settles an item** when one reviewer says yes and another no, when only some say n/a, when none can tell, or when only some
   say no to a fatal item.
   The score isn't final until then.
4. **A fatal fault fails the whole board**, so its total is 0. The part scores are still shown. The rule for what is fatal is the Solartron benchmark's: a fault is fatal if the board, built from its files,
   can't be expected to work reliably. Eleven items are marked `fatal`, and a *no* on them means just that: a supply pin left off, fewer
   than 4 supply capacitors near the nRF5340, no way to program a chip. Marginal faults, such as half of those capacitors missing, only cost
   points. All reviewers must say no, or the script. Without this rule such a board could still score over 90% here.
5. Something missing from the design's own files counts against the board. *Unclear* is only for a fault in the review files.

`review_score.py` does this and reports how often the reviewers agreed.

## The script

```
uv run benchmarks/aoa/scoring/check_design.py <output folder> --json answers.json
python benchmarks/aoa/scoring/review_score.py benchmarks/aoa/scoring/checklist-system.json reviewer-a.json reviewer-b.json --script answers.json
```

`check_design.py` holds the checks about the antennas, switches and VNA link, and takes the rest from `pcb_checks/`, where other
benchmarks can use them. It reads the netlist, BOM, `design.json`, `array.json` and Gerbers. It gives each answer with what it measured, and
leaves an item to the reviewers when it can't tell. For a board made to another brief, `--skip nrf5340,two_supplies` answers a
checklist or single items *n/a*.

**To change a limit, edit `limits` in the checklist.** The rule that reviewers read and the script both take the number from there.

What it has been tried on:

- A made-up nRF5340 board that passes everything, and copies with one known fault each (`benchmarks/aoa/fixtures/review_board.py`). Every fault is
  caught, and each scripted item has at least one. The board only exercises the checks: it isn't a design to build.
- Two real boards from an older brief. One has an nRF52833, so it exercises the chip checks too. The other has an ESP32-S3 and
  exercises only the system checklist.
- Nordic's own nRF5340 layout and edited copies, in a separate audit that found 21 bugs. They are fixed and each has a test. The layout isn't in
  this repository because it is Nordic's.
- The three nRF5340 boards from the pilot runs, which it reads without errors.

For the USB pair it solves the field in a cross-section taken from the Gerbers, with JLCPCB's solder mask, and gives reviewers the impedance.
Their own estimates for one pilot board were 6 to 20 ohm too high.

In high voltage mode, firmware sets VDD, so the script compares VDDH with the voltage in the VDD net's name. A name like `VDD_NRF` gives
none, and any allowed VDDH is enough for the lowest setting. A 32.768 kHz crystal's shunt capacitance and resistance
are rarely in the design files, so reviewers read them from the datasheet.

## Examples

The checks that depend on layout are easier to see than to read. These are drawn by `benchmarks/aoa/fixtures/draw_examples.py`, with
the general ones from `tests/boards/examples.py`. It runs the real
check on each made-up board, and a test fails if a check stops agreeing with its picture. Reviewers answer the last two, so
their answers are ours, by the rule.

| Check | Pass and fail |
|---|---|
| `capacitor_placement` | [Decoupling capacitors](examples/decoupling.png) |
| `hfxo_layout` | [32 MHz crystal](examples/crystal.png) |
| `rf_clear_below` | [Under the RF line](examples/rf-path.png) |
| `rf_match_ground` | [First matching capacitor's ground](examples/matching-ground.png) |
| `vna_link` | [Choosing the radio or the VNA](examples/vna-link.png) |
| `usb_routing` | [USB data pair](examples/usb-pair.png) |
| `wifi_antenna` | [ESP32-C3 module's antenna](examples/wifi-antenna.png) |

![Decoupling examples](examples/decoupling.png)

**Decoupling on other boards.** `judge_decoupling` in `pcb_checks/decoupling.py` takes any chip and its supply pins. The limits in
`capacitor_placement` suit a four-layer embedded board. An FPGA needs stricter ones, and a two-layer board such as a power supply can have
looser ones. Pass different `limits` for those: none are set here yet.

**Chips.** The chip checks work for the nRF5340 (aQFN94) and nRF52833 (QFN40). Their pins, capacitors, matching
parts and any different limits are in the `CHIPS` table in `pcb_checks/nordic.py`. Another nRF52 or nRF53 needs an entry there and no new checks. 20 of the 22 items carry over to the
nRF52833: the other two are about nRF5340 pins. The wording in `checklist-nrf5340.json`, which reviewers read, still names the nRF5340's pins
and values. For the nRF52833, the net of each capacitor and the order of the matching parts are our reading of Nordic's parts list, and
the 0.3 V that VDDH needs above VDD is taken from the nRF5340.

It also assumes an ESP32-C3-WROOM-02 or MINI-1 module, and RF lines drawn as tracks. Anything else goes to the reviewers.
If `feed` in `array.json` is beside the switch, the feed line counts as part of the antenna and `feed_lines` also goes to them.

## The fields

These add to the format in `benchmarks/multimeter_interface/scoring/`:

- `ref`: the item's short ID, N1 on for the nRF5340 and S1 on for the system. Give a new item the next number, and don't renumber old ones.
- `check`: `script` if the design files are enough to decide it. `part` if the script can reject it or measure something, but a reviewer
  must finish, usually with a datasheet. `reviewer` if the script doesn't look at it.
- `limits`: the numbers in the rule, which the script uses too.
- `sources`: where the rule comes from, with links at the top of the file. `page` is empty because the sources are web pages.
- `our_numbers`: limits that we chose because the source gives none. Nordic says "close" for capacitors, for example, and
  the 3.5 mm limit is ours. Challenge these first.

`review_design.py` has Claude and Codex answer what the script leaves. The rules hold the limits, and the reviewers get the parts'
datasheets where LCSC has them. `benchmarks/multimeter_interface/scoring/review_design.py` is for the RP2350 boards only.

## Where the sources disagree or fall short

- Sizes from Nordic's layout were first scaled from a small picture, then measured on its drawings in the audit. The limits held up.
- The guidelines ask for ground under the whole RF path and also for clear inner layers there. Nordic's layout does both,
  with ground on the bottom layer. `rf_clear_below` accepts that, or ground on a nearer layer.
- Nordic, Espressif and Microchip advise against any routing under an RF line, on any layer. `rf_clear_below` allows tracks beyond
  unbroken ground, because 35 um of copper is over 25 skin depths thick at 2.4 GHz.
- We found no maker's figure for how closely a crystal's two tracks should match. The 1 mm in `hfxo_layout` is ours, and is about 0.1 pF.
- Insight SiP calls it vital that antennas not in use are loaded with 50 ohm, so that they don't disturb the one that is. `unused_antennas` asks for
  that. Silicon Labs' AN1195 and TI's TIDA029A say nothing about it. The angle score assumes perfect 50 ohm switches, so only this item
  marks down a switch that leaves them open or shorted.
- Espressif's 15 mm antenna clearance is about the housing, not the board. `wifi_antenna` uses the module's own keep-out area.
- Sizes from Nordic's layout were scaled from a small published picture, so they are rough. The full layout files weren't used.
- Left out because reviewers would struggle to agree or a design file can't show it: star-shaped supply routing, harmonic levels, and
  measured frequency error.

## Before the first run

- Have reviewers answer the items that the script leaves, on a good board and on faulty copies.
- Rewrite any item on which reviewers disagree. In the first review, of the nRF52833 board, Claude and Codex agreed on 7 of 11 items. Two rules
  have been cleared up since, and the review hasn't been repeated.
- The pilot boards were scored before `unused_antennas` was added, and before `switch_speed` accepted typical times and
  `usb_routing` took solder mask into account. Their scores stay as they are.
- On 2 January 2027 `usb_routing` went from 2 mm of length difference to 15 mm, `wifi_antenna` began to allow 0.5 mm of copper along the antenna's inner edge, and
  `manual_select` began to follow a control line past the nRF5340's own pin.
- The rules for `usb_routing` and `usb_protection` are in `pcb_checks/rules.json`, because the multimeter interface uses them too.
- Then freeze the files. Changing them afterwards makes scores differ.
