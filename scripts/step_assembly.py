"""Convert checked print meshes to sewn, planar B-reps and write STEP assemblies."""

import cadquery as cq
import trimesh
from media_assembly import PARTS, ROOT, locations
from OCP.BRepBuilderAPI import BRepBuilderAPI_Sewing

OUT = ROOT / "fusion"
AXIS = {"x": (1, 0, 0), "z": (0, 0, 1)}


def solid(path):
    mesh = trimesh.load_mesh(path)
    assert mesh.is_volume
    sewing = BRepBuilderAPI_Sewing(1e-6)
    for triangle in mesh.triangles:
        wire = cq.Wire.makePolygon([cq.Vector(*p) for p in triangle], close=True)
        sewing.Add(cq.Face.makeFromWires(wire).wrapped)
    sewing.Perform()
    shape = cq.Shape.cast(sewing.SewedShape())
    assert len(shape.Shells()) == 1 and sewing.NbFreeEdges() == 0, path
    body = cq.Solid.makeSolid(shape.Shells()[0])
    simple = body.clean()
    if simple.isValid() and abs(simple.Volume() - mesh.volume) < 0.05:
        body = simple
    assert body.isValid() and abs(body.Volume() - mesh.volume) < 0.05, path
    print(path.stem, len(body.Faces()), round(body.Volume(), 2), flush=True)
    return body


def location(ops):
    loc = cq.Location()
    for op in ops:
        step = (
            cq.Location(op)
            if len(op) == 3
            else cq.Location((0, 0, 0), AXIS[op[0]], op[1])
        )
        loc = step * loc
    return loc


def verify(path, count, volume):
    result = cq.importers.importStep(str(path)).val()
    assert len(result.Solids()) == count and result.isValid(), path
    assert abs(result.Volume() - volume) < 0.2, (path, result.Volume(), volume)
    bb = result.BoundingBox()
    print(
        path.name, count, [round(x, 2) for x in (bb.xlen, bb.ylen, bb.zlen)], flush=True
    )
    return bb


def main():
    OUT.mkdir(exist_ok=True)
    solids = {key: solid(file) for key, file in PARTS.items()}
    for name in ("cd_R", "bd_R", "dvd_R", "tower_segment", "base_center_hub"):
        path = OUT / (name + ".step")
        cq.exporters.export(solids[name], str(path))
        verify(path, 1, solids[name].Volume())
    for diameter in (400, 540):
        assembly = cq.Assembly(name=f"Media tower {diameter}")
        members = list(locations(diameter))
        for i, (name, ops) in enumerate(members, 1):
            assembly.add(
                solids[name],
                name=f"{i:02d} {name}",
                loc=location(ops),
                color=cq.Color(0.16, 0.17, 0.19),
            )
        path = OUT / f"media_tower_{diameter}.step"
        assembly.export(str(path))
        bb = verify(path, len(members), sum(solids[k].Volume() for k, _ in members))
        assert abs(bb.xlen - diameter) < 0.01 and abs(bb.zlen - 1167.71) < 0.2


if __name__ == "__main__":
    main()
