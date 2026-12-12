import struct
import tempfile
import unittest
from pathlib import Path

from tests import fakes
from rotheme.cursor_acceptance import CURSOR_NAMES, _asset_checks, _source_checks, _xcursor_images
from tests.helpers import ROOT


def xcursor(*sizes: int) -> bytes:
    """Verilen nominal boyutlarda görüntü parçaları taşıyan asgari Xcursor dosyası."""
    offset = 16 + 12 * len(sizes)
    toc, chunks = b"", b""
    for size in sizes:
        chunk = struct.pack("<IIIIIIIIII", 36, 0xFFFD0002, size, 1, size, size, 0, 0, 0, 0)
        toc += struct.pack("<III", 0xFFFD0002, size, offset + len(chunks))
        chunks += chunk
    return b"Xcur" + struct.pack("<III", 16, 0x10000, len(sizes)) + toc + chunks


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

    def test_missing_24px_reports_error_without_crash(self):
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            for theme in ("breeze_cursors", "Breeze_Light"):
                for name in CURSOR_NAMES:
                    fakes.write(base / theme / "cursors" / name, xcursor(32))
            result = _asset_checks([base], skip_missing=False)
            self.assertFalse(result["passed"])
            self.assertTrue(any("24 px görüntü yok" in e for e in result["errors"]))
            for theme in ("breeze_cursors", "Breeze_Light"):
                for name in CURSOR_NAMES:
                    self.assertIsNone(result["themes"][theme]["cursors"][name]["sample_24"])


if __name__ == "__main__":
    unittest.main()
