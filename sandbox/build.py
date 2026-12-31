# /// script
# requires-python = "==3.11.*"
# dependencies = ["bpy==4.3.0", "manifold3d", "trimesh", "networkx", "pillow", "numpy<2"]
# ///
"""Run uv run build.py in this directory. Pass --quick to skip the Blender stills."""

from pathlib import Path
from math import radians, cos, sin, atan2, degrees
import sys, json, zipfile
import numpy as np
import trimesh
from manifold3d import CrossSection as C, Manifold as M
from PIL import Image
import bpy
from mathutils import Vector

Path("work").mkdir(exist_ok=True)
pitch = 116
height = 36
gap = 0.25  # clearance on each side


def box(x, y, z, w, d, h):
    return M.cube((w, d, h)).translate((x, y, z))


def wall():
    # Draw on the print bed in X,Z. Each tip flexes towards the panel centre.
    half = C.square((51, 36)).translate((8.25, 0))
    tooth = C([[(8.5, 25), (7.1, 27.8), (7.1, 28.5), (8.5, 30.5)][::-1]])
    slot = C.square((1.8, 32)).translate((10.45, 6)) + C.circle(0.9, 32).translate(
        (11.35, 6)
    )
    half = (half + tooth - slot).offset(-0.42, quality=32).offset(0.42, quality=32)
    body = (
        (half + half.mirror((1, 0)).translate((pitch, 0)))
        .extrude(4)
        .rotate((90, 0, 0))
        .translate((0, 2, 0))
    )

    # These grooves face up on the print bed and out on the perimeter.
    for x in (13.25, pitch - 16.25):
        body -= box(x, -3, -1, 3, 2.6, 38)
    return body


def post(kind):
    angles = {"fork": [0, 90, 180], "reverse": [0, 90, 180], "wide": [0, 120]}.get(
        kind, [0, 90]
    )
    core = M.cylinder(height, 6, 6, 48)
    for a in angles:
        arm = C.square((16, 9)).translate((0.5, -4.5)).offset(1.5, quality=32)
        core += arm.extrude(height).rotate((0, 0, a))
    if kind == "shoe":
        foot = (
            C([[(3, 3), (45, 3), (3, 45)]]).offset(-3, quality=32).offset(3, quality=32)
        )
        core += foot.extrude(2.4)
    if kind == "cup":
        tub = M.cylinder(30, 16, 16, 80) - M.cylinder(31, 14, 14, 80).translate(
            (0, 0, 2)
        )
        core += tub.translate((-14, -14, 0))
    for a in angles:
        channel = box(8, -2 - gap, -1, 14, 4 + 2 * gap, 38)
        pocket = box(6.5, -2 - gap, 25, 3, 4 + 2 * gap, 6)
        core -= (channel + pocket).rotate((0, 0, a))
        # A counterclockwise wall starts with its groove on local -Y.
        # At its far end the socket points back, so the rib changes sides.
        start = a == 0 or (a == 90 and kind == "fork")
        rib = box(13.5, -3 if start else 0.65, 0, 2.5, 2.35, height)
        core += rib.rotate((0, 0, a))
    return core


def cuff(count):
    return box(-2, -2, 0, 40.8, 4 * count + 4.8, 16) - box(
        0, 0, -1, 36.8, 4 * count + 0.8, 18
    )


def mesh(body):
    raw = body.to_mesh()
    return trimesh.Trimesh(raw.vert_properties[:, :3], raw.tri_verts)


def save(archive, name, body):
    obj = mesh(body)
    assert obj.is_volume and len(obj.split(only_watertight=False)) == 1, name
    obj.apply_translation(-obj.bounds[0])
    archive.writestr(name + ".stl", obj.export(file_type="stl"))


def material(color):
    if color not in mats:
        mat = bpy.data.materials.new(color)
        mat.use_nodes = True
        shader = mat.node_tree.nodes["Principled BSDF"]
        shader.inputs["Base Color"].default_value = tuple(
            ((int(color[i : i + 2], 16) / 255 + 0.055) / 1.055) ** 2.4
            for i in (0, 2, 4)
        ) + (1,)
        shader.inputs["Roughness"].default_value = 0.57
        mats[color] = mat
    return mats[color]


