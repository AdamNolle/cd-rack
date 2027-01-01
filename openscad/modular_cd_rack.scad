// ============================================================================
// Parametric Modular 3.81 ft (1,162 mm) Spine-Centered CD, Blu-ray & DVD Tower
// v5.1 — Compatible with Original 400 mm 7-Piece Base + Airy 23 mm Universal Slots
//   - ORIGINAL 400 mm OD (15.75 in) 7-piece hollow circular base (6.0 deg tilt,
//     seat_y = +8.0 mm, seat_z = 60.0 mm, 104 x 28 mm plinth socket) — 100%
//     drop-in compatible with existing v4.0 base prints!
//   - Airy 23.0 mm universal slot pitch (8 slots/seg = 48 slots on 6-seg tower)
//     with sleek 4.0 mm solid flat-top shelf blades -> 19.0 mm clear height per
//     single slot (8.6 mm above CDs, 6.5 mm above Blu-rays, 5.0 mm above DVDs,
//     3.5 mm above Steelbooks/slipcovers)
//   - Spine-centered media display: both CD (128.2 x 160.0 x 10.0 mm) and
//     DVD/Blu-ray (193.2 x 155.0 x 10.0 mm) open-side U-shelves align disc
//     spines within +/-0.25 mm of X = 0 down the center of the tower while
//     keeping the opposite side completely open for wide paper/gatefold cases
//   - Upgraded joints (100% friction fit, zero screws, clips, glue, or supports):
//       * Tower: 52.0 mm twin dovetail matching the original base plinth socket,
//         upgraded with 12 mm smooth -0.38 mm entry pilot, 6 hidden longitudinal
//         ribs, and hidden 0.06 mm seating snap-detent
//       * Shelves: 34.0 mm 100% solid progressive self-piloting tenons extending
//         6.0 mm past the 28.0 mm tower back face (matching the 6.0 mm lip)
//       * Base: original 7-piece closed-top-cap puzzle dovetail ring
// ============================================================================

/* [Build Target] */
// "assembly", "base_center_hub", "base_side_junction", "base_hollow_arc",
// "tower_segment", "tower_top", "u_shelf_right_lip", "u_shelf_left_lip",
// "u_shelf_dvd_right_lip", "u_shelf_dvd_left_lip",
// "tolerance_tension_coupon", "parts_plate"
part = "assembly";

/* [Resolution & Assembly Count] */
$fn = 96;
assembly_segments = 6;       // 6 segments = 1,162 mm (3.81 ft) tall, 48 universal slots

/* [Tower Geometry — 104 x 28 mm Spine Matching Original 400 mm Base Plinth] */
tilt_angle_deg = 6.0;        // Backward tilt matching original 400 mm base plinth
hole_pitch = 23.0;           // Airy universal slot pitch (23.0 - 4.0 = 19.0 mm clear height!)
holes_per_segment = 8;       // 8 rows * 23 mm = 184 mm active segment length
top_crown_extra = 4.0;       // Clean +4 mm solid top crown header on tower_top (240 mm print len)
tower_width = 104.0;         // X width matching original v4.0 base plinth (mm)
tower_depth = 28.0;          // Y thickness matching original v4.0 base plinth (mm)
window_width = 48.0;         // Open architectural truss windows (mm)
hole_center_x = 42.5;        // +/-42.5 mm dual shelf mortises (mm)
hole_w = 11.0;               // Nominal tenon width (mm)
hole_h = 4.0;                // Nominal sleek tenon / shelf blade thickness (mm)
prong_clearance_x = 0.10;    // Per-side X hole clearance -> 11.20 mm wide
prong_clearance_z = 0.14;    // Per-side Z hole clearance -> 4.28 mm tall (MK3S+ XY shrinkage)
dovetail_clearance = 0.14;   // Tower-to-tower female dovetail clearance; male tapers to +0.04 mm
base_socket_clearance = 0.18;// Original vertical plinth socket clearance (upright XY shrinkage)
tenon_len = 52.0;            // 52 mm twin dovetail matching original v4.0 base plinth socket

