#!/usr/bin/env python3
"""
Blender 5.3.1 v3 Modular CD Tower (3.82 ft / 1,165 mm) Assembly & Audit:
  - Continuous 320 mm hollow circular base + monolithic squared 10-deg plinth
  - Solid flat-top alternating LEFT-LIP (teal) and RIGHT-LIP (orange) U-shelves
  - Flush 28 mm closed-loop spring-arch tenons (zero rear protrusion!)
  - Sleek slit-free 52 mm tapered twin dovetails + 6 hidden internal friction ribs
  - Explicit base connectedness & zero-collision audit
  - 4 studio Cycles renders + full & empty .glb exports for CAD Viewport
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
RENDERS_DIR = ROOT / "renders"
ANALYSIS_DIR = ROOT / "analysis"
BLENDER_DIR = ROOT / "blender"
RENDERS_DIR.mkdir(parents=True, exist_ok=True)
ANALYSIS_DIR.mkdir(parents=True, exist_ok=True)
BLENDER_DIR.mkdir(parents=True, exist_ok=True)

# Parametric constants matching v3 modular_cd_rack.scad
TILT_DEG = 10.0
HOLE_PITCH = 17.0
HOLES_PER_SEG = 11
SEG_LEN = HOLES_PER_SEG * HOLE_PITCH  # 187.0 mm
TOWER_DEPTH = 28.0
TENON_LEN = 52.0
TOWER_WIDTH = 104.0
SEAT_Y = 12.0
SEAT_Z = 58.0
HOLE_H_CUT = 4.80
SHELF_THICKNESS = 4.6
SHELF_LIP_X = 49.0
N_SEGMENTS = 6  # 3.82 ft (1,165.4 mm)

M_TOWER_BASE = Matrix.Translation((0.0, SEAT_Y, SEAT_Z)) @ Euler((math.radians(TILT_DEG), 0.0, 0.0), "XYZ").to_matrix().to_4x4()
M_EXPORT_TOWER = (
    Matrix.Translation((TENON_LEN, TOWER_WIDTH / 2.0, TOWER_DEPTH / 2.0))
    @ Euler((0.0, 0.0, math.radians(90.0)), "XYZ").to_matrix().to_4x4()
    @ Euler((math.radians(90.0), 0.0, 0.0), "XYZ").to_matrix().to_4x4()
)
M_PRINT_TO_LOCAL_TOWER = M_EXPORT_TOWER.inverted()


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_material(name, color, roughness=0.45, metallic=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    return mat


def import_stl(filepath: Path, name: str, mat=None):
    bpy.ops.wm.stl_import(filepath=str(filepath))
    obj = bpy.context.active_object
    obj.name = name
    if mat is not None:
        obj.data.materials.clear()
        obj.data.materials.append(mat)
    return obj


def duplicate_obj(src_obj, name: str, mat=None):
    obj = src_obj.copy()
    obj.data = src_obj.data.copy()
    obj.name = name
    bpy.context.collection.objects.link(obj)
    if mat is not None:
        obj.data.materials.clear()
        obj.data.materials.append(mat)
    return obj


def create_box(name: str, dims_xyz, matrix_world: Matrix, mat):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(dims_xyz), verts=bm.verts)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.matrix_world = matrix_world
    obj.data.materials.append(mat)
    return obj


def world_bbox(obj):
    pts = [obj.matrix_world @ v.co for v in obj.data.vertices]
    return (
        min(p.x for p in pts), max(p.x for p in pts),
        min(p.y for p in pts), max(p.y for p in pts),
        min(p.z for p in pts), max(p.z for p in pts),
    )


def bvh_from_object(obj, shrink_eps: float = 0.0) -> BVHTree:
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
    bm.transform(obj.matrix_world)
    bm.normal_update()
    tree = BVHTree.FromBMesh(bm)
    bm.free()
    return tree


def setup_world_and_lighting(scene):
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 64
    scene.cycles.use_denoising = True
    scene.cycles.device = "CPU"
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "METAL"
        prefs.get_devices()
        if any(d.type == "METAL" for d in prefs.devices):
            for d in prefs.devices:
                d.use = (d.type == "METAL")
            scene.cycles.device = "GPU"
    except Exception:
        pass
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 1200
    world = bpy.data.worlds.new("StudioWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.88, 0.90, 0.93, 1.0)
    bg.inputs["Strength"].default_value = 0.65

    def add_area(name, loc, rot_deg, energy, size, color=(1.0, 1.0, 1.0)):
        ld = bpy.data.lights.new(name=name, type="AREA")
        ld.energy = energy; ld.size = size; ld.color = color
        lo = bpy.data.objects.new(name, ld)
        bpy.context.collection.objects.link(lo)
        lo.location = loc
        lo.rotation_euler = Euler([math.radians(a) for a in rot_deg], "XYZ")

    add_area("KeyLight", (900, 1100, 1400), (52, 0, 140), 2.8e7, 900, (1.0, 0.98, 0.95))
    add_area("FillLight", (-1100, 750, 950), (62, 0, -125), 1.4e7, 1100, (0.88, 0.94, 1.0))
    add_area("RimLight", (250, -1050, 1100), (58, 0, 15), 1.8e7, 800, (1.0, 0.96, 0.90))


def aim_camera(cam, loc, target, lens=40.0):
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    cam.data.clip_start = 5.0
    cam.data.clip_end = 15000.0


def main():
    clear_scene()
    scene = bpy.context.scene
    setup_world_and_lighting(scene)

    mat_floor = make_material("StudioFloor", (0.76, 0.78, 0.81), roughness=0.75)
    bpy.ops.mesh.primitive_plane_add(size=8000, location=(0, 0, -0.1))
    floor = bpy.context.active_object
    floor.name = "StudioFloor"
    floor.data.materials.append(mat_floor)

    mat_base = make_material("MatteCharcoalPLA", (0.11, 0.13, 0.16), roughness=0.48)
    mat_base_accent = make_material("SlateGrayPLA", (0.19, 0.23, 0.28), roughness=0.45)
    mat_tower_a = make_material("TowerDarkSlate", (0.16, 0.20, 0.25), roughness=0.42)
    mat_tower_b = make_material("TowerSteelGray", (0.24, 0.29, 0.35), roughness=0.42)
    mat_shelf_r = make_material("RightLipOrange", (0.90, 0.36, 0.06), roughness=0.35)
    mat_shelf_l = make_material("LeftLipTeal", (0.12, 0.56, 0.52), roughness=0.35)

    mat_jewel = make_material("JewelCase", (0.18, 0.32, 0.52), roughness=0.18)
    mat_slim = make_material("SlimlineCase", (0.15, 0.45, 0.42), roughness=0.20)
    mat_digipak = make_material("CardboardDigipak", (0.62, 0.46, 0.30), roughness=0.72)
    mat_minilp = make_material("MiniLPSleeve", (0.74, 0.22, 0.20), roughness=0.78)
    mat_minicd = make_material("MiniCDWallet", (0.30, 0.52, 0.28), roughness=0.75)
    mat_fatbox = make_material("QuadFatbox", (0.20, 0.20, 0.24), roughness=0.22)
    mat_deluxe_box = make_material("DeluxeBoxSet", (0.48, 0.18, 0.34), roughness=0.68)

    # 1. Assemble 5-Piece 320 mm Hollow Circular Base (Monolithic Plinth + Continuous Bridge)
    base_hub = import_stl(STL_DIR / "base_center_hub.stl", "Base_Center_Hub", mat_base)
    side_r = import_stl(STL_DIR / "base_side_junction.stl", "Base_Side_Right", mat_base_accent)
    side_r.matrix_world = Euler((0, 0, math.radians(-90.0)), "XYZ").to_matrix().to_4x4() @ Matrix.Translation((0.0, -128.0, 0.0))
    side_l = duplicate_obj(side_r, "Base_Side_Left", mat_base_accent)
    side_l.matrix_world = Euler((0, 0, math.radians(180.0)), "XYZ").to_matrix().to_4x4() @ side_r.matrix_world
    arc_f = import_stl(STL_DIR / "base_hollow_arc.stl", "Base_Arc_Front", mat_base)
    arc_f.matrix_world = Matrix.Translation((0.0, 124.5, 0.0))
    arc_r = duplicate_obj(arc_f, "Base_Arc_Rear", mat_base)
    arc_r.matrix_world = Euler((0, 0, math.radians(180.0)), "XYZ").to_matrix().to_4x4() @ arc_f.matrix_world
    base_objs = [base_hub, side_r, side_l, arc_f, arc_r]

    # 2. Assemble 6-Segment (3.82 ft = 1,165.4 mm) Tower
    proto_seg = import_stl(STL_DIR / "tower_segment.stl", "Tower_Seg_0", mat_tower_a)
    proto_top = import_stl(STL_DIR / "tower_top.stl", "Tower_Top_5", mat_tower_b)
    tower_objs = []
    for s in range(N_SEGMENTS):
        m_seg = M_TOWER_BASE @ Matrix.Translation((0.0, 0.0, s * SEG_LEN)) @ M_PRINT_TO_LOCAL_TOWER
        if s == 0:
            obj = proto_seg
        elif s < N_SEGMENTS - 1:
            obj = duplicate_obj(proto_seg, f"Tower_Seg_{s}", mat_tower_a if s % 2 == 0 else mat_tower_b)
        else:
            obj = proto_top
        obj.matrix_world = m_seg
        tower_objs.append(obj)

    # 3. Populate Alternating Left-Lip (even) and Right-Lip (odd) SOLID Flat-Top U-Shelves + 48 Discs
    proto_shelf_r = import_stl(STL_DIR / "u_shelf_right_lip.stl", "UShelf_R_Proto", mat_shelf_r)
    proto_shelf_l = import_stl(STL_DIR / "u_shelf_left_lip.stl", "UShelf_L_Proto", mat_shelf_l)

    disc_specs = [
        (0, 3, "DeluxeBoxSet_01", (158.0, 133.0, 34.0), mat_deluxe_box),
        (3, 2, "QuadFatbox_01", (142.0, 125.0, 24.0), mat_fatbox),
        (5, 1, "StdJewel_01", (142.0, 125.0, 10.4), mat_jewel),
        (6, 1, "StdJewel_02", (142.0, 125.0, 10.4), mat_jewel),
        (7, 1, "Digipak6P_01", (140.0, 126.0, 11.5), mat_digipak),
        (8, 1, "MiniLP_JP_01", (135.0, 135.0, 6.5), mat_minilp),
        (9, 1, "Slimline_01", (142.0, 125.0, 5.2), mat_slim),
        (10, 1, "MiniCD_3in_01", (80.0, 80.0, 4.0), mat_minicd),
        (11, 1, "StdJewel_03", (142.0, 125.0, 10.4), mat_jewel),
        (12, 1, "StdJewel_04", (142.0, 125.0, 10.4), mat_jewel),
        (13, 2, "QuadFatbox_02", (142.0, 125.0, 24.0), mat_fatbox),
        (15, 1, "Digipak6P_02", (140.0, 126.0, 11.5), mat_digipak),
        (16, 1, "MiniLP_JP_02", (135.0, 135.0, 6.5), mat_minilp),
        (17, 3, "DeluxeBoxSet_02", (158.0, 133.0, 34.0), mat_deluxe_box),
        (20, 1, "StdJewel_05", (142.0, 125.0, 10.4), mat_jewel),
        (21, 1, "Slimline_02", (142.0, 125.0, 5.2), mat_slim),
        (22, 1, "StdJewel_06", (142.0, 125.0, 10.4), mat_jewel),
        (23, 2, "QuadFatbox_03", (142.0, 125.0, 24.0), mat_fatbox),
        (25, 3, "DeluxeBoxSet_03", (158.0, 133.0, 34.0), mat_deluxe_box),
        (28, 1, "MiniLP_JP_03", (135.0, 135.0, 6.5), mat_minilp),
        (29, 1, "Digipak6P_03", (140.0, 126.0, 11.5), mat_digipak),
        (30, 1, "Slimline_03", (142.0, 125.0, 5.2), mat_slim),
        (31, 1, "MiniCD_3in_02", (80.0, 80.0, 4.0), mat_minicd),
        (32, 1, "StdJewel_07", (142.0, 125.0, 10.4), mat_jewel),
        (33, 1, "StdJewel_08", (142.0, 125.0, 10.4), mat_jewel),
        (34, 1, "StdJewel_09", (142.0, 125.0, 10.4), mat_jewel),
        (35, 2, "QuadFatbox_04", (142.0, 125.0, 24.0), mat_fatbox),
        (37, 1, "Digipak6P_04", (140.0, 126.0, 11.5), mat_digipak),
        (38, 1, "MiniLP_JP_04", (135.0, 135.0, 6.5), mat_minilp),
        (39, 3, "DeluxeBoxSet_04", (158.0, 133.0, 34.0), mat_deluxe_box),
        (42, 1, "StdJewel_10", (142.0, 125.0, 10.4), mat_jewel),
        (43, 1, "StdJewel_11", (142.0, 125.0, 10.4), mat_jewel),
        (44, 1, "StdJewel_12", (142.0, 125.0, 10.4), mat_jewel),
        (45, 2, "QuadFatbox_05", (142.0, 125.0, 24.0), mat_fatbox),
        (47, 1, "Slimline_04", (142.0, 125.0, 5.2), mat_slim),
        (48, 1, "Digipak6P_05", (140.0, 126.0, 11.5), mat_digipak),
        (49, 1, "StdJewel_13", (142.0, 125.0, 10.4), mat_jewel),
        (50, 3, "DeluxeBoxSet_05", (158.0, 133.0, 34.0), mat_deluxe_box),
        (53, 1, "MiniLP_JP_05", (135.0, 135.0, 6.5), mat_minilp),
        (54, 1, "StdJewel_14", (142.0, 125.0, 10.4), mat_jewel),
        (55, 1, "StdJewel_15", (142.0, 125.0, 10.4), mat_jewel),
        (56, 1, "StdJewel_16", (142.0, 125.0, 10.4), mat_jewel),
        (57, 2, "QuadFatbox_06", (142.0, 125.0, 24.0), mat_fatbox),
        (59, 1, "Digipak6P_06", (140.0, 126.0, 11.5), mat_digipak),
        (60, 1, "MiniLP_JP_06", (135.0, 135.0, 6.5), mat_minilp),
        (61, 1, "Slimline_05", (142.0, 125.0, 5.2), mat_slim),
        (62, 1, "StdJewel_17", (142.0, 125.0, 10.4), mat_jewel),
        (63, 2, "QuadFatbox_07", (142.0, 125.0, 24.0), mat_fatbox),
    ]

    shelf_objs, disc_objs = [], []
    used_l = used_r = False
    for idx, (k, span, dname, (w, d, h), dmat) in enumerate(disc_specs):
        lip_left = (idx % 2 == 0)
        z_shelf = HOLE_PITCH / 2.0 - HOLE_H_CUT / 2.0 + k * HOLE_PITCH  # 6.10 + k*17
        m_shelf = M_TOWER_BASE @ Matrix.Translation((0.0, TOWER_DEPTH / 2.0, z_shelf))
        if lip_left:
            if not used_l:
                sobj = proto_shelf_l; used_l = True
            else:
                sobj = duplicate_obj(proto_shelf_l, f"UShelf_L_k{k:02d}", mat_shelf_l)
            sobj.name = f"UShelf_L_k{k:02d}"
            x_center = -SHELF_LIP_X + w / 2.0
        else:
            if not used_r:
                sobj = proto_shelf_r; used_r = True
            else:
                sobj = duplicate_obj(proto_shelf_r, f"UShelf_R_k{k:02d}", mat_shelf_r)
            sobj.name = f"UShelf_R_k{k:02d}"
            x_center = SHELF_LIP_X - w / 2.0
        sobj.matrix_world = m_shelf
        shelf_objs.append(sobj)

        y_center = (114.0 - d / 2.0) if d <= 85.0 else (d / 2.0)
        z_center = SHELF_THICKNESS + h / 2.0
        dobj = create_box(dname, (w, d, h), m_shelf @ Matrix.Translation((x_center, y_center, z_center)), dmat)
        disc_objs.append((dobj, (k, span, dname, w, d, h, x_center, y_center, "left" if lip_left else "right")))

    sobj_top = duplicate_obj(proto_shelf_l, "UShelf_L_k65", mat_shelf_l)
    sobj_top.matrix_world = M_TOWER_BASE @ Matrix.Translation((0.0, TOWER_DEPTH / 2.0, HOLE_PITCH / 2.0 - HOLE_H_CUT / 2.0 + 65 * HOLE_PITCH))
    shelf_objs.append(sobj_top)

    # 4. EXPLICIT CONNECTEDNESS + ZERO-COLLISION AUDIT
    bpy.context.view_layer.update()
    hub_bb = world_bbox(base_hub)
    sr_bb = world_bbox(side_r)
    sl_bb = world_bbox(side_l)
    key_engage_r = round(hub_bb[1] - sr_bb[0], 2)
    key_engage_l = round(sl_bb[1] - hub_bb[0], 2)
    continuous_to_rim = (abs(sr_bb[1] - 160.0) < 0.2) and (abs(sl_bb[0] + 160.0) < 0.2) and key_engage_r >= 11.5 and key_engage_l >= 11.5

    base_overlaps = []
    for i in range(len(base_objs)):
        for j in range(i + 1, len(base_objs)):
            mod = base_objs[i].modifiers.new(name="AuditIsect", type="BOOLEAN")
            mod.operation = "INTERSECT"; mod.solver = "EXACT"; mod.object = base_objs[j]
            ev = base_objs[i].evaluated_get(bpy.context.evaluated_depsgraph_get())
            vol = 0.0
            if len(ev.data.polygons) > 0:
                bm_c = bmesh.new(); bm_c.from_mesh(ev.data); vol = abs(bm_c.calc_volume()); bm_c.free()
            base_objs[i].modifiers.remove(mod)
            if vol > 0.15:
                base_overlaps.append((base_objs[i].name, base_objs[j].name, round(vol, 4)))

    rack_trees = [(o.name, bvh_from_object(o, 0.0)) for o in (base_objs + tower_objs + shelf_objs)]
    disc_trees = [(dobj.name, bvh_from_object(dobj, 0.12), meta) for dobj, meta in disc_objs]
    disc_collisions = []
    fmt_sum = {}
    for idx, (dn, dt, (k, span, _, w, d, h, xc, yc, side)) in enumerate(disc_trees):
        for rn, rt in rack_trees:
            if dt.overlap(rt):
                disc_collisions.append((dn, rn))
        for idx2 in range(idx + 1, len(disc_trees)):
            if dt.overlap(disc_trees[idx2][1]):
                disc_collisions.append((dn, disc_trees[idx2][0]))
        fk = dn.rsplit("_", 1)[0]
        if fk not in fmt_sum:
            fmt_sum[fk] = {
                "dims_mm": [w, d, h],
                "slot_pitch_span": span,
                "clear_slot_height_mm": round(span * HOLE_PITCH - SHELF_THICKNESS, 1),
                "headroom_mm": round(span * HOLE_PITCH - SHELF_THICKNESS - h, 1),
                "open_side_overhang_mm": round(max(0.0, w - 98.0), 1),
            }

    audit = {
        "version": "v3",
        "total_height_mm": round(SEAT_Z + (N_SEGMENTS * SEG_LEN) * math.cos(math.radians(TILT_DEG)) + 14.0 * math.sin(math.radians(TILT_DEG)), 1),
        "base_hub_to_side_engagement_mm": [key_engage_l, key_engage_r],
        "base_continuous_to_outer_rim": continuous_to_rim,
        "base_overlaps": base_overlaps,
        "disc_collisions": disc_collisions,
        "total_shelves": len(shelf_objs),
        "total_discs": len(disc_objs),
        "all_passed": (continuous_to_rim and len(base_overlaps) == 0 and len(disc_collisions) == 0),
        "format_sizing": fmt_sum,
    }
    (ANALYSIS_DIR / "disc_sizing_verification.json").write_text(json.dumps(audit, indent=2))
    print("V3 AUDIT:", json.dumps({
        "height_mm": audit["total_height_mm"],
        "key_engage_mm": audit["base_hub_to_side_engagement_mm"],
        "continuous_to_rim": audit["base_continuous_to_outer_rim"],
        "base_overlaps": len(base_overlaps),
        "disc_collisions": len(disc_collisions),
    }))
    if not audit["all_passed"]:
        print("AUDIT FAIL:", audit)
        raise SystemExit(1)

    # Save assembled .blend (with CDs)
    bpy.ops.wm.save_as_mainfile(filepath=str(BLENDER_DIR / "modular_cd_rack_assembly.blend"))

    # Render 4 studio Cycles views
    cam_d = bpy.data.cameras.new("RenderCam")
    cam = bpy.data.objects.new("RenderCam", cam_d)
    bpy.context.collection.objects.link(cam)
    scene.camera = cam

    # Hero assembly (full rack with CDs)
    aim_camera(cam, (-1320.0, 1880.0, 820.0), (0.0, -25.0, 580.0), lens=34.0)
    scene.render.filepath = str(RENDERS_DIR / "render_01_hero_assembly.png")
    bpy.ops.render.render(write_still=True)

    # Hide CDs briefly for render_02 & render_03 so solid flat-top U-shelves & sleek flush rear connectors show clearly!
    disc_prefixes = ("DeluxeBoxSet_", "QuadFatbox_", "StdJewel_", "Digipak6P_", "MiniLP_JP_", "Slimline_", "MiniCD_3in_")
    for o in bpy.data.objects:
        if o.name.startswith(disc_prefixes):
            o.hide_render = True

    aim_camera(cam, (-290.0, 420.0, 535.0), (0.0, 35.0, 485.0), lens=48.0)
    scene.render.filepath = str(RENDERS_DIR / "render_02_modular_shelves_closeup.png")
    bpy.ops.render.render(write_still=True)

    aim_camera(cam, (360.0, -400.0, 240.0), (0.0, -10.0, 145.0), lens=42.0)
    scene.render.filepath = str(RENDERS_DIR / "render_03_base_and_rear_joints.png")
    bpy.ops.render.render(write_still=True)

    # Render 4: 4-Plate Prusa MK3S+ Print Layout of All 8 Unique v3 STLs
    for o in list(bpy.data.objects):
        if o not in (floor, cam) and o.type == "MESH":
            o.hide_render = True
    mat_bed = make_material("PrusaBedSlate", (0.08, 0.09, 0.11), roughness=0.55)
    for bx, by in [(-290, 0), (0, 0), (290, 0), (-290, 240)]:
        create_box("BedPlate", (250.0, 210.0, 1.5), Matrix.Translation((bx, by, -0.8)), mat_bed)

    p_seg = import_stl(STL_DIR / "tower_segment.stl", "P_Seg", mat_tower_a)
    p_seg.matrix_world = Matrix.Translation((-290.0 - 119.5, -52.0, 0.0))
    p_top = import_stl(STL_DIR / "tower_top.stl", "P_Top", mat_tower_b)
    p_top.matrix_world = Matrix.Translation((0.0 - 119.5, -96.0, 0.0))
    p_arc = import_stl(STL_DIR / "base_hollow_arc.stl", "P_Arc", mat_base_accent)
    p_arc.matrix_world = Matrix.Translation((0.0, 56.0, 0.0))
    p_hub = import_stl(STL_DIR / "base_center_hub.stl", "P_Hub", mat_base)
    p_hub.matrix_world = Matrix.Translation((290.0, -68.0, 0.0))
    p_side = import_stl(STL_DIR / "base_side_junction.stl", "P_Side", mat_base_accent)
    p_side.matrix_world = Matrix.Translation((290.0, 48.0 - 256.0, 0.0))

    # Plate 4 (center -290, 240; bed X[-415,-165], Y[135,345]): rotate U-shelves 90 deg for clean zero-overlap layout!
    p_sr = import_stl(STL_DIR / "u_shelf_right_lip.stl", "P_SR", mat_shelf_r)
    # local X[-49,52], Y[-28,114] -> after Rz(90): X[-114,28], Y[-49,52]
    p_sr.matrix_world = Matrix.Translation((-298.0, 187.0, 0.0)) @ Euler((0, 0, math.radians(90.0)), "XYZ").to_matrix().to_4x4()
    p_sl = import_stl(STL_DIR / "u_shelf_left_lip.stl", "P_SL", mat_shelf_l)
    # local X[-52,49], Y[-28,114] -> after Rz(90): X[-114,28], Y[-52,49]
    p_sl.matrix_world = Matrix.Translation((-298.0, 294.0, 0.0)) @ Euler((0, 0, math.radians(90.0)), "XYZ").to_matrix().to_4x4()
    p_cp = import_stl(STL_DIR / "tolerance_tension_coupon.stl", "P_Coup", mat_tower_b)
    # local X[0,60], Y[0,48] -> place cleanly right of both shelves at X[-248,-188], Y[216,264]
    p_cp.matrix_world = Matrix.Translation((-248.0, 216.0, 0.0))

    aim_camera(cam, (0.0, -460.0, 920.0), (0.0, 105.0, 0.0), lens=32.0)
    scene.render.filepath = str(RENDERS_DIR / "render_04_prusa_print_layout.png")
    bpy.ops.render.render(write_still=True)

    # Export clean full & empty GLBs directly from the saved .blend (no floor/lights/cameras)
    bpy.ops.wm.open_mainfile(filepath=str(BLENDER_DIR / "modular_cd_rack_assembly.blend"))
    for o in list(bpy.data.objects):
        if o.name == "StudioFloor" or o.type in ("LIGHT", "CAMERA"):
            bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.export_scene.gltf(filepath=str(BLENDER_DIR / "modular_cd_rack_assembly.glb"), export_format="GLB", export_yup=True)
    for o in list(bpy.data.objects):
        if o.name.startswith(disc_prefixes):
            bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.export_scene.gltf(filepath=str(BLENDER_DIR / "modular_cd_rack_empty_hardware.glb"), export_format="GLB", export_yup=True)
    print("EXPORTED_V3_GLBS_AND_RENDERS")


if __name__ == "__main__":
    main()
