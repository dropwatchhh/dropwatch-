#!/usr/bin/env python3
"""shortmaker: build a vertical short from a story module.

  python3 build.py stories/story_001.py                 # full video -> output/<story>.mp4
  python3 build.py stories/story_001.py --stills 0.1,3.5  # preview stills -> build/stills/
  python3 build.py stories/story_001.py --audio-only      # voices + mix only
"""
import argparse, importlib.util, json, os, re, subprocess, sys, wave
from multiprocessing import Pool
import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from engine import audio, draw  # noqa
from engine.draw import ease_out, ease_back, clamp  # noqa

FPS = 30


def load_story(path):
    spec = importlib.util.spec_from_file_location("story", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


# ------------------------------------------------------------------ voices + caption timing
def make_voices(story, bdir):
    os.makedirs(os.path.join(bdir, "tts"), exist_ok=True)
    clips, caps = [], []
    for n in story.NARRATION:
        wav = os.path.join(bdir, "tts", n["id"] + ".wav")
        if n["voice"] == "piper":
            audio.tts_piper(n["text"], wav, n.get("ls", 1.0))
        else:
            audio.tts_espeak(n["text"], wav, n.get("pitch", 88), n.get("speed", 150))
        x = audio.read_wav(wav)
        a, b = audio.speech_region(x)
        if n["voice"] == "espeak":  # squeaky tiny-moth pitch (resample up 1.18x)
            from scipy import signal
            x = signal.resample_poly(x, 100, 118).astype(np.float32)
            a, b = a / 1.18, b / 1.18
        clips.append((x, n["start"], n["gain"]))
        n["_dur"] = len(x) / audio.SR
        n["_voiced"] = (n["start"] + a, n["start"] + b)
        print(f"  {n['id']:4s} {n['start']:5.2f}s -> {n['start'] + b:5.2f}s  ({len(n['text'].split())} words)")
        caps += word_chunks(n)
    for (x, s, g), n in zip(clips, story.NARRATION):
        nxt = [m for m in story.NARRATION if m["start"] > n["start"]]
        if nxt and n["_voiced"][1] > nxt[0]["start"] + 0.05:
            print(f"  WARNING: {n['id']} overlaps the next line")
    return clips, caps


def word_chunks(n, max_words=4):
    words = n["text"].split()
    a, b = n["_voiced"]
    w = [len(re.sub(r"\W", "", x)) + 1.5 + (3 if x[-1] in ",.:;!?" else 0) for x in words]
    tot = sum(w)
    t, times = a, []
    for x, wi in zip(words, w):
        d = (b - a) * wi / tot
        times.append((t, t + d))
        t += d
    # split into sentences, then <= max_words chunks
    chunks, cur = [], []
    for i, x in enumerate(words):
        cur.append(i)
        if x[-1] in ".!?" or len(cur) == max_words:
            chunks.append(cur); cur = []
    if cur:
        chunks.append(cur)
    out = []
    for ch in chunks:
        out.append(dict(words=[re.sub(r"[.!?]$", "", words[i]).upper() for i in ch],
                        times=[times[i] for i in ch], start=times[ch[0]][0], end=times[ch[-1]][1] + 0.12))
    return out


# ------------------------------------------------------------------ frame rendering
_story = None
_caps = None

def _init(path, caps):
    global _story, _caps
    _story, _caps = load_story(path), caps

def frame_image(t):
    s = _story
    v = s.render(t)
    # hook caption (first ~3 s)
    h = s.HOOK
    if h["start"] <= t < h["end"]:
        age = t - h["start"]
        pop = 0.75 + 0.25 * ease_back(age / 0.18) if age < 0.18 else 1.0 + 0.02 * np.sin(age * 14)
        for i, line in enumerate(h["lines"]):
            v.text_screen(line, 540, 330 + i * 170, 150, (255, 200, 60) if i else (255, 255, 255), stroke_w=16, scale=pop)
    # narration captions
    for c in _caps:
        if c["start"] <= t < c["end"]:
            act = max(i for i, (a, b) in enumerate(c["times"]) if a <= t + 0.001) if t >= c["times"][0][0] else 0
            age = t - c["times"][act][0]
            pop = 1.0 + 0.22 * (1 - ease_out(age / 0.14)) if 0 <= age < 0.14 else 1.0
            draw.draw_caption_words(v, c["words"], act, y=1290, size=104, pop=pop)
            break
    img = v.out()
    for tc, hw in s.WHIPS:
        if tc - hw <= t < tc:
            img = draw.whip(img, (t - (tc - hw)) / hw, -1)
        elif tc <= t < tc + hw:
            img = draw.whip(img, 1 - (t - tc) / hw, 1)
    for t0, st in s.FLASHES:
        if t0 <= t < t0 + 0.3:
            img = draw.flash(img, st * (1 - (t - t0) / 0.3))
    img = draw.vignette(img)
    img = draw.film_grain(img, int(t * FPS))
    if t >= s.BLACK_FROM:
        img = img.point(lambda p: 0)
    return img

def _render_one(args):
    i, out = args
    frame_image(i / FPS).save(os.path.join(out, f"{i:04d}.png"), compress_level=1)
    return i


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("story")
    ap.add_argument("--stills", help="comma-separated seconds to preview")
    ap.add_argument("--audio-only", action="store_true")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()

    story = load_story(a.story)
    name = os.path.splitext(os.path.basename(a.story))[0]
    bdir = os.path.join(ROOT, "build", name)
    os.makedirs(bdir, exist_ok=True)

    print("voices:")
    clips, caps = make_voices(story, bdir)

    if a.stills:
        sd = os.path.join(bdir, "stills"); os.makedirs(sd, exist_ok=True)
        _init(a.story, caps)
        for ts in a.stills.split(","):
            p = os.path.join(sd, f"t{float(ts):05.2f}.png")
            frame_image(float(ts)).save(p)
            print("  still", p)
        return

    print("audio mix...")
    mix_path = audio.mix_all(story.DURATION, clips, story.SFX, out_path=os.path.join(bdir, "mix.wav"))
    if a.audio_only:
        print("wrote", mix_path); return

    fdir = os.path.join(bdir, "frames"); os.makedirs(fdir, exist_ok=True)
    n = int(story.DURATION * FPS)
    print(f"rendering {n} frames with {a.workers} workers...")
    with Pool(a.workers, initializer=_init, initargs=(a.story, caps)) as p:
        for k, _ in enumerate(p.imap_unordered(_render_one, [(i, fdir) for i in range(n)], chunksize=4)):
            if k % 100 == 0:
                print(f"  {k}/{n}", flush=True)

    out = os.path.join(ROOT, "output", f"{name}.mp4")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(fdir, "%04d.png"),
                    "-i", mix_path, "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p",
                    "-r", str(FPS), "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], check=True)
    print("wrote", out)

if __name__ == "__main__":
    main()
