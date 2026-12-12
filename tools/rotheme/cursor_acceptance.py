"""CUR-03/04/05 kabul denetimi.

Bu denetim iki katmanı birlikte raporlar: kaynak ağacındaki KDE ayarları ve
kurulu Breeze imleç varlıklarının Xcursor başlıkları.  ``--output`` verilirse
ölçek 1/1.5/2 için sentetik bir SVG örnek panosu üretir.  SVG pano compositor
yakalamasi değildir; sanal KWin'in donanım imlecini yakalayamadığı ortamlarda
ölçek/hotspot karşılaştırması için kanıt sağlar.
"""
from __future__ import annotations

import argparse
import json
import struct
from pathlib import Path

from . import manifest, tokens
from .kconfig import KConfig

CURSOR_NAMES = ("left_ptr", "text", "hand2", "watch")
SCALES = (1.0, 1.5, 2.0)


def _xcursor_images(path: Path) -> list[dict[str, int]]:
    data = path.read_bytes()
    if len(data) < 16 or data[:4] != b"Xcur":
        raise ValueError(f"{path}: Xcursor başlığı yok")
    header_size, version, toc_count = struct.unpack_from("<III", data, 4)
    if version != 0x10000:
        raise ValueError(f"{path}: desteklenmeyen Xcursor sürümü {version:#x}")
    images = []
    for i in range(toc_count):
        offset = header_size + i * 12
        if offset + 12 > len(data):
            raise ValueError(f"{path}: bozuk TOC")
        chunk_type, nominal_size, chunk_offset = struct.unpack_from("<III", data, offset)
        if chunk_type != 0xFFFD0002 or chunk_offset + 36 > len(data):
            continue
        chunk = struct.unpack_from("<IIIIIIIIII", data, chunk_offset)
        _, _, _, _, width, height, xhot, yhot, delay, _ = chunk
        images.append({"size": width, "width": width, "height": height, "hotspot_x": xhot,
                       "hotspot_y": yhot, "delay_ms": delay,
                       "nominal_size": nominal_size})
    if not images:
        raise ValueError(f"{path}: görüntü parçası yok")
    return images


def _cursor_root(theme: str, search: list[Path]) -> Path | None:
    for base in search:
        candidate = base / theme / "cursors"
        if candidate.is_dir():
            return candidate
    return None


def _source_checks(root: Path) -> dict:
    checks: dict[str, object] = {"passed": True, "errors": []}
    errors: list[str] = checks["errors"]  # type: ignore[assignment]
    expected = {"light": "breeze_cursors", "dark": "Breeze_Light"}
    for mode, cursor in expected.items():
        path = root / "platform/plasma/look-and-feel" / manifest.THEMES[mode][1] / "contents/defaults"
        cfg = KConfig.parse(path.read_text(encoding="utf-8"))
        got = cfg.get("[kcminputrc][Mouse]", "cursorTheme")
        size = cfg.get("[kcminputrc][Mouse]", "cursorSize")
        if got != cursor:
            errors.append(f"{path}: cursorTheme={got!r}, beklenen {cursor!r}")
        if size != "24":
            errors.append(f"{path}: cursorSize={size!r}, beklenen '24'")
    cfg = KConfig.parse((root / "platform/plasma/defaults/xdg/klaunchrc").read_text(encoding="utf-8"))
    expected_feedback = {
        "[FeedbackStyle]": {"BusyCursor": "true", "TaskbarButton": "true"},
        "[BusyCursorSettings]": {"Bouncing": "false", "Blinking": "false", "Timeout": "5"},
        "[TaskbarButtonSettings]": {"Timeout": "5"},
    }
    for group, values in expected_feedback.items():
        for key, value in values.items():
            if cfg.get(group, key) != value:
                errors.append(f"klaunchrc {group}/{key}: beklenen {value!r}")
    index = root / "platform/cursor/ro-cursor/index.theme"
    inherited = next((line.split("=", 1)[1].strip() for line in index.read_text().splitlines()
                      if line.startswith("Inherits=")), "")
    if inherited != "breeze_cursors":
        errors.append(f"{index}: Inherits={inherited!r}")
    checks["passed"] = not errors
    return checks


