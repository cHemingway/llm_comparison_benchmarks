"""Everything in /app/output that comes from the finished layout. Run with a Python that has pcbnew, cadquery, cairosvg, pymupdf."""
import os,sys,csv,subprocess,zipfile,json,tempfile,glob
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import pcbnew as pn, design_data as D, bodies_data as B
R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..")); O=sys.argv[1] if len(sys.argv)>1 else os.path.join(R,"..","output"); os.makedirs(O,exist_ok=True)
PCB=R+"/hvbuck5v.kicad_pcb"; t=tempfile.mkdtemp()
run=lambda *a: subprocess.run(a,check=True,capture_output=True)
f3=lambda v:("%.3f"%(v+0.0)).replace("-0.000","0.000")
def w(name,hdr,rows):
    with open(os.path.join(O,name),"w",newline="") as fh: c=csv.writer(fh,lineterminator="\n"); c.writerow(hdr); c.writerows(rows)
# --- gerbers and drill, origin = lower-left board corner
g=t+"/g"; os.makedirs(g)
run("kicad-cli","pcb","export","gerbers","--layers","F.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.SilkS,B.SilkS,Edge.Cuts","--use-drill-file-origin","--subtract-soldermask","-o",g+"/",PCB)
run("kicad-cli","pcb","export","drill","--drill-origin","plot","--excellon-units","mm","--excellon-separate-th","-o",g+"/",PCB)
with zipfile.ZipFile(O+"/gerbers.zip","w",zipfile.ZIP_DEFLATED) as z:
    for p in sorted(glob.glob(g+"/*")):
        if not p.endswith(".gbrjob"): z.write(p,os.path.basename(p))
# --- schematic
run("kicad-cli","sch","export","pdf","--black-and-white","-o",O+"/schematic.pdf",R+"/hvbuck5v.kicad_sch")
# --- from the layout
b=pn.LoadBoard(PCB); o=b.GetDesignSettings().GetAuxOrigin(); XY=lambda q:((q.x-o.x)/1e6,-(q.y-o.y)/1e6)
key=lambda r:(r.rstrip("0123456789"),int(r.lstrip("ABCDEFGHIJKLMNOPQRSTUVWXYZ")))
F={f.GetReference():f for f in b.GetFootprints()}
rows=[]; cpl=[]; bom=[]
for r in sorted(F,key=key):
    f=F[r]
    for p in sorted(f.Pads(),key=lambda p:p.GetNumber()):
        x,y=XY(p.GetPosition()); side="through" if p.GetAttribute()==pn.PAD_ATTRIB_PTH else ("bottom" if f.IsFlipped() else "top"); rows.append([r,p.GetNumber(),p.GetNetname(),f3(x),f3(y),side])
    if r[0]!="J":
        x,y=XY(f.GetPosition()); cpl.append([r,f3(x),f3(y),"Bottom" if f.IsFlipped() else "Top",int(round(f.GetOrientationDegrees()))%360])
        bom.append([r,f.GetValue(),f.GetFieldText("MPN"),f.GetFieldText("LCSC"),str(f.GetFPID().GetLibItemName()),"no"])
w("netlist.csv",["ref","pin","net","x_mm","y_mm","side"],rows); w("cpl.csv",["Designator","Mid X","Mid Y","Layer","Rotation"],cpl); w("bom.csv",["ref","value","mpn","lcsc","footprint","hand_formed"],bom)
w("voltages.csv",["net","min_v","max_v","kind"],[[n,-358,358,"mains"] for n in("L","L_F","L_C","D_MID")]+[["HV1",160,358,"steady"],["HV2",160,358,"steady"],["SW",-1.2,358,"switching"],["CS",-1.2,358.3,"switching"],["VCC",3.8,363.5,"switching"],["+5V",4.6,5.45,"steady"],["N",0,0,"steady"]])
w("bodies.csv","ref shape x_mm y_mm z_mm dx_mm dy_mm dz_mm axis surface net".split(),[[s[0],"box",*map(f3,s[3:9]),"",s[1],s[2]] for s in sorted(B.solids(),key=lambda s:key(s[0]))])
# --- STEP
import cadquery as cq
bd=cq.Workplane("XY").box(D.W,D.H,D.T,centered=False).translate((0,0,-D.T))
for r in D.HOLES: x,y,_=D.PLACE[r]; bd=bd.cut(cq.Workplane("XY").center(x,y).circle(D.DRILL/2).extrude(-D.T-1))
A=cq.Assembly(name="hvbuck5v"); A.add(bd,name="board",color=cq.Color(.1,.45,.2)); cnt={}
COL={"F":(.92,.92,.88),"R":(.12,.12,.12),"C":(.72,.55,.38),"L":(.3,.3,.32),"D":(.1,.1,.1),"U":(.1,.1,.1)}
for s in B.solids():
    cnt[s[0]]=cnt.get(s[0],0)+1; q=cq.Workplane("XY").box(*s[6:9],centered=False).translate(s[3:6]); A.add(q,name="%s_%d_%s"%(s[0],cnt[s[0]],s[1]),color=cq.Color(*((.75,.75,.78) if s[1]=="metal" else COL[s[0][0]])))
