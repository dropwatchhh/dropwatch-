"""Story 001 — "The Moth and the Broken Lamp" (cold-open: 'The Sneeze').

Everything here (characters, script, drawings, sound cues) is original.
A story module exposes: TITLE, DURATION, HOOK, NARRATION, SFX, FLASHES, WHIPS, render(t) -> PIL image.
"""
import math, sys, os
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from engine.draw import *  # noqa

TITLE = "The Moth and the Broken Lamp"
DURATION = 30.0

# ---- palette (5 core colors + neutrals) -------------------------------------------
NAVY, STORM, GOLD, TEAL, CREAM = (14, 22, 48), (70, 84, 110), (255, 200, 60), (40, 190, 180), (250, 240, 215)
COAT, COAT_D = (240, 176, 32), (196, 134, 18)
SKIN, SKIN_D = (118, 168, 84), (86, 130, 62)
WAVE1, WAVE2, WAVE3 = (22, 40, 82), (30, 58, 108), (44, 80, 134)

# ---- script ------------------------------------------------------------------------
HOOK = dict(lines=["HE SNEEZED", "OUT THE LIGHT"], start=0.0, end=2.85)

# voice: 'piper' = narrator, 'espeak' = Pim (squeaky synthetic voice)
NARRATION = [
    dict(id="pim", voice="espeak", text="Well, that's bad.", start=3.15, gain=1.0, pitch=95, speed=135),
    dict(id="n1", voice="piper", text="The lamp was gone. A ship was lost in the storm.", start=5.9, gain=1.0, ls=0.92),
    dict(id="n2", voice="piper", text="Pim wanted to help. But he hid his torn wing.", start=9.35, gain=1.0, ls=0.92),
    dict(id="n3", voice="piper", text="Tuck found one tiny bulb. Its beam was thin as a thread.", start=13.3, gain=1.0, ls=0.92),
    dict(id="n4", voice="piper", text="So Pim did the one thing he feared.", start=18.5, gain=1.0, ls=0.95),
    dict(id="n5a", voice="piper", text="The ship found the harbor.", start=24.4, gain=1.0, ls=0.92),
    dict(id="n5b", voice="piper", text="Sometimes, your crack is where the light gets out.", start=26.35, gain=1.0, ls=0.9),
]

SFX = [
    (0.00, "sneeze", 1.0), (0.12, "whistle", 0.6), (1.30, "bonk", 1.0), (1.40, "squawk", 0.35),
    (2.35, "bloop", 1.0), (3.00, "whoosh", 0.5), (3.15, "pop", 0.5), (5.00, "whoosh", 0.5), (5.12, "squawk", 0.9),
    (7.40, "whoosh", 0.45), (7.85, "thunder", 0.6), (8.25, "horn", 0.45), (9.00, "whoosh", 0.5),
    (10.75, "dust", 0.8), (11.32, "tiny_sneeze", 1.0), (13.00, "whoosh", 0.5), (15.00, "zing", 0.6),
    (16.15, "pop", 0.5), (18.00, "whoosh", 0.5), (19.35, "thunder", 0.5), (20.55, "swell", 0.9),
    (21.35, "whoosh", 0.8), (21.90, "chime", 1.0), (24.50, "whoosh", 0.5), (27.50, "whoosh", 0.4),
    (28.30, "inhale", 0.9),
]
FLASHES = [(8.0, 0.35), (19.4, 0.4), (21.9, 0.85)]   # (time, strength) white flashes
WHIPS = [(21.5, 0.22)]                                # (cut time, half-width) whip-pan smear
BLACK_FROM = 29.86                                    # cut to black so the loop lands on the sneeze

CUTS = [0, 3.0, 5.0, 7.4, 9.0, 13.0, 18.0, 21.5, 24.5, 27.5, 30.0]


# =============================================================== shared scenery
_sky = {}

def sky(v, top=(22, 30, 62), bot=(76, 90, 118), warm=0.0):
    key = (top, bot, round(warm, 2))
    if key not in _sky:
        a = np.linspace(0, 1, H * S)[:, None, None]
        t = np.array(mix(top, (255, 170, 110), warm * 0.5))[None, None, :]
        b = np.array(mix(bot, (255, 214, 140), warm))[None, None, :]
        arr = (t * (1 - a) + b * a) * np.ones((1, W * S, 1))
        _sky.clear()
        _sky[key] = Image.fromarray(arr.astype(np.uint8))
    v.img.paste(_sky[key])

def clouds(v, t, dark=1.0):
    for i in range(7):
        x = (i * 330 + t * (20 + 6 * i)) % (W + 700) - 350
        y = 120 + (i * 173) % 520
        c = mix((60, 70, 98), (34, 40, 66), dark)
        for dx, dy, r in [(0, 0, 130), (120, 20, 100), (-120, 30, 95), (60, -50, 90)]:
            v.ell(x + dx, y + dy, r * 1.5, r * 0.62, c)

