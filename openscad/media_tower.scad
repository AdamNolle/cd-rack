// Mixed media tower. Keep this file beside modular_cd_rack.scad in the repo.
use <modular_cd_rack.scad>
use <ring600.scad>
part = "assembly"; // [assembly,fit_pair,cd_L,cd_R,bd_L,bd_R,dvd_L,dvd_R,tower_segment,tower_top,base_center_hub,base_side_junction,base_hollow_arc,side,keyed_arc,bridge]
tab_relief = 0; // [0:0.03:0.06]
// Add flat triangular webs on wide shelves only.
webs = false;
// Turn off for the previous rounded, unmarked shelf meshes.
square_lip = true;
// Millimetres engraved down into the top of the front rail.
label_depth = 0.6; // [0:0.2:0.8]
ring = 400; // [400,540,600]
sections = 6; // [4:8]
unused = [12,23,34,45]; // zero-based rows
dvd_rows = 6;
bluray_rows = 6;

// Each row specifies half span, depth, open rail, lip rail, rear and front width.
function sizes(media) = media=="cd" ? [62.8,126,13,9,13,8] :
                        media=="bd" ? [86,121,18,14,15,10] :
                                      [95.3,121,18,14,15,10];
module outline(a,d,open,rail,rear,front) {
    difference() {
        if (square_lip) translate([-a,0]) square([2*a+2.6,d]);
        else hull() {
            translate([-a,0]) square([2*a+2.6,1]);
            for (x=[-a+4,a+2.6-4]) translate([x,d-4]) circle(r=4,$fn=32);
        }
        translate([-35,-1]) square([70,rear+10]);
        // Inside radii leave material at the four high-curvature transitions.
        translate([-a+open,rear])
            offset(r=6,$fn=36) translate([6,6]) square([2*a-open-rail-12,d-front-rear-12]);
    }
}

module tab_pair() {
    assert(tab_relief>=0 && tab_relief<=0.06);
    for(x=[-42.5,42.5]) translate([x,0]) single_friction_prong_2d(tab_relief);
}
module fit_pair() {
    // One, two or three holes in the grip identify the relief after printing.
    linear_extrude(height=4) difference() {
        union() {
            tab_pair();
            translate([-50,0]) square([100,10]);
        }
        for(i=[0:round(tab_relief/0.03)])
            translate([-6+i*6,5]) circle(d=3,$fn=24);
    }
}
module shelf_right(media) {
    s=sizes(media); a=s[0]; d=s[1];
    linear_extrude(height=4) {
        outline(a,d,s[2],s[3],s[4],s[5]);
        tab_pair();
        if (webs && media!="cd") for (sign=[-1,1]) scale([sign,1])
            polygon([[37,14],[a-12,14],[a-12,44]]);
    }
    if(square_lip) translate([a,0,4]) cube([2.6,d,6]);
    else translate([a,0,0]) rotate([90,0,90]) linear_extrude(height=2.6)
        polygon([[0,4],[d-4,4],[d-4,4.4],[d-12,10],[0,10]]);
}
module shelf(media,left) {
    s=sizes(media);
    difference() {
        if (left) mirror([1,0,0]) shelf_right(media);
        else shelf_right(media);
        // Apply lettering after mirroring so both hands read from the aisle (+Y).
        if (square_lip && label_depth>0)
            shelf_label(media,s[1],s[5],label_depth);
    }
}
module base() {
    base_center_hub_part();
    if(ring==400) {
        for (r=[0,180]) rotate([0,0,r]) base_side_junction_canonical();
        for (r=[0,60,180,240]) rotate([0,0,r]) base_hollow_arc_canonical();
    } else if(ring==600) ring600();
    else {
        for(i=[0:7]) {
            name=i%2 ? "bridge" : i%4 ? "keyed_arc" : "side";
            offset_y=(270+(name=="side" ? 104 : 230*cos(22.5)))/2;
            rotate([0,0,i*45-90]) translate([0,offset_y,0])
                import(str("../prototype/ring540/",name,".stl"),convexity=8);
        }
    }
}
module assembly() {
    color("#28292c") base();
    translate([0,8,60]) rotate([6,0,0]) {
        for(i=[0:sections-1]) translate([0,0,i*184])
            color("#27292e") tower_segment_local(i==sections-1);
        for(k=[0:sections*8-1]) if(len(search(k,unused))==0) {
            media=k<dvd_rows ? "dvd" : k<dvd_rows+bluray_rows ? "bd" : "cd";
            translate([0,14,9.36+23*k]) color("#393b40") shelf(media,k%2==1);
        }
    }
}
if(part=="assembly") assembly();
else if(part=="fit_pair") fit_pair();
else if(part=="side" || part=="keyed_arc" || part=="bridge")
    import(str("../prototype/ring540/",part,".stl"),convexity=8);
else if(part=="tower_segment" || part=="tower_top") tower_print_oriented(part=="tower_top");
else if(part=="base_center_hub") base_center_hub_part();
else if(part=="base_side_junction") base_side_junction_print();
else if(part=="base_hollow_arc") base_hollow_arc_print();
else for(media=["cd","bd","dvd"]) for(side=["L","R"])
    if(part==str(media,"_",side)) shelf(media,side=="L");
