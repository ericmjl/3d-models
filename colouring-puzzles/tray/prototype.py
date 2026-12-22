# /// script
# dependencies = ["shapely>=2.1","trimesh","scipy","manifold3d","numpy"]
# ///
"""Build a single-joint fit sample in millimetres. Run from this directory."""

import json
from pathlib import Path
import xml.etree.ElementTree as et
from zipfile import ZipFile, ZIP_DEFLATED

import manifold3d as md
import numpy as np
import trimesh
from shapely import Polygon, Point, box, orient_polygons, union_all


def prism(profile, x, length):
    shape = orient_polygons(profile)
    rings = [np.array(r.coords)[:-1] for r in [shape.exterior, *shape.interiors]]
    return (
        md.CrossSection(rings)
        .extrude(length)
        .transform(((0, 0, 1, x), (1, 0, 0, 0), (0, 1, 0, 0)))
    )


def block(x, y, z, w, d, h):
    return md.Manifold.cube((w, d, h)).translate((x, y, z))


def roundbox(x, y, z, w, d, h, r):
    profile = box(x + r, y + r, x + w - r, y + d - r).buffer(r, quad_segs=8)
    return (
        md.CrossSection([np.array(orient_polygons(profile).exterior.coords)[:-1]])
        .extrude(h)
        .translate((0, 0, z))
    )


# Y points out of the tray. The two ears are self-supporting ramps.
def rim():
    part = roundbox(-33, -26, 0, 66, 26, 12, 2)
    part -= block(-28, -28, 7, 56, 21, 6)
    for x in [-25.4, 19.4]:
        ear = Polygon(
            [(-1, 0), (0.6, 0), (7.5, 6.9), (7.5, 9.3), (6.5, 10.3), (-1, 10.3)]
        )
        part += prism(ear, x, 6)
    # A peaked roof keeps strands out of the horizontal bore.
    bore = (
        Point(4.5, 7.8)
        .buffer(1.1)
        .union(Polygon([(3.72, 8.57), (5.28, 8.57), (4.5, 9.35)]))
    )
    part -= prism(bore, -28, 56)
    # A vertical slot leaves a spring with one fixed end and room to flex.
    part -= block(-13, -2.1, -1, 25, 2.2, 14)
    part -= block(10, -2.2, -1, 2, 5, 14)
    spring = Polygon(
        [
            (-0.05, 0),
            (1.65, 0),
            (1.65, 6.75),
            (0.70, 7.70),
            (0.70, 7.90),
            (1.65, 8.85),
            (1.65, 10.2),
            (-0.05, 10.2),
        ]
    )
    part += prism(spring, -15, 25)
    for x in [-30.5, 27.5]:
        part += roundbox(x, -18, 11.9, 3, 8, 1.3, 0.6)
    return part


def lid():
    part = roundbox(-33, -26, 0, 66, 26, 5, 2)
    part += prism(Polygon([(-0.1, 0), (0, 0), (2.4, 2.4), (-0.1, 2.4)]), -17, 34)
    for x in [-30.5, 27.5]:
        part -= roundbox(x - 0.4, -18.4, -1, 3.8, 8.8, 2.6, 1)
    return part


def profile(reach):
    # The rounded nose bears against the groove in the spring.
    nose = Point(-reach + 0.45, 0).buffer(0.45)
    barrel = Point(0, 0).buffer(2.05)
    paddle = Polygon(
        [
            (-1, 0),
            (1.5, 0),
            (1.5, 8.1),
            (1.1, 8.5),
            (-3.6, 8.5),
            (-3.8, 8.3),
            (-3.8, 6.9),
            (-1, 6.9),
        ]
    )
    return union_all([nose.union(barrel).convex_hull, paddle]).difference(
        Point(0, 0).buffer(1.075)
    )


def clip(reach):
    # Print the cam end first. Contact only the last 5 mm of the spring.
    part = prism(profile(2.0), -19, 38) + prism(profile(reach), 5, 14)
    # One or two grooves on the outer face identify the clips after removal.
    for x in [13] if reach < 3.3 else [12, 15]:
        part -= block(x, 1.0, 3, 1.4, 1, 3.5)
    # Thumb recess with a sloping ceiling when stood on end.
    grip = Polygon([(1.55, 2.7), (0.95, 3.3), (0.95, 5.65), (1.55, 6.25)])
    part -= prism(grip, -11, 22)
    return part


def upright(part):
    return part.transform(((0, -1, 0, 0), (0, 0, 1, 0), (-1, 0, 0, 19)))


def mesh(part):
    assert part.status() == md.Error.NoError and len(part.decompose()) == 1
    data = part.to_mesh()
    obj = trimesh.Trimesh(data.vert_properties[:, :3], data.tri_verts)
    assert obj.is_volume and abs(obj.bounds[0, 2]) < 0.0001
    return obj


