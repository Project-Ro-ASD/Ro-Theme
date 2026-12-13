// Ro: 2.0.8 geçişi KDE tepsisindeki öğelere dokunmadığı için Control Center'lı Ro tepsisinde ağ, ses, parlaklık… iki kez görünüyordu.
// Control Center'ın karşılığı olan KDE öğeleri panelden ▲ içine alınır, silinmez; kullanıcı tepsi ayarlarından geri açabilir.
// Ro Başlatıcı kuruluysa kickoff onunla değiştirilir; kickoff, başlatıcının "Alternatifleri Göster" menüsünde kalır.
// Plasma güncelleme betiklerini sıralamaz: ro-panel-2.0.8.js'ten önce çalışırsa KDE tepsisini Ro tepsisine kendisi çevirir
// (her kullanıcıda bir kez çalışır).
// Otomatik üretilir (manifest.PANEL); elle düzenlenmez.
var covered = ["org.kde.plasma.networkmanagement", "org.kde.plasma.volume", "org.kde.plasma.brightness", "org.kde.plasma.battery", "org.kde.plasma.bluetooth", "org.kde.plasma.clipboard", "org.kde.plasma.notifications", "org.ro.notifications"];
var trayReady = knownWidgetTypes.indexOf("org.ro.systemtray") !== -1 && knownWidgetTypes.indexOf("org.ro.controlcenter") !== -1;
var launcherKnown = knownWidgetTypes.indexOf("org.ro.launcher") !== -1;
function splitItems(value) {
    return String(value).split(",").filter(function (item) { return item !== ""; });
}

var ps = panels();
for (var i = 0; i < ps.length; i++) {
    var panel = ps[i];

    if (trayReady) {
        // KDE tepsisini aynı yerde, aynı ayarlarla Ro tepsisiyle değiştir (2.0.8 ile aynı). Sondan başa: dizinler kaymasın.
        var kdeTrays = panel.widgets("org.kde.plasma.systemtray");
        var copiedKeys = ["extraItems", "hiddenItems", "shownItems", "knownItems", "showAllItems",
                          "reverseIconOrder", "scaleIconsToFit", "iconSpacing"];
        for (var r = kdeTrays.length - 1; r >= 0; r--) {
            var oldTray = kdeTrays[r];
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

        var trays = panel.widgets("org.ro.systemtray");
        for (var t = 0; t < trays.length; t++) {
            var tray = trays[t];
            tray.currentConfigGroup = ["General"];
            // Control Center tepsinin içinde (TEP-15)
            var ccKeys = ["extraItems", "knownItems"];
            for (var kk = 0; kk < ccKeys.length; kk++) {
                var items = splitItems(tray.readConfig(ccKeys[kk], ""));
                if (items.indexOf("org.ro.controlcenter") === -1) {
                    items.push("org.ro.controlcenter");
                }
                tray.writeConfig(ccKeys[kk], items.join(","));
            }
            var extra = splitItems(tray.readConfig("extraItems", ""));
            var shown = splitItems(tray.readConfig("shownItems", "")).filter(function (item) {
                return covered.indexOf(item) === -1;
            });
            var hidden = splitItems(tray.readConfig("hiddenItems", ""));
            for (var c = 0; c < covered.length; c++) {
                if (extra.indexOf(covered[c]) !== -1 && hidden.indexOf(covered[c]) === -1) {
                    hidden.push(covered[c]);
                }
            }
            tray.writeConfig("shownItems", shown.join(","));
            tray.writeConfig("hiddenItems", hidden.join(","));
            // Tepsi ayarı kendiliğinden yeniden okumaz; okutulmazsa çiftler ancak bir sonraki oturumda kaybolur.
            tray.reloadConfig();
        }
        if (trays.length > 0) {
            var standalone = panel.widgets("org.ro.controlcenter");
            for (var sc = 0; sc < standalone.length; sc++) {
                standalone[sc].remove();
            }
        }
    }

    // Sondan başa: dizinler kaymasın.
    if (launcherKnown) {
        var kickoffs = panel.widgets("org.kde.plasma.kickoff");
        for (var k = kickoffs.length - 1; k >= 0; k--) {
            var oldLauncher = kickoffs[k];
            var oldIndex = oldLauncher.index;
            var newLauncher = null;
            try { newLauncher = panel.addWidget("org.ro.launcher"); } catch (e) { print("Ro: başlatıcı eklenemedi: " + e); }
            if (!newLauncher) {
                continue;
            }
            newLauncher.index = oldIndex;
            oldLauncher.remove();
        }
    }
}
