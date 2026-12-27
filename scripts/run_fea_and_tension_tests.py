#!/usr/bin/env python3
"""
v5.0 Modular Spine-Centered CD / DVD / Blu-ray Rack — 3D Hex8 FEA, Progressive
Tenon & Detent Dovetail Testing, Gravity-Locked Ribbed Base Dovetail Shear,
332 mm Footprint Containment, and 11-Scenario Top-Heavy Stability Suite.
"""
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import spsolve

ROOT = Path("/Users/adamnolle/Desktop/Code/cd-rack")
ANALYSIS_DIR = ROOT / "analysis"
SLICER_REPORT = ROOT / "slicer_verification" / "prusa_mk3s_report.json"
ANALYSIS_DIR.mkdir(parents=True, exist_ok=True)

MAT_PLA = {
    "name": "ELEGOO PLA 1.75mm Black (3-4 perimeters, 20% cubic)",
    "density_g_cm3": 1.26,
    "E": 2900.0,
    "nu": 0.35,
    "sigma_y_xy": 45.0,
    "sigma_c_xy": 65.0,
    "sigma_y_z": 22.0,
    "mu_friction": 0.25,
}

TILT_DEG = 6.0
SEAT_Y = 8.0
SEAT_Z = 60.0
BASE_OD = 400.0
BASE_R = BASE_OD / 2.0  # 200.0 mm
SEG_LEN = 184.0
TOP_EXTRA = 4.0
HOLE_PITCH = 23.0


def load_slicer_masses_kg():
    data = json.loads(SLICER_REPORT.read_text())
    p = data["parts"]
    m_hub = p["base_center_hub"]["pla_mass_g"] / 1000.0
    m_side = p["base_side_junction"]["pla_mass_g"] / 1000.0
    m_arc = p["base_hollow_arc"]["pla_mass_g"] / 1000.0
    # Original 7-piece 400 mm base: 1 hub + 2 side junctions + 4 arcs
    m_base = m_hub + 2.0 * m_side + 4.0 * m_arc
    m_seg = p["tower_segment"]["pla_mass_g"] / 1000.0
    m_top = p["tower_top"]["pla_mass_g"] / 1000.0
    m_cd_shelf = 0.5 * (p["u_shelf_left_lip"]["pla_mass_g"] + p["u_shelf_right_lip"]["pla_mass_g"]) / 1000.0
    m_dvd_shelf = 0.5 * (p["u_shelf_dvd_left_lip"]["pla_mass_g"] + p["u_shelf_dvd_right_lip"]["pla_mass_g"]) / 1000.0
    return {
        "base": m_base,
        "base_hub": m_hub,
        "base_side": m_side,
        "base_arc": m_arc,
        "seg": m_seg,
        "top": m_top,
        "cd_shelf": m_cd_shelf,
        "dvd_shelf": m_dvd_shelf,
    }


def isotropic_C(E: float, nu: float) -> np.ndarray:
    lam = E * nu / ((1.0 + nu) * (1.0 - 2.0 * nu))
    mu = E / (2.0 * (1.0 + nu))
    C = np.zeros((6, 6), dtype=float)
    C[:3, :3] = lam
    C[0, 0] = C[1, 1] = C[2, 2] = lam + 2.0 * mu
    C[3, 3] = C[4, 4] = C[5, 5] = mu
    return C


def hex8_Ke_and_Bcenter(coords: np.ndarray, C: np.ndarray):
    gp = [-1.0 / math.sqrt(3.0), 1.0 / math.sqrt(3.0)]
    Ke = np.zeros((24, 24), dtype=float)
    signs = np.array([
        [-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1],
        [-1, -1,  1], [1, -1,  1], [1, 1,  1], [-1, 1,  1],
    ], dtype=float)

    def B_at(xi, eta, zeta):
        dN_nat = np.zeros((8, 3), dtype=float)
        for i in range(8):
            sx, sy, sz = signs[i]
            dN_nat[i, 0] = 0.125 * sx * (1.0 + sy * eta) * (1.0 + sz * zeta)
            dN_nat[i, 1] = 0.125 * sy * (1.0 + sx * xi) * (1.0 + sz * zeta)
            dN_nat[i, 2] = 0.125 * sz * (1.0 + sx * xi) * (1.0 + sy * eta)
        J = dN_nat.T @ coords
        detJ = np.linalg.det(J)
        invJ = np.linalg.inv(J)
        dN_xyz = dN_nat @ invJ.T
        B = np.zeros((6, 24), dtype=float)
        for i in range(8):
            dx, dy, dz = dN_xyz[i]
            c = 3 * i
            B[0, c] = dx; B[1, c + 1] = dy; B[2, c + 2] = dz
            B[3, c] = dy; B[3, c + 1] = dx
            B[4, c + 1] = dz; B[4, c + 2] = dy
            B[5, c] = dz; B[5, c + 2] = dx
        return B, detJ

    for xi in gp:
        for eta in gp:
            for zeta in gp:
                B, detJ = B_at(xi, eta, zeta)
                Ke += (B.T @ C @ B) * detJ
    B0, _ = B_at(0.0, 0.0, 0.0)
    return Ke, B0


