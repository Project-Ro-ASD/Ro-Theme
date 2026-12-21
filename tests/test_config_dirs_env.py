"""New accounts start Konsole with the Ro Koyu profile through Ro's own config directory."""
import configparser
import subprocess
import unittest

from tests.helpers import ROOT

SCRIPT = ROOT / "platform/plasma/env/ro-config-dirs.sh"
RO_DIR = "/usr/share/ro-theme/xdg"


class ConfigDirsTest(unittest.TestCase):
    def dirs(self, value=None, times=1):
        env = {"PATH": "/usr/bin:/bin"}
        if value is not None:
            env["XDG_CONFIG_DIRS"] = value
        script = f'. "{SCRIPT}"; ' * times + "printenv XDG_CONFIG_DIRS"
        return subprocess.run(["sh", "-c", script], env=env, check=True, capture_output=True, text=True).stdout.strip()

    def test_ro_directory_goes_last(self):
        self.assertEqual(self.dirs("/etc/xdg:/opt/x"), f"/etc/xdg:/opt/x:{RO_DIR}")

    def test_unset_keeps_etc_xdg(self):
        self.assertEqual(self.dirs(), f"/etc/xdg:{RO_DIR}")

    def test_added_once(self):
        self.assertEqual(self.dirs("/etc/xdg", times=2), f"/etc/xdg:{RO_DIR}")

    def test_default_profile_exists_and_sync_stays_off(self):
        config = configparser.ConfigParser()
        config.optionxform = str
        config.read(ROOT / "platform/konsole/konsolerc")
        self.assertTrue((ROOT / "platform/konsole" / config["Desktop Entry"]["DefaultProfile"]).is_file())
        self.assertNotIn("LightDarkTheme", config)


if __name__ == "__main__":
    unittest.main()
