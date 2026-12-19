// ============================================================================
// Parametric Modular 3.82 ft (1,165 mm) 1990s-Style 10-Deg Tilted CD Tower
// v3 Sleek Connector & Solid-Shelf Revision:
//   - Solid flat-top squared-off U-shelves (ZERO top carveout/channel grooves)
//   - Alternating LEFT-LIP and RIGHT-LIP U-shelves
//   - Flush 28.0 mm closed-loop spring-arch tenons (dead-flush with tower back)
//   - Sleek slit-free 52.0 mm tapered twin sliding dovetails + 6 hidden internal
//     longitudinal friction ribs (zero visible exterior slits or notches)
//   - Clean monolithic squared 10-deg architectural base plinth (no side ears)
//   - Continuous diametral bridge into 320 mm hollow circular base with
//     closed-top-cap tapered puzzle dovetails (3.8 mm solid top roof)
//   - 100% pure friction-fit (zero extra pins, clips, screws, or glue)
//   - 100% squared-off everywhere besides the hollow circular base
//
// Modular Tower Heights (Prusa i3 MK3S+ 250 x 210 x 210 mm, zero supports):
//   - 5 segments (4x tower_segment + 1x tower_top):   981 mm (3.22 ft, 55 CDs)
//   - 6 segments (5x tower_segment + 1x tower_top): 1,165 mm (3.82 ft, 66 CDs) [DEFAULT]
//   - 7 segments (6x tower_segment + 1x tower_top): 1,350 mm (4.43 ft, 77 CDs)
// ============================================================================

/* [Build Target] */
// "assembly", "base_center_hub", "base_side_junction", "base_hollow_arc",
// "tower_segment", "tower_top", "u_shelf_right_lip", "u_shelf_left_lip",
// "tolerance_tension_coupon", "parts_plate"
part = "assembly";

/* [Resolution & Assembly Count] */
$fn = 96;
assembly_segments = 6;       // 6 segments = 1,165 mm (3.82 ft) tall, 66 slots

/* [Lightened Tower Geometry — Squared-Off 104 x 28 mm Spine] */
tilt_angle_deg = 10.0;       // Backward tilt from vertical (per sketch)
hole_pitch = 17.0;           // Vertical hole pitch (mm): 17 - 4.6 = 12.4 mm clear gap
holes_per_segment = 11;      // 11 rows * 17 mm = 187 mm active segment length
tower_width = 104.0;         // X width of tower spine (mm)
tower_depth = 28.0;          // Y thickness of tower spine (mm)
hole_center_x = 42.5;        // +/- X center of dual shelf mortises (mm)
hole_w = 11.0;               // Nominal tenon root width (mm)
hole_h = 4.6;                // Nominal tenon / shelf thickness (mm)
prong_clearance = 0.10;      // Per-side XY/Z hole clearance -> 11.20 x 4.80 mm
dovetail_clearance = 0.10;   // Female dovetail clearance; male tapers to +0.06 mm wedge
tenon_len = 52.0;            // Deep 52 mm sleek slit-free self-wedging dovetail tenon

/* [Hidden Internal Longitudinal Friction Ribs on Tower Dovetail Cheeks] */
// Completely concealed inside the mated mortise; recessed 6 mm from back face
rib_w = 1.6;                 // Top-face rib width (mm)
rib_z_ramp_bot = -42.0;      // Bottom lead-in ramp start (z_local)
rib_z_full_bot = -38.0;      // Full-height rib start (z_local)
rib_z_full_top = -4.0;       // Full-height rib end (z_local)
rib_z_ramp_top = 0.0;        // Top exit ramp end (z_local)
rib_top_peak_y = 6.16;       // 0.06 mm interference against 6.10 mm female ceiling
rib_top_x_offsets = [10.5, 15.5]; // Two ribs per cheek top face (4 total)
rib_inner_y0 = -8.0;         // Recessed 6 mm from back face (-14.0)
rib_inner_y1 = 0.0;          // Inner vertical rib width = 8.0 mm (2 total)
rib_inner_peak_x = 2.84;     // 0.06 mm interference against +/-2.90 mm central pillar

