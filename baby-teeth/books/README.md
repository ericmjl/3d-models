# Little library closures

Run these commands from `baby-teeth/books`. The generator imports the rendering helpers in the parent directory. The optional offline reference renders use Blender Cycles on Metal and the macOS Bradley Hand font.

- `uv run generate.py check` rebuilds all five ZIPs and the mass estimates without rendering. The generator checks for interference at 61 positions per opening motion and tests the shelf fit. It also tests that lifting the turned cap by 1 mm meets resistance from the ledge.
- `uv run generate.py` also renders 30 reference views. The live pages use interactive 3D exclusively. Supply a design name to render only that design.
- `uv run verify.py` checks archived solids, controls, print scale and mobile and desktop layouts. It uses Playwright Chromium 1.57 with local files routed in memory.
- The viewer reads the printable STL files from the ZIP over HTTP. Its matte black and white materials are approximations. Labels, example teeth, elastic, seals and the screw are display elements. Select Printed parts only to hide them. If a print orientation changes, update the corresponding transformation in `motion.js`.

Rebuild the browser bundle with dependencies isolated under the ignored work directory.

```sh
mkdir -p work/js
npm install --prefix "$PWD/work/js" --no-audit --no-fund three@0.180.0 esbuild@0.25.12 fflate@0.8.2
NODE_PATH="$PWD/work/js/node_modules" work/js/node_modules/.bin/esbuild motion.js --bundle --minify --outfile=motion.bundle.js
sed -i '' 's/[[:blank:]]*$//' motion.bundle.js
cat work/js/node_modules/{three,fflate}/LICENSE > LICENSES.txt
```

Clearance checks assume rigid printed parts at nominal dimensions. They cannot predict friction, tape life, stray filament or wear. Test an empty book before storing a tooth.
