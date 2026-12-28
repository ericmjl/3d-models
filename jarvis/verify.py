# /// script
# dependencies = ["numpy", "trimesh", "scipy"]
# ///
"""Check the stock CAD exports and report solid material estimates."""
from pathlib import Path
import json
import numpy as np
import trimesh

root = Path(__file__).parent
models = {}
for name, expected in {
    "rail": (41, 31, 44), "stop": (24, 26, 32), "guide": (42, 20, 5),
    "corner": (25, 25, 6), "gauge": (27, 36, 14)
}.items():
    mesh = trimesh.load(root / f"{name}.stl")
    assert mesh.is_volume and mesh.body_count == 1 and mesh.is_watertight, name
    assert np.allclose(mesh.extents, expected) and abs(mesh.bounds[0, 2]) < 0.001, name
    models[name] = [mesh.vertices.round(5).tolist(), mesh.faces.tolist()]
    print(name, mesh.extents, round(mesh.volume * 0.00124, 1), "g solid PLA")

(root / "parts.js").write_text("const parts = " + json.dumps(models, separators=(",", ":")) + ";\n")
