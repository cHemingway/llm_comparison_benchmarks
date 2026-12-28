"""The impedance of tracks from their shape and the stackup, by formula or by solving the field."""

import functools
import math

import numpy as np


def ratio(k: float) -> float:
    """K(k) / K(k'), complete elliptic integrals of the first kind, by the arithmetic-geometric mean."""
    def integral(m):
        a, b = 1.0, math.sqrt(max(1 - m * m, 1e-30))
        while abs(a - b) > 1e-12:
            a, b = (a + b) / 2, math.sqrt(a * b)
        return math.pi / (2 * a)
    return integral(k) / integral(math.sqrt(max(1 - k * k, 1e-30)))


def impedance(width: float, gap: float, height: float, er: float) -> float:
    """A track with ground beside and below it: the lower of two formulas, as the microstrip one is right once the side ground is too far away
    to matter. Taking the lower one is our choice.

    - Coplanar waveguide over ground: G. Ghione and C. Naldi, "Parameters of coplanar waveguides with lower ground plane", Electronics Letters
      19 (1983), and B. C. Wadell, "Transmission Line Design Handbook" (1991), section 3.6.2. It is also equations 12.10 to 12.13 in
      https://qucs.sourceforge.net/tech/node86.html
    - Microstrip: E. O. Hammerstad, "Equations for microstrip circuit design", European Microwave Conference (1975), without its small
      correction to the effective er of tracks narrower than the height.
    - Width, for 35 um copper: w + t / pi * (1 + ln(2h / t)), the usual microstrip correction. We use it for both, and leave the gap as drawn.
      It is in https://courses.egr.uh.edu/ECE/ECE5317/Class%20Notes/Notes%2011%205317-6351%20Waveguiding%20Structures%20Part%206%20%28Planar%20Transmission%20Lines%29.pdf
    """
    width += 0.035 / math.pi * (1 + math.log(2 * height / 0.035))
    gap = max(gap, 0.02)
    k = width / (width + 2 * gap)
    k3 = math.tanh(math.pi * width / (4 * height)) / math.tanh(math.pi * (width + 2 * gap) / (4 * height))
    q = ratio(k3) / ratio(k)
    effective = (1 + er * q) / (1 + q)
    coplanar = 60 * math.pi / math.sqrt(effective) / (ratio(k) + ratio(k3))
    u = width / height
    effective = (er + 1) / 2 + (er - 1) / 2 / math.sqrt(1 + 12 / u)
    if u >= 1:
        strip = 120 * math.pi / math.sqrt(effective) / (u + 1.393 + 0.667 * math.log(u + 1.444))
    else:
        strip = 60 / math.sqrt(effective) * math.log(8 / u + u / 4)
    return min(coplanar, strip)


@functools.cache
def pair_impedance(width: float, gap: float, side: float, height: float, er: float, mask: bool = True) -> float:
    """Differential impedance of two equal tracks over a plane, with ground beside them, from a 2D field solution.

    It solves one half, with the middle between the tracks at 0 V. Copper is 35 um thick. The solder mask is JLCPCB's:
    er 3.8, 30 um thick on the laminate and 15 um on copper.
    """
    copper, on_board, on_copper, mask_er = 0.035, 0.03 if mask else 0.0, 0.015 if mask else 0.0, 3.8
    x0, x1, x2 = gap / 2, gap / 2 + width, gap / 2 + width + side
    top = height + copper
    air = 2 + 8 * max(height, gap / 2, side / 2)

    def lines(stops, finest):
        """Grid lines through these places, fine beside each and growing with distance."""
        out = [stops[0]]
        for a, b in zip(stops, stops[1:]):
            steps, step = [], finest
            while 2 * sum(steps) + 2 * step < b - a:
                steps.append(step)
                step *= 1.25
            left = (b - a) - 2 * sum(steps)
            parts = max(1, round(left / step))
            out += list(out[-1] + np.cumsum([*steps, *[left / parts] * parts, *steps[::-1]]))
        return np.array(out)
    xs = lines(sorted({0.0, x0, x1, x2, x2 + air / 2}), min(width, gap, side, height) / 25)
    ys = lines(sorted({0.0, height, height + max(on_board, 1e-9), top, top + max(on_copper, 1e-9), top + air} if mask else {0.0, height, top, top + air}), min(copper, height) / 8)
    mid_x, mid_y = (xs[1:] + xs[:-1]) / 2, (ys[1:] + ys[:-1]) / 2
    near = lambda v, low, high: (v > low - 1e-6) & (v < high + 1e-6)  # noqa: E731
    fixed = np.zeros((len(ys), len(xs)), bool)
    volts = np.zeros_like(fixed, float)
    fixed[0] = True
    fixed[:, 0] = True
    metal = near(ys, height, top)[:, None]
    fixed |= metal & (xs > x2 - 1e-6)[None]
    track = metal & near(xs, x0, x1)[None]
    fixed |= track
    volts[track] = 1.0

    def capacitance(filled: bool) -> float:
        cell = np.ones((len(mid_y), len(mid_x)))
        if filled:
            over_copper = near(mid_x, x0 - on_copper, x1 + on_copper) | (mid_x > x2 - on_copper)
            cell[(mid_y > height)[:, None] & (mid_y < height + on_board)[:, None] & np.ones_like(cell, bool)] = mask_er
            cell[((mid_y > height) & (mid_y < top + on_copper))[:, None] & over_copper[None]] = mask_er
            cell[mid_y < height] = er
        dx, dy = np.diff(xs), np.diff(ys)
        padded = np.pad(cell * dy[:, None], ((1, 1), (0, 0)))
        across = (padded[1:] + padded[:-1]) / 2 / dx[None]  # between neighbours in x, by row
        padded = np.pad(cell * dx[None], ((0, 0), (1, 1)))
        up = (padded[:, 1:] + padded[:, :-1]) / 2 / dy[:, None]  # between neighbours in y
        # Row by row: each row's unknowns depend only on the rows above and below it.
        carried, offset, kept = np.zeros((len(xs), len(xs))), np.zeros(len(xs)), []
        for j in range(len(ys)):
            below = up[j - 1] if j else np.zeros(len(xs))
            above = up[j] if j < len(up) else np.zeros(len(xs))
            total = below + above
            total[:-1] += across[j]
            total[1:] += across[j]
            matrix = np.diag(total) - np.diag(across[j], 1) - np.diag(across[j], -1) - below[:, None] * carried
            right = below * offset
            matrix[fixed[j]] = np.eye(len(xs))[fixed[j]]
            right[fixed[j]] = volts[j][fixed[j]]
            forward = np.diag(np.where(fixed[j], 0.0, above))
            solved = np.linalg.solve(matrix, np.column_stack([forward, right]))
            carried, offset = solved[:, :-1], solved[:, -1]
            kept.append((carried, offset))
        field = np.zeros_like(volts)
        field[-1] = kept[-1][1]
        for j in range(len(ys) - 2, -1, -1):
            field[j] = kept[j][0] @ field[j + 1] + kept[j][1]
        return 8.854e-12 * (np.sum(across * np.diff(field, axis=1) ** 2) + np.sum(up * np.diff(field, axis=0) ** 2))
    return 2 / (2.998e8 * math.sqrt(capacitance(True) * capacitance(False)))
