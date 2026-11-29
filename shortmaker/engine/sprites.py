"""Pre-rendered, alpha-matted Marlo sprites (so video frames never redraw the detailed face)."""
import os, numpy as np
from PIL import Image
from .character import draw_head, draw_bust

K = 2.4
HEAD_BOX = (-215, -345, 245, 275)    # local x0,y0,x1,y1
BODY_BOX = (-350, 100, 350, 780)

EXPR = {
    "before": {
        "tired": dict(mouth="smirk", eye=0.72, look=(8, 3), brow=(4, -6), tilt=(6, -4)),
        "tired_blink": dict(mouth="smirk", eye=0.0, look=(8, 3), brow=(4, -6), tilt=(6, -4)),
        "shocked": dict(mouth="o", eye=1.0, look=(0, 0), brow=(-22, -22), tilt=(0, 0), sweat=True),
        "worried": dict(mouth="sad", eye=0.85, look=(-6, 2), brow=(-14, -14), tilt=(8, -8), sweat=True),
        "flat": dict(mouth="flat", eye=0.55, look=(0, 4), brow=(8, 8)),
        "smirk_l": dict(mouth="smirk", eye=0.85, look=(-12, 2), brow=(-4, -10), tilt=(0, -4)),
        "smirk_r": dict(mouth="smirk", eye=0.85, look=(12, 2), brow=(-4, -10), tilt=(0, -4)),
        "excited": dict(mouth="grin", eye=1.0, look=(0, -2), brow=(-14, -14), blush=0.6),
        "yawn": dict(mouth="o", eye=0.12, look=(0, 0), brow=(-10, -10)),
        "determined": dict(mouth="grin", eye=0.9, look=(0, 0), brow=(8, 8), tilt=(-10, 10)),
        "peek_l": dict(mouth="flat", eye=0.9, look=(-14, 2), brow=(-8, -8), sweat=True),
        "peek_r": dict(mouth="flat", eye=0.9, look=(14, 2), brow=(-8, -8), sweat=True),
        "ew": dict(mouth="sad", eye=0.5, look=(0, 3), brow=(6, 6), tilt=(6, -6)),
    },
    "after": {
        "confident": dict(mouth="grin", eye=0.86, look=(8, -3), brow=(-2, -6), tilt=(0, -4), blush=0.5),
        "confident_blink": dict(mouth="grin", eye=0.0, look=(8, -3), brow=(-2, -6), blush=0.5),
        "laugh": dict(mouth="laugh", eye=0.45, look=(0, 0), brow=(-8, -8), blush=0.8),
        "wink": dict(mouth="grin", eye=1.0, look=(10, -2), brow=(-2, -12), blush=0.6, wink=True),
        "smug": dict(mouth="smirk", eye=0.7, look=(10, -2), brow=(-4, -10), tilt=(0, -8), blush=0.4),
    },
}

def _render(kind, state, expr, bg):
    box = HEAD_BOX if kind == "head" else BODY_BOX
    w, h = int((box[2] - box[0]) * K), int((box[3] - box[1]) * K)
    img = Image.new("RGB", (w, h), (bg, bg, bg))
    cx, cy = -box[0] * K, -box[1] * K
    if kind == "head":
        draw_head(img, cx, cy, K, state, expr, 1)
    else:
        draw_bust(img, cx, cy, K, state, None, 1, head=False)
    return np.asarray(img).astype(np.float32)

def build(kind, state, name, expr, cache_dir):
    path = os.path.join(cache_dir, f"{kind}_{state}_{name}.png")
    if os.path.exists(path):
        return path
    blk, wht = _render(kind, state, expr, 0), _render(kind, state, expr, 255)
    alpha = 1 - (wht - blk).mean(2) / 255
    alpha = np.clip(alpha, 0, 1)
    col = np.where(alpha[..., None] > 0.01, blk / np.maximum(alpha[..., None], 1e-3), 0)
    rgba = np.dstack([np.clip(col, 0, 255), alpha * 255]).astype(np.uint8)
    Image.fromarray(rgba, "RGBA").save(path)
    return path

def all_jobs(cache_dir):
    os.makedirs(cache_dir, exist_ok=True)
    jobs = []
    for state, d in EXPR.items():
        jobs.append(("body", state, "body", None, cache_dir))
        for n, e in d.items():
            jobs.append(("head", state, n, e, cache_dir))
    return jobs

def _job(j):
    return build(*j)

_cache = {}

def load(kind, state, name, cache_dir):
    key = (kind, state, name)
    if key not in _cache:
        _cache[key] = Image.open(os.path.join(cache_dir, f"{kind}_{state}_{name}.png")).convert("RGBA")
    return _cache[key]

def place(v, spr, kind, x, y, k, S=2, flip=False):
    """Paste sprite so the head center (or body origin) lands at canvas px (x,y); k = desired local scale (px per unit, in output px)."""
    box = HEAD_BOX if kind == "head" else BODY_BOX
    s = k * S / K
    w, h = max(1, int(spr.width * s)), max(1, int(spr.height * s))
    im = spr.resize((w, h), Image.LANCZOS)
    ox, oy = -box[0] * K * s, -box[1] * K * s
    v.img.paste(im, (int(x - ox), int(y - oy)), im)
