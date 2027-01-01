"""Slice the mixed-media edition and compare matched bills of materials."""

import json
import re
from collections import Counter

from verify_prusa_slicing import (
    ROOT,
    slice_stl,
)
from verify_prusa_slicing import parse_gcode_stats_and_validate as stats

OUT = ROOT / "mk3s"
PARTS = {
    "tower_segment": (4, 5),
    "tower_top": (5, 1),
    "cd_L": (6, 16),
    "cd_R": (7, 16),
    "dvd_L": (8, 3),
    "dvd_R": (9, 3),
    "bd_L": (None, 3),
    "bd_R": (None, 3),
}


def starts(path, name):
    """First extruding move per external perimeter block, relative E G-code."""
    x = y = 0.0
    layer = 0
    pending = False
    points = []
    with path.open() as file:
        for line in file:
            if line.startswith(";LAYER_CHANGE"):
                layer += 1
            if line.startswith(";TYPE:"):
                pending = line.startswith(";TYPE:External perimeter")
            if line.startswith("G1 "):
                coords = {
                    k: float(v) for k, v in re.findall(r"\b([XYE])([-0-9.]+)", line)
                }
                if (
                    pending
                    and coords.get("E", 0) > 0
                    and ("X" in coords or "Y" in coords)
                ):
                    pending = False
                    points.append((layer, round(x, 1), round(y, 1)))
                x, y = coords.get("X", x), coords.get("Y", y)
    if not name.startswith("tower"):
        assert [i for i, _, _ in points] == list(range(1, 51))
        shoulder = 151 if name.startswith("cd") else 148.5
        assert all(
            abs(y - shoulder - (34 if i <= 20 else 0)) < 0.6 for i, _, y in points
        )
    return {
        "blocks": len(points),
        "most_common_xy_mm": Counter((x, y) for _, x, y in points).most_common(6),
    }


def plate(num):
    return next((ROOT / "gcode").glob(f"{num:02d}_*.gcode"))


def main():
    (OUT / "gcode").mkdir(exist_ok=True)
    report = {}
    for name, (num, count) in PARTS.items():
        tower = name.startswith("tower")
        source = (ROOT if tower else OUT) / "stl" / (name + ".stl")
        target = OUT / "gcode" / (name + ".gcode")
        opts = [
            "--fill-density",
            "12%",
            "--top-solid-layers",
            "5" if tower else "4",
            "--rotate",
            "0" if tower else "180",
            "--avoid-crossing-perimeters",
            "--skirts",
            "0",
        ]
        if tower:
            opts += ["--brim-width", "3" if name == "tower_top" else "4"]
        slice_stl(source, target, opts)
        # Normalize comment whitespace only. Leave all printer commands intact.
        target.write_bytes(
            re.sub(rb"(?m)^(;[^\r\n]*?)[ \t]+$", rb"\1", target.read_bytes())
        )
        old = stats(plate(num) if num else ROOT / "prototype/bluray" / target.name)
        new = stats(target)
        assert new["valid"] and new["pla_mass_g"] < old["pla_mass_g"]
        report[name] = dict(
            count=count,
            original_g=old["pla_mass_g"],
            original_min=old["estimated_minutes"],
            external_starts=starts(target, name),
            **new,
        )
        print(
            name,
            old["pla_mass_g"],
            new["pla_mass_g"],
            new["estimated_print_time"],
            flush=True,
        )
    base = [(stats(plate(n)), runs) for n, runs in [(1, 1), (2, 2), (3, 2)]]
    totals = {}
    for label, done in [
        ("complete", 0),
        ("remaining_after_base_and_three_segments", 3),
    ]:
        totals[label] = {}
        for unit, old, new in [
            ("g", "original_g", "pla_mass_g"),
            ("min", "original_min", "estimated_minutes"),
        ]:
            for version, key in [("original", old), ("revised", new)]:
                total = 0 if done else sum(p[new] * qty for p, qty in base)
                total += sum(
                    p[key] * (p["count"] - (done if name == "tower_segment" else 0))
                    for name, p in report.items()
                )
                totals[label][version + "_" + unit] = round(total, 1)
    print(totals)
    (OUT / "plates.json").write_text(
        json.dumps({"totals": totals, "plates": report}, indent=2) + "\n"
    )


if __name__ == "__main__":
    main()
