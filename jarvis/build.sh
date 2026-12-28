#!/bin/sh
set -eu
cd "$(dirname "$0")"
cad=${OPENSCAD:-/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD}
for part in rail stop guide gauge corner; do
  "$cad" -D "part=\"$part\"" -o "$part.stl" rails.scad
done
uv run verify.py
zip -q parts.zip *.stl rails.scad index.html parts.js build.sh verify.py
