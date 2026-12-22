# /// script
# dependencies = ["trimesh","shapely>=2.1","numpy","scipy","manifold3d"]
# ///
"""Verify the exports at all four orientations and all puzzle footprints."""

from pathlib import Path
import numpy as np
import trimesh
import shapely as sh
from shapely import affinity
from build import read

bottom, middle, lid = [read(f"{name}.stl") for name in ("bottom", "middle", "tray-lid")]
for model, h in [(bottom, 14.6), (middle, 11), (lid, 4)]:
    assert np.allclose(
        model.bounding_box(), [-104.75, -104.75, 0, 104.75, 104.75, h], atol=0.001
    )
footprints = bottom.slice(1).decompose()
assert len(footprints) == 25
centres = sorted(
    (
        round((p.bounds()[0] + p.bounds()[2]) / 2),
        round((p.bounds()[1] + p.bounds()[3]) / 2),
    )
    for p in footprints
)
assert centres == [(42 * i, 42 * j) for i in range(-2, 3) for j in range(-2, 3)]
for lower, z in [(bottom, 12.4), (middle, 8.8)]:
    for upper in [middle, lid]:
        for angle in range(0, 360, 90):
            placed = upper.rotate((0, 0, angle)).translate((0, 0, z))
            assert (lower ^ placed).volume() < 1e-4
            assert (lower ^ placed.translate((0, 0, -0.05))).volume() > 1
print("25 feet on 42 mm centres, 16 seated combinations")
pocket = sh.box(-84, -84, 84, 84).buffer(3)
files = sorted(Path("../challenge").glob("*.stl"))
assert len(files) == 7
for file in files:
    if file.stem == "fit-test":
        continue
    parts = trimesh.load_mesh(file).split()
    assert len(parts) == 25
    pieces = []
    for part in parts:
        assert part.bounds[1, 2] <= 3.601
        bottomfaces = part.triangles[part.face_normals[:, 2] < -0.99, :, :2]
        footprint = sh.union_all(sh.polygons(bottomfaces))
        u, v = [int(n / (54 * 0.855)) for n in footprint.centroid.coords[0]]
        pieces.append(
            affinity.translate(
                footprint, -u * 14 * 0.855 - 85.5, -v * 14 * 0.855 - 85.5
            )
        )
    shape = sh.union_all(pieces)
    assert pocket.contains(shape)
    print(file.stem, round(pocket.boundary.distance(shape), 3), "mm to nearest wall")
