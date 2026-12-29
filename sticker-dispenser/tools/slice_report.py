# /// script
# dependencies = ["trimesh", "numpy"]
# ///
"""Slice each printable part (and the full plate) headless with the Bambu Studio CLI
and report print time, filament grams and support material.

Usage:
    uv run tools/slice_report.py [--stl-dir out] [--runs 2] [--json work/slice_report.json]
                                 [--modes support,nosupport] [--parts base,axle,hub,plate]

Setup it reproduces (Eric's BambuStudio.conf):
    printer  "Bambu Lab X1 Carbon 0.4 nozzle"
    process  "0.20mm Standard @BBL X1C"      (2 walls, 15% infill, as shipped)
    filament "Bambu PLA Basic @BBL X1C"      (density 1.26 g/cm3, 1.75 mm)
The system presets use `inherits` chains; they are flattened (parent first, child
overrides) into a temp folder and passed with --load-settings / --load-filaments.

Modes:
    support    enable_support = 1, support_type = tree(auto), support_threshold_angle = 30
               (Bambu's defaults once supports are switched on)
    nosupport  enable_support = 0 (the preset's own default)

Where every number comes from (per slice):
    time_s          result.json -> sliced_plates[0].total_predication  (seconds, what the
                    printer shows; includes start G-code). Cross-checked against the
                    sliced 3MF Metadata/slice_info.config "prediction".
    grams           result.json -> filaments[0].total_used_g. Cross-checked against
                    slice_info.config "weight" and the G-code header
                    "; total filament weight [g]".
    support_time_s  result.json -> feature_type_times["Support"] + ["Support interface"].
    support_g       G-code: sum of E on extrusion moves that travel in XY (relative
                    extrusion, M83) inside "; FEATURE: Support" and "; FEATURE: Support
                    interface" sections, x filament cross-section (pi * 0.875^2 mm2)
                    x 1.26 g/cm3. Bare primes ("G1 E.8" after a travel) are excluded
                    because each is cancelled by a matching retraction; they deposit nothing.
                    Cross-checked against result.json total_used_g - main_used_g
                    (Bambu's model-only weight), column "Bambu support g".
    support_used    slice_info.config "support_used" flag.
    support_where   G-code: XY bounding box and Z range of the support extrusion moves
                    that travel in XY, converted back to model coordinates (CAD frame) for
                    single parts.
Repeatability: grams are bit-identical between runs; Bambu's time estimate jitters by a few
seconds (multithreaded slicing), so the report shows the time spread instead of "equal".
"""
import argparse
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

import trimesh

ROOT = Path(__file__).resolve().parent.parent
BAMBU = "/Applications/BambuStudio.app/Contents/MacOS/BambuStudio"
PRESETS = Path.home() / "Library/Application Support/BambuStudio/system/BBL"
MACHINE = "Bambu Lab X1 Carbon 0.4 nozzle"
PROCESS = "0.20mm Standard @BBL X1C"
FILAMENT = "Bambu PLA Basic @BBL X1C"
PARTS = ["base", "axle", "hub"]   # "hub" only exists in the v1 baseline


def flatten_preset(kind, name):
    index = {}
    for path in (PRESETS / kind).glob("*.json"):
        try:
            data = json.loads(path.read_text())
        except (json.JSONDecodeError, UnicodeDecodeError):
            continue
        if "name" in data:
            index[data["name"]] = data
    chain = []
    while name:
        chain.append(index[name])
        name = index[name].get("inherits")
    merged = {}
    for data in reversed(chain):
        merged.update(data)
    merged.pop("inherits", None)
    return merged


def write_presets(folder):
    machine = flatten_preset("machine", MACHINE)
    process = flatten_preset("process", PROCESS)
    filament = flatten_preset("filament", FILAMENT)
    (folder / "machine.json").write_text(json.dumps(machine, indent=1))
    (folder / "filament.json").write_text(json.dumps(filament, indent=1))
    for mode, overrides in {
        "support": {"enable_support": "1", "support_type": "tree(auto)", "support_threshold_angle": "30"},
        "nosupport": {"enable_support": "0"},
    }.items():
        (folder / f"process_{mode}.json").write_text(json.dumps({**process, **overrides}, indent=1))
    density = float(filament["filament_density"][0])
    diameter = float(filament["filament_diameter"][0])
    return density, diameter


