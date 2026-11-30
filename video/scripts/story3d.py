#!/usr/bin/env python3
"""True-3D story pipeline.  Usage:
   scripts/story3d.py prep   DATE_DIR [job ...]         voice, shots, audio  (daily/<DATE_DIR>/<NN-slug>/{script.txt,plan3d.json})
   scripts/story3d.py render DATE_DIR job [--sample N] [--scale S]   render 3D frames (sample = first N seconds)
   scripts/story3d.py finish DATE_DIR job [--sample N]               post (bloom/grade), mux, encode, QC, report"""
import sys, os, json, math, subprocess, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pipeline as P
ROOT, PUB, DAILY, OUT, STATE = P.ROOT, P.PUB, P.DAILY, P.OUT, P.STATE
FPS = 30
PRESET = {
 'push': dict(cam='push', dist=10, h=3.0, fov=100), 'pull': dict(cam='pull', dist=10, h=3.0, fov=100), 'low': dict(cam='low', dist=9, h=0.8, fov=100),
 'high': dict(cam='high', dist=15, h=5, fov=95), 'orbit': dict(cam='orbit', dist=10, h=3.0, fov=100), 'dutch': dict(cam='dutch', dist=9, h=2.8, fov=100),
 'close': dict(cam='close', dist=5.0, h=0.6, fov=85), 'med': dict(cam='push', dist=7, h=2.0, fov=92), 'rise': dict(cam='rise', dist=11, h=3, fov=100), 'wide': dict(cam='push', dist=24, h=7, fov=100)}
YOFF = {'close': 4.8, 'med': 3.8, 'push': 3.4, 'low': 3.6, 'orbit': 3.4, 'dutch': 3.4, 'pull': 3.4, 'rise': 3.4, 'high': 3.0, 'wide': 3.0}

def jobdir(date, name): return DAILY/date/name
def workdir(date, name): return PUB/'jobs'/date/name

def build_shots(plan, timing, total):
    L = timing['lines']; bounds = [0.0] + [L[i]['start'] for i in range(1, len(L))] + [total]; shots = []
    for i, sp in enumerate(plan['specs']):
        a, b = bounds[i], bounds[i + 1]; n = max(1, round((b - a) / 3.0))
        for k in range(n):
            f0 = round((a + (b - a) * k / n) * FPS); f1 = round((a + (b - a) * (k + 1) / n) * FPS)
            if i == len(L) - 1 and k == n - 1: f1 = int(total * FPS)
            cn = sp['cams'][k % len(sp['cams'])]; pr = dict(PRESET[cn])
            if 'dist' in sp and cn != 'close': pr['dist'] = sp['dist']
            if 'h' in sp and cn != 'close': pr['h'] = sp['h']
            fx, fy, fz = sp['f']; fy = fy if fy > 0 else YOFF[cn]
            if sp.get('actors') and cn in ('close', 'med') and sp['actors'][0].get('s', 1) < 1: fy *= max(0.8, sp['actors'][0]['s'])
            ang = sp.get('ang', 0.0) + (0.28 if k % 2 else -0.12) + (0.1 if i % 2 else 0)
            sh = dict(**{'from': f0, 'to': f1}, set=sp['set'], room=sp.get('room'), focus=[fx, fy, fz], cam=pr['cam'], dist=pr['dist'], h=pr['h'], fov=pr['fov'], ang=ang,
                      actors=sp.get('actors', []), lamps=sp.get('lamps', False))
            if sp.get('m'): sh['monster'] = sp['m']
            if sp.get('bus'): sh['bus'] = sp['bus']
            shots.append(sh)
    return shots

