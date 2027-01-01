"""Check shelf withdrawal, layer contours, BOM, archives and rigid-body tip margins."""

import json
import math
import re
import zipfile
from collections import Counter
from statistics import median

import trimesh as tm
from check_media import fit, pieces, plates, stability
from media_assembly import ROOT, locations

DIR = ROOT / "mk3s/reuse"


def contours(file, layer=10):
    """Mid-print exterior path segments for a nominal 0.45 mm extrusion."""
    data = file.read_text()
    assert "M221 S95" in data and "; xy_size_compensation = 0\n" in data
    assert "; external perimeters extrusion width = 0.45mm" in data
    lines = data.split(";LAYER_CHANGE")[layer].splitlines()
    x = y = 0
    active = False
    for line in lines:
        if line.startswith(";TYPE:"):
            active = line.startswith(";TYPE:External perimeter")
        if not line.startswith("G1 "):
            continue
        v = {a: float(b) for a, b in re.findall(r"\b([XYE])([-0-9.]+)", line)}
        x1, y1 = v.get("X", x), v.get("Y", y)
        if active and v.get("E", 0) > 0 and (x1 != x or y1 != y):
            yield x, y, x1, y1
        x, y = x1, y1


def cross(paths, center, at, radius, flip=False):
    ends = []
    for x, y, a, b in paths:
        if flip:
            x, y, a, b = y, x, b, a
        if min(y, b) <= at < max(y, b):
            q = x + (a - x) * (at - y) / (b - y)
            if abs(q - center) < radius:
                ends.append(q)
    assert len(ends) == 2, (center, at, ends)
    return max(ends) - min(ends)


def openings(path, top, rotation=0):
    paths = list(contours(path, 70))
    if rotation:
        angle = math.radians(-rotation)
        c, s = math.cos(angle), math.sin(angle)

        def undo(x, y):
            return (
                125 + c * (x - 125) - s * (y - 105),
                105 + s * (x - 125) + c * (y - 105),
            )

        paths = [(*undo(x, y), *undo(a, b)) for x, y, a, b in paths]
    data = []
    for i in range(8):
        for sign in (-1, 1):
            x, y = 70.5 + 23 * i - (2 if top else 0), 105 + 42.5 * sign
            h = cross(paths, x, y, 3) - 0.45
            # Sample off center so the small perimeter seam gap is excluded.
            w = cross(paths, y, x + 1, 7, True) - 0.45
            assert abs(w - 11.2) < 0.03 and abs(h - 4.28) < 0.03
            data.append((w, h))
    return [round(median(a), 3) for a in zip(*data)]


def widths(path):
    paths = list(contours(path))
    gauge = path.name.startswith("fit")
    shoulder = 93 if gauge else 151 if path.name.startswith("cd") else 148.5
    center = 125 if gauge else 125 + (1.3 if "_R" in path.name else -1.3)
    values = []
    for yp in (12, 18.7, 6.75, 29):
        samples = [
            cross(paths, center + s * 42.5, shoulder + yp, 7) + 0.45 for s in (-1, 1)
        ]
        values.append(round(median(samples), 3))
    relief = int(path.stem[-2:]) / 100 if gauge else 0
    assert all(
        abs(x - y + 2 * relief) < 0.04
        for x, y in zip(values, [10.9, 11.16, 11.22, 11.28])
    ), (path, values)
    return values


def main():
    new = json.loads((DIR / "plates.json").read_text())
    meshes, specs = pieces.copy(), plates.copy()
    for k, spec in new.items():
        if k.endswith("_web"):
            meshes[k[:-4]] = tm.load_mesh(DIR / (k + ".stl"))
            specs[k[:-4]] = spec
    checks = {"case_checks_webs_and_cd": fit(meshes), "case_checks_light": fit()}
    checks["slots_WH_mm_layer70"] = {
        f.name: openings(f, "top" in f.name)
        for f in [
            next((ROOT / "gcode").glob("04*.gcode")),
            ROOT / "mk3s/gcode/tower_segment.gcode",
            ROOT / "mk3s/gcode/tower_top.gcode",
        ]
    }
    files = [
        *sorted(DIR.glob("*.gcode")),
        *sorted((ROOT / "mk3s/gcode").glob("*_[LR].gcode")),
    ]
    checks["core_mid_front_stop_mm_layer10"] = {p.stem: widths(p) for p in files}
    archives = sorted((ROOT / "fusion").glob("*.step"))
    for step in archives:
        with zipfile.ZipFile(step.with_suffix(".f3d")) as z:
            assert any(
                "Breps.BlobParts/" in p.filename and p.file_size for p in z.infolist()
            )
    checks["f3d_archives_with_breps"] = len(archives)
    checks["builds"] = {}
    for count in (4, 6):
        bom = Counter(k for k, _ in locations(400, count) if k in plates)
        bom["tower_segment"] -= 3
        for label, parts, mass in (("light", pieces, plates), ("webs", meshes, specs)):
            builds = checks["builds"]
            name = f"{count}_{label}"
            builds[name] = {
                "remaining": dict(bom),
                "pla_g": round(
                    sum(q * mass[k]["pla_mass_g"] for k, q in bom.items()), 1
                ),
                "hours": round(
                    sum(q * mass[k]["estimated_minutes"] for k, q in bom.items()) / 60,
                    1,
                ),
                "stability": {
                    load: stability(400, "reuse_three", load, count, parts, mass)
                    for load in ("frame", "empty", "top8", "standard", "steel")
                },
            }
            print(name, builds[name])
    (ROOT / "analysis/reuse_checks.json").write_text(
        json.dumps(checks, indent=2) + "\n"
    )
    print(checks["slots_WH_mm_layer70"], checks["core_mid_front_stop_mm_layer10"])


if __name__ == "__main__":
    main()
