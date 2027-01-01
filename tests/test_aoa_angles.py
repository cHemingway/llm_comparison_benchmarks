"""The angle estimator against antennas whose answer is known: no openEMS needed.

    uv run --with numpy --with shapely --with gerbonara --with pytest pytest tests/test_aoa_angles.py
"""

import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from shapely.strtree import STRtree

sys.path.insert(0, str(Path(__file__).parents[1] / "benchmarks/aoa/receiver/tests"))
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


@pytest.mark.parametrize("weak", [0.0, 0.01, 0.03, 0.1])
def test_reference_antenna_that_hears_nothing_costs_little(weak):
    # Its samples come first in every packet, and are the best clue to the frequency offset. Without them the switching
    # order has to help: antennas taken row by row would look the same at a wrong offset as a tag somewhere else.
    order = [0, 1, 2, 5, 8, 7, 6, 3, 4]
    fields, circuits = ideal(square(3, 50))
    for key in ("e_theta", "e_phi"):
        fields[key][:, 0] *= weak
    waves = angles.received(fields, circuits, square(3, 50), angles.directions(150, 60), "top")[7]
    truth = np.repeat(angles.directions(150, 60), angles.POLARISATIONS, axis=0)
    found = angles.estimate(waves.reshape(-1, 9), order, square(3, 50), [0] * 9, F[7], "top",
                            np.random.default_rng(1))
    assert np.degrees(np.arccos(np.clip(np.sum(found * truth, axis=1), -1, 1))).max() < 5


def test_values():
    for text, number in (("1.5pF", 1.5e-12), ("0R", 0), ("3n9", 3.9e-9), ("100nF", 1e-7), ("33", 33), ("4k7", 4700)):
        assert np.isclose(angles.value(text), number)


@pytest.mark.parametrize("name", ["R1", "RM1"])
def test_a_matching_part_may_be_named_for_its_network(monkeypatch, name):
    monkeypatch.setattr(angles, "tracks", lambda *_: np.tile(np.eye(2, dtype=complex), (len(F), 1, 1)))
    pads = [{"ref": r, "pin": p, "net": n, "side": "top"} for r, p, n in (
        ("AE1", "1", "ANT"), (name, "1", "ANT"), (name, "2", "RF"), ("U1", "5", "RF"))]
    circuit = angles.feed_circuit(None, [], pads, {name: "10R"}, ("AE1", "1"), ("U1", "5"), F)
    assert np.allclose(circuit[:, 0, 1].real, 10.02)


def test_a_feed_is_followed_round_its_meanders():
    """0.16 mm tracks with 0.14 mm between them: going straight across would be 3 mm."""
    points = [(0.3 * (n // 2), 5.0 * (((n + 1) // 2) % 2)) for n in range(22)]
    track = LineString(points).buffer(0.08, cap_style="flat", join_style="mitre")
    board = SimpleNamespace(nodes=[("bottom", track)], group=[0], holes=[])
    ends = [{"x": x, "y": y, "side": "bottom"} for x, y in (points[0], points[-1])]
    found = sum(angles.track_length(board, 0, *ends).values())
    assert found == pytest.approx(LineString(points).length, rel=0.05)


def test_part_missing_from_the_bom_is_not_fitted(monkeypatch):
    monkeypatch.setattr(angles, "tracks", lambda *_: np.tile(np.eye(2, dtype=complex), (len(F), 1, 1)))
    pads = [{"ref": r, "pin": p, "net": n, "side": "top"} for r, p, n in (
        ("AE1", "1", "ANT"), ("C1", "1", "ANT"), ("C1", "2", "RF"), ("U1", "5", "RF"),
        ("C9", "1", "ANT"), ("C9", "2", "GND"))]
    route = [None, [], pads]
    fitted = angles.feed_circuit(*route, {"C1": "22p", "C9": "1p"}, ("AE1", "1"), ("U1", "5"), F)
    open_ = angles.feed_circuit(*route, {"C1": "22p"}, ("AE1", "1"), ("U1", "5"), F)
    assert np.allclose(open_[:, 1, 0], 0) and np.all(np.abs(fitted[:, 1, 0]) > 0.01)


def test_fine_lines_only_where_the_antenna_is_fine():
    strip, ground = box(0, 0, 40, 1.5), box(0, 1.8, 40, 5)
    along, across = em.fine_lines([strip], [strip, ground])
    assert not along and any(abs(y - 1.65) < 0.01 for y, _ in across)  # one in the middle of the gap
    assert em.fine_lines([box(0, 0, 40, 30)], [box(0, 0, 40, 30), box(0, 40, 40, 50)]) == ([], [])


def test_edge_tilted_by_simplifying_still_gets_mesh_lines():
    exact, tilted = box(0, 0, 30, 29), Polygon([(0, 0), (30, 0.0112), (30, 29.0112), (0, 29)])
    wide = (-50, -50, 80, 80)
    for want, got in zip(em.mesh_lines([exact], [], [], wide), em.mesh_lines([tilted], [], [], wide)):
        assert np.allclose(want, got, atol=0.02)
    assert em.fine_lines([Polygon([(0, 0), (40, 0.0112), (40, 1.5), (0, 1.5)])],
                         [box(0, 0.0112, 40, 1.5), box(0, -5, 40, -0.3)])[1]


def test_grounded_antenna_stops_at_its_ground():
    # A strip whose far end goes through a hole to the plane, where it meets the board's other ground.
    nodes = [("top", box(0, 0, 30, 1.5)), ("bottom", box(-5, -5, 60, 20)), ("top", box(40, 0, 50, 10))]
    board = SimpleNamespace(nodes=nodes, group=[0, 0, 0], holes=[(29, 0.7, 0.3), (45, 5, 0.3)],
                            tree=STRtree([p for _, p in nodes]))
    assert em.own_pieces(board, [{"x": 1, "y": 0.7, "side": "top"}], [0], [1]) == {0}


def test_mesh_keeps_a_gap_open():
    pytest.importorskip("CSXCAD")
    strip, ground = box(0, 0, 40, 1.5), box(0, 1.8, 40, 10)
    lines = [0.0, 40.0], [0.0, 1.4, 10.0]
    assert em.open_gaps([strip], [strip, ground], lines)
    assert any(1.5 < y < 1.8 for y in em.full_mesh(lines[1], em.CELL))


def test_hole_feeds_the_patch_through_the_plane():
    plane = box(0, 0, 50, 50).difference(Point(20, 20).buffer(0.6))
    nodes = [("top", box(19.8, 19.8, 30, 20.2)), ("inner1", plane), ("bottom", box(10, 10, 40, 40))]
    board = SimpleNamespace(nodes=nodes, group=[0, 1, 0], holes=[(20, 20, 0.3)], tree=STRtree([p for _, p in nodes]),
                            copper={"top": 0, "inner1": 0, "bottom": 0})
    assert em.on_hole(board, 20, 20) and not em.on_hole(board, 25, 20)
    layers = em.probe_layers(board, 0, 20, 20, {"top": 0, "inner1": -0.2, "bottom": -1.5})
    assert layers == ("bottom", "inner1", 1)
    copper = em.kept_copper(board, {0, 2}, [(0, 20, 20, *layers)])
    # The port takes the place of the hole: no track above, and no clearance left in the plane.
    assert not copper["top"] and unary_union(copper["inner1"]).contains(Point(20, 20))
