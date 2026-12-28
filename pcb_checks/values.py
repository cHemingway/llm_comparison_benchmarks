"""Component values from the text in a BOM.

ohms() and farads() are the Solartron benchmark's, and number() is the AoA benchmark's. They agree on values written
like 4k7, 5.1k, 100 k or 100NF, but not on everything: only ohms() reads resistor arrays and part numbers, for example. So changing a
benchmark from one to the other could change its answers.
"""

import re

CODE = {"J": -1, "K": -2, "L": -3}  # powers of ten that part numbers give as a letter
PACKAGE = r"(?:01005|0201|0402|0603|0805|1206|1210|1812|2010|2512)"
SCALE = {"p": 1e-12, "n": 1e-9, "u": 1e-6, "m": 1e-3, "": 1.0, "r": 1.0, "k": 1e3, "meg": 1e6}


def ohms(text: str) -> float | None:
    """Resistance from a value such as 4k7, 27R, 4x 100k or 470, or from a part number such as 4D03WGJ0103T5E or 0402WGF270JTCE."""
    if m := re.search(r"(?:W[A-Z0-9]{0,2}[FJ]|^4D03\w*?J)0?(\d{2,3})([\dJKL])T", text):
        return float(f"{m[1]}e{CODE.get(m[2], m[2])}")
    text = text.strip()
    if m := re.match(rf"{PACKAGE}[\s_/-]+(?=\d+(?:\.\d+)?\s*[RrkKM])", text):
        text = text[m.end():]  # a package size before the value
    elif re.match(rf"{PACKAGE}[A-Z]{{2}}|0(?:1005|201|402|603|805)", text):
        return None  # some other maker's part number, or only a package size
    text = re.sub(r"(?<=\d)\s+(?=[RrkKMm](?![A-Za-z]))", "", text)  # 100 k is 100k
    value = re.sub(r"^\d+\s*x\s*", "", text.split(" ")[0] if not re.match(r"^\d+x ", text) else text[2:].strip())
    if m := re.match(r"^(\d+(?:\.\d+)?)([RrkKMm]?)(\d*)", value):
        number = float(f"{m[1]}.{m[3]}" if m[3] and m[2] else m[1])
        return number * {"k": 1e3, "K": 1e3, "M": 1e6, "m": 1e-3}.get(m[2], 1)
    return None


def farads(text: str) -> float | None:
    """Capacitance from a value such as 100n, 4u7, 4.7uF or 15 pF."""
    if m := re.match(r"\s*(\d+(?:\.\d+)?)\s*([pnuµμ])(\d*)", text, re.IGNORECASE):
        number = float(f"{m[1]}.{m[3]}") if m[3] else float(m[1])
        return number * {"p": 1e-12, "n": 1e-9}.get(m[2].lower(), 1e-6)
    return None


def number(text: str, kind: str) -> float | None:
    """'2R2', '4.7uF', '100 nF', '5.1k', '0R' in farads, henries or ohms."""
    text = text.replace("µ", "u").replace("μ", "u").replace("Ω", "R").replace("ohm", "R").strip()
    unit = {"C": "F", "L": "H", "R": "R"}[kind]
    if kind != "R":  # 100NF is 100nF. M and m stay apart
        text = re.sub(r"(?<=[\d ])[PNU](?=\s*(?:\d|[FfHh]?(?![A-Za-z0-9])))", lambda m: m[0].lower(), text, count=1)
        text = re.sub(rf"(?<=[pnum]){unit.lower()}(?![A-Za-z0-9])", unit, text, count=1)
    if match := re.match(r"(\d+)([pnumkKRrM])(\d+)", text):
        value, prefix = float(f"{match[1]}.{match[3]}"), match[2]
    elif match := re.match(rf"(\d+(?:\.\d+)?)\s*([pnumkKRrM]{'?' if kind == 'R' else ''})\s*{unit}?(?![A-Za-z0-9])", text):
        value, prefix = float(match[1]), match[2]
    else:
        return None
    return value * (1e6 if prefix == "M" else SCALE[prefix.lower() if prefix in "KRr" else prefix])
