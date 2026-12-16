# Ro-ASD: GTK titlebar buttons use the Ro decoration SVGs.
# kde-gtk-config looks for aurorae/themes/<Theme> only under the writable data dir, while the Ro
# themes live in /usr/share/ro-aurorae. Link just the four button SVGs per theme so KWin's Aurorae
# list does not show a duplicate; existing user files and valid links are left alone.
_ro_aurorae_sys="${RO_AURORAE_SYSTEM_DIR:-/usr/share/ro-aurorae/themes}"
_ro_aurorae_user="${XDG_DATA_HOME:-$HOME/.local/share}/aurorae/themes"
for _ro_theme in RoDark RoLight; do
    _ro_sys_dir="$_ro_aurorae_sys/$_ro_theme"
    [ -d "$_ro_sys_dir" ] || continue
    _ro_user_dir="$_ro_aurorae_user/$_ro_theme"
    mkdir -p "$_ro_user_dir" 2>/dev/null || continue
    for _ro_file in close.svg minimize.svg maximize.svg restore.svg; do
        _ro_src="$_ro_sys_dir/$_ro_file"
        _ro_dst="$_ro_user_dir/$_ro_file"
        [ -f "$_ro_src" ] || continue
        if [ -e "$_ro_dst" ]; then
            continue
        fi
        if [ -L "$_ro_dst" ]; then
            rm -f "$_ro_dst" 2>/dev/null || continue
        fi
        ln -s "$_ro_src" "$_ro_dst" 2>/dev/null || :
    done
done
unset _ro_aurorae_sys _ro_aurorae_user _ro_theme _ro_sys_dir _ro_user_dir _ro_file _ro_src _ro_dst
