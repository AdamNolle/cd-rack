# CD, Blu-ray & DVD Rack (v5.1)

Floor-standing 3D-printable CD, Blu-ray, and DVD tower designed for the Prusa i3 MK3S+ (`250 x 210 x 210 mm`). It reuses the exact original `400 mm` (`15.75 in`) 7-piece hollow circular base (`6°` tilt) so existing bases accept the new tower directly, while keeping the top of the tower and the front edges of every case well inside the base ring. Every joint is friction fit with no screws, clips, glue, or supports, and both shelf sizes align disc spines down the center of the tower with `23 mm` vertical slot spacing (`19 mm` clear height).

![Sketch to 3D print](renders/before_after_sketch_to_model.png)

Source sketch: [sketch/original_sketch.png](sketch/original_sketch.png) · [sketch/original_sketch_full_pad.jpg](sketch/original_sketch_full_pad.jpg)

## Assembly

![Assembly animation](renders/assembly_instructions.gif)

Full video (no audio, `1920x1080`, `15 s`): [renders/assembly_instructions.mp4](renders/assembly_instructions.mp4).

1. **Base (7 pieces, unchanged from original v4.0):** Slide the two side junctions horizontally onto the center hub's closed-top dovetail keys (`14 mm` engagement), then press the four outer hollow ring arcs onto the side junctions (`400 mm` OD / `340 mm` ID). If you already printed the original base, drop the v5.1 tower straight into its plinth socket.
2. **Tower:** Slide the first `104 x 28 mm` segment down the `6°` plinth socket and stack each segment onto the `52 mm` piloted twin dovetails (`12 mm` lead-in pilot + 6 hidden longitudinal ribs) until the `0.06 mm` seating detent clicks flush. Finish with `tower_top`.
3. **Shelves:** Push spine-centered CD shelves (`128.2 x 160.0 x 10.0 mm`) or DVD/Blu-ray shelves (`193.2 x 155.0 x 10.0 mm`) straight into any row until the solid rear rail stopper passes the `28 mm` back face (`6.0 mm` extends past the back, matching the `6.0 mm` side lip height). Sliding a case against the lip centers its spine down the middle of the tower while keeping the opposite side open for wide paper or gatefold packaging.
4. **Spacing:** Leave 1 pitch (`19.0 mm` clear) for standard CDs (`8.6 mm` headroom), Blu-rays (`6.5 mm` headroom), DVDs (`5.0 mm` headroom), or slipcovers/Steelbooks (`3.5 mm` headroom), or 2 pitches (`42.0 mm` clear) for multi-disc fatboxes and box sets.

## Renders

| Full Tower (Mixed Media) | Full Rear 3/4 | Spine Alignment Closeup | Rear Tenons & Base |
| :---: | :---: | :---: | :---: |
| ![Full tower render](renders/render_black_pla_01_hero.png) | ![Full rear 3/4 render](renders/render_black_pla_04_full_rear_3q.png) | ![Closeup render](renders/render_black_pla_02_closeup_cds.png) | ![Rear view render](renders/render_black_pla_03_base_and_rear.png) |

MK3S+ print bed layout (calibration coupon separate): [renders/render_04_prusa_print_layout.png](renders/render_04_prusa_print_layout.png) · All 10 piece renders gallery: [renders/pieces_gallery.html](renders/pieces_gallery.html)

## Ready-to-Print G-Code (Prusa i3 MK3S+ · ELEGOO PLA Black)

