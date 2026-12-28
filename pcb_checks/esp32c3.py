"""Espressif's ESP32-C3 modules, as the board's WiFi part."""

import math
import re

from .checklist import LEFT
from .design import LINKS, Design
from .layout import nearest
from .usb import connector_nets, line_to_usb

# Each module's pins, from Espressif's datasheets.
MODULES = {
    "wroom02": {"3V3": "1", "EN": "2", "IO4": "3", "IO5": "4", "IO6": "5", "IO7": "6", "IO8": "7", "IO9": "8", "IO10": "10", "RXD": "11",
                "TXD": "12", "IO18": "13", "IO19": "14", "IO3": "15", "IO2": "16", "IO1": "17", "IO0": "18"},
    "mini1": {"3V3": "3", "IO2": "5", "IO3": "6", "EN": "8", "IO0": "12", "IO1": "13", "IO10": "16", "IO4": "18", "IO5": "19", "IO6": "20",
              "IO7": "21", "IO8": "22", "IO9": "23", "IO18": "26", "IO19": "27", "RXD": "30", "TXD": "31"},
}


def module(d: Design) -> dict[str, str]:
    text = re.sub(r"[^a-z0-9]", "", d.text(d.wifi).lower())
    return next((pins for name, pins in MODULES.items() if name in text), {})


def esp(d: Design, name: str) -> str:
    return d.of[d.wifi].get(module(d).get(name, ""), "")


def wifi_supply(d, _):
    rail = esp(d, "3V3")
    volts = d.volts(rail)
    if not rail or (volts and not 3.0 <= volts <= 3.6):
        return "no", f"3V3 is on {rail or 'nothing'}"
    chips = sorted(r for r in d.ends(rail, d.wifi) if d.kind(r) in ("U", "IC"))
    return LEFT, f"3V3 is on {rail} with {', '.join(f'{r} [{d.text(r)}]' for r in chips)}: compare the regulator's rating with 500 mA plus the rest"


def wifi_capacitors(d, lim):
    rail = esp(d, "3V3")
    pin = d.at[d.wifi, module(d)["3V3"]]
    away = {r: nearest(pin, [d.pad(r, rail)]) for r in d.farads(rail)}
    large = min((away[r] for r, v in d.farads(rail).items() if v >= 9e-6), default=math.inf)
    small = min((away[r] for r, v in d.farads(rail).items() if 0.08e-6 <= v <= 1.1e-6), default=math.inf)
    found = f"nearest 10 uF is {large:.1f} mm away, nearest 100 nF to 1 uF is {small:.1f} mm"
    near = [large <= lim["reach_mm"], small <= lim["reach_mm"]]
    return "yes" if all(near) else "partial" if near[0] or (near[1] and large < math.inf) else "no", found


def wifi_enable(d, lim):
    net, rail = esp(d, "EN"), esp(d, "3V3")
    up, total = d.pull(net, rail), sum(d.farads(net).values())
    if not net or (up is None and net != rail):
        drivers = [r for r in d.ends(net, d.wifi) if r == d.mcu] if net else []
        resistor = any(d.kind(r) == "R" for r in d.ends(net)) if net else False
        return "partial" if drivers and resistor else "no", "no pull-up on EN" + (", but the radio chip drives it" if drivers else "")
    if up is None:
        return "partial", "EN is tied straight to 3.3 V, with no delay"
    delay = up * total * 1e3
    return "yes" if lim["min_ms"] <= delay <= lim["max_ms"] else "partial", f"{up:g} ohm and {total * 1e6:g} uF, {delay:g} ms"


def can_pull_low(d: Design, net: str) -> bool:
    near = {net} | {o for r, o in d.across(net, "R") if (d.value(r) or 1e9) <= 2200}
    return any(d.kind(r) in ("SW", "S", "K", "TP", *LINKS) or d.connector(r) or r == d.mcu for n in near for r in d.ends(n, d.wifi))


