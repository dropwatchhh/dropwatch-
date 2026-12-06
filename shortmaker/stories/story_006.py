"""Story 006 — "Day 2: The Count" (boxing won Day 1's vote). Opens on the referee's count (open loop answered at the end),
introduces Dot, an 82-year-old sparring partner (original character), and ends on the A/B choice: A = funny speech, B = heartfelt speech.
Marlo's Day-0 'before' look only; no Day-30 hints. Built with the caption/sticker safe zones from tools/safezone.py.
"""
import math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
from engine.draw import *  # noqa
from engine import scenery as sc
from engine import body, sprites
import story_002v2 as v2
import story_003 as s3
import story_005 as s5
from story_002v2 import M, idle, walk, B, E, C, sticker, pop, nocam, OR, O, OE, OUT, blinky, marlo_head_y
from story_002 import draw_card

TITLE = "Day 2: The Count"
CUES = v2.CUES
VOICE = dict(voice="am_adam")
GOLD = (255, 200, 60)
CAPTION_X, CAPTION_MAXW = 500, 780          # keep captions left of the apps' right-hand buttons

N = lambda i, t, **k: dict(id=i, text=t, **k)
NARRATION = [
    N("e1", "Day two. Marlo is about to lose his first fight. Let's go back three minutes.", gap=0.45, speed=1.2),
    N("e2", "You picked boxing. Twenty eight days until Priya's wedding. He is the best man.", gap=0.15, speed=1.2),
    N("e3", "Round one. The coach says, jump rope. Marlo jumps. The rope wins.", gap=0.15, speed=1.2),
    N("e3b", "Next, the heavy bag. He hits it once. His wrist files a complaint.", gap=0.15, speed=1.2),
    N("e4", "Shadow boxing, in the mirror. His reflection blocks every punch. Then his reflection wins too.", gap=0.15, speed=1.2),
    N("e5", "The speed bag. Punch, bonk. Punch, bonk. He is the one getting punched.", gap=0.15, speed=1.15),
    N("e6", "Then the coach brings his sparring partner. Her name is Dot. She is eighty two.", gap=0.15, speed=1.2),
    N("e7", "Marlo goes easy on her. Dot does not go easy on Marlo.", gap=0.15, speed=1.2),
    N("e7b", "Dot has trained for sixty years. She jumps rope backwards. Blindfolded. Marlo stops trying to look cool.", gap=0.15, speed=1.2),
    N("e8", "Between rounds, the coach says, every fighter needs a walk out speech.", gap=0.15, speed=1.2),
    N("e9", "The best man speech. He has not written a word. So he writes it on his gym towel.", gap=0.15, speed=1.2),
    N("m1", "Priya, I would take a punch for you. I did. Today. Several.", gap=0.2, speed=1.1, voice_name="am_michael"),
    N("e10", "Dot reads it. She cries. Then she knocks him down.", gap=0.2, speed=1.2),
    N("e11", "Eight. Nine. Marlo gets up. Barely.", gap=0.15, speed=1.1),
    N("e11b", "The crowd goes wild. The crowd is three people and a janitor.", gap=0.15, speed=1.2),
    N("tp", "Can't wait to hear your speech!", gap=0.2, speed=1.0, voice_name="af_heart"),
    N("e12", "Marlo drops his ice pack.", gap=0.15, speed=1.15),
    N("e12b", "Twenty eight days left. And now he has a speech to write.", gap=0.15, speed=1.15),
    N("e13", "You decide Marlo's speech. Comment letter A, for funny. Or letter B, for heartfelt.", gap=0.3, speed=1.12),
    N("e14", "Follow to see the winner.", gap=0.38, speed=1.15),
]
TXT = {n["id"]: n["text"].split() for n in NARRATION}
HOOK = dict(lines=["GET UP,", "MARLO"], start=0.0, end=1.9)
DURATION = 66.0
SHOTS, SFX_EVENTS, SECTIONS, DRUMS, FLASHES, WHIPS = [], [], [], [], [], []
BLACK_FROM = 999.0


def CW(l, word, nth=0):
    hits = [i for i, x in enumerate(TXT[l]) if word.lower() in x.lower()]
    return C(l, hits[min(nth, len(hits) - 1)])


