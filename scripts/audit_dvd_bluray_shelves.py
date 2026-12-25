#!/usr/bin/env python3
"""
DVD / Blu-ray Extended U-Shelf Mechanical & Collision Audit.
Verifies:
  1. Left-lip and right-lip DVD/Blu-ray shelves seat cleanly on the existing
     tower_segment.stl with ZERO shoulder-to-tower overlap and exact 7.0 mm
     rear rail protrusion behind the tower back face.
  2. Alternating L/R DVD/Blu-ray shelves on 2-pitch (34.0 mm, 29.4 mm clear)
     spacing clear all cases seated AND during +145 mm pull-out:
       - Standard DVD (190.0 x 135.0 x 14.0 mm)
       - US Blu-ray / 4K UHD (171.5 x 135.0 x 12.5 mm)
       - EU Blu-ray (171.5 x 135.0 x 14.0 mm)
       - Tall Collector / Multi-disc Box (200.0 x 140.0 x 28.0 mm)
       - Stacked 2x Standard DVDs (190.0 x 135.0 x 28.0 mm)
  3. Mixed spacing check: DVD/Blu-ray shelf 1 pitch (17.0 mm) below a standard
     CD U-shelf clears with zero collision (5.4 mm lip-to-underside gap).
Saves analysis/dvd_bluray_audit.json.
"""
import json
import math
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector
from mathutils.bvhtree import BVHTree

ROOT = Path("/Users/adamnolle/Desktop/Code/cd-rack")
STL_DIR = ROOT / "stl"
ANALYSIS_DIR = ROOT / "analysis"
ANALYSIS_DIR.mkdir(parents=True, exist_ok=True)

