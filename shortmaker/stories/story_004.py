"""Story 004 — "Day 0: The Best Man" with NO glimpse of Marlo's 'after' look anywhere (opening, ending loop, cards, captions, sound).
Opening = the bathtub-cereal gag with the laundry already falling in frame one; the loop returns to the same 'before' bathtub.
"""
import math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
from engine.draw import *  # noqa
from engine import scenery as sc
import story_002v2 as v2
import story_003 as s3
from story_002v2 import M, idle, B, E, C, sticker, pop, hud, nocam, OR, O, OE, OUT, blinky, tint_sepia
from story_002 import draw_card, card_pic_fit

TITLE = "Day 0: The Best Man (no after look)"
CUES = v2.CUES
VOICE = dict(voice="am_adam")
GOLD = (255, 200, 60)

NARRATION = [dict(id="l1", text="Meet Marlo. He's eating cereal in an empty bathtub. With a fork.", gap=0.30, speed=1.2)] + \
            [n for n in s3.NARRATION if n["id"] not in ("l0", "l1")]
HOOK = dict(lines=["BATHTUB", "BREAKFAST"], start=0.0, end=1.9)
DURATION = 66.0
SHOTS, SFX_EVENTS, SECTIONS, DRUMS, FLASHES, WHIPS = [], [], [], [], [], []
BLACK_FROM = 999.0


