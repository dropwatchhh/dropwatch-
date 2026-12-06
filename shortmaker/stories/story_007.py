"""Story 007 — "Day 3: The Tears" (heartfelt speech won Day 2's vote). Kitchen Chaos episode.
Opens on an extreme close-up of Marlo sobbing ("YOU MADE HIM CRY"), reveals onions; he cooks the rehearsal dinner for 40 and it goes wrong.
Uses the new natural-arm system (engine/gesture.py), a top bar, sound-effect words and consequence tags. Ends on A/B: spicy chili vs fancy pasta.
Marlo's Day-0 'before' look only; no Day-30 hints.
"""
import math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
from engine.draw import *  # noqa
from engine import scenery as sc
from engine import body, sprites, gesture
import story_002v2 as v2
import story_003 as s3
from story_002v2 import M, B, E, C, sticker, pop, nocam, OR, O, OE, OUT, blinky, marlo_head_y, tint_sepia
from story_002 import draw_card

TITLE = "Day 3: The Tears"
CUES = v2.CUES
VOICE = dict(voice="am_adam")
GOLD = (255, 200, 60)
CAPTION_X, CAPTION_MAXW = 500, 780

N = lambda i, t, **k: dict(id=i, text=t, **k)
NARRATION = [
    N("k1", "Day three. Marlo is crying. Hard. And you did this.", gap=0.35, speed=1.15),
    N("k2", "Just kidding. It's onions. Forty onions. You picked a heartfelt speech, so he practices while he chops.", gap=0.15, speed=1.2),
    N("m1", "Priya, you are the onion of my life. You have layers. And you make me cry.", gap=0.2, speed=1.1, voice_name="am_michael"),
    N("k3", "Not bad, actually. Twenty seven days left. Tonight he cooks the rehearsal dinner. For forty people.", gap=0.2, speed=1.2),
    N("k4", "He has cooked exactly once. It was toast. It caught fire.", gap=0.15, speed=1.2),
    N("k5", "Step one. Boil the water. He forgets the water.", gap=0.15, speed=1.2),
    N("k5b", "The pot is glowing. Pots are not supposed to glow.", gap=0.12, speed=1.2),
    N("k6", "Step two. The sauce. He adds a pinch of pepper. The lid falls off. The whole jar goes in.", gap=0.15, speed=1.2),
    N("k7", "Step three. The oven. He presses clean. The door locks. The dinner is inside.", gap=0.15, speed=1.2),
    N("k8", "Then the smoke alarm. Then the second smoke alarm. Then the fire.", gap=0.15, speed=1.2),
    N("k9", "Marlo grabs the fire extinguisher. He sprays the cake. The cake was fine.", gap=0.15, speed=1.2),
    N("k10", "The guests arrive in one hour. The kitchen looks like a volcano.", gap=0.15, speed=1.2),
    N("k10b", "He calls for help. Only one person answers. Dot. She is on her way. With a fire hose.", gap=0.15, speed=1.2),
    N("k11", "Marlo sits on the floor. He opens his speech. He adds one line.", gap=0.2, speed=1.15),
    N("m2", "Priya, I tried. I really tried.", gap=0.2, speed=1.0, voice_name="am_michael"),
    N("k12", "His phone buzzes.", gap=0.2, speed=1.15),
    N("tp", "Order pizza. I love you anyway!", gap=0.2, speed=1.0, voice_name="af_heart"),
    N("k13", "You decide the menu. Comment letter A, for spicy chili. Or letter B, for fancy pasta.", gap=0.3, speed=1.12),
    N("k14", "And tell us what else Marlo should upgrade. Follow to see the winner.", gap=0.3, speed=1.15),
]
TXT = {n["id"]: n["text"].split() for n in NARRATION}
HOOK = dict(lines=["YOU MADE", "HIM CRY"], start=0.0, end=1.9)
DURATION = 66.0
SHOTS, SFX_EVENTS, SECTIONS, DRUMS, FLASHES, WHIPS = [], [], [], [], [], []
BLACK_FROM = 999.0
ARMS = {}
K, FLOOR = 0.74, 1760
HY = FLOOR - 1180 * K


def CW(l, word, nth=0):
    hits = [i for i, x in enumerate(TXT[l]) if word.lower() in x.lower()]
    return C(l, hits[min(nth, len(hits) - 1)])