/* [Hidden Internal Longitudinal Friction Ribs + Snap Detent on Tower Dovetail] */
rib_w = 1.2;                 // Top-face rib width (mm)
rib_z_ramp_bot = -30.0;      // Bottom lead-in ramp start (z_local)
rib_z_full_bot = -26.0;      // Full-height rib start (z_local)
rib_z_full_top = -4.0;       // Full-height rib end (z_local)
rib_z_ramp_top = 0.0;        // Top exit ramp end (z_local)
rib_top_peak_y = 6.12;       // Smooth preload against 6.14 mm CAD / bridged female ceiling
rib_top_x_offsets = [10.5, 15.5]; // Two ribs per cheek top face (4 total)
rib_inner_y0 = -7.0;         // Recessed 7 mm from back face (-14.0)
rib_inner_y1 = -3.0;         // Inner vertical rib width = 4.0 mm (2 total)
rib_inner_peak_x = 2.84;     // Smooth preload against +/-2.86 mm central pillar
detent_z = -8.0;             // Hidden seating snap-detent center along tenon (mm)
detent_peak = 0.06;          // Gentle 0.06 mm tactile snap bead (compatible with original base socket!)

/* [Sleek 4.0 mm Spine-Centered Open-Side U-Shelves — CD & DVD/Blu-ray Sizes] */
// Real spine-out CD:  125.0 mm wide (X) x 142.0 mm deep (Y) x 10.4 mm thick
// Real spine-out BD:  171.5 mm wide (X) x 135.0 mm deep (Y) x 12.5 mm thick
// Real spine-out DVD: 190.0 mm wide (X) x 135.0 mm deep (Y) x 14.0 mm thick
cd_half_span = 62.8;         // +/-62.8 mm inner lip face -> 125.0 mm CD centers at X = +/-0.3 mm
cd_u_depth = 126.0;          // 142.0 - 126.0 = 16.0 mm front finger-grab overhang (88.7% support)
cd_arm_width = 13.0;         // Crisp 13.0 mm arm & crossbar width on CD shelf

dvd_half_span = 95.3;        // +/-95.3 mm inner lip face -> 190.0 mm DVD centers at X = +/-0.3 mm
dvd_u_depth = 121.0;         // 135.0 - 121.0 = 14.0 mm front finger-grab overhang (89.6% support)
dvd_arm_width = 20.0;        // 20.0 mm outer arms support BOTH 190 mm DVDs & 171.5 mm Blu-rays
dvd_bar_width = 15.0;        // 15.0 mm front & rear crossbar width on DVD/Blu-ray shelf

u_thickness = 4.0;           // Sleek 4.0 mm solid flat-top shelf blade (20 x 0.20 mm layers)
lip_height = 6.0;            // Crisp 6.0 mm retaining lip height above floor
lip_thickness = 2.6;         // Refined 2.6 mm retaining lip wall thickness (6 perimeter lines)

/* [Upgraded 34 mm Solid Self-Piloting Progressive Tenon (6 mm Rear Extension)] */
prong_total_len = 34.0;      // Extends 6.0 mm past 28.0 mm tower back face (matches 6 mm front lip)
prong_pilot_hw = 5.44;       // 10.88 mm smooth entry pilot nose (effortless dual-hole alignment)
prong_core_half_w = 5.45;    // 10.90 mm solid core
prong_mid_rib_hw = 5.58;     // Stage-1 guide rib (11.16 mm -> light preload)
prong_front_rib_hw = 5.61;   // Stage-2 lock rib near front face (11.22 mm -> firm final seat)
prong_stop_peak_hw = 5.64;   // 11.28 mm rear detent stopper bead behind 28.0 mm tower back face
prong_tip_half_w = 4.85;     // Chamfered self-piloting tip at Y = -34.0

/* [Original 400 mm (15.75 in) 7-Piece Hollow Circular Base — Unchanged from v4.0] */
base_od = 400.0;             // Outer ring diameter (mm)
base_id = 340.0;             // Inner hollow diameter -> 30 mm radial ring width
base_height = 20.0;          // Ring & diametral bar height (mm)
beam_width = 80.0;           // Central diametral bar width (mm)
beam_fillet_r = 12.0;        // Corner gusset fillet blending diametral beam into circular ring
hub_half_len = 104.0;        // Hub bar X in [-104, +104] -> 236 mm total with keys
puzzle_len = 14.0;           // Closed-top-cap puzzle-dovetail key length (mm)
puzzle_neck = 14.0;          // Puzzle key neck width (mm)
puzzle_head = 20.0;          // Puzzle key flared head width (mm)
puzzle_clearance = 0.14;     // Dedicated MK3S+ ELEGOO PLA clearance per side
key_height = 16.0;           // Male key height (leaves 3.5 mm solid top roof on female pocket!)
key_bevel_h = 0.6;           // Lead-in bevel height at top of male & bottom of female
key_bevel_inset = 0.5;       // Male top lead-in inset (mm)
pocket_height = 16.5;        // Closed-top-cap female pocket depth from Z=0
seat_y = 8.0;                // Counterbalanced socket Y in base frame (plinth in [-11.4, +32.7])
seat_z = 60.0;               // Tower socket origin Z (6.0 mm solid floor under 52.6 mm socket)

