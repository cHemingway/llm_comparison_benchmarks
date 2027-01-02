"""How well a simulated antenna array finds the direction of a Bluetooth tag.

Takes the array's S-matrix and patterns from em.py, adds each antenna's matching parts and feed track, makes the
IQ samples an nRF5340 would record during the constant tone extension, and runs one fixed estimator on them.
The estimator is told only the declared antenna positions and switching order. So coupling, unequal feeds, a
swapped switch output, weak antennas and ambiguous spacing all show up as angle error.
"""

import heapq
import math
import re

import numpy as np
import shapely
from shapely.geometry import LineString, Point

C = 299.792458  # mm per ns
CHANNELS = np.array([2.402e9, 2.440e9, 2.480e9])
SHIFTS = np.array([-0.02, -0.01, 0.0, 0.01, 0.02])  # frequency errors tried, see score_angles()
FREQUENCIES = (CHANNELS[:, None] * (1 + SHIFTS)).ravel()
VIEW = 60.0  # degrees from straight ahead that tags may be at
DIRECTIONS = 150
POLARISATIONS = 4
# dB per sample for an ideal isotropic antenna of the right polarisation. About -65 dBm, with a noise floor near -105 dBm:
# a 0 dBm tag 17 m away in the open.
SNR = 40.0
OFFSET = 50e3  # Hz, the most that the tag's crystal and the board's may differ by
DOUBT = 10.0  # frequency offsets are kept if the best one is less than exp(10) times as likely, see estimate()
DEAD = 10.0  # dB below the array's best antenna at which an antenna counts as not working
CAP = 30.0  # degrees: errors above this count as this
GRID = 0.1  # mm, for tracing feed tracks
SLACK = 0.02  # mm that a traced feed may stray from its copper. Much less than any gap, or it would cut across a meander
REFERENCE_SAMPLES, SLOTS, SLOT_US = 8, 37, 4  # a 160 us tone with 2 us switching and 2 us sampling slots


# Feed circuits

def value(text: str) -> float | None:
    """"1.5pF" -> 1.5e-12, "0R" -> 0, "3n9" -> 3.9e-9. None if it can't be read."""
    match = re.match(r"\s*(\d+(?:\.\d+)?)\s*([pnumkRΩµ]?)(\d*)", text.replace("μ", "µ"))
    if not match:
        return None
    number = float(f"{match[1]}.{match[3]}") if match[3] and "." not in match[1] else float(match[1])
    return number * {"p": 1e-12, "n": 1e-9, "u": 1e-6, "µ": 1e-6, "m": 1e-3, "k": 1e3}.get(match[2], 1)


def impedance(ref: str, text: str, f: np.ndarray) -> np.ndarray:
    """A part in a feed, by the letter of its reference. Losses are typical of 0402 parts."""
    size, w = value(text), 2 * np.pi * f
    if size is None:
        raise ValueError(f"can't read the value of {ref}: {text!r}")
    if ref.startswith("C"):
        return 0.3 + 1j * w * 0.3e-9 + 1 / (1j * w * max(size, 1e-15))
    if ref.startswith("L"):
        return 1j * w * size + w * size / 30
    return size + 0.02 + 1j * w * 0.3e-9


