"""Panel düzeni betikleri ve şablon üstverisi (gereksinimler/13 §4)."""
from __future__ import annotations

import json

from .. import manifest

HEADER = "// Ro panel düzeni — otomatik üretilir (core/tokens + manifest.PANEL); elle düzenlenmez.\n"

SAFE_ADD = """function safeAdd(panel, id) {
    try {
        return panel.addWidget(id);
    } catch (e) {
        print("Ro layout: could not add " + id + ": " + e);
        return null;
    }
}
"""


def _tray_items(items: tuple[str, ...], keep_both: bool = False) -> str:
    """Tepsi öğelerini JS ifadesine çevirir; bildirim öğesi çalışma zamanında seçilir."""
    p = manifest.PANEL
    kde_notifications = "org.kde.plasma.notifications"
    ro_notifications = p["notifications"]
    if keep_both:
        # KDE kimliği de listede kalır: kurulu ama açık listesinde olmayan öğe kendiliğinden açılmaz.
        listed = []
        for item in items:
            listed.append(item)
            if item == kde_notifications and ro_notifications not in items:
                listed.append(ro_notifications)
        return '"' + ",".join(listed) + '"'

    # Bildirim öğesini notificationsId'ye böl; virgülleri komşu parçalara ekle.
    segments: list[tuple[str, str]] = []
    literal: list[str] = []
    for item in items:
        if item == kde_notifications:
            if literal:
                segments.append(("lit", ",".join(literal)))
                literal = []
            segments.append(("var", ""))
        else:
            literal.append(item)
    if literal:
        segments.append(("lit", ",".join(literal)))

    parts = []
    for index, (kind, text) in enumerate(segments):
        if kind == "var":
            parts.append("notificationsId")
            continue
        if index > 0:
            text = "," + text
        if index + 1 < len(segments):
            text = text + ","
        parts.append('"' + text + '"')
    return " + ".join(parts)


def _tray_config(tray: str, control_center: str) -> str:
    """Şablon ve güncelleme betiğinin paylaştığı KDE tepsi ayarları."""
    p = manifest.PANEL
    cc_known = _tray_items(p["cc_tray_known"], keep_both=True)
    cc_enabled = _tray_items(p["cc_tray_enabled"])
    cc_hidden = _tray_items(p["cc_tray_hidden"])
    shown = _tray_items(p["tray_items"])
    ro_notifications = p["notifications"]
    kde_notifications = "org.kde.plasma.notifications"
    return f"""    {tray}.currentConfigGroup = ["General"];
    // Bildirim öğesi: Ro bildirimleri kuruluysa onu, yoksa KDE'ninkini kullan.
    var notificationsId = knownWidgetTypes.indexOf("{ro_notifications}") !== -1 ? "{ro_notifications}" : "{kde_notifications}";
    if ({control_center}) {{
        // Ağ, ses, pil… Ro Control Center'da; KDE tepsisinde yalnız uygulama simgeleri ve Ro karşılığı olmayanlar.
        // Bilinen sayılan ama açık listesinde olmayan öğeyi KDE kendiliğinden açmaz.
        {tray}.writeConfig("knownItems", {cc_known});
        {tray}.writeConfig("extraItems", {cc_enabled});
        {tray}.writeConfig("hiddenItems", {cc_hidden});
    }} else {{
        // Ro bildirimleri kuruluysa KDE bildirim öğesini de bilinenlerde tut,
        // ama sadece Ro bildirimini extraItems'a ekle (KDE sadece bilinen+ekstra öğeleri açar).
        if (notificationsId === "{ro_notifications}") {{
            {tray}.writeConfig("knownItems", "{kde_notifications},{ro_notifications}");
            {tray}.writeConfig("extraItems", "{ro_notifications}");
        }}
        {tray}.writeConfig("shownItems", {shown});
    }}
    {tray}.writeConfig("reverseIconOrder", "true");
    {tray}.writeConfig("scaleIconsToFit", "false");
"""


