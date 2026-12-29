import drawing as d
from drawing import sheet,rect,l,t,ink,teal,blue,gray,red,fade,white,fitz,json,csv,col
w,h=842,595;sc=4*72/25.4
W,H,parts,lines,holes,art=json.load(open('board.json'))
def xy(x,y):return w/2+sc*(x-W/2),h/2-sc*(y-H/2)
def frame(k,s,desc):
 t(35,38,'N5   /   '+s,18,'B',ink,'l')
 t(807,37,'A1      •      %02d  /  04'%k,11,'B',teal,'r')
 l(35,51,807,51,cl=teal)
 t(35,71,desc,10,'R',gray,'l')
 l(35,534,807,534,cl=teal)
 t(35,555,'55 × 30 mm    /    1.6 mm FR-4    /    1 oz Cu    /    4:1 on A4    /    View from above',10,'B',ink,'l')
 t(807,555,'ALL CIRCUITS LIVE',10,'B',red,'r')
 t(35,576,'Datum at lower left    •    +X right    •    +Y up    •    Plated wire holes Ø1.30 mm',9,'R',gray,'l')
sheet('key.pdf',w,h)
frame(1,'Component positions','All components on top. White dots mark pin 1. The diode dots mark cathodes. Capacitor dots mark positive terminals.')
x,y=xy(0,H);rect(x,y,W*sc,H*sc,'#f5f8fa')
for i in range(0,56,5):
 x,y=xy(i,0);t(x,y+16,str(i),8,'M');l(x,y,x,y+5,w=.6)
for j in range(0,31,5):
 x,y=xy(0,j);t(x-14,y+3,str(j),8,'M');l(x-5,y,x,y,w=.6)
for r in csv.DictReader(open('../output/bodies.csv')):
 a,b,X,Y=[float(r[i+'_mm']) for i in ['x','y','dx','dy']]
 x,y=xy(a,b+Y)
 c1=('#8eb3b4' if r['surface']=='metal' else '#d8e6e7')
 if r['axis']=='z':
  d.c.setFillColor(col('#d8e6e7'));d.c.setStrokeColor(col(teal));d.c.circle(x+X*sc/2,h-y-Y*sc/2,X*sc/2,stroke=1,fill=1)
 else:rect(x,y,X*sc,Y*sc,c1,teal)
for r,(x,y,a,fp,v,n) in parts.items():
 X,Y=xy(x,y)
 if r.startswith('J'):
  d.dot(X,Y,7,white);t(X+(-20 if x>30 else 20),Y+3,v,9,'B',red)
 else:
  fs=6.2 if fp=='0603' else (8 if fp in ['SOT23','SOD-123'] else 10)
  d.c.saveState();d.c.translate(X,h-Y);d.c.rotate(a%180 if fp in ('0603','2512','1210') else 0);d.c.setFillColor(col(ink));d.c.setFont('B',fs);d.c.drawCentredString(0,-fs*.34,r);d.c.restoreState()
for r in csv.DictReader(open('../output/netlist.csv')):
 if r['pin']=='1' and r['ref'][0] in 'UDQ' or (r['ref'] in ('C1','C2','C8') and r['pin']=='1'):
  x,y=xy(float(r['x_mm']),float(r['y_mm']));d.dot(x,y,2.85,white)
t(421,110,'Keep the vents of C1, C2 and C8 clear by at least 2 mm.',9,'B',gray)
d.c.showPage()
for k,s,q in [(2,'Top copper','F.Cu    /    Top pads, wiring, vias and wire lands'),(3,'Bottom copper','B.Cu    /    Return paths and crossovers, viewed through the board'),(4,'Legend','F.Silkscreen    /    Connection and polarity marks')]:
 frame(k,s,q);d.c.showPage()
d.c.save()
pdf=fitz.open('key.pdf');layers=fitz.open('layers.pdf')
for i in range(3):pdf[i+1].show_pdf_page(pdf[i+1].rect,layers,i)
pdf.save('../output/pcb.pdf',garbage=4,deflate=True)