/* [Alternating Solid Flat-Top Squared-Off U-Shelf Geometry] */
u_support_width = 98.0;      // Floor span X in [-49, +49] (mm)
u_depth = 114.0;             // Forward reach from tower front face (mm)
u_arm_width = 14.0;          // Arm width -> 70 mm central gap (< 80 mm Mini-CD)
u_thickness = 4.6;           // Solid flat-top shelf & tenon Z thickness (mm)
lip_height = 7.0;            // One-sided retaining lip height above floor (mm)
lip_thickness = 3.0;         // One-sided retaining lip wall thickness (mm)

/* [Flush 28 mm Closed-Loop Spring-Arch Tenon Geometry] */
prong_root_len = 5.5;        // Solid squared root section (Y in [-5.5, 0])
prong_cap_len = 2.0;         // Solid chamfered closed end-cap (Y in [-28.0, -26.0])
prong_total_len = 28.0;      // Dead-flush with 28.0 mm tower back face (zero protrusion!)
slot_width = 8.0;            // Closed internal flexure window -> two 1.50 mm spring walls (L=20.5 mm)
friction_land_flare = 0.18;  // Arch crown +/-5.68 mm (0.08 mm/side preload in 11.20 mm hole)
prong_tip_half_w = 4.90;     // Chamfered entry tip width +/-4.90 mm at Y = -28.0

/* [Lightened Segmented 320 mm Hollow Circular Base — Continuous Bridge + Capped Keys] */
base_od = 320.0;             // Outer ring diameter (mm) = 12.6 in
base_id = 264.0;             // Inner hollow diameter (mm) -> 28 mm radial ring wall
base_height = 18.0;          // Slimmer 18 mm base ring & diametral bar height
beam_width = 54.0;           // Central diametral bar ("line going through circle")
beam_fillet_r = 10.0;        // Inner gusset fillet blending beam into circular ring
hub_half_len = 98.0;         // Hub X span in [-98, +98] mm
puzzle_len = 12.0;           // Trapezoidal puzzle-dovetail key length (mm)
puzzle_neck = 12.0;          // Puzzle-dovetail neck width (mm)
puzzle_head = 17.0;          // Puzzle-dovetail head width (mm)
puzzle_clearance = 0.08;     // Snug friction press-fit XY clearance (mm)
key_height = 14.0;           // Male key height (leaves 3.8 mm solid roof on top of base!)
pocket_height = 14.2;        // Closed-top-cap female pocket depth from Z=0
seat_y = 12.0;               // Tower socket origin Y in base frame (mm)
seat_z = 58.0;               // Tower socket origin Z (solid floor under 52.6 mm socket)

// ============================================================================
// Derived Dimensions
// ============================================================================
seg_len = holes_per_segment * hole_pitch;        // 187.0 mm
hole_w_cut = hole_w + 2 * prong_clearance;       // 11.20 mm
hole_h_cut = hole_h + 2 * prong_clearance;       // 4.80 mm
arm_inner_x = u_support_width / 2 - u_arm_width; // 35.0 mm (70.0 mm central gap)
r_out = base_od / 2;                             // 160.0 mm
r_in = base_id / 2;                              // 132.0 mm
r_mid = (r_out + r_in) / 2;                      // 146.0 mm

// ============================================================================
// 2D Helper Profiles (All Non-Base Geometry Strictly Squared Off)
// ============================================================================
module ring_sector_2d(r1, r2, a0, a1) {
    intersection() {
        difference() {
            circle(r = r2);
            circle(r = r1);
        }
        R_big = r2 + 20;
        am = (a0 + a1) / 2;
        polygon([
            [0, 0],
            [R_big * cos(a0), R_big * sin(a0)],
            [1.6 * R_big * cos(am), 1.6 * R_big * sin(am)],
            [R_big * cos(a1), R_big * sin(a1)]
        ]);
    }
}

