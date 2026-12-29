# /// script
# dependencies = ["shapely>=2.1","trimesh","scipy"]
# ///
import trimesh, shapely

tiles = {}
for n in range(4):
    mesh = trimesh.load(f"quadrant-{n + 1}.stl")
    print(n + 1, mesh.extents)
    assert mesh.is_volume and mesh.extents[0] < 219
    parts = mesh.split(only_watertight=False)
    assert len(parts) == 25
    for p in parts:
        assert p.is_volume and p.bounds[1, 2] > 3.59
        shape = shapely.union_all(
            shapely.polygons(p.triangles[p.face_normals[:, 2] < -0.99, :, :2])
        )
        x, y = shape.centroid.coords[0]
        i = round((x / 0.8 - 20) / 54)
        j = round((236 - y / 0.8) / 54)
        assert 0 <= i < 5 and 0 <= j < 5
        tiles[i + 5 * (n % 2), j + 5 * (n // 2)] = shapely.affinity.translate(
            shape, (200 * (n % 2) - i * 14) * 0.8, (j * 14 - 200 * (n // 2)) * 0.8
        )
assert len(tiles) == 100
gaps = []
for (i, j), tile in tiles.items():
    for (u, v), other in tiles.items():
        if (u, v) <= (i, j):
            continue
        gap = tile.distance(other)
        assert gap > 0.26, (i, j, u, v, gap)
        if abs(i - u) + abs(j - v) == 1:
            assert gap < 0.36
            gaps.append(gap)
assert len(gaps) == 180
print(len(gaps), min(gaps), max(gaps))
