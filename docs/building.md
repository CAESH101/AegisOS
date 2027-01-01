# Building & Testing

## Static Validation (Zero Disk Space Required)

Before building an ISO, run the built-in static validator. It checks shell syntax, `profiledef.sh`, repository ordering, mirrorlist URLs, package list integrity, bootloader/kernel alignment, systemd symlinks, and MkDocs links without downloading any packages:

```bash
python3 scripts/validate.py
```

You can also preview host bootstrap and ISO build commands safely:

```bash
./scripts/setup-build-host.sh --dry-run
./scripts/build-iso.sh --dry-run
```

## Building the ISO

!!! note "Disk Space Requirement"
    `scripts/build-iso.sh` enforces a minimum of **15 GiB** free disk space by default (override via `MIN_FREE_GB`) so builds never exhaust your root partition.

On an Arch-based build host:

1. **Bootstrap the host once** (installs `archiso`, imports and locally signs the optimized repository GPG key `F3B607488DB35A47`, and copies bundled mirrorlists to `/etc/pacman.d/`):

    ```bash
    sudo ./scripts/setup-build-host.sh
    ```

2. **Build the ISO**:

    ```bash
    sudo ./scripts/build-iso.sh
    ```

    The resulting image and `SHA256SUMS` are written to `out/`.

## Testing in a VM (Once Space Is Available)

Boot the ISO in UEFI mode using QEMU + OVMF:

```bash
run_archiso -u -i out/aegis-os-*.iso
```

Or boot in legacy BIOS mode:

```bash
run_archiso -i out/aegis-os-*.iso
```

## Local Documentation Preview

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install mkdocs-material
mkdocs serve
```

Pushes to `main` touching `docs/` or `mkdocs.yml` automatically deploy to GitHub Pages via `.github/workflows/docs.yml`.
