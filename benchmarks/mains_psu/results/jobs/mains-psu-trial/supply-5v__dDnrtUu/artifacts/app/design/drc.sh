cd /app/design/kicad; kicad-cli pcb drc --refill-zones --save-board --severity-all $1 --format json -o drc.json psu.kicad_pcb; python3 -c "
import json;d=json.load(open('drc.json'))
for v in (d['violations']+d['schematic_parity'])[:30]: print(v['type'],v['severity'],v['description'][:120],[i['description'] for i in v['items']])"
