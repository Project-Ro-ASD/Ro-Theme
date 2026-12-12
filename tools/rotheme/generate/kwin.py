"""Ro pencerelerinin açılış/kapanış hareketi (KWin betik efekti).

Değerler `core/tokens/motion.json` içinden gelir; `main.js` bu modülde üretilir, elle
düzenlenmez. KWin'in kendi scale efekti kwinrc'de kapatılır ki pencereler iki kez
canlandırılmasın.
"""
from __future__ import annotations

from .. import manifest
from ..tokens import num

# KWin efektinin kullandığı JS iskeleti. Süre, ölçek, kayma ve eğri token'lardan
# yerleştirilir; burada yalnız sabit 0/1 sınırları ve API adları vardır.
TEMPLATE = """/*
 * SPDX-License-Identifier: GPL-3.0-or-later
 *
 * Ro Window Motion. Normal pencereler açılırken küçük bir ölçek + kayma ile yerine
 * oturur, kapanırken aynı hareketi geri yapar. Değerler core/tokens/motion.json'dan
 * ./ro generate ile üretilir; bu dosyayı elle düzenlemeyin.
 */
"use strict";

var OPEN_MS = __OPEN_MS__;
var CLOSE_MS = __CLOSE_MS__;
var SCALE_FROM = __SCALE_FROM__;
var SLIDE_PX = __SLIDE_PX__;
var CURVE = QEasingCurve.__CURVE__;

// KDE'nin scale efektiyle aynı dışlamalar: oturum kapatma/açılış ekranları ve Spectacle'ın bölge seçimi.
var BLACKLIST = {
    "ksmserver ksmserver": [],
    "ksmserver-logout-greeter ksmserver-logout-greeter": [],
    "ksplashqml ksplashqml": [],
    "spectacle org.kde.spectacle": ["region-editor"]
};

// Yalnız yönetilen normal pencereler ve diyaloglar. Açılır menüler, araç ipuçları,
// bildirimler, OSD'ler, masaüstü, panel/dock, tam ekran, özel pencereler ve kilit
// ekranı kendi animasyonlarını kullanır. Plasma'nın pencereleri yalnız dekorasyonluysa.
function isMotionWindow(w) {
    if (!w) {
        return false;
    }
    if (w.windowClass == "plasmashell plasmashell" || w.windowClass == "plasmashell org.kde.plasmashell") {
        return w.hasDecoration;
    }
    var tags = BLACKLIST[w.windowClass];
    if (tags && (tags.length === 0 || tags.indexOf(w.tag) !== -1)) {
        return false;
    }
    if (!w.managed || w.lockScreen || w.outline || w.popupWindow || w.fullScreen
            || w.desktopWindow || w.dock || w.specialWindow || w.splash
            || w.notification || w.criticalNotification || w.onScreenDisplay) {
        return false;
    }
    return w.normalWindow || w.dialog;
}

// Bulanıklık/kontrast efektleri hareket sırasında da uygulansın (KDE scale gibi).
function setForcedRoles(w, on) {
    w.setData(Effect.WindowForceBackgroundContrastRole, on ? true : null);
    w.setData(Effect.WindowForceBlurRole, on ? true : null);
}

// animationTime() genel animasyon hızını uygular; 0 ise animasyon istenmemiştir.
function animateMotion(w, opening) {
    var duration = animationTime(opening ? OPEN_MS : CLOSE_MS);
    if (duration <= 0) {
        return null;
    }
    setForcedRoles(w, true);
    return animate({
        window: w,
        duration: duration,
        curve: CURVE,
        animations: [
            {
                type: Effect.Scale,
                from: opening ? SCALE_FROM : 1.0,
                to: opening ? 1.0 : SCALE_FROM
            },
            {
                type: Effect.Translation,
                from: { value1: 0, value2: opening ? SLIDE_PX : 0 },
                to: { value1: 0, value2: opening ? 0 : SLIDE_PX }
            },
            {
                type: Effect.Opacity,
                from: opening ? 0.0 : 1.0,
                to: opening ? 1.0 : 0.0
            }
        ]
    });
}

effect.animationEnded.connect(function (w) {
    setForcedRoles(w, false);
});

effects.windowAdded.connect(function (w) {
    if (effects.hasActiveFullScreenEffect || !isMotionWindow(w) || !w.visible) {
        return;
    }
    // Başka bir efekt bu pencereyi zaten aldıysa karışma.
    if (effect.isGrabbed(w, Effect.WindowAddedGrabRole)) {
        return;
    }
    w.roMotionIn = animateMotion(w, true);
});

effects.windowClosed.connect(function (w) {
    if (effects.hasActiveFullScreenEffect || !isMotionWindow(w) || !w.visible || w.skipsCloseAnimation) {
        return;
    }
    if (effect.isGrabbed(w, Effect.WindowClosedGrabRole)) {
        return;
    }
    // Açılış hareketi sürerken kapanırsa önce onu bırak.
    if (w.roMotionIn) {
        cancel(w.roMotionIn);
        delete w.roMotionIn;
    }
    w.roMotionOut = animateMotion(w, false);
});

// Pencereyi sonradan başka bir efekt alırsa kendi hareketimizi bırakırız.
effects.windowDataChanged.connect(function (w, role) {
    var key = role == Effect.WindowAddedGrabRole ? "roMotionIn"
        : role == Effect.WindowClosedGrabRole ? "roMotionOut" : null;
    if (key && w[key] && effect.isGrabbed(w, role)) {
        cancel(w[key]);
        delete w[key];
        setForcedRoles(w, false);
    }
});
"""


def outputs(ctx) -> dict[str, str]:
    m = ctx.tokens.motion
    content = TEMPLATE
    for key, value in (
        ("__OPEN_MS__", num(m.windowOpenMs)),
        ("__CLOSE_MS__", num(m.windowCloseMs)),
        ("__SCALE_FROM__", num(m.scaleFrom)),
        ("__SLIDE_PX__", num(m.slidePx)),
        ("__CURVE__", m.curve),
    ):
        content = content.replace(key, value)
    return {
        f"{manifest.KWIN_EFFECTS_DIR}/{manifest.KWIN_MOTION_EFFECT}/contents/code/main.js": content,
    }
