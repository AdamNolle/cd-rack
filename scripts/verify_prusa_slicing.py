#!/usr/bin/env python3
"""
PrusaSlicer 2.9.8 MK3S+ Manifold, Bed-Fit, and Support-Free Slicing Verifier
for the v3 Modular 3.82 ft (1,165 mm) CD Tower + 320 mm Segmented Hollow Base.
"""
import json
import math
import re
import subprocess
from pathlib import Path

PRUSA_SLICER = "/Applications/PrusaSlicer.app/Contents/MacOS/PrusaSlicer"
ROOT = Path("/Users/adamnolle/Desktop/Code/cd-rack")
STL_DIR = ROOT / "stl"
OUT_DIR = ROOT / "slicer_verification"
OUT_DIR.mkdir(parents=True, exist_ok=True)

PARTS = [
    "base_center_hub",
    "base_side_junction",
    "base_hollow_arc",
    "tower_segment",
    "tower_top",
    "u_shelf_right_lip",
    "u_shelf_left_lip",
    "tolerance_tension_coupon",
]

MK3S_BED = (250.0, 210.0, 210.0)


def parse_info(text: str) -> dict:
    info = {}
    for line in text.splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            k = k.strip()
            v = v.strip()
            try:
                if "." in v or "e" in v.lower():
                    info[k] = float(v)
                else:
                    info[k] = int(v)
            except ValueError:
                info[k] = v
    return info


