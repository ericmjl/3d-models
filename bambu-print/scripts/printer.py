# /// script
# dependencies = ["trimesh>=4,<5", "scipy"]
# ///
"""Check, transfer and start an approved local X1C job."""

import argparse
import ftplib
import hashlib
import io
import ipaddress
import json
import re
import socket
import ssl
import subprocess
import urllib.request
import uuid
from pathlib import Path

from plate import app, inspect_job, material

settings_path = Path.home() / ".config/bambu-print/settings.json"
studio = Path.home() / "Library/Application Support/BambuStudio/BambuStudio.conf"


def local_settings():
    if not settings_path.is_file():
        raise SystemExit(f"Configure {settings_path} as described in SKILL.md")
    return json.loads(settings_path.read_text())


def auth():
    settings = local_settings()
    raw = subprocess.check_output(
        [
            "op",
            "item",
            "get",
            settings["item"],
            "--vault",
            settings["vault"],
            "--format",
            "json",
        ],
        timeout=90,
    )
    token = next(
        f["value"] for f in json.loads(raw)["fields"] if f["label"] == "credential"
    )
    if len(token) != 183:
        raise SystemExit("Unexpected key length. Verify the Home Assistant credential.")
    return token


def request(token, endpoint, payload=None):
    data = None if payload is None else json.dumps(payload).encode()
    req = urllib.request.Request(
        local_settings()["api"] + endpoint,
        data,
        {"Authorization": "Bearer " + token, "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=20) as response:
        return response.read().decode()


def status(token, serial, slot, color):
    prefix = "x1c_" + serial.lower() + "_"
    entries = {
        s["entity_id"].split(".", 1)[1][len(prefix) :]: s
        for s in json.loads(request(token, "states"))
        if s["entity_id"].split(".", 1)[1].startswith(prefix)
    }
    states = {k: v["state"] for k, v in entries.items()}
    checks = {
        "online": ["on"],
        "print_status": ["idle", "finish"],
        "current_stage": ["idle"],
        "sd_card_status": ["normal"],
        "print_error": ["off"],
        "hms_errors": ["off"],
        "hybrid_mqtt_control_blocked": ["off"],
        "nozzle_size": ["0.4"],
    }
    problems = [
        k + "=" + states.get(k, "unavailable")
        for k, allowed in checks.items()
        if states.get(k) not in allowed
    ]
    if states.get("hms_errors") == "on":
        print(entries["hms_errors"]["attributes"].get("1-Error", "Check printer"))
    for i in range(1, 5):
        tray = entries.get(f"ams_1_tray_{i}", {})
        shade = tray.get("attributes", {}).get("color", "") or ""
        print(i, tray.get("state"), shade)
        if i == slot and (
            tray.get("state") != "Bambu PLA Basic"
            or shade.upper() != "#" + color + "FF"
        ):
            problems.append("AMS material or color mismatch")
    print(
        "Status:",
        states.get("print_status"),
        states.get("current_stage"),
        "Task:",
        states.get("task_name"),
        states.get("gcode_filename"),
    )
    print("Blocked: " + ", ".join(problems) if problems else "Printer checks passed")
    return states, problems


class PrinterFTP(ftplib.FTP_TLS):
    def open_printer(self, host, serial, password):
        if ipaddress.ip_address(host) not in ipaddress.ip_network("192.168.1.0/24"):
            raise ValueError("Expected a local printer")
        self.host = serial
        raw = socket.create_connection((host, 990), timeout=15)
        self.af = raw.family
        self.sock = self.context.wrap_socket(raw, server_hostname=serial)
        self.file = self.sock.makefile("r", encoding=self.encoding)
        self.welcome = self.getresp()
        self.login("bblp", password)
        self.prot_p()


def transfer(host, serial, password, data):
    context = ssl.create_default_context(cafile=str(app / "Resources/cert/printer.cer"))
    context.verify_flags &= ~ssl.VERIFY_X509_STRICT
    with PrinterFTP(context=context, timeout=30) as ftp:
        ftp.open_printer(host, serial, password)
        print("Verified printer identity and authenticated FTPS")
        if data is None:
            return
        path = "cache/plate-" + uuid.uuid4().hex + ".3mf"
        ftp.storbinary("STOR " + path, io.BytesIO(data))
        received = hashlib.sha256()
        ftp.retrbinary("RETR " + path, received.update)
        if received.digest() != hashlib.sha256(data).digest():
            raise SystemExit("Transfer verification failed")
        print("Verified", path)
        return path


def payload(device, path, slot):
    return {
        "device_id": device,
        "filepath": path,
        "plate": 1,
        "timelapse": False,
        "bed_leveling": True,
        "flow_cali": True,
        "vibration_cali": True,
        "layer_inspect": True,
        "use_ams": True,
        "ams_mapping": str(slot - 1),
    }


def approval_key(digest, serial, args):
    return hashlib.sha256(
        json.dumps([digest, serial, args.slot, args.color, args.bed]).encode()
    ).hexdigest()


def run(args):
    codes = json.loads(studio.read_text())["access_code"]
    if len(codes) != 1:
        raise SystemExit("Expected exactly one paired printer")
    serial, password = next(iter(codes.items()))
    token = auth()
    states, problems = status(token, serial, args.slot, args.color)
    if args.action == "check":
        raise SystemExit(1 if problems else 0)
    if args.action == "probe":
        return transfer(states["ip_address"], serial, password, None)
    if problems or not args.job or not args.slot or not args.color:
        raise SystemExit("Start blocked. Check readiness, job, slot and color.")
    data = args.job.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if args.job.name != "plate-" + digest[:16] + ".3mf":
        raise SystemExit("Confirm the exact approved plate SHA-256")
    settings = inspect_job(io.BytesIO(data))
    if (
        settings.get("printer_model") != "Bambu Lab X1 Carbon"
        or settings.get("nozzle_diameter") != ["0.4"]
        or settings.get("filament_settings_id") != [material]
        or not args.bed
        or settings.get("curr_bed_type") != args.bed
    ):
        raise SystemExit("Profile mismatch")
    approval = approval_key(digest, serial, args)
    if args.action == "plan":
        print("Approval key:", approval)
        return
    if args.confirm != approval:
        raise SystemExit("Approval does not match printer, plate, slot and color")
    if args.job.with_suffix(".requested").exists():
        raise FileExistsError(
            "Already requested. Check the printer before preparing another job."
        )
    entity = "sensor.x1c_" + serial.lower() + "_print_status"
    device = request(
        token, "template", {"template": "{{ device_id('" + entity + "') }}"}
    ).strip()
    if not re.fullmatch("[a-f0-9]{32}", device):
        raise SystemExit("Could not resolve printer device")
    path = transfer(states["ip_address"], serial, password, data)
    latest, problems = status(token, serial, args.slot, args.color)
    if problems or latest["ip_address"] != states["ip_address"]:
        raise SystemExit("Printer changed after upload. No start sent.")
    marker = args.job.with_suffix(".requested")
    with marker.open("x") as record:
        record.write(path + "\n")
    print(
        "Requesting print once. If interrupted, check printer before retrying.",
        flush=True,
    )
    request(
        token, "services/bambu_lab/print_project_file", payload(device, path, args.slot)
    )
    print(
        "Home Assistant accepted the request. Verify job status before reporting it started."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["check", "probe", "plan", "start"])
    parser.add_argument("--job", type=Path)
    parser.add_argument("--slot", type=int, choices=range(1, 5))
    parser.add_argument("--color", type=str.upper)
    parser.add_argument("--bed")
    parser.add_argument("--confirm")
    run(parser.parse_args())
