#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Plymouth throbber karelerinden (throbber-0001..0086.png) açılış ekranı
sprite sayfasını (logo-sheet.png, 10 sütun × 9 satır, 192×192 hücre) üretir.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

from PIL import Image

FRAME_COUNT = 86
CELL_SIZE = 192
COLUMNS = 10
ROWS = (FRAME_COUNT + COLUMNS - 1) // COLUMNS


def build_sheet(src_dir: Path) -> Image.Image:
    sheet = Image.new("RGBA", (COLUMNS * CELL_SIZE, ROWS * CELL_SIZE), (0, 0, 0, 0))
    for index in range(1, FRAME_COUNT + 1):
        frame_path = src_dir / f"throbber-{index:04d}.png"
        if not frame_path.is_file():
            raise FileNotFoundError(f"kare bulunamadı: {frame_path}")
        with Image.open(frame_path) as img:
            frame = img.convert("RGBA")
        if frame.size != (CELL_SIZE, CELL_SIZE):
            raise ValueError(f"{frame_path}: beklenen boyut {CELL_SIZE}x{CELL_SIZE}, bulunan {frame.size[0]}x{frame.size[1]}")
        col = (index - 1) % COLUMNS
        row = (index - 1) // COLUMNS
        sheet.paste(frame, (col * CELL_SIZE, row * CELL_SIZE))
    return sheet


def main(argv: list[str] | None = None) -> int:
    root = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--src", type=Path, default=root / "platform/plymouth/ro-theme",
                        help="throbber-*.png karelerinin bulunduğu dizin")
    parser.add_argument("--out", type=Path, action="append",
                        help="çıktı logo-sheet.png yolu (birden fazla verilebilir)")
    args = parser.parse_args(argv)

    outputs = args.out or [
        root / "platform/plasma/look-and-feel/org.ro.dark/contents/splash/logo-sheet.png",
        root / "platform/plasma/look-and-feel/org.ro.light/contents/splash/logo-sheet.png",
    ]
    sheet = build_sheet(args.src)
    for out_path in outputs:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(out_path, "PNG", optimize=True)
        print(f"yazıldı: {out_path} ({sheet.width}x{sheet.height})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
