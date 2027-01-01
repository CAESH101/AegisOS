<p align="center">
  <img src="assets/logo.png" alt="Aegis OS Logo" class="aegis-hero-logo" width="176">
</p>

# Aegis OS

**Aegis OS** is a minimal, performance- and privacy-focused Linux distribution built on **Arch Linux**—tuned for smooth frame pacing and desktop responsiveness without breaking Steam, Proton, or browser sandboxing.

## Core Pillars

- **Performance Stack**: Performance-optimized `x86-64-v3` packages, a custom performance kernel (with native `ntsync` and in-kernel BORE fallback), `sched_ext` CPU schedulers (`scx_lavd` / `scx_bpfland` via `scx_loader`), and `ananicy-cpp` with pre-tuned process priority rules.
- **Minimal KDE Plasma**: Clean Wayland desktop (`plasma-desktop`, SDDM, PipeWire) with Baloo file indexing disabled and zero pre-installed bloatware.
- **Gaming-Safe Privacy & Security**: Mullvad Browser, UFW (default-deny inbound + LAN Steam Remote Play profile), `fwupd`, opportunistic Mullvad DNS-over-TLS (`systemd-resolved`), stable Wi-Fi MAC randomization, and safe kernel sysctls.
- **Ready-to-Play Gaming**: Pre-configured with Steam, performance-tuned Proton, Lutris, Gamescope, 12 GiB GPU shader caches, NVMe/SSD/HDD I/O scheduler rules, and passwordless CoreCtrl Polkit access.

## Next Steps

- Review the [Technical Architecture](architecture.md) for exact package, scheduler, and I/O choices.
- Check [Configuration](configuration.md) for `scxctl`, UFW LAN streaming, encrypted DNS, `fwupd`, and gaming tuning details.
- Follow [Building & Testing](building.md) to validate the `archiso` profile and build an ISO when disk space is available.
