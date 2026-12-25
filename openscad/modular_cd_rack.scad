// ============================================================================
// Parametric Modular 3.86 ft (1,177 mm) 1990s-Style 6-Deg Tilted CD Tower
// v4.0 Final Prusa i3 MK3S+ / ELEGOO PLA Black Edition:
//   - 6.0 deg backward tilt + seat_y=+8.0 mm on 400 mm OD (15.75 in) 7-piece
//     hollow circular base (3 unique STLs) — ENTIRE tower stays strictly inside
//     the base footprint (76.8 mm rear clearance on 6-seg, 57.2 mm on 7-seg!)
//   - 100% SOLID squared-off friction-fit U-shelf tenons (ZERO clips, ZERO
//     hollow spring cutouts!) w/ twin solid micro friction ribs per sidewall
//   - Monolithic 10 deg -> 6 deg plinth fits strictly inside 80 mm beam ([-11.4, +32.7])
//   - Dedicated MK3S+ XY-shrinkage tolerances for ELEGOO PLA 1.75 mm Black:
//       * Tower through-holes: 11.20 x 4.88 mm (prong_clearance_x=0.10, z=0.14)
//       * Tower 52 mm dovetail: clearance 0.14 mm, upper wedge +0.04 mm, 6 hidden ribs
//       * Base vertical plinth socket: dedicated 0.18 mm clearance + smooth mouth chamfer
//       * Base closed-top-cap puzzle dovetails: 0.14 mm clearance, 16.5 mm pocket (3.5 mm cap)
//   - Standalone 2-in-1 calibration coupon (shelf tenon + base dovetail pair)
//   - 100% pure friction-fit (zero pins, clips, screws, or glue)
//   - 100% squared-off everywhere besides the hollow circular base
//
// Modular Tower Heights (Prusa i3 MK3S+ 250 x 210 x 210 mm, zero supports):
//   - 5 segments (4x tower_segment + 1x tower_top):   991 mm (3.25 ft, 55 CDs)
//   - 6 segments (5x tower_segment + 1x tower_top): 1,177 mm (3.86 ft, 66 CDs) [DEFAULT]
//   - 7 segments (6x tower_segment + 1x tower_top): 1,363 mm (4.47 ft, 77 CDs)
// ============================================================================

/* [Build Target] */
// "assembly", "base_center_hub", "base_side_junction", "base_hollow_arc",
// "tower_segment", "tower_top", "u_shelf_right_lip", "u_shelf_left_lip",
// "u_shelf_dvd_right_lip", "u_shelf_dvd_left_lip",
// "tolerance_tension_coupon", "parts_plate"
part = "assembly";

/* [Resolution & Assembly Count] */
$fn = 96;
assembly_segments = 6;       // 6 segments = 1,177 mm (3.86 ft) tall, 66 slots

/* [Lightened Tower Geometry — Squared-Off 104 x 28 mm Spine] */
tilt_angle_deg = 6.0;        // Backward tilt from vertical (strictly inside 400 mm base!)
hole_pitch = 17.0;           // Vertical hole pitch (mm): 17 - 4.6 = 12.4 mm clear gap
holes_per_segment = 11;      // 11 rows * 17 mm = 187 mm active segment length
tower_width = 104.0;         // X width of tower spine (mm)
tower_depth = 28.0;          // Y thickness of tower spine (mm)
hole_center_x = 42.5;        // +/- X center of dual shelf mortises (mm)
hole_w = 11.0;               // Nominal tenon width (mm)
hole_h = 4.6;                // Nominal tenon / shelf thickness (mm)
prong_clearance_x = 0.10;    // Per-side X hole clearance -> 11.20 mm wide
prong_clearance_z = 0.14;    // Per-side Z hole clearance -> 4.88 mm tall (MK3S+ XY shrinkage)
dovetail_clearance = 0.14;   // Tower-to-tower female dovetail clearance; male tapers to +0.04 mm
base_socket_clearance = 0.18;// Dedicated vertical plinth socket clearance (upright XY hole shrinkage)
tenon_len = 52.0;            // Deep 52 mm sleek slit-free self-wedging dovetail tenon

