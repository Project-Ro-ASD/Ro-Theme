#!/usr/bin/env python3
"""TRM-08 G: Fedora'nın yeşil istemi camgöbeği olur; root, NO_COLOR ve kullanıcı rengi korunur."""
from pathlib import Path
import re
import subprocess
import unittest

RO = Path(__file__).resolve().parents[1] / "platform/shell/ro-prompt.sh"
FEDORA = Path("/etc/profile.d/bash-color-prompt.sh")


def renkler(user: str, env: dict | None = None, once: str = "") -> set[str]:
    script = (f'PS1="[\\u@\\h \\W]\\\\$ "; {once} . {FEDORA}; . {RO}; printf "%s" "${{PS1@P}}"')
    out = subprocess.run(["bash", "--norc", "--noprofile", "-ic", script], capture_output=True, text=True,
                         env={"HOME": "/tmp", "TERM": "xterm-256color", "COLORTERM": "truecolor", "USER": user,
                              **(env or {})}).stdout
    return set(re.findall(r"\x1b\[([0-9;]*)m", out)) - {"0"}


@unittest.skipUnless(FEDORA.exists(), "bash-color-prompt kurulu değil")
class Prompt(unittest.TestCase):
    def test_kullanici_camgobegi(self):
        self.assertEqual(renkler("ro"), {"36"})

    def test_root_mor_kalir(self):
        self.assertEqual(renkler("root"), {"35"})

    def test_no_color_renksiz(self):
        self.assertNotIn("36", renkler("ro", {"NO_COLOR": "1"}))

    def test_kullanicinin_rengi_korunur(self):
        self.assertEqual(renkler("ro", once="PROMPT_COLOR=33;"), {"33"})


if __name__ == "__main__":
    unittest.main()
