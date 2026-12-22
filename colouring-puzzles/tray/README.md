# Stackable puzzle trays

Use puzzle-trays.3mf or the three individual STL files at 100% scale. Each tray holds one 171 mm colour-in jigsaw. The 320 mm Rainbow Unicorn is too large.

| Plate | File | Size including guides (mm) | X1 Carbon estimate | PLA |
| --- | --- | --- | --- | --- |
| 1 | bottom.stl | 209.5 × 209.5 × 14.6 | 4 h 34 min | 179 g |
| 2 | middle.stl | 209.5 × 209.5 × 11 | 2 h 44 min | 135 g |
| 3 | tray-lid.stl | 209.5 × 209.5 × 4 | 2 h 09 min | 111 g |

For one puzzle, print plates 1 and 3. For six, print plate 1 once, plate 2 five times and plate 3 once. The assembled six-puzzle stack is 60.4 mm high without a baseplate. Allow about 20 h 22 min and 964 g of PLA, excluding time between jobs.

Print flat as saved with a 0.4 mm nozzle, 0.20 mm layers, three walls, 12% infill, no brim and no supports. Let the bed cool before removing each part. Try the lid on the bottom first. Check flatness, especially across the centre of the lid and around the short bridges over the slots. Physical fit has not been tested.

The bottom has 25 Gridfinity feet spaced 42 mm apart. The bottom works on a flat table too. Magnets and hardware are unnecessary. The 174 × 174 × 5 mm pocket leaves 1.4 mm above the raised outlines. The eight guides on the rim stand 2.2 mm high and enter 2.6 mm deep slots with 0.5 mm nominal clearance per side. Each extra tray adds 8.8 mm in height.

Lower each tray straight down. Lift at the front and rear recesses. Use the side scoops to lift a puzzle piece. Keep the stack level and support the bottom with both hands. Gravity holds the stack together. The lid lifts off freely.

## Source

The foot geometry derives from Gridfinity Rebuilt by Kenneth Hodson, revision 284f018eba0fe9452ef3fa492997726c6a25e57e. See GRIDFINITY-LICENSE.txt. The upper stack interface is custom.

In the repository, run `uv run build.py` in this folder to reuse the published bottom and rebuild the middle, lid and project. To regenerate the bottom, pass the Gridfinity bin skill's 5 × 5 × 2U STL as the first argument. The script retains its lowest 6.4 mm. Run `uv run verify.py` to check the exports and the six puzzle footprints.
