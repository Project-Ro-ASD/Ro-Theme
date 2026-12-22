"""Fotoğraf duvar kâğıtları: paket düzeni, sahiplik ve lisans kaydı."""
import json
import unittest

from tests.helpers import ROOT
from tests.test_scene_wallpapers import jpeg_size
from rotheme import manifest

PHOTOGRAPHER = "Enes Malik ARSLAN"
LICENSE = "CC-BY-SA-4.0"


class PhotoWallpapers(unittest.TestCase):
    def test_packages(self):
        for name in manifest.PHOTO_WALLPAPERS:
            package = ROOT / "assets/wallpapers" / name
            with self.subTest(name=name):
                data = json.loads((package / "metadata.json").read_text(encoding="utf-8"))
                self.assertEqual(data["KPackageStructure"], "Wallpaper/Images")
                plugin = data["KPlugin"]
                self.assertEqual(plugin["Id"], name)
                self.assertTrue(plugin["Name"] and plugin["Name[tr]"])
                self.assertEqual(plugin["Authors"], [{"Name": PHOTOGRAPHER}])
                self.assertEqual(plugin["License"], LICENSE)
                self.assertEqual(jpeg_size(package / "contents/images/3840x2160.jpg"), (3840, 2160))
                self.assertFalse((package / "contents/images_dark").exists())   # iki şemada da aynı fotoğraf
                self.assertIn(manifest.Entry(f"assets/wallpapers/{name}", f"{{datadir}}/wallpapers/{name}"),
                              manifest.INSTALL)
                for rel in ("metadata.json", "contents/images/3840x2160.jpg"):
                    self.assertIn(f"{{datadir}}/wallpapers/{name}/{rel}", manifest.REQUIRED_FILES)
                    self.assertIn(f"usr/share/wallpapers/{name}/{rel}", manifest.INSTALLED_REQUIRED)

    def test_not_default(self):
        self.assertNotIn(manifest.WALLPAPER_PACKAGE, manifest.PHOTO_WALLPAPERS)
        self.assertNotIn(manifest.LOCK_WALLPAPER_PACKAGE, manifest.PHOTO_WALLPAPERS)

    def test_credit_is_recorded(self):
        assets = (ROOT / "LICENSES/ASSETS.md").read_text(encoding="utf-8")
        for name in manifest.PHOTO_WALLPAPERS:
            rows = [line for line in assets.splitlines() if line.startswith("|") and f"assets/wallpapers/{name}/" in line]
            self.assertEqual(len(rows), 1, name)
            self.assertIn(PHOTOGRAPHER, rows[0])
        self.assertIn(PHOTOGRAPHER, (ROOT / "README.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
