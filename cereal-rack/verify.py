# /// script
# dependencies = ["trimesh","scipy","numpy","manifold3d"]
# ///
"""Check stock STL exports, connection fits and estimated material."""
import numpy as np
import trimesh
from pathlib import Path
import json

root = Path(__file__).parent
sizes = dict(link=(18,8,17),deck=(146,236,36),side=(227.4,232,6),width=(146,18,17),
             tongue=(35.4,55,6),channel=(13,44,36))
models = {}
for name, size in sizes.items():
    mesh = trimesh.load(root / (name+".stl"))
    assert mesh.is_volume and mesh.is_watertight and mesh.body_count == 1, name
    assert np.allclose(mesh.extents, size) and abs(mesh.bounds[0,2])<0.001, name
    models[name] = [mesh.vertices.round(4).tolist(), mesh.faces.tolist(), round(mesh.volume*0.00124,1)]
    print(name, mesh.extents, models[name][2], "g at solid PLA density")
(root/"models.js").write_text("const meshes="+json.dumps(models,separators=(",",":"))+";\n")

# Check a joined pair and slide a full lid-sized rectangular proxy through both.
def place(name, xyz, axes=np.eye(3)):
    part = trimesh.load(root / (name+".stl"))
    matrix = np.eye(4)
    matrix[:3,:3] = axes
    matrix[:3,3] = xyz
    return part.apply_transform(matrix)

items = []
for x in [0,146]:
    items += [place("deck",[x,0,0]),place("deck",[x,236,268],np.diag([1,-1,-1]))]
    for offset in [3.5,136.5]:
        items.append(place("side",[x+offset,4.3,18],[[0,0,1],[1,0,0],[0,1,0]]))
    for z in [6,268]:
        items.append(trimesh.creation.box([115,500,244]).apply_translation([x+73,-10,z+122]))
for z in [9,259]:
    for y in [17,236]:
        items.append(place("link",[146,y,z],[[1,0,0],[0,0,-1],[0,1,0]]))
for i,a in enumerate(items):
    for j,b in enumerate(items[:i]):
        if np.all(np.minimum(a.bounds[1], b.bounds[1])-np.maximum(a.bounds[0], b.bounds[0])>1e-5):
            overlap = trimesh.boolean.intersection([a,b],engine="manifold")
            assert abs(overlap.volume)<0.001, (i,j,overlap.volume)
print("No overlap in the two-bay test or extraction path.")
