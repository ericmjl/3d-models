// One two-level bay, dimensions in mm. All STL exports lie flat.
// Print a deck twice (turn one over) and two side frames per bay.
// Fit the test pair before committing to a frame. No load rating.
part="assembly"; // [assembly,deck,side,channel,tongue,width,link]
clearWidth=120;
run=236;
panelHeight=232;
panelThickness=6;
play=0.6; // total width and length allowance for each socket
beam=13;
seat=12;
socketDepth=18;
skin=6;
endWall=4;
frame=16;
brace=12;
deckWidth=clearWidth+2*beam;
channelWidth=panelThickness+play;
panelLength=run-2*endWall-play;
headroom=panelHeight+2*seat;
assert(beam-channelWidth>=5 && seat>=0 && play>0);
assert(panelHeight>2*(socketDepth+frame) && run>120 && clearWidth>=65);
module socket(length) {
    difference(){
        cube([beam,length,skin+seat+socketDepth]);
        translate([(beam-channelWidth)/2,endWall,skin+seat])
            cube([channelWidth,length-2*endWall,socketDepth+1]);
    }
}
// Slide the narrow waist of a bow tie across each joint, front and back.
// The outer edges of the deck remain flat on the print bed.
module key(length,extra=0){
    linear_extrude(height=length)
    offset(delta=extra)
    polygon([[-9,-4],[-2,-2],[2,-2],[9,-4],[9,4],[2,2],[-2,2],[-9,4]]);
}
module deck(){
  difference(){
    union(){
    for(x=[0,deckWidth-beam])translate([x,0,0])socket(run);
    // Continuous runners follow the direction of insertion.
    for(i=[0:3])translate([beam+i*(clearWidth-15)/3,0,0])cube([15,run,skin]);
    for(y=[0,run/2-10,run-20])translate([beam, y,0])cube([clearWidth,20,skin]);
    }
    for(x=[0,deckWidth],y=[18,run+1])translate([x,y,(skin+seat)/2]) rotate([90,0,0])key(19,0.3);
  }
}
module side(){
    length=panelLength;
    high=panelHeight;
    border=socketDepth+5;
    linear_extrude(height=panelThickness)union(){
        for(x=[0,length-frame])translate([x,0])square([frame,high]);
        for(y=[0,high-border])translate([0,y])square([length,border]);
        for(flip=[0,1])hull(){
            translate([frame/2,flip?high-border/2:border/2])circle(d=brace,$fn=24);
            translate([length-frame/2,flip?border/2:high-border/2])circle(d=brace,$fn=24);
        }
    }
}
module bay(){
    deck();
    translate([0,run,headroom+2*skin])rotate([180,0,0])deck();
    for(x=[beam/2,deckWidth-beam/2])
        translate([x-panelThickness/2,endWall+play/2,skin+seat])
        rotate([90,0,90])side();
}
if(part=="link")key(17);
else if(part=="deck")deck();
else if(part=="side")side();
else if(part=="channel")socket(44);
else if(part=="tongue")cube([44-2*endWall-play,55,panelThickness]);
else if(part=="width"){
    cube([deckWidth,18,3]);
    for(x=[0,deckWidth-beam])translate([x,0,3])cube([beam,18,14]);
}
else if(part=="assembly")bay();
