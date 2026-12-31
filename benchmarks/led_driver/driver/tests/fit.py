"""Whether a board fits where the brief says, and whether its connectors have the right pins. Used by score.py here, and by scoring/check_driver.py."""

import math

from shapely.geometry import Point, box

HOLES = (50.0, 30.0)  # mm between the mounting holes' centres
EDGE = 3.0  # from a hole's centre to the edge of the 56 x 36 mm rectangle
HOLE = (3.0, 3.6)  # smallest and largest diameter for an M3 screw
PLACED = 0.2  # how far off a hole may be
DRAWN = 0.15  # allowed over the rectangle, as board.outline is measured to the outside of its drawn line
CONNECTORS = {"input": (3.96, ("vin", "gnd")), "pwm": (2.0, ("pwm", "gnd")), "output": (3.96, ("led_plus", "led_minus"))}


def mounting(board) -> list[tuple[float, float]]:
    """The four mounting holes, or nothing if there aren't four in the right pattern, either way round."""
    found = [(x, y) for x, y, d in (*board.holes, *board.npth) if HOLE[0] <= d <= HOLE[1]]
    for x, y in found:
        for w, h in (HOLES, HOLES[::-1]):
            four = [min(found, key=lambda at: math.dist(at, corner)) for corner in ((x, y), (x + w, y), (x, y + h), (x + w, y + h))]
            if all(math.dist(at, corner) <= PLACED for at, corner in zip(four, ((x, y), (x + w, y), (x, y + h), (x + w, y + h)))):
                return four
    return []


def fits(board, edge=None) -> tuple[bool, str]:
    """edge: the board's shape from pcb_checks.layout.board_edge, which score.py can't import in its container. Without it, board.outline is near enough."""
    edge = edge or board.outline
    x0, y0, x1, y1 = edge.bounds
    size = f"the board is {x1 - x0:.1f} x {y1 - y0:.1f} mm"
    if not (four := mounting(board)):
        sizes = sorted({round(d, 2) for *_, d in (*board.holes, *board.npth)})
        return False, f"{size}, with no four M3 holes 50 x 30 mm apart. Hole sizes: {sizes}"
    xs, ys = zip(*four)
    reach = EDGE + DRAWN
    allowed = box(min(xs) - reach, min(ys) - reach, max(xs) + reach, max(ys) + reach)
    if not allowed.buffer(0.01).contains(edge):
        return False, f"{size} and reaches outside the 56 x 36 mm rectangle around its mounting holes"
    if broken := [at for at in four if not edge.contains(Point(at).buffer(HOLE[0] / 2))]:
        return False, f"{size}, and the mounting holes at {broken} aren't whole"
    return True, f"{size}, with four M3 holes in the right places"


def pinout(design: dict, pads: list[dict]) -> list[str]:
    """What is wrong with the connectors. pads: ref, pin, net, x, y and side of each."""
    wrong, nets = [], design["nets"]
    for name, (pitch, wanted) in CONNECTORS.items():
        ref = design["connectors"][name]
        own = {p["pin"]: p for p in pads if p["ref"] == ref}
        if not {"1", "2"} <= own.keys():
            wrong.append(f"{name}: {ref} has no pins 1 and 2")
            continue
        for pin, net in zip("12", wanted):
            if own[pin]["net"] != nets[net]:
                wrong.append(f"{name}: {ref} pin {pin} is on {own[pin]['net'] or 'no net'}, not {nets[net]}")
        if abs((apart := math.dist(*((own[p]["x"], own[p]["y"]) for p in "12"))) - pitch) > 0.05:
            wrong.append(f"{name}: {ref}'s pins are {apart:.2f} mm apart, not {pitch}")
        if any(own[p]["side"] != "through" for p in "12"):
            wrong.append(f"{name}: {ref} isn't through-hole")
    return wrong
