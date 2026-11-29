"""Full-body puppet for Marlo: torso, two-segment arms, legs. Parts are matted sprites rotated at joints per frame."""
import math, os
import numpy as np
from PIL import Image
from .character import Pen, PAL, OUT
from . import sprites

KB = 1.2   # render scale for body parts (px per local unit)

# local boxes (x0, y0, x1, y1). arm/leg parts: origin (0,0) = joint pivot. torso: origin = head center.
BOX = {"torso": (-270, 90, 270, 700), "uarm": (-110, -90, 110, 330), "larm": (-110, -90, 110, 360),
       "legL": (-170, -90, 170, 660), "legR": (-170, -90, 170, 660)}
SH = {"L": (-248, 268), "R": (248, 268)}      # shoulders (viewer-left / viewer-right), head-centered units
HIP = {"L": (-92, 612), "R": (92, 612)}
UA, LA, LEG = 215, 215, 560                    # segment lengths


def _col(state):
    return PAL[state]


def draw_torso(p, state):
    pal = _col(state)
    if state in ("after", "oldsuit"):
        body = [(-232, 250), (-150, 208), (150, 208), (232, 250), (222, 430), (208, 640), (-208, 640), (-222, 430)]
        p.poly(body, pal["cloth"], OUT, 8, smooth=True)
        p.poly([(-70, 208), (70, 208), (0, 400)], pal["under"], OUT, 6)                       # shirt
        p.poly([(-70, 208), (-150, 222), (-60, 500), (0, 400)], pal["cloth_d"], OUT, 6)       # lapels
        p.poly([(70, 208), (150, 222), (60, 500), (0, 400)], pal["cloth_d"], OUT, 6)
        p.poly([(-4, 260), (30, 330), (4, 440), (-26, 330)], (200, 70, 90) if state == "after" else (90, 90, 160), OUT, 5)              # tie
        p.ell((-10, 560), 9, 9, (240, 190, 60), OUT, 3)
        p.poly([(120, 470), (170, 458), (176, 494), (140, 506)], (240, 190, 60), OUT, 4)        # pocket square
        p.line([(-200, 600), (200, 600)], pal["cloth_d"], 8, smooth=False)
    else:
        body = [(-228, 250), (-150, 208), (150, 208), (228, 250), (222, 430), (214, 640), (-214, 640), (-222, 430)]
        p.poly(body, pal["cloth"], OUT, 8, smooth=True)
        p.poly([(-70, 208), (70, 208), (60, 640), (-60, 640)], pal["under"], OUT, 6)           # undershirt
        for sx in (-1, 1):
            p.poly([(sx * 70, 208), (sx * 128, 222), (sx * 96, 330), (sx * 60, 300)], pal["cloth_d"], OUT, 5)
            p.line([(sx * 62, 300), (sx * 58, 640)], pal["cloth_d"], 10, smooth=False)
        for y in (350, 460, 570):
            p.ell((-34, y), 11, 11, (110, 72, 34), OUT, 4)
        for c, rx, ry in [((-150, 520), 24, 16), ((140, 580), 30, 20), ((-110, 360), 12, 9)]:
            p.ell(c, rx, ry, (128, 86, 44), None, 0)
        p.poly([(-120, 600), (-100, 590), (-90, 604), (-108, 616)], (226, 196, 130), None, 0)
    # neck
    p.poly([(-58, 120), (-62, 222), (0, 252), (62, 222), (58, 120)], pal["skin"], OUT, 6, smooth=True)
    p.poly([(-58, 140), (-62, 224), (-16, 246), (-24, 160)], pal["shade"] + (190,), None, 0, smooth=True)


def _limb(p, top_w, bot_w, y0, y1, fill, ow=7, ends=True):
    """Tapered limb: filled shape with round ends, outlined along the sides only (so joints read as continuous)."""
    p.poly([(-top_w, y0), (top_w, y0), (bot_w, y1), (-bot_w, y1)], fill, None, 0)
    p.ell((0, y0), top_w, top_w * 0.85, fill, None, 0)
    p.ell((0, y1), bot_w, bot_w * 0.85, fill, None, 0)
    p.line([(-top_w, y0 + 18), (-(top_w + bot_w) / 2 - 2, (y0 + y1) / 2), (-bot_w, y1)], OUT, ow)
    p.line([(top_w, y0 + 18), ((top_w + bot_w) / 2 + 2, (y0 + y1) / 2), (bot_w, y1)], OUT, ow)