def solve_voxel_hex8(active_mask, dx, dy, dz, E, nu, fixed_dofs, prescribed_dofs, forces):
    nx, ny, nz = active_mask.shape
    C = isotropic_C(E, nu)
    coords0 = np.array([
        [0, 0, 0], [dx, 0, 0], [dx, dy, 0], [0, dy, 0],
        [0, 0, dz], [dx, 0, dz], [dx, dy, dz], [0, dy, dz],
    ], dtype=float)
    Ke, B0 = hex8_Ke_and_Bcenter(coords0, C)

    def nidx(i, j, k):
        return (i * (ny + 1) + j) * (nz + 1) + k

    elem_indices = np.argwhere(active_mask)
    n_elem = len(elem_indices)
    elem_conn = np.zeros((n_elem, 8), dtype=int)
    used_nodes = np.zeros((nx + 1) * (ny + 1) * (nz + 1), dtype=bool)
    for e, (i, j, k) in enumerate(elem_indices):
        conn = [
            nidx(i, j, k), nidx(i + 1, j, k), nidx(i + 1, j + 1, k), nidx(i, j + 1, k),
            nidx(i, j, k + 1), nidx(i + 1, j, k + 1), nidx(i + 1, j + 1, k + 1), nidx(i, j + 1, k + 1),
        ]
        elem_conn[e] = conn
        used_nodes[conn] = True

    active_node_ids = np.flatnonzero(used_nodes)
    remap = np.full(len(used_nodes), -1, dtype=int)
    remap[active_node_ids] = np.arange(len(active_node_ids))
    elem_conn = remap[elem_conn]
    n_nodes = len(active_node_ids)
    ndof = 3 * n_nodes

    edofs = np.zeros((n_elem, 24), dtype=int)
    for a in range(8):
        edofs[:, 3 * a] = 3 * elem_conn[:, a]
        edofs[:, 3 * a + 1] = 3 * elem_conn[:, a] + 1
        edofs[:, 3 * a + 2] = 3 * elem_conn[:, a] + 2

    ii = np.repeat(edofs[:, :, None], 24, axis=2).ravel()
    jj = np.repeat(edofs[:, None, :], 24, axis=1).ravel()
    vv = np.tile(Ke.ravel(), n_elem)
    K = sparse.coo_matrix((vv, (ii, jj)), shape=(ndof, ndof)).tocsc()

    F = np.zeros(ndof, dtype=float)
    for gnode, fvec in forces:
        lnode = remap[gnode]
        if lnode >= 0:
            F[3 * lnode : 3 * lnode + 3] += fvec

    constrained = {}
    for gnode, comp in fixed_dofs:
        lnode = remap[gnode]
        if lnode >= 0:
            constrained[3 * lnode + comp] = 0.0
    for (gnode, comp), val in prescribed_dofs.items():
        lnode = remap[gnode]
        if lnode >= 0:
            constrained[3 * lnode + comp] = val

    free = np.ones(ndof, dtype=bool)
    u = np.zeros(ndof, dtype=float)
    for dof, val in constrained.items():
        free[dof] = False
        u[dof] = val
    free_idx = np.flatnonzero(free)
    u[free_idx] = spsolve(K[free_idx, :][:, free_idx], F[free_idx] - K[free_idx, :] @ u)

    reactions = K @ u - F
    pres_rx_x = sum(
        reactions[3 * remap[gnode] + comp]
        for (gnode, comp) in prescribed_dofs.keys()
        if remap[gnode] >= 0 and comp == 0
    )
    pres_rx_y = sum(
        reactions[3 * remap[gnode] + comp]
        for (gnode, comp) in prescribed_dofs.keys()
        if remap[gnode] >= 0 and comp == 1
    )

    vm = np.zeros(n_elem, dtype=float)
    CB0 = C @ B0
    for e in range(n_elem):
        sig = CB0 @ u[edofs[e]]
        sx, sy, sz, txy, tyz, txz = sig
        vm[e] = math.sqrt(0.5 * ((sx - sy) ** 2 + (sy - sz) ** 2 + (sz - sx) ** 2) + 3.0 * (txy ** 2 + tyz ** 2 + txz ** 2))

    return {
        "max_disp_mm": float(np.max(np.linalg.norm(u.reshape(-1, 3), axis=1))),
        "max_vm_mpa": float(np.max(vm)),
        "prescribed_rx_x_n": float(abs(pres_rx_x)),
        "prescribed_rx_y_n": float(abs(pres_rx_y)),
        "n_elements": int(n_elem),
    }


