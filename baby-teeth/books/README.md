# Little library closures

The [quarter-turn book](https://ericmjl.github.io/3d-models/baby-teeth/books/twist.html) is the final design. Use the cap and book from the same release. The original prototype has a different tab height.

Print `quarter-turn-test.3mf` first. It includes the upper 11 mm of a book and a complete cap, both in black. With the groove pointing front to back, drop in the tabs and turn left a quarter turn. Let the tabs settle into the pockets. The cap should resist a straight pull and a gentle twist. Lift about 1 mm, turn right and remove. Try this five times with no tooth. The recesses rely on gravity, so store upright.

Choose `quarter-turn.3mf` for Stars or `quarter-turn-hearts.3mf` for Hearts. Both versions have a 0.8 mm recess on each side of every book. The cap, shelf and fit sample are identical. Each file contains a black shelf and five black books on plate 1 and five white caps on plate 2. For white Hearts books and a white shelf on plate 1 with black caps on plate 2, open [quarter-turn-hearts-white.3mf](quarter-turn-hearts-white.3mf). Print four sets for 20 teeth. These are editable X1 Carbon projects. Slice for the installed plate and filament before printing. The website prints a sheet of 20 spine labels and ten optional contrasting cover stickers.

## Rebuild

Run these commands from `baby-teeth/books`. The generator imports the rendering helpers in the parent directory. The optional offline reference renders use Blender Cycles on Metal and the macOS Bradley Hand font.

- `uv run generate.py check` rebuilds all six ZIPs, the cover sticker outlines and the mass estimates without rendering. The generator checks for interference at 61 positions per opening motion and tests the shelf fit. The quarter-turn tests check for blocked rotation when seated, interference with a straight 3 mm lift, and free rotation after lifting 0.6, 0.9 or 1.3 mm.
- `uv run project.py` reads `twist.zip` and `twist-hearts.zip`, builds both editions and the shared test project and uses Bambu Studio on macOS to verify the toolpaths and write `estimates.js`. It reuses the two PLA filament profiles in the repository’s Rainbow Unicorn project. Sliced files stay in the ignored work directory.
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