def draw_uarm(p, state):
    pal = _col(state)
    _limb(p, 50, 40, 0, UA, pal["cloth"])
    p.line([(-14, 150), (4, 168)], pal["cloth_d"], 6, smooth=False)         # elbow crease
    p.line([(10, 158), (26, 150)], pal["cloth_d"], 5, smooth=False)
    if state == "before":
        p.ell((14, 96), 18, 12, (128, 86, 44), None, 0)


def draw_larm(p, state):
    pal = _col(state)
    skin, shade = pal["skin"], pal["shade"]
    _limb(p, 40, 33, 0, 176, pal["cloth"])
    cuff = pal["cloth_d"] if state == "before" else pal["under"]
    p.poly([(-36, 160), (36, 160), (37, 196), (-37, 196)], cuff, OUT, 6)           # cuff
    for dx in (-27, -9, 9, 27):                                                     # fingers
        p.ell((dx, 292), 13, 24, skin, OUT, 5)
    p.ell((0, 252), 47, 48, skin, OUT, 6)                                           # palm
    p.ell((-44, 262), 17, 30, skin, OUT, 5)                                         # thumb
    p.line([(-26, 248), (-8, 256), (12, 250)], shade, 5)                            # palm crease
    if state == "after":
        p.ell((0, 186), 6, 6, (240, 190, 60), OUT, 3)


def draw_leg(p, state, side):
    pal = _col(state)
    if state in ("after", "oldsuit"):
        pant = (28, 36, 64) if state == "after" else (96, 98, 116)
        p.poly([(-82, -30), (82, -30), (70, 440), (-70, 440)], pant, OUT, 7)
        p.line([(-10, 0), (-6, 430)], (18, 24, 44), 7, smooth=False)
        p.poly([(-76, 430), (76, 430), (80, 470), (-80, 470)], (18, 24, 44), OUT, 6)
        p.poly([(-86, 466), (96, 466), (110, 556), (-96, 556)], (116, 70, 44), OUT, 7, smooth=True)
        p.line([(-60, 480), (50, 478)], (190, 130, 96), 8)
    else:
        pant = (120, 132, 150)
        p.poly([(-92, -30), (92, -30), (84, 392), (-84, 392)], pant, OUT, 7)
        for y in (120, 220):
            p.line([(-80, y), (-30, y + 20), (30, y + 16)], (96, 108, 126), 6)
        p.poly([(-84, 380), (84, 380), (90, 420), (-90, 420)], (96, 108, 126), OUT, 6)        # rolled cuff
        if side == "L":
            p.poly([(-62, 416), (62, 416), (62, 504), (-62, 504)], (255, 150, 50), OUT, 6)
            for y in (440, 470):
                p.line([(-60, y), (60, y)], (255, 235, 200), 14, smooth=False)
        else:
            p.poly([(-62, 416), (62, 416), (62, 504), (-62, 504)], (80, 190, 130), OUT, 6)
            for y in (440, 474):
                for x in (-36, 0, 36):
                    p.ell((x, y), 8, 8, (255, 255, 255), None, 0)
        p.poly([(-96, 500), (96, 500), (104, 560), (-104, 560)], (150, 98, 62), OUT, 7, smooth=True)   # sandal
        for x in (-50, 0, 50):
            p.line([(x, 500), (x * 0.9, 532)], (210, 160, 100), 9, smooth=False)


def _draw(kind, state, p):
    if kind == "torso":
        draw_torso(p, state)
    elif kind == "uarm":
        draw_uarm(p, state)
    elif kind == "larm":
        draw_larm(p, state)
    elif kind == "legL":
        draw_leg(p, state, "L")
    elif kind == "legR":
        draw_leg(p, state, "R")


def _render(kind, state, bg):
    b = BOX[kind]
    w, h = int((b[2] - b[0]) * KB), int((b[3] - b[1]) * KB)
    img = Image.new("RGB", (w, h), (bg, bg, bg))
    _draw(kind, state, Pen(img, -b[0] * KB, -b[1] * KB, KB, 1))
    return np.asarray(img).astype(np.float32)


def build(kind, state, cache_dir):
    path = os.path.join(cache_dir, f"part_{state}_{kind}.png")
    if os.path.exists(path):
        return path
    blk, wht = _render(kind, state, 0), _render(kind, state, 255)
    a = np.clip(1 - (wht - blk).mean(2) / 255, 0, 1)
    col = np.where(a[..., None] > 0.01, blk / np.maximum(a[..., None], 1e-3), 0)
    Image.fromarray(np.dstack([np.clip(col, 0, 255), a * 255]).astype(np.uint8), "RGBA").save(path)
    return path


