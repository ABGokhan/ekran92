#!/usr/bin/env bash
# Boş bir Linux makinede gereken her şeyi kurar. Tekrar çalıştırmak zararsızdır.
set -e
cd "$(dirname "$0")"
pip install --break-system-packages -q numpy scipy piper-tts playwright 2>&1 | grep -i error || true
command -v ffmpeg >/dev/null || { echo "ffmpeg yok"; exit 1; }
M=.onbellek/ses-modeli
if [ ! -s "$M/tr_TR-fahrettin-medium.onnx" ]; then
  mkdir -p "$M"
  curl -fsSL --retry 3 -o /tmp/m.tar.bz2 https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/vits-piper-tr_TR-fahrettin-medium.tar.bz2
  tar xjf /tmp/m.tar.bz2 -C "$M" --strip-components=1 --wildcards '*/tr_TR-fahrettin-medium.onnx' '*/tr_TR-fahrettin-medium.onnx.json' '*/MODEL_CARD'
fi
ls /opt/pw-browsers/chromium* >/dev/null 2>&1 || ls ~/.cache/ms-playwright/chromium* >/dev/null 2>&1 || python3 -m playwright install chromium
echo "kurulum tamam"
