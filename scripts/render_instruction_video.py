#!/usr/bin/env python3
"""
Photorealistic Blender 5.3.1 Cycles Metal Assembly Instruction Video (v5.0):
  - All-Black Matte PLA on sunlit wide-plank oak floor
  - 360 frames @ 24 fps = 15.0 s (zero audio):
      Act 1 (f   1.. 84): 5-piece 332 mm gravity-locked base assembly
      Act 2 (f  85..174): 6-segment 96x26 mm 5-deg detent-dovetail tower stack
      Act 3 (f 175..264): Centered DVD/Blu-ray & CD U-shelves sliding into airy 23 mm slots
      Act 4 (f 265..360): Spine-out DVDs, Blu-rays & CDs glide in dead-center down X = 0
"""
import argparse
import math
import sys
from pathlib import Path

import bpy
from mathutils import Euler, Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import photoreal_scene_lib as lib

ROOT = lib.ROOT
STL_DIR = lib.STL_DIR
RENDERS_DIR = lib.RENDERS_DIR
FRAMES_DIR = RENDERS_DIR / "instr_frames"
BLENDER_DIR = ROOT / "blender"
FRAMES_DIR.mkdir(parents=True, exist_ok=True)
BLENDER_DIR.mkdir(parents=True, exist_ok=True)

TOTAL_FRAMES = 360
# Representative 22 indices across DISC_SPECS (lower DVDs, mid Blu-rays, upper CDs!)
ACT_SHELF_INDICES = [0, 2, 4, 6, 8, 10, 12, 13, 15, 17, 19, 21, 23, 25, 27, 29, 31, 33, 35, 37, 39, 40]


