# The AoA receiver's design review

The review is 30% of a board's total. Two checklists each make half of it, so 15% each:

| Checklist | Covers | Items | Weight | A script could check | Script plus a datasheet |
| --- | --- | --- | --- | --- | --- |
| [checklist-nrf5340.json](checklist-nrf5340.json) | supply, clocks, matching network, USB, ground, debug and antenna control of the nRF5340 | 22 | 48 | 19 | 3 |
| [checklist-system.json](checklist-system.json) | ESP32-C3, power, USB-C, antenna switches, VNA connection | 20 | 44 | 15 | 5 |

The antennas' performance and the board's cost are scored elsewhere, so no item covers them.

## Scoring

1. Each item earns its weight for *yes*, half for *partial* and nothing for *no*. *n/a* items are left out, and only
   some items allow it.
2. At least two reviewers from different vendors answer every item, without seeing each other's answers or which model
   made the board. An item's points are the average of theirs.
3. **A person settles an item** when one reviewer says yes and another no, when only some say n/a, or when none can tell.
   The score isn't final until then.
4. **A fatal fault caps that checklist at 50%.** Seven items are marked `fatal`, because a *no* means the board can't do its job, such
   as a supply pin left off. All reviewers must say no. Without the cap such a board could still score over 90%.
5. Something missing from the design's own files counts against the board. *Unclear* is only for a fault in the review files.

`review_score.py` does this and reports how often the reviewers agreed.

## The fields

These add to the format in `circuitgen/`:

- `check`: `script` if the netlist, BOM, Gerbers and `array.json` are enough to decide it. `part` if a script can check the connections but
  someone must read a part's datasheet. No such script exists yet.
- `sources`: where the rule comes from, with links at the top of the file. `page` is empty because the sources are web pages.
- `our_numbers`: limits that we chose because the source gives none. Nordic says "close" for capacitors, for example, and
  the 4 mm limit is ours. Challenge these first.

`circuitgen/review_design.py` can read the items but can't review these boards yet: it copies in a PDF, and its pin names and
measurements are for the RP2350. The rules hold every number a reviewer needs, so no PDF is required.

## Where the sources disagree or fall short

- Nordic's PCB guidelines are marked as no longer maintained. Its reference circuits win where they differ.
- The guidelines ask for ground under the whole RF path and also for clear inner layers there. Nordic's layout does both,
  with ground on the bottom layer. `rf_clear_below` accepts that, or ground on a nearer layer.
- Espressif's 15 mm antenna clearance is about the housing, not the board. `wifi_antenna` uses the module's own keep-out area.
- Sizes from Nordic's layout were scaled from a small published picture, so they are rough. The full layout files weren't used.
- Left out because reviewers would struggle to agree or a design file can't show it: star-shaped supply routing, harmonic levels, and
  measured frequency error.

## Before the first run

- Try both checklists on a good board and on copies with one known fault each. Every fault should be caught.
- Rewrite any item on which reviewers disagree. No board has been reviewed with these yet, so their agreement is untested.
- Then freeze the files. Changing them afterwards makes scores differ.
