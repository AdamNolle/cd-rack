# 540 mm ring prototype

An all-printed alternative for the [v5.1 media tower](../../README.md). Keep the center hub, tower sections, top and shelves. Set the original two side junctions and four arcs aside. The new ring adds 70 mm of floor space on each side and about 1.05 kg at the bottom.

![Assembly render showing four blue bridges above the keyed pieces](assembly.jpg)

> [!WARNING]
> This prototype has been modeled and sliced. It has **no physical tip, joint strength or durability test**. A wider ring cannot guarantee stability or replace an appropriate restraint. See the [CPSC guidance on shelving](https://www.anchorit.gov/).

## What changes

Estimated horizontal force at the top to start tipping a six-section tower on a level floor, in the least stable direction. Higher means more force in this model.

| Load | Original 400 mm | Prototype 540 mm |
| --- | ---: | ---: |
| 44 shelves, empty | 4.4 N | 8.5 N |
| 44 shelves, loaded | 11.6 N | 18.4 N |
| 48 shelves, empty | 4.6 N | 8.8 N |
| 48 shelves, loaded | 12.5 N | 19.6 N |

Both comparisons use 32 CD shelves and either 12 or 16 wide shelves, half bearing DVDs and half bearing Blu-rays. They use the original DVD shelf for both film formats. The [narrower Blu-ray variant](../bluray/) saves about 2 g per shelf. The assumed cases weigh 100 g for a CD or Blu-ray and 120 g for a DVD. Actual steel cases and boxed sets can differ.

The [calculation](../../scripts/compare_rings.py) balances gravity against a steady top push. It assumes a rigid assembly with contact out to the rim. **If the hub twists, a joint lifts or the ring flexes, the real tipping force could be much lower.** The model does not cover sliding, impacts or uneven floors. [Results for four to seven sections](comparison.json).

## Print the outer pieces

The eight pieces take approximately **1.45 kg and 74.7 hours** in addition to any parts already printed. Each plate prints one piece. Start with one side and check the fit on your hub before printing the rest.

| Part | Quantity | Per print | MK3S+ plate |
| --- | ---: | ---: | --- |
| [Side junction](side.stl) | 2 | 303.5 g | [Side](side_x2.gcode) |
| [Keyed arc](keyed_arc.stl) | 2 | 146.9 g | [Arc](keyed_arc_x2.gcode) |
| [Bridge](bridge.stl) | 4 | 137.2 g | [Bridge](bridge_x4.gcode) |

The [slicer checks](plates.json) use the [MK3S/MK3S+ PLA profile](../../profiles/mk3s_elegoo_pla_black.ini), 0.4 mm nozzle, 0.20 mm layers, four perimeters, 45% cubic infill, 4 mm outer brim and no supports. For other setups, slice the STLs yourself.

## Assembly

1. Lay the original hub flat with the socket up. Lower the side junctions onto its keys.
2. Position the two keyed arcs at the front and rear. You should see four equal spaces and eight exposed keys.
3. Lower each bridge onto a pair of keys. Both underside pockets must seat together. Check that the base lies flat and all seams close.
4. Fit the unloaded tower section by section. Stop if a joint opens, a part rocks or the hub lifts separately from the rim. Do not lift the assembly by its tower.

The [demo](../../renders/assembly_instructions.mp4) shows the wider ring from 8 to 12 seconds. The other shots use the original base.

## Regenerate

From the repository root, omit `--slice` to check the geometry and write only STLs. Slicing requires the macOS PrusaSlicer path in the verification script. The geometry checks sample vertical insertion and test that the raised keys engage the pocket ceilings.

```sh
uv run --with manifold3d --with trimesh python scripts/wide_ring.py --slice
python3 scripts/compare_rings.py
```
