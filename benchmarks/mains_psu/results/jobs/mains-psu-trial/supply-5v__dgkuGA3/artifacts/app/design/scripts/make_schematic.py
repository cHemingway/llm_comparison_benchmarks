"""Writes hvbuck5v.kicad_sch + symbol library from design_data.py (same parts, pins and nets as the board)."""
import os,sys,uuid
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import design_data as D
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),".."); G=2.54
U=lambda k:str(uuid.uuid5(uuid.NAMESPACE_URL,"hvbuck5v/"+k)); SHEET=U("root")
n=lambda v:("%.4f"%v).rstrip("0").rstrip(".") if v else "0"
def poly(pts,w=.254,fill="none"): return "(polyline (pts %s) (stroke (width %s) (type default)) (fill (type %s)))"%(" ".join("(xy %s %s)"%(n(a),n(b)) for a,b in pts),w,fill)
def rect(a,b,c,d,fill="none"): return "(rectangle (start %s %s) (end %s %s) (stroke (width .254) (type default)) (fill (type %s)))"%(n(a),n(b),n(c),n(d),fill)
def arc(a,m,b): return "(arc (start %s %s) (mid %s %s) (end %s %s) (stroke (width .254) (type default)) (fill (type none)))"%tuple(map(n,(*a,*m,*b)))
def pin(num,name,x,y,ang,l): return '(pin passive line (at %s %s %d) (length %s) (name "%s" (effects (font (size 1.27 1.27)))) (number "%s" (effects (font (size 1.1 1.1)))))'%(n(x),n(y),ang,n(l),name,num)
P2=lambda l,names=("~","~"):[pin("1",names[0],-3.81,0,0,l),pin("2",names[1],3.81,0,180,l)]
def diode(extra): return [poly([(1.27,1.27),(1.27,-1.27),(-1.27,0),(1.27,1.27)]),*extra]+P2(2.54,("K","A"))
SYM={ # drawn horizontally, pin 1 left
"R":[rect(-2.54,1.016,2.54,-1.016)]+P2(1.27),
"F":[rect(-2.54,1.016,2.54,-1.016),poly([(-2.54,0),(2.54,0)])]+P2(1.27),
"C":[poly([(-.508,1.9),(-.508,-1.9)],.4),poly([(.508,1.9),(.508,-1.9)],.4)]+P2(3.302),
"L":[arc((-2.54+1.27*i,0),(-1.905+1.27*i,.635),(-1.27+1.27*i,0)) for i in range(4)]+P2(1.27),
"D":diode([poly([(-1.27,1.27),(-1.27,-1.27)])]),
"TVS":diode([poly([(-1.778,1.27),(-1.27,1.27),(-1.27,-1.27),(-.762,-1.27)])]),
"TVS_BI":[poly([(0,1.27),(0,-1.27)]),poly([(-.508,1.27),(0,1.27)]),poly([(0,-1.27),(.508,-1.27)]),poly([(-2.54,1.27),(-2.54,-1.27),(0,0),(-2.54,1.27)]),poly([(2.54,1.27),(2.54,-1.27),(0,0),(2.54,1.27)])]+P2(1.27),
"WIRE":["(circle (center 0 0) (radius 1.27) (stroke (width .254) (type default)) (fill (type background)))",pin("1","~",3.81,0,180,2.54)],
"BP2525AHL":[rect(-12.7,12.7,15.24,-12.7,"background"),pin("4","DRAIN",-17.78,2.54,0,5.08),pin("3","VCC",20.32,10.16,180,5.08),pin("2","SEL",20.32,2.54,180,5.08),pin("1","GND",20.32,-5.08,180,5.08),pin("5","CS",20.32,-10.16,180,5.08)],
}
KIND={"F1":"F","L1":"L","D5":"TVS_BI","D6":"TVS","U1":"BP2525AHL","D1":"D","D2":"D","D3":"D","D4":"D"}
kind=lambda r:KIND.get(r,"WIRE" if r[0]=="J" else r[0])
def symdef(k,pre=""):
    hide="" if k=="BP2525AHL" else " (pin_numbers (hide yes)) (pin_names (offset 0) (hide yes))"
    pr="".join('(property "%s" "%s" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))'%q for q in(("Reference",{"WIRE":"J","BP2525AHL":"U","TVS":"D","TVS_BI":"D"}.get(k,k)),("Value",k),("Footprint",""),("Datasheet","")))
    return '(symbol "%s%s"%s (exclude_from_sim no) (in_bom yes) (on_board yes) %s (symbol "%s_1_1" %s))'%(pre,k,hide,pr,k," ".join(SYM[k]))
