"""Story 011 — "Day 7: The Drawer" (Report Card). Day 6's vote had zero real votes, so the episode says "you were split" and Dot picks
"write a letter first" (story choice, no invented counts) — Marlo already has: 212 unsent letters to Priya, started after the 8th-grade dance.
A week-one report card (fitness, cooking, dancing, friendship), then Marlo reads his newest letter out loud.
Ends on A/B: read it to Priya in person vs mail it unread. Marlo's Day-0 'before' look only; no Day-30 hints.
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
import story_008 as s8
from story_002v2 import M, B, E, C, sticker, pop, nocam, OR, O, OE, OUT, blinky, tint_sepia
from story_002 import draw_card

TITLE = "Day 7: The Drawer"
CUES = v2.CUES
VOICE = dict(voice="am_adam")
GOLD = (255, 200, 60)
CAPTION_X, CAPTION_MAXW = 500, 780

N = lambda i, t, **k: dict(id=i, text=t, **k)
NARRATION = [
    N("h1", "Day seven. Marlo just opened the drawer he never opens.", gap=0.35, speed=1.12),
    N("h2", "You were split again. So Dot picked. Write a letter first. Marlo says, I already have.", gap=0.15, speed=1.2),
    N("h3", "Two hundred and twelve letters. All to Priya. None of them sent.", gap=0.15, speed=1.15),
    N("h3b", "Some are long. One just says sorry. Over and over. For four pages.", gap=0.15, speed=1.15),
    N("h4", "He started writing them in eighth grade. The night of the dance he never went into.", gap=0.2, speed=1.15),
    N("h4b", "Letter number one says, I was outside the whole time. I just could not open the door.", gap=0.2, speed=1.1),
    N("h5", "Twenty three days left. Time for the week one report card.", gap=0.2, speed=1.2),
    N("h6", "Fitness. One gym visit. One knockout. Grade, D.", gap=0.12, speed=1.15),
    N("h7", "Cooking. The cake was fine. Grade, B. For the cake.", gap=0.12, speed=1.15),
    N("h8", "Dancing. The mop got an A. Marlo got a participation trophy.", gap=0.12, speed=1.15),
    N("h9", "Friendship. Forty seven voicemails. Now heard. Grade, incomplete.", gap=0.2, speed=1.1),
    N("h9b", "Overall grade? Dot writes one word. Trying.", gap=0.2, speed=1.1),
    N("h10", "Dot hands him the newest letter. She makes him read it. Out loud.", gap=0.2, speed=1.15),
    N("m1", "Priya. I'm sorry I never came. I was scared you'd see me. Now I want you to.", gap=0.3, speed=1.0, voice_name="am_michael"),
    N("h11", "Dot says nothing. She just hands him a stamp.", gap=0.35, speed=1.05),
    N("h11b", "Marlo looks at the stamp. Then at the letter. Then at you.", gap=0.3, speed=1.05),
    N("h12", "You decide. Comment letter A, he reads it to Priya in person. Or letter B, he mails it, unread.", gap=0.35, speed=1.12),
    N("h13", "And tell us what else Marlo should upgrade. Follow to see the winner.", gap=0.3, speed=1.15),
]
TXT = {n["id"]: n["text"].split() for n in NARRATION}
HOOK = dict(lines=["THE SECRET", "DRAWER"], start=0.0, end=1.9)
DURATION = 66.0
SHOTS, SFX_EVENTS, SECTIONS, DRUMS, FLASHES, WHIPS = [], [], [], [], [], []
BLACK_FROM = 999.0
ARMS = {}
K, FLOOR = 0.74, 1760
HY = FLOOR - 1180 * K
BAR = "23 DAYS LEFT  ·  WEEK 1 REPORT"
ENV_COLS = [(250, 246, 232), (240, 232, 214), (255, 240, 240), (236, 244, 255)]


def CW(l, word, nth=0):
    hits = [i for i, x in enumerate(TXT[l]) if word.lower() in x.lower()]
    return C(l, hits[min(nth, len(hits) - 1)])


def setup():
    global DURATION, SHOTS, SFX_EVENTS, SECTIONS, DRUMS, FLASHES, WHIPS, ARMS
    dur = E("h13") + 1.95 + 0.4
    DURATION = round(dur, 2)
    L = lambda n: B(n) - 0.05
    SHOTS = [
        ("drawer", 0.0, L("h2")), ("picked", L("h2"), L("h3")), ("pile", L("h3"), L("h4")), ("eighth", L("h4"), L("h4b")), ("letter1", L("h4b"), L("h5")),
        ("report", L("h5"), L("h10")), ("read", L("h10"), L("h11")), ("stamp", L("h11"), L("h11b")), ("lookyou", L("h11b"), B("h12") - 0.45),
        ("poll", B("h12") - 0.45, dur - 0.4), ("loop", dur - 0.4, dur),
    ]
    S_ = {n: (a, b) for n, a, b in SHOTS}
    WHIPS = [(S_["picked"][0], 0.12), (S_["report"][0], 0.1)]
    FLASHES = [(0.0, 0.35)]
    ARMS = {
        "picked": gesture.Arms(seed=0.3).add(CW("h2", "split"), 1.2, "shrug").add(CW("h2", "already") - 0.2, 1.6, "point", side="R", tx=1000, ty=1500),
        "report": gesture.Arms(seed=0.5).add(CW("h6", "Grade"), 1.2, "facepalm").add(CW("h7", "cake", 1) - 0.2, 1.2, "fistpump")
                  .add(CW("h8", "participation") - 0.2, 1.3, "shrug").add(CW("h9", "incomplete") - 0.2, 1.8, "think"),
        "read": gesture.Arms(seed=0.7).add(CW("h10", "hands"), 99, "phone"),
    }
    ev = [(0.0, "impact", 1.0), (0.05, "swoosh_up", 0.9), (0.12, "gasp", 0.8)]
    for i in range(10):
        ev.append((0.1 + i * 0.12, "pop", 0.35))
    for n, a, b in SHOTS[1:]:
        ev.append((a, "whoosh", 0.4))
    ev += [(CW("h2", "split"), "womp", 0.5), (CW("h2", "letter"), "ding", 0.8), (CW("h2", "already"), "boing", 0.6),
           (CW("h3", "hundred"), "impact", 0.7), (CW("h3", "None"), "womp", 0.7),
           (CW("h3b", "sorry"), "tick", 0.5), (CW("h3b", "four"), "swell", 0.5),
           (CW("h4", "eighth"), "swell", 0.5),
           (CW("h5", "Twenty"), "tick", 0.6), (CW("h5", "report"), "ding", 0.8),
           (CW("h6", "Grade"), "impact", 0.8), (CW("h7", "Grade"), "impact", 0.8), (CW("h8", "mop"), "cheer", 0.5),
           (CW("h8", "participation"), "womp", 0.6), (CW("h9", "incomplete"), "impact", 0.7),
           (CW("h4b", "outside"), "swell", 0.4), (CW("h9b", "Trying"), "heart", 0.7), (CW("h11b", "you"), "ding", 0.6),
           (CW("h10", "Out"), "gasp", 0.6), (CW("m1", "Now"), "heart", 0.6), (CW("h11", "stamp"), "pop", 0.8),
           (B("h12") - 0.62, "swoosh_up", 0.55), (S_["poll"][0] + 0.12, "pop", 0.8), (S_["poll"][0] + 0.42, "pop", 0.8),
           (CW("h12", "reads"), "ding", 0.9), (CW("h12", "mails"), "ding", 0.9), (CW("h13", "upgrade"), "pop", 0.6),
           (CW("h13", "Follow"), "pop", 0.45), (dur - 0.4, "swoosh_up", 0.7)]
    SFX_EVENTS = sorted(ev)
    SECTIONS = [(S_["drawer"][0], S_["pile"][1], -2.0, "bright"), (S_["eighth"][0], S_["eighth"][1], -8.0, "sad"),
                (S_["report"][0], S_["report"][1], 1.0, "bright"), (S_["read"][0], S_["stamp"][1], -8.0, "sad"), (S_["poll"][0], dur, 2.0, "bright")]
    DRUMS = [(S_["report"][0], S_["report"][1]), (S_["poll"][0], dur - 0.4)]


def marlo(v, t, shot, expr, x=540, dy=0.0):
    arms = ARMS.get(shot)
    pose = arms.pose(t, x, HY + dy, K) if arms else gesture.idle(t)
    M(v, "before", expr, x, HY + dy, K, **pose)
    return pose


def bar(v, t, t0):
    s7.topbar(v, t, t0, BAR)


def sfxw(v, t, t0, text, x, y, col=(255, 230, 80), size=64, rot=-6, hold=1.2):
    s7.sfxw(v, t, t0, text, x, y, col, size, rot, hold)


def envelope(v, x, y, s, ang, col):
    pts = [(x - 70 * s, y - 45 * s), (x + 70 * s, y - 45 * s), (x + 70 * s, y + 45 * s), (x - 70 * s, y + 45 * s)]
    O(v, rot(pts, x, y, ang), col, max(2, int(4 * s)))
    v.line(rot([(x - 70 * s, y - 45 * s), (x, y + 5 * s), (x + 70 * s, y - 45 * s)], x, y, ang), max(2, int(3 * s)), OUT)


def desk(v, open_=1.0):
    OR(v, 140, 1200, 940, 1290, (150, 100, 70), 10, 7)                             # desk top
    OR(v, 180, 1290, 900, 1760, (130, 86, 60), 10, 7)
    dy = 60 * open_
    OR(v, 260, 1340 + dy, 820, 1500 + dy, (170, 116, 80), 10, 7)                   # drawer
    OR(v, 500, 1400 + dy, 580, 1430 + dy, (240, 220, 170), 6, 4)
    nocam(v, lambda: v.text_screen("UNSENT", 540, 1470 + dy, 40, (90, 60, 30), stroke_w=0))


# ---------------------------------------------------------------- shots
def sh_drawer(v, t, a, b, uo=None):
    u = (t - a) if uo is None else uo
    v.cam(lerp(1.12, 1.0, clamp(max(0, u) / 0.8)), 540, 1100, 10 * math.exp(-max(0, u) * 4), t)
    sc.apartment(v, t, 0.9)
    desk(v, clamp(max(0, u) / 0.15))
    rng = np.random.default_rng(11)
    for i in range(26):                                                             # letters burst out at the camera
        t0 = rng.uniform(0, 0.4)
        k = max(0.0, u - t0)
        if uo is not None and u < 0:
            break
        px = 540 + rng.uniform(-1, 1) * 900 * min(1, k * 1.2)
        py = 1420 - rng.uniform(300, 1300) * min(1, k * 1.4) + 500 * max(0, k - 0.6) ** 2
        s = 0.6 + 1.4 * min(1, k * 1.5)
        envelope(v, px, py, s, rng.uniform(-1, 1) + k * rng.uniform(-3, 3), ENV_COLS[i % 4])
    if uo is None:
        sfxw(v, t, 0.1, "FWOOMP", 760, 520, (255, 230, 80), 80, 6, hold=1.5)
        sticker(v, "DAY 7", 200, 330, (214, 70, 70), size=60, rot_deg=-4, scale=pop(t, a + 1.9))


def sh_loop11(v, t, a, b):
    sh_drawer(v, t, a, b, uo=-0.3 + (t - a) * 0.6)


def sh_picked(v, t, a, b):
    v.cam(1.0, 540, 960, 0, t)
    sc.apartment(v, t, 0.9)
    marlo(v, t, "picked", "smirk_r" if t > CW("h2", "already") else "flat", x=380)
    s6.dot(v, 800, 1760, t, 0.9, lsh=20, rsh=-20)
    for i in range(14):
        envelope(v, 120 + (i * 77) % 860, 1660 - (i % 3) * 40, 0.8, (i % 5 - 2) * 0.3, ENV_COLS[i % 4])
    sticker(v, "YOU WERE SPLIT", 300, 430, (120, 120, 150), size=56, rot_deg=-4, scale=pop(t, CW("h2", "split")))
    if t > CW("h2", "letter"):
        sticker(v, "DOT'S PICK: WRITE A LETTER", 600, 580, GOLD, fg=(30, 30, 40), size=50, rot_deg=3, scale=pop(t, CW("h2", "letter")), stroke=0)
    if t > CW("h2", "already"):
        s3.bubble(v, "I already have.", 420, 760, 52, 1.0)


def sh_pile(v, t, a, b):
    u = t - a
    v.cam(lerp(1.0, 1.1, clamp(u / (b - a))), 540, 1000, 0, t)
    sc.apartment(v, t, 0.8)
    rng = np.random.default_rng(5)
    for i in range(60):                                                             # the mountain of letters
        x = 540 + rng.normal(0, 230)
        y = 1760 - abs(rng.normal(0, 1)) * 380 - (230 - abs(x - 540)) * 0.8
        envelope(v, x, y, 0.9, rng.uniform(-0.6, 0.6), ENV_COLS[i % 4])
    n = min(212, int(212 * clamp((t - CW("h3", "hundred")) / 1.2))) if t > CW("h3", "hundred") else 0
    sticker(v, f"LETTERS: {n}", 300, 430, (150, 84, 214), size=62, rot_deg=-4, scale=pop(t, CW("h3", "hundred")))
    if t > CW("h3", "None"):
        sticker(v, "SENT: 0", 760, 430, (214, 70, 70), size=62, rot_deg=4, scale=pop(t, CW("h3", "None")))
    if t > CW("h3b", "sorry"):
        OR(v, 260, 520, 820, 1060, (252, 250, 240), 10, 6)                         # the "sorry" page
        nocam(v, lambda: [v.text_screen("sorry " * 3, 540, 600 + i * 70, 40, (80, 80, 120), stroke_w=0) for i in range(6)])
    if t > CW("h3b", "four"):
        sticker(v, "PAGES OF 'SORRY': 4", 520, 1140, (120, 100, 80), size=52, rot_deg=-2, scale=pop(t, CW("h3b", "four")))


def sh_eighth(v, t, a, b):
    v.cam(lerp(1.0, 1.08, clamp((t - a) / (b - a))), 540, 1000, 0, t)
    sc.gradient_bg(v, (40, 40, 80), (20, 20, 50))
    OR(v, 140, 300, 520, 760, (30, 30, 60), 10, 6)                                # night window
    OE(v, 420, 420, 50, 50, (255, 240, 200), 4)
    s8.kid(v, 460, 1420, (98, 70, 54), (230, 180, 60), 1.3)
    OR(v, 200, 1300, 900, 1380, (150, 100, 70), 10, 7)                            # kid's desk
    O(v, [(240, 1380), (860, 1380), (840, 1700), (260, 1700)], (130, 86, 60), 6)
    OE(v, 780, 1280, 60, 30, (255, 220, 120), 0)                                  # lamp glow
    envelope(v, 640, 1270, 0.8, 0.1, ENV_COLS[0])
    sticker(v, "FLASHBACK", 200, 330, (120, 100, 80), size=54, rot_deg=-4, scale=pop(t, a + 0.1))
    if t > CW("h4", "eighth"):
        sticker(v, "LETTER #1 · 8TH GRADE", 560, 900, (150, 84, 214), size=52, rot_deg=3, scale=pop(t, CW("h4", "eighth")))


def sh_report(v, t, a, b):
    v.cam(1.0, 540, 960, 0, t)
    sc.apartment(v, t, 0.8)
    marlo(v, t, "report", "worried", x=230, dy=120)
    OR(v, 420, 400, 1040, 1260, (252, 250, 240), 14, 7)                          # report card
    rows = [("h6", "FITNESS", "D", (214, 70, 70), "Grade"), ("h7", "COOKING", "B*", (80, 160, 220), "Grade"),
            ("h8", "DANCING", "MOP: A", (80, 180, 90), "mop"), ("h9", "FRIENDSHIP", "INC.", (150, 84, 214), "incomplete")]
    def f():
        v.text_screen("REPORT CARD", 730, 470, 54, (40, 40, 60), stroke_w=0)
        v.text_screen("MARLO · WEEK 1", 730, 530, 36, (120, 120, 140), stroke_w=0)
        for i, (lid, subj, grade, col, w) in enumerate(rows):
            y = 640 + i * 150
            if t > B(lid) - 0.1:
                v.text_screen(subj, 600, y, 44, (60, 60, 80), stroke_w=0)
            if t > CW(lid, w):
                v.text_screen(grade, 840, y, 54, col, stroke_w=0, scale=pop(t, CW(lid, w), 0.2))
        if t > CW("h9b", "Trying"):
            v.text_screen("OVERALL: TRYING", 730, 1150, 50, (230, 90, 120), stroke_w=0, scale=pop(t, CW("h9b", "Trying"), 0.25))
        elif t > CW("h7", "cake", 1):
            v.text_screen("*for the cake", 730, 1210, 32, (120, 120, 140), stroke_w=0)
    nocam(v, f)
    bar(v, t, a)


def sh_letter1(v, t, a, b):
    v.cam(lerp(1.0, 1.08, clamp((t - a) / (b - a))), 540, 900, 0, t)
    sc.gradient_bg(v, (40, 40, 80), (20, 20, 50))
    O(v, rot([(200, 380), (880, 380), (880, 1260), (200, 1260)], 540, 820, -0.03), (250, 246, 225), 7)
    lines = [("outside", "I was outside"), ("whole", "the whole time."), ("could", "I just could not"), ("door", "open the door.")]
    def f():
        v.text_screen("Priya,", 330, 480, 54, (60, 60, 110), stroke_w=0)
        for i, (w, txt) in enumerate(lines):
            if t > CW("h4b", w) - 0.1:
                v.text_screen(txt, 540, 600 + i * 110, 52, (60, 60, 110), stroke_w=0)
        v.text_screen("- M (age 13)", 680, 1150, 40, (120, 120, 160), stroke_w=0)
    nocam(v, f)
    sticker(v, "LETTER #1", 200, 330, (150, 84, 214), size=54, rot_deg=-4, scale=pop(t, a + 0.1))


def sh_lookyou(v, t, a, b):
    u = t - a
    v.cam(lerp(1.0, 1.35, ease_io(clamp(u / (b - a)))), 540, 880, 0, t)
    sc.apartment(v, t, 0.6)
    expr = "flat" if t < CW("h11b", "letter") else "worried" if t < CW("h11b", "you") else "determined"
    M(v, "before", expr, 540, HY, K, **gesture.idle(t))
    if t > CW("h11b", "you"):
        sticker(v, "YOUR CALL", 540, 430, GOLD, fg=(30, 30, 40), size=80, rot_deg=-3, scale=pop(t, CW("h11b", "you")), stroke=0)


def sh_read(v, t, a, b):
    v.cam(lerp(1.0, 1.1, clamp((t - a) / (b - a))), 540, 960, 0, t)
    sc.apartment(v, t, 0.6)
    pose = marlo(v, t, "read", "worried" if t < CW("m1", "Now") else "determined", x=420)
    s6.dot(v, 820, 1760, t, 0.85, lsh=20, rsh=-20)
    hx, hy = body.hand_pos(420, HY, K, "R", pose["rsh"], pose["rel"], pose.get("bob", 0))
    O(v, [(hx - 90, hy - 140), (hx + 50, hy - 140), (hx + 50, hy + 40), (hx - 90, hy + 40)], (252, 250, 240), 5)
    lines = [("Priya", "Priya."), ("sorry", "I'm sorry I never came."), ("scared", "I was scared you'd see me."), ("Now", "Now I want you to.")]
    shown = [txt for w, txt in lines if t > CW("m1", w) - 0.1]
    if shown:
        s3.bubble(v, shown[-1], 520, 420, 50, 1.0)
    if t < B("m1"):
        sticker(v, "READ IT. OUT LOUD.", 520, 430, (240, 120, 170), size=58, rot_deg=-3, scale=pop(t, CW("h10", "Out")))


def sh_stamp(v, t, a, b):
    v.cam(1.0, 540, 960, 0, t)
    sc.apartment(v, t, 0.6)
    marlo(v, t, "stamp", "flat", x=420)
    s6.dot(v, 760, 1760, t, 0.9, lsh=20, rsh=-110 if t > CW("h11", "hands") else -20)
    if t > CW("h11", "stamp"):
        O(v, [(590, 960), (680, 960), (680, 1060), (590, 1060)], (230, 80, 90), 4)
        s3.heart(v, 635, 1010, 22, (255, 255, 255))
        sticker(v, "STAMP: READY", 520, 430, (230, 80, 90), size=60, rot_deg=-3, scale=pop(t, CW("h11", "stamp")))
    bar(v, t, a)


def card_pic_person(v, T, t):
    O(v, [T(-150, -120), T(110, -120), T(110, 40), T(-40, 40), T(-90, 100), T(-90, 40), T(-150, 40)], (255, 255, 255), 6)
    s3.heart(v, *T(-20, -40), 40)
    OE(v, *T(130, 110), 40, 40, (236, 196, 160), 4)


def card_pic_mail(v, T, t):
    OR(v, *T(-110, -80), *T(110, 80), (60, 100, 190), 30, 6)                       # mailbox
    v.line([T(0, 80), T(0, 170)], 16, (90, 90, 100))
    O(v, [T(110, -80), T(150, -80), T(150, -40), T(110, -40)], (220, 60, 60), 4)   # flag
    envelope(v, *T(-10, -120), 0.7, 0.2, ENV_COLS[0])


def sh_poll11(v, t, a, b):
    u = t - a
    v.cam(1.0, 540, 960, 0, t)
    sc.apartment(v, t, 0.8)
    a_in, b_in = ease_back((u - 0.1) / 0.35), ease_back((u - 0.35) / 0.35)
    ta = (CW("h12", "reads"), CW("h12", "reads") + 1.6)
    tb = (CW("h12", "mails"), CW("h12", "mails") + 1.6)
    ba = 1.0 if ta[0] - 0.4 <= t < ta[1] else 0.0
    bb = 1.0 if tb[0] - 0.4 <= t < tb[1] else 0.0
    bob = 6 * math.sin(t * 2.4)
    if a_in > 0:
        draw_card(v, lerp(-300, 268, min(1, a_in)), 560 + bob, -5, 0.85 * min(1.0, max(a_in, 0.2)), "A", "READ IT|IN PERSON", "THE LETTER?", (230, 90, 120), card_pic_person, t, ba)
    if b_in > 0:
        draw_card(v, lerp(1380, 780, min(1, b_in)), 560 - bob, 5, 0.85 * min(1.0, max(b_in, 0.2)), "B", "MAIL IT|UNREAD", "THE LETTER?", (60, 100, 190), card_pic_mail, t, bb)
    if u > 0.45:
        nocam(v, lambda: v.text_screen("VS", 524, 560, 100, GOLD, stroke_w=12, scale=pop(t, a + 0.45)))
    arms = gesture.Arms(seed=2.0)
    arms.add(ta[0] - 0.4, 1.8, "point", side="L", tx=0, ty=700).add(tb[0] - 0.4, 1.9, "point", side="R", tx=1080, ty=700)
    expr = "smirk_l" if ba else "smirk_r" if bb else blinky(t, "tired", "tired_blink", 3.0, 0.8)
    M(v, "before", expr, 520, 1235, 0.55, **arms.pose(t, 520, 1235, 0.55))
    if CW("h12", "Comment") < t < B("h13"):
        sticker(v, "COMMENT A OR B!", 300, 960, GOLD, fg=(30, 30, 40), size=50, rot_deg=-3, scale=pop(t, CW("h12", "Comment")), stroke=0)
    if t > CW("h13", "upgrade"):
        sticker(v, "WHAT ELSE SHOULD HE UPGRADE?", 520, 1440, (80, 90, 170), size=46, rot_deg=0, scale=pop(t, CW("h13", "upgrade")))
    if t > CW("h13", "Follow"):
        sticker(v, "FOLLOW · DAY 8 ›", 680, 960, (255, 80, 150), size=50, rot_deg=3, scale=pop(t, CW("h13", "Follow")))


FN = {"drawer": sh_drawer, "picked": sh_picked, "pile": sh_pile, "eighth": sh_eighth, "report": sh_report, "read": sh_read, "letter1": sh_letter1, "lookyou": sh_lookyou,
      "stamp": sh_stamp, "poll": sh_poll11, "loop": sh_loop11}


def render(t):
    v = View()
    for name, a, b in SHOTS:
        if a <= t < b or (name == SHOTS[-1][0] and t >= a):
            FN[name](v, t, a, b)
            break
    return v


def caption_y(t):
    poll_a = [a for n, a, b in SHOTS if n == "poll"][0]
    report = [(a, b) for n, a, b in SHOTS if n == "report"][0]
    if t >= poll_a - 0.01:
        return 1110
    return 1380 if report[0] <= t < report[1] else 1290


def post(img, t):
    for name, a, b in SHOTS:
        if name in ("eighth", "letter1") and a <= t < b:
            return tint_sepia(img, 0.55)
    return img
