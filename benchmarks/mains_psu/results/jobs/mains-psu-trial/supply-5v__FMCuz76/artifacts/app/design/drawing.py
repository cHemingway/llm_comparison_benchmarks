from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor as col
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import pymupdf as fitz,json,csv,math
for tag,name in [('R','DejaVuSans'),('B','DejaVuSans-Bold'),('M','DejaVuSansMono')]:
 pdfmetrics.registerFont(TTFont(tag,'/usr/share/fonts/truetype/dejavu/'+name+'.ttf'))
ink='#162e44'; teal='#036765';blue='#144a89';red='#a83518';gray='#445c70';fade='#e9f1f2'; white='#ffffff'
def sheet(name,w,h):
 global c,H
 H=h;c=canvas.Canvas(name,pagesize=(w,h));c.setTitle('N5   /   '+name.split('/')[-1].split('.')[0].capitalize());c.setLineCap(1)
def l(*xy,cl=ink,w=1.35):
 c.setStrokeColor(col(cl));c.setLineWidth(w)
 for i in range(0,len(xy)-2,2):c.line(xy[i],H-xy[i+1],xy[i+2],H-xy[i+3])
def rect(x,y,w,h,bg=white,bd=ink):
 c.setStrokeColor(col(bd));c.setFillColor(col(bg));c.setLineWidth(1);c.rect(x,H-y-h,w,h,stroke=1,fill=1)
def t(x,y,s,sz=10,font='R',cl=ink,al='c'):
 c.setFillColor(col(cl));c.setFont(font,sz);{'c':c.drawCentredString,'l':c.drawString,'r':c.drawRightString}[al](x,H-y,str(s))
def dot(x,y,r=2.55,fill=ink):
 c.setFillColor(col(fill));c.setStrokeColor(col(ink));c.setLineWidth(1.25);c.circle(x,H-y,r,stroke=1,fill=1)
def section(y,s):
 t(34,y,s,13,'B',teal,'l');l(34,y+9,1156,y+9,cl='#aec7cd',w=.7)
def label(x,y,s):t(x,y,s,10,'B',blue)
def rh(x,y,s,fu=False):
 rect(x-19,y-5,38,10)
 if fu:l(x-19,y,x+19,y,w=.8)
 t(x,y-12,s,10,'B')
def rv(x,y,s,side=1):
 rect(x-5,y-15,10,30)
 t(x+side*11,y+3,s,10,'B',al=('l' if side>0 else 'r'))
def ind(x,y,s):
 rect(x-24,y-9,48,10,white,white);c.setLineWidth(1.5);c.setStrokeColor(col(ink))
 for i in range(4):c.arc(x-24+i*12,H-y-6,x-12+i*12,H-y+6,0,180)
 t(x,y-13,s,10,'B')
def dh(x,y,s):
 rect(x-9,y-10,18,20,white,white);l(x-9,y-8,x-9,y+8,x+8,y,x-9,y-8);l(x+8,y-9,x+8,y+9,w=2)
 t(x,y-16,s,10,'B')
def dv(x,y,s,down=True,z=False,side=1):
 a=1 if down else -1;rect(x-9,y-9,18,18,white,white)
 l(x,y-a*9,x-8,y-a*9,x+8,y-a*9,x,y+a*8,x-8,y-a*9)
 l(x-9,y+a*8,x+9,y+a*8,w=2)
 if z:l(x-9,y+a*8,x-12,y+a*12);l(x+9,y+a*8,x+12,y+a*4)
 t(x+side*16,y+2,s,10,'B',al='l' if side>0 else 'r')
def cap(x,y,s,polar=False,side=1):
 rect(x-10,y-3,20,6,white,white)
 for a in [-3,3]:l(x-11,y+a,x+11,y+a,w=2)
 if polar:t(x-10,y-9,'+',10,'B')
 for j,row in enumerate(s.split('|')):t(x+side*15,y+12*j,row,10,'B' if not j else 'R',al='l' if side>0 else 'r')
def term(x,y,s,side):
 dot(x,y,4,white);t(x+side*10,y+4,s,11,'B',al='l' if side==1 else 'r')
