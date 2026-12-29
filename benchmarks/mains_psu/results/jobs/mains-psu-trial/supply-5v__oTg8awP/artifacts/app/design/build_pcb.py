import os, re, math, pcbnew

SCH_PATH = "/app/design/psu_5v_50ma.kicad_sch"
NET_PATH = "/tmp/sch_netlist.net"
FP_LIB   = "/app/design/footprints.pretty"
PCB_OUT  = "/app/design/psu_5v_50ma.kicad_pcb"

BOARD_W = 46.50
BOARD_H = 30.00
ORIG_X  = 100.00
ORIG_Y  = 130.00

def to_vec(gx, gy):
    return pcbnew.VECTOR2I(pcbnew.FromMM(round(ORIG_X + gx, 4)), pcbnew.FromMM(round(ORIG_Y - gy, 4)))

# 1. Parse schematic symbols & netlist
sch_txt = open(SCH_PATH).read()
sym_blocks = re.findall(r'(\(symbol \(lib_id "[^"]+"\).*?\n  \))', sch_txt, re.S)
comp_meta = {}
for blk in sym_blocks:
    u_m = re.search(r'\(uuid "([^"]+)"\)', blk)
    r_m = re.search(r'\(property "Reference" "([^"]+)"', blk)
    v_m = re.search(r'\(property "Value" "([^"]+)"', blk)
    f_m = re.search(r'\(property "Footprint" "psu_fp:([^"]+)"', blk)
    m_m = re.search(r'\(property "MPN" "([^"]*)"', blk)
    l_m = re.search(r'\(property "LCSC" "([^"]*)"', blk)
    bom_m = re.search(r'\(in_bom (yes|no)\)', blk)
    pos_m = re.search(r'\(in_pos_files (yes|no)\)', blk)
    ref = r_m.group(1)
    comp_meta[ref] = {
        "uuid": u_m.group(1),
        "val": v_m.group(1),
        "fp": f_m.group(1),
        "mpn": m_m.group(1) if m_m else "",
        "lcsc": l_m.group(1) if l_m else "",
        "in_bom": bom_m.group(1) == "yes",
        "in_pos": pos_m.group(1) == "yes",
    }

net_txt = open(NET_PATH).read()
pin_nets = {}
all_nets = set()
for nblk in re.findall(r'\(net\s+\(code "[^"]+"\)\s+\(name "([^"]+)"\)(.*?)\n\t\t\)', net_txt, re.S):
    raw_name, body = nblk
    net_name = raw_name if raw_name.startswith("unconnected-") else raw_name.lstrip("/")
    all_nets.add(net_name)
    for ref, pin in re.findall(r'\(node\s+\(ref "([^"]+)"\)\s+\(pin "([^"]+)"\)', body):
        pin_nets[(ref, pin)] = net_name

board = pcbnew.CreateEmptyBoard()

ds = board.GetDesignSettings()
ds.SetBoardThickness(pcbnew.FromMM(1.60))
ds.SetAuxOrigin(to_vec(0.0, 0.0))
ds.SetGridOrigin(to_vec(0.0, 0.0))
ds.m_MinClearance = pcbnew.FromMM(0.50)
ds.m_TrackMinWidth = pcbnew.FromMM(0.25)
ds.m_CopperEdgeClearance = pcbnew.FromMM(0.40)
ds.m_HoleClearance = pcbnew.FromMM(0.35)
ds.m_SilkClearance = pcbnew.FromMM(0.15)
ds.m_MinSilkTextThickness = pcbnew.FromMM(0.12)

pctl = board.GetPlotOptions()
pctl.SetUseAuxOrigin(True)

tb = board.GetTitleBlock()
tb.SetTitle("230V AC to +5V 50mA Non-Isolated Mains Power Supply")
tb.SetRevision("1.0")
tb.SetDate("2026-12-29")
tb.SetCompany("46.5 x 30.0 x 1.6 mm Single-Sided Top SMD")
tb.SetComment(0, "Connections: L, N, +5V, 0V (= N) Ø1.2mm Plated Wire Holes")

net_objs = {}
for nname in sorted(all_nets):
    ni = pcbnew.NETINFO_ITEM(board, nname)
    board.Add(ni)
    net_objs[nname] = ni

