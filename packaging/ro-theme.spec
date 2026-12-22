# QML files keep their build time: with the default clamp every build of a day gets the same mtime and
# plasmashell keeps running the old compiled QML from ~/.cache/plasmashell/qmlcache after an update.
%global clamp_mtime_to_source_date_epoch 0

Name:           ro-theme
Version:        2.3.5
Release:        1%{?dist}
Summary:        Ro Desktop KDE Plasma theme package
Summary(tr):    Ro Masaüstü KDE Plasma tema paketi
License:        GPL-3.0-or-later AND CC-BY-SA-4.0 AND OFL-1.1
URL:            https://github.com/Project-Ro-ASD/Ro-Theme
Source0:        %{name}-%{version}.tar.gz
BuildArch:      noarch

BuildRequires:  python3

# plasma-setup and kde-settings-plasma need system-backgrounds-kde (/usr/share/wallpapers/Default);
# the Ro wallpaper takes the place of Fedora's package
Provides:       system-backgrounds-kde = %{version}-%{release}
Obsoletes:      desktop-backgrounds-kde
Conflicts:      desktop-backgrounds-kde

Requires:       bash
Requires:       breeze-cursor-theme
Requires:       coreutils
Requires:       google-noto-sans-fonts
Requires:       google-noto-sans-mono-fonts
Requires:       kf6-kconfig
Requires:       papirus-icon-theme
Requires:       papirus-icon-theme-dark
Requires:       papirus-icon-theme-light
Requires:       plasma-desktop
Requires:       plasma-login-manager
Requires:       plasma-workspace
Requires:       plymouth
Requires:       plymouth-plugin-two-step
Requires:       python3
Requires:       rsms-inter-fonts
# WD-25: Ro Dark and Ro Light are drawn by the org.ro.kwin.aurorae plugin (Ro-KDE-KWin)
Requires:       ro-kwin-aurorae >= 0.1.3

Recommends:     ro-widgets
Recommends:     ro-style
Recommends:     ro-plasma-notifications
Recommends:     ro-plasma-systemtray
# Ro login and lock screen; the greeter wallpaper tint in 20-ro-theme.conf (FollowAccent) needs the wallpaper patch
Recommends:     ro-plasma-login
Recommends:     ro-plasma-wallpaper-image
# TEP-15: the panel puts Control Center inside the Ro system tray; older builds cannot host it there
Conflicts:      ro-widgets < 0.5.0
Conflicts:      ro-plasma-systemtray < 0.2.0

%description
Ro Desktop için KDE Plasma masaüstü teması, renk şemaları, pencere
dekorasyonu, simge ve imleç temaları, Plymouth açılış teması, GRUB teması
ve sistem geneli /etc/xdg varsayılanları.

%prep
%autosetup -n %{name}-%{version}

%build
./ro generate --check

%install
rm -rf %{buildroot}
./ro install --destdir %{buildroot} --record-files ro-theme.files

%check
./ro validate --installed %{buildroot}

%post
set +e

# Plymouth teması yalnız ilk kurulumda seçilir; sonraki seçimler korunur.
if [ "${1:-}" = 1 ] && command -v plymouth-set-default-theme >/dev/null 2>&1; then
  if ! plymouth-set-default-theme ro-theme >/dev/null 2>&1; then
    echo "ro-theme: could not select the Plymouth theme" >&2
  fi
fi

if command -v systemctl >/dev/null 2>&1; then
  systemctl daemon-reload >/dev/null 2>&1 || true
fi

exit 0

%posttrans
set +e

# ICO-08: Fedora refreshes only the hicolor icon cache; build the Ro icon theme caches here.
if command -v gtk-update-icon-cache >/dev/null 2>&1; then
  for icon_theme in ro-icons ro-icons-light; do
    [ -d "/usr/share/icons/$icon_theme" ] \
      && gtk-update-icon-cache --quiet --force "/usr/share/icons/$icon_theme" >/dev/null 2>&1
  done
fi

theme_root=/usr/share/plymouth/themes/ro-theme
stamp_dir=/var/lib/ro-theme
stamp_file=$stamp_dir/plymouth.sha256