def _cc_into_tray(tray: str, cc: str) -> str:
    """Birleşik tepsi (TEP-15): Control Center Ro tepsisinin öğesi olur; ok ve simgeler tek popup açar."""
    return f"""    {tray}.currentConfigGroup = ["General"];
    var ccKeys = ["extraItems", "knownItems"];
    for (var ckk = 0; ckk < ccKeys.length; ckk++) {{
        var ccItems = String({tray}.readConfig(ccKeys[ckk], "")).split(",").filter(function (item) {{ return item !== ""; }});
        if (ccItems.indexOf("{cc}") === -1) {{
            ccItems.push("{cc}");
        }}
        {tray}.writeConfig(ccKeys[ckk], ccItems.join(","));
    }}
"""


def _clock_font(t) -> tuple[str, str]:
    clock = t.fonts.panelClock
    return f"{clock.family} {clock.styleName}", str(clock.pointSize)


def _panel(t) -> str:
    p = manifest.PANEL
    launcher, fallback = p["launcher"]
    launchers = ",\n        ".join(
        f'applicationExists("{d}") ? "applications:{d}" : ""' if d in p["task_launchers_optional"]
        else f'"applications:{d}"' for d in p["task_launchers"])
    cc = p["control_center"]
    ro_tray, kde_tray = p["tray"]
    clock_family, clock_size = _clock_font(t)
    height = t.spacing.panelHeight
    peek, peek_icon = p["peek"], p["peek_icon"]
    return f"""
var bar = new Panel();
bar.location = "{p['location']}";
bar.height = {height};
bar.hiding = "{p['hiding']}";
try {{ bar.floating = {str(p['floating']).lower()}; }} catch (e) {{}}

var launcherId = knownWidgetTypes.indexOf("{launcher}") !== -1 ? "{launcher}" : "{fallback}";
var launcher = safeAdd(bar, launcherId);
if (!launcher) {{
    launcher = safeAdd(bar, "{fallback}");
}}
if (launcher && launcher.type !== "{launcher}") {{
    launcher.currentConfigGroup = ["General"];
    launcher.writeConfig("icon", "{p['launcher_icon']}");
}}

safeAdd(bar, "org.kde.plasma.panelspacer");

var tasks = safeAdd(bar, "org.kde.plasma.icontasks");
if (tasks) {{
    tasks.currentConfigGroup = ["General"];
    var launchers = [
        {launchers}
    ];
    tasks.writeConfig("launchers", launchers.filter(function (l) {{ return l !== ""; }}).join(","));
    tasks.writeConfig("showOnlyCurrentScreen", "true");
    tasks.writeConfig("showOnlyCurrentDesktop", "false");
    tasks.writeConfig("groupingStrategy", "1");
    tasks.writeConfig("sortingStrategy", "1");
    tasks.writeConfig("highlightWindows", "true");
}}

safeAdd(bar, "org.kde.plasma.panelspacer");

var controlCenter = knownWidgetTypes.indexOf("{cc}") !== -1;
var trayId = knownWidgetTypes.indexOf("{ro_tray}") !== -1 ? "{ro_tray}" : "{kde_tray}";
var tray = safeAdd(bar, trayId);
if (!tray && trayId !== "{kde_tray}") {{
    tray = safeAdd(bar, "{kde_tray}");
}}
if (tray) {{
{_tray_config("tray", "controlCenter")}}}

// Ro tepsisinde Control Center tepsinin içindedir; KDE tepsisiyle yanında ayrı durur.
if (controlCenter && tray && tray.type === "{ro_tray}") {{
{_cc_into_tray("tray", cc)}}} else if (controlCenter) {{
    safeAdd(bar, "{cc}");
}}

var clockId = knownWidgetTypes.indexOf("org.ro.clock") !== -1 ? "org.ro.clock" : "org.kde.plasma.digitalclock";
var clock = safeAdd(bar, clockId);
if (clock) {{
    clock.currentConfigGroup = ["Appearance"];
    clock.writeConfig("showDate", "false");
    clock.writeConfig("showSeconds", "false");
    clock.writeConfig("autoFontAndSize", "false");
    clock.writeConfig("fontFamily", "{clock_family}");
    clock.writeConfig("fontSize", "{clock_size}");
    // 2 = her dilde 24 saat (0 = 12 saat, 1 = dile göre; en_US'de 12 saat çıkıyordu).
    clock.writeConfig("use24hFormat", "2");
}}

// Masaüstüne göz at: saatin sağında. Simgesi açıkça verilir; ro-icons'taki klasör biçimli
// user-desktop simgesine düşmesin diye Papirus'un show-desktop simgesi kullanılır.
var peek = safeAdd(bar, "{peek}");
if (peek) {{
    peek.currentConfigGroup = ["General"];
    peek.writeConfig("icon", "{peek_icon}");
}}
"""


