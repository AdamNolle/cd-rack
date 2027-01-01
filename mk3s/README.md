# Lighter shelves for the Prusa i3 MK3S+

This page covers the tapered version. [Get the current square-lip shelves with format labels](labeled/).

Use the original hub, tower joints and 23 mm row spacing. The new shelves have narrower rails, rounded front corners and a side lip that slopes down at the finger grip. All three widths use the same tabs.

| 400 mm ring | 540 mm ring prototype |
| :---: | :---: |
| [![Empty tower with the original base](../renders/media_tower_400.png)](../blender/media_tower_400.blend) | [![Empty tower with the wider base](../renders/media_tower_540.png)](../blender/media_tower_540.blend) |
| [Blender](../blender/media_tower_400.blend) · [Fusion STEP](../fusion/media_tower_400.step) | [Blender](../blender/media_tower_540.blend) · [Fusion STEP](../fusion/media_tower_540.step) |

[OpenSCAD](../openscad/media_tower.scad) · [Fusion setup](../fusion/) · [Stress and fit tests](../analysis/media_stress.md) · [Assembly sequence](../README.md#assemble-the-rack)

> [!WARNING]
> The empty 400 mm version can tip under a small push. Reducing print mass makes this worse. The [540 mm ring](../prototype/ring540/) improves the calculated tipping margin but requires about 1.45 kg of new prints if replacing an existing rim. Neither version has passed a physical stability test. Do not assume the full tower is safe to leave freestanding.

## What to print next

If the base and three open sections are already done, **start with the [two-tab gauge](reuse/README.md)**. Then try one shelf under the heaviest expected case load in a secured section. The [reinforced options](reuse/) use the same tabs. Keep the three original sections at the bottom.

| Part | STL | MK3S+ G-code | From scratch | After base + 3 sections | PLA each |
| --- | --- | --- | ---: | ---: | ---: |
| Open section | [STL](../stl/tower_segment.stl) | [Section](gcode/tower_segment.gcode) | 5 | 2 | 162 g |
| Closed top | [STL](../stl/tower_top.stl) | [Top](gcode/tower_top.gcode) | 1 | 1 | 158.5 g |
| CD | [L](stl/cd_L.stl) · [R](stl/cd_R.stl) | [L](gcode/cd_L.gcode) · [R](gcode/cd_R.gcode) | 16 each | 16 each | 18.2 g |
| Blu-ray / 4K | [L](stl/bd_L.stl) · [R](stl/bd_R.stl) | [L](gcode/bd_L.gcode) · [R](gcode/bd_R.gcode) | 3 each | 3 each | 24.2 g |
| DVD | [L](stl/dvd_L.stl) · [R](stl/dvd_R.stl) | [L](gcode/dvd_L.gcode) · [R](gcode/dvd_R.gcode) | 3 each | 3 each | 25.6–25.7 g |

For a new 400 mm base use [plates 01–03](../README.md#print-list) unchanged. The larger prototype uses plate 01 and [eight outer pieces](../prototype/ring540/). Both assemblies put DVDs lowest, then Blu-rays, then CDs. Counting from one, leave rows 13, 24, 35 and 46 open. The lip alternates by row, starting on the right. Choose widths to suit the collection.

| Same 44 shelves, 400 mm ring | Original | Revised | Saved |
| --- | ---: | ---: | ---: |
| Complete build | 2,872 g · 219.7 h | 2,460 g · 196.8 h | 412 g · 22.9 h |
| Remaining after base and three open sections | 1,687 g · 132.3 h | 1,364 g · 114.2 h | 323 g · 18.1 h |

[PrusaSlicer estimates](plates.json) use the dedicated Blu-ray shelf on both builds. They exclude the coupon, failed prints and any replacement ring.

## Print orientation and seams

Use these G-code files only with the matching Original Prusa i3 MK3S/MK3S+, 0.4 mm nozzle and ELEGOO black PLA. Preview the toolpaths before printing. For other setups, reslice the STLs. The [starting profile](../profiles/mk3s_elegoo_pla_black.ini) needs the following overrides.

- **All eight plates** use 0.20 mm layers, three perimeters, 12% cubic infill, four bottom layers, rear seam, avoid crossing perimeters, no skirt and no supports. The nozzle runs at 215 °C then 208 °C, the bed at 65 °C then 60 °C. Leave the base on its original settings.
- **Shelves** print flat with four top layers and no brim. Rotate the STL **180° around Z** so the tabs point to the back of the bed. The supplied G-code already includes this turn. All six slices start the external perimeter at the tab ends for layers 1–20 and at the back of the lip for layers 21–50. Check the tab ends for a raised seam before inserting them. Keep the friction ribs intact.
- **Tower** prints lying down in the supplied orientation with five top layers. Use a 4 mm outer brim for the regular section and 3 mm for the top, both with a 0.15 mm gap. Slots introduce additional perimeter starts. Trim the brim and remove any proud beads on the seating faces before stacking. Keep the joint faces square.

## Rebuild

Use the OpenSCAD part selector to export one STL at a time. Keep the repository folders together for the 540 mm imports. The scripts use the checked-in meshes and the six-section layout. Changing the OpenSCAD layout also requires updating [the assembly placements](../scripts/media_assembly.py) for the other formats.

The local checks used Python 3.13, CadQuery 2.8, trimesh, manifold3d, Gmsh, scikit-fem, NumPy, SciPy and Matplotlib. Set `PRUSA_SLICER` to override the slicer path. Run from the repository root.

```sh
python scripts/slice_media.py
python scripts/check_media.py
python scripts/step_assembly.py
python scripts/prepare_fusion_study.py
python scripts/step_stress.py
python scripts/plot_shelf.py
blender -b --factory-startup --python-exit-code 1 -P scripts/blender_media.py
```
