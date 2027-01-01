# Blu-ray and 4K shelf prototype

This shelf uses the same tabs and row spacing as the [v5.1 tower](../../README.md). It brings the arms 18.6 mm closer together so a Blu-ray case can register against the side lip. Both versions are 121 mm deep in front of the tower. The open side accommodates sleeves.

| Case in the model | Dimensions, spine × depth × thickness | Clearance | Minimum overlap on either arm |
| --- | --- | ---: | ---: |
| Blu-ray / UHD | 171.5 × 135 × 12.5 mm | 6.5 mm | 19.55 mm |
| Thicker Blu-ray | 171.5 × 135 × 14 mm | 5 mm | 19.55 mm |
| Standard Blu-ray SteelBook | 171.4 × 136 × 15 mm | 4 mm | 19.45 mm |

The [SteelBook specification](https://files.bbystatic.com/2Xim0e50S%2F%2FJn7ymFq%2BLbQ%3D%3D/03c80516-4dea-4009-8207-1ac33baf3750.pdf) gives the finished dimensions of a standard one-to-six-disc case. Measure special editions with any protector fitted. A thicker set may need an empty row above it. Use the original DVD shelf for DVD-sized SteelBooks.

Already have the [DVD shelf](../../stl/u_shelf_dvd_left_lip.stl)? Center a standard Blu-ray SteelBook by eye and it overlaps each arm by about 10.4 mm. Sliding that case all the way to the DVD lip leaves very little contact on the opposite arm.

## Try one shelf

- **Left lip** · [STL](bd_L.stl) · [MK3S+ G-code](bd_L.gcode)
- **Right lip** · [STL](bd_R.stl) · [MK3S+ G-code](bd_R.gcode)

Each plate uses about **31 g and 2 h 14 min** with the [MK3S/MK3S+ PLA profile](../../profiles/mk3s_elegoo_pla_black.ini), 0.4 mm nozzle and 0.20 mm layers. Use the STL for other setups. Remove any rough spots and try a protected case on a low row. Check both arms make contact and that the shelf stays seated when you withdraw the case.

The [Blender audit](fit.json) checked eight consecutive rows, alternating lip sides and sampling five withdrawal positions. Overlap is a geometric estimate for a flat-bottomed case. The [slicer report](plates.json) checks the plates. Neither check establishes load capacity, surface wear or long-term sag.

```sh
uv run --with manifold3d --with trimesh python scripts/bluray_shelves.py --slice
blender -b -P scripts/audit_dvd_bluray_shelves.py
```
