"""Tek doğruluk kaynağı: paket kimliği, kurulum eşlemesi, /etc/xdg anahtarları, panel ve applet listeleri.

Üreteç, denetim, kurulum, tanı ve sıfırlama araçları yolları ve anahtar adlarını buradan okur;
bu bilgiler başka bir dosyada tekrar yazılmaz.
"""
from __future__ import annotations

from dataclasses import dataclass

# --- Paket kimliği ---
PACKAGE = "ro-theme"
FEDORA_RELEASE = 44
LICENSE = "GPL-3.0-or-later AND CC-BY-SA-4.0 AND OFL-1.1"
URL = "https://github.com/Project-Ro-ASD/Ro-Theme"
VENDOR = "Project Ro-ASD"

THEMES = {
    # tema -> (renk şeması / Plasma stili / Aurorae adı, global tema kimliği, görünen ad, Türkçe ad)
    "light": ("RoLight", "org.ro.light", "Ro Light", "Ro Açık"),
    "dark": ("RoDark", "org.ro.dark", "Ro Dark", "Ro Koyu"),
}
DEFAULT_THEME = "dark"
LAYOUT_TEMPLATE = "org.ro.desktop"
# Tek duvar kâğıdı paketi: Plasma açık şemada contents/images, koyuda contents/images_dark seçer.
WALLPAPER_PACKAGE = "RoKumul2"
# WD-25: ro-kwin-aurorae (Ro-KDE-KWin), Aurorae v2 with the caption centred on the whole title bar
AURORAE_LIBRARY = "org.ro.kwin.aurorae"
ICON_THEME = {"light": "ro-icons-light", "dark": "ro-icons"}
# ICO-08: icon caches built by %posttrans and owned as %ghost
ICON_CACHES = tuple(f"/usr/share/icons/{name}/icon-theme.cache" for name in ("ro-icons", "ro-icons-light"))
# CUR-04: dark Ro uses the light Breeze cursor for contrast; light Ro keeps the dark cursor.
CURSOR_THEME = {"light": "breeze_cursors", "dark": "Breeze_Light"}
PLYMOUTH_THEME = "ro-theme"
KWIN_EFFECT = "ro-login-reveal"
KWIN_MOTION_EFFECT = "ro-window-motion"
STAMP_DIR = "/var/lib/ro-theme"


def aurorae_theme(theme: str) -> str:
    return f"__aurorae__svg__{THEMES[theme][0]}"


def wallpaper_url() -> str:
    """Global tema varsayılanlarının kullandığı Ro paket dizini."""
    return f"file://{DIRS['datadir']}/wallpapers/{WALLPAPER_PACKAGE}/"


# Kilit ekranı giriş ekranıyla (platform/plasmalogin/20-ro-theme.conf) aynı sahneyi ve vurgu boyamasını kullanır.
LOCK_WALLPAPER_PACKAGE = "RoIsikSeritleri2"
LOCK_TINT = {"FollowAccent": "true", "TintSource": "system", "TintStrength": "100", "TintBalance": "50"}


def lock_wallpaper_url() -> str:
    """Kilit ekranının varsayılan duvar kâğıdı paketi."""
    return f"file://{DIRS['datadir']}/wallpapers/{LOCK_WALLPAPER_PACKAGE}/"


# --- Kurulum eşlemesi ---
# Hedeflerde kullanılabilen kökler; --destdir bunların önüne eklenir, --local kullanıcı köklerine çevirir.
DIRS = {
    "datadir": "/usr/share",
    "sysconfdir": "/etc",
    "bindir": "/usr/bin",
    "libexecdir": "/usr/libexec",
    "libdir": "/usr/lib64",
    "prefix": "/usr",
    "localstatedir": "/var",
}


@dataclass(frozen=True)
class Entry:
    src: str                 # depo köküne göre yol (dizinse ağaç olarak kopyalanır)
    dest: str                # {datadir} gibi köklerle hedef
    mode: int = 0o644        # dosyalar için; dizinler 0755
    config: bool = False     # RPM %config(noreplace)
    local: bool = True       # --local (kullanıcı) kurulumunda da yer alır mı
    rename: bool = False     # tek dosya, hedef adı farklı


# Fotoğraf duvar kâğıtları (Enes Malik ARSLAN; LICENSES/ASSETS.md). Koyu sürümleri yok: images_dark olmayınca
# Plasma iki şemada da contents/images'ı gösterir.
PHOTO_WALLPAPERS = ("RoGunbatimi", "RoKirpi", "RoTeleferik")
_PHOTO_FILES = tuple(f"wallpapers/{name}/{rel}" for name in PHOTO_WALLPAPERS
                     for rel in ("metadata.json", "contents/images/3840x2160.jpg"))