out=[]; ends={}
def comp(ref,gx,gy,rot=0,tx=None,ty=None,just="left"):
    """rot: 0 pin1 left; 270 pin 1 top; 90 pin 1 bottom; 180 pin 1 right"""
    x,y=gx*G,gy*G; k=kind(ref)
    if ref in D.PARTS: v,mpn,lcsc,fp,_,desc,_m=D.PARTS[ref]
    else: v,mpn,lcsc,fp,desc=D.HOLES[ref][0],"","","WireHole_1.1mm","Plated hole for soldered wire, 1.1 mm"
    if k=="BP2525AHL": rx,ry,vx,vy=x-12.7,y-17.2,x-12.7,y-14.6
    elif k=="WIRE": rx,ry,vx,vy=(x-1.3,y-4.4,x-1.3,y-2.3) if rot==0 else (x-1,y-4.4,x-1,y-2.3)
    elif rot in(90,270): rx,ry,vx,vy=x+2.6,y-1.2,x+2.6,y+1.2
    elif ref=='R3': rx,ry,vx,vy=x-2,y+2.8,x-2,y+5.2
    else: rx,ry,vx,vy=x-5.5,y-5.4,x-5.5,y-3.0
    fa=90 if rot in(90,270) else 0
    f=lambda nm,val,a,b,hide,s=1.5:'(property "%s" "%s" (at %s %s %d) (effects (font (size %s %s)) (justify %s)%s))'%(nm,val,n(a),n(b),fa,s,s,'right' if rot==180 and k!='WIRE' else 'left'," (hide yes)" if hide else "")
    pins="".join('(pin "%s" (uuid "%s"))'%(p,U(ref+p)) for p in (("1","2","3","4","5") if ref=="U1" else ("1",) if ref[0]=="J" else ("1","2")))
    bom="no" if ref[0]=="J" else "yes"
    out.append('(symbol (lib_id "hvbuck5v:%s") (at %s %s %d) (unit 1) (exclude_from_sim no) (in_bom %s) (on_board yes) (dnp no) (uuid "%s") %s %s (instances (project "hvbuck5v" (path "/%s" (reference "%s") (unit 1)))))'%(
      k,n(x),n(y),rot,bom,U(ref),f("Reference",ref,rx,ry,False)+f("Value",v,vx,vy,False)+f("Footprint","hvbuck5v:"+fp,x,y,True)+f("Datasheet","",x,y,True)+f("Description",desc,x,y,True)+(f("MPN",mpn,x,y,True)+f("LCSC",lcsc,x,y,True) if mpn else ""),pins,SHEET,ref))
W=[]
def wire(*p):
    for (a,b),(c,d) in zip(p,p[1:]):
        W.append(((a,b),(c,d)))
        out.append('(wire (pts (xy %s %s) (xy %s %s)) (stroke (width 0) (type default)) (uuid "%s"))'%(n(a*G),n(b*G),n(c*G),n(d*G),U("w%s"%((a,b,c,d),))))