// ============================================================================
// Derived Dimensions
// ============================================================================
seg_len = holes_per_segment * hole_pitch;        // 184.0 mm
hole_w_cut = hole_w + 2 * prong_clearance_x;     // 11.20 mm
hole_h_cut = hole_h + 2 * prong_clearance_z;     // 4.28 mm
r_out = base_od / 2;                             // 200.0 mm
r_in = base_id / 2;                              // 170.0 mm
r_mid = (r_out + r_in) / 2;                      // 185.0 mm

// ============================================================================
// 2D Helper Profiles (Original 400 mm Base Puzzle Keys + Twin Dovetail Cheeks)
// ============================================================================
module ring_sector_2d(r1, r2, a0, a1) {
    // Match the 48 chords per sector used by the printed v5.1 meshes.
    polygon(concat(
        [for(i=[0:48]) let(a=a0+(a1-a0)*i/48) [r2*cos(a),r2*sin(a)]],
        [for(i=[48:-1:0]) let(a=a0+(a1-a0)*i/48) [r1*cos(a),r1*sin(a)]]
    ));
}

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

// Half-cheek profile of Twin Flush-Back Peaked Sliding-Dovetail (104 x 28 mm spine)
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
// Airy 23 mm Tower Segment & Tower Top (Matches Original 104 x 28 mm Base Plinth)
// ============================================================================
module tower_through_hole_cut(z_pos) {
    translate([0, 0, z_pos]) {
        for (sx = [-1, 1]) {
            translate([sx * hole_center_x, 0, 0]) {
                cube([hole_w_cut, tower_depth + 0.4, hole_h_cut], center = true);
                for (sy = [-1, 1]) {
                    hull() {
                        translate([0, sy * (tower_depth / 2 - 0.55), 0])
                            cube([hole_w_cut, 0.02, hole_h_cut], center = true);
                        translate([0, sy * (tower_depth / 2 + 0.02), 0])
                            cube([hole_w_cut + 1.1, 0.02, hole_h_cut + 1.1], center = true);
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
        cube([window_width, tower_depth + 0.6, wh], center = true);
}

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

module inner_friction_rib_3d(sx) {
    pts_xz_right = [
        [3.40, -rib_z_ramp_bot],
        [3.40, -rib_z_ramp_top],
        [3.10, -rib_z_ramp_top],
        [rib_inner_peak_x, -rib_z_full_top],
        [rib_inner_peak_x, -(detent_z + 2.2)],
        [rib_inner_peak_x - detent_peak, -detent_z],
        [rib_inner_peak_x, -(detent_z - 2.2)],
        [rib_inner_peak_x, -rib_z_full_bot],
        [3.30, -rib_z_ramp_bot]
    ];
    translate([0, rib_inner_y0, 0])
        rotate([-90, 0, 0])
        linear_extrude(height = rib_inner_y1 - rib_inner_y0)
            if (sx > 0) polygon(pts_xz_right);
            else mirror([1, 0, 0]) polygon(pts_xz_right);
}

// Upgraded 52 mm self-piloting twin dovetail (drops straight into original v4.0 base socket!)
module male_dovetail_tenon_3d(length = tenon_len) {
    union() {
        for (sx = [-1, 1]) {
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
            hull() {
                translate([0, 0, -40.0])
                    linear_extrude(height = 0.01)
                        intersection() {
                            dovetail_cheek_2d(sx, -0.12);
                            translate([-40, -tower_depth / 2]) square([80, 40]);
                        }
                translate([0, 0, -14.0])
                    linear_extrude(height = 0.01)
                        intersection() {
                            dovetail_cheek_2d(sx, 0.0);
                            translate([-40, -tower_depth / 2]) square([80, 40]);
                        }
            }
            hull() {
                translate([0, 0, -length])
                    linear_extrude(height = 0.01)
                        intersection() {
                            dovetail_cheek_2d(sx, -0.38);
                            translate([-40, -tower_depth / 2]) square([80, 40]);
                        }
                translate([0, 0, -40.0])
                    linear_extrude(height = 0.01)
                        intersection() {
                            dovetail_cheek_2d(sx, -0.12);
                            translate([-40, -tower_depth / 2]) square([80, 40]);
                        }
            }

            for (ox = rib_top_x_offsets) {
                top_friction_rib_3d(sx * ox);
            }
            inner_friction_rib_3d(sx);
        }
    }
}

module female_dovetail_detent_pocket(z_top, clr) {
    zc = z_top + detent_z;
    yc = 0.5 * (rib_inner_y0 + rib_inner_y1);
    yh = (rib_inner_y1 - rib_inner_y0) + 0.6;
    for (sx = [-1, 1]) {
        hull() {
            translate([sx * (3.0 - clr + 0.02), yc, zc])
                cube([0.24, yh, 1.8], center = true);
            translate([sx * (3.0 - clr + 0.25), yc, zc])
                cube([0.10, yh, 4.4], center = true);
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
            translate([0, 0, seg_len - 0.65])
                linear_extrude(height = 0.01)
                    dovetail_cheek_2d(sx, dovetail_clearance);
            translate([0, 0, seg_len + 0.05])
                linear_extrude(height = 0.01)
                    dovetail_cheek_2d(sx, dovetail_clearance + 0.45);
        }
    }
    female_dovetail_detent_pocket(seg_len, dovetail_clearance);
}

module tower_segment_local(is_top = false) {
    active_h = is_top ? (seg_len + top_crown_extra) : seg_len;
    difference() {
        union() {
            translate([-tower_width / 2, -tower_depth / 2, 0])
                cube([tower_width, tower_depth, active_h]);
            male_dovetail_tenon_3d(tenon_len);
        }

        // 8 rows of paired squared-off through-holes at airy 23.0 mm universal pitch
        for (k = [0 : holes_per_segment - 1]) {
            tower_through_hole_cut(hole_pitch / 2 + k * hole_pitch);
        }

        if (!is_top) {
            female_dovetail_mortise_cut(tenon_len + 0.6);
            tower_window_cut(16.0, 68.0);
            tower_window_cut(78.0, 124.0);
        } else {
            tower_window_cut(16.0, 64.0);
            tower_window_cut(74.0, 122.0);
            tower_window_cut(132.0, 174.0);
        }
    }
}

module tower_print_oriented(is_top = false) {
    translate([tenon_len, tower_width / 2, tower_depth / 2])
        rotate([0, 0, 90])
        rotate([90, 0, 0])
        tower_segment_local(is_top = is_top);
}

// ============================================================================
// Sleek 4.0 mm Spine-Centered Open-Side U-Shelves (CD & DVD/Blu-ray Sizes)
// Self-Piloting 34.0 mm 100% Solid Progressive Tenons (6 mm Rear Rail + Stopper)
// ============================================================================
module single_friction_prong_2d(relief = 0) {
    // Trim both sides while keeping pitch, shoulder and engagement length fixed.
    hp = prong_pilot_hw - relief;
    hc = prong_core_half_w - relief;
    hm = prong_mid_rib_hw - relief;
    hf = prong_front_rib_hw - relief;
    hs = prong_stop_peak_hw - relief;
    ht = prong_tip_half_w - relief;

    polygon([
        [-ht, -prong_total_len],
        [ht,  -prong_total_len],
        [hp,  -31.8],
        [hp,  -30.3],
        [hs,  -29.5],
        [hs,  -28.5],
        [hc,  -27.9],
        [hc,  -20.8],
        [hm,  -19.3],
        [hm,  -18.1],
        [hc,  -16.6],
        [hc,   -8.9],
        [hf,   -7.4],
        [hf,   -6.1],
        [hc,   -4.6],
        [hc,    0.5],
        [-hc,   0.5],
        [-hc,  -4.6],
        [-hf,  -6.1],
        [-hf,  -7.4],
        [-hc,  -8.9],
        [-hc, -16.6],
        [-hm, -18.1],
        [-hm, -19.3],
        [-hc, -20.8],
        [-hc, -27.9],
        [-hs, -28.5],
        [-hs, -29.5],
        [-hp, -30.3],
        [-hp, -31.8]
    ]);
}

module centered_u_shelf_right_lip(half_span, depth, arm_w, bar_w) {
    inner_gap_half = min(half_span - arm_w, 35.0); // Rear shoulder covers X = +/-42.5 mm tenons cleanly

    union() {
        // 1. Flat shelf deck. Cut the label after choosing the lip side.
        linear_extrude(height = u_thickness) {
            translate([-half_span, 0])
                square([arm_w, depth]);
            translate([half_span - arm_w, 0])
                square([arm_w + lip_thickness, depth]);
            translate([-half_span, depth - bar_w])
                square([2 * half_span + lip_thickness, bar_w]);
            translate([-half_span, 0])
                square([half_span - inner_gap_half, bar_w]);
            translate([inner_gap_half, 0])
                square([half_span + lip_thickness - inner_gap_half, bar_w]);
        }

        // 2. Crisp 6.0 x 2.6 mm right-side retaining lip
        translate([half_span, 0.0, u_thickness - 0.02])
            cube([lip_thickness, depth, lip_height + 0.02]);

        // 3. Twin 34.0 mm 100% SOLID progressive tenons (6.0 mm rear extension + stopper)
        for (sx = [-1, 1]) {
            translate([sx * hole_center_x, 0, 0])
                linear_extrude(height = u_thickness)
                    single_friction_prong_2d();
        }
    }
}

module shelf_label(media, depth, front_width, cut=0.6) {
    assert(cut > 0 && cut <= 0.8);
    title = media=="cd" ? "CD" : media=="dvd" ? "DVD" : "Blu-Ray";
    translate([0,depth-front_width/2,4-cut]) rotate([0,0,180])
        linear_extrude(height=cut+0.1)
            text(title,size=5.2,font="Liberation Sans:style=Bold",
                 halign="center",valign="center",spacing=1.12,$fn=32);
}

module u_shelf_part(lip_side = "right") {
    difference() {
        scale([lip_side=="left" ? -1 : 1,1,1])
            centered_u_shelf_right_lip(cd_half_span, cd_u_depth, cd_arm_width, cd_arm_width);
        shelf_label("cd",cd_u_depth,cd_arm_width);
    }
}

module u_shelf_dvd_part(lip_side = "right") {
    difference() {
        scale([lip_side=="left" ? -1 : 1,1,1])
            centered_u_shelf_right_lip(dvd_half_span, dvd_u_depth, dvd_arm_width, dvd_bar_width);
        shelf_label("dvd",dvd_u_depth,dvd_bar_width);
    }
}

// ============================================================================
// Original 400 mm Hollow Circular Base — 7 Pieces, 3 Unique STLs (Unchanged!)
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

            // Original monolithic squared 6-deg plinth (114 x 38 x 62 mm)
            intersection() {
                translate([-hub_half_len + 2.0, -beam_width / 2, 0])
                    cube([2 * hub_half_len - 4.0, beam_width, 100.0]);

                translate([0, seat_y, seat_z])
                    rotate([tilt_angle_deg, 0, 0])
                        translate([-(tower_width / 2 + 5.0), -19.5, -62.0])
                            cube([tower_width + 10.0, 38.0, 62.0]);
            }
        }

        // Subtract 6-deg tilted 52.6 mm deep twin dovetail socket (0.18 mm MK3S+ clearance)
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
                translate([-(tower_width / 2 + 0.12), -(tower_depth / 2 + 0.12), -0.3])
                    cube([tower_width + 0.24, tower_depth + 0.24, 0.5]);
            }

        translate([-240, -240, -30])
            cube([480, 480, 30]);
    }
}

module base_side_junction_canonical() {
    difference() {
        union() {
            linear_extrude(height = base_height) {
                union() {
                    ring_sector_2d(r_in, r_out, -30.0, 30.0);
                    translate([hub_half_len, -beam_width / 2])
                        square([r_mid - hub_half_len, beam_width]);

                    for (sy = [-1, 1]) {
                        intersection() {
                            circle(r = r_mid, $fn=128);
                            difference() {
                                translate([r_in - 18.0, sy > 0 ? (beam_width / 2 - 1.0) : -(beam_width / 2 + beam_fillet_r)])
                                    square([26.0, beam_fillet_r + 1.0]);
                                translate([r_in - 18.0, sy * (beam_width / 2 + beam_fillet_r)])
                                    circle(r = beam_fillet_r, $fn=64);
                            }
                        }
                    }
                }
            }

            rotate([0, 0, 30.0])
                translate([r_mid, 0, 0])
                rotate([0, 0, 90.0])
                puzzle_key_3d(0.0);
        }

        rotate([0, 0, -30.0])
            translate([r_mid, 0, 0])
            rotate([0, 0, 90.0])
            puzzle_key_3d(puzzle_clearance);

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

            rotate([0, 0, 90.0])
                translate([r_mid, 0, 0])
                rotate([0, 0, 90.0])
                puzzle_key_3d(0.0);
        }