def track_length(board, group: int, start: dict, end: dict) -> dict[str, float]:
    """Length of the shortest way through a net's copper between two pads, in mm on each layer."""
    pieces = {}
    for (layer, polygon), g in zip(board.nodes, board.group):
        if g == group:
            pieces.setdefault(layer, []).append(polygon)
    copper = {k: shapely.union_all(v) for k, v in pieces.items()}
    wider = {k: shape.buffer(SLACK) for k, shape in copper.items()}
    for shape in (*copper.values(), *wider.values()):
        shapely.prepare(shape)

    def cell(x, y):
        return round(x / GRID), round(y / GRID)

    def layer_of(pad):
        return pad["side"] if pad["side"] in copper else next(iter(copper))

    vias = {}
    for x, y, d in board.holes:
        here = [k for k, shape in copper.items() if shape.intersects(Point(x, y).buffer(d / 2 + 0.05))]
        if len(here) > 1:
            vias[cell(x, y)] = here
    goal_layer, goal = layer_of(end), cell(end["x"], end["y"])
    first = (layer_of(start), *cell(start["x"], start["y"]))
    inside_cache = {}

    def inside(layer, i, j):
        key = (layer, i, j)
        if key not in inside_cache:
            inside_cache[key] = bool(copper[layer].intersects(Point(i * GRID, j * GRID))) or (i, j) in vias
        return inside_cache[key]

    def joined(layer, i, j, i2, j2):
        """Is there copper all the way between two places? The edge of a via's hole may have none."""
        return (i, j) in vias or (i2, j2) in vias or wider[layer].covers(LineString([(i * GRID, j * GRID), (i2 * GRID, j2 * GRID)]))

    distance, before, queue = {first: 0.0}, {}, [(0.0, first)]
    steps = [(a, b, math.hypot(a, b)) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]
    while queue:
        d, node = heapq.heappop(queue)
        if d > distance[node]:
            continue
        layer, i, j = node
        if layer == goal_layer and abs(i - goal[0]) <= 1 and abs(j - goal[1]) <= 1:
            break
        following = [((layer, i + a, j + b), d + c) for a, b, c in steps
                     if inside(layer, i + a, j + b) and joined(layer, i, j, i + a, j + b)]
        following += [((other, i, j), d + 1.0) for other in vias.get((i, j), []) if other != layer]
        for node2, d2 in following:
            if d2 < distance.get(node2, math.inf):
                distance[node2], before[node2] = d2, node
                heapq.heappush(queue, (d2, node2))
    else:
        raise ValueError("a feed's pads aren't joined by copper")
    path = [node]
    while path[-1] in before:
        path.append(before[path[-1]])
    # The grid only has eight directions, so pull the path straight wherever the copper allows.
    lengths, k = dict.fromkeys(copper, 0.0), 0
    while k < len(path) - 1:
        layer, i, j = path[k]
        far = k + 1
        if path[far][0] == layer:
            step = len(path) - 1
            while step > k + 1:
                a, b = path[k], path[step]
                same = all(p[0] == layer for p in path[k:step + 1])
                if same and wider[layer].covers(LineString([(p[1] * GRID, p[2] * GRID) for p in (a, b)])):
                    break
                step = k + (step - k) // 2 if step - k > 2 else k + 1
            far = step
            lengths[layer] += math.hypot(path[far][1] - i, path[far][2] - j) * GRID
        k = far
    return lengths


def line(length: float, z0: float, er_effective: float, f: np.ndarray) -> np.ndarray:
    """ABCD matrices [f, 2, 2] of a track, with typical FR4 loss."""
    k = 2 * np.pi * f / (C * 1e9) * math.sqrt(er_effective)
    g = (1j * k + 0.02 * k / 2) * length
    return np.moveaxis(np.array([[np.cosh(g), z0 * np.sinh(g)], [np.sinh(g) / z0, np.cosh(g)]]), 2, 0)


def track_line(board, layer: str, stackup: list[dict]) -> tuple[float, float]:
    """Impedance and effective permittivity of a 50 ohm track on a layer. Assumed, not measured."""
    er = [item["er"] for item in stackup if "er" in item]
    outer = layer in (stackup[0].get("copper"), stackup[-1].get("copper"))
    near = er[0] if layer == stackup[0].get("copper") else er[-1]
    return 50.0, 0.5 * (near + 1) + 0.25 * (near - 1) if outer else float(np.mean(er))


def pads_by_pin(pads: list[dict]) -> dict[tuple, dict]:
    """One pad for each reference and pin. Where a pin has several, a plated hole is the one that feeds."""
    return {(p["ref"], p["pin"]): p for p in sorted(pads, key=lambda p: p["side"] == "through")}


