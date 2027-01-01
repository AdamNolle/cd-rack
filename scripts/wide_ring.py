"""Optional 540 mm prototype. Retain the v5.1 hub and all tower parts."""
import argparse
import json
import math
from pathlib import Path

import manifold3d as m
import trimesh

import build_stls_manifold as rack
from verify_prusa_slicing import parse_gcode_stats_and_validate, slice_stl

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'prototype' / 'ring540'
OUT.mkdir(parents=True, exist_ok=True)
RADIUS, WIDTH, HEIGHT = 270, 40, 26
MID = RADIUS - WIDTH / 2
HALF = 22.5
COUNTS = {'side': 2, 'keyed_arc': 2, 'bridge': 4}


def sector(kind):
    """Centre on +X. Alternate pairs of raised keys with underside pockets."""
    plan = rack.ring_sector_2d(RADIUS-WIDTH, RADIUS, -HALF, HALF, steps=64)
    if kind == 'side':
        plan += rack.cs_rect(rack.HUB_HALF_LEN, -40, MID, 40)
        # Tangent fillets where the beam meets the inside of the ring.
        for sign in (-1, 1):
            x = math.sqrt((RADIUS-WIDTH-14)**2 - 54**2)
            fillet = rack.cs_rect(x, 40, x+22, 54) - rack.cs_circle(14).translate([x, 54])
            plan += fillet if sign > 0 else fillet.mirror([0,1])
    piece = m.Manifold.extrude(plan, HEIGHT)
    if kind == 'side':
        # Keep the original 20 mm seam at the hub and ramp up to the rim.
        slope = rack.cs_poly([(100,20), (124,20), (160,HEIGHT), (160,32), (100,32)])
        piece -= m.Manifold.extrude(slope, 90).rotate([90,0,0]).translate([0,45,0])
        piece -= rack.puzzle_key_3d(rack.PUZZLE_CLEARANCE).translate([rack.HUB_HALF_LEN,0,0])
    for sign in (-1,1):
        pocket = kind == 'bridge'
        key = rack.puzzle_key_3d(rack.PUZZLE_CLEARANCE if pocket else 0)
        key = key.rotate([0,0,sign*(-90 if pocket else 90)]).translate([MID,0,0])
        key = key.rotate([0,0,sign*HALF])
        piece = piece - key if pocket else piece + key
    return piece


def make_parts():
    pieces = {name:sector(name) for name in COUNTS}
    stages = [[rack.base_center_hub_part()]]
    for name, degrees in [('side',(0,180)), ('keyed_arc',(90,270)), ('bridge',(45,135,225,315))]:
        stages.append([pieces[name].rotate([0,0,a]) for a in degrees])
    assembled = []
    for stage in stages:
        for piece in stage:
            for other in assembled:
                for dz in (28, 16, 12, 8, 4, 1, 0):
                    assert (other ^ piece.translate([0,0,dz])).volume() < 1e-5, 'Joint interference'
            assembled.append(piece)
    # Each key must be captured by a ceiling when the keyed piece lifts.
    for k in (1,2):
        assert (assembled[0].translate([0,0,1]) ^ assembled[k]).volume() > 50
    for cap in assembled[5:]:
        assert sum((part.translate([0,0,1]) ^ cap).volume()>50 for part in assembled[1:5]) == 2
    for name,part in pieces.items():
        bed = part.rotate([0,0,90])
        box = bed.bounding_box()
        bed = bed.translate([-(box[0]+box[3])/2, -(box[1]+box[4])/2, 0])
        assert bed.status() == m.Error.NoError
        mesh = bed.to_mesh()
        model = trimesh.Trimesh(mesh.vert_properties[:,:3], mesh.tri_verts)
        assert model.is_volume and len(bed.decompose()) == 1
        assert all(model.extents < [241,201,210]) and abs(model.bounds[0,2]) < .001
        path = OUT / f'{name}.stl'
        model.export(path)
        assert trimesh.load_mesh(path).is_volume
        print(name, model.extents.round(2))


def slice_parts():
    result = {}
    for name,count in COUNTS.items():
        path = OUT / f'{name}_x{count}.gcode'
        slice_stl(OUT / f'{name}.stl', path, [
            '--perimeters','4','--fill-density','45%', '--skirts','0',
            '--brim-width','4','--brim-type','outer_only','--brim-separation','0.15'])
        stats = parse_gcode_stats_and_validate(path)
        print(name, stats)
        assert stats['valid']
        result[name] = dict(count=count, **stats)
    (OUT / 'plates.json').write_text(json.dumps(result, indent=2)+'\n')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--slice', action='store_true')
    args = cli.parse_args()
    make_parts()
    if args.slice:
        slice_parts()