def dot(a,b): out.append('(junction (at %s %s) (diameter 0) (color 0 0 0 0) (uuid "%s"))'%(n(a*G),n(b*G),U("j%s%s"%(a,b))))
def lab(net,a,b,ang=0): out.append('(global_label "%s" (shape passive) (at %s %s %d) (effects (font (size 1.5 1.5)) (justify %s)) (uuid "%s"))'%(net,n(a*G),n(b*G),ang,"left" if ang in(0,90) else "right",U("l%s%s%s"%(net,a,b))))
def text(s,a,b,size=1.6): out.append('(text "%s" (exclude_from_sim no) (at %s %s 0) (effects (font (size %s %s)) (justify left top)) (uuid "%s"))'%(s.replace("\n","\\n"),n(a*G),n(b*G),size,size,U("t"+s[:20])))
H=1.5
# ---- row 1: mains input
T,B=17,30
comp("J1",7,T); wire((7+H,T),(17-H,T)); comp("F1",17,T); wire((17+H,T),(28-H,T)); comp("R1",28,T); wire((28+H,T),(36,T),(45-H,T)); dot(36,T)
wire((36,T),(36,23.5-H)); comp("D5",36,23.5,270); wire((36,23.5+H),(36,B)); dot(36,B)
comp("D1",45,T,180); wire((45+H,T),(55-H,T)); comp("D2",55,T,180); wire((55+H,T),(63,T),(72-H,T)); dot(63,T)
wire((63,T),(63,23.5-H)); comp("C1",63,23.5,270); wire((63,23.5+H),(63,B)); dot(63,B)
comp("R2",72,T); wire((72+H,T),(81,T),(88,T)); dot(81,T); wire((81,T),(81,23.5-H)); comp("C2",81,23.5,270); wire((81,23.5+H),(81,B)); dot(81,B)
comp("J2",7,B); wire((7+H,B),(36,B),(63,B),(81,B),(88,B)); lab("HV2",88,T); lab("N",88,B)
lab("L",11,T,270); lab("L_F",22,T,270); lab("L_C",33,T,270); lab("D_MID",50,T,270); lab("HV1",60,T,270)
# ---- row 2: converter
ux,uy=26,45
comp("U1",ux,uy); wire((ux-7,uy-1),(12,uy-1)); lab("HV2",12,uy-1,180)
yV,yS,yG,yC=uy-4,uy-1,uy+2,uy+4; xr=ux+8; sw=49; LY=53; NB=64
wire((xr,yV),(41,yV),(55-H,yV)); dot(41,yV); comp("C3",41,yV+H,270); dot(41,yS)
wire((xr,yS),(41,yS),(sw,yS),(sw,yG),(sw,yC),(sw,LY),(sw,58-H)); wire((xr,yG),(sw,yG)); dot(sw,yG); dot(sw,yC); dot(sw,LY)
wire((xr,yC),(41-H,yC)); comp("R3",41,yC+0); wire((41+H,yC),(sw,yC)); lab("CS",37,yC,270); lab("VCC",47,yV,90)
comp("D4",55,yV); wire((55+H,yV),(62,yV),(62,LY)); dot(62,LY)
wire((sw,LY),(55-H,LY)); comp("L1",55,LY); wire((55+H,LY),(62,LY),(66,LY),(75,LY),(84,LY),(93,LY),(98,LY),(107-H,LY)); lab("SW",51,LY,270)
comp("D3",sw,58,270); wire((sw,58+H),(sw,NB)); dot(sw,NB)
for r,x in(("C4",66),("C5",75),("C6",84),("R4",93),("D6",98)):
    dot(x,LY); wire((x,LY),(x,58-H)); comp(r,x,58,270); wire((x,58+H),(x,NB)); dot(x,NB)
wire((42,NB),(sw,NB),(66,NB),(75,NB),(84,NB),(93,NB),(98,NB),(107-H,NB)); lab("N",42,NB,180); lab("+5V",104,LY,90)
comp("J3",107,LY,180); comp("J4",107,NB,180)
text("NOT ISOLATED - 0V is mains neutral and every node must be treated as live. 230 V AC only (207 to 253 V).",6,7,2.4)
text("Mains input: fuse, anti-surge resistor R1, 440 V clamp D5, half-wave rectifier (two in series), and\\nC1-R2-C2 (with R1) as reservoir and conducted-emission filter".replace("\\n","\n"),6,10.2,1.6)
text("5 V buck converter: U1 rides on the switch node; it senses the output through D4 while D3 conducts (SEL = GND selects 5 V)",6,36,1.6)
text("At 253 V AC:\nL, L_F, L_C, D_MID +/-358 V\nHV1, HV2 up to 358 V\nSW, CS -1 to 358 V\nVCC up to 5.3 V above SW",92,17,1.4)
text("R3 sets peak current: 200 mV / 0.91 ohm = 0.22 A\nR4 keeps the output in limits at no load\nD6 clamps the output if U1 loses control",6,60,1.6)
libs="".join(symdef(k,"hvbuck5v:") for k in SYM)
open(os.path.join(ROOT,"hvbuck5v.kicad_sch"),"w").write('(kicad_sch (version 20250114) (generator "eeschema") (generator_version "9.0") (uuid "%s") (paper "A4") (title_block (title "230 V AC to 5 V 50 mA non-isolated supply") (date "2026-12-28") (rev "1") (comment 1 "Half-wave rectified high-side buck, BP2525AHL")) (lib_symbols %s) %s (sheet_instances (path "/" (page "1"))) (embedded_fonts no))\n'%(SHEET,libs,"\n".join(out)))
open(os.path.join(ROOT,"hvbuck5v.kicad_sym"),"w").write('(kicad_symbol_lib (version 20241209) (generator "make_schematic") (generator_version "9.0") %s)\n'%"\n".join(symdef(k) for k in SYM))
open(os.path.join(ROOT,"sym-lib-table"),"w").write('(sym_lib_table (version 7) (lib (name "hvbuck5v")(type "KiCad")(uri "${KIPRJMOD}/hvbuck5v.kicad_sym")(options "")(descr "")))\n')
print("ok")
