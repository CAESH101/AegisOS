#!/usr/bin/env bash
set -euo pipefail

readonly REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
readonly PROFILE_DIR="${REPO_ROOT}/archiso"
readonly WORK_DIR="${WORK_DIR:-${REPO_ROOT}/work}"
readonly OUT_DIR="${OUT_DIR:-${REPO_ROOT}/out}"
readonly MIN_FREE_GB="${MIN_FREE_GB:-15}"
readonly OPT_REPO_GPG_KEY="F3B607488DB35A47"

DRY_RUN=0
if [[ "${1:-}" == "--dry-run" ]]; then
    DRY_RUN=1
fi

echo "==> Running static profile validation"
python3 "${REPO_ROOT}/scripts/validate.py"

check_free_space() {
    local target_dir="$1"
    local avail_kb avail_gb
    avail_kb="$(df --output=avail -k "${target_dir}" | tail -n 1 | tr -d '[:space:]')"
    avail_gb=$(( avail_kb / 1024 / 1024 ))
    if (( avail_gb < MIN_FREE_GB )); then
        echo "error: only ${avail_gb} GiB free on ${target_dir}; require >= ${MIN_FREE_GB} GiB (override with MIN_FREE_GB)" >&2
        return 1
    fi
    echo "    Free disk space OK: ${avail_gb} GiB available (>= ${MIN_FREE_GB} GiB required)"
}

if (( DRY_RUN )); then
    echo "==> [dry-run] Would verify root, mkarchiso, optimized repo GPG key ${OPT_REPO_GPG_KEY}, mirrorlists, and >= ${MIN_FREE_GB} GiB free space"
    echo "==> [dry-run] Would run: mkarchiso -v -w ${WORK_DIR} -o ${OUT_DIR} ${PROFILE_DIR}"
    exit 0
fi

if (( EUID != 0 )); then
    echo "error: mkarchiso must be run as root" >&2
    exit 1
fi

if ! command -v mkarchiso >/dev/null 2>&1; then
    echo "error: mkarchiso not found; run sudo ./scripts/setup-build-host.sh first" >&2
    exit 1
fi

if ! pacman-key --list-keys "${OPT_REPO_GPG_KEY}" >/dev/null 2>&1; then
    echo "error: optimized repo GPG key ${OPT_REPO_GPG_KEY} not trusted; run sudo ./scripts/setup-build-host.sh first" >&2
    exit 1
fi

for list in /etc/pacman.d/cachyos-mirrorlist /etc/pacman.d/cachyos-v3-mirrorlist; do
    if [[ ! -f "${list}" ]]; then
        echo "error: missing ${list}; run sudo ./scripts/setup-build-host.sh first" >&2
        exit 1
    fi
done

check_free_space "${REPO_ROOT}"

mkdir -p "${OUT_DIR}"
rm -rf "${WORK_DIR}"

echo "==> Building Aegis OS ISO"
mkarchiso -v -w "${WORK_DIR}" -o "${OUT_DIR}" "${PROFILE_DIR}"

echo "==> Generating SHA-256 checksums"
(
    cd "${OUT_DIR}"
    sha256sum aegis-os-*.iso > SHA256SUMS
)

echo "==> Build complete. Output in ${OUT_DIR}"
