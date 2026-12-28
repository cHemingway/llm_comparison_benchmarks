"""Checks of a finished PCB from its netlist, BOM and Gerbers, for any circuit benchmark. Nothing here designs one.

A check belongs here if another board could need it, even if only one benchmark uses it today. A benchmark's own folder keeps what is about its
application: the brief, the checklist with its limits and weights, the prices, and checks of what makes that board different.

The board
- copper.py: what is really connected, from the Gerbers. Each task's tests/ folder has its own copy, because that folder is all the
  scoring container gets. tests/test_pcb_checks.py checks that they are the same.
- files.py: the CSV tables and the Gerber archive. layout.py: size, distances, tracks, gaps between copper, and solder mask.
- design.py: parts and nets, by the netlist. circuit.py: power and signals followed through the copper alone, to find what can't work.
- parts.py: pinouts of the chips that briefs name, and kinds of logic. values.py: component values.

Checks, which take their limits from the benchmark
- decoupling.py, crystal.py, usb.py, mcu.py (ground, debug port): for any chip whose pins are in a table.
- rf.py: a radio's matching network and RF line. lines.py and impedance.py: any controlled-impedance line.
- nordic.py, rp2350.py, esp32c3.py: one maker's chip or module, using the general checks above.

Scoring
- checklist.py: answers a checklist by script, and scores the answers. scoring.py: points and weighted scores.
- review.py: two vendors' reviewers answer the rest. rp2350_facts.py: what they are told about an RP2350.
- cost.py: parts, bare board and assembly, from the BOM.

Testing the checks
- faults.py: an editable copy of a real board's files. made_board.py: boards made up in code. examples.py: pictures of what passes and fails.
"""
