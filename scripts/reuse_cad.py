"""Generate missing STEP parts and the short build, and recheck existing solids."""

from media_assembly import PARTS, ROOT, locations
from step_assembly import OUT, cq, location, solid, verify

EXTRA = {p.stem: p for p in sorted((ROOT / "mk3s/reuse").glob("*.stl"))}
ALL = {**PARTS, **EXTRA}


def main():
    bodies = {}
    for name in [*EXTRA, *PARTS]:
        path = OUT / f"{name}.step"
        source = solid(ALL[name])
        if name not in ("cd_R", "bd_R", "dvd_R", "tower_segment", "base_center_hub"):
            cq.exporters.export(source, str(path))
        verify(path, 1, source.Volume())
        bodies[name] = source
    assembly = cq.Assembly(name="400 mm ring with three shafts and top")
    parts = list(locations(400, 4))
    for i, (name, ops) in enumerate(parts, 1):
        assembly.add(
            bodies[name],
            name=f"{i:02d} {name}",
            loc=location(ops),
            color=cq.Color(0.16, 0.17, 0.19),
        )
    path = OUT / "reuse_400.step"
    assembly.export(str(path))
    bb = verify(path, 41, sum(bodies[name].Volume() for name, _ in parts))
    assert abs(bb.xlen - 400) < 0.01 and abs(bb.zlen - 801.72) < 0.2


if __name__ == "__main__":
    main()
