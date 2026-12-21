#!/usr/bin/env bash
# Ro GRUB teması: açma, kapatma, durum. (Ro-Theme-Docs 24 · GRUB-04)
#
# Paket yalnızca dosyaları /usr/share/grub/themes/ro altına koyar; /boot ve /etc/default/grub'a paket betiği yazmaz
# (00 §4). Temayı açmak kullanıcının kararıdır ve bu araçla yapılır:
#   sudo ro-grub-theme enable     temayı /boot/grub2/themes/ro'ya kopyalar, /etc/default/grub'a işaretli bir blok yazar,
#                                 grub.cfg'yi yeniden üretir. Tekrar çalıştırmak temayı pakettekiyle günceller.
#                                 "UEFI Firmware Settings" satırını Ro simgeli kopyayla (/etc/grub.d/30_ro-uefi-firmware)
#                                 değiştirir; Fedora'nın satırında --class yoktur, simge seçilmez.
#   sudo ro-grub-theme disable    bloğu ve kopyayı kaldırır, UEFI satırını Fedora'nınkine geri verir, grub.cfg'yi üretir.
#   ro-grub-theme status          açık mı, kopya güncel mi, UEFI satırı kimde.
# Seçenekler: --no-regenerate (grub.cfg'ye dokunma; sonra kendiniz grub2-mkconfig çalıştırın).
# Deneme için RO_GRUB_ROOT=/ön/ek kök dizini ön ekler (gerçek sisteme dokunmadan sınama).
set -euo pipefail

ROOT="${RO_GRUB_ROOT:-}"
SRC="$ROOT/usr/share/grub/themes/ro"
DEFAULTS="$ROOT/etc/default/grub"
FW_FEDORA="$ROOT/etc/grub.d/30_uefi-firmware"
FW_RO="$ROOT/etc/grub.d/30_ro-uefi-firmware"
# Sistem Ayarları > Önyükleme Ekranı'nda seçilen arka plan (Ro-KDE-SystemSettings #54); varsa temanın bg.jpg'si yerine konur.
USER_BG="$ROOT/var/lib/ro-boot-screen/background.jpg"
# Vurgu rengi modunda üretilen menü görselleri; yalnızca bu sabit listedeki ve pakette bulunan dosyalar geri konur.
USER_MENU="$ROOT/var/lib/ro-boot-screen/menu"
MENU_ART_FILES=(
  select_c.png
  select_e.png
  select_n.png
  select_ne.png
  select_nw.png
  select_s.png
  select_se.png
  select_sw.png
  select_w.png
  scrollbar_thumb_c.png
  scrollbar_thumb_e.png
  scrollbar_thumb_n.png
  scrollbar_thumb_ne.png
  scrollbar_thumb_nw.png
  scrollbar_thumb_s.png
  scrollbar_thumb_se.png
  scrollbar_thumb_sw.png
  scrollbar_thumb_w.png
  icons/ro.png
  icons/fedora.png
  icons/gnu-linux.png
  icons/linux.png
)
BEGIN='# BEGIN ro-theme (ro-grub-theme tarafından yönetilir; kaldırmak için: ro-grub-theme disable)'
END='# END ro-theme'

usage() { sed -n '2,13p' "$0" | sed 's/^# \{0,1\}//'; }

boot_dir() {
  if [[ -d "$ROOT/boot/grub2" ]]; then echo /boot/grub2; elif [[ -d "$ROOT/boot/grub" ]]; then echo /boot/grub; else echo /boot/grub2; fi
}

mkconfig_cmd() {
  if command -v grub2-mkconfig >/dev/null 2>&1; then echo grub2-mkconfig; else echo grub-mkconfig; fi
}

has_block() { [[ -f "$DEFAULTS" ]] && grep -qF "$BEGIN" "$DEFAULTS"; }

