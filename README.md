# CD Rack (v4.0)

Floor-standing 3D-printable CD tower designed for the Prusa i3 MK3S+ (`250 x 210 x 210 mm`). It leans back `6°` on a `400 mm` hollow circular base so the top of the tower stays inside the base footprint. Every joint is friction fit with no screws, clips, glue, or supports.

![Sketch to 3D print](renders/before_after_sketch_to_model.png)

Source sketch: [sketch/original_sketch.png](sketch/original_sketch.png) · [sketch/original_sketch_full_pad.jpg](sketch/original_sketch_full_pad.jpg)

## Assembly

![Assembly animation](renders/assembly_instructions.gif)

Full video (no audio, `1920x1080`, `15 s`): [renders/assembly_instructions.mp4](renders/assembly_instructions.mp4). You can print each section in whatever filament color you want.

1. **Base:** Lower the two side junctions and four outer arcs onto the closed-top dovetail keys on the center hub.
2. **Tower:** Slide the segments down the `6°` plinth socket and stack each segment onto the `52 mm` twin dovetails until flush. End with `tower_top`.
3. **Shelves:** Push left-lip and right-lip U-shelves straight into any row until the solid rear rail stopper passes the back face (`7 mm` extends past the back, matching the front lip height).
4. **Spacing:** Leave 1 pitch (`12.4 mm` clear) for standard jewel cases, 2 pitches (`29.4 mm`) for double/quad cases, or 3 pitches (`46.4 mm`) for box sets.

## Renders

| Full Tower (57 CDs) | Full Rear 3/4 | Jewel Cases Closeup | Rear Tenons & Base |
| :---: | :---: | :---: | :---: |
| ![Full tower render](renders/render_black_pla_01_hero.png) | ![Full rear 3/4 render](renders/render_black_pla_04_full_rear_3q.png) | ![Closeup render](renders/render_black_pla_02_closeup_cds.png) | ![Rear view render](renders/render_black_pla_03_base_and_rear.png) |

MK3S+ print bed layout (5 plates, calibration coupon separate): [renders/render_04_prusa_print_layout.png](renders/render_04_prusa_print_layout.png)

## Ready-to-Print G-Code (Prusa i3 MK3S+ · ELEGOO PLA Black)