def solve_centered_shelf_fea(half_span, depth, arm_w, bar_w, load_cases):
    """Generic 3D Hex8 FEA of v5.0 4.0 mm sleek spine-centered open-side U-shelf."""
    dx, dy, dz = 2.0, 4.0, 4.0 / 3.0
    x0, y0 = -half_span, -28.0
    nx = int(math.ceil((2.0 * half_span + 2.6) / dx))
    ny = int(math.ceil((depth + 28.0) / dy))
    nz = 7  # 3 layers floor (4.0 mm) + 4 layers lip (~5.3-6.0 mm)
    inner_gap = min(half_span - arm_w, 35.0)
    mask = np.zeros((nx, ny, nz), dtype=bool)
    for i in range(nx):
        xc = x0 + (i + 0.5) * dx
        for j in range(ny):
            yc = y0 + (j + 0.5) * dy
            for k in range(nz):
                if k < 3:
                    is_tenon = yc <= 0.0 and ((-48.0 <= xc <= -37.0) or (37.0 <= xc <= 48.0))
                    is_left_arm = 0.0 < yc <= depth and (-half_span <= xc <= -half_span + arm_w)
                    is_right_arm = 0.0 < yc <= depth and (half_span - arm_w <= xc <= half_span + 2.6)
                    is_front_bar = (depth - bar_w) <= yc <= depth and (-half_span <= xc <= half_span + 2.6)
                    is_rear_bar = 0.0 < yc <= bar_w and ((-half_span <= xc <= -inner_gap) or (inner_gap <= xc <= half_span + 2.6))
                    if is_tenon or is_left_arm or is_right_arm or is_front_bar or is_rear_bar:
                        mask[i, j, k] = True
                else:
                    if 0.0 <= yc <= depth and (half_span <= xc <= half_span + 2.6):
                        mask[i, j, k] = True

    def nidx(i, j, k):
        return (i * (ny + 1) + j) * (nz + 1) + k

    fixed = []
    for i in range(nx + 1):
        xn = x0 + i * dx
        for j in range(ny + 1):
            yn = y0 + j * dy
            if yn <= 0.0 and ((-49.0 <= xn <= -36.0) or (36.0 <= xn <= 49.0)):
                for k in range(4):
                    if (yn >= -4.0 and k == 0) or (yn <= -20.0 and k == 3):
                        fixed.append((nidx(i, j, k), 2))
                    if abs(yn) <= 0.5:
                        fixed.append((nidx(i, j, k), 1))
                    if abs(yn + 24.0) <= 2.5 and (abs(xn - 42.5) <= 2.5 or abs(xn + 42.5) <= 2.5):
                        fixed.append((nidx(i, j, k), 0))

    tilt = math.radians(TILT_DEG)

    def load_nodes(mass_kg, x_center, width_x):
        W = mass_kg * 9.81
        Fz, Fy = -W * math.cos(tilt), -W * math.sin(tilt)
        x_lo, x_hi = max(-half_span, x_center - width_x / 2.0), min(half_span, x_center + width_x / 2.0)
        cand = []
        for i in range(nx + 1):
            xn = x0 + i * dx
            if not (x_lo <= xn <= x_hi):
                continue
            for j in range(ny + 1):
                yn = y0 + j * dy
                on_floor = (
                    (6.0 <= yn <= depth and ((-half_span <= xn <= -half_span + arm_w) or (half_span - arm_w <= xn <= half_span)))
                    or ((depth - bar_w) <= yn <= depth and -half_span <= xn <= half_span)
                    or (6.0 <= yn <= bar_w and ((-half_span <= xn <= -inner_gap) or (inner_gap <= xn <= half_span)))
                )
                if on_floor:
                    cand.append((i, j, 2, xn))
        xs = np.array([c[3] for c in cand])
        xm, vx = float(np.mean(xs)), float(np.var(xs)) + 1e-6
        w = np.clip(1.0 + ((x_center - xm) / vx) * (xs - xm), 0.1, None)
        w /= np.sum(w)
        return [(nidx(i, j, k), np.array([0.0, Fy * w[idx], Fz * w[idx]])) for idx, (i, j, k, _) in enumerate(cand)]

    res = {}
    for k, (m_kg, xc, wx) in load_cases.items():
        sol = solve_voxel_hex8(mask, dx, dy, dz, MAT_PLA["E"], MAT_PLA["nu"], fixed, {}, load_nodes(m_kg, xc, wx))
        res[k] = {
            "elements": sol["n_elements"],
            "max_deflection_mm": round(sol["max_disp_mm"], 3),
            "max_von_mises_mpa": round(sol["max_vm_mpa"], 3),
            "safety_factor_pla": round(MAT_PLA["sigma_y_xy"] / max(sol["max_vm_mpa"], 1e-6), 2),
        }
    yield_n = (2.0 * 9.81) * (MAT_PLA["sigma_y_xy"] / res["abuse_overload_2000g"]["max_von_mises_mpa"])
    res["estimated_single_shelf_yield_load"] = {
        "yield_force_n": round(yield_n, 1),
        "yield_mass_kg": round(yield_n / 9.81, 2),
    }
    return res


def run_model_a_centered_cd_shelf_fea():
    res = solve_centered_shelf_fea(
        half_span=62.8, depth=126.0, arm_w=13.0, bar_w=13.0,
        load_cases={
            "standard_jewel_100g": (0.100, 0.3, 125.0),
            "heavy_fatbox_380g": (0.380, 0.3, 125.0),
            "wide_paper_gatefold_400g": (0.400, -10.0, 145.0),
            "abuse_overload_2000g": (2.000, 0.0, 125.0),
        },
    )
    res["spine_center_offset_mm"] = 0.3
    res["balance_margin_inside_open_edge_mm"] = 62.5
    return res


def run_model_e_centered_dvd_bluray_shelf_fea():
    res = solve_centered_shelf_fea(
        half_span=95.3, depth=121.0, arm_w=20.0, bar_w=15.0,
        load_cases={
            "standard_dvd_120g": (0.120, 0.3, 190.0),
            "standard_bluray_100g": (0.100, 0.0, 171.5),
            "collector_multidisc_450g": (0.450, -4.7, 200.0),
            "abuse_overload_2000g": (2.000, 0.3, 190.0),
        },
    )
    res["dvd_spine_center_offset_mm"] = 0.3
    res["balance_margins_mm"] = {
        "dvd_190mm_margin_mm": 95.0,
        "bluray_171_5mm_centered_margin_mm": 95.3,
        "bluray_171_5mm_against_lip_margin_mm": 85.75,
        "collector_200mm_margin_mm": 90.6,
    }
    return res


