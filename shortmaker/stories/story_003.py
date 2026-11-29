"""Story 003 — "Day 0: The Best Man" (long cut, 65-75 s). Original characters, script, art and sounds.
Reuses the proven shots from story_002v2 and adds: the printed invitation, four failed attempts, the mirror rehearsal and Priya's text.
"""
import math, os, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
from engine.draw import *  # noqa
from engine import body, scenery as sc
import story_002v2 as v2
from story_002v2 import (M, walk, idle, marlo_head_y, tint_sepia, sh_open, sh_tub, sh_socks, sh_phone, sh_chat, sh_flash, sh_worry,
                         sh_hud, sh_glow, sh_fan, sh_drawer, sh_poll, sh_loop, B, E, C, sticker, pop, hud, sparkle, nocam, OR, O, OE, OUT)

TITLE = "Day 0: The Best Man (long cut)"
CUES = v2.CUES                      # shared with the reused shots
VOICE = dict(voice="am_adam")
GOLD = (255, 200, 60)

NARRATION = [
    dict(id="l0", text="Day thirty. Sharp suit. Perfect hair.", gap=0.45, speed=1.15),
    dict(id="l1", text="But thirty days earlier? This is Marlo. Eating cereal in an empty bathtub. With a fork.", gap=0.10, speed=1.22),
    dict(id="l1b", text="Two years since his last haircut. Zero matching socks.", gap=0.12, speed=1.22),
    dict(id="l2", text="Then his best friend Priya texts. Her wedding is in thirty days. Is he still the best man?", gap=0.18, speed=1.2),
    dict(id="l2b", text="Then a photo. Two hundred invitations. Already printed. His name, in gold letters.", gap=0.18, speed=1.2),
    dict(id="l3", text="Years ago, she saved him a seat at her graduation. He never showed.", gap=0.22, speed=1.2),
    dict(id="l3b", text="Her birthday. Her housewarming. Always too embarrassed to be seen.", gap=0.12, speed=1.2),
    dict(id="l4", text="Now he has thirty days to finally show up. And you control his glow up.", gap=0.30, speed=1.2),
    dict(id="a1", text="Try number one. A shower. The water heater has been broken since March.", gap=0.15, speed=1.22),
    dict(id="a2", text="Try number two. His old suit. It is from twenty nineteen. It does not forgive him.", gap=0.15, speed=1.22),
    dict(id="a3", text="Try number three. A home haircut. One stripe. One scream.", gap=0.15, speed=1.2),
    dict(id="a4", text="Try number four. A tutorial video. It buffers for eleven minutes.", gap=0.15, speed=1.22),
    dict(id="r1", text="So he practices his best man speech. In the mirror.", gap=0.15, speed=1.2),
    dict(id="r2", text="Priya, you are like a sister to me. Wait. Not a sister. A... friend? A very good friend.", gap=0.12, speed=1.1, voice_name="am_michael"),
    dict(id="r3", text="It goes badly.", gap=0.12, speed=1.15),
    dict(id="l5", text="Meanwhile, there's a sock on his ceiling fan. And a drawer of unsent letters.", gap=0.18, speed=1.2),
    dict(id="t1", text="Then she texts again.", gap=0.15, speed=1.15),
    dict(id="tp", text="No pressure. I just want you there.", gap=0.20, speed=1.0, voice_name="af_heart"),
    dict(id="t2", text="Marlo reads it. Twice.", gap=0.20, speed=1.15),
    dict(id="l6", text="You decide Marlo's next upgrade. Comment letter A, for a new outfit. Or letter B, for a fitness glow up.", gap=0.30, speed=1.12),
    dict(id="l7", text="Follow to see the winner.", gap=0.38, speed=1.15),
]
HOOK = dict(lines=["DAY 30?!"], start=0.0, end=1.7)
DURATION = 70.0
SHOTS, SFX_EVENTS, SECTIONS, DRUMS, FLASHES, WHIPS = [], [], [], [], [], []
BLACK_FROM = 999.0


