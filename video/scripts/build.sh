#!/usr/bin/env bash
# Usage: scripts/build.sh [voice] [speed]   -> regenerates voice+timing, normalises loudness, builds clips.json
set -euo pipefail
cd "$(dirname "$0")/.."
VOICE=${1:-af_heart}; SPEED=${2:-1.05}
.venv-tts/bin/python scripts/tts_align.py story/script.txt remotion/public "$VOICE" "$SPEED"
ffmpeg -v error -y -i remotion/public/voice.wav -af "loudnorm=I=-16:TP=-2:LRA=7" -ar 44100 remotion/public/voice_norm.wav
mv remotion/public/voice_norm.wav remotion/public/voice.wav
cp story/shots.json remotion/public/shots.json
mkdir -p remotion/public/clips
python3 - <<'PY'
import json,os,glob
m={}
for f in glob.glob('remotion/public/clips/S*.*'):
    n=os.path.basename(f); m[n.split('.')[0]]=n
json.dump(m,open('remotion/public/clips.json','w'),indent=1); print('clips found:',sorted(m))
PY
