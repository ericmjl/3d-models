# /// script
# dependencies = ["trimesh","scipy","shapely"]
# ///
import trimesh, glob
import shapely

for f in glob.glob("*.stl"):
    t = trimesh.load(f)
    print(f, t.extents, t.is_volume, len(t.split(only_watertight=False)))
    parts = t.split(only_watertight=False)
    assert len(parts) == (2 if f == "fit-test.stl" else 25)
    assert all(p.is_volume and p.volume > 2600 for p in parts)
    assert max(t.extents) < 219
    if len(parts) == 25:
        assembled = []
        for part in parts:
            bottom = part.triangles[part.face_normals[:, 2] < -0.99, :, :2]
            footprint = shapely.union_all(shapely.polygons(bottom))
            assert footprint.geom_type == "Polygon"
            col, row = [int(n / (54 * 0.855)) for n in footprint.centroid.coords[0]]
            assembled.append(
                shapely.affinity.translate(
                    footprint, -col * 14 * 0.855, -row * 14 * 0.855
                )
            )
        gaps = [p.distance(q) for i, p in enumerate(assembled) for q in assembled[:i]]
        print("Minimum assembled gap (mm)", min(gaps))
        assert min(gaps) > 0.27 and sum(g < 0.4 for g in gaps) == 40
