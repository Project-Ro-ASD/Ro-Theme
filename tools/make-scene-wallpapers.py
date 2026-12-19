#!/usr/bin/env python3
"""Ro sahne duvar kâğıdı paketlerini gri tonlu maskelerden üretir."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
MASK_DIR = ROOT / "assets/wallpapers/_scene-masks"
OUT_DIR = ROOT / "assets/wallpapers"
WIDTH, HEIGHT = 3840, 2160
GRAIN_SEED, GRAIN_SIGMA = 2160, 0.9
JPEG_QUALITY = 95

ACCENT = {
    "dark": "#7DA2E8",
    "light": "#3059A6",
}

SCENES = (
    ("RoDaglar", "Mountains", "Dağlar", "daglar.png"),
    ("RoAurora", "Aurora", "Aurora", "aurora.png"),
    ("RoBulutDenizi1", "Sea of Clouds 1", "Bulut Denizi 1", "bulut-denizi-1.png"),
    ("RoBulutDenizi2", "Sea of Clouds 2", "Bulut Denizi 2", "bulut-denizi-2.png"),
    ("RoKagitYaylar", "Paper Arches", "Kâğıt Yaylar", "kagit-yaylar.png"),
    ("RoKumul1", "Dunes 1", "Kumul 1", "kumul-1.png"),
    ("RoKumul2", "Dunes 2", "Kumul 2", "kumul-2.png"),
    ("RoHalkalar", "Rings", "Halkalar", "halkalar.png"),
    ("RoKuzeyIsigi1", "Northern Lights 1", "Kuzey Işığı 1", "kuzey-isigi-1.png"),
    ("RoKuzeyIsigi2", "Northern Lights 2", "Kuzey Işığı 2", "kuzey-isigi-2.png"),
    ("RoAyDeniz1", "Moon and Sea 1", "Ay ve Deniz 1", "ay-deniz-1.png"),
    ("RoAyDeniz2", "Moon and Sea 2", "Ay ve Deniz 2", "ay-deniz-2.png"),
    ("RoBuzSirtlari1", "Ice Ridges 1", "Buz Sırtları 1", "buz-sirtlari-1.png"),
    ("RoBuzSirtlari2", "Ice Ridges 2", "Buz Sırtları 2", "buz-sirtlari-2.png"),
    ("RoIsikSeritleri1", "Light Ribbons 1", "Işık Şeritleri 1", "isik-seritleri-1.png"),
    ("RoIsikSeritleri2", "Light Ribbons 2", "Işık Şeritleri 2", "isik-seritleri-2.png"),
    ("RoMaviSaat1", "Blue Hour 1", "Mavi Saat 1", "mavi-saat-1.png"),
    ("RoMaviSaat2", "Blue Hour 2", "Mavi Saat 2", "mavi-saat-2.png"),
    ("RoSisliUfuk1", "Misty Horizon 1", "Sisli Ufuk 1", "sisli-ufuk-1.png"),
    ("RoSisliUfuk2", "Misty Horizon 2", "Sisli Ufuk 2", "sisli-ufuk-2.png"),
    ("RoDuz", "Plain", "Düz", None),
)

def accent_hsl(hex_colour: str) -> tuple[float, float]:
    raw = hex_colour.lstrip("#")
    r, g, b = (int(raw[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    mx, mn = max(r, g, b), min(r, g, b)
    l = (mx + mn) * 0.5
    d = mx - mn
    if d < 1e-6:
        return 0.0, 0.0
    s = d / (mx + mn) if l < 0.5 else d / (2.0 - mx - mn)
    if mx == r:
        h = (g - b) / d + (6.0 if g < b else 0.0)
    elif mx == g:
        h = (b - r) / d + 2.0
    else:
        h = (r - g) / d + 4.0
    return h / 6.0, s


def _hue2rgb(p: np.ndarray, q: np.ndarray, t: np.ndarray) -> np.ndarray:
    t = np.mod(t, 1.0)
    out = np.empty_like(t)
    m1 = t < 1.0 / 6.0
    m2 = (t >= 1.0 / 6.0) & (t < 0.5)
    m3 = (t >= 0.5) & (t < 2.0 / 3.0)
    out[m1] = p[m1] + (q[m1] - p[m1]) * 6.0 * t[m1]
    out[m2] = q[m2]
    out[m3] = p[m3] + (q[m3] - p[m3]) * (2.0 / 3.0 - t[m3]) * 6.0
    m4 = t >= 2.0 / 3.0
    out[m4] = p[m4]
    return out


def hsl_to_rgb(h: float, s: np.ndarray, l: np.ndarray) -> np.ndarray:
    q = np.where(l < 0.5, l * (1.0 + s), l + s - l * s)
    p = 2.0 * l - q
    rgb = np.empty(l.shape + (3,), dtype=np.float64)
    rgb[..., 0] = _hue2rgb(p, q, np.full_like(l, h + 1.0 / 3.0))
    rgb[..., 1] = _hue2rgb(p, q, np.full_like(l, h))
    rgb[..., 2] = _hue2rgb(p, q, np.full_like(l, h - 1.0 / 3.0))
    low_s = s < 1e-6
    if np.any(low_s):
        for channel in range(3):
            rgb[..., channel][low_s] = l[low_s]
    return rgb


def tint(t: np.ndarray, mode: str) -> np.ndarray:
    h, s = accent_hsl(ACCENT[mode])
    if mode == "dark":
        lightness = 0.07 + 0.46 * np.power(t, 1.1)
        warm = 1.0 - 0.45 * np.exp(-(((h * 360.0 - 50.0) / 25.0) ** 2))
        saturation = s * (0.08 + 0.30 * np.power(t, 1.4)) * (warm + (1.0 - warm) * t)
    else:
        lightness = 0.70 + 0.25 * t
        saturation = s * (0.68 - 0.28 * t)
    saturation = np.clip(saturation, 0.0, 1.0)
    lightness = np.clip(lightness, 0.0, 1.0)
    rgb = hsl_to_rgb(h, saturation, lightness)
    # Düzenli (Bayer) titreşim JPEG'de kayboluyor; sabit tohumlu ince gren bantlanmayı JPEG'den sonra da örter.
    grain = np.random.default_rng(GRAIN_SEED).normal(0.0, GRAIN_SIGMA, (HEIGHT, WIDTH)) / 255.0
    rgb = rgb + grain[..., None]
    return np.clip(np.rint(rgb * 255.0), 0, 255).astype(np.uint8)


def scene_mask(name: str | None) -> np.ndarray:
    if name is None:
        y = (np.arange(HEIGHT, dtype=np.float64) + 0.5) / HEIGHT
        x = ((np.arange(WIDTH, dtype=np.float64) + 0.5) / WIDTH) * 2.0 - 1.0
        yy, xx = np.meshgrid(y, x, indexing="ij")
        glow = np.exp(-((xx / 0.9) ** 2 + ((yy - 1.05) / 0.45) ** 2))
        return np.clip(0.10 + 0.25 * yy + 0.65 * glow, 0.0, 1.0)
    path = MASK_DIR / name
    image = Image.open(path).convert("L")
    if image.size != (WIDTH, HEIGHT):
        image = image.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)
    return np.asarray(image, dtype=np.float64) / 255.0


def metadata(scene_id: str, english: str, turkish: str) -> dict:
    return {
        "KPlugin": {
            "Id": scene_id,
            "Name": f"Ro {english}",
            "Name[tr]": f"Ro {turkish}",
            "Description": f"Ro scene wallpaper: {english}",
            "Description[tr]": f"Ro sahne duvar kâğıdı: {turkish}",
            "License": "CC-BY-SA-4.0",
            "Authors": [
                {
                    "Name": "Project Ro-ASD",
                }
            ],
        },
        "KPackageStructure": "Wallpaper/Images",
    }


def build(out_dir: Path = OUT_DIR) -> None:
    for scene_id, english, turkish, mask_name in SCENES:
        mask = scene_mask(mask_name)
        package = out_dir / scene_id
        (package / "contents/images").mkdir(parents=True, exist_ok=True)
        (package / "contents/images_dark").mkdir(parents=True, exist_ok=True)
        (package / "metadata.json").write_text(
            json.dumps(metadata(scene_id, english, turkish), ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        Image.fromarray(tint(mask, "light"), mode="RGB").save(
            package / "contents/images/3840x2160.jpg", format="JPEG",
            quality=JPEG_QUALITY, subsampling=0, optimize=True)
        Image.fromarray(tint(mask, "dark"), mode="RGB").save(
            package / "contents/images_dark/3840x2160.jpg", format="JPEG",
            quality=JPEG_QUALITY, subsampling=0, optimize=True)


def main(argv: list[str]) -> int:
    out_dir = Path(argv[1]).resolve() if len(argv) > 1 else OUT_DIR
    build(out_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
