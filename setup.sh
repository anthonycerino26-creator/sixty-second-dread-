#!/bin/bash
# Run inside a fresh work folder. Installs libraries and the narration voices.
set -e
pip install --break-system-packages -q kokoro-onnx soundfile cairocffi opencv-python-headless scipy pillow
mkdir -p tts; B=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
[ -s tts/voices-v1.0.bin ] || curl -sfL -o tts/voices-v1.0.bin $B/voices-v1.0.bin
[ -s tts/kokoro-v1.0.onnx ] || curl -sfL -o tts/kokoro-v1.0.onnx $B/kokoro-v1.0.onnx
fc-list | grep -qi anton || echo "WARNING: Anton font missing, pick another bold font"
