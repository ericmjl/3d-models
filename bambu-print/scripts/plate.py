# /// script
# dependencies = ["trimesh>=4,<5", "scipy"]
# ///
"""Prepare one plate from trusted, print-oriented STL files."""

import argparse
import hashlib
import json
import re
import subprocess
import tempfile
import zipfile
from pathlib import Path

import trimesh

app = Path("/Applications/BambuStudio.app/Contents")
profiles = app / "Resources/profiles/BBL"
machine = "Bambu Lab X1 Carbon 0.4 nozzle"
process = "0.20mm Standard @BBL X1C"
material = "Bambu PLA Basic @BBL X1C"


def profile(kind, name):
    data = json.loads((profiles / kind / (name + ".json")).read_text())
    parent = data.pop("inherits", None)
    result = profile(kind, parent) if parent else {}
    for template in data.pop("include", []):
        result.update(profile(kind, template))
    result.update(data)
    return result


def inspect_job(path, expected=None):
    with zipfile.ZipFile(path) as archive:
        names = [n for n in archive.namelist() if n.endswith(".gcode")]
        if names != ["Metadata/plate_1.gcode"]:
            raise ValueError("Expected one sliced plate")
        code = archive.read(names[0]).decode()
        settings = json.loads(archive.read("Metadata/project_settings.config"))
        for key in (
            "printer_model",
            "nozzle_diameter",
            "curr_bed_type",
            "filament_settings_id",
            "layer_height",
        ):
            print(key, settings.get(key))
        meta = json.loads(archive.read("Metadata/plate_1.json"))
        objects = meta["bbox_objects"]
        if (
            not objects
            or meta["filament_ids"] != [0]
            or (expected and sorted(o["name"] for o in objects) != sorted(expected))
        ):
            raise ValueError("Expected all input parts on a single-filament plate")
        labels = set(
            re.findall(
                r"^; start printing object, unique label id: (\d+)", code, re.MULTILINE
            )
        )
        if len(labels) != len(objects) or "; FEATURE: Outer wall" not in code:
            raise ValueError("Missing object toolpaths")
        if (
            settings.get("printer_model") != "Bambu Lab X1 Carbon"
            or settings.get("nozzle_diameter") != ["0.4"]
            or settings.get("filament_settings_id") != [material]
            or settings.get("layer_height") != "0.2"
        ):
            raise ValueError("Unexpected printer, material or layer profile")
        print(
            "\n".join(
                line
                for line in code[:4000].splitlines()
                if "time" in line or "weight" in line
            )
        )
        if not re.search(r"^G1 .*E[0-9]", code, re.MULTILINE):
            raise ValueError("Missing extrusion moves")
        return settings


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("files", type=Path, nargs="+")
    parser.add_argument(
        "--bed",
        choices=["Textured PEI Plate", "High Temp Plate", "Cool Plate"],
        required=True,
    )
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as directory:
        work = Path(directory)
        for kind, name in [
            ("machine", machine),
            ("process", process),
            ("filament", material),
        ]:
            config = profile(kind, name)
            if kind == "machine":
                config["curr_bed_type"] = args.bed
            (work / (kind + ".json")).write_text(json.dumps(config))
        files = []
        for i, path in enumerate(args.files):
            if path.suffix.lower() != ".stl":
                parser.error("Supply STL files only")
            mesh = trimesh.load_mesh(path)
            if not mesh.is_volume or mesh.body_count != 1:
                parser.error("Expected one closed solid per file")
            target = work / f"part{i}.stl"
            mesh.export(target)
            files.append(str(target))
        job = work / "plate.3mf"
        cmd = [
            app / "MacOS/BambuStudio",
            "--debug",
            "2",
            "--load-settings",
            "machine.json;process.json",
            "--load-filaments",
            "filament.json",
            "--orient",
            "0",
            "--arrange",
            "1",
            "--slice",
            "0",
            "--export-3mf",
            str(job),
            *files,
        ]
        subprocess.run(cmd, cwd=work, check=True, timeout=300)
        settings = inspect_job(job, [Path(f).name for f in files])
        if settings.get("curr_bed_type") != args.bed:
            raise ValueError("Plate mismatch")
        data = job.read_bytes()
        output = Path.cwd() / (
            "plate-" + hashlib.sha256(data).hexdigest()[:16] + ".3mf"
        )
        output.write_bytes(data)
        print(output)


if __name__ == "__main__":
    main()
