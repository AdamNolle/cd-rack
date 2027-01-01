# Modular disc rack

A 3D-printed tower for CDs, DVDs, Blu-rays and 4K SteelBooks. Each case rests on its own removable shelf, spine out. All shelf widths fit the same row, so you can move a DVD into the CD section or leave room for a box set.

**Building six to eight sections?** [Compare the reinforced assemblies, remaining print quantities and optional 600 mm ring](prototype/ring600/README.md). Start with the six-section version on the original 400 mm base in [Fusion](prototype/ring600/cad/rack_6_400.f3d), [OpenSCAD](openscad/media_tower.scad) or [Blender](prototype/ring600/blender/rack_6_400.blend).

**Already printed the 400 mm base and three eight-row shafts?** [Start with the reuse guide](mk3s/reuse/README.md). It covers the two-tab fit gauge, reinforced wide shelves, the shorter build and [new stress checks](analysis/reuse.md). [Fusion F3D](fusion/reuse_400.f3d) · [OpenSCAD](openscad/media_tower.scad) · [Blender](blender/reuse_400.blend) · [Individual parts](blender/rack_parts.blend)

[![Watch the assembly guide. A close-up shows narrow CD shelves above wider Blu-ray shelves.](renders/assembly_cover.jpg)](renders/assembly_instructions.mp4)

