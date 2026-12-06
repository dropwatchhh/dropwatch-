#!/usr/bin/env python3
"""Side-by-side sample: old arm style (left) vs the new gesture system (right). Writes output/arm_demo.mp4 (no audio)."""
import math, os, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "stories"))
from engine.draw import View, W, H
from engine import scenery as sc, gesture
from story_002v2 import M, sticker

K, FLOOR = 0.5, 1560
HY = FLOOR - 1180 * K
SEQ = [(0.0, 1.2, "idle"), (1.2, 1.5, "wave"), (3.0, 1.4, "point"), (4.7, 1.5, "think"), (6.5, 1.2, "shrug"),
       (8.0, 1.3, "facepalm"), (9.6, 1.3, "hips"), (11.2, 1.4, "fistpump")]
DUR = 13.0
new = gesture.Arms()
for t0, d, n in SEQ:
    if n != "idle":
        new.add(t0, d, n)

def old_pose(t):
    """How Day 1/2 shots set arms: fixed angles that switch instantly at a cue, plus constant sine wiggles."""
    p = dict(bob=4 * math.sin(t * 2.4), lsh=5 + 3 * math.sin(t * 1.7), rsh=-5 - 3 * math.sin(t * 1.9), lel=-6, rel=6)
    for t0, d, n in SEQ:
        if t0 <= t < t0 + d:
            s = math.sin(t * 20)
            p.update({"wave": dict(rsh=-150 - 10 * s, rel=10 * s), "point": dict(rsh=-90, rel=0),
                      "think": dict(rsh=-150, rel=-20), "shrug": dict(lsh=140, lel=0, rsh=-140, rel=0),
                      "facepalm": dict(rsh=-160, rel=-30), "hips": dict(lsh=60, lel=-120, rsh=-60, rel=120),
                      "fistpump": dict(rsh=-118, rel=-30 + 20 * s)}.get(n, {}))
    return p

def label(t):
    for t0, d, n in SEQ:
        if t0 <= t < t0 + d + 0.2:
            return n.upper()
    return ""

def frame(t):
    v = View()
    v.cam(1.0, W / 2, H / 2, 0, t)
    sc.gradient_bg(v, (60, 70, 110), (110, 120, 160))
    v.rect(0, FLOOR, W, H, (190, 150, 110))
    v.rect(538, 0, 542, H, (255, 255, 255))
    M(v, "before", "flat", 270, HY, K, **old_pose(t))
    M(v, "before", "flat", 810, HY, K, **new.pose(t, 810, HY, K))
    sticker(v, "OLD", 270, 300, (120, 120, 140), size=60)
    sticker(v, "NEW", 810, 300, (80, 180, 90), size=60)
    if label(t):
        sticker(v, label(t), 540, 1700, (214, 70, 70), size=70)
    return v.out()

if __name__ == "__main__":
    out = os.path.join(ROOT, "output", "arm_demo.mp4")
    with tempfile.TemporaryDirectory() as d:
        for i in range(int(DUR * 30)):
            frame(i / 30).save(os.path.join(d, f"{i:04d}.png"), compress_level=1)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "30", "-i", os.path.join(d, "%04d.png"),
                        "-c:v", "libx264", "-crf", "23", "-pix_fmt", "yuv420p", out], check=True)
    print("wrote", out)