def _desktop() -> str:
    package = manifest.WALLPAPER_PACKAGE
    return f"""
var wallpaperPath = "/usr/share/wallpapers/{package}";
var userWallpaperPath = userDataPath("data") + "/wallpapers/{package}";
if (!fileExists(wallpaperPath) && fileExists(userWallpaperPath)) {{
    wallpaperPath = userWallpaperPath;
}}

var ds = desktops();
for (var i = 0; i < ds.length; i++) {{
    var d = ds[i];
    d.wallpaperPlugin = "org.kde.image";
    d.currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
    d.writeConfig("Image", "file://" + wallpaperPath);
    d.writeConfig("FillMode", "2");
}}

var ps = panels();
for (var j = 0; j < ps.length; j++) {{
    ps[j].remove();
}}
"""


def _script(t, theme: str | None) -> str:
    body = _desktop() if theme else ""
    return HEADER + SAFE_ADD + body + _panel(t)


def outputs(ctx) -> dict[str, str]:
    t = ctx.tokens
    out = {f"platform/plasma/layout-templates/{manifest.LAYOUT_TEMPLATE}/contents/layout.js": _script(t, None)}
    for theme in ("light", "dark"):
        style, look, _, _ = manifest.THEMES[theme]
        out[f"platform/plasma/look-and-feel/{look}/contents/layouts/org.kde.plasma.desktop-layout.js"] = \
            _script(t, theme)
    out[UPDATE_SCRIPT] = _update_script()
    out[PANEL_UPDATE_SCRIPT] = _panel_update_script(t)
    out[PANEL_UPDATE_SCRIPT_2011] = _panel_update_script_2011()
    out[f"platform/plasma/layout-templates/{manifest.LAYOUT_TEMPLATE}/metadata.json"] = json.dumps({
        "KPlugin": {
            "Authors": [{"Name": manifest.VENDOR}],
            "Category": "Plasma Desktop Panel",
            "Description": "Ro Desktop floating bottom panel layout",
            "Description[tr]": "Ro masaüstü yüzen alt panel düzeni",
            "EnabledByDefault": True,
            "Id": manifest.LAYOUT_TEMPLATE,
            "License": "GPL-3.0-or-later",
            "Name": "Ro Desktop Panel",
            "Name[tr]": "Ro Masaüstü Paneli",
            "Version": t.version,
            "Website": manifest.URL,
        },
        "KPackageStructure": "Plasma/LayoutTemplate",
        "X-Plasma-ContainmentCategories": ["panel"],
        "X-Plasma-Shell": "plasmashell",
    }, indent=2, ensure_ascii=False) + "\n"
    return out


UPDATE_SCRIPT = "platform/plasma/shells/org.kde.plasma.desktop/contents/updates/ro-peek-desktop.js"
PANEL_UPDATE_SCRIPT = "platform/plasma/shells/org.kde.plasma.desktop/contents/updates/ro-panel-2.0.8.js"
PANEL_UPDATE_SCRIPT_2011 = "platform/plasma/shells/org.kde.plasma.desktop/contents/updates/ro-panel-2.0.11.js"

# Control Center'ın karşılığı olan KDE tepsi öğeleri: Control Center'lı Ro tepsisinde panelde değil ▲ içinde durur.
CC_COVERED_TRAY_ITEMS = (
    "org.kde.plasma.networkmanagement",
    "org.kde.plasma.volume",
    "org.kde.plasma.brightness",
    "org.kde.plasma.battery",
    "org.kde.plasma.bluetooth",
    "org.kde.plasma.clipboard",
    "org.kde.plasma.notifications",
    "org.ro.notifications",
)


