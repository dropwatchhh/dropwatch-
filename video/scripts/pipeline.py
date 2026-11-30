#!/usr/bin/env python3
"""Daily short-video pipeline.  Usage: scripts/pipeline.py run YYYY-MM-DD [job-folder-name ...] | status YYYY-MM-DD | library
Jobs live in video/daily/<date>/<NN-slug>/{script.txt,plan.json}. See .claude/skills/roblox-horror-short/DAILY.md"""
import json, os, re, sys, subprocess, random, shutil, glob, html, hashlib, datetime, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUB, LIB, SFX = ROOT/'remotion/public', ROOT/'remotion/public/library/clips', ROOT/'remotion/public/sfx'
STATE, DAILY, OUT = ROOT/'state', ROOT/'daily', ROOT/'out'
FPS, TAIL, MIN_SEC, TARGET_LUFS = 30, 1.2, 60.0, -16.8
MAX_BYTES = 14_300_000          # keeps each file under the 15 MB limit of the phone preview page
VOICES = {'af_heart', 'am_michael', 'bm_george'}
SFX_GAIN = {'knock': 0, 'door_slam': 0, 'heartbeat': -2, 'whoosh': 8, 'riser': 2, 'sting': -3, 'static': 2, 'bell': 6, 'creak': 3, 'growl': 0, 'wind': 8, 'whisper': 6}
VEXT = ('.mp4', '.mov', '.webm', '.m4v')

