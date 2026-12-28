"""An nRF5340 receiver that passes every check in check_design.py, and copies of it with one known fault each.

It isn't a design to build: parts sit where the checks need them, and only the RF, crystal and ground copper is drawn.
"""

import copy
import math
import sys
from pathlib import Path

from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scoring"))

from check_design import Design  # noqa: E402
from pcb_checks.copper import Board, polygons  # noqa: E402
from pcb_checks.parts import MODULES, NRF_PINS  # noqa: E402

AQFN, AQFN_GPIO, VDD, TO_GROUND = (NRF_PINS["nRF5340"][k] for k in ("pins", "gpio", "vdd", "to_ground"))

LETTERS = "A B C D E F G H J K L M N P R T U V W Y AA AB AC AD AE AF AG AH AJ AK AL".split()
STACK = [{"copper": "top"}, {"mm": 0.2104, "er": 4.4}, {"copper": "inner1"}, {"mm": 1.065, "er": 4.6}, {"copper": "inner2"},
         {"mm": 0.2104, "er": 4.4}, {"copper": "bottom"}]
WIDTH, GAP = 0.34, 0.3  # about 50 ohm on that stackup


def place(pin: str) -> tuple[float, float]:
    letters = pin.rstrip("0123456789")
    return round((int(pin[len(letters):]) - 16) * 0.2, 3), round((15 - LETTERS.index(letters)) * 0.2, 3)


class Spec:
    """A board as plain data, so that a fault is a small edit."""

    def __init__(self):
        self.parts = {}  # ref: [value, footprint, {pin: [net, x, y]}]
        self.empty = set()
        self.roles = {}
        self.lines = []  # net, x1, y1, x2, y2, width, layer
        self.vias = []  # ground vias
        self.no_ground = []  # layer, shape
        self.planes = []  # net, layer, shape
        self.power_vias = []  # net, x, y
        self.array = {}
        self.join_j31 = True

    def add(self, ref, value, pins, footprint="0402"):
        self.parts[ref] = [value, footprint, {str(k): list(v) for k, v in pins.items()}]

    def two(self, ref, value, a, b, x, y, dx=0.0, dy=0.0, footprint="0402"):
        """A two-pin part with its first pad at x, y."""
        self.add(ref, value, {1: (a, x, y), 2: (b, x + dx, y + dy)}, footprint)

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
                ground = self.matching_ground(ground)
            for where, shape in self.no_ground:
                if where == layer:
                    ground = ground.difference(shape)
            if self.power_vias:
                ground = ground.difference(unary_union([Point(x, y).buffer(0.45) for _, x, y in self.power_vias]))
            board.copper[layer] = [p for s in shapes for p in polygons(s)] + polygons(ground)
        board._connect()
        return Design(pads, bom, self.roles, board, self.array)

    def matching_ground(self, ground):
        """The first matching capacitor's ground pad joins J31 and nothing else."""
        if "C1" not in self.parts or "J31" not in self.parts.get("U1", ["", "", {}])[2]:
            return ground
        _, x, y = self.parts["C1"][2]["2"]
        jx, jy = place("J31")
        island = Point(x, y).buffer(0.2)
        ground = ground.difference(island.buffer(0.2).union(LineString([(x, y), (jx, jy)]).buffer(0.25)))
        joined = LineString([(jx, jy), (x, y)]).buffer(0.06)
        inside = LineString([(jx, jy), (2.2, jy)]).buffer(0.06)
        return unary_union([ground, island, inside, *([joined] if self.join_j31 else [])])


def capacitor_via(s, ref):
    """On the track from the chip, just before the capacitor."""
    return tuple(round(v * 0.9, 3) for v in s.parts[ref][2]["1"][1:])


