"""Story 002 — "Day 0: The Best Man". Original characters, script, art and sounds.

Format study (from the reference recording): series-episode arc, HUD + A/B choice cards, comment/follow call to action.
Nothing from the reference is reused.
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from engine.draw import *  # noqa
from engine import sprites

TITLE = "Day 0: The Best Man"
DURATION = 42.0
SPR_DIR = os.path.join(HERE, "..", "build", "sprites")
OUT = (38, 24, 30)
GOLD, TEAL, CREAM, NAVY = (255, 200, 60), (40, 190, 180), (250, 240, 215), (14, 22, 48)
CUES = {}   # filled by build.py: "line:wordindex" -> (start, end)

def cue(line, idx, default):
    return CUES.get(f"{line}:{idx}", (default, default + 0.5))

# ------------------------------------------------------------------ script (original)
VOICE = dict(voice="am_adam")
NARRATION = [
    dict(id="l0", text="Day thirty. Sharp suit. Perfect hair.", start=0.15, max_end=1.95),
    dict(id="l1", text="But thirty days earlier? This is Marlo. Thirty-three. Two years since his last haircut, and zero matching socks.", start=2.15, max_end=7.5),
    dict(id="l2", text="Then his best friend Priya texts. Her wedding is in thirty days. Is he still the best man?", start=7.7, max_end=12.6),
    dict(id="l3", text="Years ago, she saved him a seat at her graduation. He never showed. Then her birthday. Then her housewarming. He was too embarrassed to be seen.", start=12.9, max_end=21.8),
    dict(id="l4", text="Now he has thirty days to finally show up. And you control his glow-up.", start=22.1, max_end=27.4),
    dict(id="l5", text="But first, there's a sock on his ceiling fan, and a drawer marked unsent.", start=27.7, max_end=33.0),
    dict(id="l6", text="You decide Marlo's next upgrade. Comment A for a new outfit, or B for a fitness glow-up.", start=33.3, max_end=38.3),
    dict(id="l7", text="Follow to see the winner.", start=38.6, max_end=41.4),
]
HOOK = dict(lines=["DAY 30?!"], start=0.0, end=1.9)
SFX = [
    (0.00, "fanfare", 1.0), (1.90, "scratch", 1.0), (2.00, "whoosh", 0.6), (2.45, "boing", 0.6), (2.95, "splat", 0.9),
    (3.40, "ding", 0.8), (4.00, "ding", 0.8), (4.60, "whoosh", 0.5), (5.80, "ding", 0.8), (7.60, "whoosh", 0.5),
    (8.20, "ding", 1.0), (9.20, "pop", 0.8), (9.22, "zing", 0.5), (10.40, "whoosh", 0.5), (10.55, "pop", 0.6),
    (11.20, "pop", 0.6), (11.90, "type", 0.8), (12.60, "pop", 0.6), (12.90, "whoosh", 0.5), (14.40, "womp", 0.8),
    (15.30, "whoosh", 0.4), (17.00, "womp", 0.8), (17.70, "whoosh", 0.4), (19.40, "womp", 0.8), (20.10, "swell", 0.6),
    (22.00, "whoosh", 0.5), (22.10, "ding", 0.8), (24.40, "zing", 0.7), (24.50, "swell", 0.7), (27.50, "whoosh", 0.5),
    (27.90, "whirr", 0.8), (28.80, "pop", 0.8), (30.50, "whoosh", 0.5), (30.70, "swell", 0.5), (33.20, "whoosh", 0.6),
    (33.45, "pop", 0.7), (33.75, "pop", 0.7), (38.60, "ding", 0.8), (41.60, "whoosh", 0.6),
]
FLASHES = [(0.0, 0.7), (1.9, 0.9), (9.2, 0.35)]
WHIPS = []
BLACK_FROM = 99.0
CUTS = [0, 2.0, 4.6, 7.6, 10.4, 12.9, 15.3, 17.7, 20.1, 22.0, 24.4, 27.5, 30.5, 33.2, 41.6, 42.0]


# ------------------------------------------------------------------ drawing helpers
def O(v, pts, fill, ow=5):
    v.poly(pts, fill)
    P = [v.P(x, y) for x, y in pts]
    v.d.line(P + [P[0]], fill=OUT, width=max(1, int(ow * v.zoom * S)), joint="curve")

def OE(v, x, y, rx, ry, fill, ow=5):
    v.ell(x, y, rx, ry, fill, OUT, ow)

def OR(v, x0, y0, x1, y1, fill, r=14, ow=5):
    a, b = v.P(x0, y0), v.P(x1, y1)
    v.d.rounded_rectangle([a, b], radius=v.L(r), fill=fill, outline=OUT, width=max(1, int(ow * v.zoom * S)))

def gradient_bg(v, top, bot):
    key = (top, bot)
    if key not in gradient_bg.c:
        a = np.linspace(0, 1, H * S)[:, None, None]
        arr = (np.array(top)[None, None] * (1 - a) + np.array(bot)[None, None] * a) * np.ones((1, W * S, 1))
        gradient_bg.c = {key: Image.fromarray(arr.astype(np.uint8))}
    v.img.paste(gradient_bg.c[key])
gradient_bg.c = {}

def sticker(v, text, x, y, bg, fg=(255, 255, 255), size=64, rot_deg=-4, scale=1.0, alpha=1.0, stroke=4):
    """Sticker label in screen space (output px). Rounded tag with thick outline."""
    if scale <= 0.02:
        return
    f = ImageFont.truetype(FONT, int(size * S))
    tw = int(f.getlength(text) * XS)
    t = Image.new("RGBA", (tw + int(size * 0.9 * S), int(size * 1.5 * S)), (0, 0, 0, 0))
    d = ImageDraw.Draw(t)
    d.rounded_rectangle([0, 0, t.width - 1, t.height - 1], int(size * 0.3 * S), fill=bg + (255,), outline=OUT + (255,), width=int(6 * S))
    txt = Image.new("RGBA", (int(f.getlength(text) + 20 * S), int(size * 1.5 * S)), (0, 0, 0, 0))
    ImageDraw.Draw(txt).text((txt.width / 2, txt.height / 2), text, font=f, fill=fg + (255,), anchor="mm", stroke_width=int(stroke * S), stroke_fill=OUT + (255,))
    txt = txt.resize((int(txt.width * XS), txt.height), Image.LANCZOS)
    t.paste(txt, ((t.width - txt.width) // 2, 0), txt)
    if scale != 1.0:
        t = t.resize((max(1, int(t.width * scale)), max(1, int(t.height * scale))), Image.LANCZOS)
    t = t.rotate(rot_deg, expand=True, resample=Image.BICUBIC)
    v.img.paste(t, (int(x * S - t.width / 2), int(y * S - t.height / 2)), t)

def pop(t, t0, dur=0.22):
    """0 before t0, overshoot pop to 1."""
    return 0.0 if t < t0 else ease_back((t - t0) / dur)

def marlo(v, state, expr, x, y, k, bob=0.0, tilt=0.0):
    X, Y = v.P(x, y + bob)
    kk = k * v.zoom
    sprites.place(v, sprites.load("body", state, "body", SPR_DIR), "body", X, Y, kk, S)
    sprites.place(v, sprites.load("head", state, expr, SPR_DIR), "head", X, Y, kk, S)

def blinky(t, base, blink, period=3.1, phase=0.0):
    return blink if ((t + phase) % period) < 0.12 else base

def nocam(v, fn):
    save = (v.zoom, v.cx, v.cy, v.sx, v.sy)
    v.zoom, v.cx, v.cy, v.sx, v.sy = 1.0, W / 2, H / 2, 0.0, 0.0
    fn()
    v.zoom, v.cx, v.cy, v.sx, v.sy = save

def hud(v, t, t0, pct=0):
    k = pop(t, t0, 0.3)
    if k <= 0:
        return
    def f():
        x, y = 30, 28 + (1 - min(k, 1)) * -120
        OR(v, x, y, x + 74, y + 84, (255, 255, 255), 10, 4)
        v.rect(x, y, x + 74, y + 24, (220, 60, 60), 10)
        v.text_screen("30", x + 37, y + 56, 50, (30, 30, 40), stroke_w=0)
        v.text_screen("DAYS", x + 118, y + 24, 30, (255, 255, 255), stroke_w=4)
        v.text_screen("30", x + 118, y + 60, 40, GOLD, stroke_w=5)
        OR(v, x + 190, y + 18, 1050, y + 62, (30, 30, 44), 22, 4)
        v.text_screen("GLOW-UP", x + 262, y + 40, 26, (230, 230, 240), stroke_w=3)
        v.text_screen(f"{pct}%", 1004, y + 40, 26, (255, 100, 110), stroke_w=3)
        v.ell(x + 214, y + 62 + 0, 9, 9, (255, 80, 90), OUT, 2) if False else None
    nocam(v, f)

def confetti(v, t, n=40, y_max=1900, seed=1):
    rng = np.random.default_rng(seed)
    cols = [(255, 200, 60), (80, 200, 180), (255, 110, 150), (255, 255, 255), (150, 110, 255)]
    for i in range(n):
        x0, sp, ph = rng.uniform(0, W), rng.uniform(220, 520), rng.uniform(0, 6)
        y = (t * sp + ph * 300) % (y_max + 100) - 50
        x = x0 + 30 * math.sin(t * 3 + ph)
        a = t * 5 + ph
        pts = [(x + 14 * math.cos(a + q), y + 22 * math.sin(a + q) * 0.6 + 14 * math.sin(a + q)) for q in (0, 1.7, 3.1, 4.7)]
        v.poly(pts, cols[i % 5])

def sparkle(v, x, y, r, color=(255, 240, 190)):
    pts = []
    for i in range(8):
        rr = r if i % 2 == 0 else r * 0.25
        a = -math.pi / 2 + i * math.pi / 4
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    v.poly(pts, color)

def bedroom(v, t, dim=1.0):
    gradient_bg(v, (20, 42, 48), (44, 62, 56))
    v.glow(300, 260, 640, (150, 190, 120), 0.5 * dim)
    OR(v, 700, 200, 1040, 640, (28, 52, 70), 6, 6)
    for i in range(1, 4):
        v.line([(700, 200 + i * 110), (1040, 200 + i * 110)], 5, OUT)
    O(v, [(-40, 1560), (1120, 1560), (1120, 1960), (-40, 1960)], (70, 48, 40), 6)
    for i, (x, y, c) in enumerate([(80, 1700, (255, 110, 150)), (860, 1820, (80, 180, 255)), (420, 1880, (255, 255, 255))]):
        O(v, rot([(x, y), (x + 70, y), (x + 70, y + 36), (x, y + 36)], x, y, 0.4 * (i - 1)), c, 4)


# ------------------------------------------------------------------ shots
def shot_open(v, t):
    # 0-2: Day-30 Marlo bursts in
    z = kf(t, [(0, 1.18), (0.45, 1.02), (1.9, 1.08)], ease_out)
    v.cam(z, 540, 960, 14 * math.exp(-t * 6), t)
    gradient_bg(v, (52, 28, 96), (232, 150, 96))
    v.glow(540, 700, 900, (255, 214, 130), 0.9)
    for sx in (-1, 1):
        v.poly([(540, -100), (540 + sx * 90, -100), (540 + sx * 560, 1500), (540 + sx * 160, 1500)], (255, 236, 170))
    confetti(v, t, 46, 1900, 4)
    x = lerp(1300, 540, ease_out(t / 0.5))
    bounce = -26 * math.exp(-max(0, t - 0.5) * 6) * math.sin((t - 0.5) * 22) if t > 0.5 else 0
    marlo(v, "after", "wink" if 1.45 < t < 1.9 else blinky(t, "confident", "confident_blink", 1.9), x, 790, 1.5, bounce)
    for i in range(7):
        a = i * 0.9 + t * 4
        sparkle(v, 540 + 330 * math.cos(a), 760 + 250 * math.sin(a * 0.8), 20 + 10 * (i % 3))


def shot_tub(v, t):
    # 2-4.6: Day 0, Marlo in an empty tub eating cereal, laundry avalanche
    k = t - 2.0
    v.cam(lerp(1.0, 1.1, k / 2.6), 540, 980, 7 * math.exp(-max(0, t - 2.95) * 7) if t > 2.95 else 0, t)
    gradient_bg(v, (190, 224, 218), (170, 208, 204))
    for gx in range(0, 1100, 120):
        v.line([(gx, 0), (gx, 1300)], 4, (140, 184, 180))
    for gy in range(0, 1300, 120):
        v.line([(0, gy), (1080, gy)], 4, (140, 184, 180))
    O(v, [(-40, 1320), (1120, 1320), (1120, 1960), (-40, 1960)], (216, 190, 160), 6)
    marlo(v, "before", "shocked" if 2.95 < t < 3.5 else "flat" if t > 3.5 else blinky(t, "tired", "tired_blink"), 540, 860, 1.3, 4 * math.sin(t * 5))
    # tub front
    O(v, [(110, 1290), (970, 1290), (1030, 1560), (960, 1800), (120, 1800), (50, 1560)], (255, 255, 255), 7)
    O(v, [(110, 1290), (970, 1290), (990, 1350), (90, 1350)], (230, 238, 240), 6)
    OE(v, 800, 1560, 150, 26, (200, 210, 214), 5)
    # cereal bowl, fork
    OE(v, 540, 1160, 190, 56, (255, 214, 90), 6)
    OE(v, 540, 1145, 160, 36, (236, 196, 150), 4)
    for q in range(10):
        OE(v, 430 + q * 24, 1140 + 8 * math.sin(q * 2), 11, 8, (200, 140, 60), 3)
    fy = 1080 - 150 * (0.5 + 0.5 * math.sin(t * 7))
    v.line([(640, 1170), (600, fy), (590, fy - 70)], 12, (210, 214, 224))
    # laundry avalanche
    rng = np.random.default_rng(8)
    cols = [(255, 110, 150), (80, 180, 255), (255, 190, 60), (150, 110, 255), (90, 210, 150), (255, 255, 255)]
    for i in range(16):
        t0 = 2.35 + i * 0.045
        if t < t0:
            continue
        kk = t - t0
        x0 = 540 + rng.uniform(-280, 280)
        ytop = -200 + 1100 * min(1, kk / 0.55) ** 2 * (0.7 + 0.3 * rng.random())
        yy = min(ytop, 560 + rng.uniform(0, 300))
        O(v, rot([(x0 - 70, yy - 40), (x0 + 70, yy - 36), (x0 + 60, yy + 50), (x0 - 60, yy + 46)], x0, yy, rng.uniform(-1, 1)), cols[i % 6], 5)
    if t > 3.5:  # a lone sock on his head
        O(v, rot([(500, 590), (580, 570), (600, 640), (540, 690), (520, 650)], 540, 620, 0.2), (255, 160, 60), 5)
    # stickers
    if t > 2.0:
        sticker(v, "DAY 0", 150, 110, (214, 70, 70), size=64, rot_deg=-4, scale=pop(t, 2.0))
    sticker(v, "SOCKS MATCHING: 0", 360, 1010, (46, 150, 210), size=48, rot_deg=-5, scale=pop(t, 3.4))
    sticker(v, "LAST HAIRCUT: 2 YRS", 700, 1090, (214, 90, 170), size=48, rot_deg=4, scale=pop(t, 4.0))


def shot_socks(v, t):
    k = t - 4.6
    v.cam(lerp(1.0, 1.08, k / 3.0), 540, 1100, 0, t)
    gradient_bg(v, (150, 100, 70), (110, 70, 50))
    for gy in range(0, 1960, 140):
        v.line([(0, gy), (1080, gy)], 5, (90, 58, 42))
    # legs + mismatched socks + sandals
    for sx, c1, c2, kind in ((-1, (255, 150, 50), (255, 235, 200), "stripe"), (1, (80, 190, 130), (255, 255, 255), "dots")):
        cx = 540 + sx * 190
        O(v, [(cx - 70, 500), (cx + 70, 500), (cx + 76, 1100), (cx - 76, 1100)], (232, 176, 132), 6)
        O(v, [(cx - 80, 1060), (cx + 80, 1060), (cx + 86, 1320), (cx - 86, 1320)], c1, 6)
        if kind == "stripe":
            for yy in range(1100, 1300, 50):
                v.rect(cx - 83, yy, cx + 83, yy + 22, c2)
        else:
            for yy in range(1090, 1300, 55):
                for xx in (-46, 0, 46):
                    v.circ(cx + xx + (25 if (yy // 55) % 2 else 0) * 0, yy + 20, 9, c2)
        O(v, [(cx - 120, 1320), (cx + 120, 1320), (cx + 140, 1420), (cx - 130, 1440)], (140, 90, 60), 6)
        for q in (-60, 0, 60):
            v.line([(cx + q, 1320), (cx + q * 0.9, 1260)], 10, (210, 160, 100))
    sticker(v, "NOT A MATCH", 540, 420, (214, 70, 70), size=70, rot_deg=-3, scale=pop(t, 5.2))
    if t > 6.3:
        sticker(v, "EW!", 860, 1020, (120, 200, 90), size=90, rot_deg=7, scale=pop(t, 6.3))


def shot_phone(v, t):
    k = t - 7.6
    v.cam(lerp(1.0, 1.12, k / 2.8), 540, 960, 0, t)
    bedroom(v, t)
    state_expr = "shocked" if t > 9.0 else blinky(t, "tired", "tired_blink")
    marlo(v, "before", state_expr, 540, 900, 1.35, 5 * math.sin(t * 3))
    # phone over his chest
    px, py = 560, 1500
    ph = rot([(px - 130, py - 200), (px + 130, py - 200), (px + 130, py + 200), (px - 130, py + 200)], px, py, -0.08)
    O(v, ph, (30, 34, 46), 7)
    scr = rot([(px - 112, py - 178), (px + 112, py - 178), (px + 112, py + 178), (px - 112, py + 178)], px, py, -0.08)
    v.poly(scr, (80, 150, 230))
    v.glow(px, py - 200, 360, (120, 190, 255), 0.35)
    # notification banner
    if t > 8.2:
        bx = kf(t, [(8.2, -300), (8.5, 0)], ease_back)
        def f():
            OR(v, 70, 90 + bx, 1010, 330 + bx, (255, 255, 255), 30, 6)
            v.ell(150, 210 + bx, 46, 46, (46, 170, 120), OUT, 4)
            v.text_screen("P", 150, 212 + bx, 56, (255, 255, 255), stroke_w=4)
            v.text_screen("PRIYA", 330, 150 + bx, 40, (30, 30, 40), stroke_w=0)
            v.text_screen("Wedding in 30 days.", 560, 220 + bx, 44, (60, 60, 76), stroke_w=0)
            v.text_screen("You're still my best man... right?", 560, 282 + bx, 44, (60, 60, 76), stroke_w=0)
        nocam(v, f)
    if t > 9.2:
        sc = pop(t, 9.2, 0.25)
        def g():
            OR(v, 760, 470, 1010, 700, (255, 255, 255), 16, 6)
            v.rect(760, 470, 1010, 520, (220, 60, 60), 16)
            v.text_screen("DAYS", 885, 495, 32, (255, 255, 255), stroke_w=3)
            v.text_screen("30", 885, 615, 130 * min(sc, 1.15), (30, 30, 40), stroke_w=0)
        nocam(v, g)


def chat_bubble(v, text, x, y, w, mine, k, h=96):
    if k <= 0:
        return
    s = min(k, 1.0)
    bg = (60, 150, 240) if mine else (255, 255, 255)
    fg = (255, 255, 255) if mine else (30, 30, 40)
    OR(v, x, y, x + w, y + h * s, bg, 36, 5)
    v.text_screen(text, x + w / 2, y + h * s / 2, 44, fg, stroke_w=0, scale=s)

def shot_chat(v, t):
    v.cam(1.0, 540, 960, 0, t)
    gradient_bg(v, (18, 22, 44), (30, 38, 70))
    OR(v, 70, 170, 1010, 1500, (246, 240, 226), 44, 7)
    v.rect(70, 170, 1010, 330, (46, 160, 110), 44)
    v.rect(70, 270, 1010, 330, (46, 160, 110), 0)
    v.ell(170, 250, 50, 50, (255, 255, 255), OUT, 4)
    v.text_screen("P", 170, 252, 62, (46, 150, 100), stroke_w=0)
    v.text_screen("PRIYA", 400, 232, 56, (255, 255, 255), stroke_w=4)
    v.text_screen("best friend", 420, 292, 34, (220, 255, 235), stroke_w=0)
    chat_bubble(v, "Wedding in 30 days", 120, 400, 500, False, pop(t, 10.5))
    chat_bubble(v, "You're still my best man... right?", 120, 540, 780, False, pop(t, 11.15), 100)
    if 11.9 < t < 12.55:
        OR(v, 640, 720, 960, 830, (60, 150, 240), 40, 5)
        for q in range(3):
            v.circ(720 + q * 80, 775 - 12 * max(0, math.sin(t * 10 - q)), 16, (255, 255, 255))
    chat_bubble(v, "uh", 720, 720, 240, True, pop(t, 12.55))
    sticker(v, "DAY 0", 150, 80, (214, 70, 70), size=54, rot_deg=-3)


def chair(v, x, y, s=1.0, hat=False, cap=False, card="MARLO"):
    for dx in (-60, 60):
        O(v, [(x + dx * s - 8 * s, y), (x + dx * s + 8 * s, y), (x + dx * s + 8 * s, y + 230 * s), (x + dx * s - 8 * s, y + 230 * s)], (120, 120, 140), 4)
    O(v, [(x - 90 * s, y - 20 * s), (x + 90 * s, y - 20 * s), (x + 90 * s, y + 20 * s), (x - 90 * s, y + 20 * s)], (170, 90, 80), 5)
    O(v, [(x - 80 * s, y - 260 * s), (x + 80 * s, y - 260 * s), (x + 80 * s, y - 40 * s), (x - 80 * s, y - 40 * s)], (170, 90, 80), 5)
    OR(v, x - 100 * s, y - 210 * s, x + 100 * s, y - 130 * s, (255, 255, 255), 8, 4)
    return (x, y - 170 * s)

def shot_flash(v, t, which):
    t0 = [12.9, 15.3, 17.7][which]
    k = t - t0
    v.cam(lerp(1.0, 1.08, k / 2.4), 540, 960, 0, t)
    gradient_bg(v, (150, 96, 40), (92, 56, 40))
    v.glow(540, 500, 820, (255, 214, 130), 0.5)
    O(v, [(-40, 1400), (1120, 1400), (1120, 1960), (-40, 1960)], (120, 80, 56), 6)
    if which == 0:  # graduation
        OR(v, 140, 220, 940, 360, (255, 255, 255), 14, 6)
        v.text_screen("CONGRATS GRADS!", 540, 292, 70, (46, 70, 140), stroke_w=0)
        for i, x in enumerate((220, 880)):
            O(v, [(x - 30, 760), (x + 30, 760), (x + 30, 1400), (x - 30, 1400)], (170, 90, 80), 5)
        cx, cy = chair(v, 540, 1280, 1.5)
        v.text_screen("RESERVED:", 540, cy - 24, 38, (60, 40, 40), stroke_w=0)
        v.text_screen("MARLO", 540, cy + 20, 52, (214, 70, 70), stroke_w=0)
        O(v, rot([(380, 1370), (520, 1330), (560, 1390), (420, 1430)], 470, 1380, 0.3), (30, 30, 44), 5)  # fallen cap
        by = 700 + 140 * min(1, k / 1.8) ** 2
        OE(v, 840, by, 70, 86, (214, 70, 70), 5)
        v.line([(840, by + 86), (830, by + 260)], 5, OUT)
    elif which == 1:  # birthday
        OR(v, 270, 1100, 810, 1400, (255, 240, 220), 20, 6)   # table
        OR(v, 380, 940, 700, 1100, (255, 150, 190), 16, 6)    # cake
        OR(v, 380, 940, 700, 990, (255, 255, 255), 16, 5)
        for cx in (440, 540, 640):
            v.rect(cx - 6, 840, cx + 6, 940, (80, 180, 255))
            O(v, [(cx, 780 + 6 * math.sin(t * 12 + cx)), (cx - 14, 838), (cx + 14, 838)], (255, 200, 60), 3)
        cx, cy = chair(v, 880, 1290, 1.2)
        v.text_screen("MARLO", 880, cy, 40, (214, 70, 70), stroke_w=0)
        O(v, [(840, 1010), (920, 1010), (880, 890)], (80, 200, 180), 5)   # party hat on chair
        for i, x in enumerate((130, 200)):
            by = 520 + 20 * math.sin(t * 2 + i)
            OE(v, x, by, 64, 80, [(255, 110, 150), (80, 180, 255)][i], 5)
    else:  # housewarming
        OR(v, 140, 1060, 440, 1360, (190, 140, 80), 10, 6)
        OR(v, 190, 920, 490, 1060, (210, 160, 100), 10, 6)
        O(v, [(740, 1100), (860, 1100), (880, 1380), (720, 1380)], (200, 100, 70), 6)
        for q in range(6):
            O(v, [(800, 1100), (800 + 90 * math.cos(q * 1.0 + 3), 960 + 40 * math.sin(q)), (800 + 30, 1000)], (60, 170, 90), 4)
        OR(v, 300, 1560, 780, 1670, (140, 100, 60), 14, 6)
        v.text_screen("WELCOME HOME", 540, 1615, 56, (255, 240, 200), stroke_w=0)
        cx, cy = chair(v, 560, 1230, 1.3)
        v.text_screen("MARLO", 560, cy, 44, (214, 70, 70), stroke_w=0)
    # VHS-style overlay
    for ly in range(0, 1920, 8):
        v.d.line([(0, ly * S), (W * S, ly * S)], fill=(0, 0, 0), width=1) if False else None
    sticker(v, "BACK THEN", 220, 110, (120, 80, 50), size=54, rot_deg=-3)
    dot = 1 if int(t * 2) % 2 == 0 else 0
    if dot:
        v.ell(660, 112, 14, 14, (255, 60, 60), None, 0) if False else None
    sticker(v, ["GRADUATION", "BIRTHDAY", "HOUSEWARMING"][which], 800, 1710, (30, 30, 44), size=48, rot_deg=3)
    if (t * 2) % 2 < 1:
        nocam(v, lambda: v.ell(500, 110, 14, 14, (255, 60, 60), None, 0))


def shot_worry(v, t):
    k = t - 20.1
    v.cam(lerp(1.0, 1.15, k / 1.9), 540, 1100, 0, t)
    gradient_bg(v, (30, 30, 56), (14, 16, 32))
    v.glow(540, 880, 700, (100, 120, 200), 0.35)
    marlo(v, "before", "worried", 540, 900, 1.7, 3 * math.sin(t * 4))
    sticker(v, "TOO EMBARRASSED", 540, 1500, (90, 70, 150), size=62, rot_deg=-2, scale=pop(t, 20.4))


def shot_hud(v, t):
    k = t - 22.0
    v.cam(lerp(1.0, 1.06, k / 2.4), 540, 960, 0, t)
    bedroom(v, t)
    marlo(v, "before", blinky(t, "tired", "tired_blink", 2.7), 540, 960, 1.4, 5 * math.sin(t * 3))
    hud(v, t, 22.1)
    sticker(v, "30 DAYS LEFT", 790, 400, (220, 60, 60), size=64, rot_deg=5, scale=pop(t, 22.6))


def shot_glow(v, t):
    k = t - 24.4
    v.cam(lerp(1.0, 1.22, ease_out(k / 3.0)), 540, 980, 0, t)
    bedroom(v, t, 1.3)
    marlo(v, "before", "excited" if t > 25.0 else "tired", 540, 960, 1.4, 6 * math.sin(t * 5))
    hud(v, 99, 0) if False else hud(v, t, 22.1)
    for i in range(10):
        a = i * 0.8 + t * 3
        sparkle(v, 540 + 360 * math.cos(a), 900 + 260 * math.sin(a * 0.9), 22 + 8 * (i % 3))
    sticker(v, "YOU DECIDE", 300, 1500, (46, 170, 120), size=70, rot_deg=-6, scale=pop(t, 24.7))
    sticker(v, "THE GLOW-UP", 720, 1600, (214, 90, 170), size=70, rot_deg=4, scale=pop(t, 25.4))


def shot_fan(v, t):
    k = t - 27.5
    v.cam(1.0, 540, 960, 0, t)
    gradient_bg(v, (230, 224, 210), (200, 196, 186))
    v.rect(0, 0, W, 360, (240, 236, 224))
    v.line([(540, 0), (540, 440)], 14, (120, 120, 130))
    OE(v, 540, 480, 70, 46, (90, 90, 104), 6)
    a0 = t * 9
    for i in range(4):
        a = a0 + i * math.pi / 2
        pts = [(540 + 70 * math.cos(a), 480 + 24 * math.sin(a))]
        e1 = (540 + 440 * math.cos(a - 0.12), 480 + 150 * math.sin(a - 0.12))
        e2 = (540 + 440 * math.cos(a + 0.12), 480 + 150 * math.sin(a + 0.12))
        O(v, [pts[0], e1, e2], (150, 110, 80), 6)
    # the sock on a blade tip
    ex, ey = 540 + 430 * math.cos(a0), 480 + 148 * math.sin(a0)
    O(v, rot([(ex - 30, ey), (ex + 30, ey), (ex + 34, ey + 130), (ex - 44, ey + 140)], ex, ey, math.sin(a0) * 0.5), (255, 160, 60), 5)
    marlo(v, "before", "shocked", 540, 1520, 0.95, 3 * math.sin(t * 6))
    sticker(v, "HOW?!", 560, 1060, (214, 70, 70), size=110, rot_deg=-5, scale=pop(t, 28.8))


def shot_drawer(v, t):
    k = t - 30.5
    v.cam(lerp(1.0, 1.1, k / 2.7), 540, 1000, 0, t)
    gradient_bg(v, (30, 24, 34), (14, 12, 20))
    v.glow(540, 1000, 700, (255, 200, 90), 0.25)
    OR(v, 120, 420, 960, 1560, (140, 96, 60), 22, 8)
    OR(v, 170, 560, 910, 1100, (170, 120, 76), 16, 7)
    OR(v, 440, 780, 640, 840, (230, 200, 120), 18, 6)
    OR(v, 220, 330, 860, 430, (110, 76, 48), 14, 7)
    v.text_screen("UNSENT", 540, 700, 110, (255, 255, 255), stroke_w=10, scale=pop(t, 30.7))
    # caution tape
    tp = rot([(40, 880), (1040, 880), (1040, 990), (40, 990)], 540, 935, -0.16)
    O(v, tp, (255, 200, 60), 6)
    for i in range(-1, 11):
        x = 40 + i * 110
        q = rot([(x, 880), (x + 50, 880), (x + 20, 990), (x - 30, 990)], 540, 935, -0.16)
        v.poly(q, (30, 24, 34))
    v.text_screen("SEALED SINCE 2018", 540, 935, 58, (255, 255, 255), stroke_w=7, scale=1.0)
    sticker(v, "?", 880, 480, GOLD, fg=(30, 24, 34), size=130, rot_deg=8, scale=pop(t, 31.4))


def card_pic_outfit(v, T, t):
    O(v, [T(0, -150), T(-8, -128), T(8, -118)], (230, 230, 240), 4)   # hanger hook
    v.line([T(0, -130), T(-130, -60), T(130, -60), T(0, -130)], 10, (230, 230, 240))
    O(v, [T(-120, -50), T(120, -50), T(190, 40), T(130, 70), T(90, 20), T(86, 190), T(-86, 190), T(-90, 20), T(-130, 70), T(-190, 40)], (20, 150, 110), 6)
    O(v, [T(-40, -50), T(0, 60), T(40, -50), T(0, -20)], (250, 240, 215), 4)
    O(v, [T(-40, -50), T(-86, 40), T(-20, 150), T(0, 60)], (12, 100, 76), 4)
    O(v, [T(40, -50), T(86, 40), T(20, 150), T(0, 60)], (12, 100, 76), 4)
    sparkle(v, *T(150, -110), 24)
    sparkle(v, *T(-160, 120), 18)

def card_pic_fit(v, T, t):
    bar = [T(-170, 0), T(170, 0), T(170, 18), T(-170, 18)]
    O(v, bar, (190, 196, 210), 5)
    for sx in (-1, 1):
        O(v, [T(sx * 190, -90), T(sx * 150, -90), T(sx * 150, 108), T(sx * 190, 108)], (60, 64, 84), 5)
        O(v, [T(sx * 150, -60), T(sx * 112, -60), T(sx * 112, 78), T(sx * 150, 78)], (80, 84, 108), 5)
    for q in range(3):
        v.circ(*T(-210 + q * 14, -130 - q * 24), 8, (150, 210, 255))
    sparkle(v, *T(150, -150), 22)

def draw_card(v, cx, cy, rot_deg, sc, letter, title, sub, base, pic, t, boost=0.0):
    sc = sc * (1 + 0.07 * boost)
    a = math.radians(rot_deg)
    def T(lx, ly):
        x, y = lx * sc, ly * sc
        return (cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a))
    if boost > 0:
        v.glow(cx, cy, 380 * sc, GOLD, 0.7 * boost)
    O(v, [T(-215, -320), T(215, -320), T(215, 320), T(-215, 320)], (255, 255, 255), 8)
    O(v, [T(-195, -300), T(195, -300), T(195, 70), T(-195, 70)], base, 6)
    pic(v, lambda x, y: T(x, y - 100), t)
    X, Y = T(-190, -290)
    v.circ(X, Y, 44 * sc, GOLD)
    v.ell(X, Y, 44 * sc, 44 * sc, GOLD, OUT, 6)
    nocam(v, lambda: v.text_screen(letter, X, Y + 4, 62, (30, 30, 40), stroke_w=0))
    l1, l2 = title.split('|')
    col = tuple(int(c * 0.55) for c in base)
    nocam(v, lambda: v.text_screen(l1, *T(0, 140), int(78 * sc), col, stroke_w=0))
    nocam(v, lambda: v.text_screen(l2, *T(0, 215), int(78 * sc), col, stroke_w=0))
    nocam(v, lambda: v.text_screen(sub, *T(0, 285), int(32 * sc), (110, 110, 130), stroke_w=0))

def shot_poll(v, t):
    k = t - 33.2
    v.cam(1.0, 540, 960, 0, t)
    bedroom(v, t, 0.9)
    hud(v, t, 22.1)
    a_in, b_in = ease_back((t - 33.3) / 0.35), ease_back((t - 33.55) / 0.35)
    ta, tb = cue("l6", 6, 35.8), cue("l6", 12, 37.2)
    boost_a = 1.0 if ta[0] - 0.1 <= t < ta[0] + 1.25 else 0.0
    boost_b = 1.0 if tb[0] - 0.1 <= t < tb[0] + 1.35 else 0.0
    bob = 6 * math.sin(t * 2.4)
    if a_in > 0:
        draw_card(v, lerp(-300, 268, min(1, a_in)), 640 + bob, -5, 0.97 * min(1.0, max(a_in, 0.2)), "A", "NEW|OUTFIT", "NEXT UPGRADE?", (150, 84, 214), card_pic_outfit, t, boost_a)
    if b_in > 0:
        draw_card(v, lerp(1380, 812, min(1, b_in)), 640 - bob, 5, 0.97 * min(1.0, max(b_in, 0.2)), "B", "FITNESS|GLOW-UP", "NEXT UPGRADE?", (250, 140, 40), card_pic_fit, t, boost_b)
    if t > 33.9:
        nocam(v, lambda: v.text_screen("VS", 540, 640, 104, GOLD, stroke_w=12, scale=pop(t, 33.9)))
    look = "smirk_l" if boost_a else "smirk_r" if boost_b else "tired"
    marlo(v, "before", blinky(t, look, "tired_blink", 3.0, 0.8) if look == "tired" else look, 540, 1560, 1.05, 4 * math.sin(t * 3))
    if t > 35.0:
        sticker(v, "COMMENT!", 330, 1180, GOLD, fg=(30, 30, 40), size=54, rot_deg=-3, scale=pop(t, 35.0), stroke=0)
    if t > 38.6:
        sticker(v, "FOLLOW · DAY 1 ›", 700, 1180, (255, 80, 150), size=54, rot_deg=3, scale=pop(t, 38.6))


def shot_loop(v, t):
    v.cam(1.04, 540, 960, 8, t)
    gradient_bg(v, (52, 28, 96), (232, 150, 96))
    v.glow(540, 700, 900, (255, 214, 130), 0.9)
    marlo(v, "after", "wink", 540, 790, 1.5, 0)
    for i in range(6):
        sparkle(v, 540 + 340 * math.cos(i * 1.1), 760 + 250 * math.sin(i * 1.1), 22)


def render(t):
    v = View()
    if t < 2.0: shot_open(v, t)
    elif t < 4.6: shot_tub(v, t)
    elif t < 7.6: shot_socks(v, t)
    elif t < 10.4: shot_phone(v, t)
    elif t < 12.9: shot_chat(v, t)
    elif t < 15.3: shot_flash(v, t, 0)
    elif t < 17.7: shot_flash(v, t, 1)
    elif t < 20.1: shot_flash(v, t, 2)
    elif t < 22.0: shot_worry(v, t)
    elif t < 24.4: shot_hud(v, t)
    elif t < 27.5: shot_glow(v, t)
    elif t < 30.5: shot_fan(v, t)
    elif t < 33.2: shot_drawer(v, t)
    elif t < 41.6: shot_poll(v, t)
    else: shot_loop(v, t)
    return v


def caption_y(t):
    return 1330 if t >= 33.2 else 1290
