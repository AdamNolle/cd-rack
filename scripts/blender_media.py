"""Run with Blender in background mode and factory settings."""

import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from blender_portable import portable_scene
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


def build(diameter, sections=6, tall=False):
    if tall:
        from tall_layout import OUT, PART_FILES, tall_locations

        folder = OUT
        files = PART_FILES
        if "--labeled" in sys.argv:
            folder = ROOT / "mk3s/labeled"
            files = {**files, **{p.stem: p for p in (folder / "stl").glob("*.stl")}}
        parts_list = list(
            tall_locations(sections)
            if diameter == 600
            else locations(diameter, sections)
        )
    else:
        folder = ROOT
        files = PARTS
        parts_list = list(locations(diameter, sections))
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
    for i, (name, ops) in enumerate(parts_list, 1):
        if name not in meshes:
            bpy.ops.wm.stl_import(filepath=str(files[name]))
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
    target = (0, 0, 565 + (sections - 6) * 91.5 if sections >= 6 else 390)
    camera = add("Full height", bpy.data.cameras.new("Portrait"))
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 1380 + (sections - 6) * 218 if sections >= 6 else 1020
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
    stem = f"media_tower_{diameter}" if sections == 6 else "reuse_400"
    if tall:
        stem = f"rack_{sections}_{diameter}"
        (folder / "renders").mkdir(exist_ok=True)
        (folder / "blender").mkdir(exist_ok=True)
        scene.cycles.samples = 12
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
            view.view_distance = 1850 + (sections - 6) * 290 if sections >= 6 else 1250
            view.view_rotation = camera.rotation_euler.to_quaternion()
            view.view_perspective = "ORTHO"
    bpy.context.view_layer.update()
    path = str(folder / "blender" / (stem + ".blend"))
    portable_scene()
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True, relative_remap=False)
    bpy.ops.wm.open_mainfile(filepath=path)
    parts = [
        ob
        for ob in bpy.context.scene.objects
        if ob.type == "MESH" and ob.name != "Floor"
    ]
    assert len(parts) == len(parts_list)
    points = [ob.matrix_world @ v.co for ob in parts for v in ob.data.vertices]
    # At 6 degrees the full-height lip reaches 12 mm further up the incline.
    extra = 12 * math.sin(math.radians(6)) if "--labeled" in sys.argv else 0
    assert (
        abs(
            max(p.z for p in points)
            - (1167.71 + extra + (sections - 6) * 184 * math.cos(math.radians(6)))
        )
        < 0.02
    )
    assert abs(max(p.x for p in points) * 2 - diameter) < 0.01
    bpy.ops.render.render(write_still=True)


def catalog():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = "Individual parts in millimetres"
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 0.001
    scene.unit_settings.length_unit = "MILLIMETERS"
    groups = [
        ("Fit gauges", ["fit00", "fit03", "fit06"], (0.25, 0.55, 0.48)),
        ("Tower", ["tower_segment", "tower_top"], (0.20, 0.27, 0.35)),
        (
            "400 mm base",
            ["base_center_hub", "base_side_junction", "base_hollow_arc"],
            (0.30, 0.37, 0.44),
        ),
        ("540 mm rim", ["side", "keyed_arc", "bridge"], (0.45, 0.49, 0.52)),
        (
            "Light shelves",
            ["cd_L", "cd_R", "bd_L", "bd_R", "dvd_L", "dvd_R"],
            (0.25, 0.33, 0.44),
        ),
        (
            "Reinforced shelves",
            ["bd_L_web", "bd_R_web", "dvd_L_web", "dvd_R_web"],
            (0.78, 0.43, 0.2),
        ),
    ]
    for index, (label, names, rgb) in enumerate(groups):
        group = bpy.data.collections.new(label)
        scene.collection.children.link(group)
        mat = material(label, rgb, 0.55)
        for i, name in enumerate(names):
            path = PARTS.get(name, ROOT / "mk3s/reuse" / (name + ".stl"))
            bpy.ops.wm.stl_import(filepath=str(path))
            ob = bpy.context.object
            ob.name = name
            ob.data.name = name
            ob.data.materials.append(mat)
            for old in list(ob.users_collection):
                old.objects.unlink(ob)
            group.objects.link(ob)
            x, y, z = [min(p[k] for p in ob.bound_box) for k in range(3)]
            # Two rows for the light shelves, same bed orientation for each part.
            col = i % 3 if len(names) == 6 else i
            row = index + (i // 3 if len(names) == 6 else int(index == 5))
            ob.location = (col * 265 - x, -row * 225 - y, -z)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                space = area.spaces.active
                space.clip_end = 20000
                space.overlay.show_overlays = False
                space.shading.color_type = "MATERIAL"
                view = space.region_3d
                view.view_location = (480, -590, 0)
                view.view_distance = 1900
                view.view_rotation = Vector((0, 0.3, -1)).to_track_quat("-Z", "Y")
                view.view_perspective = "ORTHO"
    bpy.ops.object.select_all(action="DESELECT")
    path = str(ROOT / "blender/rack_parts.blend")
    portable_scene()
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
    bpy.ops.wm.open_mainfile(filepath=path)
    items = bpy.context.scene.objects
    assert len(items) == 21 and all(len(o.data.polygons) > 0 for o in items)
    assert abs(items["fit00"].dimensions.x - 100) < 0.001


if "--labeled" in sys.argv:
    for count in (6, 7, 8):
        build(400, count, True)
elif "--tall" in sys.argv:
    for count in (6, 7, 8):
        for ring in (400, 600):
            build(ring, count, True)
elif "--reuse" in sys.argv:
    catalog()
    build(400, 4)
else:
    for ring in (400, 540):
        build(ring)
