"""Simulate the antennas of a finished board with openEMS, straight from its Gerbers.

One run per antenna: that antenna is driven at its feed pad and the others end in 50 ohm. Together the runs
give the S-matrix between the feed pads and each antenna's far field, which is also how it receives.

Only copper that matters at 2.4 GHz is kept: the antennas' own nets, and any piece wide enough to act as a
ground or a radiator. Tracks and pads are too fine for the mesh and sit on a ground plane anyway; angles.py
adds the feed tracks and matching parts as circuits.
"""

import json
import math
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import split, unary_union

CENTRE, WIDTH = 2.45e9, 0.5e9  # Hz, the pulse
CELL = 2.0  # mm, along the board
FAR_CELL = 8.0  # mm, in the air
AIR = 60.0  # mm, on every side
SMALL_HOLE = 1.0  # mm, holes in planes narrower than this are filled
NARROW = 1.0  # mm, copper of other nets narrower than this is left out
THETA = np.arange(0, 91, 5.0)  # degrees from the side the antennas face
PHI = np.arange(0, 360, 10.0)
PROBE_HOLE = 20.0  # mm2, the biggest clearance in a plane that counts as the way through for a feed hole


def layer_heights(stackup: list[dict]) -> tuple[dict[str, float], list[tuple[float, float, float, float]]]:
    """Height of each copper layer, and (bottom, top, er, tan d) of each dielectric. The top copper is at 0."""
    z, heights, dielectrics = 0.0, {}, []
    for item in stackup:
        if "copper" in item:
            heights[item["copper"]] = z
        else:
            dielectrics.append((z - item["mm"], z, item["er"], item["tan_d"]))
            z -= item["mm"]
    return heights, dielectrics


def rename_layers(board, stackup: list[dict]) -> None:
    """Call the board's copper layers what the stackup does, matching them in order from the top."""
    def depth(name: str) -> int:
        return {"top": 0, "bottom": 1000}.get(name) if name in ("top", "bottom") else int(name[5:])

    names = [item["copper"] for item in stackup if "copper" in item]
    found = sorted(board.copper, key=depth)
    if len(names) != len(found):
        raise ValueError(f"the stackup has {len(names)} copper layers but the Gerbers have {len(found)}")
    new = dict(zip(found, names))
    board.copper = {new[k]: v for k, v in board.copper.items()}
    board.nodes = [(new[k], p) for k, p in board.nodes]


def without_holes(polygon: Polygon) -> list[Polygon]:
    """The same area as pieces with no holes, as openEMS polygons can't have any."""
    if not polygon.interiors:
        return [polygon]
    x = polygon.interiors[0].centroid.x
    _, low, _, high = polygon.bounds
    pieces = split(polygon, LineString([(x, low - 1), (x, high + 1)])).geoms
    return [p for piece in pieces for p in without_holes(piece)]


def on_hole(board, x: float, y: float) -> bool:
    """Whether a feed pad is a plated hole, so that the hole itself feeds the antenna."""
    return any((x - a) ** 2 + (y - b) ** 2 < 0.1 ** 2 for a, b, _ in board.holes)


def probe_layers(board, group: int, x: float, y: float, heights: dict[str, float]) -> tuple | None:
    """For an antenna fed by a plated hole: the layer it is on, the plane that the hole passes through, and whether
    the two are joined elsewhere, as in a grounded patch.

    The antenna is the net's biggest piece of copper at the hole. The plane is the nearest layer with copper
    around the hole. None if there is no such plane, for example because the hole is shorted to it.
    """
    here = [i for i in board.tree.query(Point(x, y), predicate="intersects") if board.group[i] == group]
    layer = board.nodes[max(here, key=lambda i: board.nodes[i][1].area)][0]
    for reference in sorted((k for k in heights if k != layer), key=lambda k: abs(heights[k] - heights[layer])):
        for (name, polygon), other in zip(board.nodes, board.group):
            if name == reference and polygon.area > 25 and any(
                    Polygon(h).contains(Point(x, y)) and Polygon(h).area < PROBE_HOLE for h in polygon.interiors):
                return layer, reference, other == group
    return None


