"""Audio engine: free local TTS (Piper / espeak-ng), synthesized SFX + music, ducking mixer."""
import subprocess, wave, os, sys
import numpy as np
from scipy import signal
from scipy.ndimage import uniform_filter1d

SR = 44100
HERE = os.path.dirname(os.path.abspath(__file__))
VOICE_MODEL = os.path.join(HERE, "..", "voices", "en_US-lessac-medium.onnx")
rng = np.random.default_rng(7)


# ---------------------------------------------------------------- helpers
def t_arr(dur):
    return np.arange(int(dur * SR)) / SR

def read_wav(path):
    with wave.open(path) as w:
        sr, n, ch = w.getframerate(), w.getnframes(), w.getnchannels()
        x = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768
    if ch > 1:
        x = x.reshape(-1, ch).mean(1)
    if sr != SR:
        g = np.gcd(sr, SR)
        x = signal.resample_poly(x, SR // g, sr // g)
    return x.astype(np.float32)

def env_exp(n, decay):
    return np.exp(-np.arange(n) / SR / decay)

def sweep(f0, f1, dur, shape="sine", curve=1.0):
    t = t_arr(dur)
    k = (t / dur) ** curve
    f = f0 + (f1 - f0) * k
    ph = 2 * np.pi * np.cumsum(f) / SR
    if shape == "sine":
        return np.sin(ph)
    if shape == "tri":
        return signal.sawtooth(ph, 0.5)
    if shape == "square":
        return signal.square(ph) * 0.6
    return signal.sawtooth(ph)

def band(x, lo, hi):
    sos = signal.butter(4, [lo, hi], btype="band", fs=SR, output="sos")
    return signal.sosfilt(sos, x)

def lowp(x, fc):
    return signal.sosfilt(signal.butter(4, fc, btype="low", fs=SR, output="sos"), x)

def noise(dur):
    return rng.standard_normal(int(dur * SR)).astype(np.float32)

def fade(x, a=0.005, b=0.01):
    x = x.copy()
    na, nb = int(a * SR), int(b * SR)
    if na: x[:na] *= np.linspace(0, 1, na)
    if nb: x[-nb:] *= np.linspace(1, 0, nb)
    return x


# ---------------------------------------------------------------- TTS (free, local)
def tts_piper(text, out_wav, length_scale=1.0):
    cmd = [sys.executable, "-m", "piper", "-m", VOICE_MODEL, "-f", out_wav,
           "--length-scale", str(length_scale)]
    subprocess.run(cmd, input=text.encode(), check=True, capture_output=True)

def tts_espeak(text, out_wav, pitch=88, speed=150):
    subprocess.run(["espeak-ng", "-v", "en-us", "-p", str(pitch), "-s", str(speed), "-w", out_wav, text],
                   check=True, capture_output=True)

def speech_region(x, thr=0.02):
    """Return (start, end) seconds of the voiced region."""
    a = np.abs(x)
    idx = np.where(uniform_filter1d(a, 441) > thr * a.max())[0]
    return idx[0] / SR, idx[-1] / SR


_kokoro = None
def tts_kokoro(text, out_wav, voice="am_adam", speed=1.2):
    """Free local neural TTS (Kokoro-82M, ONNX)."""
    global _kokoro
    import soundfile as sf
    if _kokoro is None:
        from kokoro_onnx import Kokoro
        d = os.path.join(HERE, "..", "voices")
        _kokoro = Kokoro(os.path.join(d, "kokoro-v1.0.onnx"), os.path.join(d, "voices-v1.0.bin"))
    a, sr = _kokoro.create(text, voice=voice, speed=speed, lang="en-us")
    sf.write(out_wav, a, sr)


# ---------------------------------------------------------------- SFX (all synthesized here)
def sfx_sneeze():
    """Cartoon 'AH-CHOO' blast: breathy burst + thump + squeak tail."""
    n = noise(0.7)
    burst = band(n, 500, 5000) * env_exp(len(n), 0.12) * 1.6
    burst[: int(0.01 * SR)] *= np.linspace(0, 1, int(0.01 * SR))
    thump = sweep(150, 40, 0.5, "sine") * env_exp(int(0.5 * SR), 0.12)
    squeak = sweep(1300, 700, 0.35, "sine") * env_exp(int(0.35 * SR), 0.12) * 0.25
    out = np.zeros(int(0.8 * SR), np.float32)
    out[: len(burst)] += burst * 0.8
    out[: len(thump)] += thump * 1.1
    out[int(0.1 * SR): int(0.1 * SR) + len(squeak)] += squeak
    return out

def sfx_whistle_fall(dur=1.2):
    """Slide-whistle flying + falling."""
    up = sweep(500, 1700, dur * 0.4, "sine", 0.7)
    dn = sweep(1700, 260, dur * 0.6, "sine", 1.0)
    w = np.concatenate([up, dn]) * 0.35
    vib = 1 + 0.08 * np.sin(2 * np.pi * 8 * t_arr(len(w) / SR))
    return fade(w * vib, 0.02, 0.1)

def sfx_bonk():
    """Rubber squeak + hollow bonk."""
    sq = sweep(480, 1150, 0.18, "tri") * env_exp(int(0.18 * SR), 0.12) * 0.5
    bonk = sweep(320, 130, 0.25, "sine") * env_exp(int(0.25 * SR), 0.07)
    out = np.zeros(int(0.4 * SR), np.float32)
    out[: len(bonk)] += bonk * 1.1
    out[: len(sq)] += sq
    return out

def sfx_bloop():
    """Underwater bloop-bloop + splash."""
    n = noise(0.6)
    splash = band(n, 700, 7000) * env_exp(len(n), 0.12) * 0.9
    out = np.zeros(int(1.2 * SR), np.float32)
    out[: len(splash)] += splash
    for i, f0 in enumerate([520, 400, 300]):
        b = sweep(f0, f0 * 0.45, 0.2, "sine") * env_exp(int(0.2 * SR), 0.08) * 0.8
        o = int((0.28 + 0.24 * i) * SR)
        out[o: o + len(b)] += b[: len(out) - o]
    return out

def sfx_squawk():
    """Annoyed gull: two formant-ish warbles."""
    out = np.zeros(int(0.7 * SR), np.float32)
    for o, f in [(0.0, 760), (0.3, 640)]:
        base = sweep(f, f * 0.72, 0.28, "saw")
        base = band(base, 500, 3200) * env_exp(int(0.28 * SR), 0.2)
        mod = 1 + 0.5 * np.sin(2 * np.pi * 38 * t_arr(0.28))
        s = base * mod
        i = int(o * SR)
        out[i: i + len(s)] += s * 0.7
    return out

def sfx_whoosh(dur=0.35, hi=5000):
    n = noise(dur)
    a = lowp(n, 700)
    b = band(n, 700, hi)
    k = np.linspace(0, 1, len(n))
    env = np.sin(np.pi * k) ** 1.4
    return (a * (1 - k) + b * k) * env * 0.8

def sfx_tiny_sneeze():
    n = noise(0.3)
    x = band(n, 1500, 7000) * env_exp(len(n), 0.07)
    sq = sweep(1700, 1100, 0.2, "sine") * env_exp(int(0.2 * SR), 0.06) * 0.4
    x[: len(sq)] += sq
    return x * 0.8

def sfx_pop():
    return sweep(900, 400, 0.08, "sine") * env_exp(int(0.08 * SR), 0.03) * 0.5

def sfx_chime():
    """Bright bell, long tail."""
    out = np.zeros(int(2.6 * SR), np.float32)
    for f, g, d in [(880, 1.0, 1.3), (1320, 0.7, 1.0), (1760, 0.5, 0.8), (2640, 0.3, 0.5), (3520, 0.18, 0.4)]:
        x = np.sin(2 * np.pi * f * t_arr(2.6)) * env_exp(len(out), d) * g
        out += x
    return out * 0.35

def sfx_swell(dur=1.0):
    n = noise(dur)
    x = band(n, 300, 6000) * np.linspace(0, 1, len(n)) ** 2
    t = sweep(220, 880, dur, "tri") * np.linspace(0, 1, int(dur * SR)) ** 2 * 0.4
    return (x * 0.5 + t) * 0.9

def sfx_horn():
    t = t_arr(0.9)
    x = (np.sin(2 * np.pi * 110 * t) + 0.5 * np.sin(2 * np.pi * 220 * t) + 0.25 * np.sin(2 * np.pi * 330 * t))
    return fade(x * 0.35, 0.08, 0.3) * np.hanning(len(t)) ** 0.3

def sfx_thunder(dur=2.2):
    n = lowp(noise(dur), 220)
    return n * np.exp(-t_arr(dur) / 0.9) * 2.2 * np.minimum(1, t_arr(dur) / 0.05)

def sfx_inhale(dur=1.5):
    """Rising 'hhhhh' inhale + nostril whistle; built to loop into the opening sneeze."""
    n = noise(dur)
    k = np.linspace(0, 1, len(n))
    x = band(n, 600, 3500) * k ** 1.5 * 0.9
    wh = sweep(900, 1500, dur, "sine") * k ** 3 * 0.12
    return fade(x + wh, 0.05, 0.0)

def sfx_dust():
    n = noise(0.5)
    return band(n, 2500, 9000) * np.hanning(len(n)) * 0.35

def sfx_zing():
    return sweep(1800, 600, 0.35, "sine") * env_exp(int(0.35 * SR), 0.12) * 0.4

def sfx_scratch():
    """Record scratch."""
    n = noise(0.45)
    sw = sweep(1500, 180, 0.45, "saw", 0.6)
    x = (band(n, 800, 6000) * 0.6 + band(sw, 300, 4000) * 0.9) * np.sin(np.pi * np.linspace(0, 1, len(n))) ** 0.5
    return fade(x * 0.9, 0.005, 0.05)

def sfx_fanfare():
    out = np.zeros(int(1.3 * SR), np.float32)
    for i, f in enumerate([523, 659, 784, 1047]):
        o = int(i * 0.11 * SR)
        d = int((0.9 if i == 3 else 0.35) * SR)
        t = np.arange(d) / SR
        x = (signal.square(2 * np.pi * f * t) * 0.35 + np.sin(2 * np.pi * f * t)) * np.exp(-t / (0.5 if i == 3 else 0.25))
        out[o:o + d] += lowp(x, 4500)[: len(out) - o] * 0.5
    return out

def sfx_ding():
    t = t_arr(0.5)
    return (np.sin(2 * np.pi * 1318 * t) + 0.4 * np.sin(2 * np.pi * 2637 * t)) * np.exp(-t / 0.12) * 0.5

def sfx_womp():
    out = np.zeros(int(1.0 * SR), np.float32)
    for o, f0, f1 in [(0.0, 300, 220), (0.38, 240, 150)]:
        w = sweep(f0, f1, 0.38, "tri") * np.hanning(int(0.38 * SR)) * 0.7
        vib = 1 + 0.15 * np.sin(2 * np.pi * 6 * t_arr(0.38))
        i = int(o * SR); out[i:i + len(w)] += w * vib
    return out * 0.8

def sfx_whirr(dur=1.2):
    t = t_arr(dur)
    x = lowp(noise(dur), 900) * (0.5 + 0.5 * np.sin(2 * np.pi * 14 * t)) + np.sin(2 * np.pi * (80 + 60 * t / dur) * t) * 0.4
    return fade(x * 0.5, 0.05, 0.2)

def sfx_boing():
    t = t_arr(0.5)
    return np.sin(2 * np.pi * np.cumsum(260 + 180 * np.sin(2 * np.pi * 9 * t)) / SR) * np.exp(-t / 0.18) * 0.5

def sfx_splat():
    n = noise(0.3)
    return (lowp(n, 1200) * env_exp(len(n), 0.07) * 1.4 + sweep(220, 70, 0.3, "sine") * env_exp(len(n), 0.08)) * 0.8

def sfx_type():
    out = np.zeros(int(0.5 * SR), np.float32)
    for i in range(4):
        c = band(noise(0.03), 2000, 7000) * env_exp(int(0.03 * SR), 0.008)
        o = int((0.04 + 0.11 * i) * SR); out[o:o + len(c)] += c * 0.9
    return out

def sfx_impact():
    n = noise(0.6)
    boom = sweep(110, 32, 0.6, "sine") * env_exp(len(n), 0.18)
    crack = band(n, 300, 6000) * env_exp(len(n), 0.05)
    return (boom * 1.4 + crack * 0.8) * 0.9

def sfx_riser(dur=1.4):
    n = noise(dur)
    k = np.linspace(0, 1, len(n))
    x = band(n, 500, 9000) * k ** 2.2
    t = sweep(180, 1400, dur, "saw", 2.0) * k ** 3 * 0.25
    return fade((x * 0.6 + lowp(t, 3000)) * 0.9, 0.05, 0.02)

def sfx_step():
    n = noise(0.12)
    return (sweep(150, 60, 0.12, "sine") * env_exp(len(n), 0.03) * 0.9 + band(n, 800, 4000) * env_exp(len(n), 0.015) * 0.4)

def sfx_scuff():
    n = noise(0.22)
    return band(n, 1500, 7000) * np.hanning(len(n)) * 0.35

def sfx_cheer(dur=1.4):
    n = noise(dur)
    x = band(n, 500, 3200) * (0.6 + 0.4 * np.sin(2 * np.pi * 7 * t_arr(dur))) * np.hanning(len(n)) ** 0.6
    return x * 0.55

def sfx_yawn():
    t = t_arr(0.9)
    f = 330 - 140 * (t / 0.9) ** 1.2
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.4 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    return fade(band(x, 200, 1600) * np.hanning(len(t)) * 0.5, 0.05, 0.1)

def sfx_gasp():
    n = noise(0.3)
    return band(n, 900, 5000) * np.hanning(len(n)) ** 0.5 * 0.7

def sfx_swoosh_up():
    n = noise(0.4)
    k = np.linspace(0, 1, len(n))
    return band(n, 600, 7000) * k ** 1.5 * (1 - k) ** 0.3 * 0.9

def sfx_fanfare_short():
    out = np.zeros(int(0.5 * SR), np.float32)
    for i, f in enumerate([523, 659, 784, 1047]):
        o = int(i * 0.08 * SR)
        d = int((0.26 if i == 3 else 0.14) * SR)
        t = np.arange(d) / SR
        x = (signal.square(2 * np.pi * f * t) * 0.35 + np.sin(2 * np.pi * f * t)) * np.exp(-t / (0.12 if i == 3 else 0.08))
        out[o:o + d] += lowp(x, 4500)[: len(out) - o] * 0.6
    return fade(out, 0.002, 0.06)

def sfx_rip():
    n = noise(0.5)
    k = np.linspace(0, 1, len(n))
    return band(n, 1500, 9000) * (0.6 + 0.4 * np.sin(2 * np.pi * 60 * t_arr(0.5))) * np.hanning(len(n)) ** 0.4 * 0.8

def sfx_buzz(dur=0.9):
    t = t_arr(dur)
    x = signal.sawtooth(2 * np.pi * 135 * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 28 * t)) + band(noise(dur), 2000, 8000) * 0.25
    return fade(lowp(x, 5000) * 0.45, 0.02, 0.08)

