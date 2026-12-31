# /// script
# dependencies = ["trimesh", "networkx", "numpy", "pillow"]
# ///
"""Verify the exported files with uv run verify.py in this directory."""

from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from PIL import Image
import trimesh

kits = json.loads(Path("kits.js").read_text().split("=", 1)[1].strip().rstrip(";"))
assert len(kits) == 5
with ZipFile("trial.zip") as trial:
    wall = trial.read("1x-wall.stl")
    corner = trial.read("1x-corner.stl")
for kit in kits:
    slug = kit["name"]
    for suffix in ("", "-packed"):
        with Image.open(slug + suffix + ".webp") as image:
            assert image.size == (960, 660)
            image.verify()
    grams = 0
    count = 0
    with ZipFile(slug + ".zip") as archive:
        assert archive.read(f"{kit['walls']}x-wall.stl") == wall
        if slug in ("corner", "split"):
            assert archive.read("4x-corner.stl") == corner
        for name in archive.namelist():
            qty = int(name.split("x-")[0])
            obj = trimesh.load_mesh(BytesIO(archive.read(name)), file_type="stl")
            assert obj.is_volume and len(obj.split(only_watertight=False)) == 1, name
            assert np.allclose(obj.bounds[0], 0, atol=1e-5)
            if name.endswith("-wall.stl"):
                assert np.allclose(obj.extents, [101.8, 36, 4], atol=0.01)
            grams += obj.volume * 0.00127 * qty
            count += qty
    assert round(grams) == kit["grams"]
    assert count == kit["walls"] + kit["posts"] + 1
    print(slug, count, "parts", round(grams), "g")
