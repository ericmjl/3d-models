# Two-storey 40 V battery rack

Open assembly.html and select **Packs** to see the intended grip. Drag to rotate. The illustrated cases approximate the packs. They omit the electrical interfaces.

## Check before printing

Reserve three cells across and four deep (125.5 × 167.5 mm body). The empty rack is 178 mm tall. Allow about 230 mm loaded, plus hand clearance. Leave the front clear for withdrawal. The feet are plain, without magnets.

- Lower bay, 8 Ah. The label reads OP40804VNM (130658004DG9). The [Ryobi OP4080A](https://www.homedepot.com/p/320326502) has [listed dimensions](https://bigeasymart.com/product/ryobi-op4080a-40-volt-lithium-ion-8-0-ah-high-capacity-battery/) of 7.2 × 4 × 4.3 inches (183 × 102 × 109 mm, length × width × height). Check the actual case including latch and rails. Target up to 108 mm wide and 122 mm high. The opening is 112 × 128 mm.
- Upper bay, 7.5 Ah. The photos suggest about 165 × 94 × 80 mm. The label states 37 V and 277.5 Wh. Case dimensions remain estimates. Target up to 98 mm wide between the 102 mm guides. The top is open.
- Both estimates leave about 21 mm of case beyond the front edge. The front cutouts add another 27 mm of finger room. The rack supports the cases without engaging their latches.
- Slide check-112 around the widest section of the larger pack and check-102 around the smaller one. Check from both top and bottom and along the length. Keep at least 2 mm free on each side when centered. Measure height separately. The design allows 1 mm of inward error per face and at least 1 mm of sliding clearance per side at the target maximum widths. These are design allowances, not measured printer accuracy.

## Print and assemble

Open solid-wall-rack.3mf in Bambu Studio. Plate 1 contains both gauges. Plate 2 holds the lower frame feet down and the upper shelf guides up at 100% scale. The side and rear walls have no openings. The X1 Carbon estimate for plate 2 is 461 g and 8 h 18 min with PLA Basic, a 0.4 mm nozzle, 0.20 mm layers, four wall loops and 15% infill. Keep supports and brims off. The parts have 3 mm between them and 1 mm at each outer edge.

Align both finger openings. Dry-fit the four tabs into the shelf slots (0.32 mm clearance per side). Check that the shelf rests flush on all three walls and that both packs slide freely without rocking or catching. Remove the batteries. Bond the shelf along the wall tops with adhesive compatible with your filament and let it cure fully. The tabs locate the shelf but do not lock it down.

Use on a fixed, level base. The front has no restraint. Support each pack as you withdraw it. Check stability and shelf sag with an equivalent inert weight before loading. No physical fit or load test has been performed.

Run `uv run rack.py` to rebuild and validate the STLs, then `uv run preview.py` to refresh the viewer.