INSTALL: tuple[Entry, ...] = (
    Entry("platform/plasma/color-schemes/RoLight.colors", "{datadir}/color-schemes/RoLight.colors"),
    Entry("platform/plasma/color-schemes/RoDark.colors", "{datadir}/color-schemes/RoDark.colors"),
    Entry("platform/konsole/RoLight.colorscheme", "{datadir}/konsole/RoLight.colorscheme"),
    Entry("platform/konsole/RoDark.colorscheme", "{datadir}/konsole/RoDark.colorscheme"),
    Entry("platform/konsole/RoDark.profile", "{datadir}/konsole/RoDark.profile"),
    Entry("platform/konsole/RoLight.profile", "{datadir}/konsole/RoLight.profile"),
    Entry("platform/plasma/desktoptheme/RoLight", "{datadir}/plasma/desktoptheme/RoLight"),
    Entry("platform/plasma/desktoptheme/RoDark", "{datadir}/plasma/desktoptheme/RoDark"),
    Entry("platform/plasma/look-and-feel/org.ro.light", "{datadir}/plasma/look-and-feel/org.ro.light"),
    Entry("platform/plasma/look-and-feel/org.ro.dark", "{datadir}/plasma/look-and-feel/org.ro.dark"),
    Entry("platform/plasma/layout-templates/org.ro.desktop", "{datadir}/plasma/layout-templates/org.ro.desktop"),
    Entry("assets/wallpapers/RoDaglar", "{datadir}/wallpapers/RoDaglar"),
    Entry("assets/wallpapers/RoAurora", "{datadir}/wallpapers/RoAurora"),
    Entry("assets/wallpapers/RoBulutDenizi1", "{datadir}/wallpapers/RoBulutDenizi1"),
    Entry("assets/wallpapers/RoBulutDenizi2", "{datadir}/wallpapers/RoBulutDenizi2"),
    Entry("assets/wallpapers/RoKagitYaylar", "{datadir}/wallpapers/RoKagitYaylar"),
    Entry("assets/wallpapers/RoKumul1", "{datadir}/wallpapers/RoKumul1"),
    Entry("assets/wallpapers/RoKumul2", "{datadir}/wallpapers/RoKumul2"),
    Entry("assets/wallpapers/RoHalkalar", "{datadir}/wallpapers/RoHalkalar"),
    Entry("assets/wallpapers/RoKuzeyIsigi1", "{datadir}/wallpapers/RoKuzeyIsigi1"),
    Entry("assets/wallpapers/RoKuzeyIsigi2", "{datadir}/wallpapers/RoKuzeyIsigi2"),
    Entry("assets/wallpapers/RoAyDeniz1", "{datadir}/wallpapers/RoAyDeniz1"),
    Entry("assets/wallpapers/RoAyDeniz2", "{datadir}/wallpapers/RoAyDeniz2"),
    Entry("assets/wallpapers/RoBuzSirtlari1", "{datadir}/wallpapers/RoBuzSirtlari1"),
    Entry("assets/wallpapers/RoBuzSirtlari2", "{datadir}/wallpapers/RoBuzSirtlari2"),
    Entry("assets/wallpapers/RoIsikSeritleri1", "{datadir}/wallpapers/RoIsikSeritleri1"),
    Entry("assets/wallpapers/RoIsikSeritleri2", "{datadir}/wallpapers/RoIsikSeritleri2"),
    Entry("assets/wallpapers/RoMaviSaat1", "{datadir}/wallpapers/RoMaviSaat1"),
    Entry("assets/wallpapers/RoMaviSaat2", "{datadir}/wallpapers/RoMaviSaat2"),
    Entry("assets/wallpapers/RoSisliUfuk1", "{datadir}/wallpapers/RoSisliUfuk1"),
    Entry("assets/wallpapers/RoSisliUfuk2", "{datadir}/wallpapers/RoSisliUfuk2"),
    Entry("assets/wallpapers/RoDuz", "{datadir}/wallpapers/RoDuz"),
    *(Entry(f"assets/wallpapers/{name}", f"{{datadir}}/wallpapers/{name}") for name in PHOTO_WALLPAPERS),
    Entry("platform/plasma/shells/org.kde.plasma.desktop/contents/updates/ro-peek-desktop.js",
          "{datadir}/plasma/shells/org.kde.plasma.desktop/contents/updates/ro-peek-desktop.js", local=False),
    Entry("platform/plasma/shells/org.kde.plasma.desktop/contents/updates/ro-panel-2.0.8.js",
          "{datadir}/plasma/shells/org.kde.plasma.desktop/contents/updates/ro-panel-2.0.8.js", local=False),
    Entry("platform/plasma/shells/org.kde.plasma.desktop/contents/updates/ro-panel-2.0.11.js",
          "{datadir}/plasma/shells/org.kde.plasma.desktop/contents/updates/ro-panel-2.0.11.js", local=False),
    Entry("dist/qml/RoTokens.qml", "{datadir}/ro-theme/qml/RoTokens.qml"),
    # org.ro.theme QML modülü (PSU-05): dizin ağaç olarak kopyalanır; mimariden bağımsız olduğu için Qt'nin qml dizinine değil buraya
    Entry("platform/qml/org/ro/theme", "{datadir}/ro-theme/qml/org/ro/theme"),
    Entry("assets/brand/roasd-logo.png", "{datadir}/ro-theme/brand/roasd-logo.png"),
    Entry("assets/wallpapers/loginv2.jpg", "{datadir}/ro-theme/wallpapers/login.jpg", rename=True, local=False),
    Entry("platform/kwin/aurorae/RoLight", "{datadir}/ro-aurorae/themes/RoLight"),
    Entry("platform/kwin/aurorae/RoDark", "{datadir}/ro-aurorae/themes/RoDark"),
    # WD-25: once per user, kwinrc that still names Fedora's Aurorae for a Ro theme is moved to org.ro.kwin.aurorae
    Entry("platform/kconf_update/ro-theme-aurorae-plugin.upd", "{datadir}/kconf_update/ro-theme-aurorae-plugin.upd",
          local=False),
    Entry("platform/kconf_update/ro-theme-aurorae-plugin.sh", "{datadir}/kconf_update/ro-theme-aurorae-plugin.sh",
          local=False),
    # 2.3.0: kaldırılan Ro / Ro Dark / Ro Light duvar kâğıdını kullanan masaüstü bir kez WALLPAPER_PACKAGE'a geçer
    Entry("platform/kconf_update/ro-theme-old-wallpapers.upd", "{datadir}/kconf_update/ro-theme-old-wallpapers.upd",
          local=False),
    Entry("platform/kconf_update/ro-theme-old-wallpapers.sh", "{datadir}/kconf_update/ro-theme-old-wallpapers.sh",
          local=False),
    Entry("platform/kwin/effects/ro-login-reveal", "{datadir}/kwin/effects/ro-login-reveal"),
    Entry("platform/kwin/effects/ro-window-motion", "{datadir}/kwin/effects/ro-window-motion"),
    Entry("platform/icons/ro-icons", "{datadir}/icons/ro-icons"),
    Entry("platform/cursor/ro-cursor", "{datadir}/icons/ro-cursor"),
    # Firefox varsayılan tercihleri kendi browser/defaults/preferences dizininden okur; /etc/firefox/pref
    # Firefox 159'da okunmuyor (10 Aralık 2026, koyu temada kaydırıcı rengiyle denendi).
    Entry("platform/firefox/ro-theme.js", "{libdir}/firefox/browser/defaults/preferences/ro-theme.js", local=False),
    # Vurgu sistemden: autoconfig her Firefox açılışında kullanıcının KDE vurgusunu okur (ro-theme.js yedek kalır).
    # autoconfig yükleyicisi yalnız {libdir}/firefox/defaults/pref'ten, .cfg dosyası Firefox dizininden okunur.
    Entry("platform/firefox/ro-autoconfig.js", "{libdir}/firefox/defaults/pref/ro-autoconfig.js", local=False),
    Entry("platform/firefox/ro-theme.cfg", "{libdir}/firefox/ro-theme.cfg", local=False),
    # TRM-08 G: bash-color-prompt'ın yeşil istemini camgöbeği yapar (profile.d'de ondan sonra okunur)
    Entry("platform/shell/ro-prompt.sh", "{sysconfdir}/profile.d/ro-prompt.sh", config=True, local=False),
    # Yeni hesabın ilk girişinde Keşfet'in güncelleme balonu bir gün bekler (Plasma açılışta kaynak olarak okur)
    Entry("platform/plasma/env/ro-discover-first-login.sh",
          "{sysconfdir}/xdg/plasma-workspace/env/ro-discover-first-login.sh", config=True, local=False),
    # GTK titlebar buttons find the Ro decoration SVGs under the writable data dir (Plasma sources this at login)
    Entry("platform/plasma/env/ro-gtk-decoration-buttons.sh",
          "{sysconfdir}/xdg/plasma-workspace/env/ro-gtk-decoration-buttons.sh", config=True, local=False),
    # TRM-05: yeni hesapta Konsole "Ro Koyu" ile açılır. /etc/xdg/konsolerc konsole-part'ın olduğu için dosya
    # Ro'nun kendi dizininde durur; betik dizini XDG_CONFIG_DIRS'in sonuna ekler (kullanıcının dosyası üstündür).
    Entry("platform/konsole/konsolerc", "{datadir}/ro-theme/xdg/konsolerc", local=False),
    Entry("platform/plasma/env/ro-config-dirs.sh",
          "{sysconfdir}/xdg/plasma-workspace/env/ro-config-dirs.sh", config=True, local=False),
    Entry("platform/grub/ro", "{datadir}/grub/themes/ro", local=False),
    Entry("platform/plymouth/ro-theme", "{datadir}/plymouth/themes/ro-theme", local=False),
    Entry("platform/plasmalogin/20-ro-theme.conf", "{prefix}/lib/plasmalogin/plasmalogin.conf.d/20-ro-theme.conf",
          local=False),
    Entry("platform/plasmalogin/ro-plasmalogin-locale", "{libexecdir}/ro-theme/ro-plasmalogin-locale",
          mode=0o755, local=False),
    Entry("platform/systemd/plasmalogin.service.d/ro-plymouth.conf",
          "{prefix}/lib/systemd/system/plasmalogin.service.d/ro-plymouth.conf", local=False),
    Entry("platform/systemd/plasmalogin.service.d/ro-locale.conf",
          "{prefix}/lib/systemd/system/plasmalogin.service.d/ro-locale.conf", local=False),
    Entry("platform/systemd/ro-plasmalogin-locale.path",
          "{prefix}/lib/systemd/system/ro-plasmalogin-locale.path", local=False),
    Entry("platform/systemd/ro-plasmalogin-locale.service",
          "{prefix}/lib/systemd/system/ro-plasmalogin-locale.service", local=False),
    Entry("platform/systemd/paths.target.wants/ro-plasmalogin-locale.path",
          "{prefix}/lib/systemd/system/paths.target.wants/ro-plasmalogin-locale.path", local=False),
    Entry("scripts/ro-grub-theme.sh", "{bindir}/ro-grub-theme", mode=0o755, rename=True, local=False),
    # Kurulu araçların kullandığı Python paketi (bin/ sarmalayıcıları buradan import eder)
    Entry("tools/rotheme", "{datadir}/ro-theme/lib/rotheme", local=False),
    Entry("tools/rotheme/bin/ro-theme-diagnose", "{bindir}/ro-theme-diagnose", mode=0o755, local=False),
    Entry("tools/rotheme/bin/apply-dark-defaults", "{libexecdir}/ro-theme/apply-dark-defaults", mode=0o755,
          local=False),
    Entry("tools/rotheme/bin/check-plasma-runtime", "{libexecdir}/ro-theme/check-plasma-runtime", mode=0o755,
          local=False),
    *(Entry(f"platform/plasma/defaults/xdg/{name}", f"{{sysconfdir}}/xdg/{name}", config=True, local=False)
      for name in ("kdeglobals", "kcmfonts", "breezerc", "plasmarc", "ksplashrc", "kscreenlockerrc", "klaunchrc", "kcminputrc", "kwinrc")),
)