def setup():
    global DURATION, SHOTS, SFX_EVENTS, SECTIONS, DRUMS, FLASHES, WHIPS
    dur = E("e14") + 1.95 + 0.4
    DURATION = round(dur, 2)
    L = lambda n: B(n) - 0.05
    up = CW("e11", "Marlo")
    SHOTS = [
        ("count", 0.0, L("e2")), ("recap", L("e2"), L("e3")), ("rope", L("e3"), L("e3b")), ("heavy", L("e3b"), L("e4")), ("mirror", L("e4"), L("e5")),
        ("speed", L("e5"), L("e6")), ("dot", L("e6"), L("e7")), ("spar", L("e7"), L("e7b")), ("dotrope", L("e7b"), L("e8")), ("corner", L("e8"), L("e9")),
        ("towel", L("e9"), L("e10")), ("ko", L("e10"), L("e11")), ("count2", L("e11"), up - 0.05), ("getup", up - 0.05, L("e11b")), ("crowd", L("e11b"), L("tp")),
        ("text", L("tp"), L("e12")), ("ice", L("e12"), L("e12b")), ("plan", L("e12b"), B("e13") - 0.45), ("poll", B("e13") - 0.45, dur - 0.4), ("loop", dur - 0.4, dur),
    ]
    S_ = {n: (a, b) for n, a, b in SHOTS}
    rw = CW("e1", "back")
    WHIPS = [(S_["recap"][0], 0.12)]
    FLASHES = [(0.0, 0.35), (CW("e4", "wins"), 0.35), (CW("e7", "not"), 0.4), (CW("e10", "knocks"), 0.5)]
    ev = [(0.0, "ding", 1.0), (0.05, "impact", 0.9), (0.12, "gasp", 0.9), (0.2, "cheer", 0.7), (0.9, "impact", 0.6),
          (rw, "scratch", 0.9)]
    for n, a, b in SHOTS[1:]:
        ev.append((a, "whoosh", 0.45))
    ev += [(CW("e2", "boxing"), "ding", 0.9), (CW("e2", "Twenty"), "pop", 0.8), (CW("e2", "best"), "pop", 0.8),
           (S_["rope"][0] + 0.2, "whistle", 0.6), (CW("e3", "jumps"), "boing", 0.7), (CW("e3", "wins"), "womp", 0.8), (CW("e3", "wins"), "impact", 0.6),
           (CW("e3b", "hits"), "impact", 0.9), (CW("e3b", "wrist"), "gasp", 0.7), (CW("e3b", "complaint"), "type", 0.6),
           (CW("e7b", "sixty"), "ding", 0.7), (CW("e7b", "backwards"), "whirr", 0.6), (CW("e7b", "Blindfolded"), "pop", 0.8), (CW("e7b", "stops"), "womp", 0.7),
           (CW("e11b", "wild"), "cheer", 0.9), (CW("e11b", "janitor"), "scuff", 0.7), (CW("e11b", "janitor") + 0.1, "boing", 0.5),
           (CW("e12b", "Twenty"), "tick", 0.6), (CW("e12b", "speech"), "riser", 0.5),
           (CW("e4", "blocks"), "bonk", 0.7), (CW("e4", "wins"), "impact", 0.9), (CW("e4", "wins") + 0.1, "gasp", 0.6),
           (CW("e5", "bonk", 0), "bonk", 1.0), (CW("e5", "bonk", 1), "bonk", 1.0), (CW("e5", "punched"), "bonk", 1.0), (CW("e5", "punched") + 0.25, "boing", 0.6),
           (S_["dot"][0] + 0.2, "swoosh_up", 0.6), (CW("e6", "Dot"), "ding", 0.9), (CW("e6", "eighty"), "pop", 0.9), (CW("e6", "eighty") + 0.2, "cheer", 0.6),
           (CW("e7", "easy", 0), "tick", 0.5), (CW("e7", "not"), "impact", 0.8), (CW("e7", "not") + 0.15, "impact", 0.9), (CW("e7", "not") + 0.3, "impact", 1.0),
           (S_["corner"][0] + 0.2, "ding", 0.8), (CW("e8", "speech"), "womp", 0.7),
           (CW("e9", "towel"), "scuff", 0.7), (S_["towel"][0] + 1.2, "type", 0.5),
           (CW("e10", "cries"), "heart", 0.8), (CW("e10", "knocks"), "impact", 1.0), (CW("e10", "knocks") + 0.05, "swoosh_up", 0.7), (CW("e10", "down"), "impact", 0.8),
           (CW("e11", "Eight"), "ding", 0.8), (CW("e11", "Nine"), "ding", 0.8), (up, "riser", 0.6), (CW("e11", "Barely"), "cheer", 0.8),
           (S_["text"][0] + 0.1, "ding", 0.9), (CW("tp", "speech"), "heart", 0.7),
           (CW("e12", "drops"), "splat", 0.9), (CW("e12", "ice"), "gasp", 0.7),
           (B("e13") - 0.62, "swoosh_up", 0.55), (S_["poll"][0] + 0.12, "pop", 0.8), (S_["poll"][0] + 0.42, "pop", 0.8),
           (CW("e13", "funny"), "ding", 0.9), (CW("e13", "heartfelt"), "ding", 0.9), (B("e14") + 0.12, "pop", 0.45), (dur - 0.4, "swoosh_up", 0.7)]
    SFX_EVENTS = sorted(ev)
    SECTIONS = [(S_["count"][0], S_["speed"][1], -1.0, "bright"), (S_["dot"][0], S_["ko"][1], 1.0, "bright"),
                (S_["count2"][0], S_["getup"][1], -3.0, "bright"), (S_["text"][0], S_["ice"][1], -6.0, "sad"), (S_["poll"][0], dur, 3.0, "bright")]
    DRUMS = [(S_["recap"][0], S_["speed"][1]), (S_["dot"][0], S_["ko"][1]), (S_["poll"][0], dur - 0.4)]


