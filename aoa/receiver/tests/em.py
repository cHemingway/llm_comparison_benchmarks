"""Simulate the antennas of a finished board with openEMS, straight from its Gerbers.

One run per antenna: that antenna is driven at its feed pad and the others end in 50 ohm. Together the runs
give the S-matrix between the feed pads and each antenna's far field, which is also how it receives.

Only copper that matters at 2.4 GHz is kept: the antennas' own nets, and any piece wide enough to act as a
ground or a radiator. Other tracks and pads sit on a ground plane anyway; angles.py adds the feed tracks and
matching parts as circuits.

The mesh is coarse, with fine lines only across the antennas' own narrow tracks and the gaps beside them.
"""

import json
import math
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import shapely
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import split, unary_union
from shapely.strtree import STRtree

CENTRE, WIDTH = 2.45e9, 0.9e9  # Hz, the pulse
CELL = 1.0  # mm, along the board: at 2.0 a resonance can be 50 MHz low and the mean error 1.2 degrees high
GAP_CELL = 0.75  # cell size across a narrow gap, as a part of its width: puts one line in its middle
WIDTH_CELL = 0.5  # the same across a narrow track
LONG = 10.0  # mm, tracks shorter than this get no fine lines of their own
FINEST = 0.1  # mm, the smallest cell along the board
LEAST_GAP = 0.15  # mm, gaps beside an antenna narrower than this are widened to it
FAR_CELL = 8.0  # mm, in the air
AIR = 60.0  # mm, on every side
SMALL_HOLE = 1.0  # mm, holes in planes narrower than this are filled
NARROW = 1.0  # mm, copper of other nets narrower than this is left out
STRAIGHT = 0.05  # mm, an edge that leans less than this counts as parallel to an axis: simplify() can tilt one by 0.04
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
    """For an antenna fed by a plated hole: the layer it is on, the plane that the hole passes through, and the
    index of that piece of plane.

    The antenna is the net's biggest piece of copper at the hole. The plane is the nearest layer with copper
    around the hole. None if there is no such plane, for example because the hole is shorted to it.
    """
    here = [i for i in board.tree.query(Point(x, y), predicate="intersects") if board.group[i] == group]
    layer = board.nodes[max(here, key=lambda i: board.nodes[i][1].area)][0]
    for reference in sorted((k for k in heights if k != layer), key=lambda k: abs(heights[k] - heights[layer])):
        for i, (name, polygon) in enumerate(board.nodes):
            if name == reference and polygon.area > 25 and any(
                    Polygon(h).contains(Point(x, y)) and Polygon(h).area < PROBE_HOLE for h in polygon.interiors):
                return layer, reference, i
    return None


def track_free(board, probes) -> dict[int, str]:
    """The only layer to keep of each net whose antenna is fed by a hole and not grounded."""
    return {group: layer for group, _, _, layer, _, plane in probes if board.group[plane] != group}


def own_pieces(board, feeds: list[dict], groups: list[int], planes: list[int | None]) -> set[int]:
    """Indices of the pieces of copper that are antennas, given the piece that is the ground under each feed.

    That is everything connected to the feed. If the antenna is joined to its ground somewhere, it is everything
    that the feed reaches without going through the ground.
    """
    own = set()
    for f, group, plane in zip(feeds, groups, planes):
        if board.group[plane] != group:
            own.update(i for i, g in enumerate(board.group) if g == group)
            continue
        sides = {f["side"]} & {"top", "bottom"} or {"top", "bottom"}
        found = {i for i in board.tree.query(Point(f["x"], f["y"]).buffer(0.02), predicate="intersects")
                 if board.nodes[i][0] in sides and i != plane}
        size = 0
        while len(found) > size:
            size = len(found)
            for x, y, d in board.holes:
                here = set(board.tree.query(Point(x, y).buffer(d / 2 + 0.01), predicate="intersects"))
                if here & found and plane not in here:
                    found |= here
        own |= found
    return own


