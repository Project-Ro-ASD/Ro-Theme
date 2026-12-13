import subprocess
import tempfile
import unittest
from pathlib import Path

from tests.helpers import ROOT

SCRIPT = ROOT / "platform/plasma/env/ro-discover-first-login.sh"


def source(home: Path) -> None:
    subprocess.run(["sh", "-c", f'. "{SCRIPT}"'], env={"HOME": str(home), "PATH": "/usr/bin:/bin"}, check=True)


class DiscoverFirstLoginTest(unittest.TestCase):
    def test_ilk_giriste_simdiki_zamani_yazar(self):
        with tempfile.TemporaryDirectory() as tmp:
            source(Path(tmp))
            text = (Path(tmp) / ".local/state/discovernotifierstaterc").read_text()
        self.assertRegex(text, r"^\[Global\]\nLastNotificationTime=\d{4},\d{1,2},\d{1,2},\d{1,2},\d{1,2},\d{1,2},UTC\n$")

    def test_var_olan_dosyaya_dokunmaz(self):
        with tempfile.TemporaryDirectory() as tmp:
            state = Path(tmp) / ".local/state/discovernotifierstaterc"
            state.parent.mkdir(parents=True)
            state.write_text("[Global]\nLastNotificationTime=2026,12,8,18,57,15.348,UTC\n")
            source(Path(tmp))
            self.assertEqual(state.read_text(), "[Global]\nLastNotificationTime=2026,12,8,18,57,15.348,UTC\n")
