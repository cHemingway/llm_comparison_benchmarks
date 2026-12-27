"""The angle estimator against antennas whose answer is known: no openEMS needed.

    uv run --with numpy --with shapely --with gerbonara --with pytest pytest tests/test_aoa_angles.py
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parents[1] / "aoa/receiver/tests"))
import angles  # noqa: E402
import em  # noqa: E402

F = angles.FREQUENCIES


def ideal(places: np.ndarray, facing: str = "top") -> tuple[dict, np.ndarray]:
    """Isotropic, circularly polarised, uncoupled antennas, and feeds that are straight through."""
    theta = np.radians(em.THETA if facing == "top" else 180 - em.THETA)
    grid = angles.unit(*np.meshgrid(theta, np.radians(em.PHI), indexing="ij"))
    k = 2 * np.pi * F / (angles.C * 1e9)
    phase = np.exp(1j * np.einsum("f,tpx,ax->fatp", k, grid[..., :2], places))
    n = len(places)
    fields = {"frequencies": F, "s": np.zeros((len(F), n, n), complex), "e_theta": phase, "e_phi": 1j * phase}
    return fields, np.tile(np.eye(2, dtype=complex), (n, len(F), 1, 1))


def square(n: int, spacing: float) -> np.ndarray:
    x = (np.arange(n) - (n - 1) / 2) * spacing
    return np.array([(a, b) for b in x for a in x])


def error(places, facing="top", order=None, change=None):
    fields, circuits = ideal(places, facing)
    if change:
        change(fields, circuits)
    return angles.score_angles(fields, circuits, places, order or list(range(len(places))), facing)["mean_error"]


def test_ideal_array_is_accurate_on_either_side():
    assert error(square(3, 50)) < 1.5
    assert error(square(3, 50), "bottom") < 1.5


def test_wide_spacing_is_ambiguous():
    assert error(square(2, 100)) > 10


def test_swapped_antennas_are_caught():
    def swap(fields, circuits):
        for key in ("e_theta", "e_phi"):
            fields[key][:, [0, 2]] = fields[key][:, [2, 0]]
    assert error(square(3, 50), change=swap) > 8


def test_longer_feed_costs_accuracy():
    def longer(fields, circuits):
        circuits[4] = angles.line(10, 50, 3.3, F)
        circuits[8] = angles.line(10, 50, 3.3, F)
    assert error(square(3, 50), change=longer) > 2 * error(square(3, 50))


def test_groups_may_differ_in_phase():
    fields, circuits = ideal(square(4, 40))
    groups = ["x" if n % 4 < 2 else "y" for n in range(16)]
    circuits[[n for n in range(16) if n % 4 < 2]] = angles.line(15, 50, 3.3, F)
    places = square(4, 40)
    assert angles.score_angles(fields, circuits, places, list(range(16)), "top", groups)["mean_error"] < 2
    assert angles.score_angles(fields, circuits, places, list(range(16)), "top")["mean_error"] > 5


def test_equal_feeds_cost_nothing():
    def same(fields, circuits):
        circuits[:] = angles.line(40, 50, 3.3, F)
    assert error(square(3, 50), change=same) < 1.5


def test_dead_antenna_is_reported():
    fields, circuits = ideal(square(3, 50))
    for key in ("e_theta", "e_phi"):
        fields[key][:, 4] *= 0.01
    assert angles.score_angles(fields, circuits, square(3, 50), list(range(9)), "top")["dead_antennas"] == [4]


def test_values():
    for text, number in (("1.5pF", 1.5e-12), ("0R", 0), ("3n9", 3.9e-9), ("100nF", 1e-7), ("33", 33), ("4k7", 4700)):
        assert np.isclose(angles.value(text), number)
