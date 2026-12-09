"""Konsole renk şemaları; bütün renkler core/tokens çıktısından türetilir."""
from __future__ import annotations

from ..tokens import Group, Tokens, channels, mix, rgb


def _hex(c: str) -> str:
    return c.upper()


def _scheme(c: Group, dark: bool) -> str:
    bg = c.bg if dark else c.surface
    fg = c.text
    base = [c.surfaceAlt if dark else c.text, c.negative, c.positive, c.neutral,
            c.accent, c.visited, mix(c.accent, c.positive, .5),
            c.textSecondary if dark else c.surfaceAlt]
    intense = [mix(x, fg if dark else bg, .35) for x in base]
    faint = [mix(x, bg, .4) for x in base]
    lines = ["[Background]", f"Color={rgb(bg)}", "", "[BackgroundIntense]", f"Color={rgb(bg)}", "",
             "[Foreground]", f"Color={rgb(fg)}", "", "[ForegroundIntense]", f"Color={rgb(fg)}", "",
             "[General]", f"Description=Ro {'Dark' if dark else 'Light'}", "Opacity=1", "Blur=false", ""]
    for label, values in (("Color", base), ("Color{}Intense", intense), ("Color{}Faint", faint)):
        for i, value in enumerate(values):
            section = label.format(i) if "{}" in label else f"{label}{i}"
            lines += [f"[{section}]", f"Color={rgb(_hex(value))}", ""]
    return "\n".join(lines)


def outputs(ctx) -> dict[str, str]:
    return {
        "platform/konsole/RoLight.colorscheme": _scheme(ctx.tokens.light, False),
        "platform/konsole/RoDark.colorscheme": _scheme(ctx.tokens.dark, True),
    }
