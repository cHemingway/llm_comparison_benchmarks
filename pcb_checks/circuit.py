"""Following power and signals through a board's copper and parts, to find what can't work.

Connections come from the copper, not from the netlist, so a broken track counts. design.py goes by the netlist's nets instead.
"""

import collections
import dataclasses
import re

from .parts import find
from .values import ohms

LED_MA = 0.3  # far below what any isolator here needs to switch


@dataclasses.dataclass(frozen=True)
class Parts:
    """Pinouts of the parts that signals and power are followed through. Each table's rows start with a pattern for the BOM's value and part
    number. A chip in none of them is listed as unknown. circuitgen/known_parts.py shows the form of each."""
    gates: tuple = ()
    registers_in: tuple = ()  # shift registers that read
    registers_out: tuple = ()  # and that drive
    optos: tuple = ()
    converters: tuple = ()  # isolated supplies
    regulators: tuple = ()
    load_switches: tuple = ()
    usb_esd: tuple = ()
    fets: str = "(?!)"
    crystals: dict = dataclasses.field(default_factory=dict)  # name: load capacitance


class Circuit:
    """The board as parts joined by pieces of copper. A node is a piece's number.

    pads, bom: the netlist's and BOM's rows. mcu: its ref, and gpio tells which of its pins are GPIOs.
    supply: the ref, pin and voltage that power comes in on. grounds: the ref and pin of the ground there, then of each isolated one.
    main: parts that are known without a pinout here. inputs: what drives a pin from outside the board, by (ref, pin)."""

    def __init__(self, pads: list[dict], bom: list[dict], board, parts: Parts, mcu: str, gpio, supply: tuple, grounds: list[tuple], main=(), inputs=None,
                 ground_names: str = "a known ground"):
        self.pads, self.board, self.parts, self.mcu, self.gpio, self.supply = pads, board, parts, mcu, gpio, supply
        self.ground_names = ground_names
        self.main, self.inputs = {mcu, *main}, inputs or {}
        self.text, self.value = collections.defaultdict(str), {}
        for row in bom:
            for ref in re.split(r"[,; ]+", row.get("ref", "")):
                self.text[ref] = f"{row.get('value', '')} {row.get('mpn', '')}"  # not the footprint: it can name another part
                self.value[ref] = row.get("value") or row.get("mpn", "")
        # Pads of one pin are one piece of metal, so they join the copper they sit on.
        self.parent: dict = {}
        self.pins: dict[str, dict[str, object]] = collections.defaultdict(dict)
        self.name: dict = {}
        for number, pad in enumerate(self.pads):
            node = self.board.group_at(pad["x"], pad["y"], pad["side"])
            node = f"loose{number}" if node is None else node
            first = self.pins[pad["ref"]].setdefault(pad["pin"], node)
            if self.root(first) != self.root(node):
                self.parent[self.root(node)] = self.root(first)
            self.name.setdefault(node, pad["net"] or f"{pad['ref']}.{pad['pin']}")
        for pins in self.pins.values():
            for pin in pins:
                pins[pin] = self.root(pins[pin])
        self.at = collections.defaultdict(list)
        for ref, pins in self.pins.items():
            for pin, node in pins.items():
                self.at[node].append((ref, pin))
        self.links = collections.defaultdict(list)  # node -> (other node, ohms, ref)
        for ref, pins in self.pins.items():
            for a, b, r in self.passive(ref, pins):
                if a in pins and b in pins:
                    self.links[pins[a]].append((pins[b], r, ref))
                    self.links[pins[b]].append((pins[a], r, ref))
        self.grounds = [self.node(*ground) for ground in grounds]
        self.ground = self.grounds[0]
        self.kinds()
        self.power()

    def root(self, node):
        while self.parent.get(node, node) != node:
            node = self.parent[node]
        return node

    def node(self, ref, pin):
        return self.pins.get(ref, {}).get(str(pin))

    def passive(self, ref, pins):
        if ref.startswith("RN"):
            return [(str(n), str(9 - n), ohms(self.value.get(ref, ""))) for n in range(1, 5)]
        if re.match(r"R\d", ref):
            return [("1", "2", ohms(self.value.get(ref, "")))]
        if re.match(r"(FB|F|L)\d", ref):
            return [("1", "2", 0.0)]
        return []

    def kinds(self):
        self.reg_in, self.reg_out, self.optos, self.gates, self.unknown = {}, {}, {}, {}, []
        for ref in self.pins:
            text = self.text[ref]
            if found := find(self.parts.registers_in, text):
                self.reg_in[ref] = found
            elif found := find(self.parts.registers_out, text):
                self.reg_out[ref] = found
            elif found := find(self.parts.optos, text):
                self.optos[ref] = found
            elif found := find(self.parts.gates, text):
                self.gates[ref] = found
            elif not (any(find(table, text) for table in (self.parts.converters, self.parts.regulators, self.parts.load_switches, self.parts.usb_esd))
                      or re.search(self.parts.fets, text) or ref in self.main
                      or not re.match(r"(U|Q|IC|PS|OK|OC|T)\d", ref)):
                self.unknown.append(ref)
        self.driver = {}  # node -> what drives it
        for ref, part in self.gates.items():
            for out, into in part["gates"].items():
                self.drive(ref, out, ("gate", ref, into))
        for ref, part in self.optos.items():
            for out, led in part["channels"].items():
                self.drive(ref, out, ("opto", ref, led))
        for ref, part in {**self.reg_in, **self.reg_out}.items():
            for pin in part["out"]:
                self.drive(ref, pin, ("register", ref))
        for ref, part in self.reg_out.items():
            for pin in part["data"]:
                self.drive(ref, pin, ("command", ref, pin))
        for ref in self.pins:
            if re.search(self.parts.fets, self.text[ref]):
                self.drive(ref, "3", ("gate", ref, "1"))
        for (ref, pin), what in self.inputs.items():
            self.drive(ref, pin, what)

    def drive(self, ref, pin, what):
        if (node := self.node(ref, pin)) is not None:
            self.driver.setdefault(node, []).append(what)

    # Power
    def power(self):
        """Every supply node, with its voltage, by following the current from where it comes in."""
        self.volts, unset = {}, []
        ref, pin, volts = self.supply
        start, grounds = self.node(ref, pin), set(self.grounds)
        queue = [(start, volts)] if start is not None else []
        while queue:
            node, volts = queue.pop()
            if node is None or node in self.volts or node in grounds:
                continue
            self.volts[node] = volts
            queue += [(other, volts) for other, r, _ in self.links[node] if r is not None and r < 1]
            for part, pin in self.at[node]:
                text = self.text[part]
                if found := find(self.parts.converters, text):
                    plus, minus, out, back, made = found
                    if pin == plus and self.node(part, minus) == self.ground and self.node(part, back) in self.grounds[1:]:
                        queue.append((self.node(part, out), made))
                elif found := find(self.parts.regulators, text):
                    (into, ground, out, enable), rule = found
                    if isinstance(rule, str):
                        m = re.search(rule, text)
                        made = float(f"{m[1]}.{m[2]}") if m else None
                    else:
                        made = rule
                    if pin == into and self.node(part, ground) in grounds:
                        if made is None:
                            self.unknown.append(part)
                            unset.append(self.node(part, out))
                        elif made < volts:
                            queue.append((self.node(part, out), made))
                elif found := find(self.parts.load_switches, text):
                    into, ground, out, _ = found
                    if pin == into and self.node(part, ground) == self.ground:
                        queue.append((self.node(part, out), volts))

        # Supplies that a regulator makes, at a voltage this script can't tell.
        self.unsure = set()
        while unset:
            if (node := unset.pop()) is not None and node not in self.unsure | set(self.volts) | grounds:
                self.unsure.add(node)
                unset += [other for other, r, _ in self.links[node] if r is not None and r < 1]
                for part, pin in self.at[node]:  # and what is made from them
                    if (found := find(self.parts.regulators, self.text[part])) and pin == found[0][0]:
                        unset.append(self.node(part, found[0][2]))
                    elif (found := find(self.parts.load_switches, self.text[part])) and pin == found[0]:
                        unset.append(self.node(part, found[2]))

    def powered(self, ref, part):
        """What is wrong with a chip's supply pins, if anything."""
        vcc, grounds = self.node(ref, part["vcc"]), {self.node(ref, g) for g in part["gnd"]}
        if vcc not in self.volts:
            return f"{ref} has no supply on pin {part['vcc']}"
        if len(grounds) > 1 or not grounds <= set(self.grounds) - {None}:
            return f"{ref}'s ground pins {', '.join(part['gnd'])} aren't on {self.ground_names}"
        return None

    # Signals
    def level(self, node) -> str | None:
        """high or low if the node is fixed there, directly or by a pull resistor. None if something drives it."""
        if node in self.volts:
            return "high"
        if node in self.grounds:
            return "low"
        if self.driven(node):
            return None
        pulls = {self.level_of_rail(other) for other, _, _ in self.links[node]} - {None}
        return pulls.pop() if len(pulls) == 1 else None

    def driven(self, node) -> bool:
        return node in self.driver or any(ref == self.mcu and self.gpio(pin) for ref, pin in self.at[node])

    def level_of_rail(self, node):
        return "high" if node in self.volts else "low" if node in self.grounds else None

    def sources(self, node, seen=None) -> set[tuple]:
        """What sets this node: MCU pins, inputs or registers, back through gates, isolators and resistors."""
        seen = set() if seen is None else seen
        if node is None or node in seen or self.level_of_rail(node):
            return set()
        seen.add(node)
        found = {("gpio", pin) for ref, pin in self.at[node] if ref == self.mcu and self.gpio(pin)}
        for what in self.driver.get(node, []):
            if what[0] == "gate":
                part = self.gates.get(what[1])
                if part and self.powered(what[1], part):
                    continue
                if part and (enable := part.get("enable")):
                    pin = next(o for o, i in part["gates"].items() if i == what[2])
                    if self.level(self.node(what[1], enable[pin])) == "high":
                        continue
                found |= self.sources(self.node(what[1], what[2]), seen)
            elif what[0] == "opto":
                if not self.opto_fault(what[1], what[2]):
                    for pin in what[2]:
                        found |= self.sources(self.node(what[1], pin), seen)
            else:
                found.add(what)
        # An MCU pin on the far side of a resistor counts, but this node's own driver wins.
        if not found:
            for other, r, _ in self.links[node]:
                found |= self.sources(other, seen)
        return found

    def opto_fault(self, ref, led) -> str | None:
        part = self.optos[ref]
        if fault := self.powered(ref, part):
            return fault
        ends = [self.node(ref, pin) for pin in led]
        if None in ends or any(len(self.at[e]) < 2 for e in ends):
            return f"{ref}'s LED isn't connected at both ends"
        rails = [self.level_of_rail(e) or next((self.level_of_rail(o) for o, _, _ in self.links[e] if self.level_of_rail(o)
                 and not self.driven(e)), None) for e in ends]
        if rails[0] == "low" or rails[1] == "high":
            return f"{ref}'s LED is the wrong way round"
        in_series = [r for e in ends if not self.level_of_rail(e) for _, r, _ in self.links[e] if r]
        if in_series and (current := (self.supply[2] - 1.4) / min(in_series) * 1000) < LED_MA:
            return f"{ref}'s LED gets at most {current:.2f} mA through {min(in_series):g} ohm"
        return None

    # Shift registers
    def register_faults(self, ref, ground, ground_name: str) -> list[str]:
        """Why the MCU can't work a shift register whose ground should be this one."""
        part = {**self.reg_in, **self.reg_out}[ref]
        problems = [p for p in [self.powered(ref, part)] if p]
        if not problems and self.node(ref, part["gnd"][0]) != ground:
            problems.append(f"{ref}'s ground isn't {ground_name}")
        clock, latch, serial = (self.sources(self.node(ref, part[k])) for k in ("clock", "latch", "serial"))
        if ref in self.reg_in:
            inhibit = self.node(ref, part["inhibit"])
            if not from_gpio(clock):
                clock, inhibit = self.sources(inhibit), self.node(ref, part["clock"])  # the two pins do the same job
            if self.level(inhibit) != "low" and not self.sources(inhibit):
                problems.append(f"{ref}'s clock is permanently disabled, or its enable isn't connected")
        else:
            enable, clear = self.node(ref, part["enable"]), self.node(ref, part["clear"])
            if self.level(enable) != "low" and not self.sources(enable):
                problems.append(f"{ref}'s outputs are never enabled")
            if self.level(clear) != "high" and not self.sources(clear):
                problems.append(f"{ref} is held in reset, or its reset isn't connected")
        if not from_gpio(clock):
            problems.append(f"the MCU can't clock {ref}")
        if not from_gpio(latch):
            problems.append(f"the MCU can't latch {ref}")
        if from_gpio(clock) and from_gpio(clock) == from_gpio(latch):
            problems.append(f"{ref}'s clock and latch are the same signal")
        if from_gpio(clock) & from_gpio(serial):
            problems.append(f"{ref}'s clock and data are the same signal")
        return problems

    def gpios(self) -> list[tuple]:
        return [(self.mcu, pin) for pin in self.pins[self.mcu] if self.gpio(pin)]

    def readable(self, broken) -> set[str]:
        """Input registers whose data gets to the MCU: the ones feeding it, and those feeding them."""
        first = {s[1] for ref, pin in self.gpios() for s in self.sources(self.node(ref, pin)) if s[0] == "register"}
        good, queue = set(), [r for r in first if r in self.reg_in]
        while queue:
            ref = queue.pop()
            if ref in good or ref in broken:
                continue
            good.add(ref)
            queue += [s[1] for s in self.sources(self.node(ref, self.reg_in[ref]["serial"])) if s[0] == "register" and s[1] in self.reg_in]
        return good

    def writable(self, broken) -> set[str]:
        """Output registers that the MCU's data gets to, directly or through others."""
        writable, growing = set(), True
        while growing:
            growing = False
            for ref in set(self.reg_out) - writable - set(broken):
                data = self.sources(self.node(ref, self.reg_out[ref]["serial"]))
                if from_gpio(data) or any(s[0] == "register" and s[1] in writable for s in data):
                    writable.add(ref)
                    growing = True
        return writable

    def joined(self, first: str, second: str, isolators) -> bool:
        """Can one part be reached from the other without going through an isolating part?"""
        seen, queue = set(), list(self.pins[first].values())
        while queue:
            n = queue.pop()
            if n in seen:
                continue
            seen.add(n)
            for ref, _ in self.at[n]:
                if ref not in isolators:
                    queue += [m for m in self.pins[ref].values() if m not in seen]
        return bool(seen & set(self.pins[second].values()))


def from_gpio(found):
    return {s for s in found if s[0] == "gpio"}