def gcode_stats(gcode_path, density, diameter):
    """Support extrusion (grams), its bounding box, and header values from the G-code."""
    area = math.pi * (diameter / 2) ** 2
    feature, z, x, y = None, 0.0, 0.0, 0.0
    support_e = 0.0
    bbox = [math.inf, math.inf, math.inf, -math.inf, -math.inf, -math.inf]
    header = {}
    move = re.compile(r"^G[123] ")
    with open(gcode_path) as fh:
        for line in fh:
            if line.startswith(";"):
                if line.startswith("; FEATURE: "):
                    feature = line[11:].strip()
                elif line.startswith("; Z_HEIGHT: "):
                    z = float(line[12:])
                elif line.startswith("; total filament weight [g] :"):
                    header["weight_g"] = float(line.split(":")[1])
                elif line.startswith("; model printing time:"):
                    header["time_text"] = line.split(";", 2)[1].strip()
                continue
            if not move.match(line):
                continue
            e, moved = None, False
            for token in line.split()[1:]:
                key, val = token[0], token[1:]
                if key == "X":
                    x, moved = float(val), True
                elif key == "Y":
                    y, moved = float(val), True
                elif key == "E":
                    e = float(val)
            if e and e > 0 and feature and feature.startswith("Support"):
                if not moved:
                    continue            # prime after a travel: cancelled by its retraction
                support_e += e
                bbox = [min(bbox[0], x), min(bbox[1], y), min(bbox[2], z),
                        max(bbox[3], x), max(bbox[4], y), max(bbox[5], z)]
    support_g = support_e * area * density / 1000.0
    return support_g, (bbox if support_e > 0 else None), header


def slice_one(name, stls, mode, presets, out_folder, density, diameter):
    work = out_folder / f"{name}_{mode}"
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    cmd = [BAMBU,
           "--load-settings", f"{presets / 'machine.json'};{presets / f'process_{mode}.json'}",
           "--load-filaments", str(presets / "filament.json"),
           "--arrange", "1", "--orient", "0", "--slice", "0",
           "--export-3mf", f"{name}.3mf",          # Bambu joins this onto --outputdir
           "--outputdir", str(work),
           *[str(s) for s in stls]]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    result_path = work / "result.json"
    if proc.returncode != 0 or not result_path.exists():
        raise RuntimeError(f"Bambu Studio failed for {name}/{mode} (rc={proc.returncode}):\n"
                           + (proc.stdout + proc.stderr)[-2000:])
    result = json.loads(result_path.read_text())
    plate = result["sliced_plates"][0]
    times = plate["feature_type_times"]
    with zipfile.ZipFile(work / f"{name}.3mf") as zf:
        info = zf.read("Metadata/slice_info.config").decode()
    meta = dict(re.findall(r'<metadata key="([^"]+)" value="([^"]*)"', info))
    support_g, bbox, header = gcode_stats(work / "plate_1.gcode", density, diameter)

    where = None
    if bbox and len(plate["objects"]) == 1 and len(stls) == 1:
        # convert bed coordinates back into the CAD frame of this part
        bed_min = plate["objects"][0]["bbox"]
        model_min = trimesh.load(stls[0], force="mesh").bounds[0]
        dx, dy = model_min[0] - bed_min["x"], model_min[1] - bed_min["y"]
        where = {"x": [round(bbox[0] + dx, 1), round(bbox[3] + dx, 1)],
                 "y": [round(bbox[1] + dy, 1), round(bbox[4] + dy, 1)],
                 "z": [round(bbox[2], 2), round(bbox[5], 2)]}
    return {
        "part": name, "mode": mode,
        "time_s": plate["total_predication"],
        "grams": plate["filaments"][0]["total_used_g"],
        "support_time_s": times.get("Support", 0.0) + times.get("Support interface", 0.0),
        "support_g": round(support_g, 2),
        "support_used": meta.get("support_used") == "true",
        "check_bambu_support_g": round(plate["filaments"][0]["total_used_g"] - plate["filaments"][0]["main_used_g"], 2),
        "support_where": where,
        "check_3mf_prediction_s": float(meta.get("prediction", "nan")),
        "check_3mf_weight_g": float(meta.get("weight", "nan")),
        "check_gcode_header_weight_g": header.get("weight_g"),
        "layers_time_text": header.get("time_text"),
    }


