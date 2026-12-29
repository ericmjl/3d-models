# /// script
# dependencies = ["trimesh", "numpy"]
# ///
"""Build out/viewer.html: inject the CAD parameters and the exported STLs (as compact
binary STL, base64) and the "Get the files" download list into tools/viewer_template.html,
so the page works from file://.

Usage: uv run tools/build_viewer.py [-D name=value ...]"""
import base64
import io
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import trimesh

root = Path(__file__).resolve().parent.parent
openscad = os.environ.get("OPENSCAD", "/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD")

with tempfile.TemporaryDirectory() as tmp:
    echo_file = Path(tmp) / "params.echo"
    # extra command-line args (e.g. -D roll_width=34) are passed straight to OpenSCAD
    subprocess.run([openscad, *sys.argv[1:], "-D", 'part="none"', "-o", str(echo_file),
                    str(root / "sticker_dispenser.scad")], check=True, capture_output=True)
    echo_text = echo_file.read_text()
match = re.search(r"VIEWER_PARAMS = (\[.*\])", echo_text)
params = dict(json.loads(match.group(1)))

out = root / "out"
# The printable parts are whatever STLs build.sh produced (base first), so the viewer
# and its download list never name a part that no longer exists.
parts = sorted((p.stem for p in out.glob("*.stl")), key=lambda n: (n != "base", n))

stl_b64 = {}
for name in parts:
    mesh = trimesh.load(out / f"{name}.stl", force="mesh")
    buf = io.BytesIO()
    mesh.export(buf, file_type="stl")   # binary STL
    stl_b64[name] = base64.b64encode(buf.getvalue()).decode("ascii")

html = (root / "tools" / "viewer_template.html").read_text()
html = html.replace("/*PARAMS*/{}", json.dumps(params))
html = html.replace("/*STL_DATA*/{}", json.dumps(stl_b64))


def size_text(path):
    n = path.stat().st_size
    return f"{n / 1e6:.1f} MB" if n >= 1e6 else f"{max(1, round(n / 1e3))} KB"


FRIENDLY = {"base": ("🐻", "Bear base"), "axle": ("🌼", "Spool axle")}
MIME = {"3mf": "model/3mf", "stl": "model/stl"}
downloads = []
plate = out / "sticker_dispenser_plate.3mf"
if plate.exists():
    downloads.append({"file": plate.name, "kind": "3mf", "mime": MIME["3mf"], "part": "plate",
                      "label": "Whole print plate", "icon": "🖨️", "group": "Ready to print",
                      "main": True, "size": size_text(plate)})
for kind, group in [("3mf", "Single parts · 3MF"), ("stl", "Single parts · STL")]:
    for name in parts:
        path = out / f"{name}.{kind}"
        if path.exists():
            icon, label = FRIENDLY.get(name, ("📦", name.replace("_", " ").capitalize()))
            downloads.append({"file": path.name, "kind": kind, "mime": MIME[kind], "part": name,
                              "label": label, "icon": icon, "group": group, "main": False,
                              "size": size_text(path)})
html = html.replace("/*DOWNLOADS*/[]", json.dumps(downloads, ensure_ascii=False))
(root / "out" / "viewer.html").write_text(html)
print(f"wrote out/viewer.html ({len(html) / 1e6:.2f} MB); downloads: {[d['file'] for d in downloads]}")