def all_jobs(cache_dir):
    os.makedirs(cache_dir, exist_ok=True)
    return [(k, s, cache_dir) for s in ("before", "after", "oldsuit") for k in BOX]

def _job(j):
    return build(*j)


_pad = {}

def padded(kind, state, cache_dir):
    """Sprite padded so its pivot sits at the center (for rotation)."""
    key = (kind, state)
    if key not in _pad:
        spr = Image.open(os.path.join(cache_dir, f"part_{state}_{kind}.png")).convert("RGBA")
        b = BOX[kind]
        px, py = -b[0] * KB, -b[1] * KB
        R = int(math.ceil(max(math.hypot(px - cx, py - cy) for cx in (0, spr.width) for cy in (0, spr.height)))) + 2
        im = Image.new("RGBA", (2 * R, 2 * R), (0, 0, 0, 0))
        im.paste(spr, (int(R - px), int(R - py)))
        _pad[key] = (im, R)
    return _pad[key]


def blit(v, kind, state, cache_dir, wx, wy, angle, k, S=2, mirror=False):
    """Draw part with its pivot at world (wx,wy); angle in degrees (+ = tip swings toward +x); k = world px per local unit."""
    im, R = padded(kind, state, cache_dir)
    X, Y = v.P(wx, wy)
    s = k * v.zoom * S / KB
    n = max(2, int(2 * R * s))
    t = im.resize((n, n), Image.BILINEAR)
    if mirror:
        t = t.transpose(Image.FLIP_LEFT_RIGHT)
    if abs(angle) > 0.05:
        t = t.rotate(angle, resample=Image.BILINEAR)
    v.img.paste(t, (int(X - n / 2), int(Y - n / 2)), t)


POSE0 = dict(bob=0.0, headdx=0.0, lsh=7.0, lel=-10.0, rsh=-7.0, rel=10.0, lhip=0.0, rhip=0.0, llift=0.0, rlift=0.0, squash=1.0)

def hand_pos(x, y, k, side, sh, el, bob=0.0):
    """World position of a hand (for props). Mirrors puppet() geometry."""
    sx, sy = SH[side]
    ax, ay = x + sx * k, y + bob + sy * k
    a = math.radians(sh); a2 = math.radians(sh + el)
    ex, ey = ax + math.sin(a) * UA * k, ay + math.cos(a) * UA * k
    return ex + math.sin(a2) * 262 * k, ey + math.cos(a2) * 262 * k


def puppet(v, state, expr, x, y, k, cache_dir, head_state=None, **pose):
    """Full body. (x,y) = head center in world coords; k = world px per local unit (~0.6 for full body)."""
    p = dict(POSE0); p.update(pose)
    bob = p["bob"]
    hx, hy = x, y + bob
    lift = {"L": p["llift"], "R": p["rlift"]}
    # legs (behind torso)
    for side, ang in (("L", p["lhip"]), ("R", p["rhip"])):
        ox, oy = HIP[side]
        blit(v, "leg" + side, state, cache_dir, hx + ox * k, hy + (oy - lift[side]) * k, ang, k)
    # torso
    X, Y = v.P(hx, hy)
    kk = k * v.zoom
    tor = Image.open(os.path.join(cache_dir, f"part_{state}_torso.png")).convert("RGBA")
    s_ = kk * 2 / KB
    tw, th = max(1, int(tor.width * s_)), max(1, int(tor.height * s_))
    tor = tor.resize((tw, th), Image.BILINEAR)
    b = BOX["torso"]
    v.img.paste(tor, (int(X - (-b[0] * KB) * s_), int(Y - (-b[1] * KB) * s_)), tor)
    # arms
    for side, sh, el, mir in (("R", p["rsh"], p["rel"], False), ("L", p["lsh"], p["lel"], True)):   # arms in front of torso
        sx, sy = SH[side]
        ax, ay = hx + sx * k, hy + sy * k
        a = math.radians(sh)
        ex, ey = ax + math.sin(a) * UA * k, ay + math.cos(a) * UA * k
        blit(v, "uarm", state, cache_dir, ax, ay, sh, k)
        blit(v, "larm", state, cache_dir, ex, ey, sh + el, k)
    # head
    sprites.place(v, sprites.load("head", head_state or ("before" if state == "oldsuit" else state), expr, cache_dir), "head", X + p["headdx"] * kk * 2, Y, kk, 2)
