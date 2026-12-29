cd /app/design/kicad
kicad-cli pcb export svg --mode-single --page-size-mode 2 --exclude-drawing-sheet -l B.Cu,Edge.Cuts,B.Mask,B.SilkS --mirror -o /tmp/w/B.svg psu.kicad_pcb >/dev/null &
kicad-cli pcb export svg --mode-single --page-size-mode 2 --exclude-drawing-sheet -l F.Cu,Edge.Cuts,F.Mask,F.SilkS -o /tmp/w/F.svg psu.kicad_pcb >/dev/null; wait
/opt/v/bin/python - <<'P'
import cairosvg; from PIL import Image
for l in 'FB': cairosvg.svg2png(url=f'/tmp/w/{l}.svg',write_to=f'/tmp/w/{l}.png',output_width=950,background_color='white')
a,b=[Image.open(f'/tmp/w/{l}.png').convert('RGB') for l in 'FB']; S=Image.new('RGB',(1910,max(a.height,b.height)),'white'); S.paste(a,(0,0)); S.paste(b,(960,0)); S.save('/tmp/w/fb.png')
P
