"""3D spacing check on the finished board file + worst-case part bodies. Exact shapes: pads, tracks, vias, polygons, filled zone, lead/terminal boxes."""
import os,sys,math,itertools
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import pcbnew as pn, numpy as np
from shapely.geometry import Polygon,box
from shapely.ops import unary_union
import design_data as D, bodies_data as B
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..")
b=pn.LoadBoard(R+"/hvbuck5v.kicad_pcb"); o=b.GetDesignSettings().GetAuxOrigin()
conv=lambda q:((q.x-o.x)/1e6,-(q.y-o.y)/1e6)
def polys(s):
    out=[]
    for i in range(s.OutlineCount()):
        c=s.Outline(i); p=Polygon([conv(c.CPoint(k)) for k in range(c.PointCount())],[[conv(s.Hole(i,h).CPoint(k)) for k in range(s.Hole(i,h).PointCount())] for h in range(s.HoleCount(i))]); out.append(p.buffer(0))
    return out
S=[]  # net, tag, polygon, z0, z1
T=D.T
def add(net,tag,ps,z0,z1): S.extend((net,tag,p,z0,z1) for p in ps)
LAY={pn.F_Cu:(0,.035),pn.B_Cu:(-T-.035,-T)}
def item(it,net,tag):
    for l,(z0,z1) in LAY.items():
        if it.IsOnLayer(l):
            s=pn.SHAPE_POLY_SET(); it.TransformShapeToPolygon(s,l,0,2000,pn.ERROR_INSIDE); add(net,tag,polys(s),z0,z1)
for f in b.GetFootprints():
    for p in f.Pads(): item(p,p.GetNetname(),"pad "+f.GetReference()+"."+p.GetNumber())
for t in b.GetTracks(): item(t,t.GetNetname(),"track/via")
for d in b.GetDrawings():
    if d.IsOnCopperLayer(): item(d,d.GetNetname(),"copper")
for z in b.Zones():
    for l,(z0,z1) in LAY.items():
        if z.IsOnLayer(l): add(z.GetNetname(),"plane",polys(z.GetFilledPolysList(l)),z0,z1)
for ref,surf,net,x,y,z,dx,dy,dz in B.solids():
    if surf=="metal": add(net,"terminal "+ref,[box(x,y,x+dx,y+dy)],z,z+dz)
# wires soldered in the four holes, 1 mm wire + 2 mm below the board
for r,(lab,net) in D.HOLES.items():
    X,Y,_=D.PLACE[r]; from shapely.geometry import Point; add(net,"wire "+r,[Point(X,Y).buffer(.8)],-T-2.0,2.0)
# RMS voltages at 253 V, larger of no-load / loaded bus and SW stuck at either level
th=np.linspace(0,2*np.pi,2000,endpoint=False); vl=358*np.sin(th); hv=np.full_like(vl,358.)
V={"L":[vl],"L_F":[vl],"L_C":[vl],"D_MID":[vl,hv,np.maximum(vl,0)],"HV1":[hv],"HV2":[hv],"+5V":[np.full_like(vl,5.)],"N":[0*vl]}
for k in("SW","CS","VCC"): V[k]=[hv,0*vl]
SW={"SW","CS","VCC"}
def need(a,b):
    if {a,b}=={"L","L_F"}: return 0
    if {a,b}<=SW or {a,b}<={"+5V","N"} or {a,b}<={"HV1","HV2"}: return .10     # < 50 V apart: board maker's limit
    rms=max(math.sqrt(np.mean((x-y)**2)) for x in V[a] for y in V[b])
    s=float(np.interp(rms,[125,250,400,500,630],[.25,.42,.75,1.0,1.8]))
    air=1.5 if {"L","L_F"}&{a,b} else .5
    return max(s,air)
res={}
for (n1,t1,p1,a0,a1),(n2,t2,p2,b0,b1) in itertools.combinations(S,2):
    if n1==n2: continue
    k=tuple(sorted((n1,n2))); dz=max(a0-b1,b0-a1,0); d=math.hypot(p1.distance(p2),dz)
    if k not in res or d<res[k][0]: res[k]=(d,t1,t2)
bad=0
print("%-14s %8s %8s"%("nets","actual","needed"))
for k,(d,t1,t2) in sorted(res.items(),key=lambda x:x[1][0]-need(*x[0])):
    n=need(*k); ok=d>=n-1e-3; bad+=not ok; print("%-14s %7.2f  %7.2f  %s  %s / %s"%("-".join(k),d,n,"ok" if ok else "FAIL",t1,t2))
print("FAILURES:",bad)
# body collisions
so=B.solids(); col=[]
for i,j in itertools.combinations(so,2):
    if i[0]!=j[0] and all(i[3+k]<j[3+k]+j[6+k]-1e-6 and j[3+k]<i[3+k]+i[6+k]-1e-6 for k in range(3)): col.append((i[0],j[0]))
print("body collisions:",col); x=[s[3] for s in so]+[s[3]+s[6] for s in so]; y=[s[4] for s in so]+[s[4]+s[7] for s in so]; h=max(s[5]+s[8] for s in so)
W=max(x+[D.W])-min(x+[0]); Hh=max(y+[D.H])-min(y+[0]); print("box %.2f x %.2f x %.2f mm = %.0f mm3"%(W,Hh,h+T,W*Hh*(h+T)))
sys.exit(bool(bad or col))
