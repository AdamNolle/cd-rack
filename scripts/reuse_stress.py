"""Repeatable checks for the existing 400 mm build. See analysis/reuse.md."""

import json
import sys

from check_media import plates
from step_stress import CASES, NU, ROOT, E, gmsh, run


def main(webs=False, diagnostic=False):
    results = {"E_MPa": E, "nu": NU}
    parts = [*CASES, "tower_segment", "base_center_hub", "tower_top"]
    specs = plates
    if webs:
        parts = ["bd_R", "dvd_R"]
        specs = json.loads((ROOT / "mk3s/reuse/plates.json").read_text())
    if diagnostic:
        parts = ["tower_top"]
    gmsh.initialize()
    try:
        gmsh.option.setNumber("General.Terminal", 0)
        gmsh.option.setNumber("General.NumThreads", 1)
        gmsh.option.setNumber("Mesh.RandomSeed", 1)
        for part in parts:
            shelf = part in CASES
            name = part + ("_web" if webs else "")
            path = ROOT / "fusion" / (name + ".step")
            sizes = (3.2, 2.6) if shelf else (4.0, 3.0)
            results[name] = [
                run(
                    path,
                    part,
                    size,
                    shelf_g=specs[name]["pla_mass_g"] if shelf else None,
                )
                for size in ((4.0, 3.8) if diagnostic else sizes)
            ]
    finally:
        gmsh.finalize()
    filename = "web_stress.json" if webs else "reuse_stress.json"
    if diagnostic:
        filename, results = "top_diagnostic.json", results["tower_top"]
    (ROOT / "analysis" / filename).write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main("--webs" in sys.argv, "--diagnostic" in sys.argv)
