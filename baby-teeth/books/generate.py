# /// script
# requires-python = "==3.11.*"
# dependencies = ["bpy==4.3.0", "manifold3d", "trimesh", "networkx", "pillow", "numpy<2"]
# ///
"""Run uv run generate.py from baby-teeth/books. Pass 'check' to skip rendering."""
import sys
from pathlib import Path
from io import BytesIO
from math import pi
from zipfile import ZipFile, ZIP_DEFLATED
import json
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import build as studio
from build import C, M, box, circle, slab, mesh, put, mark, lettering, tooth, paper, bpy

outline=box(24,42,1.6)
shelf=slab(box(131,48,2),3)
for sign in [-1,1]:
    shelf+=slab(box(3,48,1),59).translate((sign*64,0,0))
shelf+=slab(box(129,2.5),14).translate((0,22.75,0))
shelf+=slab(box(129,2.5),10).translate((0,-22.75,0))
names=['band','slide','hinge','swing','twist']
gold='f8c162'

def buildParts(key):
    body=slab(outline,52)
    cap=slab(outline,4,52)
    turn=(180,0,0)
    if key=='band':
        cavity=box(17,23,3)
        body-=slab(cavity,21,33)
        cap+=slab(cavity.offset(-.35)-cavity.offset(-2.1),4,48)
        # A 6 mm wide track lets the elastic sit below the covers.
        inset=slab(box(22,54,1.5),6,-3).rotate((90,0,0)).translate((0,0,28))
        cut=slab(box(28,6),60,-2)-inset
        body-=cut
        cap-=cut
    if key=='slide':
        # Rails run across the spine. The lid is printed on its wide face.
        def rail(points,length):
            return slab(C(points),length,-length/2).rotate((90,0,90))
        body=slab(outline,56)-slab(circle(8.5),22,37)
        body-=rail([(-14,51),(14,51),(11,54),(11,58),(-11,58),(-11,54)],26)
        cap=rail([(-13.45,51),(13.45,51),(10.55,53.9),(10.55,55),(-10.55,55),(-10.55,53.9)],23.8)
        for x in [-8,-5,-2,1,4,7]:
            cap+=slab(box(1.3,14,.55),1,55).translate((x,0,0))
        turn=(0,0,0)
    if key=='hinge':
        # Printed lying flat. Tape wraps over the spine along the long edge.
        shape=box(42,56,1.4)
        body=slab(shape,21)-slab(box(21,24,4),17,6)
        cap=slab(shape,3,21)
        turn=(0,0,0)
    if key=='swing':
        turn=(0,0,0)
        body-=slab(circle(8.5),18,38).translate((0,-6,0))
        body-=slab(circle(1.25),14,40).translate((0,14,0))
        cap=slab(outline,4,52)-(slab(circle(1.7),6,51)+slab(circle(3.4),3,54)).translate((0,14,0))
    if key=='twist':
        # Lift 1.1 mm, then turn 90 degrees clockwise to clear the shoulders.
        # The sloping ceiling and tab backs print at 45 degrees.
        stop=M()
        for angle in [18.5,198.5]:
            stop+=slab(box(3,1.6),6,45).translate((9.65,0,0)).rotate((0,0,angle))
        track=slab(circle(10.35),2,46)
        track+=M.cylinder(2,10.35,8.35,96).translate((0,0,48))
        pocket=slab(box(20.6,4.8,.45),1.4,45)
        slots=slab(box(4.2,20.6,.45),8,46)
        body-=slab(circle(8.5),24,31)+slots+((track+pocket)-stop)
        grip=circle(10.9)
        for i in range(24):
            grip-=circle(.92).translate(studio.polar(11.42,i*pi/12))
        cap=slab(grip,4,52)
        cap+=slab(circle(8.12)-circle(6.2),6.6,45.4)
        tabs=slab(box(19.8,3.3,.4)-circle(6.2),3.4,45.4)
        slope=M.cylinder(3.6,11.4,7.8,96).translate((0,0,45.4))
        cap+=tabs ^ slope
        cap-=slab(box(14,2.4,.9),1.8,54.6)
    return body,cap,turn

