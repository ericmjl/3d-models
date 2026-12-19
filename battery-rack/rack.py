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
gap, floor, thickness = 128, 8, 8
seat = floor + gap
play = .32
pins = [(s * 59.375, y) for s in [-1,1] for y in [-47,59]]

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
    return part - block(46,64,30,0,-89,-1,16)

def diamond(x,y,z,half,rear=False):
    hole = M.cube((24,half*2**.5,half*2**.5),True).rotate((45,0,0))
    return hole.rotate((0,0,90 if rear else 0)).translate((x,y,z))

def rack():
    pad = foot()
    base = block(125.5,167.5,floor-4.75,0,0,4.75,3.75)
    for x in (-42,0,42):
        for y in (-63,-21,21,63):
            base += pad.translate((x,y,0))
    base = notch(base)
    top = notch(block(125.5,167.5,thickness,0,0,0,3.75))
    for sign in (-1,1):
        w = 62.75-lower_width/2
        x = sign*(62.75-w/2)
        wall = block(w,143,gap,x,9,floor,2)
        for y in (-25,42):
            wall -= diamond(x,y,floor+gap/2,29)
        base += wall
        w = 62.75-upper_width/2
        top += block(w,145,32,sign*(62.75-w/2),9,thickness,3)
        # Split stops leave the middle of the connector end open.
        top += block(25,7,34,sign*38.5,63.5,thickness,2)
    base += block(124,5,gap,0,80.5,floor,2)-diamond(0,80,floor+gap/2,48,True)
    for x,y in pins:
        base += block(3.6,20,7.6,x,y,seat,1)
        top -= block(3.6+2*play,20+2*play,50,x,y,-1,1+play)
    return base,top

def gauge(width):
    part = block(125.5,12,2,0,0,0,2)
    w = (125.5-width)/2
    for s in [-1,1]:
        part += block(w,12,49,s*(width+w)/2,0,2,2)
    return part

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
    # Reserve 1 mm inward print error per wall and 1 mm per horizontal face.
    # Larger pack nominal 101.6 x 109.22, smaller estimated 94 x 80 (W x H).
    for opening,maximum in [(lower_width,108),(upper_width,98)]:
        assert opening - 2 >= maximum + 2  # still 1 mm sliding room per side
    assert gap - 2 >= 122 + 4
    for w,h,stop,z in [(108,122,78,floor),(98,86,60,seat+thickness)]:
        sweep = block(w,400,h,0,stop-200,z)
        assert ((base+assembly)^sweep).volume()<1e-5
    save('lower',base)
    save('upper',top)
    save('check-112',gauge(lower_width))
    save('check-102',gauge(upper_width))