# ---------------------------------------------------------------- characters (story-local)
def dot(v, x, y, t, k=1.0, lsh=20, rsh=-20, bob=0.0, crying=False, bow=0.0):
    """Dot, 82: original sparring partner. (x, y) = feet centre. Pink tracksuit, grey bun, round glasses, red headband, red gloves."""
    y += bob
    hy = y - 640 * k + 60 * bow * k
    hx = x + 30 * bow * k
    for sg in (-1, 1):                                                              # legs
        O(v, [(x + sg * 14 * k, y - 300 * k), (x + sg * 70 * k, y - 300 * k), (x + sg * 64 * k, y - 20 * k), (x + sg * 20 * k, y - 20 * k)], (240, 120, 170), 5)
        OE(v, x + sg * 44 * k, y - 10 * k, 46 * k, 20 * k, (250, 250, 250), 5)
    O(v, [(x - 90 * k, hy + 110 * k), (x + 90 * k, hy + 110 * k), (x + 84 * k, y - 290 * k), (x - 84 * k, y - 290 * k)], (240, 120, 170), 6)   # jacket
    v.line([(x, hy + 120 * k), (x, y - 300 * k)], 5, (255, 255, 255))
    for sg, ang in ((-1, lsh), (1, rsh)):                                           # arms + gloves
        sx, sy = x + sg * 86 * k, hy + 140 * k
        a = math.radians(ang)
        hx2, hy2 = sx - math.sin(a) * 200 * k, sy + math.cos(a) * 200 * k
        v.line([(sx, sy), (hx2, hy2)], int(34 * k), (240, 120, 170))
        OE(v, hx2, hy2, 42 * k, 40 * k, (220, 50, 60), 5)
    OE(v, hx, hy, 74 * k, 82 * k, (236, 196, 166), 6)                               # head
    OE(v, hx, hy - 86 * k, 46 * k, 38 * k, (200, 200, 210), 5)                      # bun
    O(v, [(hx - 76 * k, hy - 46 * k), (hx + 76 * k, hy - 46 * k), (hx + 72 * k, hy - 20 * k), (hx - 72 * k, hy - 20 * k)], (220, 50, 60), 4)   # headband
    for sg in (-1, 1):
        v.circ(hx + sg * 28 * k, hy + 6 * k, 22 * k, (255, 255, 255), OUT, 4)       # glasses
        v.circ(hx + sg * 28 * k, hy + 8 * k, 6 * k, (30, 30, 40))
    v.line([(hx - 6 * k, hy + 8 * k), (hx + 6 * k, hy + 8 * k)], 4, OUT)
    v.line([(hx - 24 * k, hy + 44 * k), (hx, hy + 52 * k), (hx + 24 * k, hy + 44 * k)], 4, (120, 60, 60))   # smile
    if crying:
        for sg in (-1, 1):
            dy = ((t * 2.5 + (sg + 1) * 0.3) % 1) * 90 * k
            OE(v, hx + sg * 30 * k, hy + 40 * k + dy, 8 * k, 12 * k, (120, 190, 255), 2)


def coach(v, x, y, t, k=1.0):
    """silhouette coach with whistle (no voice; speech bubbles only)"""
    st = math.sin(t * 3)
    for sg in (-1, 1):
        v.line([(x + sg * 30 * k, y - 330 * k), (x + sg * 34 * k, y)], int(36 * k), (30, 34, 50))
    O(v, [(x - 100 * k, y - 640 * k), (x + 100 * k, y - 640 * k), (x + 80 * k, y - 320 * k), (x - 80 * k, y - 320 * k)], (40, 46, 70), 5)
    OE(v, x, y - 730 * k, 64 * k, 72 * k, (40, 46, 70), 5)
    OR(v, x - 70 * k, y - 800 * k, x + 70 * k, y - 760 * k, (230, 60, 70), 8, 4)   # cap
    v.line([(x - 40 * k, y - 680 * k), (x + 10 * k, y - 600 * k)], 4, (255, 255, 255))
    OE(v, x + 14 * k, y - 596 * k, 14 * k, 10 * k, (220, 220, 230), 3)             # whistle
    v.line([(x + 100 * k, y - 600 * k), (x + 150 * k + 10 * st, y - 470 * k)], int(30 * k), (40, 46, 70))


def ref_glove(v, t, t0, label):
    """the referee's glove slamming down with a number"""
    k = clamp((t - t0) / 0.18)
    if t < t0:
        return
    y = lerp(-200, 520, ease_out(k))
    O(v, [(620, y - 260), (780, y - 260), (800, y), (600, y)], (250, 250, 255), 6)
    OE(v, 570, y - 10, 40, 60, (250, 250, 255), 5)                               # thumb
    for q in range(3):
        v.line([(650 + q * 50, y - 230), (650 + q * 50, y - 40)], 4, (210, 210, 225))
    OR(v, 560, y - 20, 840, y + 90, (250, 250, 255), 30, 6)
    sticker(v, label, 540, 760, (214, 70, 70), size=170, rot_deg=-6, scale=pop(t, t0 + 0.05, 0.2))


def arena_pov(v, t, expr, stars=True):
    sc.gradient_bg(v, (40, 20, 50), (20, 14, 40))
    for i, x in enumerate((180, 540, 900)):                                         # arena lights
        OE(v, x, 360, 70, 70, (255, 250, 220), 6)
        v.circ(x, 360, 40, (255, 255, 255))
    v.line([(-20, 1000), (1100, 940)], 16, (230, 60, 70))                          # ropes seen from the mat
    v.line([(-20, 1100), (1100, 1060)], 16, (240, 240, 250))
    X, Y = v.P(540, 1380)
    sprites.place(v, sprites.load("head", "before", expr, v2.CACHE), "head", X, Y, 1.05 * v.zoom, 2)
    if stars:
        for i in range(5):
            ang = t * 4 + i * 2 * math.pi / 5
            v2.sparkle(v, 540 + 200 * math.cos(ang), 1130 + 50 * math.sin(ang), 26, GOLD)


