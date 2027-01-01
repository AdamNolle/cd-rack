"""Generate the gauges and flat web options from OpenSCAD, then slice and check them."""

import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import trimesh as tm
from media_assembly import PARTS, ROOT
from verify_prusa_slicing import parse_gcode_stats_and_validate, slice_stl

SCAD = (
    os.getenv("OPENSCAD")
    or shutil.which("openscad.com")
    or shutil.which("openscad")
    or r"C:\Program Files\OpenSCAD\openscad.com"
)
DEST = ROOT / "mk3s/reuse"
SOURCE = ROOT / "openscad/media_tower.scad"


def render(path, part, relief=0, webs=False, square_lip=False):
    subprocess.run(
        [
            SCAD,
            "--export-format",
            "binstl",
            "-o",
            str(path),
            "-D",
            f'part="{part}"',
            "-D",
            f"tab_relief={relief}",
            "-D",
            f"webs={str(webs).lower()}",
            "-D",
            f"square_lip={str(square_lip).lower()}",
            str(SOURCE),
        ],
        check=True,
    )
    mesh = tm.load_mesh(path)
    assert mesh.is_volume and mesh.body_count == 1 and mesh.area_faces.min() > 0, path
    mesh.export(str(path))
    return mesh


def tabs(mesh):
    box = tm.creation.box([120, 40, 12]).apply_translation([0, -20.01, 2])
    pair = mesh.intersection(box)
    assert pair.body_count == 2
    return pair


def same(a, b):
    assert abs(a.difference(b).volume) + abs(b.difference(a).volume) < 0.05


def main():
    DEST.mkdir(exist_ok=True)
    plates = {}
    reference = tabs(tm.load_mesh(PARTS["bd_R"]))
    with tempfile.TemporaryDirectory() as tmp:
        for part in ["fit00", "fit03", "fit06", "bd_R", "dvd_R", "bd_L", "dvd_L"]:
            gauge = part.startswith("fit")
            name = part if gauge else part + "_web"
            path = DEST / (name + ".stl")
            if gauge:
                relief = int(part[-2:]) / 100
                mesh = render(path, "fit_pair", relief)
                same(tabs(mesh), tabs(render(Path(tmp) / "sample.stl", "bd_R", relief)))
                if relief == 0:
                    same(reference, tabs(mesh))
            else:
                mesh = render(path, part, webs=True)
                same(reference, tabs(mesh))
                assert abs(tm.load_mesh(PARTS[part]).difference(mesh).volume) < 0.1
                assert mesh.bounds[1, 2] == 10
            gcode = DEST / (name + ".gcode")
            slice_stl(
                path,
                gcode,
                [
                    "--fill-density",
                    "12%",
                    "--top-solid-layers",
                    "4",
                    "--rotate",
                    "180",
                    "--avoid-crossing-perimeters",
                    "--skirts",
                    "0",
                ],
            )
            gcode.write_bytes(
                b"\n".join(l.rstrip() for l in gcode.read_bytes().splitlines()) + b"\n"
            )
            stats = parse_gcode_stats_and_validate(gcode)
            assert stats["valid"] and stats["layers"] == (20 if gauge else 50)
            plates[name] = stats
            print(name, stats["pla_mass_g"], stats["estimated_print_time"], flush=True)
    (DEST / "plates.json").write_text(json.dumps(plates, indent=2) + "\n")


if __name__ == "__main__":
    main()