def ease_in_out_cubic(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 4.0 * t * t * t if t < 0.5 else 1.0 - ((-2.0 * t + 2.0) ** 3) / 2.0


def lerp_vec(a: Vector, b: Vector, t: float) -> Vector:
    return a.lerp(b, ease_in_out_cubic(t))


def polar_pos(radius: float, yaw_deg: float, z: float) -> Vector:
    a = math.radians(yaw_deg)
    return Vector((radius * math.sin(a), radius * math.cos(a), z))


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--test-frame", type=int, default=0)
    p.add_argument("--frame-start", type=int, default=1)
    p.add_argument("--res", default="960x720")
    p.add_argument("--samples", type=int, default=14)
    p.add_argument("--skip-blend", action="store_true")
    return p.parse_args(argv)


def keyframe_matrix(obj, frame: int, mat: Matrix):
    loc, rot, scale = mat.decompose()
    obj.location = loc
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = rot
    obj.scale = scale
    obj.keyframe_insert(data_path="location", frame=frame)
    obj.keyframe_insert(data_path="rotation_quaternion", frame=frame)


def keyframe_visibility_recursive(obj, show_frame: int):
    targets = [obj] + list(obj.children_recursive)
    for t in targets:
        if t.animation_data is None:
            t.animation_data_create()
        if show_frame > 1:
            t.hide_render = True
            t.hide_viewport = True
            t.keyframe_insert(data_path="hide_render", frame=1)
            t.keyframe_insert(data_path="hide_viewport", frame=1)
            t.keyframe_insert(data_path="hide_render", frame=show_frame - 1)
            t.keyframe_insert(data_path="hide_viewport", frame=show_frame - 1)
        t.hide_render = False
        t.hide_viewport = False
        t.keyframe_insert(data_path="hide_render", frame=show_frame)
        t.keyframe_insert(data_path="hide_viewport", frame=show_frame)
        t.keyframe_insert(data_path="hide_render", frame=TOTAL_FRAMES)
        t.keyframe_insert(data_path="hide_viewport", frame=TOTAL_FRAMES)


def animate_slide(obj, m_final: Matrix, offset_world: Vector, f_start: int, f_end: int, show_early: int = 0):
    show_f = max(1, show_early if show_early > 0 else f_start - 3)
    keyframe_visibility_recursive(obj, show_f)
    m_start = Matrix.Translation(offset_world) @ m_final
    keyframe_matrix(obj, 1, m_start)
    if show_f < f_start:
        keyframe_matrix(obj, show_f, m_start)
        keyframe_matrix(obj, f_start, m_start)
    for f in range(f_start, f_end + 1):
        t = ease_in_out_cubic((f - f_start) / max(f_end - f_start, 1))
        keyframe_matrix(obj, f, Matrix.Translation(offset_world * (1.0 - t)) @ m_final)
    keyframe_matrix(obj, TOTAL_FRAMES, m_final)


def camera_pose_for_frame(f: int):
    # Act 1 (1..84): Original 400 mm 7-piece base close-up
    if f <= 84:
        s = ease_in_out_cubic((f - 1) / 83.0)
        yaw = 135.0 - 75.0 * s
        return polar_pos(640.0, yaw, 285.0), Vector((0.0, 0.0, 24.0))

    # Act 2 (85..174): Plinth & 6-deg detent-dovetail stack
    p_plinth = Vector((360.0, -400.0, 235.0))
    t_plinth = Vector((0.0, 5.0, 120.0))
    p_rear_hi = Vector((620.0, -880.0, 675.0))
    t_rear_hi = Vector((0.0, -25.0, 530.0))
    if f <= 94:
        s = (f - 84) / 10.0
        return lerp_vec(polar_pos(640.0, 60.0, 285.0), p_plinth, s), lerp_vec(Vector((0.0, 0.0, 24.0)), t_plinth, s)
    elif f <= 122:
        s = ease_in_out_cubic((f - 94) / 28.0)
        return p_plinth.lerp(Vector((280.0, -350.0, 230.0)), s), t_plinth
    elif f <= 174:
        s = (f - 122) / 52.0
        return lerp_vec(Vector((280.0, -350.0, 230.0)), p_rear_hi, s), lerp_vec(t_plinth, t_rear_hi, s)

    # Act 3 (175..264): Centered DVD/Blu-ray & CD U-shelves sliding into airy 23 mm slots
    p_sh_low = Vector((-330.0, 420.0, 235.0))
    t_sh_low = Vector((0.0, 40.0, 125.0))
    p_sh_hi = Vector((340.0, 540.0, 750.0))
    t_sh_hi = Vector((0.0, 15.0, 610.0))
    if f <= 188:
        s = (f - 174) / 14.0
        return lerp_vec(p_rear_hi, p_sh_low, s), lerp_vec(t_rear_hi, t_sh_low, s)
    elif f <= 224:
        s = ease_in_out_cubic((f - 188) / 36.0)
        return p_sh_low.lerp(Vector((-310.0, 440.0, 295.0)), s), t_sh_low.lerp(Vector((0.0, 35.0, 195.0)), s)
    elif f <= 264:
        s = (f - 224) / 40.0
        return lerp_vec(Vector((-310.0, 440.0, 295.0)), p_sh_hi, s), lerp_vec(Vector((0.0, 35.0, 195.0)), t_sh_hi, s)

    # Act 4 (265..360): Spine-centered DVDs, Blu-rays & CDs glide in -> hero front orbit
    t_hero = Vector((0.0, -5.0, 565.0))
    if f <= 284:
        s = (f - 264) / 20.0
        return lerp_vec(p_sh_hi, polar_pos(2180.0, -34.0, 780.0), s), lerp_vec(t_sh_hi, t_hero, s)
    else:
        s = ease_in_out_cubic((f - 284) / float(TOTAL_FRAMES - 284))
        yaw = -34.0 + 68.0 * s
        return polar_pos(2180.0, yaw, 780.0), t_hero


def main():
    args = parse_args()
    res_x, res_y = map(int, args.res.lower().split("x"))

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    lib.configure_cycles(scene, res_x=res_x, res_y=res_y, samples=args.samples)
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.03
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 4
    scene.frame_start = max(1, args.frame_start)
    scene.frame_end = TOTAL_FRAMES
    scene.render.fps = 24

    lib.build_architectural_room(include_close_wall=False)
    lib.setup_sunlit_studio_lighting(scene, world_strength=0.68)

    mat_black = lib.make_pla_material("MatteBlackPLA", lib.hex_to_linear("#0d0e11"), roughness=0.44, layer_strength=0.05)
    mat_graphite = lib.make_pla_material("GraphiteBlackPLA", lib.hex_to_linear("#181a20"), roughness=0.42, layer_strength=0.045)
    mat_shelf_black = lib.make_pla_material("MatteBlackPLA_Shelf", lib.hex_to_linear("#101216"), roughness=0.40, layer_strength=0.045)
    mat_acrylic, mat_tray, mat_disc, art_sets = lib.make_cd_materials()

    # Act 1: Original 400 mm 7-piece base (hub + 2 side junctions + 4 outer arcs)
    base_objs = lib.assemble_v5_base(mat_black, mat_graphite, mat_black)
    base_hub, side_r, side_l, arc0, arc1, arc2, arc3 = base_objs
    keyframe_matrix(base_hub, 1, Matrix.Identity(4))
    keyframe_matrix(base_hub, TOTAL_FRAMES, Matrix.Identity(4))
    drop_z = Vector((0.0, 0.0, 72.0))
    animate_slide(side_r, side_r.matrix_world.copy(), drop_z, 8, 30, show_early=4)
    animate_slide(side_l, side_l.matrix_world.copy(), drop_z, 8, 30, show_early=4)
    animate_slide(arc0, arc0.matrix_world.copy(), drop_z, 34, 56, show_early=30)
    animate_slide(arc1, arc1.matrix_world.copy(), drop_z, 40, 62, show_early=36)
    animate_slide(arc2, arc2.matrix_world.copy(), drop_z, 46, 68, show_early=42)
    animate_slide(arc3, arc3.matrix_world.copy(), drop_z, 52, 74, show_early=48)

    # Act 2: 6-segment 96x26 mm tower stack
    tower_axis = (Euler((math.radians(lib.TILT_DEG), 0.0, 0.0), "XYZ").to_matrix() @ Vector((0.0, 0.0, 1.0))).normalized()
    tower_drop = tower_axis * 130.0
    proto_seg = lib.import_stl(STL_DIR / "tower_segment.stl", "Tower_Seg_0", mat_graphite)
    proto_top = lib.import_stl(STL_DIR / "tower_top.stl", "Tower_Top_5", mat_black)
    for s in range(lib.N_SEGMENTS):
        m_seg = lib.M_TOWER_BASE @ Matrix.Translation((0.0, 0.0, s * lib.SEG_LEN)) @ lib.M_PRINT_TO_LOCAL_TOWER
        if s == 0:
            animate_slide(proto_seg, m_seg, tower_drop, 88, 118, show_early=84)
        elif s < lib.N_SEGMENTS - 1:
            obj = lib.duplicate_obj(proto_seg, f"Tower_Seg_{s}", mat_black if s % 2 == 1 else mat_graphite)
            f0 = 120 + (s - 1) * 9
            animate_slide(obj, m_seg, tower_drop, f0, f0 + 14, show_early=f0 - 3)
        else:
            f0 = 120 + (s - 1) * 9
            animate_slide(proto_top, m_seg, tower_drop, f0, f0 + 14, show_early=f0 - 3)

    # Act 3 & Act 4: Spine-centered DVD/Blu-ray & CD U-shelves + media cases
    shelf_normal = (Euler((math.radians(lib.TILT_DEG), 0.0, 0.0), "XYZ").to_matrix() @ Vector((0.0, 1.0, 0.0))).normalized()
    shelf_slide = shelf_normal * 135.0
    cd_slide = shelf_normal * 165.0

    proto_cd_l = lib.import_stl(STL_DIR / "u_shelf_left_lip.stl", "UShelf_CD_L", mat_shelf_black)
    proto_cd_r = lib.import_stl(STL_DIR / "u_shelf_right_lip.stl", "UShelf_CD_R", mat_shelf_black)
    proto_dvd_l = lib.import_stl(STL_DIR / "u_shelf_dvd_left_lip.stl", "UShelf_DVD_L", mat_shelf_black)
    proto_dvd_r = lib.import_stl(STL_DIR / "u_shelf_dvd_right_lip.stl", "UShelf_DVD_R", mat_shelf_black)
    used = {"cd_l": False, "cd_r": False, "dvd_l": False, "dvd_r": False}

    for pos, disc_idx in enumerate(ACT_SHELF_INDICES):
        k, span, kind, (w, d, h) = lib.DISC_SPECS[disc_idx]
        lip_left = (pos % 2 == 0)
        is_dvd = lib.is_dvd_shelf_kind(kind)
        z_shelf = lib.HOLE_PITCH / 2.0 - lib.HOLE_H_CUT / 2.0 + k * lib.HOLE_PITCH
        m_shelf = lib.M_TOWER_BASE @ Matrix.Translation((0.0, lib.TOWER_DEPTH / 2.0, z_shelf))

        key = f"{'dvd' if is_dvd else 'cd'}_{'l' if lip_left else 'r'}"
        proto = {"cd_l": proto_cd_l, "cd_r": proto_cd_r, "dvd_l": proto_dvd_l, "dvd_r": proto_dvd_r}[key]
        sobj = proto if not used[key] else lib.duplicate_obj(proto, f"UShelf_{key}_k{k:02d}", mat_shelf_black)
        used[key] = True
        sobj.name = f"UShelf_{key}_k{k:02d}"

        if pos < 4:
            sf0 = 178 + pos * 9
            animate_slide(sobj, m_shelf, shelf_slide, sf0, sf0 + 20, show_early=175 if pos == 0 else sf0 - 3)
        else:
            sf0 = int(round(218 + (pos - 4) * 2.0))
            animate_slide(sobj, m_shelf, shelf_slide, sf0, sf0 + 12, show_early=sf0 - 3)

        x_center = lib.centered_x_for_case(kind, w, lip_left)
        m_disc = m_shelf @ Matrix.Translation((x_center, d / 2.0, lib.SHELF_THICKNESS + h / 2.0 + 0.05))
        mc, ms, me = art_sets[disc_idx % len(art_sets)]
        cd_root = lib.build_real_cd_assembly(
            f"AnimMedia_{pos:02d}_{kind}", kind, (w, d, h), m_disc,
            mc, ms, me, mat_acrylic, mat_tray, mat_disc,
            pull_out=(pos in (9, 14)), clear_tray=(pos % 4 == 1),
        )
        cf0 = int(round(268 + pos * 1.9))
        animate_slide(cd_root, m_disc, cd_slide, cf0, cf0 + 14, show_early=cf0 - 2)

    for key, proto in (("cd_l", proto_cd_l), ("cd_r", proto_cd_r), ("dvd_l", proto_dvd_l), ("dvd_r", proto_dvd_r)):
        if not used[key]:
            bpy.data.objects.remove(proto, do_unlink=True)

    cam_d = bpy.data.cameras.new("InstrCam")
    cam = bpy.data.objects.new("InstrCam", cam_d)
    bpy.context.collection.objects.link(cam)
    scene.camera = cam

    for f in range(1, TOTAL_FRAMES + 1):
        loc, tgt = camera_pose_for_frame(f)
        cam.location = loc
        cam.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = 36.0
        cam.data.clip_start = 5.0
        cam.data.clip_end = 15000.0
        cam.keyframe_insert(data_path="location", frame=f)
        cam.keyframe_insert(data_path="rotation_euler", frame=f)

    if args.test_frame > 0:
        scene.frame_set(args.test_frame)
        out = RENDERS_DIR / f"instr_cycles_test_{args.test_frame:04d}.png"
        scene.render.filepath = str(out)
        bpy.ops.render.render(write_still=True)
        print("TEST_FRAME_SAVED:", out)
        return

    if not args.skip_blend:
        bpy.ops.file.pack_all()
        bpy.ops.wm.save_as_mainfile(filepath=str(BLENDER_DIR / "assembly_instructions.blend"))

    scene.render.filepath = str(FRAMES_DIR / "frame_")
    bpy.ops.render.render(animation=True)
    print("CYCLES_INSTR_FRAMES_COMPLETE:", FRAMES_DIR)


if __name__ == "__main__":
    main()
