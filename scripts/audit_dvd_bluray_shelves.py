#!/usr/bin/env python3
"""
v5.1 Spine-Centered DVD / Blu-ray U-Shelf Full 1-Pitch & 2-Pitch Mechanical Audit.
Verifies on the v5.1 23.0 mm-pitch (19.0 mm clear) tower:
  1. Single-slot (1-pitch = 19.0 mm clear) zero collisions seated & +150 mm pull-out:
       - Standard DVD spine-out (190.0 x 135.0 x 14.0 mm) -> centered at X = +/-0.3 mm!
       - US Blu-ray / 4K UHD spine-out (171.5 x 135.0 x 12.5 mm)
       - Standard Blu-ray SteelBook (171.4 x 136 x 15 mm)
       - EU Blu-ray spine-out (171.5 x 135.0 x 14.0 mm)
       - Steelbook / Slipcover DVD (191.0 x 136.0 x 15.5 mm)
  2. Multi-disc 2-pitch (42.0 mm clear) box set (200.0 x 140.0 x 36.0 mm)
  3. Zero shoulder-to-tower overlap & exact 6.0 mm rear rail protrusion.
Saves analysis/dvd_bluray_audit.json and prototype/bluray/fit.json.
"""
import json
import math
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
STL_DIR = ROOT / "stl"
ANALYSIS_DIR = ROOT / "analysis"
ANALYSIS_DIR.mkdir(parents=True, exist_ok=True)

HOLE_PITCH = 23.0
HOLES_PER_SEG = 8
TOWER_DEPTH = 28.0
TENON_LEN = 52.0
TOWER_WIDTH = 104.0
HOLE_H_CUT = 4.28
SHELF_THICKNESS = 4.0
BD_DIR = ROOT / "prototype" / "bluray"
LIP_HEIGHT = 6.0

M_EXPORT_TOWER = (
    Matrix.Translation((TENON_LEN, TOWER_WIDTH / 2.0, TOWER_DEPTH / 2.0))
    @ Euler((0.0, 0.0, math.radians(90.0)), "XYZ").to_matrix().to_4x4()
    @ Euler((math.radians(90.0), 0.0, 0.0), "XYZ").to_matrix().to_4x4()
)
M_PRINT_TO_LOCAL_TOWER = M_EXPORT_TOWER.inverted()


def import_stl(path: Path, name: str):
    bpy.ops.wm.stl_import(filepath=str(path))
    obj = bpy.context.active_object
    obj.name = name
    return obj


def dup(src, name: str):
    o = src.copy()
    o.data = src.data.copy()
    o.name = name
    bpy.context.collection.objects.link(o)
    return o


def make_box(name: str, dims, m_world: Matrix):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(dims), verts=bm.verts)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.matrix_world = m_world
    return obj


def bvh_from_matrix(obj, m_world: Matrix, shrink_eps: float = 0.0) -> BVHTree:
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    if shrink_eps > 0.0:
        center = sum((v.co for v in bm.verts), Vector((0, 0, 0))) / max(len(bm.verts), 1)
        xs = [v.co.x for v in bm.verts]; ys = [v.co.y for v in bm.verts]; zs = [v.co.z for v in bm.verts]
        hx = max((max(xs) - min(xs)) / 2.0, 1.0)
        hy = max((max(ys) - min(ys)) / 2.0, 1.0)
        hz = max((max(zs) - min(zs)) / 2.0, 1.0)
        sx, sy, sz = (hx - shrink_eps) / hx, (hy - shrink_eps) / hy, (hz - shrink_eps) / hz
        for v in bm.verts:
            d = v.co - center
            v.co = center + Vector((d.x * sx, d.y * sy, d.z * sz))
    bm.transform(m_world)
    bm.normal_update()
    tree = BVHTree.FromBMesh(bm)
    bm.free()
    return tree