def wifi_boot(d, lim):
    rail, nets = esp(d, "3V3"), {n: esp(d, n) for n in ("IO9", "IO8", "IO2")}
    if not nets["IO9"] or not can_pull_low(d, nets["IO9"]):
        return "no", "nothing can pull GPIO9 low"
    if nets["IO9"] == d.ground or any(o == d.ground for _, o in d.across(nets["IO9"], "R")):
        return "no", "GPIO9 is held low"
    missing = [f"GPIO{n[2:]} has no pull-up" for n, net in nets.items() if not net or d.pull(net, rail) is None]
    if sum(d.farads(nets["IO9"]).values()) > lim["max_nf"] * 1.05e-9:
        missing.append("GPIO9 has a large capacitor")
    return "partial" if missing else "yes", "; ".join(missing) or "GPIO9, GPIO8 and GPIO2 are pulled up, and GPIO9 can be pulled low"


def wifi_programming(d, _):
    usb = [line_to_usb(d, esp(d, n), 33) if esp(d, n) else set() for n in ("IO19", "IO18")]
    if d.usb and usb[0] & connector_nets(d, "A6", "B6") and usb[1] & connector_nets(d, "A7", "B7"):
        return "yes", "GPIO18 and GPIO19 reach the USB connector"
    reach = [{r for n in line_to_usb(d, esp(d, name), 1000) for r in d.ends(n, d.wifi)} if esp(d, name) else set() for name in ("TXD", "RXD")]
    if all(any(d.connector(r) for r in s) for s in reach):
        return "yes", "U0TXD and U0RXD reach a connector"
    if all(d.mcu in s for s in reach):
        ready = all(esp(d, n) and d.mcu in d.ends(esp(d, n)) for n in ("IO9", "EN"))
        return "yes" if ready else "partial", "U0TXD and U0RXD reach the radio chip" + ("" if ready else ", but not GPIO9 and EN")
    if all(any(d.kind(r) == "TP" for r in s) for s in reach):
        return LEFT, "U0TXD and U0RXD are only on test points: are they labelled?"
    if all(s - {r for r in s if d.kind(r) in ("R", "C", "D", "LED")} for s in reach):
        return LEFT, f"U0TXD and U0RXD reach {', '.join(sorted(reach[0] | reach[1]))}: can they program it?"
    return "no", "no way to program the ESP32-C3"


def wifi_link(d, _):
    absent = [r for r in (d.mcu, d.wifi) if not d.fitted(r)]
    if absent:
        return "no", f"not in the BOM: {', '.join(map(str, absent))}"
    skip = {d.ground, esp(d, "EN"), esp(d, "3V3"), ""}
    joined = {}
    for name in module(d):
        net = esp(d, name)
        nets = {net} | {o for r, o in d.across(net, "R") if (d.value(r) or 1e9) <= 1000} if net not in skip else set()
        if any(d.mcu in d.ends(n) for n in nets - skip) and not any(d.volts(n) for n in nets):
            joined[name] = net
    if len(joined) < 2:
        return "no", f"only {len(joined)} signals join the two chips"
    rails = [d.volts(esp(d, "3V3")), next((d.volts(n) for n in (d.of[d.mcu].get(p, "") for p in d.of[d.mcu]) if n and d.volts(n) and d.volts(n) < 4), None)]
    if None not in rails and abs(rails[0] - rails[1]) > 0.35:
        return "no", f"logic levels differ: {rails[0]} V and {rails[1]} V"
    safe = [n for n in joined if n not in ("IO2", "IO8", "IO9")]
    return "yes" if len(safe) >= 2 else "partial", f"joined by {', '.join(sorted(joined))}; supplies {rails[0]} V and {rails[1]} V"


CHECKS = {"wifi_supply": wifi_supply, "wifi_capacitors": wifi_capacitors, "wifi_enable": wifi_enable, "wifi_boot": wifi_boot,
          "wifi_programming": wifi_programming, "wifi_link": wifi_link}
