# /// script
# requires-python = "==3.11.*"
# dependencies = ["bpy==4.3.0", "manifold3d", "trimesh", "networkx", "pillow", "numpy<2"]
# ///
"""Run with uv run build.py from this folder. Optional arguments select designs 1–5."""
import math, sys, json, zipfile
from pathlib import Path
import bpy, trimesh
import numpy as np
from mathutils import Vector
from manifold3d import CrossSection as C, Manifold as M
from math import cos, sin, pi, radians
from PIL import Image

def circle(r):
    return C.circle(r,96)

def box(w,d,r=0):
    rect=C.square((w-2*r,d-2*r),True)
    return rect.offset(r,quality=48) if r else rect

def slab(shape,h,z=0):
    return shape.extrude(h).translate((0,0,z))

def polar(r,a):
    return r*cos(a),r*sin(a)

def mark(r):
    if girl:
        return C([(r*sin(a)**3,r*(13*cos(a)-5*cos(2*a)-2*cos(3*a)-cos(4*a)+2)/16)
                  for a in np.linspace(2*pi,0,96,endpoint=False)])
    return C([polar(r if i%2==0 else .49*r,pi/2+i*pi/5) for i in range(10)])

def mesh(body):
    raw=body.to_mesh()
    return trimesh.Trimesh(raw.vert_properties[:,:3],raw.tri_verts)

def part(name,body,n=1,turn=(0,0,0)):
    geo=mesh(body.rotate(turn))
    assert geo.is_volume and len(geo.split(only_watertight=False))==1, name
    geo.apply_translation(-geo.bounds[0])
    archive.writestr(f'{n}x-{name}.stl',geo.export(file_type='stl'))
    return n*geo.volume*.00124

