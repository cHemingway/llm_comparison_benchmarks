"""Independent clearance check from the delivered board + bodies.csv. Rules re-derived from the brief."""
import sys,csv,math,itertools
import pcbnew as pn, numpy as np
from shapely.geometry import Polygon,box,Point; from shapely.ops import unary_union
b=pn.LoadBoard('/app/design/kicad/psu.kicad_pcb'); mm=pn.ToMM; ao=b.GetDesignSettings().GetAuxOrigin()
def poly(ps):
    o=[]
    for i in range(ps.OutlineCount()):
        f=lambda l:[(mm(l.CPoint(k).x-ao.x),mm(ao.y-l.CPoint(k).y)) for k in range(l.PointCount())]
        o.append(Polygon(f(ps.Outline(i)),[f(ps.Hole(i,h)) for h in range(ps.HoleCount(i))]).buffer(0))
    return unary_union(o)
C={}
for lay,z in((pn.F_Cu,'top'),(pn.B_Cu,'bot')):
    for t in list(b.GetTracks())+list(b.GetPads()):
        if t.IsOnLayer(lay):
            s=pn.SHAPE_POLY_SET(); t.TransformShapeToPolygon(s,lay,0,5000,pn.ERROR_OUTSIDE); C.setdefault((z,t.GetNetname()),[]).append(poly(s))
    for Z in b.Zones():
        if not Z.GetIsRuleArea() and Z.IsOnLayer(lay): C.setdefault((z,Z.GetNetname()),[]).append(poly(Z.GetFilledPolysList(lay)))
C={k:unary_union(v) for k,v in C.items()}
bod=[]
for r in csv.DictReader(open('/app/output/bodies.csv')):
    if r['surface']=='metal':
        x,y,z,dx,dy,dz=[float(r[k+'_mm']) for k in('x','y','z','dx','dy','dz')]; bod.append((r['ref'],r['net'],box(x,y,x+dx,y+dy),z,z+dz))
rms={}  # generous RMS at 253 V
PRE={'L','L_FUSED'};HV={'HV_RECT','HV_BUS'};S={'SW','CS','VCC','FB_K'};LO={'N','+5V'}
def surf(V): return float(np.interp(V,[0,50,125,250,400,500,630,800],[.2,.2,.25,.42,.75,1.0,1.8,1.8]))
def need(a,b):
    s={a,b}
    if s<=HV or s<=S or s<=LO or a==b: return 0.10,'<50V'
    ac=PRE|{'AC_CLAMPED'}
    V=0 if s<=ac else 438 if s&ac and s&HV else 300 if s&ac and s&S else 253 if s&ac else 358
    air=1.5 if s&PRE else .5
    return max(air,surf(V)),f'{V}V'
res=[]
for (la,na),(lb,nb) in itertools.combinations(C,2):
    if na==nb: continue
    if {na,nb}=={'L','L_FUSED'}: continue
    d=C[la,na].distance(C[lb,nb])
    if la==lb: res.append((d-need(na,nb)[0],'copper '+la,na,nb,d,need(na,nb)))
    elif {na,nb}&PRE: res.append((d-1.5,'planar top/bottom',na,nb,d,need(na,nb)))
for r,n,p,z0,z1 in bod:
    for (l,m),q in C.items():
        if m!=n and {m,n}!={'L','L_FUSED'}:
            d=p.distance(q); d=math.hypot(d,max(0,z0)) if l=='top' else math.hypot(d,.8)
            if l=='top' or {m,n}&PRE: res.append((d-need(n,m)[0],f'{r} body-{l} copper',n,m,d,need(n,m)))
for A,B_ in itertools.combinations(bod,2):
    if A[1]!=B_[1] and {A[1],B_[1]}!={'L','L_FUSED'}:
        dz=max(0,A[3]-B_[4],B_[3]-A[4]); d=math.hypot(A[2].distance(B_[2]),dz); res.append((d-need(A[1],B_[1])[0],f'{A[0]}-{B_[0]} terminals',A[1],B_[1],d,need(A[1],B_[1])))
res.sort(key=lambda r:r[0])
bad=[r for r in res if r[0]<-1e-3]; print('pairs',len(res),'violations',len(bad))
seen=set()
for m,w,a,c,d,n in res:
    k=(frozenset((a,c)))
    if k in seen: continue
    seen.add(k)
    if n[1]!='<50V' or m<0: print(f'{a:>10}-{c:<10} {w:<26} actual {d:.3f} need {n[0]:.2f} ({n[1]})')
# part collisions and pad cover
all_=[(r['ref'],box(float(r['x_mm']),float(r['y_mm']),float(r['x_mm'])+float(r['dx_mm']),float(r['y_mm'])+float(r['dy_mm']))) for r in csv.DictReader(open('/app/output/bodies.csv'))]
m=min((p.distance(q),a,c) for (a,p),(c,q) in itertools.combinations(all_,2) if a!=c); print('closest parts',m); 
x=[p.bounds for _,p in all_]; print('extent',min(i[0] for i in x),min(i[1] for i in x),max(i[2] for i in x),max(i[3] for i in x))
for f in b.GetPads(): 
    if f.GetAttribute()==pn.PAD_ATTRIB_PTH:
        hp=Point(mm(f.GetPosition().x-ao.x),mm(ao.y-f.GetPosition().y)).buffer(.85); print('hole',f.GetParentFootprint().GetReference(),'to nearest body',min((round(hp.distance(p),2),a) for a,p in all_))