def feed_circuit(board, stackup, pads: list[dict], values: dict[str, str], feed: tuple, switch: tuple,
                 f: np.ndarray) -> np.ndarray:
    """ABCD matrices from the antenna to the switch, through the parts and tracks in between.

    A part that isn't in the BOM isn't fitted.
    """
    by_net, by_ref = {}, {}
    for pad in pads:
        by_net.setdefault(pad["net"], []).append(pad)
        by_ref.setdefault(pad["ref"], []).append(pad)
    at = pads_by_pin(pads)
    for name in (feed, switch):
        if name not in at:
            raise ValueError(f"pad {name[0]}.{name[1]} isn't in the netlist")
    grounds = {n for n in by_net if re.search(r"gnd|vss|ground|^0$", n, re.I)}
    total = np.tile(np.eye(2, dtype=complex), (len(f), 1, 1))
    pad, target, seen = at[feed], at[switch], set()

    def two_pin(ref):
        return ref in values and len({p["pin"] for p in by_ref[ref]}) == 2 and re.match(r"[RCL]M?\d", ref)  # RM1 is R1 in a matching network

    for _ in range(12):
        net = pad["net"]
        for other in by_net[net]:  # parts from this net to ground
            if other["ref"] in seen or not two_pin(other["ref"]):
                continue
            ends = {p["net"] for p in by_ref[other["ref"]]}
            if ends & grounds and net not in grounds:
                seen.add(other["ref"])
                shunt = np.tile(np.eye(2, dtype=complex), (len(f), 1, 1))
                shunt[:, 1, 0] = 1 / impedance(other["ref"], values[other["ref"]], f)
                total = total @ shunt
        if net == target["net"]:
            total = total @ tracks(board, stackup, pad, target, f)
            return total
        series = [p for p in by_net[net] if p["ref"] not in seen and two_pin(p["ref"])]
        # Towards the switch: the part whose far net leads there.
        series = [p for p in series if leads_to(p, net, target["net"], by_net, by_ref, two_pin, grounds, seen)]
        if not series:
            raise ValueError(f"no way from {feed[0]}.{feed[1]} to {switch[0]}.{switch[1]} through R, C and L")
        part = series[0]
        total = total @ tracks(board, stackup, pad, part, f)
        seen.add(part["ref"])
        through = np.tile(np.eye(2, dtype=complex), (len(f), 1, 1))
        through[:, 0, 1] = impedance(part["ref"], values[part["ref"]], f)
        total = total @ through
        pad = next(p for p in by_ref[part["ref"]] if p["net"] != net)
    raise ValueError("too many parts in a feed")


def leads_to(part, net, target, by_net, by_ref, two_pin, grounds, seen) -> bool:
    visited, queue = {net, *grounds}, [part["ref"]]
    while queue:
        for pad in by_ref[queue.pop()]:
            if pad["net"] == target:
                return True
            if pad["net"] not in visited:
                visited.add(pad["net"])
                queue += [p["ref"] for p in by_net[pad["net"]] if two_pin(p["ref"]) and p["ref"] not in seen]
    return False


def tracks(board, stackup, start: dict, end: dict, f: np.ndarray) -> np.ndarray:
    total = np.tile(np.eye(2, dtype=complex), (len(f), 1, 1))
    if start is end:
        return total
    group = board.group_at(start["x"], start["y"], start["side"])
    if group is None or group != board.group_at(end["x"], end["y"], end["side"]):
        raise ValueError(f"{start['ref']}.{start['pin']} and {end['ref']}.{end['pin']} aren't joined by copper")
    for layer, length in track_length(board, group, start, end).items():
        if length:
            total = total @ line(length, *track_line(board, layer, stackup), f)
    return total


# Reception

def unit(theta: np.ndarray, phi: np.ndarray) -> np.ndarray:
    return np.stack([np.sin(theta) * np.cos(phi), np.sin(theta) * np.sin(phi), np.cos(theta)], axis=-1)


def directions(count: int, limit: float) -> np.ndarray:
    """Evenly spread unit vectors within limit degrees of straight ahead."""
    k = np.arange(count) + 0.5
    z = 1 - k / count * (1 - math.cos(math.radians(limit)))
    turn = math.pi * (1 + math.sqrt(5)) * k
    r = np.sqrt(1 - z * z)
    return np.stack([r * np.cos(turn), r * np.sin(turn), z], axis=-1)


