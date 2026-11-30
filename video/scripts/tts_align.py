"""Narration + word timings with Kokoro (Apache-2.0). Usage:
   .venv-tts/bin/python scripts/tts_align.py story/script.txt remotion/public [voice] [speed]
Writes <out>/voice.wav and <out>/timing.json  (lines[] and words[] in seconds)."""
import sys, json, re, numpy as np, soundfile as sf
from kokoro import KPipeline
src, out = sys.argv[1], sys.argv[2]
voice = sys.argv[3] if len(sys.argv) > 3 else 'af_heart'
speed = float(sys.argv[4]) if len(sys.argv) > 4 else 1.05
SR = 24000
lines = [l.strip() for l in open(src, encoding='utf-8') if l.strip()]
pipe = KPipeline(lang_code=voice[0], repo_id='hexgrad/Kokoro-82M')
audio, words, linesout, t = [], [], [], 0.0
for i, line in enumerate(lines):
    chunks, ws, off = [], [], 0.0
    for r in pipe(line, voice=voice, speed=speed):
        a = np.asarray(r.audio)
        for tok in (r.tokens or []):
            if re.search(r'\w', tok.text) and tok.start_ts is not None:
                ws.append([tok.text, off + tok.start_ts, off + (tok.end_ts or tok.start_ts + .2)])
        chunks.append(a); off += len(a) / SR
    a = np.concatenate(chunks)
    # trim silence at the tail to keep pacing tight, then add a short breath gap
    gap = 0.38 if i == 0 else 0.22
    start = t
    for w, s, e in ws: words.append({'text': w, 'start': round(start + s, 3), 'end': round(start + e, 3), 'line': i})
    audio.append(a); t += len(a) / SR
    linesout.append({'i': i, 'text': line, 'start': round(start, 3), 'end': round(t, 3)})
    audio.append(np.zeros(int(gap * SR), dtype=np.float32)); t += gap
y = np.concatenate(audio).astype(np.float32)
sf.write(f'{out}/voice.wav', y, SR)
json.dump({'duration': round(t, 3), 'voice': voice, 'speed': speed, 'lines': linesout, 'words': words},
          open(f'{out}/timing.json', 'w'), indent=1)
print('duration', round(t, 2), 's;', len(words), 'words')
