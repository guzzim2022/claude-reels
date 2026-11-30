#!/usr/bin/env bash
# One-time setup for a fresh workspace. Idempotent. Usage: bash tools/setup.sh
set -e
export REEL_HOME="${REEL_HOME:-$HOME/reelwork}"
mkdir -p "$REEL_HOME/models" && cd "$REEL_HOME"
pip install --break-system-packages -q kokoro-onnx soundfile numpy 2>&1 | tail -1 || true
[ -d node_modules/gsap ] || npm install --silent gsap hyperframes@0.9.106
B=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
[ -f models/kokoro.onnx ] || curl -sL -o models/kokoro.onnx $B/kokoro-v1.0.int8.onnx
[ -f models/voices.bin ]  || curl -sL -o models/voices.bin  $B/voices-v1.0.bin
ls -la models; which ffmpeg google-chrome >/dev/null && echo "ffmpeg + chrome ok"
echo "REEL_HOME=$REEL_HOME"
