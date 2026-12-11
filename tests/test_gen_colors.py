import unittest

from tests.helpers import ROOT
from rotheme import generate, manifest, tokens
from rotheme.kconfig import KConfig
from rotheme.tokens import rgb


class ColorsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ctx = generate.Context(tokens.load(ROOT), ROOT)
        cls.t = cls.ctx.tokens
        cls.files = generate.collect(cls.ctx, ("colors",))

    def cfg(self, theme):
        name = manifest.THEMES[theme][0]
        return KConfig.parse(self.files[f"platform/plasma/color-schemes/{name}.colors"].decode())

    def test_iki_dosya_uretilir(self):
        self.assertEqual(len(self.files), 2)
        for theme in ("light", "dark"):
            name = manifest.THEMES[theme][0]
            self.assertIn(f"platform/plasma/color-schemes/{name}.colors", self.files)

    def test_koyu_sema_gorunum_ve_secim(self):
        cfg = self.cfg("dark")
        self.assertEqual(cfg.get("[Colors:View]", "BackgroundNormal"), rgb(self.t.dark.surface))
        self.assertEqual(cfg.get("[Colors:Selection]", "BackgroundNormal"), rgb(self.t.dark.accent))

    def test_acik_semada_tamamlayici_grup_karanlik_tokenlardan(self):
        cfg = self.cfg("light")
        self.assertEqual(cfg.get("[Colors:Complementary]", "BackgroundNormal"), rgb(self.t.dark.surface))
        self.assertEqual(cfg.get("[Colors:Complementary]", "BackgroundAlternate"), rgb(self.t.dark.surfaceAlt))
        self.assertEqual(cfg.get("[Colors:Complementary]", "ForegroundNormal"), rgb(self.t.dark.text))

    def test_masaustu_temasi_renk_dosyasi_uretilmez(self):
        # RGA-01 C: Plasma temaları kendi colors dosyasını taşımaz
        for theme in ("light", "dark"):
            name = manifest.THEMES[theme][0]
            self.assertNotIn(f"platform/plasma/desktoptheme/{name}/colors", self.files)
        self.assertFalse([rel for rel in self.files if "/desktoptheme/" in rel])


class KonsoleTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ctx = generate.Context(tokens.load(ROOT), ROOT)
        cls.t = cls.ctx.tokens
        cls.files = generate.collect(cls.ctx, ("konsole",))

    def sections(self, theme):
        text = self.files[f"platform/konsole/{theme}.colorscheme"].decode()
        values, section = {}, None
        for line in text.splitlines():
            if line.startswith("["):
                section = line.strip("[]")
            elif line.startswith("Color=") and section:
                values[section] = line[6:]
        return values

    def test_koyu_zemin_terminal_tokenindan(self):
        values = self.sections("RoDark")
        self.assertEqual(values["Background"], rgb(self.t.dark.terminalBg))
        self.assertEqual(values["BackgroundIntense"], rgb(self.t.dark.terminalBg))
        self.assertEqual(rgb(self.t.dark.terminalBg), "21,22,24")

    def test_acik_zemin_degismez(self):
        values = self.sections("RoLight")
        self.assertEqual(values["Background"], rgb(self.t.light.surface))
        self.assertEqual(values["BackgroundIntense"], rgb(self.t.light.surface))


if __name__ == "__main__":
    unittest.main()
