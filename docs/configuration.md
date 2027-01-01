# System Configuration

## Calamares Installer & Disk Encryption

In the live ISO environment, launch **Install Aegis OS** from the desktop or application menu (`pkexec calamares`):

- **Filesystems & Encryption**: Supports `ext4` (default) and `btrfs` (with `@`, `@home`, `@cache`, `@log` subvolumes and `zstd` compression), plus optional **LUKS2** encryption.
- **Bootloaders**: Uses `systemd-boot` on UEFI systems and GRUB on legacy BIOS systems.
- **Enabled Services**: Automatically enables `NetworkManager`, `sddm`, `ufw`, `fwupd`, `ananicy-cpp`, `systemd-resolved`, `scx_loader`, `bluetooth`, and `fwupd-refresh.timer` on the installed system.

## KDE Plasma & SDDM Branding

Default desktop settings in `/etc/skel/.config/` (`kdeglobals`, `kwinrc`, `plasmarc`, `baloofilerc`) apply:

- **Theme**: Breeze Dark (`org.kde.breezedark.desktop`) with `#3b82f6` blue accents and the bundled Aegis OS wallpaper (`/usr/share/wallpapers/AegisOS/`).
- **Display & Session**: Wayland by default for both SDDM (`/etc/sddm.conf.d/10-aegis.conf`) and KDE Plasma, with `AllowTearing=true` enabled in KWin for low-latency fullscreen gaming.
- **System Identity**: `/etc/os-release` and `/etc/lsb-release` identify the system as **Aegis OS**.

## CPU Scheduling (`sched_ext` & BORE Fallback)

`scx_loader.service` starts `scx_lavd` in Gaming mode by default (`/etc/scx_loader/config.toml`). Switch schedulers live with `scxctl`:

```bash
scxctl get                  # Show active scheduler
scxctl switch scx_bpfland   # Switch to scx_bpfland
scxctl stop                 # Disable sched_ext (falls back to in-kernel BORE)
scxctl restore              # Restore default from /etc/scx_loader/config.toml
```

Process prioritization is handled automatically by `ananicy-cpp` using pre-tuned process priority rules. Do **not** install or enable `gamemode` alongside `ananicy-cpp`.

## Firewall (UFW) & Steam Remote Play

UFW is enabled at boot (`ufw.service`, `ENABLED=yes` in `/etc/ufw/ufw.conf`) with default policies in `/etc/default/ufw`:

- **Incoming**: `DROP`
- **Outgoing**: `ACCEPT`
- **Routed**: `DROP`

To allow local LAN game streaming (Steam Remote Play) without exposing ports to the internet, use the bundled UFW application profile (`/etc/ufw/applications.d/steam-remote-play`):

```bash
sudo ufw allow from 192.168.0.0/16 to any app "Steam Remote Play"
sudo ufw status verbose
```

## Encrypted DNS & Wi-Fi MAC Randomization

- **DNS-over-TLS**: Configured in `/etc/systemd/resolved.conf.d/10-aegis-dns.conf` with `DNSOverTLS=opportunistic` using Mullvad DNS (`194.242.2.2#dns.mullvad.net`) and Quad9 fallback. `Domains=~.` is intentionally omitted so captive portals can fall back to local DHCP DNS when required while still preferring encrypted DNS by default. Verify with `resolvectl status`.
- **Wi-Fi MAC Randomization**: Configured in `/etc/NetworkManager/conf.d/10-aegis-privacy.conf` with `wifi.scan-rand-mac-address=yes` and `wifi.cloned-mac-address=stable` (consistent per network so captive portals and routers don't break).

## Firmware Updates (`fwupd`)

`fwupd-refresh.timer` is enabled automatically. To check and apply firmware updates manually:

```bash
fwupdmgr refresh
fwupdmgr get-updates
fwupdmgr update
```

## Gaming Stack & CoreCtrl

### NTSYNC & Shader Cache

- `/etc/modules-load.d/ntsync.conf` and `/etc/udev/rules.d/99-ntsync.rules` expose `/dev/ntsync` automatically for modern Proton/Wine builds.
- `/etc/environment` raises the GPU shader cache ceiling to 12 GiB (`MESA_SHADER_CACHE_MAX_SIZE=12G` and `__GL_SHADER_DISK_CACHE_SIZE=12884901888`).

### CoreCtrl Polkit Access & AMD Overdrive

- `/etc/polkit-1/rules.d/90-corectrl.rules` grants members of the `wheel` group passwordless access to CoreCtrl's helper daemon.
- To unlock voltage and frequency controls on AMD GPUs in CoreCtrl, append `amdgpu.ppfeaturemask=0xffffffff` to your installed system's kernel command line (intentionally omitted from the live ISO to avoid power regressions on older laptops).

### Using Gamescope & Performance-Tuned Proton in Steam

1. In Steam, select the pre-installed performance-tuned Proton runner under *Settings → Compatibility*.
2. Optional per-game launch options with Gamescope:

    ```bash
    gamescope -W 1920 -H 1080 -r 144 -f -- %command%
    ```

## Mullvad Browser

`mullvad-browser-bin` is pre-installed from the optimized package repositories with anti-fingerprinting defaults out of the box. Unprivileged user namespaces remain enabled (and `hidepid` is omitted) so browser, Steam, Proton, and Flatpak sandboxes operate without breakage.
