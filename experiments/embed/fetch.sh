#!/usr/bin/env bash
set -euo pipefail

readonly VERSION="v32.8.3"
readonly URL="https://github.com/jgraph/drawio/releases/download/v32.8.3/draw.war"
readonly EXPECTED_SHA256="2aaaa5f736f2db4ab25c24ded49869d00a631856bc7f54bb23a22478fbf65470"

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
readonly TMP_DIR="${SCRIPT_DIR}/tmp"
readonly VENDOR_DIR="${SCRIPT_DIR}/vendor"
readonly PARTIAL="${TMP_DIR}/draw.war.part"
readonly ARCHIVE="${TMP_DIR}/draw.war"
readonly DEST="${VENDOR_DIR}/drawio"

mkdir -p -- "${TMP_DIR}"

echo "Downloading Draw.io ${VERSION} to ${PARTIAL}"
if ! curl --fail --location --show-error --silent --output "${PARTIAL}" "${URL}"; then
  echo "error: download failed; nothing extracted and ${DEST} left unchanged" >&2
  exit 1
fi

actual_sha256="$(sha256sum "${PARTIAL}")"
actual_sha256="${actual_sha256%% *}"
if [[ "${actual_sha256}" != "${EXPECTED_SHA256}" ]]; then
  echo "error: SHA-256 mismatch for ${PARTIAL}" >&2
  echo "expected: ${EXPECTED_SHA256}" >&2
  echo "actual:   ${actual_sha256}" >&2
  echo "nothing extracted and ${DEST} left unchanged" >&2
  exit 1
fi

mv -f -- "${PARTIAL}" "${ARCHIVE}"

STAGING="$(mktemp -d "${TMP_DIR}/extract.XXXXXX")"
echo "Extracting verified archive to ${STAGING}"
if ! unzip -q "${ARCHIVE}" -d "${STAGING}"; then
  echo "error: extraction failed; ${DEST} left unchanged" >&2
  exit 1
fi

mkdir -p -- "${VENDOR_DIR}"
rm -rf -- "${DEST}"
mv -- "${STAGING}" "${DEST}"
echo "Installed Draw.io ${VERSION} to ${DEST}"