def wave_poly(v, t, y0, amp, freq, phase, color, speed=1.0, x0=-300, x1=W + 300):
    pts = [(x, y0 + amp * math.sin(x * freq + t * speed + phase) + amp * 0.4 * math.sin(x * freq * 2.3 + t * speed * 1.7))
           for x in range(x0, x1 + 1, 30)]
    pts += [(x1, 2600), (x0, 2600)]
    v.poly(pts, color)

def sea_back(v, t, y=1290, calm=0.0):
    k = 1 - 0.6 * calm
    wave_poly(v, t, y - 30, 16 * k, 0.012, 0.0, WAVE1, 1.6)
    wave_poly(v, t, y + 4, 20 * k, 0.010, 1.7, WAVE2, 2.0)

def sea_front(v, t, y=1330, calm=0.0):
    k = 1 - 0.6 * calm
    wave_poly(v, t, y + 40, 24 * k, 0.009, 3.1, WAVE3, 2.4)

def rain(v, t, amount=1.0):
    n = int(70 * amount)
    for i in range(n):
        y = (i * 173.3 + t * 1500) % (H + 240) - 120
        x = (i * 97.7) % W - y * 0.12
        v.d.line([(x * S, y * S), ((x - 14) * S, (y + 70) * S)], fill=(150, 170, 205), width=int(3 * S))

def lighthouse(v, x=170, base=1330, top=650, lamp_on=False, glow=0.0):
    # rock
    v.poly([(x - 230, base + 40), (x - 140, base - 40), (x + 140, base - 40), (x + 260, base + 40)], (46, 54, 78))
    # tower with stripes
    n = 6
    for i in range(n):
        y0 = lerp(base - 40, top, i / n)
        y1 = lerp(base - 40, top, (i + 1) / n)
        w0 = lerp(105, 62, i / n)
        w1 = lerp(105, 62, (i + 1) / n)
        v.poly([(x - w0, y0), (x + w0, y0), (x + w1, y1), (x - w1, y1)], CREAM if i % 2 == 0 else (190, 60, 70))
    # gallery
    v.rect(x - 110, top - 14, x + 280, top + 18, (30, 38, 70), r=8)
    v.rect(x - 110, top - 60, x + 280, top - 46, (30, 38, 70), r=6)
    for px in range(int(x - 100), int(x + 280), 52):
        v.rect(px, top - 56, px + 10, top - 14, (30, 38, 70))
    # lantern room
    glass = GOLD if lamp_on else (34, 40, 66)
    v.rect(x - 52, top - 150, x + 52, top - 14, glass, r=8)
    v.rect(x - 56, top - 100, x + 56, top - 92, (30, 38, 70))
    v.poly([(x - 66, top - 150), (x + 66, top - 150), (x, top - 230)], (30, 38, 70))
    v.circ(x, top - 238, 10, GOLD)
    if lamp_on and glow > 0:
        v.glow(x, top - 82, 260 * glow, GOLD, 0.8)