# 2. Exact Component Placement: ref -> (gx, gy, rot_ccw_deg, (rdx, rdy))
PLACEMENTS = {
    # Zone 1: Mains Input, Fuse, MOV, Inrush Resistor, Dual Series 1kV Diodes
    "W1":  ( 2.20, 27.30,   0.0, ( 0.0, -2.35)),
    "F1":  ( 8.40, 27.30,   0.0, ( 0.0, -2.35)),
    "W2":  ( 2.20,  2.50,   0.0, ( 0.0,  2.35)),
    "RV1": ( 4.30, 14.20, 270.0, ( 0.0,  6.35)),
    "R1":  (11.35, 18.20, 270.0, (-3.65, 5.20)),
    "D1":  (11.20,  9.30,   0.0, (-3.95,-1.90)),
    "D2":  (11.20,  5.30, 180.0, ( 0.00,-2.35)),

    # Zone 2: HV Reservoir & Pi-Filter
    "C1":  (20.35,  8.20, 270.0, (-3.90,-6.10)),
    "C2":  (20.35, 20.40,  90.0, (-3.90, 6.20)),
    "C7":  (20.35, 28.15, 180.0, (-3.10, 0.00)),

    # Zone 3: Pi-Filter Inductor L1, High-Side Buck U1, Freewheeling Diode D3, Buck Inductor L2
    "L1":  (30.85, 25.05, 180.0, (-5.20, 3.75)),
    "U1":  (30.85, 17.30, 180.0, (-4.30,-0.40)),
    "D3":  (30.85, 11.95, 180.0, (-4.10, 0.00)),
    "L2":  (30.85,  5.25, 270.0, (-5.10,-3.10)),

    # Zone 4: Local SW Decoupling, Opto + ATL431 Feedback, Output Filter + TVS + Wire Pads
    "C3":  (36.85, 18.15, 270.0, (-1.30, 1.35)),
    "R2":  (36.85, 15.15,  90.0, (-1.30,-1.35)),
    "U2":  (40.15, 22.35, 180.0, ( 0.00,-2.85)),
    "D4":  (41.55, 27.55, 180.0, (-4.60, 0.00)),
    "R6":  (45.20, 22.35,  90.0, ( 0.00, 1.95)),
    "R3":  (45.20, 18.55,  90.0, ( 0.00,-1.95)),
    "U3":  (42.35, 16.00,   0.0, ( 0.00, 2.25)),
    "C6":  (39.65, 16.00, 270.0, (-1.45, 0.00)),
    "R4":  (42.10, 12.85, 180.0, (-2.25, 0.00)),
    "R5":  (42.10, 11.10,   0.0, (-2.25, 0.00)),
    "C4":  (39.00,  6.15,  90.0, ( 0.00,-4.25)),
    "C5":  (44.45,  5.15, 270.0, (-1.25,-1.40)),
    "W3":  (44.45,  8.15,   0.0, ( 0.00, 2.25)),
    "W4":  (44.45,  2.15,   0.0, (-2.35, 0.00)),
}

fp_objs = {}
pad_coords = {}

for ref, (gx, gy, rot, (rdx, rdy)) in PLACEMENTS.items():
    meta = comp_meta[ref]
    fp = pcbnew.FootprintLoad(FP_LIB, meta["fp"])
    fp.SetFPID(pcbnew.LIB_ID("psu_fp", meta["fp"]))
    fp.SetReference(ref)
    fp.SetValue(meta["val"])
    fp.SetPath(pcbnew.KIID_PATH("/" + meta["uuid"]))
    fp.SetPosition(to_vec(gx, gy))
    fp.SetOrientationDegrees(rot)

    fp.SetField("MPN", meta["mpn"])
    fp.GetField("MPN").SetVisible(False)
    fp.SetField("LCSC", meta["lcsc"])
    fp.GetField("LCSC").SetVisible(False)

    attrs = fp.GetAttributes()
    if not meta["in_bom"]:
        attrs |= pcbnew.FP_EXCLUDE_FROM_BOM
    if not meta["in_pos"]:
        attrs |= pcbnew.FP_EXCLUDE_FROM_POS_FILES
    fp.SetAttributes(attrs)

    if meta["in_bom"]:
        r_field = fp.Reference()
        r_field.SetPosition(to_vec(gx + rdx, gy + rdy))
        r_field.SetTextAngleDegrees(0.0)
        r_field.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(0.80), pcbnew.FromMM(0.80)))
        r_field.SetTextThickness(pcbnew.FromMM(0.15))
    else:
        fp.Value().SetVisible(False)
        for lyr, mir in [(pcbnew.F_SilkS, False), (pcbnew.B_SilkS, True)]:
            stxt = pcbnew.PCB_TEXT(board)
            stxt.SetLayer(lyr)
            stxt.SetText(meta["val"])
            stxt.SetPosition(to_vec(gx + rdx, gy + rdy))
            stxt.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(1.10), pcbnew.FromMM(1.10)))
            stxt.SetTextThickness(pcbnew.FromMM(0.22))
            stxt.SetMirrored(mir)
            board.Add(stxt)

    board.Add(fp)
    fp_objs[ref] = fp

    for pad in fp.Pads():
        pnum = pad.GetNumber()
        nname = pin_nets.get((ref, pnum))
        if nname:
            pad.SetNet(net_objs[nname])
        pos = pad.GetPosition()
        pgx = round(pcbnew.ToMM(pos.x) - ORIG_X, 4)
        pgy = round(ORIG_Y - pcbnew.ToMM(pos.y), 4)
        pad_coords[(ref, pnum)] = (pgx, pgy, nname)