Sliced with PrusaSlicer 2.9.8 using [profiles/mk3s_elegoo_pla_black.ini](profiles/mk3s_elegoo_pla_black.ini) for [ELEGOO PLA 1.75mm Black 1KG](https://www.amazon.com/dp/B0BM739JRF) (`±0.02 mm`, `1.26 g/cm³`).

- Nozzle / Layer height: `0.4 mm` / `0.20 mm`
- Temps: `215°C` first layer, `208°C` print, `65°C` first layer / `60°C` bed
- Walls / Infill: `3` perimeters (`4` on center hub), `20%` cubic
- Cooling / Retraction: fan off layers 1–2, linear ramp to `100%` at layer 6, `0.8 mm` at `35 mm/s`, `LA K0.05`
- First layer / Anti-warp: `15 mm/s`, `0.48 mm` width, `500 mm/s²` accel, `3.5–5.0 mm` easy-peel `outer_only` brim (`0.15 mm` gap) on base and tower plates (no brim on shelves or calibration coupon)
- Accuracy / Supports: external perimeters first, `0.2 mm` elephant foot compensation, rear seam, `0` supports (easy-breakaway snug defaults saved in `.ini`: `0.25 mm` Z-contact gap, `2` interface layers)

**Print this first:** [gcode/00_calibration_tool_print_first_MK3S_ELEGOO_PLA.gcode](gcode/00_calibration_tool_print_first_MK3S_ELEGOO_PLA.gcode) (`29.3 g`, `2h 35m 14s`). It is a standalone plate containing one tower hole block, one solid tenon plug with rear stopper, and a mini base dovetail pair so you can test fit before printing larger parts.

| G-Code File | Qty (6-seg) | Mass | Time | Size |
| :--- | :---: | :---: | :---: | :---: |
| [00_calibration_tool_print_first_MK3S_ELEGOO_PLA.gcode](gcode/00_calibration_tool_print_first_MK3S_ELEGOO_PLA.gcode) | 1 (test first) | `29.3 g` | `2h 35m 14s` | `1.74 MB` |
| [01_base_center_hub_x1_MK3S_ELEGOO_PLA.gcode](gcode/01_base_center_hub_x1_MK3S_ELEGOO_PLA.gcode) | `1` | `209.9 g` | `13h 2m 58s` | `5.74 MB` |
| [02_base_side_junction_x1_print2_MK3S_ELEGOO_PLA.gcode](gcode/02_base_side_junction_x1_print2_MK3S_ELEGOO_PLA.gcode) | `2` | `92.6 g` | `5h 28m 58s` | `2.56 MB` |
| [03_base_hollow_arc_x2_print2_MK3S_ELEGOO_PLA.gcode](gcode/03_base_hollow_arc_x2_print2_MK3S_ELEGOO_PLA.gcode) | `2` (4 arcs) | `107.5 g` | `6h 56m 5s` | `4.16 MB` |
| [04_tower_segment_x1_print5_MK3S_ELEGOO_PLA.gcode](gcode/04_tower_segment_x1_print5_MK3S_ELEGOO_PLA.gcode) | `5` | `198.8 g` | `18h 46m 50s` | `12.48 MB` |
| [05_tower_top_x1_MK3S_ELEGOO_PLA.gcode](gcode/05_tower_top_x1_MK3S_ELEGOO_PLA.gcode) | `1` | `192.7 g` | `18h 29m 27s` | `12.45 MB` |
| [06_u_shelf_left_lip_x1_MK3S_ELEGOO_PLA.gcode](gcode/06_u_shelf_left_lip_x1_MK3S_ELEGOO_PLA.gcode) | optional | `22.0 g` | `1h 41m 24s` | `0.84 MB` |
| [07_u_shelf_right_lip_x1_MK3S_ELEGOO_PLA.gcode](gcode/07_u_shelf_right_lip_x1_MK3S_ELEGOO_PLA.gcode) | optional | `22.0 g` | `1h 41m 26s` | `0.85 MB` |
| [08_u_shelves_pair_1L_1R_MK3S_ELEGOO_PLA.gcode](gcode/08_u_shelves_pair_1L_1R_MK3S_ELEGOO_PLA.gcode) | `27` (54 shelves) | `44.0 g` | `3h 23m 38s` | `1.68 MB` |
| [09_u_shelf_dvd_left_lip_x1_MK3S_ELEGOO_PLA.gcode](gcode/09_u_shelf_dvd_left_lip_x1_MK3S_ELEGOO_PLA.gcode) | optional (DVD/BD) | `25.2 g` | `1h 55m 41s` | `0.93 MB` |
| [10_u_shelf_dvd_right_lip_x1_MK3S_ELEGOO_PLA.gcode](gcode/10_u_shelf_dvd_right_lip_x1_MK3S_ELEGOO_PLA.gcode) | optional (DVD/BD) | `25.2 g` | `1h 55m 43s` | `0.94 MB` |
| [11_u_shelves_dvd_pair_1L_1R_MK3S_ELEGOO_PLA.gcode](gcode/11_u_shelves_dvd_pair_1L_1R_MK3S_ELEGOO_PLA.gcode) | optional (1L+1R DVD/BD) | `50.2 g` | `3h 50m 55s` | `1.85 MB` |

All 12 files (`46.22 MB` total) passed automated MK3S+ bed-bound checks (`X: 0..250`, `Y: 0..210`, `Z: 0..210`, including brims), header checks, and `0` support toolpaths. Report: [slicer_verification/prusa_mk3s_report.json](slicer_verification/prusa_mk3s_report.json).

## STL Parts & Build Sizes

| STL | Size (mm) | Mass | Time | 5-seg | 6-seg | 7-seg |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| [stl/base_center_hub.stl](stl/base_center_hub.stl) | `236.0 x 80.0 x 61.9` | `209.9 g` | `13h 3m` | `1` | `1` | `1` |
| [stl/base_side_junction.stl](stl/base_side_junction.stl) | `209.6 x 96.0 x 20.0` | `92.6 g` | `5h 29m` | `2` | `2` | `2` |
| [stl/base_hollow_arc.stl](stl/base_hollow_arc.stl) | `209.6 x 55.4 x 20.0` | `53.8 g` | `3h 29m` | `4` | `4` | `4` |
| [stl/tower_segment.stl](stl/tower_segment.stl) | `239.0 x 104.0 x 28.0` | `198.8 g` | `18h 47m` | `4` | `5` | `6` |
| [stl/tower_top.stl](stl/tower_top.stl) | `239.0 x 104.0 x 28.0` | `192.7 g` | `18h 29m` | `1` | `1` | `1` |
| [stl/u_shelf_left_lip.stl](stl/u_shelf_left_lip.stl) | `101.0 x 149.0 x 11.6` | `22.0 g` | `1h 41m` | `23` | `27` | `32` |
| [stl/u_shelf_right_lip.stl](stl/u_shelf_right_lip.stl) | `101.0 x 149.0 x 11.6` | `22.0 g` | `1h 41m` | `22` | `27` | `31` |
| [stl/u_shelf_dvd_left_lip.stl](stl/u_shelf_dvd_left_lip.stl) | `119.0 x 159.0 x 11.6` | `25.2 g` | `1h 56m` | opt. | opt. | opt. |
| [stl/u_shelf_dvd_right_lip.stl](stl/u_shelf_dvd_right_lip.stl) | `119.0 x 159.0 x 11.6` | `25.2 g` | `1h 56m` | opt. | opt. | opt. |
| [stl/tolerance_tension_coupon.stl](stl/tolerance_tension_coupon.stl) | `132.0 x 57.0 x 28.0` | `29.3 g` | `2h 35m` | opt. | opt. | opt. |

| Build | Height | Max Slots | Shelves Shown | Total PLA | 1 kg Spools | Print Time |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 5-segment | `991.3 mm` (`3.25 ft`) | `55` | `45` | `2,588 g` | `2.59` | `207.6 h` |
| 6-segment (default) | `1,177.3 mm` (`3.86 ft`) | `66` | `54` | `2,985 g` | `2.98` | `241.6 h` |
| 7-segment | `1,363.3 mm` (`4.47 ft`) | `77` | `63` | `3,382 g` | `3.38` | `275.6 h` |

## Strength, Stability & Fit Tests

Sources: [analysis/engineering_results.json](analysis/engineering_results.json), [analysis/jewel_case_full_audit.json](analysis/jewel_case_full_audit.json), [analysis/disc_sizing_verification.json](analysis/disc_sizing_verification.json). Plots: [analysis/fea_stress_and_tension_plots.png](analysis/fea_stress_and_tension_plots.png).

### Footprint Check (`400 mm` Base, `R = 200 mm`)

| Part | Y Bounds (mm) | Margin Inside Rim |
| :--- | :---: | :---: |
| Plinth on `80 mm` beam | `-11.4` to `+32.7` | `7.3 mm` front / `28.6 mm` back |
| 6-segment top rear edge | `-123.2` | `76.8 mm` inside rear rim |
| 6-segment top rear rail tip (`+7 mm`) | `-130.2` | `69.8 mm` inside rear rim |
| 7-segment top rear edge | `-142.8` | `57.2 mm` inside rear rim |
| Bottom CD front edge | `+145.2` | `54.8 mm` inside front rim |

### Joint & Structure Checks

| Check | Result |
| :--- | :--- |
| Solid flat-top U-shelf yield load | `8.3 kg` (`81.4 N`); `100 g` jewel case deflection `0.22 mm`, `SF = 103.5×` |
| Solid friction tenon (`35 mm`, `7 mm` rear stop, no clips) | `11.6 N` push-in / `7.9 N` pull-out nominal (`8.1×` CD, `SF = 6.78×`); `13.9 N` snug (`SF = 3.87×`); `19.9 N` tight (`3.92×` comp) |
| Tower `52 mm` twin dovetail + 6 hidden ribs | `22.7 N` press-in, `31.6 N` pull-apart, contact `SF = 4.82×` |
| Base puzzle dovetail (`25 N` top bump, `3.5 mm` cap) | `140.3 N` shear, `0.94 MPa` peak, min `SF = 27.64×` |
| `400 x 20 mm` base (`20 N` rear / `25 N` side bump) | `0.36 mm` deflection, `SF = 29.05×` rear / `39.09×` side |
| Lowest tower joint (extreme top-heavy + `20 N` bump) | `13.51 MPa`, `SF = 3.33×` |
| Blender Boolean & BVH check | `0` base overlaps, `0` disc collisions across `48` discs (`7` formats) |

### Top-Heavy & Weight Distribution Scenarios

| Scenario | Mass | CoG `[x, y, z]` (mm) | Min Tip Angle | Min Push to Tip |
| :--- | :---: | :---: | :---: | :---: |
| Empty 6-seg (66 shelves) | `3.25 kg` | `[0.0, -22.4, 504.8]` | `19.4°` back | `4.8 N` (`1.08 lbf`) |
| Full 66 CDs (alt L/R) | `9.85 kg` | `[0.0, 9.3, 589.4]` | `17.9°` fwd | `15.7 N` (`3.52 lbf`) |
| Full 66 CDs + `20 N` rear bump | `9.85 kg` | `[0.0, 9.3, 589.4]` | `17.9°` fwd | `15.7 N` (`SF = 4.13×` struct.) |
| Full 66 CDs + `20 N` side bump | `9.85 kg` | `[0.0, 9.3, 589.4]` | `17.9°` fwd | `15.7 N` (`SF = 4.13×` struct.) |
| Top-heavy: top 33 CDs only | `6.55 kg` | `[-0.3, -13.3, 709.0]` | `14.8°` back | `10.2 N` (`2.29 lbf`) |
| Top-heavy: top 22 CDs only | `5.45 kg` | `[0.0, -19.1, 706.0]` | `14.4°` back | `8.2 N` (`1.85 lbf`) |
| Top-heavy: top 11 CDs only | `4.35 kg` | `[-0.5, -22.8, 654.4]` | `15.2°` back | `6.4 N` (`1.45 lbf`) |
| Extreme: 16 fatboxes top half (`6.08 kg`) | `9.33 kg` | `[14.3, -11.1, 773.3]` | `13.5°` side | `14.5 N` (`3.25 lbf`) |
| One-sided: 33 left-lip CDs only | `6.55 kg` | `[11.1, 1.9, 564.2]` | `18.5°` side | `10.3 N` (`2.32 lbf`) |
| Tall 7-seg (`4.47 ft`): full 77 CDs | `11.39 kg` | `[0.2, 0.1, 682.6]` | `16.3°` fwd | `16.4 N` (`3.69 lbf`) |
| Tall 7-seg (`4.47 ft`): top 22 CDs only | `5.89 kg` | `[0.0, -32.1, 817.6]` | `11.6°` back | `7.1 N` (`1.60 lbf`) |

### Regular CD Jewel Case Audit (66 Slots)

| Case Type | Dims (mm) | Headroom | Seated Collisions | Pull-Out Collisions (`+135 mm`) |
| :--- | :---: | :---: | :---: | :---: |
| Standard ISO jewel case | `142.0 x 125.0 x 10.4` | `2.0 mm` | `0` | `0` |
| Vintage thick jewel case | `142.5 x 125.5 x 10.8` | `1.6 mm` | `0` | `0` |

Standalone jewel case 3D model: [blender/standard_cd_jewel_case.glb](blender/standard_cd_jewel_case.glb).

### DVD / Blu-ray U-Shelf Add-On (Existing Tower, 2-Pitch Spacing)

Uses the same tower holes (`±42.5 mm`) and `35 mm` solid friction-fit tenons (`7 mm` rear stop). The floor extends `+18 mm` on the open side (`116 x 124 mm` floor, `119 x 159 x 11.6 mm` overall) and deepens `+10 mm` so DVDs and Blu-rays keep the `11 mm` front finger-grab overhang. Mount on 2-pitch spacing (`34.0 mm` center-to-center, `29.4 mm` clear height). Audit: [analysis/dvd_bluray_audit.json](analysis/dvd_bluray_audit.json).

- Strength (`20%` cubic, `3` perimeters): `7.18 kg` (`70.5 N`) yield load; `120 g` DVD deflection `0.382 mm`, `SF = 59.86×`; `100 g` Blu-ray `0.300 mm`, `SF = 77.6×`; `450 g` collector box `1.453 mm`, `SF = 15.67×`.
- Lateral balance margin inside outer edge: `+21.0 mm` (`190 mm` DVD), `+30.25 mm` (`171.5 mm` Blu-ray), `+16.0 mm` (`200 mm` box), `+45.0 mm` (`142 mm` CD).
- Stability (6-segment tower, `400 mm` base): bottom `135 mm` case sits `44.9 mm` inside front rim; `33` single DVDs min tip angle `18.6°` (`10.5 N`); `66` stacked DVDs (`2` per shelf) min tip angle `17.1°` (`16.2 N`).
- Blender BVH check: `0` shoulder-to-tower overlaps, exact `7.0 mm` rear protrusion, `0` seated and `0` pull-out (`+145 mm`) collisions for standard DVD (`190 x 135 x 14 mm`), US Blu-ray (`171.5 x 135 x 12.5 mm`), EU Blu-ray (`171.5 x 135 x 14 mm`), collector box (`200 x 140 x 28 mm`), stacked `2x` DVDs (`28 mm`), and mixed CD-above-DVD spacing (`5.4 mm` lip gap).

## Files

```text
sketch/               Original hand sketch
openscad/             Parametric OpenSCAD source (modular_cd_rack.scad)
stl/                  10 watertight STLs (min_z = 0.000)
profiles/             PrusaSlicer profile (mk3s_elegoo_pla_black.ini)
gcode/                12 MK3S+ ELEGOO PLA Black G-code plates (46.2 MB total)
blender/              .blend and .glb files (rack + standalone jewel case)
renders/              Renders, before/after graphic, silent MP4/GIF
analysis/             FEA JSON, stability data, jewel case audit, plots
slicer_verification/  PrusaSlicer verification report JSON
scripts/              Build, slice, FEA, Blender, and video scripts
```

## Rebuild

```bash
uv run --with manifold3d --with trimesh python3 scripts/build_stls_manifold.py
uv run --with trimesh python3 scripts/verify_prusa_slicing.py
uv run --with numpy --with scipy --with trimesh --with matplotlib python3 scripts/run_fea_and_tension_tests.py
blender -b -P scripts/audit_regular_jewel_cases.py
blender -b -P scripts/blender_assemble_verify_render.py
uv run --with pillow python3 scripts/generate_cd_artwork.py
blender -b -P scripts/blender_render_black_pla_real_cds.py
blender -b -P scripts/render_instruction_video.py -- --res 960x720 --samples 14
uv run --with pillow --with numpy python3 scripts/overlay_and_encode_instructions.py
uv run --with pillow python3 scripts/make_before_after.py
```