def setup():
    global DURATION, SHOTS, SFX_EVENTS, SECTIONS, DRUMS, FLASHES
    o = E("l0") + 0.12
    dur = E("l7") + 1.35 + 0.4
    DURATION = round(dur, 2)
    p0, p1 = B("l2") - 0.05, C("l2", 12) - 0.05
    L = lambda n: B(n) - 0.05
    SHOTS = [
        ("open", 0.0, o), ("tub", o, L("l1b")), ("socks", L("l1b"), p0), ("phone", p0, p1), ("chat", p1, L("l2b")),
        ("invite", L("l2b"), L("l3")), ("flash0", L("l3"), L("l3b")), ("flash1", L("l3b"), C("l3b", 2)),
        ("flash2", C("l3b", 2), C("l3b", 4)), ("worry", C("l3b", 4), L("l4")), ("hud", L("l4"), C("l4", 9) - 0.05),
        ("glow", C("l4", 9) - 0.05, L("a1")), ("a1", L("a1"), L("a2")), ("a2", L("a2"), L("a3")), ("a3", L("a3"), L("a4")),
        ("a4", L("a4"), L("r1")), ("rehearse", L("r1"), L("l5")), ("fan", L("l5"), C("l5", 8) - 0.05),
        ("drawer", C("l5", 8) - 0.05, L("t1")), ("text", L("t1"), B("l6") - 0.45), ("poll", B("l6") - 0.45, dur - 0.4), ("loop", dur - 0.4, dur),
    ]
    S_ = {n: (a, b) for n, a, b in SHOTS}
    FLASHES = [(0.0, 0.7), (o - 0.05, 0.9), (C("l2", 10), 0.35), (C("a2", 12), 0.5), (C("a3", 7), 0.35)]
    ev = [(0.0, "fanfare_short", 1.3), (0.0, "impact", 0.6), (0.0, "cheer", 0.25), (o - 0.08, "scratch", 1.0), (o, "impact", 0.5)]
    ev += [(0.12 + 0.27 * i, "step", 0.5) for i in range(2)]
    for n, a, b in SHOTS[1:]:
        ev.append((a, "whoosh", 0.5))
    ev += [(S_["tub"][0] + 0.45, "boing", 0.7), (S_["tub"][0] + 0.9, "splat", 0.9), (S_["tub"][0] + 1.2, "impact", 0.5),
           (C("l1b", 3), "ding", 0.8), (C("l1b", 6), "ding", 0.8), (S_["socks"][0] + 0.3, "scuff", 0.8), (S_["socks"][0] + 0.55, "scuff", 0.8),
           (S_["socks"][0] + 1.4, "yawn", 0.6),
           (S_["phone"][0] + 0.12, "ding", 1.0), (C("l2", 10), "impact", 0.9), (C("l2", 10), "pop", 0.8), (S_["chat"][0] + 0.2, "pop", 0.7),
           (S_["chat"][0] + 0.75, "pop", 0.7), (S_["chat"][0] + 1.3, "type", 0.8),
           (S_["invite"][0] + 0.2, "swoosh_up", 0.7), (C("l2b", 3), "impact", 1.0), (C("l2b", 3), "pop", 0.8), (C("l2b", 11), "ding", 0.9),
           (C("l2b", 6), "boing", 0.6),
           (S_["flash0"][1] - 0.6, "womp", 0.7), (S_["flash1"][1] - 0.05, "womp", 0.5), (S_["flash2"][1] - 0.05, "womp", 0.5),
           (S_["worry"][0], "swell", 0.6), (S_["hud"][0] + 0.12, "ding", 0.9), (S_["hud"][0] + 0.4, "pop", 0.8),
           (S_["glow"][0] - 0.38, "swoosh_up", 0.7), (S_["glow"][0], "zing", 0.8), (S_["glow"][0] + 0.1, "impact", 0.7),
           (S_["a1"][0] + 0.1, "splat", 0.8), (S_["a1"][0] + 0.15, "gasp", 0.9), (S_["a1"][0] + 0.7, "shiver", 0.9), (S_["a1"][0] + 1.4, "shiver", 0.8),
           (C("a1", 6), "pop", 0.8),
           (C("a2", 6), "pop", 0.8), (C("a2", 10), "ding", 0.7), (C("a2", 12), "rip", 1.0), (C("a2", 12) + 0.05, "impact", 0.8),
           (C("a2", 12) + 0.1, "pop", 0.8), (C("a2", 12) + 0.25, "pop", 0.8), (C("a2", 12) + 0.4, "pop", 0.8),
           (S_["a3"][0] + 0.6, "buzz", 0.9), (C("a3", 8), "gasp", 0.9), (C("a3", 8) + 0.05, "pop", 0.8),
           (S_["a4"][0] + 0.2, "type", 0.6), (C("a4", 6), "tick", 0.6), (C("a4", 9), "impact", 0.7), (C("a4", 9), "pop", 0.8),
           (S_["rehearse"][0] + 0.2, "scuff", 0.6), (C("r2", 0), "pop", 0.5), (C("r2", 8), "pop", 0.6), (C("r2", 12), "pop", 0.6),
           (C("r2", 14), "pop", 0.6), (B("r3"), "womp", 0.9), (B("r3") + 0.3, "impact", 0.8),
           (S_["fan"][0] + 0.2, "whirr", 0.8), (S_["fan"][0] + 1.5, "gasp", 0.8), (S_["fan"][0] + 1.55, "pop", 0.8),
           (S_["drawer"][0] + 0.02, "impact", 0.6),
           (S_["text"][0] + 0.1, "ding", 0.9), (C("tp", 0), "heart", 0.9), (B("t2"), "swell", 0.7),
           (B("l6") - 0.62, "swoosh_up", 0.55), (S_["poll"][0] + 0.12, "pop", 0.8), (S_["poll"][0] + 0.42, "pop", 0.8),
           (C("l6", 6), "ding", 0.9), (C("l6", 13), "ding", 0.9), (B("l7") + 0.12, "pop", 0.45), (dur - 0.4, "swoosh_up", 0.7)]
    SFX_EVENTS = sorted(ev)
    SECTIONS = [(S_["flash0"][0], S_["worry"][1], -9.0, "sad"), (S_["tub"][0], S_["phone"][1], -2.0, "bright"),
                (S_["hud"][0], S_["rehearse"][1], 1.0, "bright"), (S_["text"][0], S_["text"][1], -6.0, "sad"),
                (S_["poll"][0], dur, 3.0, "bright")]
    DRUMS = [(0.0, o), (S_["glow"][0], S_["rehearse"][1]), (S_["tub"][0], S_["phone"][1]), (S_["poll"][0], dur - 0.4)]