# system-preview: yalnız bu üç bileşen sistem önizlemesi olarak kurulur (/etc/xdg'ye dokunulmaz).
PREVIEW_ENTRIES = tuple(e for e in INSTALL if e.src in (
    "assets/wallpapers/loginv2.jpg",
    "platform/plasmalogin/20-ro-theme.conf",
    "platform/plymouth/ro-theme",
))

# Kurulumda sentezlenen açık simge teması: ro-icons'a göreli bağlar + değiştirilmiş index.theme
LIGHT_ICONS = {
    "dest": "{datadir}/icons/ro-icons-light",
    "base": "ro-icons",
    "name": "Ro Icons (Light)",
    "inherits": "Papirus-Light",
}

# B-39: system-backgrounds-kde'yi ro-theme sağlar. plasma-setup açılış görselini wallpapers/Default altında bu .jxl
# adlarıyla arar; Qt biçimi içerikten tanıdığı için JPEG'e bağ yeterli. Yalnız sistem kurulumunda: (bağ, göreli hedef).
# .png adı eklenmez: plasma-setup derlemede Default/5120x2880.png görürse koddaki adları .png'ye çevirir.
SYSTEM_BACKGROUNDS_PROVIDE = "system-backgrounds-kde"
SYSTEM_LINKS: tuple[tuple[str, str], ...] = (
    ("{datadir}/wallpapers/Default", WALLPAPER_PACKAGE),
    *((f"{{datadir}}/wallpapers/{WALLPAPER_PACKAGE}/contents/{images}/{size}.jxl", "3840x2160.jpg")
      for images in ("images", "images_dark") for size in ("5120x2880", "1440x2960")),
)

# Kurulumdan sonra aynı içerikli görselleri hardlink'le birleştirilecek ağaçlar
HARDLINK_TREES = ("{datadir}/wallpapers", "{datadir}/ro-theme/wallpapers", "{datadir}/plasma/look-and-feel")

LICENSE_FILES = ("LICENSE", "LICENSES/CC-BY-SA-4.0.txt", "LICENSES/ASSETS.md")
DOC_FILES = ("README.md",)

# --- /etc/xdg: dosyalar ve sıfırlama aracının kullanıcıdan sileceği anahtarlar ---
XDG_FILES = ("kdeglobals", "kcmfonts", "breezerc", "plasmarc", "ksplashrc", "kscreenlockerrc", "klaunchrc", "kcminputrc", "kwinrc")

