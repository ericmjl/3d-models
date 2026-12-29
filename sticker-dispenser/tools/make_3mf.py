# /// script
# dependencies = ["trimesh", "numpy", "networkx", "lxml"]
# ///
"""Build 3MF files from the verified STLs: one per part plus a ready-to-slice plate."""
from pathlib import Path
import trimesh

out_dir = Path(__file__).resolve().parent.parent / "out"
parts = {name: trimesh.load(out_dir / f"{name}.stl", force="mesh") for name in ["base", "axle"]}

for name, mesh in parts.items():
    mesh.export(out_dir / f"{name}.3mf")

# Plate layout: base in the middle, the spool axle beside it (both already in print orientation).
scene = trimesh.Scene()
base_max_x = parts["base"].bounds[1][0]
offsets = {"base": (0, 0), "axle": (base_max_x + 30, 10)}
for name, mesh in parts.items():
    placed = mesh.copy()
    placed.apply_translation([offsets[name][0], offsets[name][1], -placed.bounds[0][2]])
    scene.add_geometry(placed, node_name=name, geom_name=name)
scene.export(out_dir / "sticker_dispenser_plate.3mf")
print("wrote", sorted(p.name for p in out_dir.glob("*.3mf")))
