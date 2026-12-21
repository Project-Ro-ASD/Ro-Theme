import re
import unittest

from tests.helpers import ROOT
from rotheme import generate, manifest, tokens


class LayoutTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ctx = generate.Context(tokens.load(ROOT), ROOT)
        cls.t = cls.ctx.tokens
        cls.files = generate.collect(cls.ctx, ("layout",))
        cls.template = (f"platform/plasma/layout-templates/{manifest.LAYOUT_TEMPLATE}"
                        "/contents/layout.js")
        cls.global_layouts = [
            f"platform/plasma/look-and-feel/{manifest.THEMES[theme][1]}"
            "/contents/layouts/org.kde.plasma.desktop-layout.js"
            for theme in ("light", "dark")
        ]

    def test_uc_js_dosyasi_uretilir(self):
        self.assertEqual(len([p for p in self.files if p.endswith(".js")]), 6)
        upd = self.files["platform/plasma/shells/org.kde.plasma.desktop/contents/updates/ro-peek-desktop.js"]
        upd = upd.decode() if isinstance(upd, bytes) else upd
        self.assertIn("org.kde.plasma.showdesktop", upd)
        self.assertNotIn(".remove()", upd)   # mevcut panellere dokunur, silmez
        self.assertIn(self.template, self.files)
        for path in self.global_layouts:
            self.assertIn(path, self.files)

    def test_firefox_yalniz_kuruluysa_sabitlenir(self):
        expected = ('"applications:org.kde.dolphin.desktop"', '"applications:org.kde.konsole.desktop"',
                    'applicationExists("org.mozilla.firefox.desktop") ? "applications:org.mozilla.firefox.desktop" : ""',
                    '"applications:systemsettings.desktop"')
        for path in (self.template, *self.global_layouts):
            with self.subTest(path=path):
                text = self.files[path].decode()
                block = re.search(r"var launchers = \[(.*?)\];", text, re.S).group(1)
                self.assertEqual(tuple(e.strip() for e in block.split(",\n")), expected)
                self.assertIn('launchers.filter(function (l) { return l !== ""; }).join(",")', text)

    def test_sablon_panel_silmez(self):
        text = self.files[self.template].decode()
        self.assertNotIn(".remove()", text)

    def test_global_temalar_panelleri_siler_ve_duvar_kagidi_ayarlar(self):
        for path in self.global_layouts:
            text = self.files[path].decode()
            self.assertIn(".remove()", text)
            self.assertIn("org.kde.image", text)
            self.assertIn('writeConfig("Image"', text)

    def test_panel_yuksekligi_ve_icontasks(self):
        for path in (self.template, *self.global_layouts):
            text = self.files[path].decode()
            self.assertIn(f"bar.height = {self.t.spacing.panelHeight}", text)
            self.assertEqual(text.count("bar.height"), 1)
            self.assertIn("org.kde.plasma.icontasks", text)

    # ro-peek-desktop.js panel niteliği - hem KDE saati hem Ro saati ile nitelenir.
    def test_bug_a_peek_desktop_panel_niteligi_ro_saati_ile_de_calisir(self):
        upd = self.files["platform/plasma/shells/org.kde.plasma.desktop/contents/updates/ro-peek-desktop.js"]
        upd = upd.decode() if isinstance(upd, bytes) else upd
        self.assertIn('types.indexOf("org.kde.plasma.digitalclock") === -1', upd)
        self.assertIn('types.indexOf("org.ro.clock") === -1', upd)
        self.assertIn('&&', upd)  # her iki kontrol de var


if __name__ == "__main__":
    unittest.main()


class ControlCenterTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        ctx = generate.Context(tokens.load(ROOT), ROOT)
        cls.text = generate.collect(ctx, ("layout",))[
            f"platform/plasma/layout-templates/{manifest.LAYOUT_TEMPLATE}/contents/layout.js"].decode()

    def test_kuruluysa_eklenir_yoksa_kde_tepsisi_eskisi_gibi(self):
        self.assertIn('knownWidgetTypes.indexOf("org.ro.controlcenter")', self.text)
        self.assertIn('safeAdd(bar, "org.ro.controlcenter")', self.text)
        self.assertIn('writeConfig("shownItems"', self.text)   # Control Center yoksa

    def test_karsiladigi_ogeler_kde_tepsisinde_kapali(self):
        p = manifest.PANEL
        enabled = set(p["cc_tray_enabled"])
        self.assertTrue(enabled <= set(p["cc_tray_known"]))
        for item in ("org.kde.plasma.networkmanagement", "org.kde.plasma.volume", "org.kde.plasma.battery",
                     "org.kde.plasma.clipboard", "org.kde.plasma.bluetooth"):
            self.assertIn(item, p["cc_tray_known"])
            self.assertNotIn(item, enabled)

    def test_bildirim_ogesi_yuklu_ama_gizli(self):
        # Balonları KDE'nin bildirim öğesi çizer; kapatılırsa bildirim görünmez.
        self.assertIn("org.kde.plasma.notifications", manifest.PANEL["cc_tray_enabled"])
        self.assertIn("org.kde.plasma.notifications", manifest.PANEL["cc_tray_hidden"])


class PanelUpdateScriptTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        ctx = generate.Context(tokens.load(ROOT), ROOT)
        cls.files = generate.collect(ctx, ("layout",))
        cls.path = "platform/plasma/shells/org.kde.plasma.desktop/contents/updates/ro-panel-2.0.8.js"
        cls.text = cls.files[cls.path].decode()
        cls.template = cls.files[
            f"platform/plasma/layout-templates/{manifest.LAYOUT_TEMPLATE}/contents/layout.js"].decode()

    def test_saat_yazitipi_eski_yazitipi_kontroluyle_gecer(self):
        self.assertIn('clock.readConfig("fontFamily", "")', self.text)
        for old in ('""', '"Noto Sans SemiBold"', '"Noto Sans"'):
            self.assertIn(old, self.text)
        self.assertIn('clock.writeConfig("autoFontAndSize", "false")', self.text)
        self.assertIn('clock.writeConfig("fontFamily", "Inter SemiBold")', self.text)
        self.assertIn('clock.writeConfig("fontSize", "13")', self.text)

    def test_saat_24_saate_gecer(self):
        self.assertIn('String(clock.readConfig("use24hFormat", "1")) === "1"', self.text)
        self.assertIn('clock.writeConfig("use24hFormat", "2")', self.text)

    def test_tepsi_yalniz_yoksa_eklenir(self):
        self.assertIn('panel.widgets("org.kde.plasma.systemtray")', self.text)
        self.assertIn("trays.length > 0", self.text)
        self.assertIn('panel.addWidget("org.kde.plasma.systemtray")', self.text)
        self.assertIn("catch (e)", self.text)

    def test_tepsi_control_center_onune_tasinir(self):
        self.assertIn('w.type === "org.ro.controlcenter"', self.text)
        self.assertIn("tray.index = target;", self.text)
        self.assertNotIn('writeConfig("AppletOrder"', self.text)

    def test_tepsi_ayarlari_sablonla_ayni(self):
        def value(text, key):
            match = re.search(rf'\.writeConfig\("{key}", (.+?)\);', text)
            self.assertIsNotNone(match, key)
            return match.group(1)

        for key in ("knownItems", "extraItems", "hiddenItems", "shownItems"):
            self.assertEqual(value(self.template, key), value(self.text, key))

    # Ro tepsisinde de bildirim göçü uygulanır.
    def test_bug_b_ro_tepsisinde_bildirim_gocu_uygulanir(self):
        self.assertIn('function migrateTrayNotifications(trayWidget)', self.text)
        self.assertIn('migrateTrayNotifications(roTrays[0])', self.text)
        # Sadece org.ro.notifications biliniyorsa çalışır.
        self.assertIn('notificationsKnown = knownWidgetTypes.indexOf("org.ro.notifications") !== -1', self.text)


class NotificationsWidgetTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        ctx = generate.Context(tokens.load(ROOT), ROOT)
        cls.files = generate.collect(ctx, ("layout",))
        cls.template = cls.files[
            f"platform/plasma/layout-templates/{manifest.LAYOUT_TEMPLATE}/contents/layout.js"].decode()
        cls.path = "platform/plasma/shells/org.kde.plasma.desktop/contents/updates/ro-panel-2.0.8.js"
        cls.text = cls.files[cls.path].decode()

    def test_bildirim_secimi_known_widget_types_ile_yapilir(self):
        expected = ('var notificationsId = knownWidgetTypes.indexOf("org.ro.notifications") !== -1 '
                    '? "org.ro.notifications" : "org.kde.plasma.notifications";')
        for text in (self.template, self.text):
            self.assertIn(expected, text)
            self.assertNotIn('addWidget("org.ro.notifications")', text)
            self.assertNotIn('safeAdd(bar, "org.ro.notifications")', text)

    def test_bildirim_yoksa_kde_ogesine_duser(self):
        # notificationsId her iki betikte de KDE bildirim öğesine düşebilmeli.
        for text in (self.template, self.text):
            self.assertIn('? "org.ro.notifications" : "org.kde.plasma.notifications"', text)

    def test_bilinenlerde_iki_bildirim_kimligi_de_var(self):
        for text in (self.template, self.text):
            match = re.search(r'\.writeConfig\("knownItems", (.+?)\);', text)
            self.assertIsNotNone(match)
            self.assertIn("org.kde.plasma.notifications", match.group(1))
            self.assertIn("org.ro.notifications", match.group(1))

    def test_guncelleme_mevcut_tepside_bildirimleri_degistirir(self):
        # Artık migrateTrayNotifications fonksiyonu içinde; hem KDE hem Ro tepsisi için çalışır.
        self.assertIn('function migrateTrayNotifications(trayWidget)', self.text)
        self.assertIn('var trayKeys = ["extraItems", "hiddenItems", "shownItems", "knownItems"];', self.text)
        self.assertIn('trayWidget.readConfig(trayKey, "")', self.text)
        self.assertIn('trayWidget.writeConfig(trayKey, trayValue)', self.text)
        self.assertIn(
            'trayValue.replace(/org\\.kde\\.plasma\\.notifications/g, "org.ro.notifications")', self.text)
        self.assertIn('trayValue.indexOf("org.kde.plasma.notifications") === -1', self.text)
        self.assertIn('trayValue.indexOf("org.ro.notifications") === -1', self.text)
        # Ro tepsisi için de çağrılır.
        self.assertIn('migrateTrayNotifications(roTrays[0])', self.text)
        self.assertIn('migrateTrayNotifications(trays[0])', self.text)

    # Control Center yoksa ve Ro bildirimleri kuruluysa, KDE bildirimi knownItems'da ama extraItems'da değil.
    def test_bug_c_control_center_yoksa_kde_bildirimi_gizli_kalir(self):
        # Şablon (layout.js) ve güncelleme betiğinde else kolu (Control Center yok) test edilir.
        for text in (self.template, self.text):
            # notificationsId Ro bildirimi olduğunda...
            self.assertIn('if (notificationsId === "org.ro.notifications")', text)
            # ...knownItems her ikisini de içerir...
            self.assertIn('writeConfig("knownItems", "org.kde.plasma.notifications,org.ro.notifications")', text)
            # ...ama extraItems sadece Ro bildirimini içerir (KDE bildirimi gizli kalır).
            self.assertIn('writeConfig("extraItems", "org.ro.notifications")', text)


class ClockWidgetTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        ctx = generate.Context(tokens.load(ROOT), ROOT)
        cls.files = generate.collect(ctx, ("layout",))
        cls.template = cls.files[
            f"platform/plasma/layout-templates/{manifest.LAYOUT_TEMPLATE}/contents/layout.js"].decode()
        cls.path = "platform/plasma/shells/org.kde.plasma.desktop/contents/updates/ro-panel-2.0.8.js"
        cls.text = cls.files[cls.path].decode()

    def test_sablon_ro_saati_yalnizca_known_widget_types_ile_secer(self):
        self.assertIn(
            'var clockId = knownWidgetTypes.indexOf("org.ro.clock") !== -1 '
            '? "org.ro.clock" : "org.kde.plasma.digitalclock";', self.template)
        self.assertIn("var clock = safeAdd(bar, clockId);", self.template)
        self.assertNotIn('safeAdd(bar, "org.kde.plasma.digitalclock")', self.template)

    def test_sablon_ro_saati_ayni_gorunumu_yazar(self):
        for key in ("showDate", "showSeconds", "autoFontAndSize", "fontFamily", "fontSize", "use24hFormat"):
            self.assertIn(f'clock.writeConfig("{key}"', self.template)

    def test_guncelleme_ro_saati_biliniyorsa_eski_saati_degistirir(self):
        known = self.text.index('knownWidgetTypes.indexOf("org.ro.clock") !== -1')
        self.assertIn('panel.addWidget("org.ro.clock")', self.text)
        self.assertGreater(self.text.index('panel.addWidget("org.ro.clock")'), known)
        self.assertIn("var oldIndex = old.index;", self.text)
        self.assertIn("newClock.index = oldIndex;", self.text)
        self.assertGreater(self.text.index("old.remove();"), known)

    def test_guncelleme_bes_gorunum_anahtarini_kopyalar(self):
        for key in ("showSeconds", "autoFontAndSize", "fontFamily", "fontSize", "use24hFormat"):
            self.assertIn(f'newClock.writeConfig("{key}", old.readConfig("{key}"', self.text)

    def test_guncelleme_iki_saatten_birini_de_ro_panel_sayar(self):
        self.assertIn('panel.widgets("org.ro.clock")', self.text)
        self.assertIn("clocks.length === 0 && roClocks.length === 0", self.text)


class RoSystemTrayTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        ctx = generate.Context(tokens.load(ROOT), ROOT)
        cls.files = generate.collect(ctx, ("layout",))
        cls.template = cls.files[
            f"platform/plasma/layout-templates/{manifest.LAYOUT_TEMPLATE}/contents/layout.js"].decode()
        cls.text = cls.files[
            "platform/plasma/shells/org.kde.plasma.desktop/contents/updates/ro-panel-2.0.8.js"].decode()

    def test_ro_tepsisi_known_widget_types_ile_secilir(self):
        expected = ('knownWidgetTypes.indexOf("org.ro.systemtray") !== -1 '
                    '? "org.ro.systemtray" : "org.kde.plasma.systemtray"')
        self.assertIn(expected, self.template)
        self.assertIn(expected, self.text)
        self.assertIn("safeAdd(bar, trayId)", self.template)

    def test_ro_tepsisi_eklenemezse_kde_tepsisine_duser(self):
        self.assertIn('tray = safeAdd(bar, "org.kde.plasma.systemtray");', self.template)
        self.assertIn('tray = panel.addWidget("org.kde.plasma.systemtray");', self.text)

    def test_guncelleme_kde_tepsisini_ayarlariyla_degistirir(self):
        self.assertIn('panel.addWidget("org.ro.systemtray")', self.text)
        for key in ("extraItems", "hiddenItems", "shownItems", "knownItems"):
            self.assertIn(f'"{key}"', self.text)
        self.assertIn("roTray.index = oldTrayIndex;", self.text)
        self.assertIn("oldTray.remove();", self.text)

    def test_sablon_control_center_ro_tepsisinin_icinde(self):
        inside = self.template.index('if (controlCenter && tray && tray.type === "org.ro.systemtray") {')
        self.assertIn('ccItems.push("org.ro.controlcenter");', self.template)
        # Ayrı Control Center yalnız KDE tepsisiyle eklenir.
        self.assertGreater(self.template.index('safeAdd(bar, "org.ro.controlcenter");'), inside)
        self.assertIn('} else if (controlCenter) {', self.template)

    def test_guncelleme_control_center_tepsiye_alinir_ayrisi_kalkar(self):
        start = self.text.index('if (knownWidgetTypes.indexOf("org.ro.controlcenter") !== -1) {\n    var ccPanels')
        tail = self.text[start:]
        self.assertIn('ccPanel.widgets("org.ro.systemtray")', tail)
        self.assertIn('ccItems.push("org.ro.controlcenter");', tail)
        self.assertIn('ccTray.writeConfig(ccKeys[ckk], ccItems.join(","));', tail)
        self.assertIn('var standalone = ccPanel.widgets("org.ro.controlcenter");', tail)
        self.assertIn("standalone[sc].remove();", tail)

    def test_ro_tepsisi_varsa_panele_dokunulmaz(self):
        self.assertIn('var roTrays = panel.widgets("org.ro.systemtray");', self.text)
        # Ro tepsisi varsa bildirim göçü uygulanır, sonra continue.
        self.assertIn("if (roTrays.length > 0) {", self.text)
        self.assertIn("migrateTrayNotifications(roTrays[0]);", self.text)
        self.assertIn("continue;", self.text)


class PanelUpdate2011Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        ctx = generate.Context(tokens.load(ROOT), ROOT)
        cls.files = generate.collect(ctx, ("layout",))
        cls.path = "platform/plasma/shells/org.kde.plasma.desktop/contents/updates/ro-panel-2.0.11.js"
        cls.text = cls.files[cls.path].decode()

    def test_paketlenir(self):
        sources = [entry.src for entry in manifest.INSTALL]
        self.assertIn(self.path, sources)

    def test_yalniz_ro_tepsisi_ve_control_center_kuruluysa_tepsiye_dokunur(self):
        self.assertIn('knownWidgetTypes.indexOf("org.ro.systemtray") !== -1 && '
                      'knownWidgetTypes.indexOf("org.ro.controlcenter") !== -1', self.text)

    def test_2_0_8_den_once_calisirsa_kde_tepsisini_kendisi_cevirir(self):
        self.assertIn('panel.widgets("org.kde.plasma.systemtray")', self.text)
        self.assertIn('panel.addWidget("org.ro.systemtray")', self.text)
        self.assertIn('items.push("org.ro.controlcenter")', self.text)

    def test_ciftler_silinmez_gizlenir(self):
        self.assertIn('tray.writeConfig("hiddenItems"', self.text)
        self.assertIn('tray.writeConfig("shownItems"', self.text)
        # ▲ içine alınan öğe extraItems'tan çıkmaz (yalnız Control Center eklenir)
        self.assertNotIn("extra.splice", self.text)
        for item in ("org.kde.plasma.networkmanagement", "org.kde.plasma.volume", "org.kde.plasma.brightness"):
            self.assertIn(f'"{item}"', self.text)

    def test_kickoff_ro_baslaticiyla_ayni_yerde_degisir(self):
        self.assertIn('knownWidgetTypes.indexOf("org.ro.launcher") !== -1', self.text)
        self.assertIn('panel.widgets("org.kde.plasma.kickoff")', self.text)
        self.assertIn('panel.addWidget("org.ro.launcher")', self.text)
        self.assertIn("newLauncher.index = oldIndex;", self.text)
        self.assertLess(self.text.index('panel.addWidget("org.ro.launcher")'), self.text.index("oldLauncher.remove()"))
