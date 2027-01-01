"""Local static screening on STEP solids. N, mm, MPa. No Fusion solve implied."""

import json
import math
import tempfile
from pathlib import Path

import cadquery as cq
import gmsh
import numpy as np
from scipy.sparse.linalg import splu
from skfem import Basis, ElementTetP1, ElementTetP2, ElementVector, MeshTet, asm
from skfem.models.elasticity import lame_parameters, linear_elasticity
from step_assembly import solid

ROOT = Path(__file__).resolve().parents[1]
E, NU = 1800.0, 0.35
LAMBDA, MU = lame_parameters(E, NU)
# Cases use the project's envelope masses plus a heavier steel case assumption.
CASES = {"cd_R": (0.100, 71.0), "bd_R": (0.200, 68.0), "dvd_R": (0.120, 67.5)}
ORIGINAL = {
    "cd_R": "stl/u_shelf_right_lip.stl",
    "bd_R": "prototype/bluray/bd_R.stl",
    "dvd_R": "stl/u_shelf_dvd_right_lip.stl",
}


def mesh_step(path, spacing):
    gmsh.clear()
    gmsh.model.occ.importShapes(str(path))
    gmsh.model.occ.synchronize()
    assert len(gmsh.model.getEntities(3)) == 1
    for key in ("MeshSizeMin", "MeshSizeMax"):
        gmsh.option.setNumber("Mesh." + key, spacing)
    gmsh.model.mesh.generate(3)
    tags, xyz, _ = gmsh.model.mesh.getNodes()
    cells = gmsh.model.mesh.getElementsByType(4)[1].reshape(-1, 4)
    mapping = np.full(tags.max() + 1, -1, dtype=int)
    mapping[tags] = np.arange(len(tags))
    tet = mapping[cells]
    assert tet.min() >= 0
    return MeshTet(xyz.reshape(-1, 3).T.copy(), tet.T.copy()).remove_unused_nodes()


