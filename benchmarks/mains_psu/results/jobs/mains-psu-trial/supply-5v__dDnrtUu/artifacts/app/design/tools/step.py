import csv,cadquery as cq,json
D=json.load(open('/app/output/design.json'))['thickness_mm']; BW,BH=18.97,14.89
H=[(float(r['x_mm']),float(r['y_mm'])) for r in csv.DictReader(open('/app/output/netlist.csv')) if r['side']=='through']
b=cq.Workplane('XY').box(BW,BH,D,centered=False).translate((0,0,-D)).faces('>Z').workplane(origin=(0,0,0)).pushPoints(H).hole(1.1)
A=cq.Assembly(name='psu'); A.add(b,name='board',color=cq.Color(.05,.35,.15))
R=list(csv.DictReader(open('/app/output/bodies.csv'))); n={}
def solid(r):
    x,y,z,dx,dy,dz=[float(r[k+'_mm']) for k in('x','y','z','dx','dy','dz')]
    if r['shape']=='box': return cq.Workplane('XY').box(dx,dy,dz,centered=False).translate((x,y,z))
    if r['axis']=='x': return cq.Workplane('YZ').circle(dy/2).extrude(dx).translate((x,y+dy/2,z+dz/2))
    return cq.Workplane('XZ').circle(dx/2).extrude(-dy).translate((x+dx/2,y,z+dz/2))
for ref in dict.fromkeys(r['ref'] for r in R):
    rs=[r for r in R if r['ref']==ref]; met=[solid(r) for r in rs if r['surface']=='metal']; ins=[solid(r) for r in rs if r['surface']!='metal']
    for i in ins:
        for m in met: i=i.cut(m)
        A.add(i,name=ref+'_body',color=cq.Color(.55,.45,.3) if ref[0]=='C' else cq.Color(.15,.15,.17))
    for k,m in enumerate(met): A.add(m,name=f'{ref}_pin{k+1}',color=cq.Color(.8,.8,.82))
A.export('/app/output/assembly.step')
bb=A.toCompound().BoundingBox(); print('box',bb.xlen,bb.ylen,bb.zlen,'vol',bb.xlen*bb.ylen*bb.zlen)