# =============================================================== characters
def tuck(v, x, y, s=1.0, sneeze=0.0, look=0.0, droop=0.0, twitch=0.0):
    """Grumpy tortoise keeper in a yellow raincoat shell. Faces right. (x,y) = feet center."""
    X = lambda dx: x + dx * s
    Y = lambda dy: y + dy * s
    # legs
    v.rect(X(-95), Y(-45), X(-35), Y(0), SKIN_D, r=18 * s)
    v.rect(X(35), Y(-45), X(95), Y(0), SKIN_D, r=18 * s)
    # shell (raincoat)
    v.poly([(X(p[0]), Y(p[1])) for p in ellipse_pts(0, -45, 135, 128, 36, math.pi, 2 * math.pi)], COAT)
    v.rect(X(-135), Y(-52), X(135), Y(-30), COAT_D, r=8 * s)
    for dx in (-60, 0, 60):
        v.line([(X(dx), Y(-170)), (X(dx * 0.9), Y(-55))], 6 * s, COAT_D)
    v.line([(X(-120), Y(-110)), (X(120), Y(-110))], 6 * s, COAT_D)
    for dx in (-18, 18):
        v.circ(X(dx), Y(-95 + 0), 6 * s, COAT_D)  # buttons
    # neck + head
    puff = 1 + 0.16 * sneeze
    hy = -110 + 10 * droop + (-6 * twitch)
    v.ell(X(95), Y(-80), 60 * s, 42 * s, SKIN)
    hx = 150
    v.circ(X(hx), Y(hy), 64 * s * puff, SKIN)
    if sneeze > 0.3:  # puffed cheeks
        v.circ(X(hx - 10), Y(hy + 38), 26 * s * sneeze, SKIN)
    # nose
    nx, ny = hx + 56 * puff, hy + 16
    v.ell(X(nx), Y(ny), 38 * s * (1 + 0.5 * sneeze + 0.25 * twitch), 29 * s * (1 + 0.5 * sneeze + 0.25 * twitch), SKIN_D)
    v.ell(X(nx + 14), Y(ny - 2), 8 * s * (1 + sneeze), 9 * s * (1 + sneeze), (30, 40, 30))
    # eye
    ex, ey = hx + 16, hy - 24
    if sneeze > 0.45:
        v.line([(X(ex - 20), Y(ey - 12)), (X(ex + 14), Y(ey)), (X(ex - 20), Y(ey + 12))], 8 * s, (24, 30, 24))
    else:
        v.circ(X(ex), Y(ey), 21 * s, (255, 255, 255))
        v.circ(X(ex + 6 + look * 6), Y(ey + 2), 10 * s, (20, 24, 30))
        v.circ(X(ex + 9 + look * 6), Y(ey - 2), 3 * s, (255, 255, 255))
    # grumpy brow
    v.line([(X(ex - 26), Y(ey - 26 + 4 * droop)), (X(ex + 24), Y(ey - 14 - 6 * sneeze))], 9 * s, SKIN_D)
    # mouth
    if sneeze > 0.35:
        v.ell(X(hx + 24), Y(hy + 50), 24 * s, 17 * s * sneeze + 4 * s, (60, 20, 30))
    else:
        v.line([(X(hx + 6), Y(hy + 48 + 4 * droop)), (X(hx + 40), Y(hy + 46))], 6 * s, (40, 50, 30))
    # wrinkles
    v.line([(X(hx - 44), Y(hy - 6)), (X(hx - 30), Y(hy - 2))], 4 * s, SKIN_D)
    return (X(nx + 14), Y(ny - 2))  # nostril position


def bulb(v, x, y, r=90, lit=True, spin=0.0, alpha_glow=0.8):
    if lit:
        v.glow(x, y, r * 2.2, GOLD, alpha_glow)
    pts = [(x + r * math.cos(a), y + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40)]
    v.poly(rot(pts, x, y, spin), (255, 214, 90) if lit else (200, 200, 205))
    v.circ(x, y, r * 0.78, (255, 240, 170) if lit else (230, 230, 235))
    v.circ(x - r * 0.3, y - r * 0.3, r * 0.2, (255, 255, 255))
    nk = [(x - r * 0.4, y + r * 0.85), (x + r * 0.4, y + r * 0.85), (x + r * 0.34, y + r * 1.45), (x - r * 0.34, y + r * 1.45)]
    v.poly(rot(nk, x, y, spin), (150, 156, 170))
    for i in range(3):
        v.line(rot([(x - r * 0.36, y + r * (1.0 + i * 0.14)), (x + r * 0.36, y + r * (1.0 + i * 0.14))], x, y, spin), r * 0.05, (100, 106, 122))


def torn_wing_pts(cx, cy, rx, ry, ang, notch=True, flip=1):
    pts = []
    for i in range(61):
        th = 2 * math.pi * i / 60
        k = 1.0
        if notch and 0.6 < th < 1.7:
            m = abs((th - 1.15) / 0.55)
            k = 0.42 + 0.58 * m
        pts.append((cx + flip * rx * k * math.cos(th), cy + ry * k * math.sin(th)))
    return rot(pts, cx, cy, ang * flip)


