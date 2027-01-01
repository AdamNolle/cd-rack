"""Top views of the fine Blu-ray shelf solve. Plot only upward surface facets."""

import gmsh
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from step_stress import ROOT, run


def draw(mesh, disp, vm):
    fig, axes = plt.subplots(1, 2, figsize=(12, 6.1), facecolor="#faf9f5")
    boundary = mesh.boundary_facets()
    tri = mesh.facets[:, boundary].T
    parent = mesh.f2t[0, boundary]
    points = mesh.p.T[tri]
    normal = np.cross(points[:, 1] - points[:, 0], points[:, 2] - points[:, 0])
    inward = mesh.p.T[mesh.t[:, parent].T].mean(axis=1) - points[:, 0]
    keep = (normal[:, 2] * (normal * inward).sum(axis=1)) < 0
    tri, parent = tri[keep], parent[keep]
    x, y = mesh.p[:2]
    for i, (ax, title, palette) in enumerate(
        zip(
            axes,
            ["Displacement  /  mm", "von Mises stress  /  MPa"],
            ["viridis", "inferno"],
        )
    ):
        ax.set_aspect("equal")
        ax.set_axis_off()
        ax.set_title(title, loc="left", fontsize=13, pad=14, color="#2c3038")
        if i == 0:
            artist = ax.tripcolor(
                x, y, tri, disp, shading="gouraud", cmap=palette, vmin=0
            )
        else:
            artist = ax.tripcolor(
                x,
                y,
                tri,
                facecolors=vm[parent],
                cmap=palette,
                vmin=0,
                edgecolors="face",
                linewidth=0.1,
            )
        bar = fig.colorbar(
            artist, ax=ax, orientation="horizontal", fraction=0.045, pad=0.02
        )
        bar.outline.set_visible(False)
        bar.ax.tick_params(length=0, pad=6)
        ax.invert_yaxis()
    fig.subplots_adjust(left=0.04, right=0.96, top=0.81, bottom=0.11, wspace=0.12)
    fig.text(
        0.055,
        0.916,
        "Blu-ray shelf    /    200 g case",
        size=19,
        weight="bold",
        color="#20242a",
    )
    fig.text(
        0.055,
        0.025,
        "Top view   ·   Tabs fixed at rear   ·   Linear elastic model   ·   3.2 mm target mesh   ·   Surface elements only",
        size=10,
    )
    fig.savefig(ROOT / "analysis/bd_shelf.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.option.setNumber("General.NumThreads", 1)
    gmsh.option.setNumber("Mesh.RandomSeed", 1)
    run(ROOT / "fusion/bd_R.step", "bd_R", 3.2, draw)
    gmsh.finalize()
