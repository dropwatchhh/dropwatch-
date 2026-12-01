#!/usr/bin/env python3
"""shortmaker: build a vertical short from a story module (free, local tools only).

  python3 build.py stories/story_002.py                 # full video -> output/<story>.mp4
  python3 build.py stories/story_002.py --stills 0.1,3.5  # preview stills -> build/<story>/stills/
  python3 build.py stories/story_002.py --audio-only      # voices + mix only
"""
import argparse, importlib.util, json, os, re, subprocess, sys
from multiprocessing import Pool
import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from engine import audio, draw, sprites, body  # noqa
from engine.draw import ease_out, ease_back, W  # noqa

FPS = 30
MIN_SECONDS = 60.0          # house rule: every video must be LONGER than this (target 65-75 s)
TARGET_RANGE = (65.0, 75.0)
SPEEDS = [1.15, 1.2, 1.27, 1.35, 1.45]     # fast but natural; first one that fits the slot wins


def load_story(path):
    spec = importlib.util.spec_from_file_location("story", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


# ------------------------------------------------------------------ voices + caption timing
def make_voices(story, bdir):
    os.makedirs(os.path.join(bdir, "tts"), exist_ok=True)
    default = getattr(story, "VOICE", {})
    clips, caps, cues = [], [], {}
    prev_end = 0.0
    for n in story.NARRATION:
        wav = os.path.join(bdir, "tts", n["id"] + ".wav")
        kind = n.get("voice", default.get("voice", "kokoro"))
        used = None
        speeds = [n["speed"]] if "speed" in n else (SPEEDS if "max_end" in n else SPEEDS[:1])
        for sp in speeds:
            if kind in ("kokoro", "am_adam"):
                audio.tts_kokoro(n["text"], wav, n.get("voice_name", "am_adam"), sp)
            else:
                raise SystemExit(f"voice engine '{kind}' not enabled in this build")
            x = audio.read_wav(wav)
            a, b = audio.speech_region(x)
            used = sp
            if "max_end" not in n or n.get("start", 0) + b <= n["max_end"]:
                break
        vs = n["start"] + a if "start" in n else prev_end + n.get("gap", 0.2)   # desired voiced start
        place = vs - a
        n["start"] = place
        n["_voiced"] = (vs, vs + (b - a))
        prev_end = vs + (b - a)
        clips.append((x, place, n.get("gain", 1.0)))
        wc = len(n["text"].split())
        print(f"  {n['id']:3s} speed {used:.2f}  {vs:5.2f}s -> {prev_end:5.2f}s  {wc:2d} words  {wc / (b - a):.1f} w/s")
        cues[f"start:{n['id']}"] = vs
        cues[f"end:{n['id']}"] = prev_end
        chunks, wt = word_chunks(n)
        caps += chunks
        for i, tw in enumerate(wt):
            cues[f"{n['id']}:{i}"] = tw
    return clips, caps, cues


def word_chunks(n, max_words=3):
    words = n["text"].split()
    a, b = n["_voiced"]
    w = [len(re.sub(r"\W", "", x)) + 1.5 + (3 if x[-1] in ",.:;!?" else 0) for x in words]
    tot, t, times = sum(w), a, []
    for x, wi in zip(words, w):
        d = (b - a) * wi / tot
        times.append((t, t + d))
        t += d
    # split into chunks of <= max_words, breaking at sentence ends
    sent, cur = [], []
    for i, x in enumerate(words):
        cur.append(i)
        if x[-1] in ".!?" or x[-1] == ",":
            sent.append(cur); cur = []
    if cur:
        sent.append(cur)
    chunks = []
    for s in sent:
        k = int(np.ceil(len(s) / max_words))
        per = int(np.ceil(len(s) / k))
        chunks += [s[i:i + per] for i in range(0, len(s), per)]
    out = []
    for ch in chunks:
        out.append(dict(words=[re.sub(r"[.!?,]$", "", words[i]).upper() for i in ch], times=[times[i] for i in ch],
                        start=times[ch[0]][0], end=times[ch[-1]][1] + 0.10))
    return out, times


# ------------------------------------------------------------------ frame rendering
_story, _caps = None, None

def _init(path, caps, cues):
    global _story, _caps
    _story, _caps = load_story(path), caps
    _story.CUES.update(cues)
    if hasattr(_story, 'setup'):
        _story.setup()

def frame_image(t):
    s = _story
    v = s.render(t)
    h = s.HOOK
    if h["start"] <= t < h["end"]:
        age = t - h["start"]
        pop = 0.7 + 0.3 * ease_back(age / 0.2) if age < 0.2 else 1.0 + 0.02 * np.sin(age * 14)
        for i, line in enumerate(h["lines"]):
            size = 190
            wd = draw.text_width(line, size)
            if wd > W - 120:                                   # auto-fit so a long hook never runs off the screen
                size = int(size * (W - 120) / wd)
            v.text_screen(line, 540, 300 + i * 190, size, (255, 200, 60) if i else (255, 255, 255), stroke_w=18, scale=pop)
    cy = getattr(s, "caption_y", lambda t: 1290)(t)
    for c in _caps:
        if c["start"] <= t < c["end"]:
            act = max(i for i, (a, b) in enumerate(c["times"]) if a <= t + 0.001) if t >= c["times"][0][0] else 0
            age = t - c["times"][act][0]
            pop = 1.0 + 0.22 * (1 - ease_out(age / 0.14)) if 0 <= age < 0.14 else 1.0
            cx = getattr(s, "CAPTION_X", W / 2)                   # optional per-story safe-zone settings (defaults = old behaviour)
            draw.draw_caption_words(v, c["words"], act, x=cx, y=cy, size=104, pop=pop, max_w=getattr(s, "CAPTION_MAXW", W - 40))
            break
    img = v.out()
    for tc, hw in getattr(s, "WHIPS", []):
        if tc - hw <= t < tc:
            img = draw.whip(img, (t - (tc - hw)) / hw, -1)
        elif tc <= t < tc + hw:
            img = draw.whip(img, 1 - (t - tc) / hw, 1)
    for t0, st in getattr(s, "FLASHES", []):
        if t0 <= t < t0 + 0.3:
            img = draw.flash(img, st * (1 - (t - t0) / 0.3))
    if hasattr(s, 'post'):
        img = s.post(img, t)
    img = draw.vignette(img, 0.22)
    img = draw.film_grain(img, int(t * FPS), 5)
    if t >= getattr(s, "BLACK_FROM", 999):
        img = img.point(lambda p: 0)
    return img

def _render_one(args):
    i, out = args
    frame_image(i / FPS).save(os.path.join(out, f"{i:04d}.png"), compress_level=1)
    return i

def _spr(j):
    return sprites.build(*j)


def check_length(seconds, label):
    """Blocks any render of 60 s or less. Called before audio/video work and again on the finished file."""
    if seconds <= MIN_SECONDS:
        raise SystemExit(f"BLOCKED: {label} is {seconds:.1f}s. House rule: videos must be longer than {MIN_SECONDS:.0f}s "
                         f"(target {TARGET_RANGE[0]:.0f}-{TARGET_RANGE[1]:.0f}s). Add story beats, not padding.")
    if not (TARGET_RANGE[0] <= seconds <= TARGET_RANGE[1]):
        print(f"  note: {seconds:.1f}s is outside the {TARGET_RANGE[0]:.0f}-{TARGET_RANGE[1]:.0f}s target (still above the {MIN_SECONDS:.0f}s minimum)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("story")
    ap.add_argument("--stills")
    ap.add_argument("--audio-only", action="store_true")
    ap.add_argument("--from-frame", type=int, default=0, help="re-render only frames >= N (reuse earlier frames), then mux")
    ap.add_argument("--mux-only", action="store_true", help="reuse rendered frames, rebuild audio and mux")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()

    story = load_story(a.story)
    name = os.path.splitext(os.path.basename(a.story))[0]
    bdir = os.path.join(ROOT, "build", name)
    os.makedirs(bdir, exist_ok=True)

    print("voices:")
    clips, caps, cues = make_voices(story, bdir)
    json.dump({"cues": cues, "caps": caps}, open(os.path.join(bdir, "timing.json"), "w"))

    if not a.audio_only and not a.mux_only:
        with Pool(a.workers) as p:
            cd = os.path.join(ROOT, "build", "sprites")
            p.map(_spr, sprites.all_jobs(cd))
            p.map(body._job, body.all_jobs(cd))

    if a.stills and hasattr(story, "setup"):
        story.CUES.update(cues); story.setup()
    if a.stills:
        sd = os.path.join(bdir, "stills"); os.makedirs(sd, exist_ok=True)
        _init(a.story, caps, cues)
        print("duration", getattr(_story, "DURATION", None))
        for ts in a.stills.split(","):
            pth = os.path.join(sd, f"t{float(ts):05.2f}.png")
            frame_image(float(ts)).save(pth)
        print("stills ->", sd)
        return

    story.CUES.update(cues)
    if hasattr(story, "setup"):
        story.setup()
        print(f"timeline: {story.DURATION:.2f}s, shots: " + ", ".join(f"{n}@{a:.1f}" for n, a, _ in story.SHOTS))
    check_length(story.DURATION, a.story)
    print("audio mix...")
    mix_path = os.path.join(bdir, "mix.wav")
    if hasattr(story, "SECTIONS"):
        audio.mix_dynamic(story.DURATION, clips, story.SFX_EVENTS, story.SECTIONS, story.DRUMS, mix_path, bpm=100)
    else:
        audio.mix_all(story.DURATION, clips, story.SFX, out_path=mix_path, bpm=100, rain=0.0)
    if a.audio_only:
        print("wrote", mix_path); return

    fdir = os.path.join(bdir, "frames"); os.makedirs(fdir, exist_ok=True)
    n = int(story.DURATION * FPS)
    if not a.mux_only:
        print(f"rendering {n} frames with {a.workers} workers...")
        with Pool(a.workers, initializer=_init, initargs=(a.story, caps, cues)) as p:
            for k, _ in enumerate(p.imap_unordered(_render_one, [(i, fdir) for i in range(a.from_frame, n)], chunksize=4)):
                if k % 150 == 0:
                    print(f"  {k}/{n}", flush=True)

    out = os.path.join(ROOT, "output", f"{name}.mp4")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(fdir, "%04d.png"),
                    "-i", mix_path, "-af", "loudnorm=I=-18.2:TP=-0.5:LRA=11",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS),
                    "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-shortest", "-movflags", "+faststart", out], check=True)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out],
                               capture_output=True, text=True).stdout.strip() or 0)
    try:
        check_length(dur, out)
    except SystemExit:
        os.remove(out)
        raise
    print("wrote", out, f"({dur:.1f}s)")

if __name__ == "__main__":
    main()
