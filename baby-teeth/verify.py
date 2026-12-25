# /// script
# dependencies = ["trimesh", "networkx", "numpy", "manifold3d", "pillow"]
# ///
from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
import numpy as np
import trimesh
from PIL import Image

for design in ['flower','smile','library','dial','cabinet']:
    for theme in ['stars','hearts']:
        slug=design+'-'+theme
        for view in ['open','closed']:
            image=Image.open(slug+'-'+view+'.webp')
            assert image.size==(1440,1050)
            image.verify()
        with ZipFile(slug+'.zip') as archive:
            parts=[]
            volume=0
            for name in archive.namelist():
                part=trimesh.load_mesh(BytesIO(archive.read(name)),file_type='stl')
                assert part.is_volume and len(part.split(only_watertight=False))==1
                volume+=int(name[0])*part.volume
                if design=='cabinet' and 'case' in name:
                    part.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[1,0,0]))
                if 'lid' in name or 'cap' in name or 'cover' in name:
                    part.apply_transform(trimesh.transformations.rotation_matrix(np.pi,[1,0,0]))
                part.apply_translation([-part.bounds.mean(0)[0],-part.bounds.mean(0)[1],-part.bounds[0,2]])
                parts.append(part)
            def check(a,b,x,y,z):
                shifted=b.copy().apply_translation([x,y,z])
                overlap=trimesh.boolean.intersection([a,shifted])
                assert abs(overlap.volume)<.001,(slug,overlap.volume)
            if design=='library':
                check(parts[0],parts[1],43.2,0,2)
                check(parts[1],parts[2],0,0,44)
            elif design=='cabinet':
                for i in range(4):
                    check(*parts,0,-3.75,2+19*i)
            else:
                check(*parts,0,0,dict(flower=13,smile=10,dial=16)[design])
            print(slug,round(volume*.00124),[p.extents.round(2) for p in parts])
