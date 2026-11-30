#!/usr/bin/env bash
# Idempotent setup for a fresh container (cloud runs start empty). Everything installs inside video/.
set -euo pipefail
cd "$(dirname "$0")/.."
if ! .venv-tts/bin/python -c "import kokoro, soundfile" 2>/dev/null; then
  python3.12 -m venv .venv-tts
  .venv-tts/bin/pip install -q torch --index-url https://download.pytorch.org/whl/cpu || .venv-tts/bin/pip install -q torch
  .venv-tts/bin/pip install -q kokoro==0.9.4 soundfile
fi
[ -d remotion/node_modules ] || (cd remotion && npm ci --silent)
[ -f remotion/public/sfx/knock.wav ] || scripts/make_sfx.sh >/dev/null
echo "bootstrap ok"