def _asset_checks(search: list[Path], skip_missing: bool) -> dict:
    checks: dict[str, object] = {"passed": True, "themes": {}, "errors": []}
    errors: list[str] = checks["errors"]  # type: ignore[assignment]
    for theme in ("breeze_cursors", "Breeze_Light"):
        root = _cursor_root(theme, search)
        result: dict[str, object] = {"root": str(root) if root else None, "cursors": {}}
        checks["themes"][theme] = result  # type: ignore[index]
        if root is None:
            message = f"{theme}: sistem imleç teması bulunamadı"
            if not skip_missing:
                errors.append(message)
            result["skipped"] = True
            continue
        for name in CURSOR_NAMES:
            path = root / name
            if not path.is_file():
                errors.append(f"{path}: eksik")
                continue
            images = _xcursor_images(path)
            sizes = sorted({item["size"] for item in images})
            if 24 not in sizes:
                errors.append(f"{path}: 24 px görüntü yok ({sizes})")
            if any(item["hotspot_x"] >= item["width"] or item["hotspot_y"] >= item["height"] for item in images):
                errors.append(f"{path}: hotspot görüntü sınırları dışında")
            result["cursors"][name] = {"frames": len(images), "sizes": sizes,
                                        "has_animation": len(images) > len(sizes),
                                        "sample_24": next((item for item in images
                                                           if item["size"] == 24), None)}
    checks["passed"] = not errors
    return checks


def _synthetic_svg(root: Path, output: Path) -> None:
    t = tokens.load(root)
    panels = []
    panel_w, panel_h = 280, 190
    for row, mode in enumerate(("light", "dark")):
        bg = t.colors(mode).bg
        fg = t.colors(mode).text
        for col, scale in enumerate(SCALES):
            x, y = col * panel_w, row * panel_h
            cx, cy = x + 42, y + 55
            size = 24 * scale
            arrow = f"M {cx} {cy} L {cx} {cy + size * .88} L {cx + size * .28} {cy + size * .66} L {cx + size * .52} {cy + size * 1.02} L {cx + size * .72} {cy + size * .90} L {cx + size * .48} {cy + size * .56} L {cx + size * .82} {cy + size * .55} Z"
            panels.append(f'<g><rect x="{x}" y="{y}" width="{panel_w}" height="{panel_h}" fill="{bg}"/> '
                          f'<text x="{x + 16}" y="{y + 26}" fill="{fg}" font-family="sans-serif" font-size="14">Ro{mode.title()} · {scale:g}x · 24px</text>'
                          f'<path d="{arrow}" fill="{fg}" stroke="{bg}" stroke-width="2" stroke-linejoin="round"/>'
                          f'<text x="{x + 16}" y="{y + 170}" fill="{fg}" opacity=".7" font-family="sans-serif" font-size="11">sentetik overlay · KWin yakalaması değil</text></g>')
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{panel_w * 3}" height="{panel_h * 2}" viewBox="0 0 {panel_w * 3} {panel_h * 2}"><title>Ro cursor synthetic acceptance</title>{"".join(panels)}</svg>\n', encoding="utf-8")


def run(root: Path, output: Path | None, skip_missing: bool) -> int:
    source = _source_checks(root)
    import os
    search = [Path(p) for p in os.environ.get("XCURSOR_PATH", "").split(":") if p]
    search += [Path("/usr/share/icons"), Path.home() / ".local/share/icons", Path.home() / ".icons"]
    assets = _asset_checks(search, skip_missing)
    report = {"source": source, "assets": assets, "scales": list(SCALES),
              "real_compositor_capture": "open: virtual KWin ScreenShot2 excludes compositor cursor"}
    if output:
        _synthetic_svg(root, output)
        report["synthetic_svg"] = str(output)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if source["passed"] and assets["passed"] else 1


def main(argv: list[str] | argparse.Namespace | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--output", type=Path, help="sentetik SVG pano yolu")
    parser.add_argument("--skip-missing-system-assets", action="store_true")
    args = argv if isinstance(argv, argparse.Namespace) else parser.parse_args(argv)
    return run(args.root.resolve(), args.output, args.skip_missing_system_assets)


if __name__ == "__main__":
    raise SystemExit(main())
