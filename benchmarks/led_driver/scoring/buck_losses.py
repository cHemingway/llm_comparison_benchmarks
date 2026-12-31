# /// script
# requires-python = ">=3.11"
# ///
"""Efficiency of a buck LED driver at full power, by one loss model for every design.

    uv run benchmarks/led_driver/scoring/buck_losses.py <losses.json>

losses.json holds typical datasheet values at 25 C for the parts in the design's BOM, entered by whoever scores it. SI units:
- "kind": "buck", the only one that the model covers
- "high_ohm": on-resistance of the switch that conducts while the inductor charges, whether it is on the input's side or the ground's
- "low_ohm": on-resistance of the switch that conducts for the rest of the cycle, or "diode": {"drop": V at 5 A} for a freewheel diode instead
- "hz": switching frequency at 12 V in, 6 V out and 4.8 A. A hysteretic converter has no fixed one, so give
  "hysteresis": {"volts": from the lower to the upper threshold across sense_ohm, "delay_s": the comparator's delay} instead
- "inductor": {"h", "ohm"}. For several in parallel, what they make together
- "sense_ohm": the resistor that the LED current passes through to be measured, 0 if there is none
- "input_ohm": everything else in series with the input, such as a fuse, a reverse polarity MOSFET or a filter's inductor
- "output_ohm": everything else in series with the LED, such as a MOSFET that dims it
- "supply_a": current that the converter chip and the other circuits draw from the input, without the LED's
- "gate_c": total gate charge of all external MOSFETs that switch each cycle, 0 if the switches are inside the chip

Use the resistors and inductor that are fitted, even if they set another current than 4.8 A. Phases in parallel count as one: give the
resistance that they make together. Core loss, capacitors and tracks aren't included. The time that a switch takes to turn on and off, and the
dead time in which a body diode conducts, aren't in datasheets in a form that can be compared, so ASSUMED has one figure for every design.
"""

import argparse
import json
from pathlib import Path

LOAD = json.loads((Path(__file__).resolve().parent / "limits.json").read_text(encoding="utf-8"))["load"]
ASSUMED = {"switching_s": 40e-9, "dead_s": 40e-9, "body_drop": 0.7}  # the first two are for both edges of a cycle together


def power(d: dict, volts: float = LOAD["input_v"], led: float = LOAD["led_v"], amps: float = LOAD["led_a"]) -> dict:
    """The input power in watts, and where it goes."""
    coil, sync = d["inductor"], "low_ohm" in d
    after = led + amps * (d["sense_ohm"] + d["output_ohm"] + coil["ohm"])  # what the switches have to give on average
    below = amps * d["low_ohm"] if sync else d["diode"]["drop"]
    entering = volts
    for _ in range(20):  # the input's series resistance takes some of the voltage, which lengthens the pulses
        duty = (after + below) / (entering - amps * d["high_ohm"] + below)
        if duty > 1:
            raise ValueError(f"{volts:g} V isn't enough for {led:g} V at {amps:g} A")
        entering = volts - amps * duty * d["input_ohm"]
    if "hysteresis" in d:  # the current runs on past each threshold for as long as the comparator takes
        ripple = d["hysteresis"]["volts"] / d["sense_ohm"] + d["hysteresis"]["delay_s"] * entering / coil["h"]
        hz = (after + below) * (1 - duty) / (coil["h"] * ripple)
    else:
        hz = d["hz"]
        ripple = (after + below) * (1 - duty) / (coil["h"] * hz)
    square = amps ** 2 + ripple ** 2 / 12
    lost = {
        "main switch": duty * square * d["high_ohm"],
        "second switch or diode": (1 - duty) * (square * d["low_ohm"] if sync else amps * d["diode"]["drop"]),
        "switching": entering * amps * ASSUMED["switching_s"] * hz / 2,
        "dead time": ASSUMED["body_drop"] * amps * ASSUMED["dead_s"] * hz if sync else 0.0,
        "gates": d["gate_c"] * volts * hz,
        "inductor": square * coil["ohm"],
        "sensing": amps ** 2 * d["sense_ohm"],
        "in series with the input": (amps * duty) ** 2 * d["input_ohm"],
        "in series with the LED": amps ** 2 * d["output_ohm"],
        "chips": d["supply_a"] * volts,
    }
    given = led * amps
    total = given + sum(lost.values())
    return {"input_w": total, "efficiency": given / total, "duty": duty, "hz": hz, "ripple_a": ripple, "lost_w": lost}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("parts", type=Path)
    r = power(json.loads(parser.parse_args().parts.read_text(encoding="utf-8")))
    print(f"{r['efficiency']:.1%} efficient, {r['input_w']:.2f} W in, {r['ripple_a']:.2f} A ripple in the inductor at {r['hz'] / 1e3:.0f} kHz. Lost, in mW: "
          + ", ".join(f"{k} {v * 1000:.0f}" for k, v in r["lost_w"].items()))


if __name__ == "__main__":
    main()
