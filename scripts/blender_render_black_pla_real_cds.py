#!/usr/bin/env python3
"""
Photorealistic Cycles Metal Renders (v5.0 Spine-Centered Architectural Edition):
  - All-Black Matte PLA 3.79 ft Tower on Compact 332 mm 5-Piece Circular Base
  - Spine-out DVDs, Blu-rays, and ISO CD Jewel Cases aligned dead-center down X = 0
  - Airy 23.0 mm universal slot spacing (19.0 mm clear breathing room)
  - Exports standalone blender/standard_cd_jewel_case.glb
"""
import math
import random
from pathlib import Path
import sys

import bpy
from mathutils import Euler, Matrix

sys.path.insert(0, str(Path(__file__).resolve().parent))
import photoreal_scene_lib as lib

ROOT = lib.ROOT
STL_DIR = lib.STL_DIR
RENDERS_DIR = lib.RENDERS_DIR
BLENDER_DIR = ROOT / "blender"
RENDERS_DIR.mkdir(parents=True, exist_ok=True)
BLENDER_DIR.mkdir(parents=True, exist_ok=True)


def export_standalone_jewel_case_glb(mat_acrylic, mat_tray, mat_disc, art_set):
    bpy.ops.object.select_all(action="DESELECT")
    mc, ms, me = art_set
    root = lib.build_real_cd_assembly(
        "StandardJewelCase_Export", "StdJewel", (125.0, 142.0, 10.4), Matrix.Identity(4),
        mc, ms, me, mat_acrylic, mat_tray, mat_disc,
        pull_out=True, clear_tray=False, open_lid_deg=0.0, include_disc=True,
    )
    objs = [root] + list(root.children_recursive)
    for o in objs:
        o.select_set(True)
    glb_path = BLENDER_DIR / "standard_cd_jewel_case.glb"
    bpy.ops.export_scene.gltf(
        filepath=str(glb_path), export_format="GLB", use_selection=True, export_yup=True
    )
    for o in objs:
        bpy.data.objects.remove(o, do_unlink=True)
    print("EXPORTED_STANDALONE_JEWEL_CASE:", glb_path)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    lib.configure_cycles(scene, res_x=1920, res_y=1440, samples=96)
    lib.build_architectural_room(include_close_wall=True)
    lib.setup_sunlit_studio_lighting(scene, world_strength=0.62)

    mat_pla_black = lib.make_pla_material("MatteBlackPLA", lib.hex_to_linear("#0d0e11"), roughness=0.44, layer_strength=0.05)
    mat_pla_shelf = lib.make_pla_material("MatteBlackPLA_Shelf", lib.hex_to_linear("#101216"), roughness=0.42, layer_strength=0.045)
    mat_acrylic, mat_tray, mat_disc, art_sets = lib.make_cd_materials()

    export_standalone_jewel_case_glb(mat_acrylic, mat_tray, mat_disc, art_sets[2])

    # 1. Sleek 5-piece 332 mm gravity-locked circular base
    lib.assemble_v5_base(mat_pla_black, mat_pla_black, mat_pla_black)

    # 2. Slender 6-segment 96x26 mm tower (3.79 ft)
    proto_seg = lib.import_stl(STL_DIR / "tower_segment.stl", "Tower_Seg_0", mat_pla_black)
    proto_top = lib.import_stl(STL_DIR / "tower_top.stl", "Tower_Top_5", mat_pla_black)
    for s in range(lib.N_SEGMENTS):
        m_seg = lib.M_TOWER_BASE @ Matrix.Translation((0.0, 0.0, s * lib.SEG_LEN)) @ lib.M_PRINT_TO_LOCAL_TOWER
        obj = proto_seg if s == 0 else (lib.duplicate_obj(proto_seg, f"Tower_Seg_{s}", mat_pla_black) if s < lib.N_SEGMENTS - 1 else proto_top)
        obj.matrix_world = m_seg

    # 3. Spine-centered DVD/Blu-ray shelves (lower) & CD shelves (upper)
    proto_cd_l = lib.import_stl(STL_DIR / "u_shelf_left_lip.stl", "UShelf_CD_L_Proto", mat_pla_shelf)
    proto_cd_r = lib.import_stl(STL_DIR / "u_shelf_right_lip.stl", "UShelf_CD_R_Proto", mat_pla_shelf)
    proto_dvd_l = lib.import_stl(STL_DIR / "u_shelf_dvd_left_lip.stl", "UShelf_DVD_L_Proto", mat_pla_shelf)
    proto_dvd_r = lib.import_stl(STL_DIR / "u_shelf_dvd_right_lip.stl", "UShelf_DVD_R_Proto", mat_pla_shelf)
    used = {"cd_l": False, "cd_r": False, "dvd_l": False, "dvd_r": False}
    rng = random.Random(1995)

    for idx, (k, span, kind, (w, d, h)) in enumerate(lib.DISC_SPECS):
        lip_left = (idx % 2 == 0)
        is_dvd = lib.is_dvd_shelf_kind(kind)
        z_shelf = lib.HOLE_PITCH / 2.0 - lib.HOLE_H_CUT / 2.0 + k * lib.HOLE_PITCH
        m_shelf = lib.M_TOWER_BASE @ Matrix.Translation((0.0, lib.TOWER_DEPTH / 2.0, z_shelf))

        key = f"{'dvd' if is_dvd else 'cd'}_{'l' if lip_left else 'r'}"
        proto = {"cd_l": proto_cd_l, "cd_r": proto_cd_r, "dvd_l": proto_dvd_l, "dvd_r": proto_dvd_r}[key]
        if not used[key]:
            sobj = proto
            used[key] = True
        else:
            sobj = lib.duplicate_obj(proto, f"UShelf_{key.upper()}_k{k:02d}", mat_pla_shelf)
        sobj.name = f"UShelf_{key.upper()}_k{k:02d}"
        sobj.matrix_world = m_shelf

        x_center = lib.centered_x_for_case(kind, w, lip_left)
        pull_out = (k in (11, 24))
        clear_tray = (idx % 4 == 1)
        dy_j = (20.0 if pull_out else rng.uniform(-0.4, 0.4))
        yaw_j = math.radians(rng.uniform(-0.25, 0.25))
        m_disc = (
            m_shelf
            @ Matrix.Translation((x_center, d / 2.0 + dy_j, lib.SHELF_THICKNESS + h / 2.0 + 0.05))
            @ Euler((0.0, 0.0, yaw_j), "XYZ").to_matrix().to_4x4()
        )
        mc, ms, me = art_sets[idx % len(art_sets)]
        lib.build_real_cd_assembly(
            f"{kind}_{idx:02d}", kind, (w, d, h), m_disc,
            mc, ms, me, mat_acrylic, mat_tray, mat_disc,
            pull_out=pull_out, clear_tray=clear_tray,
        )

    for key, proto in (("cd_l", proto_cd_l), ("cd_r", proto_cd_r), ("dvd_l", proto_dvd_l), ("dvd_r", proto_dvd_r)):
        if not used[key]:
            bpy.data.objects.remove(proto, do_unlink=True)

    # Open jewel case + gleaming silver CD prop beside the compact 332 mm ring
    mc0, ms0, me0 = art_sets[2]
    open_case_m = Matrix.Translation((-245.0, 175.0, 5.2)) @ Euler((0, 0, math.radians(-24.0)), "XYZ").to_matrix().to_4x4()
    lib.build_real_cd_assembly(
        "FloorProp_OpenJewel", "StdJewel", (142.0, 125.0, 10.4), open_case_m,
        mc0, ms0, me0, mat_acrylic, mat_tray, mat_disc,
        pull_out=True, clear_tray=False, open_lid_deg=38.0, include_disc=True,
    )
    prop_empty = bpy.data.objects.new("FloorProp_DiscRoot", None)
    bpy.context.collection.objects.link(prop_empty)
    prop_empty.matrix_world = Matrix.Translation((-140.0, 245.0, 0.65))
    lib.make_hollow_cd_disc("FloorProp_SilverCD", 59.5, 16.5, 1.2, mat_disc, prop_empty, Matrix.Identity(4))
    lib.make_hollow_cd_disc("FloorProp_SilverCD_Hub", 16.5, 7.5, 1.2, mat_acrylic, prop_empty, Matrix.Identity(4))

    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(BLENDER_DIR / "modular_cd_rack_black_pla_real_cds.blend"))

    cam_d = bpy.data.cameras.new("PhotoCam")
    cam = bpy.data.objects.new("PhotoCam", cam_d)
    bpy.context.collection.objects.link(cam)
    scene.camera = cam

    # 1. Hero full tower showing compact 332 mm base + spine-centered DVDs, Blu-rays & CDs
    lib.aim_camera(cam, (-920.0, 1980.0, 760.0), (0.0, -5.0, 565.0), lens=37.0, fstop=5.6)
    scene.render.filepath = str(RENDERS_DIR / "render_black_pla_01_hero.png")
    bpy.ops.render.render(write_still=True)

    # 2. Tight closeup across the DVD/Blu-ray -> CD transition showing centered spines & airy 19 mm breathing room
    lib.aim_camera(cam, (-195.0, 440.0, 470.0), (0.0, 62.0, 415.0), lens=50.0, fstop=4.5)
    scene.render.filepath = str(RENDERS_DIR / "render_black_pla_02_closeup_cds.png")
    bpy.ops.render.render(write_still=True)

    # 3. Rear-3/4 view showing sleek 5-piece 332 mm base, slim 56 mm bar, beveled plinth & 6 mm rear rails
    for nm in ("PlasterWall", "Baseboard"):
        o = bpy.data.objects.get(nm)
        if o:
            o.hide_render = True
    lib.aim_camera(cam, (350.0, -400.0, 250.0), (0.0, -5.0, 140.0), lens=40.0, fstop=5.6)
    scene.render.filepath = str(RENDERS_DIR / "render_black_pla_03_base_and_rear.png")
    bpy.ops.render.render(write_still=True)

    # 4. Full-height rear-3/4 view of the slender 96x26 mm tower & centered shelves
    lib.aim_camera(cam, (980.0, -1680.0, 800.0), (0.0, -15.0, 555.0), lens=36.0, fstop=5.6)
    scene.render.filepath = str(RENDERS_DIR / "render_black_pla_04_full_rear_3q.png")
    bpy.ops.render.render(write_still=True)

    print("V5_SPINE_CENTERED_STILLS_COMPLETE")


if __name__ == "__main__":
    main()
