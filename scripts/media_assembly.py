"""Common empty assembly in millimetres. Z is up, the spines face +Y."""

import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PARTS = {
    k: ROOT / "stl" / (k + ".stl")
    for k in (
        "base_center_hub",
        "base_side_junction",
        "base_hollow_arc",
        "tower_segment",
        "tower_top",
    )
}
for folder in ("mk3s/stl", "prototype/ring540"):
    PARTS.update({p.stem: p for p in sorted((ROOT / folder).glob("*.stl"))})


def locations(diameter=400, sections=6):
    """Yield piece name and a sequence of local-to-world transforms, innermost first."""
    yield "base_center_hub", []
    if diameter == 400:
        for i, angle in enumerate((-90, 90, -30, 30, 150, 210)):
            yield (
                ("base_side_junction" if i < 2 else "base_hollow_arc"),
                [(0, 152 if i < 2 else 173.5, 0), ("z", angle)],
            )
    elif diameter == 540:
        for i in range(8):
            name = "bridge" if i % 2 else "keyed_arc" if i % 4 else "side"
            inner = 104 if name == "side" else 230 * math.cos(math.pi / 8)
            yield name, [(0, (270 + inner) / 2, 0), ("z", 45 * i - 90)]
    else:
        raise ValueError(diameter)
    tilt = [("x", 6), (0, 8, 60)]
    for n in range(sections):
        yield (
            ("tower_top" if n == sections-1 else "tower_segment"),
            [(-52, -52, -14), ("z", -90), ("x", -90), (0, 0, 184 * n)] + tilt,
        )
    for row in range(8*sections):
        if row in (12, 23, 34, 45):
            continue
        kind = "dvd" if row < 6 else "bd" if row < 12 else "cd"
        yield kind + ("_L" if row % 2 else "_R"), [(0, 14, 9.36 + 23 * row)] + tilt
