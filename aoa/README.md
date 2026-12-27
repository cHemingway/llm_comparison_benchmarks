# Bluetooth angle-of-arrival receiver benchmark (in preparation)

Each model designs a complete Bluetooth angle-of-arrival receiver around the nRF5340: antenna array, RF switches,
ESP32-C3 WiFi, USB-C, and a case. Firmware is out of scope. The brief is
[receiver/instruction.md](receiver/instruction.md). No model has run it yet.

## Scoring

| Part | Weight | How | State |
| --- | --- | --- | --- |
| Angle error | 50% | openEMS simulation of the Gerbers, then one fixed estimator | working prototype |
| Design review | 30% | checklists from Nordic's and Espressif's guides, reviewers from at least two vendors | to do |
| Unit cost at 5 off | 20% | one frozen price list, full marks at $25 and none at $40 | to do |

`receiver/tests/score.py` also runs basic pass or fail checks. Its reward is the angle marks times the share of
checks passed. The rules and marks must be fixed before the first run.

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

RESULTS

## Limits

- Nothing has been compared with a measured board.
- Feed tracks are taken to be 50 ohm. Their length counts, but their width and any coupling between them don't.
- The antenna switches are perfect 50 ohm, with no loss or leakage.
- There are no reflections from walls, which usually limit accuracy indoors.
- FR4 varies by a few percent, so the whole board may shift by up to 2% in frequency and the best result counts.
- The case is not simulated.

## Running it

```powershell
docker build -t bench-agents:local agents-image
docker build -t bench-openems:local aoa/openems-image
docker build -t bench-aoa:local aoa/image
```

To score one board by hand:

```powershell
docker build -t aoa-scorer:local aoa/receiver/tests
docker run --rm -v ${PWD}/board:/board aoa-scorer:local /opt/openEMS/venv/bin/python /tests/angle_score.py /board /board/angles.json
```

The estimator's own tests need no openEMS:

```powershell
uv run --with numpy --with shapely --with gerbonara --with pytest pytest tests/test_aoa_angles.py
```