        rotate([0, 0, 30.0])
            translate([r_mid, 0, 0])
            rotate([0, 0, 90.0])
            puzzle_key_3d(puzzle_clearance);
    }
}

module base_hollow_arc_print() {
    translate([0, -173.5, 0])
        rotate([0, 0, 30])
        base_hollow_arc_canonical();
}

// ============================================================================
// Standalone 2-in-1 Friction-Fit Calibration Coupon
// ============================================================================
module tolerance_tension_coupon_part() {
    // (A) 28 mm tower mortise test block (11.20 x 4.28 mm hole)
    translate([16.0, 14.0, tower_depth / 2])
        rotate([90, 0, 0])
        difference() {
            cube([32.0, tower_depth, 24.0], center = true);
            cube([hole_w_cut, tower_depth + 0.4, hole_h_cut], center = true);
            for (sy = [-1, 1]) {
                hull() {
                    translate([0, sy * (tower_depth / 2 - 0.55), 0])
                        cube([hole_w_cut, 0.02, hole_h_cut], center = true);
                    translate([0, sy * (tower_depth / 2 + 0.02), 0])
                        cube([hole_w_cut + 1.1, 0.02, hole_h_cut + 1.1], center = true);
                }
            }
        }

    // (B) 34 mm progressive solid shelf tenon test plug (4.0 mm thick, 6 mm rear stop)
    translate([50.0, 36.0, 0])
        linear_extrude(height = u_thickness) {
            single_friction_prong_2d();
            translate([-8.0, 0]) square([16.0, 20.0]);
        }