# smoke: canlı oturum denemesinden önce yedeklenen kullanıcı ayarları.
SMOKE_CONFIG_FILES = ("plasma-org.kde.plasma.desktop-appletsrc", *XDG_FILES)

# Eski sürümlerden kalan, sıfırlamada ayrıca silinen anahtarlar: dosya -> grup -> anahtarlar
LEGACY_KEYS = {
    "kdeglobals": {"[KDE]": ("ColorScheme",)},
    "kwinrc": {"[Plugins]": tuple(f"kwin4_effect_{e}Enabled" for e in
                                  ("scale", "glide", "squash", "magiclamp", "windowaperture", "frozenapp"))
                            + ("ro-smooth-motionEnabled",)},
}
LEGACY_MARKER = "ro-theme/default-dark-applied"      # ~/.config altına göre
BACKUP_DIR = "ro-theme"                             # ~/.config/ro-theme/backup-<tarih>-<rastgele>

# --- Panel düzeni ---
PANEL = {
    "location": "bottom",
    "hiding": "none",
    "floating": True,
    "launcher": ("org.ro.launcher", "org.kde.plasma.kickoff"),   # ilki varsa o, yoksa ikincisi
    "launcher_icon": "start-here",
    "task_launchers": ("org.kde.dolphin.desktop", "org.kde.konsole.desktop", "org.mozilla.firefox.desktop",
                       "systemsettings.desktop"),
    # Her imajda olmayan uygulamalar: yalnız kuruluysa sabitlenir (kurulu değilken panelde boş simge kalıyordu).
    "task_launchers_optional": ("org.mozilla.firefox.desktop",),
    "tray_items": ("org.kde.plasma.networkmanagement", "org.kde.plasma.bluetooth", "org.kde.plasma.volume",
                   "org.kde.plasma.notifications", "org.kde.plasma.battery"),
    # Ro Control Center kuruluysa tepsinin yanına gelir (TEP-06, 2026-12-08). Karşıladığı öğeler KDE
    # tepsisinde kapatılır; uygulama simgeleri ve Ro karşılığı olmayanlar kalır (TEP-15).
    "control_center": "org.ro.controlcenter",
    # Ro tepsisi kuruluysa KDE tepsisinin yerine o; ayarları aynı. Control Center Ro tepsisinin içinde durur
    # (TEP-15 birleşik tepsi, 2026-12-12); KDE tepsisiyle yanında ayrı durur.
    "tray": ("org.ro.systemtray", "org.kde.plasma.systemtray"),
    "notifications": "org.ro.notifications",
    "clock": "org.ro.clock",
    "cc_tray_known": ("org.kde.kdeconnect", "org.kde.kscreen", "org.kde.plasma.battery",
                      "org.kde.plasma.bluetooth", "org.kde.plasma.brightness", "org.kde.plasma.cameraindicator",
                      "org.kde.plasma.clipboard", "org.kde.plasma.devicenotifier", "org.kde.plasma.dwellclicker",
                      "org.kde.plasma.keyboardindicator", "org.kde.plasma.keyboardlayout",
                      "org.kde.plasma.manage-inputmethod", "org.kde.plasma.mediacontroller",
                      "org.kde.plasma.networkmanagement", "org.kde.plasma.notifications",
                      "org.kde.plasma.printmanager", "org.kde.plasma.vault", "org.kde.plasma.volume",
                      "org.kde.plasma.weather"),
    "cc_tray_enabled": ("org.kde.plasma.notifications", "org.kde.plasma.mediacontroller",
                        "org.kde.plasma.printmanager", "org.kde.plasma.keyboardindicator",
                        "org.kde.plasma.cameraindicator", "org.kde.plasma.dwellclicker", "org.kde.plasma.weather"),
    # Bildirim balonlarını KDE'nin bildirim öğesi çizer: yüklü kalır, simgesi gizlenir.
    "cc_tray_hidden": ("org.kde.plasma.notifications",),
    "peek": "org.kde.plasma.showdesktop",          # saatin sağında
    "peek_icon": "show-desktop",
}

# --- check-plasma-runtime ---
RUNTIME_APPLETS = {
    "layout": {"required": ("org.kde.plasma.kickoff", "org.kde.plasma.panelspacer", "org.kde.plasma.digitalclock",
                            "org.kde.plasma.systemtray", "org.kde.plasma.icontasks",
                            "org.kde.plasma.showdesktop"),
               "optional": ()},
    "popups": {"required": ("org.kde.plasma.systemtray",),
               "optional": ("org.kde.plasma.battery", "org.kde.plasma.brightness")},
}

# --- Kaynak ağacı yolları (denetim ve üreteçler buradan okur) ---
TOKEN_DIR = "core/tokens"
COLOR_SCHEMES = "platform/plasma/color-schemes"
DESKTOPTHEME = "platform/plasma/desktoptheme"
LOOKANDFEEL = "platform/plasma/look-and-feel"
LAYOUT_TEMPLATES = "platform/plasma/layout-templates"
XDG_DIR = "platform/plasma/defaults/xdg"
AURORAE_DIR = "platform/kwin/aurorae"
KWIN_EFFECTS_DIR = "platform/kwin/effects"
PLYMOUTH_DIR = "platform/plymouth/ro-theme"
GRUB_DIR = "platform/grub/ro"
ICONS_DIR = "platform/icons/ro-icons"
CURSOR_DIR = "platform/cursor/ro-cursor"
FIREFOX_FILE = "platform/firefox/ro-theme.js"
FIREFOX_AUTOCONFIG = ("platform/firefox/ro-autoconfig.js", "platform/firefox/ro-theme.cfg")
PLASMALOGIN_FILE = "platform/plasmalogin/20-ro-theme.conf"
WALLPAPERS = "assets/wallpapers"
ASSETS = "assets"
DIST = "dist"


def theme_dir(mode: str) -> str:
    return f"{DESKTOPTHEME}/{THEMES[mode][0]}"


def look_dir(mode: str) -> str:
    return f"{LOOKANDFEEL}/{THEMES[mode][1]}"


def aurorae_dir(mode: str) -> str:
    return f"{AURORAE_DIR}/{THEMES[mode][0]}"


