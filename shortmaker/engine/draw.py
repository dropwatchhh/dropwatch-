"""Generic 2D drawing engine: easing, virtual camera, supersampled primitives, captions.

World space is 1080x1920 units. The camera maps world -> canvas pixels (canvas is S x larger
than the output, then downsampled for anti-aliasing).
"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1920
S = 2  # supersample factor
FONT = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
XS = 0.84  # horizontal squash to imitate a condensed bold face


# ---------------------------------------------------------------- easing / keyframes
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))

def lerp(a, b, k):
    return a + (b - a) * k

def ease_out(k):
    return 1 - (1 - clamp(k)) ** 3

def ease_in(k):
    return clamp(k) ** 3

def ease_io(k):
    k = clamp(k)
    return 3 * k * k - 2 * k ** 3

def ease_back(k):  # slight overshoot
    k = clamp(k)
    c1 = 1.70158
    c3 = c1 + 1
    return 1 + c3 * (k - 1) ** 3 + c1 * (k - 1) ** 2

def kf(t, keys, ease=ease_io):
    """keys: [(time, value), ...] sorted; value may be a number or a tuple."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            k = ease((t - t0) / (t1 - t0)) if t1 > t0 else 1
            if isinstance(v0, (tuple, list)):
                return tuple(lerp(a, b, k) for a, b in zip(v0, v1))
            return lerp(v0, v1, k)
    return keys[-1][1]

def rot(pts, cx, cy, ang):
    c, s = math.cos(ang), math.sin(ang)
    return [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c) for x, y in pts]

def ellipse_pts(cx, cy, rx, ry, n=40, a0=0.0, a1=2 * math.pi):
    return [(cx + rx * math.cos(a0 + (a1 - a0) * i / n), cy + ry * math.sin(a0 + (a1 - a0) * i / n))
            for i in range(n + 1)]

def mix(c1, c2, k):
    return tuple(int(lerp(a, b, k)) for a, b in zip(c1, c2))


# ---------------------------------------------------------------- view
_glow_cache = {}

def _glow_sprite():
    if "base" not in _glow_cache:
        n = 256
        yy, xx = np.mgrid[0:n, 0:n]
        d = np.hypot(xx - n / 2, yy - n / 2) / (n / 2)
        a = np.clip(1 - d, 0, 1) ** 2
        _glow_cache["base"] = a.astype(np.float32)
    return _glow_cache["base"]


class View:
    def __init__(self, bg=(14, 22, 48)):
        self.img = Image.new("RGB", (W * S, H * S), bg)
        self.d = ImageDraw.Draw(self.img)
        self.zoom, self.cx, self.cy, self.sx, self.sy = 1.0, W / 2, H / 2, 0.0, 0.0

    def cam(self, zoom=1.0, cx=W / 2, cy=H / 2, shake=0.0, t=0.0):
        self.zoom, self.cx, self.cy = zoom, cx, cy
        self.sx = shake * math.sin(t * 91.0) * 1.0
        self.sy = shake * math.cos(t * 77.0) * 1.0

    def P(self, x, y):
        return ((x - self.cx) * self.zoom + W / 2 + self.sx) * S, ((y - self.cy) * self.zoom + H / 2 + self.sy) * S

    def L(self, v):
        return v * self.zoom * S

    # primitives (world coordinates)
    def poly(self, pts, fill):
        self.d.polygon([self.P(x, y) for x, y in pts], fill=fill)

    def ell(self, x, y, rx, ry, fill=None, outline=None, width=0):
        (X, Y), rx, ry = self.P(x, y), self.L(rx), self.L(ry)
        self.d.ellipse([X - rx, Y - ry, X + rx, Y + ry], fill=fill, outline=outline, width=int(self.L(width)))

    def circ(self, x, y, r, fill=None, outline=None, width=0):
        self.ell(x, y, r, r, fill, outline, width)

    def rect(self, x0, y0, x1, y1, fill, r=0):
        a, b = self.P(x0, y0), self.P(x1, y1)
        if r:
            self.d.rounded_rectangle([a, b], radius=self.L(r), fill=fill)
        else:
            self.d.rectangle([a, b], fill=fill)

    def line(self, pts, width, fill):
        p = [self.P(x, y) for x, y in pts]
        self.d.line(p, fill=fill, width=max(1, int(self.L(width))), joint="curve")
        r = self.L(width) / 2
        for X, Y in (p[0], p[-1]):
            self.d.ellipse([X - r, Y - r, X + r, Y + r], fill=fill)

    def glow(self, x, y, r, color, alpha=0.8):
        size = max(4, int(self.L(r) * 2))
        if size > 3000:
            size = 3000
        a = Image.fromarray((_glow_sprite() * 255 * alpha).astype(np.uint8)).resize((size, size), Image.BILINEAR)
        X, Y = self.P(x, y)
        self.img.paste(Image.new("RGB", (size, size), color), (int(X - size / 2), int(Y - size / 2)), a)

    def text_screen(self, s, x, y, size, fill, stroke=(10, 12, 24), stroke_w=10, scale=1.0, anchor="mm"):
        """Text in screen space (output pixels), centered at x,y, optional pop scale."""
        if scale <= 0.03:
            return
        font = ImageFont.truetype(FONT, int(size * S))
        layer = Image.new("RGBA", (int(W * S), int(size * S * 1.8)), (0, 0, 0, 0))
        ImageDraw.Draw(layer).text((layer.width / 2, layer.height / 2), s, font=font, fill=fill + (255,),
                                   stroke_width=int(stroke_w * S), stroke_fill=stroke + (255,), anchor="mm")
        layer = layer.resize((int(layer.width * XS), layer.height), Image.LANCZOS)
        if scale != 1.0:
            layer = layer.resize((max(1, int(layer.width * scale)), max(1, int(layer.height * scale))), Image.LANCZOS)
        self.img.paste(layer, (int(x * S - layer.width / 2), int(y * S - layer.height / 2)), layer)

    def out(self):
        return self.img.resize((W, H), Image.LANCZOS)


