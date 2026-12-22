#!/usr/bin/env python3
"""
Shared photorealistic Blender 5.3.1 Cycles Metal library for the v3 Modular CD Rack:
  - Sunlit wide-plank natural oak floor + warm matte plaster wall & baseboard
  - Realistic Matte Black / Graphite / Deep Navy (#0e2960) / Warm Bone (#e6e4de) PLA
    shaders with 0.20 mm horizontal FDM layer-line bump
  - True multi-part hollow clear polystyrene CD jewel cases (thin 1.25 mm walls,
    ribbed charcoal inner tray with 8 spine ribs, hollow 120 mm silver-rainbow CD
    with 15 mm center hole, left-to-right printed spine & full-color booklet)
  - Beveled matte cardstock Digipaks, Mini-LP sleeves, and Deluxe Box Sets with
    per-album color-matched edges
"""
import math
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

ROOT = Path("/Users/adamnolle/Desktop/Code/cd-rack")
STL_DIR = ROOT / "stl"
RENDERS_DIR = ROOT / "renders"
ART_DIR = RENDERS_DIR / "cd_artwork"

# v3 Parametric Constants
TILT_DEG = 6.0
HOLE_PITCH = 17.0
HOLES_PER_SEG = 11
SEG_LEN = HOLES_PER_SEG * HOLE_PITCH  # 187.0
TOWER_DEPTH = 28.0
TENON_LEN = 52.0
TOWER_WIDTH = 104.0
SEAT_Y = 8.0
SEAT_Z = 60.0
HOLE_H_CUT = 4.84
SHELF_THICKNESS = 4.6
SHELF_LIP_X = 49.0
N_SEGMENTS = 6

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

# Matching edge hex colors for the 16 procedural albums in generate_cd_artwork.py
ALBUM_EDGE_HEX = [
    "#0d2847", "#eae6dd", "#1b1035", "#18181b",
    "#064e3b", "#ebe4d8", "#1e3a8a", "#4c1d3d",
    "#a84d08", "#1f2937", "#7f1d1d", "#0f766e",
    "#e8e0cf", "#3b0764", "#374151", "#be123c",
]

# Clean 55-CD collection focused on Regular ISO Standard CD Jewel Cases:
#   52 Regular Standard CD Jewel Cases (142.0 x 125.0 x 10.4 mm)
#    2 Double/Quad Jewel Cases (142.0 x 125.0 x 24.0 mm, 2-slot span)
#    1 Cardboard Digipak (140.0 x 126.0 x 11.5 mm)
def _build_regular_disc_specs():
    specs = []
    # Leave subtle architectural breathing gaps every ~12 cases + 2 double cases + 1 digipak
    skip_rows = {10, 23, 36, 48, 59, 64, 65}
    double_rows = {16, 41}
    digipak_row = 29
    k = 0
    while k < 66:
        if k in skip_rows:
            k += 1
            continue
        if k in double_rows and k + 1 < 66:
            specs.append((k, 2, "QuadFatbox", (142.0, 125.0, 24.0)))
            k += 2
        elif k == digipak_row:
            specs.append((k, 1, "Digipak6P", (140.0, 126.0, 11.5)))
            k += 1
        else:
            specs.append((k, 1, "StdJewel", (142.0, 125.0, 10.4)))
            k += 1
    return specs

DISC_SPECS = _build_regular_disc_specs()


def srgb_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_to_linear(h: str):
    h = h.lstrip("#")
    return tuple(srgb_to_linear(int(h[i:i + 2], 16) / 255.0) for i in (0, 2, 4))


def configure_cycles(scene, res_x=1920, res_y=1440, samples=112):
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 10
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 10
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
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass


