# /// script
# dependencies = ["manifold3d", "trimesh", "scipy"]
# ///
"""Bundle the offline viewer after npm install in this directory."""
import json
import subprocess
from rack import rack, backstop, out, seat, floor, thickness

def data(shape):
    raw = shape.to_mesh()
    return [raw.vert_properties[:,:3].astype(float).round(4).tolist(),raw.tri_verts.tolist()]

bundle = subprocess.check_output(['node_modules/.bin/esbuild','viewer.js','--bundle','--minify'],cwd=out,text=True)
parts = json.dumps([data(item) for item in (*rack(),backstop())],separators=(',',':'))
html = (out/'viewer.html').read_text().replace('/*meshes*/',parts).replace('/*bundle*/',f"const seat={seat}, floor={floor}, thickness={thickness};\n"+bundle)
(out/'assembly.html').write_text(html)
