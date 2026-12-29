# /// script
# dependencies = ["trimesh>=4,<5", "scipy"]
# ///
"""Offline tests using a local sliced fixture. No network or credentials."""

import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import printer


class TestPrint(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        config = Path(folder.name) / "config.json"
        config.write_text(json.dumps({"access_code": {"TEST": "dummy"}}))
        self.states = {
            "online": "on",
            "print_status": "finish",
            "current_stage": "idle",
            "sd_card_status": "normal",
            "print_error": "off",
            "hms_errors": "off",
            "hybrid_mqtt_control_blocked": "off",
            "nozzle_size": "0.4",
            "ip_address": "192.168.1.21",
            "ams_1_tray_3": "Bambu PLA Basic",
        }
        self.starts = []
        self.args = SimpleNamespace(
            action="start",
            job=fixture,
            slot=3,
            color="000000",
            bed="Textured PEI Plate",
            confirm=hashlib.sha256(fixture.read_bytes()).hexdigest(),
        )
        self.args.job = Path(folder.name) / fixture.name
        self.args.job.write_bytes(fixture.read_bytes())
        self.args.confirm = printer.approval_key(self.args.confirm, "TEST", self.args)
        mocks = patch.multiple(
            printer, studio=config, auth=lambda: "dummy", request=self.fake_request
        )
        mocks.start()
        self.addCleanup(mocks.stop)
        upload = patch.object(printer, "transfer", return_value="cache/demo.3mf")
        self.transfer = upload.start()
        self.addCleanup(upload.stop)

    def fake_request(self, token, endpoint, payload=None):
        if endpoint == "states":
            return json.dumps(
                [
                    {
                        "entity_id": "sensor.x1c_test_" + k,
                        "state": v,
                        "attributes": {"color": "#000000FF"},
                    }
                    for k, v in self.states.items()
                ]
            )
        if endpoint == "template":
            return "a" * 32
        self.assertEqual(endpoint, "services/bambu_lab/print_project_file")
        self.starts.append(payload)

    def test_ready(self):
        printer.run(self.args)
        with self.assertRaises(FileExistsError):
            printer.run(self.args)
        self.assertEqual(len(self.starts), 1)
        self.assertEqual(self.starts[0]["ams_mapping"], "2")
        self.assertEqual(self.starts[0]["filepath"], "cache/demo.3mf")

    def test_blocked(self):
        for key, value in {
            "sd_card_status": "missing",
            "hms_errors": "on",
            "current_stage": "printing",
            "online": "unavailable",
            "ams_1_tray_3": "Empty",
            "nozzle_size": "0.6",
        }.items():
            with patch.dict(self.states, {key: value}), self.assertRaises(SystemExit):
                printer.run(self.args)
        for key, value in {
            "color": "00AE42",
            "confirm": "wrong",
            "bed": "Cool Plate",
        }.items():
            with patch.object(self.args, key, value), self.assertRaises(SystemExit):
                printer.run(self.args)
        self.transfer.assert_not_called()
        self.assertFalse(self.starts)

    def test_changed(self):
        def change(*args):
            self.states["hms_errors"] = "on"
            return "cache/demo.3mf"

        self.transfer.side_effect = change
        with self.assertRaises(SystemExit):
            printer.run(self.args)
        self.transfer.assert_called_once()
        self.assertFalse(self.starts)


if __name__ == "__main__":
    fixture = Path(sys.argv.pop(1))
    unittest.main()