# ---------------------------------------------------------------- shots
def sh_count(v, t, a, b, uo=None):
    u = (t - a) if uo is None else uo
    v.cam(lerp(1.08, 1.0, clamp(u / 0.4)), 540, 960, 14 * math.exp(-max(0.0, u) * 6), t)
    arena_pov(v, t, "shocked" if u < 1.0 else blinky(t, "flat", "tired_blink"))
    if uo is None:
        ref_glove(v, t, a - 0.1, "8!")
        rw = CW("e1", "back")
        if t > rw:
            sticker(v, "3 MINUTES EARLIER", 520, 1000, (60, 90, 170), size=70, rot_deg=-3, scale=pop(t, rw))
            for q in range(3):                                                      # rewind arrows
                x = 300 + q * 120 - ((t - rw) * 300) % 120
                O(v, [(x, 1140), (x + 60, 1100), (x + 60, 1180)], (255, 255, 255), 4)
        sticker(v, "DAY 2", 200, 330, (214, 70, 70), size=60, rot_deg=-4, scale=pop(t, a + 1.9))
    else:
        ref_glove(v, t, t - 1.0, "8!")


def sh_loop6(v, t, a, b):
    sh_count(v, t, a, b, uo=-0.2 + (t - a) * 0.5)


def sh_recap(v, t, a, b):
    u = t - a
    v.cam(lerp(1.0, 1.08, u / (b - a)), 540, 960, 0, t)
    s5.ringbg(v, t)
    k = 0.74
    pose = idle(u); pose.update(lsh=60, lel=-120, rsh=-60, rel=120)
    hy = marlo_head_y(1760, k)
    M(v, "before", "determined", 540, hy, k, **pose)
    for side, sh, el in (("L", 60, -120), ("R", -60, 120)):
        hx, hy2 = body.hand_pos(540, hy, k, side, sh, el, pose["bob"])
        OE(v, hx, hy2, 42, 38, (220, 50, 60), 5)
    sticker(v, "YOU PICKED: BOXING", 520, 300, GOLD, fg=(30, 30, 40), size=62, rot_deg=-3, scale=pop(t, CW("e2", "boxing")), stroke=0)
    sticker(v, "28 DAYS LEFT", 330, 470, (214, 70, 70), size=60, rot_deg=-4, scale=pop(t, CW("e2", "Twenty")))
    sticker(v, "BEST MAN", 720, 560, (120, 90, 200), size=56, rot_deg=4, scale=pop(t, CW("e2", "best")))


def sh_rope(v, t, a, b):
    u = t - a
    w = CW("e3", "wins")
    v.cam(1.0, 540, 960, 8 * math.exp(-(t - w) * 6) if t > w else 0, t)
    s5.gymbg(v, t)
    coach(v, 900, 1760, t, 0.8)
    s3.bubble(v, "Jump rope!", 760, 380, 54, pop(t, a + 0.2))
    k = 0.72
    hy = marlo_head_y(1760, k)
    if t < w:
        j = abs(math.sin(u * 7))
        pose = dict(bob=-60 * j, lsh=40, lel=-30, rsh=-40, rel=30, llift=20 * j, rlift=20 * j)
        M(v, "before", "determined", 420, hy, k, **pose)
        ang = u * 7
        ry = hy + (1 - math.cos(ang)) * 500 * k - 120 * k - 60 * j
        v.line([(420 - 170 * k, hy + 300 * k - 60 * j), (420, ry), (420 + 170 * k, hy + 300 * k - 60 * j)], 6, (60, 200, 120))
    else:
        M(v, "before", "shocked", 420, hy, k, lsh=10, lel=0, rsh=-10, rel=0)
        for q in range(6):                                                          # wrapped like a parcel
            yy = hy + 120 * k + q * 140 * k
            v.line([(420 - 190 * k, yy), (420 + 190 * k, yy + 40 * k)], 8, (60, 200, 120))
        sticker(v, "ROPE: 1  MARLO: 0", 520, 520, (214, 70, 70), size=60, rot_deg=-3, scale=pop(t, w))
    sticker(v, "ROUND 1", 190, 280, (255, 190, 40), fg=(30, 30, 40), size=56, rot_deg=-4, scale=pop(t, a + 0.1), stroke=0)


def sh_mirror(v, t, a, b):
    u = t - a
    w = CW("e4", "wins")
    v.cam(1.0, 540, 960, 10 * math.exp(-(t - w) * 6) if t > w else 0, t)
    s5.gymbg(v, t)
    OR(v, 560, 300, 1000, 1640, (214, 236, 246), 16, 8)                              # mirror
    k = 0.62
    hy = marlo_head_y(1700, k)
    jab = math.sin(u * 9)
    if t < w:
        M(v, "before", "determined", 330, hy, k, lsh=40, lel=-120, rsh=-80 - 30 * jab, rel=60)
        M(v, "before", "smirk_r", 780, hy, k, lsh=80 + 30 * jab, lel=-60, rsh=-40, rel=120)     # reflection blocks
        if t > CW("e4", "blocks"):
            sticker(v, "BLOCKED", 780, 420, (80, 90, 170), size=56, rot_deg=4, scale=pop(t, CW("e4", "blocks")))
    else:
        dt = t - w
        M(v, "before", "shocked", 330 - 120 * (1 - math.exp(-dt * 5)), hy, k, lsh=150, lel=0, rsh=-150, rel=0)
        M(v, "before", "smirk_r", 780, hy, k, lsh=-60, lel=-20, rsh=-170, rel=0)
        sticker(v, "REFLECTION WINS", 520, 420, (214, 70, 70), size=64, rot_deg=-4, scale=pop(t, w))