def pim(v, x, y, s=1.0, flap=0.0, hide=0.0, pupil=(0, 0), pupil_r=1.0, blink=0.0, mouth=0.0, glow_notch=0.0, lean=0.0):
    """Tiny teal moth with one torn wing (right side as viewed)."""
    X = lambda dx, dy=0: x + dx * s
    Y = lambda dy: y + dy * s
    fl = 0.62 + 0.38 * math.cos(flap)
    # left wing (intact)
    lw = ellipse_pts(0, 0, 76 * fl, 52, 36)
    lw = rot([(x - 66 * s + px * s, y - 10 * s + py * s) for px, py in lw], x - 66 * s, y - 10 * s, -0.3 + lean)
    v.poly(lw, TEAL)
    v.ell(x - 80 * s, y - 14 * s, 38 * s * fl, 24 * s, (120, 230, 220))
    # right wing (torn); hide folds it behind the body
    rw_scale = fl * (1 - 0.65 * hide)
    wcx = x + (66 - 36 * hide) * s
    pts = torn_wing_pts(0, 0, 76 * rw_scale, 52, 0.3 - lean, True, 1)
    pts = [(wcx + px * s, y - 10 * s + py * s) for px, py in pts]
    v.poly(pts, mix(TEAL, (20, 120, 130), hide))
    v.ell(wcx + 14 * s, y - 14 * s, 36 * s * rw_scale, 22 * s, (120, 230, 220))
    if glow_notch > 0:
        v.glow(wcx + 30 * s, y + 26 * s, 90 * s, GOLD, 0.9 * glow_notch)
    # body
    v.ell(x, y + 6 * s, 31 * s, 54 * s, (30, 160, 150))
    v.ell(x, y + 20 * s, 20 * s, 34 * s, CREAM)
    # head
    hy = y - 60 * s
    v.circ(x, hy, 36 * s, (60, 200, 190))
    for sg in (-1, 1):  # antennae
        v.line([(x + sg * 12 * s, hy - 30 * s), (x + sg * 34 * s, hy - 70 * s), (x + sg * 52 * s, hy - 74 * s)], 5 * s, (30, 150, 140))
        v.circ(x + sg * 52 * s, hy - 74 * s, 6 * s, GOLD)
    # eyes
    for sg in (-1, 1):
        ex = x + sg * 19 * s
        v.circ(ex, hy - 2 * s, 21 * s, (255, 255, 255))
        if blink > 0.5:
            v.line([(ex - 17 * s, hy - 2 * s), (ex + 17 * s, hy - 2 * s)], 5 * s, (20, 30, 40))
        else:
            v.circ(ex + pupil[0] * s, hy - 2 * s + pupil[1] * s, 10 * s * pupil_r, (14, 20, 30))
            v.circ(ex + (pupil[0] + 3) * s, hy - 5 * s + pupil[1] * s, 3 * s, (255, 255, 255))
    # mouth
    if mouth > 0.1:
        v.ell(x, hy + 22 * s, 8 * s, (3 + 7 * mouth) * s, (30, 40, 60))
    else:
        v.line([(x - 6 * s, hy + 22 * s), (x + 6 * s, hy + 22 * s)], 3 * s, (30, 40, 60))


def gull(v, x, y, s=1.0, flap=0.0, ang=0.0, dent=0.0, stars_t=None, face=-1):
    """Seagull. face=-1 faces left."""
    f = face
    body = [(x + px * s, y + py * s) for px, py in ellipse_pts(0, 0, 72, 40, 30)]
    v.poly(rot(body, x, y, ang), (250, 250, 252))
    tail = [(x - f * 60 * s, y - 6 * s), (x - f * 120 * s, y - 20 * s), (x - f * 116 * s, y + 18 * s)]
    v.poly(rot(tail, x, y, ang), (210, 216, 228))
    for sgn, col in ((1, (225, 230, 240)), (-1, (250, 250, 252))):
        wy = -70 * math.sin(flap) * sgn if sgn == 1 else 40 * math.sin(flap)
        w = [(x - 20 * s, y - 10 * s), (x + 30 * s, y - 10 * s), (x - 10 * s + f * -20 * s, y - 80 * s - wy * s)]
        v.poly(rot(w, x, y, ang), col)
    hx, hy = x + f * 66 * s, y - 14 * s
    hp = rot([(hx, hy)], x, y, ang)[0]
    v.circ(hp[0], hp[1], 31 * s, (250, 250, 252))
    bk = rot([(hx + f * 28 * s, hy - 4 * s), (hx + f * 74 * s, hy + 6 * s), (hx + f * 28 * s, hy + 16 * s)], x, y, ang)
    v.poly(bk, (255, 150, 40))
    ep = rot([(hx + f * 8 * s, hy - 8 * s)], x, y, ang)[0]
    v.circ(ep[0], ep[1], 6 * s, (20, 20, 30))
    v.circ(ep[0], ep[1] - 2 * s, 2 * s, (255, 255, 255))
    if dent > 0:  # bulb-shaped dent on the head + bruise
        dp = rot([(hx - f * 2 * s, hy - 24 * s)], x, y, ang)[0]
        v.circ(dp[0], dp[1], 22 * s * dent, (205, 210, 225), outline=(140, 150, 175), width=3 * s)
        v.circ(dp[0] + 3 * s, dp[1] + 2 * s, 12 * s * dent, (150, 160, 190))
    if stars_t is not None:
        for i in range(3):
            a = stars_t * 6 + i * 2.09
            sx, sy = hp[0] + math.cos(a) * 55 * s, hp[1] - 52 * s + math.sin(a) * 14 * s
            star(v, sx, sy, 11 * s, GOLD)


def star(v, x, y, r, color):
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.42
        a = -math.pi / 2 + i * math.pi / 5
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    v.poly(pts, color)


