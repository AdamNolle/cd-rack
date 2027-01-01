"""Inspect actual starts of the longest continuous external loop on each layer."""

import re
from collections import Counter

from tall_layout import OUT


def starts(path):
    x = y = 0.0
    layer = 0
    active = False
    lengths = {}
    blocks = 0
    with path.open() as f:
        for line in f:
            if line.startswith(";LAYER_CHANGE"):
                layer += 1
                active = False
            if line.startswith(";TYPE:"):
                active = line.startswith(";TYPE:External perimeter")
                length = 0.0
            if not line.startswith("G1 "):
                continue
            v = {a: float(b) for a, b in re.findall(r"\b([XYE])([-0-9.]+)", line)}
            a, b = v.get("X", x), v.get("Y", y)
            if active:
                if v.get("E", 0) > 0 and (x != a or y != b):
                    if not length:
                        blocks += 1
                        first = (x, y)
                    length += ((a - x) ** 2 + (b - y) ** 2) ** 0.5
                    if length > lengths.get(layer, (0,))[0]:
                        lengths[layer] = (length, first)
                elif x != a or y != b:
                    length = 0
            x, y = a, b
    return blocks, [p for l, p in lengths.values()]


def summary(path):
    count, points = starts(path)
    return {
        "layers": len(points),
        "external_loops": count,
        "dominant_starts_xy_mm": Counter(
            (round(x, 1), round(y, 1)) for x, y in points
        ).most_common(7),
    }


if __name__ == "__main__":
    for path in sorted((OUT / "gcode").glob("*.gcode")):
        print(path.stem, summary(path), flush=True)
