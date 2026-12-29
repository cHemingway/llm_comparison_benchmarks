import os, csv, math, subprocess, pcbnew
import sys
sys.path.insert(0, "/app/design")
from component_3d_specs import SPECS, transform_primitive

PCB_PATH = "/app/design/psu_5v_50ma.kicad_pcb"
STEP_OUT = "/app/output/assembly.step"
BODIES_OUT = "/app/output/bodies.csv"

board = pcbnew.LoadBoard(PCB_PATH)
ds = board.GetDesignSettings()
aux = ds.GetAuxOrigin()
ORIG_X = pcbnew.ToMM(aux.x)
ORIG_Y = pcbnew.ToMM(aux.y)

# 1. Export assembly.step via kicad-cli using drill/place origin (0,0 at board bottom-left!)
subprocess.check_call([
    "kicad-cli", "pcb", "export", "step",
    "--drill-origin", "--subst-models",
    "--include-tracks", "--include-pads", "--include-zones",
    "-f", "-o", STEP_OUT, PCB_PATH
])

# 2. Generate /app/output/bodies.csv from placed BOM components
bodies_rows = []
# Sort footprints naturally by ref (C1..C7, D1..D4, F1, L1..L2, R1..R6, RV1, U1..U3)
def nat_key(ref):
    import re
    m = re.match(r"([A-Za-z]+)(\d+)", ref)
    return (m.group(1), int(m.group(2))) if m else (ref, 0)

fps = sorted(list(board.GetFootprints()), key=lambda f: nat_key(f.GetReference()))

for fp in fps:
    if fp.GetAttributes() & pcbnew.FP_EXCLUDE_FROM_BOM:
        continue
    ref = fp.GetReference()
    fp_name = str(fp.GetFPID().GetLibItemName())
    pos = fp.GetPosition()
    gx = round(pcbnew.ToMM(pos.x) - ORIG_X, 4)
    gy = round(ORIG_Y - pcbnew.ToMM(pos.y), 4)
    rot = fp.GetOrientationDegrees()

    pin_to_net = {}
    for pad in fp.Pads():
        pin_to_net[pad.GetNumber()] = pad.GetNetname()

    for prim in SPECS[fp_name]:
        shape, x0, y0, z0, dx, dy, dz, axis, surface, pin = transform_primitive(prim, gx, gy, rot)
        net_str = pin_to_net.get(pin, "") if surface == "metal" else ""
        bodies_rows.append({
            "ref": ref,
            "shape": shape,
            "x_mm": f"{x0:.4f}",
            "y_mm": f"{y0:.4f}",
            "z_mm": f"{z0:.4f}",
            "dx_mm": f"{dx:.4f}",
            "dy_mm": f"{dy:.4f}",
            "dz_mm": f"{dz:.4f}",
            "axis": axis,
            "surface": surface,
            "net": net_str,
        })

with open(BODIES_OUT, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["ref","shape","x_mm","y_mm","z_mm","dx_mm","dy_mm","dz_mm","axis","surface","net"])
    w.writeheader()
    w.writerows(bodies_rows)

print(f"Wrote {len(bodies_rows)} rows to {BODIES_OUT}.")

# 3. Exhaustive 3D Through-Air & 2D Surface Creepage & 3D Body Collision Verification!
# Collect all conductive 3D objects:
#   - Metal solids from bodies.csv
#   - Every SMD/PTH pad on F.Cu / B.Cu / thru
#   - Every PCB track segment on F.Cu (z=[0, 0.035]) and B.Cu (z=[-1.635, -1.60])
#   - Every PCB via (z=[-1.635, +0.035])

def seg_seg_dist_2d(ax, ay, bx, by, cx, cy, dx, dy):
    # Exact 2D distance between line segment AB and line segment CD
    def pt_seg(px, py, x1, y1, x2, y2):
        vx, vy = x2 - x1, y2 - y1
        l2 = vx*vx + vy*vy
        if l2 < 1e-12:
            return math.hypot(px - x1, py - y1)
        t = max(0.0, min(1.0, ((px - x1)*vx + (py - y1)*vy) / l2))
        return math.hypot(px - (x1 + t*vx), py - (y1 + t*vy))
    # Check intersection
    def ccw(x1, y1, x2, y2, x3, y3):
        return (y3 - y1)*(x2 - x1) > (y2 - y1)*(x3 - x1)
    if (ccw(ax,ay,cx,cy,dx,dy) != ccw(bx,by,cx,cy,dx,dy)) and (ccw(ax,ay,bx,by,cx,cy) != ccw(ax,ay,bx,by,dx,dy)):
        return 0.0
    return min(pt_seg(ax,ay,cx,cy,dx,dy), pt_seg(bx,by,cx,cy,dx,dy),
               pt_seg(cx,cy,ax,ay,bx,by), pt_seg(dx,dy,ax,ay,bx,by))

