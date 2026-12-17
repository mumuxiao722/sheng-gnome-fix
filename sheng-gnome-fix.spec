# Copyright (c) 2026 mumuxiao722 <zy349931@163.com>
# SPDX-License-Identifier: GPL-2.0-only
#
# Version-independent noarch RPM (no %%{dist}): installs on any Fedora
# release. Built from this repository by build-rpm.sh; published as a
# GitHub Release.
#
# GNOME fixes for the Xiaomi Pad 6S Pro (sheng):
#   - fake-tablet-mode:           hides gpio-keys hall sensor and deterministically
#                                  exposes SW_TABLET_MODE to mutter for auto-rotation.
#   - logind.conf.d drop-in:      keeps logind from suspending on lid events
#                                  (sheng-fake-tablet-mode handles cover blanking).
#   - gschema override:           disables GNOME idle-dim/ambient auto-brightness.
#
# Upstream NixOS implementation: DotRedstone/nixos-sheng

%undefine __debug_package
%undefine _debugsource_packages
Name:           sheng-gnome-fix
Version:        1.3
Release:        1
Summary:        GNOME tablet-mode/display fixes for the Xiaomi Pad 6S Pro (sheng)

License:        GPL-2.0-only
URL:            https://github.com/mumuxiao722/sheng-gnome-fix
Source0:        %{name}-%{version}.tar.gz

%define _debug_source_subpackages 0

BuildArch:      noarch
Requires:       python3
Requires:       python3-evdev
Requires:       glib2
Requires:       systemd

%description
GNOME fixes for the Xiaomi Pad 6S Pro (sheng).

A small systemd service runs at boot:
 - sheng-fake-tablet-mode: deterministically exposes SW_TABLET_MODE to mutter
   so that auto-rotation works.  A udev rule hides the real gpio-keys hall
   sensor from libinput; a virtual uinput switch reports tablet mode.

Suspend, auto-suspend and the GNOME power-button action are left at their
defaults.  The earlier power-key display-toggle workaround and the
system-wide suspend disable have been removed.

GNOME-only: the RPM is only installed in the Fedora rootfs when the GNOME
desktop is selected.

%prep
tar -xf %{SOURCE0}

%install
install -d %{buildroot}/usr
cp -a sheng-fake-tablet-mode/usr/. %{buildroot}/usr/
cp -a common/usr/. %{buildroot}/usr/

find %{buildroot}/usr -type f -exec chmod 644 {} +
find %{buildroot}/usr -type d -exec chmod 755 {} +
chmod 755 %{buildroot}/usr/libexec/sheng-fake-tablet-mode

%post
# Clean up the removed power-key toggle from <= 1.2 upgrades.
systemctl disable --now sheng-power-key-toggle.service >/dev/null 2>&1 || :
rm -f /etc/systemd/system/multi-user.target.wants/sheng-power-key-toggle.service
systemctl daemon-reload >/dev/null 2>&1 || :
if [ $1 -eq 1 ] ; then
    systemctl --no-reload preset sheng-fake-tablet-mode.service >/dev/null 2>&1 || :
fi
# Enable explicitly: systemctl preset goes through systemd-update-helper, which
# does nothing in an image build chroot, so the image used to enable the
# service by hand.
systemctl enable sheng-fake-tablet-mode.service || :
glib-compile-schemas /usr/share/glib-2.0/schemas &>/dev/null || :

%preun
if [ $1 -eq 0 ] ; then
    systemctl --no-reload disable --now sheng-fake-tablet-mode.service >/dev/null 2>&1 || :
fi

%postun
systemctl --no-reload daemon-reload >/dev/null 2>&1 || :
if [ $1 -ge 1 ] ; then
    systemctl --no-reload try-restart sheng-fake-tablet-mode.service >/dev/null 2>&1 || :
fi

%files
/usr/libexec/sheng-fake-tablet-mode
%{_unitdir}/sheng-fake-tablet-mode.service
%{_presetdir}/50-sheng-gnome-fix.preset
/usr/lib/udev/rules.d/80-sheng-gnome-fix.rules
/usr/lib/systemd/logind.conf.d/10-sheng-gnome-fix.conf
/usr/lib/modules-load.d/sheng-gnome-fix.conf
/usr/share/glib-2.0/schemas/zz-sheng-gnome-fix.gschema.override

%changelog
* Thu Dec 17 2026 mumuxiao722 <zy349931@163.com> - 1.3-1
- Remove the sheng-power-key-toggle workaround and the sleep/logind/GSettings
  overrides that disabled suspend and the power-key action.  Suspend
  (s2idle) and power-key wake now work on current kernels, so GNOME's
  default suspend, auto-suspend and power-button behavior is restored.
- Keep sheng-fake-tablet-mode for deterministic auto-rotation and cover
  blanking, the udev rule, and the logind lid-switch ignore used by cover
  blanking.

* Thu Dec 10 2026 mumuxiao722 <zy349931@163.com> - 1.2-2
- Enable both services from %post instead of relying on the caller to run
  systemctl enable after installation.

* Wed Nov 18 2026 mumuxiao722 <zy349931@163.com> - 1.2-1
- Report SW_TABLET_MODE from pogo-pin keyboard presence (15d9:00a3), so
  libinput no longer suspends the i2c touchpad while the cover is attached.
  Detaching the keyboard still unlocks mutter auto-rotation.
- Accept libglib2.0-bin (Debian trixie rename) via an OR-dependency.

* Fri Sep 19 2026 mumuxiao722 <zy349931@163.com> - 1.1-1
- Power key toggle now switches to power-saver profile on blank and restores
  previous profile on wake (via tuned-ppd D-Bus interface).

* Mon Sep 15 2026 mumuxiao722 <zy349931@163.com> - 1.0-1
- First release of sheng-gnome-fix.  Consolidates sheng-fake-tablet-mode and
  sheng-power-key-toggle into one package and disables system-wide
  suspend/hibernate to avoid the device hanging on wake from deep sleep.
  Adapted from DotRedstone/nixos-sheng.