def sfx_tick():
    c = band(noise(0.04), 1800, 6000) * env_exp(int(0.04 * SR), 0.01)
    return c * 0.9

def sfx_shiver():
    t = t_arr(0.7)
    x = np.sin(2 * np.pi * np.cumsum(1500 + 300 * np.sin(2 * np.pi * 24 * t)) / SR) * np.exp(-t / 0.3)
    return x * 0.35

def sfx_heart():
    out = np.zeros(int(0.9 * SR), np.float32)
    for i, f in enumerate([880, 1175, 1568]):
        t = np.arange(int(0.5 * SR)) / SR
        x = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.18) * 0.4
        o = int(i * 0.1 * SR); out[o:o + len(x)] += x
    return out

SFX = {
    "rip": sfx_rip, "buzz": sfx_buzz, "tick": sfx_tick, "shiver": sfx_shiver, "heart": sfx_heart,
    "fanfare_short": sfx_fanfare_short,
    "impact": sfx_impact, "riser": sfx_riser, "step": sfx_step, "scuff": sfx_scuff, "cheer": sfx_cheer,
    "yawn": sfx_yawn, "gasp": sfx_gasp, "swoosh_up": sfx_swoosh_up,
    "scratch": sfx_scratch, "fanfare": sfx_fanfare, "ding": sfx_ding, "womp": sfx_womp,
    "whirr": sfx_whirr, "boing": sfx_boing, "splat": sfx_splat, "type": sfx_type,
    "sneeze": sfx_sneeze, "whistle": sfx_whistle_fall, "bonk": sfx_bonk, "bloop": sfx_bloop,
    "squawk": sfx_squawk, "whoosh": sfx_whoosh, "tiny_sneeze": sfx_tiny_sneeze, "pop": sfx_pop,
    "chime": sfx_chime, "swell": sfx_swell, "horn": sfx_horn, "thunder": sfx_thunder,
    "inhale": sfx_inhale, "dust": sfx_dust, "zing": sfx_zing,
}