def sh_speed(v, t, a, b):
    u = t - a
    hits = [CW("e5", "bonk", 0), CW("e5", "bonk", 1), CW("e5", "punched")]
    last = max([h for h in hits if h <= t], default=None)
    v.cam(1.05, 540, 960, 10 * math.exp(-(t - last) * 8) if last else 0, t)
    s5.gymbg(v, t)
    O(v, [(300, 330), (780, 330), (760, 370), (320, 370)], (110, 70, 40), 6)             # platform
    k = 0.74
    hy = marlo_head_y(1760, k)
    swing = math.sin(u * 14)
    bx = 540 + 60 * swing
    by = 470 + (40 * math.exp(-(t - last) * 6) if last else 0)
    if last and t - last < 0.25:
        by = lerp(hy - 20, 470, (t - last) / 0.25)
    v.line([(540, 370), (bx, by - 40)], 8, (90, 60, 40))
    OE(v, bx, by, 70, 90, (200, 60, 60), 6)
    M(v, "before", "shocked" if last and t - last < 0.6 else "determined", 540, hy, k, lsh=60 + 30 * swing, lel=-120, rsh=-60 + 30 * swing, rel=120)
    for i, h in enumerate(hits):
        if t > h:
            sticker(v, "BONK" if i < 2 else "BONK!!", [300, 760, 540][i], [420, 470, 1000][i], (255, 120, 40), size=[70, 80, 110][i], rot_deg=[-6, 6, -3][i], scale=pop(t, h, 0.18))


def sh_dot(v, t, a, b):
    u = t - a
    v.cam(lerp(1.0, 1.06, u / (b - a)), 540, 960, 0, t)
    s5.ringbg(v, t)
    coach(v, 140, 1760, t, 0.7)
    din = ease_out(clamp(u / 0.8))
    dot(v, lerp(1200, 760, din), 1700, t, 0.95, lsh=30, rsh=-30, bow=clamp((t - CW("e6", "eighty")) / 0.3) * (1 if t < CW("e6", "eighty") + 1.2 else 0))
    k = 0.74
    M(v, "before", "smirk_l" if t < CW("e6", "Dot") else "shocked", 360, marlo_head_y(1760, k), k, **idle(u))
    if t > CW("e6", "Dot"):
        sticker(v, "DOT", 760, 380, (240, 120, 170), size=90, rot_deg=4, scale=pop(t, CW("e6", "Dot")))
    if t > CW("e6", "eighty"):
        sticker(v, "AGE: 82", 760, 540, GOLD, fg=(30, 30, 40), size=62, rot_deg=-3, scale=pop(t, CW("e6", "eighty")), stroke=0)


def sh_spar(v, t, a, b):
    u = t - a
    nt = CW("e7", "not")
    v.cam(1.0, 540, 960, 12 * math.exp(-(t - nt) * 5) if t > nt else 0, t)
    s5.ringbg(v, t)
    k = 0.74
    hy = marlo_head_y(1760, k)
    if t < nt:
        tap = math.sin(u * 3)
        M(v, "before", "smirk_r", 380, hy, k, lsh=60, lel=-120, rsh=-90 - 10 * tap, rel=40)
        dot(v, 760, 1700, t, 0.95, lsh=40, rsh=-40)
        sticker(v, "TAP.", 560, 420, (110, 160, 200), size=56, rot_deg=4, scale=pop(t, CW("e7", "easy", 0)))
    else:
        dt = t - nt
        f = math.sin(dt * 30)
        dot(v, 720, 1700, t, 0.95, lsh=60 + 60 * f, rsh=-60 + 60 * f)
        M(v, "before", "shocked", 380 - 140 * (1 - math.exp(-dt * 4)), hy, k, lsh=150, lel=0, rsh=-150, rel=0, bob=-20 * abs(f))
        sticker(v, "FLURRY!", 700, 420, (214, 70, 70), size=96, rot_deg=6, scale=pop(t, nt, 0.2))
        sticker(v, "UNDEFEATED SINCE 1961", 520, 600, (60, 90, 170), size=50, rot_deg=-2, scale=pop(t, nt + 0.6))


def sh_corner(v, t, a, b):
    u = t - a
    v.cam(lerp(1.0, 1.08, u / (b - a)), 540, 980, 0, t)
    s5.ringbg(v, t)
    OR(v, 380, 1460, 700, 1520, (110, 70, 40), 10, 6)                                  # stool
    k = 0.74
    M(v, "before", "tired" if t < CW("e8", "speech") else "shocked", 540, marlo_head_y(1760, k) + 120, k, **idle(u))
    coach(v, 900, 1760, t, 0.85)
    s3.bubble(v, "Every fighter needs", 560, 340, 50, pop(t, a + 0.25))
    s3.bubble(v, "a walkout speech!", 560, 430, 50, pop(t, a + 0.45))
    if t > CW("e8", "speech"):
        sticker(v, "SPEECH?!", 330, 600, (214, 70, 70), size=90, rot_deg=-6, scale=pop(t, CW("e8", "speech"), 0.2))


