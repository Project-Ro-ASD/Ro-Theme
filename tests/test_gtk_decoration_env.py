import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests.helpers import ROOT

SCRIPT = ROOT / "platform/plasma/env/ro-gtk-decoration-buttons.sh"
BUTTONS = ("close.svg", "minimize.svg", "maximize.svg", "restore.svg")
THEMES = ("RoDark", "RoLight")


class GtkDecorationButtonsTest(unittest.TestCase):
    def run_script(self, home: Path, data: Path, system: Path) -> subprocess.CompletedProcess:
        env = {
            "HOME": str(home),
            "XDG_DATA_HOME": str(data),
            "RO_AURORAE_SYSTEM_DIR": str(system),
            "PATH": "/usr/bin:/bin",
        }
        return subprocess.run(["sh", str(SCRIPT)], env=env, check=True, capture_output=True, text=True)

    def make_system(self, root: Path, themes=THEMES) -> Path:
        system = root / "system"
        for theme in themes:
            theme_dir = system / theme
            theme_dir.mkdir(parents=True)
            for name in BUTTONS:
                (theme_dir / name).write_text(f"<svg>{theme}-{name}</svg>\n")
            (theme_dir / "metadata.desktop").write_text("[Desktop Entry]\nName=Ro\n")
            (theme_dir / "decoration.svg").write_text("<svg/>\n")
            (theme_dir / f"{theme}rc").write_text("[General]\n")
        return system

    def test_both_themes_get_button_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            system = self.make_system(tmp)
            result = self.run_script(tmp / "home", tmp / "data", system)
            self.assertEqual(result.stdout + result.stderr, "")
            for theme in THEMES:
                target_dir = tmp / "data/aurorae/themes" / theme
                for name in BUTTONS:
                    link = target_dir / name
                    self.assertTrue(link.is_symlink(), link)
                    self.assertEqual(os.readlink(link), str(system / theme / name))
                    self.assertTrue(link.resolve().is_file())
                self.assertFalse((target_dir / "metadata.desktop").exists())
                self.assertFalse((target_dir / "decoration.svg").exists())
                self.assertFalse((target_dir / f"{theme}rc").exists())

    def test_missing_system_dir_creates_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            data = tmp / "data"
            self.run_script(tmp / "home", data, tmp / "missing")
            self.assertFalse((data / "aurorae").exists())

    def test_repeated_runs_are_idempotent(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            system = self.make_system(tmp)
            self.run_script(tmp / "home", tmp / "data", system)
            self.run_script(tmp / "home", tmp / "data", system)
            for theme in THEMES:
                target_dir = tmp / "data/aurorae/themes" / theme
                for name in BUTTONS:
                    link = target_dir / name
                    self.assertTrue(link.is_symlink())
                    self.assertEqual(os.readlink(link), str(system / theme / name))

    def test_user_regular_file_is_preserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            system = self.make_system(tmp)
            user_file = tmp / "data/aurorae/themes/RoDark/close.svg"
            user_file.parent.mkdir(parents=True)
            user_file.write_text("user override\n")
            self.run_script(tmp / "home", tmp / "data", system)
            self.assertFalse(user_file.is_symlink())
            self.assertEqual(user_file.read_text(), "user override\n")

    def test_foreign_symlink_is_preserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            system = self.make_system(tmp)
            foreign = tmp / "custom-close.svg"
            foreign.write_text("<svg>custom</svg>\n")
            link = tmp / "data/aurorae/themes/RoLight/minimize.svg"
            link.parent.mkdir(parents=True)
            link.symlink_to(foreign)
            self.run_script(tmp / "home", tmp / "data", system)
            self.assertTrue(link.is_symlink())
            self.assertEqual(os.readlink(link), str(foreign))

    def test_dangling_ro_link_is_repaired(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            system = self.make_system(tmp)
            link = tmp / "data/aurorae/themes/RoDark/maximize.svg"
            link.parent.mkdir(parents=True)
            link.symlink_to(tmp / "old/ro/aurorae/RoDark/maximize.svg")
            self.assertFalse(link.exists())
            self.run_script(tmp / "home", tmp / "data", system)
            self.assertTrue(link.is_symlink())
            self.assertEqual(os.readlink(link), str(system / "RoDark/maximize.svg"))
            self.assertTrue(link.resolve().is_file())

    def test_default_data_home_uses_home_local_share(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            system = self.make_system(tmp)
            env = {
                "HOME": str(tmp / "home"),
                "RO_AURORAE_SYSTEM_DIR": str(system),
                "PATH": "/usr/bin:/bin",
            }
            subprocess.run(["sh", str(SCRIPT)], env=env, check=True)
            link = tmp / "home/.local/share/aurorae/themes/RoLight/close.svg"
            self.assertTrue(link.is_symlink())
            self.assertEqual(os.readlink(link), str(system / "RoLight/close.svg"))


if __name__ == "__main__":
    unittest.main()
