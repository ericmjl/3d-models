---
name: bambu-print
description: Slice STL files for Eric’s Bambu Lab X1 Carbon, check Home Assistant and AMS readiness, and send an approved PLA print. Use for requests such as print that in black, prepare a plate, check my printer, or open a model in Bambu Studio (he may say “bambu labs”).
---

Use absolute paths in place of DIR below. Run locally on Eric's Mac on his home network. The scripts use Bambu Studio, uv, the paired X1C and the Home Assistant credential through 1Password. Never display credentials.

## Check rotation and clearance on every plate

Before handing off a print-ready project or requesting print approval, slice the final saved placement with the intended printer and plate settings. Auto-arrange can change rotation. A successful slice alone does not establish clearance.

1. In first-layer Preview, check every part, brim, skirt and support against the actual startup extrusion lines (purge, prime and calibration), bed edges and exclusion zones. Include the X1C front-left cutter area. Check the full model against the printable volume too.
2. If anything overlaps, keep the intended face down, try a 90° turn around Z and shift the part away from the affected area. Save the corrected placement, re-slice and recheck every affected plate. Repeat after any change to placement or settings. If clearance is uncertain, stop before printing and explain what remains unchecked.
3. Report the closest clearance you verified. For the six drawer plates, rotating 90° and moving 9 mm rearward put the nearest first layer at Y = 32.25 mm. Startup lines reached Y = 12 mm and the corner exclusion extended to Y = 28 mm. These are example measurements, not defaults for other jobs.

## Prepare and print

For printer access, keep the Home Assistant API base URL (including the trailing `/api/`) and 1Password references in `~/.config/bambu-print/settings.json` under `api`, `vault` and `item`. Never store the token in this file. Opening a model and slicing locally need no printer credentials.

1. Identify the actual printable parts and their orientation. Exclude preview props. Use one trusted, flat, print-oriented STL per part. For the Chemistrie holder use gridfinity-1x4x4u.stl and chemistrie-guide.stl. This workflow supports a single plate, 0.4 mm nozzle, 0.20 mm Standard, Bambu PLA Basic and one AMS color. Review overhangs and part spacing. For other materials, complex supports or multicolor jobs, use Bambu Studio for preparation instead.
2. Run `uv run DIR/scripts/printer.py check`. Match the requested color to a loaded tray. Use the first matching tray if several match. Confirm the physical build surface with Eric if unknown. Do not assume an idle printer has an empty bed.
3. From a local output folder run `uv run DIR/scripts/plate.py --bed 'Textured PEI Plate' part1.stl part2.stl` using the actual bed and files. Smooth PEI uses 'High Temp Plate'. Check the slicer output and warnings. Complete the rotation and clearance check above on the final slice before running `plan`. Use only a freshly generated plate from this script. Run `uv run DIR/scripts/printer.py plan --job FILE --slot 3 --color 000000 --bed 'Textured PEI Plate'` with the selected values to get the approval key. This reads status without sending the file.
4. Before starting, present the parts, estimated time and grams, printer, bed, AMS slot and color. Ask Eric to confirm this job and that the correct plate is installed and clear. Wait for an explicit yes. If blocked, report the reason and stop before transfer. Never bypass an alert. A connectivity test with `printer.py probe` logs in without writing.
5. Only after confirmation for the unchanged job run `uv run DIR/scripts/printer.py start --job FILE --slot 3 --color 000000 --bed 'Textured PEI Plate' --confirm APPROVAL_KEY` with the approved values. Slot numbers are 1–4. Use six hex digits without #. The script verifies the transfer, checks readiness again and requests a single print via Home Assistant. Never retry an ambiguous request. Run `printer.py check` to check the current task and state (nonzero exit while busy or blocked) before reporting a print started. A .requested file prevents duplicate starts. Never remove it to retry. If the printer or job changed, get fresh approval.

## Opening an existing model in Bambu Studio

For "open my latest model" requests (Eric phrases it as "open my … in Bambu Studio"), locate the model, open it, and verify. Opening an existing file for inspection needs no slicing or approval. If preparing or correcting a plate for printing, check rotation and clearance as above before opening the revised project.

1. Models live in `~/github/3d-models/<project>/out/*.stl`. Eric names models by what they are, not by project name. Map by geometry: a "24-well plate" is the 4-row × 6-column vial rack, `vial-rack/out/rack.stl`. Confirm the match against the project README.
2. If nothing matches locally, check git freshness on `~/github/3d-models` before concluding the model does not exist: `git fetch origin`, list remote branches, `git log origin/main -3`. Local absence alone is not proof; Eric expects this check ("you may need to pull latest changes").
3. Open with `open -a BambuStudio <file.stl>`, sleep 3, then verify with `pgrep -lf BambuStudio.app`. Surface the README's print guidance with the model (for the vial rack: print `out/gauge.stl` first as a test fit; print the rack only if the 12.6 mm hole fits).
