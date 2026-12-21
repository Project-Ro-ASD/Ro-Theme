// Ro panel düzeni — otomatik üretilir (core/tokens + manifest.PANEL); elle düzenlenmez.
function safeAdd(panel, id) {
    try {
        return panel.addWidget(id);
    } catch (e) {
        print("Ro layout: could not add " + id + ": " + e);
        return null;
    }
}

var wallpaperPath = "/usr/share/wallpapers/RoKumul2";
var userWallpaperPath = userDataPath("data") + "/wallpapers/RoKumul2";
if (!fileExists(wallpaperPath) && fileExists(userWallpaperPath)) {
    wallpaperPath = userWallpaperPath;
}

var ds = desktops();
for (var i = 0; i < ds.length; i++) {
    var d = ds[i];
    d.wallpaperPlugin = "org.kde.image";
    d.currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
    d.writeConfig("Image", "file://" + wallpaperPath);
    d.writeConfig("FillMode", "2");
}

var ps = panels();
for (var j = 0; j < ps.length; j++) {
    ps[j].remove();
}

var bar = new Panel();
bar.location = "bottom";
bar.height = 56;
bar.hiding = "none";
try { bar.floating = true; } catch (e) {}

var launcherId = knownWidgetTypes.indexOf("org.ro.launcher") !== -1 ? "org.ro.launcher" : "org.kde.plasma.kickoff";
var launcher = safeAdd(bar, launcherId);
if (!launcher) {
    launcher = safeAdd(bar, "org.kde.plasma.kickoff");
}
if (launcher && launcher.type !== "org.ro.launcher") {
    launcher.currentConfigGroup = ["General"];
    launcher.writeConfig("icon", "start-here");
}

safeAdd(bar, "org.kde.plasma.panelspacer");

var tasks = safeAdd(bar, "org.kde.plasma.icontasks");
if (tasks) {
    tasks.currentConfigGroup = ["General"];
    var launchers = [
        "applications:org.kde.dolphin.desktop",
        "applications:org.kde.konsole.desktop",
        applicationExists("org.mozilla.firefox.desktop") ? "applications:org.mozilla.firefox.desktop" : "",
        "applications:systemsettings.desktop"
    ];
    tasks.writeConfig("launchers", launchers.filter(function (l) { return l !== ""; }).join(","));
    tasks.writeConfig("showOnlyCurrentScreen", "true");
    tasks.writeConfig("showOnlyCurrentDesktop", "false");
    tasks.writeConfig("groupingStrategy", "1");
    tasks.writeConfig("sortingStrategy", "1");
    tasks.writeConfig("highlightWindows", "true");
}

safeAdd(bar, "org.kde.plasma.panelspacer");

var controlCenter = knownWidgetTypes.indexOf("org.ro.controlcenter") !== -1;
var trayId = knownWidgetTypes.indexOf("org.ro.systemtray") !== -1 ? "org.ro.systemtray" : "org.kde.plasma.systemtray";
var tray = safeAdd(bar, trayId);
if (!tray && trayId !== "org.kde.plasma.systemtray") {
    tray = safeAdd(bar, "org.kde.plasma.systemtray");
}
if (tray) {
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
}

// Ro tepsisinde Control Center tepsinin içindedir; KDE tepsisiyle yanında ayrı durur.
if (controlCenter && tray && tray.type === "org.ro.systemtray") {
    tray.currentConfigGroup = ["General"];
    var ccKeys = ["extraItems", "knownItems"];
    for (var ckk = 0; ckk < ccKeys.length; ckk++) {
        var ccItems = String(tray.readConfig(ccKeys[ckk], "")).split(",").filter(function (item) { return item !== ""; });
        if (ccItems.indexOf("org.ro.controlcenter") === -1) {
            ccItems.push("org.ro.controlcenter");
        }
        tray.writeConfig(ccKeys[ckk], ccItems.join(","));
    }
} else if (controlCenter) {
    safeAdd(bar, "org.ro.controlcenter");
}

var clockId = knownWidgetTypes.indexOf("org.ro.clock") !== -1 ? "org.ro.clock" : "org.kde.plasma.digitalclock";
var clock = safeAdd(bar, clockId);
if (clock) {
    clock.currentConfigGroup = ["Appearance"];
    clock.writeConfig("showDate", "false");
    clock.writeConfig("showSeconds", "false");
    clock.writeConfig("autoFontAndSize", "false");
    clock.writeConfig("fontFamily", "Inter SemiBold");
    clock.writeConfig("fontSize", "13");
    // 2 = her dilde 24 saat (0 = 12 saat, 1 = dile göre; en_US'de 12 saat çıkıyordu).
    clock.writeConfig("use24hFormat", "2");
}

// Masaüstüne göz at: saatin sağında. Simgesi açıkça verilir; ro-icons'taki klasör biçimli
// user-desktop simgesine düşmesin diye Papirus'un show-desktop simgesi kullanılır.
var peek = safeAdd(bar, "org.kde.plasma.showdesktop");
if (peek) {
    peek.currentConfigGroup = ["General"];
    peek.writeConfig("icon", "show-desktop");
}