def material(color):
    if color not in mats:
        mat=bpy.data.materials.new(color)
        mat.use_nodes=True
        shader=mat.node_tree.nodes['Principled BSDF']
        shader.inputs['Base Color'].default_value=tuple(((int(color[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1,)
        shader.inputs['Roughness'].default_value=.57
        mats[color]=mat
    return mats[color]

def put(body,color,x=0,y=0,z=0,angle=0,edge=.28):
    geo=mesh(body)
    data=bpy.data.meshes.new('part')
    data.from_pydata(geo.vertices.tolist(),[],geo.faces.tolist())
    obj=bpy.data.objects.new('piece',data)
    bpy.context.collection.objects.link(obj)
    obj.location=(x,y,z)
    obj.rotation_euler.z=angle
    obj.data.materials.append(material(color))
    if edge:
        mod=obj.modifiers.new('edge','BEVEL')
        mod.width=edge
        mod.segments=3
        mod.harden_normals=True
    return obj

def lettering(s,size,x,y,z,angle=0,front=False):
    curve=bpy.data.curves.new('ink','FONT')
    curve.body=s
    curve.font=font
    curve.size=size
    curve.align_x=curve.align_y='CENTER'
    obj=bpy.data.objects.new('label',curve)
    bpy.context.collection.objects.link(obj)
    obj.location=(x,y,z)
    obj.rotation_euler=(pi/2 if front else 0,0,angle)
    curve.materials.append(material('25334b'))

def tooth(x,y,z):
    # A stylised crown for scale, excluded from print parts.
    body=M.sphere(4,40).scale((1.05,.92,1))
    for a in range(4):
        u,v=polar(2,pi/4+a*pi/2)
        body+=M.sphere(2.5,32).translate((u,v,2.1))
    for u in [-1.7,1.7]:
        body+=M.sphere(1.7,32).scale((1,1.3,1.7)).translate((u,0,-2.6))
    obj=put(body,'fff9e9',x,y,z+5.5,.32,0)
    for face in obj.data.polygons:
        face.use_smooth=True

def init():
    global mats,font
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mats={}
    font=bpy.data.fonts.load('/System/Library/Fonts/Supplemental/Bradley Hand Bold.ttf')

def render(path,az,el):
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    prefs=bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type='METAL'
    for device in prefs.get_devices_for_type('METAL'):
        device.use=device.type=='METAL'
    scene.cycles.device='GPU'
    scene.cycles.samples=12
    scene.cycles.use_denoising=True
    scene.render.resolution_x=1440
    scene.render.resolution_y=1050
    scene.render.resolution_percentage=100
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.world=bpy.data.worlds.new('studio')
    scene.world.color=(.62,.63,.68)
    bpy.context.view_layer.update()
    direction=Vector((sin(radians(az))*cos(radians(el)),-cos(radians(az))*cos(radians(el)),sin(radians(el))))
    rot=direction.to_track_quat('Z','Y')
    points=[rot.inverted()@(obj.matrix_world@v.co) for obj in scene.objects if obj.type=='MESH' for v in obj.data.vertices]
    low,high=np.min(points,axis=0),np.max(points,axis=0)
    width=max((high-low)[:2]*[1,1440/1050])*1.24
    center=rot@Vector((low+high)/2)
    bpy.ops.object.camera_add(location=center+direction*width*3)
    cam=scene.camera=bpy.context.object
    cam.rotation_euler=rot.to_euler()
    cam.data.type='ORTHO'
    cam.data.ortho_scale=width
    cam.data.clip_end=width*10
    bpy.ops.mesh.primitive_plane_add(size=width*12,location=(0,0,-.03))
    bpy.context.object.data.materials.append(material('f6eee4'))
    for xyz,power,size in [((-.65,-.5,1.1),23,.72),((.45,.7,.85),10,.6)]:
        bpy.ops.object.light_add(type='AREA',location=Vector(xyz)*width)
        lamp=bpy.context.object
        lamp.rotation_euler=Vector(xyz).to_track_quat('Z','Y').to_euler()
        lamp.data.energy=power*width**2
        lamp.data.shape='DISK'
        lamp.data.size=size*width
    scene.render.filepath=str(Path('work/render.png').resolve())
    bpy.ops.render.render(write_still=True)
    Image.open(scene.render.filepath).convert('RGB').save(path,quality=91)

def stamp(x,y,z,r,color):
    put(slab(mark(r),.12),color,x,y,z,edge=0)

def flower():
    outline=circle(18)
    for i in range(10):
        a=i*pi/5
        petal=circle(6.6) if girl else box(12,9,1.6).rotate(i*36)
        outline+=petal.translate(polar(18,a))
    base=slab(outline-circle(11),16)+slab(circle(13),2)
    lid=slab(outline,3)+slab(circle(10.65)-circle(8.8),3,-3)
    weight=part('pot',base)+part('lid',lid,turn=(180,0,0))
    x=26 if opened else 0
    put(base,primary,-x)
    if opened:
        tooth(-x,0,2)
    z=3 if opened else 16
    put(lid,light,x,0,z)
    put(slab(circle(15),.14),paper,x,0,z+3)
    stamp(x,6,z+3.14,3.7,accent)
    lettering(date,5.6,x,-2,z+3.2)
    return weight,14,54

def smile():
    base=slab(circle(72),16)
    lid=slab(circle(74.2),2.4)+slab(circle(74.2)-circle(72.35),6,-6)
    x=77 if opened else 0
    for i in range(20):
        a=pi*(.05+(i%10)/10)*(1 if i<10 else -1)
        u,v=polar(60,a)
        base-=slab(circle(8.5),16,2).translate((u,v,0))
        h,k=polar(46,a)
        put(slab(circle(5),.1),paper,h-x,k,16)
        lettering(str(i+1),5.7,h-x,k,16.14)
        if opened and i==14:
            tooth(u-x,v,2)
    put(base,primary,-x)
    stamp(-x,0,16,23,light)
    z=6 if opened else 16
    put(lid,light,x,0,z)
    put(slab(box(83,101,5),.14),paper,x,0,z+2.4)
    for i in range(20):
        u=x-20+40*(i//10)
        v=33-8.4*(i%10)
        lettering(str(i+1),4.7,u-14,v,z+2.58)
        put(slab(box(26,.22),.04),'a7a5a5',u+4,v-3,z+2.54,edge=0)
        if i==14:
            lettering(date,5.4,u+4,v,z+2.6)
    stamp(x,43,z+2.54,4.5,accent)
    return part('tray',base)+part('cover',lid,turn=(180,0,0)),6 if opened else 18,58

def library():
    book=box(21,38,2)
    body=slab(book,49)-slab(circle(8.5),21,29)
    cap=slab(book,4)+slab(circle(8.15)-circle(6.4),5,-5)
    rack=slab(box(114,44,4),14)-slab(box(109,39.5,2),14,2)
    put(rack,primary)
    for i,c in enumerate(palette):
        out=opened and i==4
        x,y,z=(79,-15,0) if out else ((i-2)*21.6,0,2)
        put(body,c,x,y,z)
        put(slab(box(15,31,1),.16).rotate((90,0,0)),paper,x,y-19,z+26)
        # Vertical spine text, with a motif above it.
        lettering(date if i==4 else str(i+1),5.7,x,y-19.2,z+25,front=True)
        obj=bpy.context.collection.objects[-1]
        if i==4:
            obj.rotation_euler.y=-pi/2
        put(slab(mark(3.2),.14).rotate((90,0,0)),primary,x,y-19.17,z+36)
        if out:
            tooth(x,y,z+29)
            put(cap,c,x+27,y,5)
        else:
            put(cap,c,x,y,z+49)
    return part('shelf',rack)+part('volume',body,5)+part('cap',cap,5,(180,0,0)),24,36

def dial():
    base=slab(circle(56),16)-slab(circle(1.25),13,5)
    disk=slab(circle(41.5)-circle(1.7),2.4)-slab(circle(8.5),4,-1).translate((0,-32,0))
    for i in range(11):
        a=-pi/2+i*2*pi/11
        u,v=polar(32,a)
        x,y=polar(48.5,a)
        if i:
            base-=slab(circle(8.5),16,2).translate((u,v,0))
            put(slab(box(22,10,2),.12),paper,x,y,16,a+pi/2)
            lettering(date if i==1 else str(i),5.1,x,y,16.16,a+pi/2)
            if i==1 and opened:
                tooth(u,v,2)
        else:
            stamp(x,y,16,4,light)
    put(base,primary)
    angle=2*pi/11 if opened else 0
    put(disk,light,0,0,16,angle)
    for i in range(11):
        x,y=polar(19,i*2*pi/11+angle-pi/2)
        stamp(x,y,18.4,4.3,accent if i==0 else paper)
    put(slab(circle(3),2.1),'8d8c8a',0,0,18.4)
    put(slab(box(4,.8)+box(.8,4),.1),'43413f',0,0,20.5)
    return part('wheel',base)+part('selector',disk),14,58

def cabinet():
    shell=slab(box(110,30,2),78)
    drawer=slab(box(105,27,1),16)
    for j in range(5):
        drawer-=slab(circle(8.5),15,2).translate(((j-2)*20,0,0))
    # Proud front leaves a lip to grip at each end.
    drawer+=slab(box(116,4,1),16).translate((0,-15,0))
    for i,c in enumerate(palette[:4]):
        z=2+i*19
        shell-=slab(box(106,30),17,z).translate((0,-2,0))
        y=-23 if opened and i==2 else -2
        put(drawer,c,0,y,z)
        for j in range(5):
            x=(j-2)*20
            put(slab(box(18,9,1),.14).rotate((90,0,0)),paper,x,y-17,z+8)
            lettering(date if i==2 and j==2 else str(1+i*5+j),4.6,x,y-17.2,z+8,front=True)
        if opened and i==2:
            tooth(0,y,z+2)
    put(shell,primary)
    for x in [-36,-18,0,18,36]:
        stamp(x,0,78,7,accent if x==0 else light)
    return part('case',shell,1,(-90,0,0))+part('drawer',drawer,4),22,31

paper='fff5d9'
date='6/12/26'
if __name__=="__main__":
    Path('work').mkdir(exist_ok=True)
    for index,design in enumerate([flower,smile,library,dial,cabinet],1):
        if sys.argv[1:] and str(index) not in sys.argv[1:]:
            continue
        for girl in [False,True]:
            palette=['ec8490','ffb797','f3cb56','a9cac3','bc93d4'] if girl else ['78c8bf','6c9ac4','ffbd52','ee7355','73c2d4']
            primary,light,accent=('914e82','ff9caa','dd436e') if girl else ('235277','5bc5c1','fb913a')
            name=design.__name__+('-hearts' if girl else '-stars')
            for opened in [True,False]:
                init()
                with zipfile.ZipFile(name+'.zip','w',zipfile.ZIP_DEFLATED) as archive:
                    weight,az,el=design()
                print(name,round(weight),flush=True)
                render(name+('-open' if opened else '-closed')+'.webp',az,el)