# 3. Board Outline on Edge.Cuts
edge_pts = [(0.0, 0.0), (BOARD_W, 0.0), (BOARD_W, BOARD_H), (0.0, BOARD_H), (0.0, 0.0)]
for i in range(4):
    seg = pcbnew.PCB_SHAPE(board)
    seg.SetShape(pcbnew.SHAPE_T_SEGMENT)
    seg.SetLayer(pcbnew.Edge_Cuts)
    seg.SetStart(to_vec(*edge_pts[i]))
    seg.SetEnd(to_vec(*edge_pts[i+1]))
    seg.SetWidth(pcbnew.FromMM(0.15))
    board.Add(seg)

def add_silk(txt, gx, gy, sz=0.95, thick=0.16, layer=pcbnew.B_SilkS, mirror=True):
    t = pcbnew.PCB_TEXT(board)
    t.SetLayer(layer)
    t.SetText(txt)
    t.SetPosition(to_vec(gx, gy))
    t.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(sz), pcbnew.FromMM(sz)))
    t.SetTextThickness(pcbnew.FromMM(thick))
    t.SetMirrored(mirror)
    board.Add(t)

# Place back silkscreen centered on board (gx=23.25) in clean back area
add_silk("230VAC TO +5V 50mA PSU | REV 1.0", 20.5, 18.0, sz=0.90, thick=0.16, layer=pcbnew.B_SilkS, mirror=True)
add_silk("CAUTION: LIVE MAINS (0V = NEUTRAL)", 20.5, 16.0, sz=0.85, thick=0.15, layer=pcbnew.B_SilkS, mirror=True)

# 4. Routing
def P(ref, pin):
    return pad_coords[(ref, str(pin))][:2]

def add_poly_track(net_name, pts, width_mm=0.45, layer=pcbnew.F_Cu):
    ni = net_objs[net_name]
    for i in range(len(pts) - 1):
        if math.hypot(pts[i+1][0] - pts[i][0], pts[i+1][1] - pts[i][1]) < 1e-4:
            continue
        trk = pcbnew.PCB_TRACK(board)
        trk.SetLayer(layer)
        trk.SetNet(ni)
        trk.SetStart(to_vec(*pts[i]))
        trk.SetEnd(to_vec(*pts[i+1]))
        trk.SetWidth(pcbnew.FromMM(width_mm))
        board.Add(trk)

def add_via(net_name, gx, gy, size_mm=0.65, drill_mm=0.35):
    v = pcbnew.PCB_VIA(board)
    v.SetPosition(to_vec(gx, gy))
    v.SetViaType(pcbnew.VIATYPE_THROUGH)
    v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
    v.SetWidth(pcbnew.FromMM(size_mm))
    v.SetDrill(pcbnew.FromMM(drill_mm))
    v.SetNet(net_objs[net_name])
    board.Add(v)
    return (gx, gy)

# 1. L
add_poly_track("L", [P("W1", 1), P("F1", 1)], width_mm=0.90, layer=pcbnew.F_Cu)

# 2. L_FUSED
add_poly_track("L_FUSED", [P("F1", 2), P("R1", 1)], width_mm=0.75, layer=pcbnew.F_Cu)
add_poly_track("L_FUSED", [P("R1", 1), (8.20, 21.75), P("RV1", 1)], width_mm=0.75, layer=pcbnew.F_Cu)