def kept_copper(board, own: set[int], probes: list[tuple] = ()) -> dict[str, list[Polygon]]:
    """Simplified copper of each layer.

    own are the indices of the antennas' pieces. probes are (group, x, y, antenna layer, plane layer, plane piece) of
    antennas fed by a plated hole. Their port stands in for the hole, so the plane is closed around it and the net's
    copper on other layers, which is feed track, is left out.
    """
    kept = {}
    probe_layer = track_free(board, probes)
    for layer in board.copper:
        antenna, other = [], []
        for i, ((name, polygon), group) in enumerate(zip(board.nodes, board.group)):
            if name != layer:
                continue
            if i in own:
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
        # A clearance smaller than this would close up on the mesh and short the antenna's via. Where a hole joins an
        # antenna to ground on purpose there is none.
        clearance = [a.buffer(LEAST_GAP) for a in antenna]
        for x, y, _ in board.holes:
            here = [i for i in board.tree.query(Point(x, y), predicate="intersects")]
            if any(i in own for i in here) and not any(i not in own and board.nodes[i][0] == layer for i in here):
                clearance.append(Point(x, y).buffer(0.6))
        clearance = unary_union(clearance)
        ground = unary_union(filled).difference(clearance) if filled else Polygon()
        ground = unary_union([ground, *(Point(x, y).buffer(math.sqrt(PROBE_HOLE / math.pi))
                                        for _, x, y, _, plane, _ in probes if plane == layer)])
        shapes = [*antenna, ground]
        kept[layer] = [piece for s in shapes for p in getattr(s, "geoms", [s])
                       if p.geom_type == "Polygon" and p.area > 0.05
                       for piece in without_holes(p.simplify(0.02))]
    return kept


def clear_way(shapes: STRtree, x: float, y: float, dx: int, dy: int, reach: float) -> float:
    """Distance from a point to the first piece of copper, or to the end of the piece it is in, along an axis."""
    ray = LineString([(x + dx * 0.01, y + dy * 0.01), (x + dx * reach, y + dy * reach)])
    distances = [ray.intersection(shapes.geometries[i]).distance(Point(x, y))
                 for i in shapes.query(ray, predicate="intersects")]
    return min(distances, default=reach)


def fine_lines(antennas: list[Polygon], copper: list[Polygon]) -> tuple[list, list]:
    """(position, cell size) of mesh lines across narrow gaps and tracks: a third of a cell inside each edge, and
    one in the middle of the gap."""
    lines, everything = ([], []), STRtree(copper)
    for polygon in antennas:
        outside = STRtree([ring for ring in (polygon.exterior, *polygon.interiors)])
        for ring in (polygon.exterior, *polygon.interiors):
            coords = list(ring.simplify(0.02).coords)
            for (x1, y1), (x2, y2) in zip(coords, coords[1:]):
                for axis, (a1, a2, b1, b2) in enumerate(((x1, x2, y1, y2), (y1, y2, x1, x2))):
                    if abs(a1 - a2) > STRAIGHT or abs(b1 - b2) < 1:
                        continue
                    dx, dy = (1, 0) if axis == 0 else (0, 1)
                    middle = (x1 + x2) / 2, (y1 + y2) / 2
                    inwards = 1 if polygon.contains(Point(middle[0] + dx * 0.01, middle[1] + dy * 0.01)) else -1
                    gap = width = 2 * CELL
                    for part in np.arange(0.5, abs(b1 - b2), CELL):  # what is opposite may change along the edge
                        t = part / abs(b1 - b2)
                        x, y = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t
                        gap = min(gap, clear_way(everything, x, y, -inwards * dx, -inwards * dy, 2 * CELL))
                        width = min(width, clear_way(outside, x, y, inwards * dx, inwards * dy, 2 * CELL))
                    if abs(b1 - b2) < LONG and gap * GAP_CELL >= CELL * 0.75:
                        continue  # a short track well away from anything matters little
                    cell = max(FINEST, min(gap * GAP_CELL, width * WIDTH_CELL))
                    if cell >= CELL * 0.75:
                        continue
                    lines[axis].append((a1 + inwards * cell / 3, cell))
                    if gap * GAP_CELL < CELL * 0.75:
                        lines[axis].extend([(a1 - inwards * gap / 2, cell), (a1 - inwards * (gap + cell / 3), cell)])
                    else:
                        lines[axis].append((a1 - inwards * cell * 2 / 3, cell))
    return lines