Sliced with PrusaSlicer 2.9.8 using [profiles/mk3s_elegoo_pla_black.ini](profiles/mk3s_elegoo_pla_black.ini) for [ELEGOO PLA 1.75mm Black 1KG](https://www.amazon.com/dp/B0BM739JRF) (`±0.02 mm`, `1.26 g/cm³`).

- Nozzle / Layer height: `0.4 mm` / `0.20 mm`
- Temps: `215°C` first layer, `208°C` print, `65°C` first layer / `60°C` bed
- Walls / Infill: `3` perimeters (`4` on center hub), `20%` cubic
- Cooling / Retraction: fan off layers 1–2, linear ramp to `100%` at layer 6, `0.8 mm` at `35 mm/s`, `LA K0.05`
- First layer / Anti-warp: `15 mm/s`, `0.48 mm` width, `500 mm/s²` accel, `3.0–5.0 mm` easy-peel `outer_only` brim (`0.15 mm` gap) on base and tower plates (no brim on shelves or calibration coupon)
- Accuracy / Supports: external perimeters first, `0.2 mm` elephant foot compensation, rear seam, `0` supports

**Print this first:** [gcode/00_calibration.gcode](gcode/00_calibration.gcode) (`29.1 g`, `2h 33m 50s`). Standalone plate containing one `28 mm` tower hole block, one `34 mm` progressive solid tenon plug with rear stopper, and an original `400 mm` base dovetail test pair.

| G-Code File | Qty (6-seg Mixed) | Mass | Time | Size |
| :--- | :---: | :---: | :---: | :---: |
| [00_calibration.gcode](gcode/00_calibration.gcode) | `1` (test first) | `29.1 g` | `2h 33m 50s` | `1.74 MB` |
| [01_base_hub_x1.gcode](gcode/01_base_hub_x1.gcode) | `1` (original base) | `210.1 g` | `13h 4m 26s` | `5.74 MB` |
| [02_base_side_x2.gcode](gcode/02_base_side_x2.gcode) | `2` (original base) | `92.5 g` | `5h 27m 28s` | `2.55 MB` |
| [03_base_2arcs_x2.gcode](gcode/03_base_2arcs_x2.gcode) | `2` (2 arcs/plate = 4 arcs) | `107.3 g` | `6h 54m 21s` | `4.15 MB` |
| [04_tower_seg_x5.gcode](gcode/04_tower_seg_x5.gcode) | `5` | `191.8 g` | `16h 32m 58s` | `10.30 MB` |
| [05_tower_top_x1.gcode](gcode/05_tower_top_x1.gcode) | `1` | `188.1 g` | `16h 23m 5s` | `10.21 MB` |
| [06_cd_shelf_L.gcode](gcode/06_cd_shelf_L.gcode) | `16` (or to fit collection) | `22.8 g` | `1h 43m 20s` | `0.77 MB` |
| [07_cd_shelf_R.gcode](gcode/07_cd_shelf_R.gcode) | `16` (or to fit collection) | `22.8 g` | `1h 43m 11s` | `0.77 MB` |
| [08_dvd_shelf_L.gcode](gcode/08_dvd_shelf_L.gcode) | `6` (or to fit collection) | `33.1 g` | `2h 22m 58s` | `0.90 MB` |
| [09_dvd_shelf_R.gcode](gcode/09_dvd_shelf_R.gcode) | `6` (or to fit collection) | `33.1 g` | `2h 23m 6s` | `0.91 MB` |

All 10 files (`38.04 MB` total) passed MK3S+ bed-bound checks (`X: 0..250`, `Y: 0..210`, `Z: 0..210`, including brims), `< 25 MB` file-size checks, header checks, and `0` support toolpaths. Report: [slicer_verification/prusa_mk3s_report.json](slicer_verification/prusa_mk3s_report.json).

## STL Parts & Build Configurations

| STL | Size (mm) | Mass | Time | 5-seg Mixed | 6-seg Mixed | 6-seg All-CD | 6-seg All-DVD | 7-seg Mixed |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| [stl/base_center_hub.stl](stl/base_center_hub.stl) | `236.0 x 80.0 x 61.9` | `210.1 g` | `13h 04m` | `1` | `1` | `1` | `1` | `1` |
| [stl/base_side_junction.stl](stl/base_side_junction.stl) | `209.6 x 96.0 x 20.0` | `92.5 g` | `5h 27m` | `2` | `2` | `2` | `2` | `2` |
| [stl/base_hollow_arc.stl](stl/base_hollow_arc.stl) | `209.6 x 55.5 x 20.0` | `53.5 g` | `3h 26m` | `4` | `4` | `4` | `4` | `4` |
| [stl/tower_segment.stl](stl/tower_segment.stl) | `236.0 x 104.0 x 28.0` | `191.8 g` | `16h 33m` | `4` | `5` | `5` | `5` | `6` |
| [stl/tower_top.stl](stl/tower_top.stl) | `240.0 x 104.0 x 28.0` | `188.1 g` | `16h 23m` | `1` | `1` | `1` | `1` | `1` |
| [stl/u_shelf_left_lip.stl](stl/u_shelf_left_lip.stl) | `128.2 x 160.0 x 10.0` | `22.8 g` | `1h 43m` | `12` | `16` | `22` | `0` | `18` |
| [stl/u_shelf_right_lip.stl](stl/u_shelf_right_lip.stl) | `128.2 x 160.0 x 10.0` | `22.8 g` | `1h 43m` | `12` | `16` | `22` | `0` | `18` |
| [stl/u_shelf_dvd_left_lip.stl](stl/u_shelf_dvd_left_lip.stl) | `193.2 x 155.0 x 10.0` | `33.1 g` | `2h 23m` | `6` | `6` | `0` | `22` | `8` |
| [stl/u_shelf_dvd_right_lip.stl](stl/u_shelf_dvd_right_lip.stl) | `193.2 x 155.0 x 10.0` | `33.1 g` | `2h 23m` | `6` | `6` | `0` | `22` | `8` |
| [stl/tolerance_tension_coupon.stl](stl/tolerance_tension_coupon.stl) | `132.0 x 56.0 x 28.0` | `29.1 g` | `2h 34m` | opt. | opt. | opt. | opt. | opt. |

| Build | Height | Universal Slots | Shelves Included | Total PLA | 1 kg Spools | Print Time |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 5-segment mixed | `980.4 mm` (`3.22 ft`) | `40` | `24 CD + 12 DVD/BD` | `2,509 g` | `2.51` | `190.2 h` |
| 6-segment mixed (default) | `1,163.4 mm` (`3.82 ft`) | `48` | `32 CD + 12 DVD/BD` | `2,883 g` | `2.88` | `220.5 h` |
| 6-segment all-CD | `1,163.4 mm` (`3.82 ft`) | `48` | `44 CD` | `2,759 g` | `2.76` | `212.6 h` |
| 6-segment all-DVD/Blu-ray | `1,163.4 mm` (`3.82 ft`) | `48` | `44 DVD/BD` | `3,213 g` | `3.21` | `241.7 h` |
| 7-segment mixed | `1,346.4 mm` (`4.42 ft`) | `56` | `36 CD + 16 DVD/BD` | `3,298 g` | `3.30` | `253.5 h` |

## Strength, Stability & Fit Tests

Sources: [analysis/engineering_results.json](analysis/engineering_results.json), [analysis/jewel_case_full_audit.json](analysis/jewel_case_full_audit.json), [analysis/dvd_bluray_audit.json](analysis/dvd_bluray_audit.json). Plots: [analysis/fea_stress_and_tension_plots.png](analysis/fea_stress_and_tension_plots.png).

### Footprint Check (Original `400 mm` Base, `R = 200 mm`)

| Part | Y Bounds (mm) | Margin Inside Rim |
| :--- | :---: | :---: |
| Plinth on `80 mm` center bar (`[-40.0, +40.0]`) | `-11.4` to `+32.9` | `7.1 mm` front / `28.6 mm` back inside bar |
| 6-segment top rear edge | `-121.7` | `78.3 mm` inside rear rim |
| 6-segment top rear rail tip (`+6 mm`) | `-127.7` | `72.3 mm` inside rear rim |
| 7-segment top rear rail tip (`+6 mm`) | `-146.9` | `53.1 mm` inside rear rim |
| Bottom `142 mm`-deep CD front edge | `+161.9` | `38.1 mm` inside front rim |
| Bottom `135 mm`-deep DVD / Blu-ray front edge | `+155.0` | `45.0 mm` inside front rim |

### Joint & Structure Checks

| Check | Result |
| :--- | :--- |
| Original `400 mm` base compatibility | `base_center_hub.stl`, `base_side_junction.stl`, and `base_hollow_arc.stl` are byte-for-byte geometrically identical (`0.000000 mm³` delta) to v4.0 |
| Spine-centered CD U-shelf (`4.0 mm` solid floor) | `4.58 kg` (`44.9 N`) yield load; `100 g` jewel case deflection `0.515 mm`, `SF = 45.65×` |
| Spine-centered DVD/Blu-ray U-shelf (`4.0 mm` solid floor) | `4.92 kg` (`48.3 N`) yield load; `120 g` DVD `0.804 mm` (`SF = 41.01×`); `100 g` Blu-ray `0.714 mm` (`SF = 47.52×`) |
| Progressive solid tenon (`34 mm`, `6 mm` rear stop, no clips) | `13.1 N` push-in / `10.9 N` pull-out nominal (`9.3×` DVD weight, `SF = 5.42×`); `16.9 N` snug (`SF = 3.39×`); `22.8 N` tight (`SF = 2.46×`) |
| Tower `52 mm` piloted twin dovetail + 6 ribs + seating detent | `28.8 N` press-in, `40.8 N` pull-apart, contact `SF = 4.28×` |
| Original 7-piece base dovetails (`3.5 mm` closed top cap) | `138.5 N` shear under `25 N` top bump, `0.93 MPa` peak, min `SF = 28.0×` |
| `400 x 20 mm` base (`48` DVDs + `20 N` rear / `25 N` side bump) | `0.349 mm` rear / `0.163 mm` side deflection, `SF = 29.90×` rear / `40.32×` side |
| Lowest tower joint (extreme top-heavy + `20 N` bump) | `12.54 MPa`, `SF = 3.59×` |
| Blender Boolean & BVH check | `0` base overlaps, `0` shoulder overlaps, `0` disc collisions across all mixed formats |

### Top-Heavy & Weight Distribution Scenarios

| Scenario | Mass | CoG `[x, y, z]` (mm) | Min Tip Angle | Min Push to Tip |
| :--- | :---: | :---: | :---: | :---: |
| Empty 6-seg (`48` shelves) | `2.85 kg` | `[0.0, -20.7, 482.1]` | `20.4°` back | `4.3 N` (`0.97 lbf`) |
| Mixed `48` (`16` DVD/BD + `32` CD) | `7.98 kg` | `[0.0, 14.6, 558.4]` | `18.4°` fwd | `12.5 N` (`2.81 lbf`) |
| Full `48` CDs (spine-centered) | `7.65 kg` | `[0.0, 13.5, 573.0]` | `18.0°` fwd | `12.0 N` (`2.71 lbf`) |
| Full `48` DVDs (spine-centered) | `9.11 kg` | `[0.0, 12.5, 581.8]` | `17.9°` fwd | `14.4 N` (`3.24 lbf`) |
| Mixed `48` + `20 N` rear / side bump | `7.98 kg` | `[0.0, 14.6, 558.4]` | `18.4°` fwd | `12.5 N` (`SF = 4.11×` struct.) |
| Top-heavy: top `24` CDs only | `5.25 kg` | `[0.0, -8.9, 673.8]` | `15.8°` back | `8.5 N` (`1.90 lbf`) |
| Top-heavy: top `24` DVDs only | `6.22 kg` | `[0.0, -9.0, 687.3]` | `15.5°` back | `10.0 N` (`2.26 lbf`) |
| Top-heavy: top `16` DVDs only | `5.26 kg` | `[0.0, -14.4, 681.3]` | `15.2°` back | `8.3 N` (`1.85 lbf`) |
| Extreme top-heavy: `12` fatboxes (`4.56 kg`) | `7.41 kg` | `[-0.2, -4.6, 737.3]` | `14.8°` back | `12.2 N` (`2.75 lbf`) |
| Tall 7-seg (`4.42 ft`): full `56` mixed | `9.31 kg` | `[0.0, 6.9, 643.7]` | `16.7°` fwd | `13.1 N` (`2.95 lbf`) |
| Tall 7-seg (`4.42 ft`): top `16` CDs only | `4.82 kg` | `[0.0, -27.4, 771.8]` | `12.6°` back | `6.1 N` (`1.37 lbf`) |

### Spine-Centered Media Fit Audit (`48` Universal `23 mm` Slots)

| Format | Spine-Out Dims `[W x D x H]` (mm) | Pitch | Clear Headroom | Max Centerline Offset | Seated / Pull-Out Collisions |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Standard ISO CD jewel case | `125.0 x 142.0 x 10.4` | `1` (`19.0 mm`) | `8.6 mm` | `0.25 mm` | `0` / `0` |
| Vintage thick CD jewel case | `125.5 x 142.5 x 10.8` | `1` (`19.0 mm`) | `8.2 mm` | `0.00 mm` | `0` / `0` |
| Cardboard CD Digipak | `126.0 x 140.0 x 12.5` | `1` (`19.0 mm`) | `6.5 mm` | `0.25 mm` | `0` / `0` |
| US Blu-ray / 4K UHD case | `171.5 x 135.0 x 12.5` | `1` (`19.0 mm`) | `6.5 mm` | `0.00 mm` | `0` / `0` |
| EU Blu-ray case | `171.5 x 135.0 x 14.0` | `1` (`19.0 mm`) | `5.0 mm` | `0.00 mm` | `0` / `0` |
| Standard DVD Amaray case | `190.0 x 135.0 x 14.0` | `1` (`19.0 mm`) | `5.0 mm` | `0.25 mm` | `0` / `0` |
| Steelbook / slipcover DVD | `191.0 x 136.0 x 15.5` | `1` (`19.0 mm`) | `3.5 mm` | `0.25 mm` | `0` / `0` |
| Multi-disc collector box set | `200.0 x 140.0 x 36.0` | `2` (`42.0 mm`) | `6.0 mm` | centered (open side) | `0` / `0` |

Standalone jewel case 3D model: [blender/standard_cd_jewel_case.glb](blender/standard_cd_jewel_case.glb).

## Files

```text
sketch/               Original hand sketch
openscad/             Parametric OpenSCAD source (modular_cd_rack.scad)
stl/                  10 watertight STLs (min_z = 0.000)
profiles/             PrusaSlicer profile (mk3s_elegoo_pla_black.ini)
gcode/                10 MK3S+ ELEGOO PLA Black G-code plates (38.0 MB total)
blender/              .blend and .glb files (rack + standalone jewel case)
renders/              Renders, piece gallery HTML, before/after graphic, silent MP4/GIF
analysis/             FEA JSON, stability data, CD & DVD/Blu-ray audits, plots
slicer_verification/  PrusaSlicer verification report JSON
scripts/              Build, slice, FEA, Blender, and video scripts
```

## Rebuild

```bash
uv run --with manifold3d --with trimesh python3 scripts/build_stls_manifold.py
uv run --with trimesh python3 scripts/verify_prusa_slicing.py
uv run --with numpy --with scipy --with trimesh --with matplotlib python3 scripts/run_fea_and_tension_tests.py
blender -b -P scripts/audit_regular_jewel_cases.py
blender -b -P scripts/audit_dvd_bluray_shelves.py
blender -b -P scripts/blender_assemble_verify_render.py
uv run --with pillow python3 scripts/generate_cd_artwork.py
blender -b -P scripts/blender_render_black_pla_real_cds.py
blender -b -P scripts/render_individual_pieces.py
blender -b -P scripts/render_instruction_video.py -- --res 960x720 --samples 14
uv run --with pillow --with numpy python3 scripts/overlay_and_encode_instructions.py
uv run --with pillow python3 scripts/make_before_after.py
```
