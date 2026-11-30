import sys, json, subprocess, time, shutil
from pathlib import Path
sys.path.insert(0, '/home/user/dropwatch-/video/scripts')
import pipeline as P, mixlib2 as M, story3d as S
ROOT = P.ROOT; C = ROOT/'cache/test20'; od = P.OUT/'test20'; od.mkdir(parents=True, exist_ok=True)
T = json.load(open(C/'timing.json')); FPS = 30; TOTAL = 20.0
def A(o, x=0, z=0, e='neutral', a=None, r=0.0, s=1.0, to=None):
    d = dict(o=o, x=x, z=z, e=e, r=r, s=s, talk=False, look=0, y=0)
    if a: d['a'] = a
    if to: d['to'] = list(to)
    return d
words = [dict(text=w['text'], start=w['start'], end=w['end']) for w in T['words'] if w['line'] <= 3]
def sh(t0, t1, **k): return dict(**{'from': int(t0 * FPS), 'to': int(t1 * FPS)}, **k)
shots = [
 sh(0, 6.5, set='tower', room=None, focus=[0, 4.9, -30], cam='close', dist=5.4, h=0.7, fov=88, ang=0.0, roll=0.1, actors=[A('wren', 0, -30, 'fear', 'cower')], lamps=False),
 sh(6.5, 13.5, set='street', room=None, focus=[-2, 3.4, -4], cam='push', dist=11, h=2.4, fov=100, ang=0.12, actors=[A('wren', -2, 6, to=(-2, -16), r=3.14159)], lamps=False),
 sh(13.5, 20.0, set='street', room=None, focus=[0, 3.0, -60], cam='high', dist=44, h=9, fov=95, ang=-0.05, actors=[A('wren', -2, -22, a='freeze', r=3.14159, e='fear')], lamps=False)]
props = dict(durationInFrames=int(TOTAL * FPS), words=words, shots=shots, sets=['street'], town='marlow')
P.jsave(C/'props3d.json', props)
# ---- audio ----
dur = TOTAL + 1
M.voice_fx(str(C/'voice.wav'), str(C/'voice_fx.wav'), -18.0)
subprocess.run([str(ROOT/'scripts/make_music2.sh'), str(C/'music.wav'), '34', str(int(dur) + 2)], check=True)
subprocess.run([str(ROOT/'scripts/make_ambience.sh'), str(C/'amb.wav'), 'hum', str(int(dur) + 2)], check=True)
sfx = [('static', 0.5), ('riser', 10.2), ('heartbeat', 13.6), ('sting', 16.6), ('whisper', 18.0)]
TG = dict(music_db=-5.0, amb_db=-10.0, sfx_peak=-7.0)
M.mix_final(C, str(C/'voice_fx.wav'), str(C/'music.wav'), str(C/'amb.wav'), sfx, TOTAL, str(C/'mix.wav'), final=-14.0, targets=TG)
rep = M.stem_report(C, str(C/'voice_fx.wav'), str(C/'music.wav'), str(C/'amb.wav'), sfx, TOTAL, str(C/'mix.wav'), targets=TG)
print('STEMS in final mix:', json.dumps(rep))
# ---- render (one tab) ----
t0 = time.time(); sil = od/'_t20_silent.mp4'
P.render([dict(props=str(C/'props3d.json'), out=str(sil), comp='Story3D', scale=0.5, concurrency=1, crf=14, frameRange=[0, int(TOTAL * FPS) - 1])]); print('render s', round(time.time() - t0))
gr = od/'_t20_graded.mp4'
vf = ("scale=1080:1920:flags=lanczos,split[a][b];[b]eq=brightness=-0.38:contrast=2.2,gblur=sigma=26[bl];[a][bl]blend=all_mode=screen:all_opacity=0.28,eq=contrast=1.06:saturation=0.95:gamma=1.12:gamma_b=0.9,noise=alls=3:allf=t")
P.sh(['ffmpeg', '-v', 'error', '-y', '-i', str(sil), '-vf', vf, '-c:v', 'libx264', '-crf', '14', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', str(gr)])
final = od/'TEST_20s_3angles_newvoice_newsound.mp4'; P.encode(gr, C/'mix.wav', final, TOTAL)
l, pk = M.lufs_file(str(final)); print('FINAL export', round(l, 1), 'LUFS peak', pk, 'bands', M.band_table(str(final)))
print('glitch frames:', S.dup_frames(sil))
