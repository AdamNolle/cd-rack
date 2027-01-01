// 600 mm open base. Millimetres. Top face against the sheet on both rim plates.
use <modular_cd_rack.scad>
piece = "base"; // [base,wing,arc,lock,trial,hub_test]
/* [Hidden] */
R=300;
bore=257;
H=31.4;
half=18;
slack=0.16;
seat=20.36;
key_length=34.8;
// Butterfly spline cross section. Sloping roofs keep the socket printable.
// Clearance is normal to the profile, not a scale on the whole part.
module profile(delta=0) {
    offset(delta=delta)
        polygon([[-12,-4.6],[-7.6,-9],[-6.4,-9],[-2,-4.6],[2,-4.6],
            [6.4,-9],[7.6,-9],[12,-4.6],[12,4.6],[7.6,9],[6.4,9],
            [2,4.6],[-2,4.6],[-6.4,9],[-7.6,9],[-12,4.6]]);
}
module lock() {
    linear_extrude(height=key_length-1) profile();
    translate([0,0,key_length-1]) linear_extrude(height=1,scale=0.94) profile();
}
module channel(){
    // 6.5+ mm of solid envelope outside the blind end.
    translate([bore-2,0,H/2]) rotate([90,0,90])
        linear_extrude(height=38) profile(slack);
}
module rim(){
    rotate([0,0,-half]) rotate_extrude(angle=half*2,$fn=720)
        polygon([[bore+1,0],[R-1,0],[R,1],[R,H-1],[R-1,H],
                 [bore+1,H],[bore,H-1],[bore,1]]);
}
module wing_blank(){
    // Overlap each end of the hub by 40 mm. Two skirts flank its long edges.
    linear_extrude(height=H)
        union(){
            translate([64,-48]) square([210,96]);
            for (s=[-1,1]) scale([1,s])
                translate([231,48]) difference(){
                    square([28,18]);
                    translate([0,18]) circle(r=18,$fn=72);
                }
        }
}
module sector(wing=false){
    difference(){
        union(){rim(); if(wing) wing_blank();}
        for(a=[-half,half]) rotate([0,0,a]) channel();
        if(wing){
            translate([63,-40.35,-1]) cube([41,80.7,seat+1]);
            translate([104,0,0]) puzzle_key_3d(0.14);
        }
    }
}
module rim_plate(wing=false) {
    translate([wing ? -182 : -270,0,H]) rotate([180,0,0]) sector(wing);
}
module trial(){
    // A short pair of blocks cut with the production socket and the same roof slope.
    for(s=[-1,1]) translate([-278,-s*4,H]) rotate([180,0,0])
        difference(){
            translate([bore,s<0 ? -20 : 0,0]) cube([R-bore,20,H]);
            channel();
        }
}
module hub_test(){
    intersection(){
        rim_plate(true);
        translate([-120,-52,-1]) cube([63,104,H+2]);
    }
}
module ring600(){
    for(i=[0:9]) rotate([0,0,36*i]){
        sector(i%5==0);
        rotate([0,0,half]) translate([258,0,H/2]) rotate([90,0,90]) lock();
    }
}
if(piece=="base"){base_center_hub_part();ring600();}
else if(piece=="wing") rim_plate(true);
else if(piece=="arc") rim_plate();
else if(piece=="lock") lock();
else if(piece=="trial") trial();
else if(piece=="hub_test") hub_test();