def put(body, color, x=0, y=0, z=0, angle=0, edge=0.28):
    geo = mesh(body)
    data = bpy.data.meshes.new("part")
    data.from_pydata(geo.vertices.tolist(), [], geo.faces.tolist())
    obj = bpy.data.objects.new("piece", data)
    bpy.context.collection.objects.link(obj)
    obj.location = (x, y, z)
    obj.rotation_euler.z = angle
    obj.data.materials.append(material(color))
    if edge:
        mod = obj.modifiers.new("edge", "BEVEL")
        mod.width = edge
        mod.segments = 3
        mod.harden_normals = True
    return obj


def render(path, az, el):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    scene.cycles.device = "CPU"
    if sys.platform == "darwin" and "--cpu" not in sys.argv:
        devices = prefs.get_devices_for_type("METAL")
        if any(device.type == "METAL" for device in devices):
            prefs.compute_device_type = "METAL"
            for device in devices:
                device.use = device.type == "METAL"
            scene.cycles.device = "GPU"
    scene.cycles.samples = 6
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 960
    scene.render.resolution_y = 660
    scene.render.resolution_percentage = 100
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.world = bpy.data.worlds.new("studio")
    scene.world.color = (0.62, 0.63, 0.68)
    bpy.context.view_layer.update()
    direction = Vector(
        (
            sin(radians(az)) * cos(radians(el)),
            -cos(radians(az)) * cos(radians(el)),
            sin(radians(el)),
        )
    )
    rot = direction.to_track_quat("Z", "Y")
    points = [
        rot.inverted() @ (obj.matrix_world @ v.co)
        for obj in scene.objects
        if obj.type == "MESH"
        for v in obj.data.vertices
    ]
    low, high = np.min(points, axis=0), np.max(points, axis=0)
    width = max((high - low)[:2] * [1, 960 / 660]) * 1.15
    center = rot @ Vector((low + high) / 2)
    bpy.ops.object.camera_add(location=center + direction * width * 3)
    cam = scene.camera = bpy.context.object
    cam.rotation_euler = rot.to_euler()
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = width
    cam.data.clip_end = width * 10
    bpy.ops.mesh.primitive_plane_add(size=width * 12, location=(0, 0, -0.03))
    bpy.context.object.data.materials.append(material("f5f1e9"))
    for xyz, power, size in [
        ((-0.65, -0.5, 1.1), 23, 0.72),
        ((0.45, 0.7, 0.85), 10, 0.6),
    ]:
        bpy.ops.object.light_add(type="AREA", location=Vector(xyz) * width)
        lamp = bpy.context.object
        lamp.rotation_euler = Vector(xyz).to_track_quat("Z", "Y").to_euler()
        lamp.data.energy = power * width**2
        lamp.data.shape = "DISK"
        lamp.data.size = size * width
    scene.render.filepath = str(Path("work/render.png").resolve())
    bpy.ops.render.render(write_still=True)
    Image.open(scene.render.filepath).convert("RGB").save(path, quality=91)


def scene(slug, items):
    coords = np.array([obj.bounding_box() for obj, c in items])
    dims = np.max(coords[:, 3:], 0) - np.min(coords[:, :3], 0)
    for i, (obj, color) in enumerate(items):
        for other, c in items[:i]:
            assert (obj ^ other).volume() < 1e-5, (slug, i)
    if "--quick" not in sys.argv:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        mats.clear()
        for obj, color in items:
            put(obj, color, edge=0.24)
        render(slug + ".webp", 27, 33)
    return " × ".join(str(int(np.ceil(v - 0.00001))) for v in dims)