# ---------------------------------------------------------------- music (original, synthesized)
def music(dur, bpm=90):
    """Warm pad + soft pluck arpeggio. Original progression written for this project."""
    beat = 60 / bpm
    bar = beat * 4
    n = int(dur * SR)
    out = np.zeros(n, np.float32)
    # chords (MIDI): Am - F - C - G(add9) cycling; last 2 bars lift to major feel
    prog = [[57, 60, 64], [53, 57, 60], [48, 55, 64], [55, 59, 62, 66]]
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    nbars = int(np.ceil(dur / bar))
    for b in range(nbars):
        ch = prog[b % 4]
        t0 = int(b * bar * SR)
        ln = min(int(bar * 1.15 * SR), n - t0)
        if ln <= 0:
            break
        tt = np.arange(ln) / SR
        pad = np.zeros(ln, np.float32)
        for m in ch:
            f = hz(m)
            pad += np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * (f * 1.004) * tt)
        env = np.minimum(1, tt / 0.25) * np.minimum(1, (bar * 1.15 - tt) / 0.5)
        out[t0:t0 + ln] += pad * env * 0.05
        # arpeggio: eighth notes
        for i in range(8):
            m = ch[i % len(ch)] + (12 if i % 2 else 24)
            f = hz(m)
            o = int((b * bar + i * beat / 2) * SR)
            pl = int(0.5 * SR)
            if o + pl > n:
                break
            tt2 = np.arange(pl) / SR
            x = (np.sin(2 * np.pi * f * tt2) + 0.3 * np.sin(2 * np.pi * 2 * f * tt2)) * np.exp(-tt2 / 0.18)
            out[o:o + pl] += x * 0.035
        # soft bass on beat 1 and 3
        for bt in (0, 2):
            o = int((b * bar + bt * beat) * SR)
            bl = int(0.6 * SR)
            if o + bl > n:
                break
            tt3 = np.arange(bl) / SR
            out[o:o + bl] += np.sin(2 * np.pi * hz(ch[0] - 12) * tt3) * np.exp(-tt3 / 0.3) * 0.09
    return lowp(out, 5500)