// Crisp squared-off trapezoidal puzzle-dovetail key pointing along +X
module puzzle_key_2d(clr = 0.0) {
    hn = puzzle_neck / 2;
    hh = puzzle_head / 2;
    L = puzzle_len;
    offset(delta = clr)
        polygon([
            [-1.5, -hn],
            [2.5, -hn],
            [6.8, -hh],
            [L, -hh],
            [L, hh],
            [6.8, hh],
            [2.5, hn],
            [-1.5, hn]
        ]);
}

// Closed-top-cap puzzle key: male is Z in [0, key_height], female pocket is Z in [-0.1, pocket_height]
module puzzle_key_3d(clr = 0.0) {
    if (clr == 0.0) {
        linear_extrude(height = key_height)
            puzzle_key_2d(0.0);
    } else {
        translate([0, 0, -0.1])
            linear_extrude(height = pocket_height + 0.1)
                puzzle_key_2d(clr);
    }
}

// Half-cheek profile of Twin Flush-Back Peaked Sliding-Dovetail (tower_depth = 28 mm)
module dovetail_cheek_2d(side = 1, clr = 0.0) {
    yb = -tower_depth / 2; // -14.0 mm
    pts_right = [
        [3.0, yb],
        [19.5, yb],
        [23.0, 1.0],
        [18.0, 6.0],
        [8.0, 6.0],
        [3.0, 1.0]
    ];
    if (side > 0) {
        offset(delta = clr) polygon(pts_right);
    } else {
        mirror([1, 0, 0]) offset(delta = clr) polygon(pts_right);
    }
}

module twin_dovetail_2d(clr = 0.0) {
    dovetail_cheek_2d(1, clr);
    dovetail_cheek_2d(-1, clr);
}

// ============================================================================
// Squared-Off Tower Segment & Tower Top (Canonical Local Frame)
// x in [-52, +52], y_local in [-14, +14], z_local in [-52, 187]
// ============================================================================
module tower_through_hole_cut(z_pos) {
    translate([0, 0, z_pos]) {
        for (sx = [-1, 1]) {
            translate([sx * hole_center_x, 0, 0]) {
                cube([hole_w_cut, tower_depth + 0.4, hole_h_cut], center = true);
                for (sy = [-1, 1]) {
                    hull() {
                        translate([0, sy * (tower_depth / 2 - 0.45), 0])
                            cube([hole_w_cut, 0.02, hole_h_cut], center = true);
                        translate([0, sy * (tower_depth / 2 + 0.02), 0])
                            cube([hole_w_cut + 0.9, 0.02, hole_h_cut + 0.9], center = true);
                    }
                }
            }
        }
    }
}

module tower_window_cut(z0, z1) {
    cz = (z0 + z1) / 2;
    wh = z1 - z0;
    translate([0, 0, cz])
        cube([48.0, tower_depth + 0.6, wh], center = true);
}

// Single tapered longitudinal friction rib along Z (YZ profile extruded in X)
module top_friction_rib_3d(xc) {
    pts_yz = [
        [5.50, rib_z_ramp_bot],
        [5.50, rib_z_ramp_top],
        [5.80, rib_z_ramp_top],
        [rib_top_peak_y, rib_z_full_top],
        [rib_top_peak_y, rib_z_full_bot],
        [5.60, rib_z_ramp_bot]
    ];
    translate([xc - rib_w / 2, 0, 0])
        rotate([90, 0, 90])
        linear_extrude(height = rib_w)
            polygon(pts_yz);
}

