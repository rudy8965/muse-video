#!/usr/bin/env bash
# Siapkan komputer untuk membuat video gaya 3D Arga. Aman dijalankan berulang.
# Pakai: bash alat/siapkan.sh
set -euo pipefail
cd "$(dirname "$0")/.."

SUDO=""
if [ "$(id -u)" != "0" ] && command -v sudo >/dev/null; then SUDO="sudo"; fi
if command -v apt-get >/dev/null; then
  $SUDO apt-get update -q
  $SUDO apt-get install -y -q git ffmpeg python3 python3-pip fonts-dejavu-core \
    libxrender1 libxxf86vm1 libxfixes3 libxi6 libxkbcommon0 libsm6 libgl1 libegl1
fi

PY=${PYTHON:-python3}
ver=$($PY -c 'import sys; print("%d.%d" % sys.version_info[:2])')
if [ "$ver" != "3.13" ]; then
  echo "PERINGATAN: Blender bpy 5.3.1 butuh Python 3.13, di sini Python $ver."
  echo "Pasang Python 3.13 (misalnya lewat uv atau pyenv), lalu jalankan: PYTHON=python3.13 bash alat/siapkan.sh"
fi
$PY -m pip install -q -r alat/requirements.txt

$PY alat/muse.py siapkan
echo "Siap. Coba: $PY alat/muse.py still _templat --frame 1,45"
