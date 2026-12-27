#!/usr/bin/env python3
"""
Exact manifold3d STL generator matching openscad/modular_cd_rack.scad (v5.1).
Uses the ORIGINAL 400 mm 7-piece v4.0 base (100% drop-in compatible!) paired
with the v5.1 airy 23.0 mm universal-slot tower and spine-centered CD &
DVD/Blu-ray open-side U-shelves.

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
# Parametric Constants (100% in sync with openscad/modular_cd_rack.scad v5.1)
# ============================================================================
TILT_ANGLE_DEG = 6.0
HOLE_PITCH = 23.0
HOLES_PER_SEGMENT = 8
TOP_CROWN_EXTRA = 4.0
TOWER_WIDTH = 104.0
TOWER_DEPTH = 28.0
WINDOW_WIDTH = 48.0
HOLE_CENTER_X = 42.5
HOLE_W = 11.0
HOLE_H = 4.0
PRONG_CLEARANCE_X = 0.10
PRONG_CLEARANCE_Z = 0.14
DOVETAIL_CLEARANCE = 0.14
BASE_SOCKET_CLEARANCE = 0.18
TENON_LEN = 52.0

# Hidden internal longitudinal friction ribs + seating snap-detent on tower dovetail
RIB_W = 1.2
RIB_Z_RAMP_BOT = -30.0
RIB_Z_FULL_BOT = -26.0
RIB_Z_FULL_TOP = -4.0
RIB_Z_RAMP_TOP = 0.0
RIB_TOP_PEAK_Y = 6.12
RIB_TOP_X_OFFSETS = (10.5, 15.5)
RIB_INNER_Y0 = -7.0
RIB_INNER_Y1 = -3.0
RIB_INNER_PEAK_X = 2.84
DETENT_Z = -8.0
DETENT_PEAK = 0.06

# Sleek 4.0 mm spine-centered open-side U-shelves (CD size & DVD/Blu-ray size)
CD_HALF_SPAN = 62.8
CD_U_DEPTH = 126.0
CD_ARM_WIDTH = 13.0

DVD_HALF_SPAN = 95.3
DVD_U_DEPTH = 121.0
DVD_ARM_WIDTH = 20.0
DVD_BAR_WIDTH = 15.0

U_THICKNESS = 4.0
LIP_HEIGHT = 6.0
LIP_THICKNESS = 2.6

# Upgraded 34.0 mm solid self-piloting progressive friction-fit tenon (6 mm rear extension + stopper)
PRONG_TOTAL_LEN = 34.0
PRONG_PILOT_HW = 5.44
PRONG_CORE_HALF_W = 5.45
PRONG_MID_RIB_HW = 5.58
PRONG_FRONT_RIB_HW = 5.61
PRONG_STOP_PEAK_HW = 5.64
PRONG_TIP_HALF_W = 4.85

# Original 400 mm (15.75 in) 7-piece hollow circular base (UNCHANGED from v4.0!)
BASE_OD = 400.0
BASE_ID = 340.0
BASE_HEIGHT = 20.0
BEAM_WIDTH = 80.0
BEAM_FILLET_R = 12.0
HUB_HALF_LEN = 104.0
PUZZLE_LEN = 14.0
PUZZLE_NECK = 14.0
PUZZLE_HEAD = 20.0
PUZZLE_CLEARANCE = 0.14
KEY_HEIGHT = 16.0
KEY_BEVEL_H = 0.6
KEY_BEVEL_INSET = 0.5
POCKET_HEIGHT = 16.5
SEAT_Y = 8.0
SEAT_Z = 60.0

# Derived dimensions
SEG_LEN = HOLES_PER_SEGMENT * HOLE_PITCH          # 184.0
HOLE_W_CUT = HOLE_W + 2.0 * PRONG_CLEARANCE_X     # 11.20
HOLE_H_CUT = HOLE_H + 2.0 * PRONG_CLEARANCE_Z     # 4.28
R_OUT = BASE_OD / 2.0                             # 200.0
R_IN = BASE_ID / 2.0                              # 170.0
R_MID = (R_OUT + R_IN) / 2.0                      # 185.0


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
        (3.0, -hn),
        (8.0, -hh),
        (L, -hh),
        (L, hh),
        (8.0, hh),
        (3.0, hn),
        (-1.5, hn),
    ]
    return cs_poly(pts, clr)


def puzzle_neck_2d(clr: float = 0.0) -> m3d.CrossSection:
    hn = PUZZLE_NECK / 2.0
    return cs_poly([(-1.5, -hn), (4.0, -hn), (4.0, hn), (-1.5, hn)], clr)


def puzzle_head_2d(clr: float = 0.0) -> m3d.CrossSection:
    hn = PUZZLE_NECK / 2.0
    hh = PUZZLE_HEAD / 2.0
    L = PUZZLE_LEN
    return cs_poly([(3.0, -hn), (8.0, -hh), (L, -hh), (L, hh), (8.0, hh), (3.0, hn)], clr)


def puzzle_key_3d(clr: float = 0.0) -> m3d.Manifold:
    if abs(clr) <= 1e-9:
        base = m3d.Manifold.extrude(puzzle_key_2d(0.0), KEY_HEIGHT - KEY_BEVEL_H)
        nb = m3d.Manifold.extrude(puzzle_neck_2d(0.0), 0.01).translate([0, 0, KEY_HEIGHT - KEY_BEVEL_H])
        nt = m3d.Manifold.extrude(puzzle_neck_2d(-KEY_BEVEL_INSET), 0.01).translate([0, 0, KEY_HEIGHT - 0.01])
        hb = m3d.Manifold.extrude(puzzle_head_2d(0.0), 0.01).translate([0, 0, KEY_HEIGHT - KEY_BEVEL_H])
        ht = m3d.Manifold.extrude(puzzle_head_2d(-KEY_BEVEL_INSET), 0.01).translate([0, 0, KEY_HEIGHT - 0.01])
        return base + m3d.Manifold.hull(nb + nt) + m3d.Manifold.hull(hb + ht)
    main_p = m3d.Manifold.extrude(puzzle_key_2d(clr), POCKET_HEIGHT + 0.1).translate([0, 0, -0.1])
    nb = m3d.Manifold.extrude(puzzle_neck_2d(clr + 0.40), 0.01).translate([0, 0, -0.1])
    nt = m3d.Manifold.extrude(puzzle_neck_2d(clr), 0.01).translate([0, 0, KEY_BEVEL_H])
    hb = m3d.Manifold.extrude(puzzle_head_2d(clr + 0.40), 0.01).translate([0, 0, -0.1])
    ht = m3d.Manifold.extrude(puzzle_head_2d(clr), 0.01).translate([0, 0, KEY_BEVEL_H])
    return main_p + m3d.Manifold.hull(nb + nt) + m3d.Manifold.hull(hb + ht)


def dovetail_cheek_2d(side: int = 1, clr: float = 0.0) -> m3d.CrossSection:
    yb = -TOWER_DEPTH / 2.0  # -14.0 (matches original v4.0 base plinth socket!)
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
# Airy 23 mm Tower Segment & Tower Top (104 x 28 mm, Matches Original Base)
# ============================================================================
def tower_through_hole_cut(z_pos: float) -> m3d.Manifold:
    total = None
    for sx in (-1, 1):
        part = cube(HOLE_W_CUT, TOWER_DEPTH + 0.4, HOLE_H_CUT, center=True)
        for sy in (-1, 1):
            a = cube(HOLE_W_CUT, 0.02, HOLE_H_CUT, center=True).translate(
                [0, sy * (TOWER_DEPTH / 2.0 - 0.55), 0]
            )
            b = cube(HOLE_W_CUT + 1.1, 0.02, HOLE_H_CUT + 1.1, center=True).translate(
                [0, sy * (TOWER_DEPTH / 2.0 + 0.02), 0]
            )
            part = part + m3d.Manifold.hull(a + b)
        part = part.translate([sx * HOLE_CENTER_X, 0, z_pos])
        total = part if total is None else (total + part)
    return total


def tower_window_cut(z0: float, z1: float) -> m3d.Manifold:
    return cube(WINDOW_WIDTH, TOWER_DEPTH + 0.6, z1 - z0, center=True).translate([0, 0, (z0 + z1) / 2.0])


def top_friction_rib_3d(xc: float) -> m3d.Manifold:
    pts_yz = [
        (5.50, RIB_Z_RAMP_BOT),
        (5.50, RIB_Z_RAMP_TOP),
        (5.80, RIB_Z_RAMP_TOP),
        (RIB_TOP_PEAK_Y, RIB_Z_FULL_TOP),
        (RIB_TOP_PEAK_Y, RIB_Z_FULL_BOT),
        (5.60, RIB_Z_RAMP_BOT),
    ]
    rib = m3d.Manifold.extrude(cs_poly(pts_yz), RIB_W)
    return rib.rotate([90, 0, 90]).translate([xc - RIB_W / 2.0, 0, 0])


def inner_friction_rib_3d(sx: int) -> m3d.Manifold:
    pts_xz_right = [
        (3.40, RIB_Z_RAMP_BOT),
        (3.40, RIB_Z_RAMP_TOP),
        (3.10, RIB_Z_RAMP_TOP),
        (RIB_INNER_PEAK_X, RIB_Z_FULL_TOP),
        (RIB_INNER_PEAK_X, DETENT_Z + 2.2),
        (RIB_INNER_PEAK_X - DETENT_PEAK, DETENT_Z),
        (RIB_INNER_PEAK_X, DETENT_Z - 2.2),
        (RIB_INNER_PEAK_X, RIB_Z_FULL_BOT),
        (3.30, RIB_Z_RAMP_BOT),
    ]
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
        cs_top = dovetail_cheek_2d(sx, 0.04) ^ clamp_box
        cs_m14 = dovetail_cheek_2d(sx, 0.0) ^ clamp_box
        cs_m40 = dovetail_cheek_2d(sx, -0.12) ^ clamp_box
        cs_bot = dovetail_cheek_2d(sx, -0.38) ^ clamp_box

        upper = m3d.Manifold.hull(
            m3d.Manifold.extrude(cs_m14, 0.01).translate([0, 0, -14.0])
            + m3d.Manifold.extrude(cs_top, 0.01).translate([0, 0, 0.05])
        )
        mid = m3d.Manifold.hull(
            m3d.Manifold.extrude(cs_m40, 0.01).translate([0, 0, -40.0])
            + m3d.Manifold.extrude(cs_m14, 0.01).translate([0, 0, -14.0])
        )
        pilot = m3d.Manifold.hull(
            m3d.Manifold.extrude(cs_bot, 0.01).translate([0, 0, -length])
            + m3d.Manifold.extrude(cs_m40, 0.01).translate([0, 0, -40.0])
        )
        parts.extend([upper, mid, pilot])

        for ox in RIB_TOP_X_OFFSETS:
            parts.append(top_friction_rib_3d(sx * ox))
        parts.append(inner_friction_rib_3d(sx))

    res = parts[0]
    for p in parts[1:]:
        res = res + p
    return res


def female_dovetail_detent_pocket(z_top: float, clr: float) -> m3d.Manifold:
    zc = z_top + DETENT_Z
    yc = 0.5 * (RIB_INNER_Y0 + RIB_INNER_Y1)
    yh = (RIB_INNER_Y1 - RIB_INNER_Y0) + 0.6
    out = None
    for sx in (-1, 1):
        a = cube(0.24, yh, 1.8, center=True).translate([sx * (3.0 - clr + 0.02), yc, zc])
        b = cube(0.10, yh, 4.4, center=True).translate([sx * (3.0 - clr + 0.25), yc, zc])
        d = m3d.Manifold.hull(a + b)
        out = d if out is None else (out + d)
    return out


def female_dovetail_mortise_cut(depth: float = TENON_LEN + 0.6) -> m3d.Manifold:
    z_start = SEG_LEN - depth
    main_cut = m3d.Manifold.extrude(twin_dovetail_2d(DOVETAIL_CLEARANCE), depth + 0.2).translate(
        [0, 0, z_start]
    )
    chamfer_cut = None
    for sx in (-1, 1):
        a = m3d.Manifold.extrude(dovetail_cheek_2d(sx, DOVETAIL_CLEARANCE), 0.01).translate(
            [0, 0, SEG_LEN - 0.65]
        )
        b = m3d.Manifold.extrude(dovetail_cheek_2d(sx, DOVETAIL_CLEARANCE + 0.45), 0.01).translate(
            [0, 0, SEG_LEN + 0.05]
        )
        ch = m3d.Manifold.hull(a + b)
        chamfer_cut = ch if chamfer_cut is None else (chamfer_cut + ch)
    return main_cut + chamfer_cut + female_dovetail_detent_pocket(SEG_LEN, DOVETAIL_CLEARANCE)


def tower_segment_local(is_top: bool = False) -> m3d.Manifold:
    active_h = (SEG_LEN + TOP_CROWN_EXTRA) if is_top else SEG_LEN
    body = cube(TOWER_WIDTH, TOWER_DEPTH, active_h).translate(
        [-TOWER_WIDTH / 2.0, -TOWER_DEPTH / 2.0, 0]
    )
    body = body + male_dovetail_tenon_3d(TENON_LEN)

    for k in range(HOLES_PER_SEGMENT):
        body = body - tower_through_hole_cut(HOLE_PITCH / 2.0 + k * HOLE_PITCH)

    if not is_top:
        body = body - female_dovetail_mortise_cut(TENON_LEN + 0.6)
        body = body - tower_window_cut(16.0, 68.0) - tower_window_cut(78.0, 124.0)
    else:
        body = (
            body
            - tower_window_cut(16.0, 64.0)
            - tower_window_cut(74.0, 122.0)
            - tower_window_cut(132.0, 174.0)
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
# Sleek 4.0 mm Spine-Centered Open-Side U-Shelves — CD & DVD/Blu-ray Sizes
# ============================================================================
def single_friction_prong_2d() -> m3d.CrossSection:
    hp = PRONG_PILOT_HW
    hc = PRONG_CORE_HALF_W
    hm = PRONG_MID_RIB_HW
    hf = PRONG_FRONT_RIB_HW
    hs = PRONG_STOP_PEAK_HW
    ht = PRONG_TIP_HALF_W
    return cs_poly([
        (-ht, -PRONG_TOTAL_LEN),
        (ht,  -PRONG_TOTAL_LEN),
        (hp,  -31.8),
        (hp,  -30.3),
        (hs,  -29.5),
        (hs,  -28.5),
        (hc,  -27.9),
        (hc,  -20.8),
        (hm,  -19.3),
        (hm,  -18.1),
        (hc,  -16.6),
        (hc,   -8.9),
        (hf,   -7.4),
        (hf,   -6.1),
        (hc,   -4.6),
        (hc,    0.5),
        (-hc,   0.5),
        (-hc,  -4.6),
        (-hf,  -6.1),
        (-hf,  -7.4),
        (-hc,  -8.9),
        (-hc, -16.6),
        (-hm, -18.1),
        (-hm, -19.3),
        (-hc, -20.8),
        (-hc, -27.9),
        (-hs, -28.5),
        (-hs, -29.5),
        (-hp, -30.3),
        (-hp, -31.8),
    ])


def centered_u_shelf_part(half_span: float, depth: float, arm_w: float, bar_w: float, lip_side: str = "right") -> m3d.Manifold:
    inner_gap_half = min(half_span - arm_w, 35.0)
    floor_cs = (
        cs_rect(-half_span, 0.0, -half_span + arm_w, depth)
        + cs_rect(half_span - arm_w, 0.0, half_span + LIP_THICKNESS, depth)
        + cs_rect(-half_span, depth - bar_w, half_span + LIP_THICKNESS, depth)
        + cs_rect(-half_span, 0.0, -inner_gap_half, bar_w)
        + cs_rect(inner_gap_half, 0.0, half_span + LIP_THICKNESS, bar_w)
    )
    floor = m3d.Manifold.extrude(floor_cs, U_THICKNESS)
    lip = cube(LIP_THICKNESS, depth, LIP_HEIGHT + 0.02).translate(
        [half_span, 0.0, U_THICKNESS - 0.02]
    )
    prong = m3d.Manifold.extrude(single_friction_prong_2d(), U_THICKNESS)
    shelf = floor + lip + prong.translate([-HOLE_CENTER_X, 0, 0]) + prong.translate([HOLE_CENTER_X, 0, 0])
    if lip_side == "left":
        shelf = shelf.mirror([1, 0, 0])
    return shelf


def u_shelf_part(lip_side: str = "right") -> m3d.Manifold:
    return centered_u_shelf_part(CD_HALF_SPAN, CD_U_DEPTH, CD_ARM_WIDTH, CD_ARM_WIDTH, lip_side=lip_side)


def u_shelf_dvd_part(lip_side: str = "right") -> m3d.Manifold:
    return centered_u_shelf_part(DVD_HALF_SPAN, DVD_U_DEPTH, DVD_ARM_WIDTH, DVD_BAR_WIDTH, lip_side=lip_side)


# ============================================================================
# Original 400 mm Hollow Circular Base — 7 Pieces, 3 Unique STLs (Unchanged!)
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
        cube(TOWER_WIDTH + 10.0, 38.0, 62.0)
        .translate([-(TOWER_WIDTH / 2.0 + 5.0), -19.5, -62.0])
        .rotate([TILT_ANGLE_DEG, 0, 0])
        .translate([0, SEAT_Y, SEAT_Z])
    )
    plinth = plinth_clip ^ plinth_raw

    hub = bar + key_r + key_l + plinth

    chamfer_cut = None
    for sx in (-1, 1):
        a = m3d.Manifold.extrude(dovetail_cheek_2d(sx, BASE_SOCKET_CLEARANCE), 0.01).translate([0, 0, -0.7])
        b = m3d.Manifold.extrude(dovetail_cheek_2d(sx, BASE_SOCKET_CLEARANCE + 0.45), 0.01).translate([0, 0, 0.2])
        ch = m3d.Manifold.hull(a + b)
        chamfer_cut = ch if chamfer_cut is None else (chamfer_cut + ch)
    sock = (
        m3d.Manifold.extrude(twin_dovetail_2d(BASE_SOCKET_CLEARANCE), TENON_LEN + 1.2).translate(
            [0, 0, -(TENON_LEN + 0.6)]
        )
        + chamfer_cut
        + cube(TOWER_WIDTH + 0.24, TOWER_DEPTH + 0.24, 0.5).translate(
            [-(TOWER_WIDTH / 2.0 + 0.12), -(TOWER_DEPTH / 2.0 + 0.12), -0.3]
        )
    )
    sock = sock.rotate([TILT_ANGLE_DEG, 0, 0]).translate([0, SEAT_Y, SEAT_Z])

    hub = hub - sock - cube(480.0, 480.0, 30.0).translate([-240.0, -240.0, -30.0])
    return hub


def base_side_junction_print() -> m3d.Manifold:
    sec = ring_sector_2d(R_IN, R_OUT, -30.0, 30.0, steps=48)
    stub = cs_rect(HUB_HALF_LEN, -BEAM_WIDTH / 2.0, R_MID, BEAM_WIDTH / 2.0)
    plan = sec + stub

    outer_circle = cs_circle(R_MID, 128)
    for sy in (-1, 1):
        y0 = (BEAM_WIDTH / 2.0 - 1.0) if sy > 0 else -(BEAM_WIDTH / 2.0 + BEAM_FILLET_R)
        y1 = y0 + BEAM_FILLET_R + 1.0
        gusset_box = cs_rect(R_IN - 18.0, y0, R_IN + 8.0, y1)
        fillet_hole = cs_circle(BEAM_FILLET_R, 64).translate(
            [R_IN - 18.0, sy * (BEAM_WIDTH / 2.0 + BEAM_FILLET_R)]
        )
        plan = plan + (outer_circle ^ (gusset_box - fillet_hole))

    body = m3d.Manifold.extrude(plan, BASE_HEIGHT)

    k_pos = puzzle_key_3d(0.0).rotate([0, 0, 90.0]).translate([R_MID, 0, 0]).rotate([0, 0, 30.0])
    p_neg = puzzle_key_3d(PUZZLE_CLEARANCE).rotate([0, 0, 90.0]).translate([R_MID, 0, 0]).rotate([0, 0, -30.0])
    body = body + k_pos - p_neg - puzzle_key_3d(PUZZLE_CLEARANCE).translate([HUB_HALF_LEN, 0, 0])
    return body.rotate([0, 0, 90.0]).translate([0, -152.0, 0])


def base_hollow_arc_print() -> m3d.Manifold:
    sec = ring_sector_2d(R_IN, R_OUT, 30.0, 90.0, steps=48)
    body = m3d.Manifold.extrude(sec, BASE_HEIGHT)

    k_90 = puzzle_key_3d(0.0).rotate([0, 0, 90.0]).translate([R_MID, 0, 0]).rotate([0, 0, 90.0])
    p_30 = puzzle_key_3d(PUZZLE_CLEARANCE).rotate([0, 0, 90.0]).translate([R_MID, 0, 0]).rotate([0, 0, 30.0])
    body = body + k_90 - p_30
    return body.rotate([0, 0, 30.0]).translate([0, -173.5, 0])


def tolerance_tension_coupon_part() -> m3d.Manifold:
    block = cube(32.0, TOWER_DEPTH, 24.0, center=True)
    cut = cube(HOLE_W_CUT, TOWER_DEPTH + 0.4, HOLE_H_CUT, center=True)
    for sy in (-1, 1):
        a = cube(HOLE_W_CUT, 0.02, HOLE_H_CUT, center=True).translate([0, sy * (TOWER_DEPTH / 2.0 - 0.55), 0])
        b = cube(HOLE_W_CUT + 1.1, 0.02, HOLE_H_CUT + 1.1, center=True).translate([0, sy * (TOWER_DEPTH / 2.0 + 0.02), 0])
        cut = cut + m3d.Manifold.hull(a + b)
    block = (block - cut).rotate([90, 0, 0]).translate([16.0, 14.0, TOWER_DEPTH / 2.0])

    tab_cs = single_friction_prong_2d() + cs_rect(-8.0, 0.0, 8.0, 20.0)
    tab = m3d.Manifold.extrude(tab_cs, U_THICKNESS).translate([50.0, 36.0, 0.0])

    c1 = (cube(14.0, 28.0, BASE_HEIGHT) + puzzle_key_3d(0.0).translate([14.0, 14.0, 0.0])).translate([68.0, 0.0, 0.0])
    c2 = (cube(26.0, 32.0, BASE_HEIGHT) - puzzle_key_3d(PUZZLE_CLEARANCE).translate([0.0, 16.0, 0.0])).translate([106.0, 0.0, 0.0])
    return block + tab + c1 + c2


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
        f"[OK] {name:25s} size={size[0]:6.2f}x{size[1]:6.2f}x{size[2]:5.2f}mm "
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
        ("u_shelf_dvd_right_lip", lambda: u_shelf_dvd_part(lip_side="right")),
        ("u_shelf_dvd_left_lip", lambda: u_shelf_dvd_part(lip_side="left")),
        ("tolerance_tension_coupon", tolerance_tension_coupon_part),
    ]
    for name, fn in builders:
        export_part(name, fn())
    print(f"ALL {len(builders)} V5.1 STLS EXPORTED TO:", STL_DIR)


if __name__ == "__main__":
    main()
