"""Compare static overturning moments, assuming the hub and ring stay rigidly joined."""
from math import cos, radians, sin, hypot, atan2, degrees
from pathlib import Path
import json

root = Path(__file__).resolve().parents[1]
model = json.loads((root / 'analysis/engineering_results.json').read_text())
mass = model['slicer_masses_kg']
folder = root / 'prototype/ring540'
plates = json.loads((folder / 'plates.json').read_text())
rim = sum(p['pla_mass_g'] * p['count'] for p in plates.values()) / 1000
bases = {400: mass['base'], 540: mass['base_hub'] + rim}
tilt = radians(6)


def estimate(diameter, segments, rows, loaded):
    # Consistent with the original model's 48-row scenarios, including shelf centroids.
    items = [(bases[diameter], 0, 0, 9)]

    def add(kg, x, y, z):
        items.append((kg, x, 8 + y*cos(tilt) - z*sin(tilt), 60 + z*cos(tilt) + y*sin(tilt)))

    for i in range(segments):
        add(mass['top' if i == segments-1 else 'seg'], 0, 0, 184*(i+.5))
    for i, kind in rows.items():
        z = 11.5 + 23*i
        add(mass['cd_shelf' if kind == 'cd' else 'dvd_shelf'], 0, 48, z)
        if loaded:
            kg, depth, height = {'cd':(.1,142,10.4), 'dvd':(.12,135,14), 'bd':(.1,135,12.5)}[kind]
            add(kg, .3 if i%2 else -.3, 14 + depth/2, z + 4 + height/2)
    total = sum(item[0] for item in items)
    x, y, z = [sum(item[0]*item[i] for item in items)/total for i in (1,2,3)]
    lever = diameter/2 - hypot(x,y)
    h = 60 + (184*segments+4)*cos(tilt)
    return dict(kg=round(total,2), top_push_N=round(9.81*total*lever/h,1),
                tilt_deg=round(degrees(atan2(lever,z)),1))


def main():
    report = {}
    for n in (4, 5, 6, 7):
        for count in (n*8-4, n*8):
            video = n == 6 and count == 44
            gaps = (12,23,34,45) if video else range(count,n*8)
            wide = 12 if count <= 44 else 16
            rows = {i: ('dvd' if i < wide//2 else 'bd' if i < wide else 'cd')
                    for i in range(n*8) if i not in gaps}
            assert len(rows) == count
            for loaded in (False, True):
                label = f"{n} sections, {count} shelves, {'loaded' if loaded else 'empty'}"
                report[label] = {d:estimate(d,n,rows,loaded) for d in bases}
    for i, load in enumerate(('empty', 'loaded')):
        reference = model['model_d_tower_and_cog']['scenarios'][i]
        rows = {k:('dvd' if k < 8 else 'bd' if k < 16 else 'cd') for k in range(48)}
        actual = estimate(400,6,rows if i else dict.fromkeys(rows,"cd"),bool(i))
        assert actual['top_push_N'] == reference['top_push_to_tip_n']['minimum']
    print('New ring only:', round(rim,3), 'kg,',
          round(sum(p['estimated_minutes']*p['count'] for p in plates.values())/60,1), 'hours')
    (folder / 'comparison.json').write_text(json.dumps(report, indent=2)+'\n')


if __name__ == '__main__':
    main()
