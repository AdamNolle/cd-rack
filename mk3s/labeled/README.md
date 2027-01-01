# Square-lip U shelves

[Complete STL kit](disc-rack-stl.zip) · [Plate counts](plates.csv) · [MK3S+ G-code and setup requirements](../../README.md#print-the-parts)

The 2.6 mm side wall rises 6 mm above the deck all the way to the front. The front corners are square. Inside corners keep their radii. Each label sits 0.6 mm below the top of the 4 mm front rail. Read it from the front looking down.

| Format | Left lip | Right lip | Preview |
| --- | --- | --- | --- |
| CD | [STL](stl/cd_L.stl) · [STEP](cad/cd_L.step) | [STL](stl/cd_R.stl) · [STEP](cad/cd_R.step) | [CD](CD.png) |
| DVD | [STL](stl/dvd_L.stl) · [STEP](cad/dvd_L.step) | [STL](stl/dvd_R.stl) · [STEP](cad/dvd_R.step) | [DVD](DVD.png) |
| Blu-Ray | [STL](stl/bd_L.stl) · [STEP](cad/bd_L.step) | [STL](stl/bd_R.stl) · [STEP](cad/bd_R.step) | [Blu-Ray](Blu-Ray.png) |

[Square corner](Square%20lip.png) · [All six parts in Blender](Shelves.blend) · [400 mm assemblies](blender/) · [OpenSCAD presets](../../openscad/media_tower.json)

Open [media_tower.scad](../../openscad/media_tower.scad) with its sibling files and select a square lip preset. The wide shelves include reinforcement. Set `label_depth` to zero for a blank rail. Print flat with the text up and tabs at the back. Try one Blu-Ray shelf first to check the small letters in your filament and lighting.

The [checks](checks.json) cover tab geometry, case clearance, straight withdrawal and sliced paths. [Layer 20](paths.png) shows the extrusion outlines around the lettering. The preview uses contrasting lines to make the paths visible. Prints use one colour. The checks do not establish physical strength or tip resistance.

Run `python scripts/labeled_shelves.py` from the project root to rebuild the STLs, STEP solids and local MK3S+ G-code. Use Blender in background mode with `scripts/blender_shelves.py` for the parts and `scripts/blender_media.py -- --labeled` for the assemblies.
