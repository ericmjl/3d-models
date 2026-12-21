# /// script
# dependencies = ["shapely>=2.1","manifold3d","svgpathtools","numpy","pillow"]
# ///
from shapely.geometry import Point, LineString, Polygon, box
from shapely import affinity
from svgpathtools import parse_path
import manifold3d as m
import numpy as np
from PIL import Image, ImageDraw
import math, random, struct
from pathlib import Path


def draw(shape, fill=False, width=1.5):
    global ink
    if isinstance(shape, Polygon):
        ink = ink.difference(shape).union(
            shape if fill else shape.boundary.buffer(width / 2)
        )
    else:
        ink = ink.union(shape.buffer(width / 2))


def path(data, fill=False):
    for sub in parse_path(data).continuous_subpaths():
        pts = [
            (z.real, z.imag)
            for seg in sub
            for z in [
                seg.point(t)
                for t in np.linspace(
                    0, 1, 2 if seg.__class__.__name__ == "Line" else 23
                )
            ]
        ]
        draw(Polygon(pts).buffer(0) if sub.isclosed() else LineString(pts), fill)


def oval(x, y, r, h=None, fill=False):
    draw(affinity.scale(Point(x, y).buffer(1), r, h or r), fill)


def rect(x, y, w, h, r=2):
    draw(box(x + r, y + r, x + w - r, y + h - r).buffer(r))


def eye(x, y, r=4):
    oval(x, y, r, r * 1.25, True)
    global ink
    ink = ink.difference(Point(x - r * 0.26, y - r * 0.39).buffer(r * 0.32))


def star(x, y, r):
    draw(
        Polygon(
            [
                (
                    x + math.sin(i * math.pi / 5) * r * (1 if i % 2 == 0 else 0.48),
                    y - math.cos(i * math.pi / 5) * r * (1 if i % 2 == 0 else 0.48),
                )
                for i in range(10)
            ]
        ).buffer(0.65)
    )


def sky():
    oval(163, 32, 14)
    for i in range(10):
        a = i * math.pi / 5
        draw(
            LineString(
                [(163 + r * math.cos(a), 32 + r * math.sin(a)) for r in (19, 24)]
            )
        )
    path("M18 44 C4 43 8 26 21 28 C24 9 49 10 52 26 C67 20 77 43 60 44 Z")


def flower(x, y):
    for i in range(5):
        a = i * math.pi * 0.4
        oval(x + 6 * math.sin(a), y + 6 * math.cos(a), 4)
    oval(x, y, 3.5)


def dino():
    sky()
    path("M5 152 Q50 132 105 150 T195 145")
    for x, y in [(79, 60), (87, 80), (101, 91), (120, 93), (139, 99), (156, 109)]:
        path(f"M{x - 10} {y + 12} q7 -36 21 -20 l-3 24 Z")
    rect(69, 134, 21, 39, 6)
    rect(116, 137, 21, 37, 6)
    path(
        "M48 91 C49 113 40 159 82 160 L125 160 Q171 159 188 101 C163 139 151 91 112 95 Q83 99 80 65 C77 30 33 39 31 67 C-5 78 17 108 48 91 Z"
    )
    path("M48 91 Q24 100 22 85 M51 97 C80 107 53 159 115 159")
    eye(52, 67, 5)
    oval(24, 76, 1.7, fill=True)
    for x, y, r in [(99, 111, 8), (122, 120, 5), (143, 127, 4), (73, 95, 4)]:
        oval(x, y, r)
    for x in [58, 102]:
        path(f"M{x} 135 v35 q0 11 10 10 h9 q9 0 7 -11 l-2 -28")
        path(f"M{x + 5} 178 q1 -14 7 0 q3 -14 7 0")
    flower(24, 165)
    flower(165, 175)


