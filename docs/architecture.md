# Technical Architecture

Every package and config in Aegis OS is defined declaratively inside `archiso/` with no hidden build steps.

## 1. Kernel & CPU Scheduling

- **Custom Performance Kernel**: Compiled with Clang ThinLTO/PGO optimizations, `sched_ext` support, native **NTSYNC** (`modules-load.d/ntsync.conf` + `99-ntsync.rules`), and the **BORE** scheduler as the in-kernel fallback whenever `sched_ext` is disabled.
- **Userspace `sched_ext` CPU Schedulers (`scx-scheds` + `scx-tools`)**: Managed by `scx_loader.service` (`/etc/scx_loader/config.toml`), defaulting to `scx_lavd` in Gaming mode (with `scx_bpfland` ready via `scxctl`) to tighten 1% lows and frame times.
- **Optimized `x86-64-v3` Packages**: `archiso/pacman.conf` and `archiso/airootfs/etc/pacman.conf` prioritize performance-optimized `x86-64-v3` repositories strictly above Arch `[core]`, `[extra]`, and `[multilib]`. Local `makepkg` builds inherit `/etc/makepkg.conf.d/aegis-cpu.conf` (`-march=x86-64-v3 -O3`, LTO, parallel `MAKEFLAGS`).

## 2. Memory, Storage & I/O

- **Compressed zram Swap**: `zram-generator` configures `zram0` with `zstd` (`min(ram / 2, 8192)`) for fast paging and zero SSD wear.
- **Memory & Network Sysctls (`/etc/sysctl.d/99-aegis.conf`)**: Raises `vm.max_map_count = 2147483642` for Proton/Windows games, sets `vm.swappiness = 10`, and enables CAKE + BBR.
- **Block I/O Scheduler Rules (`/etc/udev/rules.d/60-ioschedulers.rules`)**: Automatically assigns `none` to NVMe drives, `mq-deadline` to SATA/MMC SSDs, and `bfq` to rotational HDDs.
- **12 GiB GPU Shader Cache (`/etc/environment`)**: Sets `MESA_SHADER_CACHE_MAX_SIZE=12G` (AMD/Intel) and `__GL_SHADER_DISK_CACHE_SIZE=12884901888` (NVIDIA) to reduce shader compilation stutters.

## 3. Process Prioritization, Installer & Minimal KDE Plasma

- **Pre-Tuned Process Priority Rules (`ananicy-cpp`)**: Automatically elevates game processes and lowers background noise using curated community rulesets. `gamemode` is deliberately excluded so the two never fight over process niceness (enforced by `scripts/validate.py`).
- **Calamares Graphical Installer**: Configured under `/etc/calamares/` with Aegis OS dark/blue branding (`branding/aegis/`), automated or manual `ext4`/`btrfs` partitioning with optional **LUKS2** full-disk encryption, UEFI `systemd-boot` and BIOS GRUB bootloader support, and post-install systemd service enablement. Launched in the live session from `/etc/skel/Desktop/aegis-installer.desktop`.
- **Minimal Wayland Desktop & Branding**: Uses `plasma-desktop`, `sddm` (Wayland greeter + Breeze Dark theme via `/etc/sddm.conf.d/10-aegis.conf`), PipeWire, and essential KDE utilities (`konsole`, `dolphin`, `ark`, `kate`, `spectacle`) with zero meta-package bloat. Default user configs in `/etc/skel/.config/` (`kdeglobals`, `kwinrc`, `plasmarc`) apply Breeze Dark with `#3b82f6` blue accents, Wayland tearing support, and the bundled Aegis OS wallpaper under `/usr/share/wallpapers/AegisOS/`.
- **Baloo Disabled**: `/etc/skel/.config/baloofilerc` (and live session seeding via `tmpfiles.d/aegis-live.conf`) sets `Indexing-Enabled=false` to eliminate background disk I/O spikes.
- **Fast Shutdowns**: `/etc/systemd/system.conf.d/10-aegis-timeouts.conf` lowers `DefaultTimeoutStopSec` to `15s`.

## 4. Gaming-Safe Privacy & Security

- **Firewall & Firmware**: `ufw` (default-deny incoming, allow outgoing, plus a `Steam Remote Play` app profile) and `fwupd` (`fwupd-refresh.timer`).
- **Encrypted DNS & MAC Randomization**: `systemd-resolved` uses opportunistic DNS-over-TLS via Mullvad DNS (`194.242.2.2#dns.mullvad.net`, Quad9 fallback) without forcing `Domains=~.` so captive portals can fall back to local DHCP DNS when required, and NetworkManager randomizes Wi-Fi MAC addresses while scanning (`yes`) and uses stable per-network MACs on connection (`stable`).
- **Safe Kernel Hardening**: Enables `kernel.dmesg_restrict = 1`, `kernel.kptr_restrict = 2`, and `net.ipv4.tcp_timestamps = 0` while intentionally keeping unprivileged user namespaces enabled and avoiding `hidepid` so Steam, Proton, Flatpak, and Mullvad Browser sandboxes remain unbroken.