# Yalnız etkin tema Ro ise ve tema dosyaları yerindeyse çalış.
if [ -d "$theme_root" ] && command -v plymouth-set-default-theme >/dev/null 2>&1 \
   && [ "$(plymouth-set-default-theme 2>/dev/null)" = ro-theme ]; then
  digest=$(find "$theme_root" -type f -print0 2>/dev/null \
    | LC_ALL=C sort -z \
    | xargs -0 -r cat 2>/dev/null \
    | sha256sum | cut -d' ' -f1)

  if [ -f "$stamp_file" ] && [ "$(cat "$stamp_file" 2>/dev/null)" = "$digest" ]; then
    :  # Tema değişmedi; initramfs zaten güncel.
  elif [ ! -d "/lib/modules/$(uname -r)" ]; then
    echo "ro-theme: initramfs not rebuilt here (installroot, container or image build)" >&2
  elif plymouth-set-default-theme -R ro-theme >/dev/null 2>&1; then
    mkdir -p "$stamp_dir" && printf '%s\n' "$digest" > "$stamp_file"
  else
    echo "ro-theme: initramfs rebuild failed, will retry on next update" >&2
  fi
fi

# WD-25: Ro Dark/Light left Fedora's Aurorae folder for ro-aurorae. A KWin that is running during the
# update still draws them with Fedora's Aurorae and no longer finds the files: new windows get an empty
# title bar until the next login. In every open session run the kwinrc migration now and let KWin reload.
if [ -d /usr/share/ro-aurorae/themes ] && command -v loginctl >/dev/null 2>&1 \
   && command -v runuser >/dev/null 2>&1 && command -v dbus-send >/dev/null 2>&1; then
  for uid in $(loginctl list-users --no-legend 2>/dev/null | awk '{ print $1 }'); do
    bus=/run/user/$uid/bus
    [ -S "$bus" ] || continue
    user=$(id -nu "$uid" 2>/dev/null) || continue
    timeout 20 runuser -u "$user" -- env DBUS_SESSION_BUS_ADDRESS="unix:path=$bus" XDG_RUNTIME_DIR="/run/user/$uid" \
      sh -c '/usr/libexec/kf6/kconf_update /usr/share/kconf_update/ro-theme-aurorae-plugin.upd
             dbus-send --session --type=method_call --dest=org.kde.KWin /KWin org.kde.KWin.reconfigure' \
      >/dev/null 2>&1
  done
fi

# Tema açıksa ve /boot'taki kopya pakettekinden farklıysa yalnızca kopyayı yenile.
if [ -x /usr/bin/ro-grub-theme ]; then
  /usr/bin/ro-grub-theme refresh >/dev/null 2>&1 || true
fi

exit 0

%preun
set +e

# Tam kaldırmada varsayılan temaya dönülür.
if [ "${1:-}" = 0 ] && command -v plymouth-set-default-theme >/dev/null 2>&1 \
   && [ "$(plymouth-set-default-theme 2>/dev/null)" = ro-theme ]; then
  if [ -d "/lib/modules/$(uname -r)" ]; then
    plymouth-set-default-theme --reset --rebuild-initrd >/dev/null 2>&1 \
      || echo "ro-theme: could not reset the Plymouth theme" >&2
  else
    plymouth-set-default-theme --reset >/dev/null 2>&1 \
      || echo "ro-theme: could not reset the Plymouth theme" >&2
  fi
fi

exit 0

%postun
set +e

if [ "${1:-}" = 0 ]; then
  rm -rf /var/lib/ro-theme
fi

if command -v systemctl >/dev/null 2>&1; then
  systemctl daemon-reload >/dev/null 2>&1 || true
fi

exit 0

%files -f ro-theme.files
# GTK titlebar buttons: /etc/xdg/plasma-workspace/env/ro-gtk-decoration-buttons.sh links the Ro SVGs
%license LICENSE LICENSES/CC-BY-SA-4.0.txt LICENSES/ASSETS.md
%doc README.md

%changelog
* Tue Dec 22 2026 Project Ro-ASD <contact@roasd.org> - 2.3.5-1
- The Places sidebar keeps its line icons on scaled screens; from 200 % on every
  entry showed the same filled folder. Network has a line icon at every scale