def estimate_gcode_stats(gcode_path: Path) -> dict:
    text = gcode_path.read_text(errors="replace")
    filament_mm = None
    filament_cm3 = None
    filament_g = None
    est_time = None
    est_minutes = None

    m = re.search(r";\s*filament used \[mm\]\s*=\s*([0-9.]+)", text)
    if m:
        filament_mm = float(m.group(1))
    m = re.search(r";\s*filament used \[cm3\]\s*=\s*([0-9.]+)", text)
    if m:
        filament_cm3 = float(m.group(1))
    m = re.search(r";\s*filament used \[g\]\s*=\s*([0-9.]+)", text)
    if m:
        filament_g = float(m.group(1))
    m = re.search(r";\s*estimated printing time \(normal mode\)\s*=\s*(.+)", text)
    if m:
        est_time = m.group(1).strip()
        days = int(re.search(r"(\d+)d", est_time).group(1)) if re.search(r"(\d+)d", est_time) else 0
        hrs = int(re.search(r"(\d+)h", est_time).group(1)) if re.search(r"(\d+)h", est_time) else 0
        mins = int(re.search(r"(\d+)m", est_time).group(1)) if re.search(r"(\d+)m", est_time) else 0
        secs = int(re.search(r"(\d+)s", est_time).group(1)) if re.search(r"(\d+)s", est_time) else 0
        est_minutes = round(days * 1440.0 + hrs * 60.0 + mins + secs / 60.0, 1)

    if filament_mm is not None and filament_cm3 is None:
        area_mm2 = math.pi * (1.75 / 2.0) ** 2
        filament_cm3 = (filament_mm * area_mm2) / 1000.0
    if filament_cm3 is not None and filament_g is None:
        filament_g = filament_cm3 * 1.24

    layer_changes = len(re.findall(r"^;LAYER_CHANGE", text, re.MULTILINE))
    support_blocks = len(re.findall(r"^;TYPE:Support", text, re.MULTILINE))

    if est_time is None:
        x = y = z = 0.0
        f = 2400.0
        total_sec = 0.0
        for line in text.splitlines():
            if line.startswith("G1 ") or line.startswith("G0 "):
                nx, ny, nz = x, y, z
                mx = re.search(r"X([-0-9.]+)", line)
                my = re.search(r"Y([-0-9.]+)", line)
                mz = re.search(r"Z([-0-9.]+)", line)
                mf = re.search(r"F([0-9.]+)", line)
                if mf:
                    f = max(float(mf.group(1)), 60.0)
                if mx:
                    nx = float(mx.group(1))
                if my:
                    ny = float(my.group(1))
                if mz:
                    nz = float(mz.group(1))
                dist = math.sqrt((nx - x) ** 2 + (ny - y) ** 2 + (nz - z) ** 2)
                if dist > 0:
                    total_sec += dist / (f / 60.0)
                x, y, z = nx, ny, nz
        total_sec *= 1.15
        est_minutes = round(total_sec / 60.0, 1)
        hrs = int(total_sec // 3600)
        mins = int((total_sec % 3600) // 60)
        est_time = f"~{hrs}h {mins}m" if hrs > 0 else f"~{mins}m"

    return {
        "filament_mm": round(filament_mm, 1) if filament_mm else None,
        "filament_cm3": round(filament_cm3, 2) if filament_cm3 else None,
        "pla_mass_g": round(filament_g, 1) if filament_g else None,
        "layers": layer_changes,
        "support_toolpaths": support_blocks,
        "estimated_print_time": est_time,
        "estimated_minutes": est_minutes,
    }


def main():
    report = {
        "version": "v3",
        "printer": "Prusa i3 MK3S+",
        "bed_mm": list(MK3S_BED),
        "slice_profile": {
            "nozzle_mm": 0.4,
            "layer_height_mm": 0.2,
            "perimeters": 3,
            "infill": "20% gyroid",
            "supports": "none",
        },
        "parts": {},
        "all_passed": True,
    }

    for part in PARTS:
        stl_path = STL_DIR / f"{part}.stl"
        if not stl_path.exists():
            raise FileNotFoundError(f"Missing STL: {stl_path}")

        res_info = subprocess.run(
            [PRUSA_SLICER, "--info", str(stl_path)],
            capture_output=True,
            text=True,
            check=True,
        )
        info = parse_info(res_info.stdout)

        gcode_path = OUT_DIR / f"{part}_mk3s.gcode"
        subprocess.run(
            [
                PRUSA_SLICER,
                "--export-gcode",
                "--bed-shape", "0x0,250x0,250x210,0x210",
                "--center", "125,105",
                "--nozzle-diameter", "0.4",
                "--layer-height", "0.2",
                "--first-layer-height", "0.2",
                "--perimeters", "3",
                "--fill-density", "20%",
                "--fill-pattern", "gyroid",
                "--skirts", "1",
                "--output", str(gcode_path),
                str(stl_path),
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        gstats = estimate_gcode_stats(gcode_path)

        sx = float(info.get("size_x", 0))
        sy = float(info.get("size_y", 0))
        sz = float(info.get("size_z", 0))
        min_z = float(info.get("min_z", -999))
        manifold = str(info.get("manifold", "no")).lower() == "yes"
        fits_bed = (sx <= MK3S_BED[0] - 4.0) and (sy <= MK3S_BED[1] - 4.0) and (sz <= MK3S_BED[2] - 4.0)
        flat_on_bed = abs(min_z) <= 0.05
        no_supports = gstats["support_toolpaths"] == 0
        passed = manifold and fits_bed and flat_on_bed and no_supports

        if not passed:
            report["all_passed"] = False

        report["parts"][part] = {
            "stl_file": str(stl_path),
            "gcode_file": str(gcode_path),
            "size_mm": [round(sx, 2), round(sy, 2), round(sz, 2)],
            "min_z_mm": round(min_z, 3),
            "volume_cm3": round(float(info.get("volume", 0)) / 1000.0, 2),
            "facets": info.get("number_of_facets"),
            "parts_shells": info.get("number_of_parts"),
            "manifold": manifold,
            "fits_mk3s_bed": fits_bed,
            "flat_on_bed": flat_on_bed,
            "no_supports_needed": no_supports,
            **gstats,
            "passed": passed,
        }
        print(
            f"[{'PASS' if passed else 'FAIL'}] {part:25s} "
            f"size={sx:.1f}x{sy:.1f}x{sz:.1f}mm min_z={min_z:.3f} "
            f"manifold={manifold} mass={gstats['pla_mass_g']}g "
            f"layers={gstats['layers']} time={gstats['estimated_print_time']}"
        )

    p = report["parts"]

    def bom_calc(n_segs, n_shelves):
        n_mid = n_segs - 1
        n_right = n_shelves // 2
        n_left = n_shelves - n_right
        counts = {
            "base_center_hub": 1,
            "base_side_junction": 2,
            "base_hollow_arc": 2,
            "tower_segment": n_mid,
            "tower_top": 1,
            "u_shelf_right_lip": n_right,
            "u_shelf_left_lip": n_left,
        }
        mass_g = sum((p[k]["pla_mass_g"] or 0.0) * v for k, v in counts.items())
        mins = sum((p[k]["estimated_minutes"] or 0.0) * v for k, v in counts.items())
        height_mm = round(58.0 + (n_segs * 187.0) * math.cos(math.radians(10.0)) + 14.0 * math.sin(math.radians(10.0)), 1)
        return {
            "segments": n_segs,
            "max_cd_slots": n_segs * 11,
            "example_shelves": n_shelves,
            "height_mm": height_mm,
            "height_ft": round(height_mm / 304.8, 2),
            "counts": counts,
            "total_pla_g": round(mass_g, 0),
            "total_spools_1kg": round(mass_g / 1000.0, 2),
            "total_print_hours": round(mins / 60.0, 1),
        }

    report["configurations"] = {
        "3_2_ft_5seg": bom_calc(5, 45),
        "3_8_ft_6seg_hero": bom_calc(6, 54),
        "4_4_ft_7seg_tall": bom_calc(7, 63),
    }
    report["filament_savings_vs_v1_6seg_pct"] = round(
        100.0 * (4142.0 - report["configurations"]["3_8_ft_6seg_hero"]["total_pla_g"]) / 4142.0, 1
    )

    report_path = OUT_DIR / "prusa_mk3s_report.json"
    report_path.write_text(json.dumps(report, indent=2))
    print("Saved report:", report_path)
    print("6-seg hero total PLA:", report["configurations"]["3_8_ft_6seg_hero"]["total_pla_g"], "g",
          f"({report['filament_savings_vs_v1_6seg_pct']}% savings vs v1)")
    if not report["all_passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