# ---------------------------------------------------------------- new shots
def spl(v, t, x0, y0, x1, y1, n=26, seed=1, col=(150, 205, 255)):
    rng = np.random.default_rng(seed)
    for i in range(n):
        ph = (t * 2.6 + rng.random()) % 1
        x = lerp(x0, x1, rng.random()) + 0
        y = lerp(y0, y1, ph)
        v.line([(x, y), (x - 4, y + 38)], 5, col)


def sh_invite(v, t, a, b):
    u = t - a
    v.cam(1.0, 540, 960, 0, t)
    sc.apartment(v, t, 0.8, dim=0.35)
    k, hy = 0.6, marlo_head_y(1810, 0.6)
    st = C("l2b", 3)
    fell = t > st
    pose = idle(u)
    if not fell:
        pose.update(lsh=48, lel=-105, rsh=-10, rel=10)
    else:
        w = math.sin((t - st) * 17)
        dec = math.exp(-(t - st) * 1.6)
        pose.update(lsh=150 + 12 * w * dec, lel=-30, rsh=-150 - 12 * w * dec, rel=30, bob=-10 * abs(w) * dec, lhip=7 * w * dec, rhip=-7 * w * dec)
    M(v, "before", "shocked" if fell else "tired", 540, hy, k, **pose)
    if not fell:
        hx, hy2 = body.hand_pos(540, hy, k, "L", 48, -105)
        O(v, [(hx - 30, hy2 - 58), (hx + 30, hy2 - 58), (hx + 30, hy2 + 30), (hx - 30, hy2 + 30)], (30, 34, 46), 5)
    else:
        dt = t - st
        py = min(1860, 1180 + 1100 * dt * dt)
        if py >= 1860:
            py = 1860 - abs(math.sin((dt - 0.65) * 7)) * 70 * math.exp(-(dt - 0.65) * 3) if dt > 0.65 else 1860
        O(v, rot([(500, py - 40), (560, py - 40), (560, py + 40), (500, py + 40)], 530, py, dt * 4), (30, 34, 46), 5)
    # invitation card
    k_in = pop(t, a + 0.35, 0.35)
    def card():
        s = 0.85 + 0.15 * min(k_in, 1.1)
        cx, cy = 540, 440
        OR(v, cx - 400 * s, cy - 330 * s, cx + 400 * s, cy + 330 * s, (250, 240, 215), 22, 8)
        OR(v, cx - 372 * s, cy - 302 * s, cx + 372 * s, cy + 302 * s, (250, 240, 215), 14, 4)
        v.line([(cx - 372 * s, cy - 302 * s), (cx + 372 * s, cy - 302 * s), (cx + 372 * s, cy + 302 * s), (cx - 372 * s, cy + 302 * s), (cx - 372 * s, cy - 302 * s)], 5 * s, GOLD)
        v.text_screen("YOU ARE INVITED TO THE WEDDING OF", cx, cy - 235 * s, 36 * s, (120, 90, 60), stroke_w=0)
        v.text_screen("PRIYA & TEO", cx, cy - 120 * s, 120 * s, (140, 90, 40), stroke_w=0)
        v.text_screen("SATURDAY, 30 DAYS FROM NOW", cx, cy - 20 * s, 38 * s, (120, 90, 60), stroke_w=0)
        v.line([(cx - 220 * s, cy + 40 * s), (cx + 220 * s, cy + 40 * s)], 4, GOLD)
        v.text_screen("BEST MAN", cx, cy + 100 * s, 44 * s, (120, 90, 60), stroke_w=0)
        gold = t > C("l2b", 10)
        v.text_screen("MARLO QUINCE", cx, cy + 195 * s, 100 * s, (214, 160, 30) if gold else (60, 40, 30), stroke_w=0)
        if gold:
            for q in range(5):
                sparkle(v, cx - 300 + q * 150 + 20 * math.sin(t * 6 + q), cy + 195 * s + 20 * math.cos(t * 5 + q), 14, (255, 240, 170))
    nocam(v, card)
    if t > st:
        sticker(v, "200 PRINTED", 800, 760, (220, 60, 60), size=80, rot_deg=-12, scale=pop(t, st, 0.2))