def audit(bluray=False):
    half_span = 86.0 if bluray else 95.3
    bpy.ops.wm.read_factory_settings(use_empty=True)

    tower = import_stl(STL_DIR / "tower_segment.stl", "Tower_Seg")
    tower.matrix_world = M_PRINT_TO_LOCAL_TOWER

    proto_l = import_stl(BD_DIR / "bd_L.stl" if bluray else STL_DIR / "u_shelf_dvd_left_lip.stl", "DVD_L_Proto")
    proto_r = import_stl(BD_DIR / "bd_R.stl" if bluray else STL_DIR / "u_shelf_dvd_right_lip.stl", "DVD_R_Proto")

    # Fill ALL 8 consecutive single-pitch slots (k = 0..7) on the 23.0 mm universal tower!
    dvd_shelves = []
    for k in range(HOLES_PER_SEG):
        lip_left = (k % 2 == 0)
        z_s = HOLE_PITCH / 2.0 - HOLE_H_CUT / 2.0 + k * HOLE_PITCH
        m_s = Matrix.Translation((0.0, TOWER_DEPTH / 2.0, z_s))
        o = dup(proto_l if lip_left else proto_r, f"DVD_Shelf_k{k:02d}")
        o.matrix_world = m_s
        dvd_shelves.append((k, lip_left, o, m_s))

    bpy.data.objects.remove(proto_l, do_unlink=True)
    bpy.data.objects.remove(proto_r, do_unlink=True)
    bpy.context.view_layer.update()

    tower_tree = bvh_from_matrix(tower, tower.matrix_world, 0.0)
    shoulder_overlaps = []
    rear_protrusions = []
    for k, lip_left, o, m_s in dvd_shelves:
        world_ys = [(m_s @ v.co).y for v in o.data.vertices]
        rear_protrusions.append(round(-TOWER_DEPTH / 2.0 - min(world_ys), 2))
        for x0, x1 in ((0.3-half_span, -35.1), (35.1, half_span-0.3)):
            m_sh = m_s @ Matrix.Translation(((x0 + x1) / 2.0, 7.55, SHELF_THICKNESS / 2.0))
            sh_box = make_box(f"ShoulderCheck_{k}_{x0}", (x1 - x0, 14.8, SHELF_THICKNESS - 0.2), m_sh)
            if bvh_from_matrix(sh_box, m_sh, 0.0).overlap(tower_tree):
                shoulder_overlaps.append(k)
            bpy.data.objects.remove(sh_box, do_unlink=True)

    dvd_trees = [(o.name, bvh_from_matrix(o, o.matrix_world, 0.0)) for _, _, o, _ in dvd_shelves]
    rack_trees_1p = [("Tower_Seg", tower_tree)] + dvd_trees

    formats_1pitch = [
        ("standard_bluray_steelbook", (171.4, 136.0, 15.0), bluray),
        ("us_bluray_4k", (171.5, 135.0, 12.5), bluray),
        ("eu_bluray", (171.5, 135.0, 14.0), bluray),
    ]
    if not bluray:
        formats_1pitch.extend([
            ("standard_dvd", (190.0, 135.0, 14.0), True),
            ("steelbook_slipcover_dvd", (191.0, 136.0, 15.5), True),
        ])

    format_results = {}
    all_cases_passed = True
    for fname, (w, d, h), against_lip in formats_1pitch:
        seated_cols, swept_cols, case_objs, case_trees = [], [], [], []
        offsets = []
        for idx, (k, lip_left, o, m_s) in enumerate(dvd_shelves):
            if against_lip:
                xc = (-half_span + w / 2.0 + 0.05) if lip_left else (half_span - w / 2.0 - 0.05)
            else:
                xc = 0.0  # Centered on X = 0 across the 20 mm arms
            offsets.append(round(abs(xc), 3))
            yc = d / 2.0 + 0.05
            zc = SHELF_THICKNESS + h / 2.0 + 0.05
            m_case = m_s @ Matrix.Translation((xc, yc, zc))
            cobj = make_box(f"{fname}_k{k:02d}", (w, d, h), m_case)
            ct = bvh_from_matrix(cobj, m_case, shrink_eps=0.10)
            case_objs.append((k, cobj, m_s, xc, yc, zc))
            case_trees.append((cobj.name, ct))

        for i, (cn, ct) in enumerate(case_trees):
            for rn, rt in rack_trees_1p:
                if ct.overlap(rt):
                    seated_cols.append((cn, rn))
            for j in range(i + 1, len(case_trees)):
                if ct.overlap(case_trees[j][1]):
                    seated_cols.append((cn, case_trees[j][0]))

        for idx, (k, cobj, m_s, xc, yc, zc) in enumerate(case_objs):
            for dy in (25.0, 55.0, 90.0, 120.0, 150.0):
                m_sw = m_s @ Matrix.Translation((xc, yc + dy, zc))
                st = bvh_from_matrix(cobj, m_sw, shrink_eps=0.10)
                for rn, rt in rack_trees_1p:
                    if st.overlap(rt):
                        swept_cols.append((cobj.name, dy, rn))
                for n_idx in (idx - 1, idx + 1):
                    if 0 <= n_idx < len(case_trees) and st.overlap(case_trees[n_idx][1]):
                        swept_cols.append((cobj.name, dy, case_trees[n_idx][0]))

        for _, cobj, *_ in case_objs:
            bpy.data.objects.remove(cobj, do_unlink=True)

        # Nominal contact width on the less-covered 20 mm rail, before rounding.
        overlap = min(20, w/2 - max(offsets) - (half_span-20))
        passed = not seated_cols and not swept_cols and overlap > 0
        if not passed:
            all_cases_passed = False
        format_results[fname] = {
            "pitch_slots": 1,
            "placement": "against lip" if against_lip else "centered",
            "min_arm_overlap_mm": round(overlap, 2),
            "dims_mm": [w, d, h],
            "headroom_mm": round((HOLE_PITCH - SHELF_THICKNESS) - h, 2),
            "max_centerline_offset_mm": max(offsets),
            "seated_collisions": seated_cols,
            "swept_pullout_collisions": swept_cols,
            "passed": passed,
        }

    if not bluray:
        result = check_box_set(dvd_shelves, tower_tree, half_span)
        format_results["collector_box_set_2pitch"] = result
        all_cases_passed &= result["passed"]

    rear_ok = all(abs(p - 6.0) < 0.05 for p in rear_protrusions)
    report = {
        "rack_version": "v5.1",
        "shelf_dims_mm": [2*half_span+2.6, 155.0, 10.0],
        "single_slot_clear_height_mm": round(HOLE_PITCH - SHELF_THICKNESS, 2),
        "shoulder_tower_overlaps": shoulder_overlaps,
        "rear_rail_protrusion_mm": rear_protrusions,
        "rear_protrusion_exact_6mm": rear_ok,
        "formats": format_results,
        "all_passed": (len(shoulder_overlaps) == 0 and rear_ok and all_cases_passed),
    }
    path = BD_DIR / "fit.json" if bluray else ANALYSIS_DIR / "dvd_bluray_audit.json"
    path.write_text(json.dumps(report, indent=2))
    print("DVD_BLURAY_V5_AUDIT:", json.dumps(report, indent=2))
    if not report["all_passed"]:
        raise SystemExit(1)