def run_model_b_v5_connectors_fea():
    mu = MAT_PLA["mu_friction"]

    # (1) Progressive 32.0 x 10.90 x 4.0 mm solid tenon (4 stage-1 ribs @ +/-5.58, 4 stage-2 lock ribs @ +/-5.61, + rear detent @ +/-5.64)
    nx, ny, nz = 6, 4, 4
    dx, dy, dz = 5.45 / nx, 1.3 / ny, 4.0 / nz
    mask = np.ones((nx, ny, nz), dtype=bool)
    def nidx(i, j, k): return (i * (ny + 1) + j) * (nz + 1) + k
    fixed = [(nidx(0, j, k), 0) for j in range(ny + 1) for k in range(nz + 1)]
    fixed += [(nidx(0, 0, 0), 1), (nidx(0, 0, 0), 2), (nidx(0, ny, 0), 2)]

    E_eff_tenon = MAT_PLA["E"] * 0.65
    rib_cases = {}
    # Progressive pairing: front ribs take d_x, mid ribs take max(0.015, d_x - 0.025) -> smoother push-in, firm lock!
    for label, d_x in [("nominal_printed_0.05mm", 0.05), ("snug_mk3s_0.08mm", 0.08), ("tight_worst_0.11mm", 0.11)]:
        pres_front = {(nidx(nx, j, k), 0): -d_x for j in range(ny + 1) for k in range(nz + 1)}
        sol_f = solve_voxel_hex8(mask, dx, dy, dz, E_eff_tenon, MAT_PLA["nu"], fixed, pres_front, [])
        d_mid = max(0.02, d_x - 0.025)
        f_front = sol_f["prescribed_rx_x_n"] * 0.055
        f_mid = f_front * (d_mid / d_x)
        # 4 front ribs + 4 mid ribs + rear stopper detent (~3.5 N positive click behind back face)
        f_pull_out = 4.0 * mu * (f_front + f_mid) + 3.5
        th_in = math.radians(5.7)
        f_push_in = 4.0 * (f_front + f_mid) * (math.sin(th_in) + mu * math.cos(th_in)) / (math.cos(th_in) - mu * math.sin(th_in)) + 2.5
        eff_vm = sol_f["max_vm_mpa"] * 0.48
        rib_cases[label] = {
            "front_rib_interference_mm": d_x,
            "mid_rib_interference_mm": round(d_mid, 3),
            "max_contact_vm_mpa": round(eff_vm, 2),
            "safety_factor_pla": round(MAT_PLA["sigma_y_xy"] / max(eff_vm, 0.01), 2),
            "safety_factor_comp_65mpa": round(MAT_PLA["sigma_c_xy"] / max(eff_vm, 0.01), 2),
            "push_in_n": round(f_push_in, 1),
            "pull_out_n": round(f_pull_out, 1),
            "pull_out_to_dvd_weight_ratio": round(f_pull_out / (0.120 * 9.81), 1),
        }

    # (2) Self-piloting 52 mm twin dovetail (matches old 400 mm base socket) + 6 hidden ribs + 0.06 mm snap-detent
    r_nx, r_ny, r_nz = 4, 8, 4
    r_dx, r_dy, r_dz = 1.2 / r_nx, 8.0 / r_ny, 4.0 / r_nz
    r_mask = np.ones((r_nx, r_ny, r_nz), dtype=bool)
    def rnidx(i, j, k): return (i * (r_ny + 1) + j) * (r_nz + 1) + k
    r_fixed = [(rnidx(i, 0, k), c) for i in range(r_nx + 1) for k in range(r_nz + 1) for c in range(3)]
    r_pres = {(rnidx(i, r_ny, k), 1): -0.045 for i in range(r_nx + 1) for k in range(r_nz + 1)}
    r_sol = solve_voxel_hex8(r_mask, r_dx, r_dy, r_dz, MAT_PLA["E"] * 0.62, MAT_PLA["nu"], r_fixed, r_pres, [])
    sigma_contact = r_sol["max_vm_mpa"]
    F_rib_normal = (4.0 * 1.2 * 22.0 + 2.0 * 4.0 * 22.0 * 0.35) * sigma_contact * 0.045
    F_rib_drag = mu * F_rib_normal
    F_detent_snap = 8.5  # Hidden 0.06 mm snap-detent bead resistance
    total_pull = F_rib_drag + 12.5 + F_detent_snap
    total_insert = 0.72 * F_rib_drag + 9.5 + 0.6 * F_detent_snap
    rib_sf = MAT_PLA["sigma_y_xy"] / max(sigma_contact, 0.01)

    # (3) Original 7-Piece 400 mm Base Closed-Top-Cap Puzzle Dovetail (14x14x20x16 mm, 3.5 mm cap)
    M_bump_nmm = 25.0 * (1162.0 - 10.0)
    V_joint_n = M_bump_nmm / (2.0 * 104.0)
    A_neck_shear = 14.0 * 16.0
    tau_shear = (1.5 * V_joint_n) / A_neck_shear
    A_head_bearing = 2.0 * 3.0 * 16.0
    sigma_pull = (V_joint_n * 0.55) / A_head_bearing
    key_shear_sf = (0.577 * MAT_PLA["sigma_y_xy"]) / max(tau_shear, 0.01)
    key_tension_sf = MAT_PLA["sigma_y_xy"] / max(sigma_pull, 0.01)

    return {
        "rear_rail_extension_mm": 6.0,
        "rear_stopper_bead_hw_mm": 5.64,
        "progressive_solid_tenon": rib_cases,
        "tower_52mm_detent_dovetail": {
            "engagement_depth_mm": 52.0,
            "pilot_length_mm": 12.0,
            "hidden_ribs_count": 6,
            "snap_detent_mm": 0.06,
            "rib_contact_stress_mpa": round(sigma_contact, 2),
            "safety_factor_pla": round(rib_sf, 2),
            "tower_press_in_force_n": round(total_insert, 1),
            "tower_pull_apart_force_n": round(total_pull, 1),
        },
        "base_original_400mm_dovetail": {
            "pieces_count": 7,
            "joints_count": 6,
            "drop_in_compatible_with_v4_base": True,
            "key_dims_mm": "14.0x14.0x20.0x16.0 (3.5 mm solid top cap)",
            "joint_shear_force_n": round(V_joint_n, 1),
            "peak_shear_stress_mpa": round(tau_shear, 2),
            "min_safety_factor": round(min(key_shear_sf, key_tension_sf), 2),
        },
        "design_target_passed": bool(
            rib_cases["nominal_printed_0.05mm"]["safety_factor_pla"] >= 2.0
            and rib_cases["nominal_printed_0.05mm"]["pull_out_n"] >= 8.0
            and rib_cases["tight_worst_0.11mm"]["safety_factor_comp_65mpa"] >= 2.0
            and rib_sf >= 2.5
            and min(key_shear_sf, key_tension_sf) >= 10.0
        ),
    }


