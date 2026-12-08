"""Story 009 — "Day 5: The Splits" (Dance Lesson). Day 4's vote: keep the memories won on YouTube (2 real votes to 0).
In the kept box Marlo finds an unused 8th-grade dance ticket; with a best man dance coming, he tries a free online tutorial:
point to the sky, the spin he can't stop, the dip with a mop, the downstairs neighbor's broom becomes his beat. Dot is on her way.
Ends on A/B: salsa vs slow dance. Marlo's Day-0 'before' look only; no Day-30 hints.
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
import story_007 as s7
import story_008 as s8
from story_002v2 import M, B, E, C, sticker, pop, nocam, OR, O, OE, OUT, blinky, tint_sepia
from story_002 import draw_card

TITLE = "Day 5: The Splits"
CUES = v2.CUES
VOICE = dict(voice="am_adam")
GOLD = (255, 200, 60)
CAPTION_X, CAPTION_MAXW = 500, 780

N = lambda i, t, **k: dict(id=i, text=t, **k)
NARRATION = [
    N("f1", "Day five. Marlo just tried the splits. His jeans did not survive.", gap=0.35, speed=1.15),
    N("f2", "You voted to keep the memories. So the box stays. And at the very bottom, a ticket.", gap=0.15, speed=1.2),
    N("f3", "The eighth grade dance. Marlo bought a ticket. He never went in. He waited outside. For three hours.", gap=0.15, speed=1.15),
    N("f4", "Twenty five days left. And the wedding has a best man dance. With everyone watching.", gap=0.15, speed=1.2),
    N("f5", "So Marlo finds a free dance tutorial online. The teacher is very energetic. Marlo is not.", gap=0.15, speed=1.2),
    N("f5b", "The video has three million views. The top comment says, easy for beginners. Marlo reads that twice.", gap=0.15, speed=1.2),
    N("f6", "Step one. Point to the sky. He points at the ceiling fan. It is a habit now.", gap=0.15, speed=1.2),
    N("f7", "Step two. The spin. One spin. Two spins. He is still spinning. He cannot stop.", gap=0.15, speed=1.2),
    N("f8", "Step three. The dip. You need a partner for the dip. He uses the mop. The mop is a better dancer.", gap=0.15, speed=1.2),
    N("f10", "Suddenly, the downstairs neighbor knocks. With a broom. On the ceiling. Like a drum.", gap=0.5, speed=1.2),
    N("f11", "Marlo does not stop. He dances to the knocking. It is actually a good beat.", gap=0.15, speed=1.2),
    N("f11b", "The knocking stops. Then it starts again. In rhythm. They are a band now.", gap=0.15, speed=1.2),
    N("m1", "Priya, I am going to dance at your wedding. I am. Probably.", gap=0.2, speed=1.05, voice_name="am_michael"),
    N("f12", "His phone buzzes. It's Dot. She heard about the spinning. She is bringing her dancing shoes.", gap=0.2, speed=1.15),
    N("f13", "You decide the dance. Comment letter A, for salsa. Or letter B, for a slow dance.", gap=0.3, speed=1.12),
    N("f14", "And tell us what else Marlo should upgrade. Follow to see the winner.", gap=0.3, speed=1.15),
]
TXT = {n["id"]: n["text"].split() for n in NARRATION}
HOOK = dict(lines=["HE TRIED", "THE SPLITS"], start=0.0, end=1.9)
DURATION = 66.0
SHOTS, SFX_EVENTS, SECTIONS, DRUMS, FLASHES, WHIPS = [], [], [], [], [], []
BLACK_FROM = 999.0
ARMS = {}
K, FLOOR = 0.74, 1760
HY = FLOOR - 1180 * K
BAR = "25 DAYS LEFT  ·  NEXT: BEST MAN DANCE"


def CW(l, word, nth=0):
    hits = [i for i, x in enumerate(TXT[l]) if word.lower() in x.lower()]
    return C(l, hits[min(nth, len(hits) - 1)])


def setup():
    global DURATION, SHOTS, SFX_EVENTS, SECTIONS, DRUMS, FLASHES, WHIPS, ARMS
    dur = E("f14") + 1.95 + 0.4
    DURATION = round(dur, 2)
    L = lambda n: B(n) - 0.05
    mop_better = CW("f8", "better") - 0.6
    SHOTS = [
        ("splits", 0.0, L("f2")), ("box", L("f2"), L("f3")), ("flash", L("f3"), L("f4")), ("wedding", L("f4"), L("f5")),
        ("tutorial", L("f5"), L("f5b")), ("comments", L("f5b"), L("f6")), ("point", L("f6"), L("f7")), ("spin", L("f7"), L("f8")), ("dip", L("f8"), mop_better),
        ("mop", mop_better, L("f10")), ("knock", L("f10"), L("f11")), ("beat", L("f11"), L("f11b")), ("band", L("f11b"), L("m1")), ("promise", L("m1"), L("f12")),
        ("dot", L("f12"), B("f13") - 0.45), ("poll", B("f13") - 0.45, dur - 0.4), ("loop", dur - 0.4, dur),
    ]
    S_ = {n: (a, b) for n, a, b in SHOTS}
    WHIPS = [(S_["box"][0], 0.12), (S_["tutorial"][0], 0.1), (S_["spin"][0], 0.1)]
    FLASHES = [(0.0, 0.35), (CW("f7", "cannot"), 0.3), (CW("f10", "drum"), 0.3)]
    ARMS = {
        "box": gesture.Arms(seed=0.2).add(S_["box"][0] + 0.2, 1.6, "phone").add(CW("f2", "ticket") - 0.1, 1.4, "fistpump"),
        "wedding": gesture.Arms(seed=0.5).add(CW("f4", "best") - 0.2, 1.4, "think").add(CW("f4", "watching") - 0.2, 1.3, "facepalm"),
        "tutorial": gesture.Arms(seed=0.9).add(CW("f5", "Marlo", 1) - 0.1, 1.4, "shrug"),
        "point": gesture.Arms(seed=0.1).add(CW("f6", "Point") - 0.2, S_["point"][1] - CW("f6", "Point"), "point", side="R", tx=900, ty=200),
        "dip": gesture.Arms(seed=0.4).add(CW("f8", "mop") - 0.1, S_["dip"][1] - CW("f8", "mop"), "tug", tx=540 + 260, ty=HY + 380),
        "beat": gesture.Arms(seed=0.6).add(S_["beat"][0] + 0.1, S_["beat"][1] - S_["beat"][0], "fistpump"),
        "promise": gesture.Arms(seed=0.8).add(S_["promise"][0] + 0.1, S_["promise"][1] - S_["promise"][0], "heart"),
        "dot": gesture.Arms(seed=1.0).add(S_["dot"][0] + 0.1, 2.0, "phone"),
    }
    ev = [(0.0, "rip", 1.0), (0.05, "impact", 0.9), (0.15, "gasp", 0.8), (0.9, "womp", 0.6)]
    for n, a, b in SHOTS[1:]:
        ev.append((a, "whoosh", 0.45))
    ev += [(CW("f2", "memories"), "ding", 0.9), (CW("f2", "ticket"), "zing", 0.8),
           (CW("f3", "never"), "womp", 0.6), (CW("f3", "three"), "tick", 0.6),
           (CW("f4", "Twenty"), "tick", 0.6), (CW("f4", "best"), "pop", 0.8), (CW("f4", "watching"), "gasp", 0.7),
           (CW("f5", "tutorial"), "type", 0.7), (CW("f5", "energetic"), "cheer", 0.5), (CW("f5", "not"), "womp", 0.7),
           (CW("f5b", "three"), "pop", 0.7), (CW("f5b", "beginners"), "ding", 0.7), (CW("f5b", "twice"), "womp", 0.7),
           (CW("f11b", "stops"), "tick", 0.6), (CW("f11b", "band"), "cheer", 0.7),
           (CW("f6", "Point"), "ding", 0.7), (CW("f6", "fan"), "boing", 0.6),
           (CW("f7", "One"), "swoosh_up", 0.6), (CW("f7", "Two"), "swoosh_up", 0.6), (CW("f7", "still"), "whirr", 0.8),
           (CW("f8", "mop"), "pop", 0.8), (CW("f8", "better"), "cheer", 0.7),
           (CW("f10", "knocks"), "impact", 0.8), (CW("f10", "broom"), "impact", 0.8), (CW("f10", "drum"), "impact", 0.9),
           (CW("f11", "dances"), "impact", 0.6), (CW("f11", "beat"), "impact", 0.7), (CW("f11", "beat") + 0.4, "impact", 0.7),
           (CW("f12", "buzzes"), "ding", 0.9), (CW("f12", "shoes"), "fanfare_short", 0.6),
           (B("f13") - 0.62, "swoosh_up", 0.55), (S_["poll"][0] + 0.12, "pop", 0.8), (S_["poll"][0] + 0.42, "pop", 0.8),
           (CW("f13", "salsa"), "ding", 0.9), (CW("f13", "slow"), "ding", 0.9), (CW("f14", "upgrade"), "pop", 0.6),
           (CW("f14", "Follow"), "pop", 0.45), (dur - 0.4, "swoosh_up", 0.7)]
    for i in range(8):                                                             # neighbor's broom beat
        ev.append((S_["knock"][0] + 0.6 + i * 0.5, "impact", 0.5))
    SFX_EVENTS = sorted(ev)
    SECTIONS = [(S_["splits"][0], S_["box"][1], 0.0, "bright"), (S_["flash"][0], S_["flash"][1], -7.0, "sad"),
                (S_["wedding"][0], S_["promise"][1], 1.5, "bright"), (S_["dot"][0], dur, 3.0, "bright")]
    DRUMS = [(S_["tutorial"][0], S_["promise"][1]), (S_["poll"][0], dur - 0.4)]


def marlo(v, t, shot, expr, x=540, dy=0.0):
    arms = ARMS.get(shot)
    pose = arms.pose(t, x, HY + dy, K) if arms else gesture.idle(t)
    M(v, "before", expr, x, HY + dy, K, **pose)
    return pose


def bar(v, t, t0):
    s7.topbar(v, t, t0, BAR)


def sfxw(v, t, t0, text, x, y, col=(255, 230, 80), size=64, rot=-6, hold=1.2):
    s7.sfxw(v, t, t0, text, x, y, col, size, rot, hold)


# ---------------------------------------------------------------- shots
def sh_splits(v, t, a, b, uo=None):
    u = (t - a) if uo is None else uo
    v.cam(lerp(1.1, 1.0, clamp(max(0, u) / 0.6)), 540, 1000, 12 * math.exp(-max(0, u) * 4), t)
    sc.apartment(v, t, 1.0)
    drop = 330 * (1 - math.exp(-max(0, u) * 10))
    wob = math.sin(t * 12) * math.exp(-max(0, u) * 1.5)
    M(v, "before", "shocked", 540, HY + drop, K, lhip=-75 - 5 * wob, rhip=75 + 5 * wob, lsh=130 + 20 * wob, lel=-30, rsh=-130 - 20 * wob, rel=30)
    O(v, [(510, HY + drop + 560 * K), (570, HY + drop + 560 * K), (556, HY + drop + 640 * K), (524, HY + drop + 640 * K)], (230, 210, 190), 4)  # the rip
    if uo is None:
        sfxw(v, t, 0.05, "RRRIIIP", 760, 560, (255, 120, 80), 84, 8, hold=99)
        sticker(v, "DAY 5", 200, 330, (214, 70, 70), size=60, rot_deg=-4, scale=pop(t, a + 1.9))
        sticker(v, "JEANS: DESTROYED", 520, 760, (60, 90, 170), size=56, rot_deg=-3, scale=pop(t, CW("f1", "jeans")))


def sh_loop9(v, t, a, b):
    sh_splits(v, t, a, b, uo=(t - a) * 0.4)


def sh_box(v, t, a, b):
    u = t - a
    v.cam(1.0, 540, 960, 0, t)
    sc.closet(v, t)
    marlo(v, t, "box", "excited" if t > CW("f2", "ticket") else "smirk_l")
    OR(v, 380, 1230, 700, 1380, (190, 140, 90), 10, 6)
    if t > CW("f2", "ticket"):
        k_ = ease_back(clamp((t - CW("f2", "ticket")) / 0.4))
        O(v, rot([(420, 1100 - 200 * k_), (660, 1100 - 200 * k_), (660, 1220 - 200 * k_), (420, 1220 - 200 * k_)], 540, 1160 - 200 * k_, -0.1), (255, 220, 120), 5)
        nocam(v, lambda: v.text_screen("DANCE  ADMIT 1", 540, 1160 - 200 * k_, 36, (120, 60, 40), stroke_w=0))
    sticker(v, "YOU VOTED: KEEP THE MEMORIES", 520, 420, GOLD, fg=(30, 30, 40), size=50, rot_deg=-3, scale=pop(t, CW("f2", "memories")), stroke=0)


def sh_flash(v, t, a, b):
    u = t - a
    v.cam(lerp(1.0, 1.08, clamp(u / (b - a))), 540, 960, 0, t)
    sc.gradient_bg(v, (40, 40, 80), (20, 20, 50))
    OR(v, 140, 380, 940, 1400, (150, 120, 100), 16, 7)                             # school gym wall + door
    OR(v, 400, 800, 680, 1400, (90, 70, 60), 10, 6)
    OR(v, 220, 440, 860, 600, (230, 210, 180), 12, 5)
    nocam(v, lambda: v.text_screen("8TH GRADE DANCE", 540, 520, 56, (150, 60, 60), stroke_w=0))
    for i in range(6):                                                              # party light through the door
        OE(v, 540 + 80 * math.sin(t * 3 + i), 900 + 60 * i, 26, 18, [(255, 120, 160), (120, 200, 255), (255, 220, 120)][i % 3], 0)
    s8.kid(v, 800, 1600, (98, 70, 54), (230, 180, 60), 1.3)                         # young Marlo, outside, alone
    sticker(v, "FLASHBACK", 200, 330, (120, 100, 80), size=54, rot_deg=-4, scale=pop(t, a + 0.1))
    if t > CW("f3", "never"):
        sticker(v, "WENT IN: NEVER", 330, 700, (214, 70, 70), size=56, rot_deg=-4, scale=pop(t, CW("f3", "never")))
    if t > CW("f3", "three"):
        sticker(v, "WAITED: 3 HOURS", 700, 1060, (60, 90, 170), size=54, rot_deg=4, scale=pop(t, CW("f3", "three")))


def sh_wedding(v, t, a, b):
    v.cam(1.0, 540, 960, 0, t)
    sc.apartment(v, t, 0.9)
    marlo(v, t, "wedding", "worried")
    bar(v, t, a)
    if t > CW("f4", "best"):
        sticker(v, "BEST MAN DANCE", 520, 430, (150, 84, 214), size=62, rot_deg=-3, scale=pop(t, CW("f4", "best")))
    if t > CW("f4", "watching"):
        sticker(v, "AUDIENCE: EVERYONE", 600, 580, (214, 70, 70), size=54, rot_deg=4, scale=pop(t, CW("f4", "watching")))


def teacher(v, x, y, t, s=1.0):
    """tiny energetic dance teacher on the laptop screen (stick figure)"""
    j = math.sin(t * 12)
    OE(v, x, y - 120 * s, 22 * s, 22 * s, (255, 220, 120), 3)
    v.line([(x, y - 98 * s), (x, y - 20 * s)], int(8 * s), (255, 255, 255))
    v.line([(x, y - 80 * s), (x - 50 * s, y - 120 * s - 30 * j * s)], int(7 * s), (255, 255, 255))
    v.line([(x, y - 80 * s), (x + 50 * s, y - 120 * s + 30 * j * s)], int(7 * s), (255, 255, 255))
    v.line([(x, y - 20 * s), (x - 40 * s - 15 * j * s, y + 40 * s)], int(7 * s), (255, 255, 255))
    v.line([(x, y - 20 * s), (x + 40 * s + 15 * j * s, y + 40 * s)], int(7 * s), (255, 255, 255))


def sh_tutorial(v, t, a, b):
    v.cam(1.0, 540, 960, 0, t)
    sc.apartment(v, t, 0.9)
    marlo(v, t, "tutorial", "flat" if t > CW("f5", "Marlo", 1) else "determined", x=330)
    OR(v, 600, 980, 1000, 1240, (40, 44, 60), 14, 7)                              # laptop
    OR(v, 620, 1000, 980, 1220, (90, 60, 160), 10, 4)
    teacher(v, 800 + 40 * math.sin(t * 5), 1150, t, 1.2)
    O(v, [(560, 1240), (1040, 1240), (1080, 1280), (520, 1280)], (60, 64, 80), 5)
    sticker(v, "FREE TUTORIAL", 760, 430, (80, 180, 90), size=58, rot_deg=4, scale=pop(t, CW("f5", "tutorial")))
    if t > CW("f5", "energetic"):
        sticker(v, "ENERGY: 100%", 780, 580, (255, 120, 40), size=52, rot_deg=-3, scale=pop(t, CW("f5", "energetic")))
    if t > CW("f5", "not"):
        sticker(v, "MARLO: 4%", 300, 700, (120, 120, 150), size=52, rot_deg=-4, scale=pop(t, CW("f5", "not")))


def sh_comments(v, t, a, b):
    v.cam(lerp(1.0, 1.12, clamp((t - a) / (b - a))), 760, 1100, 0, t)
    sc.apartment(v, t, 0.9)
    marlo(v, t, "tutorial", "worried" if t > CW("f5b", "twice") else "flat", x=330)
    OR(v, 600, 980, 1000, 1240, (40, 44, 60), 14, 7)
    OR(v, 620, 1000, 980, 1220, (245, 245, 250), 10, 4)
    def f():
        v.text_screen("3,000,000 views", 800, 1040, 30, (60, 60, 80), stroke_w=0)
        if t > CW("f5b", "easy"):
            OR(v, 640, 1080, 960, 1160, (230, 236, 255), 10, 3)
            v.text_screen('"easy for beginners!"', 800, 1120, 28, (40, 40, 90), stroke_w=0)
    nocam(v, f)
    O(v, [(560, 1240), (1040, 1240), (1080, 1280), (520, 1280)], (60, 64, 80), 5)
    if t > CW("f5b", "twice"):
        sticker(v, "READ IT: TWICE", 520, 520, (214, 70, 70), size=58, rot_deg=-3, scale=pop(t, CW("f5b", "twice")))


def sh_band(v, t, a, b):
    u = t - a
    bt = abs(math.sin(u * math.pi * 2.4))
    v.cam(1.0 + 0.03 * bt, 540, 960, 0, t)
    sc.apartment(v, t, 1.0)
    marlo(v, t, "beat", "excited", dy=-30 * bt)
    if t > CW("f11b", "again"):
        thumps(v, t, CW("f11b", "again"), 6, 0.42)
    for i in range(4):
        ph = ((t * 0.8 + i / 4) % 1)
        nocam(v, lambda i=i, ph=ph: v.text_screen("♪", 200 + i * 220, 900 - 400 * ph, 70, GOLD, stroke_w=6))
    if t > CW("f11b", "band"):
        sticker(v, "NEW BAND: MARLO + NEIGHBOR", 520, 430, (150, 84, 214), size=50, rot_deg=-3, scale=pop(t, CW("f11b", "band")))


def fan(v, t, y=300, spin=4.0):
    a0 = t * spin
    v.line([(540, 0), (540, y - 40)], 14, (120, 120, 130))
    OE(v, 540, y, 60, 40, (90, 90, 104), 6)
    for i in range(4):
        ang = a0 + i * math.pi / 2
        O(v, [(540 + 60 * math.cos(ang), y + 20 * math.sin(ang)), (540 + 380 * math.cos(ang - 0.12), y + 130 * math.sin(ang - 0.12)),
              (540 + 380 * math.cos(ang + 0.12), y + 130 * math.sin(ang + 0.12))], (150, 110, 80), 6)


def sh_point(v, t, a, b):
    v.cam(1.0, 540, 960, 0, t)
    sc.apartment(v, t, 0.9)
    fan(v, t)
    marlo(v, t, "point", "determined" if t < CW("f6", "fan") else "flat")
    bar(v, t, a)
    sticker(v, "STEP 1", 200, 430, (255, 190, 40), fg=(30, 30, 40), size=56, rot_deg=-4, scale=pop(t, a + 0.1), stroke=0)
    if t > CW("f6", "habit"):
        sticker(v, "FAN TRAUMA: CONFIRMED", 560, 640, (214, 70, 70), size=50, rot_deg=3, scale=pop(t, CW("f6", "habit")))


def sh_spin(v, t, a, b):
    u = t - a
    v.cam(1.0, 540, 960, 4 * math.sin(t * 40) if t > CW("f7", "still") else 0, t)
    sc.apartment(v, t, 0.9)
    sp = 6 + 10 * clamp(u / 2.5)
    for i in range(6):                                                              # swirl lines
        ang = t * sp + i
        r = 300 + 20 * math.sin(i)
        v.line([(540 + r * math.cos(ang), HY + 300 + 0.4 * r * math.sin(ang)), (540 + r * math.cos(ang + 0.5), HY + 300 + 0.4 * r * math.sin(ang + 0.5))], 6, (255, 255, 255))
    f = math.sin(t * sp)
    M(v, "before", "shocked" if u > 1.2 else "determined", 540 + 25 * f, HY, K, lsh=90 + 40 * f, lel=-20, rsh=-90 + 40 * f, rel=20, headdx=10 * f,
      lhip=8 * f, rhip=-8 * f)
    sticker(v, "STEP 2", 200, 430, (255, 190, 40), fg=(30, 30, 40), size=56, rot_deg=-4, scale=pop(t, a + 0.1), stroke=0)
    n = 1 + int(max(0, t - CW("f7", "One")) * 3)
    sticker(v, f"SPINS: {n}", 760, 430, (60, 90, 170), size=60, rot_deg=4, scale=pop(t, CW("f7", "One")))
    if t > CW("f7", "cannot"):
        sticker(v, "CAN'T STOP", 520, 640, (214, 70, 70), size=80, rot_deg=-5, scale=pop(t, CW("f7", "cannot")))


def mop(v, x, y, t, dance=0.0):
    sw = math.sin(t * 6) * dance
    v.line([(x, y), (x + 60 * sw, y - 520)], 12, (170, 130, 80))
    for i in range(9):
        v.line([(x - 60 + i * 15, y), (x - 70 + i * 17 + 20 * sw, y + 90)], 9, (230, 230, 240))
    OE(v, x + 60 * sw, y - 540, 40, 40, (230, 230, 240), 4)                       # mop "head" with a face
    for sg in (-1, 1):
        v.circ(x + 60 * sw + sg * 14, y - 545, 5, (30, 30, 40))
    v.line([(x + 60 * sw - 14, y - 522), (x + 60 * sw, y - 516), (x + 60 * sw + 14, y - 522)], 3, (30, 30, 40))


def sh_dip(v, t, a, b):
    v.cam(1.0, 540, 960, 0, t)
    sc.apartment(v, t, 0.9)
    marlo(v, t, "dip", "determined", x=420)
    if t > CW("f8", "mop"):
        mop(v, 760, 1600, t, 0.3)
    sticker(v, "STEP 3", 200, 430, (255, 190, 40), fg=(30, 30, 40), size=56, rot_deg=-4, scale=pop(t, a + 0.1), stroke=0)
    if t > CW("f8", "partner"):
        sticker(v, "PARTNER: NEEDED", 700, 430, (150, 84, 214), size=56, rot_deg=4, scale=pop(t, CW("f8", "partner")))
    if t > CW("f8", "mop"):
        sticker(v, "PARTNER: MOP", 700, 580, (80, 180, 90), size=56, rot_deg=-3, scale=pop(t, CW("f8", "mop")))


def sh_mop(v, t, a, b):
    v.cam(1.05, 640, 980, 0, t)
    sc.apartment(v, t, 0.9)
    mop(v, 640, 1640, t, 1.0)
    for i in range(5):
        v2.sparkle(v, 400 + i * 120, 1000 + 40 * math.sin(t * 5 + i), 20, GOLD)
    sticker(v, "MOP: BETTER DANCER", 560, 520, GOLD, fg=(30, 30, 40), size=60, rot_deg=-3, scale=pop(t, a + 0.15), stroke=0)


def thumps(v, t, t0, n=8, gap=0.5):
    for i in range(n):
        tt = t0 + i * gap
        if tt <= t < tt + 0.35:
            sticker(v, "*THUMP*", [300, 760][i % 2], 1420, (120, 100, 80), size=54, rot_deg=[-6, 6][i % 2], scale=pop(t, tt, 0.12))


def sh_knock(v, t, a, b):
    v.cam(1.0, 540, 960, 5 * math.exp(-((t - a - 0.6) % 0.5) * 12), t)
    sc.apartment(v, t, 0.9)
    marlo(v, t, "knock", "shocked")
    thumps(v, t, a + 0.6)
    if t > CW("f10", "broom"):
        sticker(v, "NEIGHBOR: BROOM", 520, 430, (214, 70, 70), size=58, rot_deg=-3, scale=pop(t, CW("f10", "broom")))


def sh_beat(v, t, a, b):
    u = t - a
    bt = abs(math.sin(u * math.pi * 2))
    v.cam(1.0 + 0.03 * bt, 540, 960, 0, t)
    sc.apartment(v, t, 1.0)
    marlo(v, t, "beat", "excited", dy=-30 * bt)
    thumps(v, t, a + 0.1, 6)
    sticker(v, "NEW BEAT UNLOCKED", 520, 430, (80, 180, 90), size=58, rot_deg=-3, scale=pop(t, CW("f11", "knocking")))


def sh_promise(v, t, a, b):
    v.cam(1.06, 540, 940, 0, t)
    sc.apartment(v, t, 0.8)
    marlo(v, t, "promise", "determined" if t < CW("m1", "Probably") else "worried")
    s3.bubble(v, "I am going to dance at your wedding." if t < CW("m1", "Probably") else "...Probably.", 520, 420, 48, 1.0)
    bar(v, t, a)


def sh_dot(v, t, a, b):
    v.cam(1.0, 540, 960, 0, t)
    sc.apartment(v, t, 0.9)
    def f():
        OR(v, 240, 380, 840, 1400, (24, 26, 36), 60, 9)
        OR(v, 266, 420, 814, 1360, (40, 160, 90), 40, 5)
        v.text_screen("DOT (82)", 540, 560, 64, (255, 255, 255), stroke_w=0)
        v.text_screen("CALLING...", 540, 650, 44, (220, 255, 220), stroke_w=0)
    nocam(v, f)
    s7.dot_mini(v, 540 + 30 * math.sin(t * 3), 1240, t)
    if t > CW("f12", "shoes"):
        sticker(v, "BRINGING: DANCING SHOES", 520, 1460, (240, 120, 170), size=48, rot_deg=-2, scale=pop(t, CW("f12", "shoes")))
    sfxw(v, t, CW("f12", "buzzes"), "BZZT", 760, 300, (255, 230, 80), 56, 6, hold=1.0)


def card_pic_salsa(v, T, t):
    for sg, col in ((-1, (230, 60, 60)), (1, (255, 190, 60))):                        # maracas
        sw = 0.2 * math.sin(t * 10 + sg)
        OE(v, *T(sg * 70 + 30 * sw, -80), 50, 64, col, 6)
        v.line([T(sg * 70 + 30 * sw, -20), T(sg * 60, 110)], 14, (150, 100, 60))
    for i in range(3):
        v2.sparkle(v, *T(-150 + i * 150, -160), 16, (255, 255, 255))


def card_pic_slow(v, T, t):
    OE(v, *T(80, -110), 46, 46, (255, 240, 180), 5)                                # moon
    OE(v, *T(100, -125), 40, 40, (60, 60, 120), 0)
    s3.heart(v, *T(-60, 10), 50)
    s3.heart(v, *T(40, 40), 40, (255, 150, 190))


def sh_poll9(v, t, a, b):
    u = t - a
    v.cam(1.0, 540, 960, 0, t)
    sc.apartment(v, t, 0.9)
    a_in, b_in = ease_back((u - 0.1) / 0.35), ease_back((u - 0.35) / 0.35)
    ta = (CW("f13", "salsa"), CW("f13", "salsa") + 1.5)
    tb = (CW("f13", "slow"), CW("f13", "slow") + 1.6)
    ba = 1.0 if ta[0] - 0.4 <= t < ta[1] else 0.0
    bb = 1.0 if tb[0] - 0.4 <= t < tb[1] else 0.0
    bob = 6 * math.sin(t * 2.4)
    if a_in > 0:
        draw_card(v, lerp(-300, 268, min(1, a_in)), 560 + bob, -5, 0.85 * min(1.0, max(a_in, 0.2)), "A", "SALSA|DANCE", "THE BIG DANCE?", (230, 60, 60), card_pic_salsa, t, ba)
    if b_in > 0:
        draw_card(v, lerp(1380, 780, min(1, b_in)), 560 - bob, 5, 0.85 * min(1.0, max(b_in, 0.2)), "B", "SLOW|DANCE", "THE BIG DANCE?", (120, 100, 200), card_pic_slow, t, bb)
    if u > 0.45:
        nocam(v, lambda: v.text_screen("VS", 524, 560, 100, GOLD, stroke_w=12, scale=pop(t, a + 0.45)))
    arms = gesture.Arms(seed=2.0)
    arms.add(ta[0] - 0.4, 1.8, "point", side="L", tx=0, ty=700).add(tb[0] - 0.4, 1.9, "point", side="R", tx=1080, ty=700)
    expr = "smirk_l" if ba else "smirk_r" if bb else blinky(t, "tired", "tired_blink", 3.0, 0.8)
    M(v, "before", expr, 520, 1235, 0.55, **arms.pose(t, 520, 1235, 0.55))
    if CW("f13", "Comment") < t < B("f14"):
        sticker(v, "COMMENT A OR B!", 300, 960, GOLD, fg=(30, 30, 40), size=50, rot_deg=-3, scale=pop(t, CW("f13", "Comment")), stroke=0)
    if t > CW("f14", "upgrade"):
        sticker(v, "WHAT ELSE SHOULD HE UPGRADE?", 520, 1440, (80, 90, 170), size=46, rot_deg=0, scale=pop(t, CW("f14", "upgrade")))
    if t > CW("f14", "Follow"):
        sticker(v, "FOLLOW · DAY 6 ›", 680, 960, (255, 80, 150), size=50, rot_deg=3, scale=pop(t, CW("f14", "Follow")))


FN = {"splits": sh_splits, "box": sh_box, "flash": sh_flash, "wedding": sh_wedding, "tutorial": sh_tutorial, "comments": sh_comments, "band": sh_band, "point": sh_point,
      "spin": sh_spin, "dip": sh_dip, "mop": sh_mop, "knock": sh_knock, "beat": sh_beat, "promise": sh_promise, "dot": sh_dot,
      "poll": sh_poll9, "loop": sh_loop9}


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
        if name == "flash" and a <= t < b:
            return tint_sepia(img, 0.55)
    return img
