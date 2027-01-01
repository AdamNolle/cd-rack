#!/usr/bin/env python3
"""
PrusaSlicer 2.9.8 MK3S+ Verification & Production G-Code Generator (v5.1)
Profile: profiles/mk3s_elegoo_pla_black.ini
  - Printer:  Original Prusa i3 MK3S & MK3S+ (0.4 mm nozzle, 250x210x210 mm)
  - Filament: ELEGOO PLA 1.75mm Black 1KG (ASIN: B0BM739JRF, +/-0.02mm, 1.26 g/cm3)

Outputs:
  - Production SD-card G-code plates -> gcode/*.gcode (10 files, tracked in git)
    * 00_calibration.gcode is STRICTLY standalone!
    * 03_base_2arcs_x2.gcode holds 2 arcs per plate (print 2x = 4 arcs)!
  - Full verification metrics & BOM -> slicer_verification/prusa_mk3s_report.json
"""
import json
import math
import re
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import trimesh

PRUSA_SLICER = os.environ.get("PRUSA_SLICER") or shutil.which("prusa-slicer-console") or (
    r"C:\Program Files\Prusa3D\PrusaSlicer\prusa-slicer-console.exe"
    if os.name == "nt" else shutil.which("prusa-slicer") or "/Applications/PrusaSlicer.app/Contents/MacOS/PrusaSlicer"
)
ROOT = Path(__file__).resolve().parents[1]
STL_DIR = ROOT / "stl"
PROFILE_PATH = ROOT / "profiles" / "mk3s_elegoo_pla_black.ini"
GCODE_DIR = ROOT / "gcode"
VERIFY_DIR = ROOT / "slicer_verification"
GCODE_DIR.mkdir(parents=True, exist_ok=True)
VERIFY_DIR.mkdir(parents=True, exist_ok=True)

MK3S_BED = (250.0, 210.0, 210.0)
TILT_DEG = 6.0
SEG_LEN = 184.0
TOP_EXTRA = 4.0
SEAT_Z = 60.0
TOWER_HALF_D = 14.0

PARTS = [
    "base_center_hub",
    "base_side_junction",
    "base_hollow_arc",
    "tower_segment",
    "tower_top",
    "u_shelf_left_lip",
    "u_shelf_right_lip",
    "u_shelf_dvd_left_lip",
    "u_shelf_dvd_right_lip",
    "tolerance_tension_coupon",
]


def parse_info(text: str) -> dict:
    info = {}
    for line in text.splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            k, v = k.strip(), v.strip()
            try:
                info[k] = float(v) if ("." in v or "e" in v.lower()) else int(v)
            except ValueError:
                info[k] = v
    return info


