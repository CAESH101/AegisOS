# Aegis OS

A minimal, performance- and privacy-focused Linux distribution built on **Arch Linux** with performance-optimized `x86-64-v3` packages, a custom performance kernel, a bloat-free **KDE Plasma** desktop, hardened defaults, and a pre-configured **Linux gaming stack**.

## Architecture

| Layer | Components |
| --- | --- |
| **Base & Scheduling** | Arch Linux, performance-optimized `x86-64-v3` repos, custom performance kernel (BORE + `ntsync`), `sched_ext` CPU schedulers (`scx_lavd`/`scx_bpfland`), `ananicy-cpp` with pre-tuned process priority rules |
| **Desktop & I/O** | Minimal KDE Plasma (Wayland, SDDM, PipeWire, Baloo disabled), `zram` (`zstd`), NVMe/SSD/HDD udev I/O rules, 15s stop timeout |
| **Privacy & Security** | Mullvad Browser, UFW (default-deny + Steam Remote Play profile), `fwupd`, Mullvad DoT (`systemd-resolved`), Wi-Fi MAC randomization |
| **Gaming Stack** | Steam, performance-tuned Proton, Lutris, Gamescope, CoreCtrl, 12 GiB shader cache |
| **Build & Docs** | `archiso` reproducible profile, MkDocs Material + GitHub Pages |

## Repository Layout

```text
AegisOS/
├── archiso/                 # Reproducible archiso profile
│   ├── profiledef.sh        # ISO metadata, bootmodes, and permissions
│   ├── pacman.conf          # Build-time pacman config (x86-64-v3 + Arch + multilib)
│   ├── packages.x86_64      # Modular, bloat-free package manifest
│   ├── mirrors/             # Bundled optimized repository mirrorlists for host bootstrap
│   ├── efiboot/             # UEFI systemd-boot configuration
│   ├── syslinux/            # BIOS Syslinux configuration
│   └── airootfs/            # Live & default system overlays
├── scripts/
│   ├── validate.py          # Zero-download static validator for profile, scripts, and docs
│   ├── setup-build-host.sh  # Imports repo GPG key & mirrorlists on the build host
│   └── build-iso.sh         # Guarded mkarchiso wrapper (checks disk space + validates first)
├── docs/                    # MkDocs documentation source & branding assets
├── mkdocs.yml               # MkDocs Material site configuration
└── .github/workflows/       # Automated GitHub Pages deployment
```

## Quick Commands

Validate all configs, shell scripts, and documentation links statically (uses no extra disk space):

```bash
python3 scripts/validate.py
```

When you have free disk space (>= 15 GB recommended) on an Arch-based build host:

```bash
# 1. Inspect host bootstrap without modifying anything
./scripts/setup-build-host.sh --dry-run

# 2. Configure build host (installs archiso, trusts optimized repo GPG key & mirrorlists)
sudo ./scripts/setup-build-host.sh

# 3. Build the ISO
sudo ./scripts/build-iso.sh
```

See [docs/building.md](docs/building.md) for full build and VM testing instructions.

## License

Aegis OS is licensed under the [GNU General Public License v3.0](LICENSE).
