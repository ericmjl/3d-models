# /// script
# dependencies = []
# ///
"""Where does Bambu put support? For a sliced G-code, find the top of every support
column (the surface it holds up) and group them, in model (CAD) coordinates.

Usage: uv run tools/support_tops.py plate_1.gcode <bed_x_minus_model_x> <bed_y_minus_model_y>
(the offsets are bed_min - model_min; tools/slice_report.py --keep keeps the G-code)."""
import collections
import math
import sys

gcode, ox, oy = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
cell = 2.0
top = {}
grams = collections.defaultdict(float)
feat, z, x, y = None, 0.0, 0.0, 0.0
for line in open(gcode):
    if line.startswith("; FEATURE: "):
        feat = line[11:].strip(); continue
    if line.startswith("; Z_HEIGHT: "):
        z = float(line[12:]); continue
    if not line.startswith(("G1 ", "G2 ", "G3 ")):
        continue
    e, moved = None, False
    for t in line.split()[1:]:
        if t[0] == "X": x, moved = float(t[1:]), True
        elif t[0] == "Y": y, moved = float(t[1:]), True
        elif t[0] == "E": e = float(t[1:])
    if e and e > 0 and moved and feat and feat.startswith("Support"):
        k = (round((x - ox) / cell), round((y - oy) / cell))
        top[k] = max(top.get(k, 0), z)
        grams[k] += e * math.pi * 0.875 ** 2 * 1.26 / 1000
# group cells by their top z (the supported surface sits ~0.2-0.4 mm above)
groups = collections.defaultdict(list)
for k, zt in top.items():
    groups[round(zt)].append(k)
print(f"total support {sum(grams.values()):.2f} g")
for zt in sorted(groups):
    ks = groups[zt]
    xs = [k[0] * cell for k in ks]; ys = [k[1] * cell for k in ks]
    g = sum(grams[k] for k in ks)
    print(f"tops at z~{zt:3d}: {len(ks):4d} cells  x {min(xs):6.0f}..{max(xs):5.0f}  y {min(ys):6.0f}..{max(ys):5.0f}  {g:.2f} g (column total)")
