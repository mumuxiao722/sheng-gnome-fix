# sheng-gnome-fix

[中文](README_CN.md)

GNOME fixes for the Xiaomi Pad 6S Pro (`sheng`): deterministic **auto-rotation**
and cover blanking. GNOME suspend, auto-suspend and the power-button action are
left at their normal defaults; the previous power-key display-toggle workaround
and the system-wide suspend disable were removed in v1.3 now that suspend works
on current kernels.

Everything is packaged as one distro-agnostic package (noarch RPM and `all`
DEB). The source tree follows the Linux sysroot layout: each daemon lives in
its own `/<daemon>/usr/` subtree, shared configuration lives in
`common/usr/`, and the build scripts merge them into a single package.

## What it does

One small systemd service runs at boot:

**`sheng-fake-tablet-mode`** - GNOME auto-rotation
The physical `gpio-keys` hall sensor reports `SW_TABLET_MODE=0` in the
shipped DTB, which makes mutter lock into "laptop" posture and permanently
disable auto-rotation. A udev rule hides that switch from libinput, and a
virtual `uinput` device reports `SW_TABLET_MODE` instead. The device starts
in laptop mode (OFF); every 200 ms the daemon scans `/proc` for the
*user's* `gnome-shell` (the GDM greeter's shell is excluded via uid range
and `--mode=gdm`) and, after 25 consecutive ticks (~5 s), flips the switch
0->1 to unlock mutter panel-orientation management - but only while the
pogo-pin keyboard is detached. Attaching the keyboard returns the switch to
0 (laptop posture), which also keeps libinput from suspending the i2c
touchpad; detaching it produces a fresh 0->1 edge. The same happens when
the shell exits. Cover close/open blanks via `org.gnome.Mutter.DisplayConfig`
`PowerSaveMode`. The core service has been replaced by a new implementation;
lid open/close still uses the old one.

Shared configuration:

- `/usr/lib/systemd/logind.conf.d/10-sheng-gnome-fix.conf` - ignores the lid
  switch at the logind level so cover close/open stays with
  `sheng-fake-tablet-mode`'s `PowerSaveMode` blanking; the power key is left
  alone.
- GSettings override (`zz-sheng-gnome-fix.gschema.override`) - sets
  `idle-dim=false` and `ambient-enabled=false` system-wide. Power button and
  auto-suspend settings are not overridden.

## Files

| Source (sysroot)                       | Installed to                                  |
| -------------------------------------- | --------------------------------------------- |
| `sheng-fake-tablet-mode/usr/libexec/`  | `/usr/libexec/sheng-fake-tablet-mode`         |
| `sheng-fake-tablet-mode/usr/lib/systemd/system/` | `/usr/lib/systemd/system/sheng-fake-tablet-mode.service` |
| `common/usr/lib/systemd/system-preset/`| `/usr/lib/systemd/system-preset/50-sheng-gnome-fix.preset` |
| `common/usr/lib/udev/rules.d/`         | `/usr/lib/udev/rules.d/80-sheng-gnome-fix.rules` |
| `common/usr/lib/systemd/logind.conf.d/`| `/usr/lib/systemd/logind.conf.d/10-sheng-gnome-fix.conf` |
| `common/usr/lib/modules-load.d/`       | `/usr/lib/modules-load.d/sheng-gnome-fix.conf` |
| `common/usr/share/glib-2.0/schemas/`   | `/usr/share/glib-2.0/schemas/zz-sheng-gnome-fix.gschema.override` |

## Prerequisites

- Python 3 with `python3-evdev`, plus systemd and udev.
- GNOME (the daemon drives mutter via its per-session D-Bus `DisplayConfig`).

## Packaging

Prebuilt packages are published as GitHub Releases; the Fedora rootfs build in
[fedora-sheng](https://github.com/mumuxiao722/fedora-sheng) fetches the
released RPM when built with **desktop=GNOME**:

- `sheng-gnome-fix-1.3-1.noarch.rpm` – version-independent noarch RPM (no
  `%{dist}`), installs on any Fedora release.
- `sheng-gnome-fix_1.3_all.deb` – Debian/Ubuntu package
  (`Depends: python3, python3-evdev, glib2.0-bin | libglib2.0-bin, systemd`).

Install:

- Fedora: `sudo dnf install --nogpgcheck ./sheng-gnome-fix-1.3-1.noarch.rpm`
- Debian/Ubuntu: `sudo dpkg -i sheng-gnome-fix_1.3_all.deb`, then
  `sudo apt-get install -f` to fill in dependencies.

A reboot is required after installing for the udev rule, the systemd
drop-in/preset and the unit to take effect. If you previously installed
`sheng-tablet-mode`, remove it first (`dnf remove sheng-tablet-mode` /
`dpkg -r sheng-tablet-mode`).

## Building

- `./build-deb.sh` – run on a Linux system with `dpkg-deb` installed;
  outputs the `.deb` in the current directory.
- `./build-rpm.sh` – run on a Linux system with `rpm-build` installed;
  outputs the RPM in the current directory.

## Related Projects

- [DotRedstone/nixos-sheng](https://github.com/DotRedstone/nixos-sheng) – NixOS implementation this package's cover-blanking is adapted from
- [fedora-sheng](https://github.com/mumuxiao722/fedora-sheng) – Fedora tablet-mode rootfs that consumes the released RPM
- [CFM880/nabu-accelerometer](https://github.com/CFM880/nabu-accelerometer) – source of the tablet-mode core ported into `sheng-fake-tablet-mode`

## Credits

- **DotRedstone** – the original `fake-tablet-mode` service in
  [nixos-sheng](https://github.com/DotRedstone/nixos-sheng) forms the basis of
  this package. The new `sheng-fake-tablet-mode` daemon replaces the original
  `fake-tablet-mode`; its cover open/close blanking is still adapted from that
  project.
- **CFM880** – the desktop-reporting core of `sheng-fake-tablet-mode` is a
  faithful port of
  [nabu-accelerometer](https://github.com/CFM880/nabu-accelerometer)`s
  `userspace/nabu-tablet-mode.c`.

Licensed under GPL-2.0-only. See `LICENSE`.
