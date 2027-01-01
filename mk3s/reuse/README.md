# Keep the 400 mm base and three shafts

The gauge below fits both shelf versions. Follow the [current guide](../../README.md#choose-a-height) for square lips, engraving and updated estimates. The shelf links on this page refer to the tapered design.

The printed shafts have eight pairs of slots at 23 mm pitch. Their 52 mm joints seat flush and feel solid. **Keep all three and the base.** Before loading, check that the entire rim sits flat, the hub stays seated, and the joints show no cracks, whitening, opening or rocking. If one joint fails, isolate the damaged part by swapping sections while unloaded. Replace only the part that consistently fails.

> **Secure the rack before loading.** Either height can overturn under a small push. The printed ring has no tested restraint. Use a suitable anti-tip restraint attached to a sound structural support. If that is impractical, keep the rack unloaded and do the tests on a separately secured section. [Safe Kids guidance](https://www.safekids.org/safetytips/field_risks/tv-and-furniture-tip-overs) · [Stress and tipping calculations](../../analysis/reuse.md)

## First print

Generate the gauge and webbed shelf G-code locally with [reuse_parts.py](../../scripts/reuse_parts.py), or slice the STL files with the settings below.

Print **[fit00.stl](fit00.stl)** on the matching MK3S+ with a 0.4 mm nozzle and ELEGOO standard black PLA. Preview the plate first. The test takes about **29 minutes and 5.6 g**. For any other setup, reslice the [STL](fit00.stl). The paired tabs check both slots at their actual 85 mm center spacing. This is a fit gauge only.

1. Let the part cool. Remove loose strands and any isolated seam blob. Preserve the raised ribs. Hold one shaft securely and press the gauge squarely near both tabs. Avoid hammering, levering or twisting.
2. Try a low and a high row on **each** shaft. Both shoulders should meet the front face, with about 6 mm visible at the back. The gauge should stay seated without rattling and come out with a deliberate straight pull. Stop on cracking, whitening, excessive force or a loose fit.
3. If one row binds, inspect that row for debris and a raised seam. If all bind only at the bottom edge of the print, check the first layer. If the entire 4 mm tab is too thick, fix the print setup first. The narrower gauges change width only.

| Gauge | Grip holes | Width removed per side | When to use |
| --- | ---: | ---: | --- |
| [00 STL](fit00.stl) | 1 | 0 | Start here. All supplied shelves use these tabs. |
| [03 STL](fit03.stl) | 2 | 0.03 mm | Only if 00 still binds across clean slots. Check retention again. |
| [06 STL](fit06.stl) | 3 | 0.06 mm | Diagnostic only. Its 11.16 mm stop can pass freely through a nominal 11.20 mm slot. |

If 03 works best, set `tab_relief=0.03` on the shelf in [OpenSCAD](../../openscad/media_tower.scad), render, export and reslice one sample. Keep spacing and scale at 100%. If 00 is loose or only 06 goes in, measure the tab thickness, widths at the core and stop, and slot openings on both axes. Check extrusion before changing the tower. **Do not batch-print loose shelves.**

## Try one loaded shelf

Use the wide shelf that fits the heaviest case you own. For a Blu-ray SteelBook, start with [bd_R_web.stl](bd_R_web.stl), about 26 g and 1 h 58 min. Use [cd_R.gcode](../gcode/cd_R.gcode) for a collection of jewel cases. The reinforced versions add two flat triangles at the back of the opening. The 4 mm deck, lip, outside envelope and tabs are unchanged.

Secure one section low over a clear surface. Measure both front corners unloaded. Use an expendable case of matching dimensions and mass, centered across both rails. Repeat the measurement immediately, after 24 hours and after a week. Unload and check for permanent sag. Test the adjacent case with the shelf above loaded. Keep a spare row above thick cases if withdrawal is tight. Stop if the shelf pulls out with the case, rocks, cracks, droops progressively or fails to recover. A sample cannot verify long-term strength.

| Reinforced shelf | Left lip | Right lip |
| --- | --- | --- |
| Blu-ray / 4K | [STL](bd_L_web.stl) | [STL](bd_R_web.stl) |
| DVD | [STL](dvd_L_web.stl) | [STL](dvd_R_web.stl) |

## Finish the rack

The shorter build uses the three existing shafts plus **one [closed top](../gcode/tower_top.gcode)**. The full build adds **two [open shafts](../gcode/tower_segment.gcode)** below that same top. Start with the shorter build if 30 cases are enough. Leave the top removable. The top alone is about 159 g and 14 h 48 min.

| 400 mm ring | Height | Rows used | CD L/R | BD L/R | DVD L/R | Remaining with reinforced wide shelves | All light |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Three shafts + top | 802 mm | 30 of 32 | 9 each | 3 each | 3 each | 812 g · 65.5 h | 785 g · 63.9 h |
| Five shafts + top | 1,168 mm | 44 of 48 | 16 each | 3 each | 3 each | 1,391 g · 115.7 h | 1,364 g · 114.2 h |

Estimates exclude gauges, failures and the already printed parts. Count a successful test shelf toward the totals. Number rows from the bottom. Put DVDs in 1–6, Blu-rays in 7–12 and [CD shelves](../README.md#what-to-print-next) above. Leave 13 and 24 free, plus 35 and 46 on the tall build. Use right lips on odd rows. Adjust the mix to your collection and keep heavy cases low.

## Printer setup

- Use the [project profile](../../profiles/mk3s_elegoo_pla_black.ini) and [light plate settings](../README.md#print-orientation-and-seams). For gauges and shelves use 0.20 mm layers, three perimeters, four top and bottom layers, 12% cubic infill, rear seam, no supports or brim. Rotate these STLs 180° around Z so tabs face the back of the bed. The G-code already includes that rotation.
- The checked files request 215 then 208 °C at the nozzle and 65 then 60 °C on the bed. Leave XY compensation at zero. Start with 0.20 mm elephant-foot compensation. The first layer should have fused lines without gaps or ridges. See [Prusa first layer](https://help.prusa3d.com/article/first-layer-calibration-i3_112364) and [elephant foot](https://help.prusa3d.com/article/elephant-foot-compensation_114487).
- Keep the existing flow baseline when comparing fits. The start code already sets **M221 S95** with extrusion multiplier 1.00. Setting the slicer multiplier to 0.95 as well would give 90.25% combined. If problems persist, [calibrate flow](https://help.prusa3d.com/article/extrusion-multiplier-calibration_2257) with that spool. Filament diameter tolerance does not specify finished joint accuracy.

## Design files

[Short assembly preview](../../renders/reuse_400.png) · [Fusion F3D](../../fusion/reuse_400.f3d) · [STEP](../../fusion/reuse_400.step) · [Blender](../../blender/reuse_400.blend) · [All 21 individual parts in Blender](../../blender/rack_parts.blend) · [Fusion parts and tall assemblies](../../fusion/README.md)

The assembled Fusion and Blender models show the light shelves. The reinforced replacements have the suffix `_web`. In [OpenSCAD](../../openscad/media_tower.scad), use the included Customizer presets or set `sections=4` and `webs=true` to see the short reinforced layout. Select one part for printing. Keep the companion SCAD file and prototype directory alongside the project. The Blender parts catalog spreads objects out for selection and is larger than a print bed.
