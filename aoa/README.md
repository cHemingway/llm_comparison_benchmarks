# Bluetooth angle-of-arrival receiver benchmark (in preparation)

Each model designs a complete Bluetooth angle-of-arrival receiver around the nRF5340: antenna array, RF switches,
ESP32-C3 WiFi, USB-C, and a case. Firmware is out of scope. The brief is
[receiver/instruction.md](receiver/instruction.md). No model has run it yet.

## Scoring

| Part | Weight | How | State |
| --- | --- | --- | --- |
| Angle error | 50% | openEMS simulation of the Gerbers, then one fixed estimator | working prototype |
| Design review | 30% | checklists from Nordic's and Espressif's guides, reviewers from at least two vendors | checklists in [pull request 2](https://github.com/cHemingway/llm_comparison_benchmarks/pull/2) |
| Unit cost at 5 off | 20% | `cost.py`: one price list for every board, full marks at $25 and none at $40 | working |

`receiver/tests/score.py` also runs basic pass or fail checks. Its reward is the angle marks times the share of
checks passed. Any dead antenna halves the marks. The rules and marks must be fixed before the first run.

### How the angle error is found

1. `copper.py` reads the copper from the Gerbers, as in the circuit design benchmark.
2. `em.py` simulates each antenna in turn, driven at the feed pad named in `array.json`, with the others ending in
   50 ohm. This gives the coupling between antennas and each one's pattern on the finished board.
3. `angles.py` adds each feed's matching parts and track lengths as a circuit, makes the noisy IQ samples an nRF5340
   would record from 150 directions up to 60 degrees off straight ahead, four tag polarisations and three channels,
   and runs the estimator. The estimator only knows the antenna positions and order.

The score is the mean error, counting any error above 30 degrees as 30. A mean of 2 degrees earns full marks, 5 earns
0.7 and 15 or more earns none.

### Test boards

`fixtures/make_boards.py` makes 3 x 3 arrays with one known fault each, to show that the scorer tells good from bad.

| Board | Mean error, degrees | Dead antennas | Marks |
| --- | --- | --- | --- |
| Middle antenna shorted to ground | 4.9 | 1 | 0.36 |
| Circularly polarised patches, 50 mm apart | 4.9 | 0 | 0.71 |
| Three feeds 5 to 9 mm too long | 6.1 | 0 | 0.62 |
| Linearly polarised patches, all the same way round | 7.7 | 0 | 0.51 |
| Linear patches, every other one turned by 90 degrees, in two groups | 9.4 | 0 | 0.39 |
| Patches 9.5% too large | 10.5 | 0 | 0.32 |
| Two antennas declared in each other's place | 15.1 | 0 | 0.00 |
| 2 x 2 antennas, 100 mm apart | 19.2 | 0 | 0.00 |
| Ground plane missing under two thirds of the board | 22.2 | 6 | 0.00 |

The shorted antenna shows why angle error isn't enough: the other eight still find the direction. So an antenna more
than 10 dB weaker than the array's best one counts as dead, and any dead antenna halves the marks. The boards with
unequal feeds and swapped antennas reuse the good board's simulation, as only their feeds or `array.json` differ.
One board takes 2 to 4 minutes on 4 cores.

### Earlier receivers

Two boards from [llm-ble-aoa-locator](https://github.com/cHemingway/llm-ble-aoa-locator) were converted to the brief's
format by hand. They were designed to a different brief, so this tests the scorer and doesn't compare the models.

| Board | This scorer | The board's own published simulation, through the same estimator | Time on 4 cores |
| --- | --- | --- | --- |
| astra6.3 | 7.3 | 7.4 | 2 minutes |
| opus5.5 | 24.2, with 5 of 8 antennas dead | 6.8 | 31 minutes |

The opus5.5 board matches its patches with a stub and coplanar lines that have 0.3 mm gaps. The mesh puts fine lines
across such gaps only. For one antenna the result settled as the mesh got finer: cells of 2, 1.4 and 1 mm put the best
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
- **Assembly:** JLCPCB's published fees. With parts on one side it is priced as Economic, and with parts on both sides
  as Standard, which costs about $17 a board more in fixed fees. Each different extended part adds $0.61 a board.
- **Parts:** LCSC prices at the quantity needed for 5 boards. A new part is looked up once and kept in `prices.json`.
  Only the parts used are counted, not minimum order quantities.

A part that LCSC doesn't sell has to be priced by hand before the board gets cost marks. Whether a part is basic or
extended comes from a copy of JLCPCB's stock list. If that can't be read the part counts as extended, and is listed
under `library_unknown` in `cost.json`.

## Limits

- Nothing has been compared with a measured board.
- Gaps under 0.15 mm in an antenna's own copper aren't resolved. Stubs between the feed pad and switch aren't seen.
- Feed tracks are taken to be 50 ohm. Their length counts, but their width and any coupling between them don't.
- The antenna switches are perfect 50 ohm, with no loss or leakage.
- There are no reflections from walls, which usually limit accuracy indoors.
- FR4 varies by a few percent, so the whole board may shift by up to 2% in frequency and the best result counts.
- The case is not simulated.

## Running it

Skip the first line if you already have that image: other benchmarks here use it too, and a rebuild may bring newer
system packages.

```powershell
docker build -t bench-agents:local agents-image
docker build -t bench-openems:local aoa/openems-image
docker build -t bench-aoa:local aoa/image
```

```powershell
uv run make_variants.py aoa/receiver aoa/tools.csv --force
```

Check the images and scorer without a model. The expected reward is 0:

```powershell
harbor run -c aoa/bench.yaml -a nop
```

All three models (paid, takes hours):

```powershell
harbor run -c aoa/bench.yaml
uv run aoa/cost.py jobs/<name>
```

To score one board by hand. It simulates 4 antennas at once unless `SIM_WORKERS` says otherwise. On a Ryzen 7 5800X, 9 at
once was slower than 4 (269 s against 202 s):

```powershell
docker build -t bench-openems:local aoa/openems-image
docker build -t aoa-scorer:local aoa/receiver/tests
docker run --rm -v ${PWD}/board:/board aoa-scorer:local /opt/openEMS/venv/bin/python /tests/angle_score.py /board /board/angles.json
```

On trial: `aoa/openems-gpu-image` builds an unreleased openEMS with a GPU engine as `bench-openems-gpu:local`. `SIM_ENGINE=gpu` picks that engine and `SIM_ENGINE=cpu` the new CPU one. `SIM_EXACT=1` stops at the same time step whatever the speed of the machine. v0.37.0 ignores engine names it doesn't know. `aoa/fixtures/convert_locator.py` turns the two boards of llm-ble-aoa-locator into scorer input.

The estimator's own tests need no openEMS:

```powershell
uv run --with numpy --with shapely --with gerbonara --with pytest pytest tests/test_aoa_angles.py
```

```powershell
uv run --with shapely --with gerbonara --with pytest pytest tests/test_aoa_cost.py
```