def good() -> Spec:
    s = Spec()
    chip = {p: "3V3" for p in VDD} | {p: "GND" for p in TO_GROUND}
    chip |= {AQFN[n]: net for n, net in {
        "VDDH": "3V3", "VBUS": "NRF_VBUS", "DECUSB": "DECUSB", "DECN": "DECN", "DECA": "DECA", "DECD": "DECD", "DECR": "DECR", "DECRF": "DECR",
        "DCC": "DCC", "DCCD": "DCCD", "DCCH": "", "D+": "USB_P", "D-": "USB_N", "XC1": "XC1", "XC2": "XC2", "ANT": "ANT",
        "SWDCLK": "SWDCLK", "SWDIO": "SWDIO", "RESET": "RESET"}.items()}
    chip |= dict(zip(AQFN_GPIO[20:28], ("CTL1", "CTL2", "CTL3", "CTL4", "UART_A", "UART_B", "", "")))
    pins = {p: (chip.get(p, ""), *place(p)) for p in (*VDD, *TO_GROUND, *AQFN.values(), *AQFN_GPIO)}
    s.add("U1", "nRF5340-QKAA", pins | {"104": ("GND", 0, 0)}, "aQFN94")

    beside_capacitors = []

    def beside(ref, value, pin, net, other="GND", out=1.6, footprint="0402"):
        x, y = place(pin)
        dx, dy = (0, 1) if y > 2.7 else (0, -1) if y < -2.7 else (1, 0) if x > 0 else (-1, 0)
        s.two(ref, value, net, other, x + dx * out, y + dy * out, dx * 0.6, dy * 0.6, footprint)
        s.lines.append((net, x, y, x + dx * out, y + dy * out, 0.15, "top"))
        beside_capacitors.append((round(x + dx * (out + 1.2), 3), round(y + dy * (out + 1.2), 3)))
    for ref, value, pin, net in (
            ("C2", "1.0uF", "A19", "3V3"), ("C16", "1.0uF", "B8", "3V3"), ("C8", "100nF", "B28", "3V3"), ("C9", "100nF", "E31", "3V3"), ("C10", "100nF", "AL25", "3V3"),
            ("C11", "100nF", "AL11", "3V3"), ("C12", "100nF", "AG1", "3V3"), ("C13", "100nF", "U1", "3V3"), ("C14", "100nF", "C1", "3V3"),
            ("C15", "100nF", "AJ31", "3V3"), ("C3", "1.0uF", "A27", "DECR"), ("C4", "2.2nF", "G31", "DECR"), ("C5", "1.0uF", "A15", "DECD"),
            ("C6", "100nF", "A23", "DECN"), ("C7", "1.0uF", "A13", "DECA"), ("C17", "4.7uF", "A5", "NRF_VBUS"), ("C18", "4.7uF", "B6", "DECUSB")):
        beside(ref, value, pin, net)
    s.two("L2", "10uH 100mA", "DCC", "DECR", 1.0, 6.0, 1.0)
    s.two("L3", "10uH 100mA", "DCCD", "DECD", -1.5, 6.0, 1.0)
    s.two("R1", "2.2R", "VBUS", "NRF_VBUS", -4.0, 6.0, 1.0)
    s.add("X1", "32MHz 8pF", {1: ("XC1", 5.2, 3.0), 2: ("GND", 6.6, 3.0), 3: ("XC2", 5.2, 4.2), 4: ("GND", 6.6, 4.2)}, "2016")
    for net, (x, y) in (("XC1", (5.2, 3.0)), ("XC2", (5.2, 4.2))):
        s.lines.append((net, *place(AQFN[net]), x, y, 0.12, "top"))

    # The matching network, the line to the switch, and the choice between radio and VNA.
    ax, ay = place(AQFN["ANT"])
    s.two("C1", "0.7pF", "ANT", "GND", 4.2, ay, 0, 0.7, "0201")
    s.two("L1", "2.2nH", "ANT", "RF", 5.2, ay, 0.8, 0, "0201")
    s.two("C21", "", "RF", "GND", 7.0, ay, 0, -0.9, "0201")
    s.empty.add("C21")
    s.lines += [("ANT", ax, ay, 5.2, ay, 0.15, "top"), ("RF", 6.0, ay, 20.0, ay, WIDTH, "top")]
    s.two("R20", "0R", "RF", "COMMON", 20.0, ay, 1.0)
    s.two("R21", "0R", "VNA", "COMMON", 21.0, ay + 2.0, 0, -1.0)
    s.empty.add("R21")
    s.lines.append(("COMMON", 21.0, ay, 30.0, ay, WIDTH, "top"))
    s.add("J3", "SMA", {1: ("VNA", 21.0, 12.0), 2: ("GND", 23.0, 12.0)}, "SMA")

    # One 8-way switch for four antennas.
    switch = {"C": ("COMMON", 30.0, ay), "V": ("3V3", 31, ay + 2), "G": ("GND", 31, ay)}
    for i in range(1, 5):
        y = -10.0 - 8 * i
        x = 30.0 + 2 * i
        switch[str(i)] = (f"SW{i}", x, ay - 2)
        s.lines.append((f"SW{i}", x, ay - 2, x, y, WIDTH, "top"))
        s.lines.append((f"SW{i}", x, y, 60.0, y, WIDTH, "top"))
        s.two(f"C3{i}", "10pF", f"SW{i}", f"FEED{i}", 60.0, y, 1.0)
        s.two(f"C4{i}", "", f"FEED{i}", "GND", 62.0, y, 0, 1.0)
        s.empty.add(f"C4{i}")
        s.lines.append((f"FEED{i}", 61.0, y, 62.0, y, WIDTH, "top"))
        s.two(f"R3{i}", "100R", f"CTL{i}", f"V{i}", 32.0, 10.0 + i, 1.0)
        switch[f"V{i}"] = (f"V{i}", 31.0, 3.0 + i)
        s.add(f"JP{i}", "jumper", {1: ("3V3", 36, 10 + i), 2: (f"V{i}", 37, 10 + i), 3: ("GND", 38, 10 + i)}, "header")
    s.add("U3", "SP8T", switch, "QFN")
    s.array = {"stackup": STACK, "antennas": [{"name": f"A{i}", "feed": [f"C3{i}", "2"], "switch": ["U3", str(i)]} for i in range(1, 5)]}

    # ESP32-C3, USB-C, the two inputs and the debug port.
    nets = {"3V3": "3V3", "EN": "EN", "IO9": "BOOT", "IO8": "IO8", "IO2": "IO2", "IO4": "UART_A", "IO5": "UART_B", "RXD": "RX0", "TXD": "TX0"}
    s.add("U2", "ESP32-C3-WROOM-02", {p: (nets.get(n, ""), -15.0, 20.0 - 1.5 * int(p)) for n, p in MODULES["wroom02"].items()} | {"9": ("GND", -15, 3), "19": ("GND", -10, 8)}, "module")
    s.two("C50", "10uF", "3V3", "GND", -13.5, 18.5, 1.0)
    s.two("C51", "100nF", "3V3", "GND", -13.5, 17.0, 1.0)
    s.two("C52", "1uF", "EN", "GND", -12, 15, 1.0)
    for i, net in enumerate(("EN", "BOOT", "IO8", "IO2")):
        s.two(f"R5{i}", "10k", net, "3V3", -11, 12 - i, 1.0)
    s.add("SW1", "button", {1: ("BOOT", -8, 12), 2: ("GND", -6, 12)}, "button")
    s.add("J4", "header", {1: ("TX0", -8, 20), 2: ("RX0", -8, 22), 3: ("GND", -8, 24)}, "header")
    s.add("J1", "USB-C", {"A1B12": ("GND", -12, -15), "A4B9": ("VBUS", -11, -15), "A5": ("CC1", -10, -15), "B5": ("CC2", -9, -15), "A6": ("USB_P", -8, -15),
                          "B6": ("USB_P", -7, -15), "A7": ("USB_N", -7.5, -15), "B7": ("USB_N", -6.5, -15), "B4A9": ("VBUS", -5, -15), "B1A12": ("GND", -4, -15)}, "USB-C")
    s.two("R2", "5.1k", "CC1", "GND", -10, -12, 1.0)
    s.two("R3", "5.1k", "CC2", "GND", -10, -11, 1.0)
    s.add("U4", "USBLC6-2SC6", {1: ("USB_P", -8, -12), 2: ("GND", -7, -12), 3: ("USB_N", -6, -12), 5: ("VBUS", -7, -11)}, "SOT-23-6")
    s.add("J2", "5V input", {1: ("VIN", 0, -15), 2: ("GND", 2, -15)}, "terminal")
    s.add("D1", "SS14", {1: ("5V", -3, -10), 2: ("VBUS", -3, -12)}, "SMA")
    s.add("D2", "SS14", {1: ("5V", 0, -10), 2: ("VIN", 0, -12)}, "SMA")
    s.two("C53", "10uF", "5V", "GND", 3, -10, 1.0)
    s.add("U5", "AP7361C-33", {1: ("5V", 5, -10), 2: ("GND", 6, -10), 3: ("3V3", 7, -10)}, "SOT-223")
    s.add("J5", "SWD", {1: ("3V3", 10, 20), 2: ("SWDIO", 11.3, 20), 3: ("GND", 12.6, 20), 4: ("SWDCLK", 13.9, 20)}, "header")

    # 3.3 V on the third layer, from the regulator to every supply pin and capacitor.
    s.planes.append(("3V3", "inner2", unary_union([box(-7, -7, 3.3, 7), box(2, -11, 7.6, -6)])))
    s.power_vias += [("3V3", *place(p)) for p in (*VDD, AQFN["VDDH"])] + [("3V3", 7, -10)]
    s.power_vias += [("3V3", *capacitor_via(s, ref)) for ref in ("C2", "C16", "C8", *(f"C{i}" for i in range(10, 16)))]  # C9 is beyond the plane

    s.roles = {"mcu": "U1", "wifi": "U2", "usb": "J1", "power_input": "J2", "vna": "J3", "switches": ["U3"]}
    keep = unary_union([LineString([(x1, y1), (x2, y2)]).buffer(w / 2 + GAP + 0.35) for _, x1, y1, x2, y2, w, _ in s.lines])
    keep = keep.union(box(-3.6, -3.6, 5.0, 3.6))
    keep = keep.union(unary_union([Point(x, y).buffer(0.7) for _, _, pins in s.parts.values() for net, x, y in pins.values() if net != "GND"]))
    grid = [(x, y) for i in range(37) for j in range(27) if not keep.contains(Point(x := -19 + 3 * i, y := -49 + 3 * j))]
    beside_line = [(6.5 + 2.5 * i, ay + side * (WIDTH / 2 + GAP + 0.4)) for i in range(10) for side in (1, -1)]
    beside_line = [(x, y) for x, y in beside_line if not 19.4 < x < 21.6 and math.dist((x, y), (7.0, ay - 0.9)) > 0.4]
    s.vias = beside_capacitors + grid + beside_line + [(-1.5 + i, -1.5 + j) for i in range(4) for j in range(4)]
    return s


