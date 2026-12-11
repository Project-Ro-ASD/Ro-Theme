# Ro-Theme 2.0.7 (WD-25): Ro Dark and Ro Light moved from Fedora's Aurorae to the org.ro.kwin.aurorae plugin.
# A kwinrc that still names the old plugin for a Ro theme would fall back to Breeze, so point it at the new one.
# kdedefaults/kwinrc is written when a global theme is applied; ~/.config/kwinrc when the user picks a decoration.
config=${XDG_CONFIG_HOME:-$HOME/.config}
for file in "$config/kwinrc" "$config/kdedefaults/kwinrc"; do
    [ -f "$file" ] || continue
    case "$(kreadconfig6 --file "$file" --group org.kde.kdecoration2 --key theme)" in
        __aurorae__svg__RoDark|__aurorae__svg__RoLight) ;;
        *) continue ;;
    esac
    case "$(kreadconfig6 --file "$file" --group org.kde.kdecoration2 --key library)" in
        org.kde.kwin.aurorae|org.kde.kwin.aurorae.v2)
            kwriteconfig6 --file "$file" --group org.kde.kdecoration2 --key library org.ro.kwin.aurorae ;;
    esac
done
