"""plasmalogin.service drop-in keeps the Plymouth splash until the greeter is up."""
import configparser
import unittest

from tests.helpers import ROOT  # noqa: F401  (rotheme'i import yoluna ekler)
from rotheme import manifest

DROPIN = ROOT / "platform/systemd/plasmalogin.service.d/ro-plymouth.conf"


class PlymouthDropinTest(unittest.TestCase):
    def setUp(self):
        self.parser = configparser.ConfigParser(interpolation=None, strict=False)
        self.parser.read(DROPIN, encoding="utf-8")

    def test_parses_and_conflicts_with_plymouth_quit(self):
        self.assertEqual(self.parser["Unit"]["Conflicts"], "plymouth-quit.service")

    def test_service_keeps_splash_until_greeter(self):
        service = self.parser["Service"]
        self.assertIn("plymouth deactivate", service["ExecStartPre"])
        self.assertIn("quit --retain-splash", service["ExecStartPost"])
        self.assertIn("$$i", service["ExecStartPost"])
        self.assertNotRegex(service["ExecStartPost"], r"(?<!\$)\$i\b")

    def test_listed_in_manifest(self):
        entries = [e for e in manifest.INSTALL
                   if e.src == "platform/systemd/plasmalogin.service.d/ro-plymouth.conf"]
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0].dest,
                         "{prefix}/lib/systemd/system/plasmalogin.service.d/ro-plymouth.conf")
        self.assertIn("{prefix}/lib/systemd/system/plasmalogin.service.d/ro-plymouth.conf",
                      manifest.SYSTEM_FILES)


if __name__ == "__main__":
    unittest.main()
