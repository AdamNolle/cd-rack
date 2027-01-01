"""Geometric case sweeps and ideal static top push estimates. Dimensions in mm."""

import json
import math

import numpy as np
import trimesh as tm
from compare_rings import bases
from media_assembly import PARTS, ROOT, locations

CASES = {
    "cd": [(125, 142, 10.4), (125.5, 142.5, 10.8), (126, 140, 12.5)],
    "dvd": [(190, 135, 14), (191, 136, 15.5), (200, 140, 36)],
    "bd": [(171.5, 135, 12.5), (171.5, 135, 14), (171.4, 136, 15)],
}
HALF = {"cd": 62.8, "dvd": 95.3, "bd": 86.0}
pieces = {name: tm.load_mesh(path) for name, path in PARTS.items()}
plates = json.loads((ROOT / "mk3s/plates.json").read_text())["plates"]


def original(name):
    kind, hand = name.split("_")
    edge = "left" if hand == "L" else "right"
    if kind == "bd":
        return tm.load_mesh(ROOT / "prototype/bluray" / (name + ".stl"))
    prefix = "dvd_" if kind == "dvd" else ""
    return tm.load_mesh(ROOT / "stl" / f"u_shelf_{prefix}{edge}_lip.stl")


def fit(meshes=pieces):
    checks = []
    clip = tm.creation.box([220, 40, 20]).apply_translation([0, -20.01, 0])
    for name in plates:
        if name.startswith("tower"):
            continue
        kind, hand = name.split("_")
        shelf = meshes[name]
        assert shelf.is_volume and shelf.body_count == 1
        a, b = [m.intersection(clip) for m in (shelf, original(name))]
        assert a.body_count == b.body_count == 2
        assert abs(a.difference(b).volume) + abs(b.difference(a).volume) < 0.01
        sign = 1 if hand == "R" else -1
        for w, d, h in CASES[kind]:
            pitch = 23 if h < 19 else 46
            # Register the side wall at the lip. Exclude touching boundaries.
            cx = sign * (HALF[kind] - w / 2)
            sweep = tm.creation.box([w - 0.002, d + 150 - 0.002, h - 0.002])
            sweep.apply_translation([cx, (d + 150) / 2, 4 + h / 2])
            assert abs(sweep.intersection(shelf).volume) < 0.001
            assert sweep.bounds[1, 2] < pitch
            # Intersect the case with a cross-section of the flat rails.
            widths = []
            for side in (-1, 1):
                probe = tm.creation.box([w, 1, 1]).apply_translation([cx, d / 2, 3])
                half = tm.creation.box([120, 5, 8]).apply_translation(
                    [side * 60, d / 2, 3]
                )
                widths.append(
                    round(float(probe.intersection(half).intersection(shelf).volume), 2)
                )
            assert min(widths) > 8
            checks.append(
                {
                    "part": name,
                    "case_mm": [w, d, h],
                    "pitch_mm": pitch,
                    "clearance_mm": pitch - 4 - h,
                    "rail_contact_mm": widths,
                    "sweep_mm": 150,
                }
            )
    return checks


def stability(
    diameter,
    build,
    load,
    sections=6,
    meshes=pieces,
    specs=plates,
    *,
    base_mass=None,
    support_radius=None,
):
    # Use a centroid for each print, scaling its mass to the slicer estimate.
    items = [
        (bases[diameter] if base_mass is None else base_mass, np.array([0.0, 0.0, 9.0]))
    ]
    index = 0
    height = 0
    for name, ops in locations(diameter, sections):
        if name not in plates:
            continue
        tower = name.startswith("tower")
        index += int(tower)
        orig = build == "original" or (build == "reuse_three" and tower and index <= 3)
        if not tower and load == "frame":
            continue
        mesh = original(name) if orig and not tower else meshes[name]
        mass = specs[name]["original_g" if orig else "pla_mass_g"] / 1000
        mat = np.eye(4)
        for op in ops:
            step = (
                tm.transformations.translation_matrix(op)
                if len(op) == 3
                else tm.transformations.rotation_matrix(
                    math.radians(op[1]), [1, 0, 0] if op[0] == "x" else [0, 0, 1]
                )
            )
            mat = step @ mat
        items.append((mass, (mat @ [*mesh.center_mass, 1])[:3]))
        height = max(height, float((mesh.vertices @ mat[2, :3]).max() + mat[2, 3]))
        if tower or load == "empty":
            continue
        row = round((ops[0][2] - 9.36) / 23)
        if load == "top8" and row < sections * 8 - 8:
            continue
        kind, hand = name.split("_")
        steel = load == "steel" and kind == "bd"
        w, d, h = CASES[kind][-1 if steel else 0]
        cx = (1 if hand == "R" else -1) * (HALF[kind] - w / 2)
        kg = 0.2 if steel else 0.12 if kind == "dvd" else 0.1
        items.append((kg, (mat @ [cx, d / 2, 4 + h / 2, 1])[:3]))
    total = sum(m for m, _ in items)
    center = sum(m * p for m, p in items) / total
    lever = (
        diameter / 2 if support_radius is None else support_radius
    ) - np.linalg.norm(center[:2])
    return {
        "mass_kg": round(total, 4),
        "center_mm": center.round(2).tolist(),
        "push_height_mm": round(height, 2),
        "ideal_top_push_N": round(float(9.81 * total * lever / height), 2),
    }


if __name__ == "__main__":
    results = {
        "cases": fit(),
        "base_comparison": {
            d: {
                b: {l: stability(d, b, l) for l in ("empty", "standard", "steel")}
                for b in ("original", "reuse_three", "all_revised")
            }
            for d in bases
        },
    }
    (ROOT / "analysis/media_checks.json").write_text(
        json.dumps(results, indent=2) + "\n"
    )
    for d, builds in results["base_comparison"].items():
        for k, v in builds.items():
            print(d, k, [x["ideal_top_push_N"] for x in v.values()])
