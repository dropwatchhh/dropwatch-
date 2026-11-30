"""Two-voice version of tts_align2: lines start with N| (Nova, af_heart) or R| (Rico, am_adam).
Kokoro narration v2: sentence-level pacing, role-based speed (hook / rules / dialogue / action / ending), punctuation pauses,
pronunciation overrides. Writes <out>/voice.wav (raw) + timing.json (same schema as tts_align.py).
Usage: tts_align2.py script.txt outdir voice [base_speed]"""
import sys, json, re, numpy as np, soundfile as sf
from kokoro import KPipeline
SR = 24000
OVERRIDE = {'Priya': 'pɹˈiə', 'Mara': 'mˈɑɹə'}      # checked with the G2P dump: defaults gave "PRIH-yuh" / doubled r
ACTION = re.compile(r'\b(ran|burst|grabbed|slammed|jumped|rushed|dragged|locked|stepped out|chasing)\b', re.I)
def mark(t):
    for k, v in OVERRIDE.items(): t = re.sub(rf'\b{k}\b', f'[{k}](/{v}/)', t)
    return t
def sentences(line): return [s for s in re.split(r'(?<=[.!?])\s+', line.strip()) if s]
def role(i, n, line):
    if i == 0: return 'hook'
    if i >= n - 2: return 'ending'
    if len(re.findall(r'\bnever\b', line, re.I)) >= 2 or 'three rules' in line.lower(): return 'rules'
    if re.search(r'\b(said|whispered|says|whisper)\b', line, re.I): return 'dialogue'
    if ACTION.search(line): return 'action'
    return 'normal'
SPEED = {'hook': 1.22, 'ending': 0.90, 'rules': 0.93, 'dialogue': 0.93, 'action': 1.05, 'normal': 1.0}
GAP = {'.': 0.16, '?': 0.22, '!': 0.16}
VOICES = {'N': 'af_heart', 'R': 'am_adam'}
def main(src, out, voice='duo', base=1.0):
    raw = [l.strip() for l in open(src, encoding='utf-8') if l.strip()]
    who = [l[0] for l in raw]; lines = [l[2:].strip() for l in raw]
    beat = [l.endswith('~') for l in lines]; lines = [l.rstrip('~').strip() for l in lines]     # trailing ~ = half-second comic pause after the line
    pipe = KPipeline(lang_code='a', repo_id='hexgrad/Kokoro-82M')
    audio, words, lout, t = [], [], [], 0.0
    for i, line in enumerate(lines):
        rl = role(i, len(lines), line); start = t
        ss = sentences(line)
        for j, s in enumerate(ss):
            sp = base * SPEED[rl] + (0.015 if (i + j) % 2 else -0.015)
            ch, off, ws = [], 0.0, []
            for r in pipe(mark(s), voice=VOICES[who[i]], speed=sp):
                a = np.asarray(r.audio)
                for tok in (r.tokens or []):
                    if re.search(r'\w', tok.text) and tok.start_ts is not None: ws.append((tok.text, off + tok.start_ts, off + (tok.end_ts or tok.start_ts + .2)))
                ch.append(a); off += len(a) / SR
            a = np.concatenate(ch)
            nz = np.where(np.abs(a) > 0.012)[0]
            if len(nz): a = a[: min(len(a), nz[-1] + int(0.05 * SR))]      # trim Kokoro's trailing silence; gaps below are then exact
            for w, st, en in ws: words.append({'text': w, 'start': round(t + st, 3), 'end': round(t + en, 3), 'line': i})
            audio.append(a); t += len(a) / SR
            gap = (0.12 if rl == 'hook' else GAP.get(s[-1], 0.2)) + (0.10 if rl == 'rules' else 0) + (0.10 if rl == 'ending' else 0)
            if j == len(ss) - 1: gap += 0.45 if rl == 'hook' else 0.05
            audio.append(np.zeros(int(gap * SR), dtype=np.float32)); t += gap
        if beat[i]: audio.append(np.zeros(int(0.5 * SR), dtype=np.float32)); t += 0.5
        lout.append({'i': i, 'who': who[i], 'text': line, 'start': round(start, 3), 'end': round(t - 0.2, 3), 'role': rl})
    y = np.concatenate(audio).astype(np.float32); sf.write(f'{out}/voice.wav', y, SR)
    json.dump({'duration': round(t, 3), 'voice': voice, 'speed': base, 'lines': lout, 'words': words}, open(f'{out}/timing.json', 'w'), indent=1)
    sp = sum(w['end'] - w['start'] for w in words)
    print(f'{voice}: {len(words)} words, {t:.1f}s total, speech-only rate {len(words)/sp:.2f} words/s, overall {len(words)/t:.2f} words/s')
if __name__ == '__main__': main(sys.argv[1], sys.argv[2], 'duo', float(sys.argv[3]) if len(sys.argv) > 3 else 1.0)