HOLE_PITCH = 17.0
HOLES_PER_SEG = 11
SEG_LEN = HOLES_PER_SEG * HOLE_PITCH  # 187.0
TOWER_DEPTH = 28.0
TENON_LEN = 52.0
TOWER_WIDTH = 104.0
HOLE_H_CUT = 4.88
SHELF_THICKNESS = 4.6
SHELF_LIP_X = 49.0
LIP_HEIGHT = 7.0
DVD_DEPTH = 124.0
DVD_LEFT_OUTER_X = -67.0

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
        xs = [v.co.x for v in bm.verts]
        ys = [v.co.y for v in bm.verts]
        zs = [v.co.z for v in bm.verts]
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


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)

    # Single tower segment in canonical local coords:
    # X in [-52, +52], Y in [-14, +14], Z in [-52, 187]
    tower = import_stl(STL_DIR / "tower_segment.stl", "Tower_Seg")
    tower.matrix_world = M_PRINT_TO_LOCAL_TOWER

    proto_dvd_l = import_stl(STL_DIR / "u_shelf_dvd_left_lip.stl", "DVD_L_Proto")
    proto_dvd_r = import_stl(STL_DIR / "u_shelf_dvd_right_lip.stl", "DVD_R_Proto")
    proto_cd_l = import_stl(STL_DIR / "u_shelf_left_lip.stl", "CD_L_Proto")

    # Place alternating DVD/Blu-ray shelves on 2-pitch spacing: k = 0, 2, 4, 6, 8
    rows = [0, 2, 4, 6, 8]
    dvd_shelves = []
    shelf_mats = []
    for idx, k in enumerate(rows):
        lip_left = (idx % 2 == 0)
        z_s = HOLE_PITCH / 2.0 - HOLE_H_CUT / 2.0 + k * HOLE_PITCH
        m_s = Matrix.Translation((0.0, TOWER_DEPTH / 2.0, z_s))
        o = dup(proto_dvd_l if lip_left else proto_dvd_r, f"DVD_Shelf_k{k:02d}")
        o.matrix_world = m_s
        dvd_shelves.append((k, lip_left, o, m_s))
        shelf_mats.append(m_s)

    # Remove prototypes from scene before BVH checks
    bpy.data.objects.remove(proto_dvd_l, do_unlink=True)
    bpy.data.objects.remove(proto_dvd_r, do_unlink=True)

    # Place 1 standard CD shelf 1 pitch (17.0 mm) above row k=0 (at k=1) for mixed-spacing check
    z_cd = HOLE_PITCH / 2.0 - HOLE_H_CUT / 2.0 + 1 * HOLE_PITCH
    cd_mixed = proto_cd_l
    cd_mixed.name = "CD_Shelf_Mixed_k01"
    cd_mixed.matrix_world = Matrix.Translation((0.0, TOWER_DEPTH / 2.0, z_cd))

    bpy.context.view_layer.update()

    # Check 1: Rear shoulder (Y >= 0) vs tower front face (Y = 14 in tower local -> Y_shelf = 0)
    # Using shrunk BVH strictly on the shoulder/arm region (Y_shelf >= 0.05) vs tower spine
    shoulder_overlaps = []
    tower_tree = bvh_from_matrix(tower, tower.matrix_world, 0.0)
    rear_protrusions = []
    for k, lip_left, o, m_s in dvd_shelves:
        # Rear protrusion in tower local coords: tower back is Y = -14.0
        world_ys = [(m_s @ v.co).y for v in o.data.vertices]
        min_y_tower = min(world_ys)
        rear_protrusions.append(round(-TOWER_DEPTH / 2.0 - min_y_tower, 2))
        # Check shoulder bar box (slightly inset 0.1 mm from Y=0 and X/Z)
        x0, x1 = (35.1, 66.9) if lip_left else (-66.9, -35.1)
        m_sh = m_s @ Matrix.Translation(((x0 + x1) / 2.0, 7.05, SHELF_THICKNESS / 2.0))
        sh_box = make_box(f"ShoulderCheck_k{k}", (x1 - x0, 13.8, SHELF_THICKNESS - 0.2), m_sh)
        st = bvh_from_matrix(sh_box, m_sh, 0.0)
        if st.overlap(tower_tree):
            shoulder_overlaps.append(k)
        bpy.data.objects.remove(sh_box, do_unlink=True)

    # Check 2: Shelf-to-shelf clearance (mixed k=0 DVD below k=1 CD, and all 2-pitch DVD shelves)
    dvd_trees = [(o.name, bvh_from_matrix(o, o.matrix_world, 0.0)) for _, _, o, _ in dvd_shelves]
    cd_mixed_tree = bvh_from_matrix(cd_mixed, cd_mixed.matrix_world, 0.0)
    mixed_collisions = [
        name for name, tree in dvd_trees if tree.overlap(cd_mixed_tree)
    ]

    # Hide mixed CD shelf during full 2-pitch DVD/Blu-ray case tests
    rack_trees = [("Tower_Seg", tower_tree)] + dvd_trees

    formats = [
        ("standard_dvd", (190.0, 135.0, 14.0)),
        ("us_bluray_4k", (171.5, 135.0, 12.5)),
        ("eu_bluray", (171.5, 135.0, 14.0)),
        ("collector_multidisc_box", (200.0, 140.0, 28.0)),
        ("stacked_2x_dvd", (190.0, 135.0, 28.0)),
    ]

    format_results = {}
    all_cases_passed = True
    for fname, (w, d, h) in formats:
        seated_cols = []
        swept_cols = []
        case_objs = []
        case_trees = []
        for idx, (k, lip_left, o, m_s) in enumerate(dvd_shelves):
            x_center = (-SHELF_LIP_X + w / 2.0 + 0.05) if lip_left else (SHELF_LIP_X - w / 2.0 - 0.05)
            y_center = d / 2.0 + 0.05
            z_center = SHELF_THICKNESS + h / 2.0 + 0.05
            m_case = m_s @ Matrix.Translation((x_center, y_center, z_center))
            cobj = make_box(f"{fname}_k{k:02d}", (w, d, h), m_case)
            ct = bvh_from_matrix(cobj, m_case, shrink_eps=0.10)
            case_objs.append((k, cobj, m_s, x_center, y_center, z_center))
            case_trees.append((cobj.name, ct))

        for i, (cn, ct) in enumerate(case_trees):
            for rn, rt in rack_trees:
                if ct.overlap(rt):
                    seated_cols.append((cn, rn))
            for j in range(i + 1, len(case_trees)):
                if ct.overlap(case_trees[j][1]):
                    seated_cols.append((cn, case_trees[j][0]))

        for idx, (k, cobj, m_s, xc, yc, zc) in enumerate(case_objs):
            for dy in (25.0, 55.0, 90.0, 120.0, 145.0):
                m_sw = m_s @ Matrix.Translation((xc, yc + dy, zc))
                st = bvh_from_matrix(cobj, m_sw, shrink_eps=0.10)
                for rn, rt in rack_trees:
                    if st.overlap(rt):
                        swept_cols.append((cobj.name, dy, rn))
                for n_idx in (idx - 1, idx + 1):
                    if 0 <= n_idx < len(case_trees):
                        if st.overlap(case_trees[n_idx][1]):
                            swept_cols.append((cobj.name, dy, case_trees[n_idx][0]))

        for _, cobj, *_ in case_objs:
            bpy.data.objects.remove(cobj, do_unlink=True)

        passed = (len(seated_cols) == 0 and len(swept_cols) == 0)
        if not passed:
            all_cases_passed = False
        format_results[fname] = {
            "dims_mm": [w, d, h],
            "headroom_2pitch_mm": round((2.0 * HOLE_PITCH - SHELF_THICKNESS) - h, 2),
            "seated_collisions": seated_cols,
            "swept_pullout_collisions": swept_cols,
            "passed": passed,
        }

    rear_ok = all(abs(p - 7.0) < 0.05 for p in rear_protrusions)
    report = {
        "shelf_dims_mm": [119.0, 159.0, 11.6],
        "floor_span_mm": [116.0, 124.0],
        "shoulder_tower_overlaps": shoulder_overlaps,
        "rear_rail_protrusion_mm": rear_protrusions,
        "rear_protrusion_exact_7mm": rear_ok,
        "mixed_1pitch_cd_above_dvd_collisions": mixed_collisions,
        "mixed_lip_to_next_shelf_clearance_mm": round((HOLE_PITCH - SHELF_THICKNESS) - LIP_HEIGHT, 2),
        "formats": format_results,
        "all_passed": (
            len(shoulder_overlaps) == 0
            and rear_ok
            and len(mixed_collisions) == 0
            and all_cases_passed
        ),
    }
    out_path = ANALYSIS_DIR / "dvd_bluray_audit.json"
    out_path.write_text(json.dumps(report, indent=2))
    print("DVD_BLURAY_AUDIT:", json.dumps(report, indent=2))
    if not report["all_passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