def pup():
    for x, y in [(22, 23), (174, 37), (25, 174), (178, 159)]:
        star(x, y, 12)
    path("M55 191 Q55 143 100 145 Q145 143 145 191 Z")
    rect(58, 139, 84, 23, 9)
    for side in [0, 1]:
        x = 38 if not side else 162
        oval(x, 95, 23, 38)
    oval(100, 96, 60, 56)
    oval(128, 97, 19, 23)
    for x in [73, 127]:
        eye(x, 97, 6)
    path("M86 131 Q86 162 101 155 Q114 153 114 131 Z M100 137 V148")
    path("M100 110 C62 98 52 149 100 133 C148 149 138 98 100 110 Z")
    path("M88 113 C90 106 110 106 112 113 Q100 134 88 113 Z", True)
    path("M100 122 V132 M73 122 Q77 127 81 122 M119 122 Q123 127 127 122")
    path("M42 68 C38 0 162 0 158 68 Z M77 62 Q75 7 100 10 Q125 7 123 62")
    rect(29, 59, 142, 17, 8)
    path("M100 31 L121 40 Q121 67 100 73 Q79 67 79 40 Z")
    star(100, 52, 12)
    oval(100, 171, 16)
    oval(100, 175, 7, 5, True)
    for x in [93, 100, 107]:
        oval(x, 165 + abs(x - 100) * 0.4, 2.1, fill=True)


def train():
    sky()
    path(
        "M5 125 L45 71 L69 99 L105 49 L159 110 L179 81 L195 104 M86 74 L100 69 L110 78 L120 66"
    )
    for y in [169, 181]:
        path(f"M6 {y} H194")
    for x in range(14, 193, 17):
        path(f"M{x} 169 v12")
    for x, y, r in [(143, 62, 5), (132, 49, 8), (113, 34, 11), (89, 21, 13)]:
        oval(x, y, r)
    rect(11, 110, 47, 36)
    rect(8, 104, 53, 9)
    star(34, 128, 10)
    rect(132, 78, 21, 32)
    rect(127, 72, 31, 10)
    rect(98, 94, 74, 52, 9)
    for x in [119, 151]:
        path(f"M{x} 95 v49")
    rect(66, 71, 44, 74)
    rect(60, 63, 56, 12, 5)
    rect(74, 84, 28, 29, 5)
    path("M160 138 L178 138 L193 163 H160 Z M174 144 L181 158")
    rect(12, 141, 163, 9)
    for x, r in [(25, 10), (48, 10), (88, 21), (130, 13), (157, 13)]:
        oval(x, 168 - r, r)
        oval(x, 168 - r, r * 0.47)


def unicorn():
    for x, y, r in [
        (26, 34, 13),
        (165, 23, 12),
        (178, 66, 9),
        (24, 164, 12),
        (64, 184, 7),
    ]:
        star(x, y, r)
    path("M90 53 C160 22 183 84 168 110 Q193 138 175 154 Q192 189 143 187 L94 181 Z")
    path("M125 60 C179 60 133 127 175 154 M130 77 C155 102 123 158 169 175")
    path("M69 69 L38 10 Q38 5 44 9 L94 55 Z M52 36 L61 27 M60 51 L75 40")
    path(
        "M104 183 Q128 160 94 125 C68 136 55 166 29 138 C8 115 43 100 55 76 Q75 35 121 56 Q162 79 134 113 Q122 131 150 154 Q158 181 137 188 Z"
    )
    path(
        "M33 104 Q67 105 64 143 M33 129 Q39 137 47 129 M73 89 Q85 102 98 85 M77 94 l-4 5 M85 95 l1 6 M94 91 l5 5"
    )
    oval(37, 116, 2, fill=True)
    flower(111, 110)
    path("M128 64 Q96 102 48 77 Q77 75 77 57 Q88 34 128 49 Z M71 80 Q98 75 106 52")
    path("M111 61 Q109 29 143 17 Q151 55 128 69 M120 57 Q121 43 135 31")
    path("M136 64 C196 80 124 132 176 149 Q138 147 139 108 Q148 85 136 64 Z")
    flower(134, 67)


