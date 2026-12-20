# Two-storey battery rack · 3 × 5 Gridfinity

Both batteries fit the shorter test piece. Both shelves now use that same 179 mm spacing between the front and rear stops. The lower opening is 112 mm wide and 120 mm high. The upper guides are 102 mm apart. The rack measures 125.5 × 209.5 × 170 mm empty.

The lower frame now has split rear stops 18 mm ahead of the solid back wall. The previous 3 × 5 upper shelf still fits. No rear spacers are required. Open assembly.html and choose **Packs** for an approximate view.

## Print

Open rack-3x5.3mf in Bambu Studio. Estimates use an X1 Carbon with PLA Basic, a 0.4 mm nozzle, 0.20 mm layers, four walls and 15% infill. Keep supports and brims off.

- Plate 1 (32 g, 54 min) contains the shared depth test and headroom gauge. Skip the depth test if both packs fit the previous shorter test. The 18 mm strip checks clearance above the seated Ryobi in the original four-row rack. With the original 128 mm opening, an 18 mm gap leaves 10 mm in this version.
- Plate 2 (538 g, 9 h 45 min) contains both rack parts. Keep the saved layout with 3 mm between parts and 1 mm at each outer edge.

## Assemble and test

Align both finger openings and dry-fit the four tabs. Place the 8 Ah Ryobi below and the 7.5 Ah pack above. Check that the 6 mm front stops catch the battery shoes without pressing the releases or contacts. Lift about 7 mm to withdraw each pack. Check that the lower pack clears the shelf.

Remove both packs. Bond the shelf to all three wall tops with adhesive suitable for the filament and let it cure fully. The tabs locate the shelf but do not lock it. Use a fixed level base. Check load capacity with an equivalent inert weight and verify retention under vibration before regular use. The stops are not transport latches.

Run `uv run rack.py` and `uv run preview.py` to regenerate the meshes and viewer. Regenerate the Bambu project separately after geometry changes.
