#!/bin/sh
set -eu
cd "$(dirname "$0")"
cad=${OPENSCAD:-/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD}
for p in width link channel tongue side deck; do
  "$cad" --hardwarnings -D "part=\"$p\"" -o "$p.stl" rack.scad
done
uv run verify.py
zip -q rack.zip rack.scad deck.stl side.stl channel.stl tongue.stl width.stl link.stl verify.py build.sh models.js index.html