# ---------------------------------------------------------------- caption layout
def text_width(s, size):
    return ImageFont.truetype(FONT, int(size * S)).getlength(s) * XS / S

def draw_caption_words(v, words, active, x=W / 2, y=1250, size=104, hi=(255, 200, 60), pop=1.0,
                       max_w=W - 150):
    """Draw a chunk of words centered; word `active` is highlighted and popped."""
    widths = [text_width(w, size) for w in words]
    gap = size * 0.28
    total = sum(widths) + gap * (len(words) - 1)
    lines = [words]
    if total > max_w and len(words) > 1:  # wrap into two lines
        mid = len(words) // 2
        lines = [words[:mid], words[mid:]]
    idx = 0
    ny = len(lines)
    for li, ln in enumerate(lines):
        ws = [text_width(w, size) for w in ln]
        tot = sum(ws) + gap * (len(ln) - 1)
        cx = x - tot / 2
        ly = y + (li - (ny - 1) / 2) * size * 1.15
        for w, wd in zip(ln, ws):
            on = idx == active
            v.text_screen(w, cx + wd / 2, ly, size, hi if on else (255, 255, 255),
                          scale=pop if on else 1.0, stroke_w=11)
            cx += wd + gap
            idx += 1


# ---------------------------------------------------------------- post fx
def film_grain(img, seed, amount=7):
    arr = np.asarray(img).astype(np.int16)
    rng = np.random.default_rng(seed)
    g = rng.integers(-amount, amount + 1, size=arr.shape[:2], dtype=np.int16)[..., None]
    return Image.fromarray(np.clip(arr + g, 0, 255).astype(np.uint8))

def vignette(img, strength=0.28):
    if not hasattr(vignette, "m"):
        yy, xx = np.mgrid[0:H, 0:W]
        d = np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2)) / 1.414
        vignette.m = (1 - strength * d ** 2)[..., None].astype(np.float32)
    return Image.fromarray(np.clip(np.asarray(img).astype(np.float32) * vignette.m, 0, 255).astype(np.uint8))

def whip(img, p, direction):
    """Horizontal whip-pan smear. p in 0..1, direction -1 (leaving) or +1 (arriving)."""
    if p <= 0.01:
        return img
    arr = np.asarray(img).astype(np.float32)
    off = int(direction * p * 260)
    arr = np.roll(arr, off, axis=1)
    acc = np.zeros_like(arr)
    n = 7
    for i in range(n):
        acc += np.roll(arr, int((i - n / 2) * p * 18), axis=1)
    return Image.fromarray((acc / n).astype(np.uint8))

def flash(img, a):
    if a <= 0.01:
        return img
    return Image.blend(img, Image.new("RGB", img.size, (255, 255, 255)), clamp(a))