# --- Kurulu ağaçta bulunması zorunlu temel yollar (gereksinimler/01-manifest.md §7) ---
INSTALLED_REQUIRED: tuple[str, ...] = (
    "usr/share/color-schemes/RoLight.colors",
    "usr/share/color-schemes/RoDark.colors",
    "usr/share/plasma/desktoptheme/RoLight/metadata.json",
    "usr/share/plasma/desktoptheme/RoLight/plasmarc",
    "usr/share/plasma/desktoptheme/RoDark/metadata.json",
    "usr/share/plasma/desktoptheme/RoDark/plasmarc",
    "usr/share/plasma/look-and-feel/org.ro.light/metadata.json",
    "usr/share/plasma/look-and-feel/org.ro.light/contents/layouts/org.kde.plasma.desktop-layout.js",
    "usr/share/plasma/look-and-feel/org.ro.dark/metadata.json",
    "usr/share/plasma/look-and-feel/org.ro.dark/contents/layouts/org.kde.plasma.desktop-layout.js",
    "usr/share/wallpapers/RoDaglar/metadata.json",
    "usr/share/wallpapers/RoDaglar/contents/images/3840x2160.jpg",
    "usr/share/wallpapers/RoDaglar/contents/images_dark/3840x2160.jpg",
    "usr/share/wallpapers/RoAurora/metadata.json",
    "usr/share/wallpapers/RoAurora/contents/images/3840x2160.jpg",
    "usr/share/wallpapers/RoAurora/contents/images_dark/3840x2160.jpg",
    "usr/share/wallpapers/RoBulutDenizi1/metadata.json",
    "usr/share/wallpapers/RoBulutDenizi1/contents/images/3840x2160.jpg",
    "usr/share/wallpapers/RoBulutDenizi1/contents/images_dark/3840x2160.jpg",
    "usr/share/wallpapers/RoBulutDenizi2/metadata.json",
    "usr/share/wallpapers/RoBulutDenizi2/contents/images/3840x2160.jpg",
    "usr/share/wallpapers/RoBulutDenizi2/contents/images_dark/3840x2160.jpg",
    "usr/share/wallpapers/RoKagitYaylar/metadata.json",
    "usr/share/wallpapers/RoKagitYaylar/contents/images/3840x2160.jpg",
    "usr/share/wallpapers/RoKagitYaylar/contents/images_dark/3840x2160.jpg",
    "usr/share/wallpapers/RoKumul1/metadata.json",
    "usr/share/wallpapers/RoKumul1/contents/images/3840x2160.jpg",
    "usr/share/wallpapers/RoKumul1/contents/images_dark/3840x2160.jpg",
    "usr/share/wallpapers/RoKumul2/metadata.json",
    "usr/share/wallpapers/RoKumul2/contents/images/3840x2160.jpg",
    "usr/share/wallpapers/RoKumul2/contents/images_dark/3840x2160.jpg",
    "usr/share/wallpapers/RoHalkalar/metadata.json",
    "usr/share/wallpapers/RoHalkalar/contents/images/3840x2160.jpg",
    "usr/share/wallpapers/RoHalkalar/contents/images_dark/3840x2160.jpg",
    "usr/share/wallpapers/RoKuzeyIsigi1/metadata.json",
    "usr/share/wallpapers/RoKuzeyIsigi1/contents/images/3840x2160.jpg",
    "usr/share/wallpapers/RoKuzeyIsigi1/contents/images_dark/3840x2160.jpg",
    "usr/share/wallpapers/RoKuzeyIsigi2/metadata.json",
    "usr/share/wallpapers/RoKuzeyIsigi2/contents/images/3840x2160.jpg",
    "usr/share/wallpapers/RoKuzeyIsigi2/contents/images_dark/3840x2160.jpg",
    "usr/share/wallpapers/RoAyDeniz1/metadata.json",
    "usr/share/wallpapers/RoAyDeniz1/contents/images/3840x2160.jpg",
    "usr/share/wallpapers/RoAyDeniz1/contents/images_dark/3840x2160.jpg",
    "usr/share/wallpapers/RoAyDeniz2/metadata.json",
    "usr/share/wallpapers/RoAyDeniz2/contents/images/3840x2160.jpg",
    "usr/share/wallpapers/RoAyDeniz2/contents/images_dark/3840x2160.jpg",
    "usr/share/wallpapers/RoBuzSirtlari1/metadata.json",
    "usr/share/wallpapers/RoBuzSirtlari1/contents/images/3840x2160.jpg",
    "usr/share/wallpapers/RoBuzSirtlari1/contents/images_dark/3840x2160.jpg",
    "usr/share/wallpapers/RoBuzSirtlari2/metadata.json",
    "usr/share/wallpapers/RoBuzSirtlari2/contents/images/3840x2160.jpg",
    "usr/share/wallpapers/RoBuzSirtlari2/contents/images_dark/3840x2160.jpg",
    "usr/share/wallpapers/RoIsikSeritleri1/metadata.json",
    "usr/share/wallpapers/RoIsikSeritleri1/contents/images/3840x2160.jpg",
    "usr/share/wallpapers/RoIsikSeritleri1/contents/images_dark/3840x2160.jpg",
    "usr/share/wallpapers/RoIsikSeritleri2/metadata.json",
    "usr/share/wallpapers/RoIsikSeritleri2/contents/images/3840x2160.jpg",
    "usr/share/wallpapers/RoIsikSeritleri2/contents/images_dark/3840x2160.jpg",
    "usr/share/wallpapers/RoMaviSaat1/metadata.json",
    "usr/share/wallpapers/RoMaviSaat1/contents/images/3840x2160.jpg",
    "usr/share/wallpapers/RoMaviSaat1/contents/images_dark/3840x2160.jpg",
    "usr/share/wallpapers/RoMaviSaat2/metadata.json",
    "usr/share/wallpapers/RoMaviSaat2/contents/images/3840x2160.jpg",
    "usr/share/wallpapers/RoMaviSaat2/contents/images_dark/3840x2160.jpg",
    "usr/share/wallpapers/RoSisliUfuk1/metadata.json",
    "usr/share/wallpapers/RoSisliUfuk1/contents/images/3840x2160.jpg",
    "usr/share/wallpapers/RoSisliUfuk1/contents/images_dark/3840x2160.jpg",
    "usr/share/wallpapers/RoSisliUfuk2/metadata.json",
    "usr/share/wallpapers/RoSisliUfuk2/contents/images/3840x2160.jpg",
    "usr/share/wallpapers/RoSisliUfuk2/contents/images_dark/3840x2160.jpg",
    "usr/share/wallpapers/RoDuz/metadata.json",
    "usr/share/wallpapers/RoDuz/contents/images/3840x2160.jpg",
    "usr/share/wallpapers/RoDuz/contents/images_dark/3840x2160.jpg",
    *(f"usr/share/{path}" for path in _PHOTO_FILES),
    "usr/share/ro-theme/wallpapers/login.jpg",
    "usr/share/plymouth/themes/ro-theme/ro-theme.plymouth",
    "usr/lib/plasmalogin/plasmalogin.conf.d/20-ro-theme.conf",
    "usr/bin/ro-theme-diagnose",
    "usr/libexec/ro-theme/apply-dark-defaults",
    "usr/libexec/ro-theme/check-plasma-runtime",
    "usr/share/ro-theme/qml/RoTokens.qml",
    "usr/share/ro-theme/qml/org/ro/theme/qmldir",
    "usr/share/ro-theme/qml/org/ro/theme/RoTokens.qml",
    "usr/share/ro-theme/qml/org/ro/theme/RoBrand.qml",
    "usr/share/ro-theme/qml/org/ro/theme/DawnScene.qml",
    "usr/share/ro-theme/qml/org/ro/theme/RoGreeting.qml",
    "usr/share/ro-theme/qml/org/ro/theme/RoNavButton.qml",
    "usr/share/ro-theme/brand/roasd-logo.png",
    "etc/xdg/kdeglobals",
    "etc/xdg/kcmfonts",
    "etc/xdg/breezerc",
    "etc/xdg/plasmarc",
    "etc/xdg/ksplashrc",
    "etc/xdg/kscreenlockerrc",
    "etc/xdg/kwinrc",
)

