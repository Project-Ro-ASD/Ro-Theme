#!/usr/bin/env python3
"""Dolphin ve dosya iletişim kutularının yer adları Ro simgesine düşer (Papirus'a değil)."""
import configparser
from pathlib import Path
import unittest

PLACES = Path(__file__).resolve().parents[1] / "platform/icons/ro-icons/places"
# XDG kullanıcı dizinleri için KDE'nin istediği adlar (KFilePlacesModel, user-places.xbel)
XDG_PLACES = ("user-home", "user-desktop", "folder-documents", "folder-downloads", "folder-music",
              "folder-pictures", "folder-videos", "folder-publicshare", "folder-templates", "user-trash")


class IconPlaces(unittest.TestCase):
    def test_xdg_yerleri_her_boyutta_var(self):
        for size in sorted(p for p in PLACES.iterdir() if p.is_dir()):
            for name in XDG_PLACES:
                with self.subTest(size=size.name, name=name):
                    self.assertTrue((size / f"{name}.svg").exists())

    def test_ag_simgesi_kucuk_boyutlarda_cizgili(self):
        for size in ("16", "22", "24"):
            with self.subTest(size=size):
                self.assertTrue((PLACES / size / "folder-network.svg").exists())

    def test_olcekli_ekranda_da_kucuk_cizimler(self):
        """%200 ölçekte 16 px simge 32 px istenir; @2x dizini yoksa 32'nin dolu klasörü seçilir (ICO-05)."""
        cfg = configparser.RawConfigParser()
        cfg.optionxform = str
        cfg.read(PLACES.parent / "index.theme", encoding="utf-8")
        scaled = cfg["Icon Theme"]["ScaledDirectories"].split(",")
        for size in ("16", "22", "24"):
            for scale in ("2", "3"):
                name = f"places/{size}@{scale}x"
                with self.subTest(name=name):
                    self.assertIn(name, scaled)
                    self.assertEqual((cfg[name]["Size"], cfg[name]["Scale"]), (size, scale))
                    self.assertEqual((PLACES.parent / name).resolve(), PLACES / size)


if __name__ == "__main__":
    unittest.main()
