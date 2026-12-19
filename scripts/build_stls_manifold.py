#!/usr/bin/env python3
"""
Exact manifold3d STL generator matching openscad/modular_cd_rack.scad (v3).
Exports all 8 watertight binary STLs into stl/ with verified min_z = 0.000.

Run via:
  uv run --with manifold3d --with trimesh python3 scripts/build_stls_manifold.py
"""
import math
from pathlib import Path

import manifold3d as m3d
import numpy as np
import trimesh

ROOT = Path("/Users/adamnolle/Desktop/Code/cd-rack")
STL_DIR = ROOT / "stl"
STL_DIR.mkdir(parents=True, exist_ok=True)

# ============================================================================
# Parametric Constants (100% in sync with openscad/modular_cd_rack.scad)
# ============================================================================
TILT_ANGLE_DEG = 10.0
HOLE_PITCH = 17.0
HOLES_PER_SEGMENT = 11
TOWER_WIDTH = 104.0
TOWER_DEPTH = 28.0
HOLE_CENTER_X = 42.5
HOLE_W = 11.0
HOLE_H = 4.6
PRONG_CLEARANCE = 0.10
DOVETAIL_CLEARANCE = 0.10
TENON_LEN = 52.0

# Hidden internal longitudinal friction ribs on tower dovetail cheeks
RIB_W = 1.6
RIB_Z_RAMP_BOT = -42.0
RIB_Z_FULL_BOT = -38.0
RIB_Z_FULL_TOP = -4.0
RIB_Z_RAMP_TOP = 0.0
RIB_TOP_PEAK_Y = 6.16
RIB_TOP_X_OFFSETS = (10.5, 15.5)
RIB_INNER_Y0 = -8.0
RIB_INNER_Y1 = 0.0
RIB_INNER_PEAK_X = 2.84

# Solid flat-top alternating U-shelf geometry (ZERO carveouts)
U_SUPPORT_WIDTH = 98.0
U_DEPTH = 114.0
U_ARM_WIDTH = 14.0
U_THICKNESS = 4.6
LIP_HEIGHT = 7.0
LIP_THICKNESS = 3.0

# Flush 28.0 mm closed-loop spring-arch tenon
PRONG_ROOT_LEN = 5.5
PRONG_CAP_LEN = 2.0
PRONG_TOTAL_LEN = 28.0
SLOT_WIDTH = 8.0
FRICTION_LAND_FLARE = 0.18
PRONG_TIP_HALF_W = 4.90

# Segmented 320 mm hollow circular base
BASE_OD = 320.0
BASE_ID = 264.0
BASE_HEIGHT = 18.0
BEAM_WIDTH = 54.0
BEAM_FILLET_R = 10.0
HUB_HALF_LEN = 98.0
PUZZLE_LEN = 12.0
PUZZLE_NECK = 12.0
PUZZLE_HEAD = 17.0
PUZZLE_CLEARANCE = 0.08
KEY_HEIGHT = 14.0
POCKET_HEIGHT = 14.2
SEAT_Y = 12.0
SEAT_Z = 58.0

# Derived dimensions
SEG_LEN = HOLES_PER_SEGMENT * HOLE_PITCH          # 187.0
HOLE_W_CUT = HOLE_W + 2.0 * PRONG_CLEARANCE       # 11.20
HOLE_H_CUT = HOLE_H + 2.0 * PRONG_CLEARANCE       # 4.80
ARM_INNER_X = U_SUPPORT_WIDTH / 2.0 - U_ARM_WIDTH # 35.0
R_OUT = BASE_OD / 2.0                             # 160.0
R_IN = BASE_ID / 2.0                              # 132.0
R_MID = (R_OUT + R_IN) / 2.0                      # 146.0


# ============================================================================
# 2D & 3D Helpers
# ============================================================================
def ensure_ccw(pts):
    pts = [(float(x), float(y)) for x, y in pts]
    area2 = 0.0
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        area2 += x1 * y2 - x2 * y1
    return pts if area2 >= 0.0 else list(reversed(pts))


def cs_poly(pts, clr: float = 0.0) -> m3d.CrossSection:
    cs = m3d.CrossSection([ensure_ccw(pts)])
    if abs(clr) > 1e-9:
        cs = cs.offset(clr, m3d.JoinType.Miter)
    return cs


