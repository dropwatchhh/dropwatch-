"""Natural arm animation for the Marlo puppet (opt-in; body.py and older stories are unchanged).

Why: the old shots set shoulder/elbow angles by hand and switch poses instantly at a cue, with constant sine swings.
Humans move differently: they ease in and out, overshoot a little, the forearm lags the upper arm, elbows bend outward,
the two arms are never perfectly in sync, and hands go to real targets (chin, face, hips, a card).

This module gives:
  - ik(): 2-bone inverse kinematics: put a hand on a world target, elbows bend outward/down like a person's.
  - Arms: a gesture timeline. Each gesture blends in (~0.25 s, ease-out with a small overshoot), holds with life, and blends
    back out to a breathing idle. Forearm follow-through is added from the upper arm's speed.
Use:  arms = Arms(); arms.add(1.0, 1.4, "wave"); pose = arms.pose(t, x, y, k); M(v, state, expr, x, y, k, **pose)
"""
import math
from . import body

UA = body.UA
FA = 262.0                     # shoulder-to-hand reach of the forearm segment (same as body.hand_pos)
KEYS = ("lsh", "lel", "rsh", "rel")


def _ease_io(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def _ease_back(u, s=1.4):
    u = min(1.0, max(0.0, u)) - 1
    return u * u * ((s + 1) * u + s) + 1


def ik(side, x, y, k, tx, ty, bob=0.0):
    """Angles (shoulder, elbow) in body.puppet's convention that put `side`'s hand at world (tx, ty)."""
    sx, sy = body.SH[side]
    ax, ay = x + sx * k, y + bob + sy * k
    L1, L2 = UA * k, FA * k
    dx, dy = tx - ax, ty - ay
    d = max(abs(L1 - L2) + 1e-3, min(L1 + L2 - 1e-3, math.hypot(dx, dy)))
    phi = math.atan2(dx, dy)                                   # 0 = straight down, + = toward +x
    alpha = math.acos(max(-1.0, min(1.0, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d))))
    out = -1 if side == "L" else 1                             # viewer-left arm bends its elbow to the left
    best = None
    for sgn in (1, -1):
        a = phi + sgn * alpha
        ex, ey = ax + math.sin(a) * L1, ay + math.cos(a) * L1
        score = (ex - ax) * out + 0.35 * (ey - ay)              # prefer elbow outward and a little down
        if best is None or score > best[0]:
            best = (score, a, ex, ey)
    _, a, ex, ey = best
    a2 = math.atan2(tx - ex, ty - ey)
    return math.degrees(a), math.degrees(a2 - a)


def idle(t, seed=0.0):
    """Breathing idle: arms relaxed with a slight bend, left and right out of phase, slow weight shift."""
    b = math.sin(t * 1.6 + seed)
    return dict(lsh=7 + 3.0 * math.sin(t * 1.3 + seed), lel=-14 - 4 * b, rsh=-7 - 3.0 * math.sin(t * 1.1 + 1.7 + seed),
                rel=14 + 4 * math.sin(t * 1.5 + 2.3 + seed), bob=2.5 * b)


# ---------------------------------------------------------------- gestures: f(u_seconds, dur, x, y, k, **kw) -> partial pose
def _hand(pose, side, x, y, k, tx, ty):
    sh, el = ik(side, x, y, k, tx, ty, pose.get("bob", 0.0))
    pose["lsh" if side == "L" else "rsh"] = sh
    pose["lel" if side == "L" else "rel"] = el


def g_wave(u, dur, x, y, k, side="R", **_):
    p = {}
    sg = 1 if side == "R" else -1
    w = math.sin(u * 11) * (0.6 + 0.4 * math.sin(u * 2.3))
    _hand(p, side, x, y, k, x + sg * (340 + 55 * w) * k, y - 40 * k)
    return p