def setup():
    global DURATION, SHOTS, SFX_EVENTS, SECTIONS, DRUMS, FLASHES, WHIPS, ARMS
    dur = E("k14") + 1.95 + 0.4
    DURATION = round(dur, 2)
    L = lambda n: B(n) - 0.05
    rv = CW("k2", "onions")
    SHOTS = [
        ("tears", 0.0, rv - 0.05), ("chop", rv - 0.05, L("m1")), ("onion", L("m1"), L("k3")), ("recap", L("k3"), L("k4")),
        ("toast", L("k4"), L("k5")), ("water", L("k5"), L("k5b")), ("glow", L("k5b"), L("k6")), ("pepper", L("k6"), L("k7")), ("oven", L("k7"), L("k8")),
        ("alarm", L("k8"), L("k9")), ("cake", L("k9"), L("k10")), ("volcano", L("k10"), L("k10b")), ("dotcall", L("k10b"), L("k11")), ("floor", L("k11"), L("k12")),
        ("text", L("k12"), B("k13") - 0.45), ("poll", B("k13") - 0.45, dur - 0.4), ("loop", dur - 0.4, dur),
    ]
    S_ = {n: (a, b) for n, a, b in SHOTS}
    WHIPS = [(S_["chop"][0], 0.12), (S_["toast"][0], 0.1), (S_["water"][0], 0.1)]
    FLASHES = [(0.0, 0.3), (CW("k6", "whole"), 0.35), (CW("k8", "fire"), 0.6), (CW("k9", "sprays"), 0.4)]
    # arms: natural gestures keyed to the words
    ARMS = {
        "chop": gesture.Arms(seed=0.3).add(S_["chop"][0], S_["chop"][1] - S_["chop"][0] + 0.1, "chop"),
        "onion": gesture.Arms(seed=0.7).add(S_["onion"][0] + 0.1, CW("m1", "layers") - S_["onion"][0], "heart")
                 .add(CW("m1", "layers"), 1.2, "point", side="R", tx=540 + 600, ty=HY - 100).add(CW("m1", "cry"), 1.2, "facepalm"),
        "recap": gesture.Arms(seed=1.1).add(CW("k3", "Not"), 1.0, "shrug").add(CW("k3", "forty"), 1.4, "hips"),
        "water": gesture.Arms(seed=0.5).add(CW("k5", "forgets"), 1.6, "facepalm"),
        "pepper": gesture.Arms(seed=0.9).add(CW("k6", "pinch") - 0.2, CW("k6", "whole") - CW("k6", "pinch") + 0.4, "shake")
                  .add(CW("k6", "whole") + 0.3, 1.0, "flail"),
        "oven": gesture.Arms(seed=0.2).add(CW("k7", "presses"), 0.6, "point", side="R", tx=540 + 330, ty=1120)
                .add(CW("k7", "locks"), 2.0, "tug", tx=540 + 300, ty=1180),
        "alarm": gesture.Arms(seed=0.4).add(S_["alarm"][0] + 0.2, S_["alarm"][1] - S_["alarm"][0], "flail"),
        "cake": gesture.Arms(seed=0.6).add(CW("k9", "grabs"), S_["cake"][1] - CW("k9", "grabs"), "spray", tx=540 + 420, ty=1300),
        "volcano": gesture.Arms(seed=0.8).add(CW("k10", "volcano") - 0.2, 1.6, "facepalm"),
        "floor": gesture.Arms(seed=1.3).add(S_["floor"][0] + 0.3, 2.0, "phone").add(B("m2"), E("m2") - B("m2") + 0.3, "heart"),
    }
    ev = [(0.0, "swell", 1.0), (0.05, "womp", 0.8), (0.3, "splat", 0.5), (rv - 0.1, "scratch", 0.9)]
    for n, a, b in SHOTS[1:]:
        ev.append((a, "whoosh", 0.45))
    ev += [(S_["chop"][0] + 0.3 + i * 0.35, "tick", 0.5) for i in range(5)]
    ev += [(CW("k2", "heartfelt"), "heart", 0.7), (CW("m1", "cry"), "pop", 0.6),
           (CW("k3", "Twenty"), "ding", 0.8), (CW("k3", "forty"), "pop", 0.8),
           (S_["toast"][0] + 0.3, "boing", 0.6), (CW("k4", "fire"), "impact", 0.7), (CW("k4", "fire"), "riser", 0.4),
           (CW("k5", "forgets"), "womp", 0.8), (S_["water"][0] + 0.4, "whirr", 0.4),
           (CW("k5b", "glowing"), "riser", 0.6), (CW("k5b", "not"), "womp", 0.7),
           (CW("k10b", "calls"), "ding", 0.7), (CW("k10b", "Dot"), "ding", 0.9), (CW("k10b", "hose"), "cheer", 0.7),
           (CW("k6", "pinch"), "tick", 0.7), (CW("k6", "lid"), "pop", 0.8), (CW("k6", "whole"), "splat", 1.0), (CW("k6", "whole") + 0.45, "sneeze", 0.9),
           (CW("k7", "presses"), "ding", 0.7), (CW("k7", "locks"), "impact", 0.8), (CW("k7", "locks") + 0.1, "buzz", 0.6),
           (CW("k8", "alarm", 0), "buzz", 0.8), (CW("k8", "alarm", 1), "buzz", 0.9), (CW("k8", "fire"), "riser", 0.8), (CW("k8", "fire") + 0.3, "impact", 0.8),
           (CW("k9", "sprays"), "whirr", 0.9), (CW("k9", "fine"), "womp", 0.8),
           (CW("k10", "hour"), "tick", 0.7), (CW("k10", "volcano"), "impact", 0.8),
           (S_["floor"][0] + 0.3, "scuff", 0.6), (CW("k11", "line"), "type", 0.6),
           (CW("k12", "buzzes"), "ding", 0.9), (CW("tp", "love"), "heart", 0.9),
           (B("k13") - 0.62, "swoosh_up", 0.55), (S_["poll"][0] + 0.12, "pop", 0.8), (S_["poll"][0] + 0.42, "pop", 0.8),
           (CW("k13", "chili"), "ding", 0.9), (CW("k13", "pasta"), "ding", 0.9), (CW("k14", "upgrade"), "pop", 0.6),
           (CW("k14", "Follow"), "pop", 0.45), (dur - 0.4, "swoosh_up", 0.7)]
    SFX_EVENTS = sorted(ev)
    SECTIONS = [(S_["tears"][0], S_["tears"][1], -8.0, "sad"), (S_["chop"][0], S_["recap"][1], 0.0, "bright"),
                (S_["toast"][0], S_["volcano"][1], 1.5, "bright"), (S_["floor"][0], S_["text"][1], -6.0, "sad"), (S_["poll"][0], dur, 3.0, "bright")]
    DRUMS = [(S_["water"][0], S_["volcano"][1]), (S_["poll"][0], dur - 0.4)]