/* [Hidden Internal Longitudinal Friction Ribs on Tower Dovetail Cheeks] */
// Completely concealed inside the mated mortise; recessed from back face
rib_w = 1.2;                 // Top-face rib width (mm)
rib_z_ramp_bot = -30.0;      // Bottom lead-in ramp start (z_local)
rib_z_full_bot = -26.0;      // Full-height rib start (z_local)
rib_z_full_top = -4.0;       // Full-height rib end (z_local)
rib_z_ramp_top = 0.0;        // Top exit ramp end (z_local)
rib_top_peak_y = 6.12;       // Smooth preload against 6.14 mm CAD / bridged female ceiling
rib_top_x_offsets = [10.5, 15.5]; // Two ribs per cheek top face (4 total)
rib_inner_y0 = -7.0;         // Recessed 7 mm from back face (-14.0)
rib_inner_y1 = -3.0;         // Inner vertical rib width = 4.0 mm (2 total)
rib_inner_peak_x = 2.84;     // 0.02 mm CAD vs +/-2.86 mm pillar (+XY shrinkage preload)

/* [Alternating Solid Flat-Top Squared-Off U-Shelf Geometry] */
u_support_width = 98.0;      // Floor span X in [-49, +49] (mm)
u_depth = 114.0;             // Forward reach from tower front face (mm)
u_arm_width = 14.0;          // Arm width -> 70 mm central gap (< 80 mm Mini-CD)
u_thickness = 4.6;           // Solid flat-top shelf & tenon Z thickness (mm = 23 x 0.20 mm layers)
lip_height = 7.0;            // One-sided retaining lip height above floor (mm)
lip_thickness = 3.0;         // One-sided retaining lip wall thickness (mm)

/* [DVD / Blu-ray Extended U-Shelf Geometry (Same Tower & Tenons, 2-Pitch Spacing)] */
dvd_u_depth = 124.0;         // +10 mm deeper than CD shelf -> 11 mm front overhang on 135 mm cases
dvd_open_ext = 18.0;         // Extends open side to -67 mm (116 mm floor, 119 mm total width)

/* [35 mm 100% Solid Friction-Fit Tenon Geometry (7 mm Rear Extension + Stopper)] */
prong_total_len = 35.0;      // Extends 7.0 mm past 28.0 mm tower back face (matches 7 mm front lip)
prong_core_half_w = 5.45;    // 10.90 mm solid core (smooth slip in 11.20 mm hole)
prong_rib_peak_hw = 5.60;    // 11.20 mm across twin internal micro ribs (hand-press fit w/ MK3S+ shrinkage)
prong_stop_peak_hw = 5.63;   // 11.26 mm solid rear stopper bead (tactile detent behind back face)
prong_tip_half_w = 4.90;     // Chamfered entry tip width +/-4.90 mm at Y = -35.0

/* [Anti-Tipping Segmented 400 mm Hollow Circular Base — 7 Pieces, 3 Unique STLs] */
base_od = 400.0;             // Outer ring diameter (mm) = 15.75 in
base_id = 340.0;             // Inner hollow diameter (mm) -> 30 mm radial ring wall
base_height = 20.0;          // Rigid 20 mm base ring & diametral bar height
beam_width = 80.0;           // Centered diametral bar (Y in [-40, +40])
beam_fillet_r = 12.0;        // Inner gusset fillet blending beam into circular ring
hub_half_len = 104.0;        // Hub X span in [-104, +104] mm
puzzle_len = 14.0;           // Beefier trapezoidal puzzle-dovetail key length (mm)
puzzle_neck = 14.0;          // Puzzle-dovetail neck width (mm)
puzzle_head = 20.0;          // Puzzle-dovetail head width (mm)
puzzle_clearance = 0.14;     // Clean hand-press MK3S+ XY clearance (mm)
key_height = 16.0;           // Male key height (leaves 3.5 mm solid roof on top of base!)
key_bevel_h = 0.6;           // Lead-in bevel height at top of male & bottom of female
key_bevel_inset = 0.5;       // Male top lead-in inset (mm)
pocket_height = 16.5;        // Closed-top-cap female pocket depth from Z=0 (0.50 mm bridge clearance)
seat_y = 8.0;                // Counterbalanced socket Y in base frame (plinth in [-11.4, +32.7])
seat_z = 60.0;               // Tower socket origin Z (6.0 mm solid floor under 52.6 mm socket)