def prim_xy_dist(a, b):
    # Each item: dict with kind in ('box', 'cyl_z', 'caps2d'), geometry in XY
    # Convert box to 4 edges + interior check; cyl_z to center+r; caps2d to segment+r
    if a["kind"] == "box" and b["kind"] == "box":
        dx = max(0.0, a["x0"] - b["x1"], b["x0"] - a["x1"])
        dy = max(0.0, a["y0"] - b["y1"], b["y0"] - a["y1"])
        return math.hypot(dx, dy)
    if a["kind"] == "cyl_z" and b["kind"] == "cyl_z":
        return max(0.0, math.hypot(a["cx"] - b["cx"], a["cy"] - b["cy"]) - a["r"] - b["r"])
    if a["kind"] == "cyl_z" and b["kind"] == "box":
        nx = max(b["x0"], min(a["cx"], b["x1"]))
        ny = max(b["y0"], min(a["cy"], b["y1"]))
        return max(0.0, math.hypot(a["cx"] - nx, a["cy"] - ny) - a["r"])
    if a["kind"] == "box" and b["kind"] == "cyl_z":
        return prim_xy_dist(b, a)
    if a["kind"] == "caps2d" and b["kind"] == "caps2d":
        return max(0.0, seg_seg_dist_2d(a["x1"],a["y1"],a["x2"],a["y2"], b["x1"],b["y1"],b["x2"],b["y2"]) - a["r"] - b["r"])
    if a["kind"] == "caps2d" and b["kind"] == "cyl_z":
        d = seg_seg_dist_2d(a["x1"],a["y1"],a["x2"],a["y2"], b["cx"],b["cy"],b["cx"],b["cy"])
        return max(0.0, d - a["r"] - b["r"])
    if a["kind"] == "cyl_z" and b["kind"] == "caps2d":
        return prim_xy_dist(b, a)
    if a["kind"] == "caps2d" and b["kind"] == "box":
        # Check if segment endpoint inside box
        if (b["x0"] <= a["x1"] <= b["x1"] and b["y0"] <= a["y1"] <= b["y1"]) or \
           (b["x0"] <= a["x2"] <= b["x1"] and b["y0"] <= a["y2"] <= b["y1"]):
            return 0.0
        edges = [
            (b["x0"],b["y0"],b["x1"],b["y0"]),
            (b["x1"],b["y0"],b["x1"],b["y1"]),
            (b["x1"],b["y1"],b["x0"],b["y1"]),
            (b["x0"],b["y1"],b["x0"],b["y0"]),
        ]
        d = min(seg_seg_dist_2d(a["x1"],a["y1"],a["x2"],a["y2"], *e) for e in edges)
        return max(0.0, d - a["r"])
    if a["kind"] == "box" and b["kind"] == "caps2d":
        return prim_xy_dist(b, a)
    raise ValueError((a["kind"], b["kind"]))

def dist_3d(a, b):
    dxy = prim_xy_dist(a, b)
    dz = max(0.0, a["z0"] - b["z1"], b["z0"] - a["z1"])
    return math.hypot(dxy, dz)

# Check 3A: Mechanical 3D collision between ANY two different components in bodies.csv
comp_solids = []
for r in bodies_rows:
    x0, y0, z0 = float(r["x_mm"]), float(r["y_mm"]), float(r["z_mm"])
    dx, dy, dz = float(r["dx_mm"]), float(r["dy_mm"]), float(r["dz_mm"])
    if r["shape"] == "box":
        comp_solids.append({"ref": r["ref"], "surface": r["surface"], "net": r["net"],
                            "kind": "box", "x0": x0, "y0": y0, "x1": x0+dx, "y1": y0+dy, "z0": z0, "z1": z0+dz})
    else:
        comp_solids.append({"ref": r["ref"], "surface": r["surface"], "net": r["net"],
                            "kind": "cyl_z", "cx": x0+dx/2, "cy": y0+dy/2, "r": dx/2, "z0": z0, "z1": z0+dz})

min_mech_gap = (999.0, "", "")
for i in range(len(comp_solids)):
    for j in range(i+1, len(comp_solids)):
        if comp_solids[i]["ref"] == comp_solids[j]["ref"]:
            continue
        d = dist_3d(comp_solids[i], comp_solids[j])
        if d < min_mech_gap[0]:
            min_mech_gap = (d, comp_solids[i]["ref"], comp_solids[j]["ref"])