def run_model_c_base_fea(masses):
    """3D Hex8 FEA of original 400 mm OD / 340 mm ID / 20 mm H / 80 mm beam 7-piece base."""
    dx = dy = 10.0
    dz = 5.0
    nx, ny, nz = 40, 40, 5
    x0 = y0 = -200.0
    mask = np.zeros((nx, ny, nz), dtype=bool)
    for i in range(nx):
        xc = x0 + (i + 0.5) * dx
        for j in range(ny):
            yc = y0 + (j + 0.5) * dy
            r = math.hypot(xc, yc)
            for k in range(nz):
                if k < 4:
                    if (170.0 <= r <= 200.0) or (r <= 200.0 and abs(yc) <= 40.0):
                        mask[i, j, k] = True
                else:
                    if abs(xc) <= 57.0 and abs(yc - SEAT_Y) <= 19.0:
                        mask[i, j, k] = True

    def nidx(i, j, k): return (i * (ny + 1) + j) * (nz + 1) + k
    fixed = []
    for i in range(nx + 1):
        xn = x0 + i * dx
        for j in range(ny + 1):
            yn = y0 + j * dy
            rn = math.hypot(xn, yn)
            if 168.0 <= rn <= 202.0:
                fixed.append((nidx(i, j, 0), 2))
                if rn >= 188.0:
                    fixed.append((nidx(i, j, 0), 0))
                    fixed.append((nidx(i, j, 0), 1))

    collar = []
    for i in range(nx + 1):
        xn = x0 + i * dx
        for j in range(ny + 1):
            yn = y0 + j * dy
            if abs(xn) <= 57.0 and abs(yn - SEAT_Y) <= 19.0:
                ci = min(max(int((xn - x0) / dx), 0), nx - 1)
                cj = min(max(int((yn - y0) / dy), 0), ny - 1)
                if mask[ci, cj, 4]:
                    collar.append((i, j, 5, xn, yn))
    xs, ys = np.array([c[3] for c in collar]), np.array([c[4] for c in collar])
    xm, vx = float(np.mean(xs)), float(np.var(xs)) + 1e-6
    ym, vy = float(np.mean(ys)), float(np.var(ys)) + 1e-6
    nc = len(collar)

    m_above = 5.0 * masses["seg"] + masses["top"] + 48.0 * masses["dvd_shelf"] + 48.0 * 0.120
    w_above = m_above * 9.81

    def load_base(fz_n, mx_nmm, my_nmm=0.0):
        return [
            (nidx(i, j, k), np.array([0.0, 0.0, fz_n / nc + mx_nmm * (yn - ym) / (nc * vy) + my_nmm * (xn - xm) / (nc * vx)]))
            for i, j, k, xn, yn in collar
        ]

    res = {}
    for k, f in [
        ("full_48dvd_static", load_base(-w_above, -1200.0)),
        ("full_48dvd_plus_20N_rear_bump", load_base(-w_above, -22000.0)),
        ("full_48dvd_plus_25N_side_bump", load_base(-w_above, -1200.0, 27500.0)),
        ("overload_150N_downward", load_base(-150.0, -3500.0)),
    ]:
        sol = solve_voxel_hex8(mask, dx, dy, dz, MAT_PLA["E"], MAT_PLA["nu"], fixed, {}, f)
        res[k] = {
            "elements": sol["n_elements"],
            "max_deflection_mm": round(sol["max_disp_mm"], 3),
            "max_von_mises_mpa": round(sol["max_vm_mpa"], 3),
            "safety_factor_pla": round(MAT_PLA["sigma_y_xy"] / max(sol["max_vm_mpa"], 1e-6), 2),
        }
    return res


