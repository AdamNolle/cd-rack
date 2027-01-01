"""Blender background build of the six labeled print meshes and close-ups."""

import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from blender_portable import portable_scene

folder = Path(__file__).resolve().parents[1] / "mk3s/labeled"
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.unit_settings.system = "METRIC"
sc.unit_settings.scale_length = 0.001
sc.unit_settings.length_unit = "MILLIMETERS"
sc.world = bpy.data.worlds.new("Soft grey")
sc.world.color = (0.4, 0.44, 0.5)


def material(name, color):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Roughness"].default_value = 0.48
    mat.diffuse_color = (*color, 1)
    return mat


pla = material("Black PLA", (0.029, 0.032, 0.039))
for col, hand in enumerate("LR"):
    for row, media in enumerate(("cd", "bd", "dvd")):
        name = media + "_" + hand
        bpy.ops.wm.stl_import(filepath=str(folder / "stl" / (name + ".stl")))
        ob = bpy.context.object
        ob.name = name
        ob.data.materials.append(pla)
        ob.location = (108 - 216 * col, 180 * row, 0)

studio = bpy.data.collections.new("Lighting and cameras")
sc.collection.children.link(studio)


def add(name, data, xyz, target):
    ob = bpy.data.objects.new(name, data)
    studio.objects.link(ob)
    ob.location = xyz
    ob.rotation_euler = (
        (Vector(target) - Vector(xyz)).to_track_quat("-Z", "Y").to_euler()
    )
    return ob


def camera(name, target, offset, width):
    cam = add(name, bpy.data.cameras.new(name), Vector(target) + Vector(offset), target)
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = width
    cam.data.clip_end = 4000
    return cam


floor = bpy.data.meshes.new("Background")
floor.from_pydata(
    [
        (-2500, -2500, -0.03),
        (2500, -2500, -0.03),
        (2500, 2500, -0.03),
        (-2500, 2500, -0.03),
    ],
    [],
    [(0, 1, 2, 3)],
)
floor.materials.append(material("Ivory", (0.83, 0.78, 0.71)))
back = bpy.data.objects.new("Floor", floor)
studio.objects.link(back)
for name, xyz, power, size, color in [
    ("Key", (460, -220, 370), 3600000, 240, (1, 0.93, 0.83)),
    ("Fill", (-340, 510, 630), 1900000, 450, (0.8, 0.88, 1)),
    ("Edge", (-130, -400, 130), 1500000, 200, (1, 1, 1)),
]:
    light = add(name, bpy.data.lights.new(name, "AREA"), xyz, (0, 205, 0))
    light.data.energy = power
    light.data.size = size
    light.data.color = color

overview = camera("All six shelves", (0, 222, 1), (0, 280, 950), 600)
shots = [
    camera(media, (108, y, 3.2), (0, 65, 91), 43)
    for media, y in (("CD", 122), ("Blu-Ray", 296), ("DVD", 476))
]
shots.append(camera("Square lip", (61, 119, 3), (-56, 84, 62), 52))
sc.camera = overview
studio.hide_viewport = True
sc.render.engine = "CYCLES"
sc.cycles.samples = 12
sc.cycles.use_denoising = True
sc.render.resolution_percentage = 100
sc.render.resolution_x = sc.render.resolution_y = 1400
sc.render.filepath = "//shelves.png"
bpy.ops.object.select_all(action="DESELECT")
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == "VIEW_3D":
            space = area.spaces.active
            space.clip_end = 4000
            space.overlay.show_overlays = False
            space.shading.color_type = "MATERIAL"
            view = space.region_3d
            view.view_rotation = overview.rotation_euler.to_quaternion()
            view.view_location = (0, 222, 2)
            view.view_perspective = "ORTHO"
            view.view_distance = 840
path = str(folder / "Shelves.blend")
portable_scene()
bpy.ops.wm.save_as_mainfile(filepath=path, compress=True, relative_remap=False)
sc.render.resolution_x = 900
sc.render.resolution_y = 332
for cam in shots:
    sc.camera = cam
    sc.render.filepath = str(folder / (cam.name + ".png"))
    bpy.ops.render.render(write_still=True)
bpy.ops.wm.open_mainfile(filepath=path)
assert (
    len(
        [
            ob
            for ob in bpy.context.scene.objects
            if ob.type == "MESH" and ob.name != "Floor"
        ]
    )
    == 6
)
