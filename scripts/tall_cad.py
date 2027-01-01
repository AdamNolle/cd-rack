"""Export the interlocking rim parts and a Fusion-compatible base assembly."""

from step_assembly import cq, location, solid, verify
from tall_layout import OUT, PART_FILES, base_locations, locations, tall_locations


def main():
    folder = OUT / "cad"
    folder.mkdir(exist_ok=True)
    bodies = {}
    for k in ["lock", "wing", "arc", "base_center_hub"]:
        b = solid(PART_FILES[k])
        bodies[k] = b
        if k != "base_center_hub":
            path = folder / f"{k}.step"
            cq.exporters.export(b, str(path))
            verify(path, 1, b.Volume())
    assembly = cq.Assembly(name="600 mm open ring")
    pieces = list(base_locations())
    for i, (k, ops) in enumerate(pieces, 1):
        assembly.add(
            bodies[k],
            name=f"{i:02d} {k}",
            loc=location(ops),
            color=cq.Color(0.15, 0.16, 0.18),
        )
    path = folder / "ring600.step"
    assembly.export(str(path))
    bb = verify(path, len(pieces), sum(bodies[k].Volume() for k, _ in pieces))
    assert abs(bb.xlen - 600) < 0.01 and abs(bb.ylen - 600) < 0.01
    for n in (6, 7, 8):
        for diameter in (400, 600):
            stem = f"rack_{n}_{diameter}"
            members = list(tall_locations(n) if diameter == 600 else locations(400, n))
            model = cq.Assembly(name=stem)
            for i, (k, ops) in enumerate(members, 1):
                if k not in bodies:
                    bodies[k] = solid(PART_FILES[k])
                model.add(
                    bodies[k],
                    name=f"{i:02d} {PART_FILES[k].stem}",
                    loc=location(ops),
                    color=cq.Color(0.15, 0.16, 0.18),
                )
            path = folder / f"{stem}.step"
            model.export(str(path))
            bb = verify(path, len(members), sum(bodies[k].Volume() for k, _ in members))
            assert (
                abs(bb.xlen - diameter) < 0.01
                and abs(bb.zlen - (1167.71 + (n - 6) * 183)) < 0.1
            )


if __name__ == "__main__":
    main()