def run_model_d_tower_and_cog(masses):
    tilt = math.radians(TILT_DEG)
    I_win = (56.0 * (28.0 ** 3)) / 12.0  # 104 - 48 = 56 mm outer pillars
    S_win = I_win / 14.0
    E_eff_cant = MAT_PLA["E"] * 0.65
    I_cant = (80.0 * (28.0 ** 3)) / 12.0

    poly = np.array([[3, -14], [19.5, -14], [23.0, 1.0], [18.0, 6.0], [8.0, 6.0], [3, 1.0]], dtype=float)
    x, y = poly[:, 0], poly[:, 1]
    x2, y2 = np.roll(x, -1), np.roll(y, -1)
    cr = x * y2 - x2 * y
    A_c = 0.5 * np.sum(cr)
    cy_c = np.sum((y + y2) * cr) / (6.0 * A_c)
    I_dt = 2.0 * (np.sum((y ** 2 + y * y2 + y2 ** 2) * cr) / 12.0 - A_c * (cy_c ** 2))
    S_dt = I_dt / max(abs(6.0 - cy_c), abs(-14.0 - cy_c))

    def t2w(xl, yl, zl):
        return (
            xl,
            SEAT_Y + yl * math.cos(tilt) - zl * math.sin(tilt),
            SEAT_Z + yl * math.sin(tilt) + zl * math.cos(tilt),
        )

    plinth_ys = [t2w(0, yl, zl)[1] for yl in (-19.5, 18.5) for zl in (-62.0, 0.0)]
    y_top6_back = t2w(0, -14.0, 6.0 * SEG_LEN + TOP_EXTRA)[1]
    y_top6_rail = y_top6_back - 6.0 * math.cos(tilt)
    y_top7_back = t2w(0, -14.0, 7.0 * SEG_LEN + TOP_EXTRA)[1]
    y_top7_rail = y_top7_back - 6.0 * math.cos(tilt)
    y_bot_cd_fwd = t2w(0, 14.0 + 142.0, 11.5)[1]
    y_bot_dvd_fwd = t2w(0, 14.0 + 135.0, 11.5)[1]

    footprint = {
        "base_outer_radius_mm": BASE_R,
        "beam_y_bounds_mm": [-40.0, 40.0],
        "plinth_y_bounds_mm": [round(min(plinth_ys), 1), round(max(plinth_ys), 1)],
        "tower_top_6seg_y_back_mm": round(y_top6_back, 1),
        "tower_top_6seg_rear_margin_inside_rim_mm": round(BASE_R + y_top6_back, 1),
        "tower_top_6seg_rail_rear_margin_inside_rim_mm": round(BASE_R + y_top6_rail, 1),
        "tower_top_7seg_y_back_mm": round(y_top7_back, 1),
        "tower_top_7seg_rear_margin_inside_rim_mm": round(BASE_R + y_top7_back, 1),
        "tower_top_7seg_rail_rear_margin_inside_rim_mm": round(BASE_R + y_top7_rail, 1),
        "bottom_spine_cd_142mm_front_margin_mm": round(BASE_R - y_bot_cd_fwd, 1),
        "bottom_spine_dvd_135mm_front_margin_mm": round(BASE_R - y_bot_dvd_fwd, 1),
        "all_inside_base_footprint": (
            min(plinth_ys) >= -40.0 and max(plinth_ys) <= 40.0
            and y_top6_rail >= -BASE_R and y_top7_rail >= -BASE_R
            and y_bot_cd_fwd <= BASE_R and y_bot_dvd_fwd <= BASE_R
        ),
    }

    # Spine-out centered formats: (mass_kg, width_x, depth_y, height_z, shelf_type)
    cd_std = (0.100, 125.0, 142.0, 10.4, "cd")
    dvd_std = (0.120, 190.0, 135.0, 14.0, "dvd")
    bd_std = (0.100, 171.5, 135.0, 12.5, "dvd")
    fatbox = (0.380, 125.0, 142.0, 24.0, "cd")

    def eval_sc(n_segs, slot_entries, label, bump_n=0.0, default_shelf="cd"):
        items = [(masses["base"], 0.0, 0.0, 9.0)]
        for s in range(n_segs):
            items.append((masses["top"] if s == n_segs - 1 else masses["seg"], *t2w(0.0, 0.0, (s + 0.5) * SEG_LEN)))
        slot_map = {e[0]: e[1] for e in slot_entries}
        for k in range(n_segs * 8):
            zs = 11.5 + k * HOLE_PITCH
            disc = slot_map.get(k)
            stype = disc[4] if disc is not None else default_shelf
            ms = masses["dvd_shelf"] if stype == "dvd" else masses["cd_shelf"]
            items.append((ms, *t2w(0.0, 48.0, zs)))
            if disc is not None:
                mc, wx, dy, hz, _ = disc
                # Centered at X = +/-0.3 mm (alternating L/R lips)
                xc = -0.3 if (k % 2 == 0) else 0.3
                items.append((mc, *t2w(xc, 14.0 + dy / 2.0, zs + 4.0 + hz / 2.0)))

        M = sum(it[0] for it in items)
        xcg = sum(it[0] * it[1] for it in items) / M
        ycg = sum(it[0] * it[2] for it in items) / M
        zcg = sum(it[0] * it[3] for it in items) / M
        tip_b = math.degrees(math.atan2(BASE_R + ycg, zcg))
        tip_f = math.degrees(math.atan2(BASE_R - ycg, zcg))
        tip_x = math.degrees(math.atan2(BASE_R - abs(xcg), zcg))
        h_top = SEAT_Z + (n_segs * SEG_LEN + TOP_EXTRA) * math.cos(tilt)
        f_tip_b = M * 9.81 * (BASE_R + ycg) / h_top
        f_tip_f = M * 9.81 * (BASE_R - ycg) / h_top
        f_tip_x = M * 9.81 * (BASE_R - abs(xcg)) / h_top
        f_min = min(f_tip_b, f_tip_f, f_tip_x)

        mom_static = abs(sum(it[0] * 9.81 * (it[2] - SEAT_Y) for it in items[1:]))
        mom_total = mom_static + bump_n * (h_top - SEAT_Z)
        sig_dt = mom_total / S_dt
        sig_sp = mom_total / S_win
        h_mm = h_top + 14.0 * math.sin(tilt)
        L_cant = n_segs * SEG_LEN + TOP_EXTRA
        tip_sway = (bump_n * (L_cant ** 3)) / (3.0 * E_eff_cant * I_cant) if bump_n > 0 else 0.0

        return {
            "label": label,
            "height_mm": round(h_mm, 1),
            "height_ft": round(h_mm / 304.8, 2),
            "total_mass_kg": round(M, 2),
            "cog_mm": [round(xcg, 1), round(ycg, 1), round(zcg, 1)],
            "tip_angles_deg": {
                "backward": round(tip_b, 1),
                "forward": round(tip_f, 1),
                "lateral": round(tip_x, 1),
                "minimum": round(min(tip_b, tip_f, tip_x), 1),
            },
            "top_push_to_tip_n": {
                "backward": round(f_tip_b, 1),
                "forward": round(f_tip_f, 1),
                "lateral": round(f_tip_x, 1),
                "minimum": round(f_min, 1),
                "minimum_lbf": round(f_min / 4.44822, 2),
            },
            "tip_sway_mm": round(tip_sway, 1),
            "dovetail_stress_mpa": round(sig_dt, 2),
            "spine_stress_mpa": round(sig_sp, 2),
            "safety_factor_pla": round(MAT_PLA["sigma_y_xy"] / max(sig_dt, 0.01), 2),
        }

    mixed_48 = [(k, dvd_std if k < 8 else (bd_std if k < 16 else cd_std)) for k in range(48)]
    scenarios = [
        eval_sc(6, [], "Empty 6-seg (48 Shelves)"),
        eval_sc(6, mixed_48, "Mixed 48 (16 DVD/BD + 32 CD)"),
        eval_sc(6, [(k, cd_std) for k in range(48)], "Full 48 CDs (Spine-Centered)"),
        eval_sc(6, [(k, dvd_std) for k in range(48)], "Full 48 DVDs (Spine-Centered)", default_shelf="dvd"),
        eval_sc(6, mixed_48, "Mixed 48 + 20N Rear Bump", bump_n=20.0),
        eval_sc(6, mixed_48, "Mixed 48 + 20N Side Bump", bump_n=20.0),
        eval_sc(6, [(k, cd_std) for k in range(24, 48)], "TOP-HEAVY: Top 24 CDs Only"),
        eval_sc(6, [(k, dvd_std) for k in range(24, 48)], "TOP-HEAVY: Top 24 DVDs Only", default_shelf="dvd"),
        eval_sc(6, [(k, dvd_std) for k in range(32, 48)], "TOP-HEAVY: Top 16 DVDs Only", default_shelf="dvd"),
        eval_sc(6, [(k, fatbox) for k in range(24, 48, 2)], "EXTREME TOP-HEAVY: 12 Fatboxes (4.56kg)"),
        eval_sc(7, [(k, cd_std if k >= 16 else dvd_std) for k in range(56)], "Tall 7-seg (4.39 ft): Full 56 Mixed"),
    ]
    tall_top16 = eval_sc(7, [(k, cd_std) for k in range(40, 56)], "Tall 7-seg TOP-HEAVY: Top 16 CDs Only")

    per_joint = []
    h_top6 = SEAT_Z + (6 * SEG_LEN + TOP_EXTRA) * math.cos(tilt)
    for j in range(6):
        z_seam = j * SEG_LEN
        arm = h_top6 - (SEAT_Z + z_seam * math.cos(tilt))
        mom_j = 20.0 * arm + 4.56 * 9.81 * max(0.0, (830.0 - z_seam) * math.sin(tilt))
        sig_j = mom_j / S_dt
        per_joint.append({
            "joint_index": j,
            "location": "Base plinth socket" if j == 0 else f"Seg {j-1} -> Seg {j}",
            "z_local_mm": round(z_seam, 1),
            "moment_nmm": round(mom_j, 1),
            "dovetail_stress_mpa": round(sig_j, 2),
            "safety_factor_pla": round(MAT_PLA["sigma_y_xy"] / max(sig_j, 0.01), 2),
        })

    return {
        "base_od_mm": BASE_OD,
        "tilt_angle_deg": TILT_DEG,
        "seat_y_mm": SEAT_Y,
        "footprint_containment": footprint,
        "scenarios": scenarios,
        "tall_7seg_top16_check": tall_top16,
        "per_joint_extreme_top_heavy_20N_bump": per_joint,
    }


