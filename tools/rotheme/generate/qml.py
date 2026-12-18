"""`dist/qml/RoTokens.qml` ve `org.ro.theme` modülünün üretilen dosyaları (gereksinimler/13 §5, PSU-05/06)."""
from __future__ import annotations

HEADER = """// SPDX-FileCopyrightText: Project Ro-ASD
// SPDX-License-Identifier: GPL-3.0-or-later
pragma Singleton
import QtCore
import QtQuick
import org.kde.kirigami as Kirigami

// Ro tasarım token'ları (QML). ./ro generate tarafından core/tokens'tan ÜRETİLİR, elle düzenlenmez.
// WGT-02: ro-theme paketi bu dosyayı /usr/share/ro-theme/qml/RoTokens.qml olarak kurar. ro-widgets derlenirken
// oradan alır (elle kopyalama yok, TOK-16); widget qmldir: singleton RoTokens 1.0 RoTokens.qml
// PSU-05: aynı içerik org.ro.theme modülünde de kurulur (/usr/share/ro-theme/qml/org/ro/theme/RoTokens.qml);
// paket mimariden bağımsız olduğu için dizin içe aktarımı kullanılır:
//   import "file:///usr/share/ro-theme/qml/org/ro/theme"   ya da QML_IMPORT_PATH=/usr/share/ro-theme/qml ile import org.ro.theme
// Renkler bu dosyada yok: Kirigami.Theme kullan, böylece her renk şemasıyla uyumlu kalır. İkinci renk (arduvaz)
// da sabit değil: secondary()/tinted() Kirigami renklerinden ve vurgudan hesaplar.
// Süreler taban değerdir (ms); Plasma animasyon hızı çarpanını (AnimationDurationFactor) uygulamak widget'ın işidir.
"""


def _key(name: str) -> str:
    return name[0].upper() + name[1:]


def _lines(t) -> list[str]:
    lines = [f"    readonly property real radius{_key(k)}: {v}" for k, v in t.radius.items()]
    s = t.spacing
    lines += [f"    readonly property real space{_key(k)}: {s[k]}" for k in ("xs", "sm", "md", "lg", "xl")]
    lines += [f"    readonly property real borderWidth: {s.borderWidth}",
              f"    readonly property real popupPadding: {s.popupPadding}"]
    lines += [f"    readonly property real opacity{_key(k)}: {v}"
              for k, v in t.opacity.items() if k != "shadow"]
    lines += [f"    readonly property real motion{_key(k)}: {v}"
              for k, v in t.motion.items() if k != "curve"]
    return lines


MODULE_DIR = "platform/qml/org/ro/theme"
LOGO_URL = "file:///usr/share/ro-theme/brand/roasd-logo.png"

QMLDIR = """module org.ro.theme
singleton RoTokens 1.0 RoTokens.qml
singleton RoBrand 1.0 RoBrand.qml
DawnScene 1.0 DawnScene.qml
RoGreeting 1.0 RoGreeting.qml
RoNavButton 1.0 RoNavButton.qml
"""

BRAND = """// SPDX-FileCopyrightText: Project Ro-ASD
// SPDX-License-Identifier: GPL-3.0-or-later
pragma Singleton
import QtQuick

// Ro marka bilgileri (PSU-05). ./ro generate tarafından üretilir, elle düzenlenmez.
// Sürüm VERSION dosyasından gelir; logo ro-theme paketinin kurduğu sabit yoldadır. Renk içermez.
QtObject {
    readonly property string version: "%s"
    readonly property url logo: "%s"
}
"""