def cs_rect(x0, y0, x1, y1) -> m3d.CrossSection:
    return cs_poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])


def cs_circle(r: float, segments: int = 96) -> m3d.CrossSection:
    return m3d.CrossSection.circle(r, segments)


def cube(dx, dy, dz, center=False) -> m3d.Manifold:
    return m3d.Manifold.cube([dx, dy, dz], center=center)


def ring_sector_2d(r1, r2, a0_deg, a1_deg, steps=48) -> m3d.CrossSection:
    pts = []
    for i in range(steps + 1):
        a = math.radians(a0_deg + (a1_deg - a0_deg) * i / steps)
        pts.append((r2 * math.cos(a), r2 * math.sin(a)))
    for i in range(steps, -1, -1):
        a = math.radians(a0_deg + (a1_deg - a0_deg) * i / steps)
        pts.append((r1 * math.cos(a), r1 * math.sin(a)))
    return cs_poly(pts)


def puzzle_key_2d(clr: float = 0.0) -> m3d.CrossSection:
    hn = PUZZLE_NECK / 2.0
    hh = PUZZLE_HEAD / 2.0
    L = PUZZLE_LEN
    pts = [
        (-1.5, -hn),
        (2.5, -hn),
        (6.8, -hh),
        (L, -hh),
        (L, hh),
        (6.8, hh),
        (2.5, hn),
        (-1.5, hn),
    ]
    return cs_poly(pts, clr)


def puzzle_key_3d(clr: float = 0.0) -> m3d.Manifold:
    if abs(clr) <= 1e-9:
        return m3d.Manifold.extrude(puzzle_key_2d(0.0), KEY_HEIGHT)
    return m3d.Manifold.extrude(puzzle_key_2d(clr), POCKET_HEIGHT + 0.1).translate([0, 0, -0.1])


def dovetail_cheek_2d(side: int = 1, clr: float = 0.0) -> m3d.CrossSection:
    yb = -TOWER_DEPTH / 2.0
    pts_right = [
        (3.0, yb),
        (19.5, yb),
        (23.0, 1.0),
        (18.0, 6.0),
        (8.0, 6.0),
        (3.0, 1.0),
    ]
    cs = cs_poly(pts_right, clr)
    if side < 0:
        cs = cs.mirror([1, 0])
    return cs


def twin_dovetail_2d(clr: float = 0.0) -> m3d.CrossSection:
    return dovetail_cheek_2d(1, clr) + dovetail_cheek_2d(-1, clr)


# ============================================================================
# Tower Segment & Tower Top
# ============================================================================
def tower_through_hole_cut(z_pos: float) -> m3d.Manifold:
    total = None
    for sx in (-1, 1):
        c_main = cube(HOLE_W_CUT, TOWER_DEPTH + 0.4, HOLE_H_CUT, center=True)
        part = c_main
        for sy in (-1, 1):
            a = cube(HOLE_W_CUT, 0.02, HOLE_H_CUT, center=True).translate(
                [0, sy * (TOWER_DEPTH / 2.0 - 0.45), 0]
            )
            b = cube(HOLE_W_CUT + 0.9, 0.02, HOLE_H_CUT + 0.9, center=True).translate(
                [0, sy * (TOWER_DEPTH / 2.0 + 0.02), 0]
            )
            part = part + m3d.Manifold.hull(a + b)
        part = part.translate([sx * HOLE_CENTER_X, 0, z_pos])
        total = part if total is None else (total + part)
    return total


def tower_window_cut(z0: float, z1: float) -> m3d.Manifold:
    return cube(48.0, TOWER_DEPTH + 0.6, z1 - z0, center=True).translate([0, 0, (z0 + z1) / 2.0])


def top_friction_rib_3d(xc: float) -> m3d.Manifold:
    pts_yz = [
        (5.50, RIB_Z_RAMP_BOT),
        (5.50, RIB_Z_RAMP_TOP),
        (5.80, RIB_Z_RAMP_TOP),
        (RIB_TOP_PEAK_Y, RIB_Z_FULL_TOP),
        (RIB_TOP_PEAK_Y, RIB_Z_FULL_BOT),
        (5.60, RIB_Z_RAMP_BOT),
    ]
    # rotate([90, 0, 90]) maps (u, v, w) -> (w, u, v), so extrusion along +w goes along +X
    rib = m3d.Manifold.extrude(cs_poly(pts_yz), RIB_W)
    return rib.rotate([90, 0, 90]).translate([xc - RIB_W / 2.0, 0, 0])


