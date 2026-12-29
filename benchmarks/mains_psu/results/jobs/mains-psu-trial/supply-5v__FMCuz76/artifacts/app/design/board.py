import pcbnew as k, math,csv,json,os,itertools
from shapely.geometry import Point,LineString,box
from collections import defaultdict
out='../output/'
def table(name,h,rows):
 with open(out+name+'.csv','w') as f:
  w=csv.writer(f);w.writerow([v.replace('_',' ') for v in h.split()] if name=='cpl' else h.split());w.writerows(rows)
W,H=55,30
def pos(x,y):return k.VECTOR2I_MM(x,H-y)
mm=k.FromMM
B=k.BOARD()
B.GetDesignSettings().SetAuxOrigin(pos(0,0))
B.GetDesignSettings().m_SolderMaskExpansion=mm(.04)
nets={};pads={};sol=[];geom=[];parts={};lines=[];holes=[];art=[];bom=[];cpl=[]
def net(n):
 if n not in nets:
  nets[n]=k.NETINFO_ITEM(B,n);B.Add(nets[n])
 return nets[n]
def silk(x,y,s,h=.9,a=0):
 t=k.PCB_TEXT(B);t.SetText(s);t.SetLayer(k.F_SilkS);t.SetPosition(pos(x,y));t.SetTextSize(k.VECTOR2I_MM(h,h));t.SetTextThickness(mm(.15));t.SetTextAngle(k.EDA_ANGLE(a,k.DEGREES_T));B.Add(t);art.append((x,y,s,h,a))
def seg(x,y,X,Y,w=.15,layer=k.F_SilkS):
 z=k.PCB_SHAPE(B);z.SetShape(k.SHAPE_T_SEGMENT);z.SetStart(pos(x,y));z.SetEnd(pos(X,Y));z.SetWidth(mm(w));z.SetLayer(layer);B.Add(z)
for a in [(0,0,W,0),(0,0,0,H),(W,0,W,H),(0,H,W,H)]:seg(*a,.05,k.Edge_Cuts)
def part(r,x,y,a,fp,v,mpn,lc,N):
 global f,rot,ref,nt
 ref=r;nt=N.split();rot=a
 parts[r]=(x,y,a,fp,v,nt)
 if lc:
  bom.append((r,v,mpn,'C'+str(lc),fp,'no'));cpl.append((r,x,y,'Top',a%360))
 f=k.FOOTPRINT(B);f.SetFPID(k.LIB_ID('Live5',fp+'_'+r));f.SetReference(r);f.SetValue(v);f.Reference().SetVisible(False);f.Value().SetVisible(False);f.SetPosition(pos(x,y));f.SetOrientationDegrees(a);f.SetAttributes(k.FP_THROUGH_HOLE if not lc else k.FP_SMD);B.Add(f)