def g_point(u, dur, x, y, k, side="R", tx=None, ty=None, **_):
    p = {}
    sg = 1 if side == "R" else -1
    tx = x + sg * 700 * k if tx is None else tx
    ty = y + 200 * k if ty is None else ty
    jab = 18 * k * math.exp(-u * 6) * math.sin(u * 30)          # a little emphasis bounce
    sx, sy = body.SH[side]
    ax, ay = x + sx * k, y + sy * k
    dist = math.hypot(tx - ax, ty - ay) or 1
    reach = (UA + FA) * k * 0.97
    _hand(p, side, x, y, k, ax + (tx - ax) / dist * reach + jab, ay + (ty - ay) / dist * reach)
    return p


def g_think(u, dur, x, y, k, side="R", **_):
    p = {}
    o = "L" if side == "R" else "R"
    sg = 1 if side == "R" else -1
    tap = 6 * k * max(0.0, math.sin(u * 7)) if u > 0.6 else 0
    _hand(p, side, x, y, k, x + sg * 40 * k, y + 175 * k - tap)                       # hand on chin
    _hand(p, o, x, y, k, x + sg * 60 * k, y + 430 * k)                                # other arm across, under the elbow
    return p


def g_facepalm(u, dur, x, y, k, side="R", **_):
    p = {}
    sg = 1 if side == "R" else -1
    slide = min(1.0, u / max(0.3, dur)) * 30 * k
    _hand(p, side, x, y, k, x + sg * 20 * k, y + 20 * k + slide)
    p["headdx"] = -sg * 6
    return p


def g_shrug(u, dur, x, y, k, **_):
    p = {"bob": -10 * math.sin(min(1.0, u / 0.35) * math.pi / 2)}
    lift = 30 * k * math.sin(min(1.0, u / 0.35) * math.pi / 2)
    _hand(p, "L", x, y, k, x - 330 * k, y + 330 * k - lift)
    _hand(p, "R", x, y, k, x + 330 * k, y + 330 * k - lift)
    return p


def g_hips(u, dur, x, y, k, **_):
    p = {}
    _hand(p, "L", x, y, k, x - 205 * k, y + 560 * k)
    _hand(p, "R", x, y, k, x + 205 * k, y + 560 * k)
    return p


def g_fistpump(u, dur, x, y, k, side="R", **_):
    p = {}
    sg = 1 if side == "R" else -1
    pumps = math.sin(u * 9) ** 2 if u > 0.3 else 0
    _hand(p, side, x, y, k, x + sg * 230 * k, y - (120 + 90 * pumps) * k)
    p["bob"] = -6 * pumps
    return p


def g_phone(u, dur, x, y, k, **_):
    p = {}
    _hand(p, "L", x, y, k, x - 40 * k, y + 400 * k)
    _hand(p, "R", x, y, k, x + 40 * k, y + 405 * k)
    return p


def g_flail(u, dur, x, y, k, **_):
    a, b = math.sin(u * 13), math.sin(u * 11 + 1.3)
    return dict(lsh=110 + 45 * a, lel=-40 + 35 * b, rsh=-110 - 45 * b, rel=40 - 35 * a, bob=-8 * abs(a))


def g_guard(u, dur, x, y, k, **_):
    """boxing guard with small bounce and an occasional jab from the right"""
    p = {"bob": -6 * abs(math.sin(u * 6))}
    jab = max(0.0, math.sin(u * 4.5)) ** 8
    _hand(p, "L", x, y, k, x - 110 * k, y + 170 * k + p["bob"])
    _hand(p, "R", x, y, k, x + (120 + 260 * jab) * k, y + (190 - 40 * jab) * k + p["bob"])
    return p


def g_chop(u, dur, x, y, k, **_):
    """knife hand chops on a board in front of him; other hand holds the food"""
    p = {}
    c = abs(math.sin(u * 9))
    _hand(p, "R", x, y, k, x + 150 * k, y + (470 + 70 * (1 - c)) * k)
    _hand(p, "L", x, y, k, x - 110 * k, y + 540 * k)
    return p


