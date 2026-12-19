"""GRUB önyükleme teması `theme.txt` (gereksinimler/14 §6)."""
from __future__ import annotations

HEADER = """# Ro GRUB teması. ./ro generate tarafından üretilir (24 · GRUB-01..04); renkler core/tokens'dan.
# Arka plan: yapay zekâ üretimi, tepeler ve ay (bg.jpg). Menüde panel yok; seçili satır yarı saydam vurgu hapı.
"""


def outputs(ctx) -> dict[str, str]:
    d = ctx.tokens.dark
    text = f'''title-text: ""
desktop-color: "{d.bootBackground}"
desktop-image: "bg.jpg"
desktop-image-scale-method: "stretch"
terminal-font: "Noto Sans Regular 16"
# Enter'dan sonra GRUB metin terminaline geçer; alan tanımlı değilse ekranın ortasında siyah bir dikdörtgen çizer.
# Tam ekran ve çerçevesiz: sessiz açılışta ekran siyaha döner (varsayılan GRUB gibi), Plymouth'a kesintisiz geçilir.
terminal-left: "0"
terminal-top: "0"
terminal-width: "100%"
terminal-height: "100%"
terminal-border: "0"

+ boot_menu {{
    left = 5%
    top = 28%
    width = 740
    # 8 girdi sığar (8×52); fazlası kaydırılır ve kaydırma çubuğu görünür
    height = 420
    item_font = "Noto Sans Regular 16"
    selected_item_font = "Noto Sans Regular 16"
    item_color = "{d.textSecondary}"
    selected_item_color = "{d.text}"
    item_height = 32
    item_padding = 0
    item_spacing = 20
    item_icon_space = 14
    icon_width = 32
    icon_height = 32
    item_pixmap_style = "item_*.png"
    selected_item_pixmap_style = "select_*.png"
    scrollbar = true
    scrollbar_frame = "scrollbar_frame_*.png"
    scrollbar_thumb = "scrollbar_thumb_*.png"
    # tutamak çerçevenin üstüne biner; yoksa GRUB kenar paylarını toplayıp çubuğu çizmez
    scrollbar_thumb_overlay = true
    scrollbar_width = 5
    # east, menü çerçeve görselinin sağ payına çizer; çerçeve görseli olmadığından center
    scrollbar_slice = "center"
    scrollbar_left_pad = 16
    scrollbar_right_pad = 0
    scrollbar_top_pad = 0
    scrollbar_bottom_pad = 0
}}

+ label {{
    left = 5%
    top = 100%-60
    width = 60%
    height = 24
    font = "Noto Sans Regular 16"
    color = "{d.textSecondary}"
    text = "Enter: boot     E: edit     C: command line"
}}
'''
    return {"platform/grub/ro/theme.txt": HEADER + text}
