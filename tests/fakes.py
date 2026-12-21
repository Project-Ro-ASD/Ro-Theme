"""Testler için sahte kaynak ağacı ve sahte PATH araçları."""
from __future__ import annotations

import os
from pathlib import Path

from tests.helpers import ROOT  # noqa: F401  (rotheme'i import yoluna ekler)
from rotheme import manifest

DEFAULTS = """[kdeglobals][General]
ColorScheme={theme}

[kdeglobals][KDE]
LookAndFeelPackage=org.ro.{mode}

[kdeglobals][Icons]
Theme={icons}

[plasmarc][Theme]
name={theme}

[ksplashrc][KSplash]
Theme=org.ro.{mode}

[kscreenlockerrc][Greeter]
WallpaperPlugin=org.kde.image

[kscreenlockerrc][Greeter][Wallpaper][org.kde.image][General]
Image=file:///usr/share/wallpapers/Ro/
PreviewImage=file:///usr/share/wallpapers/Ro/
Blur=false

[kwinrc][org.kde.kdecoration2]
library=org.ro.kwin.aurorae
theme=__aurorae__svg__{theme}

[Wallpaper]
Image=file:///usr/share/wallpapers/Ro/
"""

XDG = """[General]
ColorScheme=RoDark

[KDE]
LookAndFeelPackage=org.ro.dark

[Icons]
Theme=ro-icons
"""


def write(path: Path, data: bytes | str = b"x\n", mode: int | None = None) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(data, str):
        path.write_text(data, encoding="utf-8")
    else:
        path.write_bytes(data)
    if mode is not None:
        os.chmod(path, mode)
    return path


