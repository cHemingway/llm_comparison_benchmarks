set -eu
python3 board.py
kicad-cli pcb drc live.kicad_pcb -o drc.txt --exit-code-violations
mkdir -p fab
kicad-cli pcb export gerbers live.kicad_pcb --use-drill-file-origin -l F.Cu,B.Cu,F.Paste,F.Mask,B.Mask,F.Silkscreen,Edge.Cuts -o fab/
kicad-cli pcb export drill live.kicad_pcb --drill-origin plot -o fab/
(cd fab && zip -q -j ../../output/gerbers.zip *.g?? *.drl)
kicad-cli pcb export pdf live.kicad_pcb --mode-multipage --scale 4 -l F.Cu,B.Cu,F.Silkscreen --cl Edge.Cuts --black-and-white --no-property-popups -o layers.pdf