print(f"Minimum 3D mechanical body-to-body gap across all 20 parts: {min_mech_gap[0]:.3f} mm ({min_mech_gap[1]} <-> {min_mech_gap[2]})")
assert min_mech_gap[0] > 0.20, f"Collision or tight body gap: {min_mech_gap}"

# Build complete list of all metal/copper items
conductors = []
for s in comp_solids:
    if s["surface"] == "metal":
        c = dict(s)
        c["src"] = f"body:{s['ref']}"
        c["on_top_surf"] = (s["z0"] <= 0.05)
        c["on_bot_surf"] = False
        conductors.append(c)

for fp in board.GetFootprints():
    ref = fp.GetReference()
    for pad in fp.Pads():
        pos = pad.GetPosition()
        gx = pcbnew.ToMM(pos.x) - ORIG_X
        gy = ORIG_Y - pcbnew.ToMM(pos.y)
        sz = pad.GetSize()
        sx, sy = pcbnew.ToMM(sz.x), pcbnew.ToMM(sz.y)
        rot = pad.GetOrientationDegrees()
        if round(rot) % 180 == 90:
            sx, sy = sy, sx
        nname = pad.GetNetname()
        is_th = (pad.GetAttribute() == pcbnew.PAD_ATTRIB_PTH)
        if is_th:
            conductors.append({"src": f"pad:{ref}.{pad.GetNumber()}", "ref": ref, "net": nname,
                               "kind": "cyl_z", "cx": gx, "cy": gy, "r": sx/2.0, "z0": -1.635, "z1": 0.035,
                               "on_top_surf": True, "on_bot_surf": True})
        else:
            conductors.append({"src": f"pad:{ref}.{pad.GetNumber()}", "ref": ref, "net": nname,
                               "kind": "box", "x0": gx-sx/2, "y0": gy-sy/2, "x1": gx+sx/2, "y1": gy+sy/2,
                               "z0": 0.0, "z1": 0.035, "on_top_surf": True, "on_bot_surf": False})

for trk in board.GetTracks():
    nname = trk.GetNetname()
    if isinstance(trk, pcbnew.PCB_VIA):
        pos = trk.GetPosition()
        gx = pcbnew.ToMM(pos.x) - ORIG_X
        gy = ORIG_Y - pcbnew.ToMM(pos.y)
        r = pcbnew.ToMM(trk.GetWidth(pcbnew.F_Cu)) / 2.0
        conductors.append({"src": f"via:({gx:.2f},{gy:.2f})", "ref": "", "net": nname,
                           "kind": "cyl_z", "cx": gx, "cy": gy, "r": r, "z0": -1.635, "z1": 0.035,
                           "on_top_surf": True, "on_bot_surf": True})
    else:
        s, e = trk.GetStart(), trk.GetEnd()
        x1, y1 = pcbnew.ToMM(s.x) - ORIG_X, ORIG_Y - pcbnew.ToMM(s.y)
        x2, y2 = pcbnew.ToMM(e.x) - ORIG_X, ORIG_Y - pcbnew.ToMM(e.y)
        r = pcbnew.ToMM(trk.GetWidth()) / 2.0
        is_top = (trk.GetLayer() == pcbnew.F_Cu)
        z0, z1 = (0.0, 0.035) if is_top else (-1.635, -1.60)
        conductors.append({"src": f"trk:{'F' if is_top else 'B'}({x1:.1f},{y1:.1f})", "ref": "", "net": nname,
                           "kind": "caps2d", "x1": x1, "y1": y1, "x2": x2, "y2": y2, "r": r,
                           "z0": z0, "z1": z1, "on_top_surf": is_top, "on_bot_surf": not is_top})

# Interpolate surface creepage limit by RMS voltage at 253 V AC
CREEP_PTS = [(0.0, 0.15), (50.0, 0.15), (125.0, 0.25), (250.0, 0.42), (400.0, 0.75), (500.0, 1.00), (630.0, 1.80), (800.0, 1.80)]
def req_creepage(vrms):
    if vrms < 50.0:
        return 0.15
    for idx in range(len(CREEP_PTS) - 1):
        v0, d0 = CREEP_PTS[idx]
        v1, d1 = CREEP_PTS[idx+1]
        if v0 <= vrms <= v1:
            if v1 == v0:
                return d1
            return d0 + (vrms - v0) / (v1 - v0) * (d1 - d0)
    return 1.80

