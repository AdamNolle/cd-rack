#!/usr/bin/env python3
"""
Photorealistic Cycles Metal Renders:
  - 100% ALL-BLACK Matte PLA Modular 3.82 ft CD Tower (0.20 mm layer-line texture)
  - Sunlit wide-plank natural oak floor + warm matte plaster wall & baseboard
  - Clean 55-CD Regular Jewel Case collection:
      * 52 ISO-908 Standard CD Jewel Cases (142 x 125 x 10.4 mm, 75% charcoal / 25% clear trays)
      *  2 Double/Quad Jewel Cases (142 x 125 x 24.0 mm)
      *  1 Cardboard Digipak (140 x 126 x 11.5 mm)
  - Exports standalone blender/standard_cd_jewel_case.glb
  - Open hinged hero jewel case (38 deg) + gleaming silver CD on oak floor!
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
    """Export one standalone reusable ISO standard jewel case GLB."""
    bpy.ops.object.select_all(action="DESELECT")
    mc, ms, me = art_set
    root = lib.build_real_cd_assembly(
        "StandardJewelCase_Export", "StdJewel", (142.0, 125.0, 10.4), Matrix.Identity(4),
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
    lib.configure_cycles(scene, res_x=1920, res_y=1440, samples=112)
    lib.build_architectural_room(include_close_wall=True)
    lib.setup_sunlit_studio_lighting(scene, world_strength=0.62)

    mat_pla_black = lib.make_pla_material("MatteBlackPLA", lib.hex_to_linear("#0d0e11"), roughness=0.44, layer_strength=0.05)
    mat_pla_shelf = lib.make_pla_material("MatteBlackPLA_Shelf", lib.hex_to_linear("#101216"), roughness=0.42, layer_strength=0.045)
    mat_acrylic, mat_tray, mat_disc, art_sets = lib.make_cd_materials()

    # Export standalone reusable ISO jewel case GLB first
    export_standalone_jewel_case_glb(mat_acrylic, mat_tray, mat_disc, art_sets[2])

    # 1. Base (7 pieces, 400 mm OD anti-tipping, Matte Black PLA)
    lib.assemble_400mm_base(mat_pla_black, mat_pla_black, mat_pla_black)

    # 2. Tower (6 segments, Matte Black PLA)
    proto_seg = lib.import_stl(STL_DIR / "tower_segment.stl", "Tower_Seg_0", mat_pla_black)
    proto_top = lib.import_stl(STL_DIR / "tower_top.stl", "Tower_Top_5", mat_pla_black)
    for s in range(lib.N_SEGMENTS):
        m_seg = lib.M_TOWER_BASE @ Matrix.Translation((0.0, 0.0, s * lib.SEG_LEN)) @ lib.M_PRINT_TO_LOCAL_TOWER
        obj = proto_seg if s == 0 else (lib.duplicate_obj(proto_seg, f"Tower_Seg_{s}", mat_pla_black) if s < lib.N_SEGMENTS - 1 else proto_top)
        obj.matrix_world = m_seg

    # 3. Clean 55-CD Regular Jewel Case Collection (52 StdJewel, 2 QuadFatbox, 1 Digipak)
    proto_r = lib.import_stl(STL_DIR / "u_shelf_right_lip.stl", "UShelf_R_Proto", mat_pla_shelf)
    proto_l = lib.import_stl(STL_DIR / "u_shelf_left_lip.stl", "UShelf_L_Proto", mat_pla_shelf)
    rng = random.Random(1994)
    used_l = used_r = False

    print(f"Populating {len(lib.DISC_SPECS)} CDs:", {
        kind: sum(1 for _, _, kk, _ in lib.DISC_SPECS if kk == kind)
        for kind in sorted(set(x[2] for x in lib.DISC_SPECS))
    })

    for idx, (k, span, kind, (w, d, h)) in enumerate(lib.DISC_SPECS):
        lip_left = (idx % 2 == 0)
        z_shelf = lib.HOLE_PITCH / 2.0 - lib.HOLE_H_CUT / 2.0 + k * lib.HOLE_PITCH
        m_shelf = lib.M_TOWER_BASE @ Matrix.Translation((0.0, lib.TOWER_DEPTH / 2.0, z_shelf))
        if lip_left:
            sobj = proto_l if not used_l else lib.duplicate_obj(proto_l, f"UShelf_L_k{k:02d}", mat_pla_shelf)
            used_l = True
            sobj.name = f"UShelf_L_k{k:02d}"
            x_center = -lib.SHELF_LIP_X + w / 2.0 + 0.3
        else:
            sobj = proto_r if not used_r else lib.duplicate_obj(proto_r, f"UShelf_R_k{k:02d}", mat_pla_shelf)
            used_r = True
            sobj.name = f"UShelf_R_k{k:02d}"
            x_center = lib.SHELF_LIP_X - w / 2.0 - 0.3
        sobj.matrix_world = m_shelf

        pull_out = (k in (21, 31))
        clear_tray = (idx % 4 == 1)  # 25% crystal-clear trays, 75% classic charcoal trays!
        dy_j = (22.0 if pull_out else rng.uniform(-0.8, 0.8))
        yaw_j = math.radians(rng.uniform(-0.4, 0.4))
        y_center = d / 2.0 + dy_j
        z_center = lib.SHELF_THICKNESS + h / 2.0 + 0.05
        m_disc = (
            m_shelf
            @ Matrix.Translation((x_center, y_center, z_center))
            @ Euler((0.0, 0.0, yaw_j), "XYZ").to_matrix().to_4x4()
        )
        mc, ms, me = art_sets[idx % len(art_sets)]
        lib.build_real_cd_assembly(
            f"{kind}_{idx:02d}", kind, (w, d, h), m_disc,
            mc, ms, me, mat_acrylic, mat_tray, mat_disc,
            pull_out=pull_out, clear_tray=clear_tray,
        )

    # Top empty cap shelf at row 65
    sobj_top = lib.duplicate_obj(proto_l, "UShelf_L_k65", mat_pla_shelf)
    sobj_top.matrix_world = lib.M_TOWER_BASE @ Matrix.Translation((0.0, lib.TOWER_DEPTH / 2.0, lib.HOLE_PITCH / 2.0 - lib.HOLE_H_CUT / 2.0 + 65 * lib.HOLE_PITCH))

    # Hero scale prop: hinged OPEN regular jewel case (38 deg) clearing the R=200mm base cleanly!
    mc0, ms0, me0 = art_sets[2]  # NEON DRIVE '94
    open_case_m = Matrix.Translation((-275.0, 195.0, 5.2)) @ Euler((0, 0, math.radians(-26.0)), "XYZ").to_matrix().to_4x4()
    lib.build_real_cd_assembly(
        "FloorProp_OpenJewel", "StdJewel", (142.0, 125.0, 10.4), open_case_m,
        mc0, ms0, me0, mat_acrylic, mat_tray, mat_disc,
        pull_out=True, clear_tray=False, open_lid_deg=38.0, include_disc=True,
    )
    prop_empty = bpy.data.objects.new("FloorProp_DiscRoot", None)
    bpy.context.collection.objects.link(prop_empty)
    prop_empty.matrix_world = Matrix.Translation((-165.0, 275.0, 0.65))
    lib.make_hollow_cd_disc("FloorProp_SilverCD", 59.5, 16.5, 1.2, mat_disc, prop_empty, Matrix.Identity(4))
    lib.make_hollow_cd_disc("FloorProp_SilverCD_Hub", 16.5, 7.5, 1.2, mat_acrylic, prop_empty, Matrix.Identity(4))

    bpy.ops.file.pack_all()
    blend_path = BLENDER_DIR / "modular_cd_rack_black_pla_real_cds.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))

    cam_d = bpy.data.cameras.new("PhotoCam")
    cam = bpy.data.objects.new("PhotoCam", cam_d)
    bpy.context.collection.objects.link(cam)
    scene.camera = cam

    # 1. Hero full tower loaded with 57 crisp CDs (54 regular jewel cases!) + open jewel case prop
    lib.aim_camera(cam, (-1080.0, 1980.0, 790.0), (-20.0, -10.0, 580.0), lens=36.0, fstop=5.6)
    scene.render.filepath = str(RENDERS_DIR / "render_black_pla_01_hero.png")
    bpy.ops.render.render(write_still=True)

    # 2. Tight macro closeup showing regular jewel-case rows, crisp spines, ribbed trays, silver discs & Black PLA
    lib.aim_camera(cam, (-210.0, 415.0, 535.0), (-5.0, 58.0, 475.0), lens=52.0, fstop=4.0)
    scene.render.filepath = str(RENDERS_DIR / "render_black_pla_02_closeup_cds.png")
    bpy.ops.render.render(write_still=True)

    # 3. Rear-3/4 view showing monolithic Black PLA plinth, flush tenons, slit-free dovetails & neat regular CDs
    for nm in ("PlasterWall", "Baseboard"):
        o = bpy.data.objects.get(nm)
        if o:
            o.hide_render = True
    lib.aim_camera(cam, (380.0, -430.0, 265.0), (0.0, -10.0, 150.0), lens=40.0, fstop=5.6)
    scene.render.filepath = str(RENDERS_DIR / "render_black_pla_03_base_and_rear.png")
    bpy.ops.render.render(write_still=True)

    # 4. Full-height rear-3/4 view of the entire 3.86 ft tower showing all 7 mm protruding solid rails
    lib.aim_camera(cam, (1080.0, -1720.0, 820.0), (0.0, -25.0, 560.0), lens=35.0, fstop=5.6)
    scene.render.filepath = str(RENDERS_DIR / "render_black_pla_04_full_rear_3q.png")
    bpy.ops.render.render(write_still=True)

    print("REGULAR_JEWEL_CASE_STILLS_COMPLETE")


if __name__ == "__main__":
    main()