def parse_gcode_stats_and_validate(gcode_path: Path, check_bounds: bool = True) -> dict:
    text = gcode_path.read_text(errors="replace")
    size_mb = gcode_path.stat().st_size / (1024.0 * 1024.0)

    def grab_float(pattern):
        m = re.search(pattern, text)
        return float(m.group(1)) if m else None

    filament_mm = grab_float(r";\s*filament used \[mm\]\s*=\s*([0-9.]+)")
    filament_cm3 = grab_float(r";\s*filament used \[cm3\]\s*=\s*([0-9.]+)")
    filament_g = grab_float(r";\s*filament used \[g\]\s*=\s*([0-9.]+)")
    m_time = re.search(r";\s*estimated printing time \(normal mode\)\s*=\s*(.+)", text)
    est_time = m_time.group(1).strip() if m_time else None
    est_minutes = None
    if est_time:
        days = int(re.search(r"(\d+)d", est_time).group(1)) if re.search(r"(\d+)d", est_time) else 0
        hrs = int(re.search(r"(\d+)h", est_time).group(1)) if re.search(r"(\d+)h", est_time) else 0
        mins = int(re.search(r"(\d+)m", est_time).group(1)) if re.search(r"(\d+)m", est_time) else 0
        secs = int(re.search(r"(\d+)s", est_time).group(1)) if re.search(r"(\d+)s", est_time) else 0
        est_minutes = round(days * 1440.0 + hrs * 60.0 + mins + secs / 60.0, 1)

    if filament_mm is not None and filament_cm3 is None:
        filament_cm3 = (filament_mm * math.pi * (1.75 / 2.0) ** 2) / 1000.0
    if filament_cm3 is not None and filament_g is None:
        filament_g = filament_cm3 * 1.26

    layer_changes = len(re.findall(r"^;LAYER_CHANGE", text, re.MULTILINE))
    support_blocks = len(re.findall(r"^;TYPE:Support", text, re.MULTILINE))

    required_tokens = [
        'M862.3 P "MK3S"',
        "M104 S215",
        "M140 S65",
        "M140 S60",
        "M104 S208",
        "G80",
        "M900 K0.05",
    ]
    missing_tokens = [tok for tok in required_tokens if tok not in text]

    min_x, max_x = float("inf"), float("-inf")
    min_y, max_y = float("inf"), float("-inf")
    max_z = 0.0
    in_body = False
    cur_z = 0.0
    if check_bounds:
        re_xyz = re.compile(r"\b([XYZ])([-0-9.]+)")
        re_e = re.compile(r"\bE([-0-9.]+)")
        for line in text.splitlines():
            if not in_body:
                if line.startswith(";LAYER_CHANGE"):
                    in_body = True
                continue
            if line.startswith(";END gcode") or line.startswith("M104 S0"):
                break
            if line.startswith("G1 "):
                coords = {k: float(v) for k, v in re_xyz.findall(line)}
                if "Z" in coords:
                    cur_z = coords["Z"]
                me = re_e.search(line)
                if me and float(me.group(1)) > 0.0:
                    if "X" in coords:
                        min_x = min(min_x, coords["X"])
                        max_x = max(max_x, coords["X"])
                    if "Y" in coords:
                        min_y = min(min_y, coords["Y"])
                        max_y = max(max_y, coords["Y"])
                    max_z = max(max_z, cur_z)

    in_bounds = (
        (min_x >= 0.0 and max_x <= MK3S_BED[0])
        and (min_y >= 0.0 and max_y <= MK3S_BED[1])
        and (0.0 <= max_z <= MK3S_BED[2])
    )
    under_25mb = size_mb < 25.0
    valid = (
        len(missing_tokens) == 0
        and support_blocks == 0
        and in_bounds
        and under_25mb
        and filament_g is not None
    )

    return {
        "file_size_mb": round(size_mb, 2),
        "filament_mm": round(filament_mm, 1) if filament_mm else None,
        "filament_cm3": round(filament_cm3, 2) if filament_cm3 else None,
        "pla_mass_g": round(filament_g, 1) if filament_g else None,
        "layers": layer_changes,
        "support_toolpaths": support_blocks,
        "estimated_print_time": est_time,
        "estimated_minutes": est_minutes,
        "extrusion_bounds_mm": {
            "x": [round(min_x, 2), round(max_x, 2)],
            "y": [round(min_y, 2), round(max_y, 2)],
            "max_z": round(max_z, 2),
        },
        "in_bed_bounds": in_bounds,
        "under_25mb": under_25mb,
        "missing_tokens": missing_tokens,
        "valid": valid,
    }


def make_combined_plate_stl(items, out_path: Path, bed_center=(125.0, 105.0)) -> list:
    meshes = []
    for stl_path, tx, ty, rot_deg in items:
        m = trimesh.load_mesh(str(stl_path), force="mesh")
        if abs(rot_deg) > 1e-6:
            R = trimesh.transformations.rotation_matrix(math.radians(rot_deg), [0, 0, 1])
            m.apply_transform(R)
        b = m.bounds
        m.apply_translation([tx - b[0][0], ty - b[0][1], -b[0][2]])
        meshes.append(m)

    combined = trimesh.util.concatenate(meshes)
    b = combined.bounds
    cx = 0.5 * (b[0][0] + b[1][0])
    cy = 0.5 * (b[0][1] + b[1][1])
    combined.apply_translation([bed_center[0] - cx, bed_center[1] - cy, -b[0][2]])
    combined.export(str(out_path))
    size = combined.bounds[1] - combined.bounds[0]
    return [round(float(x), 2) for x in size]


