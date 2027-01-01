"""Export, slice and inspect the tall rack. Run from the project root."""

import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import trimesh as tm
from reuse_checks import openings, widths
from reuse_parts import SCAD
from tall_layout import OUT, PART_FILES, ROOT
from tall_seams import starts, summary
from verify_prusa_slicing import (
    make_combined_plate_stl,
    parse_gcode_stats_and_validate,
    slice_stl,
)

BASE = ["arc", "wing", "lock", "trial", "hub_test"]
STACK = ["tower_segment", "tower_top", "cd_R", "cd_L", "bd_R", "bd_L", "dvd_R", "dvd_L"]
QTY = {"arc": 8, "wing": 2, "locks10": 1}


def generate():
    folder = OUT / "stl"
    folder.mkdir(exist_ok=True, parents=True)
    for name in BASE:
        path = folder / f"{name}.stl"
        subprocess.run(
            [
                SCAD,
                "--export-format",
                "binstl",
                "-o",
                str(path),
                "-D",
                f'piece="{name}"',
                str(ROOT / "openscad/ring600.scad"),
            ],
            check=True,
        )
        mesh = tm.load_mesh(path)
        print(
            name,
            mesh.extents,
            mesh.is_volume,
            mesh.body_count,
            mesh.area_faces.min(),
            flush=True,
        )
        assert mesh.is_volume and mesh.body_count == (2 if name == "trial" else 1)
        assert abs(mesh.bounds[0, 2]) < 0.001 and (mesh.extents < [242, 200, 210]).all()
    make_combined_plate_stl(
        [(folder / "lock.stl", 34 * i, 28 * j, 0) for i in range(5) for j in range(2)],
        folder / "locks10.stl",
    )
    assert tm.load_mesh(folder / "locks10.stl").body_count == 10


def slice_part(name, folder, density=20, seam="rear", rotation=None, source=None):
    folder.mkdir(exist_ok=True, parents=True)
    path = folder / f"{name}.gcode"
    args = ["--avoid-crossing-perimeters", "--skirts", "0", "--seam-position", seam]
    tower = name.startswith("tower")
    if name in STACK:
        src = source or PART_FILES[name]
        args += [
            "--fill-density",
            "12%",
            "--top-solid-layers",
            "5" if tower else "4",
            "--rotate",
            str(rotation if rotation is not None else 0 if tower else 180),
        ]
        if tower:
            args += ["--brim-width", "3" if name == "tower_top" else "4"]
    else:
        src = OUT / "stl" / f"{name}.stl"
        key = name in ("lock", "locks10")
        args += [
            "--perimeters",
            "4",
            "--layer-height",
            "0.2" if key else "0.24",
            "--fill-density",
            f"{65 if key else density}%",
            "--perimeter-extrusion-width",
            "0.48",
            "--infill-extrusion-width",
            "0.5",
            "--brim-width",
            "3" if name in ("wing", "arc") else "0",
        ]
        if rotation is not None:
            args += ["--rotate", str(rotation)]
    slice_stl(src, path, args)
    path.write_bytes(
        b"\n".join(line.rstrip() for line in path.read_bytes().splitlines()) + b"\n"
    )
    info = parse_gcode_stats_and_validate(path)
    assert info["valid"], (name, info)
    text = path.read_text()
    assert all(
        v in text
        for v in ["M862.1 P0.4", "M221 S95", "M221 S100", "M104 S0", "M140 S0", "M84"]
    )
    if name in STACK:
        if tower:
            info["opening_mm"] = openings(path, name == "tower_top", rotation or 0)
        if not tower:
            info["profile_mm"] = widths(path)
    assert (
        abs(info["extrusion_bounds_mm"]["max_z"] - tm.load_mesh(src).extents[2]) < 0.21
    )
    info["seams"] = summary(path)
    info["seam_position"] = seam
    info["rotation_deg"] = (
        rotation if rotation is not None else 180 if name in STACK and not tower else 0
    )
    if tower and rotation == -0.7:
        _, points = starts(path)
        corner = 57.7 if name == "tower_top" else 59.7
        n = sum(abs(x - corner) < 0.5 and y > 157 for x, y in points)
        assert n >= 137 and len(points) == 140
        info["main_loop_corner_layers"] = n
    if name in STACK and not tower:
        _, points = starts(path)
        shoulder = 151 if name.startswith("cd") else 148.5
        assert len(points) == 50 and all(
            abs(y - shoulder - (34 if i < 20 else 0)) < 0.6
            for i, (_, y) in enumerate(points)
        )
    print(name, info["pla_mass_g"], info["estimated_print_time"], flush=True)
    return info


def compare():
    results = {}
    with TemporaryDirectory() as tmp:
        for density in (15, 20, 28):
            results[density] = {
                k: slice_part(k, Path(tmp), density) for k in ["arc", "wing"]
            }
    (OUT / "infill.json").write_text(json.dumps(results, indent=2) + "\n")


def main():
    generate()
    folder = OUT / "gcode"
    report = {}
    for k in [*STACK, "wing", "arc", "lock", "locks10", "trial", "hub_test"]:
        report[k] = slice_part(
            k,
            folder,
            density=15 if k in ("arc", "trial") else 20,
            seam="aligned" if k in ("lock", "locks10") else "rear",
            rotation=-0.7 if k.startswith("tower") else None,
        )
    (OUT / "plates.json").write_text(json.dumps(report, indent=2) + "\n")
    compare()


if __name__ == "__main__":
    main()
