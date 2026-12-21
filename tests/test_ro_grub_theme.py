import os
import shutil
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

    def run_script(self, *args, check=True, env_extra=None):
        env = os.environ.copy()
        env["RO_GRUB_ROOT"] = str(self.root)
        if env_extra:
            env.update(env_extra)
        return subprocess.run(
            ["bash", str(SCRIPT), *args],
            env=env,
            capture_output=True,
            text=True,
            check=check,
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

    def _snapshot_grub_config(self):
        defaults = (self.root / "etc/default/grub").read_bytes()
        grub_cfg_path = self.root / "boot/grub2/grub.cfg"
        grub_cfg = grub_cfg_path.read_bytes() if grub_cfg_path.exists() else None
        grub_d = {}
        for p in sorted((self.root / "etc/grub.d").iterdir()):
            grub_d[p.name] = (p.read_bytes(), p.stat().st_mode)
        return defaults, grub_cfg, grub_d

    def test_refresh_theme_off_writes_nothing(self):
        (self.root / "boot/grub2/grub.cfg").write_bytes(b"original-cfg")
        before = self._snapshot_grub_config()
        self.run_script("refresh")
        self.assertFalse((self.root / "boot/grub2/themes/ro").exists())
        self.assertEqual(self._snapshot_grub_config(), before)

    def test_refresh_identical_copy_noop(self):
        self.run_script("enable", "--no-regenerate")
        (self.root / "boot/grub2/grub.cfg").write_bytes(b"original-cfg")
        before = self._snapshot_grub_config()
        dst = self.root / "boot/grub2/themes/ro"
        inode_before = dst.stat().st_ino
        res = self.run_script("refresh")
        self.assertEqual(res.stdout, "")
        self.assertEqual(dst.stat().st_ino, inode_before)
        self.assertEqual(self._snapshot_grub_config(), before)

    def test_refresh_old_copy_updates_and_preserves_configs(self):
        self.run_script("enable", "--no-regenerate")
        (self.root / "boot/grub2/grub.cfg").write_bytes(b"original-cfg")
        before = self._snapshot_grub_config()
        dst = self.root / "boot/grub2/themes/ro"
        (dst / "theme.txt").write_text('desktop-image: "old.jpg"\n')
        (dst / "old-file.png").write_bytes(b"obsolete")

        res = self.run_script("refresh")
        self.assertIn("yenilendi", res.stdout)
        self.assertEqual((dst / "theme.txt").read_bytes(), b'desktop-image: "bg.jpg"\n')
        self.assertFalse((dst / "old-file.png").exists())
        self.assertEqual(self._snapshot_grub_config(), before)

    def test_refresh_keeps_user_bg_and_menu_art(self):
        bg = self.root / "var/lib/ro-boot-screen/background.jpg"
        menu = self.root / "var/lib/ro-boot-screen/menu"
        (menu / "icons").mkdir(parents=True)
        bg.write_bytes(b"user-bg")
        (menu / "select_c.png").write_bytes(b"user-select_c")
        (menu / "icons/ro.png").write_bytes(b"user-icon-ro")

        self.run_script("enable", "--no-regenerate")
        (self.root / "boot/grub2/grub.cfg").write_bytes(b"original-cfg")
        before = self._snapshot_grub_config()

        src = self.root / "usr/share/grub/themes/ro"
        (src / "theme.txt").write_text('desktop-image: "bg.jpg"\n# updated\n')
        (src / "icons/recovery.png").write_bytes(b"pkg-icon-recovery-v2")

        self.run_script("refresh")
        dst = self.root / "boot/grub2/themes/ro"
        self.assertEqual((dst / "theme.txt").read_bytes(), b'desktop-image: "bg.jpg"\n# updated\n')
        self.assertEqual((dst / "bg.jpg").read_bytes(), b"user-bg")
        self.assertEqual((dst / "select_c.png").read_bytes(), b"user-select_c")
        self.assertEqual((dst / "icons/ro.png").read_bytes(), b"user-icon-ro")
        self.assertEqual((dst / "icons/recovery.png").read_bytes(), b"pkg-icon-recovery-v2")
        self.assertEqual(self._snapshot_grub_config(), before)

    def test_refresh_refuses_symlink_copy_path(self):
        self.run_script("enable", "--no-regenerate")
        dst = self.root / "boot/grub2/themes/ro"
        target = self.root / "outside-target"
        target.mkdir()
        (target / "keep.txt").write_text("do-not-touch")
        shutil.rmtree(dst)
        os.symlink(target, dst)

        res = self.run_script("refresh", check=False)
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("sembolik bağ", res.stderr)
        self.assertTrue(dst.is_symlink())
        self.assertEqual((target / "keep.txt").read_text(), "do-not-touch")

    def test_refresh_cleans_leftover_directories(self):
        self.run_script("enable", "--no-regenerate")
        themes_dir = self.root / "boot/grub2/themes"
        dst = themes_dir / "ro"
        (dst / "theme.txt").write_text("old\n")
        leftover_new = themes_dir / ".ro.new.stale1"
        leftover_old = themes_dir / ".ro.old.stale2"
        leftover_new.mkdir()
        leftover_old.mkdir()
        (leftover_new / "junk").write_text("x")
        (leftover_old / "junk").write_text("y")

        self.run_script("refresh")
        self.assertFalse(leftover_new.exists())
        self.assertFalse(leftover_old.exists())
        self.assertEqual((dst / "theme.txt").read_bytes(), b'desktop-image: "bg.jpg"\n')

    def test_refresh_recovers_interrupted_swap(self):
        self.run_script("enable", "--no-regenerate")
        themes_dir = self.root / "boot/grub2/themes"
        (themes_dir / "ro/theme.txt").write_text("old\n")
        (themes_dir / "ro").rename(themes_dir / ".ro.old.123")
        self.run_script("refresh")
        self.assertEqual((themes_dir / "ro/theme.txt").read_bytes(), b'desktop-image: "bg.jpg"\n')
        self.assertEqual([p.name for p in themes_dir.iterdir()], ["ro"])

    def test_refresh_failing_copy_leaves_old_copy_intact(self):
        self.run_script("enable", "--no-regenerate")
        themes_dir = self.root / "boot/grub2/themes"
        dst = themes_dir / "ro"
        (dst / "theme.txt").write_text("old-working-theme\n")
        (dst / "bg.jpg").write_bytes(b"old-working-bg")

        # Fake cp that fails partway through
        fake_bin = self.root / "fake-bin"
        fake_bin.mkdir()
        fake_cp = fake_bin / "cp"
        fake_cp.write_text("#!/bin/sh\necho 'cp: No space left on device' >&2\nexit 1\n")
        fake_cp.chmod(0o755)

        env_extra = {"PATH": f"{fake_bin}:{os.environ.get('PATH', '')}"}
        res = self.run_script("refresh", check=False, env_extra=env_extra)
        self.assertNotEqual(res.returncode, 0)
        self.assertEqual((dst / "theme.txt").read_bytes(), b"old-working-theme\n")
        self.assertEqual((dst / "bg.jpg").read_bytes(), b"old-working-bg")
        self.assertEqual(list(themes_dir.glob(".ro.new.*")), [])
        self.assertEqual(list(themes_dir.glob(".ro.old.*")), [])

    @unittest.skipIf(os.geteuid() == 0, "root ignores directory read permissions")
    def test_status_without_read_permission(self):
        boot_grub = self.root / "boot/grub2"
        grub_d = self.root / "etc/grub.d"
        boot_grub.chmod(0o000)
        grub_d.chmod(0o000)
        try:
            res = self.run_script("status")
        finally:
            boot_grub.chmod(0o755)
            grub_d.chmod(0o755)
        self.assertIn("Kopya: okunamıyor (root gerekir)", res.stdout)
        self.assertNotIn("Kopya: yok", res.stdout)
        self.assertIn("UEFI satırı: okunamıyor (root gerekir)", res.stdout)
        self.assertNotIn("UEFI satırı: yok", res.stdout)


if __name__ == "__main__":
    unittest.main()