def kit(slug, color):
    n = 6 if slug == "wide" else 4
    if n == 6:
        points = np.array(
            [
                (pitch * cos(radians(i * 60)), pitch * sin(radians(i * 60)))
                for i in range(n)
            ]
        )
    else:
        w = pitch * (2 if slug == "split" else 1)
        points = np.array([(0, 0), (w, 0), (w, pitch), (0, pitch)])
    corners = [
        (slug if slug != "split" else "corner", p, i * 90 if n == 4 else 120 + 60 * i)
        for i, p in enumerate(points)
    ]
    edges = list(zip(points, np.roll(points, -1, axis=0)))
    if slug == "split":
        a, b = np.array([pitch, 0]), np.array([pitch, pitch])
        corners.extend([("fork", a, 0), ("reverse", b, 180)])
        edges = [
            (points[0], a),
            (a, points[1]),
            edges[1],
            (points[2], b),
            (b, points[3]),
            edges[3],
            (a, b),
        ]
    count = len(edges)
    sleeve = cuff(count)
    parts = {k: post(k) for k, p, angle in corners}
    assembled = [
        (parts[k].rotate((0, 0, angle)).translate((*p, 0)), color)
        for k, p, angle in corners
    ]
    for p, q in edges:
        assert np.isclose(np.linalg.norm(q - p), pitch)
        angle = degrees(atan2(*(q - p)[::-1]))
        assembled.append((panel.rotate((0, 0, angle)).translate((*p, 0)), cream))
    # The sleeve sits flat. Gravity seats the bottom panel on the inside face.
    packed = [(sleeve.rotate((90, 0, 90)).translate((50, 0, 2)), "30485a")]
    for i in range(count):
        packed.append((panel.rotate((-90, 0, 0)).translate((0, 0.4, 4 + 4 * i)), cream))
    x, y = 8, 42
    for i, (k, p, angle) in enumerate(corners):
        obj = parts[k]
        if k == "shoe":
            # Place each pair toe to toe, with 2 mm between diagonals.
            offset = 49 * (i % 2)
            packed.append(
                (
                    obj.rotate((0, 0, 180 * (i % 2))).translate(
                        (4 + offset + 62 * (i // 2), 48 + offset, 0)
                    ),
                    color,
                )
            )
            continue
        x0, y0, z0, x1, y1, z1 = obj.bounding_box()
        if x + x1 - x0 > 121:
            x = 8
            y += y1 - y0 + 1
        packed.append((obj.translate((x - x0, y - y0, 0)), color))
        x += x1 - x0 + 1
    with zipfile.ZipFile(slug + ".zip", "w", zipfile.ZIP_DEFLATED) as archive:
        save(archive, f"{count}x-wall", flat)
        save(archive, "1x-storage-sleeve", sleeve)
        for kind, obj in parts.items():
            qty = sum(k == kind for k, p, a in corners)
            save(archive, f"{qty}x-{kind}", obj)
    return dict(
        name=slug,
        assembled=scene(slug, assembled),
        packed=scene(slug + "-packed", packed),
        walls=count,
        posts=len(corners),
        grams=round(sum(o.volume() for o, c in packed) * 0.00127),
    )


def section():
    # Cut along the centre of the wall. Slice in the XY plane after rotating.
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="-7 -38 30 40">']
    for obj, fill in [(post("corner"), "#207a74"), (panel, "#f1cf91")]:
        cut = (obj ^ box(-7, -7, -1, 29, 14, 39)).rotate((-90, 0, 0)).slice(0)
        paths = [
            "M" + " L".join(f"{x:.3f},{-z:.3f}" for x, z in loop) + "Z"
            for loop in cut.to_polygons()
        ]
        svg.append(f'<path fill="{fill}" fill-rule="evenodd" d="{" ".join(paths)}"/>')
    Path("joint.svg").write_text("".join(svg) + "</svg>")


mats = {}
cream = "f1cf91"
panel = wall()
section()
# A rib must block endwise withdrawal before the tooth loses engagement.
for kind in ("corner", "wide", "shoe", "cup", "fork", "reverse"):
    sample = post(kind)
    assert (sample ^ panel.translate((0.5, 0, 0))).volume() > 5
    assert (sample ^ panel.translate((0, 0, 6))).volume() > 0
    # Remove only the flexible tip to check the rest of the insertion path.
    rigid = panel - box(6, -3, 24, 4.5, 6, 14)
    for lift in range(37):
        assert (sample ^ rigid.translate((0, 0, lift))).volume() < 1e-5
flat = panel.rotate((-90, 0, 0))
with zipfile.ZipFile("trial.zip", "w", zipfile.ZIP_DEFLATED) as trial:
    save(trial, "1x-wall", flat)
    save(trial, "1x-corner", post("corner"))
kits = [
    kit(k, c)
    for k, c in zip(
        ["corner", "shoe", "cup", "wide", "split"],
        ["207a74", "cf5337", "4167ad", "9272b1", "44824f"],
    )
]
Path("kits.js").write_text("const kits = " + json.dumps(kits, indent=2) + ";\n")