def sh_a1(v, t, a, b):
    u = t - a
    v.cam(1.0, 540, 960, 5 * math.sin(t * 60) * min(1, u * 3), t)
    sc.bathroom(v, t)
    O(v, [(360, 120), (480, 120), (480, 170), (360, 170)], (200, 204, 214), 5)           # shower head
    OE(v, 420, 190, 90, 26, (210, 214, 224), 5)
    spl(v, t, 350, 215, 490, 1500, 30, 2)
    k = 0.7
    sh = math.sin(t * 40) * 6
    M(v, "before", "shocked", 420 + sh, marlo_head_y(1760, k), k, lsh=60, lel=-125, rsh=-60, rel=125, bob=4 * math.sin(t * 30))
    for i in range(10):    # ice crystals
        ang = i * 0.7 + t * 2
        sparkle(v, 420 + 230 * math.cos(ang), 900 + 340 * math.sin(ang * 0.9), 18, (200, 240, 255))
    sticker(v, "TRY #1", 190, 110, (255, 190, 40), fg=(30, 30, 40), size=60, rot_deg=-4, scale=pop(t, a + 0.1), stroke=0)
    sticker(v, "COLD!", 760, 560, (80, 160, 255), size=110, rot_deg=6, scale=pop(t, a + 0.25))
    if t > C("a1", 6):
        sticker(v, "BROKEN SINCE MARCH", 700, 1100, (214, 70, 70), size=48, rot_deg=-5, scale=pop(t, C("a1", 6)))