def build():
    base, top = mesh(rim()), mesh(lid())
    parts = [("Rim", base, 115, 104), ("Lid", top, 115, 150)]
    body = rim()
    cover = lid().translate((0, 0, 12))
    assert (body ^ cover).volume() < 1e-6
    for name, reach, y in [("Light", 3.23, 107), ("Firm", 3.43, 147)]:
        paddle = clip(reach)
        contact = []
        for angle in range(0, 89):
            moving = paddle.rotate((-angle, 0, 0)).translate((0, 4.5, 7.8))
            assert (moving ^ cover).volume() < 1e-6
            hit = moving ^ body
            if hit.volume() > 1e-6:
                xmin, ymin, zmin, xmax, ymax, zmax = hit.bounding_box()
                assert xmin >= 4.99 and xmax <= 10.01 and ymin > 0 and ymax <= 1.66
                contact.append(angle)
        print(name, "spring contact", min(contact), max(contact))
        assert min(contact) > 0 and max(contact) < 60
        parts.append((name, mesh(upright(paddle)), 175, y))
    for name, obj, x, y in parts:
        print(name, obj.extents)
        obj.export(name.lower() + ".stl")
    project(parts)


def project(parts):
    root = et.Element(
        "model",
        unit="millimeter",
        xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02",
        **{"xmlns:BambuStudio": "http://schemas.bambulab.com/package/2021"},
    )
    et.SubElement(root, "metadata", name="Application").text = "BambuStudio-02.07.01.62"
    et.SubElement(root, "metadata", name="BambuStudio:3mfVersion").text = "1"
    res = et.SubElement(root, "resources")
    build = et.SubElement(root, "build")
    cfg = et.Element("config")

    def meta(obj, **pairs):
        for k, v in pairs.items():
            et.SubElement(obj, "metadata", key=k, value=str(v))

    for i, (name, original, x, y) in enumerate(parts, 1):
        m = original.copy()
        assert m.is_volume
        m.apply_translation(-m.bounds.mean(axis=0))
        obj = et.SubElement(res, "object", id=str(i), type="model")
        mesh = et.SubElement(obj, "mesh")
        verts = et.SubElement(mesh, "vertices")
        for a, b, c in m.vertices:
            et.SubElement(verts, "vertex", x=str(a), y=str(b), z=str(c))
        tris = et.SubElement(mesh, "triangles")
        for a, b, c in m.faces:
            et.SubElement(tris, "triangle", v1=str(a), v2=str(b), v3=str(c))
        et.SubElement(
            build,
            "item",
            objectid=str(i),
            transform=f"1 0 0 0 1 0 0 0 1 {x} {y} {-m.bounds[0, 2]}",
            printable="1",
        )
        ob = et.SubElement(cfg, "object", id=str(i))
        meta(ob, name=name + ".stl", extruder=1)
        meta(
            et.SubElement(ob, "part", id=str(i), subtype="normal_part"),
            name=name + ".stl",
        )
    plate = et.SubElement(cfg, "plate")
    meta(
        plate,
        plater_id=1,
        plater_name="Latch test - light below, firm above",
        locked="false",
    )
    for j in range(1, 5):
        meta(
            et.SubElement(plate, "model_instance"),
            object_id=j,
            instance_id=0,
            identify_id=j + 40,
        )
    with (
        ZipFile("../../battery-rack/rack-3x5.3mf") as src,
        ZipFile("latch-test.3mf", "w", ZIP_DEFLATED) as dest,
    ):
        for n in ["[Content_Types].xml", "_rels/.rels"]:
            dest.writestr(
                n,
                b"\n".join(
                    line
                    for line in src.read(n).splitlines()
                    if b"/Metadata/plate_" not in line
                ),
            )
        settings = json.loads(src.read("Metadata/project_settings.config"))
        settings.update(
            wall_loops="4",
            enable_support="0",
            brim_type="outer_only",
            brim_width="5",
            brim_object_gap="0.1",
            sparse_infill_density="15%",
            different_settings_to_system=[
                "brim_type;brim_width;brim_object_gap;wall_loops",
                "",
                "",
            ],
            skirt_loops="0",
            print_sequence="by layer",
            enable_prime_tower="0",
        )
        dest.writestr("Metadata/project_settings.config", json.dumps(settings))
        for n, t in [
            ("3D/3dmodel.model", root),
            ("Metadata/model_settings.config", cfg),
        ]:
            dest.writestr(n, et.tostring(t, encoding="UTF-8", xml_declaration=True))


if __name__ == "__main__":
    build()