def inner_friction_rib_3d(sx: int) -> m3d.Manifold:
    pts_xz_right = [
        (3.40, RIB_Z_RAMP_BOT),
        (3.40, RIB_Z_RAMP_TOP),
        (3.10, RIB_Z_RAMP_TOP),
        (RIB_INNER_PEAK_X, RIB_Z_FULL_TOP),
        (RIB_INNER_PEAK_X, RIB_Z_FULL_BOT),
        (3.30, RIB_Z_RAMP_BOT),
    ]
    cs = cs_poly(pts_xz_right)
    if sx < 0:
        cs = cs.mirror([1, 0])
    # rotate([-90, 0, 0]) maps (u, v, w) -> (u, w, -v)? WAIT: check sign carefully!
    # Rx(-90): y' = y*cos(-90) - z*sin(-90) = +z, z' = y*sin(-90) + z*cos(-90) = -y!
    # So we want local (u, v) = (x, -z) so that after Rx(-90), (x, w, z)!
    # Let's negate the second coordinate in 2D before extrude & Rx(-90) to match OpenSCAD's rotate([-90,0,0])?
    # Wait: in OpenSCAD, rotate([-90,0,0]) on (x, y, z) gives (x, z, -y) — wait: Rx(theta) = [[1,0,0],[0,c,-s],[0,s,c]].
    # For theta = -90: c=0, s=-1 -> y' = +z, z' = -y!
    # Oh! In our OpenSCAD code we wrote polygon(pts_xz_right) with z NEGATIVE -> after Rx(-90), z' = -y = -(-38) = +38!!
    # Good catch catching BOTH files! We will fix OpenSCAD to negate Z in pts_xz_right OR use rotate([90,0,0])!
    # Wait: Rx(+90): y' = -z, z' = +y -> with linear_extrude from y=RIB_INNER_Y1 down, translate([0,0,0]):
    # Actually Rx(-90) maps (x, y_2d, z_ext) -> (x, z_ext, -y_2d). So if y_2d = -z_target, z' = +z_target!
    pts_2d = [(x, -z) for (x, z) in pts_xz_right]
    cs = cs_poly(pts_2d)
    if sx < 0:
        cs = cs.mirror([1, 0])
    rib = m3d.Manifold.extrude(cs, RIB_INNER_Y1 - RIB_INNER_Y0)
    return rib.rotate([-90, 0, 0]).translate([0, RIB_INNER_Y0, 0])


def male_dovetail_tenon_3d(length: float = TENON_LEN) -> m3d.Manifold:
    clamp_box = cs_rect(-40.0, -TOWER_DEPTH / 2.0, 40.0, 26.0)
    parts = []
    for sx in (-1, 1):
        cs_m18 = dovetail_cheek_2d(sx, 0.0) ^ clamp_box
        cs_top = dovetail_cheek_2d(sx, 0.06) ^ clamp_box
        cs_bot = dovetail_cheek_2d(sx, -0.30) ^ clamp_box

        upper = m3d.Manifold.hull(
            m3d.Manifold.extrude(cs_m18, 0.01).translate([0, 0, -18.0])
            + m3d.Manifold.extrude(cs_top, 0.01).translate([0, 0, 0.05])
        )
        lower = m3d.Manifold.hull(
            m3d.Manifold.extrude(cs_bot, 0.01).translate([0, 0, -length])
            + m3d.Manifold.extrude(cs_m18, 0.01).translate([0, 0, -18.0])
        )
        parts.append(upper)
        parts.append(lower)

        for ox in RIB_TOP_X_OFFSETS:
            parts.append(top_friction_rib_3d(sx * ox))
        parts.append(inner_friction_rib_3d(sx))

    res = parts[0]
    for p in parts[1:]:
        res = res + p
    return res