def make_source(root: Path) -> Path:
    """Manifestteki tüm girdileri karşılayan küçük bir kaynak ağacı üretir."""
    root = Path(root)
    for mode in ("light", "dark"):
        theme = manifest.THEMES[mode][0]
        base = root / "platform/plasma/look-and-feel" / f"org.ro.{mode}"
        write(base / "metadata.json", "{}\n")
        write(base / "contents/defaults",
              DEFAULTS.format(theme=theme, mode=mode, icons=manifest.ICON_THEME[mode]))
        write(base / "contents/layouts/org.kde.plasma.desktop-layout.js", "// düzen\n")
        for dtheme in (f"platform/plasma/desktoptheme/{theme}",):
            write(root / dtheme / "metadata.json", "{}\n")
            write(root / dtheme / "plasmarc", "[Theme]\nname=default\n")
            write(root / dtheme / "widgets/background.svg", "<svg/>\n")
        write(root / "platform/plasma/color-schemes" / f"{theme}.colors", "[General]\nName=" + theme + "\n")
        write(root / "platform/konsole" / f"{theme}.colorscheme", "[General]\nDescription=" + theme + "\n")
        write(root / "platform/konsole/RoDark.profile", "[General]\nName=Ro Koyu\n")
        write(root / "platform/konsole/RoLight.profile", "[General]\nName=Ro Açık\n")
        write(root / "platform/kwin/aurorae" / theme / "metadata.desktop", "[Desktop Entry]\nName=" + theme + "\n")
        write(root / "platform/kwin/aurorae" / theme / "decoration.svg", "<svg/>\n")
        wbase = root / "assets/wallpapers" / theme
        write(wbase / "metadata.json", "{}\n")
        write(wbase / "contents/images/1920x1080.jpg", b"ayni-gorsel")
        write(wbase / "contents/images/3840x2160.jpg", b"ayni-gorsel")
    write(root / "assets/wallpapers/light.jpg", b"duvar-light")
    write(root / "assets/wallpapers/dark.jpg", b"duvar-dark")
    write(root / "assets/wallpapers/loginv2.jpg", b"giris")
    write(root / "assets/wallpapers/Ro/metadata.json", "{}\n")
    write(root / "assets/wallpapers/Ro/contents/images/1920x1080.jpg", b"ayni-gorsel")
    write(root / "assets/wallpapers/Ro/contents/images/3840x2160.jpg", b"ayni-gorsel")
    write(root / "assets/wallpapers/Ro/contents/images_dark/1920x1080.jpg", b"ayni-gorsel")
    write(root / "assets/wallpapers/Ro/contents/images_dark/3840x2160.jpg", b"ayni-gorsel")
    write(root / "dist/qml/RoTokens.qml", "pragma Singleton\n")
    for name in ("qmldir", "RoTokens.qml", "RoBrand.qml", "DawnScene.qml", "RoGreeting.qml", "RoNavButton.qml"):
        write(root / "platform/qml/org/ro/theme" / name, "// modül\n")
    write(root / "assets/brand/roasd-logo.png", b"logo")
    write(root / "platform/plasma/layout-templates/org.ro.desktop/contents/layout.js", "// panel\n")
    write(root / "assets/wallpapers/RoDaglar/metadata.json", "{}\n")
    write(root / "assets/wallpapers/RoDaglar/contents/images/3840x2160.jpg", b"png")
    write(root / "assets/wallpapers/RoDaglar/contents/images_dark/3840x2160.jpg", b"png")
    write(root / "assets/wallpapers/RoAurora/metadata.json", "{}\n")
    write(root / "assets/wallpapers/RoAurora/contents/images/3840x2160.jpg", b"png")
    write(root / "assets/wallpapers/RoAurora/contents/images_dark/3840x2160.jpg", b"png")
    write(root / "assets/wallpapers/RoBulutDenizi1/metadata.json", "{}\n")
    write(root / "assets/wallpapers/RoBulutDenizi1/contents/images/3840x2160.jpg", b"png")
    write(root / "assets/wallpapers/RoBulutDenizi1/contents/images_dark/3840x2160.jpg", b"png")
    write(root / "assets/wallpapers/RoBulutDenizi2/metadata.json", "{}\n")
    write(root / "assets/wallpapers/RoBulutDenizi2/contents/images/3840x2160.jpg", b"png")
    write(root / "assets/wallpapers/RoBulutDenizi2/contents/images_dark/3840x2160.jpg", b"png")
    write(root / "assets/wallpapers/RoKagitYaylar/metadata.json", "{}\n")
    write(root / "assets/wallpapers/RoKagitYaylar/contents/images/3840x2160.jpg", b"png")
    write(root / "assets/wallpapers/RoKagitYaylar/contents/images_dark/3840x2160.jpg", b"png")
    write(root / "assets/wallpapers/RoKumul1/metadata.json", "{}\n")
    write(root / "assets/wallpapers/RoKumul1/contents/images/3840x2160.jpg", b"png")
    write(root / "assets/wallpapers/RoKumul1/contents/images_dark/3840x2160.jpg", b"png")
    write(root / "assets/wallpapers/RoKumul2/metadata.json", "{}\n")
    write(root / "assets/wallpapers/RoKumul2/contents/images/3840x2160.jpg", b"png")
    write(root / "assets/wallpapers/RoKumul2/contents/images_dark/3840x2160.jpg", b"png")
    write(root / "assets/wallpapers/RoHalkalar/metadata.json", "{}\n")
    write(root / "assets/wallpapers/RoHalkalar/contents/images/3840x2160.jpg", b"png")
    write(root / "assets/wallpapers/RoHalkalar/contents/images_dark/3840x2160.jpg", b"png")
    write(root / "assets/wallpapers/RoKuzeyIsigi1/metadata.json", "{}\n")
    write(root / "assets/wallpapers/RoKuzeyIsigi1/contents/images/3840x2160.jpg", b"png")
    write(root / "assets/wallpapers/RoKuzeyIsigi1/contents/images_dark/3840x2160.jpg", b"png")
    write(root / "assets/wallpapers/RoKuzeyIsigi2/metadata.json", "{}\n")
    write(root / "assets/wallpapers/RoKuzeyIsigi2/contents/images/3840x2160.jpg", b"png")
    write(root / "assets/wallpapers/RoKuzeyIsigi2/contents/images_dark/3840x2160.jpg", b"png")
    write(root / "assets/wallpapers/RoAyDeniz1/metadata.json", "{}\n")
    write(root / "assets/wallpapers/RoAyDeniz1/contents/images/3840x2160.jpg", b"png")
    write(root / "assets/wallpapers/RoAyDeniz1/contents/images_dark/3840x2160.jpg", b"png")
    write(root / "assets/wallpapers/RoAyDeniz2/metadata.json", "{}\n")
    write(root / "assets/wallpapers/RoAyDeniz2/contents/images/3840x2160.jpg", b"png")
    write(root / "assets/wallpapers/RoAyDeniz2/contents/images_dark/3840x2160.jpg", b"png")
    write(root / "assets/wallpapers/RoBuzSirtlari1/metadata.json", "{}\n")
    write(root / "assets/wallpapers/RoBuzSirtlari1/contents/images/3840x2160.jpg", b"png")
    write(root / "assets/wallpapers/RoBuzSirtlari1/contents/images_dark/3840x2160.jpg", b"png")
    write(root / "assets/wallpapers/RoBuzSirtlari2/metadata.json", "{}\n")
    write(root / "assets/wallpapers/RoBuzSirtlari2/contents/images/3840x2160.jpg", b"png")
    write(root / "assets/wallpapers/RoBuzSirtlari2/contents/images_dark/3840x2160.jpg", b"png")
    write(root / "assets/wallpapers/RoIsikSeritleri1/metadata.json", "{}\n")
    write(root / "assets/wallpapers/RoIsikSeritleri1/contents/images/3840x2160.jpg", b"png")
    write(root / "assets/wallpapers/RoIsikSeritleri1/contents/images_dark/3840x2160.jpg", b"png")
    write(root / "assets/wallpapers/RoIsikSeritleri2/metadata.json", "{}\n")
    write(root / "assets/wallpapers/RoIsikSeritleri2/contents/images/3840x2160.jpg", b"png")
    write(root / "assets/wallpapers/RoIsikSeritleri2/contents/images_dark/3840x2160.jpg", b"png")
    write(root / "assets/wallpapers/RoMaviSaat1/metadata.json", "{}\n")
    write(root / "assets/wallpapers/RoMaviSaat1/contents/images/3840x2160.jpg", b"png")
    write(root / "assets/wallpapers/RoMaviSaat1/contents/images_dark/3840x2160.jpg", b"png")
    write(root / "assets/wallpapers/RoMaviSaat2/metadata.json", "{}\n")
    write(root / "assets/wallpapers/RoMaviSaat2/contents/images/3840x2160.jpg", b"png")
    write(root / "assets/wallpapers/RoMaviSaat2/contents/images_dark/3840x2160.jpg", b"png")
    write(root / "assets/wallpapers/RoSisliUfuk1/metadata.json", "{}\n")
    write(root / "assets/wallpapers/RoSisliUfuk1/contents/images/3840x2160.jpg", b"png")
    write(root / "assets/wallpapers/RoSisliUfuk1/contents/images_dark/3840x2160.jpg", b"png")
    write(root / "assets/wallpapers/RoSisliUfuk2/metadata.json", "{}\n")
    write(root / "assets/wallpapers/RoSisliUfuk2/contents/images/3840x2160.jpg", b"png")
    write(root / "assets/wallpapers/RoSisliUfuk2/contents/images_dark/3840x2160.jpg", b"png")
    write(root / "assets/wallpapers/RoDuz/metadata.json", "{}\n")
    write(root / "assets/wallpapers/RoDuz/contents/images/3840x2160.jpg", b"png")
    write(root / "assets/wallpapers/RoDuz/contents/images_dark/3840x2160.jpg", b"png")
    write(root / "platform/plasma/shells/org.kde.plasma.desktop/contents/updates/ro-peek-desktop.js", "// güncelleme\n")
    write(root / "platform/plasma/shells/org.kde.plasma.desktop/contents/updates/ro-panel-2.0.8.js", "// güncelleme\n")
    write(root / "platform/plasma/shells/org.kde.plasma.desktop/contents/updates/ro-panel-2.0.11.js", "// güncelleme\n")
    write(root / "platform/icons/ro-icons/index.theme",
          "[Icon Theme]\nName=Ro Icons\nInherits=Papirus-Dark\n")
    write(root / "platform/icons/ro-icons/actions/16/a.svg", "<svg/>\n")
    write(root / "platform/icons/ro-icons/places/16/b.svg", "<svg/>\n")
    write(root / "platform/cursor/ro-cursor/index.theme", "[Icon Theme]\nName=Ro Cursor\n")
    write(root / "platform/kwin/effects/ro-login-reveal/metadata.json", "{}\n")
    write(root / "platform/kwin/effects/ro-login-reveal/contents/code/main.js", "//\n")
    write(root / "platform/kwin/effects/ro-window-motion/metadata.json", "{}\n")
    write(root / "platform/kwin/effects/ro-window-motion/contents/code/main.js", "//\n")
    write(root / "platform/firefox/ro-theme.js", "//\n")
    write(root / "platform/firefox/ro-autoconfig.js", 'pref("general.config.filename", "ro-theme.cfg");\n')
    write(root / "platform/firefox/ro-theme.cfg", "//\n")
    write(root / "platform/shell/ro-prompt.sh", "#\n")
    write(root / "platform/plasma/env/ro-discover-first-login.sh", "#\n")
    write(root / "platform/plasma/env/ro-gtk-decoration-buttons.sh", "#\n")
    write(root / "platform/plasma/env/ro-config-dirs.sh", "#\n")
    write(root / "platform/konsole/konsolerc", "[Desktop Entry]\nDefaultProfile=RoDark.profile\n")
    write(root / "platform/kconf_update/ro-theme-aurorae-plugin.upd", "Version=6\n")
    write(root / "platform/kconf_update/ro-theme-aurorae-plugin.sh", "#\n")
    write(root / "platform/grub/ro/theme.txt", "title-text: Ro\n")
    write(root / "platform/plymouth/ro-theme/ro-theme.plymouth", "[Plymouth Theme]\nName=Ro\n")
    write(root / "platform/plasmalogin/20-ro-theme.conf", "[Greeter]\nWallpaperPlugin=org.kde.image\n")
    write(root / "platform/plasmalogin/ro-plasmalogin-locale", "#!/bin/sh\n", 0o755)
    write(root / "platform/systemd/plasmalogin.service.d/ro-plymouth.conf",
          "[Unit]\nConflicts=plymouth-quit.service\n")
    write(root / "platform/systemd/plasmalogin.service.d/ro-locale.conf",
          "[Service]\nExecStartPre=-/usr/libexec/ro-theme/ro-plasmalogin-locale\n")
    write(root / "platform/systemd/ro-plasmalogin-locale.path",
          "[Path]\nPathChanged=/etc/locale.conf\n")
    write(root / "platform/systemd/ro-plasmalogin-locale.service",
          "[Service]\nExecStart=/usr/libexec/ro-theme/ro-plasmalogin-locale\n")
    wants = root / "platform/systemd/paths.target.wants"
    wants.mkdir(parents=True, exist_ok=True)
    wants_link = wants / "ro-plasmalogin-locale.path"
    if not wants_link.is_symlink() and not wants_link.exists():
        wants_link.symlink_to("../ro-plasmalogin-locale.path")
    write(root / "scripts/ro-grub-theme.sh", "#!/bin/sh\n", 0o755)
    for name in manifest.XDG_FILES:
        write(root / "platform/plasma/defaults/xdg" / name, XDG)
    write(root / "tools/rotheme/__init__.py", "")
    write(root / "tools/rotheme/manifest.py", "# sahte\n")
    write(root / "tools/rotheme/bin/ro-theme-diagnose", "#!/usr/bin/python3\n", 0o755)
    write(root / "tools/rotheme/bin/apply-dark-defaults", "#!/usr/bin/python3\n", 0o755)
    write(root / "tools/rotheme/bin/check-plasma-runtime", "#!/usr/bin/python3\n", 0o755)
    write(root / "tools/rotheme/__pycache__/x.pyc", b"pyc")
    write(root / "tools/rotheme/tests/test_x.py", "# test\n")
    return root


def tool(bin_dir: Path, name: str, body: str) -> Path:
    return write(bin_dir / name, f"#!/bin/sh\n{body}\n", 0o755)