# 3. AC_LIM
add_poly_track("AC_LIM", [P("R1", 2), (13.20, 11.55), P("D1", 2)], width_mm=0.60, layer=pcbnew.F_Cu)

# 4. D1_MID
add_poly_track("D1_MID", [P("D1", 1), P("D2", 2)], width_mm=0.60, layer=pcbnew.F_Cu)

# 5. HV_UNFILT
v_hvu1 = add_via("HV_UNFILT", 15.30, 5.30)
v_hvu2 = add_via("HV_UNFILT", 18.20, 12.15)
v_hvu3 = add_via("HV_UNFILT", 33.85, 29.15)
add_poly_track("HV_UNFILT", [P("D2", 1), v_hvu1], width_mm=0.50, layer=pcbnew.F_Cu)
add_poly_track("HV_UNFILT", [v_hvu2, P("C1", 1)], width_mm=0.50, layer=pcbnew.F_Cu)
add_poly_track("HV_UNFILT", [v_hvu3, P("L1", 1)], width_mm=0.50, layer=pcbnew.F_Cu)
add_poly_track("HV_UNFILT", [v_hvu1, (15.30, 12.15), v_hvu2], width_mm=0.50, layer=pcbnew.B_Cu)
add_poly_track("HV_UNFILT", [(15.30, 12.15), (15.30, 29.15), v_hvu3], width_mm=0.50, layer=pcbnew.B_Cu)

# 6. HV_BUS (100% F.Cu)
add_poly_track("HV_BUS", [P("C7", 1), (25.80, 28.15), P("L1", 2)], width_mm=0.50, layer=pcbnew.F_Cu)
add_poly_track("HV_BUS", [P("L1", 2), (28.15, 20.80), P("U1", 5), P("U1", 6), P("U1", 8)], width_mm=0.50, layer=pcbnew.F_Cu)
add_poly_track("HV_BUS", [P("C2", 1), (26.40, 16.45), P("U1", 8)], width_mm=0.50, layer=pcbnew.F_Cu)

# 7. SW (100% F.Cu)
add_poly_track("SW", [P("U1", 2), P("U1", 1), (33.17, 13.80), P("D3", 1), (33.17, 8.25), P("L2", 1)], width_mm=0.60, layer=pcbnew.F_Cu)
add_poly_track("SW", [P("C3", 2), P("R2", 2), (35.40, 16.665), P("U1", 2)], width_mm=0.30, layer=pcbnew.F_Cu)

# 8. VDD_SW (100% F.Cu)
add_poly_track("VDD_SW", [P("U1", 4), (35.40, 19.205), P("C3", 1), (36.975, 21.08), P("U2", 4)], width_mm=0.30, layer=pcbnew.F_Cu)

# 9. FB_SW
v_fbs1 = add_via("FB_SW", 34.95, 17.935, size_mm=0.60, drill_mm=0.30)
v_fbs2 = add_via("FB_SW", 36.85, 13.30,  size_mm=0.60, drill_mm=0.30)
v_fbs3 = add_via("FB_SW", 36.975, 24.85, size_mm=0.60, drill_mm=0.30)
add_poly_track("FB_SW", [P("U1", 3), v_fbs1], width_mm=0.25, layer=pcbnew.F_Cu)
add_poly_track("FB_SW", [P("R2", 1), v_fbs2], width_mm=0.25, layer=pcbnew.F_Cu)
add_poly_track("FB_SW", [P("U2", 3), v_fbs3], width_mm=0.25, layer=pcbnew.F_Cu)
add_poly_track("FB_SW", [v_fbs2, (34.95, 14.80), v_fbs1, (35.40, 23.30), v_fbs3], width_mm=0.30, layer=pcbnew.B_Cu)

# 10. LED_A (100% F.Cu)
add_poly_track("LED_A", [P("U2", 1), P("R6", 1), P("R3", 2)], width_mm=0.30, layer=pcbnew.F_Cu)

# 11. K_431 (100% F.Cu)
add_poly_track("K_431", [P("R6", 2), P("U2", 2), (41.25, 23.62), P("U3", 1), P("C6", 1)], width_mm=0.25, layer=pcbnew.F_Cu)

# 12. FB_REF (100% F.Cu)
add_poly_track("FB_REF", [P("C6", 2), P("U3", 2), (41.30, 13.85), P("R4", 2), P("R5", 1)], width_mm=0.25, layer=pcbnew.F_Cu)

