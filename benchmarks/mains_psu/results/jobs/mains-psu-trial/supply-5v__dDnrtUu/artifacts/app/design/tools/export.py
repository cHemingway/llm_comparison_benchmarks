import sys,csv,json,os,subprocess as sp
sys.path[:0]=['/app/design/layout','/app/design/tools']
import pcbnew as pn; from build import *; import bodies
O='/app/output/'; b=pn.LoadBoard('/app/design/kicad/psu.kicad_pcb'); mm=pn.ToMM; ao=b.GetDesignSettings().GetAuxOrigin()
g=lambda v:(round(mm(v.x-ao.x),4)+0.,round(mm(ao.y-v.y),4)+0.)
def w(n,h,R):
    with open(O+n,'w',newline='') as f: c=csv.writer(f); c.writerow(h); c.writerows(R)
fps=sorted(b.GetFootprints(),key=lambda f:(f.GetReference()[0],int(f.GetReference()[1:])))
w('netlist.csv',['ref','pin','net','x_mm','y_mm','side'],[[f.GetReference(),p.GetNumber(),p.GetNetname(),*g(p.GetPosition()),'through' if p.GetAttribute()==pn.PAD_ATTRIB_PTH else 'top' if p.IsOnLayer(pn.F_Cu) else 'bottom'] for f in fps for p in f.Pads()])
parts=[f for f in fps if f.GetReference()[0]!='W']
w('bom.csv',['ref','value','mpn','lcsc','footprint','hand_formed'],[[f.GetReference(),f.GetValue(),f.GetFieldText('MPN'),f.GetFieldText('LCSC'),str(f.GetFPID().GetLibItemName()),'no'] for f in parts])
w('cpl.csv',['Designator','Mid X','Mid Y','Layer','Rotation'],[[f.GetReference(),*('%.4fmm'%c for c in g(f.GetPosition())),'Top' if not f.IsFlipped() else 'Bottom','%g'%(f.GetOrientationDegrees()%360)] for f in parts])
w('bodies.csv','ref,shape,x_mm,y_mm,z_mm,dx_mm,dy_mm,dz_mm,axis,surface,net'.split(','),[[*r[:2],*(round(v,4)+0. for v in r[2:8]),*r[8:]] for r in bodies.rows()])
V=json.load(open('/app/design/sim/volt.json')); w('voltages.csv',['net','min_v','max_v','kind'],V)
json.dump({"topology":"half-wave rectified high-side buck, non-isolated","line":"L","neutral":"N","output":"+5V","fuse":"F1","thickness_mm":.8,"tools":["KiCad 10.0.9 (kicad-cli, pcbnew)","ngspice 42","Python 3 (numpy, scipy, shapely, CadQuery, matplotlib, reportlab)","own C++ placer and router (design/layout)"]},open(O+'design.json','w'),indent=1)
G='/app/design/gerbers/'; os.makedirs(G,exist_ok=True)
for f in os.listdir(G): os.remove(G+f)
K='/app/design/kicad/'; run=lambda *a: sp.run(a,check=True,stdout=sp.DEVNULL)
run('kicad-cli','pcb','export','gerbers','--use-drill-file-origin','--no-protel-ext','--subtract-soldermask','-l','F.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.SilkS,B.SilkS,Edge.Cuts','-o',G,K+'psu.kicad_pcb')
run('kicad-cli','pcb','export','drill','--drill-origin','plot','--excellon-separate-th','--format','excellon','-u','mm','-o',G,K+'psu.kicad_pcb')
z=O+'gerbers.zip'; os.path.exists(z) and os.remove(z)
import zipfile
with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED) as Z: [Z.write(G+f,f) for f in sorted(os.listdir(G)) if not f.endswith('gbrjob')]
print(sorted(os.listdir(G)))
run('kicad-cli','sch','export','pdf','-o',O+'schematic.pdf',K+'psu.kicad_sch')
