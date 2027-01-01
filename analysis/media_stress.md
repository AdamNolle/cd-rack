# Mechanical checks for the lighter shelves

**Keep well-fitting tower sections. Print one shelf first.** The Blu-ray shelf saved 6.9 g and added 0.11 mm of modeled movement with a 200 g case. The larger concern for a freestanding tower is [overturning](#freestanding-stability).

![Top views of the Blu-ray shelf showing the greatest movement at the front and the highest stresses at the tab roots](bd_shelf.png)

## Shelf comparison

Gmsh meshed each right-hand STEP solid. Scikit-fem solved linear elasticity with quadratic tetrahedra. These results come from the local solver. The [Fusion study files](../fusion/) are ready for a separate comparison.

| Case load | Original, 3.2 mm mesh | Revised, 4.2 mm mesh | Revised, 3.2 mm mesh | Fine mesh peak stress | 2 N at front, movement |
| --- | ---: | ---: | ---: | ---: | ---: |
| CD, 100 g | 0.85 mm | 0.86 mm | 0.87 mm | 2.12 MPa | 3.92 mm |
| Blu-ray, 200 g | 1.99 mm | 2.05 mm | 2.10 mm | 3.98 MPa | 4.31 mm |
| DVD, 120 g | 1.45 mm | 1.48 mm | 1.52 mm | 2.47 MPa | 5.07 mm |

Movement is peak displacement magnitude. The last column replaces the case with a downward load 4 mm behind the front edge. Avoid leaning on the shelves. The [raw report](step_stress.json) includes force balance, element counts and peak von Mises stresses. Doubled displacements are linear extrapolations.

- The model holds both tabs in the 28 mm slot region. It distributes the case load equally on two rail patches centered at half the case depth, resolving gravity at 6°. It omits self-weight, case stiffness, sliding, detent preload and play.
- All comparisons use the same assumed homogeneous solid with **E = 1,800 MPa** and **ν = 0.35**. The original engineering estimate used a different stiffness and model. Neither represents the actual toolpaths, layer adhesion, material variability or PLA creep. The calculation isolates shape changes. It cannot establish strength at 12% infill.
- The shelf displacement changed by less than 2.4% between meshes. Stress peaks near sharp restraints remain mesh sensitive. The plot shows interpolated vertex displacement and the maximum sampled stress in each upward surface triangle's adjoining tetrahedron.

## Segment and hub

Each separate component received 80 N compression, 5 N transverse force and a 5 N·m bending couple. The segment's lower tenon region was fixed and loaded at the opposite end. The hub underside was fixed and the load applied near the socket. These are idealized load cases with linear tetrahedra.

| Component | Target mesh | Peak movement | Peak stress |
| --- | ---: | ---: | ---: |
| Segment | 4.5 → 3.2 mm | 0.908 → 0.964 mm | 18.73 → 5.21 MPa |
| Hub | 4.5 → 3.2 mm | 0.0098 → 0.0104 mm | 0.96 → 1.54 MPa |

**The stress peaks did not converge.** Do not use them as a load rating or a safety factor. The component model excludes adjoining parts, friction, joint separation and buckling. The reaction force imbalance was below 0.00001 N in every solve.

## Freestanding stability

Estimated horizontal push at the top to start overturning in the least stable direction. Each row uses the same 44 shelves. Standard cases weigh 100 g each for CD and Blu-ray, 120 g for DVD. The last column increases all six Blu-rays to 200 g each.

| Ring and parts | No cases | Standard | Six heavier cases |
| --- | ---: | ---: | ---: |
| 400 mm, original | 4.64 N | 11.25 N | 11.92 N |
| 400 mm, three original lower sections and revised remainder | 4.06 N | 10.76 N | 11.42 N |
| 400 mm, all revised above the base | 3.92 N | 10.59 N | 11.26 N |
| 540 mm, three original lower sections and revised remainder | 7.94 N | 17.30 N | 18.32 N |
| 540 mm, all revised above the base | 7.75 N | 17.08 N | 18.10 N |

The [calculation](../scripts/check_media.py) uses slicer masses, mesh centroids, the base centered at 9 mm height and a 1,167.71 mm push height. It balances gravity times the distance from the projected center of mass to the rim against the push moment. The earlier ring comparison used approximate shelf centroids. This one uses the actual mixed shelf geometry.

A rigid assembly on a level floor with contact out to the rim is optimistic. A lifting joint, uneven floor, sliding, impact or a flexible ring can change the result substantially. **Neither base has demonstrated safe freestanding use.** Keep the tower away from children and traffic. Do not rely on a wider ring to make a tall rack safe. See [CPSC shelving guidance](https://www.anchorit.gov/).

## Fit and first print

The [geometry checks](media_checks.json) compare the rear tabs to the original meshes, check withdrawal through 150 mm on each side and measure contact at mid-depth. The 15 mm SteelBook leaves 4 mm overhead in the unloaded model. A shelf deflecting above it can consume some of that gap. A 36 mm case requires an empty row above. Widths and thicknesses include any protector.

Test one low row in a secured short section with an expendable load matching the heaviest case. Measure both front corners unloaded, immediately after loading, after a day and after a week. Check for permanent set after unloading. Stop for a loosening tab, cracks, increasing droop, loss of clearance or a shelf that follows the case out. This only checks the sample shelf. A full tower still needs controlled joint and tip testing.