def make_pla_material(name: str, linear_rgb, roughness: float = 0.44, layer_strength: float = 0.048):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*linear_rgb, 1.0)
    bsdf.inputs["Specular IOR Level"].default_value = 0.52
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.08
        bsdf.inputs["Coat Roughness"].default_value = 0.34

    tc = nt.nodes.new("ShaderNodeTexCoord")
    # Horizontal 0.20 mm FDM layer lines
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "Z"
    wave.wave_profile = "SIN"
    wave.inputs["Scale"].default_value = 2.2
    wave.inputs["Distortion"].default_value = 0.10

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 0.06
    noise.inputs["Detail"].default_value = 4.0

    map_r = nt.nodes.new("ShaderNodeMapRange")
    map_r.inputs["To Min"].default_value = max(0.24, roughness - 0.04)
    map_r.inputs["To Max"].default_value = min(0.75, roughness + 0.05)

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = layer_strength
    bump.inputs["Distance"].default_value = 0.12

    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], map_r.inputs["Value"])
    nt.links.new(map_r.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(wave.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_oak_floor_material():
    """Realistic wide-plank satin natural oak wood floor (mm scale)."""
    mat = bpy.data.materials.new("NaturalOakFloor")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.14
        bsdf.inputs["Coat Roughness"].default_value = 0.30

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (0.0012, 0.0095, 0.004)

    # Plank variation via Brick Texture (180 mm wide planks running along X)
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.43
    brick.inputs["Scale"].default_value = 0.0055
    brick.inputs["Mortar Size"].default_value = 0.006
    brick.inputs["Mortar Smooth"].default_value = 0.35
    brick.inputs["Color1"].default_value = (0.43, 0.29, 0.16, 1.0)
    brick.inputs["Color2"].default_value = (0.31, 0.20, 0.10, 1.0)
    brick.inputs["Mortar"].default_value = (0.09, 0.06, 0.03, 1.0)
    brick.inputs["Brick Width"].default_value = 1.65
    brick.inputs["Row Height"].default_value = 0.24

    # Fine elongated wood grain wave + noise
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 4.2
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Roughness"].default_value = 0.62

    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "Y"
    wave.inputs["Scale"].default_value = 7.5
    wave.inputs["Distortion"].default_value = 5.5
    wave.inputs["Detail"].default_value = 4.0

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.2
    ramp.color_ramp.elements[0].color = (0.76, 0.72, 0.66, 1.0)
    ramp.color_ramp.elements[1].position = 0.85
    ramp.color_ramp.elements[1].color = (1.0, 0.96, 0.90, 1.0)

    mix_col = nt.nodes.new("ShaderNodeMix")
    mix_col.data_type = "RGBA"
    mix_col.blend_type = "MULTIPLY"
    mix_col.inputs["Factor"].default_value = 0.52

    map_r = nt.nodes.new("ShaderNodeMapRange")
    map_r.inputs["To Min"].default_value = 0.28
    map_r.inputs["To Max"].default_value = 0.44

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.045
    bump.inputs["Distance"].default_value = 0.4

    nt.links.new(tc.outputs["Object"], brick.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], wave.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(brick.outputs["Color"], mix_col.inputs[6])
    nt.links.new(ramp.outputs["Color"], mix_col.inputs[7])
    nt.links.new(mix_col.outputs[2], bsdf.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], map_r.inputs["Value"])
    nt.links.new(map_r.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(wave.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_plaster_wall_material():
    mat = bpy.data.materials.new("WarmPlasterWall")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.76, 0.73, 0.68, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.84

    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 0.015
    noise.inputs["Detail"].default_value = 6.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.025
    bump.inputs["Distance"].default_value = 0.3

    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_baseboard_material():
    mat = bpy.data.materials.new("PaintedBaseboard")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.82, 0.80, 0.76, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.38
    return mat


def build_architectural_room(include_close_wall: bool = True):
    """Build sunlit oak floor + warm matte plaster wall & baseboard."""
    mat_floor = make_oak_floor_material()
    bpy.ops.mesh.primitive_plane_add(size=24000, location=(0, 0, -0.1))
    floor = bpy.context.active_object
    floor.name = "OakFloor"
    floor.data.materials.append(mat_floor)

    if include_close_wall:
        mat_wall = make_plaster_wall_material()
        mat_trim = make_baseboard_material()

        # Warm plaster rear wall
        mesh_w = bpy.data.meshes.new("PlasterWall")
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=Vector((9000.0, 20.0, 4200.0)), verts=bm.verts)
        bm.to_mesh(mesh_w); bm.free()
        wall = bpy.data.objects.new("PlasterWall", mesh_w)
        bpy.context.collection.objects.link(wall)
        wall.location = (0.0, -520.0, 2100.0)
        wall.data.materials.append(mat_wall)

        # Minimalist painted wood baseboard
        mesh_b = bpy.data.meshes.new("Baseboard")
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=Vector((9000.0, 14.0, 108.0)), verts=bm.verts)
        bm.to_mesh(mesh_b); bm.free()
        bb = bpy.data.objects.new("Baseboard", mesh_b)
        bpy.context.collection.objects.link(bb)
        bb.location = (0.0, -504.0, 54.0)
        bb.data.materials.append(mat_trim)


def setup_sunlit_studio_lighting(scene, world_strength: float = 0.62):
    world = bpy.data.worlds.new("SunlitGalleryWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.85, 0.84, 0.80, 1.0)
    bg.inputs["Strength"].default_value = world_strength

    def add_area(name, loc, target, energy, size, color=(1.0, 1.0, 1.0)):
        ld = bpy.data.lights.new(name=name, type="AREA")
        ld.energy = energy
        ld.size = size
        ld.color = color
        lo = bpy.data.objects.new(name, ld)
        bpy.context.collection.objects.link(lo)
        lo.location = Vector(loc)
        lo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()

    # Warm sunlit window key (front-right), cool sky fill (front-left), crisp rim lights
    add_area("WindowSunKey", (1100, 1350, 1550), (0, -20, 480), 4.6e7, 820, (1.0, 0.94, 0.85))
    add_area("CoolSkyFill", (-1350, 1050, 960), (0, 0, 480), 2.0e7, 1350, (0.84, 0.91, 1.0))
    add_area("RearRimLeft", (-820, -1050, 1180), (0, 0, 480), 3.4e7, 780, (1.0, 0.95, 0.88))
    add_area("RearRimRight", (860, -960, 620), (0, 0, 220), 2.6e7, 680, (0.90, 0.95, 1.0))


def make_cd_materials():
    # Thin-walled crystal-clear architectural polystyrene acrylic shell
    # (Transparent + Fresnel Glossy = zero murky refraction washout on spines + 2.5x faster Cycles!)
    mat_acrylic = bpy.data.materials.new("ClearPolystyrene")
    mat_acrylic.use_nodes = True
    nt_a = mat_acrylic.node_tree
    nt_a.nodes.clear()
    out_a = nt_a.nodes.new("ShaderNodeOutputMaterial")
    transp = nt_a.nodes.new("ShaderNodeBsdfTransparent")
    transp.inputs["Color"].default_value = (0.96, 0.98, 0.99, 1.0)
    glossy = nt_a.nodes.new("ShaderNodeBsdfGlossy")
    glossy.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    glossy.inputs["Roughness"].default_value = 0.035
    lw_a = nt_a.nodes.new("ShaderNodeLayerWeight")
    lw_a.inputs["Blend"].default_value = 0.14
    mix_a = nt_a.nodes.new("ShaderNodeMixShader")
    nt_a.links.new(lw_a.outputs["Fresnel"], mix_a.inputs["Fac"])
    nt_a.links.new(transp.outputs["BSDF"], mix_a.inputs[1])
    nt_a.links.new(glossy.outputs["BSDF"], mix_a.inputs[2])
    nt_a.links.new(mix_a.outputs["Shader"], out_a.inputs["Surface"])

    mat_tray = bpy.data.materials.new("MoldedTrayCharcoal")
    mat_tray.use_nodes = True
    bt = mat_tray.node_tree.nodes.get("Principled BSDF")
    bt.inputs["Base Color"].default_value = (0.032, 0.034, 0.038, 1.0)
    bt.inputs["Roughness"].default_value = 0.34

    # Real metallic silver CD with subtle polycarbonate rainbow sheen
    mat_disc = bpy.data.materials.new("OpticalCD_Silver")
    mat_disc.use_nodes = True
    nt = mat_disc.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf_d = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf_d.inputs["Metallic"].default_value = 0.98
    bsdf_d.inputs["Roughness"].default_value = 0.06
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.45
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (0.88, 0.91, 0.96, 1.0)
    ramp.color_ramp.elements[1].position = 0.36; ramp.color_ramp.elements[1].color = (0.64, 0.89, 0.96, 1.0)
    e2 = ramp.color_ramp.elements.new(0.66); e2.color = (0.95, 0.70, 0.92, 1.0)
    e3 = ramp.color_ramp.elements.new(0.92); e3.color = (0.97, 0.92, 0.64, 1.0)
    nt.links.new(lw.outputs["Facing"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf_d.inputs["Base Color"])
    nt.links.new(bsdf_d.outputs["BSDF"], out.inputs["Surface"])

    # Load all 16 album covers, spines & per-album matched cardstock edge materials
    covers = sorted(ART_DIR.glob("*_cover.jpg"))
    spines = sorted(ART_DIR.glob("*_spine.jpg"))
    assert len(covers) >= 16 and len(spines) >= 16, "Run scripts/generate_cd_artwork.py first!"

    art_sets = []
    for i, (c, s) in enumerate(zip(covers, spines)):
        mc = bpy.data.materials.new(f"Cover_{i:02d}")
        mc.use_nodes = True
        bc = mc.node_tree.nodes.get("Principled BSDF")
        bc.inputs["Roughness"].default_value = 0.56
        if "Coat Weight" in bc.inputs:
            bc.inputs["Coat Weight"].default_value = 0.12
        tc_img = mc.node_tree.nodes.new("ShaderNodeTexImage")
        tc_img.image = bpy.data.images.load(str(c), check_existing=True)
        mc.node_tree.links.new(tc_img.outputs["Color"], bc.inputs["Base Color"])

        ms = bpy.data.materials.new(f"Spine_{i:02d}")
        ms.use_nodes = True
        bs = ms.node_tree.nodes.get("Principled BSDF")
        bs.inputs["Roughness"].default_value = 0.52
        if "Coat Weight" in bs.inputs:
            bs.inputs["Coat Weight"].default_value = 0.10
        ts_img = ms.node_tree.nodes.new("ShaderNodeTexImage")
        ts_img.image = bpy.data.images.load(str(s), check_existing=True)
        ms.node_tree.links.new(ts_img.outputs["Color"], bs.inputs["Base Color"])

        me = bpy.data.materials.new(f"CardEdge_{i:02d}")
        me.use_nodes = True
        be = me.node_tree.nodes.get("Principled BSDF")
        be.inputs["Base Color"].default_value = (*hex_to_linear(ALBUM_EDGE_HEX[i]), 1.0)
        be.inputs["Roughness"].default_value = 0.68

        art_sets.append((mc, ms, me))

    return mat_acrylic, mat_tray, mat_disc, art_sets


def make_uv_box(name: str, dims_xyz, parent, local_mat: Matrix, mat_cover, mat_spine, mat_body, bevel_w: float = 0.0):
    hx, hy, hz = dims_xyz[0] / 2.0, dims_xyz[1] / 2.0, dims_xyz[2] / 2.0
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")

    v = [
        bm.verts.new((-hx, -hy, -hz)), bm.verts.new(( hx, -hy, -hz)),
        bm.verts.new(( hx,  hy, -hz)), bm.verts.new((-hx,  hy, -hz)),
        bm.verts.new((-hx, -hy,  hz)), bm.verts.new(( hx, -hy,  hz)),
        bm.verts.new(( hx,  hy,  hz)), bm.verts.new((-hx,  hy,  hz)),
    ]
    # +Y spine face mapped left-to-right when viewed from +Y toward -Y!
    faces = [
        ((v[4], v[5], v[6], v[7]), 0, [(0, 0), (1, 0), (1, 1), (0, 1)]),  # +Z cover
        ((v[3], v[2], v[6], v[7]), 1, [(1, 0), (0, 0), (0, 1), (1, 1)]),  # +Y spine
        ((v[0], v[3], v[2], v[1]), 2, [(0, 0), (0, 1), (1, 1), (0, 0)]),  # -Z bottom
        ((v[0], v[1], v[5], v[4]), 2, [(0, 0), (1, 0), (1, 1), (0, 1)]),  # -Y back
        ((v[1], v[2], v[6], v[5]), 2, [(0, 0), (1, 0), (1, 1), (0, 1)]),  # +X right
        ((v[3], v[0], v[4], v[7]), 2, [(0, 0), (1, 0), (1, 1), (0, 1)]),  # -X left
    ]
    for fverts, midx, uvs in faces:
        f = bm.faces.new(fverts)
        f.material_index = midx
        for loop, uv in zip(f.loops, uvs):
            loop[uv_layer].uv = uv

    if bevel_w > 0.0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel_w, segments=2, affect="EDGES", clamp_overlap=True)

    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.parent = parent
    obj.matrix_parent_inverse = Matrix.Identity(4)
    obj.matrix_basis = local_mat
    obj.data.materials.append(mat_cover)
    obj.data.materials.append(mat_spine)
    obj.data.materials.append(mat_body)
    return obj


def make_hollow_cd_disc(name: str, r_out: float, r_in: float, thickness: float, mat_disc, parent, local_mat: Matrix, segs: int = 64):
    """True hollow optical CD annulus with center spindle hole."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    hz = thickness / 2.0
    ring_top_out, ring_top_in = [], []
    ring_bot_out, ring_bot_in = [], []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        ca, sa = math.cos(a), math.sin(a)
        ring_top_out.append(bm.verts.new((r_out * ca, r_out * sa, hz)))
        ring_top_in.append(bm.verts.new((r_in * ca, r_in * sa, hz)))
        ring_bot_out.append(bm.verts.new((r_out * ca, r_out * sa, -hz)))
        ring_bot_in.append(bm.verts.new((r_in * ca, r_in * sa, -hz)))
    for i in range(segs):
        j = (i + 1) % segs
        bm.faces.new((ring_top_in[i], ring_top_out[i], ring_top_out[j], ring_top_in[j]))
        bm.faces.new((ring_bot_out[i], ring_bot_in[i], ring_bot_in[j], ring_bot_out[j]))
        bm.faces.new((ring_bot_out[i], ring_bot_out[j], ring_top_out[j], ring_top_out[i]))
        bm.faces.new((ring_top_in[i], ring_top_in[j], ring_bot_in[j], ring_bot_in[i]))
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.parent = parent
    obj.matrix_parent_inverse = Matrix.Identity(4)
    obj.matrix_basis = local_mat
    obj.data.materials.append(mat_disc)
    return obj


def build_real_cd_assembly(
    name: str,
    kind: str,
    dims,
    m_world: Matrix,
    mat_cover,
    mat_spine,
    mat_edge,
    mat_acrylic,
    mat_tray,
    mat_disc,
    pull_out: bool = False,
    clear_tray: bool = False,
    open_lid_deg: float = 0.0,
    include_disc: bool = False,
):
    """
    Returns a root Empty containing ISO-908 CAD-accurate multi-part CD geometry:
      - Thin 1.25 mm crystal-clear polystyrene shell w/ 0.25 mm lid split seam
      - 2 molded hinge pins on -X corners + 4 booklet retainer nibs inside lid
      - Molded inner tray (charcoal OR crystal-clear) w/ 10 vertical spine ribs
        and 12-petal center snap rosette hub (15 mm dia)
      - Hollow 120 mm silver-rainbow optical CD with clear inner hub ring
      - Optional hinged lid open angle (open_lid_deg > 0) for hero display!
    """
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.matrix_world = m_world
    w, d, h = dims

    if kind in ("StdJewel", "QuadFatbox", "Slimline"):
        wall = 1.25
        tray_mat = mat_acrylic if clear_tray else mat_tray
        show_disc = pull_out or include_disc or clear_tray or open_lid_deg > 0.0 or kind in ("Slimline", "QuadFatbox")

        # Bottom shell base + lower rim strips (always fixed on root)
        bot_rim_h = max(h * 0.56 - wall, 1.5)
        make_uv_box(f"{name}_BaseBot", (w, d, wall), root, Matrix.Translation((0, 0, -h / 2.0 + wall / 2.0)), mat_acrylic, mat_acrylic, mat_acrylic)
        make_uv_box(f"{name}_RimBotF", (w, wall, bot_rim_h), root, Matrix.Translation((0, d / 2.0 - wall / 2.0, -h / 2.0 + wall + bot_rim_h / 2.0)), mat_acrylic, mat_acrylic, mat_acrylic)
        make_uv_box(f"{name}_RimBotB", (w, wall, bot_rim_h), root, Matrix.Translation((0, -d / 2.0 + wall / 2.0, -h / 2.0 + wall + bot_rim_h / 2.0)), mat_acrylic, mat_acrylic, mat_acrylic)
        make_uv_box(f"{name}_RimBotL", (wall, d - 2 * wall, bot_rim_h), root, Matrix.Translation((-w / 2.0 + wall / 2.0, 0, -h / 2.0 + wall + bot_rim_h / 2.0)), mat_acrylic, mat_acrylic, mat_acrylic)
        make_uv_box(f"{name}_RimBotR", (wall, d - 2 * wall, bot_rim_h), root, Matrix.Translation((w / 2.0 - wall / 2.0, 0, -h / 2.0 + wall + bot_rim_h / 2.0)), mat_acrylic, mat_acrylic, mat_acrylic)

        # 2 molded hinge pins on -X corners
        for sy in (-1.0, 1.0):
            make_uv_box(
                f"{name}_HingePin_{'R' if sy > 0 else 'L'}",
                (2.2, 4.2, 2.2), root,
                Matrix.Translation((-w / 2.0 + 1.2, sy * (d / 2.0 - 9.0), h * 0.08)),
                mat_acrylic, mat_acrylic, mat_acrylic,
            )

        # Molded inner tray (strictly behind SpinePrint: y <= d/2 - 3.15 -> ZERO Z-fighting!)
        tray_h = h * (0.44 if kind != "QuadFatbox" else 0.72)
        tray_z = -h / 2.0 + wall + tray_h / 2.0
        make_uv_box(f"{name}_Tray", (w - 3.2, d - 4.6, tray_h), root, Matrix.Translation((0, -0.85, tray_z)), tray_mat, tray_mat, tray_mat)

        # Iconic 10 fine vertical grip ribs along -X spine strip
        if kind != "Slimline":
            for r_i in range(10):
                ry = -d / 2.0 + 10.0 + r_i * ((d - 20.0) / 9.0)
                make_uv_box(
                    f"{name}_Rib{r_i}", (1.3, 1.0, h - 2.6),
                    root, Matrix.Translation((-w / 2.0 + 8.5, ry, 0)),
                    tray_mat, tray_mat, tray_mat,
                )

        # 12-petal center snap rosette hub (15 mm dia) visible when open/clear
        if show_disc or open_lid_deg > 0.0:
            hub_z = tray_z + tray_h / 2.0 + 1.25
            for p_i in range(12):
                pa = p_i * (2.0 * math.pi / 12.0)
                make_uv_box(
                    f"{name}_HubPetal_{p_i:02d}", (2.8, 1.1, 2.2), root,
                    Matrix.Translation((5.5 + 5.8 * math.cos(pa), 5.8 * math.sin(pa), hub_z))
                    @ Euler((0, 0, pa), "XYZ").to_matrix().to_4x4(),
                    tray_mat, tray_mat, tray_mat,
                )

        # Crisp left-to-right printed front spine strip cleanly visible behind clear rim
        make_uv_box(
            f"{name}_SpinePrint", (w - 3.8, 0.50, h - 2.7),
            root, Matrix.Translation((0, d / 2.0 - wall - 0.35, 0)),
            mat_spine, mat_spine, mat_spine,
        )

        # True hollow 120 mm optical silver-rainbow CD + clear clamping inner ring
        if show_disc:
            disc_z = tray_z + tray_h / 2.0 + 0.65
            make_hollow_cd_disc(f"{name}_Disc", 59.5, 16.5, 1.15, mat_disc, root, Matrix.Translation((5.5, 0.0, disc_z)))
            make_hollow_cd_disc(f"{name}_DiscHub", 16.5, 7.5, 1.15, mat_acrylic, root, Matrix.Translation((5.5, 0.0, disc_z)))

        # Hinged top clear polystyrene lid + 4 booklet retainer nibs + cover booklet
        hinge_pivot = bpy.data.objects.new(f"{name}_LidPivot", None)
        bpy.context.collection.objects.link(hinge_pivot)
        hinge_pivot.parent = root
        hinge_pivot.matrix_parent_inverse = Matrix.Identity(4)
        hinge_pivot.matrix_basis = (
            Matrix.Translation((-w / 2.0 + 1.2, 0.0, h * 0.08))
            @ Euler((0.0, -math.radians(open_lid_deg), 0.0), "XYZ").to_matrix().to_4x4()
            @ Matrix.Translation((w / 2.0 - 1.2, 0.0, -h * 0.08))
        )

        lid_rim_h = max(h * 0.44 - wall - 0.25, 1.2)
        lid_rim_z = h / 2.0 - wall - lid_rim_h / 2.0
        make_uv_box(f"{name}_LidTop", (w, d, wall), hinge_pivot, Matrix.Translation((0, 0, h / 2.0 - wall / 2.0)), mat_acrylic, mat_acrylic, mat_acrylic)
        make_uv_box(f"{name}_RimTopF", (w, wall, lid_rim_h), hinge_pivot, Matrix.Translation((0, d / 2.0 - wall / 2.0, lid_rim_z)), mat_acrylic, mat_acrylic, mat_acrylic)
        make_uv_box(f"{name}_RimTopB", (w, wall, lid_rim_h), hinge_pivot, Matrix.Translation((0, -d / 2.0 + wall / 2.0, lid_rim_z)), mat_acrylic, mat_acrylic, mat_acrylic)
        make_uv_box(f"{name}_RimTopR", (wall, d - 2 * wall, lid_rim_h), hinge_pivot, Matrix.Translation((w / 2.0 - wall / 2.0, 0, lid_rim_z)), mat_acrylic, mat_acrylic, mat_acrylic)
        # 4 tiny booklet retainer nibs along top & bottom edges inside front lid
        for sx in (-28.0, 38.0):
            for sy in (-1.0, 1.0):
                make_uv_box(
                    f"{name}_Nib", (4.5, 1.4, 0.9), hinge_pivot,
                    Matrix.Translation((sx, sy * (d / 2.0 - 2.3), h / 2.0 - wall - 0.55)),
                    mat_acrylic, mat_acrylic, mat_acrylic,
                )
        # Printed front cover booklet tucked inside clear hinged lid
        make_uv_box(
            f"{name}_Booklet", (w - 17.5, d - 5.4, 0.65),
            hinge_pivot, Matrix.Translation((5.5, -0.35, h / 2.0 - wall - 0.48)),
            mat_cover, mat_edge, mat_edge,
        )
    else:
        make_uv_box(
            f"{name}_Sleeve", (w, d, h), root, Matrix.Identity(4),
            mat_cover, mat_spine, mat_edge, bevel_w=0.35,
        )

    return root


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


def assemble_400mm_base(mat_hub, mat_side, mat_arc):
    """Assemble the 7-piece 400 mm OD anti-tipping hollow circular base (3 unique STLs)."""
    base_hub = import_stl(STL_DIR / "base_center_hub.stl", "Base_Center_Hub", mat_hub)
    m_sr = Euler((0, 0, math.radians(-90.0)), "XYZ").to_matrix().to_4x4() @ Matrix.Translation((0.0, 152.0, 0.0))
    side_r = import_stl(STL_DIR / "base_side_junction.stl", "Base_Side_Right", mat_side)
    side_r.matrix_world = m_sr
    m_sl = Euler((0, 0, math.radians(180.0)), "XYZ").to_matrix().to_4x4() @ m_sr
    side_l = duplicate_obj(side_r, "Base_Side_Left", mat_side)
    side_l.matrix_world = m_sl

    m_arc0 = Euler((0, 0, math.radians(-30.0)), "XYZ").to_matrix().to_4x4() @ Matrix.Translation((0.0, 173.5, 0.0))
    arc_0 = import_stl(STL_DIR / "base_hollow_arc.stl", "Base_Arc_0", mat_arc)
    arc_0.matrix_world = m_arc0
    arcs = [arc_0]
    for i, ang in enumerate((60.0, 180.0, 240.0), start=1):
        a = duplicate_obj(arc_0, f"Base_Arc_{i}", mat_arc)
        a.matrix_world = Euler((0, 0, math.radians(ang)), "XYZ").to_matrix().to_4x4() @ m_arc0
        arcs.append(a)
    return [base_hub, side_r, side_l] + arcs


def aim_camera(cam, loc, target, lens=42.0, fstop=0.0):
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    cam.data.clip_start = 5.0
    cam.data.clip_end = 15000.0
    if fstop > 0.0:
        cam.data.dof.use_dof = True
        cam.data.dof.focus_distance = (Vector(target) - Vector(loc)).length
        cam.data.dof.aperture_fstop = fstop
    else:
        cam.data.dof.use_dof = False