remove_block() {
  [[ -f "$DEFAULTS" ]] || return 0
  grep -qxF "$BEGIN" "$DEFAULTS" || return 0
  # Bitiş işareti yoksa awk dosyanın gerisini silerdi; dosyaya dokunmadan dur.
  if ! grep -qxF "$END" "$DEFAULTS"; then
    echo "Hata: $DEFAULTS içinde Ro bloğunun bitiş işareti yok; dosya değiştirilmedi." >&2
    return 1
  fi
  local tmp; tmp="$(mktemp)"
  awk -v b="$BEGIN" -v e="$END" '$0==b{skip=1} !skip{print} $0==e{skip=0}' "$DEFAULTS" > "$tmp"
  cat "$tmp" > "$DEFAULTS"; rm -f "$tmp"
}

regenerate() {
  local boot cfg
  boot="$(boot_dir)"; cfg="$boot/grub.cfg"
  if [[ "$REGEN" != yes ]]; then
    echo "grub.cfg yeniden üretilmedi (--no-regenerate). Sonra: sudo $(mkconfig_cmd) -o $cfg"; return 0
  fi
  "$(mkconfig_cmd)" -o "$ROOT$cfg"
}

need_root() {
  if [[ -z "$ROOT" && "$(id -u)" -ne 0 ]]; then
    echo "Bu işlem root ister: sudo ro-grub-theme $1" >&2; exit 1
  fi
}

install_uefi_entry() {
  [[ -d "$ROOT/etc/grub.d" ]] || return 0
  if [[ -x "$FW_FEDORA" ]]; then
    chmod a-x "$FW_FEDORA"
    touch "$ROOT/etc/grub.d/.ro-uefi-firmware-disabled"
  fi
  cat > "$FW_RO" <<'ROFW'
#!/usr/bin/sh
set -e

# Ro-Theme ro-grub-theme tarafından yönetilir; Fedora'nın 30_uefi-firmware satırının --class taşıyan kopyası.
# GRUB simgeyi menü satırının --class adına göre seçer (icons/<class>.png).

# Fedora betiği geri çalıştırılabilir olduysa (grub2-tools güncellemesi izni geri getirmişse) çift satır olmasın:
if [ -x /etc/grub.d/30_uefi-firmware ]; then
  exit 0
fi

echo "Adding boot menu entry for UEFI Firmware Settings (Ro) ..." >&2

cat <<EOF
if [ "\$grub_platform" = "efi" ]; then
  if [ fwsetup --is-supported ]; then
    menuentry 'UEFI Firmware Settings' --class uefi-firmware --class efi \$menuentry_id_option 'uefi-firmware' {
      fwsetup
    }
  fi
fi
EOF
ROFW
  chmod 0755 "$FW_RO"
}

remove_uefi_entry() {
  [[ -d "$ROOT/etc/grub.d" ]] || return 0
  rm -f "$FW_RO"
  if [[ -f "$ROOT/etc/grub.d/.ro-uefi-firmware-disabled" ]]; then
    if [[ -f "$FW_FEDORA" ]]; then chmod a+x "$FW_FEDORA"; fi
    rm -f "$ROOT/etc/grub.d/.ro-uefi-firmware-disabled"
  fi
}