def mesh_lines(antennas: list[Polygon], ports: list, vias: list, bounds, fine: tuple = ((), ())) -> tuple[list, list]:
    """Mesh lines that matter: at ports and antenna vias, a millimetre either side of a via so that its
    clearance in a plane is open, those from fine_lines(), and a third inside and two thirds outside each long
    straight edge."""
    third = CELL * 0.32
    edges = ([], [])
    for polygon in antennas:
        coords = list(polygon.exterior.coords)
        middle = polygon.centroid
        for (x1, y1), (x2, y2) in zip(coords, coords[1:]):
            for axis, (a1, a2, b1, b2, c) in enumerate(((x1, x2, y1, y2, middle.x), (y1, y2, x1, x2, middle.y))):
                if abs(a1 - a2) < STRAIGHT and abs(b1 - b2) > 5 and all(abs(a1 - f) > CELL / 4 for f, _ in fine[axis]):
                    inwards = 1 if c > a1 else -1
                    edges[axis].extend([a1 + inwards * third, a1 - 2 * inwards * third])
    result = []
    for axis in (0, 1):
        lines = []
        # In order of importance. A point too close to a line already there is moved onto it by snap().
        wanted = [(p[axis], 0.2) for p in [*ports, *vias]] + [(bounds[axis], 0.2), (bounds[axis + 2], 0.2)]
        wanted += [(point, cell * 0.7) for point, cell in sorted(fine[axis], key=lambda line: line[1])]
        wanted += [(v[axis] + d, 0.45) for v in vias for d in (-1, 1)] + [(e, 0.3) for e in sorted(set(edges[axis]))]
        for point, apart in wanted:
            if all(abs(point - other) >= apart for other in lines):
                lines.append(point)
        result.append(sorted(lines))
    return tuple(result)


def snap(value: float, lines: list[float]) -> float:
    return min(lines, key=lambda line: abs(line - value))


def full_mesh(lines: list[float], cell: float) -> np.ndarray:
    from CSXCAD.SmoothMeshLines import SmoothMeshLines

    return SmoothMeshLines(np.array(sorted(lines)), cell, 1.5)


def open_gaps(antennas: list[Polygon], copper: list[Polygon], lines: tuple[list, list], tries: int = 12) -> bool:
    """Add mesh lines until no antenna on a layer is joined to other copper, and say whether that worked.

    openEMS makes the whole of a mesh edge metal if its middle is copper. So two pieces are joined if they have edges
    that meet, which happens where a gap has no line in it.
    """
    everything = unary_union(copper)
    pieces = list(getattr(everything, "geoms", [everything]))
    mine = {i for i, p in enumerate(pieces) if any(p.intersects(a.representative_point()) for a in antennas)}
    for _ in range(tries):
        axes = [full_mesh(lines[0], CELL), full_mesh(lines[1], CELL)]
        shape = len(axes[0]), len(axes[1])
        touched = [np.zeros(shape, bool), np.zeros(shape, bool)]  # nodes with an edge of an antenna, of others
        edges = []
        for axis in (0, 1):
            points = [axes[0], axes[1]]
            points[axis] = (axes[axis][1:] + axes[axis][:-1]) / 2
            x, y = np.meshgrid(*points, indexing="ij")
            for n in range(len(pieces)):
                on = shapely.contains_xy(pieces[n], x, y)
                whose = touched[0 if n in mine else 1]
                if axis == 0:
                    whose[:-1] |= on
                    whose[1:] |= on
                else:
                    whose[:, :-1] |= on
                    whose[:, 1:] |= on
                edges.append((axis, n, on))
        joined = touched[0] & touched[1]
        if not joined.any():
            return True
        added = ([], [])
        for axis, n, on in edges:
            for i, k in zip(*np.nonzero(on)):
                ends = (i, k), (i + 1, k) if axis == 0 else (i, k + 1)
                if not any(joined[e] for e in ends):
                    continue
                way = LineString([(axes[0][a], axes[1][b]) for a, b in ends])
                outside = way.difference(pieces[n])
                for part in getattr(outside, "geoms", [outside]):
                    free = part.difference(everything)
                    if free.length < 0.02:
                        continue
                    low, high = sorted(c[axis] for c in part.coords)
                    if free.length < part.length - 1e-6:  # it crosses the whole gap, so a line is missing there
                        added[axis].append(free.interpolate(0.5, normalized=True).coords[0][axis])
                    else:  # it ends in the gap, but its middle is copper: start it nearer the copper's edge
                        at_low = abs(low - axes[axis][ends[0][axis]]) > 1e-6
                        added[axis].append(low - FINEST * 0.7 if at_low else high + FINEST * 0.7)
        new = False
        for axis in (0, 1):
            for point in added[axis]:
                if all(abs(point - other) > FINEST * 0.9 for other in lines[axis]):
                    lines[axis].append(point)
                    new = True
        if not new:
            return False
    return False


