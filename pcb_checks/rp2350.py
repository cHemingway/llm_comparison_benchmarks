"""An RP2350A or RP2354A, from the copper: supplies, decoupling, crystal and USB. Each fault here stops a board from working reliably."""

import collections
import re

from .circuit import Circuit
from .layout import nearest
from .parts import find
from .values import farads

# RP2350A pin names, QFN-60 (the RP2354A is the same package with flash inside).
RP2350_PINS = (
    "IOVDD GPIO0 GPIO1 GPIO2 GPIO3 DVDD GPIO4 GPIO5 GPIO6 GPIO7 IOVDD GPIO8 GPIO9 GPIO10 GPIO11 GPIO12 GPIO13 "
    "GPIO14 GPIO15 IOVDD XIN XOUT DVDD SWCLK SWDIO RUN GPIO16 GPIO17 GPIO18 IOVDD GPIO19 GPIO20 GPIO21 GPIO22 "
    "GPIO23 GPIO24 GPIO25 IOVDD DVDD GPIO26 GPIO27 GPIO28 GPIO29 ADC_AVDD IOVDD VREG_AVDD VREG_PGND VREG_LX "
    "VREG_VIN VREG_FB USB_DM USB_DP USB_OTP_VDD QSPI_IOVDD QSPI_SD3 QSPI_SCLK QSPI_SD0 QSPI_SD2 QSPI_SD1 QSPI_SS GND"
).split()


def rp2350_gpio(pin: str) -> bool:
    """Whether this pin of an RP2350A is a GPIO."""
    return pin.isdigit() and 0 < int(pin) <= len(RP2350_PINS) and RP2350_PINS[int(pin) - 1].startswith("GPIO")


# For the checks that take any chip: design.py's chips, decoupling.py, crystal.py, usb.py and mcu.py.
CHIP = {"RP2350": {
    "vdd": [str(n) for n, name in enumerate(RP2350_PINS, 1) if name in ("IOVDD", "QSPI_IOVDD", "USB_OTP_VDD", "ADC_AVDD")],
    "pins": {"XIN": "21", "XOUT": "22", "D-": "51", "D+": "52", "SWDCLK": "24", "SWDIO": "25", "VREG_VIN": "49", "VREG_AVDD": "46"}, "die_pad": ("61", "EP"),
}}
CHIP["RP2354"] = CHIP["RP2350"]  # the same package with flash inside

SUPPLY_PINS = (1, 11, 20, 30, 38, 44, 45, 49, 53, 54, 6, 23, 39)  # 3.3 V, then the 1.1 V core
MIN_DECOUPLING = 4  # capacitors by the MCU. Raspberry Pi's guide has 11, and the saved boards have 8 to 15
DECOUPLING_REACH = 10  # mm from a supply pin
STRAY = 3e-12  # Raspberry Pi's figure for the tracks and pins
MAX_LOAD = 3  # times the crystal's own figure. The gain it needs goes up with about the square of the load


