"""What a part is from its text in the BOM: logic by its number, and the input voltage that logic needs.

The parts that a model picks for itself aren't listed here, as nobody could list them all. Reviewers look those up. Each chip's pins are in its
maker's file: nordic.py, rp2350.py and esp32c3.py.
"""

import re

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
