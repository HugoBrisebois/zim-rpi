#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

podman run --rm --platform linux/arm64 \
  -v "$ROOT:/workspace:Z" \
  docker.io/arm64v8/debian:bookworm \
  bash -lc '
    apt-get update >/dev/null
    apt-get install -y --no-install-recommends ca-certificates curl squashfs-tools >/dev/null
    curl -fL \
      "https://github.com/AppImage/AppImageKit/releases/download/continuous/runtime-aarch64" \
      -o /tmp/zim-runtime
    chmod +x /tmp/zim-runtime
    mksquashfs /workspace/dist/zim-rpi.AppDir /tmp/zim-rpi.squashfs \
      -all-root -noappend -comp zstd -b 1M -root-owned
    cat /tmp/zim-runtime /tmp/zim-rpi.squashfs \
      > /workspace/dist/zim-rpi-aarch64.AppImage
    chmod +x /workspace/dist/zim-rpi-aarch64.AppImage
  '
