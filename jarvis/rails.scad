// Jarvis desk storage prototypes. Millimetres.
// Print on the end as exported. Each bracket slides along Z.
// Flat exterior flange sits against desktop. Holes are clearance holes only.
// Prototype fit only. Verify support, fasteners and device retention independently.
part = "rail"; // rail, stop, guide, gauge, corner
// Include feet, covers and any skin in the measured thickness.
closed = 20;
lining = 1.5; // each face, adhesive included
slide = 3; // total vertical play, includes print and assembly error
gap = closed + 2*lining + slide;
wall = 5;
lip = 17;
flange = 24;
length = 44;
hole = 4.6;
$fn=48;
module bracket(span) {
    assert(gap>12 && gap<50 && lining>=0 && slide>0 && hole<flange-8 && length>32);
    difference() {
        linear_extrude(height=length)
        polygon([[-flange,0],[0,0],[0,gap-0.8],[0.8,gap],[span,gap],
          [span,gap+wall],[0,gap+wall],[-wall,gap],[-wall,wall+3],
          [-wall-3,wall],[-flange,wall]]);
        for(z=[10,length-10]) translate([-15,-1,z]) rotate([-90,0,0])
            cylinder(d=hole,h=wall+2);
    }
}
module stop(){
    difference(){
        linear_extrude(height=32)
            polygon([[0,0],[24,0],[24,gap],[19,gap],[19,9],[15,5],[0,5]]);
        for(z=[8,24])translate([9,-1,z])rotate([-90,0,0])cylinder(d=hole,h=7);
    }
}
// Open saddle for a reusable hook-and-loop tie. Tie threads along Y between the saddle and desktop.
module guide(){
    difference(){
        cube([42,20,5]);
        for(x=[6,36])translate([x,10,-1])cylinder(d=hole,h=7);
        translate([11,-1,2])cube([20,22,4]);
    }
}
// Loose U section to check the padded opening, no fasteners.
module gauge(){
    linear_extrude(height=14)
        polygon([[-5,0],[22,0],[22,5],[0,5],[0,gap+4.2],[0.8,gap+5],
                 [22,gap+5],[22,gap+10],[-5,gap+10]]);
}
// Non-structural locator for an existing solid shelf. Never suspend by this part.
module corner(){
    linear_extrude(height=6) polygon([[0,0],[25,0],[25,6],[6,6],[6,25],[0,25]]);
}
if(part=="rail")bracket(lip);
else if(part=="stop")stop();
else if(part=="guide")guide();
else if(part=="gauge")gauge();
else if(part=="corner")corner();
