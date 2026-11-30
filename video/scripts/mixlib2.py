"""Mix v2: voice + phone-audible music + ambience + SFX (with harmonics so low effects survive phone speakers).
Final loudness default -14 LUFS (TP -1 dB); each stem is measured separately inside the final mix."""
import re, json, subprocess
from pathlib import Path
SFXDIR = Path(__file__).resolve().parent.parent/'remotion/public/sfx'
def run(args, **kw): return subprocess.run(['ffmpeg', '-nostats', '-v', 'info', *map(str, args)], capture_output=True, text=True, **kw)
def lufs_file(p): 
    r = run(['-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-']); s = r.stderr[r.stderr.rindex('Summary:'):]
    return float(re.search(r'I:\s+(-?[\d.]+) LUFS', s).group(1)), float(re.search(r'Peak:\s+(-?[\d.]+) dBFS', s).group(1))
def peak_db(p):
    r = run(['-i', p, '-af', 'volumedetect', '-f', 'null', '-']); return float(re.search(r'max_volume: (-?[\d.]+) dB', r.stderr).group(1))
def voice_fx(src, dst, final_voice_lufs=-18.0):
    r = run(['-y', '-i', src, '-af', 'highpass=f=85,equalizer=f=3200:t=q:w=1.2:g=2.5,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=3,aecho=0.7:0.85:38:0.16,'
             f'loudnorm=I={final_voice_lufs}:TP=-2:LRA=7', '-ar', '44100', '-ac', '2', dst]); return dst

def build(work, voice, music, amb, sfx_ev, total, mute=(), tail='', targets=None):
    """returns ffmpeg args producing the mix (before final loudnorm); mute = subset of {voice,music,amb,sfx}"""
    t = dict(music_db=-10.0, amb_db=-15.0, sfx_peak=-9.0); t.update(targets or {})
    vL, _ = lufs_file(voice); mL, _ = lufs_file(music); aL, _ = lufs_file(amb) if amb else (0, 0)
    ins = ['-i', voice, '-i', music] + (['-i', amb] if amb else []); k0 = 3 if amb else 2
    sfx_names = [n for n, _ in sfx_ev]
    sp = lambda n: n if str(n).startswith('/') else SFXDIR/f'{n}.wav'
    for n in sfx_names: ins += ['-i', sp(n)]
    gm = (vL + t['music_db']) - mL; ga = (vL + t['amb_db']) - aL if amb else 0
    f = ['[0:a]asplit=2[v1][v2]', f'[1:a]volume={gm:.2f}dB[m0]', '[m0][v2]sidechaincompress=threshold=0.04:ratio=2.2:attack=40:release=600[md]']
    mix = ['[v1]', '[md]']
    if amb: f.append(f'[2:a]volume={ga:.2f}dB[am]'); mix.append('[am]')
    for k, (n, tt) in enumerate(sfx_ev):
        pk = peak_db(sp(n)); g = t['sfx_peak'] - pk; ms = int(tt * 1000)
        f.append(f'[{k0+k}:a]asoftclip=type=tanh:param=0.5,highpass=f=70,volume={g:.2f}dB,adelay={ms}|{ms}[s{k}]'); mix.append(f'[s{k}]')
    # mute by zeroing a branch (keep sidechain key intact)
    names = ['voice', 'music'] + (['amb'] if amb else []) + ['sfx'] * len(sfx_ev)
    for i, (m, nm) in enumerate(zip(list(mix), names)):
        if nm in mute: f.append(f'{m}volume=0[x{i}]'); mix[i] = f'[x{i}]'
    f.append(f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0:duration=longest,atrim=0:{total:.3f},apad=whole_dur={total:.3f},alimiter=limit=0.95{tail}[o]")
    return ins + ['-filter_complex', ';'.join(f), '-map', '[o]', '-ar', '44100', '-ac', '2']

def mix_final(work, voice, music, amb, sfx_ev, total, out, final=-14.0, targets=None, tp=-2.0):
    args = build(work, voice, music, amb, sfx_ev, total, tail=f',loudnorm=I={final}:TP={tp}:LRA=9:print_format=json', targets=targets)
    r = run(args + ['-f', 'null', '-']); m = json.loads(re.search(r'\{[^{}]*"input_i"[^{}]*\}', r.stderr, re.S).group(0))
    meas = (f"measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    args2 = build(work, voice, music, amb, sfx_ev, total, tail=f',loudnorm=I={final}:TP={tp}:LRA=9:{meas},alimiter=limit=0.79:attack=3:release=60:level=disabled', targets=targets)
    run(args2 + ['-y', out]); return out

def stem_report(work, voice, music, amb, sfx_ev, total, final_wav, targets=None):
    """LUFS of each stem as it sits in the final mix (same gains/ducking/limiter, final gain applied)."""
    def pre(mute):
        a = build(work, voice, music, amb, sfx_ev, total, mute=mute, tail=',ebur128', targets=targets); 
        r = run(a + ['-f', 'null', '-']); s = r.stderr[r.stderr.rindex('Summary:'):]; return float(re.search(r'I:\s+(-?[\d.]+) LUFS', s).group(1))
    allv = pre(()); fin, fpk = lufs_file(final_wav); shift = fin - allv
    rows = {'voice': pre(('music', 'amb', 'sfx')), 'music': pre(('voice', 'amb', 'sfx')), 'ambience': pre(('voice', 'music', 'sfx')) if amb else None, 'sfx': pre(('voice', 'music', 'amb'))}
    rows = {k: (v + shift if v is not None else None) for k, v in rows.items()}
    return dict(final_lufs=fin, final_peak=fpk, stems_lufs=rows)

def band_table(path):
    out = {}
    for lab, flt in [('<150Hz', 'lowpass=f=150'), ('150-500', 'highpass=f=150,lowpass=f=500'), ('500-2k', 'highpass=f=500,lowpass=f=2000'), ('2k-6k', 'highpass=f=2000,lowpass=f=6000')]:
        r = run(['-i', path, '-vn', '-af', flt + ',volumedetect', '-f', 'null', '-']); out[lab] = float(re.search(r'mean_volume: (-?[\d.]+) dB', r.stderr).group(1))
    return out
