#!/usr/bin/env bash
set -euo pipefail

cd /workspace

export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y --no-install-recommends \
  build-essential ca-certificates curl file fuse libffi-dev libssl-dev squashfs-tools \
  libjpeg-dev libopenblas-dev libblas-dev pkg-config python3 python3-pip \
  python3-dev python3-venv zlib1g-dev

python3 -m venv /tmp/zim-build
. /tmp/zim-build/bin/activate
python -m pip install --upgrade pip
python -m pip install pyinstaller wheel
python -m pip install -r requirements.txt

rm -rf build/pyinstaller dist/zim-rpi.AppDir
mkdir -p dist

pyinstaller \
  --noconfirm \
  --clean \
  --onefile \
  --name zim-rpi \
  --workpath /workspace/build/pyinstaller/work \
  --specpath /workspace/build/pyinstaller/spec \
  --distpath /workspace/dist \
  --add-data /workspace/src/web:web \
  --collect-all fastapi \
  --collect-all uvicorn \
  --collect-all pydantic \
  --collect-all PIL \
  --collect-all spidev \
  --collect-all gpiozero \
  src/main.py

APPDIR=/workspace/dist/zim-rpi.AppDir
mkdir -p "$APPDIR/usr/bin" "$APPDIR/usr/share/applications" \
  "$APPDIR/usr/share/icons/hicolor/scalable/apps"
cp /workspace/dist/zim-rpi "$APPDIR/usr/bin/zim-rpi"
cp /workspace/packaging/AppRun "$APPDIR/AppRun"
cp /workspace/packaging/zim-rpi.desktop "$APPDIR/usr/share/applications/zim-rpi.desktop"
cp /workspace/packaging/zim-rpi.desktop "$APPDIR/zim-rpi.desktop"
cp /workspace/packaging/zim-rpi.svg "$APPDIR/usr/share/icons/hicolor/scalable/apps/zim-rpi.svg"
cp /workspace/packaging/zim-rpi.svg "$APPDIR/.DirIcon"
chmod +x "$APPDIR/AppRun" "$APPDIR/usr/bin/zim-rpi"
ln -sf usr/share/applications/zim-rpi.desktop "$APPDIR/zim-rpi.desktop"

curl -fL \
  "https://github.com/AppImage/AppImageKit/releases/download/continuous/runtime-aarch64" \
  -o /tmp/zim-runtime
chmod +x /tmp/zim-runtime
mksquashfs "$APPDIR" /tmp/zim-rpi.squashfs \
  -all-root -noappend -comp zstd -b 1M -root-owned
cat /tmp/zim-runtime /tmp/zim-rpi.squashfs \
  > /workspace/dist/zim-rpi-aarch64.AppImage

chmod +x /workspace/dist/zim-rpi-aarch64.AppImage
