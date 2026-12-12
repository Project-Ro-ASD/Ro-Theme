import unittest

from tests.helpers import ROOT
from rotheme import generate, manifest, tokens


class KwinMotionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ctx = generate.Context(tokens.load(ROOT), ROOT)
        cls.t = cls.ctx.tokens
        cls.files = generate.collect(cls.ctx, ("kwin",))
        cls.path = (f"{manifest.KWIN_EFFECTS_DIR}/{manifest.KWIN_MOTION_EFFECT}"
                    "/contents/code/main.js")

    def test_main_js_token_degerlerinden_uretilir(self):
        text = self.files[self.path].decode()
        motion = self.t.motion
        self.assertIn(f"var OPEN_MS = {tokens.num(motion.windowOpenMs)};", text)
        self.assertIn(f"var CLOSE_MS = {tokens.num(motion.windowCloseMs)};", text)
        self.assertIn(f"var SCALE_FROM = {tokens.num(motion.scaleFrom)};", text)
        self.assertIn(f"var SLIDE_PX = {tokens.num(motion.slidePx)};", text)
        self.assertIn(f"var CURVE = QEasingCurve.{motion.curve};", text)

    def test_main_js_kwin_api_ve_pencere_filtresi(self):
        text = self.files[self.path].decode()
        for token in ("effects.windowAdded", "effects.windowClosed", "animationTime(",
                      "Effect.WindowAddedGrabRole", "Effect.WindowClosedGrabRole",
                      "normalWindow", "dialog", "popupWindow", "fullScreen", "lockScreen"):
            self.assertIn(token, text)

    def test_depodaki_main_js_uretilebilir(self):
        self.assertEqual(self.files[self.path], (ROOT / self.path).read_bytes())


if __name__ == "__main__":
    unittest.main()