def female_dovetail_mortise_cut(depth: float = TENON_LEN + 0.6) -> m3d.Manifold:
    z_start = SEG_LEN - depth
    main_cut = m3d.Manifold.extrude(twin_dovetail_2d(DOVETAIL_CLEARANCE), depth + 0.2).translate(
        [0, 0, z_start]
    )
    chamfer_cut = m3d.Manifold.extrude(
        twin_dovetail_2d(DOVETAIL_CLEARANCE + 0.4), 0.85
    ).translate([0, 0, SEG_LEN - 0.8])
    return main_cut + chamfer_cut


def tower_segment_local(is_top: bool = False) -> m3d.Manifold:
    body = cube(TOWER_WIDTH, TOWER_DEPTH, SEG_LEN).translate(
        [-TOWER_WIDTH / 2.0, -TOWER_DEPTH / 2.0, 0]
    )
    body = body + male_dovetail_tenon_3d(TENON_LEN)

    for k in range(HOLES_PER_SEGMENT):
        body = body - tower_through_hole_cut(HOLE_PITCH / 2.0 + k * HOLE_PITCH)

    if not is_top:
        body = body - female_dovetail_mortise_cut(TENON_LEN + 0.6)

    if not is_top:
        body = body - tower_window_cut(18.0, 72.0) - tower_window_cut(82.0, 128.0)
    else:
        body = (
            body
            - tower_window_cut(18.0, 66.0)
            - tower_window_cut(76.0, 124.0)
            - tower_window_cut(134.0, 174.0)
        )
    return body


def tower_print_oriented(is_top: bool = False) -> m3d.Manifold:
    return (
        tower_segment_local(is_top=is_top)
        .rotate([90, 0, 0])
        .rotate([0, 0, 90])
        .translate([TENON_LEN, TOWER_WIDTH / 2.0, TOWER_DEPTH / 2.0])
    )


# ============================================================================
# Solid Flat-Top Squared-Off U-Shelves with Flush 28.0 mm Closed-Loop Tenons
# ============================================================================
def single_friction_prong_2d() -> m3d.CrossSection:
    hw = HOLE_W / 2.0                  # 5.50
    hs = SLOT_WIDTH / 2.0              # 4.00
    hf = hw + FRICTION_LAND_FLARE      # 5.68
    outer = cs_poly([
        (-hw, 0.5),
        (hw, 0.5),
        (hw, -PRONG_ROOT_LEN),
        (hf, -13.5),
        (hf, -18.0),
        (hw, -(PRONG_TOTAL_LEN - PRONG_CAP_LEN)),
        (PRONG_TIP_HALF_W, -PRONG_TOTAL_LEN),
        (-PRONG_TIP_HALF_W, -PRONG_TOTAL_LEN),
        (-hw, -(PRONG_TOTAL_LEN - PRONG_CAP_LEN)),
        (-hf, -18.0),
        (-hf, -13.5),
        (-hw, -PRONG_ROOT_LEN),
    ])
    window = cs_rect(
        -hs,
        -(PRONG_TOTAL_LEN - PRONG_CAP_LEN),
        hs,
        -PRONG_ROOT_LEN,
    )
    return outer - window


def u_shelf_part(lip_side: str = "right") -> m3d.Manifold:
    right_outer_x = U_SUPPORT_WIDTH / 2.0
    left_outer_x = -U_SUPPORT_WIDTH / 2.0

    # 1. Solid flat-top U-cradle floor (Z in [0, 4.6], ZERO carveouts)
    floor_cs = (
        cs_rect(left_outer_x, 0.0, left_outer_x + U_ARM_WIDTH, U_DEPTH)
        + cs_rect(ARM_INNER_X, 0.0, ARM_INNER_X + U_ARM_WIDTH + LIP_THICKNESS, U_DEPTH)
        + cs_rect(left_outer_x, U_DEPTH - U_ARM_WIDTH, left_outer_x + U_SUPPORT_WIDTH + LIP_THICKNESS, U_DEPTH)
    )
    floor = m3d.Manifold.extrude(floor_cs, U_THICKNESS)

    # 2. Squared-off right-side retaining lip
    lip = cube(LIP_THICKNESS, U_DEPTH, LIP_HEIGHT + 0.02).translate(
        [right_outer_x, 0.0, U_THICKNESS - 0.02]
    )

    # 3. Twin flush 28.0 mm closed-loop spring-arch tenons
    prong = m3d.Manifold.extrude(single_friction_prong_2d(), U_THICKNESS)
    shelf = floor + lip + prong.translate([-HOLE_CENTER_X, 0, 0]) + prong.translate([HOLE_CENTER_X, 0, 0])

    if lip_side == "left":
        shelf = shelf.mirror([1, 0, 0])
    return shelf


