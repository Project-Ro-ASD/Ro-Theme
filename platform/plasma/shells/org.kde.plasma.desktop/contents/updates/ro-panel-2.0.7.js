// Ro: mevcut panellerde saati Inter ve 24 saate geçirir, KDE sistem tepsisini ekler (her kullanıcıda bir kez çalışır).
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

    // Tepsi yoksa ekle; varsa kullanıcının kendi düzenine dokunma.
    var trays = panel.widgets("org.kde.plasma.systemtray");
    if (trays.length > 0) {
        continue;
    }
    var controlCenter = knownWidgetTypes.indexOf("org.ro.controlcenter") !== -1;
    var tray = null;
    try { tray = panel.addWidget("org.kde.plasma.systemtray"); } catch (e) { print("Ro: tepsi eklenemedi: " + e); }
    if (!tray) {
        continue;
    }
    tray.currentConfigGroup = ["General"];
    if (controlCenter) {
        // Ağ, ses, pil… Ro Control Center'da; KDE tepsisinde yalnız uygulama simgeleri ve Ro karşılığı olmayanlar.
        // Bilinen sayılan ama açık listesinde olmayan öğeyi KDE kendiliğinden açmaz.
        tray.writeConfig("knownItems", "org.kde.kdeconnect,org.kde.kscreen,org.kde.plasma.battery,org.kde.plasma.bluetooth,org.kde.plasma.brightness,org.kde.plasma.cameraindicator,org.kde.plasma.clipboard,org.kde.plasma.devicenotifier,org.kde.plasma.dwellclicker,org.kde.plasma.keyboardindicator,org.kde.plasma.keyboardlayout,org.kde.plasma.manage-inputmethod,org.kde.plasma.mediacontroller,org.kde.plasma.networkmanagement,org.kde.plasma.notifications,org.kde.plasma.printmanager,org.kde.plasma.vault,org.kde.plasma.volume,org.kde.plasma.weather");
        tray.writeConfig("extraItems", "org.kde.plasma.notifications,org.kde.plasma.mediacontroller,org.kde.plasma.printmanager,org.kde.plasma.keyboardindicator,org.kde.plasma.cameraindicator,org.kde.plasma.dwellclicker,org.kde.plasma.weather");
        tray.writeConfig("hiddenItems", "org.kde.plasma.notifications");
    } else {
        tray.writeConfig("shownItems", "org.kde.plasma.networkmanagement,org.kde.plasma.bluetooth,org.kde.plasma.volume,org.kde.plasma.notifications,org.kde.plasma.battery");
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
