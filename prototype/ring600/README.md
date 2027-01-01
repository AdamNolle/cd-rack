# Six to eight sections on a 400 or 600 mm ring

The assemblies and estimates here use the earlier tapered shelves. For engraved shelves on the 400 mm base, use the [current print guide](../../README.md#choose-a-height).

Use the existing 400 mm base for the standard print list. The optional 600 mm ring reuses the center hub and replaces all six outer parts. It uses printed PLA alone. The new wings overlap 40 mm of each hub end. Ten sliding butterfly keys join the rim sections from the inside. The assembled diameter is 600 mm (23.6 inches). The base prints with its visible top on the sheet.

**Neither configuration has passed a physical stability test.** A push on a flexible three-section stack cannot establish the margin at full height. Secure the tall rack to a suitable wall support before use. There is no validated printed restraint here. Keep it unloaded if you cannot secure it. See [Safe Kids guidance](https://www.safekids.org/safetytips/field_risks/tv-and-furniture-tip-overs).

## Print list with three shafts already finished

### Complete models

| Sections | 400 mm base | 600 mm prototype |
| --- | --- | --- |
| 6 | [Fusion](cad/rack_6_400.f3d) · [STEP](cad/rack_6_400.step) · [Blender](blender/rack_6_400.blend) | [Fusion](cad/rack_6_600.f3d) · [STEP](cad/rack_6_600.step) · [Blender](blender/rack_6_600.blend) |
| 7 | [Fusion](cad/rack_7_400.f3d) · [STEP](cad/rack_7_400.step) · [Blender](blender/rack_7_400.blend) | [Fusion](cad/rack_7_600.f3d) · [STEP](cad/rack_7_600.step) · [Blender](blender/rack_7_600.blend) |
| 8 | [Fusion](cad/rack_8_400.f3d) · [STEP](cad/rack_8_400.step) · [Blender](blender/rack_8_400.blend) | [Fusion](cad/rack_8_600.f3d) · [STEP](cad/rack_8_600.step) · [Blender](blender/rack_8_600.blend) |

For [OpenSCAD](../../openscad/media_tower.scad), keep the SCAD files together and select the matching preset. The Fusion archives contain imported solids without a sketch timeline. The [base file](../../openscad/ring600.scad) also exports individual print parts.

Choose a single row. Print one closed top, three left and three right reinforced Blu-ray holders, and three left and three right reinforced DVD holders for any height. Add the open shafts and CD holders below. The top counts toward the total height. All counts are runs of a single-part plate.

| Sections | Height | Cases / rows | More shafts | CD holders per hand | Remaining PLA / hours on existing base | Renders |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 6 | 1,168 mm | 44 / 48 | 2 | 16 | 1,391 g / 115.6 | [400](renders/rack_6_400.png) · [600](renders/rack_6_600.png) |
| 7 | 1,351 mm | 52 / 56 | 3 | 20 | 1,698 g / 142.2 | [400](renders/rack_7_400.png) · [600](renders/rack_7_600.png) |
| 8 | 1,534 mm | 60 / 64 | 4 | 24 | 2,006 g / 168.7 | [400](renders/rack_8_400.png) · [600](renders/rack_8_600.png) |

Load DVDs on rows 1–6, Blu-rays on 7–12 and CDs above. Skip rows 13, 24, 35 and 46. Right lip on odd rows. Use an extra empty position for thick cases if needed. Check fit and loaded sag before running batches. Estimates exclude gauges, replacement rim and failures.

## Finish and seam placement

All plates are for an Original Prusa MK3S+ with a 0.4 mm nozzle and ELEGOO standard black PLA. Inspect in PrusaSlicer before printing. The start code applies M221 S95. Slices use the project profile and no generated supports. Do not rotate or scale the G-code.

- The new shaft and top lie flat, turned −0.7° around Z with rear seams. In each file, 138 of 140 longest external loop starts fall at the lower shoulder corner. Two starts fall on the tenon. Straight rear seams previously started near the middle of the side. Aligned and nearest trials put more starts at the socket or varied the corner. Internal slots and windows still have separate starts. The median openings on layer 70 are 11.20 × 4.28 mm, calculated from the perimeter path and nominal bead width.
- CD and reinforced wide holders print tabs toward the back. All 20 deck layers start at the ends of the tabs and 30 lip layers near the tower. Check for a raised seam before insertion.
- The wing and arc use rear seams. The main starts cluster at a sector joint. The joints themselves remain visible. Keep the same clean build sheet for all ten pieces so the assembled ring has a consistent top texture. The lock uses aligned seams near the waist.
- The [plate report](plates.json) lists actual start coordinates, bed bounds and times. Inspection of generated paths cannot predict stringing, blobs, shrinkage or first-layer quality.

## Optional 600 mm rim

[Assembled STEP](cad/ring600.step) · [Printable meshes](stl/) · [Slicing script](../../scripts/tall_print.py) · [Blender assemblies](blender/)

Test on a level surface with the rack disassembled. Do not force any joint.

1. Print **trial** once for two matching sample blocks and **lock** once for a single key. Place the cut faces together with the open ends aligned. Push the tapered end into the opening. It should seat by hand and stay in place without rocking. The nominal socket offset is 0.16 mm per face. Stop if a key moves freely, jams, splits or backs out. A key driven fully into the blind slot may be hard to remove. Use these as expendable samples.
2. Print **hub_test** once. Flip it over and lower it over a bare hub end. Check both ends. The pocket fits the original hub key, with 0.35 mm lateral clearance per side around the beam and 0.36 mm over the top. Check for interference from elephant foot, brim and seam beads. Only proceed after both tests work.
3. Print **wing twice**, **arc eight times** and **locks10 once**. One locks10 plate makes all ten keys. Print one wing and arc first to verify full parts. Each wing uses four walls and 20% cubic infill, each arc four walls and 15%. Both use 0.24 mm layers after a 0.20 mm first layer. The locks use four walls, 65% cubic and 0.20 mm layers. The cap on each wing must face up in use.
4. Lower the two wings over opposite ends of the original hub. Arrange four arcs in each gap with all sockets facing inward. Dry-fit the entire circle before inserting keys. Press one key radially outward into each seam, tapered end first, until recessed about 1 mm. Check full floor contact, tight seams and key retention. Stop if the hub twists, a seam lifts or a key migrates. Do not move the assembly by lifting the tower.

The rim adds **1,407 g and 69.5 hours** of printing, excluding about 103 g and 6.3 hours of trial pieces. The [infill comparison](infill.json) tested 15%, 20% and 28%. Keeping the wings at 20% and reducing the arcs to 15% saves 92 g versus 20% throughout. The previous 540 mm rim used about 1,450 g and 74.7 hours. Neither infill nor the new locks have a measured structural rating.

## Stability comparison

Estimated horizontal force at the highest point to initiate overturning in the least stable direction. Columns show the rack with shelves empty and with the standard mixed case set. Bare frames can tip more easily. Do not test these values by pushing the assembled rack.

| Sections | 400 empty / loaded | 540 empty / loaded | 600 empty / loaded |
| --- | ---: | ---: | ---: |
| 6 | 4.11 / 10.80 N | 8.00 / 17.35 N | 8.78 / 19.23 N |
| 7 | 3.81 / 11.32 N | 7.34 / 17.55 N | 8.07 / 19.41 N |
| 8 | 3.55 / 11.86 N | 6.79 / 17.84 N | 7.50 / 19.68 N |

[Results](checks.json) use slicer masses, mesh centroids, a centered base mass, 100 g CDs and Blu-rays and 120 g DVDs. The ideal static threshold is weight times projected distance to the edge divided by push height. The 600 mm floor contact radius is 299 mm after the bevel. The model assumes the ring acts as one rigid body on a level floor. It omits joint slip, floor irregularity, flex, key withdrawal, sliding and impacts. A taller version holds more cases, which explains the increase under full loading. Never rely on cases as ballast.

The assembly checks found no volumetric overlap at sampled lowering positions or along all ten radial insertion paths at 2 mm increments. A simulated 1 mm relative lift causes solid interference at the fitted keys and hub caps. This confirms the intended geometric engagement only. No material or fatigue limit is implied.

## Rebuild

Run scripts/tall_print.py, scripts/tall_check.py and scripts/tall_cad.py from the project root. Use Blender in background mode with scripts/blender_media.py and the flag `-- --tall`. In openscad/media_tower.scad choose 400 or 600, six to eight sections and webs enabled. The 600 mm component selector lives in openscad/ring600.scad. Changing dimensions also requires updating the bed transforms and checking every fit again.
