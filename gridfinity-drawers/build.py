# /// script
# dependencies = ["manifold3d", "trimesh", "scipy"]
# ///
"""Generate the 5 wide by 6 deep open drawers. Front is negative Y, mm."""
from pathlib import Path
import argparse
import manifold3d as m
import trimesh as tm

out = Path(__file__).resolve().parent
width, depth = 209.5, 251.5
wall, play = 7, 0.5
tray_width = width - 2 * (wall + play)
tray_depth = 244
M = m.Manifold


def block(w, d, h, x=0, y=0, z=0, r=0):
    profile = m.CrossSection.square((w - 2*r, d - 2*r), True)
    if r:
        profile = profile.offset(r, m.JoinType.Round, quality=32)
    return profile.extrude(h).translate((x,y,z))


def keys(socket=False):
    result = M()
    for x in (-101.25,101.25):
        for y in (-85,85):
            if socket:
                result += block(4,21,3.5,x,y,-1,1.6)
            else:
                result += block(3,19,2.1,x,y,-.1,1.1)
    return result


def deck(h,z):
    return block(width,depth,h,z=z,r=3.75) - block(42,50,h+2,0,-108.75,z-1,5)


def base():
    # Same tapered Gridfinity foot profile as battery-rack/rack.py.
    def ring(r,z):
        return block(34+2*r,34+2*r,.01,z=z,r=r)
    pad = (ring(.8,0)+ring(1.6,.8)).hull() + block(37.2,37.2,1.81,z=.8,r=1.6)
    pad += (ring(1.6,2.6)+ring(3.75,4.75)).hull()
    body = deck(13.25,4.75)
    for x in range(-84,85,42):
        for y in range(-105,106,42):
            if (x,y)!=(0,-105):
                body += pad.translate((x,y,0))
    # Leave a perimeter and centre rib under the first frame.
    for x in (-50,50):
        body -= block(90,191,11,x,14,8,6)
    return body + keys().translate((0,0,18))


def frame(units):
    pitch = 7*units
    outer = block(width,depth,pitch,r=3.75)
    inner = block(width-2*wall,depth+4,pitch,0,-8,4)
    notch = block(42,50,6,0,-108.75,-1,5)
    return outer - inner - notch - keys(True) + keys().translate((0,0,pitch))


def pull_guard(height):
    # Extend both rounded profiles through the lip, then trim off the front.
    # Only the two rear corners remain curved. The guard joins the lip at both ends.
    front = -tray_depth/2
    w, d, thickness, radius = 42, 28, 2, 6
    y = front + (d-radius)/2
    outer = block(w,d+radius,height,y=y,z=3,r=radius)
    inner = block(w-2*thickness,d+radius-2*thickness,height,
                  y=y,z=3,r=radius-thickness)
    return (outer - inner) ^ block(w,d,height,y=front+d/2,z=3)


def tray():
    body = block(tray_width,tray_depth,16,r=2)
    # The front retains a 2 mm thick lip, 6 mm above the 3 mm floor.
    lip_height = 6
    body -= block(tray_width-4,tray_depth-4,15,z=3)
    body -= block(tray_width-4,6,14-lip_height,y=-tray_depth/2,z=3+lip_height)
    body += pull_guard(lip_height)
    opening = block(32,16,18,0,14-tray_depth/2,-1,7.5)
    return body - opening


def save(name, solid):
    assert solid.status()==m.Error.NoError and len(solid.decompose())==1
    data = solid.to_mesh()
    mesh = tm.Trimesh(data.vert_properties[:,:3],data.tri_verts)
    assert mesh.is_volume and mesh.body_count==1 and abs(mesh.bounds[0,2])<1e-5
    path = out / (name+'.stl')
    mesh.export(path)
    check = tm.load_mesh(path)
    assert check.is_volume and check.body_count==1
    print(name,check.extents,round(check.volume/1000,1),'cm3')


def clear(a,b):
    overlap = a ^ b
    assert overlap.status()==m.Error.NoError and abs(overlap.volume())<1e-5


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('units',type=int,nargs='*',default=[11,9,7,7,5])
    units = parser.parse_args().units
    if any(u<4 or u>40 for u in units):
        parser.error('Use integer tier heights from 4 to 40 U.')
    foundation, drawer = base(),tray()
    save('base',foundation)
    save('tray',drawer)
    previous,seat = foundation,18
    for u in sorted(set(units)):
        body = frame(u)
        save(f'frame-{u}u',body)
        clear(previous,body.translate((0,0,seat)))
        clear(body,body.translate((0,0,7*u)))
        for pull in [0,1,42,115,200,244,252]:
            sliding = drawer.translate((0,-3-pull,4))
            clear(body,sliding)
            clear(body.translate((0,0,7*u)),sliding)
        previous,seat = body,7*u
    print('Assembled height without baseplate:',20+sum(units)*7,'mm')


if __name__ == '__main__':
    main()