def farm():
    sky()
    rect(73, 47, 57, 48)
    path(
        "M60 51 L76 29 L101 17 L127 29 L143 51 L133 56 L120 38 L101 29 L83 38 L69 56 Z"
    )
    rect(88, 60, 26, 33)
    path("M89 61 L113 92 M113 61 L89 92 M6 91 Q44 66 80 91 M129 87 Q162 63 194 83")
    # cow
    for x in [29, 73]:
        oval(x, 88, 8, 16)
        oval(51 + (x - 51) * 1.35, 103, 15, 9)
    oval(51, 122, 39, 37)
    oval(69, 114, 13, 16)
    for x in [34, 68]:
        eye(x, 116)
    oval(51, 141, 28, 17)
    for x in [40, 62]:
        oval(x, 138, 3, 4, True)
    path("M44 148 q7 6 14 0")
    # pig
    path("M117 120 Q95 67 140 99 L163 99 Q200 66 185 119 Z")
    oval(150, 128, 39, 35)
    for x in [134, 166]:
        eye(x, 121)
    oval(150, 140, 20, 13)
    for x in [143, 157]:
        oval(x, 140, 2.6, 4, True)
    # chick
    oval(98, 161, 25, 25)
    path("M87 139 C71 126 93 119 95 132 C96 111 117 122 104 136 Z")
    for x in [88, 108]:
        eye(x, 155, 3)
    path("M90 165 L98 161 L106 165 L98 173 Z")
    flower(28, 178)
    flower(166, 179)


def edge(start, end, border, rng):
    if border:
        return [start, end]
    dx, dy = end[0] - start[0], end[1] - start[1]
    length = math.hypot(dx, dy)
    sign = rng.choice([-1, 1])
    center = length * rng.uniform(0.42, 0.58)
    bend = rng.uniform(-2.6, 2.6)
    radius = rng.uniform(5.5, 6.3)
    depth = rng.uniform(5.2, 5.9)
    lean = rng.uniform(-1.3, 1.3)
    neck = rng.uniform(3.15, 3.55)
    profile = [(u, 0) for u in np.linspace(0, center - 10, 10)]
    profile += [
        (center + x, y)
        for x, y in [(-7, 0.1), (-4.4, 0.55), (-neck, 1.4), (-neck, 2.2)]
        + [
            (radius * math.sin(a), 6.3 + depth * math.cos(a))
            for a in np.linspace(-2.26, 2.26, 39)
        ]
        + [(neck, 2.2), (neck, 1.4), (4.4, 0.55), (7, 0.1)]
    ]
    profile += [(u, 0) for u in np.linspace(center + 10, length, 10)]
    points = []
    for u, v in profile:
        along = (u + lean * v / 12) / length
        across = (sign * v + bend * math.sin(math.pi * u / length)) / length
        points.append(
            (start[0] + dx * along - dy * across, start[1] + dy * along + dx * across)
        )
    return [start] + points[1:-1] + [end]


def pieces(seed):
    rng = random.Random(seed + 100)
    frame = box(5, 5, 195, 195).buffer(5)
    for attempt in range(500):

        def coord(n):
            return 40 * n + (rng.uniform(-3, 3) if 0 < n < 5 else 0)

        nodes = {(i, j): (coord(i), coord(j)) for i in range(6) for j in range(6)}
        h = {
            (i, j): edge(nodes[i, j], nodes[i + 1, j], j in (0, 5), rng)
            for i in range(5)
            for j in range(6)
        }
        v = {
            (i, j): edge(nodes[i, j], nodes[i, j + 1], i in (0, 5), rng)
            for i in range(6)
            for j in range(5)
        }
        tiles = []
        for j in range(5):
            for i in range(5):
                p = Polygon(h[i, j] + v[i + 1, j] + h[i, j + 1][::-1] + v[i, j][::-1])
                if not p.is_valid:
                    continue
                tile = p.intersection(frame).buffer(-1.55).buffer(1.35).simplify(0.025)
                if (
                    tile.geom_type != "Polygon"
                    or tile.area < 1150
                    or tile.buffer(-2.65).geom_type != "Polygon"
                ):
                    continue
                tiles.append((tile, i, j))
        if len(tiles) != 25:
            continue
        placed = [affinity.translate(t, i * 14, j * 14) for t, i, j in tiles]
        gap = min(
            t.distance(other) for i, t in enumerate(placed) for other in placed[:i]
        )
        if gap >= 1.1:
            print(seed, attempt, gap)
            return tiles
    raise ValueError(seed)