# --- Masaüstü teması SVG sözleşmeleri: dosya -> zorunlu element kimlikleri ---
# Kaynak: gereksinimler/11-uretec-svg.md §7-8. Yollar tema dizinine görelidir.
_PARTS = ("topleft", "top", "topright", "left", "center", "right", "bottomleft", "bottom", "bottomright")
_HINTS = ("top", "bottom", "left", "right")


def _nine(prefix: str, hints: bool = True) -> tuple[str, ...]:
    ids = [f"{prefix}-{part}" for part in _PARTS]
    if hints:
        ids += [f"{prefix}-hint-{side}-margin" for side in _HINTS]
    return tuple(ids)


def _states(prefixes, hints: bool = True) -> tuple[str, ...]:
    return tuple(i for prefix in prefixes for i in _nine(prefix, hints))


_FRAME_IDS = (
    tuple(_PARTS)
    + tuple(f"hint-{side}-margin" for side in _HINTS)
    + ("hint-stretch-borders",)
    + tuple(f"shadow-{part}" for part in _PARTS if part != "center")
    + tuple(f"shadow-hint-{side}-margin" for side in _HINTS)
)

_FRAME_FILES = (
    "dialogs/background.svg",
    "translucent/dialogs/background.svg",
    "solid/dialogs/background.svg",
    "widgets/background.svg",
    "widgets/translucentbackground.svg",
    "widgets/panel-background.svg",
    "translucent/widgets/panel-background.svg",
    "solid/widgets/panel-background.svg",
    "widgets/tooltip.svg",
    "translucent/widgets/tooltip.svg",
    "solid/widgets/tooltip.svg",
)

_TASKS_IDS = (
    tuple(i for prefix in ("", "north-", "west-", "east-")
          for state in ("normal", "focus", "hover", "minimized", "attention", "progress")
          for i in _nine(f"{prefix}{state}", hints=False))
    + tuple(f"{prefix}normal-hint-{side}-margin" for prefix in ("", "north-", "west-", "east-") for side in _HINTS)
    + tuple(f"group-expander-{side}" for side in ("top", "bottom", "left", "right"))
)

SVG_CONTRACTS: dict[str, tuple[str, ...]] = {
    **{path: _FRAME_IDS for path in _FRAME_FILES},
    "widgets/lineedit.svg": _states(("base", "hover", "focus", "focusframe"))
                             + ("hint-focus-over-base", "hint-tile-center"),
    "widgets/button.svg": _states(("normal", "hover", "pressed", "focus",
                                   "toolbutton-hover", "toolbutton-pressed", "toolbutton-focus", "mask-normal")),
    "widgets/viewitem.svg": _states(("normal", "hover", "selected", "selected+hover")),
    "widgets/scrollbar.svg": _states(("slider", "mouseover-slider",
                                      "background-vertical", "background-horizontal"), hints=False)
                             + ("hint-scrollbar-size",),
    "widgets/checkmarks.svg": ("checkbox", "radiobutton"),
    "widgets/radiobutton.svg": ("hint-size", "normal", "shadow", "checked", "symbol", "hover", "focus"),
    "widgets/switch.svg": _states(("inactive", "active"))
                           + ("hint-bar-size", "handle", "handle-hover", "handle-pressed", "handle-focus",
                              "handle-shadow"),
    "widgets/slider.svg": _states(("groove", "groove-highlight"))
                           + ("hint-handle-size",)
                           + tuple(f"{direction}-slider-{part}" for direction in ("horizontal", "vertical")
                                   for part in ("handle", "hover", "focus", "shadow")),
    "widgets/plasmoidheading.svg": _states(("header", "footer"), hints=False),
    "widgets/tabbar.svg": _states(tuple(f"{side}-active-tab" for side in ("north", "south", "west", "east"))),
    "widgets/busywidget.svg": ("busywidget", "22-22-busywidget", "16-16-busywidget"),
    "widgets/tasks.svg": _TASKS_IDS,
    "widgets/bar_meter_horizontal.svg": _states(("bar-inactive", "bar-active")) + ("hint-bar-size",),
    "widgets/bar_meter_vertical.svg": _states(("bar-inactive", "bar-active")) + ("hint-bar-size",),
    "widgets/line.svg": ("horizontal-line", "vertical-line"),
    "widgets/frame.svg": _states(("plain", "raised", "sunken")),
    "widgets/listitem.svg": _states(("normal", "hover", "pressed", "section")) + ("separator",),
    "widgets/arrows.svg": ("down-arrow", "up-arrow", "left-arrow", "right-arrow"),
}

# Denetimde `stroke` ve hex `fill` yasağı uygulanan kontrol/gösterge dosyaları.
SVG_CONTROL_FILES: tuple[str, ...] = tuple(
    path for path in SVG_CONTRACTS if path.startswith("widgets/") and path not in _FRAME_FILES
)