def on_mesh(vias: list, polygons: list, xs, ys) -> list:
    """Vias moved to the nearest crossing of mesh lines, as openEMS ignores a wire between them. One that would
    leave its own piece of copper at either end is left out."""
    pieces = [(z, Polygon(coords)) for z, coords in polygons]
    tree = STRtree([p for _, p in pieces])
    result = []
    for x, y, low, high in vias:
        own = [[pieces[i][1] for i in tree.query(Point(x, y).buffer(0.01), predicate="intersects")
                if pieces[i][0] == z] for z in (low, high)]
        near = sorted(((a, b) for a in sorted(xs, key=lambda v: abs(v - x))[:3]
                       for b in sorted(ys, key=lambda v: abs(v - y))[:3]), key=lambda p: math.dist(p, (x, y)))
        for a, b in near:
            if math.dist((a, b), (x, y)) < CELL and all(any(p.intersects(Point(a, b)) for p in end) for end in own):
                result.append((a, b, low, high))
                break
    return result


def simulate(job: dict) -> dict:
    """One run, in this process: drive one feed and return what every port and the far field did."""
    from CSXCAD import ContinuousStructure
    from CSXCAD.SmoothMeshLines import SmoothMeshLines
    from openEMS import openEMS
    from openEMS.physical_constants import EPS0, Z0

    frequencies = np.array(job["frequencies"])
    fdtd = openEMS(NrTS=200000, EndCriteria=job.get("end", 1e-3))
    fdtd.SetGaussExcite(CENTRE, job.get("pulse", WIDTH))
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
    ports = []
    for i, (x, y, z_ground, z_feed) in enumerate(job["ports"]):
        # A port with no width sits on one mesh line, so the mesh needn't be finer around it.
        ports.append(fdtd.AddLumpedPort(i + 1, 50, [x, y, z_ground], [x, y, z_feed], "z",
                                        1.0 if i == job["driven"] else 0, priority=5))
    for axis, lines, low, high in (("x", job["mesh_x"], x0, x1), ("y", job["mesh_y"], y0, y1)):
        inner = full_mesh(lines, job["cell"])
        grid.SetLines(axis, SmoothMeshLines(np.r_[low - AIR, inner, high + AIR], FAR_CELL, 1.5))
    for x, y, low, high in on_mesh(job["vias"], job["polygons"], grid.GetLines("x"), grid.GetLines("y")):
        metal.AddBox([x, y, low], [x, y, high], priority=10)
    # The field of a narrow gap is as low as the gap is wide, so the first cells above it are fine too.
    near, ratio = (0.6, 1.6) if job["finest"] > 0.6 else (max(0.3, job["finest"]), 1.4)
    z = SmoothMeshLines(np.array(job["mesh_z"]), near, 2.0)
    grid.SetLines("z", SmoothMeshLines(np.r_[z[0] - AIR, z[0] - near, z, z[-1] + near, z[-1] + AIR], FAR_CELL, ratio))

    options = {"exact_endcriteria": True}  # stop at the same step whatever the speed of the machine
    if engine := os.environ.get("SIM_ENGINE"):  # one of those listed by openEMS --help
        options["engine"] = engine
    theta = THETA if job["facing"] == "top" else 180 - THETA
    far = fdtd.CreateNF2FFBox(frequency=list(frequencies))  # far less to write than every time step
    with tempfile.TemporaryDirectory() as folder:
        fdtd.Run(folder, cleanup=False, numThreads=job.get("threads", 1), verbose=job.get("verbose", 0), **options)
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
    """S-matrix [f, to, from] and fields [f, antenna, theta, phi] for feeds {x, y, side}, in the Gerbers' axes.

    unresolved says that the mesh joins an antenna to other copper. With no workers, only the set-up is returned.
    """
    rename_layers(board, stackup)
    heights, dielectrics = layer_heights(stackup)
    groups = [board.group_at(f["x"], f["y"], f["side"]) for f in feeds]
    if None in groups:
        raise ValueError(f"no copper under the feed pad of antenna {groups.index(None) + 1}")
    x0, y0, x1, y1 = board.outline.bounds
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    probes = {i: (group, f["x"], f["y"], *found) for i, (f, group) in enumerate(zip(feeds, groups))
              if on_hole(board, f["x"], f["y"]) and (found := probe_layers(board, group, f["x"], f["y"], heights))}
    ports, port_points, planes = [], [], []
    order = sorted(heights, key=heights.get)
    for i, (f, group) in enumerate(zip(feeds, groups)):
        if i in probes:
            layer, reference = probes[i][3:5]
            ports.append((f["x"] - cx, f["y"] - cy, heights[reference], heights[layer]))
            port_points.append((f["x"] - cx, f["y"] - cy))
            planes.append(probes[i][5])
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
        planes.append(under[0])
        ports.append((f["x"] - cx, f["y"] - cy, heights[reference], heights[layer]))
        port_points.append((f["x"] - cx, f["y"] - cy))
    probe_layer = track_free(board, probes.values())
    own = own_pieces(board, feeds, groups, planes)
    copper = kept_copper(board, own, list(probes.values()))
    polygons = [(heights[layer], [(x - cx, y - cy) for x, y in p.exterior.coords[:-1]])
                for layer, items in copper.items() for p in items]
    # Vias of the antennas and of what is left of the ground. Ground vias closer than the mesh add nothing.
    vias, taken = [], []
    for x, y, _ in board.holes:
        touching = [i for i in board.tree.query(Point(x, y).buffer(0.01), predicate="intersects")]
        layers = [heights[board.nodes[i][0]] for i in touching]
        if len(layers) < 2:
            continue
        antenna = any(i in own for i in touching)
        if board.group[touching[0]] in probe_layer or any(math.dist((x, y), p[1:3]) < 0.1 for p in probes.values()):
            continue  # the port is the hole, and any others lead to copper that is left out
        if not antenna and any((x - a) ** 2 + (y - b) ** 2 < 4 for a, b in taken):
            continue
        if not antenna:
            taken.append((x, y))
        vias.append((x - cx, y - cy, min(layers), max(layers), antenna))
    shifted = [affinity.translate(board.nodes[i][1].simplify(0.02), -cx, -cy) for i in sorted(own)
               if probe_layer.get(board.group[i], board.nodes[i][0]) == board.nodes[i][0]]
    fine = ([], [])
    for layer in copper:
        mine = [affinity.translate(board.nodes[i][1].simplify(0.02), -cx, -cy) for i in sorted(own)
                if board.nodes[i][0] == layer and probe_layer.get(board.group[i], layer) == layer]
        found = fine_lines(mine, [affinity.translate(p, -cx, -cy) for p in copper[layer]]) if mine else ([], [])
        for axis in (0, 1):
            fine[axis].extend(found[axis])
    bounds = (x0 - cx, y0 - cy, x1 - cx, y1 - cy)
    unresolved = False
    mesh_x, mesh_y = mesh_lines(shifted, port_points, [v for v in vias if v[4]], bounds, fine)
    for layer in copper:
        mine = [affinity.translate(board.nodes[i][1], -cx, -cy) for i in sorted(own)
                if board.nodes[i][0] == layer and probe_layer.get(board.group[i], layer) == layer]
        if mine and not open_gaps(mine, [affinity.translate(p, -cx, -cy) for p in copper[layer]], (mesh_x, mesh_y)):
            unresolved = True
    mesh_x.sort()
    mesh_y.sort()
    ports = [(snap(x, mesh_x), snap(y, mesh_y), low, high) for x, y, low, high in ports]
    vias = [(snap(x, mesh_x), snap(y, mesh_y), *rest) if rest[2] else (x, y, *rest) for x, y, *rest in vias]
    job = {"facing": facing, "bounds": bounds, "dielectrics": dielectrics, "polygons": polygons,
           "vias": [v[:4] for v in vias], "ports": ports, "mesh_x": mesh_x, "mesh_y": mesh_y,
           "cell": CELL, "finest": min([CELL, *(cell for axis in fine for _, cell in axis)]),
           "mesh_z": sorted({0.0, *heights.values(), *(d[0] for d in dielectrics)}),
           "frequencies": list(map(float, frequencies))}

    if workers == 0:
        return job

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
    return {"frequencies": np.array(frequencies), "centre": np.array([cx, cy]), "unresolved": np.array(unresolved),
            "s": np.stack([r["s"].T for r in results], axis=2),
            "e_theta": np.stack([r["e_theta"] for r in results], axis=1),
            "e_phi": np.stack([r["e_phi"] for r in results], axis=1)}


if __name__ == "__main__":
    np.savez(sys.argv[2], **simulate(json.loads(Path(sys.argv[1]).read_text())))
