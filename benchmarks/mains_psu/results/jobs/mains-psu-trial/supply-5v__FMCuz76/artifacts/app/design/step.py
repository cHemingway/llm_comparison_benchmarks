import cadquery as cq, csv,json,os
from cadquery import Vector as V, Solid
import pcbnew as k
W,H,parts,lines,holes,art=json.load(open('board.json'))
A=cq.Assembly(name='LIVE5')
def put(a,s,n,c):
 a.add(s,name=n,color=cq.Color('#'+c))
def block(x,y,z,w,h,d):
 return Solid.makeBox(w,h,d,V(x,y,z))
def cyl(x,y,z,r,h):
 return Solid.makeCylinder(r,h,V(x,y,z))
panel=block(0,0,-1.6,W,H,1.6)
rings=[]
for x,y,d in holes:
 bore=cyl(x,y,-2,d/2,3)
 panel=panel.cut(bore)
 if d>1:
  for z in [-1.6,-.025]:
   rings.append(cyl(x,y,z,1.25,.025).cut(bore))
 else:rings.append(cyl(x,y,-1.6,.19,1.6).cut(bore))
put(A,panel,'FR4','115645')
put(A,cq.Compound.makeCompound(rings),'Plating','cfaa66')
br=k.LoadBoard('live.kicad_pcb')
pads=[]
for f in br.GetFootprints():
 for p in f.Pads():
  if p.GetDrillSize().x:continue
  x,y=[k.ToMM(i) for i in p.GetPosition()];w,h=[k.ToMM(i) for i in p.GetSize()]
  pads.append(block(x-w/2,H-y-h/2,-.025,w,h,.025))
put(A,cq.Compound.makeCompound(pads),'Lands','ceb67e')
groups={}
for j,r in enumerate(csv.DictReader(open('../output/bodies.csv'))):
 ref=r['ref']
 if ref not in groups:groups[ref]=cq.Assembly(name=ref)
 g=groups[ref]
 x,y,z,w,h,d=(float(r[m+'_mm']) for m in ('x','y','z','dx','dy','dz'))
 ax=r['axis']
 if ax=='z':s=cyl(x+w/2,y+h/2,z,w/2,d)
 elif ax=='x':s=Solid.makeCylinder(d/2,w,V(x,y+h/2,z+d/2),V(1,0,0))
 else:s=block(x,y,z,w,h,d)
 c='bfc6ce' if r['surface']=='metal' else '28303a'
 if r['surface']!='metal':
  if ref[0]=='F':c='9ac2bb'
  if ref[0]=='C' and ref not in ('C1','C2','C8'):c='b98c5a'
  if ref[0]=='L':c='424751'
  if ref=='RV1':c='234685'
 if ax=='z':
  top=cyl(x+w/2,y+h/2,z+d-.23,w/2,.23)
  s=s.cut(top)
  put(g,top,'vent','c7ccd2')
  c='334555' if ref!='C8' else '6194a4'
 put(g,s,'body'+str(j),c)
for r,g in groups.items():A.add(g)
for j,(x,y,s,h,a) in enumerate(art):
 t=cq.Workplane().text(s,1.32*h,.012,font='DejaVu Sans',combine=False).val().translate((x,y,0))
 put(A,t,'Legend'+str(j),'f5f4db')
A.save('../output/assembly.step')
q=cq.importers.importStep('../output/assembly.step')
bb=q.val().BoundingBox()
print('Readback',bb.xlen,bb.ylen,bb.zlen,len(q.solids().vals()), all(t.isValid() for t in q.solids().vals()))