// Single tapered longitudinal friction rib along Z (XZ profile extruded in Y)
// Note: rotate([-90, 0, 0]) maps (u, v, w) -> (u, w, -v), so v = -z_target
module inner_friction_rib_3d(sx) {
    pts_xz_right = [
        [3.40, -rib_z_ramp_bot],
        [3.40, -rib_z_ramp_top],
        [3.10, -rib_z_ramp_top],
        [rib_inner_peak_x, -rib_z_full_top],
        [rib_inner_peak_x, -rib_z_full_bot],
        [3.30, -rib_z_ramp_bot]
    ];
    translate([0, rib_inner_y0, 0])
        rotate([-90, 0, 0])
        linear_extrude(height = rib_inner_y1 - rib_inner_y0)
            if (sx > 0) polygon(pts_xz_right);
            else mirror([1, 0, 0]) polygon(pts_xz_right);
}

// Sleek slit-free 52 mm tapered twin sliding dovetails + 6 hidden internal friction ribs
module male_dovetail_tenon_3d(length = tenon_len) {
    union() {
        for (sx = [-1, 1]) {
            // Upper friction-wedge taper: z = -18.0 (0.00) -> z = +0.05 (+0.06 snug fit)
            hull() {
                translate([0, 0, -18.0])
                    linear_extrude(height = 0.01)
                        intersection() {
                            dovetail_cheek_2d(sx, 0.0);
                            translate([-40, -tower_depth / 2]) square([80, 40]);
                        }
                translate([0, 0, 0.05])
                    linear_extrude(height = 0.01)
                        intersection() {
                            dovetail_cheek_2d(sx, 0.06);
                            translate([-40, -tower_depth / 2]) square([80, 40]);
                        }
            }
            // Lower lead-in taper: z = -length (-0.30) -> z = -18.0 (0.00)
            hull() {
                translate([0, 0, -length])
                    linear_extrude(height = 0.01)
                        intersection() {
                            dovetail_cheek_2d(sx, -0.30);
                            translate([-40, -tower_depth / 2]) square([80, 40]);
                        }
                translate([0, 0, -18.0])
                    linear_extrude(height = 0.01)
                        intersection() {
                            dovetail_cheek_2d(sx, 0.0);
                            translate([-40, -tower_depth / 2]) square([80, 40]);
                        }
            }

            // 2 hidden longitudinal friction ribs on each cheek top flat face (y = +6.0)
            for (ox = rib_top_x_offsets) {
                top_friction_rib_3d(sx * ox);
            }

            // 1 hidden longitudinal friction rib on each cheek inner vertical face (x = +/-3.0)
            inner_friction_rib_3d(sx);
        }
    }
}

module female_dovetail_mortise_cut(depth = tenon_len + 0.6) {
    z_start = seg_len - depth;
    translate([0, 0, z_start])
        linear_extrude(height = depth + 0.2)
            twin_dovetail_2d(dovetail_clearance);
    translate([0, 0, seg_len - 0.8])
        linear_extrude(height = 0.85)
            twin_dovetail_2d(dovetail_clearance + 0.4);
}

module tower_segment_local(is_top = false) {
    difference() {
        union() {
            translate([-tower_width / 2, -tower_depth / 2, 0])
                cube([tower_width, tower_depth, seg_len]);
            male_dovetail_tenon_3d(tenon_len);
        }

        // 11 rows of paired squared-off through-holes at 17 mm pitch
        for (k = [0 : holes_per_segment - 1]) {
            tower_through_hole_cut(hole_pitch / 2 + k * hole_pitch);
        }

        if (!is_top) {
            female_dovetail_mortise_cut(tenon_len + 0.6);
        }

        // Enlarged 48 mm wide squared-off truss lightening windows
        if (!is_top) {
            tower_window_cut(18.0, 72.0);
            tower_window_cut(82.0, 128.0);
        } else {
            tower_window_cut(18.0, 66.0);
            tower_window_cut(76.0, 124.0);
            tower_window_cut(134.0, 174.0);
        }
    }
}

// Print orientation: back face (y_local = -14) flat on Z=0; 239 mm length along X (250 mm bed)
module tower_print_oriented(is_top = false) {
    translate([tenon_len, tower_width / 2, tower_depth / 2])
        rotate([0, 0, 90])
        rotate([90, 0, 0])
        tower_segment_local(is_top = is_top);
}

