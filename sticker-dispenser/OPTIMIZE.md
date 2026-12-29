# Round 2: optimize for supports and print time (keep it kid-friendly)

Eric loves the Bear Buddy design. Now challenge yourself: keep it charming for a young kid (it's for Philip, a boy, so don't lean on pink; pick a friendly non-pink palette for the previews/viewer, maybe blue/green/yellow), while minimizing support material and print time.

## Step 1: build a reliable, measured scorecard (do this first)
Use the Bambu Studio CLI: /Applications/BambuStudio.app/Contents/MacOS/BambuStudio
Eric's real setup (from his BambuStudio.conf): printer "Bambu Lab X1 Carbon 0.4 nozzle", process "0.20mm Standard @BBL X1C", filament "Bambu PLA Basic @BBL X1C". System presets live in ~/Library/Application Support/BambuStudio/system/BBL/{machine,process,filament}/ and use `inherits`, so you may need to resolve/flatten them.
Known gotchas from a quick test: slicing the raw STLs failed with "partly inside / over the boundary of the heated bed" (STLs are probably not centered on the bed; translate them or build a positioned 3MF), and --outputdir must exist before writing.
Write tools/slice_report.py (run with `uv run`; never pip install globally) that slices each part and the full plate headless and reports, per part and total: print time, total filament grams, and support material (grams or mm3 / support line length — use whatever Bambu exposes: result.json, the sliced 3MF's slice_info.config / plate metadata, or G-code ;FEATURE: Support / Support interface sections). Run it twice with support ON (tree auto, threshold 30-ish degrees, Bambu default) to show it is deterministic, and also report with supports disabled so we know the gap. Record the BASELINE numbers for the current design in OPTIMIZE_RESULTS.md before changing anything. Prove the method: explain exactly where each number comes from.

## Step 2: optimize
Before changing the design, copy the current out/ files to work/v1-baseline/ so we can compare.
Iterate on sticker_dispenser.scad to cut support material (target: zero supports for every part as printed) and print time (orientation, wall/overhang angles <= 45 degrees, chamfers instead of overhangs, bridges, shorter/thinner non-structural features, fewer separate parts if sensible, infill/wall settings only if they don't weaken it). Keep function intact: removable snap axle, hub fit (core_id 37.5, clearances +2 mm width and 0.4 mm axle), sharp peel edge, liner guide, stable base, rubber feet/weights. Keep it kid-friendly and cute. Re-measure with the scorecard after each meaningful change and keep a table of iterations.

## Step 3: deliver
- Rebuild out/ (STL, 3MF, plate 3MF, previews, viewer.html) with ./build.sh; viewer must still animate the pull/peel with no console errors; mesh checks pass.
- OPTIMIZE_RESULTS.md: baseline vs final table (time, grams, support grams per part and total), what changed and why, and before/after renders.
- Do NOT git commit or push anything; Eric will decide what to publish.