def sh_a2(v, t, a, b):
    u = t - a
    rip = C("a2", 12)
    v.cam(lerp(1.0, 1.08, u / (b - a)), 540, 960, 14 * math.exp(-(t - rip) * 6) if t > rip else 0, t)
    sc.apartment(v, t, 1.0)
    k = 0.74
    xin = kf(u, [(0, 150), (0.8, 540)], ease_out)
    if u < 0.8:
        pose = walk(u, 8, 1.0)
    elif t < rip:
        tug = math.sin((t - a) * 14)
        pose = idle(u); pose.update(lsh=40 + 6 * tug, lel=-112, rsh=-40 - 6 * tug, rel=112, bob=2 * tug)
    else:
        w = math.sin((t - rip) * 20) * math.exp(-(t - rip) * 2)
        pose = dict(bob=-6 * abs(w), lsh=165 + 8 * w, lel=0, rsh=-165 - 8 * w, rel=0, lhip=4, rhip=-4)
    M(v, "oldsuit", "worried" if t < rip else "shocked", xin, marlo_head_y(1760, k), k, head_state="before", **pose)
    if t >= rip:    # popped buttons + torn seam
        for i in range(4):
            dt = t - rip - i * 0.04
            if dt > 0:
                bx = xin + (i - 1.5) * 150 * dt * 1.6
                by = marlo_head_y(1760, k) + 330 * k + (-520 + 1500 * dt) * dt
                OE(v, bx, by, 14, 14, (240, 240, 240), 3)
        O(v, [(xin - 120 * k, marlo_head_y(1760, k) + 700 * k), (xin - 60 * k, marlo_head_y(1760, k) + 640 * k), (xin - 20 * k, marlo_head_y(1760, k) + 720 * k),
              (xin - 70 * k, marlo_head_y(1760, k) + 780 * k)], (250, 250, 250), 4)
    sticker(v, "TRY #2", 190, 110, (255, 190, 40), fg=(30, 30, 40), size=60, rot_deg=-4, scale=pop(t, a + 0.1), stroke=0)
    sticker(v, "SIZE: 2019", 800, 520, (120, 120, 150), size=60, rot_deg=5, scale=pop(t, C("a2", 6)))
    if t > rip:
        sticker(v, "RIP!", 300, 620, (214, 70, 70), size=140, rot_deg=-8, scale=pop(t, rip, 0.2))


def sh_a3(v, t, a, b):
    u = t - a
    stripe = C("a3", 7)
    v.cam(lerp(1.0, 1.1, u / (b - a)), 540, 980, 8 * math.sin(t * 50) if (u > 0.5 and t < stripe + 0.1) else 0, t)
    sc.bathroom(v, t)
    OR(v, 250, 230, 830, 880, (236, 246, 250), 26, 9)                                   # big mirror
    v.line([(300, 800), (520, 300)], 12, (255, 255, 255))
    k = 0.74
    hy = marlo_head_y(1760, k)
    swing = math.sin(u * 9)
    pose = idle(u)
    pose.update(rsh=-150 - 6 * swing, rel=-20 + 18 * swing, lsh=20, lel=-30)
    expr = "determined" if t < stripe else "shocked"
    M(v, "before", expr, 540, hy, k, **pose)
    hx, hy2 = body.hand_pos(540, hy, k, "R", pose["rsh"], pose["rel"])
    O(v, rot([(hx - 18, hy2 - 80), (hx + 18, hy2 - 80), (hx + 22, hy2 + 20), (hx - 22, hy2 + 20)], hx, hy2, 0.2), (40, 44, 60), 4)   # clippers
    if u > 0.45 and t < stripe + 0.2:
        for q in range(5):
            v.line([(hx - 40 + q * 18, hy2 - 100 - 12 * math.sin(t * 60 + q)), (hx - 34 + q * 18, hy2 - 130)], 4, (255, 255, 255))
    if t > stripe:    # bald stripe + falling tufts
        kk = k * 1.0
        X, Y = 540, hy
        pts = [(X - 22 * kk * 2 / 1.7, Y - 200 * kk), (X + 22 * kk * 2 / 1.7, Y - 200 * kk), (X + 26 * kk * 2 / 1.7, Y - 60 * kk), (X - 26 * kk * 2 / 1.7, Y - 60 * kk)]
        O(v, pts, (222, 172, 130), 4)
        for i in range(10):
            dt = t - stripe - i * 0.05
            if dt > 0:
                O(v, rot([(X + (i - 5) * 30, Y - 150 * kk + 700 * dt * dt), (X + (i - 5) * 30 + 40, Y - 150 * kk + 700 * dt * dt + 14),
                          (X + (i - 5) * 30 + 10, Y - 150 * kk + 700 * dt * dt + 34)], X, Y, i), (98, 70, 54), 3)
    sticker(v, "TRY #3", 190, 110, (255, 190, 40), fg=(30, 30, 40), size=60, rot_deg=-4, scale=pop(t, a + 0.1), stroke=0)
    if t > C("a3", 8):
        sticker(v, "OOPS", 760, 600, (214, 70, 70), size=130, rot_deg=7, scale=pop(t, C("a3", 8), 0.2))