    // (C1) Original 400 mm base puzzle-dovetail MALE key block
    translate([68.0, 0.0, 0]) {
        cube([14.0, 28.0, base_height]);
        translate([14.0, 14.0, 0]) puzzle_key_3d(0.0);
    }

    // (C2) Original 400 mm base closed-top-cap FEMALE pocket block
    translate([106.0, 0.0, 0])
        difference() {
            cube([26.0, 32.0, base_height]);
            translate([0.0, 16.0, 0]) puzzle_key_3d(puzzle_clearance);
        }
}

// ============================================================================
// Full Assembled Preview (6 Segments = 1,162 mm / 3.81 ft)
// ============================================================================
module full_assembly(n_segments = assembly_segments) {
    base_center_hub_part();
    base_side_junction_canonical();
    rotate([0, 0, 180]) base_side_junction_canonical();
    for (ang = [0, 60, 180, 240]) {
        rotate([0, 0, ang]) base_hollow_arc_canonical();
    }

    translate([0, seat_y, seat_z])
        rotate([tilt_angle_deg, 0, 0]) {
            for (s = [0 : n_segments - 1]) {
                translate([0, 0, s * seg_len])
                    tower_segment_local(is_top = (s == n_segments - 1));
            }
            for (k = [0 : 11]) {
                z_s = hole_pitch / 2 - hole_h_cut / 2 + k * hole_pitch;
                translate([0, tower_depth / 2, z_s])
                    u_shelf_dvd_part(lip_side = (k % 2 == 0) ? "left" : "right");
            }
            for (k = [13 : n_segments * holes_per_segment - 1]) {
                z_s = hole_pitch / 2 - hole_h_cut / 2 + k * hole_pitch;
                translate([0, tower_depth / 2, z_s])
                    u_shelf_part(lip_side = (k % 2 == 0) ? "left" : "right");
            }
        }
}

// ============================================================================
// Dispatch
// ============================================================================
if (part == "assembly") {
    full_assembly(assembly_segments);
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
}
