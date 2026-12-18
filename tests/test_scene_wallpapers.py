#!/usr/bin/env python3
"""Ro sahne duvar kâğıdı paketleri eksiksiz ve maskelerden yeniden üretilebilir."""
from pathlib import Path
import json
import struct
import subprocess
import sys
import tempfile
import unittest

from tests.helpers import ROOT  # noqa: F401
from rotheme import manifest

WALLPAPERS = ROOT / "assets/wallpapers"
SCRIPT = ROOT / "tools/make-scene-wallpapers.py"
PYTHON = "/usr/bin/python3" if Path("/usr/bin/python3").exists() else sys.executable
SCENES = (
    "RoDaglar", "RoAurora", "RoBulutDenizi1", "RoBulutDenizi2", "RoKagitYaylar",
    "RoKumul1", "RoKumul2", "RoHalkalar",
    "RoKuzeyIsigi1", "RoKuzeyIsigi2", "RoAyDeniz1", "RoAyDeniz2", "RoBuzSirtlari1", "RoBuzSirtlari2", "RoIsikSeritleri1", "RoIsikSeritleri2", "RoMaviSaat1", "RoMaviSaat2", "RoSisliUfuk1", "RoSisliUfuk2", "RoDuz",
)
MASKS = (
    "daglar.png", "aurora.png", "bulut-denizi-1.png", "bulut-denizi-2.png",
    "kagit-yaylar.png", "kumul-1.png", "kumul-2.png", "halkalar.png",
    "kuzey-isigi-1.png", "kuzey-isigi-2.png", "ay-deniz-1.png", "ay-deniz-2.png", "buz-sirtlari-1.png", "buz-sirtlari-2.png", "isik-seritleri-1.png", "isik-seritleri-2.png", "mavi-saat-1.png", "mavi-saat-2.png", "sisli-ufuk-1.png", "sisli-ufuk-2.png",
)
STATS_SCRIPT = """
import json, sys
import numpy as np
from PIL import Image
out = {}
for path in sys.argv[1:]:
    data = np.asarray(Image.open(path).convert("RGB"), dtype=np.float64)
    out[path] = [float(data.mean()), float(data.std())]
print(json.dumps(out))
"""
HAS_IMAGING = subprocess.run([PYTHON, "-c", "import numpy, PIL"], capture_output=True).returncode == 0


def jpeg_size(path: Path) -> tuple[int, int]:
    data = path.read_bytes()
    if data[:2] != b"\xff\xd8":
        raise ValueError(f"JPEG değil: {path}")
    i = 2
    while i + 9 < len(data):
        marker, length = data[i + 1], struct.unpack(">H", data[i + 2:i + 4])[0]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[i + 5:i + 9])
            return width, height
        i += 2 + length
    raise ValueError(f"JPEG boyutu yok: {path}")


def png_size(path: Path) -> tuple[int, int]:
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        raise ValueError(f"PNG değil: {path}")
    return struct.unpack(">II", data[16:24])


class SceneWallpapers(unittest.TestCase):
    def test_metadata_and_images(self):
        root = manifest.DIRS["datadir"].lstrip("/")
        for scene in SCENES:
            package = WALLPAPERS / scene
            with self.subTest(scene=scene):
                data = json.loads((package / "metadata.json").read_text(encoding="utf-8"))
                self.assertEqual(data["KPlugin"]["Id"], scene)
                self.assertEqual(data["KPackageStructure"], "Wallpaper/Images")
                self.assertEqual(data["KPlugin"]["License"], "CC-BY-SA-4.0")
                self.assertEqual(data["KPlugin"]["Authors"], [{"Name": "Project Ro-ASD"}])
                for rel in ("contents/images/3840x2160.jpg", "contents/images_dark/3840x2160.jpg"):
                    path = package / rel
                    self.assertTrue(path.is_file(), rel)
                    self.assertEqual(jpeg_size(path), (3840, 2160))
                for rel in ("metadata.json", "contents/images/3840x2160.jpg",
                            "contents/images_dark/3840x2160.jpg"):
                    self.assertIn(f"{{datadir}}/wallpapers/{scene}/{rel}", manifest.REQUIRED_FILES)
                    self.assertIn(f"{root}/wallpapers/{scene}/{rel}", manifest.INSTALLED_REQUIRED)
                self.assertIn(
                    manifest.Entry(f"assets/wallpapers/{scene}", f"{{datadir}}/wallpapers/{scene}"),
                    manifest.INSTALL,
                )

    @unittest.skipUnless(HAS_IMAGING, "numpy/Pillow kurulu değil")
    def test_light_brighter_than_dark_and_not_flat(self):
        paths = []
        for scene in SCENES:
            paths.append(str(WALLPAPERS / scene / "contents/images/3840x2160.jpg"))
            paths.append(str(WALLPAPERS / scene / "contents/images_dark/3840x2160.jpg"))
        result = subprocess.run(
            [PYTHON, "-c", STATS_SCRIPT, *paths],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        stats = json.loads(result.stdout)
        for index, scene in enumerate(SCENES):
            with self.subTest(scene=scene):
                light_mean, light_std = stats[paths[index * 2]]
                dark_mean, dark_std = stats[paths[index * 2 + 1]]
                self.assertGreater(light_mean, dark_mean)
                self.assertGreater(light_std, 1.0)
                self.assertGreater(dark_std, 1.0)

    def test_masks_stay_out_of_manifest(self):
        for name in MASKS:
            self.assertTrue((WALLPAPERS / "_scene-masks" / name).is_file(), name)
        self.assertTrue((WALLPAPERS / "_scene-masks/KAYNAK.md").is_file())
        for entry in manifest.INSTALL:
            self.assertNotIn("_scene-masks", entry.src)
            self.assertNotIn("_scene-masks", entry.dest)

    @unittest.skipUnless(HAS_IMAGING, "numpy/Pillow kurulu değil")
    def test_script_regenerates_identical_outputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run(
                [PYTHON, str(SCRIPT), tmp],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            for scene in SCENES:
                with self.subTest(scene=scene):
                    for rel in ("metadata.json", "contents/images/3840x2160.jpg",
                                "contents/images_dark/3840x2160.jpg"):
                        self.assertEqual(
                            (Path(tmp) / scene / rel).read_bytes(),
                            (WALLPAPERS / scene / rel).read_bytes(),
                            f"{scene}/{rel}",
                        )


if __name__ == "__main__":
    unittest.main()