def sh_a4(v, t, a, b):
    u = t - a
    p0 = C("a4", 6)
    prog = clamp((t - p0) / max(0.1, (b - p0)))
    v.cam(1.0, 540, 960, 0, t)
    sc.apartment(v, t, 0.9, dim=0.1 + 0.3 * prog)
    k = 0.74
    hy = marlo_head_y(1760, k)
    pose = idle(u); pose.update(lsh=70, lel=-105, rsh=-70, rel=105)
    M(v, "before", "flat" if prog < 0.5 else "tired", 540, hy, k, **pose)
    px, py = 540, hy + 360 * k
    O(v, [(px - 64, py - 110), (px + 64, py - 110), (px + 64, py + 110), (px - 64, py + 110)], (30, 34, 46), 6)
    v.poly([(px - 54, py - 98), (px + 54, py - 98), (px + 54, py + 98), (px - 54, py + 98)], (60, 120, 200))
    for q in range(8):    # buffering spinner
        ang = q * math.pi / 4 + t * 8
        v.circ(px + 26 * math.cos(ang), py + 26 * math.sin(ang), 6, (255, 255, 255) if q < 4 else (150, 180, 230))
    if prog > 0:    # growing beard + cobwebs + dust
        L_ = 300 * prog
        hxw, hyw = 540, hy
        kk = k
        O(v, [(hxw - 100 * kk, hyw + 120 * kk), (hxw + 100 * kk, hyw + 120 * kk), (hxw + 70 * kk, hyw + (190 + L_) * kk), (hxw, hyw + (215 + L_) * kk), (hxw - 70 * kk, hyw + (190 + L_) * kk)], (160, 150, 150), 5)
        for cx_, cy_, sg in ((0, 0, 1), (1080, 0, -1)):
            for r in (90, 180, 280):
                v.line([(cx_ + sg * r * prog, cy_), (cx_ + sg * r * 0.7 * prog, cy_ + r * 0.7 * prog), (cx_, cy_ + r * prog)], 3, (235, 235, 235))
    sticker(v, "TRY #4", 190, 110, (255, 190, 40), fg=(30, 30, 40), size=60, rot_deg=-4, scale=pop(t, a + 0.1), stroke=0)
    sticker(v, "BUFFERING... %d%%" % min(99, int(40 + 59 * clamp(u / (b - a)))), 540, 560, (60, 90, 170), size=54, rot_deg=0, scale=pop(t, a + 0.3))
    if t > C("a4", 9):
        sticker(v, "11 MINUTES LATER", 540, 780, (214, 70, 70), size=70, rot_deg=-3, scale=pop(t, C("a4", 9)))


def bubble(v, text, x, y, size=54, k=1.0):
    if k <= 0:
        return
    w = len(text) * size * 0.5 * 0.84 + 70
    h = size * 1.7
    def f():
        s = min(k, 1.0)
        OR(v, x - w * s / 2, y - h * s / 2, x + w * s / 2, y + h * s / 2, (255, 255, 255), 30, 6)
        O(v, [(x - 20, y + h * s / 2 - 4), (x + 20, y + h * s / 2 - 4), (x, y + h * s / 2 + 34)], (255, 255, 255), 5)
        v.text_screen(text, x, y, size * s, (30, 30, 40), stroke_w=0)
    nocam(v, f)


