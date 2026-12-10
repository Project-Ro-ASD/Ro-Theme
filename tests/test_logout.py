import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
LOOK_AND_FEEL = ROOT / "platform/plasma/look-and-feel"


class LogoutScreenSourceTest(unittest.TestCase):
    def test_both_ro_themes_ship_the_logout_screen(self):
        for mode in ("light", "dark"):
            logout = LOOK_AND_FEEL / f"org.ro.{mode}" / "contents/logout"
            self.assertTrue((logout / "Logout.qml").is_file())
            self.assertTrue((logout / "LogoutButton.qml").is_file())
            self.assertTrue((logout / "timer.js").is_file())

    def test_logout_keeps_plasma_session_contract(self):
        qml = (LOOK_AND_FEEL / "org.ro.dark/contents/logout/Logout.qml").read_text()
        for signal in (
            "logoutRequested",
            "haltRequested",
            "suspendRequested",
            "rebootRequested",
            "cancelRequested",
        ):
            self.assertIn(f"signal {signal}", qml)
        self.assertIn('shortcut: "Escape"', qml)
        self.assertIn("AutoTriggerTimer.addCancelAutoTriggerCallback", qml)
        self.assertIn("root.cancelRequested()", qml)
        self.assertIn("property real timeout: 30", qml)
        self.assertIn("Canvas", qml)
        self.assertIn("countdownArc", qml)

    def test_buttons_are_keyboard_and_screen_reader_friendly(self):
        button = (LOOK_AND_FEEL / "org.ro.dark/contents/logout/LogoutButton.qml").read_text()
        self.assertIn("Accessible.role: Accessible.Button", button)
        self.assertIn("Accessible.name: text", button)
        self.assertIn("Keys.onPressed", button)
        self.assertIn("KeyNavigation", (LOOK_AND_FEEL / "org.ro.dark/contents/logout/Logout.qml").read_text())

    def test_light_and_dark_use_the_same_session_logic(self):
        for name in ("Logout.qml", "LogoutButton.qml", "timer.js"):
            light = (LOOK_AND_FEEL / f"org.ro.light/contents/logout/{name}").read_text()
            dark = (LOOK_AND_FEEL / f"org.ro.dark/contents/logout/{name}").read_text()
            self.assertEqual(light, dark)


if __name__ == "__main__":
    unittest.main()
