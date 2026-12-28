"""Component values from the text in a BOM."""

import re

CODE = {"J": -1, "K": -2, "L": -3}  # powers of ten that part numbers give as a letter
PACKAGE = r"(?:01005|0201|0402|0603|0805|1206|1210|1812|2010|2512)"
SCALE = {"p": 1e-12, "n": 1e-9, "u": 1e-6, "m": 1e-3, "": 1.0, "r": 1.0, "k": 1e3, "M": 1e6}


def number(text: str, kind: str) -> float | None:
    """A capacitor's (C), inductor's (L) or resistor's (R) value in farads, henries or ohms.

    It reads 2R2, 4.7uF, 100 nF, 5.1k and 0R, a value after a package size (0402 27R) or for each resistor of an array (4x 100k), and the
    resistor part numbers that boards give instead, such as 4D03WGJ0103T5E and 0402WGF270JTCE."""
    if kind == "R" and (m := re.search(r"(?:W[A-Z0-9]{0,2}[FJ]|^4D03\w*?J)0?(\d{2,3})([\dJKL])T", text)):
        return float(f"{m[1]}e{CODE.get(m[2], m[2])}")
    text = re.sub(r"Ω|\u2126|ohms?", "R", re.sub("[µμ]", "u", text), flags=re.IGNORECASE).strip()
    text = re.sub(rf"^(?:{PACKAGE}[\s_/-]+(?=\d+(?:\.\d+)?\s*[pnumkrPNUKRM])|\d+\s*x\s*(?=\d))", "", text)
    if re.match(r"0(?:1005|201|402|603|805)(?!\d)", text):
        return None  # only a package size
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
    return value * SCALE[prefix.lower() if prefix in "KR" else prefix]