* Tue Dec 22 2026 Project Ro-ASD <contact@roasd.org> - 2.3.4-1
- New panels pin the default web browser (preferred://browser) instead of
  Firefox, so the icon follows the browser the user chose. Existing panels are
  not changed

* Tue Dec 22 2026 Project Ro-ASD <contact@roasd.org> - 2.3.3-1
- Three photo wallpapers by Enes Malik ARSLAN: Ro Sunset, Ro Hedgehog and
  Ro Cable Car (CC-BY-SA-4.0)
- Line icon for Show Desktop

* Tue Dec 22 2026 Project Ro-ASD <contact@roasd.org> - 2.3.2-1
- Provide system-backgrounds-kde and replace desktop-backgrounds-kde: the
  system default wallpaper (/usr/share/wallpapers/Default) is the Ro scene

* Tue Dec 22 2026 Project Ro-ASD <contact@roasd.org> - 2.3.1-1
- New panels pin Firefox again when it is installed; without it the panel has no
  empty icon. Existing panels are not changed

* Tue Dec 22 2026 Project Ro-ASD <contact@roasd.org> - 2.3.0-1
- The first Ro wallpapers (Ro, Ro Dark, Ro Light) are removed. A desktop or lock
  screen that used one of them gets Ro Kumul 2 once; other wallpapers are kept

* Mon Dec 21 2026 Project Ro-ASD <contact@roasd.org> - 2.2.9-1
- ro-grub-theme refresh: with the GRUB theme on, a package update renews its copy
  in /boot; GRUB settings and grub.cfg are not touched (Ro-Theme#96)
- Selected rows without focus use the soft selection colour, so their text stays
  readable in Ro Light and Ro Dark (ChangeSelectionColor=true)

* Mon Dec 21 2026 Project Ro-ASD <contact@roasd.org> - 2.2.8-1
- Default desktop wallpaper is Ro Kumul 2, light and dark; the splash fallback
  picture is made from it. Existing desktops keep their wallpaper (Ro-Theme#117)
- Global theme previews show the current panel, icons and windows (Ro-Theme#117)
- ro-grub-theme enable keeps the accent-coloured menu pictures made by the Boot
  Screen settings page (Ro-Theme#118)

* Mon Dec 21 2026 Project Ro-ASD <contact@roasd.org> - 2.2.7-1
- Login splash shows the current wallpaper, blurred, and the logo rings in the
  accent colour (prepared by ro-kde-systemsettings 0.4.2; Ro-Theme#114)
- New accounts start Konsole with the Ro Koyu profile (Ro-Theme#115)

* Sun Dec 20 2026 Project Ro-ASD <contact@roasd.org> - 2.2.6-1
- ro-grub-theme enable keeps the boot screen background chosen in System Settings
  (/var/lib/ro-boot-screen/background.jpg) instead of the packaged one; status
  shows which background is used (Ro-Theme#112, Ro-KDE-SystemSettings#54)

* Sat Dec 19 2026 Project Ro-ASD <contact@roasd.org> - 2.2.5-1
- Lock screen default matches the login screen: Light Ribbons 2 tinted with the
  accent colour (Ro-Theme#110)

* Sat Dec 19 2026 Project Ro-ASD <contact@roasd.org> - 2.2.4-1
- Recommend ro-plasma-login and ro-plasma-wallpaper-image (Ro-Theme#108)

* Sat Dec 19 2026 Project Ro-ASD <contact@roasd.org> - 2.2.3-1
- GRUB menu fits eight entries; a thin scrollbar shows when there are more
  (Ro-Theme#106)

* Sat Dec 19 2026 Project Ro-ASD <contact@roasd.org> - 2.2.2-1
- Twelve new Ro scene wallpapers from the Kromoss set (Northern Lights,
  Moon and Sea, Ice Ridges, Light Ribbons, Blue Hour, Misty Horizon; two
  of each), 3840x2160 JPEG, light and dark (Ro-Theme#104)
- Login screen wallpaper is Light Ribbons 2 and follows the accent colour

* Fri Dec 18 2026 Project Ro-ASD <contact@roasd.org> - 2.2.1-1
- Nine Ro scene wallpapers as ordinary Image wallpapers (light/dark),
  3840x2160 JPEG; the accent tint is done by the Image page (Ro-Theme#98)
- RoTokens: secondary colour read on theme change instead of every 3 s
- Splash throbber image gets a sourceSize

* Thu Dec 17 2026 Project Ro-ASD <contact@roasd.org> - 2.2.0-1
- Login screen follows the system language: ro-plasmalogin-locale writes
  LANG from /etc/locale.conf to the greeter's plasma-localerc before each
  greeter start and when locale.conf changes (Ro-Plasma-Setup#29)

* Thu Dec 17 2026 Project Ro-ASD <contact@roasd.org> - 2.0.20-1
- Boot splash stays on screen until the login screen starts
  (plasmalogin.service drop-in: plymouth deactivate, delayed
  plymouth quit --retain-splash); closes the ~2.4 s black gap

* Wed Dec 16 2026 Project Ro-ASD <contact@roasd.org> - 2.0.19-1
- Title bar and window buttons follow the colour scheme (needs
  ro-kwin-aurorae 0.1.3 for the caption colour and live refresh)

* Wed Dec 16 2026 Project Ro-ASD <contact@roasd.org> - 2.0.18-1
- Panel, popups and tooltips follow the colour scheme: with the Ro Light
  scheme on the Ro Dark Plasma theme the panel is light and stays readable
- GTK applications draw the Ro window buttons (links to the Ro Aurorae
  button SVGs under the user's data directory at login)
- Panel layouts no longer pin Firefox when no browser is installed

* Wed Dec 16 2026 Project Ro-ASD <contact@roasd.org> - 2.0.17-1
- The secondary colour setting is available in RoTokens
- SVG versions of the Ro-ASD logo added to the brand assets

* Sun Dec 13 2026 Project Ro-ASD <contact@roasd.org> - 2.0.16-1
- Firefox picks up an accent change while it is open: kdeglobals is checked
  every 3 seconds and the accent is recomputed when it changed

* Sun Dec 13 2026 Project Ro-ASD <contact@roasd.org> - 2.0.15-1
- Firefox follows the system accent: an autoconfig file reads the user's
  KDE accent at each start and keeps its hue at a lightness readable on
  light and dark pages; the fixed Ro blue stays as the fallback
- Setup wizard: the filled Next button picks dark or white text from its
  background, so the label reads on the default light blue

* Sun Dec 13 2026 Project Ro-ASD <contact@roasd.org> - 2.0.14-1
- Dolphin and show-desktop icons keep a white glyph; with the default
  accent the selected-text color is dark and the folder looked black

* Sun Dec 13 2026 Project Ro-ASD <contact@roasd.org> - 2.0.13-1
- Second color derived from the accent: RoTokens gains secondaryTint and
  tinted()/secondary(); widget cards take the accent's hue on Ro gray
- Dolphin and show-desktop icons follow the accent color
- Global theme default wallpaper is written as the package name "Ro", so a
  desktop without its own record no longer falls back to Fedora's

* Sun Dec 13 2026 Project Ro-ASD <contact@roasd.org> - 2.0.12-1
- Discover's update notification waits a day on a new account's first
  login instead of opening over the welcome screens
  (/etc/xdg/plasma-workspace/env/ro-discover-first-login.sh)

* Sun Dec 13 2026 Project Ro-ASD <contact@roasd.org> - 2.0.11-1
- Panel update for older accounts (ro-panel-2.0.11.js, runs once per user):
  in the Ro tray with Control Center, KDE's network, volume, brightness,
  battery, Bluetooth, clipboard and notification items move inside the
  arrow instead of showing twice; they are hidden, not removed
- Kickoff is replaced by Ro Launcher in the same place when Ro Launcher is
  installed; Kickoff stays under the launcher's Show Alternatives

* Sat Dec 12 2026 Project Ro-ASD <contact@roasd.org> - 2.0.10-1
- Wallpaper: one Ro package that Plasma shows light or dark with the colour
  scheme; the desktop defaults and the lock screen use it, RoDark and RoLight
  stay installed for users who picked them
- KWin: ro-window-motion opens and closes normal windows with the Ro motion
  tokens (scale, short slide, fade); KDE's scale effect is off by default so
  windows are not animated twice; follows the global animation speed and
  skips popups, panels, notifications, fullscreen and the lock screen
- Login reveal: each panel slides in from the edge of its own screen and the
  reveal plays once, also with one splash window per monitor
- Panel update scripts: panels with the Ro tray also switch to Ro
  notifications, "Peek at desktop" is added next to the Ro clock too, and a
  new layout without Control Center shows only one notifications item
- ro-grub-theme leaves /etc/default/grub untouched when the Ro block has no
  end marker instead of dropping the rest of the file
- Shell prompt works in shells with set -u
- Tools: ro apply also sets the global theme and the lock screen wallpaper;
  the cursor check no longer crashes without a 24 px image; rpm-build
  --container accepts paths with spaces

* Sat Dec 12 2026 Project Ro-ASD <contact@roasd.org> - 2.0.9-1
- KWin: an update from 2.0.6 or older while logged in no longer leaves new
  windows with an empty title bar; open sessions switch to the Ro Aurorae
  plugin and KWin reloads at the end of the update (WD-25)

* Sat Dec 12 2026 Project Ro-ASD <contact@roasd.org> - 2.0.8-1
- Panel: unified tray (TEP-15); Ro Control Center sits inside the Ro system
  tray, the arrow opens its home page with the other tray items below;
  one-time update moves a standalone Control Center into the Ro tray
- Conflicts with ro-widgets < 0.5.0 and ro-plasma-systemtray < 0.2.0, which
  cannot host Control Center in the tray
- Icons: icon theme description fixed; reset keeps the user's own comments
  in the configuration files

* Sat Dec 12 2026 Project Ro-ASD <contact@roasd.org> - 2.0.7-1
- KWin: Ro window decoration themes run on the org.ro.kwin.aurorae plugin
  (caption centred on the title bar, WD-25); requires ro-kwin-aurorae and
  moves existing users to the plugin once
- Konsole: darker terminal background in Ro Dark (TRM-09 B)
- Panel: 24-hour clock in every language (PAN-09); one-time update for
  existing Ro panels (clock font, missing system tray)
- Panel: uses Ro Clock, Ro notifications and the Ro system tray when
  ro-widgets, ro-plasma-notifications and ro-plasma-systemtray are installed
  (TEP-04, TEP-12, TEP-15); recommends the two new packages

* Fri Dec 11 2026 Project Ro-ASD <contact@roasd.org> - 2.0.6-1
- Icons: folder-downloads for the Downloads place in Dolphin and file dialogs;
  it used to fall back to Papirus and disappeared on the selected row
- Shell: /etc/profile.d/ro-prompt.sh turns Fedora's green command prompt cyan
  (TRM-08 G); root, NO_COLOR and a user's own prompt colour are left alone

* Thu Dec 10 2026 Project Ro-ASD <contact@roasd.org> - 2.0.5-1
- Rebased onto Fedora 44 Plasma 6.8.3 and KConfig 6.32.0
- Fonts: Inter for the whole interface (FNT-01 B); monospace stays Noto Sans Mono
- Icons: accent-coloured folders (ICO-05 B), 13 file-type category icons with the
  system MIME types linked to them, monochrome Ro power and session icons for the
  logout screen and power menus (OUT-01 A+), icon caches owned by the package
- Cursors: Breeze_Light in the dark theme and breeze_cursors in the light theme
  at 24 px; new users get the dark theme's cursor through /etc/xdg/kcminputrc;
  plain launch feedback
- Konsole: RoDark and RoLight colour schemes from the tokens (cyan at 190°,
  readable black on dark), "Ro Koyu" and "Ro Açık" profiles for Konsole's
  light/dark profile switch
- Panel: Ro Control Center next to the system tray when ro-widgets is installed
- Lock screen: the RoDark wallpaper package instead of a separate image (LCK-02 A)
- Window title bar: no window menu button on the left (WD-16)
- Firefox: the accent colour preference is installed where Firefox reads it
  (browser/defaults/preferences); sliders and progress bars are no longer dark
  navy in the dark theme
- QML: RoNavButton honours its display mode; filled style the same in dark and light

* Mon Nov 30 2026 Project Ro-ASD <contact@roasd.org> - 2.0.4-1
- org.ro.theme: DawnScene dawn scene for the setup wizard (hills, sun and moon,
  stars, birds, progress, finale), RoGreeting multilingual greeting that starts
  with the chosen language, RoNavButton corner button
- Plasma: 8 px horizontal padding on tool buttons

* Mon Nov 02 2026 Project Ro-ASD <contact@roasd.org> - 2.0.3-1
- Plasma themes follow the system accent colour: RoDark and RoLight no longer
  ship their own colors file; the logo, Plymouth and GRUB stay Ro blue
- New org.ro.theme QML module in /usr/share/ro-theme/qml/org/ro/theme
  (RoTokens, RoBrand, DawnScene) for Ro-Plasma-Setup and ro-widgets
- Install the Ro-ASD logo to /usr/share/ro-theme/brand

* Mon Nov 02 2026 Project Ro-ASD <contact@roasd.org> - 2.0.2-1
- Firefox: install the accent colour preference to /etc/firefox/pref, where
  Fedora's Firefox reads it (the old location was never read)
- ro-theme-diagnose: report only real problems
- Verified with Plasma 6.8.2

* Mon Nov 02 2026 Project Ro-ASD <contact@roasd.org> - 2.0.1-1
- Republish 2.0.0 as an immutable release; no content changes

* Mon Nov 02 2026 Project Ro-ASD <contact@roasd.org> - 2.0.0-1
- New build infrastructure: ./ro tool (generate, validate, install, diagnose, rpm-build)
- Repository moved to a fresh history
- Add "Peek at Desktop" to the panel, right of the clock; existing users get it once
  through a Plasma update script
- Fix keyboard focus frame of tool buttons not being drawn
- Remove the unused Ro-GTK placeholder theme
- Scriptlets: drop the root-only kbuildsycoca call; skip initramfs rebuild on removal
  inside containers and installroots
