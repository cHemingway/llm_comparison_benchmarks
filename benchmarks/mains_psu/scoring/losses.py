"""Input power of a small mains supply, by one loss model for every design.

    uv run benchmarks/mains_psu/scoring/losses.py <losses.json>

losses.json holds typical datasheet values at 25 C for the parts in the design's BOM, entered by whoever scores it. SI units:
- "kind": "converter" (a buck from the rectified mains) or "dropper" (a series capacitor and a shunt clamp)
- "rectifier": {"wave": "half" or "full", "drop": V in total}, "series_ohm": fuse and other resistors before the reservoir
- "output_v", and "preload_a": what the board itself draws from the output, such as feedback resistors
- "regulator", if a linear one follows: {"input_v", "ground_a": [no load, 50 mA]}
- converter: "reservoir_f": at its working voltage, so after a ceramic capacitor's loss with DC bias, "bias_a": the chip's own supply current, "bias_v" if that comes from a low rail instead of the reservoir,
  "limit_a": typical current limit, "least_a": the peak current it falls to at light load before pulses are skipped. Leave it out if the datasheet
  describes a fixed limit, and give "not stated" if the datasheet says that the peak falls but gives no figure. Don't estimate it. "delay_s": from the limit to turning off, "max_hz", "rds_ohm",
  "inductor": {"h", "ohm"}, "diode": {"drop", "ohm", "recovery_s"}
- dropper: "series_f", "bleed_ohm" across it, "clamp_v": what the shunt holds the reservoir at
- "across_mains_ohm" and "across_reservoir_ohm": resistors there, if any

The converter makes pulses that each end at its current limit, and as many as the load needs, as the UCC2888x and LinkSwitch-TN do. One with
least_a runs at max_hz and lowers its peak current instead, until that is reached, as the VIPer parts do. Core loss isn't included. The capacitance at the switch node
and the turn-off time aren't in datasheets in a form that can be compared, so ASSUMED has one figure for every design. It also has the share of limit_a used when least_a is "not stated".
"""

import argparse
import json
import math
from pathlib import Path

STEPS = 4000  # in one mains cycle
ASSUMED = {"node_f": 60e-12, "overlap_s": 50e-9, "least_share": 1 / 3}


def reservoir(d: dict, watts: float, volts: float, hz: float) -> tuple[float, float]:
    """The mean voltage of the reservoir and the loss in the series resistance and rectifier, with a constant power drawn from it."""
    dt, peak, drop, ohm = 1 / hz / STEPS, volts * math.sqrt(2), d["rectifier"]["drop"], max(d["series_ohm"], 0.5)
    v = start = peak - drop
    for _ in range(60):
        lost = total = 0.0
        for n in range(STEPS):
            mains = peak * math.sin(2 * math.pi * n / STEPS)
            mains = abs(mains) if d["rectifier"]["wave"] == "full" else mains
            # solved with the voltage at the step's end, which stays steady however short the time constant
            amps = max(0.0, (mains - drop - v) / (ohm + dt / d["reservoir_f"]))
            v += (amps - watts / v) * dt / d["reservoir_f"]
            if v < 20:
                raise ValueError("the reservoir runs empty: the supply can't give this load")
            lost += (amps ** 2 * ohm + amps * drop) * dt
            total += v
        if abs(v - start) < 1e-3:
            break
        start = v
    return total / STEPS, lost * hz