def motion(key,cap,t):
    if key=='band':
        return cap.translate((max(0,t-.25)*47,0,min(t*4,1)*10))
    if key=='slide':
        return cap.translate((22*t,0,0))
    if key=='hinge':
        return cap.translate((21.35,0,-21)).rotate((0,-180*t,0)).translate((-21.35,0,21))
    if key=='swing':
        return cap.translate((0,-14,0)).rotate((0,0,100*t)).translate((0,14,0))
    angle=-90*min(1,max(0,(t-.1)/.5))
    lift=min(1,t*10)*1.1+min(1,max(0,(t-.6)/.2))*7
    return cap.rotate((0,0,angle)).translate((max(0,t-.8)*127.5,0,lift))

def upright(part):
    return part.rotate((90,0,90)).translate((-12,0,28))

def validate(key,body,cap):
    for i in range(61):
        overlap=(body ^ motion(key,cap,i/60)).volume()
        assert abs(overlap)<1e-5,(key,i,overlap)
    book=body+cap
    if key=='hinge':
        book=upright(book)
    for x in [-50,-25,0,25,50]:
        assert abs((shelf ^ book.translate((x,0,3))).volume())<1e-5
    if key=='twist':
        # Direct withdrawal, either direction from the seat and overshoot
        # past the closing stop must all encounter solid material.
        for tilt,rise in [(0,3),(-10,0),(10,0),(8,1.1)]:
            blocked=cap.rotate((0,0,tilt)).translate((0,0,rise))
            assert (body ^ blocked).volume()>.05,(tilt,rise)
        for height in [.6,.9,1.3]:
            for angle in range(0,91,3):
                moved=cap.rotate((0,0,-angle)).translate((0,0,height))
                assert (body ^ moved).volume()<.00001,(height,angle)
    print(key,'motion OK',flush=True)

def export(key,body,cap,turn):
    target=Path(key+'.zip')
    buffer=BytesIO()
    with ZipFile(buffer,'w',ZIP_DEFLATED) as archive:
        studio.archive=archive
        w=studio.part('book',body)+studio.part('cover',cap,turn=turn)
        s=studio.part('shelf',shelf)
    # Ignore timestamps when deciding whether a download changed.
    def contents(source):
        with ZipFile(source) as z:
            return {name:z.read(name) for name in z.namelist()}
    if not target.exists() or contents(target)!=contents(buffer):
        target.write_bytes(buffer.getvalue())
    return {'book':round(w,1),'shelf':round(s,1)}

def front(shape,y,z,color,x=0):
    put(slab(shape,.1).rotate((90,0,0)),color,x,y,z,edge=0)

def spine(i,hinged=False):
    # Keep the label on the main part, clear of the taped hinge.
    x=-1.5 if hinged else 0
    y=-21.03
    front(box(16,33,1),y,28,paper,x)
    front(mark(3.5),y-.11,39,colors[i],x)
    lettering('6/12/26' if i==chosen else f'Vol. {i+1}',6,x,y-.16,24,front=True)
    bpy.context.collection.objects[-1].rotation_euler.y=-np.pi/2
    for z in [6,8,47,49]:
        front(box(18,.7),y,z,gold,x)

def emblem(x,y,z,color):
    put(slab(circle(8)-circle(7.6),.1),gold,x,y,z,edge=0)
    put(slab(mark(5.5),.1),color,x,y,z,edge=0)

def group(start,xyz):
    bpy.context.view_layer.update()
    for obj in list(bpy.context.collection.objects)[start:]:
        obj.location+=studio.Vector(xyz)