def solid(shape, height):
    import shapely

    shape = shapely.orient_polygons(shape)
    rings = [
        np.array(r.coords)[:-1]
        for p in getattr(shape, "geoms", [shape])
        if isinstance(p, Polygon)
        for r in [p.exterior, *p.interiors]
    ]
    return m.CrossSection(rings).extrude(height)


def save(name, models):
    model = m.Manifold.batch_boolean(models, m.OpType.Add)
    assert model.status() == m.Error.NoError and len(model.decompose()) == len(models)
    mesh = model.as_original().to_mesh()
    triangles = mesh.vert_properties[mesh.tri_verts, :3]
    data = np.zeros(
        len(triangles), dtype=[("normal", "<3f"), ("points", "<9f"), ("attr", "<u2")]
    )
    data["points"] = triangles.reshape(-1, 9)
    normals = np.cross(
        triangles[:, 1] - triangles[:, 0], triangles[:, 2] - triangles[:, 0]
    )
    lengths = np.linalg.norm(normals, axis=1)
    assert lengths.min() > 0
    data["normal"] = normals / lengths[:, None]
    Path(name + ".stl").write_bytes(
        bytes(80) + struct.pack("<I", len(data)) + data.tobytes()
    )


# ocean
def ocean():
    for x, y, r in [
        (22, 39, 9),
        (42, 18, 6),
        (31, 60, 4),
        (159, 30, 14),
        (183, 54, 5),
        (133, 45, 6),
    ]:
        oval(x, y, r)
    path("M6 158 Q50 141 94 162 T194 155")
    for x in [22, 168]:
        path(f"M{x} 181 q-23 -52 0 -41 q8 6 5 20 q18 -45 18 -14 q0 20 -14 35 Z")
    star(74, 175, 13)
    star(126, 181, 9)
    path("M61 75 Q83 19 124 43 Q101 52 123 85 Z")
    path("M128 89 Q167 47 187 76 Q169 90 180 119 Q153 121 128 104 Z")
    oval(85, 98, 68, 43)
    path("M77 56 Q113 94 77 140 M96 56 Q132 95 96 140 M119 62 Q150 95 119 134")
    eye(52, 88, 8)
    path("M24 111 Q42 127 57 109 M54 107 l6 4")
    path("M68 105 C97 91 107 125 78 119 Z")


sheet = Image.new("RGB", (1830, 1220), "#eeeae2")
for k, scene in enumerate([pup, dino, unicorn, train, farm, ocean]):
    ink = Polygon()
    scene()
    models = []
    pic = Image.new("RGB", (600, 600), "#dedbd4")
    pen = ImageDraw.Draw(pic)

    def paint(ring, color):
        pen.polygon([(round(x * 3), round(y * 3)) for x, y in ring.coords], color)

    for tile, i, j in pieces(k):
        lines = (
            ink.buffer(0.22)
            .buffer(-0.22)
            .intersection(tile.buffer(-0.5))
            .buffer(-0.45)
            .buffer(0.45)
            .simplify(0.055)
        )
        paint(tile.exterior, "white")
        pen.line(
            [(round(x * 3), round(y * 3)) for x, y in tile.exterior.coords],
            "#91a4b4",
            2,
        )
        for p in getattr(lines, "geoms", [lines]):
            if p.area:
                paint(p.exterior, "black")
                for hole in p.interiors:
                    paint(hole, "white")
        base = solid(tile, 3.2)
        if lines.area:
            base += solid(lines, 0.5).translate((0, 0, 3.1))
        models.append(
            base.mirror((0, 1, 0))
            .translate((i * 14, 256 - j * 14, 0))
            .scale((0.855, 0.855, 1))
        )
    save(scene.__name__, models)
    if k == 0:
        save("fit-test", models[11:13])
    sheet.paste(pic, (k % 3 * 610 + 5, k // 3 * 610 + 5))
sheet.crop((0, 0, 1830, 1220)).save("guide.png")