# ---- one fault each: name -> (edit, {item: answer it should then get}) ----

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


def cut_power(*refs, pin=None):
    """Without the vias from the 3.3 V plane to these capacitors, and to this pin of the chip."""
    def edit(s):
        gone = [capacitor_via(s, ref) for ref in refs] + ([place(pin)] if pin else [])
        s.power_vias = [v for v in s.power_vias if v[1:] not in gone]
    return edit


def cut(layer, shape):
    return lambda s: s.no_ground.append((layer, shape))


def fit(*refs):
    return lambda s: s.empty.difference_update(refs)


def fit_none(*refs):
    return lambda s: s.empty.update(refs)


def fewer_pad_vias(count):
    def edit(s):
        s.vias = s.vias[:-16] + s.vias[-count:]
    return edit


def shift_register(s):
    """The switch's control lines come from another chip."""
    s.add("U6", "74HC595", {i: (f"CTL{i}", 28 + i, 14) for i in range(1, 5)}, "SOIC")
    for pin in s.parts["U1"][2].values():
        pin[0] = "" if pin[0].startswith("CTL") else pin[0]


def many_lines(s):
    """Ten control lines, each with its own GPIO."""
    free = [p for p in AQFN_GPIO if not s.parts["U1"][2][p][0]]
    for i, pin in enumerate(free[:6], start=5):
        s.parts["U1"][2][pin][0] = f"CTL{i}"
        s.parts["U3"][2][f"V{i}"] = [f"CTL{i}", 31.0, 3.0 + i]
        s.add(f"JP{i}", "jumper", {1: ("3V3", 36, 10 + i), 2: (f"CTL{i}", 37, 10 + i), 3: ("GND", 38, 10 + i)}, "header")


