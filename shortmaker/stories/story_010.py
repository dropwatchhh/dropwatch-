"""Story 010 — "Day 6: The Fridge" (The Voicemail). Day 5's dance vote had zero real votes, so the episode says "you were split" and
Dot picks a slow dance (story choice, no invented counts). Priya calls; Marlo hides his phone in the fridge; he finds 47 unheard
voicemails from her over five years ("I saved you a seat" calls back to Day 0's graduation). Ends on A/B: call her now vs write a letter first.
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
import story_006 as s6
import story_007 as s7
from story_002v2 import M, B, E, C, sticker, pop, nocam, OR, O, OE, OUT, blinky, tint_sepia
from story_002 import draw_card

TITLE = "Day 6: The Fridge"
CUES = v2.CUES
VOICE = dict(voice="am_adam")
GOLD = (255, 200, 60)
CAPTION_X, CAPTION_MAXW = 500, 780

N = lambda i, t, **k: dict(id=i, text=t, **k)
NARRATION = [
    N("g1", "Day six. Priya is calling. Marlo just hid his phone in the fridge.", gap=0.35, speed=1.15),
    N("g2", "Let's back up. You were split on the dance. So Dot picked. A slow dance.", gap=0.15, speed=1.2),
    N("g3", "Dot leads. Marlo follows. Dot steps on his foot. On purpose. For balance.", gap=0.15, speed=1.2),
    N("g4", "Twenty four days left. Then his phone lights up. Priya is calling. Marlo freezes.", gap=0.15, speed=1.2),
    N("g5", "He has not talked to Priya on the phone in five years. Just texts. Mostly, lol.", gap=0.15, speed=1.15),
    N("g6", "So the phone goes in the fridge. It keeps ringing. Inside the fridge.", gap=0.15, speed=1.2),
    N("g6b", "Marlo hides behind the couch. From his own fridge.", gap=0.15, speed=1.15),
    N("g7", "Dot opens the fridge. She hands him the phone. And a slice of cheese, for courage.", gap=0.15, speed=1.2),
    N("g8", "Too late. Voicemail.", gap=0.15, speed=1.0),
    N("g9", "Then Marlo sees it. Forty seven unheard voicemails. All from Priya. Over five years.", gap=0.2, speed=1.15),
    N("g9b", "He never listened to a single one. He thought they would be bad news. They were not.", gap=0.2, speed=1.12),
    N("g10", "He plays the oldest one.", gap=0.2, speed=1.1),
    N("tp", "Hey, it's me. I saved you a seat. Call me back, okay?", gap=0.3, speed=1.0, voice_name="af_heart"),
    N("g11", "He plays the newest one. From today.", gap=0.25, speed=1.1),
    N("tp2", "Hey. It's still me. Still saving you a seat.", gap=0.3, speed=0.95, voice_name="af_heart"),
    N("g12", "Marlo sits down. Dot sits next to him. She doesn't say anything. She just stays.", gap=0.35, speed=1.05),
    N("g12b", "Then Dot takes the cheese back. She says that is enough courage for one day.", gap=0.3, speed=1.12),
    N("g13", "You decide. Comment letter A, he calls her right now. Or letter B, he writes her a letter first.", gap=0.35, speed=1.12),
    N("g14", "And tell us what else Marlo should upgrade. Follow to see the winner.", gap=0.3, speed=1.15),
]
TXT = {n["id"]: n["text"].split() for n in NARRATION}
HOOK = dict(lines=["HE HID", "HIS PHONE"], start=0.0, end=1.9)
DURATION = 66.0
SHOTS, SFX_EVENTS, SECTIONS, DRUMS, FLASHES, WHIPS = [], [], [], [], [], []
BLACK_FROM = 999.0
ARMS = {}
K, FLOOR = 0.74, 1760
HY = FLOOR - 1180 * K
BAR = "24 DAYS LEFT  ·  NEXT: THE PHONE CALL"


def CW(l, word, nth=0):
    hits = [i for i, x in enumerate(TXT[l]) if word.lower() in x.lower()]
    return C(l, hits[min(nth, len(hits) - 1)])


def setup():
    global DURATION, SHOTS, SFX_EVENTS, SECTIONS, DRUMS, FLASHES, WHIPS, ARMS
    dur = E("g14") + 1.95 + 0.4
    DURATION = round(dur, 2)
    L = lambda n: B(n) - 0.05
    SHOTS = [
        ("hide", 0.0, L("g2")), ("dance", L("g2"), L("g4")), ("ring", L("g4"), L("g5")), ("texts", L("g5"), L("g6")),
        ("chilled", L("g6"), L("g6b")), ("couch", L("g6b"), L("g7")), ("cheese", L("g7"), L("g8")), ("missed", L("g8"), L("g9")), ("unheard", L("g9"), L("g9b")), ("never", L("g9b"), L("g10")),
        ("oldest", L("g10"), L("g11")), ("newest", L("g11"), L("g12")), ("stay", L("g12"), L("g12b")), ("cheeseback", L("g12b"), B("g13") - 0.45),
        ("poll", B("g13") - 0.45, dur - 0.4), ("loop", dur - 0.4, dur),
    ]
    S_ = {n: (a, b) for n, a, b in SHOTS}
    WHIPS = [(S_["dance"][0], 0.12), (S_["ring"][0], 0.1)]
    FLASHES = [(0.0, 0.3), (CW("g3", "foot"), 0.3)]
    ARMS = {
        "hide": gesture.Arms(seed=0.2).add(0.0, 2.5, "tug", tx=540 + 300, ty=HY + 330),
        "dance": gesture.Arms(seed=0.4).add(S_["dance"][0], S_["dance"][1] - S_["dance"][0], "tug", tx=640, ty=HY + 230),
        "ring": gesture.Arms(seed=0.9).add(CW("g4", "freezes") - 0.1, 1.4, "shrug"),
        "cheese": gesture.Arms(seed=0.5).add(CW("g7", "hands"), S_["cheese"][1] - CW("g7", "hands"), "phone"),
        "never": gesture.Arms(seed=0.7).add(0, 999, "phone"),
        "oldest": gesture.Arms(seed=0.3).add(S_["oldest"][0], S_["oldest"][1] - S_["oldest"][0], "phone"),
        "newest": gesture.Arms(seed=0.6).add(S_["newest"][0], 1.5, "phone").add(B("tp2"), E("tp2") - B("tp2") + 0.6, "heart"),
    }
    ev = [(0.0, "ding", 0.9), (0.25, "ding", 0.9), (0.5, "impact", 0.8), (0.55, "shiver", 0.7), (0.9, "ding", 0.5)]
    for n, a, b in SHOTS[1:]:
        ev.append((a, "whoosh", 0.4))
    ev += [(CW("g2", "back"), "scratch", 0.8), (CW("g2", "split"), "womp", 0.5), (CW("g2", "slow"), "heart", 0.7),
           (CW("g3", "foot"), "impact", 0.9), (CW("g3", "balance"), "boing", 0.5),
           (CW("g4", "Twenty"), "tick", 0.6), (CW("g4", "lights"), "ding", 0.9), (CW("g4", "lights") + 0.35, "ding", 0.9), (CW("g4", "freezes"), "shiver", 0.8),
           (CW("g5", "five"), "womp", 0.5), (CW("g5", "lol"), "pop", 0.7),
           (CW("g6", "fridge"), "impact", 0.6), (CW("g6", "ringing"), "ding", 0.4), (CW("g6", "Inside"), "ding", 0.4),
           (CW("g6b", "couch"), "scuff", 0.6), (CW("g6b", "fridge"), "boing", 0.5),
           (CW("g9b", "never"), "swell", 0.5), (CW("g9b", "not"), "heart", 0.6),
           (CW("g12b", "cheese"), "pop", 0.7), (CW("g12b", "enough"), "boing", 0.5),
           (CW("g7", "opens"), "whoosh", 0.6), (CW("g7", "cheese"), "ding", 0.7),
           (B("g8"), "buzz", 0.5), (CW("g8", "Voicemail"), "womp", 0.8),
           (CW("g9", "Forty"), "impact", 0.6), (CW("g9", "five"), "swell", 0.6),
           (CW("g10", "oldest"), "tick", 0.6), (CW("tp", "seat"), "heart", 0.6), (CW("g11", "today"), "tick", 0.6),
           (B("g13") - 0.62, "swoosh_up", 0.55), (S_["poll"][0] + 0.12, "pop", 0.8), (S_["poll"][0] + 0.42, "pop", 0.8),
           (CW("g13", "calls"), "ding", 0.9), (CW("g13", "writes"), "ding", 0.9), (CW("g14", "upgrade"), "pop", 0.6),
           (CW("g14", "Follow"), "pop", 0.45), (dur - 0.4, "swoosh_up", 0.7)]
    SFX_EVENTS = sorted(ev)
    SECTIONS = [(S_["hide"][0], S_["cheese"][1], 0.0, "bright"), (S_["missed"][0], S_["stay"][1], -8.0, "sad"), (S_["poll"][0], dur, 2.0, "bright")]
    DRUMS = [(S_["dance"][0], S_["cheese"][1]), (S_["poll"][0], dur - 0.4)]


def marlo(v, t, shot, expr, x=540, dy=0.0):
    arms = ARMS.get(shot)
    pose = arms.pose(t, x, HY + dy, K) if arms else gesture.idle(t)
    M(v, "before", expr, x, HY + dy, K, **pose)
    return pose


def bar(v, t, t0):
    s7.topbar(v, t, t0, BAR)


def sfxw(v, t, t0, text, x, y, col=(255, 230, 80), size=64, rot=-6, hold=1.2):
    s7.sfxw(v, t, t0, text, x, y, col, size, rot, hold)


def big_fridge(v, t, open_=0.0, inside=True):
    OR(v, 640, 420, 1040, 1760, (230, 232, 240), 18, 8)                          # body
    if open_ > 0:
        OR(v, 660, 440, 1020, 1740, (210, 236, 250), 12, 5)                      # inside, cold
        for y in (760, 1080, 1400):
            v.line([(660, y), (1020, y)], 8, (190, 200, 214))
        OR(v, 700, 1300, 800, 1400, (255, 220, 120), 10, 4)                      # cheese
        OE(v, 920, 1340, 60, 50, (230, 80, 60), 4)                               # tomato
        w = 380 * (1 - open_)
        O(v, [(640, 420), (640 - 300 * open_, 460), (640 - 300 * open_, 1720), (640, 1760)], (220, 222, 232), 7)   # door swung open
    else:
        v.line([(660, 900), (1020, 900)], 6, (180, 184, 196))
        OR(v, 990, 600, 1010, 840, (180, 184, 196), 6, 3)


def phone_in(v, t, x, y, glow=True, label="PRIYA CALLING"):
    OR(v, x - 70, y - 120, x + 70, y + 120, (24, 26, 36), 20, 5)
    shake = 6 * math.sin(t * 50) if glow else 0
    OR(v, x - 58 + shake, y - 104, x + 58 + shake, y + 104, (120, 210, 150) if glow else (60, 64, 90), 14, 3)
    if glow:
        nocam(v, lambda: v.text_screen(label.split()[0], x + shake, y - 20, 30, (255, 255, 255), stroke_w=4))


def phone_screen(v, draw):
    def f():
        OR(v, 140, 280, 900, 1440, (24, 26, 36), 70, 9)
        OR(v, 170, 330, 870, 1400, (236, 240, 248), 40, 5)
        draw()
    nocam(v, f)


# ---------------------------------------------------------------- shots
def sh_hide(v, t, a, b, uo=None):
    u = (t - a) if uo is None else uo
    v.cam(lerp(1.1, 1.0, clamp(max(0, u) / 0.6)), 600, 980, 8 * math.exp(-max(0, u) * 4), t)
    s7.kitchen(v, t)
    big_fridge(v, t, open_=max(0.0, 1 - max(0, u) / 0.5))
    if u < 0.5:
        phone_in(v, t, 840, 1060)
    marlo(v, t, "hide", "shocked", x=380)
    if uo is None:
        sfxw(v, t, 0.0, "RING RING", 300, 520, (120, 210, 150), 70, -6, hold=0.6)
        sfxw(v, t, 0.5, "SLAM", 820, 560, (255, 230, 80), 84, 8, hold=1.2)
        sticker(v, "DAY 6", 200, 330, (214, 70, 70), size=60, rot_deg=-4, scale=pop(t, a + 1.9))
        if t > CW("g1", "fridge"):
            sticker(v, "PHONE: IN THE FRIDGE", 520, 760, (60, 120, 200), size=56, rot_deg=-3, scale=pop(t, CW("g1", "fridge")))


def sh_loop10(v, t, a, b):
    sh_hide(v, t, a, b, uo=-0.25 + (t - a) * 0.5)


def sh_dance(v, t, a, b):
    u = t - a
    sw = math.sin(u * 2.2)
    v.cam(1.04, 540, 960, 0, t)
    sc.apartment(v, t, 0.7)
    for i in range(5):
        v2.sparkle(v, 150 + i * 200, 380 + 30 * math.sin(t * 2 + i), 18, (255, 220, 180))
    s6.dot(v, 700 + 20 * sw, 1760, t, 0.9, lsh=-60, rsh=60)
    M(v, "before", "worried" if t < CW("g3", "foot") else "shocked", 460 + 20 * sw, HY, K,
      **ARMS["dance"].pose(t, 460 + 20 * sw, HY, K))
    sticker(v, "YOU WERE SPLIT", 300, 430, (120, 120, 150), size=56, rot_deg=-4, scale=pop(t, CW("g2", "split")))
    if t > CW("g2", "slow"):
        sticker(v, "DOT'S PICK: SLOW DANCE", 600, 580, GOLD, fg=(30, 30, 40), size=52, rot_deg=3, scale=pop(t, CW("g2", "slow")), stroke=0)
    if t > CW("g3", "leads"):
        sticker(v, "LEADER: DOT", 760, 760, (240, 120, 170), size=52, rot_deg=-3, scale=pop(t, CW("g3", "leads")))
    sfxw(v, t, CW("g3", "foot"), "STOMP", 520, 1460, (255, 150, 90), 64, 6)


def sh_ring(v, t, a, b):
    lit = t > CW("g4", "lights")
    v.cam(1.0, 540, 960, 0, t)
    sc.apartment(v, t, 0.9)
    marlo(v, t, "ring", "shocked" if lit else "smirk_l", x=380)
    OR(v, 600, 1240, 1000, 1290, (150, 100, 70), 8, 5)                             # side table
    phone_in(v, t, 800, 1120, glow=lit)
    bar(v, t, a)
    if lit:
        sticker(v, "PRIYA CALLING", 760, 860, (120, 210, 150), size=56, rot_deg=4, scale=pop(t, CW("g4", "lights")))
        sfxw(v, t, CW("g4", "lights"), "RING RING", 300, 560, (120, 210, 150), 64, -6, hold=2.0)
    if t > CW("g4", "freezes"):
        sticker(v, "MARLO: FROZEN", 380, 430, (150, 200, 255), fg=(30, 30, 40), size=56, rot_deg=-3, scale=pop(t, CW("g4", "freezes")), stroke=0)


def sh_texts(v, t, a, b):
    v.cam(1.0, 540, 960, 0, t)
    sc.gradient_bg(v, (30, 34, 56), (60, 64, 100))
    msgs = [("Priya", "Happy birthday!!", 0.2), ("Marlo", "lol", 0.6), ("Priya", "Are you coming Saturday?", 1.0), ("Marlo", "lol", 1.4),
            ("Priya", "Miss you", 1.8), ("Marlo", "lol", 2.2)]
    def draw():
        v.text_screen("Priya", 520, 390, 64, (40, 40, 60), stroke_w=0)
        y = 500
        for who, txt, dt in msgs:
            if t > a + dt:
                me = who == "Marlo"
                w = 120 + 22 * len(txt)
                x0 = 840 - w if me else 200
                OR(v, x0, y, x0 + w, y + 90, (90, 150, 255) if me else (220, 222, 232), 30, 3)
                v.text_screen(txt, x0 + w / 2, y + 45, 40, (255, 255, 255) if me else (40, 40, 60), stroke_w=0)
                y += 120
    phone_screen(v, draw)
    if t > CW("g5", "five"):
        sticker(v, "LAST PHONE CALL: 5 YEARS AGO", 520, 1440, (214, 70, 70), size=46, rot_deg=-2, scale=pop(t, CW("g5", "five")))


def sh_chilled(v, t, a, b):
    v.cam(lerp(1.0, 1.1, clamp((t - a) / (b - a))), 840, 1000, 3 * math.sin(t * 40), t)
    s7.kitchen(v, t)
    big_fridge(v, t, 0.0)
    for i in range(8):                                                            # frost sparkle
        v2.sparkle(v, 680 + i * 45, 470 + 30 * math.sin(i * 2), 14, (220, 240, 255))
    sfxw(v, t, CW("g6", "ringing"), "ring ring", 840, 1100, (150, 210, 255), 46, 4, hold=0.8)
    sfxw(v, t, CW("g6", "Inside"), "ring ring", 820, 1260, (150, 210, 255), 46, -4, hold=1.0)
    sticker(v, "PHONE: CHILLED", 520, 430, (150, 210, 255), fg=(30, 30, 40), size=60, rot_deg=-3, scale=pop(t, a + 0.2), stroke=0)


def sh_couch(v, t, a, b):
    v.cam(1.0, 540, 1000, 0, t)
    sc.apartment(v, t, 0.9)
    M(v, "before", "peek_r", 420, HY + 230, K, **gesture.idle(t))
    O(v, [(100, 1420), (980, 1420), (1000, 1760), (80, 1760)], (70, 80, 150), 8)
    OR(v, 60, 1320, 1020, 1430, (90, 100, 170), 30, 7)
    sticker(v, "HIDING FROM: THE FRIDGE", 520, 430, (60, 120, 200), size=54, rot_deg=-3, scale=pop(t, CW("g6b", "fridge")))
    sfxw(v, t, a + 0.3, "ring ring", 860, 760, (150, 210, 255), 44, 4, hold=2.0)


def sh_never(v, t, a, b):
    v.cam(lerp(1.0, 1.08, clamp((t - a) / (b - a))), 540, 940, 0, t)
    sc.apartment(v, t, 0.6)
    pose = marlo(v, t, "never", "worried")
    hx, hy = body.hand_pos(540, HY, K, "R", pose["rsh"], pose["rel"], pose.get("bob", 0))
    phone_in(v, t, 540, hy - 60, glow=False)
    sticker(v, "LISTENED TO: 0", 520, 430, (120, 120, 150), size=58, rot_deg=-3, scale=pop(t, CW("g9b", "never")))
    if t > CW("g9b", "bad"):
        sticker(v, "BAD NEWS?", 360, 600, (214, 70, 70), size=56, rot_deg=-4, scale=pop(t, CW("g9b", "bad")))
    if t > CW("g9b", "not"):
        sticker(v, "NOPE.", 720, 600, (80, 180, 90), size=60, rot_deg=4, scale=pop(t, CW("g9b", "not")))


def sh_cheeseback(v, t, a, b):
    v.cam(1.0, 540, 1000, 0, t)
    sc.apartment(v, t, 0.6)
    M(v, "before", "smirk_l" if t > CW("g12b", "enough") else "flat", 420, HY + 180, K, **gesture.idle(t))
    s6.dot(v, 740, 1760 + 30, t, 0.85, lsh=20, rsh=-150 if t > CW("g12b", "cheese") else -20)
    if t > CW("g12b", "cheese"):
        OR(v, 780, 1040, 860, 1110, (255, 220, 120), 8, 4)
    O(v, [(100, 1420), (980, 1420), (1000, 1760), (80, 1760)], (70, 80, 150), 8)
    OR(v, 60, 1340, 1020, 1440, (90, 100, 170), 30, 7)
    if t > CW("g12b", "enough"):
        sticker(v, "COURAGE: ENOUGH FOR TODAY", 520, 430, (255, 220, 120), fg=(30, 30, 40), size=50, rot_deg=-3, scale=pop(t, CW("g12b", "enough")), stroke=0)


def sh_cheese(v, t, a, b):
    op = clamp((t - CW("g7", "opens")) / 0.4)
    v.cam(1.0, 540, 960, 0, t)
    s7.kitchen(v, t)
    big_fridge(v, t, open_=op)
    pose = marlo(v, t, "cheese", "worried", x=300)
    s6.dot(v, 560, 1760, t, 0.85, lsh=-60, rsh=60)
    if t > CW("g7", "hands"):
        hx, hy = body.hand_pos(300, HY, K, "R", pose["rsh"], pose["rel"], pose.get("bob", 0))
        phone_in(v, t, hx, hy - 40)
    if t > CW("g7", "cheese"):
        sticker(v, "CHEESE: FOR COURAGE", 520, 430, (255, 220, 120), fg=(30, 30, 40), size=56, rot_deg=-3, scale=pop(t, CW("g7", "cheese")), stroke=0)


def sh_missed(v, t, a, b):
    v.cam(1.0, 540, 960, 0, t)
    sc.gradient_bg(v, (30, 34, 56), (60, 64, 100))
    def draw():
        v.text_screen("Missed call", 520, 520, 64, (214, 70, 70), stroke_w=0)
        v.text_screen("Priya", 520, 620, 80, (40, 40, 60), stroke_w=0)
        OR(v, 260, 760, 780, 880, (236, 236, 246), 30, 3)
        v.text_screen("Voicemail (1)", 520, 820, 48, (90, 90, 120), stroke_w=0)
    phone_screen(v, draw)
    sfxw(v, t, CW("g8", "Voicemail"), "BEEP", 760, 1440, (255, 230, 80), 64, 6)


def sh_unheard(v, t, a, b):
    u = t - a
    v.cam(1.0, 540, 960, 0, t)
    sc.gradient_bg(v, (30, 34, 56), (60, 64, 100))
    years = ["Today", "2 weeks ago", "May", "Last year", "2 years ago", "3 years ago", "4 years ago", "5 years ago"]
    scroll = 200 * clamp((u - 0.8) / 2.5)
    def draw():
        v.text_screen("Voicemail", 520, 400, 60, (40, 40, 60), stroke_w=0)
        for i, yr in enumerate(years):
            y = 500 + i * 110 - scroll
            if 450 < y < 1340:
                OR(v, 200, y, 840, y + 90, (226, 232, 246), 20, 2)
                v.circ(240, y + 45, 12, (60, 120, 255))
                v.text_screen(f"Priya  ·  {yr}", 540, y + 45, 40, (40, 40, 60), stroke_w=0)
    phone_screen(v, draw)
    if t > CW("g9", "Forty"):
        sticker(v, "UNHEARD: 47", 520, 1440, (214, 70, 70), size=70, rot_deg=-3, scale=pop(t, CW("g9", "Forty")))


def player(v, t, a, label, t0, t1):
    k = clamp((t - t0) / max(0.5, t1 - t0))
    def draw():
        v.text_screen("Priya", 520, 450, 70, (40, 40, 60), stroke_w=0)
        v.text_screen(label, 520, 540, 44, (110, 110, 140), stroke_w=0)
        OR(v, 220, 700, 820, 720, (210, 214, 230), 8, 0)
        OR(v, 220, 700, 220 + 600 * k, 720, (150, 84, 214), 8, 0)
        v.circ(220 + 600 * k, 710, 18, (150, 84, 214))
        for i in range(24):                                                       # little sound wave
            h = 20 + 40 * abs(math.sin(t * 8 + i)) * (1 if t0 < t < t1 else 0.2)
            v.line([(250 + i * 23, 900 - h), (250 + i * 23, 900 + h)], 8, (150, 84, 214))
    phone_screen(v, draw)


def sh_oldest(v, t, a, b):
    v.cam(1.0, 540, 960, 0, t)
    sc.gradient_bg(v, (30, 34, 56), (60, 64, 100))
    player(v, t, a, "5 years ago", B("tp"), E("tp"))
    if t > B("tp"):
        sticker(v, "THE OLDEST ONE", 520, 1440, (120, 100, 80), size=58, rot_deg=-2, scale=pop(t, B("tp")))


def sh_newest(v, t, a, b):
    v.cam(lerp(1.0, 1.08, clamp((t - a) / (b - a))), 540, 940, 0, t)
    sc.apartment(v, t, 0.6)
    marlo(v, t, "newest", "worried" if t < B("tp2") else blinky(t, "worried", "tired_blink", 2.5))
    if t > B("tp2"):
        for sg in (-1, 1):                                                        # one tear each side
            ph = ((t - B("tp2")) * 0.6) % 1
            OE(v, 540 + sg * 40, HY + 20 + 120 * ph, 7, 10, (120, 190, 255), 2)
    sticker(v, "THE NEWEST ONE: TODAY", 520, 430, (150, 84, 214), size=56, rot_deg=-3, scale=pop(t, CW("g11", "today")))


def sh_stay(v, t, a, b):
    v.cam(lerp(1.0, 1.06, clamp((t - a) / (b - a))), 540, 1000, 0, t)
    sc.apartment(v, t, 0.6)
    M(v, "before", blinky(t, "tired", "tired_blink", 3.2), 420, HY + 180, K, **gesture.idle(t))
    if t > CW("g12", "Dot"):
        s6.dot(v, 740, 1760 + 30, t, 0.85, lsh=20, rsh=-20)
    O(v, [(100, 1420), (980, 1420), (1000, 1760), (80, 1760)], (70, 80, 150), 8)  # couch front hides legs
    OR(v, 60, 1340, 1020, 1440, (90, 100, 170), 30, 7)
    bar(v, t, a)
    if t > CW("g12", "stays"):
        sticker(v, "DOT: STAYING", 520, 560, (240, 120, 170), size=60, rot_deg=-3, scale=pop(t, CW("g12", "stays")))


def card_pic_call(v, T, t):
    O(v, rot([T(-60, -130), T(60, -130), T(60, 130), T(-60, 130)], *T(0, 0), 0.2), (40, 44, 60), 6)
    O(v, rot([T(-48, -110), T(48, -110), T(48, 100), T(-48, 100)], *T(0, 0), 0.2), (120, 210, 150), 3)
    for i in range(3):
        r = 120 + i * 30
        v.line([T(r * 0.7, -r * 0.7), T(r * 0.9, -r * 0.4)], 5, (255, 255, 255))


def card_pic_letter(v, T, t):
    O(v, [T(-150, -90), T(150, -90), T(150, 100), T(-150, 100)], (250, 248, 236), 6)
    v.line([T(-150, -90), T(0, 20), T(150, -90)], 5, OUT)
    s3.heart(v, *T(0, 40), 26)
    v.line([T(120, -150), T(170, -60)], 10, (90, 90, 120))                       # pen


def sh_poll10(v, t, a, b):
    u = t - a
    v.cam(1.0, 540, 960, 0, t)
    sc.apartment(v, t, 0.8)
    a_in, b_in = ease_back((u - 0.1) / 0.35), ease_back((u - 0.35) / 0.35)
    ta = (CW("g13", "calls"), CW("g13", "calls") + 1.5)
    tb = (CW("g13", "writes"), CW("g13", "writes") + 1.6)
    ba = 1.0 if ta[0] - 0.4 <= t < ta[1] else 0.0
    bb = 1.0 if tb[0] - 0.4 <= t < tb[1] else 0.0
    bob = 6 * math.sin(t * 2.4)
    if a_in > 0:
        draw_card(v, lerp(-300, 268, min(1, a_in)), 560 + bob, -5, 0.85 * min(1.0, max(a_in, 0.2)), "A", "CALL HER|RIGHT NOW", "WHAT NOW?", (80, 170, 110), card_pic_call, t, ba)
    if b_in > 0:
        draw_card(v, lerp(1380, 780, min(1, b_in)), 560 - bob, 5, 0.85 * min(1.0, max(b_in, 0.2)), "B", "WRITE A|LETTER FIRST", "WHAT NOW?", (150, 84, 214), card_pic_letter, t, bb)
    if u > 0.45:
        nocam(v, lambda: v.text_screen("VS", 524, 560, 100, GOLD, stroke_w=12, scale=pop(t, a + 0.45)))
    arms = gesture.Arms(seed=2.0)
    arms.add(ta[0] - 0.4, 1.8, "point", side="L", tx=0, ty=700).add(tb[0] - 0.4, 1.9, "point", side="R", tx=1080, ty=700)
    expr = "smirk_l" if ba else "smirk_r" if bb else blinky(t, "tired", "tired_blink", 3.0, 0.8)
    M(v, "before", expr, 520, 1235, 0.55, **arms.pose(t, 520, 1235, 0.55))
    if CW("g13", "Comment") < t < B("g14"):
        sticker(v, "COMMENT A OR B!", 300, 960, GOLD, fg=(30, 30, 40), size=50, rot_deg=-3, scale=pop(t, CW("g13", "Comment")), stroke=0)
    if t > CW("g14", "upgrade"):
        sticker(v, "WHAT ELSE SHOULD HE UPGRADE?", 520, 1440, (80, 90, 170), size=46, rot_deg=0, scale=pop(t, CW("g14", "upgrade")))
    if t > CW("g14", "Follow"):
        sticker(v, "FOLLOW · DAY 7 ›", 680, 960, (255, 80, 150), size=50, rot_deg=3, scale=pop(t, CW("g14", "Follow")))


FN = {"hide": sh_hide, "dance": sh_dance, "ring": sh_ring, "texts": sh_texts, "chilled": sh_chilled, "cheese": sh_cheese, "couch": sh_couch, "never": sh_never, "cheeseback": sh_cheeseback,
      "missed": sh_missed, "unheard": sh_unheard, "oldest": sh_oldest, "newest": sh_newest, "stay": sh_stay, "poll": sh_poll10,
      "loop": sh_loop10}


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
