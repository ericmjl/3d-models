// Drop-in guide for the 1 x 4 x 4U bin. Print flat, wider opening up.
module rounded(width, depth, radius) {
    offset(r=radius, $fn=48) square([width-2*radius, depth-2*radius], center=true);
}
difference() {
    linear_extrude(22) rounded(159, 34, 3);
    translate([0,0,-1]) linear_extrude(22) rounded(152, 21, 1);
    hull() {
        translate([0,0,20.5]) linear_extrude(0.1) rounded(152,21,1);
        translate([0,0,22]) linear_extrude(0.1) rounded(155,24,2.5);
    }
}
