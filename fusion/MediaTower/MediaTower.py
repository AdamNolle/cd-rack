"""Run in Fusion's Scripts and Add-Ins panel. No cloud uploads or paid solves."""

import traceback
from pathlib import Path

import adsk.core
import adsk.fusion


def run(context, folder=None):
    app = adsk.core.Application.get()
    folder = Path(folder) if folder else Path(__file__).resolve().parents[1]
    results = []
    manager = app.importManager
    assemblies = {
        "reuse_400": 41,
        "media_tower_400": 57,
        "media_tower_540": 59,
        "ring600": 21,
    }
    for count in (6, 7, 8):
        for diameter, base in [(400, 7), (600, 21)]:
            assemblies[f"rack_{count}_{diameter}"] = base + 9 * count - 4
    paths = list(folder.glob("*.step"))
    paths.extend((folder.parent / "prototype/ring600/cad").glob("*.step"))
    failures = []
    for path in sorted(paths, key=lambda p: (p.stem not in assemblies, p.name)):
        stem = path.stem
        output = path.with_suffix(".f3d")
        if output.exists():
            continue
        doc = None
        try:
            options = manager.createSTEPImportOptions(str(path))
            doc = manager.importToNewDocument(options)
            if not doc:
                raise RuntimeError("Import failed for " + stem)
            design = adsk.fusion.Design.cast(
                doc.products.itemByProductType("DesignProductType")
            )
            root = design.rootComponent
            bodies = list(root.bRepBodies)
            for occ in root.allOccurrences:
                bodies.extend(occ.bRepBodies)
            expected = assemblies.get(stem, 1)
            if len(bodies) != expected or not all(b.isSolid for b in bodies):
                raise RuntimeError(
                    f"{stem} expected {expected} solids, got {len(bodies)} bodies"
                )
            app.activeViewport.fit()
            archive = design.exportManager.createFusionArchiveExportOptions(str(output))
            if not design.exportManager.execute(archive) or not output.is_file():
                raise RuntimeError("Export failed for " + stem)
            results.append(f"{output.name} ({len(bodies)} solids)")
        except Exception:
            failures.append(stem + "\n" + traceback.format_exc())
        finally:
            if doc:
                doc.close(False)
    message = f"{len(results)} new archives. {len(failures)} failed."
    app.userInterface.messageBox("\n".join([message, *failures[:2]]), "Media tower")