def sh(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode: raise RuntimeError(f"{' '.join(map(str, cmd))[:200]}\n{r.stderr[-800:]}")
    return r
def probe(path, entries, stream=None):
    c = ['ffprobe', '-v', 'error'] + (['-select_streams', stream] if stream else []) + ['-show_entries', entries, '-of', 'json', str(path)]
    return json.loads(sh(c).stdout)
def jload(p, default):
    try: return json.loads(Path(p).read_text())
    except Exception: return default
def jsave(p, d): Path(p).parent.mkdir(parents=True, exist_ok=True); Path(p).write_text(json.dumps(d, indent=1, ensure_ascii=False))

# ---------------- library ----------------
def tags(): return jload(ROOT/'scripts/tags.json', {})['tags']
def clip_index():
    idx = {}
    for f in sorted(LIB.glob('*')):
        if f.suffix.lower() not in VEXT: continue
        try: d = float(probe(f, 'format=duration')['format']['duration'])
        except Exception: continue
        idx.setdefault(f.name.split('__')[0], []).append((f'library/clips/{f.name}', d))
    return idx

def library_status():
    idx, T = clip_index(), tags(); rows = []
    for t, m in T.items():
        have = len(idx.get(t, []))
        rows.append(dict(tag=t, priority=m['priority'], have=have, want=m['want'], seconds=m['seconds'], desc=m['desc'], missing=max(0, m['want'] - have)))
    rows.sort(key=lambda r: (r['priority'], r['tag']))
    return rows

def top5_missing(rows):
    return [r for r in rows if r['priority'] == 1 and r['have'] == 0] or [r for r in rows if r['missing']][:5]

def library_md(rows):
    L = ['# Clip library status', '', 'Files go in `video/remotion/public/library/clips/` and are named `<tag>__<anything>.mp4`, e.g. `door_close__01.mp4`.', '',
         '| | tag | have/want | length | what to record |', '|---|---|---|---|---|']
    for r in rows:
        mark = '★ MUST RECORD' if r['priority'] == 1 and r['have'] == 0 else ('★' if r['priority'] == 1 else '')
        L.append(f"| {mark} | `{r['tag']}` | {r['have']}/{r['want']} | {r['seconds']}s | {r['desc']} |")
    return '\n'.join(L) + '\n'

def pick_clip(tag, idx, usage, used, rng):
    T = tags(); order = [tag] + T.get(tag, {}).get('fallback', [])
    for t in order:
        c = idx.get(t, [])
        fresh = [x for x in c if x[0] not in used] or c
        if fresh:
            fresh.sort(key=lambda x: (usage.get(x[0], 0), rng.random()))
            return fresh[0]
    return None

# ---------------- story checks ----------------
def ngrams(text, n=5):
    w = re.findall(r"[a-z']+", text.lower()); return {' '.join(w[i:i+n]) for i in range(len(w) - n + 1)}
def story_check(job_dir, plan, script, log):
    errs = []
    if any(e['slug'] == plan['slug'] for e in log): errs.append(f"slug '{plan['slug']}' already in story log")
    mine = ngrams(script)
    others = [p for p in list(DAILY.glob('*/*/script.txt')) + [ROOT/'story/script.txt'] if p.resolve() != (job_dir/'script.txt').resolve()]
    for p in others:
        o = ngrams(p.read_text())
        if mine and o and len(mine & o) / len(mine) > 0.08: errs.append(f"script too similar to {p.relative_to(ROOT)}")
    return errs

# ---------------- prepare one job ----------------
def prepare(job_dir, date, idx, usage, log):
    plan = jload(job_dir/'plan.json', None); assert plan, 'missing plan.json'
    script = (job_dir/'script.txt').read_text(); lines = [l.strip() for l in script.splitlines() if l.strip()]
    for k in ('title', 'slug', 'voice', 'caption', 'hashtags', 'line_tags', 'setting', 'threat', 'twist', 'logline'): assert k in plan, f'plan.json missing {k}'
    assert plan['voice'] in VOICES, f"voice must be one of {sorted(VOICES)}"
    assert len(plan['line_tags']) == len(lines), f"line_tags ({len(plan['line_tags'])}) must match script lines ({len(lines)})"
    T = tags()
    for lt in plan['line_tags']:
        for t in lt: assert t in T, f'unknown tag {t}'
    log[:] = [e for e in log if not (e['date'] == date and e['slug'] == plan['slug'])]   # makes re-runs of one job safe
    errs = story_check(job_dir, plan, script, log)
    assert not errs, '; '.join(errs)

    name = job_dir.name; work = PUB/'jobs'/date/name; work.mkdir(parents=True, exist_ok=True)
    speed = float(plan.get('speed', 1.05)); timing = None
    for attempt in range(3):
        sh([str(ROOT/'.venv-tts/bin/python'), str(ROOT/'scripts/tts_align.py'), str(job_dir/'script.txt'), str(work), plan['voice'], str(speed)])
        timing = jload(work/'timing.json', None); total = timing['duration'] + TAIL
        if total >= MIN_SEC + 1.0: break
        if attempt == 2 or speed <= 0.86: raise AssertionError(f'script too short: {total:.1f}s with {len(timing["words"])} words; write about 230-260 words')
        speed = max(0.85, round(speed * 0.92, 3))
    plan['speed'] = speed
    total = timing['duration'] + TAIL
    # voice normalised so it is clearly the loudest element
    sh(['ffmpeg', '-v', 'error', '-y', '-i', str(work/'voice.wav'), '-af', 'loudnorm=I=-16:TP=-2:LRA=7', '-ar', '44100', str(work/'voice_n.wav')])
    os.replace(work/'voice_n.wav', work/'voice.wav')

    seed = int(hashlib.md5((date + plan['slug']).encode()).hexdigest()[:8], 16)
    rng = random.Random(seed)
    # shots: ~3 s each, tags cycle through the tags listed for that script line
    L = timing['lines']; bounds = [0.0] + [L[i]['start'] for i in range(1, len(L))] + [total]
    shots, used, sid = [], set(), 0
    for i, lt in enumerate(plan['line_tags']):
        a, b = bounds[i], bounds[i + 1]; n = max(1, round((b - a) / 3.0))
        for k in range(n):
            f0 = round((a + (b - a) * k / n) * FPS); f1 = round((a + (b - a) * (k + 1) / n) * FPS)
            if i == len(L) - 1 and k == n - 1: f1 = int(total * FPS)
            tag = lt[k % len(lt)]; c = pick_clip(tag, idx, usage, used, rng)
            move = ['in', 'out', 'pan', 'in'][rng.randrange(4)]
            shot = dict(id=sid, tag=tag, clip=None, clipStartFrame=0, clipUsable=0, from_=f0, to=f1, move=move)
            if c:
                used.add(c[0]); usage[c[0]] = usage.get(c[0], 0) + 1
                need = (f1 - f0) / FPS; start = rng.uniform(0, max(0, c[1] - need - 0.1)) if c[1] > need + 0.2 else 0.0
                shot.update(clip=c[0], clipStartFrame=int(start * FPS), clipUsable=int((c[1] - start) * FPS), clipFile=c[0])
            shots.append(shot); sid += 1
    draft = any(s['clip'] is None for s in shots)
    frames_real = sum(s['to'] - s['from_'] for s in shots if s['clip']); frames_all = sum(s['to'] - s['from_'] for s in shots)
    props = dict(durationInFrames=int(total * FPS), draft=draft,
                 words=[dict(text=w['text'], start=w['start'], end=w['end']) for w in timing['words']],
                 shots=[{('from' if k == 'from_' else k): v for k, v in s.items() if k != 'clipFile'} for s in shots])
    jsave(work/'props.json', props)

    # audio: voice + ducked music + SFX, two-pass loudnorm to TARGET_LUFS
    mus = work/'music.wav'
    sh([str(ROOT/'scripts/make_music.sh'), str(mus), str(plan.get('music', {}).get('seed', seed % 97)), str(int(total) + 2)])
    sfx_ev = []
    for e in plan.get('sfx', []):
        Lx = L[e['line']]; t = Lx['start'] + e.get('frac', 0) * (Lx['end'] - Lx['start'])
        assert (SFX/f"{e['name']}.wav").exists(), f"unknown sfx {e['name']}"
        sfx_ev.append((e['name'], t))
    mix_audio(work, total, sfx_ev)
    meta = dict(name=name, date=date, plan=plan, total=total, draft=draft, real_pct=round(100 * frames_real / frames_all), n_shots=len(shots),
                clips_used=sorted({s['clipFile'] for s in shots if s.get('clipFile')}), missing_tags=sorted({s['tag'] for s in shots if not s['clip']}),
                hook_end=L[0]['end'], words=len(timing['words']), max_shot=max(s['to'] - s['from_'] for s in shots) / FPS)
    jsave(work/'meta.json', meta)
    log.append(dict(date=date, slug=plan['slug'], title=plan['title'], voice=plan['voice'], narrator=plan.get('narrator', ''), setting=plan['setting'], threat=plan['threat'], twist=plan['twist'], logline=plan['logline']))
    return meta

def mix_audio(work, total, sfx_ev, extra_gain_db=0.0):
    ins = ['-i', str(work/'voice.wav'), '-i', str(work/'music.wav')]
    for n, _ in sfx_ev: ins += ['-i', str(SFX/f'{n}.wav')]
    f = ['[0:a]asplit=2[v1][v2]', '[1:a][v2]sidechaincompress=threshold=0.02:ratio=10:attack=15:release=500[md]']
    mix = ['[v1]', '[md]']
    for k, (n, t) in enumerate(sfx_ev):
        ms = int(t * 1000); g = -6 + SFX_GAIN.get(n, 0)
        f.append(f'[{k+2}:a]adelay={ms}|{ms},volume={g}dB[s{k}]'); mix.append(f'[s{k}]')
    chain = f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0:duration=longest,atrim=0:{total:.3f},apad=whole_dur={total:.3f}"
    def run(tail, out):
        fc = ';'.join(f) + f';{chain},{tail}[o]'
        return subprocess.run(['ffmpeg', '-v', 'info', '-y', *ins, '-filter_complex', fc, '-map', '[o]', '-ar', '44100', '-ac', '2', *out], capture_output=True, text=True)
    r = run(f'loudnorm=I={TARGET_LUFS}:TP=-1.5:LRA=7:print_format=json', ['-f', 'null', '-'])
    m = json.loads(re.search(r'\{[^{}]*"input_i"[^{}]*\}', r.stderr, re.S).group(0))
    tail = (f"loudnorm=I={TARGET_LUFS}:TP=-1.5:LRA=7:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
            f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,volume={extra_gain_db}dB,alimiter=limit=0.89")
    r = run(tail, [str(work/'mix.wav')]); assert (work/'mix.wav').exists(), r.stderr[-500:]

# ---------------- render, mux, QC ----------------
def loudness(path):
    r = subprocess.run(['ffmpeg', '-nostats', '-i', str(path), '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True)
    s = r.stderr[r.stderr.rindex('Summary:'):]
    return float(re.search(r'I:\s+(-?[\d.]+) LUFS', s).group(1)), float(re.search(r'Peak:\s+(-?[\d.]+) dBFS', s).group(1))

def encode(silent, mix, out, total):
    audio_br = 128_000; bits = MAX_BYTES * 0.93 * 8; vb = int(bits / total - audio_br)
    for _ in range(4):
        sh(['ffmpeg', '-v', 'error', '-y', '-i', str(silent), '-i', str(mix), '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-b:v', str(vb),
            '-maxrate', str(int(vb * 1.3)), '-bufsize', str(vb * 2), '-pix_fmt', 'yuv420p', '-r', str(FPS), '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', '-t', f'{total:.3f}', str(out)])
        if Path(out).stat().st_size <= MAX_BYTES: return
        vb = int(vb * 0.85)
    raise RuntimeError('could not get file under size limit')

def qc(final, meta, work):
    P = {}; fails = []
    v = probe(final, 'stream=codec_type,codec_name,width,height,r_frame_rate,duration', None)['streams']
    vs = next(s for s in v if s['codec_type'] == 'video'); aus = [s for s in v if s['codec_type'] == 'audio']
    dur = float(probe(final, 'format=duration')['format']['duration'])
    P.update(duration=round(dur, 1), resolution=f"{vs['width']}x{vs['height']}", fps=vs['r_frame_rate'], size_mb=round(Path(final).stat().st_size / 1e6, 1))
    if dur < MIN_SEC: fails.append(f'length {dur:.1f}s < 60s')
    if (vs['width'], vs['height']) != (1080, 1920): fails.append('resolution not 1080x1920')
    if vs['r_frame_rate'] != '30/1': fails.append('fps not 30')
    if not aus: fails.append('no audio stream')
    I, pk = loudness(final); P.update(lufs=I, peak_db=pk)
    if abs(I - TARGET_LUFS) > 1.0: fails.append(f'loudness {I} LUFS')
    if pk > -0.3: fails.append(f'peak {pk} dBFS')
    timing = jload(work/'timing.json', {}); words = timing['words']; ok = 0; N = 14
    from PIL import Image
    for k in range(N):
        w = words[int((k + 0.5) * len(words) / N)]; t = (w['start'] + w['end']) / 2
        png = Path(tempfile.mkdtemp())/'f.png'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', str(final), '-frames:v', '1', '-vf', 'crop=1000:380:40:1060', str(png)], capture_output=True)
        try:
            im = Image.open(png).convert('RGB'); px = im.getdata()
            n = sum(1 for r, g, b in px if r > 200 and g > 215 and b < 110)
        except Exception: n = 0
        ok += n > 500
    P['caption_samples'] = f'{ok}/{N}'
    if ok < 0.85 * N: fails.append(f'captions visible in only {ok}/{N} samples')
    P.update(shots=meta['n_shots'], longest_shot=round(meta['max_shot'], 1), hook_seconds=round(meta['hook_end'], 1))
    if meta['n_shots'] < dur / 4.2: fails.append('too few cuts')
    if meta['max_shot'] > 5.5: fails.append('a shot is longer than 5.5s')
    if meta['hook_end'] > 4.3: fails.append(f"hook line ends at {meta['hook_end']:.1f}s (>4.3s)")
    return P, fails

def render(jobs):
    jf = OUT/'_jobs.json'; jsave(jf, jobs)
    r = subprocess.run(['node', str(ROOT/'remotion/render.mjs'), str(jf)], cwd=ROOT/'remotion', capture_output=True, text=True)
    sys.stdout.write(r.stdout[-600:])
    if r.returncode: raise RuntimeError('render failed: ' + (r.stderr or r.stdout)[-1500:])

# ---------------- report ----------------
def write_report(date, results, rows):
    od = OUT/date; dd = DAILY/date
    miss = top5_missing(rows)
    def badge(r): return 'DRAFT' if r['meta']['draft'] else 'FINAL'
    md = [f'# Daily shorts report: {date}', '', f"{len([r for r in results if r.get('file')])} of {len(results)} videos rendered. Nothing was posted to TikTok.", '']
    for r in results:
        md += [f"## {r['name']}  [{badge(r) if r.get('meta') else 'FAILED'}]"]
        if r.get('error'): md += [f"- FAILED: {r['error']}", '']; continue
        m, p = r['meta'], r['meta']['plan']
        md += [f"- Title: **{p['title']}**", f"- Caption: {p['caption']}", f"- Hashtags: {' '.join(p['hashtags'])}", f"- File: `{r['file']}` ({r['qc']['size_mb']} MB, {r['qc']['duration']}s, {r['qc']['resolution']}, {r['qc']['lufs']} LUFS)",
               f"- Voice: {p['voice']}; real footage {m['real_pct']}% of screen time; placeholder tags: {', '.join(m['missing_tags']) or 'none'}",
               f"- QC: {'all checks passed' if not r['fails'] else 'PROBLEMS: ' + '; '.join(r['fails'])}", '']
    md += ['## Clips to record next', ''] + [f"- ★ `{r['tag']}` ({r['have']}/{r['want']}): {r['desc']}" for r in miss] + ['', 'Full list: `video/library/STATUS.md`. How to record: `video/RECORDING_GUIDE.md`.']
    (od/'REPORT.md').write_text('\n'.join(md) + '\n'); dd.mkdir(parents=True, exist_ok=True); (dd/'REPORT.md').write_text('\n'.join(md) + '\n')
    cards = ''
    for r in results:
        if r.get('error') or not r.get('file'): cards += f"<section><h2>{html.escape(r['name'])} <b class=bad>FAILED</b></h2><p>{html.escape(r.get('error', ''))}</p></section>"; continue
        p, m = r['meta']['plan'], r['meta']; tagtxt = html.escape(' '.join(p['hashtags'])); cap = html.escape(p['caption'])
        cards += (f"<section><h2>{html.escape(p['title'])} <b class={'warn' if m['draft'] else 'ok'}>{badge(r)}</b></h2>"
                  f"<video controls playsinline preload=metadata src=\"{r['file']}\"></video>"
                  f"<p class=cap>{cap}</p><p class=tags>{tagtxt}</p>"
                  f"<p class=qc>{r['qc']['duration']}s · {r['qc']['resolution']} · {r['qc']['lufs']} LUFS · {r['qc']['size_mb']} MB · {m['real_pct']}% real footage<br>"
                  f"{'QC passed' if not r['fails'] else 'QC problems: ' + html.escape('; '.join(r['fails']))}</p></section>")
    miss_html = ''.join(f"<li><b>{r['tag']}</b> ({r['have']}/{r['want']}): {html.escape(r['desc'])}</li>" for r in miss)
    page = f"""<!doctype html><html lang=en><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Shorts {date}</title><style>
:root{{--bg:#fff;--fg:#1a1a1a;--card:#f3f1ee;--mut:#666;--ok:#1a7f37;--warn:#b35c00;--bad:#c0262d}}@media(prefers-color-scheme:dark){{:root{{--bg:#141212;--fg:#eee;--card:#211d1d;--mut:#aaa;--ok:#56d364;--warn:#ffa657;--bad:#ff7b72}}}}
body{{margin:0;padding:16px;background:var(--bg);color:var(--fg);font:16px/1.45 system-ui,sans-serif;max-width:560px;margin:auto}}section{{background:var(--card);border-radius:14px;padding:14px;margin:16px 0}}
video{{width:100%;border-radius:10px;background:#000}}h1{{font-size:22px}}h2{{font-size:18px;margin:0 0 10px}}b.ok{{color:var(--ok)}}b.warn{{color:var(--warn)}}b.bad{{color:var(--bad)}}.tags{{color:var(--mut)}}.qc{{font-size:13px;color:var(--mut)}}li{{margin:6px 0}}</style></head><body>
<h1>Shorts for {date}</h1><p class=qc>Nothing has been posted. DRAFT = at least one shot is a placeholder.</p>{cards}
<section><h2>Record these next</h2><ul>{miss_html or '<li>Library complete.</li>'}</ul></section></body></html>"""
    (od/'index.html').write_text(page)

# ---------------- main ----------------
def run(date, only=None):
    od = OUT/date; (od/'_work').mkdir(parents=True, exist_ok=True)
    idx = clip_index(); usage = jload(STATE/'clip_usage.json', {}); log = jload(STATE/'story_log.json', [])
    jobs = sorted(p for p in (DAILY/date).glob('*') if (p/'plan.json').exists() and (not only or p.name in only))
    results = []; todo = []
    for jd in jobs:
        res = dict(name=jd.name)
        try:
            res['meta'] = prepare(jd, date, idx, usage, log); todo.append(res)
        except Exception as e:
            res['error'] = f'prepare: {e}'; print('FAILED', jd.name, e)
        results.append(res)
    jsave(STATE/'clip_usage.json', usage); jsave(STATE/'story_log.json', log)
    def rjobs(rs): return [dict(props=str(PUB/'jobs'/date/r['name']/'props.json'), out=str(od/'_work'/f"{r['name']}_silent.mp4")) for r in rs]
    if todo:
        render(rjobs(todo))
        for r in todo:
            meta = r['meta']; work = PUB/'jobs'/date/r['name']
            final = od/(f"{r['name']}{'_DRAFT' if meta['draft'] else ''}.mp4")
            sil = od/'_work'/f"{r['name']}_silent.mp4"
            for attempt in range(3):
                encode(sil, work/'mix.wav', final, meta['total'])
                P, fails = qc(final, meta, work)
                lf = [x for x in fails if x.startswith('loudness') or x.startswith('peak')]
                if lf and attempt < 2:      # fix audio level and re-mux
                    I = P['lufs']; sfx_ev = []; plan = meta['plan']
                    tim = jload(work/'timing.json', {}); L = tim['lines']
                    for e in plan.get('sfx', []): sfx_ev.append((e['name'], L[e['line']]['start'] + e.get('frac', 0) * (L[e['line']]['end'] - L[e['line']]['start'])))
                    mix_audio(work, meta['total'], sfx_ev, extra_gain_db=round(TARGET_LUFS - I, 2)); continue
                cf = [x for x in fails if 'captions' in x]
                if cf and attempt < 1:      # re-render once if captions did not show
                    render(rjobs([r])); continue
                break
            r.update(file=final.name, qc=P, fails=fails); print(r['name'], 'QC', 'OK' if not fails else fails)
    rows = library_status(); (ROOT/'library').mkdir(exist_ok=True); (ROOT/'library/STATUS.md').write_text(library_md(rows))
    for r in results:
        if r.get('meta'): r['meta'] = {k: v for k, v in r['meta'].items()}
    write_report(date, results, rows)
    jsave(DAILY/date/'qc.json', [{k: v for k, v in r.items() if k != 'meta'} | ({'draft': r['meta']['draft'], 'real_pct': r['meta']['real_pct']} if r.get('meta') else {}) for r in results])
    print('done', date, sum(1 for r in results if r.get('file')), '/', len(results))

if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'run': run(sys.argv[2], sys.argv[3:] or None)
    elif cmd == 'status':
        log = jload(STATE/'story_log.json', []); print(sum(1 for e in log if e['date'] == sys.argv[2]))
    elif cmd == 'library':
        rows = library_status(); (ROOT/'library').mkdir(exist_ok=True); (ROOT/'library/STATUS.md').write_text(library_md(rows)); print(library_md(rows))
    else: print(__doc__)
