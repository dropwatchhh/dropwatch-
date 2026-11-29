#!/usr/bin/env python3
"""Draw the Marlo before/after character sheet -> output/marlo_before_after.png"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
ROOT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ROOT)
from engine.character import draw_bust, draw_head, PAL, OUT
FONT = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
PW, PH = 1800, 2300   # panel at 2x

def gradient(w, h, top, bot):
    a = np.linspace(0, 1, h)[:, None, None]
    return Image.fromarray((np.array(top)[None, None] * (1 - a) + np.array(bot)[None, None] * a).repeat(w, 1).astype(np.uint8))

def glow(img, c, r, color, alpha):
    layer = Image.new("RGB", img.size, (0, 0, 0)); m = Image.new("L", img.size, 0)
    ImageDraw.Draw(m).ellipse([c[0]-r, c[1]-r, c[0]+r, c[1]+r], fill=int(255*alpha))
    m = m.filter(ImageFilter.GaussianBlur(r*0.45)); img.paste(Image.new("RGB", img.size, color), (0, 0), m)

def tag(img, text, xy, bg, fg=(255,255,255), size=96, rot=-4):
    f = ImageFont.truetype(FONT, size)
    tw = int(f.getlength(text)); th = int(size*1.15)
    t = Image.new("RGBA", (tw+90, th+40), (0,0,0,0)); d = ImageDraw.Draw(t)
    d.rounded_rectangle([0,0,t.width-1,t.height-1], 26, fill=bg+(255,), outline=OUT+(255,), width=8)
    d.text((t.width/2, t.height/2), text, font=f, fill=fg+(255,), anchor="mm", stroke_width=6, stroke_fill=OUT+(255,))
    t = t.rotate(rot, expand=True, resample=Image.BICUBIC); img.paste(t, (int(xy[0]), int(xy[1])), t)

def label(img, text, cx, y, size=64, color=(255,255,255)):
    f = ImageFont.truetype(FONT, size)
    ImageDraw.Draw(img).text((cx, y), text, font=f, fill=color, anchor="mm", stroke_width=8, stroke_fill=OUT)

def panel(state):
    after = state == "after"
    if after:
        img = gradient(PW, PH, (58, 34, 96), (200, 120, 90))
        glow(img, (900, 700), 800, (255, 214, 130), 0.85)
        rng = np.random.default_rng(3); d = ImageDraw.Draw(img, "RGBA")
        for _ in range(26):
            x, y, r = rng.uniform(0, PW), rng.uniform(0, 1500), rng.uniform(26, 90)
            d.ellipse([x-r, y-r, x+r, y+r], fill=(255, 226, 150, int(rng.uniform(30, 90))))
        for _ in range(60):
            x, y = rng.uniform(0, PW), rng.uniform(0, 1500); c = [(255,200,60),(80,200,180),(255,120,150),(255,255,255)][int(rng.integers(0,4))]
            d.rectangle([x, y, x+16, y+30], fill=c+(220,))
    else:
        img = gradient(PW, PH, (20, 40, 46), (44, 62, 56))
        glow(img, (300, 160), 700, (150, 190, 120), 0.55)
        d = ImageDraw.Draw(img, "RGBA")
        d.polygon([(60,60),(520,60),(640,900),(-80,900)], fill=(190,230,150,34))   # lamp cone
        d.rectangle([1300,300,1700,820], fill=(28,52,70,255), outline=OUT, width=8)   # dim window
        for i in range(4): d.line([(1300,300+i*130),(1700,300+i*130)], fill=OUT, width=6)
        d.ellipse([-120,1180,420,1500], fill=(92,70,60,255), outline=OUT, width=8)   # laundry pile
        d.ellipse([1380,1260,1760,1420], fill=(244,226,190,255), outline=OUT, width=8)  # cereal bowl
        d.line([(1700,1260),(1790,1180)], fill=(190,190,200), width=12)
    if after:
        e = dict(mouth="grin", eye=0.86, look=(8, -3), brow=(-2, -6), tilt=(0, -4), blush=0.5)
    else:
        e = dict(mouth="smirk", eye=0.72, look=(8, 3), brow=(4, -6), tilt=(6, -4), blush=0.0)
    draw_bust(img, 900, 640, 1.75, state, e, 2)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([40, 1560, PW-40, PH-40], 60, fill=(14,18,32,255) if not after else (46,22,64,255), outline=OUT, width=8)
    exprs = ([("TIRED", dict(mouth="flat", eye=0.55, look=(0,4), brow=(8,8), tilt=(0,0))),
              ("SHOCKED", dict(mouth="o", eye=1.0, look=(0,0), brow=(-22,-22), tilt=(0,0), sweat=True)),
              ("WORRIED", dict(mouth="sad", eye=0.85, look=(-6,2), brow=(-14,-14), tilt=(8,-8), sweat=True))] if not after else
             [("CONFIDENT", dict(mouth="smirk", eye=0.9, look=(8,-2), brow=(-2,-10), tilt=(0,-6), blush=0.4)),
              ("LAUGHING", dict(mouth="laugh", eye=0.45, look=(0,0), brow=(-8,-8), tilt=(0,0), blush=0.8)),
              ("WINK", dict(mouth="grin", eye=1.0, look=(10,-2), brow=(-2,-12), tilt=(0,0), blush=0.6, wink=True))])
    for i, (name, ex) in enumerate(exprs):
        cx = 330 + i * 570
        draw_head(img, cx, 1960, 0.92, state, ex, 2)
        label(img, name, cx, 2250, 54, (255, 214, 90) if after else (190, 230, 200))
    tag(img, "DAY 30" if after else "DAY 0", (50, 40), (46, 170, 120) if after else (214, 70, 70))
    label(img, "AFTER" if after else "BEFORE", 1380, 130, 130, (255,255,255))
    return img.resize((PW//2, PH//2), Image.LANCZOS)

if __name__ == "__main__":
    a, b = panel("before"), panel("after")
    sheet = Image.new("RGB", (a.width*2 + 60, a.height + 140), (12, 14, 24))
    sheet.paste(a, (20, 100)); sheet.paste(b, (a.width + 40, 100))
    d = ImageDraw.Draw(sheet)
    d.text((sheet.width/2, 52), "MARLO QUINCE  •  CHARACTER SHEET  •  ORIGINAL DESIGN", font=ImageFont.truetype(FONT, 44), fill=(255,255,255), anchor="mm")
    os.makedirs(os.path.join(ROOT, "output"), exist_ok=True)
    out = os.path.join(ROOT, "output", "marlo_before_after.png"); sheet.save(out); print(out, sheet.size)
    a.save(os.path.join(ROOT, "build", "panel_before.png")) if os.path.isdir(os.path.join(ROOT, "build")) else None