def ship(v, x, y, s=1.0, ang=0.0, face=1):
    f = face
    hull = [(x - 90 * s * f, y - 10 * s), (x + 90 * s * f, y - 10 * s), (x + 62 * s * f, y + 34 * s), (x - 62 * s * f, y + 34 * s)]
    v.poly(rot(hull, x, y, ang), (110, 70, 62))
    cab = [(x - 30 * s, y - 52 * s), (x + 30 * s, y - 52 * s), (x + 30 * s, y - 10 * s), (x - 30 * s, y - 10 * s)]
    v.poly(rot(cab, x, y, ang), CREAM)
    mast = rot([(x, y - 52 * s), (x, y - 150 * s)], x, y, ang)
    v.line(mast, 5 * s, (60, 50, 50))
    sail = [(x + f * 6 * s, y - 146 * s), (x + f * 70 * s, y - 60 * s), (x + f * 6 * s, y - 60 * s)]
    v.poly(rot(sail, x, y, ang), (245, 245, 250))
    lamp = rot([(x - 18 * s, y - 34 * s)], x, y, ang)[0]
    v.circ(lamp[0], lamp[1], 7 * s, GOLD)


def burst(v, x, y, r, color, spikes=12, rot_a=0.0):
    pts = []
    for i in range(spikes * 2):
        rr = r if i % 2 == 0 else r * 0.5
        a = rot_a + i * math.pi / spikes
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    v.poly(pts, color)


def speed_lines(v, cx, cy, t, n=14, inner=200, outer=900, color=(255, 255, 255)):
    for i in range(n):
        a = i * 2 * math.pi / n + 0.3
        k = (t * 3 + i * 0.137) % 1.0
        r0 = inner + (outer - inner) * k * 0.55
        r1 = r0 + 160 + 120 * (i % 3)
        v.line([(cx + r0 * math.cos(a), cy + r0 * math.sin(a)), (cx + r1 * math.cos(a), cy + r1 * math.sin(a))], 10, color)


def bonk_text(v, x, y, t, scale=1.0):
    v.text_screen("BONK!", x, y, 110, (255, 255, 255), stroke=(200, 40, 60), stroke_w=14, scale=scale)


# =============================================================== bulb flight path (shot 1)
NOSTRIL = (330 + 164 * 1.0 + 0, 650 - 110 * 1.0 + 14 - 2)  # computed from tuck(330,650,1.0)

def bulb_path(t):
    """World position of the lamp bulb from sneeze to sea."""
    p0, p1, p2 = (560, 540), (790, 420), (830, 1285)
    if t < 1.3:
        k = ease_out(t / 1.3)
        c = (700, 280)  # control point -> arc
        x = (1 - k) ** 2 * p0[0] + 2 * (1 - k) * k * c[0] + k ** 2 * p1[0]
        y = (1 - k) ** 2 * p0[1] + 2 * (1 - k) * k * c[1] + k ** 2 * p1[1]
        return x, y, 0.0
    if t < 2.4:
        k = (t - 1.3) / 1.1
        x = lerp(p1[0], p2[0], ease_io(k) * 0.9 + 0.1 * k)
        y = lerp(p1[1], p2[1], ease_in(k) * 0.8 + 0.2 * k ** 1.2)
        return x, y, k * 5
    k = clamp((t - 2.4) / 0.9)
    return p2[0] + 20 * k, p2[1] + 200 * ease_out(k), 5 + k * 3