def kept_copper(board, antenna_groups: set[int], probes: list[tuple] = ()) -> dict[str, list[Polygon]]:
    """Simplified copper of each layer. probes are (group, x, y, antenna layer, plane layer, grounded) of antennas
    fed by a plated hole. Their port stands in for the hole, so the plane is closed around it and the net's copper on
    other layers, which is feed track, is left out."""
    kept = {}
    probe_layer = {group: layer for group, _, _, layer, _, grounded in probes if not grounded}
    for layer in board.copper:
        antenna, other = [], []
        for (name, polygon), group in zip(board.nodes, board.group):
            if name != layer:
                continue
            if group in antenna_groups:
                if probe_layer.get(group, layer) != layer:
                    continue
                antenna.append(polygon)
            else:
                other.append(polygon.buffer(-NARROW / 2).buffer(NARROW / 2, join_style="mitre"))
        filled = []
        for shape in other:
            for p in getattr(shape, "geoms", [shape]):
                if p.is_empty:
                    continue
                holes = [h for h in p.interiors if not Polygon(h).buffer(-SMALL_HOLE / 2).is_empty]
                filled.append(Polygon(p.exterior, holes))
        # A clearance smaller than this would close up on the mesh and short the antenna's via.
        clearance = unary_union([a.buffer(0.3) for a in antenna] + [
            Point(x, y).buffer(0.6) for x, y, _ in board.holes
            if any(a.intersects(Point(x, y)) for a in antenna)]) if antenna else Polygon()
        ground = unary_union(filled).difference(clearance) if filled else Polygon()
        ground = unary_union([ground, *(Point(x, y).buffer(math.sqrt(PROBE_HOLE / math.pi))
                                        for _, x, y, _, plane, _ in probes if plane == layer)])
        shapes = [*antenna, ground]
        kept[layer] = [piece for s in shapes for p in getattr(s, "geoms", [s])
                       if p.geom_type == "Polygon" and p.area > 0.05
                       for piece in without_holes(p.simplify(0.02))]
    return kept


def mesh_lines(antennas: list[Polygon], ports: list, vias: list, bounds) -> tuple[list, list]:
    """Mesh lines that matter: at ports and antenna vias, a millimetre either side of a via so that its
    clearance in a plane is open, and a third inside and two thirds outside each long straight edge."""
    third = CELL * 0.32
    edges = ([], [])
    for polygon in antennas:
        coords = list(polygon.exterior.coords)
        middle = polygon.centroid
        for (x1, y1), (x2, y2) in zip(coords, coords[1:]):
            for axis, (a1, a2, b1, b2, c) in enumerate(((x1, x2, y1, y2, middle.x), (y1, y2, x1, x2, middle.y))):
                if abs(a1 - a2) < 0.01 and abs(b1 - b2) > 5:
                    inwards = 1 if c > a1 else -1
                    edges[axis].extend([a1 + inwards * third, a1 - 2 * inwards * third])
    result = []
    for axis in (0, 1):
        lines = []
        # In order of importance. A point too close to a line already there is moved onto it by snap().
        for points, apart in (([p[axis] for p in [*ports, *vias]], 0.2), ([bounds[axis], bounds[axis + 2]], 0.2),
                              ([v[axis] + d for v in vias for d in (-1, 1)], 0.45), (sorted(set(edges[axis])), 0.3)):
            for point in points:
                if all(abs(point - other) >= apart for other in lines):
                    lines.append(point)
        result.append(sorted(lines))
    return tuple(result)


def snap(value: float, lines: list[float]) -> float:
    return min(lines, key=lambda line: abs(line - value))