def sh_towel(v, t, a, b):
    u = t - a
    v.cam(1.0, 540, 960, 0, t)
    s5.ringbg(v, t)
    k = 0.62
    hy = marlo_head_y(1800, k) + 100
    M(v, "before", "determined" if t < B("m1") else blinky(t, "excited", "excited"), 380, hy, k, lsh=70, lel=-105, rsh=-70, rel=105)
    O(v, rot([(560, 380), (960, 400), (940, 1180), (540, 1160)], 750, 780, -0.03), (250, 250, 255), 7)   # towel
    for q in range(9):
        v.line([(560 + q * 44, 1170), (560 + q * 44, 1210)], 6, (200, 200, 220))
    lines = ["Priya, I would", "take a punch", "for you.", "I did. Today.", "Several."]
    start = B("m1")
    shown = 0 if t < start else min(len(lines), 1 + int((t - start) / max(0.3, (E("m1") - start) / len(lines))))
    if t < start:
        sticker(v, "BEST MAN SPEECH", 520, 300, GOLD, fg=(30, 30, 40), size=58, rot_deg=-3, scale=pop(t, CW("e9", "best")), stroke=0)
        if t > CW("e9", "word"):
            sticker(v, "WORDS WRITTEN: 0", 520, 1300, (80, 90, 170), size=54, rot_deg=-2, scale=pop(t, CW("e9", "word")))
    for i in range(shown):
        sc.wtext(v, lines[i], 750, 480 + i * 130, 54, (40, 40, 70), (255, 255, 255), 0)


def sh_ko(v, t, a, b):
    u = t - a
    kn = CW("e10", "knocks")
    v.cam(1.0, 540, 960, 14 * math.exp(-(t - kn) * 5) if t > kn else 0, t)
    s5.ringbg(v, t)
    k = 0.74
    hy = marlo_head_y(1760, k)
    cry = t > CW("e10", "cries")
    if t < kn:
        dot(v, 720, 1700, t, 0.95, lsh=70, rsh=-70, crying=cry)
        O(v, [(560, 900), (720, 910), (712, 1040), (552, 1030)], (250, 250, 255), 5)          # the towel she reads
        M(v, "before", "excited" if not cry else "smirk_r", 340, hy, k, **idle(u))
        if cry:
            sticker(v, "AWW", 720, 420, (240, 120, 170), size=90, rot_deg=4, scale=pop(t, CW("e10", "cries")))
    else:
        dt = t - kn
        dot(v, 700, 1700, t, 0.95, lsh=20, rsh=-175 if dt < 0.6 else -40)                   # uppercut
        y = hy - 600 * math.sin(math.pi * clamp(dt / 0.7)) if dt < 0.7 else hy + 400 * clamp((dt - 0.7) / 0.2)
        M(v, "before", "shocked", 340 - 200 * clamp(dt / 0.7), y, k, lsh=160, lel=0, rsh=-160, rel=0, lhip=30, rhip=-30)
        sticker(v, "UPPERCUT", 540, 420, (214, 70, 70), size=110, rot_deg=-5, scale=pop(t, kn, 0.2))


def sh_count2(v, t, a, b):
    v.cam(1.0, 540, 960, 0, t)
    arena_pov(v, t, blinky(t, "flat", "tired_blink"))
    ref_glove(v, t, CW("e11", "Eight") - 0.15, "8!")
    if t > CW("e11", "Nine") - 0.15:
        ref_glove(v, t, CW("e11", "Nine") - 0.15, "9!")


def sh_getup(v, t, a, b):
    u = t - a
    v.cam(1.0, 540, 960, 0, t)
    s5.ringbg(v, t)
    k = 0.74
    rise = ease_out(clamp(u / 1.2))
    wob = math.sin(u * 12)
    M(v, "before", "determined" if rise < 1 else "excited", 540, marlo_head_y(1760, k), k, bob=320 * (1 - rise) + 6 * wob,
      lsh=150 * (1 - rise) + 20 * wob, lel=-20, rsh=-150 * (1 - rise) - 20 * wob, rel=20, lhip=14 * wob, rhip=-14 * wob)
    if t > CW("e11", "Barely"):
        sticker(v, "BARELY", 540, 420, (80, 180, 90), size=110, rot_deg=-4, scale=pop(t, CW("e11", "Barely"), 0.2))
        for i in range(8):
            v2.sparkle(v, 140 + i * 110, 300 + 40 * math.sin(t * 6 + i), 20, GOLD)


def sh_text(v, t, a, b):
    v.cam(1.0, 540, 960, 0, t)
    sc.gradient_bg(v, (30, 34, 56), (60, 64, 100))
    def f():
        OR(v, 140, 260, 900, 1440, (24, 26, 36), 70, 9)
        OR(v, 170, 310, 870, 1400, (236, 240, 248), 40, 5)
        v.text_screen("Priya", 520, 370, 70, (40, 40, 60), stroke_w=0)
        kk = pop(t, a + 0.15, 0.3)
        OR(v, 200, 480, 200 + 600 * min(kk, 1), 680, (150, 84, 214), 40, 5)
        if kk > 0.8:
            v.text_screen("Can't wait to hear", 500, 550, 50, (255, 255, 255), stroke_w=0)
            v.text_screen("your speech!", 500, 620, 50, (255, 255, 255), stroke_w=0)
        h = pop(t, CW("tp", "speech"), 0.3)
        if h > 0:
            s3.heart(v, 760, 760 - 40 * clamp((t - CW("tp", "speech")) / 1.2), 40 * h)
    nocam(v, f)