// ============================================================================
// Alternating Solid Flat-Top Squared-Off U-Shelves (Left-Lip & Right-Lip)
// Flush 28.0 mm Closed-Loop Spring-Arch Tenons — ZERO Rear Protrusion!
// ============================================================================
module single_friction_prong_2d() {
    hw = hole_w / 2;               // 5.50 mm
    hs = slot_width / 2;           // 4.00 mm (two 1.50 mm fixed-fixed spring walls)
    hf = hw + friction_land_flare; // 5.68 mm (0.08 mm/side continuous preload in 11.20 mm hole)

    difference() {
        polygon([
            [-hw, 0.5],
            [hw, 0.5],
            [hw, -prong_root_len],
            [hf, -13.5],
            [hf, -18.0],
            [hw, -(prong_total_len - prong_cap_len)],
            [prong_tip_half_w, -prong_total_len],
            [-prong_tip_half_w, -prong_total_len],
            [-hw, -(prong_total_len - prong_cap_len)],
            [-hf, -18.0],
            [-hf, -13.5],
            [-hw, -prong_root_len]
        ]);

        // Closed internal flexure window: Y in [-26.0, -5.5] (L = 20.5 mm, 2.0 mm solid end-cap)
        translate([-hs, -(prong_total_len - prong_cap_len)])
            square([slot_width, prong_total_len - prong_cap_len - prong_root_len]);
    }
}

module u_shelf_right_lip_part() {
    right_outer_x = u_support_width / 2; // +49.0 mm
    left_outer_x = -u_support_width / 2; // -49.0 mm

    union() {
        // 1. Solid flat-top squared-off U-cradle floor (Z in [0, 4.6], ZERO carveouts!)
        linear_extrude(height = u_thickness) {
            translate([left_outer_x, 0])
                square([u_arm_width, u_depth]);
            translate([arm_inner_x, 0])
                square([u_arm_width + lip_thickness, u_depth]);
            translate([left_outer_x, u_depth - u_arm_width])
                square([u_support_width + lip_thickness, u_arm_width]);
        }

        // 2. Squared-off right-side retaining lip (X in [+49, +52], Y in [0, 114], Z in [4.6, 11.6])
        translate([right_outer_x, 0.0, u_thickness - 0.02])
            cube([lip_thickness, u_depth, lip_height + 0.02]);

        // 3. Twin flush 28.0 mm closed-loop spring-arch tenons at X = +/-42.5, Y in [-28.0, 0]
        for (sx = [-1, 1]) {
            translate([sx * hole_center_x, 0, 0])
                linear_extrude(height = u_thickness)
                    single_friction_prong_2d();
        }
    }
}

module u_shelf_part(lip_side = "right") {
    if (lip_side == "left") {
        mirror([1, 0, 0]) u_shelf_right_lip_part();
    } else {
        u_shelf_right_lip_part();
    }
}

// ============================================================================
// Segmented 320 mm Hollow Circular Base — Monolithic Squared Plinth + Bridge
// ============================================================================
module base_center_hub_part() {
    difference() {
        union() {
            // Central diametral bar: X in [-98, +98], Y in [-27, +27], Z in [0, 18]
            translate([-hub_half_len, -beam_width / 2, 0])
                cube([2 * hub_half_len, beam_width, base_height]);

            // Outward closed-top-cap male puzzle keys at X = +/-98 (Z in [0, 14.0])
            translate([hub_half_len, 0, 0])
                puzzle_key_3d(0.0);
            translate([-hub_half_len, 0, 0])
                rotate([0, 0, 180])
                puzzle_key_3d(0.0);

            // Clean monolithic squared 10-deg architectural plinth (114 x 36 mm, no side ears!)
            intersection() {
                translate([-hub_half_len + 2.0, -beam_width / 2, 0])
                    cube([2 * hub_half_len - 4.0, beam_width, 100.0]);

                translate([0, seat_y, seat_z])
                    rotate([tilt_angle_deg, 0, 0])
                        translate([-(tower_width / 2 + 5.0), -18.5, -60.0])
                            cube([tower_width + 10.0, 36.0, 60.0]);
            }
        }

        // Subtract 10-deg tilted 52.6 mm deep sleek twin dovetail socket (no latch notches)
        translate([0, seat_y, seat_z])
            rotate([tilt_angle_deg, 0, 0]) {
                translate([0, 0, -(tenon_len + 0.6)])
                    linear_extrude(height = tenon_len + 1.2)
                        twin_dovetail_2d(dovetail_clearance);
                translate([0, 0, -0.8])
                    linear_extrude(height = 1.0)
                        twin_dovetail_2d(dovetail_clearance + 0.4);
                // Crisp 0.3 mm recessed shoulder seat
                translate([-(tower_width / 2 + 0.12), -(tower_depth / 2 + 0.12), -0.3])
                    cube([tower_width + 0.24, tower_depth + 0.24, 0.5]);
            }

        // Clip bottom dead-flat at Z = 0
        translate([-200, -200, -30])
            cube([400, 400, 30]);
    }
}