def book(key,i,opened=False,flat=False):
    body,cap,turn=parts[key]
    c=colors[i]
    top=light if key!='hinge' else c
    pose=motion(key,cap,1 if opened else 0)
    if key=='hinge' and not flat:
        body,pose=upright(body),upright(pose)
    put(body,c)
    put(pose,top)
    if not flat:
        spine(i,key=='hinge')
    if key=='band':
        if opened:
            tooth(0,0,33)
        else:
            band=slab(box(23.6,55.6,2.3)-box(22,54,1.5),5,-2.5)
            put(band.rotate((90,0,0)),gold,0,0,28)
        put(slab(mark(4),.1),c,35.25 if opened else 0,-12,66 if opened else 56,edge=0)
    if key=='slide' and opened:
        tooth(0,0,37)
    if key=='hinge':
        if flat:
            if opened:
                tooth(0,0,6)
                put(slab(box(31,42,2),.1),paper,-42.7,0,21)
                lettering('My tooth',6,-42.7,6,21.13)
                lettering('6/12/26',6,-42.7,-3,21.13)
                put(slab(mark(3.5),.1),c,-42.7,-13,21.13)
                put(slab(box(12,51),.09),gold,-21.35,0,21)
            else:
                emblem(0,0,24,light)
                put(slab(box(6,51),.12),gold,-18,0,24)
                put(slab(box(7,14),.12),gold,17.5,0,24)
        else:
            put(slab(box(.1,6),51),gold,12.01,-18,2.5)
    if key=='swing':
        put(slab(circle(2.85),2), 'b2a080',0,14,54)
        put(slab(box(4,.65)+box(.65,4),.1),'4a413b',0,14,56)
        if opened:
            tooth(0,-6,38)
            emblem(19.7,17.47,56,c)
        else:
            emblem(0,-6,56,c)
    if key=='twist':
        if opened:
            tooth(0,0,31)
        for y in [-15,15]:
            put(slab(mark(2.6),.1),gold,0,y,52,edge=0)

def draw(i,view,slug):
    studio.init()
    key=names[i]
    if view=='shelf':
        put(shelf,navy)
        for j in range(5):
            start=len(bpy.context.collection.objects)
            book(key,j)
            group(start,((j-2)*25,0,3))
        studio.render(slug+'-shelf.webp',21,25)
    else:
        book(key,i,view=='open',key=='hinge')
        studio.render(slug+'-'+view+'.webp',-20 if key in ['swing','slide'] else 19,56 if key!='hinge' else 52)

def decorate(parts,heart):
    # Relief ends below the top 11 mm used by the shared fit test.
    body,cap,turn=parts
    studio.girl=heart
    emblem=mark(15.5).offset(-.55).offset(.55,quality=32)
    assert emblem.bounds()[3]+23<41
    for side in [-1,1]:
        cut=emblem.extrude(1.2,scale_top=(1.13,1.13)).translate((0,0,11.2)).rotate((90,0,90*side))
        body-=cut.translate((0,0,23))
    # The same inset polygon drives the viewer and paper cutting guide.
    shape=emblem.offset(-.55,quality=32).to_polygons()
    assert len(shape)==1
    return (body,cap,turn),np.round(shape[0],3).tolist()

Path('work').mkdir(exist_ok=True)
parts={key:buildParts(key) for key in names}
base=parts["twist"]
parts["twist"],star=decorate(base,False)
hearts,heart=decorate(base,True)
Path("motifs.js").write_text("window.coverShapes="+json.dumps([star,heart],separators=(",",":"))+"\n")
validate("twist",*hearts[:2])
mass={"twist-hearts":export("twist-hearts",*hearts)}
for key in names:
    validate(key,*parts[key][:2])
    mass[key]=export(key,*parts[key])
print(mass,flush=True)
Path('mass.js').write_text('const mass = '+json.dumps(mass,indent=2)+'\n')
if 'check' not in sys.argv:
    for chosen,key in enumerate(names):
        if sys.argv[1:] and key not in sys.argv[1:]:
            continue
        for girl in [False,True]:
            studio.girl=girl
            if key=="twist":
                parts[key]=hearts if girl else decorate(base,False)[0]
            colors=['d76182','a07cc2','e08474','a94472','9469ad'] if girl else ['27789a','278b88','d37040','4170a3','246473']
            navy,light=('7e416e','ffc6ce') if girl else ('193d59','9fe0cb')
            slug=key+('-hearts' if girl else '-stars')
            for view in ['open','closed','shelf']:
                print(slug,view,flush=True)
                draw(chosen,view,slug)