def simulate(job: dict) -> dict:
    """One run, in this process: drive one feed and return what every port and the far field did."""
    from CSXCAD import ContinuousStructure
    from CSXCAD.SmoothMeshLines import SmoothMeshLines
    from openEMS import openEMS
    from openEMS.physical_constants import EPS0, Z0

    frequencies = np.array(job["frequencies"])
    fdtd = openEMS(NrTS=200000, EndCriteria=1e-4)
    fdtd.SetGaussExcite(CENTRE, WIDTH)
    fdtd.SetBoundaryCond(["MUR"] * 6)
    csx = ContinuousStructure()
    fdtd.SetCSX(csx)
    grid = csx.GetGrid()
    grid.SetDeltaUnit(1e-3)
    x0, y0, x1, y1 = job["bounds"]
    for i, (low, high, er, tan_d) in enumerate(job["dielectrics"]):
        material = csx.AddMaterial(f"d{i}", epsilon=er, kappa=2 * np.pi * CENTRE * EPS0 * er * tan_d)
        material.AddBox([x0, y0, low], [x1, y1, high])
    metal = csx.AddMetal("copper")
    for z, coords in job["polygons"]:
        metal.AddPolygon(np.array(coords).T, "z", z, priority=10)
    for x, y, low, high in job["vias"]:
        metal.AddBox([x, y, low], [x, y, high], priority=10)
    ports = []
    for i, (x, y, z_ground, z_feed) in enumerate(job["ports"]):
        # A port with no width sits on one mesh line, so the mesh needn't be finer around it.
        ports.append(fdtd.AddLumpedPort(i + 1, 50, [x, y, z_ground], [x, y, z_feed], "z",
                                        1.0 if i == job["driven"] else 0, priority=5))
    for axis, lines, low, high in (("x", job["mesh_x"], x0, x1), ("y", job["mesh_y"], y0, y1)):
        inner = SmoothMeshLines(np.array(lines), CELL, 1.5)
        grid.SetLines(axis, SmoothMeshLines(np.r_[low - AIR, inner, high + AIR], FAR_CELL, 1.5))
    z = SmoothMeshLines(np.array(job["mesh_z"]), 0.6, 2.0)
    grid.SetLines("z", SmoothMeshLines(np.r_[z[0] - AIR, z, z[-1] + AIR], FAR_CELL, 1.6))

    theta = THETA if job["facing"] == "top" else 180 - THETA
    far = fdtd.CreateNF2FFBox(frequency=list(frequencies))  # far less to write than every time step
    with tempfile.TemporaryDirectory() as folder:
        fdtd.Run(folder, cleanup=False, numThreads=1, verbose=0)
        for port in ports:
            port.CalcPort(folder, frequencies)
        field = far.CalcNF2FF(folder, frequencies, theta, PHI, center=[0, 0, 0])
    a = ports[job["driven"]].uf_inc
    power = 0.5 * np.real(a * np.conj(ports[job["driven"]].if_inc))
    # Scaled so that |E|^2 is realised gain, with the driven wave at zero phase.
    scale = np.sqrt(4 * np.pi / (2 * Z0 * power)) * np.exp(-1j * np.angle(a))
    e_theta = np.array([field.E_theta[i] * scale[i] for i in range(len(frequencies))])
    e_phi = np.array([field.E_phi[i] * scale[i] for i in range(len(frequencies))])
    return {"s": np.array([p.uf_ref / a for p in ports]), "e_theta": e_theta, "e_phi": e_phi}


