"""Flatten PrusaSlicer's bundled MINI+ profiles into one --load-able config."""

import sys

SOURCE = "/usr/share/PrusaSlicer/profiles/PrusaResearch.ini"
WANTED = [
    "printer:Original Prusa MINI & MINI+ 0.6 nozzle",
    "filament:Prusament PLA",
    "print:0.30mm QUALITY @0.6 nozzle MINI",
]

sections, current = {}, None
for line in open(SOURCE, encoding="utf-8"):
    line = line.strip()
    if line.startswith("[") and line.endswith("]"):
        current = sections.setdefault(line[1:-1], {})
    elif current is not None and "=" in line and not line.startswith("#"):
        key, value = line.split("=", 1)
        current[key.strip()] = value.strip()


def resolve(name):
    kind = name.split(":", 1)[0]
    own, merged = sections[name], {}
    for parent in own.get("inherits", "").split(";"):
        if parent.strip():
            merged.update(resolve(f"{kind}:{parent.strip()}"))
    merged.update(own)
    return merged


config = {}
for name in WANTED:
    config.update(resolve(name))
for key in list(config):
    if key == "inherits" or key.startswith(("compatible_", "renamed_from", "default_")):
        del config[key]

config["binary_gcode"] = "0"  # plain text, so time and grams can be read back

with open(sys.argv[1], "w", encoding="utf-8") as f:
    f.writelines(f"{k} = {v}\n" for k, v in config.items())