def _update_script() -> str:
    """Mevcut kullanıcılar için: Plasma bu betiği her kullanıcıda bir kez çalıştırır."""
    p = manifest.PANEL
    return f"""// Ro: mevcut panellere 'Masaüstüne göz at' ekler (her kullanıcıda bir kez çalışır).
// Otomatik üretilir (manifest.PANEL); elle düzenlenmez.
var ps = panels();
for (var i = 0; i < ps.length; i++) {{
    var panel = ps[i];
    var types = panel.widgetIds.map(function (id) {{ return panel.widgetById(id).type; }});
    // Ro saatine geçmiş paneller de sayılır.
    if (types.indexOf("org.kde.plasma.digitalclock") === -1 && types.indexOf("org.ro.clock") === -1) {{
        continue;
    }}
    var peek = null;
    var found = panel.widgets("{p['peek']}");
    if (found.length > 0) {{
        peek = found[0];
    }} else {{
        try {{ peek = panel.addWidget("{p['peek']}"); }} catch (e) {{ print("Ro: eklenemedi: " + e); }}
    }}
    if (peek) {{
        peek.currentConfigGroup = ["General"];
        var icon = peek.readConfig("icon", "");
        if (icon === "" || icon === "user-desktop-symbolic" || icon === "user-desktop") {{
            peek.writeConfig("icon", "{p['peek_icon']}");
        }}
    }}
}}
"""


