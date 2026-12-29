# Round 2 results: zero supports, 30% faster print

**Goal (OPTIMIZE.md):** keep Bear Buddy charming for Philip and fully functional, while
cutting support material (target: zero) and print time.

**Outcome:** zero support on every part. The plate prints 1 h 11 min faster (−30%) and
uses 36 g less filament (−24%). There is one fewer part, and the palette is now
blue / yellow / green.

## Baseline vs final

All numbers are from Bambu Studio 02.07.01.62, sliced headless with your setup:
X1 Carbon 0.4 nozzle, "0.20mm Standard @BBL X1C", Bambu PLA Basic. Supports are on
(tree(auto), threshold 30°) unless the row says otherwise.

| Part | Baseline time | Baseline filament | Baseline support | Final time | Final filament | Final support |
|---|---|---|---|---|---|---|
| base | 3h25m32s | 132.41 g | **5.03 g** (15m39s) | **2h34m56s** | **108.00 g** | **0 g** |
| axle | 0h20m58s | 3.96 g | 0 g | 0h22m09s (now includes the hub's job) | 7.16 g | 0 g |
| hub | 0h25m49s | 14.90 g | 0 g | merged into the axle | | |
| **full plate** | **3h59m51s** | **151.10 g** | **5.03 g** | **2h48m53s** | **115.07 g** | **0 g** |
| full plate, supports off | 3h34m48s | 146.07 g | (unprintable as-is: coin-pocket ceilings) | 2h48m31s | 115.07 g | 0 g |

Changes on the full plate:

| Comparison | Change |
|---|---|
| Print time vs baseline with supports | −1h10m58s (−29.6%) |
| Print time vs baseline with supports off | −46m17s (−21.5%) |
| Filament | −36.03 g (−23.8%) |
| Support | −5.03 g (−100%) |
| Number of parts | 3 → 2 |

## How the numbers are measured (`tools/slice_report.py`)

The script runs the Bambu Studio CLI once per part, and once for all parts on one plate.

**Presets.** It flattens the three system presets from
`~/Library/Application Support/BambuStudio/system/BBL/`, following each `inherits`
chain parent-first with the child overriding, then passes them with
`--load-settings` / `--load-filaments`. Two process variants are written:
`enable_support=1, support_type=tree(auto), support_threshold_angle=30`, and
`enable_support=0`.

**CLI gotchas, and what I did about them.**
- *Off-bed error.* `--arrange 1 --orient 0` centres each part on the bed without
  rotating it, which fixes the "outside the plate" error from raw STLs.
- *Output paths.* `--export-3mf` must be a bare filename because Bambu joins it onto
  `--outputdir`, and the output directory must already exist.

**Where each number comes from:**

| Number | Source | Cross-check |
|---|---|---|
| Print time | `result.json` → `sliced_plates[0].total_predication` (what the printer shows, including start G-code) | `prediction` in the sliced 3MF's `Metadata/slice_info.config`. They match to the second. |
| Filament grams | `result.json` → `filaments[0].total_used_g` | `weight` in `slice_info.config`, and the G-code header `; total filament weight [g]`. All three match. |
| Support grams | G-code: sum of E on extrusion moves that travel in XY inside `; FEATURE: Support` and `; FEATURE: Support interface`, × π·0.875² mm² × 1.26 g/cm³ | Bambu's own `total_used_g − main_used_g`. Both gave 5.03 g for the baseline. |
| Support time | `result.json` → `feature_type_times["Support"] + ["Support interface"]` | |

One correction during development: my first version of the support-gram count also
counted the de-retraction primes after travel moves (`G1 E.8` with no XY motion) and
reported 11.8 g. Each prime is cancelled by a matching retraction, so it deposits
nothing. Excluding them gives 5.03 g, which matches Bambu's own figure exactly.

**Repeatability.** I ran the support-on slices twice for both the baseline and the
final design. Filament and support grams were bit-identical. Bambu's time estimate
jitters by a few seconds between runs (multithreaded slicing), at most 19 s on a 4 h
plate (0.13%). The script reports this spread instead of claiming exact equality.

**Locating supports.** `tools/support_tops.py` takes a sliced G-code and finds the top
of every support column, which shows the surface each one holds up, in model
coordinates. The baseline's 5.03 g broke down as:

| Where | Support |
|---|---|
| The four coin-pocket ceilings and the foot recesses (25 mm round flat ceilings at z = 1–6) | 3.41 g |
| Tiny 0.4 mm ledges around the snap slot, left by my stepped cheek "chamfer", reached by long tree trunks from the bed | 1.27 g |
| The flat undersides of the keeper bar and guide bar (35 mm bridges), and the snap-slit ceilings | 0.35 g |

**Test pieces.** Before redesigning, I sliced small test pieces (`work/coupons/`) to
learn what Bambu's default tree(auto) supports actually do:

| Feature | Support |
|---|---|
| Flat 25 mm round or square ceiling | 0.8–1.0 g |
| 45° cone ceiling that still has a 12.8 mm flat top | 0.24 g |
| Flat-bottomed 35 mm bar | 0.96 g |
| **Same bar with a 45° V underside** | **0 g** |
| 1 mm-deep deboss on a vertical wall | 0 g |

## Iterations

Times and filament with supports on. The base columns are the base alone; the plate
columns are all parts together.

| # | Change | Base time | Base filament | Base support | Plate time | Plate filament | Plate support |
|---|---|---|---|---|---|---|---|
| v1 | Baseline (round 1) | 3h25m32s | 132.41 g | 5.03 g | 3h59m51s | 151.10 g | 5.03 g |
| v2a | True 45° cheek chamfer, V-bottom bars, 45° snap slits, weight bay moved to an open top under the roll, cone ceilings on the foot recesses | 3h01m22s | 128.33 g | 1.91 g | 3h35m31s | 147.02 g | 1.91 g |
| v2 | Snap tine flipped to grow up from a root (it had been hanging from above, so its tip started as a floating island) | 2h53m29s | 126.50 g | **0** | 3h27m18s | 145.19 g | **0** |
| E1 | v2 + `base_back` 14→6 | 2h49m56s | 123.41 g | 0 | | | |
| E2 | v2 + `base_w` 92→84 | 2h49m05s | 121.40 g | 0 | | | |
| E3 | v2 + `cheek_t` 6→5 | 2h52m11s | 124.48 g | 0 | | | |
| E4 | v2 + `base_h` 12→10, bay 7→6 mm | 2h48m20s | 120.60 g | 0 | | | |
| E5 | v2 + lower head: `head_margin` 8→6, ears at 42° | 2h48m14s | 123.35 g | 0 | | | |
| E6 | v2 + E1–E5 together | 2h35m41s | 108.20 g | 0 | | | |
| proto | Cheeks printed flat and bolted to a low body (rejected) | body 1h26m51s + 2 × cheek 38m24s ≈ 2h44m | | 0 | | | |
| v3 | E6 + hub merged into the axle as six 45°-chamfered fins | 2h35m41s | 108.20 g | 0 | (axle alone 22m09s, 7.16 g) | | |
| **final** | v3 + bear-face deboss with 45° ceilings | **2h34m56s** | **108.00 g** | **0** | **2h48m53s** | **115.07 g** | **0** |

The flat-cheek prototype was rejected because a flat cheek is mostly top and bottom
solid layers (8 of its 30 layers), so it saved only about 10 minutes. It would also have
added joints between the cheeks and the base, which a child could work loose.

## What changed and why

1. **Coin pockets became an open-top weight bay.** This was the biggest support item
   (3.41 g).
   - **Why the old pockets needed support.** A flat 25 mm ceiling is supported by
     Bambu's default settings. A support-free 45° ceiling over a 25 mm coin needs about
     12 mm of height above the coins, which a 10–12 mm base can't provide.
   - **The new bay.** It is 31 × 78 × 6 mm, sits between the cheeks under the roll, and
     needs no support. It holds 9 quarters (about 50 g, against 12 before). Glue the
     coins in.
   - **Foot recesses.** They keep their 1 mm seat for the bumper, with a 45° cone above
     it instead of a flat ceiling.
2. **Cheek chamfer.** The stepped chamfer (three 0.4 mm offset layers) left horizontal
   ledges, and tree supports climbed from the bed to reach them. It is now a true 45°
   chamfer. Each convex piece of the outline (head-and-body, ears, ear junctions) is
   hulled with its inset copy. The slot is no longer chamfered.
3. **Snap tine.** v1's tine hung down from its root. Every layer at its free bottom end
   starts in mid-air, and a slicer must support a floating island like that at any
   slope.
   - **The fix.** The tine now grows up from a root 10 mm below the axle seat, and the
     bump sits near its free top end.
   - **The slit.** The slit that frees the top slopes down-outward at 45°, so the
     material above it is connected below.
   - **Stiffness.** A beam estimate gives about 6.6 N to click the axle in with a 5 mm
     cheek and 0.5 mm interference (v1: about 8 N).
4. **Keeper bar and guide bar.** Their flat 35 mm undersides became 45° V undersides.
   The liner still passes under the keeper bar's point (2.6 mm gap) and wraps the guide
   bar's rear face and V.
5. **Bear-face deboss.** Each feature's recess slides down by its depth as it goes in,
   so the ceilings are at 45°. Bambu didn't support these 1 mm ceilings anyway, but the
   brief asked for ≤45° everywhere, and `tools/overhangs.py` now finds no flatter
   surface.
6. **The hub merged into the axle.** Six radial fins (Ø36.7 = `core_id − 0.8`) fill the
   core, and their lower ends rise at 45° from the rod. One 22-minute part replaces two
   parts totalling 47 minutes.
   - The axle and roll now turn together, and the Ø10 journals turn in the 10.4 mm
     slots, so the 0.4 mm axle clearance is unchanged.
   - Swapping a roll is the same: pull the axle out of the snaps and slide the core off.
7. **Size trims.** Each trim was measured on its own (E1–E5) before combining:
   - base 92 → 84 mm wide, 14 → 6 mm behind the head, 12 → 10 mm thick;
   - cheeks 6 → 5 mm;
   - bear head about 4 mm lower.

   Together these cut 18 min and 18 g from the base. Stability:
   - **Footprint.** At 84 × 148 mm it is still 1.9× the cheek span.
   - **Tipping.** Pulling the liner forward at the 10 mm-high front edge would take
     about 8 N to tip the empty dispenser, 12 N with a 50 g roll, and 15 N with the
     roll plus 50 g of coins. These use the mesh's centre of mass at y = 23 mm, which
     treats the part as solid, so they are approximate. Peeling a sticker takes about
     1 N.
   - **Sliding.** Friction is the limit, not tipping. With rubber feet (μ ≈ 0.8) it
     takes 0.9–1.7 N to slide the dispenser, so the feet and the weight bay matter.
8. **Palette.** Pink is gone:
   - sky-blue bear and base, sunshine-yellow axle;
   - green buttons, marker dot and pull arrow in the viewer;
   - blue / yellow / green sparkles;
   - the pink "GREAT!" sticker is now orange.

**Unchanged, as the brief requires:**
- the removable snap axle;
- the core fit (`core_id` 37.5, 0.4 mm clearance);
- the cheek gap (roll width + 2 mm) and the 0.4 mm journal clearance;
- the sharp 45° peel edge;
- the liner guide (keeper bar + guide bar, about 125° wrap at the edge);
- the rubber-feet recesses and the weight bay;
- the 80 mm roll capacity.

**Not changed:** process settings. All numbers use the stock profile, so they are
what you'd see in Bambu Studio.

## Before / after

| | Before (round 1) | After (round 2) |
|---|---|---|
| Assembly | ![before](docs/optimize/before_assembly.png) | ![after](docs/optimize/after_assembly.png) |
| Viewer | ![before](docs/optimize/before_viewer.png) | ![after](docs/optimize/after_viewer.png) |
| Print plate | ![before](docs/optimize/before_plate.png) | ![after](docs/optimize/after_plate.png) |

These PNGs are on disk in `docs/optimize/`, but the repo's `.gitignore` has `*.png`, so
they won't be published unless that rule changes. The round-1 STLs, 3MFs, previews and
viewer are kept in `work/v1-baseline/`, which is also ignored.

## Reproduce

```sh
./build.sh                                                   # rebuild out/
uv run tools/slice_report.py --runs 2                        # final scorecard (supports on x2, off x1)
uv run tools/slice_report.py --stl-dir work/v1-baseline --parts base,axle,hub,plate --runs 2   # baseline
uv run tools/overhangs.py                                    # 45-degree check on out/*.stl
```

## Not verified (needs a real print)

- The snap force and how the axle feels when it clicks in.
- The fin fit in a real core: measure `core_id` first.
- Whether the liner slides smoothly around the V of the guide bar. If it drags, a
  0.5 mm round on the V tip (`guide_bar_profile2d`) is the first thing to try. It is
  small enough that Bambu's small-overhang filter should still leave it unsupported,
  but slice it to confirm.
- The peel action itself.
