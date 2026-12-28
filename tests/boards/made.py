"""Boards made up in code, to test a check or to draw an example of what it passes and fails.

Nobody would build one: parts sit where the checks need them, and only the copper that matters is drawn.
"""

from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union

from pcb_checks.copper import Board, polygons
from pcb_checks.design import Design

STACK = [{"copper": "top"}, {"mm": 0.2104, "er": 4.4}, {"copper": "inner1"}, {"mm": 1.065, "er": 4.6}, {"copper": "inner2"},
         {"mm": 0.2104, "er": 4.4}, {"copper": "bottom"}]
WIDTH, GAP = 0.34, 0.3  # about 50 ohm on that stackup


class Spec:
    """A four-layer board as plain data, so that a fault is a small edit. A benchmark can add to it in its own class."""

    def __init__(self):
        self.parts = {}  # ref: [value, footprint, {pin: [net, x, y]}]
        self.empty = set()
        self.roles = {}
        self.lines = []  # net, x1, y1, x2, y2, width, layer
        self.vias = []  # ground vias
        self.no_ground = []  # layer, shape
        self.planes = []  # net, layer, shape
        self.power_vias = []  # net, x, y
        self.chips = {}  # what the checks may know of its chip

    def add(self, ref, value, pins, footprint="0402"):
        self.parts[ref] = [value, footprint, {str(k): list(v) for k, v in pins.items()}]

    def two(self, ref, value, a, b, x, y, dx=0.0, dy=0.0, footprint="0402"):
        """A two-pin part with its first pad at x, y."""
        self.add(ref, value, {1: (a, x, y), 2: (b, x + dx, y + dy)}, footprint)

    def make(self, *files) -> Design:
        return Design(*files, STACK, self.chips)

    def finish_ground(self, ground):
        """Any change to the ground on top that the parts need."""
        return ground

    def ground_tracks(self) -> list:
        """Ground tracks on top, for a picture to show apart from the ground around them."""
        return []

    def design(self) -> Design:
        pads = [{"ref": ref, "pin": pin, "net": net, "x": x, "y": y, "side": "top"}
                for ref, (_, _, pins) in self.parts.items() for pin, (net, x, y) in pins.items()]
        bom = {ref: {"ref": ref, "value": value, "footprint": footprint} for ref, (value, footprint, _) in self.parts.items() if ref not in self.empty}
        board = Board.__new__(Board)
        board.outline, board.npth = box(-20, -50, 90, 30), []
        board.tracks = [(layer, x1, y1, x2, y2, w) for _, x1, y1, x2, y2, w, layer in self.lines]
        board.holes = [(x, y, 0.3) for x, y in [*self.vias, *(v[1:] for v in self.power_vias)]]
        signals = {layer: [] for layer in ("top", "inner1", "inner2", "bottom")}
        for net in {line[0] for line in self.lines}:
            for layer in signals:
                shapes = [LineString([(x1, y1), (x2, y2)]).buffer(w / 2) for n, x1, y1, x2, y2, w, where in self.lines if n == net and where == layer]
                if layer == "top" and shapes:
                    shapes += [Point(p["x"], p["y"]).buffer(0.12) for p in pads if p["net"] == net]
                if shapes:
                    signals[layer].append(unary_union(shapes))
        for net, layer, shape in self.planes:
            others = [*self.vias, *(v[1:] for v in self.power_vias if v[0] != net)]
            signals[layer].append(shape.difference(unary_union([Point(v).buffer(0.45) for v in others])))
        board.copper = {}
        for layer, shapes in signals.items():
            ground = board.outline.buffer(-0.3)
            if shapes:
                ground = ground.difference(unary_union(shapes).buffer(GAP))
            if layer == "top":
                ground = ground.difference(box(-3.2, -3.2, 3.2, 3.2)).union(box(-2.45, -2.45, 2.45, 2.45))
                ground = self.finish_ground(ground)
            for where, shape in self.no_ground:
                if where == layer:
                    ground = ground.difference(shape)
            if self.power_vias:
                ground = ground.difference(unary_union([Point(x, y).buffer(0.45) for _, x, y in self.power_vias]))
            board.copper[layer] = [p for s in shapes for p in polygons(s)] + polygons(ground)
        board._connect()
        return self.make(pads, bom, self.roles, board)


# ---- edits that make one fault: each gives a function that changes a Spec ----

def net(ref, pin, new):
    def edit(s):
        s.parts[ref][2][str(pin)][0] = new
    return edit


def value(ref, new):
    def edit(s):
        s.parts[ref][0] = new
    return edit


def remove(*refs):
    def edit(s):
        for ref in refs:
            del s.parts[ref]
    return edit


def move(ref, dx, dy):
    def edit(s):
        for pin in s.parts[ref][2].values():
            pin[1] += dx
            pin[2] += dy
    return edit


def each(*edits):
    def edit(s):
        for e in edits:
            e(s)
    return edit


def rail(old, new):
    def edit(s):
        for _, _, pins in s.parts.values():
            for pin in pins.values():
                pin[0] = new if pin[0] == old else pin[0]
    return edit


def line(*entry):
    return lambda s: s.lines.append(entry)


def widen(name, width):
    def edit(s):
        s.lines = [(*l[:5], width, l[6]) if l[0].startswith(name) else l for l in s.lines]
    return edit


def no_line(name):
    def edit(s):
        s.lines = [l for l in s.lines if l[0] != name]
    return edit


def cut(layer, shape):
    return lambda s: s.no_ground.append((layer, shape))


def fit(*refs):
    return lambda s: s.empty.difference_update(refs)


def fit_none(*refs):
    return lambda s: s.empty.update(refs)


def renamed(old, new):
    def edit(s):
        s.parts[new] = s.parts.pop(old)
    return edit
