Design a 3D-printable dispenser for a roll of round stickers (a sticker roll, like tape: stickers on a paper backing liner wound around a cardboard core).

Reference photos are in ./photos (photo1-4.jpg). A ruler is in each shot; the TOP edge is in centimeters, the bottom in inches. The roll sits slightly behind the ruler, so correct for perspective. Measure the roll's outer diameter, core inner diameter, and roll width from the photos and write your estimates (with uncertainty) into DIMENSIONS.md. Make every key dimension a named parameter at the top of the CAD file so it's easy to adjust after the user measures with calipers. Add sensible clearances (roll width + ~2 mm, axle ~0.4 mm clearance).

Dispenser requirements:
- Roll spins freely on an axle/spindle through the core (removable or snap-in so the roll can be swapped).
- The liner feeds out over a lip/edge so that pulling the liner peels the next sticker off (a peel edge: a sharp-ish bend so the sticker separates from the backing), with a slot/guide that keeps the liner aligned.
- Stable, weighted-looking base so it doesn't tip when you pull; printable on an FDM printer (user has a Bambu printer; Bambu Studio and Orca are installed) without supports where possible. Split into parts if that prints better.
- Make it look nice and friendly (it's for kids' reward stickers).

Tooling: OpenSCAD is at /Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD (CLI). You can also use Python via `uv` (e.g. build123d or CadQuery) if you prefer. Export STL (and 3MF if easy) for each printable part into ./out.

Deliverable 2: an interactive HTML page ./out/viewer.html (self-contained or loading three.js from a CDN, loading the exported STLs via relative paths or embedded) that renders the dispenser in 3D with orbit controls, includes a simplified model of the sticker roll and liner path, and ANIMATES how the sticker is pulled out: roll rotates, liner travels over the peel edge, a sticker separates and lifts off. Include a play/pause button and a slider to scrub the animation, plus a toggle to show/hide the roll. Also render 2-3 static PNG preview images into ./out (OpenSCAD --render -o x.png, or headless browser screenshot of the viewer).

Verify: STLs are manifold/valid, the viewer loads without console errors (check with a headless browser if available, e.g. `npx playwright` ), and write a short README.md summarising parts, print settings, and assumed dimensions. Work autonomously; don't ask questions.
