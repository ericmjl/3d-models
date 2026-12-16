// Fit prototype. Centrifuge compatibility and counterbalancing are untested.
// All dimensions in mm. Export rack or gauge. Preview includes example vials.
part = "rack"; // [rack,gauge,preview]
vialDiameter = 12;
vialHeight = 32;
diametralClearance = 0.6;

pitch = 18;
base = 2.4;
depth = vialHeight / 2;
height = base + depth;
bore = vialDiameter + diametralClearance;
lead = 0.7;
epsilon = 0.02;
$fn = 96;
gauge = part == "gauge";
length = gauge ? 56 : 127.76;
width = gauge ? 27 : 85.48;

assert(part == "rack" || part == "preview" || gauge);
assert(vialHeight >= 10 && vialDiameter >= 5 && diametralClearance >= 0.3 && vialDiameter <= 12.9);
assert(bore <= 13.6, "Larger holes require revising the pitch and label margins.");

module blank() {
    radius = 3.18;
    linear_extrude(height)
        offset(r=radius)
            square([length-2*radius, width-2*radius], center=true);
}

module pocket(x,y,d) {
    translate([x,y,base])
        cylinder(d=d,h=depth+epsilon);
    translate([x,y,height-lead])
        cylinder(d1=d,d2=d+2*(lead+epsilon),h=lead+epsilon);
}

module mark(x,y,label,size=3.5) {
    translate([x,y,height-0.6])
        linear_extrude(0.6+epsilon)
            text(label, size=size, font="Liberation Sans:style=Bold",
                 halign="center", valign="center");
}

module holder() {
    difference() {
        blank();
        if (gauge) {
            for (i=[-1:1]) {
                // Keep every gauge option within the supported rack range.
                d = min(13.4, max(vialDiameter+0.5, bore)) + i*0.2;
                pocket(i*pitch,2.6,d);
                mark(i*pitch,-8.5,str(d),3.1);
            }
        } else {
            for (column=[0:5]) {
                x = (column-2.5)*pitch;
                mark(x,38,str(column+1));
                for (row=[0:3])
                    pocket(x,(1.5-row)*pitch,bore);
            }
            for (row=[0:3])
                mark(-58,(1.5-row)*pitch,"ABCD"[row]);
        }
    }
}

module exampleVial() {
    // Illustrative uncapped neck. Only the outer body sets the fit.
    r = vialDiameter/2;
    h = vialHeight;
    color("#cf835e") rotate_extrude()
        polygon([[0,0],[r,0],[r,h-8.5],[r*0.9,h-8],[r*0.65,h-8],
                 [r*0.65,h-3.6],[r*0.78,h-3.3],[r*0.78,h-2.6],
                 [r*0.65,h-2.4],[r*0.65,h-1.9],[r*0.78,h-1.6],
                 [r*0.78,h-1],[r*0.65,h-0.8],[r*0.65,h],[r*0.48,h],
                 [r*0.48,h-8],[0,1]]);
}

color("#45b8b2") holder();
if (part == "preview")
    for (p=[[0,0],[1,0],[2,0],[0,1]])
        translate([(p.x-2.5)*pitch,(1.5-p.y)*pitch,base]) exampleVial();
