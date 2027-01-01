"""Build the square-lip shelf set in the print orientation used by the tall rack."""

import json

import numpy as np
import trimesh as tm
from check_media import HALF, fit
from reuse_checks import contours
from reuse_parts import ROOT, render
from step_assembly import cq, solid, verify
from tall_print import slice_part

OUT = ROOT / "mk3s/labeled"
NAMES = [f"{media}_{side}" for media in ("cd", "bd", "dvd") for side in "LR"]


def check_geometry(name, mesh):
    media, hand = name.split("_")
    depth, rail = (126, 8) if media == "cd" else (121, 10)
    sign = 1 if hand == "R" else -1
    lip = tm.creation.box([2.598, depth - 0.002, 5.998]).apply_translation(
        [sign * (HALF[media] + 1.3), depth / 2, 7]
    )
    assert abs(lip.difference(mesh).volume) < 0.01
    xy = mesh.vertices[np.isclose(mesh.vertices[:, 2], 3.4), :2]
    margins = [depth - xy[:, 1].max(), xy[:, 1].min() - (depth - rail)]
    print(name, "engraving", np.ptp(xy, axis=0), "margins", margins, flush=True)
    assert min(margins) > 1.1 and abs(xy[:, 0]).max() < 25
    return sorted(map(tuple, xy))


def lettering(name):
    """Count external path starts near the lettering, excluding rail edges."""
    media = name.split("_")[0]
    y0, height = (29, 4) if media == "cd" else (32.5, 5)
    counts = []
    for layer in (17, 18, 19, 20):
        segments = [
            (x, y, a, b)
            for x, y, a, b in contours(OUT / "gcode" / (name + ".gcode"), layer)
            if abs(x - 125) < 20 and abs(a - 125) < 20 and abs(y - y0) < height - 0.4
        ]
        counts.append(
            sum(
                1
                for i, s in enumerate(segments)
                if not i or segments[i - 1][2:] != s[:2]
            )
        )
    assert counts == [0] + [{"cd": 3, "bd": 12, "dvd": 5}[media]] * 3, (name, counts)
    return counts


def main():
    folder = OUT / "stl"
    folder.mkdir(exist_ok=True, parents=True)
    meshes, labels, plates = {}, {}, {}
    for name in NAMES:
        path = folder / f"{name}.stl"
        meshes[name] = render(path, name, webs=True, square_lip=True)
        labels[name] = check_geometry(name, meshes[name])
        if name.endswith("R"):
            assert labels[name] == labels[name[:-1] + "L"]
    checks = fit(meshes)
    assert len(checks) == 18
    (OUT / "cad").mkdir(exist_ok=True)
    for name in NAMES:
        plates[name] = slice_part(name, OUT / "gcode", source=folder / f"{name}.stl")
        plates[name]["label_paths_layers_17_to_20"] = lettering(name)
        body = solid(folder / f"{name}.stl")
        step = OUT / "cad" / f"{name}.step"
        cq.exporters.export(body, str(step))
        verify(step, 1, body.Volume())
    (OUT / "checks.json").write_text(
        json.dumps({"plates": plates, "fit": checks}, indent=2) + "\n"
    )


if __name__ == "__main__":
    main()