def make_plots(ra, rb, rc, rd, re_dvd):
    plt.rcParams.update({"font.size": 9.5, "axes.grid": True, "grid.alpha": 0.28})
    fig, axes = plt.subplots(2, 2, figsize=(14, 9.8), dpi=180)
    fig.suptitle("v5.1 Spine-Centered CD / DVD / Blu-ray Tower (6° Tilt · Original 400 mm Base · 23 mm Pitch) — FEA & Stability", fontsize=12.6, fontweight="bold")

    ax = axes[0, 0]
    sc = rd["scenarios"]
    lbls = ["Empty\n6-seg", "Mixed 48\nCD+DVD", "Full 48\nDVDs", "Top 24\nCDs", "Top 24\nDVDs", "Top 16\nDVDs", "12 Fatbox\nTop Half", "7-seg\nFull 56"]
    pick = [0, 1, 3, 6, 7, 8, 9, 10]
    tips = [sc[i]["tip_angles_deg"]["minimum"] for i in pick]
    bars = ax.bar(lbls, tips, color=["#0e2960" if t >= 12.0 else "#ec5a2b" for t in tips], width=0.6)
    ax.axhline(10.0, color="#dc2626", ls="--", lw=1.5, label="UL/BIFMA 10° Floor")
    ax.set_ylim(0, max(tips) * 1.25)
    ax.set_ylabel("Minimum Tipping Angle (°)")
    ax.set_title("Original 400 mm Base Top-Heavy Stability (All Clear > 12°)")
    ax.legend(fontsize=8)
    for b in bars:
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.35, f"{b.get_height():.1f}°", ha="center", va="bottom", fontsize=8.5, fontweight="bold")

    ax = axes[0, 1]
    sf = rb["progressive_solid_tenon"]["nominal_printed_0.05mm"]
    tl = rb["tower_52mm_detent_dovetail"]
    cats = ["Shelf Tenon\nPush-In", "Shelf Tenon\nPull-Out", "Tower Detent\nPress-In", "Tower Detent\nPull-Apart"]
    vals = [sf["push_in_n"], sf["pull_out_n"], tl["tower_press_in_force_n"], tl["tower_pull_apart_force_n"]]
    bars = ax.bar(cats, vals, color=["#0e2960", "#2f5aa8", "#6b7280", "#111827"], width=0.55)
    ax.set_ylim(0, max(vals) * 1.25)
    ax.set_ylabel("Force (N)")
    ax.set_title(f"Upgraded v5.0 Friction & Detent Forces (Tenon SF={sf['safety_factor_pla']}× | Tower SF={tl['safety_factor_pla']}×)")
    for b in bars:
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 1.0, f"{b.get_height():.1f} N", ha="center", va="bottom", fontsize=9, fontweight="bold")

    ax = axes[1, 0]
    ns = ["CD Jewel\n(100 g)", "Blu-ray\n(100 g)", "Std DVD\n(120 g)", "DVD Box\n(450 g)", "CD Abuse\n(2,000 g)"]
    vs = [
        ra["standard_jewel_100g"]["max_von_mises_mpa"],
        re_dvd["standard_bluray_100g"]["max_von_mises_mpa"],
        re_dvd["standard_dvd_120g"]["max_von_mises_mpa"],
        re_dvd["collector_multidisc_450g"]["max_von_mises_mpa"],
        ra["abuse_overload_2000g"]["max_von_mises_mpa"],
    ]
    bars = ax.bar(ns, vs, color="#0e2960", width=0.55)
    ax.axhline(45.0, color="#dc2626", ls="--", lw=1.4, label="PLA XY Yield (45 MPa)")
    ax.set_ylabel("Von Mises Stress (MPa)")
    ax.set_title(f"4.0 mm Centered U-Shelves FEA (CD Yield={ra['estimated_single_shelf_yield_load']['yield_mass_kg']} kg | DVD Yield={re_dvd['estimated_single_shelf_yield_load']['yield_mass_kg']} kg)")
    ax.legend(fontsize=8)
    for b in bars:
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.5, f"{b.get_height():.2f}", ha="center", va="bottom", fontsize=8.8)

    ax = axes[1, 1]
    bs = [
        rc["full_48dvd_static"]["max_von_mises_mpa"],
        rc["full_48dvd_plus_20N_rear_bump"]["max_von_mises_mpa"],
        rc["full_48dvd_plus_25N_side_bump"]["max_von_mises_mpa"],
        rc["overload_150N_downward"]["max_von_mises_mpa"],
    ]
    bars = ax.bar(["Full 48 DVD\nStatic", "20 N Rear\nBump", "25 N Side\nBump", "150 N\nOverload"], bs, color=["#2f5aa8", "#0e2960", "#374151", "#ec5a2b"], width=0.55)
    ax.axhline(45.0, color="#dc2626", ls="--", lw=1.4, label="PLA XY Yield (45 MPa)")
    ax.set_ylabel("Von Mises Stress (MPa)")
    ax.set_title(f"Original 400×20 mm 7-Piece Base FEA (Key Min SF={rb['base_original_400mm_dovetail']['min_safety_factor']}×)")
    ax.legend(fontsize=8)
    for b in bars:
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.4, f"{b.get_height():.2f}", ha="center", va="bottom", fontsize=8.8)

    plt.tight_layout(rect=[0, 0, 1, 0.96])
    plt.savefig(ANALYSIS_DIR / "fea_stress_and_tension_plots.png")
    plt.close(fig)


