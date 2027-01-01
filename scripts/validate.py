#!/usr/bin/env python3

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARCHISO = ROOT / "archiso"
AIROOTFS = ARCHISO / "airootfs"
DOCS = ROOT / "docs"

errors: list[str] = []


def fail(msg: str) -> None:
    errors.append(msg)


def check_shell_syntax() -> None:
    shell_files = [ARCHISO / "profiledef.sh", *sorted((ROOT / "scripts").glob("*.sh"))]
    for path in shell_files:
        if not path.is_file():
            fail(f"Missing shell file: {path.relative_to(ROOT)}")
            continue
        res = subprocess.run(["bash", "-n", str(path)], capture_output=True, text=True)
        if res.returncode != 0:
            fail(f"Shell syntax error in {path.relative_to(ROOT)}: {res.stderr.strip()}")


def check_profiledef() -> None:
    text = (ARCHISO / "profiledef.sh").read_text(encoding="utf-8")
    for var in ("iso_name", "iso_label", "install_dir", "buildmodes", "bootmodes", "arch", "pacman_conf"):
        if not re.search(rf"^{var}=", text, re.MULTILINE):
            fail(f"profiledef.sh missing required variable: {var}")

    m = re.search(r'^install_dir="([^"]+)"', text, re.MULTILINE)
    if not m or not re.fullmatch(r"[a-z0-9]{1,30}", m.group(1)):
        fail("profiledef.sh install_dir must match ^[a-z0-9]{1,30}$")

    for target in re.findall(r'\["([^"]+)"\]=', text):
        if target == "/root":
            continue
        ai_path = AIROOTFS / target.lstrip("/")
        if not ai_path.exists():
            fail(f"profiledef.sh file_permissions target missing in airootfs: {target}")


def check_pacman_conf(path: Path) -> None:
    if not path.is_file():
        fail(f"Missing pacman.conf: {path.relative_to(ROOT)}")
        return
    text = path.read_text(encoding="utf-8")
    sections = re.findall(r"^\[([^\]]+)\]", text, re.MULTILINE)
    repos = [s for s in sections if s != "options"]

    required = ["cachyos-v3", "cachyos-core-v3", "cachyos-extra-v3", "cachyos", "core", "extra", "multilib"]
    for repo in required:
        if repo not in repos:
            fail(f"{path.relative_to(ROOT)} missing repository [{repo}]")

    if "cachyos" in repos and "core" in repos:
        cachy_last = max(repos.index(r) for r in ("cachyos-v3", "cachyos-core-v3", "cachyos-extra-v3", "cachyos") if r in repos)
        if cachy_last > repos.index("core"):
            fail(f"{path.relative_to(ROOT)} must place all optimized x86-64-v3 repos above [core]")


def check_mirrors() -> None:
    for name, arch_segment in (
        ("cachyos-mirrorlist", "$arch"),
        ("cachyos-v3-mirrorlist", "x86_64_v3"),
    ):
        path = ARCHISO / "mirrors" / name
        if not path.is_file():
            fail(f"Missing bundled mirrorlist: {path.relative_to(ROOT)}")
            continue
        servers = [
            line.strip()
            for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip().startswith("Server = ")
        ]
        if not servers:
            fail(f"{path.relative_to(ROOT)} contains no Server entries")
        for srv in servers:
            if f"/repo/{arch_segment}/$repo" not in srv:
                fail(f"{path.relative_to(ROOT)} has unexpected Server URL format: {srv}")