// ============================================================================
// Derived Dimensions
// ============================================================================
seg_len = holes_per_segment * hole_pitch;        // 187.0 mm
hole_w_cut = hole_w + 2 * prong_clearance_x;     // 11.20 mm
hole_h_cut = hole_h + 2 * prong_clearance_z;     // 4.88 mm
arm_inner_x = u_support_width / 2 - u_arm_width; // 35.0 mm (70.0 mm central gap)
r_out = base_od / 2;                             // 200.0 mm
r_in = base_id / 2;                              // 170.0 mm
r_mid = (r_out + r_in) / 2;                      // 185.0 mm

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
            [3.0, -hn],
            [8.0, -hh],
            [L, -hh],
            [L, hh],
            [8.0, hh],
            [3.0, hn],
            [-1.5, hn]
        ]);
}

// Convex sub-profiles for exact concave-safe lead-in bevels
module puzzle_neck_2d(clr = 0.0) {
    hn = puzzle_neck / 2;
    offset(delta = clr)
        polygon([
            [-1.5, -hn],
            [4.0,  -hn],
            [4.0,   hn],
            [-1.5,  hn]
        ]);
}

module puzzle_head_2d(clr = 0.0) {
    hn = puzzle_neck / 2;
    hh = puzzle_head / 2;
    L = puzzle_len;
    offset(delta = clr)
        polygon([
            [3.0, -hn],
            [8.0, -hh],
            [L,   -hh],
            [L,    hh],
            [8.0,  hh],
            [3.0,  hn]
        ]);
}