def faults(c: Circuit, usb: str) -> tuple[list[tuple], list[tuple]]:
    """What is wrong around the chip, as (check, detail): faults that stop it working, and other things to note.
    usb: the ref of a USB-A or USB-B connector, with pins 1 to 4."""
    fatal, other = [], []

    # MCU power
    ground = c.node(c.mcu, 61)
    if ground is None or ground != c.ground or c.node(c.mcu, 47) != ground:
        fatal.append(("MCU power", "the MCU's ground pins 47 and 61 aren't both on the USB ground"))
    supply = {}
    for pin in (1, 11, 20, 30, 38, 44, 45, 49, 53, 54):
        supply[pin] = c.volts.get(c.node(c.mcu, pin))
    analogue = c.node(c.mcu, 46)
    supply[46] = c.volts.get(analogue) or next((c.volts[o] for o, r, _ in c.links[analogue] if o in c.volts and (r or 0) <= 100), None)
    unsure = [p for p, v in supply.items() if v is None and (c.node(c.mcu, p) in c.unsure or
              p == 46 and any(other_end in c.unsure for other_end, _, _ in c.links[analogue]))]
    if unsure:
        other.append(("MCU power", f"couldn't tell the voltage on MCU pins {unsure}, from {', '.join(sorted(set(c.unknown)))}"))
    if dead := [p for p, v in supply.items() if v is None and p not in unsure]:
        fatal.append(("MCU power", f"no supply reaches MCU pins {dead}"))
    if wrong := {p: v for p, v in supply.items() if v is not None and not 3.0 <= v <= 3.63}:
        fatal.append(("MCU power", f"MCU supply pins at the wrong voltage: {wrong}"))
    core = {c.node(c.mcu, p) for p in (6, 23, 39)}
    if len(core) != 1 or None in core:
        fatal.append(("MCU core supply", "the DVDD pins 6, 23 and 39 aren't joined"))
    else:
        rail = core.pop()
        coil = c.node(c.mcu, 48)
        own = any(o == rail and ref.startswith("L") for o, _, ref in c.links[coil]) if coil is not None else False
        if own:
            if c.node(c.mcu, 50) != rail:
                fatal.append(("MCU core supply", "the regulator's feedback, pin 50, isn't on the core supply"))
        elif rail in c.unsure:
            other.append(("MCU core supply", "couldn't tell the voltage of the 1.1 V core supply"))
        elif rail not in c.volts:
            fatal.append(("MCU core supply", "nothing makes the 1.1 V core supply"))
        elif not 1.05 <= c.volts[rail] <= 1.21:
            fatal.append(("MCU core supply", f"the core supply is {c.volts[rail]:g} V, not 1.1 V"))
    if (run := c.node(c.mcu, 26)) is not None and run == c.ground:
        fatal.append(("MCU can run", "RUN is tied to ground, so the MCU stays in reset"))

    near = decoupling(c)
    if len(near) < MIN_DECOUPLING:
        fatal.append(("MCU decoupling", f"{len(near)} capacitors within {DECOUPLING_REACH} mm of the MCU's supply pins"
            + (f" ({', '.join(near)})" if near else "") + ", where the guide has 11"))

    # Crystal
    xin, xout = c.node(c.mcu, 21), c.node(c.mcu, 22)
    crystals = {ref for ref in c.pins if re.match(r"[XY]\d", ref)}
    near_in = {ref for ref, _ in c.at[xin]} & crystals
    near_out = {ref for n in {xout, *(o for o, _, _ in c.links[xout])} - set(c.volts) - {c.ground} for ref, _ in c.at[n]} & crystals
    if crystals and not near_in & near_out:
        fatal.append(("crystal", "no crystal is connected to both XIN and XOUT"))
    for ref in sorted(near_in & near_out):
        text = c.text[ref]
        rated = next((v for name, v in c.parts.crystals.items() if name in text.upper()), None)
        if (speeds := {float(f) for f in re.findall(r"(\d+(?:\.\d+)?)\s*MHz", text, re.IGNORECASE)}) and 12 not in speeds:
            fatal.append(("crystal", f"{ref} is {min(speeds):g} MHz. The chip's USB loader takes it to be 12 MHz, so a new board can't load firmware over USB"))
        elif not speeds and not rated:
            other.append(("crystal", f"the BOM doesn't give {ref}'s frequency: {text}"))
        if not rated:  # 20 pF is about the most that crystals like this are made for
            rated = farads(m[0]) if (m := re.search(r"\b\d+(\.\d+)?\s*pF", text, re.IGNORECASE)) else 20e-12
        ends = {n for n in c.pins[ref].values() if n != c.ground}
        sides = [sum(farads(c.value[r]) or 0 for r, _ in c.at[n] if re.match(r"C\d", r) and c.ground in c.pins[r].values()) for n in ends]
        if len(sides) == 2 and all(sides) and (load := sides[0] * sides[1] / sum(sides) + STRAY) > MAX_LOAD * rated:
            fatal.append(("crystal", f"{ref}'s capacitors load it with {load * 1e12:.0f} pF, and it is made for {rated * 1e12:.0f} pF, so it can't be relied on to start"))

    # USB data
    for name, pin, good, bad in (("D-", 51, "2", "3"), ("D+", 52, "3", "2")):
        reached, queue = set(), [c.node(c.mcu, pin)]
        while queue:
            n = queue.pop()
            if n is None or n in reached or c.level_of_rail(n):
                continue
            reached.add(n)
            queue += [o for o, r, _ in c.links[n] if r is None or r <= 100]
            for ref, p in c.at[n]:
                for pair in find(c.parts.usb_esd, c.text[ref]) or ():
                    if p in pair:
                        queue += [c.node(ref, q) for q in pair]
        if c.node(usb, bad) in reached:
            fatal.append(("USB data", f"the MCU's USB {name} reaches pin {bad} of the USB socket, not pin {good}"))
        elif c.node(usb, good) not in reached:
            fatal.append(("USB data", f"the MCU's USB {name} doesn't reach the USB socket"))
    return fatal, other


def decoupling(c) -> list[str]:
    """Capacitors of 10 nF or more from the MCU's supply pins to ground, close to one of those pins."""
    at = collections.defaultdict(list)
    for p in c.pads:
        at[(p["ref"], p["pin"])].append(p)
    found = set()
    for pin in map(str, SUPPLY_PINS):
        for ref, side in c.at[c.node(c.mcu, pin)] if c.node(c.mcu, pin) is not None else ():
            if re.match(r"C\d", ref) and c.ground in c.pins[ref].values() and (farads(c.value.get(ref, "")) or 1) >= 10e-9 \
                    and nearest(at[(c.mcu, pin)], at[(ref, side)]) <= DECOUPLING_REACH:
                found.add(ref)
    return sorted(found)
