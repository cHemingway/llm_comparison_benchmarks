"""An RP2350A or RP2354A: faults that stop a board from working reliably, and checks of what Raspberry Pi's hardware design guide asks for."""

from . import crystal, decoupling, usb
from .circuit import Circuit
from .design import Design
from .layout import nearest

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
    "usb_needed": True,  # its boards here are USB devices
}}
CHIP["RP2354"] = CHIP["RP2350"]  # the same package with flash inside

SUPPLIES = [(str(n),) for n, name in enumerate(RP2350_PINS, 1) if name in ("IOVDD", "ADC_AVDD", "DVDD")] + [("53", "54")]  # the last two may share a capacitor
# For faults that stop a board from working. Raspberry Pi's guide has 11 capacitors, and the saved boards have 8 to 15. The gain a crystal
# needs goes up with about the square of its load, and 20 pF is about the most that crystals like this are made for.
FAULT_LIMITS = {"decoupling": {"count": 4, "max_mm": 10, "via_mm": 3}, "crystal": {"overload": 3, "unrated_pf": 20}, "usb": {"max_ohm": 100}}


def faults(c: Circuit, d: Design) -> tuple[list[tuple], list[tuple]]:
    """What is wrong around the chip, as (check, detail): faults that stop it working, and other things to note.
    c follows its power through the copper, and d is the same board by its netlist."""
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

    # Decoupling, crystal and USB, by the checks that take any chip
    if not d.chip:
        other.append(("MCU pins", "the MCU's pins aren't connected like an RP2350A's, so its decoupling, crystal and USB weren't checked"))
        return fatal, other
    near = decoupling.decoupling(d, d.mcu, SUPPLIES, FAULT_LIMITS["decoupling"])["capacitors"]
    if len(near) < FAULT_LIMITS["decoupling"]["count"]:
        fatal.append(("MCU decoupling", f"{len(near)} capacitors within {FAULT_LIMITS['decoupling']['max_mm']} mm of the MCU's supply pins"
            + (f" ({', '.join(near)})" if near else "") + ", where the guide has 11"))
    if any(d.kind(ref) in ("X", "Y", "XTAL") for ref in d.of):  # another clock may drive XIN
        answer, found = crystal.fast(d, FAULT_LIMITS["crystal"], "XIN", "XOUT", 12)
        if answer == "no":
            fatal.append(("crystal", found))
    answer, found = usb.data(d, FAULT_LIMITS["usb"])
    if answer == "no":
        fatal.append(("USB data", found))
    return fatal, other


# The guide's own points, for the parts of its checklist that these files settle.
def decoupling_placement(d, lim):
    return decoupling.judge_decoupling(d, d.mcu, {}, SUPPLIES, lim)


def crystal_circuit(d, lim):
    """Two equal capacitors that suit the crystal, and the resistor from XOUT that limits its drive."""
    answer, found = crystal.load(d, lim, "XIN", "XOUT")
    ref, nets = crystal.placed(d, "XIN", "XOUT")
    ohms = next((d.value(r) for r, o in d.across(d.net("XOUT"), "R") if ref and o == nets[1] != d.net("XOUT")), None)
    good = ohms is not None and lim["min_ohm"] <= ohms <= lim["max_ohm"]
    found += f"; {f'{ohms:g} ohm' if ohms is not None else 'no resistor'} in series with XOUT"
    return "partial" if answer == "yes" and not good else answer, found


def usb_resistors(d, lim):
    """A series resistor on each line, near the chip, and nothing pulling either of them."""
    answer, found = usb.data(d, {"max_ohm": lim["max_ohm"]})
    if answer == "no":
        return answer, found
    seen, far = [], 0.0
    for name in ("D-", "D+"):
        net = d.net(name)
        series = [(r, o) for r, o in d.across(net, "R") if o not in ("", d.ground, d.vdd())]
        if len(series) != 1 or not lim["min_ohm"] <= (d.value(series[0][0]) or 0) <= lim["max_ohm"]:
            return "no", f"{name} has {', '.join(f'{r} [{d.text(r)}]' for r, _ in series) or 'no resistor'} in series"
        ref, other = series[0]
        if extra := usb.pulls(d, {net, other}):
            return "no", f"{', '.join(extra)} pulls {name}"
        away = nearest(d.at[d.mcu, d.chip["pins"][name]], [d.pad(ref, net)])
        far = max(far, away)
        seen.append(f"{ref} on {name} is {d.value(ref):g} ohm and {away:.1f} mm from its pin")
    return "yes" if far <= lim["yes_mm"] else "partial", "; ".join(seen)


CHECKS = {
    "decoupling_placement": decoupling_placement, "crystal_circuit": crystal_circuit,
    "crystal_layout": lambda d, lim: crystal.layout(d, lim, "XIN", "XOUT"), "usb_resistors": usb_resistors, "usb_routing": usb.routing,
}
