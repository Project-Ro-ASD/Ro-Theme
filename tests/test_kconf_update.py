#!/usr/bin/env python3
"""WD-25: Ro temasını eski Aurorae eklentisiyle gösteren kwinrc, kconf_update ile org.ro.kwin.aurorae'ye geçer."""
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from rotheme import manifest

SCRIPT = Path(__file__).resolve().parents[1] / "platform/kconf_update/ro-theme-aurorae-plugin.sh"
UPD = SCRIPT.with_suffix(".upd")


def calistir(dosyalar: dict[str, str]) -> dict[str, str]:
    with tempfile.TemporaryDirectory() as tmp:
        config = Path(tmp)
        for ad, icerik in dosyalar.items():
            (config / ad).parent.mkdir(parents=True, exist_ok=True)
            (config / ad).write_text(icerik)
        subprocess.run(["sh", str(SCRIPT)], check=True, env={"XDG_CONFIG_HOME": tmp, "HOME": tmp, "PATH": "/usr/bin:/bin"})
        return {ad: (config / ad).read_text() for ad in dosyalar}


def kwinrc(library: str, theme: str) -> str:
    return f"[org.kde.kdecoration2]\nBorderSize=Tiny\nlibrary={library}\ntheme={theme}\n"


class Upd(unittest.TestCase):
    def test_upd_betigi_gosterir(self):
        satirlar = UPD.read_text().splitlines()
        self.assertIn("Version=6", satirlar)
        self.assertIn(f"Script={SCRIPT.name},sh", satirlar)

    def test_kurulumda(self):
        hedefler = {e.dest for e in manifest.INSTALL}
        self.assertIn(f"{{datadir}}/kconf_update/{UPD.name}", hedefler)
        self.assertIn(f"{{datadir}}/kconf_update/{SCRIPT.name}", hedefler)


@unittest.skipUnless(shutil.which("kreadconfig6") and shutil.which("kwriteconfig6"), "kf6-kconfig kurulu değil")
class Gecis(unittest.TestCase):
    def test_eski_ro_ayari_gecer(self):
        for eski in ("org.kde.kwin.aurorae.v2", "org.kde.kwin.aurorae"):
            for ad in ("kwinrc", "kdedefaults/kwinrc"):
                sonuc = calistir({ad: kwinrc(eski, manifest.aurorae_theme("dark"))})[ad]
                self.assertIn(f"library={manifest.AURORAE_LIBRARY}\n", sonuc)
                self.assertIn("BorderSize=Tiny\n", sonuc)

    def test_baska_tema_dokunulmaz(self):
        icerik = kwinrc("org.kde.kwin.aurorae.v2", "__aurorae__svg__Baska")
        self.assertEqual(calistir({"kwinrc": icerik})["kwinrc"], icerik)

    def test_breeze_dokunulmaz(self):
        icerik = kwinrc("org.kde.breeze", "Breeze")
        self.assertEqual(calistir({"kwinrc": icerik})["kwinrc"], icerik)


if __name__ == "__main__":
    unittest.main()
