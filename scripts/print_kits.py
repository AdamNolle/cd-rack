"""Package the 400 mm rack from checked plates and meshes. Run after labeled_shelves.py."""

import csv
import io
import re
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import trimesh
from verify_prusa_slicing import parse_gcode_stats_and_validate

root = Path(__file__).resolve().parents[1]
out = root / "mk3s/labeled"
tower = root / "prototype/ring600/gcode"
parts = [
    (root / "mk3s/reuse/fit00.stl", root / "mk3s/reuse/fit00.gcode", [1] * 3),
    (root / "stl/base_center_hub.stl", root / "gcode/01_base_hub_x1.gcode", [1] * 3),
    (
        root / "stl/base_side_junction.stl",
        root / "gcode/02_base_side_x2.gcode",
        [2] * 3,
    ),
    (root / "stl/base_hollow_arc.stl", root / "gcode/03_base_2arcs_x2.gcode", [4] * 3),
    (root / "stl/tower_segment.stl", tower / "tower_segment.gcode", [5, 6, 7]),
    (root / "stl/tower_top.stl", tower / "tower_top.gcode", [1] * 3),
]
for kind in ("cd", "bd", "dvd"):
    for hand in "LR":
        part = f"{kind}_{hand}"
        parts.append(
            (
                out / f"stl/{part}.stl",
                out / f"gcode/{part}.gcode",
                [16, 20, 24] if kind == "cd" else [3] * 3,
            )
        )


def bundle(name, files):
    with ZipFile(out / name, "w") as z:
        for filename, data in files.items():
            z.writestr(ZipInfo(filename), data, compress_type=ZIP_DEFLATED)
    with ZipFile(out / name) as z:
        assert z.testzip() is None
        assert all(z.read(k) == v for k, v in files.items())


def main():
    table = io.StringIO()
    rows = csv.writer(table, lineterminator="\n")
    rows.writerow(
        [
            "Mesh",
            "Plate",
            "Parts per plate",
            "Runs for 6 sections",
            "Runs for 7 sections",
            "Runs for 8 sections",
            "PLA per run (g)",
            "Time per run",
        ]
    )
    meshes = {}
    plates = {}
    for stl, gcode, qty in parts:
        per = 2 if stl.stem == "base_hollow_arc" else 1
        plate = stl.stem + ("_pair" if per == 2 else "") + ".gcode"
        meshes[stl.name] = stl.read_bytes()
        plates[plate] = gcode.read_bytes()
        assert trimesh.load_mesh(stl).is_volume
        stats = parse_gcode_stats_and_validate(gcode)
        assert stats["valid"] and not stats["support_toolpaths"], gcode
        assert b"M862.1 P0.4" in plates[plate] and b"M84" in plates[plate]
        assert not re.search(
            rb"(?i)([a-z]:\\|/Users/|/home/|@[\w.-]+\.)", plates[plate]
        )
        rows.writerow(
            [
                stl.name,
                plate,
                per,
                *[v // per for v in qty],
                stats["pla_mass_g"],
                stats["estimated_print_time"],
            ]
        )
    assert len(meshes) == len(plates) == 12
    counts = table.getvalue().encode()
    (out / "plates.csv").write_bytes(counts)
    notes = (out / "START.txt").read_bytes()
    for name, files in (("disc-rack-stl.zip", meshes), ("disc-rack-mk3s.zip", plates)):
        bundle(name, {"START.txt": notes, "plates.csv": counts, **files})


if __name__ == "__main__":
    main()
