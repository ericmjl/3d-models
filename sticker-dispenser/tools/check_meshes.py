# /// script
# dependencies = ["trimesh", "numpy", "networkx", "lxml"]
# ///
"""Check that every exported STL/3MF in ./out is a valid, watertight solid."""
from pathlib import Path
import sys
import trimesh

out_dir = Path(__file__).resolve().parent.parent / "out"
ok = True
for path in sorted(out_dir.glob("*.stl")) + sorted(out_dir.glob("*.3mf")):
    mesh = trimesh.load(path, force="mesh")
    bodies = mesh.split(only_watertight=False)
    ext = mesh.extents
    good = mesh.is_watertight and mesh.is_winding_consistent and mesh.is_volume
    ok &= good
    print(f"{path.name:12s} watertight={mesh.is_watertight} winding={mesh.is_winding_consistent} "
          f"volume_ok={mesh.is_volume} bodies={len(bodies)} faces={len(mesh.faces)} "
          f"size={ext[0]:.1f}x{ext[1]:.1f}x{ext[2]:.1f} mm vol={mesh.volume/1000:.1f} cm3 "
          f"min_z={mesh.bounds[0][2]:.2f}")
sys.exit(0 if ok else 1)