# =============================================================== shots
def shot1(v, t):
    # opening sneeze (0-3)
    cz = kf(t, [(0, 2.35), (0.4, 2.25), (1.25, 1.0), (1.3, 1.08), (2.9, 1.25)], ease_io)
    cx = kf(t, [(0, 470), (0.4, 480), (1.3, 640), (2.9, 700)], ease_io)
    cy = kf(t, [(0, 560), (1.3, 560), (2.9, 1050)], ease_io)
    shk = 22 * math.exp(-t * 7) + (16 * math.exp(-(t - 1.3) * 9) if t > 1.3 else 0) + (6 * math.exp(-(t - 2.4) * 8) if t > 2.4 else 0)
    v.cam(cz, cx, cy, shk, t)
    sky(v); clouds(v, t)
    lighthouse(v, 170, 1330, 650, lamp_on=False)
    sea_back(v, t)
    bx, by, bs = bulb_path(t)
    sneeze_amt = 1.0 if t < 0.35 else max(0.0, 1 - (t - 0.35) / 0.9)
    tuck(v, 330, 650, 1.0, sneeze=sneeze_amt, look=0, droop=0.0)
    # gull flies toward the lighthouse, gets bonked at 1.3
    if t < 1.3:
        gx = lerp(1000, 790, ease_io(t / 1.3)); gy = 420 + 12 * math.sin(t * 8)
        gull(v, gx, gy, 1.0, flap=t * 14, ang=0.0)
    else:
        k = t - 1.3
        gx = 790 + 260 * ease_out(k / 1.4); gy = 420 + (-60 * k + 260 * k * k)
        gull(v, gx, gy, 1.0, flap=t * 25, ang=ease_out(k / 1.2) * 7.5, dent=1.0 if k > 0.3 else 0.0, stars_t=t if k > 0.5 else None)
    # the bulb is drawn before the front waves so it sinks behind them
    if t < 2.4 or by < 1480:
        bulb(v, bx, by, r=90, lit=True, spin=bs * 1.0, alpha_glow=0.9 if t < 2.4 else 0.5)
    sea_front(v, t)
    if 2.35 < t < 3.0:  # splash
        k = (t - 2.35) / 0.65
        for i in range(9):
            a = -math.pi / 2 + (i - 4) * 0.28
            r = 160 * ease_out(k)
            v.circ(830 + r * math.sin(a + math.pi / 2) * 0.9 * (1 if i else 1), 1300 - abs(r * math.cos(a)) * 1.2 + 120 * k * k,
                   18 * (1 - k) + 4, (200, 225, 255))
    if t < 0.7:
        v.cam(cz, cx, cy, shk, t)
        nx, ny = 330 + 164, 650 - 110 + 12
        burst(v, nx + 40, ny, 220 * ease_out(t / 0.25) * (1 - t / 1.4), (255, 255, 255), 12, t * 2)
        speed_lines(v, nx + 40, ny, t, 16, 160, 900, (255, 236, 160))
        bulb(v, bx, by, r=90, lit=True, spin=0.0)
    if 1.28 < t < 1.9:
        bonk_text(v, 540, 520, t, scale=ease_back((t - 1.28) / 0.15) * (1 - ease_in((t - 1.6) / 0.3)))


def shot2(v, t):
    # Pim stares (3-5)
    k = t - 3.0
    cz = lerp(1.0, 1.18, k / 2.0)
    v.cam(cz, 540, 960, 0, t)
    sky(v, (18, 24, 52), (60, 72, 100)); clouds(v, t)
    sea_back(v, t, y=1380)
    sea_front(v, t, y=1420)
    v.rect(0, 1190, W, 1260, (30, 38, 70))  # gallery rail
    for px in range(10, W, 110):
        v.rect(px, 1260, px + 16, 1380, (30, 38, 70))
    speak = 1 if 3.15 < t < 4.4 else 0
    pim(v, 540, 980, 2.3, flap=t * 6, pupil=(0, 0), blink=1 if 3.85 < t < 3.95 else 0, mouth=speak * abs(math.sin(t * 22)))
    rain(v, t, 0.7)


def shot3(v, t):
    if t < 7.4:  # gull returns, dented
        k = t - 5.0
        gx = kf(t, [(5.0, 1500), (5.6, 640), (7.4, 600)], ease_out)
        gy = 900 + 24 * math.sin(t * 6)
        zoom = lerp(1.0, 1.1, k / 2.4)
        v.cam(zoom, 540, 960, 5 * math.exp(-k * 3), t)
        sky(v, (22, 30, 62), (90, 104, 130)); clouds(v, t)
        sea_back(v, t, y=1450); sea_front(v, t, y=1500)
        gull(v, gx, gy, 2.4, flap=t * 11, dent=1.0, stars_t=t, face=-1)
        rain(v, t, 0.8)
    else:  # ship lost at sea
        k = t - 7.4
        v.cam(1.0, kf(t, [(7.4, 700), (9.0, 420)], ease_io), 960, 3, t)
        sky(v, (14, 18, 40), (50, 60, 90)); clouds(v, t, 1.0)
        sea_back(v, t, y=1330)
        ship(v, 640, 1320 + 6 * math.sin(t * 3.0), 1.45, ang=0.10 * math.sin(t * 2.2), face=1)
        sea_front(v, t, y=1370)
        lighthouse(v, 120, 1330, 760, lamp_on=False)
        rain(v, t, 1.0)