def check_box_set(dvd_shelves, tower_tree, half_span):
    # 2-pitch check (k = 0, 2, 4, 6) for thick 36 mm multi-disc collector box set
    even_shelves = [(k, ll, o, ms) for (k, ll, o, ms) in dvd_shelves if k % 2 == 0]
    rack_trees_2p = [("Tower_Seg", tower_tree)] + [(o.name, bvh_from_matrix(o, o.matrix_world, 0.0)) for _, _, o, _ in even_shelves]
    w, d, h = (200.0, 140.0, 36.0)
    sc2, sw2, co2, ct2 = [], [], [], []
    for k, ll, o, m_s in even_shelves:
        xc = (-half_span + w / 2.0 + 0.05) if ll else (half_span - w / 2.0 - 0.05)
        yc, zc = d / 2.0 + 0.05, SHELF_THICKNESS + h / 2.0 + 0.05
        mc = m_s @ Matrix.Translation((xc, yc, zc))
        cobj = make_box(f"boxset_k{k}", (w, d, h), mc)
        co2.append((k, cobj, m_s, xc, yc, zc))
        ct2.append((cobj.name, bvh_from_matrix(cobj, mc, shrink_eps=0.10)))
    for i, (cn, ct) in enumerate(ct2):
        for rn, rt in rack_trees_2p:
            if ct.overlap(rt):
                sc2.append((cn, rn))
        for j in range(i + 1, len(ct2)):
            if ct.overlap(ct2[j][1]):
                sc2.append((cn, ct2[j][0]))
    for idx, (k, cobj, m_s, xc, yc, zc) in enumerate(co2):
        for dy in (30.0, 90.0, 150.0):
            st = bvh_from_matrix(cobj, m_s @ Matrix.Translation((xc, yc + dy, zc)), shrink_eps=0.10)
            for rn, rt in rack_trees_2p:
                if st.overlap(rt):
                    sw2.append((cobj.name, dy, rn))
    for _, cobj, *_ in co2:
        bpy.data.objects.remove(cobj, do_unlink=True)
    p2 = (len(sc2) == 0 and len(sw2) == 0)
    return {
        "pitch_slots": 2,
        "dims_mm": [w, d, h],
        "headroom_mm": round((2.0 * HOLE_PITCH - SHELF_THICKNESS) - h, 2),
        "seated_collisions": sc2,
        "swept_pullout_collisions": sw2,
        "passed": p2,
    }

if __name__ == "__main__":
    audit()
    audit(bluray=True)
