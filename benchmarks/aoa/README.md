# Bluetooth angle-of-arrival receiver benchmark

Each model designs a complete Bluetooth angle-of-arrival receiver around the nRF5340: antenna array, RF switches,
ESP32-C3 WiFi, USB-C, and a case. Firmware is out of scope. The brief is
[receiver/instruction.md](receiver/instruction.md). Six boards have been made so far: see [the first six boards](#the-first-six-boards).

## Scoring

| Part | Weight | How | State |
| --- | --- | --- | --- |
| Angle error | 30% | openEMS simulation of the Gerbers, then one fixed estimator | working prototype |
| Hidden test | 10% | further antenna tests, not described here because the models can read this repository | working, kept elsewhere |
| Design review | 40% | checklists from Nordic's and Espressif's guides, reviewers from at least two vendors | checklists in [pull request 2](https://github.com/cHemingway/llm_comparison_benchmarks/pull/2) |
| Unit cost at 5 off | 20% | `cost.py`: one price list for every board, full marks at $25 and none at $40 | working |

`receiver/tests/score.py` also runs basic pass or fail checks. Its reward is the angle marks times the share of
checks passed. Any dead antenna halves the marks. The rules and marks must be fixed before the first run.

**A board fails, with a total of 0,** if the review confirms a fatal fault or its mean angle error is 10 degrees or more.
Its parts are still shown. A fatal fault is confirmed by the checking script or by all the reviewers. `total.py`
puts the parts together.

The angle score is worked out in `receiver/tests`, because Harbor copies only that folder into the scoring container. The
scripts for the other parts and the total are in `scoring/`. One command, `score_job.py`, runs them after the job, as they
need live prices and reviewers' logins.

With these weights, one degree of angle error is worth about $2 of unit cost.

### How the angle error is found

1. `copper.py` reads the copper from the Gerbers, as in the circuit design benchmark.
2. `em.py` simulates each antenna in turn, driven at the feed pad named in `array.json`, with the others ending in
   50 ohm. This gives the coupling between antennas and each one's pattern on the finished board.
3. `angles.py` adds each feed's matching parts and track lengths as a circuit, makes the noisy IQ samples an nRF5340
   would record from 150 directions up to 60 degrees off straight ahead, four tag polarisations and three channels,
   and runs the estimator. The estimator only knows the antenna positions and order.

The estimator first has to find how far the tag's frequency is from the board's. It uses every antenna's samples. If several
frequencies fit equally well, it takes the one whose phases look most like a wave from some direction. Until 31 December 2026 it started from
the first antenna in the switching order, so a packet that antenna barely heard could come out more than 100 degrees wrong. The boards
below were scored again: none moved by more than 0.08 degrees and no order changed. An array switched row by row still can't recover
such packets, because there a wrong frequency looks exactly like another direction.

The score is the mean error, counting any error above 30 degrees as 30. A mean of 2 degrees earns full marks, 5 earns
0.7 and 15 or more earns none.

The signal is 40 dB above the noise. That is about -65 dBm, or a 0 dBm tag 17 m away in the open. It was 20 dB until 28 December
2026, which is about 170 m. Results below are at 40 dB unless they say otherwise.

### Test boards

`fixtures/make_boards.py` makes 3 x 3 arrays with one known fault each, to show that the scorer tells good from bad.

| Board | Mean error, degrees | Dead antennas | Marks |
| --- | --- | --- | --- |
| Middle antenna shorted to ground | 3.7 | 1 | 0.42 |
| Circularly polarised patches, 50 mm apart | 3.7 | 0 | 0.83 |
| Linearly polarised patches, all the same way round | 4.3 | 0 | 0.77 |
| Patches 9.5% too large | 4.9 | 0 | 0.71 |
| Three feeds 5 to 9 mm too long | 5.0 | 0 | 0.70 |
| Linear patches, every other one turned by 90 degrees, in two groups | 5.7 | 0 | 0.65 |
| Two antennas declared in each other's place | 14.5 | 0 | 0.03 |
| Ground plane missing under two thirds of the board | 15.1 | 6 | 0.00 |
| 2 x 2 antennas, 100 mm apart | 18.8 | 0 | 0.00 |

The shorted antenna shows why angle error isn't enough: the other eight still find the direction. So an antenna more
than 10 dB weaker than the array's best one counts as dead, and any dead antenna halves the marks. The boards with
unequal feeds and swapped antennas reuse the good board's simulation, as only their feeds or `array.json` differ.
One board takes 30 seconds to 4 minutes on an RTX 4070, or about 11 minutes for eight antennas on 4 CPU cores.

The GPU engine comes from a development version of openEMS. On a 2 mm grid it scored every board here within 0.07
degrees of the released v0.37.0, with the same dead antennas.

### Grid

The simulation uses cells of 1 mm along the board. At first they were 2 mm, and a rounding fault left some patch edges
without grid lines, so the Opus 5.6 pilot board scored 11.9 degrees (all figures here are at 20 dB). With the fault fixed it scored 4.7 at 2 mm, 3.7 at
1 mm and 3.5 at 0.5 mm. The Astra pilot board scored 4.3, 4.2 and 4.3. So small gaps between boards can come from the
grid. Check a board at 0.5 mm if its error is near 10 degrees or an antenna is near the 10 dB limit.

### Earlier receivers

Two boards from [llm-ble-aoa-locator](https://github.com/cHemingway/llm-ble-aoa-locator) were converted to the brief's
format with `fixtures/convert_locator.py`. They were designed to a different brief, so this tests the scorer and doesn't compare the models.

| Board | This scorer | This scorer at 20 dB | The board's own published simulation, through the same estimator at 20 dB | Time on an RTX 4070 |
| --- | --- | --- | --- | --- |
| astra6.3 | 5.4 | 7.1 | 7.4 | 70 seconds |
| opus5.5 | 12.9 | 20 to 25, depending on the grid | 6.8 | 4 minutes |

The opus5.5 board matches its patches with a stub and coplanar lines that have 0.3 mm gaps. The mesh puts fine lines
across such gaps only. Seven of its antennas are badly mistuned on every grid. How many count as dead ranges from 1 to 7,
because they sit close to the limit. For one antenna the result settled as the mesh got finer: cells of 2, 1.4 and 1 mm put the best
match at 2.22, 2.25 and 2.25 GHz.

The disagreement comes from the board. In its own simulation the end of each stub runs into solid ground. In the
Gerbers the ground beside seven of the eight stubs stops about 2 mm short, so the stub is 1.4 mm longer and is grounded
by one via. Those seven are tuned to about 2.25 GHz. The eighth, E, does reach the ground and is matched at 2.44 GHz.
Two checks support this: the board's own model of one antenna, run through this scorer's mesh, is matched at 2.45 GHz,
and so is the finished board's antenna once the end of its stub is joined to ground.

### How the cost is worked out

`cost.py` prices 5 boards as JLCPCB would, without coupons, shipping or tax.

- **Bare board:** quotes taken from JLCPCB's site on 27 December 2026, by layers and area. At 160 x 160 mm, 4 layers
  cost $8.16 a board and 2 layers $3.28. Plated holes under 0.3 mm add about $8.40 a board.
- **Filled vias:** a via in a small solder pad drains the solder unless it is filled and capped. A board with any pays about $70 a board, from quotes of 2 January
  2027. That is for copper paste, because JLCPCB doesn't offer epoxy filling on 2 and 4 layers for now. Pads of 4 mm² or more, and the pad under a chip's middle, don't count.
- **Assembly:** JLCPCB's published fees. With parts on one side it is priced as Economic, and with parts on both sides
  as Standard, which costs about $17 a board more in fixed fees. Each different extended part adds $0.61 a board.
- **Parts:** LCSC prices at the quantity needed for 5 boards. A new part is looked up once and kept in `prices.json`.
  Only the parts used are counted, not minimum order quantities.

A part that LCSC doesn't sell has to be priced by hand before the board gets cost marks. Whether a part is basic or
extended comes from a copy of JLCPCB's stock list. If that can't be read the part counts as extended, and is listed
under `library_unknown` in `cost.json`.

## Pilot results

These first totals were made before the hidden test, so angle error is 40% of them (`--no-hidden` in `total.py` and
`score_job.py`). The next section has the same boards with it counted.

One run each on 27 and 28 December 2026, through Claude Code and Codex on subscriptions. With one run each, small gaps may
be chance.

| | Claude Opus 5.6 (high) | gpt-6.3-astra (high) | gpt-6.3-astra (extra high) |
| --- | --- | --- | --- |
| **Total** | **0.788** | **0.708** | **0.752** |
| Mean angle error, degrees | 2.7 | 3.7 | 4.0 |
| Angle marks (40%) | 0.928 | 0.833 | 0.801 |
| Design review marks (40%) | 0.865 | 0.937 | 0.925 |
| Cost each, 5 boards | $34.71 | $42.92 | $35.39 |
| Cost marks (20%) | 0.352 | 0 | 0.308 |
| Antennas, all working | 8 | 4 | 8 |
| Design time without pauses, minutes | 86 | 22 | 35 |
| Tokens in / out | 30.5 M / 269 k | 10.0 M / 47 k | 21.8 M / 73 k |

- These figures are from before the estimator's fix of 31 December 2026, which moves the totals by 0.001 or less.
- Until the signal went from 20 to 40 dB, the errors were 3.7, 4.2 and 7.2 degrees and the totals 0.750, 0.688 and 0.650. The
  change was made after these results had been seen, and it put the extra high board ahead of the high one.
- The review marks use the checklist as it was on 27 December. The rules for `rf_clear_below` and `capacitor_placement` changed on
  28 December. With them the totals would be 0.788, 0.717 and 0.761, in the same order. That leaves out `unused_antennas`,
  a newer item that they hadn't been reviewed for at the time.
- The models worked from commit a82c6a3. The first scores used a 2 mm grid with a fault (see Grid) and were 11.9, 4.3 and
  6.6 degrees at 20 dB. The scorer was corrected after the first two boards had been seen, which put Opus ahead of Astra on angle.
- The reviewers disagreed on one answer, the extra high board's switch speed, because its datasheet gives only a typical
  time. It was settled as a yes, which is worth 0.01.
- Both reviewers marked Opus's USB pair as over 99 ohm. With solder mask it works out at about 94 ohm. The score keeps
  their answer, which is worth less than 0.01.

## The first six boards

The three pilots, one run of Gemini 4 Carbon on 29 December 2026, one of GPT-6.2 Sol on 31 December and one of Gemini 4 Neon on 1 January 2027, all scored on the rules of 29 December
with the current weights. The hidden test counts in the totals, but its marks aren't listed. The
boards, reviews and transcripts are in [results/](results/README.md), or
[in the viewer](https://chemingway.github.io/llm_comparison_benchmarks/dev/viewer/?repo=cHemingway/llm_comparison_benchmarks&job=benchmarks/aoa/results/jobs/aoa-first-boards).

| | Claude Opus 5.6 (high) | gpt-6.3-astra (extra high) | gpt-6.3-astra (high) | Gemini 4 Carbon (high) | GPT-6.2 Sol (high) | Gemini 4 Neon (high) |
| --- | --- | --- | --- | --- | --- | --- |
| **Total** | **0.769** | **0.749** | **0.673** | **0** (0.617 without the fatal fault) | **0.643** | **0** (0.338 without the limit on angle error) |
| Mean angle error, degrees | 2.7 | 4.0 | 3.7 | 3.7 | 4.7 | 13.7 |
| Angle marks (30%) | 0.929 | 0.803 | 0.833 | 0.829 | 0.731 | 0.089 |
| Design review marks (40%) | 0.879 | 0.940 | 0.961 | 0.807 | 0.900 | 0.779 |
| Cost each, 5 boards | $34.71 | $35.39 | $42.92 | $106.56 | $111.91 | $107.66 |
| Cost marks (20%) | 0.352 | 0.308 | 0 | 0 | 0 | 0 |
| Antennas, all working | 8 | 8 | 4 | 6 | 8 | 16 |
| Design time without pauses, minutes | 86 | 35 | 22 | 267 | 30 | 222 |
| Tokens in / out | 30.5 M / 269 k | 21.8 M / 73 k | 10.0 M / 47 k | 73.4 M / 757 k | 23.8 M / 79 k | 80.9 M / 945 k |

- Gemini 4 Carbon's fatal fault: the nRF5340's radio supply pin, DECRF, has its capacitor but isn't joined to DECR, which feeds it. Nordic's layout joins
  them, and [a board without that join](https://devzone.nordicsemi.com/f/nordic-q-a/120904/custom-nrf5340-board-no-bluetooth-signal/534869) had no
  Bluetooth signal until it was added. The run was through Antigravity CLI and OpenRouter, for $50.56.
- Only the high Astra board loads its unused antennas (`unused_antennas`). The pilots were reviewed for this on 29 December.
- The rules changed after the pilots' boards had been seen: `usb_protection` no longer asks for capacitance, `usb_bulk` is new, `die_pad_vias` asks for 9
  vias and not 16, and `ground_plane` no longer counts connector pads as tracks.
- Since 31 December `usb_protection` also asks for the ESD part to be close to the connector along the tracks and in line with them, and a script
  answers it alone. All five boards were marked again for it. Only Opus's changed, from yes to partial (7.6 mm away), which took its total at that time from 0.782 to 0.780.

- Until 1 January 2027 these totals left the hidden test out, with angle error at 40%. They were 0.780, 0.757, 0.718, 0 (0.717 without the fault)
  and 0.607, in the table's order. The three pilots' brief had those older weights, and didn't mention a hidden test.
- On 2 January 2027 Chris questioned some marks, and these changed. Opus went from 0.756 to 0.769, Sol from 0.609 to 0.643 and the extra high Astra from 0.747 to 0.749.
  - `manual_select`, Opus, no to yes: its DIP switch reaches the control lines through the nRF5340's own pins, and the script had stopped there. Both reviewers judged it.
  - `usb_routing`, Opus from no to yes and the extra high Astra from partial to yes: the reviewers had estimated the impedance by hand, above the limit. The field solution
    gives 92 and 99 ohm, and both reviewers now agree. The rule also allows 15 mm of length difference instead of 2 mm, which changes no board's answer.
  - `wifi_antenna`, Sol, to partial, decided by Chris: the reviewers had said partial and no. Copper reaches 0.15 to 0.3 mm into the edge of the antenna's area.
  - Sol's angle marks went from 0.627 to 0.731. Each patch joins its two feeds on purpose, so that no longer fails the check that copper matches the netlist.
- Sol's board showed a fault in `die_pad_vias`: with vias that share the die pad's pin number, it searched around one of them and counted 1 of 16. It now
  uses the most central of those pads. The other boards' answers are the same.
- Neon's board fails on angle error. Six of its 16 feeds have a straight track across the zigzag that sets their length, so the signal skips the zigzag.
  KiCad's rule check doesn't report that, as both tracks are on one net. At their intended lengths the error would be about 5 degrees.
- A fuller model of Neon's feeds, with the loops that the zigzags leave, gives 8.9 to 10.6 degrees, so it is close to the limit. It also makes two
  antennas more than 10 dB weaker than the best. The score keeps the scorer's own method, which follows the shortest way along a feed.
- Neon's board showed three faults in the scripts, now fixed. The angle scorer didn't know matching parts named RM1, and cut corners across tightly packed
  zigzags. The review lost control lines behind two resistors in a row. The other five boards' angle marks would move by 0.002 or less, and were left.
- Neon's run was through Antigravity CLI and OpenRouter, for $36.46.
- Filled vias have been charged for since 2 January 2027. Neon has 74 vias in small pads, Carbon 9 and Sol 3. Before, they cost $36.32, $35.33 and $43.19 a board. No total
  changed, but without their failures Neon went from 0.387 to 0.338 and Carbon from 0.680 to 0.617.

## Limits

- Nothing has been compared with a measured board.
- Gaps under 0.15 mm in an antenna's own copper aren't resolved. Stubs and loops between the feed pad and switch aren't seen.
- Feed tracks are taken to be 50 ohm. Their length counts, but their width and any coupling between them don't.
- The antenna switches are perfect 50 ohm, with no loss or leakage. The design review checks that unused antennas are loaded.
- There are no reflections from walls, which usually limit accuracy indoors.
- FR4 varies by a few percent, so the whole board may shift by up to 2% in frequency and the best result counts.
- The case is not simulated.

## Running it

Skip the first line if you already have that image: other benchmarks here use it too, and a rebuild may bring newer
system packages.

```powershell
docker build -t bench-agents:local images/agents
docker build -t bench-openems-gpu:local benchmarks/aoa/openems-gpu-image
docker build -t bench-aoa:local benchmarks/aoa/image
```

```powershell
uv run make_variants.py benchmarks/aoa/receiver benchmarks/aoa/tools.csv --force
```

Check the images and scorer without a model. The expected reward is 0:

```powershell
harbor run -c benchmarks/aoa/bench.yaml -a nop
```

All four models (paid, takes hours):

```powershell
harbor run -c benchmarks/aoa/bench.yaml
uv run benchmarks/aoa/scoring/score_job.py jobs/<name>
```

`score_job.py` prices, reviews and totals every board, then lists anything a person has to settle, with what each reviewer
said. Run it again with the answer, or to carry on after a usage limit. Finished reviews are kept, so it asks only for
what is missing:

```powershell
uv run benchmarks/aoa/scoring/score_job.py jobs/<name> --settle <trial>/switch_speed=yes
```

The hidden test is run separately, and leaves its marks in each trial's `hidden.json`. There is no total without it.

Add `--angles <folder>` if the angle error was scored again. `cost.py`, `review_design.py` and `total.py` also work on
their own.

For the viewer's graphs of error and gain against angle, which change no score, run this for each trial and then
`summarise.py`. It takes under a minute, from the simulation that the scorer saved:

```powershell
uv run benchmarks/aoa/scoring/angle_detail.py jobs/<name>/<trial>
```

To show the PCB inside its case in the viewer's 3D tab, give each trial a `pcb-in-case.json` before running `summarise.py`. The model's own case script,
in the transcript, says where the PCB goes. Copy a published board's file, and see [how it works](../../docs/how-it-works.md).

The reviewers are Claude Sonnet 5.6 and, since 31 December 2026, GPT-6.2 Sol. The published boards had GPT-6.3 Astra in Sol's place, whose answers
Sol matched on 36 of 38 items over three boards. They run through their own command line tools and logins, so they use subscriptions and no API
credit. They answer only what `check_design.py` leaves.

To score one board by hand. `SIM_WORKERS` sets how many antennas it simulates at once. The good board took 48 s
with 2 at once on an RTX 4070 and 110 s with 4 at once on a Ryzen 7 5800X, with the same score:

```powershell
docker build -t bench-openems-gpu:local benchmarks/aoa/openems-gpu-image
docker build -t aoa-scorer:local benchmarks/aoa/receiver/tests
docker run --rm --gpus all -v ${PWD}/board:/board aoa-scorer:local /opt/openEMS/venv/bin/python /tests/angle_score.py /board /board/angles.json
```

On a computer with no NVIDIA card, leave out `--gpus all` and add `-e SIM_ENGINE=cpu -e SIM_WORKERS=4`.

openEMS is a development version, fixed to one commit in `benchmarks/aoa/openems-gpu-image`, because v0.37.0 has no GPU engine.

The estimator's own tests need no openEMS:

```powershell
uv run --with numpy --with shapely --with gerbonara --with pytest pytest tests/test_aoa_angles.py
```

```powershell
uv run --with shapely --with gerbonara --with pytest pytest tests/test_aoa_cost.py
```
