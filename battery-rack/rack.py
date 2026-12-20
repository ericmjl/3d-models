# /// script
# dependencies = ["manifold3d", "trimesh", "scipy"]
# ///
"""Run uv run rack.py. Front is negative Y. Dimensions in mm."""
from pathlib import Path
import manifold3d as m
import trimesh as tm

out = Path(__file__).parent
M = m.Manifold
lower_width, upper_width = 112, 102
gap, floor, thickness = 120, 8, 8
seat = floor + gap
play = .32
pins = [(s * 59.375, y) for s in [-1,1] for y in [-52,80]]

def block(w,d,h,x,y,z,r=0):
    shape = m.CrossSection.square((w-2*r,d-2*r),True)
    if r:
        shape = shape.offset(r,m.JoinType.Round,quality=32)
    return shape.extrude(h).translate((x,y,z))

def foot():
    def ring(r,z):
        return block(34+2*r,34+2*r,.01,0,0,z,r)
    return (ring(.8,0) + ring(1.6,.8)).hull() + (
        block(37.2,37.2,1.81,0,0,.8,1.6) +
        (ring(1.6,2.6)+ring(3.75,4.75)).hull())

def notch(part):
    return part - block(32,72,30,0,-88,-1,12)

lip_height = 6
front_stop = -98
rear_stop = 81

def lips(z):
    # A flat inside face catches the two edges of the battery shoe.
    return sum((block(29,6,lip_height,sign*30.5,front_stop-3,z,1)
                for sign in [-1,1]), M())

depths = range(159,190,5)
bar_depth = 7.5
peg_y = bar_depth - 1.5

def sockets(part,z):
    for depth in depths:
        for x in (-38,38):
            if z == floor:
                # Require a skin under each blind socket, including near foot seams.
                skin = block(16.4,3.5,.8,x,front_stop+depth+peg_y,z-5.2)
                assert (skin-part).volume() < 1e-5
            part -= block(16.4,3.5,4.7,x,front_stop+depth+peg_y,z-4.4)
    return part

def backstop(rib=.32):
    # A recessed tie leaves the center of the connector end clear above 9 mm.
    bar = block(90,3,9,0,bar_depth-1.5,0)
    for sign in (-1,1):
        x = 38*sign
        bar += block(24,bar_depth,34,x,bar_depth/2,0)
        bar += block(16,3,4.0,x,peg_y,-4.0)
        # Tapered entry, with 0.12 mm nominal interference at each end.
        for side in (-1,1):
            edge = x+8*side
            root = block(.4,3,2.1,edge+side*(rib-.2),peg_y,-2.8)
            tip = block(.4,3,.1,edge-side*.5,peg_y,-4.0)
            bar += (root+tip).hull()
    return bar

def print_stop():
    return backstop().rotate((-90,0,0)).translate((0,-15,bar_depth))

def coupon():
    return sockets(block(100,40,6.8,0,81,0,2),6.8)

def rack():
    pad = foot()
    base = block(125.5,209.5,floor-4.75,0,0,4.75,3.75)
    for x in (-42,0,42):
        for y in (-84,-42,0,42,84):
            base += pad.translate((x,y,0))
    base = notch(base)
    top = notch(block(125.5,209.5,thickness,0,0,0,3.75))
    for sign in (-1,1):
        w = 62.75-lower_width/2
        x = sign*(62.75-w/2)
        wall = block(w,174,gap,x,14.5,floor,2)
        base += wall
        w = 62.75-upper_width/2
        top += block(w,174,32,sign*(62.75-w/2),14.5,thickness,3)
    base = sockets(base,floor)
    top = sockets(top,thickness)
    base += block(124,5,gap,0,101.5,floor,2)
    for x,y in pins:
        base += block(3.6,20,7.6,x,y,seat,1)
        top -= block(3.6+2*play,20+2*play,50,x,y,-1,1+play)
    return base+lips(floor),top+lips(thickness)

def save(name,solid):
    assert solid.status()==m.Error.NoError
    raw = solid.to_mesh()
    mesh = tm.Trimesh(raw.vert_properties[:,:3],raw.tri_verts)
    mesh.apply_translation([128,128,0])
    mesh.export(out / (name+'.stl'))
    check = tm.load(out / (name+'.stl'))
    assert check.is_volume and check.body_count==1
    print(name,check.extents,round(check.volume/1000),'cc')

if __name__ == '__main__':
    base,top = rack()
    assembly = top.translate((0,0,seat))
    assert (base ^ assembly).volume()<1e-5
    for depth in depths:
        for deck,z in [(base,floor),(top,thickness),(coupon(),6.8)]:
            for lift_mm in [0,2,5,10]:
                # Only the compressible locating ribs may overlap.
                fit = backstop().translate((0,front_stop+depth,z+lift_mm))
                assert (deck ^ fit).volume() < 6
                core = backstop(0).translate((0,front_stop+depth,z+lift_mm))
                assert (deck ^ core).volume() < 1e-5
    for z in (floor,seat+thickness):
        assembly += backstop().translate((0,rear_stop,z))
    # Reserve 1 mm inward print error per wall and 1 mm per horizontal face.
    # Larger pack nominal 101.6 x 109.22, smaller estimated 94 x 80 (W x H).
    for opening,maximum in [(lower_width,108),(upper_width,98)]:
        assert opening - 2 >= maximum + 2  # still 1 mm sliding room per side
    lift = lip_height + 1
    stop = rear_stop
    assert stop-front_stop == 179
    for w,h,d,z in [(108,110,182.88,floor),(98,86,165,seat+thickness)]:
        # The case can extend over the lip. The shoe is shorter than the case.
        shoe_length = d-6
        assert gap >= h + lift + 3
        assert stop-shoe_length >= front_stop+2
        sweep = block(w,400,h,0,stop-200,z+lift)
        drop = block(w,d,h+lift-15,0,stop-d/2,z+15)
        drop += block(54,shoe_length,15+lift,0,stop-shoe_length/2,z)
        assert ((base+assembly)^block(80,1,10,0,stop+.5,z)).volume()>0
        assert ((base+assembly) ^ (sweep+drop)).volume()<1e-5
        # Check nominal flat shoe against each stop even with lateral play.
        for x in (-6,0,6):
            shoe = block(54,20,12,x,front_stop+9,z)
            assert ((base+assembly)^shoe).volume()>50
    save('lower',base)
    save('upper',top)
    save('stop',print_stop())
    save('socket-test',coupon())
    save('headroom',block(18,70,2,0,0,0,1))