# Conservative RMS voltage group at 253 VAC:
# Mains AC group: L, L_FUSED, AC_LIM (253 V AC)
# Mid-rectifier: D1_MID (up to 438 V RMS to AC/DC/N)
# HV DC group: HV_UNFILT, HV_BUS, unconnected-(U1-NC-Pad6) (358 V DC)
# Switching group: SW, VDD_SW, FB_SW (pulses 0..363V; conservatively treat as up to 363V to LV/N, 358V to HV DC, 438V to AC!)
# Secondary LV group: N, +5V, LED_A, K_431, FB_REF (0..5.2 V DC)
AC_NETS = {"L", "L_FUSED", "AC_LIM"}
HV_NETS = {"HV_UNFILT", "HV_BUS", "unconnected-(U1-NC-Pad6)"}
SW_NETS = {"SW", "VDD_SW", "FB_SW"}
LV_NETS = {"N", "+5V", "LED_A", "K_431", "FB_REF"}

def pair_vrms(n1, n2):
    if n1 == n2:
        return 0.0
    s = {n1, n2}
    if s <= LV_NETS or s <= SW_NETS or s <= {"L", "L_FUSED"} or s <= {"L_FUSED", "AC_LIM"} or s <= {"HV_UNFILT", "HV_BUS"}:
        return 10.0
    if "D1_MID" in s:
        return 438.0
    if (n1 in AC_NETS and n2 in (HV_NETS | SW_NETS)) or (n2 in AC_NETS and n1 in (HV_NETS | SW_NETS)):
        return 438.0
    if (n1 in AC_NETS and n2 in LV_NETS) or (n2 in AC_NETS and n1 in LV_NETS):
        return 258.0
    if (n1 in (HV_NETS | SW_NETS) and n2 in LV_NETS) or (n2 in (HV_NETS | SW_NETS) and n1 in LV_NETS):
        return 363.0
    if (n1 in HV_NETS and n2 in SW_NETS) or (n2 in HV_NETS and n1 in SW_NETS):
        return 363.0
    return 438.0

violations_3d = []
violations_surf = []
min_L_3d = (999.0, "", "")
min_other_3d = (999.0, "", "", "", "")
min_hv_surf = (999.0, 0.0, "", "", "", "")

for i in range(len(conductors)):
    a = conductors[i]
    for j in range(i+1, len(conductors)):
        b = conductors[j]
        if a["net"] == b["net"]:
            continue
        # 1. Check 3D air clearance
        d3 = dist_3d(a, b)
        is_f1_ends = (a["ref"] == "F1" and b["ref"] == "F1")
        if ("L" in (a["net"], b["net"])) and not is_f1_ends:
            req3 = 1.50
            if d3 < min_L_3d[0]:
                min_L_3d = (d3, f"{a['src']}[{a['net']}]", f"{b['src']}[{b['net']}]")
        else:
            req3 = 0.50
            if d3 < min_other_3d[0]:
                min_other_3d = (d3, a["net"], b["net"], a["src"], b["src"])
        if d3 + 1e-6 < req3:
            violations_3d.append((d3, req3, a["src"], a["net"], b["src"], b["net"]))

        # 2. Check same-surface creepage (top surface or bottom surface)
        same_surf = (a["on_top_surf"] and b["on_top_surf"]) or (a["on_bot_surf"] and b["on_bot_surf"])
        if same_surf:
            vrms = pair_vrms(a["net"], b["net"])
            reqs = req_creepage(vrms)
            dsurf = prim_xy_dist(a, b)
            if vrms >= 200.0 and (dsurf - reqs) < (min_hv_surf[0] - min_hv_surf[1]):
                min_hv_surf = (dsurf, reqs, a["net"], b["net"], a["src"], b["src"])
            if dsurf + 1e-6 < reqs:
                violations_surf.append((dsurf, reqs, vrms, a["src"], a["net"], b["src"], b["net"]))

print(f"Closest 3D clearance from net L (req >= 1.50 mm): {min_L_3d[0]:.3f} mm ({min_L_3d[1]} <-> {min_L_3d[2]})")
print(f"Closest 3D clearance across ALL other nets (req >= 0.50 mm): {min_other_3d[0]:.3f} mm ({min_other_3d[1]} <-> {min_other_3d[2]} at {min_other_3d[3]} / {min_other_3d[4]})")
print(f"Tightest HV surface creepage margin: actual={min_hv_surf[0]:.3f} mm vs req={min_hv_surf[1]:.3f} mm (+{min_hv_surf[0]-min_hv_surf[1]:.3f} mm margin) between {min_hv_surf[2]} & {min_hv_surf[3]} ({min_hv_surf[4]} <-> {min_hv_surf[5]})")
print(f"3D violations: {len(violations_3d)} | Surface creepage violations: {len(violations_surf)}")
for v in violations_3d[:10]:
    print("  3D VIOL:", v)
for v in violations_surf[:10]:
    print("  SURF VIOL:", v)
assert len(violations_3d) == 0 and len(violations_surf) == 0, "Spacing violation detected!"
