import json,csv,re,zipfile,os
from collections import Counter
from itertools import combinations
from board import geom,req,parts,pads,out,table
def rows(a):return list(csv.DictReader(open(out+a+'.csv')))
def maprefs(name,key='ref'):return {q[key] for q in rows(name)}
with zipfile.ZipFile(out+'gerbers.zip') as z:
 assert len(z.namelist())==8 and z.testzip()==None
 gt=z.read('live-F_Cu.gtl').decode()
 parsed={}
 for l in gt.splitlines():
  if l.startswith("%TO.P,"):r,p=l[6:-2].split(",")
  if l.startswith("%TO.N,"):n=l[6:-2]
  if l.startswith("%TD"):r=None
  if l.startswith("X") and "D03" in l and r:
   x,y=map(int,l[1:-4].split("Y"));parsed[r,p]=(n,x*1e-6,y*1e-6);r=None
 assert len(parsed)==len(rows('netlist'))==len(pads),(len(parsed),len(pads))
 for q in rows('netlist'):
  n,x,y=parsed[q['ref'],q['pin']]
  assert max(abs(x-float(q['x_mm'])),abs(y-float(q['y_mm'])))<.00001 and n==q['net']
 print(len(pads),'pad/net records match X2 Gerber')
assert maprefs('bom')==maprefs('bodies')==maprefs('cpl','Designator')==set(parts)-{'J1','J2','J3','J4'}
print(len(maprefs('bom')),'components /',len(rows('bodies')),'solids')
vs=[
('L',-358,358,'mains'),('AC',-358,358,'mains'),('LIM',-358,358,'mains'),('MID',-358,358,'mains'),
('RAW',338,358,'steady'),('DM',324,370,'steady'),('BUS',310,378,'steady'),
('N',0,0,'steady'),('V5',4.5,5.5,'steady'),('SW',-10,410,'switching'),('LX',-6,255,'switching'),
('VDD',-6,416,'switching'),('COL',-10,416,'switching'),('FB',-10,414,'switching'),
('LED',0,5.5,'steady'),('K',0,5.5,'steady'),('SENSE',2.1,2.9,'steady'),('AN',4.5,5.5,'steady'),('G',0,.2,'steady'),('Z',0,.25,'steady')]
assert set(x[0] for x in vs)=={n for n,x,y in parsed.values()}
table('voltages','net min_v max_v kind',vs)
json.dump(dict(topology='Non-isolated high-side buck with half-wave rectification',line='L',neutral='N',output='V5',fuse='F1',thickness_mm=1.6,tools=['KiCad 10.0.9','pcbnew 10.0.9','ngspice 42','CadQuery 2.8.0','Python 3.12.3']),open(out+'design.json','w'),indent=2)
for lim in [.17,.51,.69,.88,1.5]:
 ds=[]
 for (r,n,g,z,Z,t),(s,m,h,u,U,v) in combinations(geom,2):
  if not n or not m or n==m or req(n,m)!=lim:continue
  d=(g.distance(h)**2+max(0,z-U,u-Z)**2)**.5
  ds.append((d,r,n,s,m))
 print(lim,min(ds));assert min(ds)[0]>=lim-1e-5
