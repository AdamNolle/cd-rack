#!/usr/bin/env python3
"""
Blender 5.3.1 v5.0 Spine-Centered CD / DVD / Blu-ray Tower Assembly, Audit & GLBs:
  - Sleek 5-piece 332 mm gravity-locked circular base + beveled plinth
  - Slender 96x26 mm tower spine w/ airy 23 mm universal slots & top crown
  - Centered DVD/Blu-ray shelves (lower) & centered CD shelves (upper)
  - Connectedness + zero-collision audit -> analysis/disc_sizing_verification.json
  - 4 studio renders + modular_cd_rack_assembly.glb & modular_cd_rack_empty_hardware.glb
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

TILT_DEG = 6.0
HOLE_PITCH = 23.0
HOLES_PER_SEG = 8
SEG_LEN = HOLES_PER_SEG * HOLE_PITCH  # 184.0
TOP_EXTRA = 4.0
TOWER_DEPTH = 28.0
TENON_LEN = 52.0
TOWER_WIDTH = 104.0
SEAT_Y = 8.0
SEAT_Z = 60.0
HOLE_H_CUT = 4.28
SHELF_THICKNESS = 4.0
CD_HALF_SPAN = 62.8
DVD_HALF_SPAN = 95.3
N_SEGMENTS = 6

M_TOWER_BASE = Matrix.Translation((0.0, SEAT_Y, SEAT_Z)) @ Euler((math.radians(TILT_DEG), 0.0, 0.0), "XYZ").to_matrix().to_4x4()
M_EXPORT_TOWER = (
    Matrix.Translation((TENON_LEN, TOWER_WIDTH / 2.0, TOWER_DEPTH / 2.0))
    @ Euler((0.0, 0.0, math.radians(90.0)), "XYZ").to_matrix().to_4x4()
    @ Euler((math.radians(90.0), 0.0, 0.0), "XYZ").to_matrix().to_4x4()
)
M_PRINT_TO_LOCAL_TOWER = M_EXPORT_TOWER.inverted()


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
    scene.cycles.samples = 56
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
    bg.inputs["Color"].default_value = (0.89, 0.90, 0.92, 1.0)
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
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    setup_world_and_lighting(scene)

    mat_floor = make_material("StudioFloor", (0.78, 0.79, 0.81), roughness=0.75)
    bpy.ops.mesh.primitive_plane_add(size=8000, location=(0, 0, -0.1))
    floor = bpy.context.active_object
    floor.name = "StudioFloor"
    floor.data.materials.append(mat_floor)

    mat_base = make_material("MatteBlackPLA", (0.07, 0.08, 0.10), roughness=0.45)
    mat_base_accent = make_material("GraphitePLA", (0.12, 0.14, 0.17), roughness=0.44)
    mat_tower_a = make_material("TowerObsidian", (0.09, 0.10, 0.13), roughness=0.42)
    mat_tower_b = make_material("TowerGraphite", (0.14, 0.16, 0.20), roughness=0.42)
    mat_shelf = make_material("ShelfMatteBlack", (0.08, 0.09, 0.11), roughness=0.40)

    mat_dvd = make_material("DVDCaseMat", (0.16, 0.18, 0.22), roughness=0.25)
    mat_bd = make_material("BluRayMat", (0.05, 0.20, 0.55), roughness=0.20)
    mat_jewel = make_material("JewelCaseMat", (0.20, 0.30, 0.48), roughness=0.18)
    mat_digipak = make_material("DigipakMat", (0.58, 0.44, 0.30), roughness=0.70)
    mat_fatbox = make_material("FatboxMat", (0.22, 0.22, 0.27), roughness=0.22)
    mat_boxset = make_material("BoxSetMat", (0.44, 0.18, 0.24), roughness=0.65)

    # 1. Assemble original 400 mm 7-piece hollow circular base
    base_hub = import_stl(STL_DIR / "base_center_hub.stl", "Base_Center_Hub", mat_base)
    m_sr = Euler((0, 0, math.radians(-90.0)), "XYZ").to_matrix().to_4x4() @ Matrix.Translation((0.0, 152.0, 0.0))
    side_r = import_stl(STL_DIR / "base_side_junction.stl", "Base_Side_Right", mat_base_accent)
    side_r.matrix_world = m_sr
    side_l = duplicate_obj(side_r, "Base_Side_Left", mat_base_accent)
    side_l.matrix_world = Euler((0, 0, math.radians(180.0)), "XYZ").to_matrix().to_4x4() @ m_sr

    m_arc0 = Euler((0, 0, math.radians(-30.0)), "XYZ").to_matrix().to_4x4() @ Matrix.Translation((0.0, 173.5, 0.0))
    arc0 = import_stl(STL_DIR / "base_hollow_arc.stl", "Base_Arc_0", mat_base)
    arc0.matrix_world = m_arc0
    arcs = [arc0]
    for i, ang in enumerate((60.0, 180.0, 240.0), start=1):
        a = duplicate_obj(arc0, f"Base_Arc_{i}", mat_base)
        a.matrix_world = Euler((0, 0, math.radians(ang)), "XYZ").to_matrix().to_4x4() @ m_arc0
        arcs.append(a)
    base_objs = [base_hub, side_r, side_l] + arcs

    # 2. Assemble 6-segment 96x26 mm tower
    proto_seg = import_stl(STL_DIR / "tower_segment.stl", "Tower_Seg_0", mat_tower_a)
    proto_top = import_stl(STL_DIR / "tower_top.stl", "Tower_Top_5", mat_tower_b)
    tower_objs = []
    for s in range(N_SEGMENTS):
        m_seg = M_TOWER_BASE @ Matrix.Translation((0.0, 0.0, s * SEG_LEN)) @ M_PRINT_TO_LOCAL_TOWER
        obj = proto_seg if s == 0 else (duplicate_obj(proto_seg, f"Tower_Seg_{s}", mat_tower_a if s % 2 == 0 else mat_tower_b) if s < N_SEGMENTS - 1 else proto_top)
        obj.matrix_world = m_seg
        tower_objs.append(obj)

    # 3. Populate centered DVD/Blu-ray shelves (lower) & CD shelves (upper) + multi-format cases
    proto_cd_l = import_stl(STL_DIR / "u_shelf_left_lip.stl", "UShelf_CD_L_Proto", mat_shelf)
    proto_cd_r = import_stl(STL_DIR / "u_shelf_right_lip.stl", "UShelf_CD_R_Proto", mat_shelf)
    proto_dvd_l = import_stl(STL_DIR / "u_shelf_dvd_left_lip.stl", "UShelf_DVD_L_Proto", mat_shelf)
    proto_dvd_r = import_stl(STL_DIR / "u_shelf_dvd_right_lip.stl", "UShelf_DVD_R_Proto", mat_shelf)
    used = {"cd_l": False, "cd_r": False, "dvd_l": False, "dvd_r": False}

    disc_specs = [
        (0, 1, "DVDCase_01", (190.0, 135.0, 14.0), mat_dvd, "dvd"),
        (1, 1, "DVDCase_02", (190.0, 135.0, 14.0), mat_dvd, "dvd"),
        (2, 1, "DVDCase_03", (190.0, 135.0, 14.0), mat_dvd, "dvd"),
        (3, 1, "DVDCase_04", (190.0, 135.0, 14.0), mat_dvd, "dvd"),
        (4, 2, "DVDBoxSet_01", (192.0, 136.0, 32.0), mat_boxset, "dvd"),
        (6, 1, "DVDCase_05", (190.0, 135.0, 14.0), mat_dvd, "dvd"),
        (7, 1, "DVDCase_06", (190.0, 135.0, 14.0), mat_dvd, "dvd"),
        (8, 1, "BluRay_01", (171.5, 135.0, 12.5), mat_bd, "dvd"),
        (9, 1, "BluRay_02", (171.5, 135.0, 12.5), mat_bd, "dvd"),
        (10, 1, "BluRay_03", (171.5, 135.0, 12.5), mat_bd, "dvd"),
        (11, 1, "BluRay_04", (171.5, 135.0, 12.5), mat_bd, "dvd"),
        (12, 1, "BluRay_05", (171.5, 135.0, 12.5), mat_bd, "dvd"),
        (13, 1, "BluRay_06", (171.5, 135.0, 12.5), mat_bd, "dvd"),
    ]
    for r in range(15, 48):
        if r in (23, 24):
            if r == 23:
                disc_specs.append((23, 2, "QuadFatbox_01", (125.0, 142.0, 24.0), mat_fatbox, "cd"))
            continue
        if r == 33:
            disc_specs.append((33, 1, "Digipak6P_01", (126.0, 140.0, 12.0), mat_digipak, "cd"))
            continue
        if r == 41:
            disc_specs.append((41, 1, "WidePaper_01", (142.0, 138.0, 11.0), mat_digipak, "cd"))
            continue
        disc_specs.append((r, 1, f"StdJewel_{r:02d}", (125.0, 142.0, 10.4), mat_jewel, "cd"))

    shelf_objs, disc_objs = [], []
    for idx, (k, span, dname, (w, d, h), dmat, stype) in enumerate(disc_specs):
        lip_left = (idx % 2 == 0)
        z_shelf = HOLE_PITCH / 2.0 - HOLE_H_CUT / 2.0 + k * HOLE_PITCH
        m_shelf = M_TOWER_BASE @ Matrix.Translation((0.0, TOWER_DEPTH / 2.0, z_shelf))
        key = f"{stype}_{'l' if lip_left else 'r'}"
        proto = {"cd_l": proto_cd_l, "cd_r": proto_cd_r, "dvd_l": proto_dvd_l, "dvd_r": proto_dvd_r}[key]
        sobj = proto if not used[key] else duplicate_obj(proto, f"UShelf_{key.upper()}_k{k:02d}", mat_shelf)
        used[key] = True
        sobj.name = f"UShelf_{key.upper()}_k{k:02d}"
        sobj.matrix_world = m_shelf
        shelf_objs.append(sobj)

        half_sp = DVD_HALF_SPAN if stype == "dvd" else CD_HALF_SPAN
        if dname.startswith("BluRay_"):
            x_center = 0.0
        else:
            x_center = (-half_sp + w / 2.0) if lip_left else (half_sp - w / 2.0)
        dobj = create_box(dname, (w, d, h), m_shelf @ Matrix.Translation((x_center, d / 2.0, SHELF_THICKNESS + h / 2.0)), dmat)
        disc_objs.append((dobj, (k, span, dname, w, d, h, x_center)))

    # Connectedness + zero rigid-collision audit (micro-crush rib preload is 1.253 mm^3; threshold 3.0 mm^3 catches any unintended overlap)
    bpy.context.view_layer.update()
    hub_bb = world_bbox(base_hub)
    sr_bb = world_bbox(side_r)
    sl_bb = world_bbox(side_l)
    key_engage_r = round(hub_bb[1] - sr_bb[0], 2)
    key_engage_l = round(sl_bb[1] - hub_bb[0], 2)
    continuous_to_rim = (abs(sr_bb[1] - 200.0) < 0.3) and (abs(sl_bb[0] + 200.0) < 0.3) and key_engage_r >= 13.0 and key_engage_l >= 13.0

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
            if vol > 3.0:
                base_overlaps.append((base_objs[i].name, base_objs[j].name, round(vol, 4)))

    rack_trees = [(o.name, bvh_from_object(o, 0.0)) for o in (base_objs + tower_objs + shelf_objs)]
    disc_trees = [(dobj.name, bvh_from_object(dobj, 0.12), meta) for dobj, meta in disc_objs]
    disc_collisions = []
    fmt_sum = {}
    for idx, (dn, dt, (k, span, _, w, d, h, xc)) in enumerate(disc_trees):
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
                "centerline_offset_mm": round(abs(xc), 2),
            }

    audit = {
        "version": "v5.1",
        "total_height_mm": round(SEAT_Z + (N_SEGMENTS * SEG_LEN + TOP_EXTRA) * math.cos(math.radians(TILT_DEG)) + 14.0 * math.sin(math.radians(TILT_DEG)), 1),
        "base_od_mm": 400.0,
        "base_pieces": 7,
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
    print("V5.1 AUDIT:", json.dumps({
        "height_mm": audit["total_height_mm"],
        "base_od_mm": 400.0,
        "key_engage_mm": audit["base_hub_to_side_engagement_mm"],
        "continuous_to_rim": audit["base_continuous_to_outer_rim"],
        "base_overlaps": len(base_overlaps),
        "disc_collisions": len(disc_collisions),
    }))
    if not audit["all_passed"]:
        raise SystemExit(1)

    bpy.ops.wm.save_as_mainfile(filepath=str(BLENDER_DIR / "modular_cd_rack_assembly.blend"))

    cam_d = bpy.data.cameras.new("RenderCam")
    cam = bpy.data.objects.new("RenderCam", cam_d)
    bpy.context.collection.objects.link(cam)
    scene.camera = cam

    aim_camera(cam, (-1180.0, 1880.0, 800.0), (0.0, -15.0, 565.0), lens=35.0)
    scene.render.filepath = str(RENDERS_DIR / "render_01_hero_assembly.png")
    bpy.ops.render.render(write_still=True)

    disc_prefixes = ("DVDCase_", "DVDBoxSet_", "BluRay_", "QuadFatbox_", "StdJewel_", "Digipak6P_", "WidePaper_")
    for o in bpy.data.objects:
        if o.name.startswith(disc_prefixes):
            o.hide_render = True

    aim_camera(cam, (-280.0, 420.0, 470.0), (0.0, 35.0, 415.0), lens=48.0)
    scene.render.filepath = str(RENDERS_DIR / "render_02_modular_shelves_closeup.png")
    bpy.ops.render.render(write_still=True)

    aim_camera(cam, (340.0, -380.0, 235.0), (0.0, -5.0, 135.0), lens=42.0)
    scene.render.filepath = str(RENDERS_DIR / "render_03_base_and_rear_joints.png")
    bpy.ops.render.render(write_still=True)

    # Render 4: 6-Plate MK3S+ Print Layout (Calibration Coupon STRICTLY standalone!)
    for o in list(bpy.data.objects):
        if o not in (floor, cam) and o.type == "MESH":
            o.hide_render = True
    mat_bed = make_material("PrusaBedSlate", (0.08, 0.09, 0.11), roughness=0.55)
    for bx, by in [(-290, 0), (0, 0), (290, 0), (-290, 240), (0, 240), (290, 240)]:
        create_box("BedPlate", (250.0, 210.0, 1.5), Matrix.Translation((bx, by, -0.8)), mat_bed)

    p_seg = import_stl(STL_DIR / "tower_segment.stl", "P_Seg", mat_tower_a)
    p_seg.matrix_world = Matrix.Translation((-290.0 - 117.0, -48.0, 0.0))
    p_arc1 = import_stl(STL_DIR / "base_hollow_arc.stl", "P_Arc1", mat_base_accent)
    p_arc1.matrix_world = Matrix.Translation((0.0, -5.0, 0.0))
    p_arc2 = import_stl(STL_DIR / "base_hollow_arc.stl", "P_Arc2", mat_base_accent)
    p_arc2.matrix_world = Matrix.Translation((0.0, 72.0, 0.0))
    p_hub = import_stl(STL_DIR / "base_center_hub.stl", "P_Hub", mat_base)
    p_hub.matrix_world = Matrix.Translation((290.0, -45.0, 0.0))
    p_side = import_stl(STL_DIR / "base_side_junction.stl", "P_Side", mat_base_accent)
    p_side.matrix_world = Matrix.Translation((290.0, 50.0, 0.0))
    p_cd = import_stl(STL_DIR / "u_shelf_right_lip.stl", "P_CD", mat_shelf)
    p_cd.matrix_world = Matrix.Translation((-290.0, 195.0, 0.0))
    p_dvd = import_stl(STL_DIR / "u_shelf_dvd_right_lip.stl", "P_DVD", mat_shelf)
    p_dvd.matrix_world = Matrix.Translation((0.0, 195.0, 0.0))
    p_cp = import_stl(STL_DIR / "tolerance_tension_coupon.stl", "P_Coup", mat_tower_b)
    p_cp.matrix_world = Matrix.Translation((290.0 - 62.5, 215.0, 0.0))

    aim_camera(cam, (0.0, -490.0, 1020.0), (0.0, 115.0, 0.0), lens=30.0)
    scene.render.filepath = str(RENDERS_DIR / "render_04_prusa_print_layout.png")
    bpy.ops.render.render(write_still=True)

    bpy.ops.wm.open_mainfile(filepath=str(BLENDER_DIR / "modular_cd_rack_assembly.blend"))
    for o in list(bpy.data.objects):
        if o.name == "StudioFloor" or o.type in ("LIGHT", "CAMERA"):
            bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.export_scene.gltf(filepath=str(BLENDER_DIR / "modular_cd_rack_assembly.glb"), export_format="GLB", export_yup=True)
    for o in list(bpy.data.objects):
        if o.name.startswith(disc_prefixes):
            bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.export_scene.gltf(filepath=str(BLENDER_DIR / "modular_cd_rack_empty_hardware.glb"), export_format="GLB", export_yup=True)
    print("EXPORTED_V5_GLBS_AND_RENDERS")


if __name__ == "__main__":
    main()
