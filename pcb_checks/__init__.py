"""Checks of a finished PCB from its netlist, BOM and Gerbers, shared by the circuit benchmarks. Nothing here designs one.

Rules about one board stay with its benchmark.

- copper.py: what is really connected, from the Gerbers. Each task's tests/ folder has its own copy, because that folder is all the
  scoring container gets. tests/test_pcb_checks.py checks that they are the same.
- files.py: the CSV tables and the Gerber archive.
- layout.py: distances, tracks, gaps between copper, and solder mask.
- parts.py: pinouts, and what a part is. values.py: component values.
- scoring.py: points for each answer, weighted scores and the cap for a fatal fault.
- faults.py: an editable copy of a board's files, for testing that checks catch a known fault.
"""