def shot4(v, t):
    k = t - 9.0
    v.cam(lerp(1.15, 1.35, k / 4.0), 520, 800, 0, t)
    sky(v, (22, 30, 62), (82, 96, 124)); clouds(v, t)
    sea_back(v, t, y=1250)
    # Tuck on the gallery
    v.rect(-200, 650, 900, 690, (30, 38, 70), r=8)
    for px in range(-180, 900, 60):
        v.rect(px, 590, px + 10, 650, (30, 38, 70))
    v.rect(-200, 578, 900, 592, (30, 38, 70), r=6)
    sneezing = t > 11.3
    tw = 1.0 if 11.0 < t < 11.3 else 0.0
    twch = tw
    tuck(v, 300, 650, 1.0, sneeze=0.0 if not (11.3 < t < 11.6) else 0.7, droop=1.0 if t < 11.3 else 0.3, twitch=twch)
    # Pim approaches, gets blasted back, hides wing
    if t < 11.3:
        px = kf(t, [(9.0, 820), (10.8, 560)], ease_out); py = 470 + 14 * math.sin(t * 5)
        hide = 0.0
    else:
        kk = t - 11.3
        px = 560 + 360 * ease_out(kk / 0.5); py = 470 - 50 * ease_out(kk / 0.7) + 14 * math.sin(t * 5)
        hide = ease_out(kk / 0.4)
    pim(v, px, py, 1.1, flap=t * 18, hide=hide, pupil=(2 if t > 11.3 else -2, 0), blink=0, mouth=0.0, lean=0.0 if t < 11.3 else 0.3)
    if 10.5 < t < 11.3:  # dust sparkles from wings
        for i in range(14):
            a = i * 0.9 + t * 3
            r = 40 + 80 * ((t - 10.5) / 0.8) * (0.4 + (i % 4) * 0.2)
            star(v, px - 20 + r * math.cos(a), py + 20 + r * 0.5 * math.sin(a), 8, (240, 235, 200))
    if 11.3 < t < 11.8:
        kk = (t - 11.3) / 0.5
        for i in range(5):
            v.line([(420 + 60 * i + 280 * kk * 0, 520 + 20 * i), (460 + 300 * kk + 40 * i, 520 + 20 * i)], 8, (255, 255, 255))
    sea_front(v, t, y=1290)
    rain(v, t, 0.6)


def shot5(v, t):
    k = t - 13.0
    # push-in on lantern, pull back to reveal the short beam
    cz = kf(t, [(13.0, 2.2), (15.2, 2.0), (16.3, 2.0), (17.9, 0.95)], ease_io)
    cx = kf(t, [(13.0, 190), (16.3, 190), (17.9, 540)], ease_io)
    cy = kf(t, [(13.0, 520), (16.3, 540), (17.9, 900)], ease_io)
    v.cam(cz, cx, cy, 0, t)
    sky(v, (18, 24, 52), (66, 78, 108)); clouds(v, t)
    sea_back(v, t)
    lit = t > 15.0
    flick = 1.0 if t < 16.15 else (0.4 + 0.6 * abs(math.sin(t * 20)) if t < 16.6 else 1.0)
    lighthouse(v, 170, 1330, 650, lamp_on=lit, glow=0.0)
    # lantern interior: tiny bulb in socket
    bx, by = 170, 570
    if lit:
        beam_len = 620
        tipw = 28
        v.poly([(bx, by - 4), (bx + beam_len, by - 40 - tipw), (bx + beam_len, by - 40 + tipw)], mix((22, 40, 82), GOLD, 0.45 * flick))
        v.glow(bx, by, 150, GOLD, 0.7 * flick)
    bulb(v, bx, by, r=26 if lit else 26, lit=lit, alpha_glow=0.6)
    tuck(v, 330, 650, 1.0, sneeze=0, look=-1 if t < 15 else 0, droop=0.3 if t > 16.5 else 0.0)
    v.line([(300, 600), (230 if t > 13.7 else 270, 575)], 18, SKIN)  # flipper holds the bulb up
    # ship, far away, out of the beam's reach
    sx = 880
    ship(v, sx, 1300 + 5 * math.sin(t * 3), 0.7, ang=0.08 * math.sin(t * 2.2))
    sea_front(v, t)
    rain(v, t, 0.9)


def shot6(v, t):
    k = t - 18.0
    v.cam(lerp(1.0, 1.1, k / 3.5), 540, 960, 2.5 if t > 19.4 and t < 19.6 else 0, t)
    sky(v, (10, 14, 34), (36, 44, 74)); clouds(v, t, 1.0)
    unhide = ease_back(clamp((t - 19.2) / 1.6))
    pr = lerp(0.55, 1.35, clamp((t - 18.4) / 1.8))
    pim(v, 540, 1060, 3.0, flap=t * 3 if t > 20.6 else 0, hide=1 - unhide, pupil=(0, -2), pupil_r=pr,
        blink=1 if 18.9 < t < 19.0 else 0, mouth=0.0)
    rain(v, t, 0.8)
    # lens vignette
    # (kept simple; vignette is applied post)


