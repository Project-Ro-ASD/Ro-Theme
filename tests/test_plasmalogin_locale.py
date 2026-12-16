"""plasmalogin locale sync: script behaviour, units, manifest registration."""
import configparser
import os
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests.helpers import ROOT  # noqa: F401  (rotheme'i import yoluna ekler)
from rotheme import manifest

SCRIPT = ROOT / "platform/plasmalogin/ro-plasmalogin-locale"
DROPIN = ROOT / "platform/systemd/plasmalogin.service.d/ro-locale.conf"
PATH_UNIT = ROOT / "platform/systemd/ro-plasmalogin-locale.path"
SERVICE_UNIT = ROOT / "platform/systemd/ro-plasmalogin-locale.service"


class PlasmaloginLocaleScriptTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.locale = self.base / "locale.conf"
        self.home = self.base / "plasmalogin"
        self.config = self.home / ".config/plasma-localerc"

    def tearDown(self):
        self.tmp.cleanup()

    def run_script(self):
        env = dict(os.environ, RO_LOCALE_CONF=str(self.locale),
                   RO_PLASMALOGIN_HOME=str(self.home), RO_SKIP_CHOWN="1")
        return subprocess.run([str(SCRIPT)], env=env, capture_output=True, text=True)

    def parse(self):
        parser = configparser.ConfigParser(interpolation=None, strict=False)
        parser.read(self.config, encoding="utf-8")
        return parser

    def test_creates_file_with_lang_and_language(self):
        self.locale.write_text('# system locale\nLANG="tr_TR.UTF-8"\n', encoding="utf-8")
        result = self.run_script()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(self.config.is_file())
        self.assertEqual(stat.S_IMODE(self.config.stat().st_mode), 0o644)
        parser = self.parse()
        self.assertEqual(parser["Formats"]["LANG"], "tr_TR.UTF-8")
        self.assertEqual(parser["Translations"]["LANGUAGE"], "tr")

    def test_updates_existing_file_and_keeps_unrelated_key(self):
        self.config.parent.mkdir(parents=True)
        self.config.write_text(
            "[Formats]\nLANG=en_US.UTF-8\nLC_TIME=tr_TR.UTF-8\n\n"
            "[Translations]\nLANGUAGE=en\n\n[Other]\nKeep=yes\n",
            encoding="utf-8",
        )
        self.locale.write_text("LANG=tr_TR.UTF-8\n", encoding="utf-8")
        result = self.run_script()
        self.assertEqual(result.returncode, 0, result.stderr)
        parser = self.parse()
        self.assertEqual(parser["Formats"]["LANG"], "tr_TR.UTF-8")
        self.assertEqual(parser["Formats"]["LC_TIME"], "tr_TR.UTF-8")
        self.assertEqual(parser["Translations"]["LANGUAGE"], "tr")
        self.assertEqual(parser["Other"]["Keep"], "yes")

        first = self.config.read_text(encoding="utf-8")
        self.assertEqual(self.run_script().returncode, 0)
        self.assertEqual(self.config.read_text(encoding="utf-8"), first)

    def test_missing_locale_conf_makes_no_change(self):
        result = self.run_script()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(self.config.exists())

    def test_script_is_executable_and_registered(self):
        self.assertEqual(stat.S_IMODE(SCRIPT.stat().st_mode), 0o755)
        entries = {e.src: e for e in manifest.INSTALL}
        self.assertEqual(entries["platform/plasmalogin/ro-plasmalogin-locale"].dest,
                         "{libexecdir}/ro-theme/ro-plasmalogin-locale")
        self.assertEqual(entries["platform/plasmalogin/ro-plasmalogin-locale"].mode, 0o755)
        for src in ("platform/systemd/plasmalogin.service.d/ro-locale.conf",
                    "platform/systemd/ro-plasmalogin-locale.path",
                    "platform/systemd/ro-plasmalogin-locale.service",
                    "platform/systemd/paths.target.wants/ro-plasmalogin-locale.path"):
            self.assertIn(src, entries)
            self.assertIn(entries[src].dest, manifest.SYSTEM_FILES)


class PlasmaloginLocaleUnitsTest(unittest.TestCase):
    def parse(self, path):
        parser = configparser.ConfigParser(interpolation=None, strict=False)
        parser.read(path, encoding="utf-8")
        return parser

    def test_dropin_runs_script_before_greeter(self):
        parser = self.parse(DROPIN)
        self.assertEqual(parser["Service"]["ExecStartPre"],
                         "-/usr/libexec/ro-theme/ro-plasmalogin-locale")

    def test_path_unit_watches_locale_conf(self):
        parser = self.parse(PATH_UNIT)
        self.assertEqual(parser["Path"]["PathChanged"], "/etc/locale.conf")
        self.assertEqual(parser["Install"]["WantedBy"], "paths.target")

    def test_service_unit_runs_script(self):
        parser = self.parse(SERVICE_UNIT)
        self.assertEqual(parser["Service"]["Type"], "oneshot")
        self.assertEqual(parser["Service"]["ExecStart"],
                         "/usr/libexec/ro-theme/ro-plasmalogin-locale")


if __name__ == "__main__":
    unittest.main()
