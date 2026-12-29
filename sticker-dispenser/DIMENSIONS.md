# Sticker roll dimensions (estimated from photos)

These are photo estimates. Measure the real roll with calipers and put the numbers
into the top of `sticker_dispenser.scad`, then run `./build.sh`.

| Dimension | Estimate | Uncertainty | Parameter in the CAD file |
|---|---|---|---|
| Roll outer diameter (roll as photographed) | **50 mm** | ±4 mm | `roll_od` (only used for the preview roll) |
| Core inner diameter | **37.5 mm** | ±1 mm (probably the standard 38 mm / 1.5" core) | `core_id` |
| Roll width (= liner width) | **33 mm** | ±1.5 mm | `roll_width` |
| Sticker diameter | 30 mm | ±1 mm | `sticker_d` (preview only) |
| Wound thickness (core to outside) | about 5 mm | ±2 mm | none (the roll in the photos is mostly used up) |

The dispenser is sized for a roll up to `roll_od_max = 80 mm`, so a fresh, fuller
roll of the same stickers still fits. The photographed roll is nearly empty.

## How the numbers were measured

The ruler's top edge is in centimetres and the bottom edge in inches. I measured in
pixels on the full-resolution photos, using a grid overlay, and converted using the cm
ticks nearest the roll.

### Outer and core diameter: `photo5-topdown.jpg` (main source)

- **Scale.** Near the roll, the cm ticks are about 234 px apart (14 cm to 19 cm spans
  about 1170 px).
- **Outer diameter.** The roll's left side is hidden under the ruler. Its visible outline
  meets the ruler edge at y ≈ 1260 px and y ≈ 2525 px. A circle fitted through those two
  points and the right-most edge (x ≈ 1930 px) puts the centre almost exactly on the
  ruler edge, so that 1265 px chord is close to the full diameter. That is
  **5.40 cm before perspective correction**.
- **Perspective correction.** The roll stands about 33 mm tall, so its top rim is about
  3 cm closer to the camera than the ruler surface and looks too big. Looking down the
  core, both the top rim and the bottom rim are visible: the inner diameter is 965 px at
  the top rim and 855 px at the bottom rim, a ratio of about 1.13. That puts the camera
  roughly 29 cm above the mat, so the top rim is magnified about 1.11–1.12× relative to
  the ruler.
  - Corrected outer diameter: 5.40 / 1.115 ≈ **4.85 cm**.
  - Corrected core inner diameter: 4.12 / 1.115 ≈ 3.70 cm at the top rim. The bottom
    rim, which sits at ruler height, gives 855 / 234 ≈ 3.66–3.70 cm. Both agree on
    **≈ 37 mm**, which is close to the common 38.1 mm (1.5") core. I used 37.5 mm so the
    axle fins still fit if the core is on the small side.
- **Comparison with the rough reading of 5.8 cm.** The roll's left edge is under the
  ruler and the liner tail sticks out on the right, so it is easy to over-read. Even
  without perspective correction, the outline only spans 5.4 cm.

### Cross-check: `photo1.jpg` (roll standing on its side, oblique view)

- **Scale.** About 187 px/cm at the ruler's cm edge, and about 197 px/cm at the
  inch edge.
- **Outer diameter.** The outline is about 920 px wide, which is 4.9 cm at ruler scale.
  The widest part of the roll is both further back than the ruler and higher up, and
  these two effects roughly cancel. Estimate: **4.9–5.1 cm**.
- **Core inner diameter.** The top rim is about 740 px wide, so about 3.8–4.0 cm before
  correction. This is consistent with photo 5.

### Width and sticker size: `photo4.jpg` (roll facing the camera)

- **Scale.** About 182 px/cm in the displayed crop at the cm edge, which is the edge
  nearest the roll.
- **Roll width.** The roll is about 590 px wide, which is 3.24 cm at ruler scale. The roll
  face is about 1 cm behind the ruler edge, which adds 1–2%. Estimate: **≈ 33 mm**.
- **Sticker diameter.** The "YOU DID IT!" sticker is about 550 px, which is **≈ 30 mm**.
  The liner is a few mm wider than the stickers.

Photos 2 and 3 are oblique views. They were used only to check the shape of the roll
(the core interior is lined with white paper, and the stickers sit on the outside of
the liner).

## What to measure with calipers (in order of importance)

1. **Core inner diameter**, which sets `core_id`. The axle fins span `core_id − 0.8 mm`.
2. **Liner width**, which sets `roll_width`. The cheek gap is `roll_width + 2 mm`.
3. **Outer diameter of a full roll**, if it is bigger than 76 mm. In that case raise
   `roll_od_max`; the bear head and axle height grow with it.
