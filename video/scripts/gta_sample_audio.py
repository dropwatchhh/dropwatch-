"""20 s sample sound bed for a sunny-coast GTA-fan story (all sounds generated here or by Earshot; nothing taken from the references)."""
import sys, json, subprocess, numpy as np, soundfile as sf
from pathlib import Path
sys.path.insert(0, '/home/user/dropwatch-/video/scripts')
import mixlib2 as M
R = Path('/home/user/dropwatch-/video'); C = R/'cache/gta_snd'; SR = 44100; D = 21.0; rng = np.random.default_rng(7)
t = np.arange(int(D*SR))/SR
def env(n, a=0.005, d=0.25): x = np.arange(n)/SR; return np.minimum(x/a, 1)*np.exp(-x/d)
# --- music: 92 BPM, A minor sunny-mystery: warm electric-piano style pluck arp + soft bass + light shaker, no sub-bass, energy 150Hz-3kHz
bpm = 92; beat = 60/bpm; chords = [(220.0, 261.63, 329.63), (174.61, 220.0, 261.63), (261.63, 329.63, 392.0), (196.0, 246.94, 293.66)]
m = np.zeros_like(t)
def add(sig, at):
    i = int(at*SR); j = min(len(m), i+len(sig))
    if i < len(m): m[i:j] += sig[:j-i]
def pluck(f, dur=0.5, amp=0.3):
    x = np.arange(int(dur*SR))/SR; s = np.sin(2*np.pi*f*x) + 0.4*np.sin(2*np.pi*2*f*x)*np.exp(-x/0.08) + 0.15*np.sin(2*np.pi*3*f*x)*np.exp(-x/0.04)
    return amp*s*env(len(x), 0.004, 0.22)
for bar in range(int(D/(beat*4))+1):
    ch = chords[bar % 4]; t0 = bar*beat*4
    for k in range(8):                         # 8th-note arp
        f = ch[[0, 1, 2, 1, 2, 1, 0, 1][k]]*2; add(pluck(f, 0.45, 0.22 if k % 2 == 0 else 0.14), t0 + k*beat/2)
    add(pluck(ch[0], 1.4, 0.35), t0); add(pluck(ch[0], 0.9, 0.28), t0 + beat*2.5)           # bass note (A3 region, not sub)
    pad = sum(np.sin(2*np.pi*f*t[:int(beat*4*SR)]) for f in ch)*0.05; pad *= np.minimum(np.arange(len(pad))/SR/0.4, 1)*np.minimum((len(pad)-np.arange(len(pad)))/SR/0.6, 1); add(pad, t0)
for k in range(int(D/(beat/2))):              # shaker on offbeats
    n = rng.standard_normal(int(0.07*SR)); n = n - np.convolve(n, np.ones(8)/8, 'same'); add(0.05*n*env(len(n), 0.002, 0.03), k*beat/2 + (beat/4))
m = m/np.max(np.abs(m))*0.6; m *= np.minimum(t/1.5, 1)*np.minimum((D-t)/2.0, 1)
sf.write(C/'music.wav', np.stack([m, np.roll(m, 90)], 1), SR)
# --- ambience: waves (slow swell on band-passed noise) + soft breeze; later the sea "leaves": swell falls away at 6 s
n = rng.standard_normal(len(t)); b = np.convolve(n, np.ones(20)/20, 'same'); b = b - np.convolve(b, np.ones(400)/400, 'same')
swell = 0.5 + 0.5*np.sin(2*np.pi*t/7.5)**2; fade = np.where(t < 6, 1.0, np.maximum(0.15, 1 - (t-6)/5)); amb = b*swell*fade*0.9
br = np.convolve(rng.standard_normal(len(t)), np.ones(60)/60, 'same'); amb += 0.25*br*(0.6 + 0.4*np.sin(2*np.pi*t/11))
amb = amb/np.max(np.abs(amb))*0.5; sf.write(C/'amb.wav', np.stack([amb, np.roll(amb, 300)], 1), SR)
# --- voice with the project's voice chain
M.voice_fx(str(C/'voice.wav'), str(C/'voice_fx.wav'))
sfx = [('whoosh', 5.7), (str(C/'knock.wav'), 17.2), ('sting', 17.9)]
TG = dict(music_db=-7.0, amb_db=-11.0, sfx_peak=-8.0)
M.mix_final(C, str(C/'voice_fx.wav'), str(C/'music.wav'), str(C/'amb.wav'), sfx, D, str(C/'mix.wav'), final=-14.0, targets=TG)
rep = M.stem_report(C, str(C/'voice_fx.wav'), str(C/'music.wav'), str(C/'amb.wav'), sfx, D, str(C/'mix.wav'), targets=TG)
print('STEMS', {k: (round(v, 1) if v is not None else None) for k, v in rep['stems_lufs'].items()}, 'final', round(rep['final_lufs'], 1), rep['final_peak'])
print(M.band_table(str(C/'mix.wav')))
