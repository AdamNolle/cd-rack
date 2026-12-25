#!/usr/bin/env python3
"""
PrusaSlicer 2.9.8 MK3S+ Verification & Production G-Code Generator (v4.0)
Profile: profiles/mk3s_elegoo_pla_black.ini
  - Printer:  Original Prusa i3 MK3S & MK3S+ (0.4 mm nozzle, 250x210x210 mm)
  - Filament: ELEGOO PLA 1.75mm Black 1KG (ASIN: B0BM739JRF, +/-0.02mm, 1.26 g/cm3)

Outputs:
  - Production SD-card G-code plates -> gcode/*.gcode (9 files, tracked in git!)
    * 00_calibration_tool_print_first_MK3S_ELEGOO_PLA.gcode is STRICTLY standalone!
  - Full verification metrics & BOM -> slicer_verification/prusa_mk3s_report.json
  - Deletes any stale *.gcode files inside slicer_verification/

Run via:
  uv run --with trimesh python3 scripts/verify_prusa_slicing.py
"""
import json
import math
import re
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import trimesh

PRUSA_SLICER = "/Applications/PrusaSlicer.app/Contents/MacOS/PrusaSlicer"
ROOT = Path("/Users/adamnolle/Desktop/Code/cd-rack")
STL_DIR = ROOT / "stl"
PROFILE_PATH = ROOT / "profiles" / "mk3s_elegoo_pla_black.ini"
GCODE_DIR = ROOT / "gcode"
VERIFY_DIR = ROOT / "slicer_verification"
GCODE_DIR.mkdir(parents=True, exist_ok=True)
VERIFY_DIR.mkdir(parents=True, exist_ok=True)

MK3S_BED = (250.0, 210.0, 210.0)
TILT_DEG = 6.0

PARTS = [
    "base_center_hub",
    "base_side_junction",
    "base_hollow_arc",
    "tower_segment",
    "tower_top",
    "u_shelf_right_lip",
    "u_shelf_left_lip",
    "u_shelf_dvd_right_lip",
    "u_shelf_dvd_left_lip",
    "tolerance_tension_coupon",
]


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

    # Header checks (ELEGOO PLA Black + Official MK3S+)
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

    # Extrusion bounds check (ignore start_gcode purge line before first ;LAYER_CHANGE)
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


