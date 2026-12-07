"""Story 008 — "Day 4: The Hose" (Clean Sweep). Day 3's menu vote had zero votes, so the episode says "you were split" and Dot picks
fancy pasta (story choice, no invented counts). Dot arrives with the fire hose (hook), then she and Marlo clean his apartment: rule one,
the 2018 bread maker, 41 ketchup packets, the sock on the ceiling fan, a box of childhood trophies and a science-fair photo with Priya.
Ends on A/B: keep the memories vs donate everything. Marlo's Day-0 'before' look only; no Day-30 hints.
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
import story_005 as s5
import story_006 as s6
import story_007 as s7
from story_002v2 import M, B, E, C, sticker, pop, nocam, OR, O, OE, OUT, blinky, marlo_head_y, tint_sepia
from story_002 import draw_card

TITLE = "Day 4: The Hose"
CUES = v2.CUES
VOICE = dict(voice="am_adam")
GOLD = (255, 200, 60)
CAPTION_X, CAPTION_MAXW = 500, 780

N = lambda i, t, **k: dict(id=i, text=t, **k)
NARRATION = [
    N("c1", "Day four. Dot arrived with the fire hose. She did not ask questions.", gap=0.35, speed=1.15),
    N("c2", "You were split on the menu. So Dot picked. Fancy pasta. But first, the kitchen.", gap=0.15, speed=1.2),
    N("c3", "Twenty six days left. The kitchen is clean. Marlo is now cleaner than the kitchen.", gap=0.15, speed=1.2),
    N("c4", "Then Dot sees his apartment. She makes a sound only grandmas can make. She calls it, the cave.", gap=0.15, speed=1.2),
    N("c5", "Rule one. If you have not used it in a year, it goes.", gap=0.15, speed=1.2),
    N("c6", "A bread maker. Still in the box. From twenty eighteen.", gap=0.12, speed=1.2),
    N("c7", "Forty one ketchup packets. A lamp with no bulb. A bulb with no lamp.", gap=0.12, speed=1.2),
    N("c7b", "Dot fills nine bags. Marlo fills one. With snacks he found.", gap=0.15, speed=1.2),
    N("c7c", "An exercise bike. Used as a coat rack. Dot keeps the bike. The coats go.", gap=0.15, speed=1.2),
    N("c8", "Then the ceiling fan. The sock is still up there. Dot gets it down with one throw. Of her slipper.", gap=0.15, speed=1.2),
    N("c9", "Then the closet. Behind the jackets, a box. His old trophies.", gap=0.15, speed=1.15),
    N("c10", "Most improved. Participation. Third place, out of three.", gap=0.15, speed=1.15),
    N("m1", "I was eleven. I was a legend.", gap=0.2, speed=1.05, voice_name="am_michael"),
    N("m1b", "Dot hands him the participation trophy. He holds it like a gold medal.", gap=0.15, speed=1.15),
    N("c11", "And a photo. Marlo and Priya at the school science fair. Their volcano won second place.", gap=0.2, speed=1.15),
    N("c11b", "Marlo looks at the photo for a long time. Dot holds the box. She waits.", gap=0.2, speed=1.1),
    N("c13", "You decide. Comment letter A, to keep the memories. Or letter B, to donate everything.", gap=0.3, speed=1.12),
    N("c14", "And tell us what else Marlo should upgrade. Follow to see the winner.", gap=0.3, speed=1.15),
]
TXT = {n["id"]: n["text"].split() for n in NARRATION}
HOOK = dict(lines=["SHE BROUGHT", "THE HOSE"], start=0.0, end=1.9)
DURATION = 66.0
SHOTS, SFX_EVENTS, SECTIONS, DRUMS, FLASHES, WHIPS = [], [], [], [], [], []
BLACK_FROM = 999.0
ARMS = {}
K, FLOOR = 0.74, 1760
HY = FLOOR - 1180 * K
BAR = "26 DAYS LEFT  ·  MENU: FANCY PASTA"


def CW(l, word, nth=0):
    hits = [i for i, x in enumerate(TXT[l]) if word.lower() in x.lower()]
    return C(l, hits[min(nth, len(hits) - 1)])


def setup():
    global DURATION, SHOTS, SFX_EVENTS, SECTIONS, DRUMS, FLASHES, WHIPS, ARMS
    dur = E("c14") + 1.95 + 0.4
    DURATION = round(dur, 2)
    L = lambda n: B(n) - 0.05
    SHOTS = [
        ("hose", 0.0, L("c2")), ("menu", L("c2"), L("c3")), ("clean", L("c3"), L("c4")), ("cave", L("c4"), L("c5")),
        ("rule", L("c5"), L("c6")), ("bread", L("c6"), L("c7")), ("junk", L("c7"), L("c7b")), ("bags", L("c7b"), L("c7c")), ("bike", L("c7c"), L("c8")),
        ("fan", L("c8"), L("c9")), ("closet", L("c9"), L("c10")), ("trophies", L("c10"), L("m1b")), ("medal", L("m1b"), L("c11")), ("photo", L("c11"), L("c11b")),
        ("wait", L("c11b"), B("c13") - 0.45), ("poll", B("c13") - 0.45, dur - 0.4), ("loop", dur - 0.4, dur),
    ]
    S_ = {n: (a, b) for n, a, b in SHOTS}
    WHIPS = [(S_["menu"][0], 0.12), (S_["cave"][0], 0.1), (S_["photo"][0], 0.1)]
    FLASHES = [(0.0, 0.35), (CW("c8", "slipper"), 0.4), (CW("m1", "legend"), 0.3)]
    ARMS = {
        "menu": gesture.Arms(seed=0.2).add(CW("c2", "split"), 1.2, "shrug"),
        "clean": gesture.Arms(seed=0.6).add(CW("c3", "cleaner"), 1.6, "facepalm"),
        "cave": gesture.Arms(seed=0.9).add(CW("c4", "sound"), 1.4, "think"),
        "bread": gesture.Arms(seed=1.2).add(S_["bread"][0] + 0.2, S_["bread"][1] - S_["bread"][0], "heart", side="R"),
        "junk": gesture.Arms(seed=0.4).add(CW("c7", "lamp"), 2.0, "shrug"),
        "bags": gesture.Arms(seed=0.8).add(CW("c7b", "snacks"), 1.3, "fistpump"),
        "fan": gesture.Arms(seed=1.5).add(S_["fan"][0] + 0.3, CW("c8", "slipper") - S_["fan"][0], "point", side="R", tx=900, ty=300),
        "closet": gesture.Arms(seed=0.1).add(CW("c9", "box"), 1.6, "phone"),
        "medal": gesture.Arms(seed=0.5),
        "trophies": gesture.Arms(seed=0.3).add(CW("m1", "legend") - 0.2, 1.4, "fistpump"),
        "photo": gesture.Arms(seed=0.7).add(S_["photo"][0] + 0.2, S_["photo"][1] - S_["photo"][0], "phone"),
        "wait": gesture.Arms(seed=1.1).add(S_["wait"][0] + 0.2, S_["wait"][1] - S_["wait"][0], "heart"),
    }
    ev = [(0.0, "whirr", 1.0), (0.05, "splat", 1.0), (0.15, "gasp", 0.8), (0.7, "scuff", 0.8), (1.2, "impact", 0.7)]
    for n, a, b in SHOTS[1:]:
        ev.append((a, "whoosh", 0.45))
    ev += [(CW("c2", "split"), "womp", 0.6), (CW("c2", "pasta"), "ding", 0.9), (CW("c3", "Twenty"), "tick", 0.6), (CW("c3", "cleaner"), "zing", 0.7),
           (CW("c4", "sound"), "gasp", 0.9), (CW("c4", "cave"), "womp", 0.8), (CW("c5", "Rule"), "ding", 0.9), (CW("c5", "goes"), "swoosh_up", 0.6),
           (CW("c6", "bread"), "pop", 0.8), (CW("c6", "twenty"), "tick", 0.6), (CW("c7", "Forty"), "pop", 0.8), (CW("c7", "lamp"), "pop", 0.7),
           (CW("c7", "bulb", 1), "boing", 0.7), (CW("c7b", "nine"), "pop", 0.8), (CW("c7b", "snacks"), "ding", 0.7),
           (CW("c7c", "bike"), "pop", 0.8), (CW("c7c", "coats"), "swoosh_up", 0.6),
           (CW("m1b", "trophy"), "ding", 0.8), (CW("m1b", "gold"), "cheer", 0.7),
           (CW("c8", "sock"), "gasp", 0.7), (CW("c8", "slipper") - 0.3, "swoosh_up", 0.7), (CW("c8", "slipper"), "bonk", 1.0),
           (CW("c9", "box"), "riser", 0.5), (CW("c10", "Most"), "ding", 0.7), (CW("c10", "Participation"), "ding", 0.7),
           (CW("c10", "Third"), "womp", 0.7), (CW("m1", "legend"), "cheer", 0.7), (CW("c11", "photo"), "swell", 0.6),
           (CW("c11", "second"), "heart", 0.6),
           (B("c13") - 0.62, "swoosh_up", 0.55), (S_["poll"][0] + 0.12, "pop", 0.8), (S_["poll"][0] + 0.42, "pop", 0.8),
           (CW("c13", "memories"), "ding", 0.9), (CW("c13", "donate"), "ding", 0.9), (CW("c14", "upgrade"), "pop", 0.6),
           (CW("c14", "Follow"), "pop", 0.45), (dur - 0.4, "swoosh_up", 0.7)]
    SFX_EVENTS = sorted(ev)
    SECTIONS = [(S_["hose"][0], S_["bags"][1], 0.0, "bright"), (S_["fan"][0], S_["trophies"][1], 1.0, "bright"),
                (S_["photo"][0], S_["wait"][1], -7.0, "sad"), (S_["poll"][0], dur, 3.0, "bright")]
    DRUMS = [(S_["menu"][0], S_["bags"][1]), (S_["poll"][0], dur - 0.4)]


# ---------------------------------------------------------------- helpers
def marlo(v, t, shot, expr, x=540, dy=0.0, k=K):
    hy = FLOOR - 1180 * k + dy
    arms = ARMS.get(shot)
    pose = arms.pose(t, x, hy, k) if arms else gesture.idle(t)
    M(v, "before", expr, x, hy, k, **pose)
    return pose


def drips(v, t, x, y, n=8):
    for i in range(n):
        ph = ((t * 1.3 + i / n) % 1)
        OE(v, x - 150 + i * 40, y + ph * 600, 7, 11, (120, 190, 255), 2)


def bar(v, t, t0):
    s7.topbar(v, t, t0, BAR)


def sfxw(v, t, t0, text, x, y, col=(255, 230, 80), size=64, rot=-6, hold=1.2):
    s7.sfxw(v, t, t0, text, x, y, col, size, rot, hold)


def bag(v, x, y, s=1.0, col=(40, 44, 56)):
    O(v, [(x - 70 * s, y), (x + 70 * s, y), (x + 60 * s, y - 170 * s), (x - 60 * s, y - 170 * s)], col, 5)
    O(v, [(x - 30 * s, y - 170 * s), (x, y - 210 * s), (x + 30 * s, y - 170 * s)], col, 4)


# ---------------------------------------------------------------- shots
def sh_hose(v, t, a, b, uo=None):
    u = (t - a) if uo is None else uo
    v.cam(1.0, 540, 960, 10 * math.exp(-max(0, u) * 2) + 3, t)
    s7.kitchen(v, t, smoke=0.5)
    slide = 150 * (1 - math.exp(-max(0, u) * 1.5))
    hy = HY
    M(v, "before", "shocked", 600 + slide, hy, K, **gesture.g_flail(max(0, u), 3, 600 + slide, hy, K))
    s6.dot(v, 120, 1760, t, 0.9, lsh=-80, rsh=80)                                   # Dot holding the hose, arms forward
    for i in range(22):                                                             # water jet
        ph = ((t * 3 + i / 22) % 1)
        x = lerp(260, 560 + slide, ph)
        y = lerp(1180, hy + 300, ph) + 30 * math.sin(i)
        OE(v, x, y, 26 + 30 * ph, 18 + 16 * ph, (150, 210, 255), 0)
    drips(v, t, 600 + slide, hy + 200)
    if uo is None:
        sfxw(v, t, 0.1, "FSSHHHH", 760, 520, (150, 210, 255), 70, 6, hold=99)
        sticker(v, "DAY 4", 200, 330, (214, 70, 70), size=60, rot_deg=-4, scale=pop(t, a + 1.9))


def sh_loop8(v, t, a, b):
    sh_hose(v, t, a, b, uo=(t - a) * 0.6)


def sh_menu(v, t, a, b):
    u = t - a
    v.cam(1.0, 540, 960, 0, t)
    s7.kitchen(v, t, smoke=0.2)
    marlo(v, t, "menu", "worried", x=380)
    s6.dot(v, 790, 1760, t, 0.9, lsh=30, rsh=-150 if t > CW("c2", "picked") else -30)
    s7.counter(v, t)
    bar(v, t, CW("c2", "pasta"))
    sticker(v, "YOU WERE SPLIT", 300, 420, (120, 120, 150), size=58, rot_deg=-4, scale=pop(t, CW("c2", "split")))
    if t > CW("c2", "pasta"):
        sticker(v, "DOT'S PICK: FANCY PASTA", 560, 560, GOLD, fg=(30, 30, 40), size=54, rot_deg=3, scale=pop(t, CW("c2", "pasta")), stroke=0)


def sh_clean(v, t, a, b):
    u = t - a
    v.cam(1.0, 540, 960, 0, t)
    s7.kitchen(v, t)
    for i in range(8):
        v2.sparkle(v, 120 + i * 120, 650 + 80 * math.sin(i * 2 + t * 3), 22 + 8 * math.sin(t * 6 + i), (255, 255, 255))
    marlo(v, t, "clean", "flat")
    s7.counter(v, t)
    drips(v, t, 540, HY + 150, 10)
    bar(v, t, a)
    sticker(v, "KITCHEN: CLEAN", 330, 430, (80, 180, 90), size=58, rot_deg=-4, scale=pop(t, CW("c3", "clean")))
    if t > CW("c3", "cleaner"):
        sticker(v, "MARLO: CLEANER", 720, 560, (60, 120, 200), size=58, rot_deg=4, scale=pop(t, CW("c3", "cleaner")))
    sfxw(v, t, CW("c3", "cleaner"), "DRIP DRIP", 760, 760, (150, 210, 255), 52, 6)


def sh_cave(v, t, a, b):
    u = t - a
    v.cam(lerp(1.0, 1.06, clamp(u / (b - a))), 540, 960, 0, t)
    sc.apartment(v, t, 0.9)
    for i in range(10):                                                            # clutter piles
        OR(v, 60 + i * 100, 1580 - (i % 3) * 40, 150 + i * 100, 1700, [(200, 160, 110), (150, 170, 200), (220, 120, 120)][i % 3], 10, 4)
    marlo(v, t, "cave", "worried", x=380)
    s6.dot(v, 800, 1760, t, 0.9, lsh=20, rsh=-20)
    sfxw(v, t, CW("c4", "sound"), "HMMPH", 780, 600, (240, 120, 170), 72, 6, hold=1.6)
    if t > CW("c4", "cave"):
        sticker(v, "NEW NAME: THE CAVE", 520, 420, (120, 100, 80), size=62, rot_deg=-3, scale=pop(t, CW("c4", "cave")))


def sh_rule(v, t, a, b):
    u = t - a
    v.cam(lerp(1.05, 1.12, clamp(u / (b - a))), 640, 940, 0, t)
    sc.apartment(v, t, 0.9)
    s6.dot(v, 640, 1760, t, 1.05, lsh=20, rsh=-170 + 6 * math.sin(t * 8))           # finger up
    OR(v, 190, 420, 890, 620, (250, 250, 240), 16, 7)
    nocam(v, lambda: v.text_screen("RULE 1", 540, 470, 64, (214, 70, 70), stroke_w=0))
    if t > CW("c5", "year"):
        nocam(v, lambda: v.text_screen("1 YEAR UNUSED = GONE", 540, 560, 48, (40, 40, 60), stroke_w=0))


def sh_bread(v, t, a, b):
    u = t - a
    v.cam(1.0, 540, 960, 0, t)
    sc.apartment(v, t, 0.9)
    pose = marlo(v, t, "bread", "worried", x=420)
    OR(v, 560, 1150, 820, 1380, (230, 200, 150), 10, 6)                              # boxed bread maker
    nocam(v, lambda: v.text_screen("BREAD", 690, 1230, 40, (120, 80, 40), stroke_w=0))
    bag(v, 920, 1760, 1.2)
    sticker(v, "STILL IN THE BOX", 520, 430, (120, 100, 80), size=58, rot_deg=-3, scale=pop(t, CW("c6", "box")))
    if t > CW("c6", "twenty"):
        sticker(v, "SINCE: 2018", 720, 580, (214, 70, 70), size=58, rot_deg=4, scale=pop(t, CW("c6", "twenty")))


def sh_junk(v, t, a, b):
    u = t - a
    v.cam(1.0, 540, 960, 0, t)
    sc.apartment(v, t, 0.9)
    marlo(v, t, "junk", "flat", x=380)
    rng = np.random.default_rng(4)
    n = int(41 * clamp((t - CW("c7", "Forty")) / 1.0)) if t > CW("c7", "Forty") else 0
    for i in range(n):                                                              # ketchup packets
        x, y = 640 + rng.uniform(0, 320), 1700 - rng.uniform(0, 160)
        O(v, rot([(x - 20, y - 12), (x + 20, y - 12), (x + 20, y + 12), (x - 20, y + 12)], x, y, rng.uniform(-1, 1)), (220, 50, 40), 2)
    if t > CW("c7", "lamp"):
        O(v, [(760, 1100), (860, 1100), (830, 1000), (790, 1000)], (240, 200, 120), 5)
        v.line([(810, 1100), (810, 1300)], 8, (90, 90, 100))
        sticker(v, "LAMP: NO BULB", 760, 470, (120, 100, 80), size=52, rot_deg=4, scale=pop(t, CW("c7", "lamp")))
    if t > CW("c7", "bulb", 1):
        OE(v, 300, 640, 40, 50, (255, 240, 150), 5)
        sticker(v, "BULB: NO LAMP", 330, 560, (120, 100, 80), size=52, rot_deg=-4, scale=pop(t, CW("c7", "bulb", 1)))
    sticker(v, "KETCHUP PACKETS: 41", 520, 400, (214, 70, 70), size=54, rot_deg=-2, scale=pop(t, CW("c7", "Forty")))


def sh_bags(v, t, a, b):
    u = t - a
    v.cam(1.0, 540, 960, 0, t)
    sc.apartment(v, t, 0.9)
    nb = min(9, int(1 + (t - a) * 4))
    for i in range(nb):
        bag(v, 620 + (i % 3) * 140, 1760 - (i // 3) * 150, 0.9)
    marlo(v, t, "bags", "excited" if t > CW("c7b", "snacks") else "flat", x=330)
    bag(v, 330, 1760, 0.9, (240, 190, 60))
    sticker(v, "DOT: 9 BAGS", 760, 430, (240, 120, 170), size=58, rot_deg=4, scale=pop(t, CW("c7b", "nine")))
    if t > CW("c7b", "one"):
        sticker(v, "MARLO: 1 BAG (SNACKS)", 450, 580, (240, 190, 60), fg=(30, 30, 40), size=52, rot_deg=-3, scale=pop(t, CW("c7b", "one")), stroke=0)


def sh_bike(v, t, a, b):
    u = t - a
    v.cam(1.0, 540, 960, 0, t)
    sc.apartment(v, t, 0.9)
    gone = t > CW("c7c", "coats")
    x0 = 700
    OE(v, x0 - 120, 1660, 70, 70, (60, 64, 84), 8)                                 # exercise bike
    OE(v, x0 + 120, 1660, 70, 70, (60, 64, 84), 8)
    v.line([(x0 - 120, 1660), (x0, 1450), (x0 + 120, 1660)], 14, (200, 60, 60))
    v.line([(x0, 1450), (x0 + 80, 1280)], 12, (200, 60, 60))
    OR(v, x0 - 60, 1420, x0 + 30, 1450, (40, 40, 50), 8, 4)
    if not gone:
        for i, c in enumerate([(120, 90, 200), (90, 160, 120), (220, 120, 60)]):
            O(v, [(x0 + 30 - i * 30, 1250 + i * 20), (x0 + 150 - i * 30, 1250 + i * 20), (x0 + 130, 1520), (x0 - 30, 1520)], c, 5)
    marlo(v, t, "bags", "worried" if not gone else "flat", x=300)
    sticker(v, "COAT RACK?", 700, 430, (120, 100, 80), size=60, rot_deg=4, scale=pop(t, CW("c7c", "coat")))
    if gone:
        sticker(v, "BIKE: STAYS", 520, 580, (80, 180, 90), size=58, rot_deg=-3, scale=pop(t, CW("c7c", "coats")))


def sh_medal(v, t, a, b):
    u = t - a
    v.cam(lerp(1.0, 1.08, clamp(u / (b - a))), 540, 940, 0, t)
    sc.closet(v, t)
    arms = gesture.Arms(seed=0.5).add(CW("m1b", "holds") - 0.2, 2.0, "fistpump", side="R")
    pose = arms.pose(t, 540, HY, K)
    M(v, "before", "excited" if t > CW("m1b", "holds") else "smirk_l", 540, HY, K, **pose)
    hx, hy = body.hand_pos(540, HY, K, "R", pose["rsh"], pose["rel"], pose.get("bob", 0))
    O(v, [(hx - 45, hy - 150), (hx + 45, hy - 150), (hx + 25, hy - 80), (hx - 25, hy - 80)], (210, 160, 90), 5)
    v.line([(hx, hy - 80), (hx, hy - 20)], 10, (210, 160, 90))
    for i in range(6):
        v2.sparkle(v, hx - 120 + i * 50, hy - 200 + 30 * math.sin(t * 5 + i), 18, GOLD)
    sticker(v, "PARTICIPATION", 520, 430, (210, 160, 90), size=58, rot_deg=-3, scale=pop(t, CW("m1b", "trophy")))
    if t > CW("m1b", "gold"):
        sticker(v, "FEELS LIKE: GOLD", 700, 580, GOLD, fg=(30, 30, 40), size=56, rot_deg=4, scale=pop(t, CW("m1b", "gold")), stroke=0)


def sh_fan(v, t, a, b):
    u = t - a
    hit = CW("c8", "slipper")
    v.cam(1.0, 540, 960, 10 * math.exp(-(t - hit) * 6) if t > hit else 0, t)
    sc.ceiling(v, t)
    a0 = t * 4
    v.line([(540, 0), (540, 440)], 14, (120, 120, 130))
    OE(v, 540, 480, 70, 46, (90, 90, 104), 6)
    for i in range(4):
        ang = a0 + i * math.pi / 2
        O(v, [(540 + 70 * math.cos(ang), 480 + 24 * math.sin(ang)), (540 + 440 * math.cos(ang - 0.12), 480 + 150 * math.sin(ang - 0.12)),
              (540 + 440 * math.cos(ang + 0.12), 480 + 150 * math.sin(ang + 0.12))], (150, 110, 80), 6)
    if t < hit:
        ex, ey = 540 + 430 * math.cos(a0), 480 + 148 * math.sin(a0)
        O(v, rot([(ex - 30, ey), (ex + 30, ey), (ex + 34, ey + 130), (ex - 44, ey + 140)], ex, ey, math.sin(a0) * 0.5), (255, 160, 60), 5)
    else:
        dt = t - hit
        sy = min(480 + 1600 * dt * dt, 1700)
        O(v, [(760, sy), (820, sy), (824, sy + 130), (744, sy + 140)], (255, 160, 60), 5)
    sticker(v, "SOCK: STILL THERE", 520, 700, (214, 70, 70), size=60, rot_deg=-3, scale=pop(t, CW("c8", "sock")))
    marlo(v, t, "fan", "shocked" if t > hit else "worried", x=320, k=0.62)
    s6.dot(v, 820, 1760, t, 0.85, lsh=20, rsh=-170 if t < hit else -60)
    if t > hit - 0.35 and t < hit:                                                  # the slipper flies
        k_ = (t - hit + 0.35) / 0.35
        OE(v, lerp(820, 760, k_), lerp(1100, 560, k_), 40, 18, (240, 120, 170), 4)
    sfxw(v, t, hit, "THWACK", 760, 420, (255, 230, 80), 80, 6)


def sh_closet(v, t, a, b):
    u = t - a
    v.cam(lerp(1.0, 1.08, clamp(u / (b - a))), 540, 980, 0, t)
    sc.closet(v, t)
    marlo(v, t, "closet", "shocked" if t > CW("c9", "trophies") else "worried")
    if t > CW("c9", "box"):
        OR(v, 380, 1180, 700, 1330, (190, 140, 90), 10, 6)
        nocam(v, lambda: v.text_screen("OLD STUFF", 540, 1255, 44, (90, 60, 30), stroke_w=0))
    if t > CW("c9", "trophies"):
        sticker(v, "TROPHIES FOUND: 3", 520, 430, GOLD, fg=(30, 30, 40), size=58, rot_deg=-3, scale=pop(t, CW("c9", "trophies")), stroke=0)


def trophy(v, x, y, label, col):
    O(v, [(x - 70, y - 220), (x + 70, y - 220), (x + 40, y - 120), (x - 40, y - 120)], col, 6)
    v.line([(x, y - 120), (x, y - 50)], 14, col)
    OR(v, x - 70, y - 50, x + 70, y, (90, 60, 40), 6, 5)
    nocam(v, lambda: v.text_screen(label, x, y + 40, 34, (255, 255, 255), stroke_w=6))


def sh_trophies(v, t, a, b):
    u = t - a
    v.cam(1.0, 540, 960, 0, t)
    sc.closet(v, t)
    marlo(v, t, "trophies", "excited" if t > B("m1") else "smirk_l", x=540, dy=60)
    O(v, [(-40, 1190), (1120, 1190), (1120, 1250), (-40, 1250)], (150, 100, 70), 6)
    for i, (w, lab, col) in enumerate([("Most", "MOST IMPROVED", (200, 200, 210)), ("Participation", "PARTICIPATION", (210, 160, 90)),
                                        ("Third", "3RD OF 3", (190, 120, 80))]):
        if t > CW("c10", w):
            trophy(v, 200 + i * 340, 1190, lab, col)
    if t > B("m1"):
        s3.bubble(v, "I was eleven. I was a legend.", 520, 430, 50, 1.0)


def kid(v, x, y, hair, shirt, s=1.0):
    O(v, [(x - 50 * s, y), (x + 50 * s, y), (x + 40 * s, y - 180 * s), (x - 40 * s, y - 180 * s)], shirt, 4)
    OE(v, x, y - 240 * s, 56 * s, 60 * s, (236, 196, 160), 4)
    OE(v, x, y - 280 * s, 60 * s, 30 * s, hair, 3)
    for sg in (-1, 1):
        v.circ(x + sg * 20 * s, y - 240 * s, 6 * s, (30, 30, 40))
    v.line([(x - 18 * s, y - 210 * s), (x, y - 200 * s), (x + 18 * s, y - 210 * s)], 4, (120, 60, 60))


def sh_photo(v, t, a, b):
    u = t - a
    v.cam(lerp(1.0, 1.1, clamp(u / (b - a))), 540, 820, 0, t)
    sc.closet(v, t)
    def photo():
        O(v, rot([(170, 300), (910, 300), (910, 1120), (170, 1120)], 540, 710, -0.04), (250, 250, 245), 8)
        O(v, rot([(210, 340), (870, 340), (870, 1000), (210, 1000)], 540, 670, -0.04), (180, 210, 230), 4)
        O(v, [(470, 980), (610, 980), (560, 840), (520, 840)], (130, 90, 60), 5)                     # cardboard volcano
        OE(v, 540, 830, 30, 12, (230, 70, 40), 3)
        kid(v, 340, 990, (98, 70, 54), (230, 180, 60))                                                # young Marlo
        kid(v, 740, 990, (40, 30, 30), (150, 84, 214))                                                # young Priya
        OR(v, 640, 380, 840, 440, (200, 200, 210), 10, 4)
        v.text_screen("2ND PLACE", 740, 410, 34, (40, 40, 60), stroke_w=0)
        v.text_screen("SCIENCE FAIR", 540, 1060, 44, (60, 60, 80), stroke_w=0)
    photo()
    if t > CW("c11", "second"):
        sticker(v, "MARLO + PRIYA", 520, 1250, (150, 84, 214), size=58, rot_deg=-3, scale=pop(t, CW("c11", "Marlo")))


def sh_wait(v, t, a, b):
    u = t - a
    v.cam(lerp(1.0, 1.06, clamp(u / (b - a))), 540, 960, 0, t)
    sc.closet(v, t)
    marlo(v, t, "wait", blinky(t, "worried", "tired_blink", 2.6), x=380)
    s6.dot(v, 790, 1760, t, 0.9, lsh=-70, rsh=70)
    OR(v, 660, 1120, 920, 1240, (190, 140, 90), 10, 6)
    bar(v, t, a)
    if t > CW("c11b", "waits"):
        sticker(v, "KEEP IT?", 520, 450, GOLD, fg=(30, 30, 40), size=80, rot_deg=-3, scale=pop(t, CW("c11b", "waits")), stroke=0)


def card_pic_keep(v, T, t):
    O(v, [T(-80, -140), T(80, -140), T(50, -30), T(-50, -30)], (230, 190, 70), 6)
    v.line([T(0, -30), T(0, 40)], 14, (230, 190, 70))
    OR(v, *T(-90, 40), *T(90, 90), (110, 70, 40), 6, 5)
    s3.heart(v, *T(140, -110), 30)


def card_pic_donate(v, T, t):
    OR(v, *T(-150, -60), *T(150, 110), (190, 140, 90), 8, 6)
    O(v, [T(-150, -60), T(-60, -150), T(60, -150), T(150, -60)], (210, 160, 110), 5)
    v.line([T(-40, 20), T(40, 20)], 8, (90, 60, 30))
    s3.heart(v, *T(0, 0), 26)


def sh_poll8(v, t, a, b):
    u = t - a
    v.cam(1.0, 540, 960, 0, t)
    sc.closet(v, t)
    a_in, b_in = ease_back((u - 0.1) / 0.35), ease_back((u - 0.35) / 0.35)
    ta = (CW("c13", "memories"), CW("c13", "memories") + 1.5)
    tb = (CW("c13", "donate"), CW("c13", "donate") + 1.6)
    ba = 1.0 if ta[0] - 0.4 <= t < ta[1] else 0.0
    bb = 1.0 if tb[0] - 0.4 <= t < tb[1] else 0.0
    bob = 6 * math.sin(t * 2.4)
    if a_in > 0:
        draw_card(v, lerp(-300, 268, min(1, a_in)), 560 + bob, -5, 0.85 * min(1.0, max(a_in, 0.2)), "A", "KEEP THE|MEMORIES", "THE BOX?", (230, 170, 40), card_pic_keep, t, ba)
    if b_in > 0:
        draw_card(v, lerp(1380, 780, min(1, b_in)), 560 - bob, 5, 0.85 * min(1.0, max(b_in, 0.2)), "B", "DONATE|EVERYTHING", "THE BOX?", (80, 160, 120), card_pic_donate, t, bb)
    if u > 0.45:
        nocam(v, lambda: v.text_screen("VS", 524, 560, 100, GOLD, stroke_w=12, scale=pop(t, a + 0.45)))
    arms = gesture.Arms(seed=2.0)
    arms.add(ta[0] - 0.4, 1.8, "point", side="L", tx=0, ty=700).add(tb[0] - 0.4, 1.9, "point", side="R", tx=1080, ty=700)
    expr = "smirk_l" if ba else "smirk_r" if bb else blinky(t, "tired", "tired_blink", 3.0, 0.8)
    M(v, "before", expr, 520, 1235, 0.55, **arms.pose(t, 520, 1235, 0.55))
    if CW("c13", "Comment") < t < B("c14"):
        sticker(v, "COMMENT A OR B!", 300, 960, GOLD, fg=(30, 30, 40), size=50, rot_deg=-3, scale=pop(t, CW("c13", "Comment")), stroke=0)
    if t > CW("c14", "upgrade"):
        sticker(v, "WHAT ELSE SHOULD HE UPGRADE?", 520, 1440, (80, 90, 170), size=46, rot_deg=0, scale=pop(t, CW("c14", "upgrade")))
    if t > CW("c14", "Follow"):
        sticker(v, "FOLLOW · DAY 5 ›", 680, 960, (255, 80, 150), size=50, rot_deg=3, scale=pop(t, CW("c14", "Follow")))


FN = {"hose": sh_hose, "menu": sh_menu, "clean": sh_clean, "cave": sh_cave, "rule": sh_rule, "bread": sh_bread, "junk": sh_junk,
      "bags": sh_bags, "bike": sh_bike, "medal": sh_medal, "fan": sh_fan, "closet": sh_closet, "trophies": sh_trophies, "photo": sh_photo, "wait": sh_wait,
      "poll": sh_poll8, "loop": sh_loop8}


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
        if name == "photo" and a <= t < b:
            return tint_sepia(img, 0.35)
    return img
