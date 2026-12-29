import os, math

# Single source of truth for largest-datasheet-dimension 3D solids (right-handed footprint coords: +X right, +Y up, +Z up from F.Cu)
# Each primitive: (shape, x_min, y_min, z_min, dx, dy, dz, axis, surface, pin)
SPECS = {
    "Fuse_2410_SST": [
        ("box", -1.50, -1.30, 0.00, 3.00, 2.60, 2.60, "", "insulating", ""),
        ("box", -3.15, -1.30, 0.00, 1.65, 2.60, 2.60, "", "metal", "1"),
        ("box",  1.50, -1.30, 0.00, 1.65, 2.60, 2.60, "", "metal", "2"),
    ],
    "Varistor_SMD_7S": [
        ("box", -4.35, -3.40, 0.15, 8.70, 6.80, 4.55, "", "insulating", ""),
        ("box", -4.60, -1.30, 0.00, 1.50, 2.60, 2.10, "", "metal", "1"),
        ("box",  3.10, -1.30, 0.00, 1.50, 2.60, 2.10, "", "metal", "2"),
    ],
    "R_Wirewound_SMW3W": [
        ("box", -5.40, -2.90, 0.15, 10.80, 5.80, 5.15, "", "insulating", ""),
        ("box", -6.00, -0.95, 0.00,  2.30, 1.90, 2.60, "", "metal", "1"),
        ("box",  3.70, -0.95, 0.00,  2.30, 1.90, 2.60, "", "metal", "2"),
    ],
    "D_SMA_US1M": [
        ("box", -2.30, -1.46, 0.15, 4.60, 2.92, 2.29, "", "insulating", ""),
        ("box", -2.65, -0.85, 0.00, 1.50, 1.70, 1.30, "", "metal", "1"),
        ("box",  1.15, -0.85, 0.00, 1.50, 1.70, 1.30, "", "metal", "2"),
    ],
    "D_SMBflat_STTH": [
        ("box", -2.30, -1.975, 0.05, 4.60, 3.95, 1.05, "", "insulating", ""),
        ("box", -2.80, -1.050, 0.00, 1.35, 2.10, 0.30, "", "metal", "1"),
        ("box",  1.45, -1.050, 0.00, 1.35, 2.10, 0.30, "", "metal", "2"),
    ],
    "D_SMB_TVS": [
        ("box", -2.285, -1.97, 0.15, 4.57,  3.94, 2.29, "", "insulating", ""),
        ("box", -2.795, -1.06, 0.00, 1.545, 2.12, 1.35, "", "metal", "1"),
        ("box",  1.250, -1.06, 0.00, 1.545, 2.12, 1.35, "", "metal", "2"),
    ],
    "CP_Elec_10x10.5_JVL": [
        ("box",      -5.25, -5.25, 0.05, 10.50, 10.50,  1.25, "",  "insulating", ""),
        ("cylinder", -5.25, -5.25, 1.30, 10.50, 10.50, 10.20, "z", "metal", "2"),
        ("box",      -5.60, -0.60, 0.00,  3.25,  1.20,  0.35, "",  "metal", "1"),
        ("box",       2.35, -0.60, 0.00,  3.25,  1.20,  0.35, "",  "metal", "2"),
    ],
    "CP_Elec_6.3x7.7_VZH": [
        ("box",      -3.40, -3.40, 0.05, 6.80, 6.80, 1.05, "",  "insulating", ""),
        ("cylinder", -3.40, -3.40, 1.10, 6.80, 6.80, 6.90, "z", "metal", "2"),
        ("box",      -3.75, -0.45, 0.00, 2.75, 0.90, 0.30, "",  "metal", "1"),
        ("box",       1.00, -0.45, 0.00, 2.75, 0.90, 0.30, "",  "metal", "2"),
    ],
    "L_SMD_8065_MNR": [
        ("box", -4.15, -4.15, 0.10, 8.30, 8.30, 6.40, "", "insulating", ""),
        ("box", -4.15, -3.40, 0.00, 2.30, 6.80, 0.40, "", "metal", "1"),
        ("box",  1.85, -3.40, 0.00, 2.30, 6.80, 0.40, "", "metal", "2"),
    ],
    "C_1206_HV": [
        ("box", -1.00, -0.90, 0.00, 2.00, 1.80, 1.45, "", "insulating", ""),
        ("box", -1.70, -0.90, 0.00, 0.70, 1.80, 1.45, "", "metal", "1"),
        ("box",  1.00, -0.90, 0.00, 0.70, 1.80, 1.45, "", "metal", "2"),
    ],
    "R_0603_SMD": [
        ("box", -0.45, -0.45, 0.00, 0.90, 0.90, 0.55, "", "insulating", ""),
        ("box", -0.85, -0.45, 0.00, 0.40, 0.90, 0.55, "", "metal", "1"),
        ("box",  0.45, -0.45, 0.00, 0.40, 0.90, 0.55, "", "metal", "2"),
    ],
    "C_0603_SMD": [
        ("box", -0.450, -0.475, 0.00, 0.900, 0.95, 0.95, "", "insulating", ""),
        ("box", -0.875, -0.475, 0.00, 0.425, 0.95, 0.95, "", "metal", "1"),
        ("box",  0.450, -0.475, 0.00, 0.425, 0.95, 0.95, "", "metal", "2"),
    ],
    "SOIC-7_UCC28880": [
        ("box", -2.00, -2.50,  0.10, 4.00, 5.00, 1.65, "", "insulating", ""),
        ("box", -3.10,  1.650, 0.00, 1.10, 0.51, 0.95, "", "metal", "1"),
        ("box", -3.10,  0.380, 0.00, 1.10, 0.51, 0.95, "", "metal", "2"),
        ("box", -3.10, -0.890, 0.00, 1.10, 0.51, 0.95, "", "metal", "3"),
        ("box", -3.10, -2.160, 0.00, 1.10, 0.51, 0.95, "", "metal", "4"),
        ("box",  2.00, -2.160, 0.00, 1.10, 0.51, 0.95, "", "metal", "5"),
        ("box",  2.00, -0.890, 0.00, 1.10, 0.51, 0.95, "", "metal", "6"),
        ("box",  2.00,  1.650, 0.00, 1.10, 0.51, 0.95, "", "metal", "8"),
    ],
    "SOP-4_EL357N": [
        ("box", -2.40, -2.15,  0.10, 4.80, 4.30, 1.90, "", "insulating", ""),
        ("box", -3.65,  1.02,  0.00, 1.25, 0.50, 1.05, "", "metal", "1"),
        ("box", -3.65, -1.52,  0.00, 1.25, 0.50, 1.05, "", "metal", "2"),
        ("box",  2.40, -1.52,  0.00, 1.25, 0.50, 1.05, "", "metal", "3"),
        ("box",  2.40,  1.02,  0.00, 1.25, 0.50, 1.05, "", "metal", "4"),
    ],
    "SOT-23_ATL431": [
        ("box", -0.70, -1.52, 0.08, 1.40, 3.04, 1.04, "", "insulating", ""),
        ("box", -1.32,  0.70, 0.00, 0.62, 0.50, 0.60, "", "metal", "1"),
        ("box", -1.32, -1.20, 0.00, 0.62, 0.50, 0.60, "", "metal", "2"),
        ("box",  0.70, -0.25, 0.00, 0.62, 0.50, 0.60, "", "metal", "3"),
    ],
}

