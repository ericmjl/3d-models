# Colour-in jigsaws with curved cuts

Each STL holds one 25-piece puzzle on a single 218.6 mm square layout. The assembled picture is about 171 mm square. The six pictures in guide.png are in reading order, from pup, dino and unicorn to train, farm and ocean.

## Print a sample first

1. Import fit-test.stl in millimetres at 100%. This pair comes from the middle of the pup puzzle. Print flat as supplied, with no supports or brim. Try a 0.4 mm nozzle, 0.20 mm first and subsequent layers, three walls, five top layers and 15% infill.
2. Start with matte white PLA. In the sliced preview, add a change to black PLA at the start of layer 17 (3.4 mm displayed Z). Confirm that only the raised drawing prints black on layers 17 and 18. The white surface ends at 3.2 mm. STL files carry geometry only, so repeat this step for each plate. For a manual swap, pause before layer 17 and purge away from the pieces.
3. Let the print cool. Lower the tab into its socket from above. The designed gap is about 0.34 mm. If the bottom edges bind, check first-layer spread before printing the full puzzle. Try a child-friendly water-based paint marker on the sample and check adhesion and smudging when dry.
4. Centre a full puzzle on the bed. Check the printer's excluded areas and any purge tower in preview. If space is tight, split into objects and print in batches at the same scale.

## Play

Use the picture guide for the first round. Assemble on a tray, colour across the seams, then lift pieces apart to dry so paint cannot glue them together. For the next round hide the guide. For a group challenge, mix two puzzles and have the children sort by picture before assembling.

For ages 4–6 with adult supervision. These designs have not undergone toy safety testing. An adult should remove strings and rough edges, inspect the tabs, and discard cracked pieces. Keep away from children who mouth objects. Follow the marker's age and use instructions.

## Rebuild

From this folder run `uv run build.py` and then `uv run verify.py`. The drawings and cut patterns are generated locally. The checks cover mesh integrity, size, piece counts and assembled gaps. Physical fit and marker adhesion still need a sample print.