def shot7(v, t):
    k = t - 21.5
    cz = kf(t, [(21.5, 1.65), (24.5, 0.95)], ease_out)
    v.cam(cz, 600, 960, 10 * math.exp(-k * 3), t)
    sky(v, (30, 36, 70), (110, 90, 100), warm=clamp(k / 3.0) * 0.4)
    # god rays through the tear in the wing
    ox, oy = 540 + 96 * 2.4 * 0.62, 1020
    grow = ease_out(k / 0.8)
    for i in range(11):
        a = -1.25 + i * 0.25 + 0.06 * math.sin(t * 2 + i) + (t - 21.5) * 0.06
        L = 2400 * grow
        w = 0.10
        pts = [(ox, oy), (ox + L * math.cos(a - w), oy + L * math.sin(a - w)), (ox + L * math.cos(a + w), oy + L * math.sin(a + w))]
        v.poly(pts, mix((40, 44, 84), GOLD, 0.55 if i % 2 else 0.35))
    v.glow(540, 980, 520 * (0.6 + 0.4 * grow), GOLD, 0.9)
    bulb(v, 540, 940, r=40, lit=True)
    pim(v, 540, 1070, 2.4, flap=t * 5, hide=0.0, pupil=(5, -3), pupil_r=1.2, glow_notch=1.0)
    for i in range(18):
        a = i * 0.7 + t * 2
        star(v, 540 + 420 * math.cos(a) * (0.4 + (i % 5) * 0.16), 1000 + 360 * math.sin(a * 1.3) * (0.4 + (i % 4) * 0.2),
             10 + (i % 3) * 4, (255, 240, 190))
    rain(v, t, 0.3)


def shot8(v, t):
    k = t - 24.5
    v.cam(1.0, kf(t, [(24.5, 420), (27.5, 620)], ease_io), 960, 0, t)
    calm = clamp(k / 2.0)
    sky(v, (30, 38, 74), (150, 120, 120), warm=0.35 + 0.35 * calm)
    clouds(v, t, 0.6)
    sea_back(v, t, y=1330, calm=calm)
    lighthouse(v, 170, 1330, 760, lamp_on=True, glow=1.0)
    # sweeping beam from the lamp
    a = -0.15 + 0.12 * math.sin(t * 1.2)
    lx, ly = 170, 760 - 82
    L = 2000
    v.poly([(lx, ly), (lx + L * math.cos(a - 0.12), ly + L * math.sin(a - 0.12)), (lx + L * math.cos(a + 0.12), ly + L * math.sin(a + 0.12))],
           mix((40, 56, 100), GOLD, 0.35))
    # harbor lights on the right
    for i in range(8):
        hx = 880 + (i % 4) * 56
        hy = 1250 - (i // 4) * 40
        v.rect(hx, hy, hx + 36, hy + 36, (60, 50, 70))
        v.rect(hx + 10, hy + 10, hx + 24, hy + 24, GOLD if (t * 2 + i) % 3 > 0.4 else (255, 240, 170))
    # ship turns and sails home
    face = -1 if t < 25.5 else 1
    turn = ease_io((t - 25.3) / 0.4)
    sx = kf(t, [(24.5, 620), (25.4, 560), (27.5, 900)], ease_io)
    ship(v, sx, 1310 + 5 * math.sin(t * 2.4), 1.2 * (1 if t > 25.5 else 1), ang=0.06 * math.sin(t * 2.0) * (1 - calm), face=face)
    sea_front(v, t, y=1370, calm=calm)
    rain(v, t, max(0.0, 0.5 - calm))


def shot9(v, t):
    k = t - 27.5
    zc = lerp(1.25, 1.0, ease_out(k / 1.6))
    v.cam(zc, 540, 960, 0, t)
    sky(v, (60, 60, 110), (255, 190, 120), warm=0.9)
    # sun
    v.glow(760, 1180, 560, (255, 226, 150), 0.9)
    v.circ(760, 1180, 150, (255, 236, 170))
    sea_back(v, t, y=1330, calm=1.0)
    sea_front(v, t, y=1400, calm=1.0)
    # Pim proudly spreads wings, light shines through the tear
    pim(v, 650, 880, 2.0, flap=0.0 + 0.2 * math.sin(t * 2), hide=0.0, pupil=(0, -1), pupil_r=1.1, glow_notch=1.0)
    # Tuck, left, anticipating the next sneeze
    ant = ease_in(clamp((t - 28.2) / 1.6))
    tuck(v, 150, 1620, 1.5, sneeze=0.65 * ant, look=1, droop=0.0, twitch=ant)
    if t > 29.3:  # flaring nostril cue
        nxy = (150 + 1.5 * 213, 1620 - 1.5 * 92)
        v.circ(nxy[0], nxy[1], 14 * (t - 29.3) * 6, (20, 26, 20))


# =============================================================== frame dispatcher
def render(t):
    v = View()
    if t < 3.0: shot1(v, t)
    elif t < 5.0: shot2(v, t)
    elif t < 9.0: shot3(v, t)
    elif t < 13.0: shot4(v, t)
    elif t < 18.0: shot5(v, t)
    elif t < 21.5: shot6(v, t)
    elif t < 24.5: shot7(v, t)
    elif t < 27.5: shot8(v, t)
    else: shot9(v, t)
    return v
