"""Imprint selectable load and fixture patches on the STEP shelf surfaces."""

import cadquery as cq
from OCP.BRepFeat import BRepFeat_SplitShape
from step_assembly import OUT, verify

for name, half, y in [("bd_R", 86, 68), ("dvd_R", 95.3, 67.5), ("cd_R", 62.8, 71)]:
    original = cq.importers.importStep(str(OUT / (name + ".step"))).val().Solids()[0]
    split = BRepFeat_SplitShape(original.wrapped)
    for z in (0, 4):
        (face,) = [
            f
            for f in original.Faces()
            if f.BoundingBox().zlen < 0.001 and abs(f.Center().z - z) < 0.001
        ]
        for side in (-1, 1):
            # Leave clearance around each impression so all wires remain interior.
            pads = [(42.5, -14, 10.6, 27.8)]
            if z == 4:
                pads.append((half - 4.4, y, 8.2, 50))
            for x, cy, w, h in pads:
                wire = cq.Workplane("XY", origin=(side * x, cy, z)).rect(w, h).val()
                split.Add(wire.wrapped, face.wrapped)
    split.Build()
    assert split.IsDone()
    body = cq.Shape.cast(split.Shape()).Solids()[0]
    assert body.isValid()
    target = OUT / (name + "_study.step")
    cq.exporters.export(body, str(target))
    verify(target, 1, original.Volume())
    faces = cq.importers.importStep(str(target)).val().Faces()
    assert len(faces) == len(original.Faces()) + 6
    for area, count in [(410, 2), (294.68, 4)]:
        assert sum(abs(f.Area() - area) < 0.001 for f in faces) == count