# --- diagnose: kurulu dosya denetimi ---
# Her iki kurulum modunda da aranan dosyalar (hedefler {kök} ile genişletilir).
REQUIRED_FILES = (
    "{datadir}/color-schemes/RoLight.colors",
    "{datadir}/color-schemes/RoDark.colors",
    "{datadir}/plasma/desktoptheme/RoLight/metadata.json",
    "{datadir}/plasma/desktoptheme/RoLight/plasmarc",
    "{datadir}/plasma/desktoptheme/RoDark/metadata.json",
    "{datadir}/plasma/desktoptheme/RoDark/plasmarc",
    "{datadir}/plasma/look-and-feel/org.ro.light/metadata.json",
    "{datadir}/plasma/look-and-feel/org.ro.light/contents/layouts/org.kde.plasma.desktop-layout.js",
    "{datadir}/plasma/look-and-feel/org.ro.dark/metadata.json",
    "{datadir}/plasma/look-and-feel/org.ro.dark/contents/layouts/org.kde.plasma.desktop-layout.js",
    "{datadir}/wallpapers/RoDaglar/metadata.json",
    "{datadir}/wallpapers/RoDaglar/contents/images/3840x2160.jpg",
    "{datadir}/wallpapers/RoDaglar/contents/images_dark/3840x2160.jpg",
    "{datadir}/wallpapers/RoAurora/metadata.json",
    "{datadir}/wallpapers/RoAurora/contents/images/3840x2160.jpg",
    "{datadir}/wallpapers/RoAurora/contents/images_dark/3840x2160.jpg",
    "{datadir}/wallpapers/RoBulutDenizi1/metadata.json",
    "{datadir}/wallpapers/RoBulutDenizi1/contents/images/3840x2160.jpg",
    "{datadir}/wallpapers/RoBulutDenizi1/contents/images_dark/3840x2160.jpg",
    "{datadir}/wallpapers/RoBulutDenizi2/metadata.json",
    "{datadir}/wallpapers/RoBulutDenizi2/contents/images/3840x2160.jpg",
    "{datadir}/wallpapers/RoBulutDenizi2/contents/images_dark/3840x2160.jpg",
    "{datadir}/wallpapers/RoKagitYaylar/metadata.json",
    "{datadir}/wallpapers/RoKagitYaylar/contents/images/3840x2160.jpg",
    "{datadir}/wallpapers/RoKagitYaylar/contents/images_dark/3840x2160.jpg",
    "{datadir}/wallpapers/RoKumul1/metadata.json",
    "{datadir}/wallpapers/RoKumul1/contents/images/3840x2160.jpg",
    "{datadir}/wallpapers/RoKumul1/contents/images_dark/3840x2160.jpg",
    "{datadir}/wallpapers/RoKumul2/metadata.json",
    "{datadir}/wallpapers/RoKumul2/contents/images/3840x2160.jpg",
    "{datadir}/wallpapers/RoKumul2/contents/images_dark/3840x2160.jpg",
    "{datadir}/wallpapers/RoHalkalar/metadata.json",
    "{datadir}/wallpapers/RoHalkalar/contents/images/3840x2160.jpg",
    "{datadir}/wallpapers/RoHalkalar/contents/images_dark/3840x2160.jpg",
    "{datadir}/wallpapers/RoKuzeyIsigi1/metadata.json",
    "{datadir}/wallpapers/RoKuzeyIsigi1/contents/images/3840x2160.jpg",
    "{datadir}/wallpapers/RoKuzeyIsigi1/contents/images_dark/3840x2160.jpg",
    "{datadir}/wallpapers/RoKuzeyIsigi2/metadata.json",
    "{datadir}/wallpapers/RoKuzeyIsigi2/contents/images/3840x2160.jpg",
    "{datadir}/wallpapers/RoKuzeyIsigi2/contents/images_dark/3840x2160.jpg",
    "{datadir}/wallpapers/RoAyDeniz1/metadata.json",
    "{datadir}/wallpapers/RoAyDeniz1/contents/images/3840x2160.jpg",
    "{datadir}/wallpapers/RoAyDeniz1/contents/images_dark/3840x2160.jpg",
    "{datadir}/wallpapers/RoAyDeniz2/metadata.json",
    "{datadir}/wallpapers/RoAyDeniz2/contents/images/3840x2160.jpg",
    "{datadir}/wallpapers/RoAyDeniz2/contents/images_dark/3840x2160.jpg",
    "{datadir}/wallpapers/RoBuzSirtlari1/metadata.json",
    "{datadir}/wallpapers/RoBuzSirtlari1/contents/images/3840x2160.jpg",
    "{datadir}/wallpapers/RoBuzSirtlari1/contents/images_dark/3840x2160.jpg",
    "{datadir}/wallpapers/RoBuzSirtlari2/metadata.json",
    "{datadir}/wallpapers/RoBuzSirtlari2/contents/images/3840x2160.jpg",
    "{datadir}/wallpapers/RoBuzSirtlari2/contents/images_dark/3840x2160.jpg",
    "{datadir}/wallpapers/RoIsikSeritleri1/metadata.json",
    "{datadir}/wallpapers/RoIsikSeritleri1/contents/images/3840x2160.jpg",
    "{datadir}/wallpapers/RoIsikSeritleri1/contents/images_dark/3840x2160.jpg",
    "{datadir}/wallpapers/RoIsikSeritleri2/metadata.json",
    "{datadir}/wallpapers/RoIsikSeritleri2/contents/images/3840x2160.jpg",
    "{datadir}/wallpapers/RoIsikSeritleri2/contents/images_dark/3840x2160.jpg",
    "{datadir}/wallpapers/RoMaviSaat1/metadata.json",
    "{datadir}/wallpapers/RoMaviSaat1/contents/images/3840x2160.jpg",
    "{datadir}/wallpapers/RoMaviSaat1/contents/images_dark/3840x2160.jpg",
    "{datadir}/wallpapers/RoMaviSaat2/metadata.json",
    "{datadir}/wallpapers/RoMaviSaat2/contents/images/3840x2160.jpg",
    "{datadir}/wallpapers/RoMaviSaat2/contents/images_dark/3840x2160.jpg",
    "{datadir}/wallpapers/RoSisliUfuk1/metadata.json",
    "{datadir}/wallpapers/RoSisliUfuk1/contents/images/3840x2160.jpg",
    "{datadir}/wallpapers/RoSisliUfuk1/contents/images_dark/3840x2160.jpg",
    "{datadir}/wallpapers/RoSisliUfuk2/metadata.json",
    "{datadir}/wallpapers/RoSisliUfuk2/contents/images/3840x2160.jpg",
    "{datadir}/wallpapers/RoSisliUfuk2/contents/images_dark/3840x2160.jpg",
    "{datadir}/wallpapers/RoDuz/metadata.json",
    "{datadir}/wallpapers/RoDuz/contents/images/3840x2160.jpg",
    "{datadir}/wallpapers/RoDuz/contents/images_dark/3840x2160.jpg",
    *(f"{{datadir}}/{path}" for path in _PHOTO_FILES),
    "{datadir}/ro-theme/qml/RoTokens.qml",
    "{datadir}/ro-theme/qml/org/ro/theme/qmldir",
    "{datadir}/ro-theme/qml/org/ro/theme/RoTokens.qml",
    "{datadir}/ro-theme/qml/org/ro/theme/RoBrand.qml",
    "{datadir}/ro-theme/qml/org/ro/theme/DawnScene.qml",
    "{datadir}/ro-theme/qml/org/ro/theme/RoGreeting.qml",
    "{datadir}/ro-theme/qml/org/ro/theme/RoNavButton.qml",
    "{datadir}/ro-theme/brand/roasd-logo.png",
    "{datadir}/ro-aurorae/themes/RoLight/metadata.desktop",
    "{datadir}/ro-aurorae/themes/RoDark/metadata.desktop",
    "{datadir}/icons/ro-icons/index.theme",
    "{datadir}/icons/ro-icons-light/index.theme",
    "{datadir}/icons/ro-cursor/index.theme",
    "{datadir}/kwin/effects/ro-login-reveal/metadata.json",
    "{datadir}/kwin/effects/ro-window-motion/metadata.json",
    "{datadir}/kwin/effects/ro-window-motion/contents/code/main.js",
)

