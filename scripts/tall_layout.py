"""Bed-to-world placements for the fully printed 600 mm prototype."""

from media_assembly import PARTS, ROOT, locations

OUT = ROOT / "prototype/ring600"
PART_FILES = {
    **PARTS,
    **{name: OUT / "stl" / (name + ".stl") for name in ("wing", "arc", "lock")},
}
for name in ["bd_L", "bd_R", "dvd_L", "dvd_R"]:
    PART_FILES[name] = ROOT / "mk3s/reuse" / (name + "_web.stl")


def base_locations():
    yield "base_center_hub", []
    for i in range(10):
        wing = i % 5 == 0
        yield (
            "wing" if wing else "arc",
            [("x", 180), (182 if wing else 270, 0, 31.4), ("z", i * 36)],
        )
    for i in range(10):
        yield "lock", [("x", 90), ("z", 90), (258, 0, 15.7), ("z", i * 36 + 18)]


def tall_locations(n=6):
    assert n in (6, 7, 8)
    yield from base_locations()
    yield from list(locations(400, n))[7:]
