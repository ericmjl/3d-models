# Adjustable two-storey rack · 3 × 5 Gridfinity

Open assembly.html for the animated tour. Select Adjust to preview each setting. The empty rack measures 125.5 × 209.5 × 178 mm with the stops installed. The lower opening is 112 mm wide and 128 mm high. The upper guides are 102 mm apart.

## Print in Bambu Studio

Open rack-3x5.3mf. Estimates use an X1 Carbon with PLA Basic, a 0.4 mm nozzle, 0.20 mm layers, four walls and 15% infill. Keep supports and brims off.

1. Plate 1 (39 g, 1 h) includes both required stops, a test strip and an optional gauge. Print stop.stl twice if using individual files. The flat backs go against the bed. Press each stop into matching slots on the strip. The contact pads face the battery. The ribbed pegs should seat fully by hand, resist a gentle upward tug and come out with a deliberate straight pull. Try several cycles. If either stop rocks, slips out or needs force, pause before printing the rack. The test strip checks peg fit only.
2. The lower opening matches the original four-row rack. Hold the optional gauge on edge above the seated Ryobi to check for 18 mm of clearance. Allow at least 10 mm to lift the pack over the front lips.
3. Plate 2 (543 g, 9 h 47 min) includes the frame and shelf. Keep the saved layout with 3 mm between the parts and 1 mm at each outer edge. Both shelves need the new sockets. The earlier fixed stops cannot be adjusted.

## Set the depth

Count slot pairs from the front. The seven positions give 159, 164, 169, 174, **179**, 184 and 189 mm between stops. Start at the fifth pair for both packs. Both fit a fixed test piece at this spacing. The adjustable mechanism has not yet been physically tested.

Install the lower stop first. Seat both pegs in the same row with the recessed tie toward the rear. Fit the upper shelf over the four tabs with the finger openings aligned. Install the upper stop. Dry-fit each battery and confirm the stops touch the housing clear of the contacts and release. Check that the front lips catch the battery shoe and the case stays behind the tray edge. Lift about 7 mm over the 6 mm lips and support the pack while pulling it out.

Remove the batteries. Bond only the shelf to the three wall tops using adhesive suitable for your filament. Let it cure fully. To adjust later, empty the bay, grip both pads, lift straight up until both pegs clear, move to a matching pair and press down. The lower stop is accessible through the front. Never glue the stops.

Use a fixed level base. Test with an inert load and check for movement under vibration before regular use. The friction ribs can wear. These stops are not transport latches.

Run `uv run rack.py` for mesh and clearance checks. Run `npm ci` and `uv run preview.py` to rebuild the offline viewer. Regenerate the Bambu project separately after geometry changes.