module base_side_junction_canonical() {
    difference() {
        union() {
            linear_extrude(height = base_height) {
                union() {
                    // Outer circular ring sector [-45, +45]
                    ring_sector_2d(r_in, r_out, -45.0, 45.0);

                    // UNBROKEN solid diametral bridge stub connecting X=98 solidly into R=146
                    translate([hub_half_len, -beam_width / 2])
                        square([r_mid - hub_half_len, beam_width]);

                    // Subtle 10 mm gusset corners blending diametral beam into inner ring wall
                    for (sy = [-1, 1]) {
                        intersection() {
                            circle(r = r_mid);
                            difference() {
                                translate([r_in - 16.0, sy > 0 ? (beam_width / 2 - 1.0) : -(beam_width / 2 + beam_fillet_r)])
                                    square([24.0, beam_fillet_r + 1.0]);
                                translate([r_in - 16.0, sy * (beam_width / 2 + beam_fillet_r)])
                                    circle(r = beam_fillet_r);
                            }
                        }
                    }
                }
            }

            // Closed-top-cap male puzzle keys on +45 deg and -45 deg faces (Z in [0, 14.0])
            rotate([0, 0, 45.0])
                translate([r_mid, 0, 0])
                rotate([0, 0, 90.0])
                puzzle_key_3d(0.0);
            rotate([0, 0, -45.0])
                translate([r_mid, 0, 0])
                rotate([0, 0, -90.0])
                puzzle_key_3d(0.0);
        }

        // Closed-top-cap female puzzle pocket at X = +98.0 (Z in [-0.1, 14.2], solid 3.8 mm top roof!)
        translate([hub_half_len, 0, 0])
            puzzle_key_3d(puzzle_clearance);
    }
}

module base_side_junction_print() {
    translate([0, 128.0, 0])
        rotate([0, 0, 90])
        base_side_junction_canonical();
}

module base_hollow_arc_canonical() {
    difference() {
        linear_extrude(height = base_height)
            ring_sector_2d(r_in, r_out, 45.0, 135.0);

        // Closed-top-cap female puzzle pockets at 45 deg and 135 deg
        rotate([0, 0, 45.0])
            translate([r_mid, 0, 0])
            rotate([0, 0, 90.0])
            puzzle_key_3d(puzzle_clearance);
        rotate([0, 0, 135.0])
            translate([r_mid, 0, 0])
            rotate([0, 0, -90.0])
            puzzle_key_3d(puzzle_clearance);
    }
}

module base_hollow_arc_print() {
    translate([0, -124.5, 0])
        base_hollow_arc_canonical();
}

