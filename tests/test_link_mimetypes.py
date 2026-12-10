#!/usr/bin/env python3
"""link-mimetypes.py eşleme ve bağ oluşturma testleri."""
from __future__ import annotations

import importlib.util
import io
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

source = Path(__file__).resolve().parents[1] / "tools/dev/link-mimetypes.py"
spec = importlib.util.spec_from_file_location("link_mimetypes", source)
link = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = link
spec.loader.exec_module(link)

SIZES = ("16", "22", "24", "32", "48", "64", "96", "128")


class LinkMimetypesTest(unittest.TestCase):
    def setUp(self):
        self._work = tempfile.TemporaryDirectory()
        self.addCleanup(self._work.cleanup)
        root = Path(self._work.name)
        self.theme = root / "theme"
        self.mime_dir = root / "mime"
        self.mime_dir.mkdir()
        for size in SIZES:
            (self.theme / "mimetypes" / size).mkdir(parents=True)
        for target in link.CATEGORY_TARGETS:
            for size in ("16", "48"):
                (self.theme / "mimetypes" / size / f"{target}.svg").write_text("<svg/>")

    def write_mime(self, *entries):
        """(mime türü, generic-icon ya da None) çiftlerinden test XML'i yazar."""
        body = []
        for name, generic in entries:
            icon = f'\n    <generic-icon name="{generic}"/>' if generic else ""
            body.append(f'  <mime-type type="{name}">{icon}\n  </mime-type>')
        (self.mime_dir / "test.xml").write_text(
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<mime-info xmlns="{link.MIME_NS}">\n' + "\n".join(body) + "\n</mime-info>\n")

    def run_links(self, dry_run=False):
        return link.run_links(self.theme, self.mime_dir, dry_run)

    def path(self, size, name):
        return self.theme / "mimetypes" / size / f"{name}.svg"

    def test_rule1_category_target_skipped(self):
        self.write_mime(("text/plain", None))
        summary = self.run_links()
        self.assertEqual(summary.linked, 0)
        self.assertEqual(summary.skipped_existing, 1)
        self.assertFalse(self.path("22", "text-plain").exists())

    def test_rule1_existing_in_48_skipped(self):
        (self.theme / "mimetypes/48/application-x-existing.svg").write_text("<svg>keep</svg>")
        self.write_mime(("application/x-existing", None))
        summary = self.run_links()
        self.assertEqual(summary.linked, 0)
        self.assertEqual(summary.skipped_existing, 1)
        self.assertEqual(
            (self.theme / "mimetypes/48/application-x-existing.svg").read_text(),
            "<svg>keep</svg>")
        self.assertFalse(self.path("16", "application-x-existing").exists())

    def test_rule2_keyword_rules(self):
        cases = {
            "application/x-pdf": "application-pdf",
            "application/x-pkcs12": "application-pkix-cert",
            "application/x-sqlite3": "application-vnd.sqlite3",
            "application/x-calendar": "text-calendar",
            "text/x-vcard": "text-vcard",
            "application/x-epub+zip": "application-epub+zip",
            "image/x-eps": "image-svg+xml",
        }
        for name, expected in cases.items():
            with self.subTest(name=name):
                self.assertEqual(link.map_mime(name, name.split("/")[0], None), expected)

    def test_new_keyword_rules(self):
        cases = {
            # Executable rule.
            "application/x-sharedlib": "application-x-executable",
            "application/x-ms-dos-executable": "application-x-executable",
            "application/x-object": "application-x-executable",
            # CD image rule.
            "application/x-apple-diskimage": "application-x-cd-image",
            # Spreadsheet rule.
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet":
                "x-office-spreadsheet",
            "text/csv": "x-office-spreadsheet",
            # Presentation rule.
            "application/vnd.openxmlformats-officedocument.presentationml.presentation":
                "x-office-presentation",
            # Document rule.
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
                "x-office-document",
            # Source code rule.
            "text/x-python": "text-x-script",
        }
        for name, expected in cases.items():
            with self.subTest(name=name):
                self.assertEqual(link.map_mime(name, name.split("/")[0], None), expected)

    def test_new_keyword_rule_order(self):
        cases = {
            "application/x-pdf": "application-pdf",
            "text/x-tex": "x-office-document",
        }
        for name, expected in cases.items():
            with self.subTest(name=name):
                self.assertEqual(link.map_mime(name, name.split("/")[0], None), expected)

    def test_rule3_generic_icon_rules(self):
        cases = {
            "x-office-document": "x-office-document",
            "x-office-spreadsheet": "x-office-spreadsheet",
            "x-office-presentation": "x-office-presentation",
            "package-x-generic": "package-x-generic",
            "text-x-script": "text-x-script",
            "text-html": "text-html",
            "font-x-generic": "font-x-generic",
            "application-x-executable": "application-x-executable",
            "application-x-generic": "application-x-generic",
            "media-optical": "application-x-cd-image",
            "text-x-generic": "text-plain",
            "image-x-generic": "image-png",
            "audio-x-generic": "audio-mpeg",
            "video-x-generic": "video-mp4",
        }
        for generic, expected in cases.items():
            with self.subTest(generic=generic):
                self.assertEqual(
                    link.map_mime("application/x-test", "application", generic), expected)

    def test_rule4_major_type_fallback(self):
        cases = {
            "text/x-test": "text-plain",
            "image/x-test": "image-png",
            "audio/x-test": "audio-mpeg",
            "video/x-test": "video-mp4",
            "font/x-test": "font-x-generic",
            "message/x-test": "message-rfc822",
            "application/x-test": "application-x-generic",
            "model/x-test": "application-x-generic",
        }
        for name, expected in cases.items():
            with self.subTest(name=name):
                self.assertEqual(link.map_mime(name, name.split("/")[0], None), expected)

    def test_rule5_skip_major_types(self):
        for name in ("inode/x-test", "x-content/x-test", "multipart/x-test",
                     "x-content/ebook-reader"):
            with self.subTest(name=name):
                self.assertIsNone(link.map_mime(name, name.split("/")[0], None))

    def test_keyword_beats_generic_icon(self):
        self.assertEqual(
            link.map_mime("application/x-pdf", "application", "x-office-document"),
            "application-pdf")

    def test_generic_icon_beats_major_fallback(self):
        self.assertEqual(
            link.map_mime("text/x-test", "text", "x-office-presentation"),
            "x-office-presentation")

    def test_links_use_correct_relative_targets_in_all_sizes(self):
        self.write_mime(("application/x-pdf", None))
        summary = self.run_links()
        self.assertEqual(summary.linked, 1)
        self.assertEqual(summary.per_target["application-pdf"], 1)
        expected = {
            "16": "application-pdf.svg",
            "48": "application-pdf.svg",
            "22": "../16/application-x-pdf.svg",
            "24": "../16/application-x-pdf.svg",
            "32": "../48/application-x-pdf.svg",
            "64": "../48/application-x-pdf.svg",
            "96": "../48/application-x-pdf.svg",
            "128": "../48/application-x-pdf.svg",
        }
        for size, target in expected.items():
            with self.subTest(size=size):
                path = self.path(size, "application-x-pdf")
                self.assertTrue(path.is_symlink(), path)
                self.assertEqual(path.readlink().as_posix(), target)
                self.assertTrue(path.exists(), path)

    def test_never_overwrites_existing_icon(self):
        existing = self.path("16", "application-x-pdf")
        existing.write_text("<svg>drawing</svg>")
        self.write_mime(("application/x-pdf", None))
        summary = self.run_links()
        self.assertEqual(summary.linked, 0)
        self.assertEqual(summary.skipped_existing, 1)
        self.assertFalse(existing.is_symlink())
        self.assertEqual(existing.read_text(), "<svg>drawing</svg>")
        self.assertFalse(self.path("48", "application-x-pdf").exists())

    def test_idempotent_second_run_links_nothing(self):
        self.write_mime(("application/x-pdf", None), ("application/x-other", None))
        first = self.run_links()
        self.assertEqual(first.linked, 2)
        before = {path: path.readlink().as_posix()
                  for path in sorted((self.theme / "mimetypes").rglob("*.svg"))
                  if path.is_symlink()}
        second = self.run_links()
        self.assertEqual(second.linked, 0)
        self.assertEqual(second.skipped_existing, 2)
        after = {path: path.readlink().as_posix()
                 for path in sorted((self.theme / "mimetypes").rglob("*.svg"))
                 if path.is_symlink()}
        self.assertEqual(before, after)

    def test_missing_target_skipped(self):
        for size in ("16", "48"):
            self.path(size, "application-pkix-cert").unlink()
        self.write_mime(("application/x-pkcs12", None))
        summary = self.run_links()
        self.assertEqual(summary.linked, 0)
        self.assertEqual(summary.missing_target, 1)
        self.assertEqual(summary.missing_targets, {"application-pkix-cert"})
        for size in SIZES:
            self.assertFalse(self.path(size, "application-x-pkcs12").exists())

    def test_forbidden_generic_names_never_written(self):
        self.write_mime(
            ("audio/x-generic", None),
            ("video/x-generic", None),
            ("image/x-generic", None),
            ("text/x-generic", None),
        )
        summary = self.run_links()
        self.assertEqual(summary.linked, 0)
        self.assertEqual(summary.skipped_existing, 4)
        for name in link.FORBIDDEN:
            for size in SIZES:
                with self.subTest(name=name, size=size):
                    self.assertFalse(self.path(size, name).exists())
                    self.assertFalse(self.path(size, name).is_symlink())

    def test_dry_run_creates_nothing(self):
        self.write_mime(("application/x-pdf", None))
        summary = self.run_links(dry_run=True)
        self.assertEqual(summary.linked, 1)
        for size in SIZES:
            self.assertFalse(self.path(size, "application-x-pdf").exists())

    def test_main_prints_summary_and_does_not_touch_default_theme(self):
        self.write_mime(("application/x-pdf", None))
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            result = link.main(["--theme", str(self.theme),
                                "--mime-dir", str(self.mime_dir)])
        self.assertEqual(result, 0)
        self.assertIn("linked 1", out.getvalue())
        self.assertIn("skipped existing 0", out.getvalue())
        self.assertIn("application-pdf: 1", out.getvalue())


if __name__ == "__main__":
    unittest.main()
