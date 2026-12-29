# /// script
# dependencies = ["trimesh","scipy"]
# ///
from zipfile import ZipFile, ZIP_DEFLATED
from pathlib import Path
import trimesh, json, xml.etree.ElementTree as et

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


names = [f"quadrant-{n}" for n in range(1, 5)]
import numpy as np

titles = ["Top left", "Top right", "Bottom left", "Bottom right"]
for i, name in enumerate(names, 1):
    x = 144 + 307.2 * ((i - 1) % 2)
    y = 128 - 307.2 * ((i - 1) // 2)
    original = trimesh.load(name + ".stl")
    center = original.bounds.mean(axis=0)
    parent = i * 3
    ob = et.SubElement(cfg, "object", id=str(parent))
    meta(ob, name=titles[i - 1], extruder=1)
    total = 0
    for slot, label, z, h in [
        (1, "Puzzle bases", 0, 3.2),
        (2, "Raised outlines", 3.2, 0.4),
    ]:
        selected = original.faces[
            np.all(
                np.isclose(
                    original.vertices[original.faces, 2], 0 if slot == 1 else 3.6
                ),
                axis=1,
            )
        ]
        if slot == 1:
            selected = selected[:, ::-1]
        ids, faces = np.unique(selected.ravel(), return_inverse=True)
        faces = faces.reshape(-1, 3)
        points = original.vertices[ids, :2] - center[:2]
        m = trimesh.creation.extrude_triangulation(points, faces, h)
        m.apply_translation([0, 0, z - 1.8])
        assert m.is_volume
        total += m.volume
        pid = str(parent - 3 + slot)
        obj = et.SubElement(res, "object", id=pid, type="model")
        mesh = et.SubElement(obj, "mesh")
        verts = et.SubElement(mesh, "vertices")
        for a, b, c in m.vertices:
            et.SubElement(verts, "vertex", x=str(a), y=str(b), z=str(c))
        tris = et.SubElement(mesh, "triangles")
        for a, b, c in m.faces:
            et.SubElement(tris, "triangle", v1=str(a), v2=str(b), v3=str(c))
        meta(
            et.SubElement(ob, "part", id=pid, subtype="normal_part"),
            name=label,
            extruder=slot,
        )
    assert abs(total - original.volume) < 0.1
    group = et.SubElement(
        et.SubElement(res, "object", id=str(parent), type="model"), "components"
    )
    for pid in [parent - 2, parent - 1]:
        et.SubElement(
            group, "component", objectid=str(pid), transform="1 0 0 0 1 0 0 0 1 0 0 0"
        )
    et.SubElement(
        build,
        "item",
        objectid=str(parent),
        transform=f"1 0 0 0 1 0 0 0 1 {x} {y} 1.8",
        printable="1",
    )
for i, title in enumerate(titles, 1):
    plate = et.SubElement(cfg, "plate")
    meta(plate, plater_id=i, plater_name=title, locked="false")
    meta(
        et.SubElement(plate, "model_instance"),
        object_id=i * 3,
        instance_id=0,
        identify_id=i + 40,
    )
with (
    ZipFile("../Puzzles - clear tower.3mf") as src,
    ZipFile("Rainbow Unicorn.3mf", "w", ZIP_DEFLATED) as dest,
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
    settings.update(wipe_tower_x=["5"] * 4, wipe_tower_y=["120"] * 4)
    dest.writestr("Metadata/project_settings.config", json.dumps(settings))
    for n, t in [("3D/3dmodel.model", root), ("Metadata/model_settings.config", cfg)]:
        dest.writestr(n, et.tostring(t, encoding="UTF-8", xml_declaration=True))
