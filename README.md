# Modular 3.82 ft (1990s-Style) 10° Tilted CD Rack — v3

A **100% pure friction-fit**, support-free, modular 3D-printable floor-standing CD tower designed for the **Prusa i3 MK3S+** (`250 × 210 × 210 mm`). Everything above the `320 mm` hollow circular base is strictly **squared-off**, with zero screws, pins, clips, or glue.

## Before & After (Sketch → 3D Model)

![Before and After: Original Paper Sketch to Verified 3D Model](renders/before_after_sketch_to_model.png)

Original hand-drawn sketch files: [`sketch/original_sketch.png`](sketch/original_sketch.png) · [`sketch/original_sketch_full_pad.jpg`](sketch/original_sketch_full_pad.jpg)

## Clip-Together Assembly Animation

![Clip-Together Assembly Animation](renders/assembly_clip_together.gif)

*(High-resolution H.264 video also available at [`renders/assembly_clip_together.mp4`](renders/assembly_clip_together.mp4).)*

---

## What's New in v3

- **Solid Flat-Top Alternating U-Shelves (Zero Carveouts):** Restored smooth, solid flat-top `4.6 mm` squared arms (`98 × 114 mm`, `14 mm` arm width, `70 mm` center gap) with alternating **Left-Lip** (`u_shelf_left_lip.stl`) and **Right-Lip** (`u_shelf_right_lip.stl`) walls (`3.0 × 7.0 mm`). The opposite side stays completely open to accommodate oversized paper digipaks, box sets, and odd shapes.
- **Flush `28.0 mm` Closed-Loop Spring-Arch Tenons:** Replaces protruding rear fork prongs with closed-loop fixed-fixed spring arches (`20.5 mm` flexure window, `1.50 mm` walls, `0.08 mm`/side continuous preload) that sit **dead-flush** with the back of the tower.
- **Sleek Slit-Free `52.0 mm` Tapered Twin Dovetails:** Removed visible back-face vertical slits and catch notches; retention comes from **6 hidden internal longitudinal friction ribs** (`0.06 mm` micro-interference, recessed `6 mm` from the back face) plus the upper self-wedging taper.
- **Clean Monolithic Squared `10°` Base Plinth:** Replaced thin tacked-on side ears with a single squared `114 × 36 mm` architectural plinth enclosing the `52.6 mm` socket, tied into an unbroken continuous diametral bridge and **closed-top-cap tapered base dovetails** (`3.8 mm` solid top roof).
- **41.0% Less Filament vs v1:** Default 6-segment (`3.82 ft` / `1,165.4 mm`) tower uses **`2,444 g` PLA** (`4,142 g` in v1) while increasing shelf yield strength to `8.39 kg`.

---

## Renders

| Full Hero Assembly (48 Mixed Discs) | Solid Flat-Top Alternating U-Shelves |
| :---: | :---: |
| ![Hero Assembly](renders/render_01_hero_assembly.png) | ![Modular Shelves Closeup](renders/render_02_modular_shelves_closeup.png) |

| Rear Flush Tenons, Slit-Free Dovetails & Monolithic Base | 4-Plate Prusa i3 MK3S+ Print Layout (All 8 STLs) |
| :---: | :---: |
| ![Base and Rear Joints](renders/render_03_base_and_rear_joints.png) | ![Prusa Print Layout](renders/render_04_prusa_print_layout.png) |

---

## Prusa i3 MK3S+ Bill of Materials & Print Guide

**Recommended Slicer Settings (Verified in PrusaSlicer 2.9.8):**
- **Printer:** Prusa i3 MK3S+ (`250 × 210 × 210 mm`)
- **Nozzle / Layer Height:** `0.4 mm` nozzle / `0.20 mm` layers (`0.20 mm` first layer)
- **Walls / Infill:** `3 perimeters`, `20% gyroid` infill
- **Supports:** **None (`0` support toolpaths across all 8 STLs)**
- **Material:** PLA (or PETG for higher toughness/creep resistance)

| STL File | Dimensions (mm) | Mass (g) | Print Time | Qty (3.22 ft / 5-seg) | Qty (3.82 ft / 6-seg) | Qty (4.43 ft / 7-seg) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| [`stl/base_center_hub.stl`](stl/base_center_hub.stl) | `220.0 × 54.0 × 60.6` | `123.0 g` | `9h 38m` | `1` | `1` | `1` |
| [`stl/base_side_junction.stl`](stl/base_side_junction.stl) | `235.5 × 71.3 × 18.0` | `62.1 g` | `5h 07m` | `2` | `2` | `2` |
| [`stl/base_hollow_arc.stl`](stl/base_hollow_arc.stl) | `226.3 × 66.7 × 18.0` | `47.8 g` | `3h 56m` | `2` | `2` | `2` |
| [`stl/tower_segment.stl`](stl/tower_segment.stl) | `239.0 × 104.0 × 28.0` | `188.8 g` | `18h 54m` | `4` | `5` | `6` |
| [`stl/tower_top.stl`](stl/tower_top.stl) | `239.0 × 104.0 × 28.0` | `184.9 g` | `18h 29m` | `1` | `1` | `1` |
| [`stl/u_shelf_right_lip.stl`](stl/u_shelf_right_lip.stl) | `101.0 × 142.0 × 11.6` | `18.0 g` | `1h 38m` | `22` | `27` | `31` |
| [`stl/u_shelf_left_lip.stl`](stl/u_shelf_left_lip.stl) | `101.0 × 142.0 × 11.6` | `18.0 g` | `1h 38m` | `23` | `27` | `32` |
| [`stl/tolerance_tension_coupon.stl`](stl/tolerance_tension_coupon.stl) *(optional test)* | `60.0 × 48.0 × 28.0` | `12.9 g` | `1h 14m` | `1` | `1` | `1` |