def hms(seconds):
    seconds = int(round(seconds))
    return f"{seconds // 3600}h{seconds % 3600 // 60:02d}m{seconds % 60:02d}s"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stl-dir", default=str(ROOT / "out"))
    ap.add_argument("--runs", type=int, default=1, help="repeat the support-on slices this many times")
    ap.add_argument("--modes", default="support,nosupport")
    ap.add_argument("--parts", default="base,axle,plate", help="v1 also had 'hub'")
    ap.add_argument("--json", help="write all rows to this JSON file")
    ap.add_argument("--keep", help="keep slicer output in this folder (default: temp)")
    args = ap.parse_args()

    stl_dir = Path(args.stl_dir).resolve()
    jobs = []
    for part in args.parts.split(","):
        if part == "plate":   # every printable part that exists in this folder, on one plate
            stls = [stl_dir / f"{p}.stl" for p in PARTS if (stl_dir / f"{p}.stl").exists()]
        else:
            stls = [stl_dir / f"{part}.stl"]
        jobs.append((part, stls))

    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        presets = Path(tmp) / "presets"
        presets.mkdir()
        density, diameter = write_presets(presets)
        out_folder = Path(args.keep).resolve() if args.keep else Path(tmp) / "slices"
        out_folder.mkdir(parents=True, exist_ok=True)
        for mode in args.modes.split(","):
            runs = args.runs if mode == "support" else 1
            for run in range(1, runs + 1):
                for part, stls in jobs:
                    row = slice_one(part, stls, mode, presets, out_folder, density, diameter)
                    row["run"] = run
                    rows.append(row)
                    print(f"  sliced {part:5s} {mode:9s} run {run}: {hms(row['time_s'])} "
                          f"{row['grams']:.2f} g, support {row['support_g']:.2f} g", file=sys.stderr)

    print(f"\nSlicer: Bambu Studio CLI; {MACHINE} / {PROCESS} / {FILAMENT}; STLs from {stl_dir}\n")
    print("| part | mode | run | print time | filament (g) | support (g) | support time | Bambu support g | support where (CAD frame, mm) | 3MF check (s / g) | G-code header (g) |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for r in rows:
        where = r["support_where"]
        where_txt = (f"x {where['x'][0]}..{where['x'][1]}, y {where['y'][0]}..{where['y'][1]}, "
                     f"z {where['z'][0]}..{where['z'][1]}") if where else ("-" if not r["support_g"] else "(plate)")
        print(f"| {r['part']} | {r['mode']} | {r['run']} | {hms(r['time_s'])} | {r['grams']:.2f} | "
              f"{r['support_g']:.2f} | {hms(r['support_time_s'])} | {r['check_bambu_support_g']:.2f} | {where_txt} | "
              f"{r['check_3mf_prediction_s']:.0f} / {r['check_3mf_weight_g']:.2f} | {r['check_gcode_header_weight_g']:.2f} |")

    # determinism check over repeated support-on runs
    if args.runs > 1:
        for part, _ in jobs:
            reps = [r for r in rows if r["part"] == part and r["mode"] == "support"]
            grams_same = len({(round(r["grams"], 2), r["support_g"]) for r in reps}) == 1
            times = [r["time_s"] for r in reps]
            spread = (max(times) - min(times)) / max(times) * 100
            print(f"\nrepeatability over {args.runs} runs, {part}: filament + support grams identical = "
                  f"{'YES' if grams_same else 'NO'}; print-time spread = {max(times) - min(times):.0f} s "
                  f"({spread:.2f}%)", end="")
        print()
    if args.json:
        Path(args.json).parent.mkdir(parents=True, exist_ok=True)
        Path(args.json).write_text(json.dumps(rows, indent=1))


if __name__ == "__main__":
    main()