# İkinci renk (arduvaz): gri yüzeyin tonu vurguya doğru kaydırılır, parlaklık aynı kalır. KDE'nin TintFactor
# hesabıyla aynı (OKLab a/b doğrusal geçiş, plasma-workspace kcms/colors/colorsapplicator.cpp tintColor); ama
# yalnız kart ve kutucuklara uygulanır, pencere/popup zemini gri kalır. Vurgu değişince kendiliğinden uyar.
SECONDARY_FN = """
    function _lin(c) { return c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4) }
    function _gam(c) { c = Math.min(1, Math.max(0, c)); return c <= 0.0031308 ? 12.92 * c : 1.055 * Math.pow(c, 1 / 2.4) - 0.055 }
    function _lab(c) {
        const r = _lin(c.r), g = _lin(c.g), b = _lin(c.b)
        const l = Math.cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b)
        const m = Math.cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b)
        const s = Math.cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b)
        return [0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
                1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
                0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s]
    }
    // Ara renk ayarı: kdeglobals [Ro] SecondaryColor = accent (vurguya uyar, varsayılan) | off (yalnız gri + vurgu)
    // | r,g,b (sabit renk, ör. adaçayı). Ro-Plasma-Setup ve Sistem Ayarları yazar; Ro-Style aynı anahtarı okur.
    // Açılışta ve tema değişince (Kirigami.Theme colorsChanged) yeniden okunur; widget popup açılışında refresh() çağırabilir.
    property string secondaryColorSetting: "accent"
    property Settings _secondaryConfig: Settings {
        location: StandardPaths.writableLocation(StandardPaths.GenericConfigLocation) + "/kdeglobals"
        category: "Ro"
    }
    function _readSecondaryColor() {
        _secondaryConfig.sync()
        const value = _secondaryConfig.value("SecondaryColor", "accent")
        // "r,g,b" QSettings'te liste olarak gelir
        const text = Array.isArray(value) ? value.join(",") : String(value)
        if (text !== secondaryColorSetting) {
            secondaryColorSetting = text
        }
    }
    function refresh() {
        _readSecondaryColor()
    }
    Component.onCompleted: _readSecondaryColor()
    property Item _themeProbe: Item {}
    property Connections _themeWatch: Connections {
        target: _themeProbe.Kirigami.Theme
        function onColorsChanged() {
            _readSecondaryColor()
        }
    }
    // tonun yönü: vurgu, ayardaki sabit renk ya da (kapalıysa) hiç
    function secondaryTarget(accent) {
        const setting = secondaryColorSetting
        if (setting === "off") {
            return null
        }
        const rgb = setting.split(",")
        if (rgb.length === 3) {
            return Qt.rgba(Number(rgb[0]) / 255, Number(rgb[1]) / 255, Number(rgb[2]) / 255, 1)
        }
        return accent
    }
    // base rengini ara renk yönüne (secondaryTarget: vurgu / sabit renk) amount kadar kaydırır (varsayılan
    // opacitySecondaryTint); ayar kapalıysa base olduğu gibi döner; alfa korunur
    function tinted(base, accent, amount) {
        const f = amount === undefined ? opacitySecondaryTint : amount
        base = Qt.lighter(base, 1.0)  // "#rrggbb" yazısını da renge çevirir
        const target = secondaryTarget(accent)
        if (target === null) {
            return base
        }
        const p = _lab(base), q = _lab(Qt.lighter(target, 1.0))
        const L = p[0], A = p[1] + (q[1] - p[1]) * f, B = p[2] + (q[2] - p[2]) * f
        const l = Math.pow(L + 0.3963377774 * A + 0.2158037573 * B, 3)
        const m = Math.pow(L - 0.1055613458 * A - 0.0638541728 * B, 3)
        const s = Math.pow(L - 0.0894841775 * A - 1.2914855480 * B, 3)
        return Qt.rgba(_gam(4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s),
                       _gam(-1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s),
                       _gam(-0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s), base.a)
    }
    // ikinci renk yüzeyi: zemin ile yazı rengi arasında mix kadar (kart için opacityMixCard), sonra vurguya kaydırılmış
    function secondary(background, text, accent, mix) {
        const k = mix === undefined ? opacityMixCard : mix
        background = Qt.lighter(background, 1.0); text = Qt.lighter(text, 1.0)
        return tinted(Qt.rgba(background.r + (text.r - background.r) * k, background.g + (text.g - background.g) * k,
                              background.b + (text.b - background.b) * k, 1), accent)
    }"""


def _rotokens(ctx) -> str:
    return HEADER + "QtObject {\n" + "\n".join(_lines(ctx.tokens)) + "\n" + SECONDARY_FN + "\n}\n"


def outputs(ctx) -> dict[str, str]:
    tokens_qml = _rotokens(ctx)
    return {
        "dist/qml/RoTokens.qml": tokens_qml,
        f"{MODULE_DIR}/RoTokens.qml": tokens_qml,
        f"{MODULE_DIR}/RoBrand.qml": BRAND % (ctx.tokens.version, LOGO_URL),
        f"{MODULE_DIR}/qmldir": QMLDIR,
    }