def converter(d: dict, amps: float, volts: float, hz: float) -> dict:
    """amps: everything drawn from the converter's output."""
    out, inductor, diode = d["regulator"]["input_v"] if "regulator" in d else d["output_v"], d["inductor"], d["diode"]
    bulk, lost_in = volts * math.sqrt(2), 0.0
    least = d.get("least_a", d["limit_a"])
    if least == "not stated":
        least = d["limit_a"] * ASSUMED["least_share"]

    def pulse(limit: float) -> tuple[float, ...]:
        """Peak and lowest current, on and off time, and pulses a second."""
        peak = limit + (bulk - out) / inductor["h"] * d["delay_s"]
        valley = max(0.0, 2 * amps - peak)
        if amps >= peak:
            return peak, valley, 0, 0, math.inf
        middle = (peak + valley) / 2
        on = inductor["h"] * (peak - valley) / (bulk - out - middle * (inductor["ohm"] + d["rds_ohm"]))
        off = inductor["h"] * (peak - valley) / (out + diode["drop"] + middle * (inductor["ohm"] + diode["ohm"]))
        return peak, valley, on, off, amps / (middle * (on + off))

    for _ in range(4):
        low, high = least, d["limit_a"]
        if pulse(high)[4] > d["max_hz"]:
            raise ValueError("the load is more than the chip's current limit and frequency allow")
        while pulse(low)[4] > d["max_hz"] and high - low > 1e-5:
            middle = (low + high) / 2
            low, high = (middle, high) if pulse(middle)[4] > d["max_hz"] else (low, middle)
        peak, valley, on, off, pulses = pulse(low if pulse(low)[4] <= d["max_hz"] else high)
        square = (peak ** 2 + peak * valley + valley ** 2) / 3
        lost = {
            "switch on": pulses * square * on * d["rds_ohm"],
            "switching": pulses * (ASSUMED["node_f"] * bulk ** 2 / 2 + bulk * peak * ASSUMED["overlap_s"] / 2 + bulk * valley * diode["recovery_s"] / 2),
            "inductor": pulses * square * (on + off) * inductor["ohm"],
            "diode": pulses * off * ((peak + valley) / 2 * diode["drop"] + square * diode["ohm"]),
            "chip's supply": d["bias_a"] * d.get("bias_v", bulk),
            "across the reservoir": bulk ** 2 / d["across_reservoir_ohm"] if d.get("across_reservoir_ohm") else 0.0,
        }
        bulk, lost_in = reservoir(d, amps * out + sum(lost.values()), volts, hz)
    return lost | {"input": lost_in}


def dropper(d: dict, amps: float, volts: float, hz: float) -> dict:
    """The shunt takes what the load leaves, so the input power hardly changes with the load."""
    clamp, drop, ohm, farads = d["clamp_v"], d["rectifier"]["drop"], d["series_ohm"], d["series_f"]
    if ohm * farads * hz * STEPS < 2:
        raise ValueError("series_ohm is too small to be a real dropper")
    dt, peak, full = 1 / hz / STEPS, volts * math.sqrt(2), d["rectifier"]["wave"] == "full"
    charge = 0.0
    for _ in range(20):
        passed = lost = lost_drop = 0.0
        for n in range(STEPS):
            across = peak * math.sin(2 * math.pi * n / STEPS) - charge
            # the other half cycle goes through the bridge to the reservoir, or back through a diode and is wasted
            stop = clamp + drop if across > 0 or full else drop / 2
            current = math.copysign(max(0.0, abs(across) - stop) / ohm, across)
            charge += current * dt / farads
            lost += current ** 2 * ohm * dt
            lost_drop += abs(current) * (drop if across > 0 or full else drop / 2) * dt
            passed += abs(current) * dt if across > 0 or full else 0.0
    given = passed * hz
    if given < amps:
        raise ValueError(f"the capacitor passes only {given * 1000:.0f} mA")
    return {"series resistance": lost * hz, "diodes": lost_drop * hz, "clamp": (given - amps) * clamp,
            "after the clamp": amps * (clamp - (d["regulator"]["input_v"] if "regulator" in d else d["output_v"])),
            "bleed": volts ** 2 / d["bleed_ohm"] if d.get("bleed_ohm") else 0.0}


def power(d: dict, load: float, volts: float = 230, hz: float = 50) -> dict:
    """The input power in watts at a load in amps, and where it goes."""
    amps, lost = load + d["preload_a"], {"preload": d["preload_a"] * d["output_v"]}
    if "regulator" in d:
        none, full = d["regulator"]["ground_a"]
        ground = none + (full - none) * load / 0.05
        lost["regulator"] = amps * (d["regulator"]["input_v"] - d["output_v"]) + ground * d["regulator"]["input_v"]
        amps += ground
    lost |= {"converter": converter, "dropper": dropper}[d["kind"]](d, amps, volts, hz)
    if d.get("across_mains_ohm"):
        lost["across the mains"] = volts ** 2 / d["across_mains_ohm"]
    given = load * d["output_v"]
    total = given + sum(lost.values())
    return {"input_w": total, "efficiency": given / total, "lost_w": lost}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("parts", type=Path)
    d = json.loads(parser.parse_args().parts.read_text(encoding="utf-8"))
    for load in (0, 0.02, 0.05):
        r = power(d, load)
        print(f"{load * 1000:3.0f} mA: {r['input_w'] * 1000:.0f} mW in, {r['efficiency']:.0%}. " + ", ".join(f"{k} {v * 1000:.0f}" for k, v in r["lost_w"].items() if v >= 5e-4))


if __name__ == "__main__":
    main()
