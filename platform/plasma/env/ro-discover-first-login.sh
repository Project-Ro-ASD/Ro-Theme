# Ro-ASD: Discover's update balloon waits a day on a new account's first login.
# Discover keeps the last notification time in its state file and reads it once when the notifier starts;
# with no file it notifies at once, over the welcome screens. Plasma sources this file before anything
# starts, so on a login without the file it records "now" and Discover waits its normal interval
# (RequiredNotificationInterval, one day by default). An existing file is never touched.
_ro_discover_state="${XDG_STATE_HOME:-$HOME/.local/state}/discovernotifierstaterc"
if [ ! -e "$_ro_discover_state" ] && mkdir -p "${_ro_discover_state%/*}"; then
    printf '[Global]\nLastNotificationTime=%s\n' "$(date -u +%Y,%-m,%-d,%-H,%-M,%-S,UTC)" > "$_ro_discover_state"
fi
unset _ro_discover_state
