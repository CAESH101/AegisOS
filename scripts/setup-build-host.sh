#!/usr/bin/env bash
set -euo pipefail

readonly OPT_REPO_GPG_KEY="F3B607488DB35A47"
readonly KEYSERVER="keyserver.ubuntu.com"
readonly REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
readonly MIRRORS_DIR="${REPO_ROOT}/archiso/mirrors"

DRY_RUN=0
if [[ "${1:-}" == "--dry-run" ]]; then
    DRY_RUN=1
fi

run() {
    if (( DRY_RUN )); then
        printf '[dry-run]'
        printf ' %q' "$@"
        printf '\n'
    else
        "$@"
    fi
}

if (( ! DRY_RUN && EUID != 0 )); then
    echo "error: run as root (or pass --dry-run to preview commands)" >&2
    exit 1
fi

if ! command -v pacman >/dev/null 2>&1; then
    echo "error: pacman not found; host must be Arch Linux or an Arch derivative" >&2
    exit 1
fi

echo "==> Installing archiso if missing"
if ! pacman -Qi archiso >/dev/null 2>&1; then
    run pacman -S --needed --noconfirm archiso
else
    echo "    archiso already installed"
fi

echo "==> Importing and locally signing optimized repo GPG key (${OPT_REPO_GPG_KEY})"
if ! pacman-key --list-keys "${OPT_REPO_GPG_KEY}" >/dev/null 2>&1; then
    run pacman-key --recv-keys "${OPT_REPO_GPG_KEY}" --keyserver "${KEYSERVER}"
    run pacman-key --lsign-key "${OPT_REPO_GPG_KEY}"
else
    echo "    Optimized repo GPG key already present in pacman keyring"
fi

echo "==> Installing bundled optimized mirrorlists into /etc/pacman.d/"
for list in cachyos-mirrorlist cachyos-v3-mirrorlist; do
    src="${MIRRORS_DIR}/${list}"
    dst="/etc/pacman.d/${list}"
    if [[ ! -f "${src}" ]]; then
        echo "error: missing bundled mirrorlist: ${src}" >&2
        exit 1
    fi
    if [[ ! -f "${dst}" ]]; then
        run install -Dm644 "${src}" "${dst}"
    else
        echo "    ${dst} already exists (leaving untouched)"
    fi
done

echo "==> Build host setup complete."