# 13. +5V
add_poly_track("+5V", [P("L2", 2), (35.50, 2.35), P("C4", 1), (42.80, 5.95), P("C5", 1), P("W3", 1)], width_mm=0.70, layer=pcbnew.F_Cu)
v_5v_r4 = add_via("+5V", 44.45, 12.85, size_mm=0.60, drill_mm=0.30)
v_5v_r3 = add_via("+5V", 45.20, 16.30, size_mm=0.60, drill_mm=0.30)
v_5v_d4 = add_via("+5V", 45.20, 25.60, size_mm=0.60, drill_mm=0.30)
add_poly_track("+5V", [P("R4", 1), v_5v_r4], width_mm=0.30, layer=pcbnew.F_Cu)
add_poly_track("+5V", [P("R3", 1), v_5v_r3], width_mm=0.30, layer=pcbnew.F_Cu)
add_poly_track("+5V", [P("D4", 1), (43.85, 25.60), v_5v_d4], width_mm=0.50, layer=pcbnew.F_Cu)
add_poly_track("+5V", [P("W3", 1), (45.65, 9.35), (45.65, 12.85), v_5v_r4], width_mm=0.50, layer=pcbnew.B_Cu)
add_poly_track("+5V", [(45.65, 12.85), (45.65, 16.30), v_5v_r3], width_mm=0.50, layer=pcbnew.B_Cu)
add_poly_track("+5V", [(45.65, 16.30), (45.65, 25.60), v_5v_d4], width_mm=0.50, layer=pcbnew.B_Cu)

# 14. N (Direct Mains Neutral = Output 0V)
add_poly_track("N", [P("RV1", 2), (4.30, 2.50), P("W2", 1)], width_mm=0.90, layer=pcbnew.F_Cu)
add_poly_track("N", [P("C7", 2), (18.95, 24.35), P("C2", 2)], width_mm=0.50, layer=pcbnew.F_Cu)
add_poly_track("N", [P("C5", 2), P("W4", 1)], width_mm=0.70, layer=pcbnew.F_Cu)

v_n_c1 = add_via("N", 20.35,  2.35, size_mm=0.70, drill_mm=0.35)
v_n_c2 = add_via("N", 20.35, 24.35, size_mm=0.70, drill_mm=0.35)
v_n_d3 = add_via("N", 26.85, 11.95, size_mm=0.70, drill_mm=0.35)
v_n_c4 = add_via("N", 37.40,  8.45, size_mm=0.65, drill_mm=0.35)
v_n_r5 = add_via("N", 42.90,  9.75, size_mm=0.60, drill_mm=0.30)
v_n_u3 = add_via("N", 43.45, 14.65, size_mm=0.60, drill_mm=0.30)
v_n_d4 = add_via("N", 39.25, 28.95, size_mm=0.65, drill_mm=0.35)

add_poly_track("N", [P("C1", 2), v_n_c1], width_mm=0.70, layer=pcbnew.F_Cu)
add_poly_track("N", [P("D3", 2), v_n_d3], width_mm=0.60, layer=pcbnew.F_Cu)
add_poly_track("N", [P("C4", 2), v_n_c4], width_mm=0.60, layer=pcbnew.F_Cu)
add_poly_track("N", [P("R5", 2), v_n_r5], width_mm=0.30, layer=pcbnew.F_Cu)
add_poly_track("N", [P("U3", 3), v_n_u3], width_mm=0.30, layer=pcbnew.F_Cu)
add_poly_track("N", [P("D4", 2), v_n_d4], width_mm=0.50, layer=pcbnew.F_Cu)

add_poly_track("N", [P("W2", 1), v_n_c1, (26.85, 2.35), (37.40, 2.15), P("W4", 1)], width_mm=1.20, layer=pcbnew.B_Cu)
add_poly_track("N", [(26.85, 2.35), v_n_d3, (26.85, 20.20), v_n_c2], width_mm=0.75, layer=pcbnew.B_Cu)
add_poly_track("N", [(37.40, 2.15), v_n_c4, v_n_r5, (42.90, 13.85), v_n_u3, (39.25, 19.20), v_n_d4], width_mm=0.55, layer=pcbnew.B_Cu)

pcbnew.SaveBoard(PCB_OUT, board)
print(f"Saved {PCB_OUT} ({BOARD_W} x {BOARD_H} mm) with {len(fp_objs)} footprints.")