# ---------------------------------------------------------------- mixer
def place(track, clip, at, gain=1.0):
    i = int(at * SR)
    if i >= len(track):
        return
    clip = clip[: len(track) - i]
    track[i:i + len(clip)] += clip * gain

def duck_envelope(voice, depth_db=-12.0):
    a = np.abs(voice)
    e = uniform_filter1d(a, int(0.12 * SR))
    mask = np.clip(e / 0.02, 0, 1)
    mask = uniform_filter1d(mask, int(0.25 * SR))
    g = 10 ** (depth_db / 20)
    return 1 - mask * (1 - g)

def mix_all(dur, voice_clips, sfx_events, music_gain=1.0, out_path="mix.wav", bpm=90, rain=0.012):
    """voice_clips: [(audio, start_s, gain)]; sfx_events: [(time, name, gain)]"""
    n = int(dur * SR)
    voice = np.zeros(n, np.float32)
    for a, s, g in voice_clips:
        place(voice, fade(a, 0.01, 0.03), s, g)
    sfx = np.zeros(n, np.float32)
    for t, name, g in sfx_events:
        place(sfx, SFX[name](), t, g)
    mus = music(dur, bpm) * music_gain
    mus *= duck_envelope(voice)
    # ambient rain bed (very quiet)
    rain = band(noise(dur), 2500, 9000) * rain
    tot = voice * 1.0 + sfx * 1.0 + mus + rain
    tot = tot * np.minimum(1, np.linspace(0, 1, n) * dur / 0.05)  # tiny fade-in guards clicks
    # gentle limiter then normalize to -1 dBFS
    tot = np.tanh(tot * 1.1) / np.tanh(1.1)
    tot *= 10 ** (-1 / 20) / max(1e-6, np.abs(tot).max())
    pcm = (np.clip(tot, -1, 1) * 32767).astype(np.int16)
    with wave.open(out_path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    return out_path


# ---------------------------------------------------------------- dynamic mix: sectioned music + drums + ducking
def drums(dur, bpm, ranges):
    beat = 60 / bpm
    out = np.zeros(int(dur * SR), np.float32)
    kick = sweep(130, 42, 0.18, "sine") * env_exp(int(0.18 * SR), 0.07)
    snare = (band(noise(0.16), 1200, 7000) * env_exp(int(0.16 * SR), 0.05) * 0.7 + sweep(220, 160, 0.16, "sine") * env_exp(int(0.16 * SR), 0.04) * 0.4)
    hat = band(noise(0.05), 6000, 12000) * env_exp(int(0.05 * SR), 0.012) * 0.35
    for t0, t1 in ranges:
        b = 0
        while t0 + b * beat / 2 < t1:
            tt = t0 + b * beat / 2
            if b % 4 == 0 or b % 8 == 5: place(out, kick, tt, 0.9)
            if b % 4 == 2: place(out, snare, tt, 0.8)
            place(out, hat, tt, 0.6 if b % 2 == 0 else 0.35)
            b += 1
    return out

def smooth_env(dur, sections, default_db=0.0):
    """sections: [(t0, t1, gain_db, mood)] -> (gain curve, lowpass-mix curve)"""
    n = int(dur * SR)
    g = np.full(n, default_db, np.float32)
    lo = np.zeros(n, np.float32)
    for t0, t1, db, mood in sections:
        i0, i1 = int(t0 * SR), min(n, int(t1 * SR))
        g[i0:i1] = db
        if mood == "sad":
            lo[i0:i1] = 1.0
    k = int(0.35 * SR)
    g, lo = uniform_filter1d(g, k), uniform_filter1d(lo, k)
    return 10 ** (g / 20), lo

SFX_GAIN, MUS_GAIN, DRUM_GAIN, LIMIT_DRIVE = 2.4, 1.3, 1.2, 0.8

def mix_dynamic(dur, voice_clips, sfx_events, sections, drum_ranges, out_path, bpm=100):
    n = int(dur * SR)
    voice = np.zeros(n, np.float32)
    for a, st, g in voice_clips:
        place(voice, fade(a, 0.01, 0.03), st, g)
    sfx = np.zeros(n, np.float32)
    for t, name, g in sfx_events:
        place(sfx, SFX[name](), t, g)
    g_env, lo_env = smooth_env(dur, sections)
    m = music(dur, bpm)
    mus = (m * (1 - lo_env) + lowp(m, 900) * lo_env * 0.8) * g_env * 1.0
    mus *= duck_envelope(voice, -15.0)
    dr = drums(dur, bpm, drum_ranges) * g_env * 0.45
    dr *= duck_envelope(voice, -20.0)
    sfx_d = sfx * duck_envelope(voice, -10.0)
    # voice clarity: presence boost (2-4 kHz) and a gentle low cut
    vq = voice + 0.35 * band(voice, 2000, 4500) - 0.0
    vq = signal.sosfilt(signal.butter(2, 90, btype="high", fs=SR, output="sos"), vq)
    tot = vq * 1.3 + sfx_d * SFX_GAIN + mus * MUS_GAIN + dr * DRUM_GAIN
    wave_out = out_path.replace("mix.wav", "voice_only.wav")
    with wave.open(wave_out, "wb") as wv:
        wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(SR)
        wv.writeframes((np.clip(voice / max(1e-6, np.abs(voice).max()), -1, 1) * 32767 * 0.9).astype(np.int16).tobytes())
    tot = tot * np.minimum(1, np.linspace(0, 1, n) * dur / 0.05)
    tot = np.tanh(tot * LIMIT_DRIVE) / np.tanh(LIMIT_DRIVE)
    tot *= 10 ** (-0.8 / 20) / max(1e-6, np.abs(tot).max())
    pcm = (np.clip(tot, -1, 1) * 32767).astype(np.int16)
    with wave.open(out_path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    return out_path
