#!/usr/bin/env python3
"""
Blender 5.3.1 Clip-Together Assembly Animation (v3 Modular CD Rack):
  144 frames @ 24 fps (6.0 s), 4 acts:
    Act 1 (f 1..38):   Base drop-in (side junctions L/R, then hollow arcs F/R)
    Act 2 (f 39..78):  Tower cascade along 10-deg axis into monolithic plinth
    Act 3 (f 79..118): 22 alternating solid flat-top U-shelves slide flush
    Act 4 (f 119..144): Hero 3/4 reveal orbit (-35 deg -> +30 deg yaw)

Usage:
  blender -b -P scripts/render_clip_animation.py -- --engine eevee --test-frame 14
  blender -b -P scripts/render_clip_animation.py -- --engine cycles --frames-only
  blender -b -P scripts/render_clip_animation.py -- --engine eevee
"""
import argparse
import math
import sys
from pathlib import Path

import bpy
from mathutils import Euler, Matrix, Vector

ROOT = Path("/Users/adamnolle/Desktop/Code/cd-rack")
STL_DIR = ROOT / "stl"
RENDERS_DIR = ROOT / "renders"
FRAMES_DIR = RENDERS_DIR / "anim_frames"
BLENDER_DIR = ROOT / "blender"
FRAMES_DIR.mkdir(parents=True, exist_ok=True)
BLENDER_DIR.mkdir(parents=True, exist_ok=True)

# v3 Parametric Constants
TILT_DEG = 10.0
HOLE_PITCH = 17.0
HOLES_PER_SEG = 11
SEG_LEN = HOLES_PER_SEG * HOLE_PITCH  # 187.0
TOWER_DEPTH = 28.0
TENON_LEN = 52.0
TOWER_WIDTH = 104.0
SEAT_Y = 12.0
SEAT_Z = 58.0
HOLE_H_CUT = 4.80
N_SEGMENTS = 6
TOTAL_FRAMES = 144

SHELF_ROWS = [0, 1, 2, 4, 6, 9, 11, 13, 15, 18, 22, 25, 29, 33, 37, 41, 45, 49, 53, 57, 61, 64]

M_TOWER_BASE = (
    Matrix.Translation((0.0, SEAT_Y, SEAT_Z))
    @ Euler((math.radians(TILT_DEG), 0.0, 0.0), "XYZ").to_matrix().to_4x4()
)
M_EXPORT_TOWER = (
    Matrix.Translation((TENON_LEN, TOWER_WIDTH / 2.0, TOWER_DEPTH / 2.0))
    @ Euler((0.0, 0.0, math.radians(90.0)), "XYZ").to_matrix().to_4x4()
    @ Euler((math.radians(90.0), 0.0, 0.0), "XYZ").to_matrix().to_4x4()
)
M_PRINT_TO_LOCAL_TOWER = M_EXPORT_TOWER.inverted()