def prep(date, name):
    jd, wd = jobdir(date, name), workdir(date, name); wd.mkdir(parents=True, exist_ok=True)
    plan = P.jload(jd/'plan3d.json', None); script = (jd/'script.txt').read_text(); lines = [l.strip() for l in script.splitlines() if l.strip()]
    log = P.jload(STATE/'story_log.json', [])
    assert len(plan['specs']) == len(lines), 'specs must match script lines'
    log[:] = [e for e in log if not (e['date'] == date and e['slug'] == plan['slug'])]
    errs = P.story_check(jd, plan, script, log); assert not errs, errs
    assert len(lines[0].split()) <= 8, 'hook must be 8 words or fewer'
    speed = float(plan.get('speed', 1.05))
    for attempt in range(3):
        P.sh([str(ROOT/'.venv-tts/bin/python'), str(ROOT/'scripts/tts_align.py'), str(jd/'script.txt'), str(wd), plan['voice'], str(speed)])
        timing = P.jload(wd/'timing.json', None); total = timing['duration'] + P.TAIL
        if total >= P.MIN_SEC + 1.0: break
        speed = max(0.85, round(speed * 0.92, 3))
    assert total >= P.MIN_SEC + 1.0, f'too short {total:.1f}s'
    P.sh(['ffmpeg', '-v', 'error', '-y', '-i', str(wd/'voice.wav'), '-af', 'loudnorm=I=-16:TP=-2:LRA=7', '-ar', '44100', str(wd/'voice_n.wav')]); os.replace(wd/'voice_n.wav', wd/'voice.wav')
    shots = build_shots(plan, timing, total); sets = sorted({s['set'] if s['set'] != 'redstreet' else 'street' for s in shots})
    props = dict(durationInFrames=int(total * FPS), words=[dict(text=w['text'], start=w['start'], end=w['end']) for w in timing['words']], shots=shots, sets=sets, town=plan.get('town', 'marlow'))
    P.jsave(wd/'props3d.json', props)
    P.sh([str(ROOT/'scripts/make_music.sh'), str(wd/'music.wav'), str(plan['music']['seed']), str(int(total) + 2)])
    L = timing['lines']; sfx_ev = []
    for e in plan['sfx']:
        x = L[e['line']]; sfx_ev.append((e['name'], x['start'] + e.get('frac', 0) * (x['end'] - x['start'])))
    P.mix_audio(wd, total, sfx_ev)
    meta = dict(name=name, date=date, plan=plan, total=total, draft=False, real_pct=100, n_shots=len(shots), clips_used=[], missing_tags=[], hook_end=L[0]['end'], words=len(timing['words']), max_shot=max(s['to'] - s['from'] for s in shots) / FPS, sfx_ev=sfx_ev)
    P.jsave(wd/'meta.json', meta)
    log.append(dict(date=date, slug=plan['slug'], title=plan['title'], voice=plan['voice'], narrator=plan['narrator'], setting=plan['setting'], threat=plan['threat'], twist=plan['twist'], logline=plan['logline']))
    P.jsave(STATE/'story_log.json', log); print('prepared', name, f'{total:.1f}s', len(shots), 'shots', sets)


import re as _re
def dup_frames(video, thr=3.0):
    """Frame indexes whose top half equals the bottom half (flaky WebGL read-back glitch)."""
    vf = "scale=270:480,split[a][b];[a]crop=iw*0.18:ih/2:0:0[t];[b]crop=iw*0.18:ih/2:0:ih/2[u];[t][u]blend=all_mode=difference,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-"
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(video), '-vf', vf, '-f', 'null', '-'], capture_output=True, text=True)
    bad, cur = [], -1
    for line in r.stdout.splitlines():
        m = _re.match(r'frame:(\d+)', line)
        if m: cur = int(m.group(1))
        m = _re.search(r'YAVG=([\d.]+)', line)
        if m and float(m.group(1)) < thr: bad.append(cur)
    return bad

def glitch_frames(video):
    return dup_frames(video)   # exact-duplicate / black frames only; the real fix is rendering with ONE browser tab

def runs_of(bad, pad=1):
    runs = []
    for f in sorted(bad):
        if runs and f <= runs[-1][1] + 2: runs[-1][1] = f
        else: runs.append([f, f])
    return [[max(0, a - pad), b + pad] for a, b in runs]

def read_frames(video, w, h):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(video), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True)
    sz = w * h * 3; return [r.stdout[i:i + sz] for i in range(0, len(r.stdout), sz)]

def repair(date, name, sil, props, sample=0, scale=0.5):
    od = OUT/date; bad = glitch_frames(sil); print('glitched frames found:', len(bad))
    if not bad: return
    repl = {}                                   # frame index -> good raw frame
    todo = set(bad)
    for attempt in range(4):
        if not todo: break
        runs = runs_of(todo); jobs = []
        for a, b in runs: jobs.append(dict(props=props, out=str(od/f'_rep_{a}_{b}.mp4'), comp='Story3D', scale=scale, concurrency=1, crf=14, frameRange=[a, b]))
        P.render(jobs)
        for (a, b), j in zip(runs, jobs):
            fr = read_frames(j['out'], int(1080 * scale), int(1920 * scale)); badr = set(glitch_frames(j['out']))
            for k, f in enumerate(range(a, b + 1)):
                if k < len(fr) and k not in badr: repl[f] = fr[k]; todo.discard(f)
        print('attempt', attempt, 'frames still bad:', len(todo))
    w, h = int(1080 * scale), int(1920 * scale)
    orig = read_frames(sil, w, h); tmp = od/'_spliced.mp4'
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', str(tmp)], stdin=subprocess.PIPE)
    for i, fr in enumerate(orig):
        enc.stdin.write(repl.get(i, fr) if i in bad else fr)
    enc.stdin.close(); enc.wait(); os.replace(tmp, sil)
    for f in od.glob('_rep_*.mp4'): f.unlink()
    left = glitch_frames(sil); print('after repair glitched frames:', len(left))
    if left: raise RuntimeError(f'{len(left)} glitched frames remain')

def render(date, name, sample=0, scale=0.5, conc=1):
    wd = workdir(date, name); od = OUT/date; od.mkdir(parents=True, exist_ok=True)
    out = od/f"_{name}{'_sample' if sample else ''}_silent.mp4"
    job = dict(props=str(wd/'props3d.json'), out=str(out), comp='Story3D', scale=scale, concurrency=conc, crf=17)
    if sample: job['frameRange'] = [0, sample * FPS - 1]
    t0 = time.time(); P.render([job]); print('render seconds', round(time.time() - t0))
    repair(date, name, out, str(wd/'props3d.json'), sample, scale); return out

