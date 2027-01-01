# Checks for the three printed shafts

**Keep the flush 23 mm shafts.** The biggest unresolved issue is overturning. The most useful shelf change in this comparison is a pair of flat triangular webs behind the wide rails. [Print sequence and acceptance checks](../mk3s/reuse/README.md)

## Tip-over screen

A horizontal force at the highest point acts against gravity about the nearest rim edge. These estimates assume the 400 mm ring is rigid, all keys stay engaged and the rim fully contacts a level floor. They use three original lower shafts, a lighter top, and lighter extra shafts on the full build. [Mass and center calculations](reuse_checks.json) use slicer masses, uniform mesh centroids and a centered base at 9 mm height.

| Build | Frame alone | Empty shelves | Cases on uppermost section only | All standard | Six heavy Blu-rays |
| --- | ---: | ---: | ---: | ---: | ---: |
| 4 sections, light | 3.05 N | 4.75 N | 6.47 N | 10.35 N | 11.32 N |
| 4 sections, reinforced wide | 3.05 N | 4.80 N | 6.52 N | 10.41 N | 11.38 N |
| 6 sections, light | 2.40 N | 4.06 N | 5.15 N | 10.76 N | 11.42 N |
| 6 sections, reinforced wide | 2.40 N | 4.11 N | 5.20 N | 10.80 N | 11.46 N |

The frame includes the top. The other columns include 30 or 44 shelves. The uppermost section holds eight or seven CDs respectively. Standard masses are 100 g per CD or Blu-ray and 120 g per DVD. The heavy column replaces all six Blu-rays with 200 g cases. The force is total weight times horizontal distance to the rim divided by push height. A partly lifted rim, uneven floor, sliding or impact invalidates that estimate.