def clocked(s):
    """A gate would be allowed here, but a flip-flop isn't."""
    inverter(s)
    s.parts["U7"][0] = "SN74LVC1G74"


def inverter(s):
    """Control 4 is the inverse of control 3, made by a gate."""
    s.add("U7", "SN74LVC1G04", {1: ("CTL3", 30, 14), 2: ("GND", 30, 15), 3: ("CTL4", 31, 14), 4: ("3V3", 31, 15)}, "SOT-353")
    for pin in s.parts["U1"][2].values():
        pin[0] = "" if pin[0] == "CTL4" else pin[0]


def decoder(s):
    """Two GPIOs make four control lines."""
    s.add("U7", "74HC238", {1: ("A1", 29, 14), 2: ("A2", 30, 14)} | {10 + i: (f"CTL{i}", 28 + i, 16) for i in range(1, 5)}, "SOIC")
    names = iter(("A1", "A2", "", ""))
    for pin in s.parts["U1"][2].values():
        pin[0] = next(names) if pin[0].startswith("CTL") else pin[0]


def filtered(s):
    for i in range(1, 5):
        s.two(f"C8{i}", "100pF", f"V{i}", "GND", 33.5, 10 + i, 1.0)


def like_voltages(s):
    for i in range(1, 5):
        rail(f"V{i}", f"SW1V{i}")(s)
        rail(f"CTL{i}", f"RF_SW1V{i}")(s)


