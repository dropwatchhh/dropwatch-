"""Marlo Quince — original human character rig (before / after). Pillow, supersampled.

Local coordinates: head center (0,0), head ~300 wide x 380 tall, y grows downward.
state: 'before' | 'after'.  expr: dict(brow=(l,r) dy, tilt=(l,r), eye=0..1, look=(dx,dy), mouth=name, sweat=bool, blush=float)
"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageChops, ImageFilter

OUT = (38, 24, 30)

PAL = {
    "oldsuit": dict(skin=(222, 172, 130), shade=(190, 138, 104), blush=(228, 128, 112), hair=(98, 70, 54), hair_hi=(132, 98, 76),
                    iris=(92, 58, 36), cloth=(150, 152, 168), cloth_d=(108, 110, 128), under=(236, 236, 242), nose=(214, 130, 108)),
    "before": dict(skin=(222, 172, 130), shade=(190, 138, 104), blush=(228, 128, 112), hair=(98, 70, 54), hair_hi=(132, 98, 76),
                   iris=(92, 58, 36), cloth=(214, 162, 54), cloth_d=(172, 122, 34), under=(150, 162, 150), nose=(214, 130, 108)),
    "after": dict(skin=(238, 188, 144), shade=(208, 152, 114), blush=(246, 150, 130), hair=(60, 38, 32), hair_hi=(168, 112, 84),
                  iris=(108, 66, 34), cloth=(20, 124, 92), cloth_d=(12, 84, 62), under=(250, 240, 215), nose=(232, 150, 124)),
}


def catmull(pts, closed=True, n=10):
    P = list(pts)
    if closed:
        P = [P[-1]] + P + [P[0], P[1]]
    else:
        P = [P[0]] + P + [P[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = (np.array(P[j], float) for j in (i - 1, i, i + 1, i + 2))
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(tuple(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t ** 2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)))
    if not closed:
        out.append(tuple(P[-2]))
    return out


class Pen:
    def __init__(self, img, cx, cy, k, S=1):
        self.img, self.cx, self.cy, self.k, self.S = img, cx, cy, k, S
        self.d = ImageDraw.Draw(img, "RGBA")

    def T(self, p):
        return (self.cx + p[0] * self.k, self.cy + p[1] * self.k)

    def w(self, v):
        return max(1, int(round(v * self.k)))

    def poly(self, pts, fill=None, outline=OUT, ow=6, smooth=False, closed=True):
        if smooth:
            pts = catmull(pts, closed)
        P = [self.T(p) for p in pts]
        if fill is not None:
            self.d.polygon(P, fill=fill)
        if outline and ow:
            self.d.line(P + ([P[0]] if closed else []), fill=outline, width=self.w(ow), joint="curve")

    def line(self, pts, color=OUT, w=6, smooth=True):
        if smooth and len(pts) > 2:
            pts = catmull(pts, False)
        P = [self.T(p) for p in pts]
        self.d.line(P, fill=color, width=self.w(w), joint="curve")
        r = self.w(w) / 2
        for X, Y in (P[0], P[-1]):
            self.d.ellipse([X - r, Y - r, X + r, Y + r], fill=color)

    def ell(self, c, rx, ry, fill=None, outline=OUT, ow=5):
        X, Y = self.T(c)
        self.d.ellipse([X - rx * self.k, Y - ry * self.k, X + rx * self.k, Y + ry * self.k], fill=fill,
                       outline=outline if ow else None, width=self.w(ow) if ow else 0)

    def clipped(self, mask_pts, fn):
        """Run fn(pen2) on a transparent layer, composite through a polygon mask."""
        layer = Image.new("RGBA", self.img.size, (0, 0, 0, 0))
        mask = Image.new("L", self.img.size, 0)
        ImageDraw.Draw(mask).polygon([self.T(p) for p in mask_pts], fill=255)
        fn(Pen(layer, self.cx, self.cy, self.k, self.S))
        a = ImageChops.multiply(layer.getchannel("A"), mask)
        self.img.paste(layer.convert("RGB"), (0, 0), a)
        self.d = ImageDraw.Draw(self.img, "RGBA")


HEAD = [(-148, -10), (-146, 60), (-118, 128), (-60, 178), (0, 192), (60, 178), (118, 128), (146, 60), (148, -10),
        (138, -95), (98, -158), (0, -184), (-98, -158), (-138, -95)]
HEAD_AFTER = [(-148, -10), (-144, 50), (-112, 122), (-52, 176), (0, 198), (52, 176), (112, 122), (144, 50), (148, -10),
              (138, -95), (98, -158), (0, -184), (-98, -158), (-138, -95)]


def mouth_shape(p, kind, st, pal):
    y = 104 if st == "before" else 116
    if kind in ("smile", "grin", "laugh"):
        w = {"smile": 44, "grin": 52, "laugh": 54}[kind]
        up = [(-w, y - 6), (-w * 0.5, y + 14), (0, y + 20), (w * 0.5, y + 14), (w, y - 6)]
        if kind == "smile":
            p.line(up, OUT, 7)
            p.line([(-w - 4, y - 10), (-w, y - 6)], OUT, 6)
            return
        drop = (34 if st == "before" else 24) if kind == "grin" else 52
        low = [(w, y - 6), (w * 0.55, y + 14 + drop * 0.7), (0, y + 20 + drop), (-w * 0.55, y + 14 + drop * 0.7), (-w, y - 6)]
        top = [(-w, y - 6), (-w * 0.5, y + 6), (0, y + 8), (w * 0.5, y + 6), (w, y - 6)]
        mouth = catmull(top + low[1:-1], True)
        p.poly(mouth, (92, 28, 40), OUT, 6)
        def inner(q):
            q.poly([(-w, y - 6), (-w * 0.5, y + 6), (0, y + 8), (w * 0.5, y + 6), (w, y - 6), (w * 0.8, y + 22), (-w * 0.8, y + 22)],
                   (255, 255, 255), OUT, 3)
            q.ell((0, y + 14 + drop), w * 0.5, drop * 0.45, (236, 110, 120), None, 0)
        p.clipped(mouth, inner)
        p.poly(mouth, None, OUT, 6)
    elif kind == "o":
        p.ell((0, y + 14), 22, 30, (92, 28, 40), OUT, 6)
        p.ell((0, y + 30), 12, 10, (236, 110, 120), None, 0)
    elif kind == "sad":
        p.line([(-38, y + 20), (-14, y + 4), (14, y + 4), (38, y + 20)], OUT, 7)
    elif kind == "smirk":
        p.line([(-38, y + 4), (-10, y + 12), (22, y + 8), (44, y - 8)], OUT, 7)
    elif kind == "flat":
        p.line([(-34, y + 10), (34, y + 8)], OUT, 7)


def draw_head(img, cx, cy, k, state, expr=None, S=1):
    e = dict(brow=(0, 0), tilt=(0, 0), eye=1.0, look=(0, 0), mouth="smile", sweat=False, blush=0.0, wink=False)
    e.update(expr or {})
    pal = PAL[state]
    p = Pen(img, cx, cy, k, S)
    after = state == "after"
    head = HEAD_AFTER if after else HEAD
    skin, shade = pal["skin"], pal["shade"]

    # ears
    for sx in (-1, 1):
        p.ell((sx * 150, 12), 24, 40, skin, OUT, 6)
        p.ell((sx * 152, 14), 11, 22, shade, None, 0)
    # face
    p.poly(head, skin, OUT, 7, smooth=True)
    face_pts = catmull(head, True)
    # cel shading: shadow on the left/bottom, rim light on the right for 'after'
    def shading(q):
        q.ell((-120, 40), 150, 230, shade + (150,), None, 0)
    p.clipped(face_pts, lambda q: (q.poly([(-160, 40), (-80, 60), (-40, 170), (-60, 215), (-170, 215)], shade + (110,), None, 0, smooth=True)))
    if after:
        p.clipped(face_pts, lambda q: q.poly([(120, -120), (170, -60), (160, 80), (124, 140), (140, 20)], (255, 214, 130, 150), None, 0, smooth=True))
    # cheek blush + cheekbone light
    bl = max(e["blush"], 0.0) + (0.25 if after else 0.35)
    for sx in (-1, 1):
        p.clipped(face_pts, lambda q, sx=sx: q.ell((sx * 88, 62), 36, 20, pal["blush"] + (int(110 * min(bl, 1)),), None, 0))
    # tired bags / freckles (before) ; clean highlight (after)
    if not after:
        for sx in (-1, 1):
            p.line([(sx * 100, 22), (sx * 62, 34), (sx * 28, 24)], shade, 7)
            p.line([(sx * 98, 32), (sx * 64, 44), (sx * 32, 36)], (178, 120, 96), 4)
        rng = np.random.default_rng(5)
        for _ in range(26):
            x, y = rng.uniform(-110, 110), rng.uniform(30, 90)
            if abs(x) < 24 and y < 70:
                continue
            p.ell((x, y), 3.2, 3.2, (176, 120, 88), None, 0)
        p.ell((0, 68), 9, 7, (255, 255, 255, 60), None, 0)  # oily shine on the nose
    else:
        for sx in (-1, 1):
            p.clipped(face_pts, lambda q, sx=sx: q.ell((sx * 92, 44), 22, 9, (255, 236, 200, 120), None, 0))

    # nose
    p.poly([(-12, 20), (-22, 60), (-30, 76), (-14, 86), (14, 86), (30, 76), (22, 60), (12, 20)], None, None, 0)
    p.ell((0, 70), 30, 22, pal["nose"], OUT, 6)
    p.ell((-12, 78), 6, 4, (110, 60, 56), None, 0)
    p.ell((12, 78), 6, 4, (110, 60, 56), None, 0)
    p.ell((-9, 62), 8, 5, (255, 255, 255, 140), None, 0)

    # beard (before: patchy stubble + crumb | after: shaped beard)
    if after:
        beard = [(-134, 20), (-126, 92), (-100, 140), (-56, 176), (0, 190), (56, 176), (100, 140), (126, 92), (134, 20),
                 (112, 60), (78, 92), (46, 90), (22, 100), (0, 94), (-22, 100), (-46, 90), (-78, 92), (-112, 60)]
        p.poly(beard, pal["hair"], OUT, 6, smooth=True)
        for i, x in enumerate(range(-96, 100, 24)):
            p.line([(x, 120 + abs(x) * 0.25), (x + 10, 150 + abs(x) * 0.1)], pal["hair_hi"] + (170,), 4)
        p.poly([(-58, 90), (-26, 80), (0, 86), (26, 80), (58, 90), (36, 100), (0, 96), (-36, 100)], pal["hair"], OUT, 5, smooth=True)
        p.poly([(-56, 104), (-26, 98), (0, 102), (26, 98), (56, 104), (52, 148), (0, 162), (-52, 148)], pal["skin"], None, 0, smooth=True)
        p.poly([(-56, 104), (-34, 100), (-38, 140), (-50, 138)], pal["shade"] + (120,), None, 0)
    else:
        rng = np.random.default_rng(11)
        for _ in range(120):
            a = rng.uniform(0.15, math.pi - 0.15)
            r = rng.uniform(0.7, 1.0)
            x, y = math.cos(a) * 118 * r, 70 + math.sin(a) * 108 * r
            if rng.random() < 0.35 or (abs(x) < 52 and y < 118):
                continue
            L = rng.uniform(6, 13)
            p.line([(x, y), (x + rng.uniform(-3, 3), y + L)], (84, 58, 46), 3.6, smooth=False)
        p.poly([(34, 136), (46, 128), (58, 138), (50, 150), (38, 148)], (222, 190, 120), OUT, 3)  # crumb

    # mouth
    mouth_shape(p, e["mouth"], state, pal)
    if after and e["mouth"] in ("smile",):
        p.line([(-54, 96), (-60, 88)], OUT, 5)

    # eyes
    for sx in (-1, 1):
        ex, ey = sx * 60, -14
        op = e["eye"] if not (e["wink"] and sx == 1) else 0.0
        h = (32 if not after else 27) * (0.35 + 0.65 * op)
        eye = [(ex - 38, ey), (ex - 20, ey - h), (ex + 20, ey - h), (ex + 38, ey), (ex + 20, ey + 26 * (0.55 + 0.45 * op)), (ex - 20, ey + 26 * (0.55 + 0.45 * op))]
        eye_pts = catmull(eye, True)
        p.poly(eye_pts, (255, 255, 255), OUT, 6, smooth=True)
        if op > 0.05:
            lx, ly = e["look"]
            ir = 20 if not after else 21
            def iris(q, ex=ex, ey=ey, lx=lx, ly=ly, ir=ir):
                q.ell((ex + lx, ey + ly), ir, ir, pal["iris"], OUT, 4)
                q.ell((ex + lx, ey + ly), ir * 0.42, ir * 0.42, (20, 12, 14), None, 0)
                if after:
                    q.ell((ex + lx, ey + ly + 9), ir * 0.7, ir * 0.35, (214, 150, 70, 150), None, 0)
                q.ell((ex + lx - 7, ey + ly - 8), 6, 6, (255, 255, 255), None, 0)
                q.ell((ex + lx + 8, ey + ly + 7), 3, 3, (255, 255, 255, 220), None, 0)
                if not after:  # heavy tired lid
                    q.poly([(ex - 44, ey - 40), (ex + 44, ey - 40), (ex + 44, ey - 4), (ex, ey - 12), (ex - 44, ey - 4)], pal["skin"], None, 0)
            p.clipped(eye_pts, iris)
            p.poly(eye_pts, None, OUT, 6, smooth=True)
            if not after:
                p.line([(ex - 40, ey - 2), (ex, ey - 12 + 4 * (1 - op)), (ex + 40, ey - 2)], OUT, 7)
            else:
                p.line([(ex - 40, ey - 4), (ex - 24, ey - h - 6), (ex + 24, ey - h - 6), (ex + 44, ey - 6)], OUT, 8)
                p.line([(ex + 40, ey - 12), (ex + 54, ey - 20)], OUT, 6)  # lash flick
        else:
            p.line([(ex - 36, ey), (ex, ey + 10), (ex + 36, ey)], OUT, 8)

    # eyebrows
    for i, sx in enumerate((-1, 1)):
        by = -66 + e["brow"][i]
        tl = e["tilt"][i]
        if after:
            br = [(sx * 26, by + 6 + tl * 0.3), (sx * 62, by - 8), (sx * 98, by + 6)]
            p.line(br, pal["hair"], 12)
            p.line([(sx * 40, by - 2), (sx * 72, by - 10)], pal["hair_hi"] + (200,), 3)
        else:
            br = [(sx * 28, by + 6), (sx * 62, by - 6 - (6 if i else 0)), (sx * 100, by + 6 + tl)]
            p.line(br, pal["hair"], 17)
            p.line([(sx * 30, by - 4), (sx * 70, by - 10 - (6 if i else 0))], pal["hair_hi"], 4)

    # glasses
    gl_col = (70, 44, 34) if not after else (236, 186, 70)
    rot = math.radians(5 if not after else 0)
    for sx in (-1, 1):
        cxg, cyg = sx * 60, -12
        gx, gy = cxg, cyg
        if not after:
            gy += 5 * sx * -1 * 0 + (4 if sx > 0 else -2)
        r = 50
        pts = [(gx + r * math.cos(a), gy + r * 0.92 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40)]
        p.clipped(pts, lambda q, gx=gx, gy=gy: (q.poly([(gx - 50, gy - 18), (gx - 30, gy - 46), (gx - 18, gy - 46), (gx - 42, gy - 4)],
                                                       (255, 255, 255, 120 if after else 50), None, 0)))
        p.poly(pts, None, gl_col, 8 if not after else 5)
        if after:
            p.line([(gx + 30, gy - 36), (gx + 38, gy - 24)], (255, 255, 255, 210), 5, smooth=False)
    p.line([(-12, -24), (0, -30), (12, -24)], gl_col, 7 if not after else 5)
    for sx in (-1, 1):
        p.line([(sx * 108, -22), (sx * 140, -18), (sx * 152, -4)], gl_col, 7 if not after else 5)
    if not after:  # tape on the bridge + smudges
        p.poly([(-20, -34), (20, -32), (22, -16), (-18, -14)], (240, 232, 205), (190, 180, 150), 2)
        p.line([(-12, -28), (12, -26)], (205, 196, 168), 2, smooth=False)
        p.line([(-80, 6), (-58, -2)], (255, 255, 255, 120), 4, smooth=False)
        p.line([(48, 8), (76, 0)], (255, 255, 255, 110), 4, smooth=False)

    # hair
    if after:
        quiff = [(-150, -70), (-158, -132), (-130, -192), (-70, -236), (10, -262), (90, -272), (160, -252), (202, -208), (198, -160),
                 (166, -128), (136, -150), (100, -142), (60, -118), (10, -134), (-40, -118), (-90, -132), (-130, -110)]
        p.poly(quiff, pal["hair"], OUT, 7, smooth=True)
        for pts, w, a in [([(-104, -124), (-70, -190), (-10, -240), (60, -262)], 6, 200), ([(-44, -120), (0, -186), (70, -240), (130, -258)], 6, 190),
                          ([(40, -122), (90, -186), (150, -226), (190, -216)], 6, 180), ([(-130, -112), (-110, -168), (-60, -214)], 5, 170)]:
            p.line(pts, pal["hair_hi"] + (a,), w)
        p.line([(-30, -250), (30, -266), (96, -262)], (255, 236, 214, 235), 10)  # glossy streak
        for sx in (-1, 1):  # faded sides
            p.poly([(sx * 150, -100), (sx * 164, -44), (sx * 154, 8), (sx * 142, -50)], (44, 28, 26, 230), None, 0, smooth=True)
    else:
        mass = []
        for i in range(30):
            a = math.pi + (math.pi) * i / 29 + 0.0
            rr = 176 + (22 if i % 2 else -4) + (18 if i % 5 == 0 else 0)
            mass.append((math.cos(a) * rr * 1.0, -80 + math.sin(a) * (rr * 0.92)))
        mass = [(-166, -20)] + mass + [(166, -20)]
        fringe = [(150, -56), (122, -96), (96, -66), (62, -104), (24, -70), (-12, -108), (-50, -72), (-86, -100), (-120, -66), (-150, -88)]
        p.poly(mass + fringe, pal["hair"], OUT, 7)
        p.poly([(-42, -226), (-64, -318), (-8, -262), (4, -330), (30, -240)], pal["hair"], OUT, 7)  # standing tuft
        for pts in ([(-110, -180), (-60, -216), (-10, -214)], [(30, -226), (80, -214), (120, -178)], [(-130, -120), (-98, -150)]):
            p.line(pts, pal["hair_hi"], 6)

    # sweat drop
    if e["sweat"]:
        p.poly([(150, -130), (136, -96), (150, -80), (164, -96)], (150, 210, 255), OUT, 5, smooth=True)
        p.ell((152, -96), 4, 6, (255, 255, 255, 200), None, 0)
    return p


def draw_bust(img, cx, cy, k, state, expr=None, S=1, head=True):
    """Neck + torso + head. (cx,cy) is the head center."""
    pal = PAL[state]
    p = Pen(img, cx, cy, k, S)
    after = state == "after"
    skin = pal["skin"]
    # torso
    torso = [(-340, 700), (-334, 430), (-300, 300), (-210, 236), (-100, 206), (100, 206), (210, 236), (300, 300), (334, 430), (340, 700)]
    p.poly(torso, pal["cloth"], OUT, 8, smooth=True)
    # neck
    p.poly([(-62, 120), (-66, 230), (0, 270), (66, 230), (62, 120)], pal["skin"], OUT, 7, smooth=True)
    p.poly([(-64, 150), (-66, 232), (-20, 262), (-30, 170)], pal["shade"] + (190,), None, 0, smooth=True)
    if after:
        # shirt, lapels, pocket square
        p.poly([(-92, 214), (0, 372), (92, 214), (62, 196), (0, 230), (-62, 196)], pal["under"], OUT, 6)
        p.poly([(-140, 220), (-96, 214), (0, 380), (-30, 560), (-206, 420), (-250, 260)], pal["cloth_d"], OUT, 7, smooth=False)
        p.poly([(140, 220), (96, 214), (0, 380), (30, 560), (206, 420), (250, 260)], pal["cloth_d"], OUT, 7, smooth=False)
        p.poly([(-96, 214), (-140, 220), (-190, 330), (-100, 330), (-40, 300)], pal["cloth"] + (255,), OUT, 5)
        p.poly([(96, 214), (140, 220), (190, 330), (100, 330), (40, 300)], pal["cloth"] + (255,), OUT, 5)
        p.line([(-250, 300), (-318, 470)], (40, 170, 128), 6)
        p.poly([(150, 400), (190, 384), (200, 420), (176, 440), (150, 436)], (240, 190, 60), OUT, 4)  # pocket square
        p.line([(168, 430), (176, 402)], (255, 232, 150), 3)
        for pt in [(-20, 470), (-20, 560)]:
            p.ell(pt, 8, 8, (240, 190, 60), OUT, 3)
        p.line([(-330, 300), (-250, 250)], (255, 214, 130, 150), 8, smooth=False)  # rim light
    else:
        # undershirt + cardigan
        p.poly([(-70, 214), (0, 280), (70, 214), (60, 400), (-60, 400)], pal["under"], OUT, 6)
        p.poly([(-210, 236), (-70, 214), (-60, 700), (-340, 700), (-334, 430), (-300, 300)], pal["cloth"], OUT, 7)
        p.poly([(210, 236), (70, 214), (60, 700), (340, 700), (334, 430), (300, 300)], pal["cloth"], OUT, 7)
        p.poly([(-72, 214), (-130, 226), (-96, 330), (-60, 300)], pal["cloth_d"], OUT, 5)   # collar folds
        p.poly([(72, 214), (130, 226), (96, 330), (60, 300)], pal["cloth_d"], OUT, 5)
        p.line([(-64, 214), (-56, 700)], pal["cloth_d"], 10, smooth=False)
        p.line([(64, 214), (56, 700)], pal["cloth_d"], 10, smooth=False)
        for y in (330, 450, 570):
            p.ell((-34, y), 11, 11, (110, 72, 34), OUT, 4)
        for pts in ([(-250, 320), (-210, 400), (-250, 500)], [(250, 340), (214, 430)], [(-150, 520), (-130, 640)]):
            p.line(pts, pal["cloth_d"], 7)
        for c, rx, ry in [((-200, 480), 24, 16), ((160, 560), 30, 20), ((-120, 360), 12, 9)]:
            p.ell(c, rx, ry, (128, 86, 44), None, 0)  # stains
        p.poly([(-150, 600), (-132, 590), (-122, 604), (-140, 616)], (226, 196, 130), None, 0)  # crumb
        p.line([(-300, 280), (-250, 250)], (120, 140, 120, 120), 6, smooth=False)
    if head:
        draw_head(img, cx, cy, k, state, expr, S)
