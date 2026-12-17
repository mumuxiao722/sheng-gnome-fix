# sheng-gnome-fix

[English](README.md)

小米平板 6S Pro（`sheng`）的 GNOME 修复集合：确定性的**自动旋转**与合盖息屏。
GNOME 的休眠、自动休眠与电源键行为保持默认设置；原先「用电源键关闭背光代替休眠」
的变通方案以及系统级禁用 suspend 的配置已在 v1.3 移除，当前内核下 suspend 已可正常
工作。

统一打成一个与发行版无关的包（noarch RPM 与 `all` DEB）。源码树按 Linux sysroot
布局组织：每个 daemon 各自目录带一份 `/usr/` 子树，共享配置放 `common/usr/`，
构建脚本把它们合并进同一个包。

## 功能

开机启动一个小型 systemd 服务：

**`sheng-fake-tablet-mode`** —— GNOME 自动旋转
出厂 DTB 中物理 `gpio-keys` 霍尔传感器上报 `SW_TABLET_MODE=0`，导致 mutter
锁定为「笔记本」姿态并永久关闭自动旋转。udev 规则把该开关对 libinput 隐藏，
改由虚拟 `uinput` 设备上报 `SW_TABLET_MODE`。设备启动即处于笔记本态（OFF），
之后每 200ms 扫描 `/proc` 寻找**用户**的 `gnome-shell`（通过 uid 范围与
`--mode=gdm` 排除 GDM 登录界面），连续 25 个 tick（约 5 秒）后才将开关 0→1，
解锁 mutter 面板方向管理——但仅在 pogo-pin 键盘未连接时如此。接上键盘后开关
回落到 0（笔记本姿态），这同时让 libinput 不再挂起 i2c 触摸板；拔下键盘则重新
产生一次 0→1 边沿。shell 退出时行为相同。合盖/开盖通过
`org.gnome.Mutter.DisplayConfig` `PowerSaveMode` 控制息屏/亮屏。核心服务已被
新实现替代，开盖盒盖仍然沿用旧实现。

共享配置：

- `/usr/lib/systemd/logind.conf.d/10-sheng-gnome-fix.conf`：在 logind 层忽略
  合盖事件，使合盖亮灭屏仍由 `sheng-fake-tablet-mode` 的 `PowerSaveMode` 处理；
  电源键不再被忽略。
- GSettings override（`zz-sheng-gnome-fix.gschema.override`）：系统级设置
  `idle-dim=false`、`ambient-enabled=false`，不再覆盖电源键与自动休眠设置。

## 文件

| 源码位置（sysroot）                       | 安装位置                                             |
| ----------------------------------------- | ---------------------------------------------------- |
| `sheng-fake-tablet-mode/usr/libexec/`     | `/usr/libexec/sheng-fake-tablet-mode`                |
| `sheng-fake-tablet-mode/usr/lib/systemd/system/` | `/usr/lib/systemd/system/sheng-fake-tablet-mode.service` |
| `common/usr/lib/systemd/system-preset/`   | `/usr/lib/systemd/system-preset/50-sheng-gnome-fix.preset` |
| `common/usr/lib/udev/rules.d/`            | `/usr/lib/udev/rules.d/80-sheng-gnome-fix.rules`     |
| `common/usr/lib/systemd/logind.conf.d/`   | `/usr/lib/systemd/logind.conf.d/10-sheng-gnome-fix.conf` |
| `common/usr/lib/modules-load.d/`          | `/usr/lib/modules-load.d/sheng-gnome-fix.conf`       |
| `common/usr/share/glib-2.0/schemas/`      | `/usr/share/glib-2.0/schemas/zz-sheng-gnome-fix.gschema.override` |

## 前置条件

- Python 3 及 `python3-evdev`，以及 systemd 与 udev。
- GNOME（daemon 通过每会话 D-Bus `DisplayConfig` 驱动 mutter）。

## 打包

预编译包以 GitHub Releases 发布；
[fedora-sheng](https://github.com/mumuxiao722/fedora-sheng) 的 rootfs 构建在
**desktop=GNOME** 时直接拉取发布的 RPM：

- `sheng-gnome-fix-1.3-1.noarch.rpm` – 不分版本的 noarch RPM（无 `%{dist}`
  后缀），任意 Fedora 版本均可安装。
- `sheng-gnome-fix_1.3_all.deb` – Debian/Ubuntu 包
  （`Depends: python3, python3-evdev, glib2.0-bin | libglib2.0-bin, systemd`）。

安装：

- Fedora：`sudo dnf install --nogpgcheck ./sheng-gnome-fix-1.3-1.noarch.rpm`
- Debian/Ubuntu：`sudo dpkg -i sheng-gnome-fix_1.3_all.deb`，再用
  `sudo apt-get install -f` 补全依赖。

装完需重启，udev 规则、systemd drop-in/preset 与单元才会生效。若已装过旧的
`sheng-tablet-mode`，请先卸载（`dnf remove sheng-tablet-mode` /
`dpkg -r sheng-tablet-mode`）。

## 构建

- `./build-deb.sh` – 在安装了 `dpkg-deb` 的 Linux 系统下运行，产物输出到当前目录。
- `./build-rpm.sh` – 在安装了 `rpm-build` 的 Linux 系统下运行，产物输出到当前目录。

## 相关项目

- [DotRedstone/nixos-sheng](https://github.com/DotRedstone/nixos-sheng) – 本包合盖息屏所参照的 NixOS 实现
- [fedora-sheng](https://github.com/mumuxiao722/fedora-sheng) – 使用本仓库发布的 RPM 的 Fedora 平板 rootfs 项目
- [CFM880/nabu-accelerometer](https://github.com/CFM880/nabu-accelerometer) – `sheng-fake-tablet-mode` 的 tablet-mode 核心移植来源

## 致谢

- **DotRedstone** – 感谢其 [nixos-sheng](https://github.com/DotRedstone/nixos-sheng)
  项目：原 `fake-tablet-mode` 服务是本包的基础。新的 `sheng-fake-tablet-mode`
  用于替换其原有的 `fake-tablet-mode`，合盖/开盖息屏仍沿用其实现。
- **CFM880** – `sheng-fake-tablet-mode` 的桌面上报核心忠实移植自
  [nabu-accelerometer](https://github.com/CFM880/nabu-accelerometer) 的
  `userspace/nabu-tablet-mode.c`。

本包按 GPL-2.0-only 发布，详见 `LICENSE`。