def behind_decoder(edit):
    return each(decoder, edit)


def ti_decoder(s):
    decoder(s)
    s.parts["U7"][0] = "CD74HC238E"


def filtered_10nf(s):
    for i in range(1, 5):
        s.two(f"C8{i}", "10nF", f"V{i}", "GND", 33.5, 10 + i, 1.0)


def only_protection_on_swd(s):
    del s.parts["J5"]
    s.add("TVS1", "SP0503", {1: ("SWDIO", 10, 20), 2: ("SWDCLK", 11, 20), 3: ("GND", 12, 20)}, "SOT-143")


def jumper_centred_on_vna(s):
    solder_jumper(s)
    pins = s.parts["JP9"][2]
    pins["2"][0], pins["3"][0] = "VNA", "COMMON"


def nine_lines(s):
    free = [p for p in AQFN_GPIO if not s.parts["U1"][2][p][0]]
    for i, pin in enumerate(free[:5], start=5):
        s.parts["U1"][2][pin][0] = f"CTL{i}"
        s.parts["U3"][2][f"V{i}"] = [f"CTL{i}", 31.0, 3.0 + i]
        s.add(f"JP{i}", "jumper", {1: ("3V3", 36, 10 + i), 2: (f"CTL{i}", 37, 10 + i), 3: ("GND", 38, 10 + i)}, "header")


def solder_jumper(s):
    del s.parts["R20"], s.parts["R21"]
    s.empty.discard("R21")
    s.add("JP9", "SolderJumper_3", {1: ("RF", 20.0, ANT_Y), 2: ("COMMON", 21.0, ANT_Y), 3: ("VNA", 21.0, ANT_Y + 1)}, "SolderJumper-3")


def renamed(old, new):
    def edit(s):
        s.parts[new] = s.parts.pop(old)
    return edit


def unused_pins_left_out(s):
    """The brief asks for netlist rows only for pads that are on a net."""
    s.parts["U1"][2] = {p: v for p, v in s.parts["U1"][2].items() if v[0]}


def cut_j31(s):
    x, y = place("J31")
    s.no_ground.append(("top", box(2.6, y - 0.3, 2.8, y + 0.3)))


