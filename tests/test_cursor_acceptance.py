import unittest
from pathlib import Path

from rotheme.cursor_acceptance import _source_checks, _xcursor_images
from tests.helpers import ROOT


class CursorAcceptanceTest(unittest.TestCase):
    def test_kaynak_ayarlari(self):
        result = _source_checks(ROOT)
        self.assertTrue(result["passed"], result["errors"])

    def test_xcursor_parser_24px_ve_animasyon(self):
        base = Path("/usr/share/icons/breeze_cursors/cursors")
        if not (base / "left_ptr").is_file():
            self.skipTest("sistem Breeze imleç varlıkları yok")
        pointer = _xcursor_images(base / "left_ptr")
        self.assertIn(24, {item["size"] for item in pointer})
        watch = _xcursor_images(base / "watch")
        self.assertGreater(len(watch), 1)


if __name__ == "__main__":
    unittest.main()
