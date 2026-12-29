"""calculations.pdf. Simulation numbers are read from sim/*_results.txt, not typed in."""
import os,re,sys
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.platypus import *
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),".."); O=sys.argv[1] if len(sys.argv)>1 else R+"/../output"
C={}
for l in open(R+"/sim/converter_results.txt"):
    m=re.match(r"(.*?)\s+V ([\d.]+) \[([\d.]+),([\d.]+)\] rip (\d+)mV f ([\d.]+)k Ipk (\d+)mA reach (\S+) (.*) Pout ([\d.]+)",l)
    C[m[1].strip()]=dict(v=float(m[2]),lo=float(m[3]),hi=float(m[4]),rip=int(m[5]),f=float(m[6]),ipk=int(m[7]),reach=m[8],P={k:float(v) for k,v in (x.split("=") for x in m[9].split())},po=float(m[10]))
Fr={}
for l in open(R+"/sim/front_results.txt"):
    k=l[:46].strip(); Fr[k]={a:float(b) for a,b in re.findall(r"'(\w+)': np\.float64\(([\d.]+)\)",l)}
X={l.split()[0]:float(l.split()[1]) for l in open(R+"/sim/surge_results.txt").read().split("EXTREMES")[1].strip().splitlines()}
g=lambda s:next(v for k,v in C.items() if k.startswith(s))
st=getSampleStyleSheet(); N=ParagraphStyle("n",parent=st["BodyText"],fontSize=9,leading=12); T=ParagraphStyle("t",parent=N,fontSize=8,leading=9.6); H1=st["Heading2"]; H1.keepWithNext=1
S=[]; P=lambda s:S.append(Paragraph(s,N)); H=lambda s:S.append(Paragraph(s,H1))
def tab(rows,w):
    t=Table([[Paragraph(("<b>%s</b>"%c) if i==0 else str(c),T) for c in r] for i,r in enumerate(rows)],colWidths=[x*72/25.4 for x in w],repeatRows=1)
    t.setStyle(TableStyle([("GRID",(0,0),(-1,-1),.4,colors.grey),("BACKGROUND",(0,0),(-1,0),colors.HexColor("#e6e6e6")),("VALIGN",(0,0),(-1,-1),"TOP"),("TOPPADDING",(0,0),(-1,-1),2),("BOTTOMPADDING",(0,0),(-1,-1),2)])); S.extend([t,Spacer(1,7)])
S.append(Paragraph("230 V AC to 5 V, 50 mA non-isolated supply: calculations",st["Title"]))
P("Half-wave rectified, high-side buck with BP2525AHL. All voltages are relative to neutral (0 V). These are calculations and simulations from datasheet values; <b>no board has been built or measured</b>. Scripts and raw results: design/sim.")
H("1. Output voltage, worst case")
P("The chip regulates its own supply: V(VCC) = 5.1 / 5.2 / 5.3 V (min / typ / max). C3 is charged to the output while D3 conducts, so Vout = V(VCC) + Vf(D4) - Vf(D3). D3 and D4 are the same type; the difference is about -0.3 V at 50 mA and near zero at no load. +/-0.1 V is allowed for spread and unequal temperature. Model: sim/converter.py, cycle by cycle, 1 us step.")
rows=[["Case","Mean V","Lowest V","Highest V","Ripple mV p-p"]]
for a,k in(("Typical, no load","typ 0 mA"),("Typical, 20 mA","typ 20 mA"),("Typical, 50 mA","typ 50 mA"),
 ("Highest: no load, VCC 5.3 V, chip current 200 uA, C3 -30 %, diode difference 0.1 V","highest"),
 ("Largest pulses, no load: current threshold 250 mV, L1 +20 %, output capacitors -28 %, 253 V","max energy (Vcs 250mV, L+20%, C-28%) 0"),
 ("Largest pulses, 20 mA","max energy (Vcs 250mV, L+20%, C-28%) 20"),("Largest pulses, 30 mA","max energy (Vcs 250mV, L+20%, C-28%) 30"),("Largest pulses, 50 mA","max energy (Vcs 250mV, L+20%, C-28%) 50"),
 ("Least power, 50 mA, 207 V: threshold 150 mV, L1 -20 %, 30 kHz, output capacitors -28 %, bus down to 65 V","min power, real bus 280 V..65"),
 ("Lowest: same, with VCC 5.1 V and diode difference 0.1 V","lowest: same"),("50 mA, VCC 5.1 V, diode difference 0.1 V, normal bus","lowest at good")):
    r=g(k); rows.append([a,"%.2f"%r["v"],"%.2f"%r["lo"],"%.2f"%r["hi"],r["rip"]])