def g_heart(u, dur, x, y, k, side="L", **_):
    """hand on heart (sincere), the other relaxed and open"""
    p = {}
    sg = -1 if side == "L" else 1
    _hand(p, side, x, y, k, x + sg * 70 * k, y + 330 * k)
    o = "R" if side == "L" else "L"
    _hand(p, o, x, y, k, x - sg * 300 * k, y + 520 * k - 30 * k * math.sin(min(1.0, u / 0.5) * math.pi / 2))
    return p


def g_tug(u, dur, x, y, k, tx=None, ty=None, **_):
    """both hands pull on a handle at (tx, ty), jerking back"""
    p = {}
    j = 30 * k * abs(math.sin(u * 10))
    tx = x + 300 * k if tx is None else tx
    ty = y + 420 * k if ty is None else ty
    _hand(p, "R", x, y, k, tx - j, ty)
    _hand(p, "L", x, y, k, tx - 60 * k - j, ty + 20 * k)
    p["headdx"] = -4 * abs(math.sin(u * 10))
    return p


def g_shake(u, dur, x, y, k, **_):
    """shaking a jar over a pot in front of him"""
    p = {}
    s_ = math.sin(u * 16)
    _hand(p, "R", x, y, k, x + (180 + 25 * s_) * k, y + (380 + 30 * s_) * k)
    _hand(p, "L", x, y, k, x - 150 * k, y + 520 * k)
    return p


def g_spray(u, dur, x, y, k, tx=None, ty=None, **_):
    """two hands aim a hose/extinguisher at (tx, ty)"""
    p = {}
    tx = x + 500 * k if tx is None else tx
    ty = y + 500 * k if ty is None else ty
    w = 12 * k * math.sin(u * 25)
    _hand(p, "R", x, y, k, x + 230 * k + w, y + 430 * k)
    _hand(p, "L", x, y, k, x + 90 * k + w, y + 470 * k)
    return p


GESTURES = {"chop": g_chop, "heart": g_heart, "tug": g_tug, "shake": g_shake, "spray": g_spray,"wave": g_wave, "point": g_point, "think": g_think, "facepalm": g_facepalm, "shrug": g_shrug, "hips": g_hips,
            "fistpump": g_fistpump, "phone": g_phone, "flail": g_flail, "guard": g_guard}


class Arms:
    """Gesture timeline. add(t0, dur, name, **kw). Blends in with a small overshoot, out to the idle."""

    def __init__(self, blend_in=0.24, blend_out=0.3, lag=0.22, seed=0.0):
        self.ev, self.bi, self.bo, self.lag, self.seed = [], blend_in, blend_out, lag, seed

    def add(self, t0, dur, name, **kw):
        self.ev.append((t0, dur, name, kw))
        return self

    def _raw(self, t, x, y, k):
        p = idle(t, self.seed)
        for t0, dur, name, kw in sorted(self.ev):
            if t < t0 or t > t0 + dur + self.bo:
                continue
            u = t - t0
            g = GESTURES[name](u, dur, x, y, k, **kw)
            w = _ease_back(u / self.bi, 1.2) if u < self.bi else 1.0
            if u > dur:
                w = 1 - _ease_io((u - dur) / self.bo)
            for key, val in g.items():
                base = p.get(key, body.POSE0.get(key, 0.0))
                p[key] = base + (val - base) * w
        return p

    def pose(self, t, x, y, k):
        p = self._raw(t, x, y, k)
        q = self._raw(t - 0.05, x, y, k)                         # forearm follow-through: lag behind the upper arm
        p["lel"] = p["lel"] - self.lag * (p["lsh"] - q["lsh"]) * 3
        p["rel"] = p["rel"] - self.lag * (p["rsh"] - q["rsh"]) * 3
        return p
