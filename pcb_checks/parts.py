"""Pinouts of the chips that a brief names, and what other parts are from their text in the BOM.

The parts that a model picks for itself aren't listed here, as nobody could list them all. Reviewers look those up. rp2350.py has the RP2350's pins.
"""

import re

# Nordic's radio chips, from their product specifications.
#   pins: by name, except the VDD pins and the GPIOs. A few GPIOs are under pins too, by their other job
#   die_pad: what the pad under the chip may be called
#   to_ground: unused pins that Nordic says to connect to ground
NRF_PINS = {
    "nRF5340": {  # aQFN94 (QKAA)
        "vdd": "A19 B8 B28 C1 E31 L1 N31 U1 AC1 AG1 AJ31 AL3 AL7 AL11 AL17 AL25".split(),
        "pins": {"VDDH": "E1", "VBUS": "A5", "DECUSB": "B6", "DECN": "A23", "DECA": "A13", "DECD": "A15", "DECR": "A27", "DECRF": "G31",
                 "DCC": "A21", "DCCD": "B10", "DCCH": "J1", "D+": "B2", "D-": "B4", "XC1": "C31", "XC2": "B30", "XL1": "N1", "XL2": "R1",
                 "ANT": "L31", "SWDCLK": "W31", "SWDIO": "AA31", "RESET": "AC31"},
        "gpio": ("N1 R1 W1 AA1 V2 Y2 AB2 AD2 AH2 AJ1 AK2 AK4 AK6 AL5 AK8 AK10 AL9 AK12 AK14 AL13 AK16 AL15 AK18 AK20 AL27 AK28 AL29 AK30 "
                 "AE31 U31 B24 B22 M2 P2 AE1 AF2 AL19 AK22 AL21 AK24 AL23 AK26 R31 B20 B18 A17 B16 B14").split(),
        "die_pad": ("104", "VSS_PAD", "EP", "95", "99", "0"), "to_ground": "A25 B12 B26 G1 H2 J31".split(),
    },
    "nRF52833": {  # QFN40 (QDAA)
        "vdd": ["8", "18", "30", "40"],
        "pins": {"VDDH": "9", "VBUS": "10", "DECUSB": "11", "D-": "12", "D+": "13", "DEC1": "1", "DEC3": "27", "DEC4": "38", "DEC5": "21", "DEC6": "26",
                 "DCC": "39", "XC1": "28", "XC2": "29", "XL1": "2", "XL2": "3", "ANT": "24", "SWDCLK": "20", "SWDIO": "19", "RESET": "16"},
        "gpio": "2 3 4 5 6 7 14 15 16 17 22 23 31 32 33 34 35 36".split(), "die_pad": ("41", "EP", "0"), "to_ground": (),
    },
}

# ESP32-C3 modules, from Espressif's datasheets.
ESP32C3_MODULES = {
    "wroom02": {"3V3": "1", "EN": "2", "IO4": "3", "IO5": "4", "IO6": "5", "IO7": "6", "IO8": "7", "IO9": "8", "IO10": "10", "RXD": "11",
                "TXD": "12", "IO18": "13", "IO19": "14", "IO3": "15", "IO2": "16", "IO1": "17", "IO0": "18"},
    "mini1": {"3V3": "3", "IO2": "5", "IO3": "6", "EN": "8", "IO0": "12", "IO1": "13", "IO10": "16", "IO4": "18", "IO5": "19", "IO6": "20",
              "IO7": "21", "IO8": "22", "IO9": "23", "IO18": "26", "IO19": "27", "RXD": "30", "TXD": "31"},
}

# Logic by the number in its name. Reviewers judge what is in neither list.
PLAIN = set("00 02 04 05 06 07 08 10 11 14 17 20 21 27 30 32 34 86 97 98 57 58 125 126 138 139 153 157 158 237 238 240 241 244 245 251 257 541".split())
CLOCKED = set("73 74 79 80 109 112 160 161 163 164 165 166 173 174 175 191 193 194 195 259 273 299 373 374 377 573 574 590 594 595 4017 4094".split())
EXPANDER = re.compile(r"MCP23|PCA95|PCAL|TCA95|TCAL|PCF857|MAX73|SX150|TPIC6", re.IGNORECASE)


def find(table, text):
    return next((row[1] if len(row) == 2 else row[1:] for row in table if re.search(row[0], text, re.IGNORECASE)), None)


def high_needed(text: str, volts: float) -> float | None:
    """The input voltage a logic chip promises to read as high: 0.7 of its supply for plain CMOS, 2 V for TTL levels."""
    if m := re.search(r"74(HCT|AHCT|ACT|HC|AHC|AC|LVC|LV)(?!\dT)\d", text, re.IGNORECASE):
        return 2.0 if m[1].upper().endswith("CT") else 0.7 * volts
    return None


def logic_kind(text: str) -> str:
    """'plain' for gates and decoders, 'clocked' for registers and expanders, otherwise ''."""
    if EXPANDER.search(text):
        return "clocked"
    numbers = re.findall(r"(?:74|54)[A-Z]{1,5}(?:\dG)?(\d{2,4})|NC7[A-Z]{1,3}(\d{2,4})|(?:CD|HEF)(4\d{3})", text, re.IGNORECASE)
    kinds = {"clocked" if n in CLOCKED else "plain" if n in PLAIN else "" for n in map("".join, numbers)}
    return kinds.pop() if len(kinds) == 1 else ""