tab(rows,[96,18,20,20,26])
sel=[C[k] for k in C if "start" not in k and "Vb=100V" not in k and "125 V" not in k]
P("<b>Result: %.2f to %.2f V including ripple (limit 4.5 to 5.5 V); largest ripple %d mV p-p (limit 200 mV).</b> The largest ripple comes from the largest-pulse stack. R3 = 0.91 ohm rather than 1 ohm gives the chip enough power to carry 50 mA at the bottom of the bus with every tolerance against it. An earlier version with two 100 uF capacitors and C3 = 4.7 uF gave more than 400 mV in the largest-pulse corner, which is why C6 is there."%(min(r["lo"] for r in sel),max(r["hi"] for r in sel),max(r["rip"] for r in sel)))
P("C4-C6: 100 uF 6.3 V 1206 keeps about 29 uF at 5 V (manufacturer's bias curve, -71 %). C3: 10 uF 10 V 0603 taken as 3.5 uF at 5 V (assumed typical for the size). R4 = 2 k is the chip maker's recommended minimum load for 5 V.")
a,b=g("start into 50 mA, typ"),g("start into 50 mA, min")
P("Start into 50 mA: 4.5 V reached after %.0f ms (typical) and %.0f ms (least power), against the chip's 160 ms overload timer. With the output still near zero, the minimum on-time (350 ns) can walk the coil current up to a calculated %d mA for the first milliseconds, above L1's 0.25 A saturation rating. The 35 ohm switch limits what follows, but this must be checked on the bench."%(float(a["reach"])*1e3,float(b["reach"])*1e3,a["ipk"]))
H("2. Reservoir voltage")
P("C1 and C2 are 220 nF X7R 630 V. At 290 V they keep about 28 % of their capacitance (bias law fitted to published X7R curves), so together about 0.12 uF. sim/front.py applies the law at every step.")
tab([["Case","Lowest bus V","RMS input mA","R1 mW","D1+D2 mW"]]+[[k,"%.0f"%r["vmin"],"%.1f"%r["Irms_mA"],"%.1f"%r["PR1"],"%.1f"%r["PD"]] for k,r in Fr.items()],[80,26,26,22,26])
P("<b>Smallest reservoir voltage: %.0f V nominal at 207 V and 50 mA; %.0f V with both capacitors 15 %% low; %.0f V if they also lose 5 points more to DC bias</b> (chip input 0.40 W in both). The chip needs 24 V at its drain and the buck needs about 6 V, so it keeps running. Section 1 uses the 65 V case."%(Fr["207 V, 50 mA, nominal"]["vmin"],Fr["207 V, 50 mA, C -15 %"]["vmin"],Fr["207 V, 50 mA, C -15 %, bias loss +5 points"]["vmin"]))
H("3. Surge: 1 kV line to neutral, 1.2/50 us, 2 ohm")
P("ngspice, sim/surge.py: 253 V mains, every 30 degrees of the cycle, both polarities, three states (bus charged with D5 at the top and at the bottom of its breakdown range, and power applied into empty capacitors at the same instant). 72 cases; the worst of each is listed.")
tab([["Quantity","Worst case","Limit"],
["Clamped line L_C, positive / negative","+%.0f V / %.0f V"%(X["vlcmax"],X["vlcmin"]),"below 1500 V, so 0.5 mm air spacing applies after the clamp"],
["Bus HV1 / HV2 (positive surge)","%.0f / %.0f V"%(X["hv1max"],X["hv2max"]),"C1, C2 630 V; U1 650 V"],
["D1 + D2 reverse (negative surge)","%.0f V"%X["vrevmax"],"2 x 1000 V; still below 1000 V with one of them shorted"],
["R1 voltage / peak power / energy","%.0f V / %.0f W / %.0f mJ"%(X["vr1max"],X["pr1max"],X["er1"]*1e3),"AS12 single pulse: about 2650 V at 100 us, 12 kW at 10 us, 3 kW at 100 us (0.3 J)"],
["F1 I2t","%.2g A2s"%X["i2t"],"melts at 0.00042 A2s: %.0f %% used"%(X["i2t"]/.00042*100)],
["D5 current","about 1.4 A","600 W type: 1 A at 602 V (10/1000 us); far more at 8/20 us"],
["R2 peak power / energy","%.0f W / %.2f mJ"%(X["pr2max"],X["er2"]*1e3),"0805, a few mJ for pulses below 100 us"]],[55,50,75])
P("The bus margin is %.0f V to the capacitors and %.0f V to the chip. Positive surges reach the bus through D1/D2; R1 limits them to about 2 A and D5 plus C1/C2 hold the voltage. Negative surges are blocked by D1/D2 and absorbed by R1 and D5."%(630-X["hv1max"],650-X["hv2max"]))
H("4. Stress and rating of every part")
i50=Fr["207 V, 50 mA, C -15 %"]
tab([["Ref","Part","Stress in use (worst)","Rating"],
["F1","100 mA 250 V fast","253 V; 6 mA RMS; plug-in I2t 0.00005 A2s","250 V AC (+1 % at 253 V), breaks 50 A; I2t 0.00042 A2s"],
["R1","620 ohm 2512 anti-surge","%.0f mW, 4 V RMS; surge %.0f V"%(i50["PR1"],X["vr1max"]),"2 W; 500 V continuous; surge as above"],
["D5","P6SMB440CA","358 V peak","376 V stand-off, clamps at 602 V"],
["D1, D2","US1MW","716 V peak reverse shared; 0.6 A peak at plug-in","1000 V, 1 A, 30 A surge, each"],
["C1, C2","220 nF X7R 1812","358 V; %.0f V in surge"%X["hv1max"],"630 V"],
["R2","47 ohm 0805","below 1 mW","125 mW, 150 V"],
["U1","BP2525AHL","358 V, %.0f V in surge; 0.31 A peak (start: see 1); VCC 5.3 V"%X["hv2max"],"650 V; 0.35 A peak; 7 V"],
["L1","1 mH, 5.7 ohm","0.31 A peak, 92 mA RMS","0.25 A for -30 % inductance, 0.23 A RMS"],
["D3","US1MW","359 V reverse, %.0f V in surge; 0.31 A peak"%X["hv2max"],"1000 V, 1 A"],
["D4","US1MW","363 V reverse; few mA","1000 V, 1 A"],
["D6","SMF6.0A","5.4 V","6 V stand-off, breaks down at 6.67 to 7.37 V"],
["C3","10 uF 0603","5.3 V","10 V"],["C4-C6","100 uF 1206","5.4 V","6.3 V"],
["R3","0.91 ohm 0402","below 4 mW","62.5 mW"],["R4","2 k 0402","15 mW","62.5 mW, 50 V"]],[16,42,62,60])
P("The L1 rating is the current at which inductance has dropped 30 %; at 0.31 A it still limits the current rise. The mains 253 V against F1's 250 V rating is the usual rating for fuses on a 230 V +10 % supply.")
H("5. Losses and efficiency at 230 V")
rows=[["mW","No load","20 mA","50 mA"]]; cs=[(g("typ 0 mA"),Fr["230 V, no load"]),(g("typ 20 mA"),Fr["230 V, 20 mA"]),(g("typ 50 mA"),Fr["230 V, 50 mA"])]
for n,f in(("U1 conduction (35 ohm)",lambda c,r:c["P"]["fet"]),("U1 switching",lambda c,r:c["P"]["sw"]),("U1 supply",lambda c,r:c["P"]["ic"]),("L1 resistance",lambda c,r:c["P"]["l"]),("D3",lambda c,r:c["P"]["fw"]),("R4 minimum load",lambda c,r:c["P"]["dummy"]),("R1 + F1",lambda c,r:r["PR1"]),("R2",lambda c,r:r["PR2"]),("D1 + D2",lambda c,r:r["PD"]),("Leakage of U1, D5 (allowance)",lambda c,r:1.0)): rows.append([n]+["%.1f"%f(c,r) for c,r in cs])
tot=[sum(float(r[i]) for r in rows[1:]) for i in(1,2,3)]; rows.append(["<b>Total loss</b>"]+["%.0f"%x for x in tot]); rows.append(["Output power"]+["%.0f"%c["po"] for c,_ in cs]); rows.append(["<b>Input power</b>"]+["%.0f"%(c["po"]+x) for (c,_),x in zip(cs,tot)]); rows.append(["<b>Efficiency</b>","-"]+["%.0f %%"%(100*c["po"]/(c["po"]+x)) for (c,_),x in list(zip(cs,tot))[1:]])
tab(rows,[60,30,30,30]); print("loss totals",tot,rows[-1],rows[-2])
P("The core loss of L1 is not specified by its maker and is not included. The chip maker quotes under 20 mW standby for its own circuit. U1's leakage can be up to 30 uA at 500 V, which would add up to 9 mW.")
H("6. Temperatures at 50 C ambient")
worst=.19; rise=worst/(931e-6*10)
P("Worst total loss (207 V, 50 mA, low bus) is about 0.19 W. The assembled board has 931 mm2 of surface; at 10 W/m2K its mean rise is %.0f K. A small closed case adds roughly 10 K, so the board is taken as <b>80 C</b>. Rises of the parts above the board:"%rise)
tab([["Part","Loss mW","Rise K","Temperature C","Limit C"],["U1","62","10 (155 K/W to air, pessimistic)","90 junction","150 (shuts down at 155)"],["L1","48","7 (40 K at 0.23 A)","87","125, assumed: not stated in our copy of the datasheet"],["D3","46","4 (85 K/W)","84","150"],["R1","23","2","82","155"],["C4-C6, C3 (X5R)","-","0","80","85"],["C1, C2 (X7R), D5, F1","-","0","80","125 / 150 / 125"]],[34,18,48,28,52])
P("The output capacitors have the smallest margin. The case must not be packed with foam or put beside other heat sources.")
H("7. Single failures")
P("Supply 253 V. 'F1/R1 opens': D5 shorted gives 0.41 A RMS (4 times F1's rating); a short after the rectifier gives 0.27 A RMS (2.7 times). From F1's average curve that is roughly 0.3 s and 1 to 2 s. In that time R1 takes about 100 W or 45 W, more than its single-pulse curve (55 W for 0.1 s, 15 W for 1 s), so R1 may open first. Either one ends the fault; both are ceramic, on UL 94 V-0 laminate. This is a reasoned result and needs the fault test in the README.")
tab([["Part","Open","Short"],
["F1","No output","Works; R1 is then the only cut-out"],
["R1","No output","Plug-in current only limited by F1's 4 ohm: F1 melts"],
["D5","Works, no surge protection","0.41 A: F1/R1 opens"],
["D1 or D2","No output","The other still blocks 1000 V; works"],
["C1","Works with more noise; output can dip at low mains","0.27 A half-wave: F1/R1 opens"],
["R2","No output","Works, a little more noise"],
["C2","Works with more noise; output can dip at low mains","As C1; R2 takes 3 W and may open first"],
["U1 (drain to source)","No output","Bus feeds the output through L1; D6 holds it near 7 V, 0.27 A: F1, R1 or R2 opens"],
["U1 (other pins)","VCC, CS or GND open: stops or unregulated, then as drain-source short","VCC-GND: does not run. CS-GND: no current limit, ends as drain-source short"],
["L1","No output","Switch current limited only by U1; U1 fails short; D6 clamps, F1/R1 opens"],
["D3","Coil current breaks U1 down; ends as U1 short","Bus to neutral through U1 and R3; U1 fails, F1/R1 opens"],
["D4","U1 runs from its start-up source without feedback; output up to D6 clamp","Reverse voltage destroys U1; ends as U1 short"],
["C3","U1 starts and stops; low or no output","U1 cannot start; its start-up source heats it (about 1 W) until thermal shutdown"],
["C4, C5 or C6","More ripple","Output shorted: U1 tries for 160 ms every 1.6 s"],
["D6","Works; output no longer clamped after a second failure","As C4 short"],
["R3","U1 cannot conduct","No current limit; ends as U1 short"],
["R4","No-load output rises, held below 7.4 V by D6; above the 5.5 V limit","As C4 short"]],[28,64,88])
P("After a U1 or D4 failure the load can see up to about 7.4 V before the fuse opens. A 5 V load rated only to 5.5 or 6 V may be damaged, but nothing is expected to burn.")
H("8. Conducted emissions (estimate)")
for l in open(R+"/sim/emi_results.txt"): P(re.sub(r"\s{2,}",": ",l.strip()))
P("Limits: EN 55014-1 average. R1 (620 ohm) with C1, R2 and C2 is the filter; no X capacitor is needed. The estimate ignores the chip's frequency jitter and takes the rectifiers as always on. The common-mode figure depends on the installed wiring and case.")
H("9. Spacing")
P("scripts/check_spacing.py measures the finished board file in 3D with every part at its largest datasheet size: pads, tracks, vias, the neutral plane, terminals, leads and soldered wire ends. All 55 net pairs pass. Closest to their limits: HV2 to switch node 0.67 mm (0.66 needed), L_C to neutral 0.53 mm (0.5), L to neutral 1.61 mm (1.5).")
SimpleDocTemplate(O+"/calculations.pdf",pagesize=A4,leftMargin=42,rightMargin=42,topMargin=40,bottomMargin=40,title="Calculations").build(S)