def sh_rehearse(v, t, a, b):
    u = t - a
    c2_, c3_, r3_ = C("r2", 12), C("r2", 14), B("r3")
    zoom = 1.06
    if C("r2", 8) <= t < C("r2", 8) + 0.9:
        zoom += 0.18 * ease_out((t - C("r2", 8)) / 0.2)
    if c2_ <= t < c3_:
        zoom += 0.3 * ease_out((t - c2_) / 0.2)
    if r3_ <= t < r3_ + 1.2:
        zoom += 0.2 * ease_out((t - r3_) / 0.15)
    v.cam(zoom, 540, lerp(960, 860, clamp(zoom - 1.06) * 3), 7 * math.exp(-(t - r3_) * 6) if t >= r3_ else 0, t)
    sc.bathroom(v, t)
    OR(v, 200, 220, 880, 900, (236, 246, 250), 28, 9)
    v.line([(260, 840), (480, 280)], 14, (255, 255, 255))
    r3 = B("r3")
    k = 0.74
    hy = marlo_head_y(1760, k)
    g = math.sin(u * 7)
    c0, c1, c2, c3 = C("r2", 0), C("r2", 8), C("r2", 12), C("r2", 14)
    if t < c0:
        pose = idle(u); pose.update(lsh=40, lel=-100, rsh=-30, rel=40); expr = "tired"
    else:
        pose = dict(bob=3 * math.sin(t * 5), lsh=35 + 40 * g, lel=-60, rsh=-60 - 40 * math.sin(t * 6 + 1), rel=40, lhip=0, rhip=0)
        expr = "excited" if t < c1 else "peek_l" if t < c2 else "worried" if t < c3 else "flat"
    if t >= r3:
        pose = dict(bob=0, lsh=70, lel=-130, rsh=-70, rel=130); expr = "worried"
    px_ = 540 + (90 * math.sin(u * 1.5) if (c0 <= t < r3) else 0)
    M(v, "before", expr, px_, hy, k, **pose)
    hx, hy2 = body.hand_pos(px_, hy, k, "R", pose["rsh"], pose["rel"])
    if t < r3:
        for q in range(3):    # cue cards
            O(v, rot([(hx - 36 + q * 8, hy2 - 50 - q * 6), (hx + 36 + q * 8, hy2 - 50 - q * 6), (hx + 36 + q * 8, hy2 + 20 - q * 6), (hx - 36 + q * 8, hy2 + 20 - q * 6)], hx, hy2, 0.2 + q * 0.1), (255, 255, 255), 4)
    else:    # cards fly everywhere, the mirror cracks
        dt = t - r3
        for q in range(8):
            O(v, rot([(hx + (q - 4) * 110 * dt, hy2 - 300 * dt + 900 * dt * dt - 50), (hx + (q - 4) * 110 * dt + 70, hy2 - 300 * dt + 900 * dt * dt - 50),
                      (hx + (q - 4) * 110 * dt + 70, hy2 - 300 * dt + 900 * dt * dt + 20), (hx + (q - 4) * 110 * dt, hy2 - 300 * dt + 900 * dt * dt + 20)], hx, hy2, q + dt * 8), (255, 255, 255), 3)
        v.line([(540, 250), (500, 420), (580, 520), (520, 700)], 7, (90, 100, 110))
        v.line([(500, 420), (400, 470)], 5, (90, 100, 110))
    if c0 <= t < c1:
        bubble(v, "Priya, you are like a sister to me.", 540, 330, 50, pop(t, c0, 0.2))
    elif c1 <= t < c2:
        bubble(v, "Wait. Not a sister.", 540, 330, 56, pop(t, c1, 0.2))
    elif c2 <= t < c3:
        bubble(v, "A... friend?", 540, 330, 64, pop(t, c2, 0.2))
    elif c3 <= t < r3:
        bubble(v, "A very good friend.", 540, 330, 56, pop(t, c3, 0.2))
    sticker(v, "THE SPEECH", 190, 110, (46, 150, 210), size=56, rot_deg=-4, scale=pop(t, a + 0.1))


def heart(v, x, y, r, col=(255, 90, 130)):
    v.circ(x - r * 0.5, y - r * 0.3, r * 0.6, col)
    v.circ(x + r * 0.5, y - r * 0.3, r * 0.6, col)
    v.poly([(x - r * 1.05, y), (x + r * 1.05, y), (x, y + r * 1.25)], col)