def own_via(s):
    _, x, y = s.parts["C1"][2]["2"]
    s.vias.append((x, y))


def unjoined(s):
    s.join_j31 = False


def small_parts(s):
    for i in range(1, 5):
        s.parts[f"C3{i}"][1] = "0201"


ANT_Y = place(AQFN["ANT"])[1]
FAULTS = {
    "a VDD pin left open": (net("U1", "AC1", ""), {"supply_mode": "no"}),
    "VDDH left open": (net("U1", "E1", ""), {"supply_mode": "no"}),
    "5 V on VDD": (rail("3V3", "5V0"), {"supply_mode": "no", "wifi_supply": "no", "wifi_link": "yes"}),
    "DECN capacitor missing": (remove("C6"), {"dec_pins": "no", "capacitor_placement": "no"}),
    "DECA capacitor too small": (value("C7", "100nF"), {"dec_pins": "partial"}),
    "DECRF not joined to DECR": (each(net("U1", "G31", "DECRF"), net("C4", 1, "DECRF")), {"dec_pins": "no"}),
    "DECN joined to a GPIO": (net("U1", AQFN_GPIO[30], "DECN"), {"dec_pins": "no"}),
    "DC/DC inductor rated at 5 mA": (value("L2", "10uH 5mA"), {"dcdc": "partial"}),
    "J31 cut from the die pad": (cut_j31, {"rf_match_ground": "no"}),
    "slot in the ground under the RF line": (each(*(cut(n, box(12, -4, 13.1, 6)) for n in ("inner1", "inner2", "bottom"))), {"rf_clear_below": "no"}),
    "track under the RF line beyond a solder link": (each(renamed("R20", "JP20"), line("CTL2", 25, -4, 25, 8, 0.2, "inner1")), {"rf_clear_below": "no"}),
    "a flip-flop drives the switch": (clocked, {"antenna_control": "no"}),
    "DECD tied to 3.3 V": (each(rail("DECD", "3V3"), lambda s: setattr(s, "lines", [("3V3", *n[1:]) if n[0] == "DECD" else n for n in s.lines])), {"dec_pins": "no"}),
    "DC/DC inductor of 1 uH": (value("L2", "1uH"), {"dcdc": "partial"}),
    "DC/DC outputs swapped": (each(net("L2", 2, "DECD"), net("L3", 2, "DECR")), {"dcdc": "no"}),
    "two capacitors short on VDD": (remove("C11", "C12"), {"vdd_capacitors": "partial"}),
    "half the VDD capacitors missing": (remove("C8", "C9", "C10", "C11", "C12"), {"vdd_capacitors": "partial", "capacitor_placement": "partial"}),
    "most VDD capacitors missing": (remove("C8", "C9", "C10", "C11", "C12", "C13", "C14"), {"vdd_capacitors": "no", "capacitor_placement": "no"}),
    "crystal capacitors of 100 pF": (lambda s: [s.two(f"C6{i}", "100pF", f"XC{i}", "GND", 9, 3 + i, 1.0) for i in (1, 2)], {"hfxo_crystal": "no", "hfxo_load": "no"}),
    "DEC capacitor 6 mm away": (move("C5", 0, 5), {"capacitor_placement": "no"}),
    "DEC capacitor joined by no track": (no_line("DECA"), {"capacitor_placement": "partial"}),
    "VDD capacitors joined by no track": (no_line("3V3"), {"capacitor_placement": "partial"}),
    "capacitors share ground vias": (lambda s: setattr(s, "vias", s.vias[:17:4] + [v for v in s.vias[17:] if math.hypot(*v) > 9 or max(map(abs, v)) < 2]), {"capacitor_placement": "partial"}),
    "3.3 V plane with one via for all the capacitors": (cut_power("C16", "C8", *(f"C{i}" for i in range(10, 16))), {"capacitor_placement": "partial"}),
    "a VDD pin and its capacitor not joined to 3.3 V": (cut_power("C12", pin="AG1"), {"supply_mode": "no", "capacitor_placement": "no"}),
    "a stub on one crystal track": (line("XC2", 5.2, 4.2, 4.0, 5.0, 0.12, "top"), {"hfxo_layout": "partial"}),
    "DEC capacitor 12 mm away": (move("C5", 0, 11), {"capacitor_placement": "no"}),
    "no resistor on VBUS": (each(rail("NRF_VBUS", "VBUS"), remove("R1")), {"usb_supply": "partial"}),
    "VBUS pin open": (net("U1", "A5", ""), {"usb_supply": "no"}),
    "D+ and D- swapped": (each(net("U1", "B2", "USB_N"), net("U1", "B4", "USB_P")), {"usb_data": "no"}),
    "one D+ contact open": (net("J1", "B6", ""), {"usb_data": "partial"}),
    "extra pull-up on D+": (lambda s: s.two("R9", "1.5k", "USB_P", "3V3", -5, -10, 1.0), {"usb_data": "no"}),
    "no 32 MHz crystal": (remove("X1"), {"hfxo_crystal": "no", "hfxo_layout": "no"}),
    "16 MHz crystal": (value("X1", "16MHz 8pF"), {"hfxo_crystal": "no"}),
    "wrong crystal capacitors": (lambda s: [s.two(f"C6{i}", "22pF", f"XC{i}", "GND", 9, 3 + i, 1.0) for i in (1, 2)], {"hfxo_load": "no"}),
    "one crystal capacitor": (lambda s: s.two("C61", "12pF", "XC1", "GND", 8, 4, 1.0), {"hfxo_load": "no"}),
    "signal under the crystal": (line("CTL1", 4.0, 3.6, 9.0, 3.6, 0.15, "inner1"), {"hfxo_layout": "partial", "ground_plane": "yes"}),
    "32 kHz crystal on other pins": (lambda s: s.add("X2", "32.768kHz", {1: ("CTL1", -6, -4), 2: ("CTL2", -6, -5)}, "2012"), {"lfxo": "no"}),
    "series capacitor in place of the matching inductor": (each(remove("L1"), lambda s: s.two("C70", "2.2pF", "ANT", "RF", 5.2, ANT_Y, 0.8)), {"rf_match": "no", "rf_match_layout": "no", "rf_line": "no", "rf_clear_below": "no"}),
    "matching inductor of 4.7 nH": (value("L1", "4.7nH"), {"rf_match": "partial"}),
    "no place for the last matching part": (remove("C21"), {"rf_match": "partial", "rf_match_layout": "partial"}),
    "matching capacitor has its own via": (own_via, {"rf_match_ground": "partial"}),
    "matching capacitor doesn't join J31": (unjoined, {"rf_match_ground": "no"}),
    "matching parts spread out": (move("L1", 3, 0), {"rf_match_layout": "partial"}),
    "track between the RF line and its ground": (line("CTL2", 12, -4, 12, 8, 0.2, "inner1"), {"rf_clear_below": "no"}),
    "RF line too wide": (widen("RF", 1.0), {"rf_line": "no"}),
    "no ground vias beside the RF line": (lambda s: setattr(s, "vias", [v for v in s.vias if abs(v[1] - ANT_Y) > 3.6 or v[0] < 6]), {"rf_line": "partial"}),
    "ten vias in the die pad": (fewer_pad_vias(10), {"die_pad_vias": "partial"}),
    "four vias in the die pad": (fewer_pad_vias(4), {"die_pad_vias": "no"}),
    "one N.C. pin not grounded": (net("U1", "H2", ""), {"nc_pins": "partial"}),
    "ground cut away under the chip": (each(*(cut(n, box(-4, -4, 3, 6)) for n in ("inner1", "inner2", "bottom"))), {"ground_plane": "no"}),
    "few ground vias": (lambda s: setattr(s, "vias", [v for v in s.vias if v[0] < 30]), {"ground_plane": "partial"}),
    "no debug connector": (remove("J5"), {"debug_port": "no"}),
    "debug connector without VDD": (net("J5", 1, ""), {"debug_port": "partial"}),
    "a shift register drives the switch": (shift_register, {"antenna_control": "no"}),
    "ten control lines": (many_lines, {"antenna_control": "no"}),
    "ESP32-C3 has no 10 uF": (remove("C50"), {"wifi_capacitors": "no"}),
    "EN floating": (remove("R50", "C52"), {"wifi_enable": "no"}),
    "EN without a capacitor": (remove("C52"), {"wifi_enable": "partial"}),
    "GPIO8 without a pull-up": (remove("R52"), {"wifi_boot": "partial"}),
    "no way to pull GPIO9 low": (remove("SW1"), {"wifi_boot": "no"}),
    "no programming connection": (remove("J4"), {"wifi_programming": "no"}),
    "one-way link to the ESP32-C3": (net("U2", "4", ""), {"wifi_link": "no"}),
    "CC contacts share a resistor": (each(rail("CC2", "CC1"), remove("R3")), {"usbc_cc": "no"}),
    "wrong CC resistor": (value("R2", "10k"), {"usbc_cc": "no"}),
    "no USB protection": (remove("U4"), {"usb_protection": "no"}),
    "USB protection far away": (move("U4", 0, 20), {"usb_protection": "partial"}),
    "the two 5 V inputs joined": (each(remove("D1", "D2"), rail("VIN", "5V"), rail("VBUS", "5V")), {"two_supplies": "no", "usb_supply": "partial"}),
    "feed tracks too narrow": (widen("SW", 0.12), {"feed_lines": "no"}),
    "antenna without tuning parts": (each(remove("C31", "C41"), rail("FEED1", "SW1"), lambda s: s.array["antennas"][0].update(feed=["U3", "1"])), {"tuning_parts": "no"}),
    "tuning parts too small": (small_parts, {"tuning_parts": "partial"}),
    "radio and VNA both connected": (fit("R21"), {"vna_link": "no"}),
    "long stub at the VNA link": (move("R21", 6, 0), {"vna_link": "partial"}),
    "three-pad jumper with the VNA in the middle": (jumper_centred_on_vna, {"vna_link": "no"}),
    "a control line without a jumper": (remove("JP3"), {"manual_select": "no"}),
}