# ---------------------------------------------------------------- scenery and overlays (story-local)
def kitchen(v, t, smoke=0.0):
    sc.gradient_bg(v, (250, 232, 200), (236, 210, 170))
    for gx in range(0, 1100, 90):                                                   # tiles
        for gy in range(700, 1300, 90):
            O(v, [(gx, gy), (gx + 88, gy), (gx + 88, gy + 88), (gx, gy + 88)], (240, 244, 246) if (gx // 90 + gy // 90) % 2 else (210, 230, 236), 2)
    for x in (40, 300, 780):                                                        # upper cabinets
        OR(v, x, 260, x + 240, 600, (130, 180, 160), 14, 6)
        v.circ(x + 200, 560, 10, (240, 220, 170))
    OR(v, 840, 700, 1060, 1290, (230, 232, 240), 14, 6)                             # fridge
    v.line([(860, 960), (1040, 960)], 6, (180, 184, 196))
    for i, c in enumerate([(255, 110, 150), (80, 180, 255), (255, 190, 60)]):
        O(v, [(870 + i * 50, 760), (900 + i * 50, 760), (900 + i * 50, 790), (870 + i * 50, 790)], c, 3)
    if smoke > 0:
        rng = np.random.default_rng(3)
        for i in range(int(14 * smoke)):
            x = rng.uniform(0, 1080) + 40 * math.sin(t * 0.8 + i)
            y = rng.uniform(150, 900) - (t * 30 % 120)
            OE(v, x, y, 140 + 40 * math.sin(i), 90, (150, 150, 160) if i % 2 else (120, 120, 130), 0)


def counter(v, t):
    O(v, [(-40, 1290), (1120, 1290), (1120, 1980), (-40, 1980)], (150, 100, 70), 7)       # counter front
    OR(v, -40, 1270, 1120, 1330, (230, 220, 200), 10, 7)                                  # worktop
    for x in (120, 420, 720):
        OR(v, x, 1400, x + 240, 1760, (166, 114, 82), 12, 5)
        v.circ(x + 120, 1430, 9, (240, 220, 170))


def topbar(v, t, t0, text="27 DAYS LEFT  ·  SPEECH: HEARTFELT"):
    k = pop(t, t0, 0.3)
    if k <= 0:
        return
    def f():
        OR(v, 110, 228, 900, 300, (30, 34, 56), 16, 4)
        v.text_screen(text, 505, 264, 46, (255, 255, 255), stroke_w=0, scale=min(1.0, k))
    nocam(v, f)


def sfxw(v, t, t0, text, x, y, col=(255, 230, 80), size=64, rot=-6, hold=1.2):
    """sound-effect word, *LIKE THIS*, readable on mute"""
    if t0 <= t < t0 + hold:
        sticker(v, f"*{text}*", x, y, col, fg=(30, 30, 40), size=size, rot_deg=rot, scale=pop(t, t0, 0.18), stroke=0)


def pot(v, x, y, glow=0.0, sauce=None):
    OR(v, x - 120, y - 130, x + 120, y, (90, 96, 116), 18, 6)
    v.line([(x - 150, y - 110), (x - 120, y - 110)], 12, OUT)
    v.line([(x + 120, y - 110), (x + 150, y - 110)], 12, OUT)
    if glow > 0:
        OR(v, x - 120, y - 40, x + 120, y, (255, int(120 - 60 * glow), 40), 8, 0)
    if sauce:
        OE(v, x, y - 128, 112, 20, sauce, 4)


def stove(v, x, y, flame=0.0, t=0.0):
    OR(v, x - 170, y, x + 170, y + 18, (60, 64, 80), 6, 5)
    if flame > 0:
        for i in range(5):
            fx = x - 80 + i * 40
            h = (60 + 30 * math.sin(t * 20 + i)) * flame
            O(v, [(fx - 16, y), (fx, y - h), (fx + 16, y)], (255, 150, 40), 0)


def marlo(v, t, shot, a, expr, x=540, dy=0.0):
    arms = ARMS.get(shot)
    pose = arms.pose(t, x, HY + dy, K) if arms else gesture.idle(t)
    M(v, "before", expr, x, HY + dy, K, **pose)
    return pose


# ---------------------------------------------------------------- shots
def sh_tears(v, t, a, b, uo=None):
    u = (t - a) if uo is None else uo
    v.cam(lerp(1.06, 1.0, clamp(u / 1.0)), 540, 960, 6 * math.sin(t * 40) * math.exp(-max(0, u) * 2), t)
    kitchen(v, t)
    s = 2.3
    X, Y = v.P(540, 1050)
    sprites.place(v, sprites.load("head", "before", "worried", v2.CACHE), "head", X, Y, s * v.zoom, 2)
    for sg in (-1, 1):                                                               # tears spray like a hose
        ex, ey = 540 + sg * 72 * s, 1050 - 6 * s
        for i in range(14):
            ph = ((t * 2.2 + i / 14) % 1)
            px = ex + sg * ph * 420
            py = ey + ph * 120 + 900 * ph * ph
            OE(v, px, py, 14 * (1 - 0.4 * ph), 18 * (1 - 0.4 * ph), (120, 190, 255), 2)
    if uo is None:
        sfxw(v, t, 0.3, "SOB", 820, 600, (120, 190, 255), 80, 8, hold=99)
        sticker(v, "DAY 3", 200, 330, (214, 70, 70), size=60, rot_deg=-4, scale=pop(t, a + 1.9))


def sh_loop7(v, t, a, b):
    sh_tears(v, t, a, b, uo=-0.2 + (t - a))


def onions(v, n, x=760, y=1270):
    for i in range(n):
        ox, oy = x + (i % 5) * 46 - 90, y - 26 - (i // 5) * 36
        OE(v, ox, oy, 26, 24, (210, 160, 220), 4)
        v.line([(ox, oy - 24), (ox + 4, oy - 40)], 4, (110, 170, 90))


def board(v, x=640, y=1270):
    OR(v, x - 130, y - 24, x + 130, y, (210, 160, 110), 8, 5)


def sh_chop(v, t, a, b):
    u = t - a
    v.cam(lerp(1.0, 1.05, clamp(u / (b - a))), 540, 960, 0, t)
    kitchen(v, t)
    marlo(v, t, "chop", a, blinky(t, "worried", "tired_blink", 2.2))
    counter(v, t)
    board(v)
    onions(v, 15)
    for sg in (-1, 1):                                                               # small tears now
        ph = (t * 1.5) % 1
        OE(v, 540 + sg * 40, HY + 20 + 90 * ph, 6, 9, (120, 190, 255), 2)
    sticker(v, "ONIONS: 40", 760, 560, (150, 84, 214), size=58, rot_deg=4, scale=pop(t, CW("k2", "Forty")))
    if t > CW("k2", "heartfelt"):
        sticker(v, "YOU PICKED: HEARTFELT", 500, 420, GOLD, fg=(30, 30, 40), size=56, rot_deg=-3, scale=pop(t, CW("k2", "heartfelt")), stroke=0)
    sfxw(v, t, a + 0.3, "CHOP CHOP", 300, 700, (255, 230, 80), 56, -6, hold=1.6)


def sh_onion(v, t, a, b):
    u = t - a
    v.cam(1.06, 540, 940, 0, t)
    kitchen(v, t)
    marlo(v, t, "onion", a, "excited" if t < CW("m1", "cry") else "worried")
    counter(v, t)
    board(v)
    onions(v, 9)
    topbar(v, t, a + 0.1)
    lines = [("Priya, you are", "m1", "Priya"), ("the onion of my life.", "m1", "onion"), ("You have layers.", "m1", "layers"), ("And you make me cry.", "m1", "cry")]
    shown = [l for l in lines if t > CW(l[1], l[2]) - 0.1]
    if shown:
        s3.bubble(v, shown[-1][0], 520, 420, 54, 1.0)


def sh_recap(v, t, a, b):
    u = t - a
    v.cam(lerp(1.0, 1.06, clamp(u / (b - a))), 540, 960, 0, t)
    kitchen(v, t)
    marlo(v, t, "recap", a, "smirk_l" if t < CW("k3", "Tonight") else "shocked")
    counter(v, t)
    topbar(v, t, a)
    sticker(v, "SPEECH: NOT BAD", 330, 440, (80, 180, 90), size=56, rot_deg=-4, scale=pop(t, CW("k3", "Not")))
    if t > CW("k3", "rehearsal"):
        sticker(v, "REHEARSAL DINNER", 700, 560, (120, 90, 200), size=56, rot_deg=4, scale=pop(t, CW("k3", "rehearsal")))
    if t > CW("k3", "forty"):
        sticker(v, "GUESTS: 40  ·  CHEF: MARLO", 520, 700, (214, 70, 70), size=54, rot_deg=-2, scale=pop(t, CW("k3", "forty")))


def sh_toast(v, t, a, b):
    u = t - a
    v.cam(1.1, 540, 900, 0, t)
    kitchen(v, t)
    counter(v, t)
    OR(v, 400, 1050, 680, 1280, (200, 204, 214), 30, 7)                             # toaster
    for sx in (480, 600):
        O(v, [(sx - 30, 1050), (sx + 30, 1050), (sx + 26, 1000), (sx - 26, 1000)], (60, 40, 30), 4)
    if t > CW("k4", "fire"):
        for i in range(7):
            fx = 440 + i * 34
            h = 120 + 50 * math.sin(t * 18 + i)
            O(v, [(fx - 20, 1000), (fx, 1000 - h), (fx + 20, 1000)], (255, 140, 40), 0)
    sticker(v, "FLASHBACK", 200, 330, (120, 100, 80), size=54, rot_deg=-4, scale=pop(t, a + 0.1))
    sticker(v, "COOKING EXPERIENCE: 1 TOAST", 520, 520, (60, 90, 170), size=50, rot_deg=-2, scale=pop(t, CW("k4", "once")))
    sfxw(v, t, CW("k4", "fire"), "FWOOSH", 760, 760, (255, 160, 60), 70, 6)


def sh_water(v, t, a, b):
    u = t - a
    v.cam(1.0, 540, 960, 0, t)
    kitchen(v, t)
    marlo(v, t, "water", a, "determined" if t < CW("k5", "forgets") else "shocked")
    counter(v, t)
    stove(v, 760, 1272, 1.0, t)
    pot(v, 760, 1260, glow=clamp((t - a) / 2.0))
    topbar(v, t, a)
    sticker(v, "STEP 1", 200, 420, (255, 190, 40), fg=(30, 30, 40), size=56, rot_deg=-4, scale=pop(t, a + 0.1), stroke=0)
    if t > CW("k5", "forgets"):
        sticker(v, "WATER: 0", 760, 560, (60, 120, 200), size=60, rot_deg=4, scale=pop(t, CW("k5", "forgets")))
        sc.steam(v, 760, 1120, t, 3, 200, (90, 90, 100))


def sh_glow(v, t, a, b):
    u = t - a
    v.cam(lerp(1.15, 1.3, clamp(u / (b - a))), 760, 1150, 3 * math.sin(t * 30), t)
    kitchen(v, t)
    counter(v, t)
    stove(v, 760, 1272, 1.0, t)
    g = 0.5 + 0.5 * math.sin(t * 6)
    OE(v, 760, 1190, 230 + 20 * g, 150 + 10 * g, (255, int(140 + 60 * g), 60), 0)
    pot(v, 760, 1260, glow=1.0)
    sticker(v, "POT: GLOWING", 600, 600, (255, 120, 40), size=70, rot_deg=-4, scale=pop(t, CW("k5b", "glowing")))
    if t > CW("k5b", "not"):
        sticker(v, "NOT NORMAL", 640, 760, (214, 70, 70), size=64, rot_deg=4, scale=pop(t, CW("k5b", "not")))
    sfxw(v, t, a + 0.2, "HUMMMM", 300, 900, (255, 200, 80), 56, -6, hold=2.0)


def sh_dotcall(v, t, a, b):
    u = t - a
    v.cam(1.0, 540, 960, 0, t)
    kitchen(v, t, smoke=0.4)
    def f():
        OR(v, 240, 380, 840, 1400, (24, 26, 36), 60, 9)
        OR(v, 266, 420, 814, 1360, (40, 160, 90) if t > CW("k10b", "Dot") else (60, 64, 90), 40, 5)
        v.text_screen("CALLING..." if t < CW("k10b", "Dot") else "DOT (82)", 540, 560, 64, (255, 255, 255), stroke_w=0)
        if t > CW("k10b", "Dot"):
            v.text_screen("ANSWERED", 540, 650, 44, (220, 255, 220), stroke_w=0)
    nocam(v, f)
    if t > CW("k10b", "Dot"):
        x = 540 + 30 * math.sin(t * 3)
        dot_mini(v, x, 1240, t)
    if t > CW("k10b", "hose"):
        sticker(v, "BACKUP: DOT + FIRE HOSE", 520, 1460, (240, 120, 170), size=50, rot_deg=-2, scale=pop(t, CW("k10b", "hose")))
    sfxw(v, t, a + 0.1, "RING RING", 760, 300, (255, 230, 80), 56, 6, hold=1.4)


def dot_mini(v, x, y, t):
    """Dot's face on the call screen (same design as Day 2)"""
    OE(v, x, y, 120, 130, (236, 196, 166), 6)
    OE(v, x, y - 140, 70, 56, (200, 200, 210), 5)
    O(v, [(x - 122, y - 76), (x + 122, y - 76), (x + 116, y - 36), (x - 116, y - 36)], (220, 50, 60), 4)
    for sg in (-1, 1):
        v.circ(x + sg * 46, y + 6, 34, (255, 255, 255), OUT, 4)
        v.circ(x + sg * 46, y + 10, 9, (30, 30, 40))
    v.line([(x - 40, y + 70), (x, y + 84), (x + 40, y + 70)], 5, (120, 60, 60))


def sh_pepper(v, t, a, b):
    u = t - a
    wh = CW("k6", "whole")
    v.cam(1.0, 540, 960, 10 * math.exp(-(t - wh) * 5) if t > wh else 0, t)
    kitchen(v, t)
    pose = marlo(v, t, "pepper", a, "determined" if t < CW("k6", "lid") else "shocked")
    counter(v, t)
    stove(v, 760, 1272, 0.8, t)
    pot(v, 760, 1260, sauce=(200, 60, 40))
    if t < wh:
        hx, hy = body.hand_pos(540, HY, K, "R", pose["rsh"], pose["rel"], pose.get("bob", 0))
        OR(v, hx - 26, hy - 70, hx + 26, hy + 10, (240, 240, 230), 8, 4)               # pepper jar
        if t > CW("k6", "lid"):
            dl = t - CW("k6", "lid")
            OE(v, hx + 20, hy + 20 + 600 * dl * dl, 28, 10, (200, 60, 50), 3)
    else:
        for i in range(16):                                                         # pepper cloud
            ang = i * 0.7 + t * 2
            r = 80 + 160 * clamp((t - wh) / 0.6)
            OE(v, 760 + r * math.cos(ang), 1060 + 0.6 * r * math.sin(ang), 26, 20, (70, 60, 60), 0)
    topbar(v, t, a)
    sticker(v, "STEP 2", 200, 420, (255, 190, 40), fg=(30, 30, 40), size=56, rot_deg=-4, scale=pop(t, a + 0.1), stroke=0)
    if t > wh:
        sticker(v, "PEPPER: ALL OF IT", 600, 560, (214, 70, 70), size=58, rot_deg=4, scale=pop(t, wh))
    sfxw(v, t, wh + 0.45, "ACHOO", 380, 700, (255, 230, 80), 80, -8)


def sh_oven(v, t, a, b):
    u = t - a
    lk = CW("k7", "locks")
    v.cam(1.0, 540, 960, 6 * math.sin(t * 30) if t > lk else 0, t)
    kitchen(v, t)
    OR(v, 740, 1000, 1060, 1290, (60, 64, 80), 16, 7)                              # wall oven
    OR(v, 770, 1040, 1030, 1250, (255, 170, 80) if t > lk else (90, 96, 116), 10, 5)
    v.line([(790, 1060), (1010, 1060)], 10, (200, 204, 214))
    marlo(v, t, "oven", a, "determined" if t < lk else "shocked", x=520)
    counter(v, t)
    topbar(v, t, a)
    sticker(v, "STEP 3", 200, 420, (255, 190, 40), fg=(30, 30, 40), size=56, rot_deg=-4, scale=pop(t, a + 0.1), stroke=0)
    if t > lk:
        sticker(v, "OVEN: LOCKED", 700, 560, (214, 70, 70), size=60, rot_deg=4, scale=pop(t, lk))
        sticker(v, "DINNER: INSIDE", 520, 700, (60, 90, 170), size=54, rot_deg=-3, scale=pop(t, CW("k7", "inside")))
    sfxw(v, t, lk, "CLUNK", 360, 600, (255, 230, 80), 64, -6)


def sh_alarm(v, t, a, b):
    u = t - a
    fi = CW("k8", "fire")
    flash = 1.0 if int(t * 4) % 2 == 0 else 0.0
    v.cam(1.0, 540, 960, 10 * math.exp(-(t - fi) * 3) if t > fi else 0, t)
    kitchen(v, t, smoke=clamp(u / 2.0))
    for i, t0 in enumerate((CW("k8", "alarm", 0), CW("k8", "alarm", 1))):
        if t > t0:
            OE(v, 300 + i * 480, 180, 50, 26, (255, 60, 60) if flash else (120, 40, 40), 5)
            sfxw(v, t, t0, "BEEP BEEP", 300 + i * 440, 400, (255, 90, 90), 56, [-6, 6][i], hold=0.9)
    marlo(v, t, "alarm", a, "shocked")
    counter(v, t)
    if t > fi:
        for i in range(9):
            fx = 640 + i * 45
            h = 200 + 80 * math.sin(t * 16 + i)
            O(v, [(fx - 30, 1272), (fx, 1272 - h), (fx + 30, 1272)], (255, 130, 40), 4)
        sticker(v, "FIRE", 760, 560, (255, 120, 40), size=110, rot_deg=6, scale=pop(t, fi, 0.2))


def sh_cake(v, t, a, b):
    u = t - a
    sp = CW("k9", "sprays")
    v.cam(1.0, 540, 960, 0, t)
    kitchen(v, t, smoke=0.6)
    pose = marlo(v, t, "cake", a, "determined" if t < CW("k9", "fine") else "flat", x=420)
    counter(v, t)
    OR(v, 720, 1150, 940, 1272, (255, 230, 240), 14, 6)                            # the cake
    OE(v, 830, 1150, 110, 20, (255, 160, 190), 5)
    v.circ(830, 1110, 14, (220, 50, 60), OUT, 3)
    hx, hy = body.hand_pos(420, HY, K, "R", pose["rsh"], pose["rel"], pose.get("bob", 0))
    OR(v, hx - 24, hy - 80, hx + 24, hy + 40, (220, 50, 60), 10, 5)                 # extinguisher
    if t > sp:
        for i in range(14):
            ph = ((t * 3 + i / 14) % 1)
            OE(v, lerp(hx + 30, 830, ph), lerp(hy - 30, 1160, ph), 30 + 30 * ph, 24 + 20 * ph, (245, 245, 250), 0)
        sfxw(v, t, sp, "FWSSSH", 760, 700, (220, 230, 255), 64, 6, hold=1.5)
    if t > CW("k9", "fine"):
        sticker(v, "CAKE: WAS FINE", 520, 500, (240, 120, 170), size=62, rot_deg=-4, scale=pop(t, CW("k9", "fine")))


def sh_volcano(v, t, a, b):
    u = t - a
    v.cam(lerp(1.1, 1.0, clamp(u / 1.5)), 540, 960, 0, t)
    kitchen(v, t, smoke=0.8)
    for i in range(12):                                                            # splatters
        x, y = 80 + i * 90, 700 + 120 * math.sin(i * 1.7)
        OE(v, x, y, 30 + 10 * (i % 3), 22, (200, 60, 40), 0)
    marlo(v, t, "volcano", a, "worried")
    counter(v, t)
    pot(v, 780, 1260, sauce=(200, 60, 40))
    for i in range(6):
        ph = ((t * 1.5 + i / 6) % 1)
        OE(v, 780 + 160 * math.sin(i * 2.1) * ph, 1130 - 320 * ph + 500 * ph * ph, 24, 18, (200, 60, 40), 3)
    topbar(v, t, a, "GUESTS ARRIVE IN: 1 HOUR")
    if t > CW("k10", "volcano"):
        sticker(v, "KITCHEN: VOLCANO", 520, 520, (214, 70, 70), size=64, rot_deg=-3, scale=pop(t, CW("k10", "volcano")))
    sfxw(v, t, CW("k10", "volcano"), "BLORP", 780, 700, (255, 150, 90), 64, 6)


def sh_floor(v, t, a, b):
    u = t - a
    v.cam(1.08, 540, 1000, 0, t)
    kitchen(v, t, smoke=0.3)
    pose = marlo(v, t, "floor", a, "tired" if t < B("m2") else "worried", dy=300)
    counter(v, t)
    O(v, [(380, 1280), (700, 1280), (690, 1330), (390, 1330)], (250, 250, 255), 5)   # his speech notes on the worktop
    sticker(v, "SPEECH: +1 LINE", 520, 520, (80, 90, 170), size=58, rot_deg=-3, scale=pop(t, CW("k11", "line")))
    if t > B("m2"):
        s3.bubble(v, "Priya, I tried. I really tried.", 520, 420, 50, 1.0)


def sh_text(v, t, a, b):
    v.cam(1.0, 540, 960, 0, t)
    sc.gradient_bg(v, (30, 34, 56), (60, 64, 100))
    def f():
        OR(v, 140, 260, 900, 1440, (24, 26, 36), 70, 9)
        OR(v, 170, 310, 870, 1400, (236, 240, 248), 40, 5)
        v.text_screen("Priya", 520, 370, 70, (40, 40, 60), stroke_w=0)
        kk = pop(t, B("tp") - 0.2, 0.3)
        if kk > 0:
            OR(v, 200, 480, 200 + 600 * min(kk, 1), 680, (150, 84, 214), 40, 5)
        if kk > 0.8:
            v.text_screen("Order pizza.", 500, 550, 52, (255, 255, 255), stroke_w=0)
            v.text_screen("I love you anyway!", 500, 620, 52, (255, 255, 255), stroke_w=0)
        h = pop(t, CW("tp", "love"), 0.3)
        if h > 0:
            s3.heart(v, 760, 760 - 40 * clamp((t - CW("tp", "love")) / 1.2), 40 * h)
    nocam(v, f)
    sfxw(v, t, CW("k12", "buzzes"), "BZZT", 760, 1520, (255, 230, 80), 64, 6, hold=0.9)


def card_pic_chili(v, T, t):
    OR(v, *T(-150, -20), *T(150, 110), (110, 70, 50), 16, 6)
    OE(v, *T(0, -20), 150, 34, (200, 50, 40), 6)
    O(v, [T(60, -140), T(150, -110), T(120, -60), T(40, -100)], (230, 40, 40), 5)        # chili pepper
    v.line([T(60, -140), T(40, -170)], 6, (80, 160, 80))
    for i in range(3):
        sc.steam(v, *T(-60 + i * 60, -60), t, 1, 60, (255, 255, 255))


def card_pic_pasta(v, T, t):
    OE(v, *T(0, 40), 180, 60, (250, 250, 250), 6)                                  # plate
    OE(v, *T(0, 10), 120, 50, (250, 210, 110), 5)
    for i in range(5):
        v.line([T(-90 + i * 40, -10), T(-60 + i * 40, 30)], 5, (220, 170, 80))
    v.circ(*T(0, -20), 22, (200, 60, 40), OUT, 3)
    O(v, [T(120, -130), T(150, -150), T(160, -100)], (90, 170, 90), 3)                   # basil


def sh_poll7(v, t, a, b):
    u = t - a
    v.cam(1.0, 540, 960, 0, t)
    kitchen(v, t)
    a_in, b_in = ease_back((u - 0.1) / 0.35), ease_back((u - 0.35) / 0.35)
    ta = (CW("k13", "chili"), CW("k13", "chili") + 1.5)
    tb = (CW("k13", "pasta"), CW("k13", "pasta") + 1.6)
    ba = 1.0 if ta[0] - 0.1 <= t < ta[1] else 0.0
    bb = 1.0 if tb[0] - 0.1 <= t < tb[1] else 0.0
    bob = 6 * math.sin(t * 2.4)
    if a_in > 0:
        draw_card(v, lerp(-300, 268, min(1, a_in)), 560 + bob, -5, 0.85 * min(1.0, max(a_in, 0.2)), "A", "SPICY|CHILI", "NEXT MENU?", (220, 60, 40), card_pic_chili, t, ba)
    if b_in > 0:
        draw_card(v, lerp(1380, 780, min(1, b_in)), 560 - bob, 5, 0.85 * min(1.0, max(b_in, 0.2)), "B", "FANCY|PASTA", "NEXT MENU?", (250, 170, 40), card_pic_pasta, t, bb)
    if u > 0.45:
        nocam(v, lambda: v.text_screen("VS", 524, 560, 100, GOLD, stroke_w=12, scale=pop(t, a + 0.45)))
    arms = gesture.Arms(seed=2.0)
    arms.add(ta[0] - 0.1, 1.5, "point", side="L", tx=0, ty=700).add(tb[0] - 0.1, 1.6, "point", side="R", tx=1080, ty=700)
    expr = "smirk_l" if ba else "smirk_r" if bb else blinky(t, "tired", "tired_blink", 3.0, 0.8)
    M(v, "before", expr, 520, 1235, 0.55, **arms.pose(t, 520, 1235, 0.55))
    if t > CW("k13", "Comment"):
        sticker(v, "COMMENT A OR B!", 300, 960, GOLD, fg=(30, 30, 40), size=50, rot_deg=-3, scale=pop(t, CW("k13", "Comment")), stroke=0)
    if t > CW("k14", "upgrade"):
        sticker(v, "WHAT ELSE SHOULD HE UPGRADE?", 520, 1440, (80, 90, 170), size=46, rot_deg=0, scale=pop(t, CW("k14", "upgrade")))
    if t > CW("k14", "Follow"):
        sticker(v, "FOLLOW · DAY 4 ›", 680, 960, (255, 80, 150), size=50, rot_deg=3, scale=pop(t, CW("k14", "Follow")))


FN = {"tears": sh_tears, "chop": sh_chop, "onion": sh_onion, "recap": sh_recap, "toast": sh_toast, "water": sh_water, "glow": sh_glow, "dotcall": sh_dotcall, "pepper": sh_pepper,
      "oven": sh_oven, "alarm": sh_alarm, "cake": sh_cake, "volcano": sh_volcano, "floor": sh_floor, "text": sh_text, "poll": sh_poll7,
      "loop": sh_loop7}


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
    for name, a, b in SHOTS:
        if name == "toast" and a <= t < b:
            return tint_sepia(img, 0.55)
    return img