def _panel_update_script(t) -> str:
    """Mevcut panellere saat yazı tipini ve sistem tepsisini ekler; Ro tepsisinde Control Center tepsiye girer (her kullanıcıda bir kez)."""
    p = manifest.PANEL
    clock_family, clock_size = _clock_font(t)
    cc = p["control_center"]
    notifications = p["notifications"]
    ro_tray, kde_tray = p["tray"]
    return f"""// Ro: mevcut panellerde saati Inter ve 24 saate geçirir, KDE sistem tepsisini ekler; Ro bildirimleri kuruluysa tepside onu, Ro tepsisi kuruluysa KDE tepsisinin yerine onu kullanır (her kullanıcıda bir kez çalışır).
// Otomatik üretilir (core/tokens + manifest.PANEL); elle düzenlenmez.
var ps = panels();
for (var i = 0; i < ps.length; i++) {{
    var panel = ps[i];
    var clocks = panel.widgets("org.kde.plasma.digitalclock");
    var roClocks = panel.widgets("org.ro.clock");
    if (clocks.length === 0 && roClocks.length === 0) {{
        continue;
    }}

    // Saat: yalnız eski varsayılan yazı tipindeyse Inter SemiBold 13'e geçir.
    for (var c = 0; c < clocks.length; c++) {{
        var clock = clocks[c];
        clock.currentConfigGroup = ["Appearance"];
        var fontFamily = clock.readConfig("fontFamily", "");
        if (fontFamily === "" || fontFamily === "Noto Sans SemiBold" || fontFamily === "Noto Sans") {{
            clock.writeConfig("autoFontAndSize", "false");
            clock.writeConfig("fontFamily", "{clock_family}");
            clock.writeConfig("fontSize", "{clock_size}");
        }}
        // 24 saat: kullanıcı 12 saati kendisi seçtiyse (0) dokunulmaz.
        if (String(clock.readConfig("use24hFormat", "1")) === "1") {{
            clock.writeConfig("use24hFormat", "2");
        }}
    }}

    // Ro saati kuruluysa eski KDE saatini Ro saatiyle değiştir.
    // Sondan başa: dizinler kaymasın.
    if (knownWidgetTypes.indexOf("org.ro.clock") !== -1) {{
        for (var c = clocks.length - 1; c >= 0; c--) {{
            var old = clocks[c];
            var oldIndex = old.index;
            var newClock = null;
            try {{ newClock = panel.addWidget("org.ro.clock"); }} catch (e) {{ print("Ro: saat eklenemedi: " + e); }}
            if (!newClock) {{
                continue;
            }}
            old.currentConfigGroup = ["Appearance"];
            newClock.currentConfigGroup = ["Appearance"];
            newClock.writeConfig("showSeconds", old.readConfig("showSeconds", "false"));
            newClock.writeConfig("autoFontAndSize", old.readConfig("autoFontAndSize", "false"));
            newClock.writeConfig("fontFamily", old.readConfig("fontFamily", ""));
            newClock.writeConfig("fontSize", old.readConfig("fontSize", ""));
            newClock.writeConfig("use24hFormat", old.readConfig("use24hFormat", "2"));
            newClock.index = oldIndex;
            old.remove();
        }}
    }}

    // Tepsi varsa kullanıcının kendi düzenine dokunma; yalnız Ro bildirimleri kuruluysa
    // bildirim öğesini Ro bildirimlerine çevir (KDE kimliği bilinenlerde kalır).
    // Ro tepsisinde de aynı göç yapılır.
    var trays = panel.widgets("{kde_tray}");
    var roTrays = panel.widgets("{ro_tray}");
    var notificationsKnown = knownWidgetTypes.indexOf("{notifications}") !== -1;
    function migrateTrayNotifications(trayWidget) {{
        if (!notificationsKnown) {{ return; }}
        trayWidget.currentConfigGroup = ["General"];
        var trayKeys = ["extraItems", "hiddenItems", "shownItems", "knownItems"];
        for (var t = 0; t < trayKeys.length; t++) {{
            var trayKey = trayKeys[t];
            var trayValue = String(trayWidget.readConfig(trayKey, ""));
            if (trayValue === "") {{ continue; }}
            if (trayKey === "knownItems") {{
                // KDE bildirim kimliği de bilinenlerde kalsın; Ro kimliği de eklensin.
                if (trayValue.indexOf("org.kde.plasma.notifications") === -1) {{
                    trayValue = trayValue + ",org.kde.plasma.notifications";
                }}
                if (trayValue.indexOf("{notifications}") === -1) {{
                    trayValue = trayValue + ",{notifications}";
                }}
            }} else {{
                trayValue = trayValue.replace(/org\\.kde\\.plasma\\.notifications/g, "{notifications}");
            }}
            // Aynı öğe iki kez yazılmasın (tepsi yeni eklentiyi kendisi de ekleyebiliyor).
            trayValue = trayValue.split(",").filter(function (item, at, all) {{
                return item !== "" && all.indexOf(item) === at;
            }}).join(",");
            trayWidget.writeConfig(trayKey, trayValue);
        }}
    }}
    if (roTrays.length > 0) {{
        migrateTrayNotifications(roTrays[0]);
        continue;
    }}
    if (trays.length > 0) {{
        migrateTrayNotifications(trays[0]);
        // Ro tepsisi kuruluysa KDE tepsisini aynı yerde, aynı ayarlarla onunla değiştir.
        // Sondan başa: dizinler kaymasın.
        if (knownWidgetTypes.indexOf("{ro_tray}") !== -1) {{
            var copiedKeys = ["extraItems", "hiddenItems", "shownItems", "knownItems", "showAllItems",
                              "reverseIconOrder", "scaleIconsToFit", "iconSpacing"];
            for (var r = trays.length - 1; r >= 0; r--) {{
                var oldTray = trays[r];
                var oldTrayIndex = oldTray.index;
                var roTray = null;
                try {{ roTray = panel.addWidget("{ro_tray}"); }} catch (e) {{ print("Ro: tepsi eklenemedi: " + e); }}
                if (!roTray) {{
                    continue;
                }}
                oldTray.currentConfigGroup = ["General"];
                roTray.currentConfigGroup = ["General"];
                for (var ck = 0; ck < copiedKeys.length; ck++) {{
                    var copiedValue = String(oldTray.readConfig(copiedKeys[ck], ""));
                    if (copiedValue !== "") {{
                        roTray.writeConfig(copiedKeys[ck], copiedValue);
                    }}
                }}
                roTray.index = oldTrayIndex;
                oldTray.remove();
            }}
        }}
        continue;
    }}
    var controlCenter = knownWidgetTypes.indexOf("{cc}") !== -1;
    var tray = null;
    var trayId = knownWidgetTypes.indexOf("{ro_tray}") !== -1 ? "{ro_tray}" : "{kde_tray}";
    try {{ tray = panel.addWidget(trayId); }} catch (e) {{ print("Ro: tepsi eklenemedi: " + e); }}
    if (!tray && trayId !== "{kde_tray}") {{
        try {{ tray = panel.addWidget("{kde_tray}"); }} catch (e) {{ print("Ro: tepsi eklenemedi: " + e); }}
    }}
    if (!tray) {{
        continue;
    }}
{_tray_config("tray", "controlCenter")}
    // Tepsiyi Control Center'ın (yoksa saatin) yerine koy; o ve sonrası bir sağa kayar.
    // AppletOrder yazılmaz: Plasma kapanırken çalışan panelin sırasını üstüne yazıyor.
    var target = -1;
    var ids = panel.widgetIds;
    for (var k = 0; k < ids.length; k++) {{
        var w = panel.widgetById(ids[k]);
        if (w.type === "{cc}" || (target === -1 && (w.type === "org.kde.plasma.digitalclock" || w.type === "org.ro.clock"))) {{
            target = w.index;
        }}
    }}
    if (target >= 0) {{
        tray.index = target;
    }}
}}

// Birleşik tepsi (TEP-15): Ro tepsisi olan panelde Control Center tepsinin içine alınır,
// panelde ayrı duran Control Center kaldırılır.
if (knownWidgetTypes.indexOf("{cc}") !== -1) {{
    var ccPanels = panels();
    for (var cp = 0; cp < ccPanels.length; cp++) {{
        var ccPanel = ccPanels[cp];
        var ccTrays = ccPanel.widgets("{ro_tray}");
        if (ccTrays.length === 0) {{
            continue;
        }}
        var ccTray = ccTrays[0];
{_cc_into_tray("ccTray", cc)}        var standalone = ccPanel.widgets("{cc}");
        for (var sc = 0; sc < standalone.length; sc++) {{
            standalone[sc].remove();
        }}
    }}
}}
"""


