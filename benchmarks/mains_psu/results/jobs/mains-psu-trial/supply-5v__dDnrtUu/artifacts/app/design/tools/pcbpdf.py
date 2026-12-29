"""pcb.pdf: copper layers, masks/silk and component positions at 8:1 from KiCad plots, one per A4 landscape page."""
import subprocess as sp,cairosvg,io,re
from pypdf import PdfReader,PdfWriter,Transformation,PageObject
from reportlab.pdfgen import canvas
P=[("Top copper with mask openings (viewed from top)",'F.Cu,Edge.Cuts,F.Mask',0),("Bottom copper (viewed from top, through the board)",'B.Cu,Edge.Cuts,B.Mask',0),("Bottom side as seen from below: copper, mask and hole labels",'B.Cu,Edge.Cuts,B.Mask,B.SilkS',1),("Component positions, largest body outlines (top side - all parts are on top)",'Edge.Cuts,F.Fab,F.Mask,F.SilkS',0),("Top silkscreen and solder paste",'Edge.Cuts,F.Paste,F.SilkS',0)]
W,H=841.9,595.3; out=PdfWriter()
for i,(t,l,m) in enumerate(P):
    f=f'/tmp/w/p{i}.svg'; sp.run(['kicad-cli','pcb','export','svg','--mode-single','--page-size-mode','2','--exclude-drawing-sheet','--drill-shape-opt','2','-l',l,*(['--mirror'] if m else []),'-o',f,'/app/design/kicad/psu.kicad_pcb'],check=True,stdout=sp.DEVNULL)
    src=PdfReader(io.BytesIO(cairosvg.svg2pdf(url=f))).pages[0]; w,h=float(src.mediabox.width),float(src.mediabox.height); s=min(760/w,470/h)
    buf=io.BytesIO(); c=canvas.Canvas(buf,(W,H)); c.setFont('Helvetica-Bold',13); c.drawString(40,H-34,f'{i+1}. {t}'); c.setFont('Helvetica',9)
    c.drawString(40,22,'230 V AC to 5 V / 50 mA supply, rev A.  Board 18.97 x 14.89 mm, 0.8 mm FR-4, 2 layers, 35 um copper.  L = mains line, N = mains neutral, W4 = 0V (same net as N).'); 
    mm=s*w/18.97; c.line(40,48,40+5*mm,48); c.line(40,45,40,51); c.line(40+5*mm,45,40+5*mm,51); c.drawString(45+5*mm,45,'5 mm'); c.save()
    pg=out.add_page(PdfReader(buf).pages[0]); pg.merge_transformed_page(src,Transformation().scale(s).translate((W-w*s)/2,(H-h*s)/2+12))
out.write('/app/output/pcb.pdf')
