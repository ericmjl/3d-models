# /// script
# dependencies = ["trimesh","numpy","manifold3d","shapely>=2.1","scipy"]
# ///
"""Generate open stacking trays. Run from colouring-puzzles/tray."""

from pathlib import Path
import json
import xml.etree.ElementTree as et
from zipfile import ZipFile, ZIP_DEFLATED
import numpy as np
import manifold3d as m
import trimesh
from shapely import box, orient_polygons
import sys


def rounded(w, d, h, r, z=0):
    outline = box(r - w / 2, r - d / 2, w / 2 - r, d / 2 - r).buffer(r, quad_segs=10)
    points = np.array(orient_polygons(outline).exterior.coords)[:-1]
    return m.CrossSection(points).extrude(h).translate((0, 0, z))


def key(clearance):
    # 0.5 mm lateral and 0.4 mm vertical clearance in the receiving slot.
    if clearance:
        return rounded(31, 4.4, 3.6, 2.1, -1)
    body = rounded(30, 3.4, 1.9, 1.6, -0.1)
    # Chamfer the leading edge.
    cap = rounded(30, 3.4, 0.1, 1.6, 1.7).hull() + rounded(29.2, 2.6, 0.1, 1.2, 2.1)
    return body + cap.hull()


def guides(cut, z=0):
    posts = [
        key(cut).translate((x, 96, z)).rotate((0, 0, a))
        for x in [-62, 62]
        for a in [0, 90, 180, 270]
    ]
    return m.Manifold.batch_boolean(posts, m.OpType.Add)


def tray(floor, base=None):
    rim = floor + 5
    if base is None:
        part = rounded(209.5, 209.5, rim, 3.75) - guides(True)
    else:
        part = base + rounded(209.5, 209.5, rim - 6.2, 3.75, 6.2)
    part -= rounded(174, 174, 6, 3, floor)
    for sign in [-1, 1]:
        # Scallops below the puzzle edge, and separate grips for lifting a layer.
        part -= rounded(25, 34, 8, 11, floor - 1.8).translate((sign * 89, 0, 0))
        part -= rounded(50, 24, 5, 10, rim - 3.6).translate((0, sign * 109, 0))
    return part + guides(False, rim)


def read(path):
    raw = trimesh.load_mesh(path)
    assert raw.is_volume
    solid = m.Manifold(
        m.Mesh(
            np.asarray(raw.vertices, dtype=np.float32),
            np.asarray(raw.faces, dtype=np.uint32),
        )
    )
    assert solid.status() == m.Error.NoError
    return solid


def mesh(solid):
    assert solid.status() == m.Error.NoError and len(solid.decompose()) == 1
    data = solid.to_mesh()
    obj = trimesh.Trimesh(data.vert_properties[:, :3], data.tri_verts)
    assert obj.is_volume and abs(obj.bounds[0, 2]) < 0.001
    return obj


def build():
    if len(sys.argv) > 1:
        stock = read(sys.argv[1])
        assert np.allclose(
            mesh(stock).bounds,
            [[-104.75, -104.75, 0], [104.75, 104.75, 17.55]],
            atol=0.02,
        )
        base = stock.trim_by_plane((0, 0, -1), -6.4)
        bottom = tray(7.4, base)
    else:
        bottom = read("bottom.stl")
    middle = tray(3.8)
    lid = rounded(209.5, 209.5, 4, 3.75) - guides(True)
    parts = []
    for i, (name, part) in enumerate(
        [("bottom", bottom), ("middle", middle), ("tray-lid", lid)]
    ):
        obj = mesh(part)
        if i or len(sys.argv) > 1:
            obj.export(name + ".stl")
        print(name, obj.extents, obj.volume, len(obj.faces))
        parts.append((name, obj, 128 + 307.2 * (i % 2), 128 - 307.2 * (i // 2)))
    for lower, z in [(bottom, 12.4), (middle, 8.8)]:
        for upper in [middle, lid]:
            for dx, dy in [(0, 0), (0.35, 0), (0, -0.35), (0.25, 0.25)]:
                assert (lower ^ upper.translate((dx, dy, z))).volume() < 1e-5
            assert (lower ^ upper.translate((1, 0, z))).volume() > 1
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
    for i, title in enumerate(
        ["Gridfinity bottom tray", "Middle tray - repeat", "Lift-off lid"], 1
    ):
        plate = et.SubElement(cfg, "plate")
        meta(plate, plater_id=i, plater_name=title, locked="false")
        meta(
            et.SubElement(plate, "model_instance"),
            object_id=i,
            instance_id=0,
            identify_id=i + 40,
        )
    with (
        ZipFile("../../battery-rack/rack-3x5.3mf") as src,
        ZipFile("puzzle-trays.3mf", "w", ZIP_DEFLATED) as dest,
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
            wall_loops="3",
            enable_support="0",
            brim_type="no_brim",
            brim_width="5",
            brim_object_gap="0.1",
            sparse_infill_density="12%",
            different_settings_to_system=[
                "brim_type;sparse_infill_density;wall_loops",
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