def setup():
    global DURATION, SHOTS, SFX_EVENTS, SECTIONS, DRUMS, FLASHES
    dur = E("l7") + 1.95 + 0.4
    DURATION = round(dur, 2)
    p0, p1 = B("l2") - 0.05, C("l2", 12) - 0.05
    L = lambda n: B(n) - 0.05
    SHOTS = [
        ("tub", 0.0, L("l1b")), ("socks", L("l1b"), p0), ("phone", p0, p1), ("chat", p1, L("l2b")),
        ("invite", L("l2b"), L("l3")), ("flash0", L("l3"), L("l3b")), ("flash1", L("l3b"), C("l3b", 2)),
        ("flash2", C("l3b", 2), C("l3b", 4)), ("worry", C("l3b", 4), L("l4")), ("hud", L("l4"), C("l4", 9) - 0.05),
        ("glow", C("l4", 9) - 0.05, L("a1")), ("a1", L("a1"), L("a2")), ("a2", L("a2"), L("a3")), ("a3", L("a3"), L("a4")),
        ("a4", L("a4"), L("r1")), ("rehearse", L("r1"), L("l5")), ("fan", L("l5"), C("l5", 8) - 0.05),
        ("drawer", C("l5", 8) - 0.05, L("t1")), ("text", L("t1"), B("l6") - 0.45), ("poll", B("l6") - 0.45, dur - 0.4), ("loop", dur - 0.4, dur),
    ]
    S_ = {n: (a, b) for n, a, b in SHOTS}
    FLASHES = [(0.0, 0.3), (C("l2", 10), 0.35), (C("a2", 12), 0.5), (C("a3", 7), 0.35)]
    ev = [(0.02, "boing", 1.0), (0.17, "splat", 1.0), (0.26, "impact", 0.7), (C("l1", 11), "pop", 0.8), (C("l1", 11) + 0.55, "ding", 0.8)]
    for n, a, b in SHOTS[1:]:
        ev.append((a, "whoosh", 0.5))
    ev += [(C("l1b", 3), "ding", 0.8), (C("l1b", 6), "ding", 0.8), (S_["socks"][0] + 0.3, "scuff", 0.8), (S_["socks"][0] + 0.55, "scuff", 0.8),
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
    DRUMS = [(S_["glow"][0], S_["rehearse"][1]), (S_["tub"][0], S_["phone"][1]), (S_["poll"][0], dur - 0.4)]


# ---------------------------------------------------------------- the opening: bathtub breakfast (Marlo in his Day-0 look only)
def sh_tub4(v, t, a, b, uo=None):
    u = (t - a) if uo is None else uo
    hit = 0.15                                              # laundry is already well in the air in frame one
    shake = 12 * math.exp(-max(0.0, u) * 5) + (7 * math.exp(-(u - hit) * 7) if u > hit else 0)
    v.cam(lerp(1.0, 1.1, clamp(u / max(0.5, b - a))), 540, 1000, shake, t)
    sc.bathroom(v, t)
    expr = "shocked" if hit < u < 1.0 else "flat" if u >= 1.0 else blinky(t, "tired", "tired_blink")
    fork = 0.5 + 0.5 * math.sin(u * 8)
    M(v, "before", expr, 540, 860, 0.74, bob=3 * math.sin(u * 5), lsh=38, lel=-95, rsh=-60 - 40 * fork, rel=-85 + 30 * fork)
    O(v, [(110, 1290), (970, 1290), (1030, 1560), (960, 1800), (120, 1800), (50, 1560)], (255, 255, 255), 7)
    O(v, [(110, 1290), (970, 1290), (990, 1350), (90, 1350)], (230, 238, 240), 6)
    OE(v, 540, 1180, 175, 50, (255, 214, 90), 6)
    OE(v, 540, 1168, 150, 32, (236, 196, 150), 4)
    for q in range(9):
        OE(v, 440 + q * 22, 1164 + 6 * math.sin(q * 2), 10, 7, (200, 140, 60), 3)
    rng = np.random.default_rng(8)
    cols = [(255, 110, 150), (80, 180, 255), (255, 190, 60), (150, 110, 255), (90, 210, 150), (255, 255, 255)]
    for i in range(18):
        t0 = -0.38 + i * 0.03
        if u < t0:
            continue
        kk = u - t0
        x0 = 540 + rng.uniform(-300, 300)
        yy = min(-200 + 1200 * min(1, kk / 0.5) ** 2 * (0.7 + 0.3 * rng.random()), 560 + rng.uniform(0, 340))
        O(v, rot([(x0 - 70, yy - 40), (x0 + 70, yy - 36), (x0 + 60, yy + 50), (x0 - 60, yy + 46)], x0, yy, rng.uniform(-1, 1)), cols[i % 6], 5)
    if u > 1.0:
        O(v, rot([(500, 560), (580, 540), (600, 610), (540, 660), (520, 620)], 540, 590, 0.2), (255, 160, 60), 5)
    if uo is None:
        sticker(v, "DAY 0", 150, 110, (214, 70, 70), size=64, rot_deg=-4, scale=pop(t, a + 0.1))
        t0 = C("l1", 11)                                   # "fork": a cereal piece flies at the mirror
        if t >= t0:
            k = clamp((t - t0) / 0.55)
            x = lerp(600, 810, k); y = lerp(1130, 400, k) - 260 * math.sin(math.pi * k)
            if k < 1:
                OE(v, x, y, 15, 15, (200, 140, 60), 3)
            else:
                v2.sparkle(v, 810, 400, 40 + 20 * math.sin((t - t0) * 20), (255, 255, 255))
                OE(v, 810, 400, 15, 15, (200, 140, 60), 3)
                sticker(v, "BULLSEYE!", 760, 560, (80, 180, 90), size=60, rot_deg=6, scale=pop(t, t0 + 0.55, 0.2))


def sh_loop4(v, t, a, b):
    """Ending loop: back in the 'before' bathtub, just before the laundry falls, so the loop lands on the opening."""
    sh_tub4(v, t, a, b, uo=-0.32 + (t - a) * 0.55)


# ---------------------------------------------------------------- poll card A: a plain denim jacket, nothing like his Day-30 suit
def card_pic_outfit_neutral(v, T, t):
    O(v, [T(0, -150), T(-8, -128), T(8, -118)], (230, 230, 240), 4)
    v.line([T(0, -130), T(-130, -60), T(130, -60), T(0, -130)], 10, (230, 230, 240))
    O(v, [T(-120, -50), T(120, -50), T(190, 40), T(130, 70), T(90, 20), T(86, 190), T(-86, 190), T(-90, 20), T(-130, 70), T(-190, 40)], (74, 124, 196), 6)
    O(v, [T(-52, -50), T(0, 44), T(52, -50), T(0, -22)], (250, 250, 250), 4)
    O(v, [T(-52, -50), T(-96, -34), T(-34, 26), T(0, 44)], (54, 98, 164), 4)
    O(v, [T(52, -50), T(96, -34), T(34, 26), T(0, 44)], (54, 98, 164), 4)
    for sx in (-1, 1):
        O(v, [T(sx * 40, 70), T(sx * 76, 70), T(sx * 76, 112), T(sx * 40, 112)], (54, 98, 164), 4)
    for yy in (70, 112, 154):
        v.circ(*T(0, yy), 7, (240, 240, 250))


def sh_poll4(v, t, a, b):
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
        draw_card(v, lerp(-300, 268, min(1, a_in)), 520 + bob, -5, 0.9 * min(1.0, max(a_in, 0.2)), "A", "NEW|OUTFIT", "NEXT UPGRADE?", (150, 84, 214), card_pic_outfit_neutral, t, ba)
    if b_in > 0:
        draw_card(v, lerp(1380, 812, min(1, b_in)), 520 - bob, 5, 0.9 * min(1.0, max(b_in, 0.2)), "B", "FITNESS|GLOW-UP", "NEXT UPGRADE?", (250, 140, 40), card_pic_fit, t, bb)
    if u > 0.45:
        nocam(v, lambda: v.text_screen("VS", 540, 520, 104, GOLD, stroke_w=12, scale=pop(t, a + 0.45)))
    pose = idle(u)
    expr = blinky(t, "tired", "tired_blink", 3.0, 0.8)
    if ba:
        pose.update(lsh=118, lel=-8, rsh=-6, rel=0); expr = "smirk_l"
    if bb:
        pose.update(rsh=-118, rel=8, lsh=6); expr = "smirk_r"
    M(v, "before", expr, 540, 1235, 0.55, **pose)
    if t > C("l6", 5):
        sticker(v, "COMMENT!", 330, 960, GOLD, fg=(30, 30, 40), size=54, rot_deg=-3, scale=pop(t, C("l6", 5)), stroke=0)
    if t > B("l7"):
        sticker(v, "FOLLOW · DAY 1 ›", 700, 960, (255, 80, 150), size=54, rot_deg=3, scale=pop(t, B("l7")))


FN = {k: f for k, f in {**s3.OLD, **s3.NEW}.items() if k not in ("open",)}
FN.update({"tub": sh_tub4, "poll": sh_poll4, "loop": sh_loop4})


def render(t):
    v = View()
    for name, a, b in SHOTS:
        if a <= t < b or (name == SHOTS[-1][0] and t >= a):
            if name.startswith("flash"):
                v2.sh_flash(v, t, a, b, int(name[-1]))
            else:
                FN[name](v, t, a, b)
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
