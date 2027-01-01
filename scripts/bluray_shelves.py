"""Optional Blu-ray shelves using the v5.1 tower and unchanged shelf tabs."""
import argparse
import json
from pathlib import Path

import trimesh

import build_stls_manifold as rack
from verify_prusa_slicing import parse_gcode_stats_and_validate, slice_stl

OUT = Path(__file__).resolve().parents[1] / 'prototype' / 'bluray'


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--slice', action='store_true')
    args = cli.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    report = {}
    for side in ('left', 'right'):
        part = rack.centered_u_shelf_part(86, rack.DVD_U_DEPTH, rack.DVD_ARM_WIDTH,
                                           rack.DVD_BAR_WIDTH, lip_side=side)
        tabs = rack.cube(110, 34, 5).translate([-55,-34,0])
        assert ((part ^ tabs) - (rack.u_shelf_dvd_part(side) ^ tabs)).volume() < 1e-6
        assert ((rack.u_shelf_dvd_part(side) ^ tabs) - (part ^ tabs)).volume() < 1e-6
        path = OUT / f'bd_{side[0].upper()}.stl'
        mesh = part.to_mesh()
        model = trimesh.Trimesh(mesh.vert_properties[:,:3], mesh.tri_verts)
        assert model.is_volume and len(part.decompose()) == 1
        model.export(path)
        assert trimesh.load_mesh(path).is_volume
        if args.slice:
            plate = path.with_suffix('.gcode')
            slice_stl(path, plate, ['--skirts','0'])
            report[side] = parse_gcode_stats_and_validate(plate)
            assert report[side]['valid']
    if args.slice:
        (OUT / 'plates.json').write_text(json.dumps(report, indent=2)+'\n')


if __name__ == '__main__':
    main()