def schematic():
 sheet('../output/schematic.pdf',1190,842)
 t(34,38,'N5    /    230 V AC to 5 V, 50 mA',21,'B',ink,'l');t(1156,35,'DANGER     ALL NODES LIVE     /     0 V IS MAINS NEUTRAL',13,'B',red,'r')
 section(73,'01    Line protection, half-wave rectifier and damped differential filter')
 l(77,148,1120,148);l(77,241,1120,241);term(77,148,'J1  L',-1);term(77,241,'J2  N',-1)
 rh(133,148,'F1   100 Ω',True);rh(287,148,'F2   47 Ω',True)
 l(208,148,208,241);rv(208,194,'RV1   275 Vac');l(196,211,219,178,225,178)
 t(219,213,'MOV',9,'R',gray,'l')
 dh(374,148,'D1');dh(453,148,'D2');t(414,180,'2 × STTH112A',10)
 for x,s in [(208,'AC'),(330,'LIM'),(414,'MID'),(552,'RAW'),(799,'DM'),(1111,'BUS')]:label(x,164 if s=='DM' else 141,s)
 for x,s in [(514,'C1|4.7µ 450 V'),(600,'C2|4.7µ 450 V'),(685,'C3|100n 630 V'),(934,'C4|100n 630 V'),(1029,'C5|100n 630 V')]:
  l(x,148,x,241);cap(x,192,s,x<650)
  for y in [148,241]:dot(x,y)
 for y in [148,241]:dot(208,y)
 rh(762,148, 'F3   22 Ω',True);ind(854,148,'L1   1 mH');l(809,148,809,205,899,205,899,148);rh(854,205,'R10   150 Ω')
 for x in [809,899]:dot(x,148)
 label(1114,233,'N')
 t(379,111,'F1, F2, F3    /    1 W fusible wirewound',10,'R',gray)
 section(282,'02    Floating high-side buck, output reservoir and independent SCR crowbar')
 rect(175,353,178,128,'#eff5f7')
 for y,s,n in [(376,'VDD   4','VDD'),(420,'FB      3','FB')]:
  l(133,y,175,y);label(131,y-6,n);t(183,y+4,s,10,'R',ink,'l')
 for y,s in [(373,'8    DRAIN'),(397,'5    HVIN'),(419,'6    NC'),(460,'1, 2   GND')]:
  t(345,y+3,s,10,'R',ink,'r');l(353,y,385,y)
 l(385,419,385,325);label(385,319,'BUS');dot(385,397);dot(385,373)
 t(223,450,'U1',12,'B');t(223,466,'UCC28880DR',10,'B')
 l(385,460,427,460,427,354,747,354);label(427,343,'SW')
 l(478,354,478,493,747,493);dv(478,426,'D3',False);dot(478,354)
 t(495,445,'STTH1R06A',10,'R',ink,'l')
 for x,s in [(546,'L2   1.5 mH'),(630,'L3   1.5 mH')]:ind(x,354,s)
 label(588,370,'LX');label(720,344,'V5');label(719,486,'N')
 l(669,354,669,493);cap(669,425,'C8|470µ 10 V',True)
 for y in [354,493]:dot(669,y)
 term(747,354,'J3  +5V',1);term(747,493,'J4  0V',1)
 l(72,376,72,460);cap(72,420,'C6|100n',False,-1);label(72,368,'VDD');label(72,475,'SW')
 l(862,354,1075,354,1075,493,862,493,862,354)
 label(862,344,'V5');label(862,509,'N')
 dv(862,387,'D4   6V2',False,True);rv(862,427,'R8   100 Ω');label(847,409,'Z')
 l(862,451,1024,451,1040,435,1075,435);dot(862,451);label(1011,444,'G')
 rv(862,472,'R9   1k');rv(1075,381,'R7   1 Ω',-1);dv(1075,427,'Q1')
 t(1091,445,'X0402M',10,'R',ink,'l');label(1057,411,'AN')
 t(1087,409,'2',9);t(1087,458,'1',9);t(1035,453,'3',9)
 t(37,524,'Pin 6 has no internal connection. Its land joins the bus. Package pin 7 is absent.',10,'R',gray,'l')
 t(1150,524,'The SCR tab is the anode. R7 limits discharge from C8.',10,'R',gray,'r')
 section(560,'03    Direct 5 V sensing and feedback level shift')
 l(236,605,236,633);label(236,598,'VDD')
 rv(236,629,'R1   22k',-1);l(236,644,236,669);label(211,657,'COL')
 rect(192,667,212,85,'#f4f8fa')
 t(299,685,'U2    LTV-357T-C',10,'B')
 l(236,667,236,694,254,705,254,719,236,730,236,752)
 l(254,698,254,726,w=2);l(236,730,240,723,244,729,236,730)
 t(225,691,'4',9);t(225,744,'3',9)
 for x in (301,313):l(x,705,x-16,718,x-13,711);l(x-16,718,x-9,717)
 l(364,667,364,752);dv(364,712,'');t(380,696,'1',9);t(380,733,'2',9)
 l(236,752,236,766,66,766,66,654,136,654,136,766)
 label(209,781,'FB');label(76,647,'SW');dot(136,766);rv(66,712,'R2  22k');cap(136,712,'C7|2n2')
 l(364,667,364,605,716,605);label(716,595,'V5');rv(364,627,'R3   330 Ω')
 l(364,654,491,654,491,765,364,765,364,752);dot(364,654);rv(491,706,'R4   680 Ω');label(417,648,'LED')
 l(491,765,583,765,583,692,630,692,630,787,716,787,716,605);dot(491,765);label(540,759,'K')
 dv(630,740,'',False,True);l(639,740,658,730,716,730);dot(716,730)
 t(606,749,'U3',10,'B');t(601,777,'TL431BQ',10,'B',ink,'r')
 t(620,714,'1',9);t(618,765,'3',9);t(659,746,'2',9)
 rv(716,661,'R5   2k2');rv(716,759,'R6   2k2');label(684,722,'SENSE');label(716,802,'N')
 rect(838,596,315,182,fade,fade)
 for j,s in enumerate(['Net names join the three sections.','SW is the local return for U1 and C6–C7.','The optocoupler shifts the feedback signal.','It provides no output isolation.','','Use 1% resistors except F1–F3 (5%).','C6 is 50 V X7R. C7 is 50 V C0G.','R7 is 2 W. R10 is 1 W. Others are 0.1 W.']):
  t(851,618+j*19,s,10,'B' if j in [0,3] else 'R',ink,'l')
 l(34,811,1156,811,cl=teal);t(34,828,'N5     •     REV A1     /     50 Hz     /     207–253 V AC     /     0–50 °C',10,'B',teal,'l')
 t(1156,828,'SCHEMATIC     /     1 OF 1',10,'B',ink,'r')
 c.save()
if __name__=='__main__':schematic()
