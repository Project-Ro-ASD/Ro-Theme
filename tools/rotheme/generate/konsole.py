"""Konsole renk şemaları; bütün renkler core/tokens çıktısından türetilir."""
from __future__ import annotations

import colorsys

from ..tokens import Group, Tokens, channels, mix, rgb
from ..validate.common import contrast

# TRM-02: camgöbeği token'larda yok; vurgu renginin açıklık ve doygunluğunda 190° tonu olarak türetilir.
# Camgöbeği aynı açıklıkta daha parlak görünür: zeminde 4.5'i tutana kadar açıklık zeminden uzaklaştırılır.
CYAN_HUE = 190


def _cyan(accent: str, bg: str, dark: bool) -> str:
    _, light, sat = colorsys.rgb_to_hls(*(v / 255 for v in channels(accent)))
    while True:
        r, g, b = colorsys.hls_to_rgb(CYAN_HUE / 360, light, sat)
        value = "#" + "".join(f"{round(v * 255):02X}" for v in (r, g, b))
        if contrast(channels(value), channels(bg)) >= 4.5 or not 0 < light < 1:
            return value
        light = min(1.0, light + .01) if dark else max(0.0, light - .01)


def _hex(c: str) -> str:
    return c.upper()


def _scheme(c: Group, dark: bool) -> str:
    # Koyuda terminal zemini pencere zemininden biraz koyu olur; sekme çubuğu terminalden ayrılsın (TRM).
    bg = c.terminalBg if dark else c.surface
    fg = c.text
    # Koyuda siyah, zeminden ayrılsın diye %25 yazı rengi taşır (surfaceAlt zeminde 1.4:1 kalıyordu).
    base = [mix(fg, bg, .25) if dark else c.text, c.negative, c.positive, c.neutral,
            c.accent, c.visited, _cyan(c.accent, bg, dark),
            c.textSecondary if dark else c.surfaceAlt]
    # mix(a, b, k) a'nın k kadarını alır. Parlak renkler %35 yazı rengine kayar: koyuda açılır,
    # açıkta koyulaşır (beyaz zeminde solup okunmaz olmasın). Soluk renkler %40 zemine kayar.
    intense = [mix(x, fg, .65) for x in base]
    if not dark:
        # Açıkta parlak siyah gri, parlak beyaz zeminin kendisidir.
        intense[0], intense[7] = c.textSecondary, bg
    faint = [mix(x, bg, .6) for x in base]
    lines = ["[Background]", f"Color={rgb(bg)}", "", "[BackgroundIntense]", f"Color={rgb(bg)}", "",
             "[Foreground]", f"Color={rgb(fg)}", "", "[ForegroundIntense]", f"Color={rgb(fg)}", "",
             "[General]", f"Description=Ro {'Dark' if dark else 'Light'}", "Opacity=1", "Blur=false", ""]
    for label, values in (("Color", base), ("Color{}Intense", intense), ("Color{}Faint", faint)):
        for i, value in enumerate(values):
            section = label.format(i) if "{}" in label else f"{label}{i}"
            lines += [f"[{section}]", f"Color={rgb(_hex(value))}", ""]
    return "\n".join(lines)


# TRM-04/05: blok imleç, ön plan rengi; yazı tipi sistemin eş aralıklı yazı tipi (FNT-02) olduğu için yazılmaz.
# TRM-06: iki profil, şema dışında aynı (Konsole açık/koyu geçişte profilin tamamını uygular).
# Profiller yalnız kurulur: /etc/xdg/konsolerc konsole-part paketinin; varsayılan ve eşitleme kullanıcıda (TRM-05).
PROFILE_NAMES = {"RoDark": "Ro Koyu", "RoLight": "Ro Açık"}


def _profile(scheme: str) -> str:
    return f"""[Appearance]
ColorScheme={scheme}

[Cursor Options]
CursorShape=0
UseCustomCursorColor=false

[General]
Name={PROFILE_NAMES[scheme]}
Parent=FALLBACK/
"""


def outputs(ctx) -> dict[str, str]:
    return {
        "platform/konsole/RoDark.profile": _profile("RoDark"),
        "platform/konsole/RoLight.profile": _profile("RoLight"),
        "platform/konsole/RoLight.colorscheme": _scheme(ctx.tokens.light, False),
        "platform/konsole/RoDark.colorscheme": _scheme(ctx.tokens.dark, True),
    }