# ============================================================================
# Segmented 320 mm Hollow Circular Base — Monolithic Squared Plinth + Bridge
# ============================================================================
def base_center_hub_part() -> m3d.Manifold:
    bar = cube(2.0 * HUB_HALF_LEN, BEAM_WIDTH, BASE_HEIGHT).translate(
        [-HUB_HALF_LEN, -BEAM_WIDTH / 2.0, 0]
    )
    key_r = puzzle_key_3d(0.0).translate([HUB_HALF_LEN, 0, 0])
    key_l = puzzle_key_3d(0.0).rotate([0, 0, 180]).translate([-HUB_HALF_LEN, 0, 0])

    plinth_clip = cube(2.0 * HUB_HALF_LEN - 4.0, BEAM_WIDTH, 100.0).translate(
        [-HUB_HALF_LEN + 2.0, -BEAM_WIDTH / 2.0, 0]
    )
    plinth_raw = (
        cube(TOWER_WIDTH + 10.0, 36.0, 60.0)
        .translate([-(TOWER_WIDTH / 2.0 + 5.0), -18.5, -60.0])
        .rotate([TILT_ANGLE_DEG, 0, 0])
        .translate([0, SEAT_Y, SEAT_Z])
    )
    plinth = plinth_clip ^ plinth_raw

    hub = bar + key_r + key_l + plinth

    # Subtract 10-deg tilted 52.6 mm deep twin dovetail socket + chamfer + shoulder seat
    sock = (
        m3d.Manifold.extrude(twin_dovetail_2d(DOVETAIL_CLEARANCE), TENON_LEN + 1.2).translate(
            [0, 0, -(TENON_LEN + 0.6)]
        )
        + m3d.Manifold.extrude(twin_dovetail_2d(DOVETAIL_CLEARANCE + 0.4), 1.0).translate(
            [0, 0, -0.8]
        )
        + cube(TOWER_WIDTH + 0.24, TOWER_DEPTH + 0.24, 0.5).translate(
            [-(TOWER_WIDTH / 2.0 + 0.12), -(TOWER_DEPTH / 2.0 + 0.12), -0.3]
        )
    )
    sock = sock.rotate([TILT_ANGLE_DEG, 0, 0]).translate([0, SEAT_Y, SEAT_Z])

    hub = hub - sock
    # Clip bottom dead-flat at Z = 0
    hub = hub - cube(400.0, 400.0, 30.0).translate([-200.0, -200.0, -30.0])
    return hub


def base_side_junction_print() -> m3d.Manifold:
    sec = ring_sector_2d(R_IN, R_OUT, -45.0, 45.0, steps=48)
    stub = cs_rect(HUB_HALF_LEN, -BEAM_WIDTH / 2.0, R_MID, BEAM_WIDTH / 2.0)
    plan = sec + stub

    # Subtle 10 mm gusset corners blending diametral beam into inner ring wall
    outer_circle = cs_circle(R_MID, 128)
    for sy in (-1, 1):
        y0 = (BEAM_WIDTH / 2.0 - 1.0) if sy > 0 else -(BEAM_WIDTH / 2.0 + BEAM_FILLET_R)
        y1 = y0 + BEAM_FILLET_R + 1.0
        gusset_box = cs_rect(R_IN - 16.0, y0, R_IN + 8.0, y1)
        fillet_hole = cs_circle(BEAM_FILLET_R, 64).translate(
            [R_IN - 16.0, sy * (BEAM_WIDTH / 2.0 + BEAM_FILLET_R)]
        )
        plan = plan + (outer_circle ^ (gusset_box - fillet_hole))

    body = m3d.Manifold.extrude(plan, BASE_HEIGHT)

    # Closed-top-cap male puzzle keys on +45 deg and -45 deg faces
    k_pos = puzzle_key_3d(0.0).rotate([0, 0, 90.0]).translate([R_MID, 0, 0]).rotate([0, 0, 45.0])
    k_neg = puzzle_key_3d(0.0).rotate([0, 0, -90.0]).translate([R_MID, 0, 0]).rotate([0, 0, -45.0])
    body = body + k_pos + k_neg

    # Closed-top-cap female puzzle pocket at X = +98.0
    body = body - puzzle_key_3d(PUZZLE_CLEARANCE).translate([HUB_HALF_LEN, 0, 0])

    return body.rotate([0, 0, 90.0]).translate([0, 128.0, 0])


