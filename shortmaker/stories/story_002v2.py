"""Story 002 v2 — "Day 0: The Best Man". Full-body puppet Marlo, detailed rooms, narration-driven timeline.
Original characters, script, art and sounds.
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
from engine.draw import *  # noqa
from engine import sprites, body, scenery as sc
import story_002 as old          # reuse HUD, stickers, chat UI, A/B cards (same original designs)
OUT = sc.OUT
from story_002 import (sticker, pop, hud, sparkle, confetti, nocam, chat_bubble, draw_card, card_pic_outfit,
                       card_pic_fit, blinky, O, OE, OR)

TITLE = "Day 0: The Best Man"
CACHE = os.path.join(HERE, "..", "build", "sprites")
CUES = {}
GOLD = (255, 200, 60)

# ---------------------------------------------------------------- script (original); lines follow each other with short gaps
VOICE = dict(voice="am_adam")
NARRATION = [
    dict(id="l0", text="Day thirty. Sharp suit. Perfect hair.", gap=0.45, speed=1.15),
    dict(id="l1", text="But thirty days earlier? This is Marlo. Eating cereal in an empty bathtub. With a fork.", gap=0.10, speed=1.22),
    dict(id="l1b", text="Two years since his last haircut. Zero matching socks.", gap=0.12, speed=1.22),
    dict(id="l2", text="Then his best friend Priya texts. Her wedding is in thirty days. Is he still the best man?", gap=0.18, speed=1.2),
    dict(id="l3", text="Years ago, she saved him a seat at her graduation. He never showed.", gap=0.22, speed=1.2),
    dict(id="l3b", text="Her birthday. Her housewarming. Always too embarrassed to be seen.", gap=0.12, speed=1.2),
    dict(id="l4", text="Now he has thirty days to finally show up. And you control his glow up.", gap=0.35, speed=1.2),
    dict(id="l5", text="But first, there's a sock on his ceiling fan. And a drawer of unsent letters.", gap=0.15, speed=1.2),
    dict(id="l6", text="You decide Marlo's next upgrade. Comment letter A, for a new outfit. Or letter B, for a fitness glow up.", gap=0.30, speed=1.18),
    dict(id="l7", text="Follow to see the winner.", gap=0.15, speed=1.15),
]
HOOK = dict(lines=["DAY 30?!"], start=0.0, end=1.7)

DURATION = 40.0
SHOTS, SFX_EVENTS, SECTIONS, DRUMS, FLASHES, WHIPS = [], [], [], [], [], []
BLACK_FROM = 999.0

def B(l): return CUES[f"start:{l}"]
def E(l): return CUES[f"end:{l}"]
def C(l, i): return CUES[f"{l}:{i}"][0]


def setup():
    """Resolve the timeline from the narration timing (called after voices exist)."""
    global DURATION, SHOTS, SFX_EVENTS, SECTIONS, DRUMS, FLASHES
    o = E("l0") + 0.12
    dur = E("l7") + 1.35 + 0.4
    DURATION = round(dur, 2)
    p0, p1 = B("l2") - 0.05, C("l2", 12) - 0.05
    SHOTS = [
        ("open", 0.0, o), ("tub", o, B("l1b") - 0.05), ("socks", B("l1b") - 0.05, p0), ("phone", p0, p1),
        ("chat", p1, B("l3") - 0.05), ("flash0", B("l3") - 0.05, B("l3b") - 0.05),
        ("flash1", B("l3b") - 0.05, C("l3b", 2)), ("flash2", C("l3b", 2), C("l3b", 4)),
        ("worry", C("l3b", 4), B("l4") - 0.05), ("hud", B("l4") - 0.05, C("l4", 9) - 0.05),
        ("glow", C("l4", 9) - 0.05, B("l5") - 0.05), ("fan", B("l5") - 0.05, C("l5", 9) - 0.05),
        ("drawer", C("l5", 9) - 0.05, B("l6") - 0.45), ("poll", B("l6") - 0.45, dur - 0.4), ("loop", dur - 0.4, dur),
    ]
    S_ = {n: (a, b) for n, a, b in SHOTS}
    FLASHES = [(0.0, 0.7), (o - 0.05, 0.9), (C("l2", 10), 0.35)]
    ev = [(0.0, "fanfare_short", 1.3), (0.0, "impact", 0.6), (0.0, "cheer", 0.25), (o - 0.08, "scratch", 1.0), (o, "impact", 0.5)]
    ev += [(0.12 + 0.27 * i, "step", 0.5) for i in range(2)]
    for n, a, b in SHOTS[1:]:
        ev.append((a, "whoosh", 0.5))
    ev += [(S_["tub"][0] + 0.45, "boing", 0.7), (S_["tub"][0] + 0.9, "splat", 0.9), (S_["tub"][0] + 1.2, "impact", 0.5),
           (C("l1b", 3), "ding", 0.8), (C("l1b", 6), "ding", 0.8), (S_["socks"][0] + 0.3, "scuff", 0.8), (S_["socks"][0] + 0.55, "scuff", 0.8),
           (S_["socks"][0] + 1.4, "yawn", 0.6),
           (S_["phone"][0] + 0.12, "ding", 1.0), (C("l2", 10), "impact", 0.9), (C("l2", 10), "pop", 0.8), (S_["chat"][0] + 0.2, "pop", 0.7),
           (S_["chat"][0] + 0.75, "pop", 0.7), (S_["chat"][0] + 1.3, "type", 0.8),
           (S_["flash0"][1] - 0.6, "womp", 0.7), (S_["flash1"][1] - 0.05, "womp", 0.5), (S_["flash2"][1] - 0.05, "womp", 0.5),
           (S_["worry"][0], "swell", 0.6), (S_["hud"][0] + 0.12, "ding", 0.9), (S_["hud"][0] + 0.4, "pop", 0.8),
           (S_["glow"][0] - 0.38, "swoosh_up", 0.7), (S_["glow"][0], "zing", 0.8), (S_["glow"][0] + 0.1, "impact", 0.7),
           (S_["fan"][0] + 0.2, "whirr", 0.8), (S_["fan"][0] + 1.5, "gasp", 0.8), (S_["fan"][0] + 1.55, "pop", 0.8),
           (S_["drawer"][0] + 0.02, "impact", 0.6),
           (B("l6") - 0.32, "swoosh_up", 0.8), (S_["poll"][0] + 0.12, "pop", 0.8), (S_["poll"][0] + 0.42, "pop", 0.8),
           (C("l6", 6), "ding", 0.9), (C("l6", 13), "ding", 0.9), (B("l7"), "ding", 0.9), (dur - 0.4, "swoosh_up", 0.7)]
    SFX_EVENTS = sorted(ev)
    SECTIONS = [(S_["flash0"][0], S_["worry"][1], -9.0, "sad"), (S_["tub"][0], S_["phone"][1], -2.0, "bright"),
                (S_["hud"][0], S_["fan"][1], 1.0, "bright"), (S_["poll"][0], dur, 3.0, "bright")]
    DRUMS = [(0.0, o), (S_["glow"][0], dur - 0.4), (S_["tub"][0], S_["phone"][1])]


# ---------------------------------------------------------------- helpers
def M(v, state, expr, x, y, k, **pose):
    body.puppet(v, state, expr, x, y, k, CACHE, **pose)

def walk(t, speed=7.5, amp=1.0, slump=0.0):
    s, c = math.sin(t * speed), math.cos(t * speed)
    return dict(bob=-abs(s) * 14 * amp + slump * 18, lhip=20 * s * amp, rhip=-20 * s * amp, llift=max(0, s) * 32 * amp,
                rlift=max(0, -s) * 32 * amp, lsh=-26 * s * amp * (1 - 0.5 * slump) + 4, lel=-8, rsh=26 * s * amp * (1 - 0.5 * slump) - 4, rel=8)

def idle(t):
    return dict(bob=4 * math.sin(t * 2.4), lsh=5 + 3 * math.sin(t * 1.7), rsh=-5 - 3 * math.sin(t * 1.9), lel=-6, rel=6)

def marlo_head_y(floor, k):
    return floor - 1180 * k

def tint_sepia(img, a=0.6):
    g = img.convert("L")
    sep = Image.merge("RGB", (g.point(lambda p: min(255, int(p * 1.15 + 18))), g.point(lambda p: int(p * 0.95 + 6)), g.point(lambda p: int(p * 0.7))))
    return Image.blend(img, sep, a)


# ---------------------------------------------------------------- shots
def sh_open(v, t, a, b):
    u = t - a
    v.cam(lerp(1.14, 1.0, ease_out(u / 1.2)), 540, 980, 8 * math.exp(-u * 5), t)
    sc.stage(v, t)
    confetti(v, t, 56, 1900, 4)
    x = lerp(1350, 540, ease_out(min(1, u / 1.05)))
    if u < 1.05:
        pose = walk(u, 7.8, 1.0)
        expr = "confident"
    else:
        h = min(1, (u - 1.05) / 0.25)
        pose = dict(bob=4 * math.sin(u * 5), lsh=lerp(4, 36, ease_back(h)), lel=lerp(-6, -118, ease_back(h)), rsh=lerp(-4, -150, ease_back(h)),
                    rel=lerp(6, -30 * math.sin(u * 14) - 10, h), lhip=0, rhip=0)
        expr = "wink" if u > 1.25 else "confident"
    M(v, "after", expr, x, marlo_head_y(1760, 0.8), 0.8, **pose)
    for i in range(8):
        a_ = i * 0.9 + t * 4
        sparkle(v, 540 + 360 * math.cos(a_), 800 + 300 * math.sin(a_ * 0.8), 18 + 10 * (i % 3))


def sh_tub(v, t, a, b):
    u = t - a
    v.cam(lerp(1.0, 1.1, u / (b - a)), 540, 1000, 7 * math.exp(-max(0, u - 0.9) * 7) if u > 0.9 else 0, t)
    sc.bathroom(v, t)
    hit = u > 0.9
    expr = "shocked" if 0.9 < u < 1.6 else "flat" if u > 1.6 else blinky(t, "tired", "tired_blink")
    fork = 0.5 + 0.5 * math.sin(u * 8)
    M(v, "before", expr, 540, 860, 0.74, bob=3 * math.sin(u * 5), lsh=38, lel=-95, rsh=-60 - 40 * fork, rel=-85 + 30 * fork)
    # tub front (covers legs)
    O(v, [(110, 1290), (970, 1290), (1030, 1560), (960, 1800), (120, 1800), (50, 1560)], (255, 255, 255), 7)
    O(v, [(110, 1290), (970, 1290), (990, 1350), (90, 1350)], (230, 238, 240), 6)
    OE(v, 540, 1180, 175, 50, (255, 214, 90), 6)
    OE(v, 540, 1168, 150, 32, (236, 196, 150), 4)
    for q in range(9):
        OE(v, 440 + q * 22, 1164 + 6 * math.sin(q * 2), 10, 7, (200, 140, 60), 3)
    # laundry avalanche
    rng = np.random.default_rng(8)
    cols = [(255, 110, 150), (80, 180, 255), (255, 190, 60), (150, 110, 255), (90, 210, 150), (255, 255, 255)]
    for i in range(18):
        t0 = 0.45 + i * 0.04
        if u < t0: continue
        kk = u - t0
        x0 = 540 + rng.uniform(-300, 300)
        yy = min(-200 + 1200 * min(1, kk / 0.5) ** 2 * (0.7 + 0.3 * rng.random()), 560 + rng.uniform(0, 340))
        O(v, rot([(x0 - 70, yy - 40), (x0 + 70, yy - 36), (x0 + 60, yy + 50), (x0 - 60, yy + 46)], x0, yy, rng.uniform(-1, 1)), cols[i % 6], 5)
    if u > 1.6:
        O(v, rot([(500, 560), (580, 540), (600, 610), (540, 660), (520, 620)], 540, 590, 0.2), (255, 160, 60), 5)
    sticker(v, "DAY 0", 150, 110, (214, 70, 70), size=64, rot_deg=-4, scale=pop(t, a + 0.1))


def sh_socks(v, t, a, b):
    u = t - a
    d = b - a
    zoom = kf(u, [(0, 1.7), (1.1, 1.0)], ease_io)
    cy = kf(u, [(0, 1620), (1.1, 960)], ease_io)
    v.cam(zoom, 540, cy, 0, t)
    sc.apartment(v, t)
    k = 0.74
    xin = kf(u, [(0, 140), (0.9, 520)], ease_out)
    if u < 0.9:
        pose, expr = walk(u, 6.5, 0.7, slump=0.6), "tired"
    elif u < 1.6:
        pose, expr = dict(bob=3 * math.sin(u * 3), lsh=5, rsh=-5), "yawn"
        pose.update(rsh=-150 * ease_out((u - 0.9) / 0.4), rel=-20 - 20 * math.sin(u * 10))
    else:
        pose = idle(u); pose.update(rsh=-140, rel=-30 + 25 * math.sin(u * 12)); expr = "tired"
    M(v, "before", expr, xin, marlo_head_y(1760, k), k, **pose)
    sticker(v, "LAST HAIRCUT: 2 YRS", 300, 430, (214, 90, 170), size=50, rot_deg=-5, scale=pop(t, C("l1b", 3)))
    sticker(v, "SOCKS MATCHING: 0", 760, 1560, (46, 150, 210), size=50, rot_deg=4, scale=pop(t, C("l1b", 6)))
    nocam(v, lambda: sticker(v, "DAY 0", 150, 110, (214, 70, 70), size=64, rot_deg=-4))


def sh_phone(v, t, a, b):
    u = t - a
    v.cam(lerp(1.0, 1.12, u / (b - a)), 620, 980, 0, t)
    sc.apartment(v, t, dim=0.12)
    buzz = 4 * math.sin(u * 60) if u < 0.9 else 0
    k = 0.74
    hx = kf(u, [(0, 380), (0.7, 720)], ease_io)
    if u < 0.7:
        pose, expr = walk(u, 9, 1.1), "shocked"
        pose.update(rsh=-30, rel=-30)
    else:
        pose = idle(u)
        pose.update(lsh=40, lel=-120, rsh=-25, rel=-100)
        expr = "shocked"
        if t > C("l2", 10):
            fl = math.sin((t - C("l2", 10)) * 16)
            pose.update(lsh=150 + 12 * fl, lel=20, rsh=-150 - 12 * fl, rel=-20)
    M(v, "before", expr, hx, marlo_head_y(1760, k), k, **pose)
    if u < 0.7:
        OR(v, 800 + buzz, 985, 850 + buzz, 1010, (30, 34, 46), 6, 5)            # phone buzzing on the desk
        OR(v, 804 + buzz, 988, 846 + buzz, 1006, (90, 170, 255), 4, 2)
    else:
        px, py = hx + 160, 760
        O(v, rot([(px - 46, py - 82), (px + 46, py - 82), (px + 46, py + 82), (px - 46, py + 82)], px, py, 0.2), (30, 34, 46), 6)
        v.poly(rot([(px - 38, py - 72), (px + 38, py - 72), (px + 38, py + 72), (px - 38, py + 72)], px, py, 0.2), (90, 170, 255))
    if u > 0.12:
        bx = kf(u, [(0.12, -300), (0.42, 0)], ease_back)
        def f():
            OR(v, 70, 90 + bx, 1010, 330 + bx, (255, 255, 255), 30, 6)
            v.ell(150, 210 + bx, 46, 46, (46, 170, 120), OUT, 4)
            v.text_screen("P", 150, 212 + bx, 56, (255, 255, 255), stroke_w=4)
            v.text_screen("PRIYA", 330, 150 + bx, 40, (30, 30, 40), stroke_w=0)
            v.text_screen("Wedding in 30 days.", 560, 220 + bx, 44, (60, 60, 76), stroke_w=0)
            v.text_screen("You're still my best man... right?", 560, 282 + bx, 44, (60, 60, 76), stroke_w=0)
        OUT_ = (38, 24, 30)
        nocam(v, f)
    ts = C("l2", 10)
    if t > ts:
        sc_ = pop(t, ts, 0.25)
        def g():
            OR(v, 760, 470, 1010, 700, (255, 255, 255), 16, 6)
            v.rect(760, 470, 1010, 520, (220, 60, 60), 16)
            v.text_screen("DAYS", 885, 495, 32, (255, 255, 255), stroke_w=3)
            v.text_screen("30", 885, 615, 130 * min(sc_, 1.15), (30, 30, 40), stroke_w=0)
        nocam(v, g)


def sh_chat(v, t, a, b):
    u = t - a
    old_ = old.shot_chat
    # chat timings are relative to the shot start
    v.cam(1.0, 540, 960, 0, t)
    old.gradient_bg(v, (18, 22, 44), (30, 38, 70))
    OR(v, 70, 170, 1010, 1500, (246, 240, 226), 44, 7)
    v.rect(70, 170, 1010, 330, (46, 160, 110), 44)
    v.rect(70, 270, 1010, 330, (46, 160, 110), 0)
    v.ell(170, 250, 50, 50, (255, 255, 255), OUT, 4)
    v.text_screen("P", 170, 252, 62, (46, 150, 100), stroke_w=0)
    v.text_screen("PRIYA", 400, 232, 56, (255, 255, 255), stroke_w=4)
    v.text_screen("best friend", 420, 292, 34, (220, 255, 235), stroke_w=0)
    chat_bubble(v, "Wedding in 30 days", 120, 400, 500, False, pop(t, a + 0.15))
    chat_bubble(v, "You're still my best man... right?", 120, 540, 780, False, pop(t, a + 0.7), 100)
    if a + 1.25 < t < a + 1.9:
        OR(v, 640, 720, 960, 830, (60, 150, 240), 40, 5)
        for q in range(3):
            v.circ(720 + q * 80, 775 - 12 * max(0, math.sin(t * 10 - q)), 16, (255, 255, 255))
    chat_bubble(v, "uh", 720, 720, 240, True, pop(t, a + 1.9))
    sticker(v, "DAY 0", 150, 80, (214, 70, 70), size=54, rot_deg=-3)


def sh_flash(v, t, a, b, which):
    u = (t - a) / max(0.01, b - a)          # 0..1 through the shot
    v.cam(lerp(1.0, 1.08, u), 540, 1050, 0, t)
    sc.party_door(v, t, which)
    k = 0.68
    hy = marlo_head_y(1760, k)
    if which == 0:
        if u < 0.38:
            x = lerp(-120, 440, ease_out(u / 0.38)); pose, expr = walk(t, 7, 0.9, 0.3), "peek_r"
        elif u < 0.6:
            x = 440; pose = idle(t); pose.update(rsh=-95, rel=-90 + 12 * math.sin(t * 14)); expr = "peek_r"
        elif u < 0.78:
            x = 440; pose = idle(t); pose.update(lsh=10, rsh=-10); expr = "worried"
        else:
            x = lerp(440, -200, ease_in((u - 0.78) / 0.22)); pose, expr = walk(t, 6, 0.7, 1.0), "worried"
    elif which == 1:
        x = kf(u, [(0, -100), (0.45, 420), (0.62, 420), (1.0, -200)], ease_io)
        pose = walk(t, 7, 0.8, 0.5) if (u < 0.45 or u > 0.62) else idle(t)
        pose.update(lsh=pose.get("lsh", 5), rsh=-20); expr = "peek_r" if u < 0.62 else "worried"
        gx, gy = x + 150 * 0.58 * 0 + 110, hy + 700 * k
        O(v, rot([(x + 60, hy + 520 * k), (x + 190, hy + 520 * k), (x + 190, hy + 640 * k), (x + 60, hy + 640 * k)], x + 120, hy + 580 * k, 0.1), (255, 110, 150), 5)
    else:
        x = kf(u, [(0, 1250), (0.5, 640), (0.7, 640), (1.0, 1300)], ease_io)
        pose = walk(t, 7, 0.8, 0.5) if (u < 0.5 or u > 0.7) else idle(t)
        pose.update(lsh=40, lel=-120); expr = "peek_l" if u < 0.7 else "worried"
        OE(v, x - 130, hy + 560 * k, 40, 46, (190, 120, 80), 5)
        for q in range(5):
            O(v, [(x - 130, hy + 520 * k), (x - 130 + 70 * math.cos(q + 3), hy + 380 * k + 30 * math.sin(q)), (x - 112, hy + 500 * k)], (60, 170, 90), 4)
    M(v, "before", expr, x, hy, k, **pose)
    sticker(v, "BACK THEN", 200, 110, (120, 80, 50), size=54, rot_deg=-3)
    sticker(v, ["GRADUATION", "BIRTHDAY", "HOUSEWARMING"][which], 820, 1860, (30, 30, 44), size=46, rot_deg=3)
    if int(t * 2) % 2 == 0:
        nocam(v, lambda: v.ell(480, 110, 14, 14, (255, 60, 60), None, 0))


def sh_worry(v, t, a, b):
    u = t - a
    v.cam(lerp(1.0, 1.15, u / (b - a)), 540, 1100, 0, t)
    sc.gradient_bg(v, (30, 30, 56), (14, 16, 32))
    v.glow(540, 880, 700, (100, 120, 200), 0.35)
    X, Y = v.P(540, 900 + 3 * math.sin(t * 4))
    kk = 1.7 * v.zoom
    sprites.place(v, sprites.load("body", "before", "body", CACHE), "body", X, Y, kk, S)
    sprites.place(v, sprites.load("head", "before", "worried", CACHE), "head", X, Y, kk, S)
    sticker(v, "TOO EMBARRASSED", 540, 1500, (90, 70, 150), size=62, rot_deg=-2, scale=pop(t, a + 0.15))


def sh_hud(v, t, a, b):
    u = t - a
    v.cam(lerp(1.0, 1.06, u / (b - a)), 540, 960, 0, t)
    sc.apartment(v, t)
    k = 0.74
    pose = idle(u)
    if u > 0.8:
        pose.update(rsh=-150 * ease_back((u - 0.8) / 0.3), rel=-30)
    M(v, "before", "determined" if u > 0.8 else blinky(t, "tired", "tired_blink", 2.7), 540, marlo_head_y(1760, k), k, **pose)
    hud(v, t, a + 0.1)
    sticker(v, "30 DAYS LEFT", 800, 520, (220, 60, 60), size=64, rot_deg=5, scale=pop(t, a + 0.5))


def sh_glow(v, t, a, b):
    u = t - a
    v.cam(lerp(1.0, 1.3, ease_out(u / (b - a))), 540, lerp(960, 760, u / (b - a)), 0, t)
    sc.apartment(v, t, 1.3)
    k = 0.74
    fl = math.sin(u * 7)
    pose = dict(bob=-10 * abs(fl), lsh=110 + 14 * fl, lel=-125, rsh=-110 - 14 * fl, rel=125, lhip=6, rhip=-6)
    M(v, "before", "excited", 540, marlo_head_y(1760, k), k, **pose)
    hud(v, t, a - 5)
    for i in range(12):
        a_ = i * 0.8 + t * 3
        sparkle(v, 540 + 380 * math.cos(a_), 820 + 300 * math.sin(a_ * 0.9), 20 + 8 * (i % 3))
    nocam(v, lambda: sticker(v, "YOU DECIDE", 300, 420, (46, 170, 120), size=70, rot_deg=-6, scale=pop(t, a + 0.25)))
    nocam(v, lambda: sticker(v, "THE GLOW UP", 740, 540, (214, 90, 170), size=70, rot_deg=4, scale=pop(t, a + 0.7)))


def sh_fan(v, t, a, b):
    u = t - a
    v.cam(1.0, 540, 960, 0, t)
    sc.ceiling(v, t)
    a0 = t * 9
    v.line([(540, 0), (540, 440)], 14, (120, 120, 130))
    OE(v, 540, 480, 70, 46, (90, 90, 104), 6)
    for i in range(4):
        ang = a0 + i * math.pi / 2
        O(v, [(540 + 70 * math.cos(ang), 480 + 24 * math.sin(ang)),
              (540 + 440 * math.cos(ang - 0.12), 480 + 150 * math.sin(ang - 0.12)),
              (540 + 440 * math.cos(ang + 0.12), 480 + 150 * math.sin(ang + 0.12))], (150, 110, 80), 6)
    ex, ey = 540 + 430 * math.cos(a0), 480 + 148 * math.sin(a0)
    O(v, rot([(ex - 30, ey), (ex + 30, ey), (ex + 34, ey + 130), (ex - 44, ey + 140)], ex, ey, math.sin(a0) * 0.5), (255, 160, 60), 5)
    k = 0.7
    duck = max(0, math.sin(a0 + 1.1)) * 34
    pose = dict(bob=duck, lsh=160 * (duck / 34), lel=10, rsh=-160 * (duck / 34), rel=-10) if u > 0.6 else idle(u)
    M(v, "before", "shocked" if u > 0.5 else "tired", 540, marlo_head_y(1770, k), k, **pose)
    sticker(v, "HOW?!", 560, 1060, (214, 70, 70), size=110, rot_deg=-5, scale=pop(t, a + 1.5))


def sh_drawer(v, t, a, b):
    u = t - a
    v.cam(lerp(1.0, 1.12, u / (b - a)), 540, 1040, 0, t)
    sc.closet(v, t)
    OR(v, 120, 420, 960, 1560, (140, 96, 60), 22, 8)
    OR(v, 170, 560, 910, 1100, (170, 120, 76), 16, 7)
    OR(v, 440, 780, 640, 840, (230, 200, 120), 18, 6)
    OR(v, 220, 330, 860, 430, (110, 76, 48), 14, 7)
    sc.wtext(v, "UNSENT", 540, 700, 110, (255, 255, 255), stroke_w=10, scale=pop(t, a + 0.15))
    tp = rot([(40, 880), (1040, 880), (1040, 990), (40, 990)], 540, 935, -0.16)
    O(v, tp, (255, 200, 60), 6)
    for i in range(-1, 11):
        x = 40 + i * 110
        v.poly(rot([(x, 880), (x + 50, 880), (x + 20, 990), (x - 30, 990)], 540, 935, -0.16), (30, 24, 34))
    sc.wtext(v, "SEALED SINCE 2018", 540, 935, 58, (255, 255, 255), stroke_w=7)
    M(v, "before", "peek_r", 170, 1130, 0.46, **idle(u))
    sticker(v, "?", 880, 480, GOLD, fg=(30, 24, 34), size=130, rot_deg=8, scale=pop(t, a + 0.7), stroke=0)


def sh_poll(v, t, a, b):
    u = t - a
    v.cam(1.0, 540, 960, 0, t)
    sc.apartment(v, t, 0.9, dim=0.25)
    hud(v, t, -9)
    a_in, b_in = ease_back((u - 0.1) / 0.35), ease_back((u - 0.35) / 0.35)
    ta, tb = (C("l6", 6), C("l6", 6) + 1.5), (C("l6", 13), C("l6", 13) + 1.6)
    ba = 1.0 if ta[0] - 0.1 <= t < ta[1] else 0.0
    bb = 1.0 if tb[0] - 0.1 <= t < tb[1] else 0.0
    bob = 6 * math.sin(t * 2.4)
    if a_in > 0:
        draw_card(v, lerp(-300, 268, min(1, a_in)), 520 + bob, -5, 0.9 * min(1.0, max(a_in, 0.2)), "A", "NEW|OUTFIT", "NEXT UPGRADE?", (150, 84, 214), card_pic_outfit, t, ba)
    if b_in > 0:
        draw_card(v, lerp(1380, 812, min(1, b_in)), 520 - bob, 5, 0.9 * min(1.0, max(b_in, 0.2)), "B", "FITNESS|GLOW-UP", "NEXT UPGRADE?", (250, 140, 40), card_pic_fit, t, bb)
    if u > 0.45:
        nocam(v, lambda: v.text_screen("VS", 540, 520, 104, GOLD, stroke_w=12, scale=pop(t, a + 0.45)))
    k = 0.55
    pose = idle(u)
    expr = blinky(t, "tired", "tired_blink", 3.0, 0.8)
    if ba:   # point up-left at card A
        pose.update(lsh=-0 + 128, lel=-8, rsh=-6, rel=0); expr = "smirk_l"
        pose.update(lsh=118)
    if bb:   # point up-right at card B
        pose.update(rsh=-118, rel=8, lsh=6); expr = "smirk_r"
    M(v, "before", expr, 540, 1235, k, **pose)
    if t > C("l6", 5):
        sticker(v, "COMMENT!", 330, 960, GOLD, fg=(30, 30, 40), size=54, rot_deg=-3, scale=pop(t, C("l6", 5)), stroke=0)
    if t > B("l7"):
        sticker(v, "FOLLOW · DAY 1 ›", 700, 960, (255, 80, 150), size=54, rot_deg=3, scale=pop(t, B("l7")))


def sh_loop(v, t, a, b):
    v.cam(1.04, 540, 980, 8, t)
    sc.stage(v, t)
    confetti(v, t, 40, 1900, 4)
    M(v, "after", "wink", 540, marlo_head_y(1760, 0.8), 0.8, bob=0, lsh=36, lel=-118, rsh=-150, rel=-30)


FN = {"open": sh_open, "tub": sh_tub, "socks": sh_socks, "phone": sh_phone, "chat": sh_chat, "worry": sh_worry, "hud": sh_hud,
      "glow": sh_glow, "fan": sh_fan, "drawer": sh_drawer, "poll": sh_poll, "loop": sh_loop}


def render(t):
    v = View()
    for name, a, b in SHOTS:
        if a <= t < b or (name == SHOTS[-1][0] and t >= a):
            if name.startswith("flash"):
                sh_flash(v, t, a, b, int(name[-1]))
            else:
                FN[name](v, t, a, b)
            break
    return v


def caption_y(t):
    return 1085 if t >= SHOTS[-2][1] - 0.01 else 1290


def post(img, t):
    for name, a, b in SHOTS:
        if name.startswith("flash") and a <= t < b:
            return tint_sepia(img, 0.55)
    return img
