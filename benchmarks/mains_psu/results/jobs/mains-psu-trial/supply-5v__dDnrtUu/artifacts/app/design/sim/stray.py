"""Method-of-moments estimate of the switch node's coupling to distant earth: SW-group copper + L1 at 1 V, every other net at 0 V, free space.
Net charge of the whole assembly per volt = effective common-mode capacitance. FR-4 ignored (it would strengthen shielding by the N pour)."""
import sys; import numpy as np, pcbnew as pn
from shapely.geometry import Polygon,Point; from shapely.ops import unary_union; from shapely.prepared import prep
b=pn.LoadBoard('/app/design/kicad/psu.kicad_pcb'); mm=pn.ToMM; ao=b.GetDesignSettings().GetAuxOrigin()
def poly(ps):
    o=[]
    for i in range(ps.OutlineCount()):
        f=lambda l:[(mm(l.CPoint(k).x-ao.x),mm(ao.y-l.CPoint(k).y)) for k in range(l.PointCount())]
        o.append(Polygon(f(ps.Outline(i)),[f(ps.Hole(i,h)) for h in range(ps.HoleCount(i))]).buffer(0))
    return unary_union(o)
SW={'SW','CS','VCC','FB_K'}
def solve(h,l1=.5):
    X=[];V=[]
    for lay,z in((pn.F_Cu,0),(pn.B_Cu,-.8)):
        C={0:[],1:[]}
        for t in list(b.GetTracks())+list(b.GetPads()):
            if t.IsOnLayer(lay): s=pn.SHAPE_POLY_SET(); t.TransformShapeToPolygon(s,lay,0,20000,pn.ERROR_OUTSIDE); C[int(t.GetNetname() in SW)].append(poly(s))
        for Z in b.Zones():
            if not Z.GetIsRuleArea() and Z.IsOnLayer(lay): C[0].append(poly(Z.GetFilledPolysList(lay)))
        for v,g in C.items():
            g=prep(unary_union(g)); 
            for x in np.arange(h/2,18.97,h):
                for y in np.arange(h/2,14.89,h):
                    if g.contains(Point(x,y)): X.append((x,y,z));V.append(v)
    import csv
    for r in csv.DictReader(open('/app/output/bodies.csv')): # bodies as conducting boxes: L1 at mean winding voltage, capacitors/fuse/diodes at quiet potential
        if r['ref'] in('L1','C1','C2','C3','C4','C6','C7','F1','D5') and r['surface']=='insulating':
            x,y,z,dx,dy,dz=[float(r[k+'_mm']) for k in('x','y','z','dx','dy','dz')]; v=l1 if r['ref']=='L1' else 0; H=h*1.0
            nx,ny,nz=[max(1,round(q/H)) for q in(dx,dy,dz)]
            for i in range(nx):
                for j in range(ny): X.append((x+(i+.5)*dx/nx,y+(j+.5)*dy/ny,z+dz));V.append(v)
            for k in range(nz):
                for i in range(nx): X+= [(x+(i+.5)*dx/nx,y,z+(k+.5)*dz/nz),(x+(i+.5)*dx/nx,y+dy,z+(k+.5)*dz/nz)];V+=[v,v]
                for j in range(ny): X+= [(x,y+(j+.5)*dy/ny,z+(k+.5)*dz/nz),(x+dx,y+(j+.5)*dy/ny,z+(k+.5)*dz/nz)];V+=[v,v]
    X=np.array(X)*1e-3;V=np.array(V,float); D=np.linalg.norm(X[:,None]-X[None],axis=2); np.fill_diagonal(D,h*1e-3/3.5255)
    q=np.linalg.solve(1/(4*np.pi*8.854e-12*D),V); return len(X),q.sum()*1e12
for h in(.5,.35): print(h,'L1 at 0.5:',solve(h),' L1 at 0:',solve(h,0.),flush=True)