def base_hollow_arc_print() -> m3d.Manifold:
    sec = ring_sector_2d(R_IN, R_OUT, 45.0, 135.0, steps=48)
    body = m3d.Manifold.extrude(sec, BASE_HEIGHT)

    p1 = puzzle_key_3d(PUZZLE_CLEARANCE).rotate([0, 0, 90.0]).translate([R_MID, 0, 0]).rotate([0, 0, 45.0])
    p2 = puzzle_key_3d(PUZZLE_CLEARANCE).rotate([0, 0, -90.0]).translate([R_MID, 0, 0]).rotate([0, 0, 135.0])
    body = body - p1 - p2

    return body.translate([0, -124.5, 0])


def tolerance_tension_coupon_part() -> m3d.Manifold:
    block = cube(32.0, TOWER_DEPTH, 24.0, center=True)
    cut = cube(HOLE_W_CUT, TOWER_DEPTH + 0.4, HOLE_H_CUT, center=True)
    for sy in (-1, 1):
        a = cube(HOLE_W_CUT, 0.02, HOLE_H_CUT, center=True).translate(
            [0, sy * (TOWER_DEPTH / 2.0 - 0.45), 0]
        )
        b = cube(HOLE_W_CUT + 0.9, 0.02, HOLE_H_CUT + 0.9, center=True).translate(
            [0, sy * (TOWER_DEPTH / 2.0 + 0.02), 0]
        )
        cut = cut + m3d.Manifold.hull(a + b)
    block = (block - cut).rotate([90, 0, 0]).translate([16.0, 14.0, TOWER_DEPTH / 2.0])

    tab_cs = single_friction_prong_2d() + cs_rect(-8.0, 0.0, 8.0, 20.0)
    tab = m3d.Manifold.extrude(tab_cs, U_THICKNESS).translate([52.0, 30.0, 0.0])
    return block + tab


# ============================================================================
# Export & Sanity Verification
# ============================================================================
def export_part(name: str, m: m3d.Manifold):
    assert m.status() == m3d.Error.NoError, f"{name}: manifold status {m.status()}"
    vol = m.volume()
    assert vol > 0, f"{name}: non-positive volume {vol}"

    mesh = m.to_mesh()
    verts = np.asarray(mesh.vert_properties[:, :3], dtype=np.float64)
    faces = np.asarray(mesh.tri_verts, dtype=np.int64)
    tm = trimesh.Trimesh(vertices=verts, faces=faces, process=True)

    bounds = tm.bounds
    size = bounds[1] - bounds[0]
    min_z = float(bounds[0][2])
    assert abs(min_z) < 0.02, f"{name}: min_z={min_z:.4f} (expected 0.000)"
    assert tm.is_watertight, f"{name}: trimesh reports non-watertight!"

    out_path = STL_DIR / f"{name}.stl"
    tm.export(str(out_path))
    print(
        f"[OK] {name:25s} size={size[0]:6.1f}x{size[1]:5.1f}x{size[2]:5.1f}mm "
        f"min_z={min_z:6.3f} vol={vol/1000.0:6.2f}cm3 tris={len(faces):6d} "
        f"watertight={tm.is_watertight}"
    )


def main():
    builders = [
        ("base_center_hub", base_center_hub_part),
        ("base_side_junction", base_side_junction_print),
        ("base_hollow_arc", base_hollow_arc_print),
        ("tower_segment", lambda: tower_print_oriented(is_top=False)),
        ("tower_top", lambda: tower_print_oriented(is_top=True)),
        ("u_shelf_right_lip", lambda: u_shelf_part(lip_side="right")),
        ("u_shelf_left_lip", lambda: u_shelf_part(lip_side="left")),
        ("tolerance_tension_coupon", tolerance_tension_coupon_part),
    ]
    for name, fn in builders:
        export_part(name, fn())
    print("ALL 8 V3 STLS EXPORTED TO:", STL_DIR)


if __name__ == "__main__":
    main()