def sh_ice(v, t, a, b):
    u = t - a
    dr = CW("e12", "drops")
    v.cam(lerp(1.0, 1.1, clamp(u / (b - a))), 540, 980, 8 * math.exp(-(t - dr) * 6) if t > dr else 0, t)
    s5.ringbg(v, t)
    OR(v, 380, 1460, 700, 1520, (110, 70, 40), 10, 6)
    k = 0.74
    hy = marlo_head_y(1760, k) + 120
    M(v, "before", "shocked" if t > dr else "tired", 540, hy, k, lsh=40, lel=-150 if t < dr else -20, rsh=-60, rel=60)
    if t < dr:
        OR(v, 470, hy - 150, 590, hy - 70, (150, 210, 255), 20, 5)                  # ice pack on his head
    else:
        dt = t - dr
        yy = min(hy - 110 + 1400 * dt * dt, 1640)
        OR(v, 620, yy - 40, 740, yy + 40, (150, 210, 255), 20, 5)
        sticker(v, "PANIC", 540, 420, (214, 70, 70), size=110, rot_deg=5, scale=pop(t, dr, 0.2))


def card_pic_funny(v, T, t):
    OE(v, *T(0, -10), 120, 120, (255, 210, 70), 6)
    for sg in (-1, 1):
        v.line([T(sg * 50 - 22, -50), T(sg * 50, -66), T(sg * 50 + 22, -50)], 8, OUT)
    O(v, [T(-70, 20), T(70, 20), T(40, 80), T(-40, 80)], (120, 40, 50), 5)
    O(v, [T(150, -120), T(176, -90), T(150, -60), T(124, -90)], (80, 180, 255), 3)
    v.circ(*T(-160, 90), 22, (110, 110, 130), OUT, 4)                                # microphone
    v.line([T(-160, 112), T(-160, 180)], 10, (80, 80, 100))


def card_pic_heart(v, T, t):
    s = 1 + 0.06 * math.sin(t * 6)
    O(v, [T(0, 110 * s), T(-130 * s, -10), T(-120 * s, -90 * s), T(-60 * s, -120 * s), T(0, -80 * s), T(60 * s, -120 * s), T(120 * s, -90 * s), T(130 * s, -10)], (230, 60, 90), 6)
    O(v, [T(-170, 90), T(-90, 90), T(-90, 150), T(-170, 150)], (250, 250, 240), 4)    # letter
    v.line([T(-170, 90), T(-130, 122), T(-90, 90)], 4, OUT)


def sh_poll6(v, t, a, b):
    u = t - a
    v.cam(1.0, 540, 960, 0, t)
    s5.ringbg(v, t)
    a_in, b_in = ease_back((u - 0.1) / 0.35), ease_back((u - 0.35) / 0.35)
    ta = (CW("e13", "funny"), CW("e13", "funny") + 1.5)
    tb = (CW("e13", "heartfelt"), CW("e13", "heartfelt") + 1.6)
    ba = 1.0 if ta[0] - 0.1 <= t < ta[1] else 0.0
    bb = 1.0 if tb[0] - 0.1 <= t < tb[1] else 0.0
    bob = 6 * math.sin(t * 2.4)
    if a_in > 0:
        draw_card(v, lerp(-300, 268, min(1, a_in)), 560 + bob, -5, 0.85 * min(1.0, max(a_in, 0.2)), "A", "FUNNY|SPEECH", "MARLO'S SPEECH?", (255, 170, 40), card_pic_funny, t, ba)
    if b_in > 0:
        draw_card(v, lerp(1380, 780, min(1, b_in)), 560 - bob, 5, 0.85 * min(1.0, max(b_in, 0.2)), "B", "HEARTFELT|SPEECH", "MARLO'S SPEECH?", (230, 60, 90), card_pic_heart, t, bb)
    if u > 0.45:
        nocam(v, lambda: v.text_screen("VS", 524, 560, 100, GOLD, stroke_w=12, scale=pop(t, a + 0.45)))
    pose = idle(u)
    expr = blinky(t, "tired", "tired_blink", 3.0, 0.8)
    if ba:
        pose.update(lsh=118, lel=-8, rsh=-6, rel=0); expr = "smirk_l"
    if bb:
        pose.update(rsh=-118, rel=8, lsh=6); expr = "smirk_r"
    M(v, "before", expr, 520, 1235, 0.55, **pose)
    if t > CW("e13", "Comment"):
        sticker(v, "COMMENT!", 300, 960, GOLD, fg=(30, 30, 40), size=54, rot_deg=-3, scale=pop(t, CW("e13", "Comment")), stroke=0)
    if t > B("e14"):
        sticker(v, "FOLLOW · DAY 3 ›", 660, 960, (255, 80, 150), size=54, rot_deg=3, scale=pop(t, B("e14")))


