# Two-storey battery rack · 3 × 5

The four-row prototype left the packs sticking out. They moved forward under vibration. This revision adds 42 mm of depth and a pair of 6 mm stops around each finger opening. The solid frame and upper shelf must both be replaced. The old width gauges still apply.

Open assembly.html and select **Packs** to see the estimated cases at the rear stops without spacers. The flat shoes are simplified. Physical retention depends on the actual underside of each pack.

## Check the fit before printing the rack

The project rack-3x5.3mf uses an X1 Carbon with PLA Basic, 0.4 mm nozzle, 0.20 mm layers, four walls and 15% infill. Print at 100% with supports and brims off.

1. Check the existing rack first. With the Ryobi seated, measure from its highest point to the shelf underside, or bridge the wall tops with a straightedge clear of the tabs. Look for at least 18 mm. Plate 1 includes a 70 × 18 × 2 mm strip to use on edge. The 128 mm opening is now 120 mm. A 20 mm original gap leaves about 12 mm, including 7 mm to lift over the stops.
2. Plate 1 (79 g, 1 h 54 min) checks depth and retention. Set the two thin bases on a level table. The long one with a continuous back is for the 8 Ah Ryobi OP40804VNM. The shorter one with split stops is for the 7.5 Ah pack. Center each battery with its indicator facing the finger cutout. These samples do not reproduce the full walls or ceiling.
3. Seat each pack flat. Slide it gently forward without lifting. Both stops should catch solid plastic on the shoe before the case crosses the front edge. Check that no stop presses a release or touches a contact. Lift about 7 mm and pull out. Repeat slightly off center. If a pack rides over the stops, rocks, binds or sticks out, pause before printing plate 2.
4. Measure the free travel. Try equal spacers at the left and right rear contact points, away from electrical contacts. Use 0, 2, 10 or 12 mm per side (stack 10 and 2 for 12). Temporarily tape them to the rear wall. Keep at least 2 mm play and check that the face stays inside the tray. For a nominal 14 mm of travel, 12 mm spacers leave 2 mm. Repeat the vibration check on a low surface while guarding the pack. Keep the spacers for the final rack.

## Assemble

Plate 2 (529 g, 9 h 31 min) holds both parts. Keep the saved layout with 3 mm between parts and 1 mm along the outside edges. The 125.5 × 209.5 × 170 mm empty rack has plain Gridfinity feet. Allow extra height for the upper pack and lifting.

Align the finger openings and dry-fit the four tabs. The lower opening is 112 mm wide with 197 mm between stops. The upper guides are 102 mm apart with 179 mm between stops. The 32 mm finger opening reaches approximately 53 mm into each shelf. Test both packs and spacers before bonding. Remove the batteries. Bond the chosen spacers to the back stops and the shelf to all three wall tops with adhesive suitable for your filament. Allow full cure. The tabs locate the shelf but do not lock it.

Use a fixed, level base and support the pack during removal. The stops are not transport latches. Test with an equivalent inert load first. Fit, vibration resistance and strength still need physical verification.

Run `uv run rack.py` and `uv run preview.py` to regenerate the meshes and viewer. Regenerate the Bambu project separately after geometry changes.