def loc(x,y):
 X,Y,a=parts[ref][:3]
 for _ in range((a%360)//90): x,y=-y,x
 return round(X+x,5),round(Y+y,5)
def dim(w,h):return (h,w) if rot%180 else (w,h)
def solid(x,y,z,w,h,d,i=0,ax=''):
 X,Y=loc(x,y);w,h=dim(w,h);X-=w/2;Y-=h/2
 if ax in ('x','y') and rot%180:ax='y' if ax=='x' else 'x'
 n=nt[i-1] if i else ''
 sol.append([ref,'cylinder' if ax else 'box',round(X,5),round(Y,5),z,w,h,d,ax,'metal' if i else 'insulating',n])
 g=Point(X+w/2,Y+h/2).buffer(w/2) if ax=='z' else box(X,Y,X+w,Y+h)
 geom.append((ref,n,g,z,z+d,'body'))
def pad(i,x,y,w,h,dr=0):
 X,Y=loc(x,y);w,h=dim(w,h);n=nt[i-1];p=k.PAD(f);p.SetNumber(str(i));p.SetOrientationDegrees(0);p.SetPosition(pos(X,Y));p.SetSize(k.VECTOR2I_MM(w,h));p.SetNet(net(n))
 if dr:
  p.SetAttribute(k.PAD_ATTRIB_PTH);p.SetShape(k.PAD_SHAPE_CIRCLE);p.SetDrillSize(k.VECTOR2I_MM(dr,dr));p.SetLayerSet(p.PTHMask());holes.append((X,Y,dr))
 else:
  p.SetAttribute(k.PAD_ATTRIB_SMD);p.SetShape(k.PAD_SHAPE_RECT);p.SetLayerSet(p.SMDMask())
 f.Add(p);pads[ref+'.'+str(i)]=(X,Y,n)
 geom.append((ref,n,Point(X,Y).buffer(w/2) if dr else box(X-w/2,Y-h/2,X+w/2,Y+h/2),-1.6 if dr else 0,0,'pad'))
def pair(p,w,h):
 for i,t in enumerate([-1,1],1):pad(i,t*p,0,w,h)
def chip(r,x,y,a,N,v,m,c,fp='0603'):
 part(r,x,y,a,fp,v,m,c,N)
 l,w,h,e,p,dx,dy={'0603':(1.7,.9,.9 if r[0]=='C' else .55,.45,.81,.86,.96),'1210':(3.5,2.8,2.8,1.1,1.48,1.1,2.9),'2512':(6.5,3.3,.75,1,2.95,1.7,3.45)}[fp]
 pair(p,dx,dy);solid(0,0,0,l-2*e,w,h)
 for i,t in enumerate([-1,1],1):solid(t*(l-e)/2,0,0,e,w,h,i)
def res(i,x,y,a,N,c):
 v,lc={'22k':('2202',31850),'33k':('3302',4216),'330':('3300',23138),'680':('6800',23228),'2k2':('2201',4190),'100':('1000',22775),'1k':('1001',21190)}[c]
 chip('R'+str(i),x,y,a,N,c+' 1%','0603WAF'+v+'T5E',lc)
def hv(i,x,y,a,N):
 chip('C'+str(i),x,y,a,N,'100n 630V','FM32X104K631EGG',692295,'1210')
def fuse(i,x,y,a,N):
 v='100' if i==1 else '47' if i==2 else '22';part('F'+str(i),x,y,a,'MELF-0309',v+'R fusible 1W','RXF-1WS-'+v+'R-J-0309',46656396 if i==1 else 46656395 if i==2 else 46656393,N)
 pair(3.95,2.75,3.9);solid(0,0,0,5.1,3.6,3.6,0,'x')
 for j,t in enumerate([-1,1],1):solid(t*3.65,0,0,2.2,3.6,3.6,j,'x')
def diode(i,x,y,a,N):
 z=i==4
 part('D'+str(i),x,y,a,'SOD-123' if z else 'SMA',*([('1200V 1A','STTH112A',131297)]*2+[('600V 1A 25ns','STTH1R06A',13337),('6V2','BZT52C6V2',173405)])[i-1],N)
 pair(*((1.7,1.1,1.1) if z else (2.05,1.7,1.95)))
 solid(0,0,.15,2.8 if z else 4.6,1.8 if z else 2.95,1.1 if z else 2.35)
 for j,t in enumerate([-1,1],1):solid(t*(1.63 if z else 2),0,0,.65 if z else 1.6,.7 if z else 1.7,.42,j)
def cap(i,x,y,a):
 big=i<3
 part('C'+str(i),x,y,a,'V10x10.5' if big else 'V6.3x7.7',*(('4u7 450V','JVL450V4R7M10X10',53446705) if big else ('470u 10V','HV1A477M0607PZ',5246516)),'RAW N' if big else 'V5 N')
 d,s,h,p,b,w=(10.5,10.8,11.5,4.4,3.25,2) if big else (6.8,6.8,7.9,2.85,2.9,1.5)
 pair(p,b,w);solid(0,0,.2,s,s,1);solid(0,0,1.2,d,d,h-1.2,2,'z')
 for j,t in enumerate([-1,1],1):solid(t*(3.8 if big else 2.25),0,0,3.8 if big else 2.85,1.2 if big else .8,.32,j)
def coil(i,x,y,a,N):
 part('L'+str(i),x,y,a,*(('SMNR8040','1mH','SMNR8040-102MT',467163) if i==1 else ('FNR8065','1.5mH','FNR8065S152MT',168166)),N)
 pair(3,2.2,7.5);solid(0,0,.55,8.3,8.3,3.45 if i==1 else 5.95)
 for j,t in enumerate([-1,1],1):solid(t*3,0,0,2.3,6.6,.55,j)
for i,(x,y,n,v) in enumerate([(2,27.4,'L','L'),(2,22.4,'N','N'),(53,3,'V5','+5V'),(53,8,'N','0V')],1):
 part('J'+str(i),x,y,0,'Wire',v,'',0,n);pad(1,0,0,2.5,2.5,1.3)
fuse(1,10,27.4,0,'L AC')
part('RV1',7.85,20.2,0,'MOV3225','275VAC','SMDMOV3225K431KL',50396504,'N AC')
pair(4,3.45,4.4);solid(0,0,.25,8.2,6.5,4.55)
for i,t in enumerate([-1,1],1):solid(3.5*t,0,0,1.7,3.3,.38,i)
fuse(2,6.4,14.5,0,'AC LIM')
diode(1,15.5,14.5,180,'MID LIM')
diode(2,22.4,14.5,180,'RAW MID')
cap(1,6.55,6,180);cap(2,20.55,6,180)
fuse(3,19.95,18.75,180,'RAW DM')
coil(1,21.65,25.45,0,'DM BUS')
hv(3,29.1,4.2,90,'N RAW')
hv(4,27.55,12.35,90,'N BUS')
hv(5,29.7,20.7,0,'BUS N')
part('U1',32,15.55,180,'SOIC7','700V buck','UCC28880DR',181486,'SW SW FB VDD BUS BUS X BUS')
# pin 7 omitted. Rotate 180

solid(0,0,.15,3.98,5,1.6)
for i in [1,2,3,4,5,6,8]:
 t=-1 if i<=4 else 1;y=1.27*(2.5-i if t<0 else i-6.5)
 pad(i,t*2.7,y,1.55,.62);solid(t*2.54,y,0,1.12,.51,.95,i)
diode(3,32,11.15,180,'SW N')
coil(2,36,4.9,0,'SW LX')
coil(3,45,4.9,0,'LX V5')
cap(8,49.25,13.55,180)
# opto LED on right
part('U2',38.4,21.85,180,'SOP4','CTR C','LTV-357T-C',119091,'LED K FB COL')
solid(0,0,.15,4.6,4.15,2.05)
for i,(t,y) in enumerate([(-1,1.27),(-1,-1.27),(1,-1.27),(1,1.27)],1):
 pad(i,3.1*t,y,1.65,1.1);solid(2.925*t,y,0,1.35,.55,1.25,i)
chip('C6',37.25,16.35,90,'SW VDD','100n 50V','CC0603KRX7R9BB104',14663)
chip('C7',39,15.55,90,'SW FB','2n2 50V','GRM1885C1H222JA01D',77033)
res(1,33.3,20.6,90,'VDD COL','22k')
res(2,40.6,15.55,90,'SW FB','22k')
res(3,42.7,19.15,0,'LED V5','330')
res(4,42.58,21.95,90,'LED K','680')
part('U3',38.75,27.5,0,'SOT23','2.495V','TL431BQDBZR',190245,'K SENSE N')
solid(0,0,.1,3.04,1.75,1.35)
for i,(x,y) in enumerate([(-.95,-1.1),(.95,-1.1),(0,1.1)],1):
 pad(i,x,y,.87,1.15);solid(x,y,0,.51,.86,.85,i)
res(5,41.7,26.35,0,'SENSE V5','2k2');res(6,41.7,28.45,0,'SENSE N','2k2')
# OVP
part('Q1',51,24.3,0,'TO252','SCR','X0402M-TO-252',50229447,'N AN G')
solid(0,1.65,.45,6.8,6.5,2.05);pad(2,0,2,6.8,6);solid(0,2,0,5.7,5.9,.45,2)
for i,x in [(1,-2.28),(3,2.28)]:
 pad(i,x,-4.1,1.5,2.4);solid(x,-3.3,0,1.15,3.65,1.15,i)
chip('R7',45.48,25.6,90,'V5 AN','1R 2W','RMH25FE1R00',2941595,'2512')
diode(4,38.5,11.45,0,'V5 Z')
res(8,42.7,11.45,0,'Z G','100');res(9,42.7,13.08,180,'G N','1k')
chip('R10',30.9,27.45,0,'BUS DM','150R 1% 1W','RC2512FK-07150RL',877742,'2512')
# ROUTE
def via(n,x,y):
 z=k.PCB_VIA(B);z.SetPosition(pos(x,y));z.SetWidth(mm(.65));z.SetDrill(mm(.3));z.SetNet(net(n));B.Add(z)
 geom.append(('via',n,Point(x,y).buffer(.325),-1.6,0,'pad'));holes.append((x,y,.3))
def tr(n,*points,w=.4,b=0):
 last=None
 for pt in points:
  if type(pt)==str:
   x,y,m=pads[pt];assert m==n,(pt,n,m)
  elif pt==0:
   via(n,x,y);b=1-b;continue
  else:x,y=pt
  if last and last!=(x,y):
   a=k.PCB_TRACK(B);a.SetStart(pos(*last));a.SetEnd(pos(x,y));a.SetWidth(mm(w));a.SetLayer(k.B_Cu if b else k.F_Cu);a.SetNet(net(n));B.Add(a)
   lines.append((n,*last,x,y,w,b));geom.append(('wire',n,LineString((last,(x,y))).buffer(w/2),-1.6*b,-1.6*b,'wire'))
  last=x,y
# TRACES
tr('L','J1.1','F1.1',w=.85)
tr('AC','F1.2',(13.95,24.4),(11.85,22.3),'RV1.2',(8.3,20.2),0,(6.9,20.2),(5.5,18.8),(5.5,14.5),0,'F2.1',w=.65)
tr('LIM','F2.2','D1.2',w=.7)
tr('MID','D1.1','D2.2',w=.7)
tr('RAW','F3.1',(24.45,17.7),'D2.1',(24.45,7),'C2.1','C3.2',w=.65)
tr('RAW','C2.1',(22.45,6),0,(13.3,6),b=0,w=.65) # add return via
via('RAW',13.3,6)
tr('RAW','C1.1',(13.3,6),w=.65)
tr('DM','F3.2',(16,20.35),(18.65,23),'L1.1',w=.65)
tr('BUS','L1.2',(24.65,23),(26.95,20.7),'C5.1',(28.22,18.535),'U1.5',w=.65)
tr('BUS','U1.5',(27.6,17.455),'C4.2','U1.8',w=.48)
tr('N','C4.1','D3.2',(31.55,11.15),w=1)
via('N',31.55,11.15)
tr('SW','D3.1',(33,10.1),'L2.1',w=1)
tr('SW','D3.1',(34.7,11.8),'U1.1','U1.2','C6.1',w=.5)
tr('SW','U1.2',(36,14.915),(36.75,14.165),(38.425,14.165),'C7.1','R2.1',w=.34)
tr('LX','L2.2','L3.1',w=1.3)
tr('V5','L3.2',(48,3),'J3.1',w=.9)
tr('V5','L3.2',(48,9),(52.1,13.1),'C8.1',w=.8)
tr('VDD','U1.4','C6.2',w=.42)
tr('VDD','U1.4',(33.3,18.855),'R1.1',w=.32)
tr('FB','U1.3',(36.45,16.185),(36.625,16.36),'C7.2','R2.2',w=.2)
tr('FB','C7.2',(39,18.35),0,(39,21.25),(36.3,23.95),(33.95,23.95),0,'U2.3',w=.26)
tr('COL','R1.2',(34.05,21.41),'U2.4',w=.3)
tr('LED','R3.1','U2.1','R4.1',w=.3)
tr('K','R4.2','U2.2',(39.4,23.12),(37.8,24.72),'U3.1',w=.32)
tr('SENSE','U3.2','R5.1','R6.1',w=.3)
tr('N','R6.2',(42.51,29.32),(39.4,29.32),'U3.3',w=.32)
tr('V5','R5.2',(43.3,26.35),(43.3,24.83),'R7.1',(45.48,19.15),'R3.2',w=.4)
tr('AN','R7.2',(48.75,28.55),'Q1.2',w=1.15)
tr('Z','D4.2','R8.1',w=.32)
tr('G','R8.2','R9.1',(44.18,14.22),(44.18,17.9),(52,17.9),(53.28,19.18),'Q1.3',w=.32)
tr('N','J2.1','RV1.1',w=.75)
tr('N','C1.2',(2.15,8.4),0,(.95,9.6),(.95,21.35),'J2.1',w=.76)
tr('N','C2.2',(16.15,3.8),0,(16.15,2),(29.1,2),w=.85)
tr('N','C3.1',(29.1,1.25),0,(29.1,2),(31.55,4.45),(31.55,11.15),w=.75)
tr('N','C1.2',(2.15,1.25),(16.15,1.25),'C2.2',w=.65)
tr('N','C5.2',(31.18,18.45),0,(31.18,11.52),(31.55,11.15),w=.65)
tr('N','C8.2',(46.4,15.4),0,(35.8,15.4),(31.55,11.15),w=1.75)
tr('N','R9.2',(40.3,13),0,(40.3,15.4),w=.3)
tr('N','Q1.1',(48.72,21.95),0,(48.72,17.72),(46.4,15.4),w=.8)
tr('N','R6.2',(42.7,27.45),0,(43.37,27.3),(48.72,21.95),w=.42)
tr('N','J4.1',(48,8),(46.4,9.6),(46.4,15.4),b=1,w=.8)
tr('V5','C8.1',(51.9,15.25),(50.65,16.5),0,(50.65,23.5),(47.85,26.3),(45.55,26.3),0,'R7.1',w=.72)
tr('V5','D4.1',(36.8,10.15),0,(36.8,3),'J3.1',w=.36)
silk(2,29.15,'L',.85);silk(2,24.35,'N')
silk(52.9,1,'+5V');silk(53,5.95,'0V')
tr('BUS','U1.6','U1.5',w=.42)
for x,y in [(12.98,6),(26.65,7.8),(54.15,13.6)]:silk(x,y,'+',.86)
for x,y in [(18.9,14.5),(25.7,14.5),(35.38,11.15),(35.95,11.45)]:seg(x,y-.73,x,y+.73,.25)
for x,y in [(35.93,13.15),(42.89,20.12),(36.76,26.45),(47.65,20.1)]:seg(x-.11,y,x+.11,y,.38)
silk(8,24.43,'F1  FUSIBLE',.8)
silk(28.8,8.47,'A1',.84)
tr('BUS','L1.2',(24.65,26.2),(25.9,27.45),'R10.1',w=.5)
tr('DM','L1.1',(20.8,25.45),0,(31.75,25.45),(33.85,25.45),0,'R10.2',w=.4)
silk(29.9,24.26,'LIVE 230V',.89)

def req(a,b):
 if 'L' in {a,b}:return 1.5
 group=lambda n:1 if n in ['SW','LX','VDD','FB','COL'] else 2 if n in ['RAW','BUS','DM','NC'] else 3 if n in ['AC','LIM','MID'] else 0
 i,j=sorted([group(a),group(b)])
 if a!=b and "LX" in [a,b]:return .69
 if a==b or i==j!=3 or {a,b}=={'AC','LIM'}:return .17
 if j==3 and i in [1,2,3]:return .88
 if j==2 or j==3:return .69
 return .51
def check():
 errors={}
 for r,n,g,z,Z,t in geom:
  x,y,X,Y=g.bounds
  if min(x,y,W-X,H-Y)<(.29 if n else 0)-1e-5:print('edge',r,n,g.bounds)
 for (r,n,g,z,Z,t),(s,m,h,u,U,v) in itertools.combinations(geom,2):
  if n==m and n:continue
  if not (n and m):
   if r==s or t!='body' or v!='body':continue
   d=.09
  else:d=req(n,m)
  if max(z-U,u-Z)>d:continue
  dist=math.hypot(g.distance(h),max(0,z-U,u-Z))
  key=(r,n,s,m)
  if dist+.0001<d and (key not in errors or dist<errors[key][0]):errors[key]=(round(dist,3),d,g.bounds,h.bounds)
 for k1,v in errors.items():print(*k1,*v)
check()
if __name__=='__main__':
 io=k.PCB_IO_KICAD_SEXPR()
 lib=os.path.abspath('Live5.pretty')
 os.makedirs(lib,exist_ok=True)
 for f in B.GetFootprints():
  io.FootprintSave(lib,f)
 
 k.SaveBoard('live.kicad_pcb',B)
 table('bom','ref value mpn lcsc footprint hand_formed',bom)
 cpl=[(r,x,y,a,{'U1':90,'U3':270,'L1':180}.get(r,b))for r,x,y,a,b in cpl]
 table('cpl','Designator Mid_X Mid_Y Layer Rotation',cpl)
 table('bodies','ref shape x_mm y_mm z_mm dx_mm dy_mm dz_mm axis surface net',sol)
 br=k.LoadBoard('live.kicad_pcb')
 table('netlist','ref pin net x_mm y_mm side',sorted((fp.GetReference(),p.GetNumber(),p.GetNetname(),round(k.ToMM(p.GetPosition().x),5),round(H-k.ToMM(p.GetPosition().y),5),'through' if p.GetDrillSize().x else 'top')for fp in br.GetFootprints()for p in fp.Pads() if p.GetNetname()))
 json.dump([W,H,parts,lines,holes,art],open('board.json','w'))
 