# Sound designs that differ from good(), with any answer that should change.
VARIANTS = {
    "a gate makes a control line": (inverter, {}),
    "a decoder makes the control lines": (decoder, {}),
    "filtered control lines": (filtered, {}),
    "a TI decoder makes the control lines": (ti_decoder, {}),
    "decoder lines named like voltages": (behind_decoder(like_voltages), {}),
    "control lines with 10 nF filters": (filtered_10nf, {}),
    "decoder lines with 10 nF filters": (behind_decoder(filtered_10nf), {}),
    "only a protection part on the debug lines": (only_protection_on_swd, {"debug_port": "left"}),
    "control lines named like voltages": (like_voltages, {}),
    "nine lines, one of them perhaps an enable": (nine_lines, {"antenna_control": "left"}),
    "three-pad solder jumper to the VNA": (solder_jumper, {}),
    "debug connector called SWD1": (renamed("J5", "SWD1"), {}),
    "unused pins left out of the netlist": (unused_pins_left_out, {}),
    "DC/DC inductors not fitted": (fit_none("L2", "L3"), {}),
    "inductors without a current rating": (each(value("L2", "10uH"), value("L3", "10uH")), {"dcdc": "left"}),
    "ferrite in the USB supply": (each(net("R1", 1, "VBUS_F"), lambda s: s.two("FB1", "600R", "VBUS", "VBUS_F", -6.0, 6.0, 1.0)), {}),
    "tracks beyond the RF line's ground": (each(line("CTL2", 12, -4, 12, 8, 0.2, "bottom"), line("CTL3", 14, -4, 14, 8, 0.2, "bottom")), {}),
    "pull-up to the chip's own supply": (lambda s: s.two("R60", "10k", "3V3", "RESET", 14, 14, 1.0), {}),
}


def variant(name: str) -> Spec:
    spec = copy.deepcopy(good())
    VARIANTS[name][0](spec)
    return spec


def faulty(name: str) -> Spec:
    spec = copy.deepcopy(good())
    FAULTS[name][0](spec)
    return spec