def simulate_board(board, stackup: list[dict], feeds: list[dict], frequencies, facing: str = "top",
                   workers: int = 4) -> dict:
    """S-matrix [f, to, from] and fields [f, antenna, theta, phi] for feeds {x, y, side}, in the Gerbers' axes."""
    rename_layers(board, stackup)
    heights, dielectrics = layer_heights(stackup)
    groups = [board.group_at(f["x"], f["y"], f["side"]) for f in feeds]
    if None in groups:
        raise ValueError(f"no copper under the feed pad of antenna {groups.index(None) + 1}")
    x0, y0, x1, y1 = board.outline.bounds
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    probes = {i: (group, f["x"], f["y"], *found) for i, (f, group) in enumerate(zip(feeds, groups))
              if on_hole(board, f["x"], f["y"]) and (found := probe_layers(board, group, f["x"], f["y"], heights))}
    copper = kept_copper(board, set(groups), list(probes.values()))
    ports, port_points = [], []
    order = sorted(heights, key=heights.get)
    for i, (f, group) in enumerate(zip(feeds, groups)):
        if i in probes:
            layer, reference = probes[i][3:5]
            ports.append((f["x"] - cx, f["y"] - cy, heights[reference], heights[layer]))
            port_points.append((f["x"] - cx, f["y"] - cy))
            continue
        layer = {"through": "bottom"}.get(f["side"], f["side"])
        # The port goes to the nearest other layer with a plane under the pad. An antenna may be joined to
        # that plane elsewhere: some kinds are grounded, and a short should cost score, not stop the run.
        options = sorted((k for k in order if k != layer), key=lambda k: abs(heights[k] - heights[layer]))
        for reference in options:
            under = [n for n in board.tree.query(Point(f["x"], f["y"]), predicate="intersects")
                     if board.nodes[n][0] == reference and board.nodes[n][1].area > 25]
            if under:
                break
        else:
            raise ValueError(f"no ground under the feed pad at {f['x']:.1f}, {f['y']:.1f}")
        ports.append((f["x"] - cx, f["y"] - cy, heights[reference], heights[layer]))
        port_points.append((f["x"] - cx, f["y"] - cy))
    polygons = [(heights[layer], [(x - cx, y - cy) for x, y in p.exterior.coords[:-1]])
                for layer, items in copper.items() for p in items]
    # Vias of the antennas and of what is left of the ground. Ground vias only matter every few millimetres.
    antenna_set, vias, taken = set(groups), [], []
    probe_layer = {group: layer for group, _, _, layer, _, grounded in probes.values() if not grounded}
    for x, y, _ in board.holes:
        touching = [i for i in board.tree.query(Point(x, y).buffer(0.01), predicate="intersects")]
        layers = [heights[board.nodes[i][0]] for i in touching]
        if len(layers) < 2:
            continue
        antenna = board.group[touching[0]] in antenna_set
        if board.group[touching[0]] in probe_layer or any(math.dist((x, y), p[1:3]) < 0.1 for p in probes.values()):
            continue  # the port is the hole, and any others lead to copper that is left out
        if not antenna and any((x - a) ** 2 + (y - b) ** 2 < 25 for a, b in taken):
            continue
        if not antenna:
            taken.append((x, y))
        vias.append((x - cx, y - cy, min(layers), max(layers), antenna))
    shifted = [affinity.translate(p, -cx, -cy) for (layer, p), g in zip(board.nodes, board.group)
               if g in antenna_set and probe_layer.get(g, layer) == layer]
    bounds = (x0 - cx, y0 - cy, x1 - cx, y1 - cy)
    mesh_x, mesh_y = mesh_lines(shifted, port_points, [v for v in vias if v[4]], bounds)
    ports = [(snap(x, mesh_x), snap(y, mesh_y), low, high) for x, y, low, high in ports]
    vias = [(snap(x, mesh_x), snap(y, mesh_y), *rest) if rest[2] else (x, y, *rest) for x, y, *rest in vias]
    job = {"facing": facing, "bounds": bounds, "dielectrics": dielectrics, "polygons": polygons,
           "vias": [v[:4] for v in vias], "ports": ports, "mesh_x": mesh_x, "mesh_y": mesh_y,
           "mesh_z": sorted({0.0, *heights.values(), *(d[0] for d in dielectrics)}),
           "frequencies": list(map(float, frequencies))}

    def run(driven: int) -> dict:
        with tempfile.TemporaryDirectory() as folder:
            source, target = Path(folder) / "job.json", Path(folder) / "result.npz"
            source.write_text(json.dumps(job | {"driven": driven}))
            done = subprocess.run([sys.executable, __file__, str(source), str(target)],
                                  capture_output=True, text=True)
            if not target.is_file():
                raise RuntimeError(f"openEMS failed for antenna {driven + 1}: {done.stderr[-500:]}")
            return dict(np.load(target))

    with ThreadPoolExecutor(workers) as pool:
        results = list(pool.map(run, range(len(feeds))))
    return {"frequencies": np.array(frequencies), "centre": np.array([cx, cy]),
            "s": np.stack([r["s"].T for r in results], axis=2),
            "e_theta": np.stack([r["e_theta"] for r in results], axis=1),
            "e_phi": np.stack([r["e_phi"] for r in results], axis=1)}


if __name__ == "__main__":
    np.savez(sys.argv[2], **simulate(json.loads(Path(sys.argv[1]).read_text())))
