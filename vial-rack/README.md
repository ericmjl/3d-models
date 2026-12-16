# 24-vial rack

**This prototype has no centrifuge rating.**
Matching the footprint does not establish rotor compatibility, vial strength,
or balance. For spin-down, ask the centrifuge manufacturer to confirm a
rated carrier and permitted load for the exact rotor, bucket and vial.

## Print the gauge first

1. Slice [gauge.stl](out/gauge.stl) flat as exported, holes up, without supports.
   Use the same settings and filament for both prints. A 0.2 mm layer height
   divides evenly into the floor, pocket depth and recessed lettering.
2. Try several empty, labeled vials in the 12.4, 12.6 and 12.8 mm holes.
   Look for a flat seat and easy removal without binding. Never force a vial.
3. If 12.6 mm fits best, print [rack.stl](out/rack.stl). Otherwise edit
   [rack.scad](rack.scad). For a 12 mm vial, set `diametralClearance` to
   0.4 for the smaller hole or 0.8 for the larger one. If none fit, measure
   the widest part of the labeled body, set `vialDiameter` and print a new gauge.

The model supports bodies up to 12.9 mm and holes up to 13.6 mm. Keep
the clearance at 0.3 mm or more and the total hole diameter within that limit. For a
custom gauge, subtract the body diameter from the chosen hole diameter
to get the clearance. The gauge shifts its three sizes near those limits.

The rack has four rows (A–D) and six columns (1–6) on 18 mm centers.
Each pocket has a flat floor 2.4 mm thick and a 0.7 mm entry chamfer.
The rack stands 18.4 mm tall. A 32 mm vial sits 16 mm below the rim
and extends 16 mm above it. A cap may add to the exposed height.
Set `vialHeight` to the measured overall height if that matters.

## Dimension sources

- [ANSI/SLAS 1, figure 1](https://www.slas.org/slas/assets/file/public/standards/ansi_slas_1-2004_footprintdimensions.pdf)
  gives the nominal 127.76 × 85.48 mm footprint with 3.18 mm corner radii.
  Only the outer footprint is modeled. The pitch and clearances are design choices.
- [Thermo Fisher SureSTART catalog, p. 110](https://documents.thermofisher.com/TFS-Assets/CMD/Catalogs/ct-004520-ccs-consumables-surestart-biopharma-ct004520-na-en.pdf#page=110)
  lists 6PSV9-1P as a 12 × 32 mm flat-bottom 2 mL glass screw vial.
- [Waters vial guide, p. 3](https://www.waters.com/content/dam/waters/de/library/brochures/2022/waters-brochure-WatersCertifiedVialsOrderingInformation-720007730.pdf#page=3)
  lists a 300 µL polypropylene screw vial (186009186) with the same
  outside dimensions. The ruler photos support this size but do not establish
  the catalog number, material, volume or centrifuge rating.

## Rebuild in OpenSCAD

Run from this folder with OpenSCAD on the path. Use the preview only for
visual inspection. It includes simplified example vials.

```sh
openscad --export-format binstl -D 'part="gauge"' -o out/gauge.stl rack.scad
openscad --export-format binstl -D 'part="rack"' -o out/rack.stl rack.scad
openscad -D 'part="preview"' rack.scad
```
