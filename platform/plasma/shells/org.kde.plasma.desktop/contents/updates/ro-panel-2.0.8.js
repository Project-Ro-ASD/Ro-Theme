// Ro: mevcut panellerde saati Inter ve 24 saate geçirir, KDE sistem tepsisini ekler; Ro bildirimleri kuruluysa tepside onu, Ro tepsisi kuruluysa KDE tepsisinin yerine onu kullanır (her kullanıcıda bir kez çalışır).
// Otomatik üretilir (core/tokens + manifest.PANEL); elle düzenlenmez.
var ps = panels();
for (var i = 0; i < ps.length; i++) {
    var panel = ps[i];
    var clocks = panel.widgets("org.kde.plasma.digitalclock");
    var roClocks = panel.widgets("org.ro.clock");
    if (clocks.length === 0 && roClocks.length === 0) {
        continue;
    }

    // Saat: yalnız eski varsayılan yazı tipindeyse Inter SemiBold 13'e geçir.
    for (var c = 0; c < clocks.length; c++) {
        var clock = clocks[c];
        clock.currentConfigGroup = ["Appearance"];
        var fontFamily = clock.readConfig("fontFamily", "");
        if (fontFamily === "" || fontFamily === "Noto Sans SemiBold" || fontFamily === "Noto Sans") {
            clock.writeConfig("autoFontAndSize", "false");
            clock.writeConfig("fontFamily", "Inter SemiBold");
            clock.writeConfig("fontSize", "13");
        }
        // 24 saat: kullanıcı 12 saati kendisi seçtiyse (0) dokunulmaz.
        if (String(clock.readConfig("use24hFormat", "1")) === "1") {
            clock.writeConfig("use24hFormat", "2");
        }
    }

    // Ro saati kuruluysa eski KDE saatini Ro saatiyle değiştir.
    // Sondan başa: dizinler kaymasın.
    if (knownWidgetTypes.indexOf("org.ro.clock") !== -1) {
        for (var c = clocks.length - 1; c >= 0; c--) {
            var old = clocks[c];
            var oldIndex = old.index;
            var newClock = null;
            try { newClock = panel.addWidget("org.ro.clock"); } catch (e) { print("Ro: saat eklenemedi: " + e); }
            if (!newClock) {
                continue;
            }
            old.currentConfigGroup = ["Appearance"];
            newClock.currentConfigGroup = ["Appearance"];
            newClock.writeConfig("showSeconds", old.readConfig("showSeconds", "false"));
            newClock.writeConfig("autoFontAndSize", old.readConfig("autoFontAndSize", "false"));
            newClock.writeConfig("fontFamily", old.readConfig("fontFamily", ""));
            newClock.writeConfig("fontSize", old.readConfig("fontSize", ""));
            newClock.writeConfig("use24hFormat", old.readConfig("use24hFormat", "2"));
            newClock.index = oldIndex;
            old.remove();
        }
    }

    // Tepsi varsa kullanıcının kendi düzenine dokunma; yalnız Ro bildirimleri kuruluysa
    // bildirim öğesini Ro bildirimlerine çevir (KDE kimliği bilinenlerde kalır).
    // Ro tepsisinde de aynı göç yapılır.
    var trays = panel.widgets("org.kde.plasma.systemtray");
    var roTrays = panel.widgets("org.ro.systemtray");
    var notificationsKnown = knownWidgetTypes.indexOf("org.ro.notifications") !== -1;
    function migrateTrayNotifications(trayWidget) {
        if (!notificationsKnown) { return; }
        trayWidget.currentConfigGroup = ["General"];
        var trayKeys = ["extraItems", "hiddenItems", "shownItems", "knownItems"];
        for (var t = 0; t < trayKeys.length; t++) {
            var trayKey = trayKeys[t];
            var trayValue = String(trayWidget.readConfig(trayKey, ""));
            if (trayValue === "") { continue; }
            if (trayKey === "knownItems") {
                // KDE bildirim kimliği de bilinenlerde kalsın; Ro kimliği de eklensin.
                if (trayValue.indexOf("org.kde.plasma.notifications") === -1) {
                    trayValue = trayValue + ",org.kde.plasma.notifications";
                }
                if (trayValue.indexOf("org.ro.notifications") === -1) {
                    trayValue = trayValue + ",org.ro.notifications";
                }
            } else {
                trayValue = trayValue.replace(/org\.kde\.plasma\.notifications/g, "org.ro.notifications");
            }
            // Aynı öğe iki kez yazılmasın (tepsi yeni eklentiyi kendisi de ekleyebiliyor).
            trayValue = trayValue.split(",").filter(function (item, at, all) {
                return item !== "" && all.indexOf(item) === at;
            }).join(",");
            trayWidget.writeConfig(trayKey, trayValue);
        }
    }
    if (roTrays.length > 0) {
        migrateTrayNotifications(roTrays[0]);
        continue;
    }
    if (trays.length > 0) {
        migrateTrayNotifications(trays[0]);
        // Ro tepsisi kuruluysa KDE tepsisini aynı yerde, aynı ayarlarla onunla değiştir.
        // Sondan başa: dizinler kaymasın.
        if (knownWidgetTypes.indexOf("org.ro.systemtray") !== -1) {
            var copiedKeys = ["extraItems", "hiddenItems", "shownItems", "knownItems", "showAllItems",
                              "reverseIconOrder", "scaleIconsToFit", "iconSpacing"];
            for (var r = trays.length - 1; r >= 0; r--) {
                var oldTray = trays[r];
                var oldTrayIndex = oldTray.index;
                var roTray = null;
                try { roTray = panel.addWidget("org.ro.systemtray"); } catch (e) { print("Ro: tepsi eklenemedi: " + e); }
                if (!roTray) {
                    continue;
                }
                oldTray.currentConfigGroup = ["General"];
                roTray.currentConfigGroup = ["General"];
                for (var ck = 0; ck < copiedKeys.length; ck++) {
                    var copiedValue = String(oldTray.readConfig(copiedKeys[ck], ""));
                    if (copiedValue !== "") {
                        roTray.writeConfig(copiedKeys[ck], copiedValue);
                    }
                }
                roTray.index = oldTrayIndex;
                oldTray.remove();
            }
        }
        continue;
    }
    var controlCenter = knownWidgetTypes.indexOf("org.ro.controlcenter") !== -1;
    var tray = null;
    var trayId = knownWidgetTypes.indexOf("org.ro.systemtray") !== -1 ? "org.ro.systemtray" : "org.kde.plasma.systemtray";
    try { tray = panel.addWidget(trayId); } catch (e) { print("Ro: tepsi eklenemedi: " + e); }
    if (!tray && trayId !== "org.kde.plasma.systemtray") {
        try { tray = panel.addWidget("org.kde.plasma.systemtray"); } catch (e) { print("Ro: tepsi eklenemedi: " + e); }
    }
    if (!tray) {
        continue;
    }
    tray.currentConfigGroup = ["General"];
    // Bildirim öğesi: Ro bildirimleri kuruluysa onu, yoksa KDE'ninkini kullan.
    var notificationsId = knownWidgetTypes.indexOf("org.ro.notifications") !== -1 ? "org.ro.notifications" : "org.kde.plasma.notifications";
    if (controlCenter) {
        // Ağ, ses, pil… Ro Control Center'da; KDE tepsisinde yalnız uygulama simgeleri ve Ro karşılığı olmayanlar.
        // Bilinen sayılan ama açık listesinde olmayan öğeyi KDE kendiliğinden açmaz.
        tray.writeConfig("knownItems", "org.kde.kdeconnect,org.kde.kscreen,org.kde.plasma.battery,org.kde.plasma.bluetooth,org.kde.plasma.brightness,org.kde.plasma.cameraindicator,org.kde.plasma.clipboard,org.kde.plasma.devicenotifier,org.kde.plasma.dwellclicker,org.kde.plasma.keyboardindicator,org.kde.plasma.keyboardlayout,org.kde.plasma.manage-inputmethod,org.kde.plasma.mediacontroller,org.kde.plasma.networkmanagement,org.kde.plasma.notifications,org.ro.notifications,org.kde.plasma.printmanager,org.kde.plasma.vault,org.kde.plasma.volume,org.kde.plasma.weather");
        tray.writeConfig("extraItems", notificationsId + ",org.kde.plasma.mediacontroller,org.kde.plasma.printmanager,org.kde.plasma.keyboardindicator,org.kde.plasma.cameraindicator,org.kde.plasma.dwellclicker,org.kde.plasma.weather");
        tray.writeConfig("hiddenItems", notificationsId);
    } else {
        // Ro bildirimleri kuruluysa KDE bildirim öğesini de bilinenlerde tut,
        // ama sadece Ro bildirimini extraItems'a ekle (KDE sadece bilinen+ekstra öğeleri açar).
        if (notificationsId === "org.ro.notifications") {
            tray.writeConfig("knownItems", "org.kde.plasma.notifications,org.ro.notifications");
            tray.writeConfig("extraItems", "org.ro.notifications");
        }
        tray.writeConfig("shownItems", "org.kde.plasma.networkmanagement,org.kde.plasma.bluetooth,org.kde.plasma.volume," + notificationsId + ",org.kde.plasma.battery");
    }
    tray.writeConfig("reverseIconOrder", "true");
    tray.writeConfig("scaleIconsToFit", "false");

    // Tepsiyi Control Center'ın (yoksa saatin) yerine koy; o ve sonrası bir sağa kayar.
    // AppletOrder yazılmaz: Plasma kapanırken çalışan panelin sırasını üstüne yazıyor.
    var target = -1;
    var ids = panel.widgetIds;
    for (var k = 0; k < ids.length; k++) {
        var w = panel.widgetById(ids[k]);
        if (w.type === "org.ro.controlcenter" || (target === -1 && (w.type === "org.kde.plasma.digitalclock" || w.type === "org.ro.clock"))) {
            target = w.index;
        }
    }
    if (target >= 0) {
        tray.index = target;
    }
}