def sh_text(v, t, a, b):
    u = t - a
    v.cam(lerp(1.0, 1.1, u / (b - a)), 540, 980, 0, t)
    sc.apartment(v, t, 0.8, dim=0.3)
    k = 0.74
    tp, t2 = C("tp", 0), B("t2")
    pose = idle(u); pose.update(lsh=50, lel=-105, rsh=-14, rel=14)
    expr = "worried" if t < tp else "peek_l" if t < t2 else "excited"
    M(v, "before", expr, 540, marlo_head_y(1760, k), k, **pose)
    hx, hy2 = body.hand_pos(540, marlo_head_y(1760, k), k, "L", 50, -105)
    O(v, [(hx - 32, hy2 - 62), (hx + 32, hy2 - 62), (hx + 32, hy2 + 34), (hx - 32, hy2 + 34)], (30, 34, 46), 5)
    v.glow(hx, hy2 - 10, 120, (140, 200, 255), 0.5)
    def f():
        k_ = pop(t, a + 0.25, 0.3)
        OR(v, 90, 120 - (1 - min(k_, 1)) * 200, 990, 330 - (1 - min(k_, 1)) * 200, (255, 255, 255), 30, 6)
        v.ell(170, 225 - (1 - min(k_, 1)) * 200, 46, 46, (46, 170, 120), OUT, 4)
        v.text_screen("P", 170, 227 - (1 - min(k_, 1)) * 200, 56, (255, 255, 255), stroke_w=4)
        v.text_screen("PRIYA", 340, 170 - (1 - min(k_, 1)) * 200, 40, (30, 30, 40), stroke_w=0)
        if t > tp:
            v.text_screen("No pressure. I just want you there.", 600, 255, 46, (60, 60, 76), stroke_w=0, scale=pop(t, tp, 0.25))
    nocam(v, f)
    if t > tp:
        for i in range(7):
            dt = (t - tp) * 0.6 + i * 0.17
            heart(v, 540 + 330 * math.sin(i * 1.9), 1100 - (dt % 1.2) * 560, 22 + 6 * (i % 3), (255, 90 + 20 * (i % 3), 140))


NEW = {"invite": sh_invite, "a1": sh_a1, "a2": sh_a2, "a3": sh_a3, "a4": sh_a4, "rehearse": sh_rehearse, "text": sh_text}
def sh_tub3(v, t, a, b):
    sh_tub(v, t, a, b)          # camera + scene set by the original shot
    t0 = C("l1", 15)
    if t >= t0:
        k = clamp((t - t0) / 0.55)
        x = lerp(600, 810, k); y = lerp(1130, 400, k) - 260 * math.sin(math.pi * k)
        if k < 1:
            OE(v, x, y, 15, 15, (200, 140, 60), 3)
        else:
            sparkle(v, 810, 400, 40 + 20 * math.sin((t - t0) * 20), (255, 240, 170))
            OE(v, 810, 400, 15, 15, (200, 140, 60), 3)
            sticker(v, "BULLSEYE!", 760, 560, (80, 180, 90), size=60, rot_deg=6, scale=pop(t, t0 + 0.55, 0.2))


OLD = {"open": sh_open, "tub": sh_tub3, "socks": sh_socks, "phone": sh_phone, "chat": sh_chat, "worry": sh_worry, "hud": sh_hud,
       "glow": sh_glow, "fan": sh_fan, "drawer": sh_drawer, "poll": sh_poll, "loop": sh_loop}


def render(t):
    v = View()
    for name, a, b in SHOTS:
        if a <= t < b or (name == SHOTS[-1][0] and t >= a):
            if name.startswith("flash"):
                sh_flash(v, t, a, b, int(name[-1]))
            elif name in NEW:
                NEW[name](v, t, a, b)
            else:
                OLD[name](v, t, a, b)
            break
    return v


def caption_y(t):
    poll_a = [a for n, a, b in SHOTS if n == "poll"][0]
    return 1085 if t >= poll_a - 0.01 else 1290


def post(img, t):
    for name, a, b in SHOTS:
        if name.startswith("flash") and a <= t < b:
            return tint_sepia(img, 0.55)
    return img
