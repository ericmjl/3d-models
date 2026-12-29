# /// script
# dependencies = ["trimesh","scipy"]
# ///
import trimesh, glob

for f in glob.glob("*.stl"):
    t = trimesh.load(f)
    print(f, t.extents, t.is_volume, len(t.split(only_watertight=False)))
    parts = t.split(only_watertight=False)
    assert len(parts) == (2 if f == "fit-test.stl" else 16)
    assert all(p.is_volume and p.volume > 3500 for p in parts)
    assert max(t.extents) < 219
