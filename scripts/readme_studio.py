"""Render the guide from the actual six-section assembly with Blender in background mode."""

from math import radians
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

root = Path(__file__).resolve().parents[1]
out = root / "renders" / "guide"
out.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(root / "mk3s/labeled/blender/rack_6_400.blend"))
scene = bpy.context.scene
scene.render.use_stamp_filename = False
scene.render.use_stamp_hostname = False
scene.render.engine = "CYCLES"
scene.cycles.samples = 24
scene.cycles.use_denoising = True
scene.render.resolution_percentage = 100
scene.render.film_transparent = True
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
cam = scene.camera
scene.objects["Floor"].hide_render = True
scene.view_settings.exposure = 2.3
base = list(scene.objects)


def view(target, offset, width, w, h, file):
    cam.location = Vector(target) + Vector(offset)
    cam.rotation_euler = (-Vector(offset)).to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = width
    scene.render.resolution_x = w
    scene.render.resolution_y = h
    scene.render.filepath = str(out / file)
    bpy.ops.render.render(write_still=True)


def material(name, rgb, metal=0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    node = mat.node_tree.nodes.get("Principled BSDF")
    node.inputs["Base Color"].default_value = (*rgb, 1)
    node.inputs["Roughness"].default_value = 0.31
    node.inputs["Metallic"].default_value = metal
    return mat


ink = material("Ink", (0.012, 0.015, 0.02))
ivory = material("Paper", (0.91, 0.85, 0.72))
cobalt = material("Cobalt", (0.002, 0.049, 0.71))
red = material("Poppy", (0.97, 0.057, 0.009))
yellow = material("Saffron", (0.98, 0.54, 0.013))
silver = material("Edge", (0.27, 0.31, 0.37), 0.72)
items = []


def place(o, local, mat):
    o.matrix_world = local
    o.data.materials.append(mat)
    items.append(o)


def box(t, pos, dims, mat, r=0.25):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object
    o.data.transform(Matrix.Diagonal((*dims, 1)))
    place(o, t @ Matrix.Translation(pos), mat)
    m = o.modifiers.new("Case edge", "BEVEL")
    m.width = r
    m.segments = 4


def title(t, pos, text, size, mat, spacing=1.1):
    c = bpy.data.curves.new(text, "FONT")
    c.body = text
    c.align_y = "CENTER"
    c.align_x = "LEFT"
    c.size = size
    c.space_character = spacing
    o = bpy.data.objects.new(text, c)
    scene.collection.objects.link(o)
    place(
        o,
        t
        @ Matrix.Translation(pos)
        @ Matrix.Rotation(radians(180), 4, "Z")
        @ Matrix.Rotation(radians(90), 4, "X"),
        mat,
    )


# Fictional jewel cases, 125 x 142 x 10.4, seated in local shelf coordinates.
for i, (row, label, paper, fg) in enumerate(
    [
        (14, "BLUE HORIZON", cobalt, ivory),
        (15, "CEDAR HOUSE", ivory, ink),
        (16, "STATIC GARDEN", ink, ivory),
        (17, "SIGNAL PATH", yellow, ink),
        (19, "NORTHBOUND", cobalt, ivory),
        (20, "GLASS & RAIN", ivory, ink),
        (21, "REDLINE", red, ink),
        (22, "SOFT SIGNAL", ink, ivory),
        (24, "CONCRETE ECHO", ivory, ink),
        (25, "FREQUENCY", yellow, ink),
    ]
):
    t = (
        Matrix.Translation((0, 8, 60))
        @ Matrix.Rotation(radians(6), 4, "X")
        @ Matrix.Translation((0, 14, 9.36 + 23 * row + 4))
    )
    box(t, (0, 70.7, 5.2), (125, 141.4, 10.4), ink, 0.65)
    box(t, (0, 71.1, 9.94), (124.7, 141.5, 0.88), silver)
    box(t, (0, 71, 9.98), (122, 138, 0.8), paper)
    box(t, (0, 141.6, 5.15), (120, 0.8, 8.65), paper, 0.14)
    for side in [-1, 1]:
        box(t, (side * 61, 141.55, 5.1), (1.7, 0.9, 8.9), silver)
        box(t, (side * 62.15, 71, 5.1), (0.7, 139, 8.8), silver)
    title(t, (55, 142.04, 5.28), label, 6.5, fg, 1.19)
    title(t, (-35, 142.04, 5.2), f"CD   /   {i + 1:02d}", 3.2, fg)
view((0, 48, 492), (-310, 660, 146), 232, 1380, 1320, "stack.png")
for ob in items:
    ob.hide_render = True

# Side-by-side orthographic comparison. Each additional shaft adds eight shelf rows.
scene.objects["Floor"].hide_render = False
scene.objects["Floor"].scale = (3, 3, 1)
for ob in base:
    if ob.type == "LIGHT":
        ob.data.size *= 2.5
        ob.data.energy *= 1.6
        ob.location.z += 560
scene.render.film_transparent = False
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 91
floor = scene.objects["Floor"].data.materials[0].node_tree.nodes.get("Principled BSDF")
floor.inputs["Base Color"].default_value = (0.66, 0.77, 0.99, 1)
floor.inputs["Emission Color"].default_value = (0.7, 0.83, 1, 1)
floor.inputs["Emission Strength"].default_value = 0.18
direction = Vector((-440, 900, 0)).normalized()
right = Vector((-direction.y, direction.x, 0))
for o in base:
    if o.type != "MESH" or o.name == "Floor":
        continue
    o.location -= right * 700
for n in (7, 8):
    with bpy.data.libraries.load(
        str(root / f"mk3s/labeled/blender/rack_{n}_400.blend")
    ) as (src, dst):
        dst.objects = [s for s in src.objects if s[:2].isdigit()]
    for obj in dst.objects:
        scene.collection.objects.link(obj)
        obj.location += right * (n - 7) * 700
scene.cycles.samples = 12
view((0, 0, 760), (-440, 900, 200), 2230, 1590, 1260, "heights.jpg")