# Yalnız sistem kurulumunda aranan ek dosyalar.
SYSTEM_FILES = (
    "{datadir}/ro-theme/wallpapers/login.jpg",
    "{datadir}/plymouth/themes/ro-theme/ro-theme.plymouth",
    "{prefix}/lib/plasmalogin/plasmalogin.conf.d/20-ro-theme.conf",
    "{prefix}/lib/systemd/system/plasmalogin.service.d/ro-plymouth.conf",
    "{prefix}/lib/systemd/system/plasmalogin.service.d/ro-locale.conf",
    "{prefix}/lib/systemd/system/ro-plasmalogin-locale.path",
    "{prefix}/lib/systemd/system/ro-plasmalogin-locale.service",
    "{prefix}/lib/systemd/system/paths.target.wants/ro-plasmalogin-locale.path",
    "{libexecdir}/ro-theme/ro-plasmalogin-locale",
    "{bindir}/ro-theme-diagnose",
    "{libexecdir}/ro-theme/apply-dark-defaults",
    "{libexecdir}/ro-theme/check-plasma-runtime",
    "{sysconfdir}/profile.d/ro-prompt.sh",
    "{sysconfdir}/xdg/plasma-workspace/env/ro-discover-first-login.sh",
    "{sysconfdir}/xdg/plasma-workspace/env/ro-gtk-decoration-buttons.sh",
    "{sysconfdir}/xdg/plasma-workspace/env/ro-config-dirs.sh",
    "{datadir}/ro-theme/xdg/konsolerc",
    "{datadir}/kconf_update/ro-theme-aurorae-plugin.upd",
    "{datadir}/kconf_update/ro-theme-old-wallpapers.upd",
    *(f"{{sysconfdir}}/xdg/{name}" for name in XDG_FILES),
)

# Var olmaları güvenlik/bütünlük hatası sayılan yollar.
ABSENT_FILES = (
    "{datadir}/plasma/look-and-feel/org.ro.light/contents/lockscreen/LockScreen.qml",
    "{datadir}/plasma/look-and-feel/org.ro.dark/contents/lockscreen/LockScreen.qml",
    "{datadir}/plasma/desktoptheme/Ro",
    "{datadir}/plasma/look-and-feel/org.ro.global",
    # RGA-01 C: Plasma temaları kendi colors dosyasını taşımaz (sistem şeması ve vurgu rengi kullanılır)
    "{datadir}/plasma/desktoptheme/RoLight/colors",
    "{datadir}/plasma/desktoptheme/RoDark/colors",
)

# diagnose: etkin KDE yapılandırmasında karşılaştırılan anahtarlar (dosya, grup, anahtar).
KDE_KEYS = (
    ("kdeglobals", "[General]", "ColorScheme"),
    ("kdeglobals", "[KDE]", "ColorScheme"),
    ("kdeglobals", "[KDE]", "LookAndFeelPackage"),
    ("plasmarc", "[Theme]", "name"),
    ("ksplashrc", "[KSplash]", "Theme"),
    ("kscreenlockerrc", "[Greeter]", "WallpaperPlugin"),
    ("kscreenlockerrc", "[Greeter][Wallpaper][org.kde.image][General]", "Image"),
    ("kscreenlockerrc", "[Greeter][Wallpaper][org.kde.image][General]", "Blur"),
    ("kwinrc", "[org.kde.kdecoration2]", "library"),
    ("kwinrc", "[org.kde.kdecoration2]", "theme"),
)

# apply: global temanın contents/defaults dosyasından okunup oturuma yazılan anahtarlar.
APPLY_KEYS = (
    ("kdeglobals", "[General]", "ColorScheme"),
    ("kdeglobals", "[KDE]", "LookAndFeelPackage"),
    ("kdeglobals", "[Icons]", "Theme"),
    ("plasmarc", "[Theme]", "name"),
    ("ksplashrc", "[KSplash]", "Theme"),
    ("kscreenlockerrc", "[Greeter]", "WallpaperPlugin"),
    ("kscreenlockerrc", "[Greeter][Wallpaper][org.kde.image][General]", "Image"),
    ("kscreenlockerrc", "[Greeter][Wallpaper][org.kde.image][General]", "PreviewImage"),
    ("kscreenlockerrc", "[Greeter][Wallpaper][org.kde.image][General]", "Blur"),
    ("kwinrc", "[org.kde.kdecoration2]", "library"),
    ("kwinrc", "[org.kde.kdecoration2]", "theme"),
)
# apply ön uçuşunda zorunlu anahtarlar (eksikse oturum değiştirilmez).
APPLY_REQUIRED = (
    ("kdeglobals", "[General]", "ColorScheme"),
    ("kwinrc", "[org.kde.kdecoration2]", "library"),
    ("kwinrc", "[org.kde.kdecoration2]", "theme"),
)
