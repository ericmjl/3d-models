#!/usr/bin/env bash
# Rebuild every printable part (STL + 3MF), the PNG previews and the viewer into ./out.
# Usage:  ./build.sh            (uses the parameters in sticker_dispenser.scad)
#         ./build.sh -D roll_width=34 -D core_id=38.1   (override parameters)
set -euo pipefail
cd "$(dirname "$0")"
OPENSCAD="${OPENSCAD:-/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD}"
SCAD=sticker_dispenser.scad
mkdir -p out

for p in base axle; do
  echo "== $p"
  "$OPENSCAD" "$@" -D "part=\"$p\"" -o "out/$p.stl" "$SCAD" 2>&1 | grep -E "ECHO|WARNING|ERROR" || true
done

echo "== previews"
common=(--imgsize=1600,1200 --colorscheme=Tomorrow --projection=p)
"$OPENSCAD" "$@" -D 'part="assembly"' "${common[@]}" --camera=0,15,45,58,0,145,430 \
  -o out/preview_assembly_front.png "$SCAD" 2>/dev/null
"$OPENSCAD" "$@" -D 'part="assembly"' "${common[@]}" --camera=0,15,45,62,0,215,430 \
  -o out/preview_assembly_peel_edge.png "$SCAD" 2>/dev/null
"$OPENSCAD" "$@" -D 'part="plate"' "${common[@]}" --camera=20,10,30,50,0,30,520 \
  -o out/preview_print_plate.png "$SCAD" 2>/dev/null
echo "== 3MF + mesh checks"
uv run tools/make_3mf.py
uv run tools/check_meshes.py
echo "== viewer"
uv run tools/build_viewer.py "$@"   # same -D overrides as the STLs
# Headless browser check + viewer screenshots. Skip with SKIP_VIEWER_CHECK=1.
# First run needs: uv run --with playwright playwright install chromium-headless-shell
if [ -z "${SKIP_VIEWER_CHECK:-}" ]; then uv run tools/check_viewer.py; fi
echo "done"
