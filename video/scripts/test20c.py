import sys, json, subprocess, time
from pathlib import Path
sys.path.insert(0, '/home/user/dropwatch-/video/scripts')
import pipeline as P, mixlib2 as M, story3d as S
ROOT = P.ROOT; C = ROOT/'cache/test20c'; od = P.OUT/'test20c'; od.mkdir(parents=True, exist_ok=True); SF = ROOT/'cache/sfx3'
T = json.load(open(C/'timing.json')); FPS = 30; TOTAL = 20.0; EVENT = 13.5
def A(o, x=0, z=0, e='neutral', a=None, r=0.0, s=1.0, to=None):
    d = dict(o=o, x=x, z=z, e=e, r=r, s=s, talk=False, look=0, y=0)
    if a: d['a'] = a
    if to: d['to'] = list(to)
    return d
words = [dict(text=w['text'], start=w['start'], end=w['end']) for w in T['words'] if w['line'] <= 3]
def sh(t0, t1, **k): return dict(**{'from': int(t0 * FPS), 'to': int(t1 * FPS)}, room=None, lamps=False, **k)
shots = [
 sh(0, 4.5, set='street', focus=[0, 4, -58], cam='high', dist=26, h=8, fov=95, ang=0.0, actors=[]),                                                    # 1 wide establishing, crowd walking
 sh(4.5, 9.0, set='street', focus=[-1, 4.8, -22], cam='close', dist=5.4, h=0.6, fov=88, ang=0.1, roll=0.08, actors=[A('wren', -1, -22, 'fear', 'cower')]),   # 2 hero close-up, residents behind
 sh(9.0, 13.5, set='street', focus=[-2, 3.4, -30], cam='push', dist=11, h=2.4, fov=100, ang=0.1, actors=[A('wren', -2, -18, to=(-2, -40), r=3.14159)]),     # 3 street-level follow
 sh(13.5, 17.0, set='street', focus=[0, 3.2, -34], cam='low', dist=12, h=0.9, fov=100, ang=0.0, actors=[A('wren', -2, -34, 'fear', 'cower', r=0.0)]),        # 4 low angle: the crowd panics and hides
 sh(17.0, 20.0, set='street', focus=[0, 3.0, -62], cam='rise', dist=32, h=12, fov=95, ang=-0.05, actors=[A('wren', -2, -34, 'fear', 'freeze', r=0.0)])]       # 5 crane over the emptied street
crowd = dict(n=30, seed='marlow-test', area=dict(xs=[-15, 15], zs=[0, -72]), event=EVENT, panic=True)
P.jsave(C/'props3d.json', dict(durationInFrames=int(TOTAL * FPS), words=words, shots=shots, sets=['street'], town='marlow', crowd=crowd))
# ---- audio: voice + music + ambience (earshot crowd murmur + hum) + events ----
subprocess.run([str(ROOT/'scripts/make_music2.sh'), str(C/'music.wav'), '34', '24'], check=True)
subprocess.run([str(ROOT/'scripts/make_ambience.sh'), str(C/'hum.wav'), 'hum', '24'], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(C/'hum.wav'), '-i', str(SF/'crowd_fade.wav'), '-filter_complex', '[0]volume=0.8[a];[1]volume=1.0[b];[a][b]amix=inputs=2:normalize=0,atrim=0:24', '-ac', '2', str(C/'amb.wav')], check=True)
sfx = [('whoosh', 4.35), ('whoosh', 8.85), (str(SF/'siren.wav'), 11.2), ('sting', 13.45), ('whoosh', 13.4), (str(SF/'run_fast.wav'), 14.2), (str(SF/'door.wav'), 15.4), (str(SF/'door.wav'), 16.1), (str(SF/'door.wav'), 16.7), ('heartbeat', 17.2), ('whoosh', 16.9), ('whisper', 18.6)]
TG = dict(music_db=-5.0, amb_db=-9.0, sfx_peak=-7.0)
M.mix_final(C, str(C/'voice_fx.wav'), str(C/'music.wav'), str(C/'amb.wav'), sfx, TOTAL, str(C/'mix.wav'), final=-14.0, targets=TG)
rep = M.stem_report(C, str(C/'voice_fx.wav'), str(C/'music.wav'), str(C/'amb.wav'), sfx, TOTAL, str(C/'mix.wav'), targets=TG)
print('STEMS', json.dumps({k: (round(v, 1) if v is not None else None) for k, v in rep['stems_lufs'].items()}), 'final', round(rep['final_lufs'], 1), rep['final_peak'])
t0 = time.time(); sil = od/'_t_silent.mp4'
P.render([dict(props=str(C/'props3d.json'), out=str(sil), comp='Story3D', scale=0.5, concurrency=1, crf=14, frameRange=[0, int(TOTAL * FPS) - 1])]); print('render s', round(time.time() - t0))
gr = od/'_t_graded.mp4'
vf = ("scale=1080:1920:flags=lanczos,split[a][b];[b]eq=brightness=-0.38:contrast=2.2,gblur=sigma=26[bl];[a][bl]blend=all_mode=screen:all_opacity=0.28,eq=contrast=1.06:saturation=0.82:gamma=1.12:gamma_b=0.82,noise=alls=3:allf=t")
P.sh(['ffmpeg', '-v', 'error', '-y', '-i', str(sil), '-vf', vf, '-c:v', 'libx264', '-crf', '14', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', str(gr)])
final = od/'TEST_20s_crowd_5angles_siren.mp4'; P.encode(gr, C/'mix.wav', final, TOTAL)
l, pk = M.lufs_file(str(final)); print('FINAL', round(l, 1), 'LUFS peak', pk, 'bands', M.band_table(str(final))); print('glitch frames:', S.dup_frames(sil))