[Watch the 28-second demo](https://github.com/AdamNolle/cd-rack/raw/refs/heads/main/renders/assembly_instructions.mp4) · [Animated preview](renders/assembly_instructions.gif) · [Still frames](renders/instructions_contact_sheet.png) · [Print list](#print-list) · [Assembly](#assemble-the-rack)

[Design overview](DESIGN_HISTORY.md) · [Download the empty 3D viewer](https://github.com/AdamNolle/cd-rack/raw/refs/heads/main/renders/empty-rack.html)

Open the downloaded HTML file in a browser to rotate the rack, switch bases and compare shelf designs.

> [!WARNING]
> **Tip-over risk.** The six-section rack is 1.16 m tall. A small push near the top can overturn it, especially when empty. Neither base has passed a physical tip test. The [CPSC recommends securing shelving to the wall](https://www.anchorit.gov/). This design includes no tested restraint. Keep children away and do not use it where someone might climb on it or pull it over.

## Lighter MK3S+ build

[Compare the empty towers and get the print files](mk3s/) · [OpenSCAD](openscad/media_tower.scad) · [Fusion STEP and study files](fusion/) · [Blender 400 mm](blender/media_tower_400.blend) · [Blender 540 mm](blender/media_tower_540.blend)

The lighter build keeps the same joints and moves the shelf seams to the rear. With the 400 mm base and three open sections already printed, the remaining two sections, top and 44 shelves take about **1.36 kg and 114 hours**. That saves about **323 g and 18 hours**. Check the [stress, clearance and tipping results](analysis/media_stress.md) before committing to a full tower.

The video and print list below show the original build. Follow the [lighter print list](mk3s/#what-to-print-next) for the revised parts.

## Choose a build

Each section adds **eight rows**. The top counts as one section. The video shows six sections with 32 CD shelves, six DVD shelves and six [Blu-ray shelves](prototype/bluray/). Four rows are free for thicker cases or extra shelves. For 48 standard cases, print four more shelves in the widths you need.

| Sections | Rows | Height | PLA / time |
| ---: | ---: | ---: | ---: |
| 5 | 40 | 98 cm | 2.51 kg / 190 h |
| **6** | **48** | **116 cm** | **2.88 kg / 221 h** |
| 7 | 56 | 135 cm | 3.30 kg / 254 h |

Estimates cover the 400 mm base and a mixed set of 36, 44 or 52 shelves respectively. They use DVD shelves for all wide cases and exclude the fit test. The [slicer report](slicer_verification/prusa_mk3s_report.json) lists the exact mix and all-CD and all-DVD alternatives.

[Full tower](renders/render_black_pla_01_hero.png) · [Rear view](renders/render_black_pla_04_full_rear_3q.png) · [From sketch to model](renders/before_after_sketch_to_model.png)

**Already printed the base?** Keep the center hub and any well-seated tower sections. The original 400 mm ring matches the revised v4 base. Earlier sockets have slightly different clearances. Check the fit before continuing.

The optional [540 mm ring prototype](prototype/ring540/) adds 70 mm on each side and puts more PLA near the floor. It replaces the six outer parts with eight new ones. The hub, 6° tilt, height and case capacity stay the same.

## Print list

The counts below are **plate runs** for the six-section build shown in the video. Each file makes one part except plate 03, which makes two arcs. L and R indicate which side has the lip. One shelf holds one case.

| Part | STL | MK3S+ plate | Runs |
| --- | --- | --- | ---: |
| Fit test | [Coupon](stl/tolerance_tension_coupon.stl) | [00](gcode/00_calibration.gcode) | 1 |
| Center hub | [Hub](stl/base_center_hub.stl) | [01](gcode/01_base_hub_x1.gcode) | 1 |
| Side junction | [Side](stl/base_side_junction.stl) | [02](gcode/02_base_side_x2.gcode) | 2 |
| Outer arc | [Arc](stl/base_hollow_arc.stl) | [03 · pair](gcode/03_base_2arcs_x2.gcode) | 2 |
| Tower section | [Open socket](stl/tower_segment.stl) | [04](gcode/04_tower_seg_x5.gcode) | 5 |
| Tower top | [Closed top](stl/tower_top.stl) | [05](gcode/05_tower_top_x1.gcode) | 1 |
| CD shelf | [L](stl/u_shelf_left_lip.stl) · [R](stl/u_shelf_right_lip.stl) | [06](gcode/06_cd_shelf_L.gcode) · [07](gcode/07_cd_shelf_R.gcode) | 16 each |
| DVD shelf | [L](stl/u_shelf_dvd_left_lip.stl) · [R](stl/u_shelf_dvd_right_lip.stl) | [08](gcode/08_dvd_shelf_L.gcode) · [09](gcode/09_dvd_shelf_R.gcode) | 3 each |
| Blu-ray / 4K prototype | [L](prototype/bluray/bd_L.stl) · [R](prototype/bluray/bd_R.stl) | [L](prototype/bluray/bd_L.gcode) · [R](prototype/bluray/bd_R.gcode) | 3 each |

**Already printed DVD shelves?** They also fit Blu-rays if you center the case by eye. The [Blu-ray prototype](prototype/bluray/) lets you slide the case against the lip. For a standard Blu-ray SteelBook, the narrower shelf increases the minimum support on each arm from 10.4 mm to about 19.5 mm. Try one before printing a batch.

**Use the supplied G-code only with a matching printer and setup.** It was sliced for the Original Prusa i3 MK3S/MK3S+, 0.4 mm nozzle and black ELEGOO PLA. Otherwise, slice the STLs for your machine. The top is 240 mm long in its print orientation.

<details>
<summary>Print settings and first fit check</summary>

- [PrusaSlicer profile](profiles/mk3s_elegoo_pla_black.ini) · 0.20 mm layers · 20% cubic infill · three perimeters, four on the hub.
- Nozzle at 215 °C for layer one, then 208 °C. Bed at 65 °C, then 60 °C.
- No supports. Base and tower plates use 3–5 mm outer brims. Remove the brim before judging fit.
- The 29 g coupon tests a shelf tab and a base key. It does **not** test the large tower dovetail. Fit one actual section to the hub and one shelf to the section before starting a batch.

[Print layout](renders/render_04_prusa_print_layout.png) · [Part identification](renders/pieces/pieces_contact_sheet.png)

</details>

## Assemble the rack

1. **Lay out the base.** Put the hub socket up on a flat surface. Arrange the two side pieces and four arcs into a ring. Each pocket opens underneath. Align it above its matching key, keeping the joints loose enough to align the final seam. Seat the ring on both hub keys. Check that the whole rim rests flat. For the wider option, follow [its separate sequence](prototype/ring540/#assembly).
2. **Stack the tower.** Follow the 6° angle of the socket. The shelves should project toward the side the tower leans away from. Each 52 mm joint should seat flush. Stop if a seam rocks, opens under light handling, or requires hammering. Finish with the closed top.
3. **Fit the shelves.** With the lip up, align both tabs in one row. Support the tower from behind and press near the tabs until both shoulders meet the front face. The tips should project about 6 mm beyond the back.
4. **Check a case.** Start at the bottom. Slide the case against the lip of its matching shelf, spine toward you. Make sure it rests on both arms and comes out without lifting the shelf. Keep heavy cases low. Unload the rack before moving it.

![Black PLA render showing the shelf lips and the space between a row of CDs and a row of Blu-rays](renders/render_black_pla_02_closeup_cds.png)

### How much room does a case need?

The rows are 23 mm apart. Each shelf is 4 mm thick, leaving **19 mm clear**. Skipping one row gives **42 mm**. Measure the thickest part of a slipcover or box.

| Case | Shelf | Thickness | Space left above |
| --- | --- | ---: | ---: |
| Jewel case | CD | 10.4 mm | 8.6 mm |
| Digipak | CD | 12.5 mm | 6.5 mm |
| Blu-ray / 4K | Blu-ray | 12.5–14 mm | 5–6.5 mm |
| DVD | DVD | 14 mm | 5 mm |
| Blu-ray SteelBook | Blu-ray | 15 mm | 4 mm |
| DVD with sleeve | DVD | 15.5 mm | 3.5 mm |
| Box set, one skipped row | DVD | 36 mm | 6 mm |

## What has been checked

The Blender checks for [CD](analysis/jewel_case_full_audit.json), [DVD](analysis/dvd_bluray_audit.json) and [Blu-ray](prototype/bluray/fit.json) shelves found no case collisions in the modeled positions and withdrawal paths. A standard jewel case projects 16 mm past the shelf for a finger grip.

The [structural model](analysis/engineering_results.json) estimates 0.52 mm of shelf deflection under a 100 g CD and 0.80 mm under a 120 g DVD. Printed joints, long-term sag and resistance to a bump still need physical testing. A strong shelf can sit on a rack that tips easily. See the [base comparison](prototype/ring540/#what-changes) for the assumptions.

[Original sketch](sketch/original_sketch.png) · [Base and joints](renders/render_black_pla_03_base_and_rear.png) · [OpenSCAD](openscad/modular_cd_rack.scad) · [Blender and GLB models](blender/) · [Demo source](demo/)

<details>
<summary>Rebuild the original parts and run the checks</summary>

Run from the repository root. The generators overwrite their corresponding output files. Set `PRUSA_SLICER` if the command-line slicer is outside its default location.

```sh
uv run --with manifold3d --with trimesh python scripts/build_stls_manifold.py
uv run --with trimesh python scripts/verify_prusa_slicing.py
uv run --with numpy --with scipy --with trimesh --with matplotlib python scripts/run_fea_and_tension_tests.py
blender -b -P scripts/audit_regular_jewel_cases.py
blender -b -P scripts/audit_dvd_bluray_shelves.py
```

</details>