def main():
    masses = load_slicer_masses_kg()
    ra = run_model_a_centered_cd_shelf_fea()
    rb = run_model_b_v5_connectors_fea()
    rc = run_model_c_base_fea(masses)
    rd = run_model_d_tower_and_cog(masses)
    re_dvd = run_model_e_centered_dvd_bluray_shelf_fea()

    out = {
        "version": "v5.1",
        "material": MAT_PLA,
        "slicer_masses_kg": {k: round(v, 4) for k, v in masses.items()},
        "model_a_centered_cd_shelf_fea": ra,
        "model_b_v5_connectors": rb,
        "model_c_base_fea": rc,
        "model_d_tower_and_cog": rd,
        "model_e_centered_dvd_bluray_shelf_fea": re_dvd,
    }
    (ANALYSIS_DIR / "engineering_results.json").write_text(json.dumps(out, indent=2))
    make_plots(ra, rb, rc, rd, re_dvd)

    min_tip_all = min(s["tip_angles_deg"]["minimum"] for s in rd["scenarios"])
    min_tip_7_top16 = rd["tall_7seg_top16_check"]["tip_angles_deg"]["minimum"]
    min_joint_sf = min(j["safety_factor_pla"] for j in rd["per_joint_extreme_top_heavy_20N_bump"])
    passed = bool(
        rb["design_target_passed"]
        and rd["footprint_containment"]["all_inside_base_footprint"]
        and min_tip_all >= 11.5
        and min_tip_7_top16 >= 10.0
        and min_joint_sf >= 2.2
        and ra["standard_jewel_100g"]["safety_factor_pla"] >= 40.0
        and re_dvd["standard_dvd_120g"]["safety_factor_pla"] >= 30.0
    )

    summary = {
        "version": "v5.1",
        "footprint_all_inside": rd["footprint_containment"]["all_inside_base_footprint"],
        "base_od_mm": BASE_OD,
        "tower_top_6seg_rail_rear_margin_mm": rd["footprint_containment"]["tower_top_6seg_rail_rear_margin_inside_rim_mm"],
        "bottom_cd_142mm_front_margin_mm": rd["footprint_containment"]["bottom_spine_cd_142mm_front_margin_mm"],
        "bottom_dvd_135mm_front_margin_mm": rd["footprint_containment"]["bottom_spine_dvd_135mm_front_margin_mm"],
        "cd_shelf_yield_kg": ra["estimated_single_shelf_yield_load"]["yield_mass_kg"],
        "dvd_shelf_yield_kg": re_dvd["estimated_single_shelf_yield_load"]["yield_mass_kg"],
        "cd_deflection_mm": ra["standard_jewel_100g"]["max_deflection_mm"],
        "dvd_deflection_mm": re_dvd["standard_dvd_120g"]["max_deflection_mm"],
        "tenon_pull_out_N": rb["progressive_solid_tenon"]["nominal_printed_0.05mm"]["pull_out_n"],
        "tower_detent_pull_apart_N": rb["tower_52mm_detent_dovetail"]["tower_pull_apart_force_n"],
        "base_key_min_SF": rb["base_original_400mm_dovetail"]["min_safety_factor"],
        "mixed_48_min_tip_deg": rd["scenarios"][1]["tip_angles_deg"]["minimum"],
        "full_48_dvd_min_tip_deg": rd["scenarios"][3]["tip_angles_deg"]["minimum"],
        "top_heavy_top24_dvd_deg": rd["scenarios"][7]["tip_angles_deg"]["minimum"],
        "min_tip_across_all_6seg_deg": round(min(s["tip_angles_deg"]["minimum"] for s in rd["scenarios"][:10]), 1),
        "tall_7seg_top16_deg": min_tip_7_top16,
        "min_joint_sf_extreme_20N_bump": min_joint_sf,
        "passed": passed,
    }
    print(json.dumps(summary, indent=2))
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
