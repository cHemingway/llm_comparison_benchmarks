"""Error and gain against angle, for antennas whose answer is known: no openEMS needed.

    uv run --with numpy --with shapely --with gerbonara --with pytest pytest tests/test_aoa_angle_detail.py
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parents[1] / "benchmarks/aoa/scoring"))
import angle_detail  # noqa: E402
import angles  # noqa: E402
from test_aoa_angles import ideal, square  # noqa: E402


def measure(facing="top", change=None):
    places = square(3, 50)
    fields, circuits = ideal(places, facing)
    if change:
        change(fields)
    return angle_detail.detail(fields, circuits, places, list(range(9)), facing, None, 0.0)


def test_error_grows_with_angle_and_gain_stays_flat():
    for facing in ("top", "bottom"):
        found = measure(facing)
        error, gain = found["error"], found["gain"]
        assert error["mean"][0] < 1 and error["mean"][-1] > 2 * error["mean"][0]
        assert all(a <= b <= c <= d for a, b, c, d in zip(error["min"], error["mean"], error["p90"], error["max"]))
        assert np.allclose(gain["min"], 3.0, atol=0.2) and np.allclose(gain["max"], 3.0, atol=0.2)  # 0 dBi in each of two polarisations
        assert np.shape(found["error_map"]) == (len(found["theta"]), len(found["phi"]))


def test_a_blind_side_shows_up_in_its_own_direction():
    def blind(fields):  # nothing is received from the +y half beyond 30 degrees
        for key in ("e_theta", "e_phi"):
            fields[key][:, :, 7:, 1:18] *= 1e-4
    around = np.array(measure(change=blind)["error_map"])[10]
    phi = np.array(angle_detail.PHI)
    assert around[(phi > 20) & (phi < 160)].min() > 5 * around[(phi > 200) & (phi < 340)].max()


def test_the_scorers_own_directions_give_the_same_mean():
    places = square(3, 50)
    fields, circuits = ideal(places)
    scored = angles.score_angles(fields, circuits, places, list(range(9)), "top")["mean_error"]
    found = measure()
    solid = np.sin(np.radians(found["theta"])) * (np.array(found["theta"]) <= angles.VIEW)
    assert abs(np.average(found["error"]["mean"], weights=solid) - scored) < 0.3
