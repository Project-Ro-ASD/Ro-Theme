# Logout screen comparison patch (not a release integration)

This experimental patch is based on Plasma Desktop v6.8.4, commit
`01c1dbab35ac4c89d0235ef0420924f2c8b0f6ad`, and changes only the current shell's
`Logout.qml`, `LogoutButton.qml` and `LogoutControls.qml`. `baseline.json` pins
the original file hashes. `timer.js` and `controlsowner.js` remain upstream.
Copyright and GPL-2.0-or-later headers are retained.

Unlike the abandoned global-theme implementation in PR #40, this patch applies to
`desktoppackage/contents/logout/`. It retains all upstream shell translation calls
(`plasma_shell_org.kde.plasma.desktop`), click handlers, session/update signals,
capability gates and the 30-second timeout.

## Open alternatives

- `roButtonShape`: `rounded`, `pill`, `circle`.
- `roCountdownArc`: `false` (upstream countdown text) or `true` (text plus a thin arc).

These values are preview controls, not approved settings or production defaults.
The three shapes and both countdown alternatives were captured in the actual
6.8.4 greeter in light and dark Ro palettes. The comparison uses Complementary
colors in both modes. Focus/arc colors use the Complementary focus role; geometry
and opacity come from the exported `org.ro.theme` token module.

## Apply / validate

From the exact Plasma Desktop source tree:

```sh
patch -p1 --fuzz=0 < /path/to/0001-ro-logout-options.patch
```

The complete patched source was compared byte-for-byte with the QML used in the
runtime tests. Upstream translations, signals and click handlers were compared.
`ksmserver-logout-greeter --windowed` ran on a private `dbus-run-session` /
`kwin_wayland --virtual` with the copied shell under `XDG_DATA_HOME`. The countdown
was additionally exercised via the actual `promptLogout` method. The runtime
socket path was kept short. Turkish labels were visible in captures; screenshot
measurements gave foreground contrast 13.05:1 and focus/arc contrast 5.92:1.

The private system-bus fixture reports suspend/hibernate/reboot/power capabilities
but implements no power action. It also reports no pending reboot-to-firmware or
bootloader request. This tests the real greeter's presentation and capability
consumption; it does not certify a machine's actual power/session policy.

## Integration boundary

No global-theme logout files or new installed payload are added by this change.
The patch is not referenced by the Ro-Theme RPM or any install manifest. The
release keeps the KDE screen and the monochrome Ro icons from PR #41.
The team must choose the alternatives and coordinate a plasma-desktop downstream
package via LGN-13. Integration/merge is deferred until after 24 December 2026.
Keyboard runtime validation is recorded in Docs PR #118: 45 scenarios on the
private virtual compositor covered Right/Left, Tab/Shift+Tab, Return/keypad Enter,
Space, Escape and countdown cancellation in both palettes. All three shapes were
traversed. Four additional cases within that count used the pristine patched QML
without passive observation code. QML disk caching was disabled to prevent stale
preview components when the upstream baseline and candidates share a temporary
path. All session requests went to non-operational private recorders; the private
logind fixture has no power action methods. No real session or power action ran.

The upstream baseline and candidates share `qmlRegisterType requires absolute
URLs` warnings in the extracted runtime; this is not a zero-warning claim.
Screen-reader output, physical input/display acceptance, touch, multi-screen,
update-action branches, restricted-capability branches and package integration
remain open. Keyboard evidence does not decide OUT-05 or any design alternative.
