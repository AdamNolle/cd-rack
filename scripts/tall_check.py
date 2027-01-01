"""Fit, lift engagement, remaining quantities and rigid-body tip sensitivity."""

import json
import math
from collections import Counter

import numpy as np
import trimesh as tm
from check_media import bases, plates, stability
from compare_rings import mass
from scipy.spatial import ConvexHull
from tall_layout import OUT, PART_FILES, base_locations, locations


def placed(name, ops):
    mesh = tm.load_mesh(PART_FILES[name])
    for op in ops:
        if len(op) == 3:
            mesh.apply_translation(op)
        else:
            mesh.apply_transform(
                tm.transformations.rotation_matrix(
                    math.radians(op[1]), [1, 0, 0] if op[0] == "x" else [0, 0, 1]
                )
            )
    return mesh


def overlap(a, b):
    if np.any(a.bounds[1] < b.bounds[0]) or np.any(a.bounds[0] > b.bounds[1]):
        return 0.0
    return abs(a.intersection(b).volume)


def fit():
    parts = [placed(*item) for item in base_locations()]
    assert all(p.is_volume for p in parts)
    max_intersection = 0.0
    for i, p in enumerate(parts):
        if i == 0:
            continue
        offsets = [(0, 0, d) for d in (32, 16, 8, 2, 0)]
        if i >= 11:
            theta = math.radians(18 + 36 * (i - 11))
            offsets = [
                (-r * math.cos(theta), -r * math.sin(theta), 0)
                for r in range(42, -1, -2)
            ]
        for off in offsets:
            moving = p.copy().apply_translation(off)
            for j, q in enumerate(parts[:i]):
                v = overlap(q, moving)
                assert v < 0.05, (i, j, off, v)
                max_intersection = max(v, max_intersection)
    for i in range(10):
        key = parts[i + 11]
        for j in [1 + i, 1 + (i + 1) % 10]:
            assert overlap(key, parts[j].copy().apply_translation([0, 0, 1])) > 20
    for j in (1, 6):
        assert overlap(parts[0].copy().apply_translation([0, 0, 1]), parts[j]) > 1000
    floor = np.vstack([p.vertices[p.vertices[:, 2] < 0.001, :2] for p in parts])
    eq = ConvexHull(floor).equations
    return {
        "max_sampled_overlap_mm3": float(max_intersection),
        "floor_inradius_mm": float(min(-eq[:, 2])),
        "spline_pairs_checked": 10,
    }


def main():
    spec = json.loads((OUT / "plates.json").read_text())
    checks = fit()
    print(checks, flush=True)
    new = spec.copy()
    oldmass = bases[400]
    counts = {"wing": 2, "arc": 8, "locks10": 1}

    def cost(q):
        return {
            "grams": round(sum(new[k]["pla_mass_g"] * n for k, n in q.items()), 1),
            "hours": round(
                sum(new[k]["estimated_minutes"] * n for k, n in q.items()) / 60, 1
            ),
        }

    checks["rim"] = cost(counts)
    print(checks["rim"])
    designs = [
        ("original", 400, oldmass),
        ("wide", 540, bases[540]),
        (
            "new",
            2 * checks["floor_inradius_mm"],
            mass["base_hub"] + checks["rim"]["grams"] / 1000,
        ),
    ]
    meshes = {k: tm.load_mesh(PART_FILES[k]) for k in plates}
    for k in ["tower_segment", "tower_top"]:
        new[k]["original_g"] = plates[k]["original_g"]
    for n in (6, 7, 8):
        q = Counter(k for k, _ in locations(400, n) if k in plates)
        q["tower_segment"] -= 3
        result = {"remaining": dict(q), "print": cost(q)}
        for label, dia, base in designs:
            result[label] = {}
            for load in ("frame", "empty", "top8", "standard", "steel"):
                result[label][load] = stability(
                    400,
                    "reuse_three",
                    load,
                    n,
                    meshes,
                    new,
                    base_mass=base,
                    support_radius=dia / 2,
                )
        checks[n] = result
        print(
            n,
            q,
            result["print"],
            [
                (label, [result[label][l]["ideal_top_push_N"] for l in result[label]])
                for label, _, _ in designs
            ],
        )
    (OUT / "checks.json").write_text(json.dumps(checks, indent=2) + "\n")


if __name__ == "__main__":
    main()