| Configuration | Height | Max CD Slots | Example Shelves | Total PLA | Est. Print Time |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **5-segment** | `981.2 mm` (`3.22 ft`) | `55` | `45` | **`2,093 g`** (`2.09` spools) | `195.7 h` |
| **6-segment (default)** | `1,165.4 mm` (`3.82 ft`) | `66` | `54` | **`2,444 g`** (`2.44` spools) | `229.4 h` |
| **7-segment** | `1,349.5 mm` (`4.43 ft`) | `77` | `63` | **`2,794 g`** (`2.79` spools) | `263.1 h` |

---

## Verified FEA, Retention & Sizing Summary

- **Solid Flat-Top U-Shelf (3D Hex8 FEA):** Single-shelf yield load **`8.39 kg`** (`82.3 N`); deflection on a `100 g` jewel case is `0.23 mm` (`SF = 104.6×`).
- **Flush `28 mm` Closed-Loop Spring-Arch Tenon (3D Hex8 FEA):**
  - Seated (`0.08 mm`/side preload): `10.0 N` pull-out / `21.3 N` push-in, **`SF = 4.99×`**
  - Tight (`0.14 mm`/side): **`SF = 2.85×`**
  - Worst-case (`0.18 mm`/side): **`SF = 2.22×`**
- **Slit-Free `52 mm` Twin Dovetail + 6 Hidden Internal Friction Ribs:** `55.7 N` press-in / **`77.5 N` (`7.9 kg`)** pull-apart, local contact **`SF = 3.25×`**.
- **Base & Tower Strength (with `+20 N` side bump):** Monolithic plinth + continuous `320 × 18 mm` base **`SF = 13.70×`** (`0.40 mm` deflection); tower dovetail root **`SF = 4.22×`**.
- **Stability (6-seg, 66 alternating CDs, `9.26 kg` total):** CoG at `[0.0, -23.9, 602.1] mm`; minimum tip angle **`12.7°`** backward (`17.0°` forward, `14.9°` lateral).
- **Blender Audit:** `continuous_to_rim = true`, **`0` base overlaps**, **`0` disc collisions** across **48 mixed discs** (7 formats: `DeluxeBoxSet 158×133×34`, `QuadFatbox 142×125×24`, `StdJewel 142×125×10.4`, `Digipak6P 140×126×11.5`, `MiniLP_JP 135×135×6.5`, `Slimline 142×125×5.2`, `MiniCD_3in 80×80×4.0 mm`).

---

## Repository Structure

```text
cd-rack/
├── sketch/
│   ├── original_sketch.png             # Cropped original hand-drawn concept sketch
│   └── original_sketch_full_pad.jpg    # Full upright legal-pad photo
├── openscad/modular_cd_rack.scad       # Full parametric OpenSCAD source (v3)
├── stl/                                # All 8 watertight binary STLs (min_z = 0.000)
├── blender/
│   ├── modular_cd_rack_assembly.blend
│   ├── modular_cd_rack_assembly.glb
│   ├── modular_cd_rack_empty_hardware.glb
│   ├── assembly_clip_together.blend
│   └── assembly_clip_together.glb      # Animated 4-act glTF scene
├── renders/                            # Before/After comparison, Cycles renders, GIF & MP4
├── analysis/                           # FEA JSON, disc sizing audit & stress plots
├── slicer_verification/                # PrusaSlicer 2.9.8 MK3S+ JSON report
└── scripts/                            # Reproducible STL, slicer, FEA, Blender & image scripts
```

### Rebuilding from Source

```bash
# 1. Regenerate all 8 watertight STLs via manifold3d (mirrors openscad/modular_cd_rack.scad)
uv run --with manifold3d --with trimesh python3 scripts/build_stls_manifold.py

# 2. Verify manifoldness, bed fit, supports & filament mass in PrusaSlicer
python3 scripts/verify_prusa_slicing.py

# 3. Run 3D Hex8 FEA, retention testing & CoG stability suite
uv run --with numpy --with scipy --with trimesh --with matplotlib python3 scripts/run_fea_and_tension_tests.py

# 4. Run Blender assembly overlap audit, Cycles renders & GLB exports
blender -b -P scripts/blender_assemble_verify_render.py

# 5. Render 144-frame clip-together animation (encode with ffmpeg)
blender -b -P scripts/render_clip_animation.py -- --engine eevee
```
