# /// script
# dependencies = ["trimesh","manifold3d","networkx","numpy"]
# ///
"""Build editable X1C projects, then slice locally to verify the print estimates."""
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from xml.etree import ElementTree as xml
import json
import subprocess
import re
import trimesh

template=Path('../../colouring-puzzles/unicorn-100/Rainbow Unicorn.3mf')
studio=Path('/Applications/BambuStudio.app/Contents/MacOS/BambuStudio')
work=Path("work").resolve()
work.mkdir(exist_ok=True)

def read(name,source="twist.zip"):
    with ZipFile(source) as archive:
        return trimesh.load_mesh(BytesIO(archive.read(f'1x-{name}.stl')),file_type='stl')

def meta(node,**pairs):
    for key,value in pairs.items():
        xml.SubElement(node,'metadata',key=key,value=str(value))

def project(name,plates):
    root=xml.Element('model',unit='millimeter',
        xmlns='http://schemas.microsoft.com/3dmanufacturing/core/2015/02',
        **{'xmlns:BambuStudio':'http://schemas.bambulab.com/package/2021'})
    xml.SubElement(root,'metadata',name='Application').text='BambuStudio-02.07.01.62'
    xml.SubElement(root,'metadata',name='BambuStudio:3mfVersion').text='1'
    resources=xml.SubElement(root,'resources')
    build=xml.SubElement(root,'build')
    cfg=xml.Element('config')
    instances=[]
    for i,(title,extruder,parts) in enumerate(plates):
        plate=xml.Element('plate')
        meta(plate,plater_id=i+1,plater_name=title,locked='false')
        instances.append(plate)
        for label,source,x,y in parts:
            ident=str(len(build)+1)
            mesh=source.copy()
            assert mesh.is_volume and len(mesh.split(only_watertight=False))==1
            mesh.apply_translation(-mesh.bounds.mean(axis=0))
            obj=xml.SubElement(resources,'object',id=ident,type='model')
            solid=xml.SubElement(obj,'mesh')
            vertices=xml.SubElement(solid,'vertices')
            for a,b,c in mesh.vertices:
                xml.SubElement(vertices,'vertex',x=str(a),y=str(b),z=str(c))
            faces=xml.SubElement(solid,'triangles')
            for a,b,c in mesh.faces:
                xml.SubElement(faces,'triangle',v1=str(a),v2=str(b),v3=str(c))
            transform=f'1 0 0 0 1 0 0 0 1 {x+i*307.2} {y} {-mesh.bounds[0,2]}'
            xml.SubElement(build,'item',objectid=ident,transform=transform,printable='1')
            obj=xml.SubElement(cfg,'object',id=ident)
            meta(obj,name=label,extruder=extruder)
            meta(xml.SubElement(obj,'part',id=ident,subtype='normal_part'),name=label)
            meta(xml.SubElement(plate,'model_instance'),object_id=ident,instance_id=0,identify_id=int(ident)+40)
    cfg.extend(instances)
    with ZipFile(template) as src,ZipFile(work/(name+'.3mf'),'w',ZIP_DEFLATED) as out:
        for f in ['[Content_Types].xml','_rels/.rels']:
            out.writestr(f,src.read(f))
        settings=json.loads(src.read('Metadata/project_settings.config'))
        assert settings['filament_colour']==['#FFFFFF','#000000']
        settings.update(enable_prime_tower='0',wall_loops='3',enable_support='0',
            brim_type='no_brim',sparse_infill_density='12%',
            different_settings_to_system=['brim_type;enable_prime_tower;sparse_infill_density;wall_loops','','',''])
        out.writestr('Metadata/project_settings.config',json.dumps(settings))
        out.writestr('3D/3dmodel.model',xml.tostring(root,encoding='UTF-8',xml_declaration=True))
        out.writestr('Metadata/model_settings.config',xml.tostring(cfg,encoding='UTF-8',xml_declaration=True))

    def contents(path):
        with ZipFile(path) as archive:
            return {n:archive.read(n) for n in archive.namelist()}
    target=Path(name+'.3mf')
    temp=work/target
    if not target.exists() or contents(temp)!=contents(target):
        target.write_bytes(temp.read_bytes())

def sliceProject(name,plates):
    target=work/(name+'-sliced.3mf')
    with (work/(name+'.log')).open('w') as log:
        subprocess.run([studio,'--debug','2','--orient','0','--arrange','0','--slice','0',
            '--export-3mf',target,name+'.3mf'],stdout=log,stderr=subprocess.STDOUT,check=True,timeout=300)
    with ZipFile(target) as z:
        estimates=[]
        settings=json.loads(z.read('Metadata/project_settings.config'))
        assert settings['layer_height']=='0.2' and settings['enable_support']=='0'
        for i,(title,extruder,parts) in enumerate(plates,1):
            prefix=f'Metadata/plate_{i}'
            info=json.loads(z.read(prefix+'.json'))
            code=z.read(prefix+'.gcode').decode()
            assert info['filament_ids']==[extruder-1],info['filament_ids']
            assert len(info['bbox_objects'])==len(parts)
            assert len(set(re.findall(r'^; start printing object, unique label id: (\d+)',code,re.M)))==len(parts)
            assert '; FEATURE: Outer wall' in code and '; FEATURE: Support' not in code
            header=code[:4000]
            grams=float(re.search(r'total filament weight \[g\] : ([\d.]+)',header)[1])
            time=re.search(r'total estimated time: ([^\n;]+)',header)[1].strip()
            print(title,time,grams)
            estimates.append({'title':title,'time':time,'grams':grams})
        return estimates

book,cap,shelf=map(read,['book','cover','shelf'])
cutter=trimesh.creation.box([32,50,20]).apply_translation([12,21,51])
collar=trimesh.boolean.intersection([book,cutter])
test=[('Fit test - black',2,[('Top 11 mm',collar,108,128),('Test cap',cap,148,128)])]
def edition(theme,book,white=False):
    bodyColor,capColor=("white","black") if white else ("black","white")
    return [
        (theme+' books and shelf - '+bodyColor,1 if white else 2,[('Shelf',shelf,128,164)]+[(f'{theme} {i+1}',book,64+i*32,96) for i in range(5)]),
        ('Caps - '+capColor,2 if white else 1,[(f'Cap {i+1}',cap,68+i*30,128) for i in range(5)])]

# Both decorations end below this shared sample.
project("quarter-turn-test",test)
sample=sliceProject("quarter-turn-test",test)
totals={}
for theme,name,source in [('Stars','quarter-turn',book),('Hearts','quarter-turn-hearts',read('book','twist-hearts.zip'))]:
    plates=edition(theme,source)
    project(name,plates)
    totals[theme.lower()]=sample+sliceProject(name,plates)
name='quarter-turn-hearts-white'
plates=edition('Hearts',read('book','twist-hearts.zip'),white=True)
project(name,plates)
totals['heartsWhite']=sample+sliceProject(name,plates)
Path('estimates.js').write_text('const estimates = '+json.dumps(totals,indent=2)+'\n')