// Birleşik tepsi (TEP-15): Ro tepsisi olan panelde Control Center tepsinin içine alınır,
// panelde ayrı duran Control Center kaldırılır.
if (knownWidgetTypes.indexOf("org.ro.controlcenter") !== -1) {
    var ccPanels = panels();
    for (var cp = 0; cp < ccPanels.length; cp++) {
        var ccPanel = ccPanels[cp];
        var ccTrays = ccPanel.widgets("org.ro.systemtray");
        if (ccTrays.length === 0) {
            continue;
        }
        var ccTray = ccTrays[0];
    ccTray.currentConfigGroup = ["General"];
    var ccKeys = ["extraItems", "knownItems"];
    for (var ckk = 0; ckk < ccKeys.length; ckk++) {
        var ccItems = String(ccTray.readConfig(ccKeys[ckk], "")).split(",").filter(function (item) { return item !== ""; });
        if (ccItems.indexOf("org.ro.controlcenter") === -1) {
            ccItems.push("org.ro.controlcenter");
        }
        ccTray.writeConfig(ccKeys[ckk], ccItems.join(","));
    }
        var standalone = ccPanel.widgets("org.ro.controlcenter");
        for (var sc = 0; sc < standalone.length; sc++) {
            standalone[sc].remove();
        }
    }
}
