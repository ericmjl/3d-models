# /// script
# dependencies = ["trimesh", "numpy", "networkx"]
# ///
"""List down-facing surfaces that are flatter than 45 degrees (i.e. overhangs a printer
can't do unsupported without bridging), per part, grouped into connected patches.

Usage: uv run tools/overhangs.py [stl_dir]      (default: out/)
"""
import sys
from pathlib import Path

import numpy as np
import trimesh

root = Path(__file__).resolve().parent.parent
stl_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else root / "out"
for path in sorted(stl_dir.glob("*.stl")):
    m = trimesh.load(path, force="mesh")
    nz = m.face_normals[:, 2]
    zc = m.triangles_center[:, 2]
    # steeper-than-45 down-facing faces (small tolerance for faceting), off the bed
    mask = (nz < -np.cos(np.radians(45)) - 0.02) & (zc > 0.3)
    print(f"\n{path.stem}: {m.area_faces[mask].sum():.1f} mm2 of down-facing surface flatter than 45 deg")
    if mask.any():
        sub = m.submesh([np.where(mask)[0]], append=True)
        for comp in sorted(sub.split(only_watertight=False), key=lambda c: -c.area)[:15]:
            b = comp.bounds
            print(f"  z={b[0][2]:6.1f}-{b[1][2]:5.1f}  x={b[0][0]:6.1f}..{b[1][0]:6.1f}  "
                  f"y={b[0][1]:6.1f}..{b[1][1]:6.1f}  area={comp.area:7.2f} mm2")
