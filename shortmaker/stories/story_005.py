"""Story 005 — "Day 1: The Gym Door". Original episode 1 of the approved 7-episode plan.
Marlo (Day-0 'before' look only, no Day-30 hints) fights a gym: a PULL door, a treadmill, a leg-press diagram, an accidental yoga class,
a boxing bag. Ends on the A/B choice: A = yoga, B = boxing. Over 60 s, same engine and voices as Day 0.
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
from story_002v2 import M, idle, walk, B, E, C, sticker, pop, nocam, OR, O, OE, OUT, blinky, marlo_head_y
from story_002 import draw_card

TITLE = "Day 1: The Gym Door"
CUES = v2.CUES
VOICE = dict(voice="am_adam")
GOLD = (255, 200, 60)

N = lambda i, t, **k: dict(id=i, text=t, **k)
NARRATION = [
    N("d1", "Day one. Marlo has been pushing this gym door for nine minutes. The sign says pull.", gap=0.30, speed=1.2),
    N("d2", "Thirty days until Priya's wedding. He's the best man. He has never been inside a gym.", gap=0.15, speed=1.2),
    N("d3", "A stranger pulls the door open. Marlo walks in like a champion. And bounces off a mirror.", gap=0.15, speed=1.2),
    N("d4", "Machine one. The treadmill. Forty two buttons. He presses the biggest one.", gap=0.15, speed=1.22),
    N("d4b", "Top speed. Twelve. Marlo does not run. Marlo is launched.", gap=0.12, speed=1.2),
    N("d5", "Machine two. The leg press. The diagram shows a completely different machine.", gap=0.15, speed=1.22),
    N("d5b", "A trainer walks by. Nice form, she says. It is not form. It is panic.", gap=0.15, speed=1.2),
    N("d5c", "Time for weights. He grabs the smallest dumbbell. It is bolted to the floor. Everyone is watching.", gap=0.15, speed=1.2),
    N("d6", "He crawls out through a door. Candles. Soft music. Twenty silent people. Yoga.", gap=0.15, speed=1.2),
    N("d6b", "The teacher says, reach for the sky. Marlo's knee clicks. Loudly. Twenty heads turn.", gap=0.12, speed=1.2),
    N("d6c", "Then comes the Pretzel pose. He tries. He becomes the pretzel.", gap=0.15, speed=1.2),
    N("d7", "He rolls out, still a pretzel, straight into the boxing ring.", gap=0.12, speed=1.2),
    N("d7b", "A giant bag. He punches it. It punches back. Gently. Then not gently.", gap=0.12, speed=1.2),
    N("d8", "Marlo, flat on the floor. Staring at the ceiling. His phone buzzes.", gap=0.2, speed=1.2),
    N("tp", "I heard you went to the gym. Proud of you!", gap=0.2, speed=1.0, voice_name="af_heart"),
    N("d9", "Marlo reads it. Smiles. Then tries to stand up. He cannot.", gap=0.15, speed=1.15),
    N("d10", "You decide Marlo's next workout. Comment letter A, for yoga. Or letter B, for boxing.", gap=0.3, speed=1.12),
    N("d11", "Follow to see the winner.", gap=0.38, speed=1.15),
]
TXT = {n["id"]: n["text"].split() for n in NARRATION}
HOOK = dict(lines=["IT SAYS", "PULL"], start=0.0, end=1.9)
DURATION = 66.0
SHOTS, SFX_EVENTS, SECTIONS, DRUMS, FLASHES, WHIPS = [], [], [], [], [], []
BLACK_FROM = 999.0


def CW(l, word, nth=0):
    """cue time of the nth word of line l that contains `word`"""
    hits = [i for i, x in enumerate(TXT[l]) if word.lower() in x.lower()]
    return C(l, hits[min(nth, len(hits) - 1)])


def setup():
    global DURATION, SHOTS, SFX_EVENTS, SECTIONS, DRUMS, FLASHES
    dur = E("d11") + 1.95 + 0.4
    DURATION = round(dur, 2)
    L = lambda n: B(n) - 0.05
    SHOTS = [
        ("door", 0.0, L("d2")), ("recap", L("d2"), L("d3")), ("mirror", L("d3"), L("d4")), ("tread", L("d4"), L("d4b")),
        ("launch", L("d4b"), L("d5")), ("diagram", L("d5"), L("d5b")), ("stuck", L("d5b"), L("d5c")), ("dumb", L("d5c"), L("d6")), ("yoga1", L("d6"), L("d6b")),
        ("yoga2", L("d6b"), L("d6c")), ("yoga3", L("d6c"), L("d7")), ("roll", L("d7"), L("d7b")), ("ring", L("d7b"), L("d8")),
        ("floor", L("d8"), L("tp")), ("text", L("tp"), L("d9")), ("stand", L("d9"), B("d10") - 0.45),
        ("poll", B("d10") - 0.45, dur - 0.4), ("loop", dur - 0.4, dur),
    ]
    S_ = {n: (a, b) for n, a, b in SHOTS}
    FLASHES = [(0.0, 0.3), (CW("d4b", "launched"), 0.5), (CW("d6b", "clicks"), 0.4), (CW("d7b", "not", 0) + 0.35, 0.5)]
    ev = [(0.02, "boing", 1.0), (0.4, "impact", 0.6)]
    for n, a, b in SHOTS[1:]:
        ev.append((a, "whoosh", 0.5))
    ev += [(S_["door"][0] + 1.2, "scuff", 0.6), (S_["door"][0] + 2.4, "scuff", 0.6), (CW("d1", "pull"), "ding", 0.8),
           (S_["recap"][0] + 0.2, "pop", 0.8), (CW("d2", "best"), "pop", 0.8), (CW("d2", "never"), "womp", 0.7),
           (S_["mirror"][0] + 0.1, "ding", 0.7), (CW("d3", "bounces"), "impact", 1.0), (CW("d3", "bounces"), "boing", 0.8),
           (CW("d4", "Forty"), "pop", 0.8), (CW("d4", "biggest"), "ding", 0.8), (CW("d4", "biggest") + 0.4, "zing", 0.7),
           (S_["tread"][0] + 0.4, "whirr", 0.7), (CW("d4b", "twelve"), "riser", 0.6), (CW("d4b", "launched"), "impact", 1.0),
           (CW("d4b", "launched"), "swoosh_up", 0.8), (CW("d4b", "launched") + 0.9, "impact", 0.9),
           (S_["diagram"][0] + 0.3, "pop", 0.8), (CW("d5", "different"), "womp", 0.8),
           (S_["stuck"][0] + 0.1, "gasp", 0.8), (CW("d5b", "form", 0), "pop", 0.8), (CW("d5b", "panic"), "shiver", 0.9),
           (S_["dumb"][0] + 0.3, "pop", 0.8), (CW("d5c", "bolted"), "impact", 0.9), (CW("d5c", "bolted"), "boing", 0.7), (CW("d5c", "watching"), "gasp", 0.7),
           (S_["yoga1"][0] + 0.5, "step", 0.6), (S_["yoga1"][0] + 0.9, "step", 0.6), (CW("d6", "Yoga"), "ding", 0.8),
           (CW("d6b", "clicks"), "impact", 0.8), (CW("d6b", "clicks"), "pop", 0.9), (CW("d6b", "turn"), "gasp", 0.8),
           (CW("d6c", "Pretzel"), "pop", 0.8), (CW("d6c", "becomes"), "boing", 0.9), (CW("d6c", "becomes") + 0.15, "womp", 0.7),
           (S_["roll"][0] + 0.2, "swoosh_up", 0.6), (CW("d7", "boxing"), "ding", 0.8),
           (CW("d7b", "punches", 0), "impact", 0.7), (CW("d7b", "punches", 1), "pop", 0.6), (CW("d7b", "not"), "buzz", 0.7),
           (CW("d7b", "not") + 0.35, "impact", 1.0),
           (S_["floor"][0] + 0.2, "womp", 0.8), (CW("d8", "buzzes"), "ding", 1.0),
           (S_["text"][0] + 0.1, "ding", 0.9), (CW("tp", "Proud"), "heart", 0.9),
           (CW("d9", "stand"), "boing", 0.7), (CW("d9", "cannot"), "womp", 0.9), (CW("d9", "cannot") + 0.1, "impact", 0.7),
           (B("d10") - 0.62, "swoosh_up", 0.55), (S_["poll"][0] + 0.12, "pop", 0.8), (S_["poll"][0] + 0.42, "pop", 0.8),
           (CW("d10", "yoga"), "ding", 0.9), (CW("d10", "boxing"), "ding", 0.9), (B("d11") + 0.12, "pop", 0.45), (dur - 0.4, "swoosh_up", 0.7)]
    SFX_EVENTS = sorted(ev)
    SECTIONS = [(S_["door"][0], S_["launch"][1], -2.0, "bright"), (S_["diagram"][0], S_["ring"][1], 1.0, "bright"),
                (S_["floor"][0], S_["text"][1], -6.0, "sad"), (S_["stand"][0], dur, 3.0, "bright")]
    DRUMS = [(S_["door"][0], S_["launch"][1]), (S_["diagram"][0], S_["ring"][1]), (S_["poll"][0], dur - 0.4)]


# ---------------------------------------------------------------- scenery (new, story-local)
def street(v, t):
    sc.gradient_bg(v, (150, 190, 230), (200, 220, 240))
    for yy in range(0, 1500, 90):                       # brick wall
        for xx in range(-60 if (yy // 90) % 2 else 0, 1140, 180):
            O(v, [(xx, yy), (xx + 176, yy), (xx + 176, yy + 86), (xx, yy + 86)], (196, 110, 86) if (xx // 180 + yy // 90) % 3 else (180, 98, 76), 3)
    O(v, [(-40, 1500), (1120, 1500), (1120, 2000), (-40, 2000)], (120, 124, 136), 6)         # pavement
    OR(v, 90, 1560, 990, 1740, (40, 44, 70), 20, 8)
    sc.wtext(v, "IRON  GARDEN  GYM", 540, 1650, 84, GOLD, (20, 20, 40), 10)


def glass_door(v, t, swing=0.0):
    x0, y0, x1, y1 = 300, 420, 780, 1500
    OR(v, x0 - 26, y0 - 26, x1 + 26, y1 + 20, (60, 64, 86), 18, 8)
    w = (x1 - x0) * (1 - 0.55 * swing)
    O(v, [(x0, y0), (x0 + w, y0 + 20 * swing), (x0 + w, y1 - 20 * swing), (x0, y1)], (170, 218, 238), 6)
    v.line([(x0 + 60, y0 + 80), (x0 + 200, y0 + 20)], 10, (235, 248, 252))
    v.line([(x0 + 140, y1 - 80), (x0 + 330, y1 - 350)], 10, (235, 248, 252))
    hx = x0 + w - 60
    O(v, [(hx - 12, 760), (hx + 12, 760), (hx + 12, 1180), (hx - 12, 1180)], (200, 204, 214), 5)


def gymbg(v, t, floor=1500):
    sc.gradient_bg(v, (208, 220, 238), (176, 192, 220))
    for x in (60, 330, 600, 870):                       # windows
        OR(v, x, 140, x + 190, 520, (190, 228, 250), 14, 6)
    O(v, [(-40, floor), (1120, floor), (1120, 2000), (-40, 2000)], (212, 160, 104), 6)
    for fx in range(-40, 1120, 140):
        v.line([(fx, floor), (fx - 60, 2000)], 4, (186, 138, 90))
    OR(v, 40, 330, 400, floor - 80, (232, 246, 252), 14, 7)       # mirror wall
    v.line([(90, 520), (190, 400)], 8, (255, 255, 255))
    sc.wtext(v, "NO PAIN NO GAIN", 760, 640, 56, (255, 255, 255), (150, 50, 60), 8)
    sc.motes(v, t, 8, 4)


def treadmill(v, x, y, t, speed, shown):
    O(v, [(x - 300, y), (x + 300, y), (x + 340, y + 56), (x - 340, y + 56)], (54, 58, 76), 6)
    for i in range(10):
        xx = x - 280 + ((i * 60 + t * speed * 80) % 600)
        v.line([(xx, y + 6), (xx + 14, y + 6)], 6, (110, 116, 140))
    O(v, [(x + 270, y), (x + 306, y), (x + 290, y - 700), (x + 254, y - 700)], (190, 196, 210), 5)
    OR(v, x + 80, y - 880, x + 400, y - 640, (40, 44, 60), 18, 7)
    for r in range(6):                                  # 42 buttons
        for c in range(7):
            col = [(255, 90, 90), (90, 200, 120), (90, 150, 255), (255, 200, 60)][(r + c) % 4]
            v.circ(x + 108 + c * 41, y - 850 + r * 30, 8, col)
    OE(v, x + 240, y - 760, 30, 30, (230, 40, 50), 5)
    sc.wtext(v, str(shown), x + 240, y - 860, 60, (120, 255, 150), (10, 30, 20), 6)


def person(v, x, y, col, k=1.0, eyes="closed", look=0.0, arms=0.0, bob=0.0):
    """crowd silhouette: sitting cross-legged person with a face"""
    y += bob
    OE(v, x, y + 100 * k, 70 * k, 34 * k, (60, 110, 120), 4)
    O(v, [(x - 52 * k, y + 95 * k), (x - 40 * k, y - 30 * k), (x + 40 * k, y - 30 * k), (x + 52 * k, y + 95 * k)], col, 4)
    if arms > 0:
        for sg in (-1, 1):
            v.line([(x + sg * 44 * k, y - 20 * k), (x + sg * (60 + 10 * arms) * k, y - (60 + 140 * arms) * k)], 14 * k, col)
    OE(v, x, y - 70 * k, 38 * k, 42 * k, (236, 196, 160), 4)
    OE(v, x, y - 100 * k, 40 * k, 20 * k, (70, 50, 40), 3)
    if eyes == "closed":
        for sg in (-1, 1):
            v.line([(x + sg * 16 * k - 8 * k, y - 70 * k), (x + sg * 16 * k + 8 * k, y - 70 * k)], 4, (30, 30, 40))
    else:
        for sg in (-1, 1):
            OE(v, x + sg * 15 * k, y - 70 * k, 11 * k, 13 * k, (255, 255, 255), 2)
            v.circ(x + sg * 15 * k + look * 6 * k, y - 68 * k, 4 * k, (20, 20, 30))


def trainer(v, x, y, t):
    st = math.sin(t * 7)
    for sg in (-1, 1):
        v.line([(x + sg * 20, y + 150), (x + sg * 20 + sg * 26 * st, y + 330)], 22, (40, 44, 80))
    O(v, [(x - 50, y - 40), (x + 50, y - 40), (x + 42, y + 160), (x - 42, y + 160)], (250, 110, 150), 5)
    OE(v, x, y - 100, 46, 52, (222, 170, 130), 5)
    OE(v, x, y - 135, 50, 26, (50, 36, 40), 4)
    OE(v, x - 50, y - 110, 22, 38, (50, 36, 40), 4)
    for sg in (-1, 1):
        v.line([(x + sg * 52, y - 20), (x + sg * 70 - sg * 12 * st, y + 100)], 16, (222, 170, 130))


def marlo_pose_walk(t, speed=7.5, amp=1.0):
    return walk(t, speed, amp)


# ---------------------------------------------------------------- shots
def sh_door(v, t, a, b, uo=None):
    u = (t - a) if uo is None else uo
    push = 0.5 + 0.5 * math.sin(u * 5)
    v.cam(lerp(1.0, 1.08, clamp(u / max(0.5, b - a))), 540, 980, 3 * math.sin(u * 5) * (1 if u > 0 else 0), t)
    street(v, t)
    glass_door(v, t)
    sc.wtext(v, "PULL", 540, 500, 120, (240, 60, 60), (30, 10, 10), 10)
    v.line([(430, 590), (330, 590)], 14, (240, 60, 60))
    k = 0.74
    pose = dict(bob=-4 * push, lsh=100 + 6 * push, lel=-18, rsh=-100 - 6 * push, rel=18)
    M(v, "before", "determined" if push < 0.7 else "worried", 540 + 8 * push, marlo_head_y(1760, k), k, **pose)
    if uo is None:
        sticker(v, "PUSHING FOR %d MIN" % min(9, 1 + int(u * 3)), 540, 1500, (214, 70, 70), size=54, rot_deg=-2, scale=pop(t, a + 0.7))
        sticker(v, "DAY 1", 150, 110, (214, 70, 70), size=64, rot_deg=-4, scale=pop(t, a + 0.1))


def sh_loop5(v, t, a, b):
    sh_door(v, t, a, b, uo=-0.32 + (t - a) * 0.4)


def sh_recap(v, t, a, b):
    u = t - a
    v.cam(lerp(1.0, 1.08, u / (b - a)), 540, 960, 0, t)
    gymbg(v, t)
    k = 0.74
    pose = idle(u)
    if t > CW("d2", "never"):
        pose.update(lsh=70, lel=-105, rsh=-70, rel=105)
    M(v, "before", "worried" if t < CW("d2", "best") else "flat", 540, marlo_head_y(1760, k), k, **pose)
    ps = pop(t, a + 0.15)
    sticker(v, "29 DAYS LEFT", 540, 330, (214, 70, 70), size=76, rot_deg=-3, scale=ps)
    sticker(v, "PRIYA'S WEDDING", 300, 560, (120, 90, 200), size=52, rot_deg=-5, scale=pop(t, a + 0.35))
    if t > CW("d2", "best"):
        sticker(v, "BEST MAN: MARLO", 760, 760, GOLD, fg=(30, 30, 40), size=54, rot_deg=4, scale=pop(t, CW("d2", "best")), stroke=0)
    if t > CW("d2", "never"):
        sticker(v, "GYMS VISITED: 0", 540, 1000, (80, 90, 150), size=60, rot_deg=-2, scale=pop(t, CW("d2", "never")))


def sh_mirror(v, t, a, b):
    u = t - a
    bonk = CW("d3", "bounces")
    sh_ = 14 * math.exp(-(t - bonk) * 6) if t > bonk else 0
    v.cam(1.0, 540, 960, sh_, t)
    gymbg(v, t)
    OR(v, 700, 330, 1060, 1420, (232, 246, 252), 14, 7)        # the mirror Marlo hits
    v.line([(750, 480), (850, 380)], 8, (255, 255, 255))
    k = 0.74
    if t < bonk:
        x = kf(u, [(0, 140), (bonk - a, 600)], ease_in)
        pose = walk(u, 9, 1.0)
        pose.update(lsh=-30 * math.sin(u * 9), rsh=30 * math.sin(u * 9))
        expr = "determined"
    else:
        dt = t - bonk
        x = 600 - 200 * (1 - math.exp(-dt * 5))
        pose = dict(bob=-30 * abs(math.sin(dt * 8)) * math.exp(-dt * 3), lsh=150, lel=0, rsh=-150, rel=0, lhip=6, rhip=-6)
        expr = "shocked"
    M(v, "before", expr, x, marlo_head_y(1760, k), k, **pose)
    if t > bonk:
        v2.sparkle(v, 690, 980, 50 + 20 * math.sin((t - bonk) * 20), (255, 255, 255))
        sticker(v, "BONK!", 800, 700, (214, 70, 70), size=130, rot_deg=6, scale=pop(t, bonk, 0.2))
    if u > 0.2 and t < bonk:
        sticker(v, "CHAMPION WALK", 330, 560, (80, 180, 90), size=60, rot_deg=-4, scale=pop(t, a + 0.2))


def sh_tread(v, t, a, b):
    u = t - a
    v.cam(lerp(1.0, 1.1, u / (b - a)), 540, 960, 0, t)
    gymbg(v, t)
    big = CW("d4", "biggest")
    shown = 0 if t < big else min(12, int(1 + (t - big) * 5))
    treadmill(v, 520, 1700, t, 0.4 if t < big else 2.0, shown)
    k = 0.7
    pose = idle(u)
    expr = "worried"
    if t > big - 0.25:
        pose.update(rsh=-118, rel=-30 + 20 * math.sin(t * 20), bob=3 * math.sin(t * 20))
        expr = "shocked" if t > big + 0.4 else "determined"
    M(v, "before", expr, 330, marlo_head_y(1700, k), k, **pose)
    sticker(v, "MACHINE 1", 190, 110, (255, 190, 40), fg=(30, 30, 40), size=60, rot_deg=-4, scale=pop(t, a + 0.1), stroke=0)
    sticker(v, "42 BUTTONS", 760, 360, (80, 90, 170), size=64, rot_deg=5, scale=pop(t, CW("d4", "Forty")))


def sh_launch(v, t, a, b):
    u = t - a
    tw = CW("d4b", "twelve")
    ln = CW("d4b", "launched")
    sh_ = 12 * math.exp(-(t - ln) * 5) if t > ln else 4 * math.sin(t * 50)
    v.cam(1.0, 540, 960, sh_, t)
    gymbg(v, t)
    treadmill(v, 520, 1700, t, 4.0, 12 if t > tw else 8)
    k = 0.7
    if t < ln:
        pose = walk(t, 24, 1.5)
        M(v, "before", "shocked", 360 - 30 * clamp((t - tw) / 0.8), marlo_head_y(1700, k), k, **pose)
        sticker(v, "SPEED 12", 780, 360, (214, 70, 70), size=80, rot_deg=5, scale=pop(t, tw))
    else:
        dt = t - ln
        x = 360 - 900 * ease_in(clamp(dt / 0.7)) if dt < 0.7 else -540
        y = marlo_head_y(1700, k) - 700 * math.sin(math.pi * clamp(dt / 0.8))
        spin = math.sin(dt * 30)
        if dt < 0.8:
            M(v, "before", "shocked", 540 - 440 * ease_in(clamp(dt / 0.8)), y, k, bob=0, lsh=160 + 20 * spin, lel=0, rsh=-160 - 20 * spin, rel=0, lhip=40 * spin, rhip=-40 * spin)
        sticker(v, "WHOOOSH!", 540, 700, (255, 120, 40), size=120, rot_deg=-6, scale=pop(t, ln, 0.2))
        mats = clamp((dt - 0.8) / 0.2)
        if dt > 0.8:
            for i in range(5):
                OR(v, 40 + i * 20, 1650 - i * 70, 360 + i * 20, 1710 - i * 70, [(120, 200, 240), (255, 160, 190)][i % 2], 18, 6)
            sticker(v, "THUD", 330, 1300, (120, 120, 150), size=90, rot_deg=-8, scale=pop(t, ln + 0.8, 0.2))


def sh_diagram(v, t, a, b):
    u = t - a
    v.cam(lerp(1.0, 1.08, u / (b - a)), 540, 960, 0, t)
    gymbg(v, t)
    OR(v, 560, 560, 1020, 1160, (250, 250, 240), 14, 7)                      # diagram board
    sc.wtext(v, "LEG PRESS", 790, 620, 54, (40, 40, 60), (255, 255, 255), 0)
    O(v, [(640, 1040), (960, 1040), (940, 1080), (660, 1080)], (110, 70, 40), 5)         # catapult base
    v.line([(700, 1040), (860, 760)], 18, (150, 100, 60))
    OE(v, 880, 740, 50, 50, (150, 150, 160), 5)
    for q in range(3):
        v.line([(920 + q * 30, 700 - q * 30), (980 + q * 30, 650 - q * 40)], 6, (230, 60, 60))
    sc.wtext(v, "(CATAPULT)", 790, 1120, 46, (214, 70, 70), (255, 255, 255), 0)
    k = 0.74
    pose = idle(u)
    expr = "worried"
    if t > CW("d5", "different"):
        pose.update(lsh=70, lel=-105, rsh=-70, rel=105); expr = "flat"
    M(v, "before", expr, 300, marlo_head_y(1760, k), k, **pose)
    sticker(v, "MACHINE 2", 190, 110, (255, 190, 40), fg=(30, 30, 40), size=60, rot_deg=-4, scale=pop(t, a + 0.1), stroke=0)
    if t > CW("d5", "different"):
        sticker(v, "NOT A LEG PRESS", 540, 1380, (214, 70, 70), size=64, rot_deg=-3, scale=pop(t, CW("d5", "different")))


def sh_stuck(v, t, a, b):
    u = t - a
    v.cam(lerp(1.0, 1.06, u / (b - a)), 540, 960, 5 * math.sin(t * 40) if t > CW("d5b", "panic") - 0.3 else 0, t)
    gymbg(v, t)
    OR(v, 500, 760, 620, 1560, (80, 84, 110), 14, 6)                        # seat back
    OR(v, 640, 1500, 1040, 1580, (80, 84, 110), 14, 6)                      # rails
    for i in range(6):
        OR(v, 90, 700 + i * 120, 330, 790 + i * 120, (60, 64, 86), 10, 5)    # weight stack
    k = 0.74
    sh = math.sin(t * 22)
    M(v, "before", "shocked", 560, marlo_head_y(1700, k) + 120, k, bob=4 * sh, lsh=150 + 10 * sh, lel=-10, rsh=-150 - 10 * sh, rel=10,
      lhip=140 + 8 * sh, rhip=-140 - 8 * sh)
    tx = kf(u, [(0, 1380), (1.1, 880)], ease_out)
    trainer(v, tx, 1180, t)
    s3.bubble(v, "Nice form!", tx - 40, 760, 56, pop(t, CW("d5b", "Nice")))
    sticker(v, "STUCK", 250, 440, (214, 70, 70), size=110, rot_deg=-6, scale=pop(t, a + 0.2))
    if t > CW("d5b", "panic"):
        sticker(v, "PANIC", 700, 400, (255, 120, 40), size=100, rot_deg=5, scale=pop(t, CW("d5b", "panic"), 0.2))


def sh_dumb(v, t, a, b):
    u = t - a
    bo = CW("d5c", "bolted")
    v.cam(lerp(1.0, 1.08, u / (b - a)), 540, 960, 12 * math.exp(-(t - bo) * 6) if t > bo else 0, t)
    gymbg(v, t)
    OR(v, 560, 1180, 1040, 1250, (70, 74, 96), 12, 6)                       # rack
    for i, (dx, r) in enumerate(((620, 22), (720, 28), (820, 34), (920, 40))):
        OE(v, dx, 1150, r, r, (60, 64, 84), 5)
        sc.wtext(v, str(2 + i * 3), dx, 1110, 30, (255, 255, 255), (20, 20, 30), 4)
    O(v, [(580, 1250), (610, 1250), (610, 1500), (580, 1500)], (70, 74, 96), 5)
    O(v, [(990, 1250), (1020, 1250), (1020, 1500), (990, 1500)], (70, 74, 96), 5)
    for bx in (590, 1000):
        v.circ(bx, 1480, 12, (150, 150, 160), OUT, 3)
    k = 0.74
    tug = math.sin((t - a) * 16) if t < bo else 0
    if t < bo:
        pose = dict(bob=-6 * abs(tug), lsh=-8, lel=-6, rsh=-30 - 10 * tug, rel=-60, lhip=0, rhip=0)
        M(v, "before", "determined", 620, marlo_head_y(1760, k), k, **pose)
    else:
        dt = t - bo
        x = 620 - 160 * (1 - math.exp(-dt * 5))
        pose = dict(bob=-30 * math.exp(-dt * 3) * abs(math.sin(dt * 9)), lsh=150, lel=0, rsh=-150, rel=0)
        M(v, "before", "shocked", x, marlo_head_y(1760, k), k, **pose)
        sticker(v, "BOLTED!", 760, 600, (214, 70, 70), size=110, rot_deg=6, scale=pop(t, bo, 0.2))
    sticker(v, "2 LB", 190, 110, (255, 190, 40), fg=(30, 30, 40), size=64, rot_deg=-4, scale=pop(t, a + 0.15), stroke=0)
    if t > CW("d5c", "watching"):
        for q, (ex, ey) in enumerate(((140, 1040), (300, 1100), (420, 1020))):
            for sg in (-1, 1):
                OE(v, ex + sg * 24, ey, 18, 22, (255, 255, 255), 3)
                v.circ(ex + sg * 24 + 6, ey + 2, 7, (20, 20, 30))
        sticker(v, "EVERYONE WATCHING", 330, 880, (80, 90, 170), size=52, rot_deg=-3, scale=pop(t, CW("d5c", "watching")))


def studio(v, t, glow=1.0):
    sc.gradient_bg(v, (96, 70, 130), (140, 100, 160))
    O(v, [(-40, 1380), (1120, 1380), (1120, 2000), (-40, 2000)], (196, 150, 110), 6)
    for cx in (110, 970):
        flick = 0.8 + 0.2 * math.sin(t * 9 + cx)
        OR(v, cx - 26, 700, cx + 26, 900, (250, 240, 220), 8, 5)
        OE(v, cx, 670, 14 * flick, 30 * flick, (255, 190, 60), 3)
    OE(v, 540, 330, 220, 160, (255, 240, 200), 6)
    sc.wtext(v, "SILENT STUDIO", 540, 330, 54, (90, 60, 120), (255, 255, 255), 0)


def crowd(v, t, eyes="closed", look=0.0, arms=0.0, bobs=True):
    cols = [(255, 130, 110), (110, 200, 150), (110, 160, 255), (250, 200, 80), (200, 130, 230), (90, 200, 210)]
    for r, yy in enumerate((860, 1060, 1260)):
        for c in range(6):
            x = 130 + c * 164 + (r % 2) * 40
            if r == 2 and c in (2, 3):
                continue
            person(v, x, yy, cols[(r * 2 + c) % 6], 0.62 + 0.08 * r, eyes, look * (1 if x < 540 else -1) if eyes != "closed" else 0, arms,
                   bob=(3 * math.sin(t * 2 + c) if bobs and eyes == "closed" else 0))


def sh_yoga1(v, t, a, b):
    u = t - a
    v.cam(1.0, 540, 960, 0, t)
    studio(v, t)
    crowd(v, t)
    k = 0.66
    x = kf(u, [(0, -120), (b - a, 560)], ease_io)
    pose = walk(u, 6, 0.6)
    M(v, "before", "peek_l" if u < 1.6 else "worried", x, marlo_head_y(1790, k), k, **pose)
    sticker(v, "YOGA", 190, 110, (150, 84, 214), size=64, rot_deg=-4, scale=pop(t, CW("d6", "Yoga")))
    sticker(v, "20 PEOPLE. 0 SOUNDS.", 540, 520, (70, 60, 120), size=52, rot_deg=0, scale=pop(t, a + 0.8))


def sh_yoga2(v, t, a, b):
    u = t - a
    cl = CW("d6b", "clicks")
    v.cam(lerp(1.0, 1.1, clamp((t - cl) / 1.2)) if t > cl else 1.0, 540, 960 + (60 if t > cl else 0), 8 * math.exp(-(t - cl) * 8) if t > cl else 0, t)
    studio(v, t)
    reach = ease_back(clamp((t - CW("d6b", "reach")) / 0.6))
    awake = t > cl
    crowd(v, t, "open" if awake else "closed", 1.0 if awake else 0.0, clamp(reach), bobs=False)
    k = 0.66
    pose = idle(u)
    pose.update(lsh=lerp(10, 170, clamp(reach)), rsh=-lerp(10, 170, clamp(reach)), lel=0, rel=0)
    M(v, "before", "shocked" if awake else "determined", 540, marlo_head_y(1790, k), k, **pose)
    if awake:
        sticker(v, "*CLICK*", 540, 640, (214, 70, 70), size=150, rot_deg=-5, scale=pop(t, cl, 0.2))
    s3.bubble(v, "Reach for the sky...", 540, 460, 48, pop(t, a + 0.3) * (0 if awake else 1))


def pretzel(v, t, x, y, k, expr, w):
    pose = dict(bob=3 * math.sin(t * 10) * w, lsh=-30, lel=150, rsh=30, rel=-150, lhip=-40, rhip=40, llift=60, rlift=60)
    M(v, "before", expr, x, y, k, **pose)


def sh_yoga3(v, t, a, b):
    u = t - a
    be = CW("d6c", "becomes")
    v.cam(1.0, 540, 960, 0, t)
    studio(v, t)
    crowd(v, t, "open", 1.0, 0.0, bobs=False)
    k = 0.66
    if t < be:
        wob = math.sin(u * 8)
        pose = idle(u)
        pose.update(lsh=100 + 30 * wob, lel=-60, rsh=-100 - 30 * wob, rel=60, lhip=10 * wob, rhip=-10 * wob)
        M(v, "before", "determined", 540, marlo_head_y(1790, k), k, **pose)
    else:
        pretzel(v, t, 540, marlo_head_y(1790, k), k, "flat", 1.0)
        dt = t - be
        px, py = 540, 520
        OE(v, px - 60, py, 60, 50, (190, 130, 70), 7)
        OE(v, px + 60, py, 60, 50, (190, 130, 70), 7)
        OE(v, px - 60, py, 36, 28, (112, 80, 150), 4)
        OE(v, px + 60, py, 36, 28, (112, 80, 150), 4)
        sticker(v, "PRETZEL", 540, 380, (190, 130, 70), size=100, rot_deg=-4, scale=pop(t, be, 0.2))
    s3.bubble(v, "Breathe...", 190, 520, 44, pop(t, a + 0.2))
    sticker(v, "POSE: THE PRETZEL", 540, 1500, (150, 84, 214), size=52, rot_deg=0, scale=pop(t, CW("d6c", "Pretzel")))


def sh_roll(v, t, a, b):
    u = t - a
    v.cam(1.0, 540, 960, 0, t)
    gymbg(v, t)
    sc.wtext(v, "YOGA  <--", 240, 420, 72, (150, 84, 214), (255, 255, 255), 8)
    sc.wtext(v, "-->  BOXING", 820, 560, 72, (230, 60, 70), (255, 255, 255), 8)
    k = 0.66
    x = kf(u, [(0, -180), (b - a, 1260)], ease_io)
    pretzel(v, t, x, marlo_head_y(1790, k), k, "worried", 1.0)
    for q in range(5):
        v.line([(x - 260 - q * 40, 1300 + q * 40), (x - 360 - q * 40, 1300 + q * 40)], 6, (255, 255, 255))
    sticker(v, "STILL A PRETZEL", 540, 1500, (190, 130, 70), size=60, rot_deg=-3, scale=pop(t, a + 0.3))


def ringbg(v, t):
    sc.gradient_bg(v, (70, 40, 70), (110, 60, 90))
    O(v, [(-40, 1500), (1120, 1500), (1120, 2000), (-40, 2000)], (70, 110, 190), 6)
    for yy, col in ((1000, (230, 60, 70)), (1160, (240, 240, 250)), (1320, (70, 120, 220))):
        v.line([(-20, yy), (1100, yy)], 16, col)
    for xx in (40, 1040):
        O(v, [(xx - 26, 880), (xx + 26, 880), (xx + 26, 1500), (xx - 26, 1500)], (190, 196, 210), 6)


def bag(v, x, y, ang):
    L = 620
    bx, by = x + L * math.sin(ang), y + L * math.cos(ang)
    v.line([(x, y), (bx, by)], 8, (200, 200, 210))
    OR(v, bx - 110, by - 20, bx + 110, by + 340, (210, 50, 60), 40, 8)
    v.line([(bx - 110, by + 60), (bx + 110, by + 60)], 6, (150, 30, 40))
    return bx, by + 160


def sh_ring(v, t, a, b):
    u = t - a
    p1, p2, p3 = CW("d7b", "punches", 0), CW("d7b", "punches", 1), CW("d7b", "not")
    hit = p3 + 0.35
    v.cam(1.0, 540, 960, 14 * math.exp(-(t - hit) * 6) if t > hit else 0, t)
    ringbg(v, t)
    ang = 0.0
    if t > p1:
        ang = -0.5 * math.exp(-(t - p1) * 2.5) * math.cos((t - p1) * 7)
    if t > p2:
        ang = 0.2 * math.exp(-(t - p2) * 4) * math.cos((t - p2) * 8)
    if t > p3:
        ang = 0.9 * clamp((t - p3) / 0.35) if t < hit else 0.9 * math.exp(-(t - hit) * 1.2)
    bx, by = bag(v, 540, 0, ang - 0.0)
    k = 0.74
    x, bob, expr = 300, 0, "determined"
    pose = idle(u)
    if p1 - 0.3 < t < p2:
        pose.update(rsh=-90 - 50 * math.sin((t - p1) * 14), rel=-30)
    if t > hit:
        dt = t - hit
        x = 300 - 230 * (1 - math.exp(-dt * 4))
        pose = dict(bob=-50 * math.sin(clamp(dt / 0.6) * math.pi), lsh=150, lel=0, rsh=-150, rel=0, lhip=20, rhip=-20)
        expr = "shocked"
    M(v, "before", expr, x, marlo_head_y(1760, k), k, **pose)
    hx, hy = body.hand_pos(x, marlo_head_y(1760, k), k, "R", pose["rsh"], pose["rel"])
    OE(v, hx, hy, 34, 30, (220, 50, 60), 5)
    sticker(v, "BOXING", 190, 110, (230, 60, 70), size=64, rot_deg=-4, scale=pop(t, CW("d7b", "giant")))
    if t > p2 and t < p3:
        sticker(v, "tap.", 780, 700, (110, 160, 200), size=60, rot_deg=4, scale=pop(t, p2))
    if t > hit:
        sticker(v, "WHAM!", 760, 560, (214, 70, 70), size=140, rot_deg=7, scale=pop(t, hit, 0.2))


def ceiling_pov(v, t, head_expr):
    sc.gradient_bg(v, (60, 64, 90), (30, 34, 56))
    for i, yy in enumerate((200, 480, 800)):
        sc_ = 1 + i * 0.35
        OR(v, 540 - 260 * sc_, yy, 540 + 260 * sc_, yy + 70 * sc_, (250, 252, 255), 14, 6)
    X, Y = v.P(540, 1450)
    sprites.place(v, sprites.load("head", "before", head_expr, v2.CACHE), "head", X, Y, 1.05 * v.zoom, 2)


def sh_floor(v, t, a, b):
    u = t - a
    v.cam(lerp(1.0, 1.06, u / (b - a)), 540, 960, 0, t)
    ceiling_pov(v, t, blinky(t, "flat", "tired_blink", 3.4, 0.4))
    sticker(v, "FLAT ON THE FLOOR", 540, 620, (80, 90, 150), size=64, rot_deg=-3, scale=pop(t, a + 0.3))
    bz = CW("d8", "buzzes")
    if t > bz:
        shake = 6 * math.sin(t * 60) * math.exp(-(t - bz) * 3)
        OR(v, 380 + shake, 1100, 700 + shake, 1380, (30, 34, 46), 24, 7)
        OR(v, 396 + shake, 1118, 684 + shake, 1362, (110, 190, 255), 16, 4)
        sticker(v, "BZZT", 780, 900, (255, 190, 40), fg=(30, 30, 40), size=80, rot_deg=6, scale=pop(t, bz, 0.2), stroke=0)


def sh_text(v, t, a, b):
    u = t - a
    v.cam(1.0, 540, 960, 0, t)
    sc.gradient_bg(v, (30, 34, 56), (60, 64, 100))
    nocam(v, lambda: _phone(v, t, a, u))


def _phone(v, t, a, u):
    OR(v, 140, 220, 940, 1500, (24, 26, 36), 70, 9)
    OR(v, 170, 270, 910, 1450, (236, 240, 248), 40, 5)
    v.text_screen("Priya", 540, 330, 70, (40, 40, 60), stroke_w=0)
    k = pop(t, a + 0.15, 0.3)
    OR(v, 200, 450, 200 + 620 * min(k, 1), 700, (150, 84, 214), 40, 5)
    if k > 0.8:
        v.text_screen("I heard you went", 510, 530, 50, (255, 255, 255), stroke_w=0)
        v.text_screen("to the gym. Proud of you!", 510, 610, 50, (255, 255, 255), stroke_w=0)
    h = pop(t, CW("tp", "Proud"), 0.3)
    if h > 0:
        s3.heart(v, 760, 780 - 40 * clamp((t - CW("tp", "Proud")) / 1.2), 40 * h)


def sh_stand(v, t, a, b):
    u = t - a
    cn = CW("d9", "cannot")
    v.cam(1.0, 540, 960, 8 * math.exp(-(t - cn) * 6) if t > cn else 0, t)
    ringbg(v, t)
    k = 0.74
    wob = math.sin(u * 14)
    rise = clamp((t - CW("d9", "stand")) / 1.0)
    if t < cn:
        pose = dict(bob=300 * (1 - rise) + 4 * wob, lsh=-10 + 20 * wob, lel=-30, rsh=10 - 20 * wob, rel=30, lhip=18 * wob, rhip=-18 * wob)
        expr = "tired" if t < CW("d9", "Smiles") else "excited"
    else:
        dt = t - cn
        pose = dict(bob=300 * clamp(dt / 0.25), lsh=140, lel=0, rsh=-140, rel=0, lhip=30, rhip=-30)
        expr = "shocked"
    M(v, "before", expr, 540, marlo_head_y(1760, k), k, **pose)
    sticker(v, "LEGS: DISCONNECTED", 540, 520, (80, 90, 170), size=58, rot_deg=-2, scale=pop(t, a + 0.6))
    if t > cn:
        sticker(v, "NOPE", 760, 760, (214, 70, 70), size=130, rot_deg=7, scale=pop(t, cn, 0.2))


def card_pic_yoga(v, T, t):
    O(v, [T(-190, 90), T(190, 90), T(190, 130), T(-190, 130)], (150, 84, 214), 5)               # mat
    for sg in (-1, 1):
        O(v, [T(0, 20), T(sg * 70, -50), T(sg * 120, 20), T(sg * 40, 70)], (255, 150, 200), 5)    # lotus petals
    O(v, [T(0, -110), T(-50, 20), T(0, 70), T(50, 20)], (255, 120, 170), 5)
    v.circ(*T(0, -150), 22, (255, 200, 60))
    v.circ(*T(150, -90), 8, (255, 190, 60))


def card_pic_box(v, T, t):
    O(v, [T(-120, -110), T(40, -140), T(130, -40), T(120, 70), T(30, 110), T(-100, 90), T(-150, -10)], (220, 50, 60), 6)       # glove
    O(v, [T(-100, 90), T(30, 110), T(40, 170), T(-95, 170)], (240, 240, 245), 6)
    O(v, [T(-10, -60), T(80, -70), T(95, -10), T(10, 0)], (190, 36, 46), 4)
    sparkle_ = [T(150, -150), T(-170, -120)]
    for p in sparkle_:
        v2.sparkle(v, p[0], p[1], 20, (255, 255, 255))


def sh_poll5(v, t, a, b):
    u = t - a
    v.cam(1.0, 540, 960, 0, t)
    ringbg(v, t)
    a_in, b_in = ease_back((u - 0.1) / 0.35), ease_back((u - 0.35) / 0.35)
    ta, tb = (CW("d10", "yoga"), CW("d10", "yoga") + 1.5), (CW("d10", "boxing"), CW("d10", "boxing") + 1.6)
    ba = 1.0 if ta[0] - 0.1 <= t < ta[1] else 0.0
    bb = 1.0 if tb[0] - 0.1 <= t < tb[1] else 0.0
    bob = 6 * math.sin(t * 2.4)
    if a_in > 0:
        draw_card(v, lerp(-300, 268, min(1, a_in)), 520 + bob, -5, 0.9 * min(1.0, max(a_in, 0.2)), "A", "YOGA|CLASS", "NEXT WORKOUT?", (150, 84, 214), card_pic_yoga, t, ba)
    if b_in > 0:
        draw_card(v, lerp(1380, 812, min(1, b_in)), 520 - bob, 5, 0.9 * min(1.0, max(b_in, 0.2)), "B", "BOXING|RING", "NEXT WORKOUT?", (230, 60, 70), card_pic_box, t, bb)
    if u > 0.45:
        nocam(v, lambda: v.text_screen("VS", 540, 520, 104, GOLD, stroke_w=12, scale=pop(t, a + 0.45)))
    pose = idle(u)
    expr = blinky(t, "tired", "tired_blink", 3.0, 0.8)
    if ba:
        pose.update(lsh=118, lel=-8, rsh=-6, rel=0); expr = "smirk_l"
    if bb:
        pose.update(rsh=-118, rel=8, lsh=6); expr = "smirk_r"
    M(v, "before", expr, 540, 1235, 0.55, **pose)
    if t > CW("d10", "Comment"):
        sticker(v, "COMMENT!", 330, 960, GOLD, fg=(30, 30, 40), size=54, rot_deg=-3, scale=pop(t, CW("d10", "Comment")), stroke=0)
    if t > B("d11"):
        sticker(v, "FOLLOW · DAY 2 ›", 700, 960, (255, 80, 150), size=54, rot_deg=3, scale=pop(t, B("d11")))


FN = {"door": sh_door, "recap": sh_recap, "mirror": sh_mirror, "tread": sh_tread, "launch": sh_launch, "diagram": sh_diagram,
      "stuck": sh_stuck, "dumb": sh_dumb, "yoga1": sh_yoga1, "yoga2": sh_yoga2, "yoga3": sh_yoga3, "roll": sh_roll, "ring": sh_ring, "floor": sh_floor,
      "text": sh_text, "stand": sh_stand, "poll": sh_poll5, "loop": sh_loop5}


def render(t):
    v = View()
    for name, a, b in SHOTS:
        if a <= t < b or (name == SHOTS[-1][0] and t >= a):
            FN[name](v, t, a, b)
            break
    return v


def caption_y(t):
    poll_a = [a for n, a, b in SHOTS if n == "poll"][0]
    return 1085 if t >= poll_a - 0.01 else 1290


def post(img, t):
    return img