def ease_in_out_cubic(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 4.0 * t * t * t if t < 0.5 else 1.0 - ((-2.0 * t + 2.0) ** 3) / 2.0


def lerp_vec(a: Vector, b: Vector, t: float) -> Vector:
    return a.lerp(b, ease_in_out_cubic(t))


def parse_args():
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    else:
        argv = []
    p = argparse.ArgumentParser()
    p.add_argument("--engine", choices=["eevee", "cycles"], default="eevee")
    p.add_argument("--test-frame", type=int, default=0)
    p.add_argument("--samples", type=int, default=0)
    p.add_argument("--skip-export", action="store_true")
    return p.parse_args(argv)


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


def import_stl(filepath: Path, name: str, mat):
    bpy.ops.wm.stl_import(filepath=str(filepath))
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    return obj


def duplicate_obj(src_obj, name: str, mat):
    obj = src_obj.copy()
    obj.data = src_obj.data.copy()
    obj.animation_data_clear()
    obj.name = name
    bpy.context.collection.objects.link(obj)
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    return obj


def setup_scene(engine: str, samples: int):
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = TOTAL_FRAMES
    scene.render.fps = 24
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 960
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    if engine == "eevee":
        scene.render.engine = "BLENDER_EEVEE"
        try:
            scene.eevee.taa_render_samples = samples if samples > 0 else 32
        except Exception:
            pass
    else:
        scene.render.engine = "CYCLES"
        scene.cycles.samples = samples if samples > 0 else 16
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

    world = bpy.data.worlds.new("AnimWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.88, 0.90, 0.93, 1.0)
    bg.inputs["Strength"].default_value = 0.65

    def add_area(name, loc, rot_deg, energy, size, color=(1.0, 1.0, 1.0)):
        ld = bpy.data.lights.new(name=name, type="AREA")
        ld.energy = energy
        ld.size = size
        ld.color = color
        lo = bpy.data.objects.new(name, ld)
        bpy.context.collection.objects.link(lo)
        lo.location = loc
        lo.rotation_euler = Euler([math.radians(a) for a in rot_deg], "XYZ")

    add_area("KeyLight", (900, 1100, 1400), (52, 0, 140), 2.8e7, 900, (1.0, 0.98, 0.95))
    add_area("FillLight", (-1100, 750, 950), (62, 0, -125), 1.4e7, 1100, (0.88, 0.94, 1.0))
    add_area("RimLight", (250, -1050, 1100), (58, 0, 15), 1.8e7, 800, (1.0, 0.96, 0.90))
    return scene


def keyframe_matrix(obj, frame: int, mat: Matrix):
    loc, rot, scale = mat.decompose()
    obj.location = loc
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = rot
    obj.scale = scale
    obj.keyframe_insert(data_path="location", frame=frame)
    obj.keyframe_insert(data_path="rotation_quaternion", frame=frame)


def keyframe_hidden_before(obj, show_frame: int):
    """Hide cleanly until just before entry so parts don't hover cluttering early acts."""
    if obj.animation_data is None:
        obj.animation_data_create()
    if show_frame > 1:
        obj.hide_render = True
        obj.hide_viewport = True
        obj.keyframe_insert(data_path="hide_render", frame=1)
        obj.keyframe_insert(data_path="hide_viewport", frame=1)
        obj.keyframe_insert(data_path="hide_render", frame=show_frame - 1)
        obj.keyframe_insert(data_path="hide_viewport", frame=show_frame - 1)
    obj.hide_render = False
    obj.hide_viewport = False
    obj.keyframe_insert(data_path="hide_render", frame=show_frame)
    obj.keyframe_insert(data_path="hide_viewport", frame=show_frame)
    obj.keyframe_insert(data_path="hide_render", frame=TOTAL_FRAMES)
    obj.keyframe_insert(data_path="hide_viewport", frame=TOTAL_FRAMES)


def animate_slide(obj, m_final: Matrix, offset_world: Vector, f_start: int, f_end: int):
    keyframe_hidden_before(obj, max(1, f_start - 1))
    m_start = Matrix.Translation(offset_world) @ m_final
    keyframe_matrix(obj, 1, m_start)
    for f in range(f_start, f_end + 1):
        t = ease_in_out_cubic((f - f_start) / max(f_end - f_start, 1))
        m_cur = Matrix.Translation(offset_world * (1.0 - t)) @ m_final
        keyframe_matrix(obj, f, m_cur)
    keyframe_matrix(obj, TOTAL_FRAMES, m_final)


def camera_pose_for_frame(f: int):
    """Smooth 4-act camera choreography tracking each assembly step."""
    # Act 1 (f 1..38): Base close-up 3/4 view showing monolithic plinth & closed-top dovetails
    p_base = Vector((360.0, -400.0, 235.0))
    t_base = Vector((0.0, 0.0, 22.0))

    # Act 2 (f 39..78): Pull back & pan up along 10-deg growing tower
    p_tow_end = Vector((-760.0, 1080.0, 680.0))
    t_tow_end = Vector((0.0, -45.0, 560.0))

    # Act 3 (f 79..118): Mid-tower front 3/4 closeup highlighting alternating solid-top shelves
    p_shelf_a = Vector((-380.0, 540.0, 520.0))
    t_shelf_a = Vector((0.0, 30.0, 440.0))
    p_shelf_b = Vector((360.0, 560.0, 720.0))
    t_shelf_b = Vector((0.0, 20.0, 610.0))

    # Act 4 (f 119..144): Hero reveal orbit (-35 deg -> +30 deg yaw)
    r_hero = 2280.0
    z_hero = 830.0
    t_hero = Vector((0.0, -30.0, 560.0))

    def hero_pos(yaw_deg: float) -> Vector:
        a = math.radians(yaw_deg)
        return Vector((r_hero * math.sin(a), r_hero * math.cos(a), z_hero))

    if f <= 36:
        # Subtle drift around base during drop-in
        s = ease_in_out_cubic((f - 1) / 35.0)
        return p_base.lerp(Vector((310.0, 370.0, 255.0)), s * 0.85), t_base
    elif f <= 48:
        # Transition from base up to tower tracking start
        s = (f - 36) / 12.0
        p0 = Vector((310.0, 370.0, 255.0))
        p_t0 = Vector((-540.0, 780.0, 430.0))
        return lerp_vec(p0, p_t0, s), lerp_vec(t_base, Vector((0.0, 0.0, 240.0)), s)
    elif f <= 78:
        # Track tower segments cascading upward
        s = (f - 48) / 30.0
        return lerp_vec(Vector((-540.0, 780.0, 430.0)), p_tow_end, s), lerp_vec(Vector((0.0, 0.0, 240.0)), t_tow_end, s)
    elif f <= 86:
        s = (f - 78) / 8.0
        return lerp_vec(p_tow_end, p_shelf_a, s), lerp_vec(t_tow_end, t_shelf_a, s)
    elif f <= 116:
        # Sweep gently across front face as 22 alternating shelves glide flush
        s = (f - 86) / 30.0
        return lerp_vec(p_shelf_a, p_shelf_b, s), lerp_vec(t_shelf_a, t_shelf_b, s)
    elif f <= 126:
        s = (f - 116) / 10.0
        return lerp_vec(p_shelf_b, hero_pos(-35.0), s), lerp_vec(t_shelf_b, t_hero, s)
    else:
        s = (f - 126) / float(TOTAL_FRAMES - 126)
        yaw = -35.0 + 65.0 * ease_in_out_cubic(s)
        return hero_pos(yaw), t_hero


def main():
    args = parse_args()
    clear_scene()
    scene = setup_scene(args.engine, args.samples)

    mat_floor = make_material("StudioFloor", (0.76, 0.78, 0.81), roughness=0.75)
    bpy.ops.mesh.primitive_plane_add(size=10000, location=(0, 0, -0.1))
    floor = bpy.context.active_object
    floor.name = "StudioFloor"
    floor.data.materials.append(mat_floor)

    mat_base = make_material("MatteCharcoalPLA", (0.11, 0.13, 0.16), roughness=0.48)
    mat_base_accent = make_material("SlateGrayPLA", (0.19, 0.23, 0.28), roughness=0.45)
    mat_tower_a = make_material("TowerDarkSlate", (0.16, 0.20, 0.25), roughness=0.42)
    mat_tower_b = make_material("TowerSteelGray", (0.24, 0.29, 0.35), roughness=0.42)
    mat_shelf_r = make_material("RightLipOrange", (0.90, 0.36, 0.06), roughness=0.35)
    mat_shelf_l = make_material("LeftLipTeal", (0.12, 0.56, 0.52), roughness=0.35)

    # ------------------------------------------------------------------
    # Act 1: 5-Piece 320 mm Hollow Circular Base
    # ------------------------------------------------------------------
    base_hub = import_stl(STL_DIR / "base_center_hub.stl", "Base_Center_Hub", mat_base)
    m_sr = Euler((0, 0, math.radians(-90.0)), "XYZ").to_matrix().to_4x4() @ Matrix.Translation((0.0, -128.0, 0.0))
    side_r = import_stl(STL_DIR / "base_side_junction.stl", "Base_Side_Right", mat_base_accent)
    m_sl = Euler((0, 0, math.radians(180.0)), "XYZ").to_matrix().to_4x4() @ m_sr
    side_l = duplicate_obj(side_r, "Base_Side_Left", mat_base_accent)
    m_af = Matrix.Translation((0.0, 124.5, 0.0))
    arc_f = import_stl(STL_DIR / "base_hollow_arc.stl", "Base_Arc_Front", mat_base)
    m_ar = Euler((0, 0, math.radians(180.0)), "XYZ").to_matrix().to_4x4() @ m_af
    arc_r = duplicate_obj(arc_f, "Base_Arc_Rear", mat_base)

    keyframe_matrix(base_hub, 1, Matrix.Identity(4))
    keyframe_matrix(base_hub, TOTAL_FRAMES, Matrix.Identity(4))
    drop_z = Vector((0.0, 0.0, 52.0))
    animate_slide(side_r, m_sr, drop_z, 4, 18)
    animate_slide(side_l, m_sl, drop_z, 4, 18)
    animate_slide(arc_f, m_af, drop_z, 19, 34)
    animate_slide(arc_r, m_ar, drop_z, 19, 34)

    # ------------------------------------------------------------------
    # Act 2: 6-Segment Tower Cascade along 10-deg Tower Axis
    # ------------------------------------------------------------------
    tower_axis_world = (Euler((math.radians(TILT_DEG), 0.0, 0.0), "XYZ").to_matrix() @ Vector((0.0, 0.0, 1.0))).normalized()
    tower_drop = tower_axis_world * 120.0

    proto_seg = import_stl(STL_DIR / "tower_segment.stl", "Tower_Seg_0", mat_tower_a)
    proto_top = import_stl(STL_DIR / "tower_top.stl", "Tower_Top_5", mat_tower_b)
    for s in range(N_SEGMENTS):
        m_seg = M_TOWER_BASE @ Matrix.Translation((0.0, 0.0, s * SEG_LEN)) @ M_PRINT_TO_LOCAL_TOWER
        if s == 0:
            obj = proto_seg
        elif s < N_SEGMENTS - 1:
            obj = duplicate_obj(proto_seg, f"Tower_Seg_{s}", mat_tower_a if s % 2 == 0 else mat_tower_b)
        else:
            obj = proto_top
        f0 = 38 + s * 6
        animate_slide(obj, m_seg, tower_drop, f0, f0 + 10)

    # ------------------------------------------------------------------
    # Act 3: 22 Alternating Solid Flat-Top U-Shelves Glide Flush
    # ------------------------------------------------------------------
    shelf_normal_world = (Euler((math.radians(TILT_DEG), 0.0, 0.0), "XYZ").to_matrix() @ Vector((0.0, 1.0, 0.0))).normalized()
    shelf_slide = shelf_normal_world * 125.0

    proto_shelf_r = import_stl(STL_DIR / "u_shelf_right_lip.stl", "UShelf_R_00", mat_shelf_r)
    proto_shelf_l = import_stl(STL_DIR / "u_shelf_left_lip.stl", "UShelf_L_00", mat_shelf_l)
    used_l = used_r = False
    for idx, k in enumerate(SHELF_ROWS):
        lip_left = (idx % 2 == 0)
        z_shelf = HOLE_PITCH / 2.0 - HOLE_H_CUT / 2.0 + k * HOLE_PITCH
        m_shelf = M_TOWER_BASE @ Matrix.Translation((0.0, TOWER_DEPTH / 2.0, z_shelf))
        if lip_left:
            if not used_l:
                sobj = proto_shelf_l; used_l = True
            else:
                sobj = duplicate_obj(proto_shelf_l, f"UShelf_L_k{k:02d}", mat_shelf_l)
            sobj.name = f"UShelf_L_k{k:02d}"
        else:
            if not used_r:
                sobj = proto_shelf_r; used_r = True
            else:
                sobj = duplicate_obj(proto_shelf_r, f"UShelf_R_k{k:02d}", mat_shelf_r)
            sobj.name = f"UShelf_R_k{k:02d}"

        f0 = int(round(79 + idx * 1.25))
        animate_slide(sobj, m_shelf, shelf_slide, f0, f0 + 9)

    # ------------------------------------------------------------------
    # Camera Choreography
    # ------------------------------------------------------------------
    cam_d = bpy.data.cameras.new("AnimCam")
    cam_d.lens = 36.0
    cam_d.clip_start = 5.0
    cam_d.clip_end = 15000.0
    cam = bpy.data.objects.new("AnimCam", cam_d)
    bpy.context.collection.objects.link(cam)
    scene.camera = cam

    for f in range(1, TOTAL_FRAMES + 1):
        loc, tgt = camera_pose_for_frame(f)
        cam.location = loc
        cam.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert(data_path="location", frame=f)
        cam.keyframe_insert(data_path="rotation_euler", frame=f)

    # Test single frame mode
    if args.test_frame > 0:
        f = args.test_frame
        scene.frame_set(f)
        out = RENDERS_DIR / f"anim_test_frame_{f:04d}.png"
        scene.render.filepath = str(out)
        bpy.ops.render.render(write_still=True)
        print("TEST_FRAME_SAVED:", out, "engine=", args.engine)
        return

    # Save animated .blend and export .glb
    blend_path = BLENDER_DIR / "assembly_clip_together.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    if not args.skip_export:
        bpy.ops.wm.open_mainfile(filepath=str(blend_path))
        for o in list(bpy.data.objects):
            if o.name == "StudioFloor" or o.type in ("LIGHT", "CAMERA"):
                bpy.data.objects.remove(o, do_unlink=True)
        bpy.ops.export_scene.gltf(
            filepath=str(BLENDER_DIR / "assembly_clip_together.glb"),
            export_format="GLB",
            export_yup=True,
            export_animations=True,
        )
        bpy.ops.wm.open_mainfile(filepath=str(blend_path))

    # Render full sequence
    scene = bpy.context.scene
    scene.render.filepath = str(FRAMES_DIR / "frame_")
    bpy.ops.render.render(animation=True)
    print("ANIM_RENDER_COMPLETE:", FRAMES_DIR)


if __name__ == "__main__":
    main()
