#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

if ! command -v podman >/dev/null 2>&1; then
  echo "Podman is required to build the ARM64 AppImage." >&2
  exit 1
fi

mkdir -p "$ROOT/dist"

podman run --rm --platform linux/arm64 \
  -e APPIMAGE_ARCH=aarch64 \
  -v "$ROOT:/workspace:Z" \
  docker.io/arm64v8/debian:bookworm \
  /workspace/packaging/build-in-arm64-container.sh