def dup_check(final):
    from PIL import Image
    bad = 0; N = 12; dur = float(P.probe(final, 'format=duration')['format']['duration'])
    for k in range(N):
        t = (k + 0.5) * dur / N; png = Path('/tmp') / f'dup_{os.getpid()}.png'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.2f}', '-i', str(final), '-frames:v', '1', '-vf', 'scale=135:240', str(png)], capture_output=True)
        im = Image.open(png).convert('RGB'); w, h = im.size; a = im.crop((0, 0, w, h // 2)).tobytes(); b = im.crop((0, h // 2, w, h)).tobytes()
        d = sum(abs(x - y) for x, y in zip(a, b)) / len(a)
        bad += d < 6
    return [f'{bad}/{N} sampled frames look vertically duplicated'] if bad else []

def render_parts(date, name, scale=0.5):
    """Render in chunks with ONE browser tab (parallel tabs cause garbled frames). Chunk 0 = first 10 s = the sample."""
    import shutil
    wd = workdir(date, name); props = wd/'props3d.json'; total = P.jload(props, {})['durationInFrames']; od = OUT/date; od.mkdir(parents=True, exist_ok=True)
    edges = [(0, 299)]; a = 300
    while a < total:
        b = min(total - 1, a + 599); edges.append((a, b)); a = b + 1
    parts = []
    for idx, (a, b) in enumerate(edges):
        out = od/f'_{name}_part{idx}.mp4'
        if not out.exists():
            t0 = time.time(); P.render([dict(props=str(props), out=str(out), comp='Story3D', scale=scale, concurrency=1, crf=14, frameRange=[a, b])])
            print(f'{name} part {idx+1}/{len(edges)} frames {a}-{b} in {round(time.time()-t0)}s', flush=True)
        parts.append(out)
        if idx == 0: shutil.copy(out, od/f'_{name}_sample_silent.mp4')
    lst = od/f'_{name}_parts.txt'; lst.write_text('\n'.join(f"file '{p}'" for p in parts))
    sil = od/f'_{name}_silent.mp4'
    P.sh(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(lst), '-c', 'copy', str(sil)])
    n = int(P.probe(sil, 'stream=nb_frames', 'v:0')['streams'][0]['nb_frames'])
    assert abs(n - total) <= 1, f'frame count {n} != {total}'
    bad = glitch_frames(sil); print(name, 'exact-duplicate/black frames:', len(bad), flush=True)
    if bad: repair(date, name, sil, str(props), 0, scale)
    return sil

def finish(date, name, sample=0):
    wd = workdir(date, name); od = OUT/date; meta = P.jload(wd/'meta.json', None); plan = meta['plan']
    sil = od/f"_{name}{'_sample' if sample else ''}_silent.mp4"; gr = od/f"_{name}{'_sample' if sample else ''}_graded.mp4"
    vf = ("scale=1080:1920:flags=lanczos,split[a][b];[b]eq=brightness=-0.38:contrast=2.2,gblur=sigma=26[bl];[a][bl]blend=all_mode=screen:all_opacity=0.28,"
          "eq=contrast=1.08:saturation=0.95:gamma_b=0.9,noise=alls=3:allf=t")
    P.sh(['ffmpeg', '-v', 'error', '-y', '-i', str(sil), '-vf', vf, '-c:v', 'libx264', '-crf', '14', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', str(gr)])
    final = od/(f"{name}_SAMPLE.mp4" if sample else f"{name}.mp4"); total = sample if sample else meta['total']
    P.encode(gr, wd/'mix.wav', final, total)
    if sample: print('sample', final); return final
    Pq, fails = P.qc(final, meta, wd)
    fails += dup_check(final)
    for attempt in range(2):
        lf = [x for x in fails if x.startswith('loudness') or x.startswith('peak')]
        if not lf: break
        sfx_ev = [tuple(x) for x in meta['sfx_ev']]; P.mix_audio(wd, meta['total'], sfx_ev, extra_gain_db=round(P.TARGET_LUFS - Pq['lufs'], 2)); P.encode(gr, wd/'mix.wav', final, total); Pq, fails = P.qc(final, meta, wd)
    res = dict(name=name, file=final.name, qc=Pq, fails=fails, title=plan['title'], caption=plan['caption'], hashtags=plan['hashtags'], voice=plan['voice'])
    P.jsave(od/f'{name}.qc.json', res); print(name, 'QC', 'OK' if not fails else fails, Pq); return final

if __name__ == '__main__':
    cmd, date = sys.argv[1], sys.argv[2]; names = [a for a in sys.argv[3:] if not a.startswith('--')]
    opt = {a.split('=')[0]: a.split('=')[1] for a in sys.argv[3:] if a.startswith('--') and '=' in a}
    sample = int(opt.get('--sample', 0)); scale = float(opt.get('--scale', 0.5))
    for n in names:
        if cmd == 'prep': prep(date, n)
        elif cmd == 'render': render(date, n, sample, scale)
        elif cmd == 'finish': finish(date, n, sample)