def received(em: dict, circuits: np.ndarray, places: np.ndarray, towards: np.ndarray, facing: str) -> np.ndarray:
    """Wave at each switch port [f, direction, polarisation, antenna], 1 being what an ideal isotropic one gets."""
    from em import PHI, THETA

    f = em["frequencies"]
    theta = np.degrees(np.arccos(np.clip(towards[:, 2] if facing == "top" else -towards[:, 2], -1, 1)))
    phi = np.degrees(np.arctan2(towards[:, 1], towards[:, 0])) % 360
    i = np.clip((theta / THETA[1]).astype(int), 0, len(THETA) - 2)
    j = (phi / PHI[1]).astype(int) % len(PHI)
    u, v = theta / THETA[1] - i, phi / PHI[1] - (phi / PHI[1]).astype(int)
    real_theta = np.radians(THETA if facing == "top" else 180 - THETA)
    grid = unit(*np.meshgrid(real_theta, np.radians(PHI), indexing="ij"))
    k = 2 * np.pi * f / (C * 1e9)
    patterns = []
    for field in (em["e_theta"], em["e_phi"]):
        # Each antenna's own position is taken out before interpolating, as its phase turns quickly with angle.
        flat = field * np.exp(-1j * np.einsum("f,tpx,ax->fatp", k, grid[..., :2], places))
        near = (flat[:, :, i, j] * (1 - u) * (1 - v) + flat[:, :, i + 1, j] * u * (1 - v)
                + flat[:, :, i, (j + 1) % len(PHI)] * (1 - u) * v + flat[:, :, i + 1, (j + 1) % len(PHI)] * u * v)
        patterns.append(near * np.exp(1j * np.einsum("f,dx,ax->fad", k, towards[:, :2], places)))
    turn = np.pi * np.arange(POLARISATIONS) / POLARISATIONS
    waves = np.einsum("fad,p->fdpa", patterns[0], np.cos(turn)) + np.einsum("fad,p->fdpa", patterns[1], np.sin(turn))
    # Through coupling between the antennas and each feed circuit into a 50 ohm switch.
    a, b, c, d = circuits[..., 0, 0], circuits[..., 0, 1] / 50, circuits[..., 1, 0] * 50, circuits[..., 1, 1]
    bottom = a + b + c + d  # [antenna, f]
    back, through = ((a + b - c - d) / bottom).T, (2 / bottom).T
    count = places.shape[0]
    inverse = np.linalg.inv(np.eye(count) - em["s"] * back[:, None, :])
    return np.einsum("fab,fdpb->fdpa", inverse, waves) * through[:, None, None, :]


# Estimation

