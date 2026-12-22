#!/usr/bin/env python3
"""
Photorealistic Blender 5.3.1 Cycles Metal Assembly Instruction Video (v3):
  - Sunlit wide-plank natural oak floor (open room for 360-deg orbits)
  - All-black Matte PLA throughout (print any section in the color you prefer):
      * Base & Tower: Matte Black PLA (#0d0e11) + Graphite Black PLA (#181a20)
      * Left-Lip & Right-Lip U-Shelves: Matte Black PLA (#101216)
  - 360 frames @ 24 fps = 15.0 s (4 deliberate photoreal acts):
      Act 1 (f   1.. 84): Base drop-in close-up on sunlit oak floor
      Act 2 (f  85..174): Rear-3/4 close-up of 52 mm twin dovetail + 6-seg stack
      Act 3 (f 175..264): Close-up of alternating black solid U-shelves sliding flush
      Act 4 (f 265..360): Real multi-part CDs glide onto rack + hero reveal orbit

Usage:
  blender -b -P scripts/render_instruction_video.py -- --test-frame 200 --res 1120x840 --samples 20
  blender -b -P scripts/render_instruction_video.py -- --res 960x720 --samples 16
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
# Representative 22 alternating shelves + real CDs loaded cleanly onto them in Act 4!
ACT_SHELF_INDICES = [0, 2, 4, 6, 8, 11, 13, 15, 18, 20, 22, 25, 27, 29, 31, 34, 37, 40, 43, 46, 50, 54]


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
    p.add_argument("--res", default="1120x840")
    p.add_argument("--samples", type=int, default=20)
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
    # Act 1 (1..84): Base close-up on sunlit oak floor (wider r=640 for 400mm OD ring!)
    if f <= 84:
        s = ease_in_out_cubic((f - 1) / 83.0)
        yaw = 135.0 - 75.0 * s
        return polar_pos(640.0, yaw, 285.0), Vector((0.0, 0.0, 24.0))

    # Act 2 (85..174): Rear-3/4 close-up on monolithic plinth -> pull back up 6 segments
    p_plinth = Vector((360.0, -390.0, 230.0))
    t_plinth = Vector((0.0, 4.0, 120.0))
    p_rear_hi = Vector((620.0, -880.0, 680.0))
    t_rear_hi = Vector((0.0, -25.0, 530.0))
    if f <= 94:
        s = (f - 84) / 10.0
        return lerp_vec(polar_pos(640.0, 60.0, 285.0), p_plinth, s), lerp_vec(Vector((0.0, 0.0, 24.0)), t_plinth, s)
    elif f <= 122:
        s = ease_in_out_cubic((f - 94) / 28.0)
        return p_plinth.lerp(Vector((300.0, -380.0, 240.0)), s), t_plinth
    elif f <= 174:
        s = (f - 122) / 52.0
        return lerp_vec(Vector((300.0, -380.0, 240.0)), p_rear_hi, s), lerp_vec(t_plinth, t_rear_hi, s)

    # Act 3 (175..264): Front-left close-up centered on alternating black solid U-shelves rows 0..4 -> ascending wave
    p_sh_low = Vector((-340.0, 410.0, 235.0))
    t_sh_low = Vector((0.0, 40.0, 118.0))
    p_sh_hi = Vector((350.0, 540.0, 760.0))
    t_sh_hi = Vector((0.0, 15.0, 620.0))
    if f <= 188:
        s = (f - 174) / 14.0
        return lerp_vec(p_rear_hi, p_sh_low, s), lerp_vec(t_rear_hi, t_sh_low, s)
    elif f <= 224:
        s = ease_in_out_cubic((f - 188) / 36.0)
        return p_sh_low.lerp(Vector((-320.0, 430.0, 285.0)), s), t_sh_low.lerp(Vector((0.0, 35.0, 175.0)), s)
    elif f <= 264:
        s = (f - 224) / 40.0
        return lerp_vec(Vector((-320.0, 430.0, 285.0)), p_sh_hi, s), lerp_vec(Vector((0.0, 35.0, 175.0)), t_sh_hi, s)

    # Act 4 (265..360): Real CDs glide onto rack -> slow hero reveal orbit showcasing loaded stand!
    t_hero = Vector((0.0, -10.0, 580.0))
    if f <= 284:
        s = (f - 264) / 20.0
        return lerp_vec(p_sh_hi, polar_pos(2240.0, -38.0, 800.0), s), lerp_vec(t_sh_hi, t_hero, s)
    else:
        s = ease_in_out_cubic((f - 284) / float(TOTAL_FRAMES - 284))
        yaw = -38.0 + 76.0 * s  # smooth front-left -> front -> front-right hero showcase
        return polar_pos(2240.0, yaw, 800.0), t_hero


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

    # Open sunlit oak room so 360-deg rear-3/4 shots never hit a close wall
    lib.build_architectural_room(include_close_wall=False)
    lib.setup_sunlit_studio_lighting(scene, world_strength=0.68)

    # All-black Matte PLA (users can print any section in whatever color they prefer)
    mat_black = lib.make_pla_material("MatteBlackPLA", lib.hex_to_linear("#0d0e11"), roughness=0.44, layer_strength=0.05)
    mat_graphite = lib.make_pla_material("GraphiteBlackPLA", lib.hex_to_linear("#181a20"), roughness=0.42, layer_strength=0.045)
    mat_shelf_black = lib.make_pla_material("MatteBlackPLA_Shelf", lib.hex_to_linear("#101216"), roughness=0.40, layer_strength=0.045)

    mat_acrylic, mat_tray, mat_disc, art_sets = lib.make_cd_materials()

    # Act 1: 7-Piece 400 mm OD Anti-Tipping Hollow Base (f 1..84)
    base_objs = lib.assemble_400mm_base(mat_black, mat_graphite, mat_black)
    base_hub, side_r, side_l = base_objs[0], base_objs[1], base_objs[2]
    arcs = base_objs[3:]

    keyframe_matrix(base_hub, 1, Matrix.Identity(4))
    keyframe_matrix(base_hub, TOTAL_FRAMES, Matrix.Identity(4))
    drop_z = Vector((0.0, 0.0, 72.0))
    animate_slide(side_r, side_r.matrix_world.copy(), drop_z, 10, 34, show_early=5)
    animate_slide(side_l, side_l.matrix_world.copy(), drop_z, 10, 34, show_early=5)
    for i, aobj in enumerate(arcs):
        f0 = 38 + i * 4
        animate_slide(aobj, aobj.matrix_world.copy(), drop_z, f0, f0 + 20, show_early=f0 - 4)

    # Act 2: 6-Segment Tower Cascade (f 85..174)
    tower_axis = (Euler((math.radians(lib.TILT_DEG), 0.0, 0.0), "XYZ").to_matrix() @ Vector((0.0, 0.0, 1.0))).normalized()
    tower_drop = tower_axis * 135.0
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

    # Act 3: All-black solid U-shelves + Act 4 Real CDs!
    shelf_normal = (Euler((math.radians(lib.TILT_DEG), 0.0, 0.0), "XYZ").to_matrix() @ Vector((0.0, 1.0, 0.0))).normalized()
    shelf_slide = shelf_normal * 135.0
    cd_slide = shelf_normal * 165.0

    proto_l = lib.import_stl(STL_DIR / "u_shelf_left_lip.stl", "UShelf_L_00", mat_shelf_black)
    proto_r = lib.import_stl(STL_DIR / "u_shelf_right_lip.stl", "UShelf_R_00", mat_shelf_black)
    used_l = used_r = False

    for pos, disc_idx in enumerate(ACT_SHELF_INDICES):
        k, span, kind, (w, d, h) = lib.DISC_SPECS[disc_idx]
        lip_left = (pos % 2 == 0)
        z_shelf = lib.HOLE_PITCH / 2.0 - lib.HOLE_H_CUT / 2.0 + k * lib.HOLE_PITCH
        m_shelf = lib.M_TOWER_BASE @ Matrix.Translation((0.0, lib.TOWER_DEPTH / 2.0, z_shelf))

        if lip_left:
            sobj = proto_l if not used_l else lib.duplicate_obj(proto_l, f"UShelf_L_k{k:02d}", mat_shelf_black)
            used_l = True
            sobj.name = f"UShelf_L_k{k:02d}"
            x_center = -lib.SHELF_LIP_X + w / 2.0 + 0.3
        else:
            sobj = proto_r if not used_r else lib.duplicate_obj(proto_r, f"UShelf_R_k{k:02d}", mat_shelf_black)
            used_r = True
            sobj.name = f"UShelf_R_k{k:02d}"
            x_center = lib.SHELF_LIP_X - w / 2.0 - 0.3

        if pos < 4:
            sf0 = 178 + pos * 9
            animate_slide(sobj, m_shelf, shelf_slide, sf0, sf0 + 20, show_early=175 if pos == 0 else sf0 - 3)
        else:
            sf0 = int(round(218 + (pos - 4) * 2.0))
            animate_slide(sobj, m_shelf, shelf_slide, sf0, sf0 + 12, show_early=sf0 - 3)

        # Act 4: Real multi-part Regular Standard CD Jewel Case slides smoothly onto each bracket!
        y_center = d / 2.0
        z_center = lib.SHELF_THICKNESS + h / 2.0 + 0.05
        m_disc = m_shelf @ Matrix.Translation((x_center, y_center, z_center))
        mc, ms, me = art_sets[disc_idx % len(art_sets)]
        cd_root = lib.build_real_cd_assembly(
            f"AnimCD_{pos:02d}_{kind}", kind, (w, d, h), m_disc,
            mc, ms, me, mat_acrylic, mat_tray, mat_disc,
            pull_out=(pos in (9, 13)), clear_tray=(pos % 4 == 1),
        )
        cf0 = int(round(268 + pos * 1.9))
        animate_slide(cd_root, m_disc, cd_slide, cf0, cf0 + 14, show_early=cf0 - 2)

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
        f = args.test_frame
        scene.frame_set(f)
        out = RENDERS_DIR / f"instr_cycles_test_{f:04d}.png"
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
