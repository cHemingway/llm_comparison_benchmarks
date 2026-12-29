"""Parts that the boards made for this task use, for electrical_checks.py to follow signals and power through.

PINOUTS.md gives each one's source. This list is closed: it covers the published boards, and electrical_checks.py leaves a part that isn't in it
to the reviewers. A new benchmark doesn't need one.
"""

from pcb_checks.circuit import Parts

# Load capacitance each crystal is made for, which its part number doesn't give.
CRYSTALS = {"ABM8-272": 10e-12, "X322512MSB4SI": 20e-12}

# Pinouts, by a pattern in the BOM's value and part number.
GATE6 = {"vcc": "14", "gnd": ["7"], "gates": {"2": "1", "4": "3", "6": "5", "8": "9", "10": "11", "12": "13"}}
SINGLE_GATE = {"vcc": "5", "gnd": ["3"], "gates": {"4": "2"}}
LOGIC = [  # gates: output pin -> input pin
    (r"(?-i:1G(04|06|07|14|17|34))", SINGLE_GATE),
    (r"(HCT?|LV|LVC|AHCT?|AC|ACT)(04|06|07|14|17|34)(?!\d)", GATE6),
    (r"(HCT?|LV|LVC|AHCT?|AC|ACT)125", {"vcc": "14", "gnd": ["7"], "gates": {"3": "2", "6": "5", "8": "9", "11": "12"},
                                        "enable": {"3": "1", "6": "4", "8": "10", "11": "13"}}),
]
REGISTERS_IN = [
    (r"(?-i:(HCT?|LV|LVC|AHCT?)165)", {"vcc": "16", "gnd": ["8"], "clock": "2", "inhibit": "15", "latch": "1", "serial": "10", "out": ["9", "7"],
                                       "data": ["11", "12", "13", "14", "3", "4", "5", "6"]}),
]
REGISTERS_OUT = [
    (r"TPIC6B595", {"vcc": "2", "gnd": ["10", "11", "19"], "clock": "13", "latch": "12", "enable": "9", "clear": "8",
                    "serial": "3", "out": ["18"], "data": ["4", "5", "6", "7", "14", "15", "16", "17"]}),
    (r"TPIC6C595", {"vcc": "1", "gnd": ["16"], "clock": "15", "latch": "10", "enable": "8", "clear": "7",
                    "serial": "2", "out": ["9"], "data": ["3", "4", "5", "6", "11", "12", "13", "14"]}),
    (r"(HCT?|LV|LVC|AHCT?)595", {"vcc": "16", "gnd": ["8"], "clock": "11", "latch": "12", "enable": "13", "clear": "10",
                                 "serial": "14", "out": ["9"], "data": ["15", "1", "2", "3", "4", "5", "6", "7"]}),
]
OPTOS = [  # channels: output pin -> (LED anode, LED cathode)
    (r"TLP236[12]", {"vcc": "6", "gnd": ["4"], "channels": {"5": ("1", "3")}}),
    (r"HCPL-?[0-9]63[01]", {"vcc": "8", "gnd": ["5"], "channels": {"7": ("1", "2"), "6": ("4", "3")}}),
]
CONVERTERS = [  # isolated: +in, -in, +out, -out, volts out
    (r"I[BF]0505L?S", ("1", "2", "6", "4", 5.0)),
    (r"(?<![IF])B0505S", ("2", "1", "4", "3", 5.0)),
    (r"(?<![IF])B0509S", ("2", "1", "4", "3", 9.0)),
    (r"F0512S", ("1", "2", "7", "5", 12.0)),
    (r"TMR ?1-0511", ("2", "1", "4", "6", 5.0)),
]
SOT25 = ("1", "2", "5", "3")  # in, ground, out, enable
REGULATORS = [  # pins, and volts as a number or as a pattern that finds them
    (r"AP2112K", SOT25, r"AP2112K[-_](\d)[._](\d)"),
    (r"ME6211C", SOT25, r"ME6211C(\d)(\d)"),
    (r"TLV7[35]\d\d\d", SOT25, r"TLV7[35]\d(?!01)(\d)(\d)"),  # 01 is adjustable
    (r"LTP3311", SOT25, r"LTP33(\d)(\d)"),
    (r"HT75\d\d", ("2", "1", "3", None), r"HT75(\d)(\d)"),
    (r"78L05", ("3", "2", "1", None), 5.0),
    (r"78M05", ("1", "2", "3", None), 5.0),
]
SWITCHES = [(r"TPS22919", ("1", "2", "6", "3"))]  # load switches: in, ground, out, enable
FETS = r"AO340[01]"  # gate 1, source 2, drain 3
USB_ESD = [(r"USBLC6-2", (("1", "6"), ("3", "4")))]  # not in PARTS: electrical_checks.py gives it to the Design, which Circuit reads it from

PARTS = Parts(LOGIC, REGISTERS_IN, REGISTERS_OUT, OPTOS, CONVERTERS, REGULATORS, SWITCHES, FETS)