def _panel_update_script_2011() -> str:
    """Control Center'lı Ro tepsisindeki çiftleri gizler, kickoff'u Ro Başlatıcı yapar (her kullanıcıda bir kez).

    Plasma güncelleme betiklerini sıralamaz; bu betik ro-panel-2.0.8.js'ten önce de çalışabilir. Bu yüzden KDE tepsisini
    Ro tepsisine çevirmeyi ve Control Center'ı tepsiye almayı kendisi de yapar; 2.0.8 sonra çalışırsa Ro tepsisini bulur.
    """
    p = manifest.PANEL
    launcher, fallback = p["launcher"]
    cc = p["control_center"]
    ro_tray, kde_tray = p["tray"]
    covered = ", ".join(f'"{item}"' for item in CC_COVERED_TRAY_ITEMS)
    return f"""// Ro: 2.0.8 geçişi KDE tepsisindeki öğelere dokunmadığı için Control Center'lı Ro tepsisinde ağ, ses, parlaklık… iki kez görünüyordu.
// Control Center'ın karşılığı olan KDE öğeleri panelden ▲ içine alınır, silinmez; kullanıcı tepsi ayarlarından geri açabilir.
// Ro Başlatıcı kuruluysa kickoff onunla değiştirilir; kickoff, başlatıcının "Alternatifleri Göster" menüsünde kalır.
// Plasma güncelleme betiklerini sıralamaz: ro-panel-2.0.8.js'ten önce çalışırsa KDE tepsisini Ro tepsisine kendisi çevirir
// (her kullanıcıda bir kez çalışır).
// Otomatik üretilir (manifest.PANEL); elle düzenlenmez.
var covered = [{covered}];
var trayReady = knownWidgetTypes.indexOf("{ro_tray}") !== -1 && knownWidgetTypes.indexOf("{cc}") !== -1;
var launcherKnown = knownWidgetTypes.indexOf("{launcher}") !== -1;
function splitItems(value) {{
    return String(value).split(",").filter(function (item) {{ return item !== ""; }});
}}

var ps = panels();
for (var i = 0; i < ps.length; i++) {{
    var panel = ps[i];

    if (trayReady) {{
        // KDE tepsisini aynı yerde, aynı ayarlarla Ro tepsisiyle değiştir (2.0.8 ile aynı). Sondan başa: dizinler kaymasın.
        var kdeTrays = panel.widgets("{kde_tray}");
        var copiedKeys = ["extraItems", "hiddenItems", "shownItems", "knownItems", "showAllItems",
                          "reverseIconOrder", "scaleIconsToFit", "iconSpacing"];
        for (var r = kdeTrays.length - 1; r >= 0; r--) {{
            var oldTray = kdeTrays[r];
            var oldTrayIndex = oldTray.index;
            var roTray = null;
            try {{ roTray = panel.addWidget("{ro_tray}"); }} catch (e) {{ print("Ro: tepsi eklenemedi: " + e); }}
            if (!roTray) {{
                continue;
            }}
            oldTray.currentConfigGroup = ["General"];
            roTray.currentConfigGroup = ["General"];
            for (var ck = 0; ck < copiedKeys.length; ck++) {{
                var copiedValue = String(oldTray.readConfig(copiedKeys[ck], ""));
                if (copiedValue !== "") {{
                    roTray.writeConfig(copiedKeys[ck], copiedValue);
                }}
            }}
            roTray.index = oldTrayIndex;
            oldTray.remove();
        }}

        var trays = panel.widgets("{ro_tray}");
        for (var t = 0; t < trays.length; t++) {{
            var tray = trays[t];
            tray.currentConfigGroup = ["General"];
            // Control Center tepsinin içinde (TEP-15)
            var ccKeys = ["extraItems", "knownItems"];
            for (var kk = 0; kk < ccKeys.length; kk++) {{
                var items = splitItems(tray.readConfig(ccKeys[kk], ""));
                if (items.indexOf("{cc}") === -1) {{
                    items.push("{cc}");
                }}
                tray.writeConfig(ccKeys[kk], items.join(","));
            }}
            var extra = splitItems(tray.readConfig("extraItems", ""));
            var shown = splitItems(tray.readConfig("shownItems", "")).filter(function (item) {{
                return covered.indexOf(item) === -1;
            }});
            var hidden = splitItems(tray.readConfig("hiddenItems", ""));
            for (var c = 0; c < covered.length; c++) {{
                if (extra.indexOf(covered[c]) !== -1 && hidden.indexOf(covered[c]) === -1) {{
                    hidden.push(covered[c]);
                }}
            }}
            tray.writeConfig("shownItems", shown.join(","));
            tray.writeConfig("hiddenItems", hidden.join(","));
            // Tepsi ayarı kendiliğinden yeniden okumaz; okutulmazsa çiftler ancak bir sonraki oturumda kaybolur.
            tray.reloadConfig();
        }}
        if (trays.length > 0) {{
            var standalone = panel.widgets("{cc}");
            for (var sc = 0; sc < standalone.length; sc++) {{
                standalone[sc].remove();
            }}
        }}
    }}

    // Sondan başa: dizinler kaymasın.
    if (launcherKnown) {{
        var kickoffs = panel.widgets("{fallback}");
        for (var k = kickoffs.length - 1; k >= 0; k--) {{
            var oldLauncher = kickoffs[k];
            var oldIndex = oldLauncher.index;
            var newLauncher = null;
            try {{ newLauncher = panel.addWidget("{launcher}"); }} catch (e) {{ print("Ro: başlatıcı eklenemedi: " + e); }}
            if (!newLauncher) {{
                continue;
            }}
            newLauncher.index = oldIndex;
            oldLauncher.remove();
        }}
    }}
}}
"""