def check_packages() -> None:
    pkg_file = ARCHISO / "packages.x86_64"
    if not pkg_file.is_file():
        fail("Missing archiso/packages.x86_64")
        return

    seen: set[str] = set()
    for lineno, raw in enumerate(pkg_file.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if not re.fullmatch(r"[a-z0-9@._+-]+", line):
            fail(f"packages.x86_64:{lineno} invalid package token: {line!r}")
        if line in seen:
            fail(f"packages.x86_64:{lineno} duplicate package: {line}")
        seen.add(line)

    required = {
        "base",
        "calamares",
        "grub",
        "efibootmgr",
        "cachyos-keyring",
        "cachyos-mirrorlist",
        "cachyos-v3-mirrorlist",
        "linux-cachyos",
        "scx-scheds",
        "scx-tools",
        "ananicy-cpp",
        "cachyos-ananicy-rules",
        "plasma-desktop",
        "sddm",
        "mullvad-browser-bin",
        "ufw",
        "fwupd",
        "steam",
        "proton-cachyos",
        "lutris",
        "gamescope",
        "corectrl",
    }
    missing = sorted(required - seen)
    if missing:
        fail(f"packages.x86_64 missing core Aegis OS packages: {', '.join(missing)}")

    if "ananicy-cpp" in seen and ("gamemode" in seen or "lib32-gamemode" in seen):
        fail("packages.x86_64 must not combine ananicy-cpp with gamemode/lib32-gamemode")


def check_boot_consistency() -> None:
    preset = (AIROOTFS / "etc/mkinitcpio.d/linux-cachyos.preset").read_text(encoding="utf-8")
    kver = re.search(r'^ALL_kver="/boot/([^"]+)"', preset, re.MULTILINE)
    img = re.search(r'^archiso_image="/boot/([^"]+)"', preset, re.MULTILINE)
    if not kver or not img:
        fail("linux-cachyos.preset must define ALL_kver and archiso_image under /boot/")
        return

    kernel_name, img_name = kver.group(1), img.group(1)
    boot_configs = [
        ARCHISO / "efiboot/loader/entries/01-aegis-x86_64-linux.conf",
        ARCHISO / "syslinux/archiso_sys-linux.cfg",
    ]
    for cfg in boot_configs:
        if not cfg.is_file():
            fail(f"Missing bootloader config: {cfg.relative_to(ROOT)}")
            continue
        text = cfg.read_text(encoding="utf-8")
        if kernel_name not in text:
            fail(f"{cfg.relative_to(ROOT)} does not reference kernel {kernel_name}")
        if img_name not in text:
            fail(f"{cfg.relative_to(ROOT)} does not reference initramfs {img_name}")


def check_tuning_and_hardening() -> None:
    required_files = [
        "etc/scx_loader/config.toml",
        "etc/modules-load.d/ntsync.conf",
        "etc/udev/rules.d/99-ntsync.rules",
        "etc/udev/rules.d/60-ioschedulers.rules",
        "etc/environment",
        "etc/sysctl.d/99-aegis.conf",
        "etc/systemd/zram-generator.conf",
        "etc/systemd/system.conf.d/10-aegis-timeouts.conf",
        "etc/systemd/resolved.conf.d/10-aegis-dns.conf",
        "etc/NetworkManager/conf.d/10-aegis-privacy.conf",
        "etc/skel/.config/baloofilerc",
        "etc/skel/.config/kdeglobals",
        "etc/skel/.config/kwinrc",
        "etc/skel/.config/plasmarc",
        "etc/skel/.config/kscreenlockerrc",
        "etc/skel/.config/plasma-org.kde.plasma.desktop-appletsrc",
        "etc/skel/Desktop/aegis-installer.desktop",
        "usr/share/applications/aegis-installer.desktop",
        "usr/share/sddm/themes/breeze/theme.conf.user",
        "usr/share/wallpapers/AegisOS/metadata.json",
        "usr/share/wallpapers/AegisOS/contents/images/2560x1440.png",
        "etc/lsb-release",
        "etc/ufw/applications.d/steam-remote-play",
    ]
    for rel in required_files:
        if not (AIROOTFS / rel).is_file():
            fail(f"Missing tuning/hardening config: archiso/airootfs/{rel}")

    sysctl_path = AIROOTFS / "etc/sysctl.d/99-aegis.conf"
    if sysctl_path.is_file():
        active_lines = [
            line.strip()
            for line in sysctl_path.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.strip().startswith("#")
        ]
        joined = "\n".join(active_lines)
        for req in (
            "vm.max_map_count = 2147483642",
            "kernel.dmesg_restrict = 1",
            "kernel.kptr_restrict = 2",
            "net.ipv4.tcp_timestamps = 0",
        ):
            if req not in joined:
                fail(f"99-aegis.conf missing required sysctl: {req}")
        if re.search(r"unprivileged_userns_clone\s*=\s*0", joined):
            fail("99-aegis.conf must not disable unprivileged user namespaces (breaks Steam/Proton/Mullvad)")

    env_path = AIROOTFS / "etc/environment"
    if env_path.is_file():
        env_text = env_path.read_text(encoding="utf-8")
        for key in ("MESA_SHADER_CACHE_MAX_SIZE=12G", "__GL_SHADER_DISK_CACHE_SIZE=12884901888"):
            if key not in env_text:
                fail(f"etc/environment missing shader cache tuning: {key}")

    baloo_path = AIROOTFS / "etc/skel/.config/baloofilerc"
    if baloo_path.is_file() and "Indexing-Enabled=false" not in baloo_path.read_text(encoding="utf-8"):
        fail("etc/skel/.config/baloofilerc must set Indexing-Enabled=false")

    fstab = AIROOTFS / "etc/fstab"
    if fstab.is_file() and "hidepid" in fstab.read_text(encoding="utf-8"):
        fail("etc/fstab must not enable hidepid (breaks Steam/Proton/Flatpak)")


def check_systemd_symlinks() -> None:
    expected = {
        "etc/systemd/system/display-manager.service": "/usr/lib/systemd/system/sddm.service",
        "etc/systemd/system/multi-user.target.wants/NetworkManager.service": "/usr/lib/systemd/system/NetworkManager.service",
        "etc/systemd/system/multi-user.target.wants/ufw.service": "/usr/lib/systemd/system/ufw.service",
        "etc/systemd/system/multi-user.target.wants/bluetooth.service": "/usr/lib/systemd/system/bluetooth.service",
        "etc/systemd/system/multi-user.target.wants/scx_loader.service": "/usr/lib/systemd/system/scx_loader.service",
        "etc/systemd/system/multi-user.target.wants/ananicy-cpp.service": "/usr/lib/systemd/system/ananicy-cpp.service",
        "etc/systemd/system/multi-user.target.wants/systemd-resolved.service": "/usr/lib/systemd/system/systemd-resolved.service",
        "etc/systemd/system/timers.target.wants/fwupd-refresh.timer": "/usr/lib/systemd/system/fwupd-refresh.timer",
        "etc/resolv.conf": "/run/systemd/resolve/stub-resolv.conf",
    }
    for rel, target in expected.items():
        link = AIROOTFS / rel
        if not link.is_symlink():
            fail(f"Expected symlink missing: {link.relative_to(ROOT)}")
        elif os.readlink(link) != target:
            fail(f"Symlink {link.relative_to(ROOT)} points to {os.readlink(link)}, expected {target}")


def check_yaml_file(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    try:
        import yaml
    except ImportError:
        yaml = None

    if yaml is not None:
        try:
            yaml.safe_load(text)
        except Exception as exc:
            fail(f"Invalid YAML in {path.relative_to(ROOT)}: {exc}")
        return

    for lineno, raw in enumerate(text.splitlines(), 1):
        if "\t" in raw:
            fail(f"{path.relative_to(ROOT)}:{lineno} contains tab indentation (invalid YAML)")
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        if indent % 2 != 0:
            fail(f"{path.relative_to(ROOT)}:{lineno} has odd indentation ({indent} spaces)")
        for q in ('"', "'"):
            if stripped.count(q) % 2 != 0:
                fail(f"{path.relative_to(ROOT)}:{lineno} has unbalanced {q} quotes")
        if not (stripped.startswith("- ") or ":" in stripped):
            fail(f"{path.relative_to(ROOT)}:{lineno} is neither a sequence item nor a mapping entry")


def check_mkdocs() -> None:
    mkdocs = ROOT / "mkdocs.yml"
    if not mkdocs.is_file():
        fail("Missing mkdocs.yml")
        return
    check_yaml_file(mkdocs)
    text = mkdocs.read_text(encoding="utf-8")

    for rel in re.findall(r"(?::|-)\s+([A-Za-z0-9_./-]+\.(?:md|png|svg|css))", text):
        if not (DOCS / rel).is_file():
            fail(f"mkdocs.yml references missing file in docs/: {rel}")

    workflow = ROOT / ".github/workflows/docs.yml"
    if not workflow.is_file():
        fail("Missing GitHub Pages workflow: .github/workflows/docs.yml")
    else:
        check_yaml_file(workflow)
        wf_text = workflow.read_text(encoding="utf-8")
        for action in ("actions/configure-pages@", "actions/upload-pages-artifact@", "actions/deploy-pages@"):
            if action not in wf_text:
                fail(f"docs.yml missing required GitHub Pages action: {action}")


def check_calamares_and_license() -> None:
    if not (ROOT / "LICENSE").is_file():
        fail("Missing LICENSE file")

    cal_dir = AIROOTFS / "etc/calamares"
    settings = cal_dir / "settings.conf"
    if not settings.is_file():
        fail("Missing Calamares settings.conf")
    else:
        check_yaml_file(settings)

    branding_dir = cal_dir / "branding/aegis"
    for name in ("branding.desc", "show.qml", "logo.png"):
        path = branding_dir / name
        if not path.is_file():
            fail(f"Missing Calamares branding asset: {path.relative_to(ROOT)}")
        elif name.endswith(".desc"):
            check_yaml_file(path)

    required_modules = (
        "welcome.conf",
        "locale.conf",
        "keyboard.conf",
        "partition.conf",
        "mount.conf",
        "unpackfs.conf",
        "machineid.conf",
        "fstab.conf",
        "initcpiocfg.conf",
        "initcpio.conf",
        "users.conf",
        "displaymanager.conf",
        "services-systemd.conf",
        "bootloader.conf",
        "umount.conf",
        "finished.conf",
    )
    for mod in required_modules:
        path = cal_dir / "modules" / mod
        if not path.is_file():
            fail(f"Missing Calamares module config: {path.relative_to(ROOT)}")
        else:
            check_yaml_file(path)


def main() -> int:
    check_shell_syntax()
    check_profiledef()
    check_pacman_conf(ARCHISO / "pacman.conf")
    check_pacman_conf(AIROOTFS / "etc/pacman.conf")
    check_mirrors()
    check_packages()
    check_boot_consistency()
    check_tuning_and_hardening()
    check_calamares_and_license()
    check_systemd_symlinks()
    check_mkdocs()

    if errors:
        print("Aegis OS validation FAILED:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print("Aegis OS validation PASSED (all shell, archiso, repo, tuning, boot, and MkDocs checks clean).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