cmd_enable() {
  need_root enable
  [[ -f "$SRC/theme.txt" ]] || { echo "Tema dosyaları yok: /usr/share/grub/themes/ro (ro-theme paketi kurulu mu?)" >&2; exit 1; }
  local boot; boot="$(boot_dir)"
  [[ -f "$DEFAULTS" ]] || { echo "/etc/default/grub yok." >&2; exit 1; }
  [[ -f "$DEFAULTS.ro-backup" ]] || cp -a "$DEFAULTS" "$DEFAULTS.ro-backup"
  rm -rf "$ROOT$boot/themes/ro"
  install -d "$ROOT$boot/themes"
  cp -a "$SRC" "$ROOT$boot/themes/ro"
  if [[ -f "$USER_BG" && ! -L "$USER_BG" ]]; then
    cp "$USER_BG" "$ROOT$boot/themes/ro/bg.jpg"
    echo "Önyükleme ekranı arka planı korundu: /var/lib/ro-boot-screen/background.jpg"
  fi
  if [[ -d "$USER_MENU" && ! -L "$USER_MENU" ]]; then
    local restored=0 rel src_file user_file
    for rel in "${MENU_ART_FILES[@]}"; do
      if [[ "$rel" == icons/* && -L "$USER_MENU/icons" ]]; then
        continue
      fi
      src_file="$SRC/$rel"
      user_file="$USER_MENU/$rel"
      if [[ -f "$src_file" && -f "$user_file" && ! -L "$user_file" ]]; then
        cp "$user_file" "$ROOT$boot/themes/ro/$rel"
        restored=$((restored + 1))
      fi
    done
    if [[ "$restored" -gt 0 ]]; then
      echo "Önyükleme ekranı menü görselleri korundu: /var/lib/ro-boot-screen/menu ($restored dosya)"
    fi
  fi
  remove_block
  {
    echo
    echo "$BEGIN"
    echo "GRUB_THEME=\"$boot/themes/ro/theme.txt\""
    echo 'GRUB_TERMINAL_OUTPUT="gfxterm"'
    echo 'GRUB_TIMEOUT_STYLE=menu'
    echo "$END"
  } >> "$DEFAULTS"
  # Fedora menüyü başarılı açılıştan sonra gizler; Ro menüsü her açılışta görünür (GRUB-01).
  if [[ -z "$ROOT" ]] && command -v grub2-editenv >/dev/null 2>&1; then
    grub2-editenv - unset menu_auto_hide 2>/dev/null || true
  fi
  install_uefi_entry
  regenerate
  echo "Ro GRUB teması açıldı. Yedek: /etc/default/grub.ro-backup"
}

cmd_disable() {
  need_root disable
  local boot; boot="$(boot_dir)"
  remove_block
  rm -rf "$ROOT$boot/themes/ro"
  remove_uefi_entry
  regenerate
  echo "Ro GRUB teması kapatıldı. (Önceki ayarlar /etc/default/grub.ro-backup içinde; blok dışındaki satırlara dokunulmadı.)"
}

cmd_status() {
  local boot; boot="$(boot_dir)"
  if has_block; then echo "Ayar: açık (/etc/default/grub içinde Ro bloğu var)"; else echo "Ayar: kapalı"; fi
  if [[ -d "$ROOT$boot/themes/ro" ]]; then
    local exclude=()
    [[ -f "$USER_BG" && ! -L "$USER_BG" ]] && exclude+=(-x bg.jpg)
    if [[ -d "$USER_MENU" && ! -L "$USER_MENU" ]]; then
      local rel
      for rel in "${MENU_ART_FILES[@]}"; do
        if [[ "$rel" == icons/* && -L "$USER_MENU/icons" ]]; then
          continue
        fi
        if [[ -f "$SRC/$rel" && -f "$USER_MENU/$rel" && ! -L "$USER_MENU/$rel" ]]; then
          exclude+=(-x "$(basename "$rel")")
        fi
      done
    fi
    if diff -rq "${exclude[@]}" "$SRC" "$ROOT$boot/themes/ro" >/dev/null 2>&1; then echo "Kopya: $boot/themes/ro, pakettekiyle aynı"
    else echo "Kopya: $boot/themes/ro, pakettekinden farklı (güncellemek için: sudo ro-grub-theme enable)"; fi
  else
    echo "Kopya: yok"
  fi
  if [[ -f "$USER_BG" ]]; then echo "Arka plan: kullanıcının seçimi (Sistem Ayarları > Önyükleme Ekranı)"; else echo "Arka plan: Ro"; fi
  if [[ -f "$FW_RO" && ! -x "$FW_FEDORA" ]]; then
    echo "UEFI satırı: Ro simgeli"
  elif [[ -x "$FW_FEDORA" ]]; then
    echo "UEFI satırı: Fedora'nın, simgesiz (güncellemek için: sudo ro-grub-theme enable)"
  else
    echo "UEFI satırı: yok"
  fi
}

REGEN=yes
ARGS=()
for a in "$@"; do
  case "$a" in
    --no-regenerate) REGEN=no ;;
    -h|--help) usage; exit 0 ;;
    *) ARGS+=("$a") ;;
  esac
done

case "${ARGS[0]:-}" in
  enable) cmd_enable ;;
  disable) cmd_disable ;;
  status) cmd_status ;;
  *) usage; exit 1 ;;
esac