def slice_stl(stl_path: Path, gcode_path: Path, extra_args=None):
    cmd = [
        PRUSA_SLICER,
        "--load", str(PROFILE_PATH),
        "--center", "125,105",
        "--export-gcode",
        "--output", str(gcode_path),
    ]
    if extra_args:
        cmd.extend(extra_args)
    cmd.append(str(stl_path))
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(
            f"PrusaSlicer failed on {stl_path.name} -> {gcode_path.name}\n"
            f"STDOUT:\n{res.stdout}\nSTDERR:\n{res.stderr}"
        )


def main():
    for old in VERIFY_DIR.glob("*.gcode"):
        old.unlink()

    report = {
        "version": "v5.1",
        "printer": "Original Prusa i3 MK3S & MK3S+",
        "filament": {
            "name": "ELEGOO PLA 1.75mm Black 1KG",
            "asin": "B0BM739JRF",
            "url": "https://www.amazon.com/dp/B0BM739JRF",
            "diameter_mm": 1.75,
            "tolerance_mm": 0.02,
            "density_g_cm3": 1.26,
            "nozzle_temp_c": [215, 208],
            "bed_temp_c": [65, 60],
        },
        "profile_file": "profiles/mk3s_elegoo_pla_black.ini",
        "bed_mm": list(MK3S_BED),
        "slice_profile": {
            "nozzle_mm": 0.4,
            "layer_height_mm": 0.2,
            "perimeters": "3 (4 on base_center_hub)",
            "infill": "20% cubic",
            "anti_warp_brim": "3.0-5.0 mm outer_only (0.15 mm gap) on base & tower plates",
            "external_perimeters_first": True,
            "elefant_foot_compensation_mm": 0.2,
            "seam_position": "rear",
            "supports": "none",
        },
        "parts": {},
        "gcode_plates": {},
        "all_passed": True,
    }

    part_infos = {}
    for part in PARTS:
        stl_path = STL_DIR / f"{part}.stl"
        res_info = subprocess.run(
            [PRUSA_SLICER, "--info", str(stl_path)],
            capture_output=True, text=True, check=True,
        )
        part_infos[part] = parse_info(res_info.stdout)

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)

        # Combined plate: ALL 2 seamless front/back base_hollow_arc pieces on ONE plate!
        arc_stl = STL_DIR / "base_hollow_arc.stl"
        m_arc = trimesh.load_mesh(str(arc_stl), force="mesh")
        arc_sy = float(m_arc.bounds[1][1] - m_arc.bounds[0][1])
        arc_plate_stl = tmp / "plate_base_hollow_arc_x2.stl"
        arc_plate_size = make_combined_plate_stl(
            [
                (arc_stl, 0.0, 0.0, 0.0),
                (arc_stl, 0.0, arc_sy + 10.0, 0.0),
            ],
            arc_plate_stl,
        )

        plate_defs = [
            {
                "id": "00_calibration_tool_print_first",
                "filename": "00_calibration.gcode",
                "stl": STL_DIR / "tolerance_tension_coupon.stl",
                "contents": "1x standalone 2-in-1 calibration coupon (34 mm progressive shelf tenon + 400 mm base dovetail)",
                "qty_6seg": 1,
                "optional": True,
                "extra_args": [],
                "part_key": "tolerance_tension_coupon",
                "brim_width_mm": 0.0,
            },
            {
                "id": "01_base_center_hub_x1",
                "filename": "01_base_hub_x1.gcode",
                "stl": STL_DIR / "base_center_hub.stl",
                "contents": "1x base_center_hub (original 400 mm 7-piece base, 4 perimeters)",
                "qty_6seg": 1,
                "optional": False,
                "extra_args": ["--perimeters", "4", "--brim-width", "5", "--brim-type", "outer_only", "--brim-separation", "0.15", "--skirts", "0"],
                "part_key": "base_center_hub",
                "brim_width_mm": 5.0,
            },
            {
                "id": "02_base_side_junction_x1",
                "filename": "02_base_side_x2.gcode",
                "stl": STL_DIR / "base_side_junction.stl",
                "contents": "1x base_side_junction (original 400 mm base; print 2x)",
                "qty_6seg": 2,
                "optional": False,
                "extra_args": ["--brim-width", "4.0", "--brim-type", "outer_only", "--brim-separation", "0.15", "--skirts", "0"],
                "part_key": "base_side_junction",
                "brim_width_mm": 4.0,
            },
            {
                "id": "03_base_hollow_arc_x2",
                "filename": "03_base_2arcs_x2.gcode",
                "stl": arc_plate_stl,
                "contents": "2x base_hollow_arc per plate (original 400 mm base; print 2x = 4 arcs)",
                "qty_6seg": 2,
                "optional": False,
                "extra_args": ["--brim-width", "4.0", "--brim-type", "outer_only", "--brim-separation", "0.15", "--skirts", "0"],
                "part_key": None,
                "plate_size_override": arc_plate_size,
                "brim_width_mm": 4.0,
            },
            {
                "id": "04_tower_segment_x1",
                "filename": "04_tower_seg_x5.gcode",
                "stl": STL_DIR / "tower_segment.stl",
                "contents": "1x tower_segment (104x28 mm, 8 airy 23 mm slots; print 5x for 6-seg build)",
                "qty_6seg": 5,
                "optional": False,
                "extra_args": ["--brim-width", "4.0", "--brim-type", "outer_only", "--brim-separation", "0.15", "--skirts", "0"],
                "part_key": "tower_segment",
                "brim_width_mm": 4.0,
            },
            {
                "id": "05_tower_top_x1",
                "filename": "05_tower_top_x1.gcode",
                "stl": STL_DIR / "tower_top.stl",
                "contents": "1x tower_top (104x28 mm, 8 airy 23 mm slots + 4 mm crown header)",
                "qty_6seg": 1,
                "optional": False,
                "extra_args": ["--brim-width", "3.0", "--brim-type", "outer_only", "--brim-separation", "0.15", "--skirts", "0"],
                "part_key": "tower_top",
                "brim_width_mm": 3.0,
            },
            {
                "id": "06_u_shelf_cd_left_lip_x1",
                "filename": "06_cd_shelf_L.gcode",
                "stl": STL_DIR / "u_shelf_left_lip.stl",
                "contents": "1x spine-centered CD U-shelf (left lip at -62.8 mm, open right side)",
                "qty_6seg": 16,
                "optional": False,
                "extra_args": [],
                "part_key": "u_shelf_left_lip",
                "brim_width_mm": 0.0,
            },
            {
                "id": "07_u_shelf_cd_right_lip_x1",
                "filename": "07_cd_shelf_R.gcode",
                "stl": STL_DIR / "u_shelf_right_lip.stl",
                "contents": "1x spine-centered CD U-shelf (right lip at +62.8 mm, open left side)",
                "qty_6seg": 16,
                "optional": False,
                "extra_args": [],
                "part_key": "u_shelf_right_lip",
                "brim_width_mm": 0.0,
            },
            {
                "id": "08_u_shelf_dvd_left_lip_x1",
                "filename": "08_dvd_shelf_L.gcode",
                "stl": STL_DIR / "u_shelf_dvd_left_lip.stl",
                "contents": "1x spine-centered DVD/Blu-ray U-shelf (left lip at -95.3 mm, open right side)",
                "qty_6seg": 6,
                "optional": False,
                "extra_args": [],
                "part_key": "u_shelf_dvd_left_lip",
                "brim_width_mm": 0.0,
            },
            {
                "id": "09_u_shelf_dvd_right_lip_x1",
                "filename": "09_dvd_shelf_R.gcode",
                "stl": STL_DIR / "u_shelf_dvd_right_lip.stl",
                "contents": "1x spine-centered DVD/Blu-ray U-shelf (right lip at +95.3 mm, open left side)",
                "qty_6seg": 6,
                "optional": False,
                "extra_args": [],
                "part_key": "u_shelf_dvd_right_lip",
                "brim_width_mm": 0.0,
            },
        ]

        expected_names = {pd["filename"] for pd in plate_defs}
        for existing in GCODE_DIR.glob("*.gcode"):
            if existing.name not in expected_names:
                existing.unlink()

        for pd in plate_defs:
            out_gcode = GCODE_DIR / pd["filename"]
            slice_stl(pd["stl"], out_gcode, extra_args=pd["extra_args"])
            stats = parse_gcode_stats_and_validate(out_gcode, check_bounds=True)
            if not stats["valid"]:
                report["all_passed"] = False
            report["gcode_plates"][pd["id"]] = {
                "file": f"gcode/{pd['filename']}",
                "contents": pd["contents"],
                "qty_for_6seg_mixed_build": pd["qty_6seg"],
                "optional_or_extra": pd["optional"],
                "perimeters": 4 if "--perimeters" in pd["extra_args"] else 3,
                "brim_width_mm": pd.get("brim_width_mm", 0.0),
                "plate_size_mm": pd.get("plate_size_override"),
                **stats,
            }
            print(
                f"[{'PASS' if stats['valid'] else 'FAIL'}] {pd['filename']:58s} "
                f"{stats['pla_mass_g']:6.1f}g  {stats['file_size_mb']:5.2f}MB  "
                f"sup={stats['support_toolpaths']}  "
                f"X={stats['extrusion_bounds_mm']['x']} Y={stats['extrusion_bounds_mm']['y']} "
                f"time={stats['estimated_print_time']}"
            )
            if pd["part_key"] is not None:
                info = part_infos[pd["part_key"]]
                sx, sy, sz = float(info.get("size_x", 0)), float(info.get("size_y", 0)), float(info.get("size_z", 0))
                min_z = float(info.get("min_z", -999))
                manifold = str(info.get("manifold", "no")).lower() == "yes"
                fits_bed = (sx <= MK3S_BED[0] - 4.0) and (sy <= MK3S_BED[1] - 4.0) and (sz <= MK3S_BED[2] - 4.0)
                flat_on_bed = abs(min_z) <= 0.05
                passed = manifold and fits_bed and flat_on_bed and stats["valid"]
                if not passed:
                    report["all_passed"] = False
                report["parts"][pd["part_key"]] = {
                    "stl_file": f"stl/{pd['part_key']}.stl",
                    "gcode_file": f"gcode/{pd['filename']}",
                    "size_mm": [round(sx, 2), round(sy, 2), round(sz, 2)],
                    "min_z_mm": round(min_z, 3),
                    "volume_cm3": round(float(info.get("volume", 0)) / 1000.0, 2),
                    "facets": info.get("number_of_facets"),
                    "parts_shells": info.get("number_of_parts"),
                    "manifold": manifold,
                    "fits_mk3s_bed": fits_bed,
                    "flat_on_bed": flat_on_bed,
                    "no_supports_needed": stats["support_toolpaths"] == 0,
                    "perimeters": 4 if "--perimeters" in pd["extra_args"] else 3,
                    "filament_mm": stats["filament_mm"],
                    "filament_cm3": stats["filament_cm3"],
                    "pla_mass_g": stats["pla_mass_g"],
                    "layers": stats["layers"],
                    "support_toolpaths": stats["support_toolpaths"],
                    "estimated_print_time": stats["estimated_print_time"],
                    "estimated_minutes": stats["estimated_minutes"],
                    "passed": passed,
                }

        # Single arc BOM check
        tmp_arc_gc = tmp / "single_base_hollow_arc.gcode"
        slice_stl(
            arc_stl,
            tmp_arc_gc,
            extra_args=["--brim-width", "3.0", "--brim-type", "outer_only", "--brim-separation", "0.15", "--skirts", "0"],
        )
        arc_stats = parse_gcode_stats_and_validate(tmp_arc_gc, check_bounds=True)
        info_a = part_infos["base_hollow_arc"]
        sx, sy, sz = float(info_a.get("size_x", 0)), float(info_a.get("size_y", 0)), float(info_a.get("size_z", 0))
        min_z = float(info_a.get("min_z", -999))
        manifold = str(info_a.get("manifold", "no")).lower() == "yes"
        fits_bed = (sx <= MK3S_BED[0] - 4.0) and (sy <= MK3S_BED[1] - 4.0) and (sz <= MK3S_BED[2] - 4.0)
        flat_on_bed = abs(min_z) <= 0.05
        report["parts"]["base_hollow_arc"] = {
            "stl_file": "stl/base_hollow_arc.stl",
            "gcode_file": "gcode/03_base_2arcs_x2.gcode",
            "size_mm": [round(sx, 2), round(sy, 2), round(sz, 2)],
            "min_z_mm": round(min_z, 3),
            "volume_cm3": round(float(info_a.get("volume", 0)) / 1000.0, 2),
            "facets": info_a.get("number_of_facets"),
            "parts_shells": info_a.get("number_of_parts"),
            "manifold": manifold,
            "fits_mk3s_bed": fits_bed,
            "flat_on_bed": flat_on_bed,
            "no_supports_needed": arc_stats["support_toolpaths"] == 0,
            "perimeters": 3,
            "filament_mm": arc_stats["filament_mm"],
            "filament_cm3": arc_stats["filament_cm3"],
            "pla_mass_g": arc_stats["pla_mass_g"],
            "layers": arc_stats["layers"],
            "support_toolpaths": arc_stats["support_toolpaths"],
            "estimated_print_time": arc_stats["estimated_print_time"],
            "estimated_minutes": arc_stats["estimated_minutes"],
            "passed": manifold and fits_bed and flat_on_bed and arc_stats["valid"],
        }

    p = report["parts"]

    def bom_calc(n_segs, n_cd_shelves, n_dvd_shelves):
        n_mid = n_segs - 1
        counts = {
            "base_center_hub": 1,
            "base_side_junction": 2,
            "base_hollow_arc": 4,
            "tower_segment": n_mid,
            "tower_top": 1,
            "u_shelf_left_lip": n_cd_shelves - (n_cd_shelves // 2),
            "u_shelf_right_lip": n_cd_shelves // 2,
            "u_shelf_dvd_left_lip": n_dvd_shelves - (n_dvd_shelves // 2),
            "u_shelf_dvd_right_lip": n_dvd_shelves // 2,
        }
        mass_g = sum((p[k]["pla_mass_g"] or 0.0) * v for k, v in counts.items())
        mins = sum((p[k]["estimated_minutes"] or 0.0) * v for k, v in counts.items())
        height_mm = round(
            SEAT_Z + (n_segs * SEG_LEN + TOP_EXTRA) * math.cos(math.radians(TILT_DEG))
            + TOWER_HALF_D * math.sin(math.radians(TILT_DEG)),
            1,
        )
        return {
            "segments": n_segs,
            "max_universal_slots": n_segs * 8,
            "cd_shelves": n_cd_shelves,
            "dvd_bluray_shelves": n_dvd_shelves,
            "height_mm": height_mm,
            "height_ft": round(height_mm / 304.8, 2),
            "counts": counts,
            "total_pla_g": round(mass_g, 0),
            "total_spools_1kg": round(mass_g / 1000.0, 2),
            "total_print_hours": round(mins / 60.0, 1),
        }

    report["configurations"] = {
        "3_19_ft_5seg_mixed": bom_calc(5, 24, 12),
        "3_79_ft_6seg_mixed_default": bom_calc(6, 32, 12),
        "3_79_ft_6seg_all_cd": bom_calc(6, 44, 0),
        "3_79_ft_6seg_all_dvd_bluray": bom_calc(6, 0, 44),
        "4_39_ft_7seg_mixed": bom_calc(7, 36, 16),
    }
    report["filament_savings_vs_v1_6seg_pct"] = round(
        100.0 * (4142.0 - report["configurations"]["3_79_ft_6seg_mixed_default"]["total_pla_g"]) / 4142.0, 1
    )

    total_gc_mb = round(sum(v["file_size_mb"] for v in report["gcode_plates"].values()), 2)
    report["gcode_total_size_mb"] = total_gc_mb

    report_path = VERIFY_DIR / "prusa_mk3s_report.json"
    report_path.write_text(json.dumps(report, indent=2))
    print(f"\nSaved report: {report_path}")
    print(f"Total G-code size: {total_gc_mb:.2f} MB across {len(report['gcode_plates'])} files")
    cfg = report["configurations"]["3_79_ft_6seg_mixed_default"]
    print(
        f"6-seg mixed default (3.79 ft, 32 CD + 12 DVD/BD): {cfg['total_pla_g']:.0f} g ELEGOO PLA Black "
        f"({cfg['total_spools_1kg']} spools, {cfg['total_print_hours']} h, "
        f"{report['filament_savings_vs_v1_6seg_pct']}% savings vs v1)"
    )
    if not report["all_passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
