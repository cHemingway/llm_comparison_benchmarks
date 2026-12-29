# N5 · sources

See [the assembly and verification notes](../output/README.md) first. These are sources for an engineering build of a live mains module.

Open `live.kicad_pcb` with KiCad 10. The project uses a local `Live5.pretty` library and `fp-lib-table`. The board, individual footprints, parts manifest and geometry originate in `board.py`. Coordinates there are Cartesian, with Y measured upward from the lower left. The KiCad auxiliary origin matches that datum. `drawing.py` is the editable source of the vector schematic. The schematic is drawn separately from the routed design. There is no native KiCad schematic or ERC result.

## Rebuild

Run from this directory on Linux with KiCad 10.0.9 and its system Python module, ngspice 42, DejaVu fonts and zip. The tested environment uses Python 3.12.3.

```sh
uv venv --system-site-packages --python /usr/bin/python3
uv pip install -r requirements.txt
source .venv/bin/activate
./build.sh
```

Rebuilding **overwrites the board and exports**, including manual board edits. Keep any board changes in the generator or use KiCad export commands separately. The assembly notes and sourcing snapshot are static. The report includes interpreted numerical results, so after engineering changes review the results and update the drawing and report text explicitly.

* `fab.sh` runs board generation, DRC and positive-coordinate Gerber, drill and PDF plots. `verify.py` checks every netlist record against the compressed X2 copper file and measures clearances. `order.py` groups the order BOM.
* `step.py` builds the envelope assembly, drills and lands. It reopens the STEP and checks its size and solids. `pcbprint.py` adds the placement key and captions to the vector plots.
* `surge.cir`, `sweep.py` and `sweep.csv` contain the positive-crest transient model, step input sensitivity and results. `analysis.py` evaluates energy, set point and loss estimates. The negative-polarity bound is analytical.
* `model.py`, `corners.csv` and `model.log` contain the behavioral control sweep, rectifier charge balance and filter screen. They are not a vendor macro-model. `report.py` typesets the interpretation, component checks and single-fault analysis.
* `sourcing.csv` gives catalog cross-checks and manufacturer sheet URLs. The design build has no network dependency once the packages are installed.
