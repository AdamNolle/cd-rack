"""Run in Fusion's Scripts and Add-Ins panel. No cloud uploads or paid solves."""

import traceback
from pathlib import Path

import adsk.core
import adsk.fusion


def run(context):
    app = adsk.core.Application.get()
    folder = Path(__file__).resolve().parents[1]
    results = []
    try:
        manager = app.importManager
        for stem in ("media_tower_400", "media_tower_540", "bd_R_study"):
            options = manager.createSTEPImportOptions(str(folder / (stem + ".step")))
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
            expected = {"media_tower_400": 57, "media_tower_540": 59, "bd_R_study": 1}[
                stem
            ]
            if len(bodies) != expected or not all(b.isSolid for b in bodies):
                raise RuntimeError(
                    f"{stem} expected {expected} solids, got {len(bodies)} bodies"
                )
            app.activeViewport.fit()
            output = folder / (stem + ".f3d")
            if output.exists():
                results.append("Kept existing " + output.name)
                continue
            archive = design.exportManager.createFusionArchiveExportOptions(str(output))
            if not design.exportManager.execute(archive) or not output.is_file():
                raise RuntimeError("Export failed for " + stem)
            results.append(f"{output.name} ({len(bodies)} solids)")
    except Exception:  # noqa: BLE001 - surface the full traceback in Fusion
        results.append(traceback.format_exc())
    app.userInterface.messageBox("\n".join(results), "Media tower")
