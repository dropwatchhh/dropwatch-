#!/usr/bin/env python3
"""Measure voice / music / SFX separately inside the CURRENT mix graph, then in the final export.
Usage: stem_diag.py WORKDIR FINAL.mp4"""
import sys, json, re, subprocess
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pipeline as P
work, final = Path(sys.argv[1]), Path(sys.argv[2])
meta = P.jload(work/'meta.json', {}); total = meta['total']; sfx_ev = [tuple(x) for x in meta['sfx_ev']]
def lufs(args):
    if '-filter_complex' in args:
        args = list(args); i = args.index('-filter_complex'); args[i + 1] = args[i + 1].replace('[o]', ',ebur128[o]')
        r = subprocess.run(['ffmpeg', '-nostats', '-v', 'info', *args, '-f', 'null', '-'], capture_output=True, text=True)
    else:
        r = subprocess.run(['ffmpeg', '-nostats', '-v', 'info', *args, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True)
    s = r.stderr[r.stderr.rindex('Summary:'):]; return float(re.search(r'I:\s+(-?[\d.]+) LUFS', s).group(1))
def graph(mute):
    ins = ['-i', str(work/'voice.wav'), '-i', str(work/'music.wav')]
    for n, _ in sfx_ev: ins += ['-i', str(P.SFX/f'{n}.wav')]
    f = ['[0:a]asplit=2[v1][v2]', '[1:a][v2]sidechaincompress=threshold=0.02:ratio=10:attack=15:release=500[md]']
    mix = ['[v1]', '[md]']
    if 'voice' in mute: f.append('[v1]volume=0[v1x]'); mix[0] = '[v1x]'
    if 'music' in mute: f.append('[md]volume=0[mdx]'); mix[1] = '[mdx]'
    for k, (n, t) in enumerate(sfx_ev):
        ms = int(t * 1000); g = -6 + P.SFX_GAIN.get(n, 0) + (-120 if 'sfx' in mute else 0)
        f.append(f'[{k+2}:a]adelay={ms}|{ms},volume={g}dB[s{k}]'); mix.append(f'[s{k}]')
    f.append(f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0:duration=longest,atrim=0:{total:.3f}[o]")
    return ins + ['-filter_complex', ';'.join(f), '-map', '[o]', '-ar', '44100', '-ac', '2']
pre = {'ALL': lufs(graph(set())), 'voice only': lufs(graph({'music', 'sfx'})), 'music only': lufs(graph({'voice', 'sfx'})), 'sfx only': lufs(graph({'voice', 'music'}))}
fin = lufs(['-i', str(final)]); shift = fin - pre['ALL']
print(f"final export integrated: {fin:.1f} LUFS (loudnorm shift {shift:+.1f} dB)")
for k, v in pre.items(): print(f"  {k:11s} before final gain {v:6.1f} LUFS  ->  in final export ~{v + shift:6.1f} LUFS")
print('  music relative to voice in final:', round(pre['music only'] - pre['voice only'], 1), 'dB;  sfx relative to voice:', round(pre['sfx only'] - pre['voice only'], 1), 'dB')
print('music alone (standalone file) :', round(lufs(['-i', str(work/'music.wav')]), 1), 'LUFS')
print('band energy of the FINAL export audio (mean volume):')
for lab, flt in [('<150 Hz (phone speakers cannot play)', 'lowpass=f=150'), ('150-500 Hz', 'highpass=f=150,lowpass=f=500'), ('500-2k', 'highpass=f=500,lowpass=f=2000'), ('2k-6k', 'highpass=f=2000,lowpass=f=6000')]:
    r = subprocess.run(['ffmpeg', '-nostats', '-i', str(final), '-vn', '-af', flt + ',volumedetect', '-f', 'null', '-'], capture_output=True, text=True)
    print(f"  {lab:38s}", re.search(r'mean_volume: (-?[\d.]+) dB', r.stderr).group(1), 'dB')
print('MUSIC ONLY band energy (standalone music.wav):')
for lab, flt in [('<150 Hz', 'lowpass=f=150'), ('150-500 Hz', 'highpass=f=150,lowpass=f=500'), ('500-2k', 'highpass=f=500,lowpass=f=2000'), ('2k+', 'highpass=f=2000')]:
    r = subprocess.run(['ffmpeg', '-nostats', '-i', str(work/'music.wav'), '-af', flt + ',volumedetect', '-f', 'null', '-'], capture_output=True, text=True)
    print(f"  {lab:38s}", re.search(r'mean_volume: (-?[\d.]+) dB', r.stderr).group(1), 'dB')