**Neither height has a demonstrated safe freestanding rating.** Do not try to reproduce the tipping forces by pushing the rack. Secure furniture against overturning as recommended by [Safe Kids](https://www.safekids.org/safetytips/field_risks/tv-and-furniture-tip-overs). The [540 mm prototype](../prototype/ring540/) improves the static calculation at considerable print cost. It cannot substitute for a tested restraint.

## Shelf stiffness

Gmsh and scikit-fem solved the right-lip STEP parts locally. Each row includes a case distributed across both rails and the slicer-estimated shelf weight outside the fixed tab region. The uneven column reports the larger displacement from two 75/25 case-load splits. The edge column is a separate 2 N downward force 4 mm behind the front, split equally, without case or shelf weight.

| Shelf and case | PLA | Balanced movement, 3.2 → 2.6 mm mesh | Balanced peak von Mises, fine | Uneven movement, fine | Edge movement, fine |
| --- | ---: | ---: | ---: | ---: | ---: |
| CD, 100 g | 18.2 g | 1.006 → 1.010 mm | 2.45 MPa | 1.22 mm | 3.93 mm |
| Blu-ray, 200 g | 24.2 g | 2.315 → 2.311 mm | 4.45 MPa | 2.92 mm | 4.30 mm |
| Blu-ray with webs, 200 g | 26.1 g | 1.517 → 1.525 mm | 4.19 MPa | 1.98 mm | 2.99 mm |
| DVD, 120 g | 25.7 g | 1.791 → 1.790 mm | 2.95 MPa | 2.26 mm | 5.06 mm |
| DVD with webs, 120 g | 28.2 g | 1.106 → 1.107 mm | 2.87 MPa | 1.44 mm | 3.30 mm |

The webs reduced predicted balanced movement by **34% for Blu-ray and 38% for DVD**. Their main benefit is stiffness. The stress difference is smaller and sensitive to the mesh. See the [light](reuse_stress.json) and [reinforced](web_stress.json) solves, including individual corner drops.

Quadratic tetrahedra represent a uniform solid with assumed E = 1,800 MPa and Poisson ratio 0.35. Load centroids are at half case depth, resolving gravity at 6°. Shelf weight is apportioned to element vertices by volume. The tabs are fixed through the 28 mm slot region. Displacements are maximum magnitudes. Reaction imbalance was under 0.00001 N. The physical print has shells, 12% infill, directional layer adhesion, clearance, friction and creep. The model does not simulate those effects, joint withdrawal or a stiff case bridging the rails. It cannot predict breaking load or long-term sag.

## Frame stress and numerical sensitivity

The segment and top were each held at their tenons and loaded at the other end. The hub was held at its underside and loaded near the socket. The same artificial combination of 80 N compression, 5 N transverse force and a 5 N·m couple was used to compare parts. This severe top case does not represent ordinary shelf loading. Linear tetrahedra were used for the frame.

| Part | Peak movement, 4 → 3 mm mesh | Peak stress, 4 → 3 mm mesh |
| --- | ---: | ---: |
| Hub | 0.0099 → 0.0104 mm | 1.30 → 1.20 MPa |
| Open shaft | 0.935 → 0.977 mm | 18.31 → 6.46 MPa |
| Closed top | 0.981 → 1.029 mm | 357.27 → 5.03 MPa |

The [top diagnostic](top_diagnostic.json) located the coarse peak at the fixed tenon transition in a nearly flat tetrahedron of about 0.0000011 mm³. A 3.8 mm remesh gave 18.70 MPa. The volume-weighted 99th percentile changed from 1.31 to 1.34 MPa between 4 and 3.8 mm. **The local maxima did not converge.** Neither the high spike nor the lower result establishes failure or strength. Assessing that joint needs contact, realistic constraints and physical samples. These isolated part checks exclude ring flex, key lift, joint play, overall buckling and impact.

## Tolerance checks

The [toolpath audit](reuse_checks.json) sampled both sides of every slot on layer 70 of the original plate 04, the light shaft and the closed top. Using the nominal 0.45 mm external bead width, each plate gave median openings of **11.20 × 4.28 mm**. Layer 10 on all ten shelf plates and gauge 00 gave the same nominal widths at four stations. Sampling avoids the seam and first layer. Extrusion, shrinkage and actual clearance require measurement.

| Feature | Width from path | Space left across an 11.20 mm slot |
| --- | ---: | ---: |
| Core | 10.90 mm | +0.30 mm |
| Guide | 11.15 mm | +0.05 mm |
| Front friction rib | 11.22 mm | −0.02 mm |
| Stop during insertion | 11.28 mm | −0.08 mm |

Negative values mean interference across the full width. The stop passes through and finishes behind the shaft. Actual material and printer variation can exceed these margins. The 4.00 mm tab has 0.28 mm total nominal vertical clearance. If it rotates freely across 28 mm, the front of a 121 mm shelf can move about **1.2 mm** from play alone. This is a geometric sensitivity estimate. Measure actual play separately.

The 23 mm pitch leaves 19 mm between flat shelves. A 15 mm protected case has 4 mm unloaded clearance. The adjacent loaded shelf, play and hand clearance all matter. The nominal case sweeps passed for 18 light combinations and 18 combinations using webbed wide shelves and unchanged CDs. Each test translates a case envelope 150 mm forward and checks rail support at mid-depth. A 36 mm case uses two pitches. The test omits hand motion and deformation.

## Reproduce

The checks used Python 3.12, CadQuery 2.8, trimesh, manifold3d, Gmsh 5, scikit-fem 13, NumPy and SciPy, plus OpenSCAD 2021.01, PrusaSlicer 2.9.8 and Blender. Run from the project root. Regeneration replaces derived files. Set `OPENSCAD` and `PRUSA_SLICER` to override executable paths. The last Python check expects the [native archives](../fusion/README.md) alongside the STEP files.

```sh
python scripts/reuse_parts.py
python scripts/reuse_cad.py
python scripts/reuse_stress.py
python scripts/reuse_stress.py --webs
python scripts/reuse_stress.py --diagnostic
python scripts/reuse_checks.py
blender -b --factory-startup --python-exit-code 1 -P scripts/blender_media.py -- --reuse
```

Fusion checked body counts on import before exporting 27 archives locally. Python 3.14 verified their ZIP checksums. The Fusion files contain geometry. All numerical solves reported here ran outside Fusion.
