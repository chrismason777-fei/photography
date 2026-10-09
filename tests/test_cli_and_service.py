import json
import os
import plistlib
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import engine


REPOSITORY = Path(__file__).parents[1]


class CLIAndServiceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / "tracker"
        shutil.copytree(REPOSITORY / "fixtures" / "new-tracker", self.root)
        self.environment = dict(os.environ, PYTHONPYCACHEPREFIX=str(Path(self.temp.name) / "pycache"))

    def tearDown(self):
        self.temp.cleanup()

    def run_cli(self, *arguments):
        return subprocess.run(["python3", "portrait_tracking.py"] + list(arguments), cwd=REPOSITORY,
                              env=self.environment, text=True, capture_output=True)

    def test_cli_adds_shoot_through_engine(self):
        result = self.run_cli("add-shoot", "--root", str(self.root), "--revision", "1", "--id", "cli-shoot",
                              "--title", "CLI portrait", "--type", "OTHER", "--planned-date", "2026-10-20")
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual("cli-shoot", engine.read(self.root)["shoots"][0]["id"])

    def test_cli_validation_and_export(self):
        valid = self.run_cli("validate", "--root", str(self.root))
        self.assertEqual(0, valid.returncode, valid.stderr)
        self.assertEqual(1, json.loads(valid.stdout)["schemaVersion"])
        exported = self.run_cli("export", "--root", str(self.root), "--date", "2026-10-10")
        self.assertEqual(0, exported.returncode, exported.stderr)
        self.assertIn("December blackout", exported.stdout)

    def test_launch_configuration_paths_and_port(self):
        plist_path = REPOSITORY / "launchd" / "com.feifei.portrait-photography-tracking.plist"
        with plist_path.open("rb") as handle:
            plist = plistlib.load(handle)
        launcher = "/Users/feifei/Development/portrait-photography-tracking/launchd/portrait-tracking-launcher.sh"
        self.assertEqual([launcher], plist["ProgramArguments"])
        self.assertTrue(plist["RunAtLoad"])
        self.assertFalse(plist["KeepAlive"]["SuccessfulExit"])
        text = (REPOSITORY / "launchd" / "portrait-tracking-launcher.sh").read_text()
        self.assertIn("--port 8769", text)
        self.assertIn("$HOME/Documents/PortraitPhotographyTracker", text)
        self.assertNotIn("/Users/dev", text)


if __name__ == "__main__":
    unittest.main()
