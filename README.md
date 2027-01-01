# ![Disc rack — print and assembly guide for CDs, DVDs and Blu-rays](renders/guide/cover.jpg)

A modular, 3D-printable rack that keeps every spine in view. Pull out one case and the others stay put. Each empty shelf shows which format belongs there.

**[Get STLs](https://github.com/AdamNolle/cd-rack/raw/refs/heads/main/mk3s/labeled/disc-rack-stl.zip)** · [G-code](#print-the-parts) · [Assembly](#assembly) · [CAD](#cad-files)

[Download the 3D viewer](https://github.com/AdamNolle/cd-rack/raw/refs/heads/main/renders/empty-rack.html) and open it in your browser. Drag to rotate, zoom in on the tabs, or hide the shelves to see the tower.

> [!WARNING]
> **Secure the rack to a suitable wall support before loading.** The printed base can tip. No height has passed a physical tip test, and the kits include no restraint. Keep it unloaded if you cannot secure it. [Furniture anchoring guidance](https://www.safekids.org/safetytips/field_risks/tv-and-furniture-tip-overs)

## Choose a height

Each section adds eight rows. The closed top counts as one section. The three racks below have 48, 56 and 64 rows, all on the same 400 mm base.

<p align="center">
  <img src="renders/guide/heights.jpg" width="620" alt="Six, seven and eight sections from left to right, rendered at the same scale. The bottom twelve shelves are wider for films.">
</p>

| Build | Height | Cases | PLA · time |
| ---: | ---: | ---: | ---: |
| [6](mk3s/labeled/renders/rack_6_400.png) | 1,169 mm | 44 | 2.50 kg · 200 h |
| [7](mk3s/labeled/renders/rack_7_400.png) | 1,352 mm | 52 | 2.81 kg · 227 h |
| [8](mk3s/labeled/renders/rack_8_400.png) | 1,535 mm | 60 | 3.12 kg · 254 h |

Estimates cover a complete mixed rack from scratch, excluding the fit gauge and failed prints. Four rows stay open for thicker cases. For a collection of standard CDs, you can fill every row with a CD shelf.

<details>
<summary><strong>Already printed the base and three open sections?</strong></summary>

Keep the base and shafts if the rim sits flat, all joints seat flush and the shafts have eight pairs of slots at 23 mm spacing. Test the [two-tab gauge](mk3s/reuse/fit00.stl) on each shaft.

| Target | More open shafts | Remaining PLA · time |
| ---: | ---: | ---: |
| 6 sections | 2 | 1.40 kg · 117 h |
| 7 sections | 3 | 1.71 kg · 144 h |
| 8 sections | 4 | 2.02 kg · 171 h |

Each estimate includes the closed top and all the mixed shelves. To grow the rack later, add an open shaft under the same top and four more CD shelves of each hand.

</details>

## Pick the shelves

![CD, DVD and Blu-Ray engraved into the top surfaces of the three front rails](renders/guide/labels.jpg)

The front rail sits flat under the case. Each label is recessed **0.6 mm** and the [square side lip](mk3s/labeled/Square%20lip.png) stands **6 mm** above the deck. All three widths use the same tabs.

| Case | Width | Left lip | Right lip |
| --- | ---: | --- | --- |
| CD | 128.2 mm | [STL L](mk3s/labeled/stl/cd_L.stl) | [STL R](mk3s/labeled/stl/cd_R.stl) |
| DVD | 193.2 mm | [STL L](mk3s/labeled/stl/dvd_L.stl) | [STL R](mk3s/labeled/stl/dvd_R.stl) |
| Blu-ray | 174.6 mm | [STL L](mk3s/labeled/stl/bd_L.stl) | [STL R](mk3s/labeled/stl/bd_R.stl) |

Widths include the lip. A Blu-ray shelf is 18.6 mm narrower than a DVD shelf, which keeps a shorter case centered when you slide it against the lip.

**Check the case thickness.** A 4 mm deck on 23 mm centers leaves 19 mm of clear space. A 15 mm SteelBook has 4 mm to spare. For a 36 mm box, skip one row above it to get 42 mm of clearance.

## Print the parts

**[STL kit](https://github.com/AdamNolle/cd-rack/raw/refs/heads/main/mk3s/labeled/disc-rack-stl.zip)** for your slicer · **[MK3S+ G-code kit](https://github.com/AdamNolle/cd-rack/raw/refs/heads/main/mk3s/labeled/disc-rack-mk3s.zip)** for the matching setup only

The G-code is for an **Original Prusa MK3S+ with a 0.4 mm nozzle and ELEGOO standard black PLA**. Preview each plate before printing. Both kits include the [plate list](mk3s/labeled/plates.csv) and a [quick start](mk3s/labeled/START.txt).

1. **Check the fit.** Print one open shaft if you need one, then print `fit00`. Press both tabs into a low row and a high row. The shoulders should sit flush without rocking. If the gauge binds or slips out, [check the fit before continuing](mk3s/reuse/README.md#first-print).
2. **Try one shelf.** Start with `bd_L` to see the smallest lettering. On a secured section, check that the case rests on both arms and slides out without pulling the shelf loose. Check for sag before printing a batch.
3. **Choose the column for 6, 7 or 8 sections.** Each shelf pair is one L and one R. The G-code plate for the arcs makes two per run, so run it twice. Count successful test parts toward the totals.

| Part | 6 | 7 | 8 |
| --- | ---: | ---: | ---: |
| [Hub](stl/base_center_hub.stl) | 1 | 1 | 1 |
| [Side junction](stl/base_side_junction.stl) | 2 | 2 | 2 |
| [Arc](stl/base_hollow_arc.stl) | 4 | 4 | 4 |
| [Open shaft](stl/tower_segment.stl) | 5 | 6 | 7 |
| [Closed top](stl/tower_top.stl) | 1 | 1 | 1 |
| CD pairs | 16 | 20 | 24 |
| DVD pairs | 3 | 3 | 3 |
| Blu-ray pairs | 3 | 3 | 3 |

<details>
<summary>Slicer settings and seam placement</summary>

Start with the [PrusaSlicer profile](profiles/mk3s_elegoo_pla_black.ini). For the engraved shelves, use 0.20 mm layers, three perimeters, four solid layers above and below, 12% cubic infill and no supports. Print flat with the text up, tabs at the back and the seam set to rear.

The supplied plates start at 215 °C on a 65 °C bed, then run at 208 °C and 60 °C. The shelf G-code already sets flow to 95%. The main perimeter starts at the tab ends on the first 20 layers and at the rear of the lip on the next 30. The [lettering preview](mk3s/labeled/paths.png) shows the paths in contrasting colors for clarity. The print uses one filament.

</details>

## Assembly

1. **Build the ring.** Place the hub socket up on a flat surface. Fit the two sides and four arcs together with the pockets facing down. Leave the joints loose until the last seam aligns. Seat the ring on both hub keys and check that the whole rim rests flat.
2. **Stack the shafts.** Follow the socket’s 6° tilt. The shelves extend in the opposite direction to the lean. Seat each joint flush, finish with the closed top and secure the rack before loading. Stop if a joint rocks, cracks or needs hammering.
3. **Install the shelves.** Support the shaft from behind and press near both tabs until the shoulders meet the shaft. Keep the friction ribs intact. The tips should project about 6 mm out the back.
4. **Load from the bottom.** Keep heavier cases low. For the pictured mix, use DVDs on rows 1–6, Blu-rays and 4K cases on 7–12 and CDs above. Skip rows **13, 24, 35 and 46**. Count every row, including gaps. Use R on odd rows and L on even rows.

[Watch the 28-second assembly film](https://github.com/AdamNolle/cd-rack/raw/refs/heads/main/renders/assembly_instructions.mp4) · [View the stills](renders/instructions_contact_sheet.png)

The film shows the original shelves. The tabs and assembly sequence carry over to the engraved set.

## CAD files

- **[OpenSCAD](openscad/)** — Keep the files together, open `media_tower.scad` and choose a square-lip preset. Set `label_depth` to zero for a blank rail.
- **[Fusion STEP solids](mk3s/labeled/cad/)** — Six individual engraved shelves, ready to import. Each file contains one solid.
- **Blender** — [All six shelves](mk3s/labeled/Shelves.blend) · [6 sections](mk3s/labeled/blender/rack_6_400.blend) · [7 sections](mk3s/labeled/blender/rack_7_400.blend) · [8 sections](mk3s/labeled/blender/rack_8_400.blend)

### What the checks cover

The [current shelf checks](mk3s/labeled/checks.json) cover 18 modeled case and withdrawal combinations, tab geometry, layer paths and bed bounds. Printed fit, label contrast, long-term sag and stability still need physical testing.

<details>
<summary>Earlier designs, engineering notes and source files</summary>

The earlier assemblies use different shelf profiles. Use the kits above for the square lips and engraved labels.

- [Original sketch](sketch/original_sketch.png) · [Design overview](DESIGN_HISTORY.md) · [Original parts](stl/) · [Lightweight shelves](mk3s/)
- [Four-section reuse guide](mk3s/reuse/) · [540 mm ring](prototype/ring540/) · [600 mm ring and earlier Fusion assemblies](prototype/ring600/)
- [Load and tipping calculations for earlier shelves](analysis/reuse.md) · [Lightweight shelf study](analysis/media_stress.md)
- [Build the engraved models](mk3s/labeled/) · [Print kit generator](scripts/print_kits.py) · [Viewer and film source](demo/)

</details>
