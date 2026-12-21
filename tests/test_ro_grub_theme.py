import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests.helpers import ROOT

SCRIPT = ROOT / "scripts" / "ro-grub-theme.sh"


class RoGrubThemeTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "usr/share/grub/themes/ro/icons").mkdir(parents=True)
        (self.root / "boot/grub2").mkdir(parents=True)
        (self.root / "etc/default").mkdir(parents=True)
        (self.root / "etc/grub.d").mkdir(parents=True)

        (self.root / "etc/default/grub").write_text('GRUB_TIMEOUT=5\n')
        src = self.root / "usr/share/grub/themes/ro"
        (src / "theme.txt").write_text('desktop-image: "bg.jpg"\n')
        (src / "bg.jpg").write_bytes(b"pkg-bg")
        for prefix in ("select", "scrollbar_thumb"):
            for part in ("c", "e", "n", "ne", "nw", "s", "se", "sw", "w"):
                (src / f"{prefix}_{part}.png").write_bytes(f"pkg-{prefix}_{part}".encode())
        for icon in ("ro", "fedora", "gnu-linux", "linux", "recovery"):
            (src / "icons" / f"{icon}.png").write_bytes(f"pkg-icon-{icon}".encode())

    def tearDown(self):
        self.tmp.cleanup()

    def run_script(self, *args):
        env = os.environ.copy()
        env["RO_GRUB_ROOT"] = str(self.root)
        return subprocess.run(
            ["bash", str(SCRIPT), *args],
            env=env,
            capture_output=True,
            text=True,
            check=True,
        )

    def test_no_menu_dir_keeps_default_behaviour(self):
        self.run_script("enable", "--no-regenerate")
        dst = self.root / "boot/grub2/themes/ro"
        self.assertEqual((dst / "select_c.png").read_bytes(), b"pkg-select_c")
        self.assertEqual((dst / "icons/ro.png").read_bytes(), b"pkg-icon-ro")
        status = self.run_script("status").stdout
        self.assertIn("pakettekiyle aynı", status)

    def test_menu_art_kept_after_enable_and_status_ok(self):
        menu = self.root / "var/lib/ro-boot-screen/menu"
        (menu / "icons").mkdir(parents=True)
        (menu / "select_c.png").write_bytes(b"user-select_c")
        (menu / "scrollbar_thumb_c.png").write_bytes(b"user-thumb_c")
        (menu / "icons/ro.png").write_bytes(b"user-icon-ro")

        self.run_script("enable", "--no-regenerate")
        dst = self.root / "boot/grub2/themes/ro"
        self.assertEqual((dst / "select_c.png").read_bytes(), b"user-select_c")
        self.assertEqual((dst / "scrollbar_thumb_c.png").read_bytes(), b"user-thumb_c")
        self.assertEqual((dst / "icons/ro.png").read_bytes(), b"user-icon-ro")
        self.assertEqual((dst / "icons/recovery.png").read_bytes(), b"pkg-icon-recovery")

        status = self.run_script("status").stdout
        self.assertIn("pakettekiyle aynı", status)

    def test_symlink_ignored(self):
        menu = self.root / "var/lib/ro-boot-screen/menu"
        menu.mkdir(parents=True)
        secret = self.root / "secret.png"
        secret.write_bytes(b"secret-data")
        os.symlink(secret, menu / "select_c.png")

        real_icons = self.root / "real_icons"
        real_icons.mkdir()
        (real_icons / "ro.png").write_bytes(b"evil-icon")
        os.symlink(real_icons, menu / "icons")

        self.run_script("enable", "--no-regenerate")
        dst = self.root / "boot/grub2/themes/ro"
        self.assertEqual((dst / "select_c.png").read_bytes(), b"pkg-select_c")
        self.assertEqual((dst / "icons/ro.png").read_bytes(), b"pkg-icon-ro")

    def test_unknown_name_ignored(self):
        menu = self.root / "var/lib/ro-boot-screen/menu"
        (menu / "icons").mkdir(parents=True)
        (menu / "unknown.png").write_bytes(b"unknown")
        (menu / "theme.txt").write_bytes(b"hijacked")
        (menu / "icons/recovery.png").write_bytes(b"hijacked-recovery")

        self.run_script("enable", "--no-regenerate")
        dst = self.root / "boot/grub2/themes/ro"
        self.assertFalse((dst / "unknown.png").exists())
        self.assertEqual((dst / "theme.txt").read_bytes(), b'desktop-image: "bg.jpg"\n')
        self.assertEqual((dst / "icons/recovery.png").read_bytes(), b"pkg-icon-recovery")


if __name__ == "__main__":
    unittest.main()
