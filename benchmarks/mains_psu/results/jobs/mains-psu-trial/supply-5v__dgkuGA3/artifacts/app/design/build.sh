#!/bin/sh
# Rebuild and check everything except the surge runs (sim/surge.py, ngspice), which do not depend on the layout. PY needs numpy, shapely, cadquery, cairosvg, pymupdf, reportlab and access to KiCad's pcbnew module.
set -e; cd "$(dirname "$0")"; PY=${PY:-python3}
$PY scripts/make_board.py; $PY scripts/make_schematic.py
kicad-cli sch erc --severity-all --exit-code-violations -o /tmp/erc.rpt hvbuck5v.kicad_sch
kicad-cli pcb drc --severity-all --schematic-parity --exit-code-violations -o /tmp/drc.rpt hvbuck5v.kicad_pcb
$PY scripts/check_parity.py; $PY scripts/check_spacing.py
$PY sim/front.py > sim/front_results.txt; $PY sim/converter.py > sim/converter_results.txt; $PY sim/emi.py > sim/emi_results.txt
$PY scripts/export_all.py "${1:-../output}"; $PY scripts/make_calculations.py "${1:-../output}"
