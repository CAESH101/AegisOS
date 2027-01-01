#!/usr/bin/env bash

iso_name="aegis-os"
iso_label="AEGIS_$(date --date="@${SOURCE_DATE_EPOCH:-$(date +%s)}" +%Y%m)"
iso_publisher="Aegis OS <https://github.com/CAESH101/AegisOS>"
iso_application="Aegis OS Live/Installation Medium"
iso_version="$(date --date="@${SOURCE_DATE_EPOCH:-$(date +%s)}" +%Y.%m.%d)"
install_dir="aegis"
buildmodes=('iso')
bootmodes=(
    'bios.syslinux.mbr'
    'bios.syslinux.eltorito'
    'uefi-x64.systemd-boot.esp'
    'uefi-x64.systemd-boot.eltorito'
)
arch="x86_64"
pacman_conf="pacman.conf"
airootfs_image_type="squashfs"
airootfs_image_tool_options=('-comp' 'zstd' '-Xcompression-level' '15' '-b' '1M')
bootstrap_tarball_compression=('zstd' '-c' '-T0' '--auto-threads=logical' '--long' '-19')

file_permissions=(
    ["/etc/sudoers.d"]="0:0:750"
    ["/etc/sudoers.d/10-wheel"]="0:0:440"
    ["/etc/polkit-1/rules.d"]="0:0:755"
    ["/etc/polkit-1/rules.d/90-corectrl.rules"]="0:0:644"
    ["/etc/skel/Desktop/aegis-installer.desktop"]="0:0:755"
    ["/root"]="0:0:750"
)
