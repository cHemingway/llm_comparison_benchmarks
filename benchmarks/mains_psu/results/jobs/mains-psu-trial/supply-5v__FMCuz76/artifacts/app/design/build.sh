#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p ../output
bash fab.sh
python3 verify.py | tee check.log
python3 order.py
python3 step.py
python3 drawing.py
python3 pcbprint.py
python3 report.py
python3 analysis.py > energy.log
python3 sweep.py > surge.log
python3 model.py > model.log
