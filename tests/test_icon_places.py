#!/usr/bin/env python3
"""Dolphin ve dosya iletişim kutularının yer adları Ro simgesine düşer (Papirus'a değil)."""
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


if __name__ == "__main__":
    unittest.main()