// ============================================================================
// Optional 15-Minute Friction-Fit Calibration Coupon (Squared Block + Flush Arch)
// ============================================================================
module tolerance_tension_coupon_part() {
    translate([16.0, 14.0, tower_depth / 2])
        rotate([90, 0, 0])
        difference() {
            cube([32.0, tower_depth, 24.0], center = true);
            cube([hole_w_cut, tower_depth + 0.4, hole_h_cut], center = true);
            for (sy = [-1, 1]) {
                hull() {
                    translate([0, sy * (tower_depth / 2 - 0.45), 0])
                        cube([hole_w_cut, 0.02, hole_h_cut], center = true);
                    translate([0, sy * (tower_depth / 2 + 0.02), 0])
                        cube([hole_w_cut + 0.9, 0.02, hole_h_cut + 0.9], center = true);
                }
            }
        }

    translate([52.0, 30.0, 0])
        linear_extrude(height = u_thickness) {
            union() {
                single_friction_prong_2d();
                translate([-8.0, 0])
                    square([16.0, 20.0]);
            }
        }
}

// ============================================================================
// Full 6-Segment (3.82 ft / 1,165 mm) Assembly with Alternating L/R U-Shelves
// ============================================================================
module full_assembly() {
    color([0.16, 0.20, 0.25]) base_center_hub_part();
    color([0.20, 0.25, 0.31]) base_side_junction_canonical();
    color([0.20, 0.25, 0.31]) rotate([0, 0, 180]) base_side_junction_canonical();
    color([0.24, 0.29, 0.36]) base_hollow_arc_canonical();
    color([0.24, 0.29, 0.36]) rotate([0, 0, 180]) base_hollow_arc_canonical();

    translate([0, seat_y, seat_z])
        rotate([tilt_angle_deg, 0, 0]) {
            for (s = [0 : assembly_segments - 1]) {
                translate([0, 0, s * seg_len]) {
                    is_top_seg = (s == assembly_segments - 1);
                    color(s % 2 == 0 ? [0.28, 0.34, 0.40] : [0.34, 0.41, 0.48])
                        tower_segment_local(is_top = is_top_seg);
                }
            }

            rows = [0, 1, 2, 4, 6, 9, 11, 13, 15, 18, 22, 25, 29, 33, 37, 41, 45, 49, 53, 57, 61, 64];
            for (idx = [0 : len(rows) - 1]) {
                k = rows[idx];
                side = (idx % 2 == 0) ? "left" : "right";
                translate([0, tower_depth / 2, hole_pitch / 2 - hole_h_cut / 2 + k * hole_pitch])
                    color(side == "left" ? [0.16, 0.62, 0.56] : [0.90, 0.40, 0.12])
                        u_shelf_part(lip_side = side);
            }
        }
}

module parts_plate_view() {
    translate([0, 0, 0]) base_center_hub_part();
    translate([0, 95, 0]) base_hollow_arc_print();
    translate([0, -100, 0]) base_side_junction_print();
    translate([160, -120, 0]) tower_print_oriented(is_top = false);
    translate([160, 20, 0]) tower_print_oriented(is_top = true);
    translate([-180, -30, 0]) u_shelf_part(lip_side = "right");
    translate([-310, -30, 0]) u_shelf_part(lip_side = "left");
    translate([-180, 145, 0]) tolerance_tension_coupon_part();
}

// ============================================================================
// Dispatch Target
// ============================================================================
if (part == "assembly") {
    full_assembly();
} else if (part == "base_center_hub") {
    base_center_hub_part();
} else if (part == "base_side_junction") {
    base_side_junction_print();
} else if (part == "base_hollow_arc") {
    base_hollow_arc_print();
} else if (part == "tower_segment") {
    tower_print_oriented(is_top = false);
} else if (part == "tower_top") {
    tower_print_oriented(is_top = true);
} else if (part == "u_shelf_right_lip") {
    u_shelf_part(lip_side = "right");
} else if (part == "u_shelf_left_lip") {
    u_shelf_part(lip_side = "left");
} else if (part == "tolerance_tension_coupon") {
    tolerance_tension_coupon_part();
} else if (part == "parts_plate") {
    parts_plate_view();
} else {
    echo(str("UNKNOWN PART: ", part));
}