def make_combined_plate_stl(items, out_path: Path, bed_center=(125.0, 105.0)) -> tuple:
    """
    Combine multiple positioned STLs into a single plate STL centered on the MK3S+ bed.
    `items`: list of (stl_path, rot_z_deg, offset_xy_after_placement) or explicit transform mode.
    Returns (plate_size_xyz, min_gap_info).
    """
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
    if not PROFILE_PATH.exists():
        raise FileNotFoundError(f"Missing profile: {PROFILE_PATH}")

    # Clean stale *.gcode inside slicer_verification/
    for old in VERIFY_DIR.glob("*.gcode"):
        old.unlink()
        print("Removed stale verification gcode:", old.name)

    report = {
        "version": "v4.0",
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
            "anti_warp_brim": "3.5-5.0 mm outer_only (0.15 mm gap) on base & tower plates",
            "external_perimeters_first": True,
            "elefant_foot_compensation_mm": 0.2,
            "seam_position": "rear",
            "supports": "none",
        },
        "parts": {},
        "gcode_plates": {},
        "all_passed": True,
    }

    # 1. Inspect & verify every single STL individually
    part_infos = {}
    for part in PARTS:
        stl_path = STL_DIR / f"{part}.stl"
        res_info = subprocess.run(
            [PRUSA_SLICER, "--info", str(stl_path)],
            capture_output=True, text=True, check=True,
        )
        part_infos[part] = parse_info(res_info.stdout)

    # 2. Build production SD-card G-code plates inside gcode/
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)

        # Combined plate A: 2x base_hollow_arc (stacked cleanly in Y with 12 mm gap -> ~210 x 123 mm)
        arc_stl = STL_DIR / "base_hollow_arc.stl"
        m_arc = trimesh.load_mesh(str(arc_stl), force="mesh")
        arc_sy = float(m_arc.bounds[1][1] - m_arc.bounds[0][1])
        arc_plate_stl = tmp / "plate_base_hollow_arc_x2.stl"
        arc_plate_size = make_combined_plate_stl(
            [
                (arc_stl, 0.0, 0.0, 0.0),
                (arc_stl, 0.0, arc_sy + 12.0, 0.0),
            ],
            arc_plate_stl,
        )

        # Combined plate B: 1x u_shelf_left_lip + 1x u_shelf_right_lip (side by side, 8 mm gap -> ~210 x 142 mm)
        sh_l_stl = STL_DIR / "u_shelf_left_lip.stl"
        sh_r_stl = STL_DIR / "u_shelf_right_lip.stl"
        m_sh = trimesh.load_mesh(str(sh_l_stl), force="mesh")
        sh_sx = float(m_sh.bounds[1][0] - m_sh.bounds[0][0])
        shelf_pair_stl = tmp / "plate_u_shelves_1L_1R.stl"
        shelf_pair_size = make_combined_plate_stl(
            [
                (sh_l_stl, 0.0, 0.0, 0.0),
                (sh_r_stl, sh_sx + 8.0, 0.0, 0.0),
            ],
            shelf_pair_stl,
        )

        # Combined plate C: 1x u_shelf_dvd_left_lip + 1x u_shelf_dvd_right_lip (6 mm gap -> 244 x 159 mm)
        dvd_l_stl = STL_DIR / "u_shelf_dvd_left_lip.stl"
        dvd_r_stl = STL_DIR / "u_shelf_dvd_right_lip.stl"
        m_dvd = trimesh.load_mesh(str(dvd_l_stl), force="mesh")
        dvd_sx = float(m_dvd.bounds[1][0] - m_dvd.bounds[0][0])
        dvd_pair_stl = tmp / "plate_u_shelves_dvd_1L_1R.stl"
        dvd_pair_size = make_combined_plate_stl(
            [
                (dvd_l_stl, 0.0, 0.0, 0.0),
                (dvd_r_stl, dvd_sx + 6.0, 0.0, 0.0),
            ],
            dvd_pair_stl,
        )

        plate_defs = [
            {
                "id": "00_calibration_tool_print_first",
                "filename": "00_calibration_tool_print_first_MK3S_ELEGOO_PLA.gcode",
                "stl": STL_DIR / "tolerance_tension_coupon.stl",
                "contents": "1x standalone 2-in-1 calibration coupon (shelf hole/tenon + base dovetail)",
                "qty_6seg": 1,
                "optional": True,
                "extra_args": [],
                "part_key": "tolerance_tension_coupon",
            },
            {
                "id": "01_base_center_hub_x1",
                "filename": "01_base_center_hub_x1_MK3S_ELEGOO_PLA.gcode",
                "stl": STL_DIR / "base_center_hub.stl",
                "contents": "1x base_center_hub (4 perimeters for plinth rigidity & ballast)",
                "qty_6seg": 1,
                "optional": False,
                "extra_args": ["--perimeters", "4", "--brim-width", "4", "--brim-type", "outer_only", "--brim-separation", "0.15", "--skirts", "0"],
                "part_key": "base_center_hub",
                "brim_width_mm": 4.0,
            },
            {
                "id": "02_base_side_junction_x1",
                "filename": "02_base_side_junction_x1_print2_MK3S_ELEGOO_PLA.gcode",
                "stl": STL_DIR / "base_side_junction.stl",
                "contents": "1x base_side_junction (print 2x)",
                "qty_6seg": 2,
                "optional": False,
                "extra_args": ["--brim-width", "5", "--brim-type", "outer_only", "--brim-separation", "0.15", "--skirts", "0"],
                "part_key": "base_side_junction",
                "brim_width_mm": 5.0,
            },
            {
                "id": "03_base_hollow_arc_x2",
                "filename": "03_base_hollow_arc_x2_print2_MK3S_ELEGOO_PLA.gcode",
                "stl": arc_plate_stl,
                "contents": "2x base_hollow_arc per plate (print 2 plates = 4 arcs)",
                "qty_6seg": 2,
                "optional": False,
                "extra_args": ["--brim-width", "5", "--brim-type", "outer_only", "--brim-separation", "0.15", "--skirts", "0"],
                "part_key": None,
                "plate_size_override": arc_plate_size,
                "brim_width_mm": 5.0,
            },
            {
                "id": "04_tower_segment_x1",
                "filename": "04_tower_segment_x1_print5_MK3S_ELEGOO_PLA.gcode",
                "stl": STL_DIR / "tower_segment.stl",
                "contents": "1x tower_segment (print 5x for 6-seg build)",
                "qty_6seg": 5,
                "optional": False,
                "extra_args": ["--brim-width", "3.5", "--brim-type", "outer_only", "--brim-separation", "0.15", "--skirts", "0"],
                "part_key": "tower_segment",
                "brim_width_mm": 3.5,
            },
            {
                "id": "05_tower_top_x1",
                "filename": "05_tower_top_x1_MK3S_ELEGOO_PLA.gcode",
                "stl": STL_DIR / "tower_top.stl",
                "contents": "1x tower_top",
                "qty_6seg": 1,
                "optional": False,
                "extra_args": ["--brim-width", "3.5", "--brim-type", "outer_only", "--brim-separation", "0.15", "--skirts", "0"],
                "part_key": "tower_top",
                "brim_width_mm": 3.5,
            },
            {
                "id": "06_u_shelf_left_lip_x1",
                "filename": "06_u_shelf_left_lip_x1_MK3S_ELEGOO_PLA.gcode",
                "stl": STL_DIR / "u_shelf_left_lip.stl",
                "contents": "1x standalone u_shelf_left_lip (for custom spacing)",
                "qty_6seg": 0,
                "optional": True,
                "extra_args": [],
                "part_key": "u_shelf_left_lip",
            },
            {
                "id": "07_u_shelf_right_lip_x1",
                "filename": "07_u_shelf_right_lip_x1_MK3S_ELEGOO_PLA.gcode",
                "stl": STL_DIR / "u_shelf_right_lip.stl",
                "contents": "1x standalone u_shelf_right_lip (for custom spacing)",
                "qty_6seg": 0,
                "optional": True,
                "extra_args": [],
                "part_key": "u_shelf_right_lip",
            },
            {
                "id": "08_u_shelves_pair_1L_1R",
                "filename": "08_u_shelves_pair_1L_1R_MK3S_ELEGOO_PLA.gcode",
                "stl": shelf_pair_stl,
                "contents": "1x left-lip + 1x right-lip U-shelf (print 27 plates = 54 shelves)",
                "qty_6seg": 27,
                "optional": False,
                "extra_args": [],
                "part_key": None,
                "plate_size_override": shelf_pair_size,
            },
            {
                "id": "09_u_shelf_dvd_left_lip_x1",
                "filename": "09_u_shelf_dvd_left_lip_x1_MK3S_ELEGOO_PLA.gcode",
                "stl": STL_DIR / "u_shelf_dvd_left_lip.stl",
                "contents": "1x standalone DVD/Blu-ray left-lip U-shelf (2-pitch spacing)",
                "qty_6seg": 0,
                "optional": True,
                "extra_args": [],
                "part_key": "u_shelf_dvd_left_lip",
            },
            {
                "id": "10_u_shelf_dvd_right_lip_x1",
                "filename": "10_u_shelf_dvd_right_lip_x1_MK3S_ELEGOO_PLA.gcode",
                "stl": STL_DIR / "u_shelf_dvd_right_lip.stl",
                "contents": "1x standalone DVD/Blu-ray right-lip U-shelf (2-pitch spacing)",
                "qty_6seg": 0,
                "optional": True,
                "extra_args": [],
                "part_key": "u_shelf_dvd_right_lip",
            },
            {
                "id": "11_u_shelves_dvd_pair_1L_1R",
                "filename": "11_u_shelves_dvd_pair_1L_1R_MK3S_ELEGOO_PLA.gcode",
                "stl": dvd_pair_stl,
                "contents": "1x left-lip + 1x right-lip DVD/Blu-ray U-shelf pair (optional add-on)",
                "qty_6seg": 0,
                "optional": True,
                "extra_args": ["--skirts", "0"],
                "part_key": None,
                "plate_size_override": dvd_pair_size,
            },
        ]

        # Clear any old .gcode in gcode/ not matching our 9 targets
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
                "qty_for_6seg_build": pd["qty_6seg"],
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

        # Slice single base_hollow_arc in memory/temp solely for exact per-part BOM mass/time
        tmp_arc_gc = tmp / "single_base_hollow_arc.gcode"
        slice_stl(
            arc_stl,
            tmp_arc_gc,
            extra_args=["--brim-width", "5", "--brim-type", "outer_only", "--brim-separation", "0.15", "--skirts", "0"],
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
            "gcode_file": "gcode/03_base_hollow_arc_x2_print2_MK3S_ELEGOO_PLA.gcode",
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

    def bom_calc(n_segs, n_shelves):
        n_mid = n_segs - 1
        n_right = n_shelves // 2
        n_left = n_shelves - n_right
        counts = {
            "base_center_hub": 1,
            "base_side_junction": 2,
            "base_hollow_arc": 4,
            "tower_segment": n_mid,
            "tower_top": 1,
            "u_shelf_right_lip": n_right,
            "u_shelf_left_lip": n_left,
        }
        mass_g = sum((p[k]["pla_mass_g"] or 0.0) * v for k, v in counts.items())
        mins = sum((p[k]["estimated_minutes"] or 0.0) * v for k, v in counts.items())
        height_mm = round(
            60.0 + (n_segs * 187.0) * math.cos(math.radians(TILT_DEG)) + 14.0 * math.sin(math.radians(TILT_DEG)),
            1,
        )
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
        "3_25_ft_5seg": bom_calc(5, 45),
        "3_86_ft_6seg_hero": bom_calc(6, 54),
        "4_47_ft_7seg_tall": bom_calc(7, 63),
    }
    report["dvd_bluray_addon"] = {
        "fits_existing_tower": True,
        "recommended_pitch": "2 pitches (34.0 mm center-to-center, 29.4 mm clear height)",
        "left_lip_mass_g": p["u_shelf_dvd_left_lip"]["pla_mass_g"],
        "left_lip_time": p["u_shelf_dvd_left_lip"]["estimated_print_time"],
        "right_lip_mass_g": p["u_shelf_dvd_right_lip"]["pla_mass_g"],
        "right_lip_time": p["u_shelf_dvd_right_lip"]["estimated_print_time"],
        "pair_plate_mass_g": report["gcode_plates"]["11_u_shelves_dvd_pair_1L_1R"]["pla_mass_g"],
        "pair_plate_time": report["gcode_plates"]["11_u_shelves_dvd_pair_1L_1R"]["estimated_print_time"],
        "pair_plate_size_mm": report["gcode_plates"]["11_u_shelves_dvd_pair_1L_1R"]["plate_size_mm"],
        "all_33_shelves_6seg_mass_g": round(
            16 * (p["u_shelf_dvd_left_lip"]["pla_mass_g"] or 0.0)
            + 17 * (p["u_shelf_dvd_right_lip"]["pla_mass_g"] or 0.0),
            1,
        ),
    }
    report["filament_savings_vs_v1_6seg_pct"] = round(
        100.0 * (4142.0 - report["configurations"]["3_86_ft_6seg_hero"]["total_pla_g"]) / 4142.0, 1
    )

    total_gc_mb = round(sum(v["file_size_mb"] for v in report["gcode_plates"].values()), 2)
    report["gcode_total_size_mb"] = total_gc_mb

    report_path = VERIFY_DIR / "prusa_mk3s_report.json"
    report_path.write_text(json.dumps(report, indent=2))
    print(f"\nSaved report: {report_path}")
    print(f"Total G-code size: {total_gc_mb:.2f} MB across {len(report['gcode_plates'])} files")
    print(
        f"6-seg hero (3.86 ft): {report['configurations']['3_86_ft_6seg_hero']['total_pla_g']:.0f} g ELEGOO PLA Black "
        f"({report['configurations']['3_86_ft_6seg_hero']['total_spools_1kg']} spools, "
        f"{report['configurations']['3_86_ft_6seg_hero']['total_print_hours']} h, "
        f"{report['filament_savings_vs_v1_6seg_pct']}% savings vs v1)"
    )
    if not report["all_passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