def transform_primitive(prim, gx, gy, rot_deg):
    """Transform footprint-local primitive by 2D CCW rotation rot_deg (multiple of 90) and translation (gx, gy)."""
    shape, x0, y0, z0, dx, dy, dz, axis, surface, pin = prim
    ang = round(rot_deg) % 360
    corners = [(x0, y0), (x0 + dx, y0), (x0, y0 + dy), (x0 + dx, y0 + dy)]
    rad = math.radians(ang)
    c, s = round(math.cos(rad)), round(math.sin(rad))
    tx = [gx + px * c - py * s for px, py in corners]
    ty = [gy + px * s + py * c for px, py in corners]
    nx0, nx1 = min(tx), max(tx)
    ny0, ny1 = min(ty), max(ty)
    new_axis = axis
    if axis in ("x", "y") and ang in (90, 270):
        new_axis = "y" if axis == "x" else "x"
    return (shape, round(nx0, 4), round(ny0, 4), round(z0, 4),
            round(nx1 - nx0, 4), round(ny1 - ny0, 4), round(dz, 4),
            new_axis, surface, pin)

if __name__ == "__main__":
    from build123d import Box, Cylinder, Align, Pos, Compound, export_step
    os.makedirs("/app/design/3dmodels", exist_ok=True)
    for fp_name, prims in SPECS.items():
        solids = []
        for shape, x0, y0, z0, dx, dy, dz, axis, surface, pin in prims:
            cx, cy, cz = x0 + dx / 2.0, y0 + dy / 2.0, z0 + dz / 2.0
            if shape == "box":
                s = Pos(cx, cy, cz) * Box(dx, dy, dz, align=(Align.CENTER, Align.CENTER, Align.CENTER))
            elif shape == "cylinder":
                # axis == 'z'
                s = Pos(cx, cy, cz) * Cylinder(dx / 2.0, dz, align=(Align.CENTER, Align.CENTER, Align.CENTER))
            solids.append(s)
        comp = Compound(children=solids)
        out_path = f"/app/design/3dmodels/{fp_name}.step"
        export_step(comp, out_path)
    print(f"Exported {len(SPECS)} STEP models to /app/design/3dmodels/.")
