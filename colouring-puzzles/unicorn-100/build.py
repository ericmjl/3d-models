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


def draw(shape, fill=False, width=2.15):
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


def flower(x, y):
    for i in range(5):
        a = i * math.pi * 0.4
        oval(x + 6 * math.sin(a), y + 6 * math.cos(a), 4)
    oval(x, y, 3.5)


def edge(start, end, border, rng):
    if border:
        return [start, end]
    dx, dy = end[0] - start[0], end[1] - start[1]
    length = math.hypot(dx, dy)
    sign = rng.choice([-1, 1])
    center = length * rng.uniform(0.44, 0.56)
    bend = rng.uniform(-2.1, 2.1)
    radius = rng.uniform(5.5, 6.3)
    depth = rng.uniform(4.8, 5.4)
    lean = rng.uniform(-1.3, 1.3)
    neck = rng.uniform(3.15, 3.55)
    profile = [(u, 0) for u in np.linspace(0, center - 10, 10)]
    profile += [
        (center + x, y)
        for x, y in [(-7, 0.1), (-4.4, 0.55), (-neck, 1.4), (-neck, 2.2)]
        + [
            (radius * math.sin(a), 5.9 + depth * math.cos(a))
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
    frame = box(5, 5, 395, 395).buffer(5)
    for attempt in range(500):

        def coord(n):
            return 40 * n + (rng.uniform(-2, 2) if 0 < n < 10 else 0)

        nodes = {(i, j): (coord(i), coord(j)) for i in range(11) for j in range(11)}
        h = {
            (i, j): edge(nodes[i, j], nodes[i + 1, j], j in (0, 10), rng)
            for i in range(10)
            for j in range(11)
        }
        v = {
            (i, j): edge(nodes[i, j], nodes[i, j + 1], i in (0, 10), rng)
            for i in range(11)
            for j in range(10)
        }
        tiles = []
        for j in range(10):
            for i in range(10):
                p = Polygon(h[i, j] + v[i + 1, j] + h[i, j + 1][::-1] + v[i, j][::-1])
                if not p.is_valid:
                    continue
                tile = p.intersection(frame).buffer(-1.55).buffer(1.35).simplify(0.018)
                if (
                    tile.geom_type != "Polygon"
                    or tile.area < 1050
                    or tile.buffer(-2.45).geom_type != "Polygon"
                ):
                    continue
                tiles.append((tile, i, j))
        if len(tiles) != 100:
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


def meadow():
    # Rainbow and clouds
    for r in (132, 119, 106, 93, 80):
        draw(
            LineString(
                [
                    (246 + r * math.cos(a), 157 - r * math.sin(a))
                    for a in np.linspace(0.25, 2.97, 120)
                ]
            )
        )
    path(
        "M301 151 C277 148 281 123 303 124 C299 100 333 89 345 109 C362 85 390 106 380 126 C400 133 388 153 375 151 Z"
    )
    path(
        "M18 240 C0 237 6 219 21 220 C21 197 46 191 58 208 C73 196 89 209 86 221 C104 222 101 239 90 240 Z"
    )
    for x, y, r in [
        (21, 25, 12),
        (101, 23, 10),
        (158, 24, 15),
        (326, 26, 10),
        (372, 49, 16),
        (21, 97, 10),
        (213, 119, 13),
        (259, 135, 8),
        (104, 186, 8),
        (20, 280, 9),
        (369, 184, 10),
    ]:
        star(x, y, r)
    path(
        "M4 334 Q60 303 123 329 T251 332 Q325 300 396 335 M4 366 Q84 334 164 363 T310 360 Q351 345 396 367"
    )
    for x, y in [
        (25, 345),
        (69, 324),
        (108, 369),
        (192, 337),
        (240, 375),
        (304, 343),
        (372, 374),
        (349, 315),
        (40, 383),
        (156, 381),
    ]:
        flower(x, y)
    for x, y in [
        (17, 314),
        (81, 382),
        (123, 350),
        (218, 351),
        (288, 384),
        (330, 379),
        (382, 309),
    ]:
        path(f"M{x - 7} {y} l-5 -11 l10 7 l3 -14 l4 14 l10 -6 l-5 10")
    # Streaming tail
    path(
        "M267 198 C308 139 367 158 360 212 C355 245 375 257 391 237 C389 273 364 294 332 279 Q338 294 355 294 C278 315 336 194 275 229 Z"
    )
    path(
        "M285 194 C323 158 357 186 346 225 Q343 263 379 262 M284 209 C362 164 306 274 365 281 M293 211 C332 209 308 257 332 279"
    )
    # Far hind leg and lifted foreleg
    path(
        "M226 236 Q240 256 234 280 L201 310 Q192 322 217 329 L257 296 Q270 280 269 242 Z M211 301 L230 317"
    )
    path(
        "M150 225 Q108 211 94 248 L65 290 Q65 303 87 305 L120 267 Q133 257 159 266 Z M77 275 L98 292"
    )
    # Torso, neck and near legs
    path(
        "M139 117 C147 145 127 172 122 201 Q113 235 141 260 L143 319 Q140 330 128 341 Q122 353 162 350 Q176 345 173 319 L180 263 Q208 275 242 259 Q247 283 267 296 L264 321 Q246 338 256 345 L289 345 L295 289 Q303 270 289 249 C317 206 282 164 238 178 Q196 194 181 156 L166 110 Z"
    )
    path(
        "M142 324 L173 324 M264 322 L291 322 M180 263 Q193 243 176 229 M242 259 Q220 235 238 213"
    )
    # Crest and mane
    path(
        "M114 86 C160 32 196 91 194 121 Q203 156 233 150 Q215 177 191 163 Q193 191 213 195 Q174 209 164 179 Q147 195 156 210 Q114 196 141 154 Z"
    )
    path(
        "M151 82 C186 84 169 151 211 156 M158 103 Q182 142 164 179 M165 143 Q132 189 156 210 M173 123 Q176 149 191 163"
    )
    # Spiral horn
    path(
        "M78 96 L40 18 Q39 12 46 17 L108 77 Z M52 43 L63 36 M61 62 L79 51 M70 80 L94 65"
    )
    # Head, muzzle and ear
    path(
        "M144 83 Q128 57 92 75 Q67 84 61 119 L32 145 C9 171 45 199 71 180 L103 158 C143 168 175 118 144 83 Z"
    )
    path("M36 141 Q69 140 76 175 M37 168 Q45 180 57 168")
    oval(43, 155, 3.5, 2.5, True)
    oval(102, 121, 12, 15)
    eye(99, 122, 8)
    path("M107 108 l5 -6 M112 112 l7 -5 M114 117 l7 -2 M86 101 Q96 93 105 98")
    path(
        "M126 89 Q124 56 153 44 Q165 81 144 96 Z M135 83 Q135 67 148 58 Q151 76 143 84"
    )
    path(
        "M125 76 Q100 47 74 80 Q66 97 48 96 Q71 115 92 92 Q97 103 91 110 Q114 106 125 76 Z M69 97 Q84 72 107 75"
    )
    flower(132, 91)
    # Constellation on the flank and a heart pendant
    star(263, 208, 15)
    star(277, 229, 7)
    star(245, 191, 6)
    path("M126 189 Q140 222 184 209 M124 201 Q139 231 184 220")
    path("M153 221 C139 202 118 228 153 248 C187 227 168 204 153 221 Z")


ink = Polygon()
meadow()
tiles = pieces(122)
pic = Image.new("RGB", (1600, 1600), "white")
pen = ImageDraw.Draw(pic)


def paint(ring, color):
    pen.polygon([(round(x * 4), round(y * 4)) for x, y in ring.coords], color)


def picture(shape):
    for p in getattr(shape, "geoms", [shape]):
        if p.area:
            paint(p.exterior, "black")
            for hole in p.interiors:
                paint(hole, "white")


picture(ink)
pic.save("picture.png")
plates = [[] for n in range(4)]
smooth = ink.buffer(0.28).buffer(-0.28)
for tile, i, j in tiles:
    lines = (
        smooth.intersection(tile.buffer(-0.5)).buffer(-0.53).buffer(0.53).simplify(0.04)
    )
    assert lines.area > 15, (i, j)
    paint(tile.exterior, "white")
    picture(lines)
    pen.line(
        [(round(x * 4), round(y * 4)) for x, y in tile.exterior.coords], "#96a8bd", 2
    )
    base = solid(tile, 3.2)
    if lines.area:
        base += solid(lines, 0.5).translate((0, 0, 3.1))
    plate = i // 5 + 2 * (j // 5)
    plates[plate].append(
        base.mirror((0, 1, 0))
        .translate(
            ((i % 5) * 14 - 200 * (i // 5), 256 + 200 * (j // 5) - (j % 5) * 14, 0)
        )
        .scale((0.80, 0.80, 1))
    )
pic.save("guide.png")
for n, models in enumerate(plates, 1):
    save(f"quadrant-{n}", models)
