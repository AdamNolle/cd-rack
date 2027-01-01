"""Run with Blender in background mode and factory settings."""

import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from media_assembly import PARTS, ROOT, locations


def point(obj, xyz, target):
    obj.location = xyz
    obj.rotation_euler = (
        (Vector(target) - Vector(xyz)).to_track_quat("-Z", "Y").to_euler()
    )


def material(name, rgb, roughness):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.diffuse_color = (*rgb, 1)
    node = mat.node_tree.nodes.get("Principled BSDF")
    node.inputs["Base Color"].default_value = (*rgb, 1)
    node.inputs["Roughness"].default_value = roughness
    return mat


def build(diameter):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = f"Media tower · {diameter} mm"
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 0.001
    scene.unit_settings.length_unit = "MILLIMETERS"
    collections = []
    for label in [
        "01  Ring and hub",
        "02  Tower",
        "03  DVD",
        "04  Blu-ray and UHD",
        "05  CD",
        "Studio",
    ]:
        group = bpy.data.collections.new(label)
        scene.collection.children.link(group)
        collections.append(group)
    black = material("Black PLA", (0.028, 0.031, 0.037), 0.43)
    meshes = {}
    for i, (name, ops) in enumerate(locations(diameter), 1):
        if name not in meshes:
            bpy.ops.wm.stl_import(filepath=str(PARTS[name]))
            imported = bpy.context.object
            mesh = imported.data
            mesh.name = name
            mesh.materials.append(black)
            meshes[name] = mesh
            bpy.data.objects.remove(imported, do_unlink=True)
        ob = bpy.data.objects.new(f"{i:02d}  {name}", meshes[name])
        index = {"tower": 1, "dvd": 2, "bd": 3, "cd": 4}.get(name.split("_")[0], 0)
        collections[index].objects.link(ob)
        mat = Matrix.Identity(4)
        for op in ops:
            step = (
                Matrix.Translation(op)
                if len(op) == 3
                else Matrix.Rotation(math.radians(op[1]), 4, op[0].upper())
            )
            mat = step @ mat
        ob.matrix_world = mat
    studio = collections[-1]

    def add(name, data):
        obj = bpy.data.objects.new(name, data)
        studio.objects.link(obj)
        return obj

    floor = bpy.data.meshes.new("Sweep")
    floor.from_pydata(
        [
            (a, b, -0.1)
            for a, b in [(-6000, -6000), (6000, -6000), (6000, 6000), (-6000, 6000)]
        ],
        [],
        [(0, 1, 2, 3)],
    )
    floor.materials.append(material("Warm white", (0.78, 0.74, 0.68), 0.82))
    add("Floor", floor)
    scene.world = bpy.data.worlds.new("Soft white")
    scene.world.color = (1, 1, 1)
    scene.view_settings.exposure = 2.25
    target = (0, 0, 565)
    camera = add("Full height", bpy.data.cameras.new("Portrait"))
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 1380
    camera.data.clip_end = 20000
    point(camera, (-1210, 2370, 1220), target)
    scene.camera = camera
    for name, pos, power, size, rgb in [
        ("Key", (720, 850, 1590), 2300000, 1050, (1, 0.94, 0.86)),
        ("Fill", (-800, 450, 820), 2100000, 850, (0.85, 0.92, 1)),
        ("Rim", (200, -670, 1310), 2500000, 770, (1, 1, 1)),
    ]:
        lamp = add(name, bpy.data.lights.new(name, "AREA"))
        lamp.data.energy = power
        lamp.data.size = size
        lamp.data.color = rgb
        point(lamp, pos, target)
    studio.hide_viewport = True
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 24
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 710
    scene.render.resolution_y = 1240
    scene.render.resolution_percentage = 100
    stem = f"media_tower_{diameter}"
    scene.render.filepath = "//../renders/" + stem + ".png"
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type != "VIEW_3D":
                continue
            space = area.spaces.active
            space.clip_end = 20000
            space.overlay.show_overlays = False
            space.shading.color_type = "MATERIAL"
            view = space.region_3d
            view.view_location = target
            view.view_distance = 1850
            view.view_rotation = camera.rotation_euler.to_quaternion()
            view.view_perspective = "ORTHO"
    bpy.context.view_layer.update()
    path = str(ROOT / "blender" / (stem + ".blend"))
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True, relative_remap=False)
    bpy.ops.wm.open_mainfile(filepath=path)
    parts = [
        ob
        for ob in bpy.context.scene.objects
        if ob.type == "MESH" and ob.name != "Floor"
    ]
    assert len(parts) == (57 if diameter == 400 else 59)
    points = [ob.matrix_world @ v.co for ob in parts for v in ob.data.vertices]
    assert abs(max(p.z for p in points) - 1167.71) < 0.01
    assert abs(max(p.x for p in points) * 2 - diameter) < 0.01
    bpy.ops.render.render(write_still=True)


for ring in (400, 540):
    build(ring)
