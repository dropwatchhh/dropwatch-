"""Original backrooms-style bed: light fluorescent buzz, low hum, long echo, drones, detuned keys. Intensity curve builds with the conflict and calms at the end.
Everything is synthesized here; nothing is taken from any reference. usage: gta_backrooms.py A|B|C"""
import sys, json, subprocess, numpy as np, soundfile as sf
from pathlib import Path
sys.path.insert(0, '/home/user/dropwatch-/video/scripts')
import mixlib2 as M
R = Path('/home/user/dropwatch-/video'); SR = 44100
K = sys.argv[1]; C = R/'cache/gta_bed'/K; O = R/'out/gta/bed'
info = sf.info(C/'voice.wav'); D = info.duration + 1.5
CURVE = {'A': ([0, 1], [0.25, 0.4]), 'B': ([0, 0.45, 1], [0.4, 0.75, 1.0]), 'C': ([0, 0.35, 0.7, 1], [1.0, 0.8, 0.35, 0.12])}[K]
rng = np.random.default_rng({'A': 1, 'B': 2, 'C': 3}[K]); t = np.arange(int(D*SR))/SR
I = np.interp(t/D, *CURVE)
def conv_reverb(x, sec=2.2, wet=0.35):
    n = int(sec*SR); ir = rng.standard_normal(n)*np.exp(-np.arange(n)/SR/(sec/4)); ir[:int(0.02*SR)] *= np.linspace(0, 1, int(0.02*SR)); ir /= np.sqrt((ir**2).sum())
    N = 1 << int(np.ceil(np.log2(len(x)+n))); y = np.fft.irfft(np.fft.rfft(x, N)*np.fft.rfft(ir, N), N)[:len(x)]
    return (1-wet)*x + wet*y*np.sqrt((x**2).mean()/(y**2).mean())
def echo(x, d=0.52, fb=0.5, n=5):
    y = x.copy(); 
    for k in range(1, n+1):
        s = int(d*k*SR); g = fb**k; y[s:] += g*x[:len(x)-s]
    return y
# drone: 110 Hz with harmonics via soft saturation so phones can hear it, slow beating, grows with intensity
drone = np.tanh(2.2*(np.sin(2*np.pi*110*t) + 0.6*np.sin(2*np.pi*110.7*t) + 0.4*np.sin(2*np.pi*164.8*t)))*0.3*(0.35 + 0.65*I)*(0.7 + 0.3*np.sin(2*np.pi*t/9))
# hum: 60/120/180 Hz mains hum
hum = (0.5*np.sin(2*np.pi*120*t) + 0.25*np.sin(2*np.pi*240*t) + 0.15*np.sin(2*np.pi*360*t))*0.25*(0.5 + 0.5*I)
# fluorescent buzz: band-passed noise at ~3 kHz, 120 Hz flutter; flicker drop-outs become more frequent as intensity rises
nz = rng.standard_normal(len(t)); b = nz - np.convolve(nz, np.ones(10)/10, 'same'); b = np.convolve(b, np.ones(3)/3, 'same')
buzz = b*(0.5 + 0.5*np.sin(2*np.pi*120*t))*0.06*(0.4 + 0.6*I)
gate = np.ones_like(t)
for _ in range(int(2 + 14*I.mean()*D/20)):
    c = rng.uniform(0.5, D-0.5); w = rng.uniform(0.04, 0.16); gate[(t > c) & (t < c+w)] = 0.15
buzz *= gate
# detuned keys: sparse minor-pentatonic notes (A minor around 220-660 Hz), density follows intensity, long tails then echo + reverb
keys = np.zeros_like(t); scale = [220.0, 261.63, 293.66, 329.63, 392.0, 440.0, 523.25, 587.33]
tt = 0.8
while tt < D-1.5:
    f = scale[rng.integers(0, len(scale))]; dur = 2.6; n = int(dur*SR); x = np.arange(n)/SR
    note = (np.sin(2*np.pi*f*x) + 0.9*np.sin(2*np.pi*f*1.006*x) + 0.25*np.sin(2*np.pi*2*f*x)*np.exp(-x/0.5))*np.minimum(x/0.03, 1)*np.exp(-x/0.9)
    if I[int(tt*SR)] > 0.7 and rng.random() < 0.5: note += 0.5*np.sin(2*np.pi*f*1.0595*x)*np.exp(-x/0.9)     # dissonant semitone when tense
    s = int(tt*SR); keys[s:s+n] += 0.22*note[:len(keys)-s]
    tt += rng.uniform(2.4, 3.6) - 1.4*I[int(tt*SR)]
keys = conv_reverb(echo(keys), 2.4, 0.4)
bed = drone + hum + buzz + keys
bed *= np.minimum(t/1.0, 1)*np.minimum((D-t)/1.5, 1)
bed = bed/np.max(np.abs(bed))*0.7
st = np.stack([bed, np.roll(bed, 220) + 0.0], 1); sf.write(C/'bed_raw.wav', st, SR)
# carve the voice band (1-4 kHz) out of the bed so the narration stays clear
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(C/'bed_raw.wav'), '-af', 'equalizer=f=2200:width_type=o:width=2.2:g=-7,highpass=f=90', str(C/'bed.wav')], check=True)
M.voice_fx(str(C/'voice.wav'), str(C/'voice_fx.wav'))
TG = dict(music_db=-3.0, amb_db=-15.0, sfx_peak=-9.0)
M.mix_final(C, str(C/'voice_fx.wav'), str(C/'bed.wav'), None, [], D, str(C/'mix.wav'), final=-14.0, targets=TG)
rep = M.stem_report(C, str(C/'voice_fx.wav'), str(C/'bed.wav'), None, [], D, str(C/'mix.wav'), targets=TG)
print(K, 'dur', round(D, 1), 'STEMS', {k: (round(v, 1) if v is not None else None) for k, v in rep['stems_lufs'].items()}, 'final', round(rep['final_lufs'], 1), rep['final_peak'])
# voice-only export (same voice chain, -14 LUFS) and the with-sound export
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(C/'voice_fx.wav'), '-af', f'apad=whole_dur={D},atrim=0:{D},loudnorm=I=-14:TP=-2:LRA=9', '-ar', '44100', '-ac', '2', '-c:a', 'aac', '-b:a', '192k', str(O/f'{K}_voice_only.m4a')], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(C/'mix.wav'), '-c:a', 'aac', '-b:a', '192k', str(O/f'{K}_with_backrooms_bed.m4a')], check=True)