for p in b.GetPads():
    s=pn.SHAPE_POLY_SET(); p.TransformShapeToPolygon(s,pn.F_Cu,0,5000,pn.ERROR_INSIDE); bb=s.BBox(); x0,y1=XY(bb.GetOrigin()); x1,y0=XY(bb.GetEnd())
    q=cq.Workplane("XY").box(x1-x0,y1-y0,.035,centered=False).translate((x0,y0,0))
    if p.GetAttribute()==pn.PAD_ATTRIB_PTH:
        cx,cy=XY(p.GetPosition()); q=cq.Workplane("XY").center(cx,cy).circle(D.HPAD/2).circle(D.DRILL/2).extrude(.035)
    A.add(q,name="pad_%s_%s"%(p.GetParentFootprint().GetReference(),p.GetNumber()),color=cq.Color(.85,.65,.2))
A.export(O+"/assembly.step")
# --- pcb.pdf: 8:1 on A4 landscape
import cairosvg,pymupdf
doc=pymupdf.open(); K=8.0; mm=72/25.4
def page(title,note,layers,extra=()):
    s=t+"/x.svg"; run("kicad-cli","pcb","export","svg","--layers",layers,"--mode-single","--page-size-mode","2","--exclude-drawing-sheet",*extra,"-o",s,PCB); cairosvg.svg2pdf(url=s,write_to=t+"/x.pdf")
    q=pymupdf.open(t+"/x.pdf"); r=q[0].rect; W=r.width/ r.height*0+ (D.W+.1)*K*mm; H=W*r.height/r.width
    p=doc.new_page(width=297*mm,height=210*mm); x0=(297*mm-W)/2; y0=30*mm; p.show_pdf_page(pymupdf.Rect(x0,y0,x0+W,y0+H),q,0)
    p.insert_text((20*mm,14*mm),title,fontsize=15); p.insert_text((20*mm,21*mm),note,fontsize=9); return p,x0,y0
page("Top copper (F.Cu)","Seen from the top. Scale 8:1. Board %.2f x %.2f mm, 0.8 mm FR4, 35 um copper."%(D.W,D.H),"F.Cu,Edge.Cuts",["--black-and-white"])
page("Bottom copper (B.Cu)","Seen from the top, through the board. Scale 8:1. Large area is the neutral plane; it stops 1.5 mm or more from L and L_F.","B.Cu,Edge.Cuts",["--black-and-white"])
page("Bottom copper and legend, as seen from the bottom","Mirrored view. Scale 8:1. The wire holes are marked on this side.","B.Cu,B.SilkS,Edge.Cuts",["--mirror"])
p,x0,y0=page("Component positions (top side, all parts)","Outline = largest datasheet size. Bar = cathode (D1-D4, D6); mark on U1 = pin 1. Scale 8:1. Positions in cpl.csv: mm from the lower-left corner, y up.","F.Mask,F.Fab,F.SilkS,Edge.Cuts")
for r,(l,n) in D.HOLES.items(): x,y,_=D.PLACE[r]; p.insert_text((x0+(x-.35*len(l))*K*mm,y0+(D.H-y+.25)*K*mm),l,fontsize=15,color=(0.8,0,0))
tb=[["ref","x","y","rot"]]+[[c[0],c[1],c[2],str(c[4])] for c in cpl]
for i,c in enumerate(tb[1:]):
    col=i//7; p.insert_text(((20+62*col)*mm,(152+(i%7)*6)*mm),"%-3s  %s  x %s  y %s  rot %s"%(c[0],"",c[1],c[2],c[3]),fontsize=9)
doc.save(O+"/pcb.pdf",garbage=4,deflate=True)
ver=subprocess.run(["kicad-cli","version"],capture_output=True,text=True).stdout.strip()
import numpy,shapely
json.dump({"topology":"half-wave rectified non-isolated high-side buck","line":"L","neutral":"N","output":"+5V","fuse":"F1","thickness_mm":D.T,"tools":["KiCad "+ver,"ngspice 42","Python "+sys.version.split()[0],"CadQuery "+cq.__version__,"NumPy "+numpy.__version__,"Shapely "+shapely.__version__]},open(O+"/design.json","w"),indent=1)
print(sorted(os.listdir(O)))
