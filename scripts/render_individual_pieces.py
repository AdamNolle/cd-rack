#!/usr/bin/env python3
"""
Renders all 10 printable v5.0 CD/DVD/Blu-ray rack pieces individually in Blender 5.3.1 Cycles
on a clean neutral studio cyclorama so every joint, lip, and dovetail is clearly visible.

Outputs:
  - renders/pieces/piece_00_*.png .. piece_09_*.png (720x500 denoised Cycles studio stills)
  - renders/pieces/pieces_contact_sheet.png (5x2 QA sheet of all 10 pieces)
"""
import math
import sys
from pathlib import Path

import bpy
import bmesh
from mathutils import Euler, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import photoreal_scene_lib as lib

ROOT = lib.ROOT
STL_DIR = lib.STL_DIR
OUT_DIR = ROOT / "renders" / "pieces"
OUT_DIR.mkdir(parents=True, exist_ok=True)

PIECES = [
    ("00_calibration_tool", "tolerance_tension_coupon.stl", (-0.75, -1.05, 0.82), 46.0),
    ("01_base_center_hub", "base_center_hub.stl", (0.78, -1.08, 0.72), 46.0),
    ("02_base_side_junction", "base_side_junction.stl", (0.72, -1.05, 0.86), 46.0),
    ("03_base_hollow_arc", "base_hollow_arc.stl", (0.68, -1.06, 0.88), 46.0),
    ("04_tower_segment", "tower_segment.stl", (0.76, -1.04, 0.78), 46.0),
    ("05_tower_top", "tower_top.stl", (0.76, -1.04, 0.78), 46.0),
    ("06_u_shelf_cd_left_lip", "u_shelf_left_lip.stl", (-0.78, 1.04, 0.76), 46.0),
    ("07_u_shelf_cd_right_lip", "u_shelf_right_lip.stl", (0.78, 1.04, 0.76), 46.0),
    ("08_u_shelf_dvd_left_lip", "u_shelf_dvd_left_lip.stl", (-0.76, 1.06, 0.76), 46.0),
    ("09_u_shelf_dvd_right_lip", "u_shelf_dvd_right_lip.stl", (0.76, 1.06, 0.76), 46.0),
]


def build_studio_ground():
    mat = bpy.data.materials.new("StudioPaperGround")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.76, 0.76, 0.77, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.86
    bpy.ops.mesh.primitive_plane_add(size=12000.0, location=(0.0, 0.0, -0.05))
    plane = bpy.context.active_object
    plane.name = "StudioGround"
    plane.data.materials.append(mat)
    return plane


def setup_part_studio_lighting(scene):
    world = bpy.data.worlds.new("PartStudioWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.84, 0.85, 0.87, 1.0)
    bg.inputs["Strength"].default_value = 0.85

    def add_area(name, loc, target, energy, size, color=(1.0, 1.0, 1.0)):
        ld = bpy.data.lights.new(name=name, type="AREA")
        ld.energy = energy
        ld.size = size
        ld.color = color
        lo = bpy.data.objects.new(name, ld)
        bpy.context.collection.objects.link(lo)
        lo.location = Vector(loc)
        lo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()

    add_area("KeySoftbox", (380.0, -420.0, 520.0), (0.0, 0.0, 15.0), 5.2e6, 360.0, (1.0, 0.97, 0.93))
    add_area("FrontFill", (-420.0, 420.0, 380.0), (0.0, 0.0, 15.0), 3.6e6, 420.0, (0.90, 0.95, 1.0))
    add_area("TopEdgeRim", (-220.0, -360.0, 560.0), (0.0, 0.0, 15.0), 4.0e6, 300.0, (0.96, 0.98, 1.0))
    add_area("BackRim", (260.0, 460.0, 340.0), (0.0, 0.0, 15.0), 3.2e6, 320.0, (1.0, 0.96, 0.92))


def bbox_bounds(obj):
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return mn, mx


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    lib.configure_cycles(scene, res_x=720, res_y=500, samples=28)
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.02

    build_studio_ground()
    setup_part_studio_lighting(scene)

    # Slightly lighter charcoal-graphite satin PLA so dark geometry edges & ribs pop crisply
    mat_part = lib.make_pla_material(
        "StudioGraphitePLA",
        lib.hex_to_linear("#1d2026"),
        roughness=0.36,
        layer_strength=0.045,
    )

    cam_d = bpy.data.cameras.new("PartCam")
    cam = bpy.data.objects.new("PartCam", cam_d)
    bpy.context.collection.objects.link(cam)
    scene.camera = cam

    for slug, stl_name, view_dir, lens in PIECES:
        obj = lib.import_stl(STL_DIR / stl_name, f"Part_{slug}", mat_part)
        # Smooth normals with sharp-edge split via weighted bevel/auto-smooth appearance
        mn, mx = bbox_bounds(obj)
        center = (mn + mx) * 0.5
        # Recenter XY on origin while keeping Z resting on ground Z=0
        obj.location = Vector((-center.x, -center.y, -mn.z))
        bpy.context.view_layer.update()

        mn2, mx2 = bbox_bounds(obj)
        target = (mn2 + mx2) * 0.5
        span = (mx2 - mn2)
        radius = max(span.length * 0.5, 40.0)

        vdir = Vector(view_dir).normalized()
        # Fit bounding sphere cleanly inside 720x500 sensor (36 mm x 25 mm equiv)
        fov_h = 2.0 * math.atan(36.0 / (2.0 * lens))
        fov_v = 2.0 * math.atan((36.0 * 500.0 / 720.0) / (2.0 * lens))
        dist = (radius / math.sin(min(fov_h, fov_v) * 0.5)) * 1.16

        cam_loc = target + vdir * dist
        lib.aim_camera(cam, cam_loc, target, lens=lens, fstop=0.0)

        out_png = OUT_DIR / f"piece_{slug}.png"
        scene.render.filepath = str(out_png)
        bpy.ops.render.render(write_still=True)
        print("RENDERED_PIECE:", out_png.name, "span_mm:", [round(x, 1) for x in span])

        bpy.data.objects.remove(obj, do_unlink=True)

    print("ALL_10_PIECES_RENDERED")


if __name__ == "__main__":
    main()