def estimate(signals: np.ndarray, order: list[int], places: np.ndarray, groups: list, f: float, facing: str,
             rng) -> np.ndarray:
    """Unit vectors found from noisy IQ samples, for signals [packet, antenna].

    Antennas in one group are taken to be alike. Nothing is assumed about the gain or phase between groups.
    """
    packets = len(signals)
    slots = [order[(n + 1) % len(order)] for n in range(SLOTS)]
    times = np.r_[np.arange(REFERENCE_SAMPLES), REFERENCE_SAMPLES + SLOT_US * (np.arange(SLOTS) + 0.75)] * 1e-6
    antennas = np.array([order[0]] * REFERENCE_SAMPLES + slots)
    offset = rng.uniform(-OFFSET, OFFSET, packets)  # the two crystals' difference, on top of the 250 kHz tone
    noise = 10 ** (-SNR / 20) / math.sqrt(2)
    iq = signals[:, antennas] * np.exp(2j * np.pi * offset[:, None] * times + 2j * np.pi * rng.random((packets, 1)))
    iq = iq + noise * (rng.standard_normal(iq.shape) + 1j * rng.standard_normal(iq.shape))
    # Frequency offset: the one that lets each antenna's samples add up best over the whole packet. Every antenna comes
    # round again after the same time, so a few other offsets fit nearly as well, and only the reference samples rule
    # them out. If the reference antenna hears almost nothing they can't, so every offset that fits is kept for now.
    step = 250.0
    tries = np.arange(-OFFSET - 4 * step, OFFSET + 5 * step, step)
    member = (antennas[:, None] == np.arange(len(places))).astype(float)  # [sample, antenna]
    count = np.maximum(member.sum(0), 1)
    fit = np.stack([np.sum(np.abs((iq * np.exp(-2j * np.pi * t * times)) @ member) ** 2 / count, axis=1) for t in tries], axis=1)
    below, middle, above = fit[:, :-2], fit[:, 1:-1], fit[:, 2:]
    slope, bend = (above - below) / 2, np.minimum(above + below - 2 * middle, -1e-30)
    peak = np.where((middle >= below) & (middle >= above), middle - slope ** 2 / (2 * bend), -np.inf)
    top = peak.max(axis=1, keepdims=True)
    left = np.sum(np.abs(iq) ** 2, axis=1, keepdims=True) - top  # what the best offset leaves is noise
    packet, t = np.nonzero(peak >= top - DOUBT * left / (len(times) - np.count_nonzero(member.sum(0))))
    offsets = tries[t + 1] - step * slope[packet, t] / bend[packet, t]
    snapshot = (iq[packet] * np.exp(-2j * np.pi * offsets[:, None] * times)) @ member / count
    k = 2 * np.pi * f / (C * 1e9)

    def best(candidates):  # [packet or 1, candidate, 3]
        steering = np.exp(1j * k * np.einsum("pcx,ax->pca", candidates[..., :2], places))
        match = 0
        for group in sorted(set(groups)):
            m = np.array([g == group for g in groups])
            total = np.einsum("pca,pa->pc", steering[..., m].conj(), snapshot[:, m]) if len(candidates) > 1 \
                else snapshot[:, m] @ steering[0][:, m].conj().T
            match = match + np.abs(total) ** 2 / m.sum()
        return candidates[np.arange(len(match)) if len(candidates) > 1 else 0, match.argmax(1)], match.max(1)

    sign = 1 if facing == "top" else -1
    coarse = directions(2500, 85)
    result, match = best(coarse[None])
    # Of the offsets kept for a packet, the one whose phases look most like a wave from some direction.
    keep = np.lexsort((match, packet))[np.searchsorted(packet, np.arange(packets), side="right") - 1]
    result, snapshot = result[keep], snapshot[keep]
    for turn in (1.5, 0.4, 0.1):
        du, dv = np.meshgrid(np.arange(-3, 4), np.arange(-3, 4))
        side = np.cross(result, np.where(np.abs(result[:, :1]) < 0.7, [[1.0, 0, 0]], [[0, 1.0, 0]]))
        side /= np.linalg.norm(side, axis=1, keepdims=True)
        up = np.cross(result, side)
        near = result[:, None] + np.radians(turn) * (du.ravel()[None, :, None] * side[:, None]
                                                     + dv.ravel()[None, :, None] * up[:, None])
        near[..., 2] = np.maximum(near[..., 2], 0.02)
        result, _ = best(near / np.linalg.norm(near, axis=2, keepdims=True))
    return result * [1, 1, sign]


def score_angles(em: dict, circuits: np.ndarray, places: np.ndarray, order: list[int], facing: str,
                 groups: list | None = None) -> dict:
    """Angle error of the board, in degrees.

    Real FR4 and this simulation can each be a percent or two out in frequency, and the matching parts are there
    to be adjusted. So the whole board may be shifted by up to 2%, and the best shift counts.
    """
    towards = directions(DIRECTIONS, VIEW)
    if facing != "top":
        towards = towards * [1, 1, -1]
    waves = received(em, circuits, places, towards, facing)
    results = []
    for s, shift in enumerate(SHIFTS):
        rng = np.random.default_rng(1)  # the same noise for every board and shift
        errors, gains = [], []
        for c in range(len(CHANNELS)):
            i = c * len(SHIFTS) + s
            signals = waves[i].reshape(-1, len(places))
            truth = np.repeat(towards, POLARISATIONS, axis=0)
            found = estimate(signals, order, places, groups or [0] * len(places), em["frequencies"][i], facing,
                             rng)
            errors.append(np.degrees(np.arccos(np.clip(np.sum(found * truth, axis=1), -1, 1))))
            gains.append(np.mean(np.abs(signals) ** 2, axis=0) * 2)
        e = np.concatenate(errors)
        gain = 10 * np.log10(np.mean(gains, axis=0) + 1e-12)
        results.append({"shift_percent": round(shift * 100, 1), "mean_error": float(np.minimum(e, CAP).mean()),
                        "median_error": float(np.median(e)), "p90_error": float(np.percentile(e, 90)),
                        "antenna_gain_db": [round(float(g), 1) for g in gain],
                        # An array can lose an antenna and still find angles, so this has to be looked for.
                        "dead_antennas": [int(n) for n in np.flatnonzero(gain < gain.max() - DEAD)]})
    return min(results, key=lambda r: r["mean_error"]) | {"all_shifts": [r["mean_error"] for r in results]}
