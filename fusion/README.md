# Media tower in Fusion

The [reinforced models](../prototype/ring600/README.md#complete-models) add six complete assemblies with 400 or 600 mm bases, plus the 600 mm rim and its three component types. These ten additional F3D and STEP pairs live in [the prototype CAD folder](../prototype/ring600/cad/).

Open the [400 mm assembly](media_tower_400.step) or [540 mm assembly](media_tower_540.step) in Fusion. Each shows five regular sections, a closed top and 44 empty shelves. Both are 1,167.7 mm tall including the highest shelf lip. The assemblies contain **57 and 59 solids** respectively. The numbered parts use millimetres.

These are STEP boundary representations made from the print meshes. Curves retain the facets of the STLs. The [OpenSCAD model](../openscad/media_tower.scad) holds the editable parameters. OpenCascade reopened both assemblies and checked solid count, validity, volume and overall dimensions.

## Native archives

Fusion exported **27 F3D archives** from local STEP solids. The three assemblies use the light shelves. Each replacement part is also a separate solid in both formats.

| Assembly | Solids | Native | Exchange |
| --- | ---: | --- | --- |
| 400 mm ring, three open shafts and top, 30 shelves | 41 | [F3D](reuse_400.f3d) | [STEP](reuse_400.step) |
| 400 mm ring, five open shafts and top, 44 shelves | 57 | [F3D](media_tower_400.f3d) | [STEP](media_tower_400.step) |
| 540 mm ring, five open shafts and top, 44 shelves | 59 | [F3D](media_tower_540.f3d) | [STEP](media_tower_540.step) |

Start with [fit00](fit00.f3d), the [reinforced Blu-ray shelf](bd_R_web.f3d) or the [closed top](tower_top.f3d). The 21 individual designs include both rim sets, the common hub, both shaft types, six light shelves, four reinforced shelves and three gauges. The three additional study files have split faces for applying loads. These imported solids have no sketch timeline or solved studies.

To recreate missing archives, open **Scripts and Add-Ins**, add the [MediaTower folder](MediaTower/) under Scripts and run **MediaTower**. Keep the script beside the STEP directory as arranged here. It imports each STEP into a new document, verifies solid counts, exports locally and closes that document. It skips existing archives. Move old F3Ds aside first if regenerating changed designs.

## Static stress comparison

**Fusion solve pending.** The [independent finite-element results](../analysis/media_stress.md) use Gmsh and scikit-fem. The study files below have six selectable patches for setting up comparable Fusion loads. They contain geometry only. A STEP round trip preserved all six faces and the original solid volume in OpenCascade.

| Right lip | Plain solid | Study solid | Mass | Total Y force | Total Z force |
| --- | --- | --- | ---: | ---: | ---: |
| CD | [STEP](cd_R.step) | [Study](cd_R_study.step) | 100 g | −0.10254 N | −0.97563 N |
| Blu-ray / 4K SteelBook | [STEP](bd_R.step) | [Study](bd_R_study.step) | 200 g | −0.20508 N | −1.95125 N |
| DVD | [STEP](dvd_R.step) | [Study](dvd_R_study.step) | 120 g | −0.12305 N | −1.17075 N |

1. Open a study solid in its supplied print coordinates. Start a **Static Stress** study. Use a linear isotropic test material with Young's modulus 1,800 MPa and Poisson's ratio 0.35. Leave self-weight off to match the comparison.
2. Fix the four 10.6 × 27.8 mm rectangular faces on the two rear tabs, one above and one below each tab. The independent model holds nodes through the slot region, so expect some differences at the restraint.
3. Apply the table force across the two 8.2 × 50 mm rectangles on the tops of the rails. X is zero. Split the total equally if applying separate loads. The components already account for the 6° tilt. Check the arrows point down and toward the tabs.
4. Check for merged faces after import. If needed, split the top surface at X = ±58.4, ±81.6 or ±90.9 mm and Y = 71, 68 or 67.5 mm for CD, Blu-ray or DVD respectively. These coordinates are rectangle centers. The four fixture centers are X = ±42.5, Y = −14 and Z = 0 or 4 mm.
5. Use quadratic elements, compare 4.2 and 3.2 mm nominal sizes, then refine near the tab roots and through the 4 mm thickness. Check [Autodesk's solve requirements](https://www.autodesk.com/support/technical/article/caas/sfdcarticles/sfdcarticles/How-to-set-up-a-Static-Stress-Simulation-to-solve-without-cloud-credits-in-Fusion-360.html) and the cost shown before submitting. Compare maximum displacement, reaction balance and the stress pattern away from fixture edges.

The [hub](base_center_hub.step) and [segment](tower_segment.step) are separate solids for component studies. Fixing the bottom of an entire tower would suppress tipping. See the separate [overturning calculation](../analysis/media_stress.md#freestanding-stability).
