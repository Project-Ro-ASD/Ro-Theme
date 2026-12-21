# Ro-ASD: system defaults for files another package owns.
# /etc/xdg/konsolerc belongs to konsole-part, so Ro's default (the "Ro Koyu" profile) lives in Ro's own
# directory. It goes last in XDG_CONFIG_DIRS: the user's file and /etc/xdg always win.
_ro_config_dir="/usr/share/ro-theme/xdg"
case ":${XDG_CONFIG_DIRS:=/etc/xdg}:" in
    *":$_ro_config_dir:"*) ;;
    *) XDG_CONFIG_DIRS="$XDG_CONFIG_DIRS:$_ro_config_dir" ;;
esac
export XDG_CONFIG_DIRS
unset _ro_config_dir
