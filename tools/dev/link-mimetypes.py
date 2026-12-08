#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Sistem MIME veritabanındaki türleri Ro simge temasının kategori ikonlarına bağlar.

Kullanım: tools/dev/link-mimetypes.py [--theme DIR] [--mime-dir DIR] [--dry-run]
Varsayılan tema depo köküne göre platform/icons/ro-icons, varsayılan MIME klasörü
/usr/share/mime/packages. Gerçek çizimler yalnız mimetypes/16 ve mimetypes/48 içinde;
22/24 ../16/<ad>.svg, 32/64/96/128 ../48/<ad>.svg bağlarını alır. Var olan hiçbir
dosya ya da bağ ezilmez; hedefi 16 ve 48 içinde bulunmayan adlar atlanır.
"""
from __future__ import annotations

import argparse
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

MIME_NS = "http://www.freedesktop.org/standards/shared-mime-info"

CATEGORY_TARGETS = frozenset({
    "application-x-generic", "application-x-executable", "application-pdf",
    "x-office-document", "x-office-spreadsheet", "x-office-presentation",
    "font-x-generic", "application-pkix-cert", "application-vnd.sqlite3",
    "message-rfc822", "text-calendar", "text-vcard", "image-svg+xml",
    "application-epub+zip", "package-x-generic", "text-x-script", "text-html",
    "text-plain", "image-png", "audio-mpeg", "video-mp4", "application-x-cd-image",
})

# Depo doğrulayıcısı bu adları yasaklıyor (VAL-AST-02).
FORBIDDEN = frozenset({
    "audio-x-generic", "video-x-generic", "image-x-generic", "text-x-generic",
})

SKIP_MAJOR_TYPES = frozenset({"inode", "x-content", "multipart"})

# Sıra önemli: ilk eşleşen kural kazanır.
KEYWORD_RULES = (
    ("application-pdf", ("pdf",)),
    ("application-pkix-cert", ("pkcs", "x509", "pkix", "pgp", "gpg", "x-pem",
                               "certificate", "-key")),
    ("application-vnd.sqlite3", ("sqlite", "database", "ms-access", "dbase", "x-dbf")),
    ("text-calendar", ("calendar", "x-vcalendar")),
    ("text-vcard", ("vcard", "x-vcard", "contact")),
    ("application-epub+zip", ("epub", "mobi", "fictionbook", "ebook", "x-cbz",
                              "x-cbr", "comicbook")),
    ("image-svg+xml", ("svg", "illustrator", "x-eps", "x-xfig",
                       "vnd.oasis.opendocument.graphics")),
    ("application-x-executable", ("x-executable", "x-sharedlib", "x-sharedlib-",
                                  "x-ms-dos-executable", "x-msdownload", "x-msi",
                                  "x-ms-shortcut", "x-object", "x-elf",
                                  "x-mach-binary", "x-pie-executable", "x-core",
                                  "vnd.microsoft.portable-executable")),
    ("application-x-cd-image", ("diskimage", "x-raw-disk-image", "x-iso",
                                "x-cd-image", "x-qemu-disk", "x-vhd", "x-vmdk",
                                "x-virtualbox-")),
    ("x-office-spreadsheet", ("spreadsheet", "sheet", "excel", "csv", "x-gnumeric",
                              "calc", "x-kspread", "tab-separated-values")),
    ("x-office-presentation", ("presentation", "powerpoint", "impress",
                               "x-kpresenter", "slide")),
    ("x-office-document", ("wordprocessing", "msword", "ms-word", "opendocument.text",
                           "x-abiword", "rtf", "x-kword", "x-tex", "x-texinfo",
                           "vnd.ms-works", "x-mswrite", "x-t602", "wordperfect")),
)

# Kaynak kodu türleri: kural 6, yalnız text/application ana türlerinde geçerli.
SOURCE_CODE_EXACT = frozenset({
    "x-python", "x-python3", "x-c", "x-csrc", "x-chdr", "x-c++", "x-c++src",
    "x-c++hdr", "x-java", "x-csharp", "x-go", "x-rust", "x-ruby", "x-perl",
    "x-php", "x-lua", "x-tcl", "x-kotlin", "x-scala", "x-swift", "x-dart",
    "x-haskell", "x-ocaml", "x-pascal", "x-fortran", "x-vala", "x-makefile",
    "x-cmake", "x-meson", "x-sh", "x-shellscript", "x-zsh", "x-fish", "x-csh",
    "x-patch", "x-diff", "x-sql", "x-yaml", "yaml", "toml", "x-ini",
    "x-desktop", "javascript", "typescript", "json", "css", "x-scss", "x-sass",
    "x-less", "xml-dtd", "x-qml", "x-gettext-translation",
    "x-gettext-translation-template", "x-po", "x-pot", "x-tex", "x-bibtex",
})
SOURCE_CODE_SUBSTRINGS = ("javascript", "typescript", "json", "yaml", "toml", "css")


def _is_source_code(subtype: str) -> bool:
    if subtype in SOURCE_CODE_EXACT:
        return True
    return any(keyword in subtype for keyword in SOURCE_CODE_SUBSTRINGS)


GENERIC_SELF = frozenset({
    "x-office-document", "x-office-spreadsheet", "x-office-presentation",
    "package-x-generic", "text-x-script", "text-html", "font-x-generic",
    "application-x-executable", "application-x-generic",
})

GENERIC_ALIASES = {
    "media-optical": "application-x-cd-image",
    "text-x-generic": "text-plain",
    "image-x-generic": "image-png",
    "audio-x-generic": "audio-mpeg",
    "video-x-generic": "video-mp4",
}

MAJOR_FALLBACK = {
    "text": "text-plain",
    "image": "image-png",
    "audio": "audio-mpeg",
    "video": "video-mp4",
    "font": "font-x-generic",
    "message": "message-rfc822",
    "application": "application-x-generic",
    "model": "application-x-generic",
}

SIZES = ("16", "22", "24", "32", "48", "64", "96", "128")
LINK_TARGETS = {
    "16": "{target}.svg",
    "48": "{target}.svg",
    "22": "../16/{icon}",
    "24": "../16/{icon}",
    "32": "../48/{icon}",
    "64": "../48/{icon}",
    "96": "../48/{icon}",
    "128": "../48/{icon}",
}


def mime_to_stem(name: str) -> str:
    """MIME türünü ikon dosyası adına çevirir (text/plain -> text-plain)."""
    return name.replace("/", "-")


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def map_mime(name: str, major: str | None = None,
             generic_icon: str | None = None) -> str | None:
    """Saf eşleme: (MIME adı, ana tür, generic-icon) -> hedef kategori ya da None.

    Kural 1'in dosya sistemi kısmı (48 içinde zaten var olan ad) çağıranda denetlenir;
    kategori hedefi olan adlar burada atlanır.
    """
    if not name or "/" not in name:
        return None
    major = major or name.split("/", 1)[0]
    subtype = name.split("/", 1)[1].lower()
    if major in SKIP_MAJOR_TYPES:
        return None
    if mime_to_stem(name) in CATEGORY_TARGETS:
        return None
    for target, keywords in KEYWORD_RULES:
        if any(keyword in subtype for keyword in keywords):
            return target
    if major in ("text", "application") and _is_source_code(subtype):
        return "text-x-script"
    if generic_icon:
        if generic_icon in GENERIC_SELF:
            return generic_icon
        alias = GENERIC_ALIASES.get(generic_icon)
        if alias:
            return alias
    return MAJOR_FALLBACK.get(major)


def load_mime_types(mime_dir: Path) -> dict[str, str | None]:
    """MIME türü -> generic-icon adı (yoksa None) sözlüğü döndürür."""
    types: dict[str, str | None] = {}
    for path in sorted(mime_dir.glob("*.xml")):
        root = ET.parse(path).getroot()
        for node in root.iter():
            if _local(node.tag) != "mime-type":
                continue
            name = node.get("type")
            if not name:
                continue
            generic = None
            for child in node:
                if _local(child.tag) == "generic-icon" and child.get("name"):
                    generic = child.get("name")
                    break
            types.setdefault(name, generic)
    return types


def _present(path: Path) -> bool:
    """Kırık bağlar da var sayılır; hiçbir girdi ezilmez."""
    return path.exists() or path.is_symlink()


@dataclass
class Summary:
    linked: int = 0
    skipped_existing: int = 0
    skipped_major: int = 0
    missing_target: int = 0
    per_target: Counter = field(default_factory=Counter)
    missing_targets: set = field(default_factory=set)

    def print(self, dry_run: bool = False) -> None:
        prefix = "dry-run: " if dry_run else ""
        print(f"{prefix}linked {self.linked}, skipped existing {self.skipped_existing}, "
              f"skipped by major type {self.skipped_major}, "
              f"missing target {self.missing_target}")
        for target in sorted(self.per_target):
            print(f"  {target}: {self.per_target[target]}")


def run_links(theme: Path, mime_dir: Path, dry_run: bool = False) -> Summary:
    """MIME veritabanını okur ve eksik bağları oluşturur (dry_run'da yalnız sayar)."""
    mimetypes = theme / "mimetypes"
    for size in SIZES:
        if not (mimetypes / size).is_dir():
            raise SystemExit(f"{mimetypes / size}: dizin yok")
    links16 = mimetypes / "16"
    links48 = mimetypes / "48"

    summary = Summary()
    for name, generic_icon in sorted(load_mime_types(mime_dir).items()):
        major = name.split("/", 1)[0]
        stem = mime_to_stem(name)
        icon = f"{stem}.svg"

        if stem in FORBIDDEN:
            summary.skipped_existing += 1
            continue
        if stem in CATEGORY_TARGETS or any(
                _present(mimetypes / size / icon) for size in SIZES):
            summary.skipped_existing += 1
            continue

        target = map_mime(name, major, generic_icon)
        if target is None:
            if major in SKIP_MAJOR_TYPES:
                summary.skipped_major += 1
            else:
                summary.skipped_existing += 1
            continue
        if not ((links16 / f"{target}.svg").exists()
                and (links48 / f"{target}.svg").exists()):
            summary.missing_target += 1
            summary.missing_targets.add(target)
            continue

        for size in SIZES:
            link = LINK_TARGETS[size].format(target=target, icon=icon)
            path = mimetypes / size / icon
            if _present(path):
                continue
            if not dry_run:
                path.symlink_to(link)
        summary.linked += 1
        summary.per_target[target] += 1
    return summary


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    root = Path(__file__).resolve().parents[2]
    parser.add_argument("--theme", type=Path,
                        default=root / "platform/icons/ro-icons",
                        help="Ro ikon teması kökü (varsayılan: %(default)s)")
    parser.add_argument("--mime-dir", type=Path, default=Path("/usr/share/mime/packages"),
                        help="shared-mime-info XML klasörü (varsayılan: %(default)s)")
    parser.add_argument("--dry-run", action="store_true", help="hiçbir bağ oluşturma")
    args = parser.parse_args(argv)

    if not args.mime_dir.is_dir():
        parser.error(f"{args.mime_dir}: MIME klasörü yok")
    summary = run_links(args.theme, args.mime_dir, args.dry_run)
    summary.print(args.dry_run)
    for target in sorted(summary.missing_targets):
        print(f"hedef ikon yok, atlandı: {target}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
