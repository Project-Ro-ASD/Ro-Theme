# Ro-Theme 2.3.0: the wallpaper packages Ro, RoDark and RoLight were removed. A desktop or lock screen that still
# names one of them would lose its picture, so point it at the current default. Other wallpapers are left alone.
config=${XDG_CONFIG_HOME:-$HOME/.config}
for file in "$config/plasma-org.kde.plasma.desktop-appletsrc" "$config/kscreenlockerrc"; do
    [ -f "$file" ] || continue
    old='^(Image|PreviewImage)=((file://)?/usr/share/wallpapers/)?(Ro|RoDark|RoLight)(/.*)?$'
    single='^(Image|PreviewImage)=(file://)?/usr/share/ro-theme/wallpapers/(dark|light)\.jpg$'
    grep -qE -e "$old" -e "$single" "$file" || continue
    sed -i --follow-symlinks -E \
        -e "s#$old#\\1=file:///usr/share/wallpapers/RoKumul2/#" \
        -e "s#$single#\\1=file:///usr/share/wallpapers/RoKumul2/#" "$file"
done