def run(path, part, spacing, observer=None, shelf_g=None):
    mesh = mesh_step(path, spacing)
    shelf = part in CASES
    basis = Basis(
        mesh, ElementVector(ElementTetP2() if shelf else ElementTetP1()), intorder=2
    )
    K = asm(linear_elasticity(LAMBDA, MU), basis).tocsc()
    dofs = np.array(basis.split_indices())
    x, y, z = basis.doflocs[:, dofs[0]]
    assert np.allclose(basis.doflocs[:, dofs[0]], basis.doflocs[:, dofs[2]])
    if shelf:
        fixed = (y <= 0.001) & (y >= -28.001) & (np.abs(np.abs(x) - 42.5) < 5.55)
    elif part in ("tower_segment", "tower_top"):
        # Horizontal print axes. X is up the tower, Z toward the front.
        fixed = x < 51.99
    else:
        fixed = z < 0.001
    free = np.ones(K.shape[0], dtype=bool)
    free[dofs[:, fixed]] = False
    solve = splu(K[free][:, free], permc_spec="MMD_AT_PLUS_A").solve
    out = {
        "target_element_mm": spacing,
        "tetrahedra": int(mesh.nelements),
        "dofs": int(basis.N),
        "order": 2 if shelf else 1,
    }

    def check(name, force):
        assert not np.any(force[~free])
        u = np.zeros_like(force)
        u[free] = solve(force[free])
        reaction = K @ u - force
        resultant = force[dofs].sum(axis=1)
        balance = reaction[dofs[:, fixed]].sum(axis=1) + resultant
        assert np.linalg.norm(balance) < 1e-5 and np.all(np.isfinite(u))
        grad = basis.interpolate(u).grad
        strain = (grad + grad.swapaxes(0, 1)) / 2
        dev = strain - np.eye(3)[:, :, None, None] * np.trace(strain) / 3
        vm = np.sqrt(1.5 * ((2 * MU * dev) ** 2).sum(axis=(0, 1)))
        disp = np.linalg.norm(u[dofs], axis=0)
        if observer and name == "service":
            observer(mesh, disp[: mesh.nvertices], vm.max(axis=1))
        out[name] = {
            "force_N": np.round(resultant, 5).tolist(),
            "peak_displacement_mm": round(float(disp.max()), 4),
            "peak_von_mises_MPa": round(float(vm.max()), 3),
            "imbalance_N": float(f"{np.linalg.norm(balance):.3g}"),
        }
        if shelf:
            out[name]["front_drop_mm"] = [
                round(float(-u[dofs[2, (y > y.max() - 1) & (side * x > 40)]].min()), 4)
                for side in (-1, 1)
            ]
        else:
            peak_cell = vm.max(axis=1).argmax()
            vertices = mesh.p[:, mesh.t[:, peak_cell]].T
            volume = basis.dx.sum(axis=1)
            order = vm[:, 0].argsort()
            p99 = np.searchsorted(volume[order].cumsum(), 0.99 * volume.sum())
            out[name].update(
                peak_cell_vertices_mm=vertices.round(6).tolist(),
                peak_cell_volume_mm3=float(volume[peak_cell]),
                volume_p99_MPa=round(float(vm[order[p99], 0]), 4),
            )
        if name == "service":
            out["double_load_displacement_mm"] = round(2 * float(disp.max()), 4)

    if shelf:
        kg, cy = CASES[part]
        tilt = math.radians(6)
        if shelf_g is not None:
            # Lump each tetrahedron's share of slicer mass equally on its vertices.
            # Omit gravity on the rigidly held portion of the tabs.
            volume = basis.dx.sum(axis=1)
            weights = np.bincount(mesh.t.ravel(), np.tile(volume, 4)) / (
                4 * volume.sum()
            )
            weights[fixed[: mesh.nvertices]] = 0
            gravity = np.zeros(basis.N)
            for axis, factor in [(1, math.sin(tilt)), (2, math.cos(tilt))]:
                gravity[dofs[axis, : mesh.nvertices]] = (
                    -0.00981 * shelf_g * weights * factor
                )
        # Give the two case-bearing rails equal force and match the load centroid.
        # The tab faces are held in a rigid 28 mm slot.
        for name, centre, load in [
            ("service", cy, 9.81 * kg),
            ("front_edge", y.max() - 4, 2.0),
        ]:
            F = np.zeros(basis.N)
            for sign in [-1, 1]:
                half = {"cd_R": 62.8, "bd_R": 86.0, "dvd_R": 95.3}[part]
                on = (
                    (np.abs(z - 4) < 0.001)
                    & (sign * x < half - 0.3)
                    & (sign * x > half - 8.5)
                )
                on &= np.abs(y - centre) < (25 if name == "service" else 3.9)
                delta = np.array([sign * x[on] - (half - 4.4), y[on] - centre])
                A = np.vstack([np.ones(on.sum()), delta])
                w = A.T @ np.linalg.solve(A @ A.T, [0.5, 0, 0])
                assert min(w) > 0
                F[dofs[2, on]] = -load * w * math.cos(tilt)
                F[dofs[1, on]] = -load * w * math.sin(tilt)
            check(name, F)
            if name == "service" and shelf_g is not None:
                check("self", gravity)
                check("with_shelf", F + gravity)
                for sign in (-1, 1):
                    asymmetric = F.copy()
                    asymmetric[dofs] *= np.where(sign * x > 0, 1.5, 0.5)
                    check("left75" if sign < 0 else "right75", asymmetric + gravity)
    else:
        F = np.zeros(basis.N)
        if part in ("tower_segment", "tower_top"):
            # Shoulder at the top of the first standing segment. A force couple
            # reproduces a 5 Nm moment from a 5 N horizontal push 1 m above.
            on = (x > x.max() - 0.01) & (np.abs(y - 52) > 26)
            arm = z[on] - z[on].mean()
            F[dofs[0, on]] = -80 / on.sum() - 5000 * arm / (arm @ arm)
            F[dofs[2, on]] = 5 / on.sum()
        else:
            on = (z > 56) & (abs(x) > 26) & (abs(x) < 52) & (abs(y - 8) < 14)
            arm = y[on] - y[on].mean()
            F[dofs[2, on]] = -80 / on.sum() - 5000 * arm / (arm @ arm)
            F[dofs[1, on]] = 5 / on.sum()
        check("compression_plus_bending", F)
    print(part, out, flush=True)
    return out


def main():
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.option.setNumber("General.NumThreads", 1)
    gmsh.option.setNumber("Mesh.RandomSeed", 1)
    results = {"E_MPa": E, "nu": NU}
    with tempfile.TemporaryDirectory() as tmp:
        for part in CASES:
            path = Path(tmp) / (part + ".step")
            cq.exporters.export(solid(ROOT / ORIGINAL[part]), str(path))
            results[part] = {
                "original": run(path, part, 3.2),
                "revised": [
                    run(ROOT / "fusion" / path.name, part, h) for h in (4.2, 3.2)
                ],
            }
        for part in ("tower_segment", "base_center_hub"):
            results[part] = [
                run(ROOT / "fusion" / (part + ".step"), part, h) for h in (4.5, 3.2)
            ]
    gmsh.finalize()
    (ROOT / "analysis/step_stress.json").write_text(
        json.dumps(results, indent=2) + "\n"
    )


if __name__ == "__main__":
    main()
