#!/usr/bin/env python3
"""Profile pictures of the Day-0 ("before") Marlo. 1080x1080 PNGs, face centered for a circle crop, no text, no glow-up hints."""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
ROOT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ROOT)
from engine.character import draw_bust

N, S = 1080, 2            # output size, supersample
K = 1.42 * S              # head scale (px per local unit at 2x)
FACE_LOCAL_Y = 35         # middle of eyes..mouth in head-centered units

def render_rgba(expr):
    """Character only, matted from a black and a white render (handles semi-transparent shading exactly)."""
    M = int(N * 1.3)                                    # oversize canvas so rotation never exposes an edge
    cx, cy = M * S / 2, M * S / 2 - FACE_LOCAL_Y * K
    arrs = []
    for bg in (0, 255):
        img = Image.new("RGB", (M * S, M * S), (bg, bg, bg))
        draw_bust(img, cx, cy, K, "before", expr, S)
        arrs.append(np.asarray(img).astype(np.float32))
    blk, wht = arrs
    a = np.clip(1 - (wht - blk).mean(2) / 255, 0, 1)
    col = np.where(a[..., None] > 0.01, blk / np.maximum(a[..., None], 1e-3), 0)
    return Image.fromarray(np.dstack([np.clip(col, 0, 255), a * 255]).astype(np.uint8), "RGBA")

def crop_center(im):
    w = im.width; o = (w - N * S) // 2
    return im.crop((o, o, o + N * S, o + N * S))

def sunburst(c1, c2, rays=22):
    im = Image.new("RGB", (N, N), c1); d = ImageDraw.Draw(im)
    for i in range(rays):
        a0, a1 = 2 * math.pi * i / rays, 2 * math.pi * (i + 0.5) / rays
        d.polygon([(N / 2, N / 2), (N / 2 + 1600 * math.cos(a0), N / 2 + 1600 * math.sin(a0)), (N / 2 + 1600 * math.cos(a1), N / 2 + 1600 * math.sin(a1))], fill=c2)
    return im

def halftone(c1, c2):
    im = Image.new("RGB", (N, N), c1); d = ImageDraw.Draw(im)
    for gy in range(-30, N + 60, 54):
        for gx in range(-30 + (27 if (gy // 54) % 2 else 0), N + 60, 54):
            r = 5 + 17 * (math.hypot(gx - N / 2, gy - N / 2) / 760)
            d.ellipse([gx - r, gy - r, gx + r, gy + r], fill=c2)
    return im

def pizza_pattern(c1, c2):
    im = Image.new("RGB", (N, N), c1); d = ImageDraw.Draw(im)
    for gy in range(-40, N + 100, 190):
        for gx in range(-40 + (95 if (gy // 190) % 2 else 0), N + 100, 190):
            ang = ((gx * 7 + gy * 3) % 60 - 30) * math.pi / 180
            pts = [(0, -48), (-34, 44), (34, 44)]
            pts = [(gx + x * math.cos(ang) - y * math.sin(ang), gy + x * math.sin(ang) + y * math.cos(ang)) for x, y in pts]
            d.polygon(pts, fill=c2)
            for (px, py) in [(0, 10), (-12, 26), (12, 24)]:
                x = gx + px * math.cos(ang) - py * math.sin(ang); y = gy + px * math.sin(ang) + py * math.cos(ang)
                d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=c1)
    return im

def compose(bg, char, tilt):
    ch = crop_center(char.rotate(tilt, resample=Image.BICUBIC, center=(char.width / 2, char.height / 2)))
    ch = ch.resize((N, N), Image.LANCZOS)
    alpha = ch.getchannel("A")
    halo = alpha.filter(ImageFilter.MaxFilter(25)).filter(ImageFilter.GaussianBlur(2))        # white sticker edge for contrast
    out = bg.convert("RGBA")
    out.paste(Image.new("RGBA", (N, N), (255, 255, 255, 255)), (0, 0), halo)
    out.alpha_composite(ch)
    return out.convert("RGB")

OPTIONS = [
    ("1_blue_tired_smirk", sunburst((38, 198, 255), (92, 214, 255)), dict(mouth="smirk", eye=0.74, look=(8, 3), brow=(4, -6), tilt=(6, -4)), -3),
    ("2_coral_sheepish_grin", halftone((255, 96, 122), (240, 62, 96)), dict(mouth="grin", eye=0.82, look=(-6, 2), brow=(-6, -8), tilt=(0, -4), blush=0.5), 3),
    ("3_violet_wink", pizza_pattern((120, 82, 255), (146, 112, 255)), dict(mouth="smirk", eye=0.9, look=(10, 0), brow=(-4, -10), tilt=(0, -6), blush=0.3, wink=True), -4),
]

def circle_preview(img, d):
    im = img.resize((d, d), Image.LANCZOS)
    m = Image.new("L", (d * 4, d * 4), 0); ImageDraw.Draw(m).ellipse([0, 0, d * 4 - 1, d * 4 - 1], fill=255)
    m = m.resize((d, d), Image.LANCZOS)
    out = Image.new("RGBA", (d, d), (0, 0, 0, 0)); out.paste(im, (0, 0), m)
    return out

if __name__ == "__main__":
    os.makedirs(os.path.join(ROOT, "output", "avatars"), exist_ok=True)
    files = []
    for name, bg, expr, tilt in OPTIONS:
        img = compose(bg, render_rgba(expr), tilt)
        p = os.path.join(ROOT, "output", "avatars", f"marlo_avatar_{name}.png"); img.save(p); files.append(p); print(p, img.size)
    # preview sheet: circle crops at 320 / 96 / 44 px
    sheet = Image.new("RGB", (3 * 400 + 40, 560), (238, 238, 242))
    for i, p in enumerate(files):
        img = Image.open(p)
        x = 20 + i * 400
        for d, y in ((340, 30), (96, 400), (44, 400)):
            xx = x + (30 if d == 340 else (50 if d == 96 else 230))
            pv = circle_preview(img, d)
            sheet.paste(pv, (xx, y if d == 340 else 410), pv)
    sheet.save(os.path.join(ROOT, "output", "avatars", "marlo_avatar_circle_previews.png")); print("preview sheet written")
