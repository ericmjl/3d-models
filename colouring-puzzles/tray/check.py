# /// script
# dependencies = ["shapely>=2.1"]
# ///
"""Check nominal rigid profiles in the illustrated section, in mm."""

from math import hypot
from shapely import Polygon, box, affinity, Point

pitch = 12
pivot = (4.5, 7.8)
barrel = 2.05
arm = Polygon([(-1, 0), (1.5, 0), (1.5, 8.5), (-3.8, 8.5), (-3.8, 6.9), (-1, 6.9)])
sweep = [
    affinity.translate(affinity.rotate(arm, -step / 10, origin=(0, 0)), *pivot)
    for step in range(881)
]
assert pitch - barrel - hypot(8.5, 3.8) > 0.6
for offset in [-0.4, 0, 0.4]:
    ledge = Polygon([(offset, 12), (offset, 14.4), (offset + 2.4, 14.4)])
    wall = box(-7, 12, offset, 24)
    hinge = Point(4.5 + offset, 19.8).buffer(barrel)
    for obstacle in [ledge, wall, hinge]:
        gap = min(a.distance(obstacle) for a in sweep)
        assert gap > 0.29, (offset, gap)
    assert offset + 2.4 - (4.5 - 3.8) >= 1.29
    assert sweep[-1].bounds[0] > offset + 2.4
print(
    "Hook clears ledge, wall and upper pivot in 881 positions at each of three offsets."
)