// Closed-top-cap puzzle key with concave-safe 0.6 mm lead-in bevels:
//   male: Z in [0, key_height] with top inset bevel
//   female pocket: Z in [-0.1, pocket_height] with bottom mouth chamfer
module puzzle_key_3d(clr = 0.0) {
    if (clr == 0.0) {
        union() {
            linear_extrude(height = key_height - key_bevel_h)
                puzzle_key_2d(0.0);
            hull() {
                translate([0, 0, key_height - key_bevel_h])
                    linear_extrude(height = 0.01) puzzle_neck_2d(0.0);
                translate([0, 0, key_height - 0.01])
                    linear_extrude(height = 0.01) puzzle_neck_2d(-key_bevel_inset);
            }
            hull() {
                translate([0, 0, key_height - key_bevel_h])
                    linear_extrude(height = 0.01) puzzle_head_2d(0.0);
                translate([0, 0, key_height - 0.01])
                    linear_extrude(height = 0.01) puzzle_head_2d(-key_bevel_inset);
            }
        }
    } else {
        union() {
            translate([0, 0, -0.1])
                linear_extrude(height = pocket_height + 0.1)
                    puzzle_key_2d(clr);
            hull() {
                translate([0, 0, -0.1])
                    linear_extrude(height = 0.01) puzzle_neck_2d(clr + 0.40);
                translate([0, 0, key_bevel_h])
                    linear_extrude(height = 0.01) puzzle_neck_2d(clr);
            }
            hull() {
                translate([0, 0, -0.1])
                    linear_extrude(height = 0.01) puzzle_head_2d(clr + 0.40);
                translate([0, 0, key_bevel_h])
                    linear_extrude(height = 0.01) puzzle_head_2d(clr);
            }
        }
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
                        translate([0, sy * (tower_depth / 2 - 0.50), 0])
                            cube([hole_w_cut, 0.02, hole_h_cut], center = true);
                        translate([0, sy * (tower_depth / 2 + 0.02), 0])
                            cube([hole_w_cut + 1.0, 0.02, hole_h_cut + 1.0], center = true);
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
            // Upper friction-wedge taper: z = -14.0 (0.00) -> z = +0.05 (+0.04 snug fit)
            hull() {
                translate([0, 0, -14.0])
                    linear_extrude(height = 0.01)
                        intersection() {
                            dovetail_cheek_2d(sx, 0.0);
                            translate([-40, -tower_depth / 2]) square([80, 40]);
                        }
                translate([0, 0, 0.05])
                    linear_extrude(height = 0.01)
                        intersection() {
                            dovetail_cheek_2d(sx, 0.04);
                            translate([-40, -tower_depth / 2]) square([80, 40]);
                        }
            }
            // Lower lead-in taper: z = -length (-0.30) -> z = -14.0 (0.00)
            hull() {
                translate([0, 0, -length])
                    linear_extrude(height = 0.01)
                        intersection() {
                            dovetail_cheek_2d(sx, -0.30);
                            translate([-40, -tower_depth / 2]) square([80, 40]);
                        }
                translate([0, 0, -14.0])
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
    for (sx = [-1, 1]) {
        hull() {
            translate([0, 0, seg_len - 0.6])
                linear_extrude(height = 0.01)
                    dovetail_cheek_2d(sx, dovetail_clearance);
            translate([0, 0, seg_len + 0.05])
                linear_extrude(height = 0.01)
                    dovetail_cheek_2d(sx, dovetail_clearance + 0.45);
        }
    }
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
// 100% SOLID 35.0 mm Friction-Fit Tenons (7 mm Rear Extension + Tactile Stopper)
// ============================================================================
module single_friction_prong_2d() {
    hc = prong_core_half_w;   // 5.45 mm (10.90 mm solid core)
    hr = prong_rib_peak_hw;   // 5.60 mm (11.20 mm twin internal micro friction ribs)
    hs = prong_stop_peak_hw;  // 5.63 mm (11.26 mm solid rear stopper bead behind back face)
    ht = prong_tip_half_w;    // 4.90 mm chamfered entry tip

    polygon([
        [-ht, -prong_total_len],
        [ht,  -prong_total_len],
        [hc,  -33.2],
        [hc,  -30.4],
        [hs,  -29.6],
        [hs,  -28.6],
        [hc,  -28.0],
        [hc,  -20.2],
        [hr,  -18.8],
        [hr,  -17.6],
        [hc,  -16.2],
        [hc,   -9.6],
        [hr,   -8.2],
        [hr,   -7.0],
        [hc,   -5.6],
        [hc,    0.5],
        [-hc,   0.5],
        [-hc,  -5.6],
        [-hr,  -7.0],
        [-hr,  -8.2],
        [-hc,  -9.6],
        [-hc, -16.2],
        [-hr, -17.6],
        [-hr, -18.8],
        [-hc, -20.2],
        [-hc, -28.0],
        [-hs, -28.6],
        [-hs, -29.6],
        [-hc, -30.4],
        [-hc, -33.2]
    ]);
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

        // 3. Twin 35.0 mm 100% SOLID friction-fit tenons (7 mm rear extension + stopper)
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
// DVD / Blu-ray Extended U-Shelves (Left-Lip & Right-Lip)
// Plugs into the exact same tower holes (+/-42.5 mm) and uses identical
// 35.0 mm 100% solid friction-fit tenons. Install on 2-pitch (29.4 mm clear)
// spacing for DVDs, Blu-rays, 4K UHDs, Steelbooks, and multi-disc boxes.
// ============================================================================
module u_shelf_dvd_right_lip_part() {
    right_outer_x = u_support_width / 2;                    // +49.0 mm
    dvd_left_outer_x = -u_support_width / 2 - dvd_open_ext; // -67.0 mm
    dvd_floor_span = u_support_width + dvd_open_ext;        // 116.0 mm

    union() {
        // 1. Asymmetric solid flat-top squared-off U-cradle floor (Z in [0, 4.6])
        linear_extrude(height = u_thickness) {
            // Right arm (under retaining lip)
            translate([arm_inner_x, 0])
                square([u_arm_width + lip_thickness, dvd_u_depth]);
            // Extended left outer arm
            translate([dvd_left_outer_x, 0])
                square([u_arm_width, dvd_u_depth]);
            // Front crossbar
            translate([dvd_left_outer_x, dvd_u_depth - u_arm_width])
                square([dvd_floor_span + lip_thickness, u_arm_width]);
            // Rear-left shoulder bar (links left tenon at X=-42.5 to extended arm)
            translate([dvd_left_outer_x, 0])
                square([-arm_inner_x - dvd_left_outer_x, u_arm_width]);
        }

        // 2. Squared-off right-side retaining lip (X in [+49, +52], Y in [0, 124], Z in [4.6, 11.6])
        translate([right_outer_x, 0.0, u_thickness - 0.02])
            cube([lip_thickness, dvd_u_depth, lip_height + 0.02]);

        // 3. Twin 35.0 mm 100% SOLID friction-fit tenons (7 mm rear extension + stopper)
        for (sx = [-1, 1]) {
            translate([sx * hole_center_x, 0, 0])
                linear_extrude(height = u_thickness)
                    single_friction_prong_2d();
        }
    }
}

module u_shelf_dvd_part(lip_side = "right") {
    if (lip_side == "left") {
        mirror([1, 0, 0]) u_shelf_dvd_right_lip_part();
    } else {
        u_shelf_dvd_right_lip_part();
    }
}

// ============================================================================
// Anti-Tipping 400 mm Hollow Circular Base — 7 Pieces, 3 Unique STLs
// ============================================================================
module base_center_hub_part() {
    difference() {
        union() {
            // Central diametral bar: X in [-104, +104], Y in [-40, +40], Z in [0, 20]
            translate([-hub_half_len, -beam_width / 2, 0])
                cube([2 * hub_half_len, beam_width, base_height]);

            // Outward closed-top-cap male puzzle keys at X = +/-104 (Z in [0, 16.0])
            translate([hub_half_len, 0, 0])
                puzzle_key_3d(0.0);
            translate([-hub_half_len, 0, 0])
                rotate([0, 0, 180])
                puzzle_key_3d(0.0);

            // Clean monolithic squared 6-deg architectural plinth (114 x 38 x 62 mm)
            intersection() {
                translate([-hub_half_len + 2.0, -beam_width / 2, 0])
                    cube([2 * hub_half_len - 4.0, beam_width, 100.0]);

                translate([0, seat_y, seat_z])
                    rotate([tilt_angle_deg, 0, 0])
                        translate([-(tower_width / 2 + 5.0), -19.5, -62.0])
                            cube([tower_width + 10.0, 38.0, 62.0]);
            }
        }

        // Subtract 6-deg tilted 52.6 mm deep sleek twin dovetail socket (0.18 mm MK3S+ clearance)
        translate([0, seat_y, seat_z])
            rotate([tilt_angle_deg, 0, 0]) {
                translate([0, 0, -(tenon_len + 0.6)])
                    linear_extrude(height = tenon_len + 1.2)
                        twin_dovetail_2d(base_socket_clearance);
                for (sx = [-1, 1]) {
                    hull() {
                        translate([0, 0, -0.7])
                            linear_extrude(height = 0.01)
                                dovetail_cheek_2d(sx, base_socket_clearance);
                        translate([0, 0, 0.2])
                            linear_extrude(height = 0.01)
                                dovetail_cheek_2d(sx, base_socket_clearance + 0.45);
                    }
                }
                // Crisp 0.3 mm recessed shoulder seat
                translate([-(tower_width / 2 + 0.12), -(tower_depth / 2 + 0.12), -0.3])
                    cube([tower_width + 0.24, tower_depth + 0.24, 0.5]);
            }

        // Clip bottom dead-flat at Z = 0
        translate([-240, -240, -30])
            cube([480, 480, 30]);
    }
}

module base_side_junction_canonical() {
    difference() {
        union() {
            linear_extrude(height = base_height) {
                union() {
                    // Outer circular ring sector [-30, +30]
                    ring_sector_2d(r_in, r_out, -30.0, 30.0);

                    // UNBROKEN solid diametral bridge stub connecting X=104 solidly into R=185
                    translate([hub_half_len, -beam_width / 2])
                        square([r_mid - hub_half_len, beam_width]);

                    // Subtle 12 mm gusset corners blending diametral beam into inner ring wall
                    for (sy = [-1, 1]) {
                        intersection() {
                            circle(r = r_mid);
                            difference() {
                                translate([r_in - 18.0, sy > 0 ? (beam_width / 2 - 1.0) : -(beam_width / 2 + beam_fillet_r)])
                                    square([26.0, beam_fillet_r + 1.0]);
                                translate([r_in - 18.0, sy * (beam_width / 2 + beam_fillet_r)])
                                    circle(r = beam_fillet_r);
                            }
                        }
                    }
                }
            }

            // Closed-top-cap MALE puzzle key on +30 deg face (CCW into arc [30, 90])
            rotate([0, 0, 30.0])
                translate([r_mid, 0, 0])
                rotate([0, 0, 90.0])
                puzzle_key_3d(0.0);
        }

        // Closed-top-cap FEMALE puzzle pocket on -30 deg face (receives key from [270, 330])
        rotate([0, 0, -30.0])
            translate([r_mid, 0, 0])
            rotate([0, 0, 90.0])
            puzzle_key_3d(puzzle_clearance);

        // Closed-top-cap FEMALE puzzle pocket at X = +104.0 (Z in [-0.1, 16.5], solid 3.5 mm top roof!)
        translate([hub_half_len, 0, 0])
            puzzle_key_3d(puzzle_clearance);
    }
}

module base_side_junction_print() {
    translate([0, -152.0, 0])
        rotate([0, 0, 90])
        base_side_junction_canonical();
}

module base_hollow_arc_canonical() {
    difference() {
        union() {
            linear_extrude(height = base_height)
                ring_sector_2d(r_in, r_out, 30.0, 90.0);

            // Closed-top-cap MALE puzzle key on +90 deg face (CCW)
            rotate([0, 0, 90.0])
                translate([r_mid, 0, 0])
                rotate([0, 0, 90.0])
                puzzle_key_3d(0.0);
        }

        // Closed-top-cap FEMALE puzzle pocket on +30 deg face (CCW)
        rotate([0, 0, 30.0])
            translate([r_mid, 0, 0])
            rotate([0, 0, 90.0])
            puzzle_key_3d(puzzle_clearance);
    }
}

module base_hollow_arc_print() {
    translate([0, -173.5, 0])
        rotate([0, 0, 30.0])
        base_hollow_arc_canonical();
}

// ============================================================================
// Standalone 2-in-1 Friction-Fit Calibration Tool (Print FIRST!)
// Tests BOTH shelf solid-tenon fit AND base closed-top-cap puzzle dovetail fit
// ============================================================================
module tolerance_tension_coupon_part() {
    // (A) Tower mortise test block (32 x 28 x 24 mm, printed flat-on-back)
    translate([16.0, 14.0, tower_depth / 2])
        rotate([90, 0, 0])
        difference() {
            cube([32.0, tower_depth, 24.0], center = true);
            cube([hole_w_cut, tower_depth + 0.4, hole_h_cut], center = true);
            for (sy = [-1, 1]) {
                hull() {
                    translate([0, sy * (tower_depth / 2 - 0.50), 0])
                        cube([hole_w_cut, 0.02, hole_h_cut], center = true);
                    translate([0, sy * (tower_depth / 2 + 0.02), 0])
                        cube([hole_w_cut + 1.0, 0.02, hole_h_cut + 1.0], center = true);
                }
            }
        }

    // (B) 100% solid friction-fit tenon test plug (X in [42, 58], Y in [2, 57], Z in [0, 4.6])
    translate([50.0, 37.0, 0])
        linear_extrude(height = u_thickness) {
            union() {
                single_friction_prong_2d();
                translate([-8.0, 0])
                    square([16.0, 20.0]);
            }
        }

    // (C1) Mini base puzzle-dovetail MALE key block (X in [68, 96], Y in [0, 28], Z in [0, 20])
    translate([68.0, 0.0, 0.0]) {
        cube([14.0, 28.0, base_height]);
        translate([14.0, 14.0, 0.0])
            puzzle_key_3d(0.0);
    }

    // (C2) Mini base closed-top-cap FEMALE pocket block (X in [106, 132], Y in [0, 32], Z in [0, 20])
    translate([106.0, 0.0, 0.0])
        difference() {
            cube([26.0, 32.0, base_height]);
            translate([0.0, 16.0, 0.0])
                puzzle_key_3d(puzzle_clearance);
        }
}

// ============================================================================
// Full 6-Segment (3.86 ft / 1,177 mm) Assembly with Alternating L/R U-Shelves
// ============================================================================
module full_assembly() {
    color([0.16, 0.20, 0.25]) base_center_hub_part();
    color([0.20, 0.25, 0.31]) base_side_junction_canonical();
    color([0.20, 0.25, 0.31]) rotate([0, 0, 180]) base_side_junction_canonical();
    for (ang = [0, 60, 180, 240]) {
        color([0.24, 0.29, 0.36]) rotate([0, 0, ang]) base_hollow_arc_canonical();
    }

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
    translate([-240, 145, 0]) tolerance_tension_coupon_part();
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
} else if (part == "u_shelf_dvd_right_lip") {
    u_shelf_dvd_part(lip_side = "right");
} else if (part == "u_shelf_dvd_left_lip") {
    u_shelf_dvd_part(lip_side = "left");
} else if (part == "tolerance_tension_coupon") {
    tolerance_tension_coupon_part();
} else if (part == "parts_plate") {
    parts_plate_view();
} else {
    echo(str("UNKNOWN PART: ", part));
}