def sh_heavy(v, t, a, b):
    u = t - a
    hit = CW("e3b", "hits")
    v.cam(1.0, 540, 960, 10 * math.exp(-(t - hit) * 6) if t > hit else 0, t)
    s5.gymbg(v, t)
    ang = 0.25 * math.exp(-(t - hit) * 2) * math.sin((t - hit) * 6) if t > hit else 0.02 * math.sin(t * 2)
    s5.bag(v, 720, 120, ang)
    k = 0.74
    hy = marlo_head_y(1760, k)
    if t < hit:
        pose = idle(u); pose.update(rsh=-40 - 60 * clamp((t - hit + 0.4) / 0.4), rel=-20)
        expr = "determined"
    else:
        sh_ = math.sin((t - hit) * 30) * math.exp(-(t - hit) * 2)
        pose = dict(lsh=20, lel=-140, rsh=-20 + 20 * sh_, rel=60, bob=4 * sh_)
        expr = "shocked" if t < CW("e3b", "wrist") + 0.6 else "worried"
    M(v, "before", expr, 400, hy, k, **pose)
    hx, hy2 = body.hand_pos(400, hy, k, "R", pose["rsh"], pose["rel"], pose.get("bob", 0))
    OE(v, hx, hy2, 40, 36, (220, 50, 60), 5)
    if t > CW("e3b", "wrist"):
        sticker(v, "WRIST: OUCH", 330, 420, (214, 70, 70), size=70, rot_deg=-5, scale=pop(t, CW("e3b", "wrist")))
    if t > CW("e3b", "complaint"):
        sticker(v, "COMPLAINT FILED", 520, 1380, (80, 90, 170), size=56, rot_deg=3, scale=pop(t, CW("e3b", "complaint")))


def sh_dotrope(v, t, a, b):
    u = t - a
    v.cam(1.0, 540, 960, 0, t)
    s5.ringbg(v, t)
    j = abs(math.sin(u * 10))
    dot(v, 720, 1700, t, 0.9, lsh=50, rsh=-50, bob=-70 * j)
    ry = 1700 - 70 * j - (1 + math.cos(u * 10)) * 330
    v.line([(560, 1450 - 70 * j), (720, ry), (880, 1450 - 70 * j)], 6, (60, 200, 120))
    if t > CW("e7b", "Blindfolded"):
        O(v, [(720 - 80, 1700 - 600 - 70 * j), (720 + 80, 1700 - 600 - 70 * j), (720 + 80, 1700 - 560 - 70 * j), (720 - 80, 1700 - 560 - 70 * j)], (30, 30, 40), 4)
    k = 0.74
    cool = t < CW("e7b", "stops")
    M(v, "before", "smirk_r" if cool else "flat", 300, marlo_head_y(1760, k), k, **(dict(lsh=120, lel=-150, rsh=-30, rel=20) if cool else idle(u)))
    sticker(v, "60 YEARS", 760, 380, GOLD, fg=(30, 30, 40), size=62, rot_deg=4, scale=pop(t, CW("e7b", "sixty")), stroke=0)
    if t > CW("e7b", "backwards"):
        sticker(v, "BACKWARDS", 700, 530, (60, 90, 170), size=56, rot_deg=-3, scale=pop(t, CW("e7b", "backwards")))
    if t > CW("e7b", "Blindfolded"):
        sticker(v, "BLINDFOLDED", 680, 660, (214, 70, 70), size=56, rot_deg=3, scale=pop(t, CW("e7b", "Blindfolded")))


def sh_crowd(v, t, a, b):
    u = t - a
    v.cam(1.0, 540, 960, 0, t)
    s5.ringbg(v, t)
    for i, (x, c) in enumerate(((220, (255, 130, 110)), (420, (110, 200, 150)), (620, (110, 160, 255)))):
        s5.person(v, x, 1000, c, 1.3, "open", 0.0, arms=1.0 if t > CW("e11b", "wild") else 0.0, bob=-20 * abs(math.sin(t * 8 + i)))
    jx = 860
    coach(v, jx, 1760, t, 0.7)
    v.line([(jx + 90, 1350), (jx + 150, 1760)], 10, (150, 110, 70))                 # mop
    OR(v, jx + 110, 1730, jx + 200, 1770, (230, 230, 240), 8, 4)
    sticker(v, "THE CROWD GOES WILD", 520, 380, (214, 70, 70), size=60, rot_deg=-3, scale=pop(t, a + 0.2))
    if t > CW("e11b", "three"):
        sticker(v, "CROWD: 3 + JANITOR", 520, 560, (80, 90, 170), size=56, rot_deg=3, scale=pop(t, CW("e11b", "three")))


def sh_plan(v, t, a, b):
    u = t - a
    v.cam(lerp(1.0, 1.06, clamp(u / (b - a))), 540, 960, 0, t)
    s5.gymbg(v, t)
    k = 0.74
    M(v, "before", "determined", 540, marlo_head_y(1760, k), k, **idle(u))
    sticker(v, "28 DAYS LEFT", 520, 330, (214, 70, 70), size=76, rot_deg=-3, scale=pop(t, CW("e12b", "Twenty")))
    if t > CW("e12b", "speech"):
        sticker(v, "SPEECH: NOT WRITTEN", 520, 520, (60, 90, 170), size=58, rot_deg=3, scale=pop(t, CW("e12b", "speech")))


FN = {"heavy": sh_heavy, "dotrope": sh_dotrope, "crowd": sh_crowd, "plan": sh_plan, "count": sh_count, "recap": sh_recap, "rope": sh_rope, "mirror": sh_mirror, "speed": sh_speed, "dot": sh_dot, "spar": sh_spar,
      "corner": sh_corner, "towel": sh_towel, "ko": sh_ko, "count2": sh_count2, "getup": sh_getup, "text": sh_text, "ice": sh_ice,
      "poll": sh_poll6, "loop": sh_loop6}


def render(t):
    v = View()
    for name, a, b in SHOTS:
        if a <= t < b or (name == SHOTS[-1][0] and t >= a):
            FN[name](v, t, a, b)
            break
    return v


def caption_y(t):
    poll_a = [a for n, a, b in SHOTS if n == "poll"][0]
    return 1110 if t >= poll_a - 0.01 else 1290


def post(img, t):
    return img
