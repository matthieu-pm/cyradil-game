"""Enshu Courts: thatched praying-hands houses, dark cedar and paper light in deep snow, after Shirakawa-go."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import *

palette.update({name: shades.split() for name, shades in {
    "cedar": "6b4a3a 755242 604234",
    "plank": "8a6a52 957459 7d5f49 856248",
    "wood": "7a5a45 86644d 6e503d",
    "board": "a98260 b58d69 9c7656",
    "beam": "3f2f2b 493731",
    "lacquer": "2d2832 35303b 27232c",
    "thatch": "9a8258 8a7350 a68e62 7d6848 93794f",
    "moss": "7d7f52 8b8a5b 727448 968f60",
    "reed": "c0a673 b3986a",
    "bark": "6d5d55 77665c 62534c 80705f",
    "snow": "f3f7fa e8eff5 fbfdfe",
    "stone": "8d9298 9aa0a5 80868d a5aaae",
    "cap": "b9bec1 c5c9ca",
    "paper": "f5ecd8 efe4cb",
    "linen": "f1e8d6 e6dbc6",
    "red": "c4472f b53d28",
    "indigo": "2f4577 283c69",
    "cloth": "2f4577 b53d28 efe4cb 5f7a55 6a4a72",
    "books": "f1e8d6 e6dbc6 d9cba9 b53d28",
    "bamboo": "a9ad62 989d55 b9bb72",
    "tatami": "b8b582 aeac78 c1bd8b",
    "leaf": "4c6b4a 567855 426041",
    "water": "5a9db4 66a9bf",
    "ice": "cfe5ec bfdbe5",
    "steam": "eef4f6 e2ecf0",
    "gravel": "d5d6d1 c9cbc7 dcdcd6",
    "clay": "8d5a44 7e4f3c",
    "brass": "c2934a d0a356",
    "rice": "faf5e8",
    "straw": "d0b273 c2a366",
    "rope": "d8bf86 cbb078",
}.items()})

INKBLACK, RED, INDIGO, WHITE = "2a2740", "c4472f", "2f4577", "f3ead8"
DROP = ["....w....", "...www...", "...www...", "..wwwww..", ".wwwwwww.", ".w.wwwww.", ".w.wwwww.", "..w.www..", "...www..."]
SEAL = ["rrrrrrrrr", "r.......r", "r.rrr.r.r", "r...r.r.r", "r.r.r.r.r", "r.r.r...r", "r.r.rrr.r", "r.......r", "rrrrrrrrr"]
BRUSH = ["...b...", "...b...", "...b...", "...b...", "..www..", "..www..", "...w..."]
BOWL = [".......", "r.....r", "rrrrrrr", ".rrrrr.", "..rrr..", ".rrrrr."]
WAVE = ["..www....", ".w..ww...", "w....ww..", "......www", "wwwwwwwww"]
INK = {"w": "f3ead8", "r": "c4472f", "b": "a98260", "k": "2a2740"}


def drift(m, x, y, w, d, h=16, n=5):
    """A heap of shovelled snow."""
    for i in range(n):
        t = (i + 0.5) / n - 0.5
        q = m.rng.uniform(0.3, 0.42) * max(d, w * 0.62)
        m.drum(x + t * (w - q), y + m.rng.uniform(-0.12, 0.12) * d, 0, q, h * m.rng.uniform(0.6, 1.15) * (1.2 - abs(t)), "snow", 9,
               q * 0.45, squash=min(1, d / w * 1.3))


def puff(m, x, y, z, r=20, n=3):
    """Steam: soft balls thinning as they climb."""
    for i in range(n):
        q = r * (1 - 0.24 * i)
        at = x + 0.5 * q * (-1) ** i, y + 0.3 * q * (i % 3 - 1), z + i * r * 1.05
        m.drum(*at, q * 0.6, q * 0.5, "steam", 8, q)
        m.drum(at[0], at[1], at[2] + q * 0.5, q, q * 0.6, "steam", 8, q * 0.45)


def kanban(m, x, y, z, mark, field, w=130, h=74):
    """A painted board standing on the eave, tipped to be read from the street."""
    with m.at(x, y, z):
        m.box(0, 0, h / 2, w + 14, 10, h + 14, "beam")
        m.box(0, -6, h / 2, w, 5, h, field)
        m.emblem(0, -11, h / 2, mark, (h - 14) / len(mark), INK)
        for s in sides:
            m.beam((s * w * 0.4, 4, h * 0.8), (s * w * 0.4, 60, 6), 7, "beam")


def chochin(m, x, y, z, s=1.0, color="light", rope=0):
    """A round paper lantern."""
    m.drum(x, y, z - 17 * s, 10 * s, 11 * s, color, 8, 15 * s)
    m.drum(x, y, z - 6 * s, 15 * s, 12 * s, color, 8)
    m.drum(x, y, z + 6 * s, 15 * s, 11 * s, color, 8, 10 * s)
    for t in (-20, 17):
        m.drum(x, y, z + t * s, 10 * s, 4 * s, "beam", 8)
    if rope:
        m.put(x, y, z + 20 * s, 2.5, 2.5, rope, "beam")
    m.light(x, y - 14, z, "ffb978")


def shoji(m, x, z, w=90, h=90, lit=True):
    m.window(x, z, w, h, lit=lit, frame="beam", sill="beam", bars=(max(1, round(w / 24) - 1), max(1, round(h / 34) - 1)))


def noren(m, x, z, w, h=60, color=INDIGO, mark=None, y=-14):
    """A split shop curtain."""
    n = max(3, round(w / 34))
    m.box(x, y, z, w + 18, 5, 5, "bamboo")
    for i in range(n):
        m.box(x + (i + 0.5) * w / n - w / 2, y - 1, z - h / 2 - 2, w / n - 3, 3, h, color)
    if mark:
        m.emblem(x, y - 4, z - h * 0.52, mark, h * 0.74 / len(mark), INK)


def slide(m, x, w=140, h=184, color=None, main=True, lamp=0, z=0, step=True, lit=True):
    """Paired sliding doors, paper above and plank below."""
    with m.at(x, 0, z):
        m.box(0, -3, h / 2, w, 7, h, "cedar")
        for s in sides:
            m.box(s * w / 4, -7, h * 0.62, w / 2 - 12, 4, h * 0.62, "light" if lit else "paper")
            for i in (-1, 0, 1):
                m.box(s * w / 4 + i * w / 8, -10, h * 0.62, 3, 3, h * 0.62, "beam")
            for t in (0.46, 0.62, 0.78):
                m.box(s * w / 4, -10, h * t, w / 2 - 12, 3, 3, "beam")
            m.box(s * (w / 2 + 7), -5, h / 2 + 3, 14, 15, h + 6, "beam")
        m.box(0, -9, h / 2, 7, 7, h, "beam")
        m.box(0, -7, h + 8, w + 34, 19, 15, "beam")
        if color:
            noren(m, 0, h + 2, w - 6, 56, color, y=-22)
        if step:
            m.put(0, -30, 0, w + 50, 54, 12, "cap")
        if lamp:
            chochin(m, lamp * (w / 2 + 34), -26, h - 26, rope=26)
        if main:
            m.enter(0, -64)


def body(m, w, d, h, wall="plank", foot="stone", gap=62):
    m.put(0, 0, 0, w + 24, d + 24, 14, foot)
    m.put(0, 0, 12, w, d, h - 12, wall)
    for k in (0, 1, 3):
        with m.face(w, d, k):
            m.timber(w if k % 2 == 0 else d, 12, h - 12, gap=gap if k == 0 else gap * 2, posts=3, rails=(0, 0.52, 1), size=12)


def hood(m, w, y, z, out=54, snow=0.6, x=0, posts=False, color="bark"):
    """A plank eave over the ground floor, held by struts."""
    with m.at(x, 0, 0):
        m.lean(w, y - out, z - 24, y + 4, z + 14, color, rows=2, cols=max(3, round(w / 110)), snow=snow, edge="beam")
        for u in spaced(w - 40, max(2, round(w / 230) + 1)):
            if posts:
                m.put(u, y - out + 12, 0, 12, 12, z - 24, "beam")
            else:
                m.beam((u, y, z - 66), (u, y - out + 16, z - 28), 8, "beam")


def gassho(m, w, d, z, rise, tiers=2, snow=0.42, wall="plank", over=40, side=46, dark=(), color="thatch", ropes=True, lit=True):
    """Praying-hands thatch, its ridge north to south so the papered gable faces the street. Returns the ridge height."""
    with m.at(turn=90):
        top = m.gable(d, w, z, rise, color, over=over, side=side, wall=wall, edge=None, cap="thatch", thick=30, lap=7,
                      rows=max(4, round(rise / 95)), cols=max(4, round(d / 130)), snow=snow, capsize=46)
    pitch = rise / (w / 2)
    with m.face(w, d, 0, z):
        tall = rise * 0.82 / tiers
        for i in range(tiers):
            low = i * tall
            wide, clear = w * (1 - low / rise), w * (1 - (low + tall * 0.86) / rise) * 0.96
            m.box(0, -7, low + 7, wide, 14, 15, "beam")
            n = max(1, round(clear / 92))
            for j in range(n):
                shoji(m, (j + 0.5 - n / 2) * clear / n, low + tall * 0.5, min(76, clear / n - 20), tall * 0.5, lit and (i, j) not in dark)
            for s in sides:
                u = s * (clear / 2 + 12)
                m.box(u, -4, low + tall * 0.42, 11, 8, tall * 0.7, "beam")
        m.box(0, -7, rise * 0.83, w * 0.2, 12, 11, "beam")
        # Barge poles under the cut reed.
        for s in sides:
            m.beam((s * (w / 2 + 6), -side + 8, 2), (0, -side + 8, rise + 8), 17, "reed", 13)
    if ropes:
        for y in spaced(d - 30, max(3, round(d / 120))):
            m.beam((-46, y, top + 2 - 30 * pitch), (0, y, top + 30), 9, "rope")
            m.beam((46, y, top + 2 - 30 * pitch), (0, y, top + 30), 9, "rope")
            m.box(0, y, top + 26, 13, 34, 13, "cedar")
    return top


def shingles(m, w, d, z, rise, snow=0.5, wall="plank", over=44, side=40, **more):
    """A lighter board roof weighted with stones, its ridge north to south."""
    with m.at(turn=90):
        top = m.gable(d, w, z, rise, "bark", over=over, side=side, wall=wall, edge="beam", cap="beam", snow=snow, **more)
    return top


def channel(m, x, y, length, turn=0, w=56, bridge=None):
    """A stone-lined melt channel along local X."""
    with m.at(x, y, 0, turn):
        m.put(0, 0, 0, length, w, 9, "water")
        for s in sides:
            n = max(2, round(length / 70))
            for i in range(n):
                m.put((i + 0.5) * length / n - length / 2, s * (w / 2 + 9), 0, length / n - 3, 22, m.rng.uniform(15, 21),
                      "stone")
                if m.rng.random() < 0.6:
                    m.put((i + 0.5) * length / n - length / 2, s * (w / 2 + 11), 16, length / n * 0.8, 18, 11, "snow")
        for i in range(max(1, round(length / 120))):
            m.put(m.rng.uniform(-0.45, 0.45) * length, m.rng.uniform(-0.2, 0.2) * w, 9, 34, 5, 1.5, "ice")
        if bridge is not None:
            m.put(bridge, 0, 20, 90, w + 50, 9, "board")


def washi(m, x, y, turn=0, n=3, h=150):
    """Fresh paper drying on boards leant against a rail."""
    with m.at(x, y, 0, turn):
        for i in range(n):
            u = (i - (n - 1) / 2) * 62
            m.box(u, 0, h / 2, 52, 6, h, "board", rx=-0.22)
            m.box(u, -5, h * 0.7, 42, 3, h * 0.36, "paper", rx=-0.22)
            m.box(u, -5, h * 0.3, 42, 3, h * 0.36, "paper", rx=-0.22)


def ropework(m, x, y, h, r, n=10, base=0):
    """Winter ropes: a pole with lines spread to the ground so snow cannot break the boughs."""
    m.put(x, y, base, 9, 9, h, "bamboo")
    m.drum(x, y, base + h - 6, 11, 14, "rope", 6, 3)
    for i in range(n):
        a = tau * i / n
        m.beam((x, y, base + h - 4), (x + r * cos(a), y + r * sin(a), base + 8), 3.5, "rope")


def pine(m, x, y, h=220, r=80, wrapped=True):
    """A clipped garden pine under its winter ropes."""
    m.beam((x, y, 0), (x + 12, y, h * 0.5), 18, "cedar")
    for i, (t, q) in enumerate(((0.3, 1), (0.5, 0.78), (0.7, 0.52))):
        m.drum(x + (-10, 14, 2)[i], y, h * t, r * q, 22, "leaf", 8, r * q * 0.6)
        m.drum(x + (-10, 14, 2)[i], y, h * t + 21, r * q * 0.62, 9, "snow", 8, r * q * 0.35)
    if wrapped:
        ropework(m, x, y, h, r * 1.1, 9)


def house0():
    """The great farmhouse: three papered floors under one roof, two for silkworms, one for sleeping."""
    m = Asset("House0")
    w, d = 780, 800
    body(m, w, d, 258)
    gassho(m, w, d, 258, 580, 3, dark={(0, 1), (1, 2)})
    hood(m, w + 60, -d / 2, 254)
    with m.face(w, d, 0):
        slide(m, 0, 150, 176, INDIGO, lamp=1)
        for x in (-265, 265):
            shoji(m, x, 125, 150, 96, x < 0)
        m.box(-265, -12, 62, 170, 16, 10, "beam")
    for i in range(12):
        m.prism([(300 + (i % 4) * 27 + 12 * cos(tau * k / 6) - 60, 14 + (i // 4) * 24 + 12 * sin(tau * k / 6)) for k in range(6)],
                -d / 2 - 62, -d / 2 - 14, "wood")
    drift(m, -300, -d / 2 - 90, 180, 90, 26)
    m.solid(0, 0, w + 20, d + 20, 700)
    m.solid(282, -d / 2 - 40, 110, 50, 80)
    return m


def house1():
    """An elder's house: a broad veranda under a skirt of bark, a pine in ropes at the corner."""
    m = Asset("House1")
    w, d = 640, 560
    m.put(0, 0, 0, w + 250, d + 230, 16, "stone")
    m.put(0, 0, 16, w + 220, d + 200, 28, "board")
    m.put(0, 0, 40, w, d, 250, "plank")
    with m.face(w, d, 0, 44):
        m.timber(w, 0, 200, gap=70, posts=3, size=12)
        slide(m, 60, 140, 172, "6a4a72", main=False, step=False)
        shoji(m, -190, 92, 200, 140)
        shoji(m, 240, 92, 100, 140, False)
    m.skirt(w + 290, d + 240, 246, w + 20, d + 20, 330, "bark", rows=3, cols=8, snow=0.5)
    m.put(0, 0, 290, w, d, 60, "plank")
    gassho(m, w, d, 350, 440, 2, snow=0.46, dark={(0, 0)})
    for x in (-420, -210, 170, 420):
        m.put(x, -370, 40, 14, 14, 214, "beam")
    for x in (-420, 420):
        for y in (0, 340):
            m.put(x, y, 40, 14, 14, 214, "beam")
    for a, b in ((-420, -210), (170, 420)):
        m.box((a + b) / 2, -372, 84, b - a, 7, 7, RED)
        for u in spaced(b - a, 5):
            m.put((a + b) / 2 + u, -372, 44, 5, 5, 40, RED)
    m.stairs(-20, -470, 170, 2, 20, 34, "cap")
    m.enter(-20, -500)
    chochin(m, -120, -384, 186, 1.3, rope=34)
    chochin(m, 80, -384, 186, 1.3, rope=34)
    pine(m, 395, -520, 230, 78)
    m.solid(0, 0, w + 220, d + 200, 640)
    m.solid(395, -520, 70, 70, 180)
    return m


def house2():
    """The paper-makers: sheets drying along the front, a vat under the lean-to, bark strips on a pole."""
    m = Asset("House2")
    w, d = 600, 680
    with m.at(-150):
        body(m, w, d, 250)
        gassho(m, w, d, 250, 440, 2, color="moss", snow=0.34)
        hood(m, w + 50, -d / 2, 246)
        with m.face(w, d, 0):
            slide(m, 140, 134, 172, "5f7a55", lamp=1)
            shoji(m, -130, 122, 220, 100)
    washi(m, -330, -d / 2 - 130, 0, 4)
    with m.at(325, -50):
        m.put(0, 0, 0, 370, 520, 10, "gravel")
        for x in (-130, 165):
            for y in (-156, 240):
                m.put(x, y, 0, 14, 14, 226 if y < 0 else 290, "beam")
        m.lean(400, -170, 226, 290, 310, "bark", snow=0.5, cols=4)
        # The vat, with a mould ready to dip.
        m.put(0, -215, 0, 230, 120, 74, "board")
        m.put(0, -215, 70, 206, 96, 6, "water")
        for u in (-110, 0, 110):
            m.put(u, -215, 0, 9, 126, 78, "beam")
        m.box(30, -225, 90, 100, 70, 5, "bamboo", rx=0.12)
        m.box(30, -225, 93, 88, 58, 3, "paper", rx=0.12)
        m.put(-90, 80, 0, 90, 70, 60, "paper")
        m.put(-90, 80, 60, 96, 76, 8, "board")
        m.solid(0, -215, 240, 130, 80)
        m.solid(-90, 80, 96, 76, 70)
        for x in (-130, 165):
            m.solid(x, -156, 20, 20, 210)
    m.box(330, -d / 2 - 90, 150, 260, 7, 7, "bamboo")
    for x in (215, 445):
        m.put(x, -d / 2 - 90, 0, 9, 9, 156, "bamboo")
    for i in range(9):
        m.box(230 + i * 25, -d / 2 - 90, 112 - (i % 3) * 5, 13, 5, 74 + (i % 3) * 10, "straw")
    m.solid(-150, 0, w + 20, d + 20, 600)
    m.solid(-330, -d / 2 - 130, 250, 50, 150)
    m.solid(330, -d / 2 - 90, 240, 20, 150)
    return m


def house3():
    """The mill: a melt channel turns the wheel that pounds rice and paper bark."""
    m = Asset("House3")
    w, d = 580, 620
    with m.at(-90):
        m.put(0, 0, 0, w + 20, d + 20, 90, "stone")
        with m.face(w + 20, d + 20, 0):
            m.stones(w + 20, 0, 90, "stone", 30, 0.7)
        m.put(0, 0, 90, w, d, 190, "cedar")
        with m.face(w, d, 0, 90):
            m.timber(w, 0, 190, gap=66, posts=2, size=12)
            shoji(m, -170, 100, 150, 90)
        with m.face(w, d, 1, 90):
            m.timber(d, 0, 190, gap=90, posts=2, size=12)
        gassho(m, w, d, 280, 430, 2, snow=0.5, dark={(0, 2)})
        with m.face(w, d, 0, 0):
            with m.at(120, 0, 90):
                slide(m, 0, 124, 168, INDIGO, step=False, main=False, lamp=-1)
            m.put(120, -60, 0, 180, 110, 90, "stone")
            for i in range(3):
                m.put(120, -130 - i * 32, 0, 160, 34, 66 - i * 24, "cap")
            m.enter(120, -250)
    # Wheel, flume and race on the east side.
    channel(m, 330, 0, 860, 90, 90)
    with m.at(330, -60, 152):
        r = 138
        for s in sides:
            for i in range(14):
                a = tau * i / 14
                m.box(s * 38, r * cos(a), r * sin(a), 9, 72, 20, "wood", rx=a + pi / 2)
            for i in range(4):
                m.box(s * 38, 0, 0, 8, r * 2, 11, "cedar", rx=pi * i / 4)
        for i in range(14):
            a = tau * (i + 0.5) / 14
            m.box(0, r * cos(a), r * sin(a), 78, 44, 6, "board", rx=a)
        m.box(-50, 0, 0, 150, 22, 22, "beam")
    m.box(330, 215, 286, 70, 360, 8, "board", rx=0.03)
    for s in sides:
        m.box(330 + s * 34, 215, 300, 8, 360, 26, "wood", rx=0.03)
    m.box(330, 215, 294, 58, 356, 7, "water", rx=0.03)
    m.box(330, 28, 252, 50, 12, 84, "water")
    for y in (120, 360):
        for s in sides:
            m.put(330 + s * 34, y, 0, 13, 13, 288, "beam")
    for i in range(3):
        sack(m, -330 + i * 52, -d / 2 - 70, 0, 1.0, "linen")
    m.solid(-90, 0, w + 24, d + 24, 600)
    m.solid(330, 0, 150, 860, 260)
    m.solid(30, -d / 2 - 60, 180, 110, 90)
    m.solid(-278, -d / 2 - 70, 150, 46, 44)
    return m


def house4():
    """Two generations side by side: a tall gable, a low one, and the family's white fireproof store."""
    m = Asset("House4")
    with m.at(-230, 40):
        body(m, 560, 720, 254)
        gassho(m, 560, 720, 254, 440, 2, dark={(0, 0)})
        hood(m, 590, -360, 248)
        with m.face(560, 720, 0):
            slide(m, 110, 130, 174, RED, lamp=1)
            shoji(m, -130, 122, 190, 96)
        m.solid(0, 0, 580, 740, 600)
    with m.at(200, -50):
        body(m, 360, 560, 210)
        gassho(m, 360, 560, 210, 290, 1, snow=0.55, over=34, color="moss")
        hood(m, 380, -280, 206)
        with m.face(360, 560, 0):
            shoji(m, 0, 118, 210, 90)
        m.solid(0, 0, 380, 580, 440)
    with m.at(490, 120):
        m.put(0, 0, 0, 250, 330, 70, "lacquer")
        m.put(0, 0, 70, 240, 320, 210, "paper")
        with m.face(250, 330, 0):
            for i in range(5):
                m.beam((-120 + i * 50, -4, 4), (-85 + i * 50, -4, 66), 4, "cap", 3)
                m.beam((-85 + i * 50, -4, 4), (-120 + i * 50, -4, 66), 4, "cap", 3)
        with m.face(240, 320, 0):
            m.doorway(0, 88, 160, "lacquer", "cap", main=False, step="cap", metal="brass")
            m.window(0, 330, 44, 34, lit=False, frame="lacquer", sill=None)
        shingles(m, 240, 320, 280, 110, snow=0.7, wall="paper", rows=4, cols=4)
        m.solid(0, 0, 260, 340, 340)
    # Snow shovels and a sledge.
    for i in range(2):
        m.beam((330 + i * 34, -340, 4), (316 + i * 34, -322, 150), 6, "bamboo")
        m.box(330 + i * 34, -342, 24, 30, 6, 44, "board", rx=-0.12)
    drift(m, 470, -170, 190, 110, 30)
    m.solid(345, -335, 80, 40, 120)
    return m


def openfront(m, x, w, goods, color, mark, z=0):
    """A raised shop floor open to the street, goods stepped on shelves behind a curtain."""
    with m.at(x):
        m.box(0, -1, 104, w, 5, 176, "2b2226")
        m.box(0, -4, 112, w - 26, 4, 122, "c99a56")
        for s in sides:
            m.put(s * (w / 2 + 6), -8, 0, 16, 22, 206, "beam")
        m.box(0, -8, 204, w + 40, 22, 18, "beam")
        m.put(0, -46, 0, w, 90, 34, "cedar")
        m.put(0, -46, 34, w + 10, 98, 8, "board")
        m.put(0, -22, 42, w - 20, 40, 28, "wood")
        with m.at(0, 0, 0):
            goods(m)
        noren(m, 0, 206, w - 6, 52, color, mark, y=-26)
        m.light(0, -80, 150, "ffb978")


def shop0():
    """Paper and ink: rolled sheets, ink sticks by the tray, and a brush taller than its maker."""
    m = Asset("Shop0")
    w, d = 700, 640
    body(m, w, d, 250)
    gassho(m, w, d, 250, 480, 2, snow=0.4, dark={(1, 0)})
    hood(m, w + 50, -d / 2, 262, out=66)
    kanban(m, 110, -d / 2 - 44, 262, BRUSH, INKBLACK)

    def goods(m):
        for i in range(9):
            m.box(-140 + i * 35, -22, 84 + (i % 2) * 6, 13, 13, 40, ("paper", INDIGO, "paper", RED)[i % 4])
        for i in range(4):
            m.put(-120 + i * 80, -66, 42, 62, 42, 14, ("paper", "lacquer")[i % 2])
            m.put(-120 + i * 80, -66, 56, 46, 30, 6, ("paper", "2a2740")[i % 2])
    with m.face(w, d, 0):
        openfront(m, 110, 370, goods, INKBLACK, BRUSH)
        slide(m, -220, 124, 176, None, lamp=-1)
    # The great brush.
    with m.at(-315, -d / 2 - 100):
        m.put(0, 0, 0, 66, 66, 26, "stone")
        m.drum(0, 0, 26, 3, 40, "2a2740", 10, 24)
        m.drum(0, 0, 66, 24, 26, "paper", 10, 20)
        m.drum(0, 0, 92, 16, 12, "red", 10)
        m.drum(0, 0, 104, 12, 190, "bamboo", 8)
        m.drum(0, 0, 292, 15, 10, "red", 8, 5)
        m.solid(0, 0, 66, 66, 280)
    washi(m, 380, -d / 2 - 105, 0, 1, 130)
    m.solid(0, 0, w + 20, d + 20, 620)
    m.solid(110, -d / 2 - 48, 380, 100, 80)
    m.solid(380, -d / 2 - 105, 60, 40, 130)
    return m


def shop1():
    """Lacquer: a town shop under stone-weighted boards, red bowls stacked like flowers."""
    m = Asset("Shop1")
    w, d = 760, 560
    body(m, w, d, 250, wall="cedar")
    m.put(0, 30, 250, w - 60, d - 60, 200, "cedar")
    with m.at(0, 30, 250), m.face(w - 60, d - 60, 0):
        m.timber(w - 60, 0, 200, gap=88, posts=2, size=12)
        for x in (-230, 0, 230):
            shoji(m, x, 104, 170, 100, x != 0)
        m.box(0, -36, 40, w - 80, 7, 8, RED)
        for u in spaced(w - 90, 12):
            m.put(u, -36, 0, 6, 6, 40, RED)
        m.put(0, -20, -6, w - 60, 46, 8, "board")
    hood(m, w + 60, -d / 2, 256, out=66, snow=0.45)
    with m.at(0, 30):
        shingles(m, w - 60, d - 60, 450, 150, snow=0.42, wall="cedar", over=60, rows=6, cols=6, side=50)
        with m.at(0, 0, 0), m.face(w - 60, d - 60, 0):
            m.box(0, -8, 492, 120, 8, 62, INKBLACK)
            m.emblem(0, -14, 492, BOWL, 9, INK)
        for x in (-250, -120, 130, 260):
            for y in (-180, 0, 170):
                m.put(x + m.rng.uniform(-14, 14), y, 480 + 150 * (1 - abs(x) / 350) + 12, 40, 34, 20, "stone", rz=m.rng.random())

    def goods(m):
        for i in range(8):
            x = -168 + i * 48
            for k in range(3 if i % 2 else 2):
                m.drum(x, -22, 70 + k * 13, 9, 13, ("red", "lacquer")[(i + k) % 2], 8, 18)
        for i in range(3):
            m.put(-130 + i * 130, -68, 42, 84, 40, 22, ("lacquer", "red", "lacquer")[i])
            m.put(-130 + i * 130, -68, 64, 88, 44, 6, "gold" if i == 1 else "red")
    with m.face(w, d, 0):
        openfront(m, -110, 430, goods, RED, None)
        slide(m, 255, 124, 176, INDIGO, lamp=1)
    m.solid(0, 0, w + 20, d + 20, 600)
    m.solid(-110, -d / 2 - 48, 440, 100, 80)
    return m


def shop2():
    """Brewer and noodle counter: a cedar ball over the door, straw-wrapped casks, a pot always steaming."""
    m = Asset("Shop2")
    w, d = 620, 660
    with m.at(-90):
        body(m, w, d, 244)
        gassho(m, w, d, 244, 430, 2, snow=0.5, dark={(0, 2)})
        hood(m, w + 40, -d / 2, 256, out=64)
        kanban(m, 100, -d / 2 - 42, 262, WAVE, RED, 150)
        with m.face(w, d, 0):
            slide(m, -190, 124, 176, INDIGO, lamp=None)

            def goods(m):
                for x in (-90, 0):
                    m.drum(x, -24, 70, 30, 24, "iron", 10, 34)
                    m.drum(x, -24, 92, 30, 3, "steam", 10)
                    puff(m, x, -34, 98, 19)
                for i in range(4):
                    m.drum(62 + i * 22, -30, 70, 6, 12, "red" if i % 2 else "indigo", 8, 10)
            openfront(m, 100, 300, goods, RED, WAVE)
            # The cedar ball, green when the new sake is ready.
            m.box(-86, -52, 208, 6, 60, 6, "beam")
            for q, z in ((20, 128), (30, 140), (34, 154), (30, 170), (20, 184)):
                m.drum(-86, -78, z, q, 15, "leaf", 10)
    with m.at(330, -d / 2 + 40):
        for j, n in enumerate((3, 2, 1)):
            for i in range(n):
                x = (i - (n - 1) / 2) * 78
                m.drum(x, 0, j * 72, 35, 70, "straw", 10, 36)
                for t in (12, 34, 56):
                    m.drum(x, 0, j * 72 + t, 37.5, 4, "rope", 10)
                m.box(x, -37, j * 72 + 36, 32, 4, 34, "paper")
                m.box(x, -40, j * 72 + 36, 16, 3, 18, RED if (i + j) % 2 else INKBLACK)
        m.put(0, 0, 216, 56, 56, 12, "snow")
        m.solid(0, 0, 230, 76, 210)
    for x in (-30, 60):
        stool(m, x, -d / 2 - 140, "cedar", 19)
    m.solid(-90, 0, w + 20, d + 20, 600)
    m.solid(10, -d / 2 - 48, 310, 100, 80)
    return m


def bath(m, x, y, rx=230, ry=160):
    """A hot spring ringed with boulders."""
    with m.at(x, y):
        m.drum(0, 0, 0, rx, 14, "water", 14, squash=ry / rx)
        for i in range(16):
            a = tau * i / 16
            s = m.rng.uniform(46, 76)
            m.put(rx * cos(a), ry * sin(a), 0, s, s, s * m.rng.uniform(0.5, 0.95), "stone", rz=m.rng.random())
            if i % 2:
                m.put(rx * cos(a), ry * sin(a), s * 0.72, s * 0.8, s * 0.8, 16, "snow", rz=m.rng.random())
        for i, (u, v) in enumerate(((-0.5, 0.2), (0.05, -0.3), (0.5, 0.25))):
            puff(m, u * rx, v * ry, 26, 30 - 4 * i, 3)
        m.solid(0, 0, 2 * rx + 60, 2 * ry + 60, 60)


def inn():
    """The Kettle and Crane: a tall thatched house between bath wings, steam rising by the garden wall."""
    m = Asset("Inn")
    w, d = 720, 880
    with m.at(-60, 60):
        body(m, w, d, 260, wall="cedar")
        m.put(0, 0, 260, w, d, 190, "plank")
        with m.face(w, d, 0, 260):
            m.timber(w, 0, 190, gap=90, posts=2, size=12)
            for x in (-240, 0, 240):
                shoji(m, x, 102, 170, 100, x != 240)
        gassho(m, w, d, 450, 560, 3, snow=0.38, dark={(0, 1), (2, 0)})
        with m.face(w, d, 0):
            slide(m, 0, 220, 186, None, main=False)
            for x in (-245, 245):
                shoji(m, x, 126, 170, 110)
        hood(m, w + 60, -d / 2, 272, out=58, snow=0.5)
        # The porch: a small gable over the way in.
        with m.at(0, -d / 2 - 130):
            for s in sides:
                m.put(s * 160, -90, 0, 20, 20, 232, "cedar")
            m.box(0, -92, 238, 380, 20, 22, "beam")
            shingles(m, 330, 230, 250, 110, snow=0.45, wall="cedar", over=34, side=30, rows=4, cols=3)
            with m.at(0, -118):
                m.box(0, 0, 286, 130, 8, 44, INKBLACK)
                m.emblem(0, -6, 286, WAVE, 7, INK)
            for s in sides:
                chochin(m, s * 118, -96, 178, 1.3, "light", rope=36)
            noren(m, 0, 226, 200, 62, RED, WAVE, y=-104)
        m.enter(0, -d / 2 - 300)
        m.solid(0, 0, w + 20, d + 20, 800)
        for s in sides:
            m.solid(s * 160, -d / 2 - 220, 22, 22, 232)
    # West wing with its veranda.
    with m.at(-660, 130):
        ww, dd = 460, 620
        m.put(0, 0, 0, ww + 40, dd + 40, 18, "stone")
        m.put(0, -dd / 2 - 40, 18, ww, 90, 26, "board")
        m.put(0, 0, 18, ww, dd, 240, "plank")
        with m.face(ww, dd, 0, 40):
            m.timber(ww, 0, 214, gap=76, posts=2, size=12)
            for x in (-110, 110):
                shoji(m, x, 98, 170, 136, x < 0)
        for x in spaced(ww - 20, 4):
            m.put(x, -dd / 2 - 78, 40, 11, 11, 170, "beam")
        hood(m, ww + 30, -dd / 2, 246, out=84, snow=0.55)
        shingles(m, ww, dd, 258, 190, snow=0.5, rows=6, cols=6)
        m.solid(0, -20, ww + 40, dd + 100, 420)
    # East: the open-air bath behind a bamboo screen.
    with m.at(640, 0):
        bath(m, 0, -10, 230, 170)
        for i in range(26):
            m.put(-250 + i * 20, 300, 0, 17, 13, m.rng.uniform(168, 180), "bamboo")
        for z in (50, 140):
            m.box(0, 291, z, 520, 6, 8, "beam")
        m.solid(0, 300, 520, 20, 175)
        for x, y in ((-240, 230), (0, 236), (240, 230)):
            m.put(x, y, 0, 13, 13, 236, "beam")
        m.lean(540, 90, 226, 300, 286, "bark", rows=3, cols=5, snow=0.55)
        pine(m, 250, -330, 260, 92)
        m.solid(250, -330, 90, 90, 220)
        lampstone(m, -230, -300)
        m.solid(-230, -300, 70, 70, 130)
    return m


def lampstone(m, x, y, z=0, s=1.0):
    """A stone snow-viewing lantern."""
    with m.at(x, y, z):
        for i in sides:
            for j in sides:
                m.beam((i * 28 * s, j * 28 * s, 0), (i * 13 * s, j * 13 * s, 48 * s), 12 * s, "stone")
        m.drum(0, 0, 44 * s, 26 * s, 12 * s, "cap", 6, 30 * s)
        m.drum(0, 0, 56 * s, 17 * s, 32 * s, "light", 6)
        for i in range(6):
            a = tau * i / 6
            m.put(18 * s * cos(a), 18 * s * sin(a), 56 * s, 7 * s, 7 * s, 32 * s, "stone", rz=a)
        m.drum(0, 0, 88 * s, 46 * s, 20 * s, "stone", 6, 16 * s)
        m.drum(0, 0, 97 * s, 40 * s, 18 * s, "snow", 6, 14 * s)
        m.drum(0, 0, 114 * s, 8 * s, 14 * s, "stone", 6, 3 * s)
        m.light(0, -26, 74 * s, "ffc489")


def riverboat(m, x, y, turn=0, length=420, w=110, z=0, color="cedar"):
    """A flat ink-diver's boat with a square stern and a lifted bow."""
    with m.at(x, y, z, turn):
        m.put(0, 20, 6, w - 14, length * 0.76, 8, color)
        for s in sides:
            m.box(s * (w / 2 - 4), 20, 26, 9, length * 0.78, 40, color)
            m.box(s * (w / 2 - 4), 20, 47, 13, length * 0.78, 6, RED)
            m.beam((s * (w / 2 - 4), -length * 0.36, 26), (s * 14, -length / 2 - 10, 50), 38, color, 9)
        m.box(0, length * 0.41, 26, w, 9, 42, color)
        m.panel([(-w / 2 + 6, -length * 0.36, 14), (0, -length / 2 - 8, 42), (0, -length / 2 - 6, 42), (w / 2 - 6, -length * 0.36, 14)], 6, color)
        for t in (-0.2, 0.08, 0.32):
            m.box(0, t * length, 38, w - 12, 24, 6, "board")


def divebell(m, x, y, z=0, s=1.0):
    """A bronze diving bell with glass ports."""
    with m.at(x, y, z):
        m.drum(0, 0, 0, 74 * s, 16 * s, "brass", 12)
        m.drum(0, 0, 16 * s, 68 * s, 80 * s, "brass", 12, 58 * s)
        m.drum(0, 0, 96 * s, 58 * s, 30 * s, "brass", 12, 26 * s)
        m.drum(0, 0, 60 * s, 67 * s, 8 * s, "beam", 12)
        m.drum(0, 0, 124 * s, 9 * s, 22 * s, "iron", 8)
        for a in (-2.4, -1.57, -0.74):
            with m.at(63 * s * cos(a), 63 * s * sin(a), 38 * s, a * 180 / pi + 90):
                m.prism([(17 * s * cos(tau * i / 8), 17 * s * sin(tau * i / 8)) for i in range(8)], -6, 6, "iron")
                m.prism([(12 * s * cos(tau * i / 8), 12 * s * sin(tau * i / 8)) for i in range(8)], -9, 0, "light")


def hall():
    """Ink Divers: a black-lacquered hall, the white drop on its gable, bell and boat waiting by the ink pool."""
    m = Asset("Hall")
    w, d = 1040, 1240
    m.put(0, 60, 0, 2180, 1320, 26, "stone")
    with m.at(0, 80, 26):
        m.put(0, 0, 0, w, d, 440, "lacquer")
        with m.face(w, d, 0):
            for x in spaced(w - 24, 7):
                m.put(x, -8, 0, 24, 24, 440, "red")
            for z in (214, 432):
                m.box(0, -10, z, w + 20, 24, 22, "beam")
            for x in (-420, -260, 260, 420):
                shoji(m, x, 116, 120, 140, abs(x) > 300)
            for x in (-420, -260, -100, 100, 260, 420):
                shoji(m, x, 322, 120, 130, x not in (-260, 420))
            slide(m, 0, 240, 196, None, main=False, step=False)
        gassho(m, w, d, 440, 790, 3, snow=0.36, wall="lacquer", side=70, dark={(0, 0), (0, 5), (1, 1)})
        # The white drop, as large as a cart, hung over the gable.
        with m.at(0, -d / 2 - 52, 760):
            n = 20
            for q, y, c in ((178, 0, RED), (162, -8, WHITE)):
                m.prism([(q * cos(tau * i / n), q * sin(tau * i / n)) for i in range(n)], y - 10, y, c)
            drop = [(80 * cos(a), -34 + 80 * sin(a)) for a in [pi * 0.82 + pi * 1.36 * i / 12 for i in range(13)]]
            m.prism(drop + [(0, 122)], -26, -16, INKBLACK)
            m.box(-34, -29, -44, 14, 5, 50, WHITE, ry=0.25)
        m.solid(0, 0, w + 20, d, 1000)
        # Entrance porch with the diver's bell-shaped gable.
        with m.at(0, -d / 2 - 130):
            for s in sides:
                m.put(s * 210, -90, 0, 28, 28, 256, "red")
                m.put(s * 210, -90, 0, 44, 44, 20, "cap")
                chochin(m, s * 150, -104, 188, 1.7, rope=36)
                m.solid(s * 210, -90, 40, 40, 256)
            m.box(0, -92, 262, 500, 28, 28, "beam")
            shingles(m, 440, 240, 276, 150, snow=0.4, wall="lacquer", over=44, side=36, rows=5, cols=3)
            with m.at(0, -124):
                m.emblem(0, -2, 330, DROP, 9.5, INK)
            noren(m, 0, 248, 262, 64, INKBLACK, DROP, y=-108)
    for s in sides:
        with m.at(s * 790, 170, 26):
            ww, dd = 540, 900
            m.put(0, 0, 0, ww, dd, 300, "lacquer")
            with m.face(ww, dd, 0):
                for x in spaced(ww - 24, 4):
                    m.put(x, -8, 0, 22, 22, 300, "red")
                m.box(0, -10, 292, ww + 10, 22, 20, "beam")
                m.box(0, -10, 34, ww + 10, 18, 14, "beam")
                for x in (-170, 170):
                    shoji(m, x, 130, 130, 150, x * s > 0)
                m.banner(0, 268, 110, 200, INKBLACK, RED, DROP, INK, y=-22)
            gassho(m, ww, dd, 300, 400, 2, snow=0.44, wall="lacquer", side=54, dark={(0, 0)} if s > 0 else {(1, 0)})
            m.solid(0, 0, ww + 10, dd, 560)
    # Ink pool and boat to the west, bell on its frame to the east.
    m.put(-700, -470, 26, 560, 330, 16, "cap")
    m.put(-700, -470, 38, 510, 280, 7, INKBLACK)
    for i in range(4):
        m.box(-820 + i * 80, -430 - (i % 2) * 70, 46, 50, 5, 2, "8d8bb0")
    riverboat(m, -690, -470, 78, 400, 116, 34)
    m.solid(-700, -470, 560, 330, 90)
    with m.at(700, -470, 26):
        m.put(0, 0, 0, 400, 300, 18, "cap")
        for t in sides:
            for y in (-80, 80):
                m.beam((t * 180, y, 16), (t * 134, 0, 316), 18, "red")
        m.box(0, 0, 316, 360, 24, 24, "red")
        m.put(0, 0, 326, 380, 40, 14, "snow")
        m.put(0, 0, 166, 5, 5, 144, "rope")
        divebell(m, 0, 0, 30, 1.02)
        m.solid(0, 0, 380, 200, 320)
    for s in sides:
        lampstone(m, s * 330, -520, 26, 1.3)
        m.solid(s * 330, -520, 80, 80, 170)
    m.stairs(0, -660, 420, 1, 13, 60, "cap")
    m.enter(0, -690)
    return m


def archive(m, x, y, s=430, h=300, raised=130, lit=True):
    """A log-walled paper store on stilts, clear of damp, mice and flood."""
    with m.at(x, y):
        for i in (-1, 0, 1):
            for j in (-1, 1):
                m.put(i * s * 0.4, j * s * 0.4, 0, 34, 34, raised, "cedar")
                m.put(i * s * 0.4, j * s * 0.4, 0, 50, 50, 12, "stone")
        m.put(0, 0, raised - 10, s + 60, s + 60, 18, "board")
        m.put(0, 0, raised + 8, s - 40, s - 40, h, "cedar")
        n = 9
        for i in range(n):
            z = raised + 8 + (i + 0.5) * h / n
            for t in sides:
                m.box(0, t * (s / 2 - 22), z, s + 26, 21, h / n - 3, "wood")
                m.box(t * (s / 2 - 22), 0, z + h / n / 2 if i < n - 1 else z, 21, s + 26, h / n - 3, "wood")
        with m.face(s, s, 0, raised + 8):
            m.box(0, -4, 104, 120, 14, 190, "lacquer")
            for t in sides:
                m.box(t * 29, -13, 104, 52, 5, 178, "red")
                m.box(t * 12, -17, 104, 9, 5, 30, "brass")
            m.box(0, -18, 104, 46, 4, 40, "paper")
            m.emblem(0, -21, 104, SEAL, 3.6, INK)
            if lit:
                chochin(m, 100, -26, 176, 1.1, rope=40)
        m.hip(s, s, raised + 8 + h, 270, "bark", over=62, ridge=0, rows=6, cols=6, snow=0.44, cap="beam", upturn=8)
        m.drum(0, 0, raised + h + 300, 14, 26, "brass", 8, 20)
        m.drum(0, 0, raised + h + 326, 20, 22, "brass", 8, 2)
        m.solid(0, 0, s + 50, s + 50, raised + h + 120)


def corridor(m, x, y, length, turn=0, z=130, w=150):
    """A covered bridge between buildings, along local X."""
    with m.at(x, y, 0, turn):
        m.put(0, 0, z - 8, length, w, 14, "board")
        n = max(2, round(length / 130) + 1)
        for u in spaced(length - 20, n):
            for s in sides:
                m.put(u, s * (w / 2 - 8), 0, 15, 15, z + 176, "red")
        for s in sides:
            for q in (22, 48):
                m.box(0, s * (w / 2 - 8), z + q, length, 7, 7, "red")
        m.gable(length, w, z + 176, 62, "bark", over=30, side=0, rows=3, cols=max(2, round(length / 100)), edge=None, cap="beam", snow=0.55,
                capsize=16)
        m.solid(0, 0, length, w, z + 180)


def court():
    """The Paper Court: a tiered cedar hall among raised archives, joined by covered bridges over the melt."""
    m = Asset("Court")
    m.put(0, 0, 0, 3700, 2600, 34, "stone")
    m.put(0, 0, 34, 3650, 2550, 8, "gravel")
    with m.at(0, 340, 42):
        w, d = 1640, 1040
        m.put(0, 0, 0, w + 260, d + 260, 40, "cap")
        m.put(0, 0, 40, w, d, 330, "cedar")
        with m.face(w, d, 0, 40):
            for x in spaced(w - 24, 10):
                m.put(x, -10, 0, 26, 26, 330, "red")
            for z in (12, 240, 322):
                m.box(0, -12, z, w + 20, 24, 18, "beam")
            for i, x in enumerate(spaced(w - 24, 10)[:-1]):
                u = x + (w - 24) / 18
                if i != 4:
                    shoji(m, u, 130, 130, 170, i % 3 != 1)
            slide(m, 0, 170, 220, None, main=False, step=False)
        m.skirt(w + 330, d + 330, 336, 1160, 620, 580, "bark", rows=7, cols=17, snow=0.36, capsize=20)
        m.put(0, 0, 420, 1140, 600, 350, "cedar")
        with m.face(1140, 600, 0, 570):
            for x in spaced(1116, 8):
                m.put(x, -8, 0, 22, 22, 200, "red")
            m.box(0, -10, 190, 1160, 22, 20, "beam")
            for i, x in enumerate(spaced(1116, 8)[:-1]):
                shoji(m, x + 1116 / 14, 108, 116, 104, i not in (1, 6))
            m.box(0, -46, 44, 1180, 9, 9, "red")
            for u in spaced(1160, 16):
                m.put(u, -46, 10, 7, 7, 34, "red")
        m.put(0, 0, 564, 1220, 700, 14, "board")
        gassho(m, 1140, 600, 770, 800, 3, snow=0.34, wall="cedar", side=90, over=70, dark={(0, 1), (1, 3)})
        with m.at(0, -392, 1080):
            m.box(0, 0, 0, 250, 12, 250, "beam")
            m.box(0, -8, 0, 222, 8, 222, WHITE)
            m.emblem(0, -15, 0, SEAL, 21, INK)
        m.solid(0, 0, w + 60, d + 60, 900)
        # Entrance: a gabled porch with the straw rope of office.
        with m.at(0, -d / 2 - 170):
            for s in sides:
                m.put(s * 250, -110, 0, 34, 34, 300, "red")
                m.put(s * 250, -110, 0, 54, 54, 24, "stone")
                m.solid(s * 250, -110, 54, 54, 300)
                chochin(m, s * 180, -130, 220, 2.0, rope=44)
            m.box(0, -112, 306, 590, 34, 34, "beam")
            shingles(m, 520, 340, 322, 190, snow=0.4, wall="cedar", over=50, side=44, rows=6, cols=4)
            for i in range(14):
                u = (i + 0.5) / 14 * 2 - 1
                m.box(u * 220, -150, 292 - 34 * (1 - u * u), 36, 30 * (1.25 - u * u), 30 * (1.25 - u * u), "rope", ry=-0.25 * u)
            for i in range(4):
                m.box(-120 + i * 80, -152, 232, 14, 4, 34, "paper")
                m.box(-112 + i * 80, -152, 204, 14, 4, 28, "paper")
            m.box(0, -170, 380, 190, 8, 60, INKBLACK)
            m.emblem(0, -176, 380, SEAL, 5.4, INK)
    # Archives and their bridges.
    for s in sides:
        for y in (840, -60):
            with m.at(z=42):
                archive(m, s * 1500, y, 420, 300, lit=y < 0)
        with m.at(z=42):
            corridor(m, s * 1080, 840, 330)
            corridor(m, s * 1500, 390, 400, 90)
        # Melt channels run down the forecourt to the steps.
        with m.at(z=42):
            channel(m, s * 700, -860, 780, 90, 70)
            for y in (-700, -1040):
                m.put(s * 700, y, 20, 130, 90, 12, "red")
                for t in sides:
                    m.box(s * 700, y + t * 42, 58, 140, 7, 7, "red")
                    for q in sides:
                        m.put(s * 700 + q * 62, y + t * 42, 30, 9, 9, 40, "red")
            m.solid(s * 700, -860, 110, 780, 30)
            pine(m, s * 1080, -620, 330, 130)
            m.solid(s * 1080, -620, 110, 110, 260)
            for y in (-560, -860, -1160):
                lampstone(m, s * 380, y, 0, 1.35)
                m.solid(s * 380, y, 80, 80, 170)
            # Raked gravel round a stone.
            for i in range(5):
                m.put(s * 1390, -1090 + i * 58, 0, 700, 12, 4, "cap")
            for q, r in ((1230, 60), (1330, 44), (1560, 74)):
                m.put(s * q, -950, 0, r * 1.5, r * 1.2, r, "stone", rz=0.4)
                m.put(s * q, -950, r * 0.95, r * 1.2, r, 13, "snow", rz=0.4)
                m.solid(s * q, -950, r * 1.6, r * 1.4, r)
            drift(m, s * 1620, -500, 260, 160, 34, 6)
    m.stairs(0, -1400, 900, 3, 14, 34, "cap")
    m.enter(0, -1440)
    return m


def landmark():
    """The Listening Cedar: a tree older than the courts, roped, papered and tented against the snow."""
    m = Asset("Landmark")
    m.drum(0, 0, 0, 640, 26, "stone", 24, 624)
    m.drum(0, 0, 26, 600, 8, "gravel", 24)
    m.ring(0, 0, 30, 590, 34, 34, "stone", 26, gap=4)
    for i in range(12):
        a = tau * i / 12 + 0.2
        m.beam((60 * cos(a), 60 * sin(a), 90), (230 * cos(a), 230 * sin(a), 34), 46, "cedar", 56)
    m.drum(0, 0, 30, 160, 130, "cedar", 12, 116)
    m.drum(0, 0, 160, 116, 420, "cedar", 12, 78)
    m.drum(0, 0, 580, 78, 620, "cedar", 10, 18)
    for i in range(12):
        a = tau * i / 12
        m.beam((122 * cos(a), 122 * sin(a), 150), (84 * cos(a), 84 * sin(a), 560), 16, "wood", 13)
    # The rope of office and its folded papers.
    for i in range(20):
        a = tau * i / 20
        m.box(128 * cos(a), 128 * sin(a), 300 - 8 * (i % 2), 40, 40, 44, "rope", rz=a, rx=0.5)
    for i in range(10):
        a = tau * i / 10 - pi / 2
        with m.at(150 * cos(a), 150 * sin(a), 0, a * 180 / pi + 90):
            m.box(0, 0, 254, 24, 4, 46, "paper")
            m.box(12, -2, 214, 24, 4, 42, "paper")
            m.box(0, -4, 176, 24, 4, 40, "paper")
    # Layered boughs, each carrying its own snow.
    for j, (z, r, n) in enumerate(((560, 420, 11), (700, 370, 10), (840, 310, 9), (970, 245, 8), (1090, 180, 7), (1200, 112, 6))):
        for i in range(n):
            a = tau * (i + 0.5 * (j % 2)) / n
            q = r * m.rng.uniform(0.86, 1.08)
            width = q * 0.62
            tip, root = z - q * 0.3, z + 50
            c, s = cos(a), sin(a)
            corner = lambda t, u, k: (t * c - u * s, t * s + u * c, k)
            m.panel([corner(30, -width * 0.24, root), corner(q * 0.72, -width * 0.6, tip + q * 0.09), corner(q, 0, tip), corner(q * 0.72, width * 0.6, tip + q * 0.09)],
                    26, "leaf")
            m.panel([corner(30, -width * 0.24, root), corner(q * 0.72, width * 0.6, tip + q * 0.09), corner(30, width * 0.24, root)], 26, "leaf")
            m.panel([corner(40, -width * 0.16, root + 10), corner(q * 0.6, -width * 0.36, tip + q * 0.17), corner(q * 0.84, 0, tip + q * 0.09),
                     corner(q * 0.6, width * 0.36, tip + q * 0.17)], 9, "snow")
    m.drum(0, 0, 1210, 90, 150, "leaf", 7, 3)
    m.drum(0, 0, 1270, 50, 96, "snow", 7, 3)
    # Snow ropes from the crown to the kerb.
    for i in range(16):
        a = tau * i / 16
        m.beam((10 * cos(a), 10 * sin(a), 1330), (585 * cos(a), 585 * sin(a), 60), 5, "rope")
        m.put(585 * cos(a), 585 * sin(a), 30, 14, 14, 44, "wood")
    # A small vermilion gate, a money box and lanterns before the trunk.
    with m.at(0, -540):
        for s in sides:
            m.drum(s * 150, 0, 26, 17, 280, "red", 8, 14)
            m.drum(s * 150, 0, 26, 24, 34, "lacquer", 8)
        m.box(0, 0, 268, 330, 18, 22, "red")
        m.box(0, 0, 316, 420, 28, 24, "red")
        m.box(0, 0, 334, 440, 38, 13, "lacquer")
        m.put(0, 0, 340, 400, 32, 14, "snow")
        m.box(0, -12, 292, 54, 8, 46, WHITE)
        m.emblem(0, -18, 292, SEAL, 4, INK)
        for s in sides:
            m.solid(s * 150, 0, 40, 40, 300)
    m.put(0, -250, 30, 150, 70, 60, "wood")
    for i in range(6):
        m.box(-55 + i * 22, -250, 92, 9, 66, 6, "beam")
    for s in sides:
        lampstone(m, s * 330, -400, 30, 1.4)
        m.solid(s * 330, -400, 90, 90, 170, 30)
        lampstone(m, s * 480, -110, 30, 1.2)
    m.solid(0, 0, 320, 320, 900)
    m.solid(0, -250, 150, 70, 90)
    m.enter(0, -660)
    return m


def tower():
    """The snow watch: a drum and a fire bell on tall braced legs."""
    m = Asset("Tower")
    m.put(0, 0, 0, 480, 480, 70, "stone")
    with m.face(480, 480, 0):
        m.stones(480, 0, 70, "stone", 24, 0.7)
    m.put(0, 0, 70, 380, 380, 210, "cedar")
    with m.face(380, 380, 0, 70):
        m.timber(380, 0, 210, gap=64, posts=2, size=12)
        with m.at(0, 0, 0):
            slide(m, 0, 116, 168, INDIGO, step=False, main=False, lamp=1)
    m.put(0, -275, 0, 170, 90, 70, "stone")
    for i in range(2):
        m.put(0, -335 - i * 34, 0, 150, 36, 46 - i * 23, "cap")
    m.enter(0, -430)
    m.skirt(500, 500, 268, 270, 270, 350, "bark", rows=3, cols=5, snow=0.5)
    for i in sides:
        for j in sides:
            m.beam((i * 130, j * 130, 280), (i * 104, j * 104, 800), 26, "cedar")
    for z0, z1, q0, q1 in ((350, 560, 127, 116), (560, 780, 116, 105)):
        for k in range(4):
            with m.at(turn=90 * k):
                m.beam((-q0, -q0, z0), (q1, -q1, z1), 12, "red")
                m.beam((q0, -q0, z0), (-q1, -q1, z1), 12, "red")
                m.box(0, -q1, z1, 2 * q1 + 20, 16, 16, "beam")
    m.put(0, 0, 800, 380, 380, 16, "board")
    for k in range(4):
        with m.face(370, 370, k, 816):
            m.box(0, 0, 60, 370, 9, 9, "red")
            m.box(0, 0, 30, 370, 7, 7, "red")
            for u in spaced(360, 5):
                m.put(u, 0, 0, 9, 9, 62, "red")
    for i in sides:
        for j in sides:
            m.put(i * 140, j * 140, 816, 18, 18, 210, "cedar")
    # The drum faces the street.
    ring = lambda q: [(q * cos(tau * i / 12), 914 + q * sin(tau * i / 12)) for i in range(12)]
    m.prism(ring(66), -96, 20, "red")
    m.prism(ring(56), -100, -94, "paper")
    m.box(0, -103, 914, 30, 4, 30, INKBLACK, ry=pi / 4)
    m.put(0, -40, 816, 90, 60, 34, "beam")
    m.solid(0, 0, 480, 480, 900)
    m.solid(0, -275, 170, 90, 70)
    gassho(m, 330, 330, 1010, 260, 1, snow=0.44, wall="cedar", over=46, side=50)
    chochin(m, 150, -190, 960, 1.3, rope=40)
    return m


def wall():
    """River stone below, plaster and cedar above, a little snow-laden roof along the top."""
    m = Asset("Wall", (800, 300))
    for i in range(4):
        m.put(0, 0, i * 46, 800, 250 - i * 22, 46, "stone")
        with m.at(0, -125 + i * 11):
            m.stones(800, i * 46, 46, "stone", 46, 0.75, length=1.5)
    m.put(0, 0, 184, 800, 120, 250, "paper")
    for x in spaced(780, 6):
        m.put(x, -62, 184, 20, 16, 250, "beam")
    for z in (194, 300, 420):
        m.box(0, -64, z, 800, 14, 16, "beam")
    m.put(0, -66, 184, 800, 8, 60, "cedar")
    for i in range(5):
        x = -312 + i * 156
        m.box(x, -63, 356, 40, 6, 40, "2b2226")
        for t in (-10, 0, 10):
            m.box(x + t, -67, 356, 4, 5, 40, "beam")
    m.gable(800, 120, 434, 66, "bark", over=66, side=0, rows=3, cols=8, wall="paper", edge=None, cap="beam", snow=0.6, capsize=18)
    m.solid(0, 0, 800, 250, 500)
    return m


def wall_tower():
    m = Asset("WallTower")
    for i in range(5):
        s = 560 - i * 26
        m.put(0, 0, i * 60, s, s, 60, "stone")
        for k in (0, 1, 3):
            with m.face(s, s, k):
                m.stones(s, i * 60, 60, "stone", 30, 0.55 if k == 0 else 0.3, length=1.5)
    m.put(0, 0, 300, 410, 410, 210, "paper")
    with m.face(410, 410, 0, 300):
        m.timber(410, 0, 210, gap=82, posts=2, size=14)
        shoji(m, 0, 104, 150, 90)
        for s in sides:
            m.banner(s * 142, 196, 66, 140, RED, "gold", SEAL, {"r": WHITE}, y=-20)
    m.skirt(560, 560, 500, 330, 330, 610, "bark", rows=3, cols=6, snow=0.46)
    m.put(0, 0, 580, 310, 310, 150, "paper")
    with m.face(310, 310, 0, 600):
        m.timber(310, 0, 130, gap=78, posts=2, size=13)
        shoji(m, 0, 70, 120, 60, False)
    gassho(m, 310, 310, 730, 270, 1, snow=0.4, wall="cedar", over=44, side=50)
    m.solid(0, 0, 560, 560, 800)
    return m


def gate():
    """One great gable over the road, paper-lit, with a straw rope between its posts."""
    m = Asset("Gate", (800, 560))
    for s in sides:
        with m.at(s * 295):
            m.put(0, 0, 0, 190, 440, 120, "stone")
            with m.face(190, 440, 0):
                m.stones(190, 0, 120, "stone", 30, 0.7, length=1.5)
            m.put(0, 0, 120, 170, 420, 270, "paper")
            with m.face(170, 420, 0, 120):
                m.timber(170, 0, 270, gap=80, rails=(0, 0.45, 1), size=16)
                shoji(m, 0, 190, 90, 90)
            chochin(m, -s * 60, -240, 270, 1.6, rope=60)
            m.solid(0, 0, 190, 440, 420)
        m.put(s * 192, -212, 0, 30, 30, 390, "red")
        m.put(s * 192, 212, 0, 30, 30, 390, "red")
    m.box(0, 0, 404, 780, 470, 30, "beam")
    m.box(0, -232, 372, 430, 26, 30, "red")
    gassho(m, 700, 420, 418, 470, 2, snow=0.4, wall="cedar", over=36, side=54)
    with m.at(0, -270, 420):
        m.box(0, 0, 0, 150, 10, 86, "beam")
        m.box(0, -7, 0, 134, 6, 72, INKBLACK)
        m.emblem(0, -13, 0, SEAL, 7, {"r": WHITE})
    for i in range(11):
        u = (i + 0.5) / 11 * 2 - 1
        m.box(u * 180, -256, 350 - 26 * (1 - u * u), 36, 28, 28, "rope", ry=-0.24 * u)
    return m


def well():
    """A melt-water basin with bamboo spouts and long-handled dippers."""
    m = Asset("Well")
    m.put(0, 0, 0, 430, 340, 12, "cap")
    m.put(0, 0, 12, 320, 190, 56, "stone")
    with m.at(0, -95, 12):
        m.stones(320, 0, 56, "stone", 28, 0.6, length=1.5)
    m.put(0, 0, 62, 270, 142, 9, "water")
    for s in sides:
        m.put(0, s * 83, 62, 326, 26, 14, "cap")
        m.put(s * 149, 0, 62, 28, 190, 14, "cap")
    m.put(0, 96, 60, 300, 20, 70, "cedar")
    for x in (-86, 0, 86):
        m.beam((x, 100, 126), (x, 20, 112), 14, "bamboo")
        m.box(x, 18, 92, 7, 6, 40, "steam")
    m.box(0, -83, 80, 300, 9, 7, "bamboo")
    for x in (-90, 10):
        m.beam((x, -100, 84), (x + 60, -40, 88), 5, "bamboo")
        m.drum(x + 66, -34, 80, 9, 14, "board", 8)
    for i in sides:
        for j in sides:
            m.put(i * 186, j * 132, 0, 18, 18, 250, "cedar")
        m.box(i * 186, 0, 240, 18, 300, 16, "beam")
    shingles(m, 372, 270, 250, 120, snow=0.46, wall="cedar", over=36, side=28, rows=4, cols=3)
    chochin(m, 120, -140, 206, rope=26)
    m.solid(0, 0, 330, 220, 130)
    for i in sides:
        for j in sides:
            m.solid(i * 186, j * 132, 24, 24, 250)
    return m


def snowroof(m):
    """A straw mat roof with snow left on it."""
    n = 6
    for i in range(n):
        u, half = -166 + (i + 0.5) * 332 / n, 166 / n
        m.panel([(u - half, -110, 196), (u + half, -110, 196), (u + half, 10, 268), (u - half, 10, 268)], 9, "reed")
        m.panel([(u - half, 10, 268), (u + half, 10, 268), (u + half, 100, 232), (u - half, 100, 232)], 9, "reed")
    m.snowcap((-162, -110, 196), (162, -110, 196), (162, 10, 268), (-162, 10, 268), 0.42, step=38, thick=8)
    m.box(0, 10, 272, 340, 14, 12, "bamboo")


def stall0():
    def goods(m):
        snowed = ("paper", INDIGO, "paper", RED, "paper", "2a2740", "paper")
        for i, c in enumerate(snowed):
            m.box(-114 + i * 26, -22, 92, 16, 64, 16, c)
        for i in range(3):
            m.put(76 + (i % 2) * 34, -50 + i * 16, 82, 28, 34, 22, "lacquer")
        for i in range(4):
            m.box(-110 + i * 48, -64, 86, 36, 26, 5, "paper", rz=0.1 * (-1) ** i)
        noren(m, 0, 188, 250, 18, INDIGO, y=-112)
        crate(m, -96, -126, 50, goods="paper")
    return make_stall("Stall0", goods, roof=snowroof, counter="cedar")


def stall1():
    def goods(m):
        for x in (-86, -10):
            m.put(x, -36, 82, 62, 58, 20, "board")
            for i in range(9):
                m.drum(x + (i % 3 - 1) * 18, -36 + (i // 3 - 1) * 17, 102, 8, 9, "rice", 7, 5)
            puff(m, x, -52, 114, 15, 2)
        for i in range(8):
            m.drum(52 + (i % 4) * 22, -22 - (i // 4) * 34, 82, 7, 14, ("red", "indigo")[i % 2], 8, 11)
        noren(m, 0, 188, 250, 18, RED, y=-112)
        m.drum(-100, -128, 0, 30, 54, "straw", 10)
        m.box(-100, -159, 28, 28, 4, 28, RED)
        basket(m, 90, -126, 0, 26, "d98a3c", "straw")
    return make_stall("Stall1", goods, roof=snowroof, counter="cedar")


def lamp():
    """A standing paper lamp under its own little roof."""
    m = Asset("Lamp")
    m.put(0, 0, 0, 54, 54, 16, "stone")
    m.put(0, 0, 16, 16, 16, 130, "cedar")
    m.put(0, 0, 146, 46, 46, 8, "beam")
    m.put(0, 0, 154, 34, 34, 48, "light")
    for i in sides:
        for j in sides:
            m.put(i * 18, j * 18, 154, 6, 6, 48, "beam")
        m.box(0, i * 18, 178, 36, 4, 4, "beam")
        m.box(i * 18, 0, 178, 4, 36, 4, "beam")
        m.box(0, i * 18, 178, 4, 4, 48, "beam")
    m.hip(48, 48, 202, 24, "bark", over=14, ridge=0, rows=2, cols=2, cap=None, thick=6, lap=2)
    m.drum(0, 0, 222, 40, 22, "snow", 4, 6)
    m.light(0, -30, 178, "ffc489")
    m.solid(0, 0, 54, 54, 230)
    return m


def fence():
    m = Asset("Fence", (400, 44))
    for i in range(20):
        m.put(-190 + i * 20, 4, 0, 13, 13, m.rng.uniform(92, 112), "bamboo")
    for z in (30, 78):
        m.box(0, -6, z, 400, 9, 10, "bamboo")
        for x in (-140, -50, 40, 130):
            m.box(x, -8, z, 9, 12, 17, "beam")
    for s in sides:
        m.put(s * 190, 0, 0, 20, 24, 122, "cedar")
        m.put(s * 190, 0, 122, 24, 28, 9, "snow")
    for i in range(6):
        m.put(-150 + i * 60, 4, 104, m.rng.uniform(30, 54), 20, 14, "snow")
    m.solid(0, 0, 400, 36, 115)
    return m


def prop0():
    """Paper drying on boards beside a tub of pulp."""
    m = Asset("Prop0")
    for s in sides:
        m.beam((s * 135, 40, 0), (s * 135, 10, 130), 9, "bamboo")
    m.box(0, 14, 122, 290, 8, 8, "bamboo")
    washi(m, 0, 0, 0, 4, 160)
    m.drum(96, -84, 0, 38, 40, "board", 12, 42)
    m.drum(96, -84, 10, 42, 6, "rope", 12)
    m.drum(96, -84, 37, 37, 5, "paper", 12)
    m.beam((92, -84, 36), (136, -60, 96), 6, "bamboo")
    m.solid(0, 10, 280, 60, 150)
    m.solid(96, -84, 80, 80, 45)
    return m


def prop1():
    """A children's snow house with a lamp inside."""
    m = Asset("Prop1")
    for j in range(4):
        q, z = (128, 118, 92, 54)[j], j * 42
        m.ring(0, 0, z, q, 34, 42, "snow", 14, gap=0, start=-pi / 2 + (0.46 if j < 3 else 0), arc=tau - (0.92 if j < 3 else 0))
    m.drum(0, 0, 160, 74, 22, "snow", 12, 30)
    m.drum(0, 0, 0, 104, 3, "reed", 12)
    m.box(0, -120, 134, 120, 34, 26, "snow")
    m.drum(0, 20, 3, 26, 30, "beam", 8)
    chochin(m, 0, 10, 60, 1.2)
    m.put(-34, -20, 2, 36, 36, 8, RED)
    m.put(34, -20, 2, 36, 36, 8, INDIGO)
    m.beam((150, -90, 4), (140, -60, 140), 6, "bamboo")
    m.box(151, -94, 26, 34, 6, 48, "board", rx=-0.15)
    m.solid(0, 20, 250, 220, 180)
    return m


def prop2():
    """Lacquer tubs and nested boxes waiting for the next coat."""
    m = Asset("Prop2")
    m.put(0, 10, 0, 240, 110, 12, "board")
    for x, c in ((-74, RED), (14, INKBLACK)):
        m.drum(x, 10, 12, 34, 46, "cedar", 12, 38)
        m.drum(x, 10, 26, 39, 6, "rope", 12)
        m.drum(x, 10, 55, 34, 5, c, 12)
    m.beam((-80, 6, 54), (-46, 30, 108), 6, "bamboo")
    for i in range(3):
        m.put(86, 10, 12 + i * 30, 62 - i * 6, 58 - i * 6, 28, ("lacquer", "red", "lacquer")[i])
        m.put(86, 10, 37 + i * 30, 66 - i * 6, 62 - i * 6, 5, "gold")
    for i in range(4):
        m.drum(-90 + i * 40, -70, 0, 10, 16, ("red", "lacquer")[i % 2], 10, 20)
        m.drum(-90 + i * 40, -70, 15, 17, 2.5, ("lacquer", "red")[i % 2], 10)
    m.solid(0, 10, 240, 110, 100)
    return m


def prop3():
    """Two shrubs in straw coats, roped for winter."""
    m = Asset("Prop3")
    for x, y, s in ((-70, 10, 1.0), (66, -14, 0.8)):
        m.drum(x, y, 0, 62 * s, 120 * s, "straw", 9, 22 * s)
        m.drum(x, y, 118 * s, 24 * s, 34 * s, "reed", 9, 40 * s)
        for t, q in ((30, 56), (66, 44), (100, 32)):
            m.drum(x, y, t * s, (q + 1) * s, 8 * s, "rope", 9)
        m.drum(x, y, 146 * s, 38 * s, 12 * s, "snow", 8, 14 * s)
        for i in range(5):
            a = tau * i / 5
            m.box(x + 44 * s * cos(a), y + 44 * s * sin(a), 8, 26 * s, 26 * s, 16 * s, "leaf", rz=a)
        m.solid(x, y, 100 * s, 100 * s, 150 * s)
    return m


def prop4():
    """A length of melt channel with a plank across and a shovel left standing."""
    m = Asset("Prop4")
    channel(m, 0, 0, 380, 0, 60, bridge=70)
    for i in range(3):
        m.box(-120 + i * 26, 0, 13, 18, 8, 4, ("d8674f", "f3ead8", "d8674f")[i], rz=0.4 * i)
    m.beam((-60, 62, 6), (-74, 74, 130), 6, "bamboo")
    m.box(-60, 60, 30, 34, 6, 50, "board")
    drift(m, 90, 76, 150, 60, 34)
    m.solid(0, 0, 380, 110, 30)
    return m


def prop5():
    """Sealed archive chests with an ink diver's helmet drying on top."""
    m = Asset("Prop5")
    for x, y, z, w, c in ((-56, 20, 0, 104, "lacquer"), (56, 20, 0, 104, "cedar"), (0, 24, 66, 104, "lacquer")):
        with m.at(x, y, z):
            m.put(0, 0, 0, w, 70, 62, c)
            for t in sides:
                m.put(t * w * 0.42, 0, 0, 10, 74, 64, "brass")
            m.box(0, -37, 34, 34, 4, 34, "paper")
            m.emblem(0, -40, 34, SEAL, 3, INK)
            m.beam((-w / 2, -38, 32), (-18, -38, 32), 5, RED, 3)
            m.beam((18, -38, 32), (w / 2, -38, 32), 5, RED, 3)
    with m.at(0, 20, 128):
        m.drum(0, 0, 0, 32, 10, "brass", 10)
        m.drum(0, 0, 10, 26, 24, "brass", 10, 27)
        m.drum(0, 0, 34, 27, 16, "brass", 10, 12)
        m.prism([(13 * cos(tau * i / 8), 24 + 13 * sin(tau * i / 8)) for i in range(8)], -33, -20, "iron")
        m.prism([(9 * cos(tau * i / 8), 24 + 9 * sin(tau * i / 8)) for i in range(8)], -36, -30, "glass")
    for i in range(3):
        m.drum(100 - i * 4, -58, i * 9, 26, 9, "rope", 10, 24)
    m.drum(-70, -52, 0, 16, 34, INKBLACK, 8, 18)
    m.drum(-70, -52, 34, 9, 10, "paper", 8)
    m.solid(0, 20, 220, 80, 130)
    m.solid(98, -58, 52, 52, 30)
    return m


def dock():
    m = Asset("Dock", (400, 800))
    for i in range(20):
        m.box(0, -380 + i * 40, 114, 400, 37, 12, "board")
    for x in (-160, 0, 160):
        m.box(x, 0, 96, 24, 800, 24, "beam")
    for y in (-370, -130, 130, 370):
        for x in (-176, 176):
            m.drum(x, y, -430, 20, 600, "cedar", 8)
            m.drum(x, y, 168, 24, 10, "snow", 8, 14)
            m.drum(x, y, 140, 22, 12, "rope", 8)
        m.box(0, y, 60, 360, 18, 22, "beam")
    for a, b in ((-370, -130), (130, 370)):
        for x in (-176, 176):
            m.beam((x, a, -120), (x, b, 50), 14, "beam")
    for i in range(5):
        m.put(m.rng.uniform(-150, 150), -330 + i * 160, 120, m.rng.uniform(50, 110), 34, 5, "snow")
    lampstone(m, 120, -330, 120, 0.8)
    m.put(-120, 280, 120, 90, 60, 50, "lacquer")
    m.box(-120, 249, 146, 30, 4, 30, "paper")
    m.emblem(-120, 246, 146, SEAL, 2.7, INK)
    m.solid(0, 0, 400, 800, 40, 80)
    m.solid(120, -330, 60, 60, 100, 120)
    m.solid(-120, 280, 90, 60, 50, 120)
    return m


def bridge():
    """Vermilion rails over a cedar trestle."""
    m = Asset("Bridge", (1000, 500))
    for i in range(25):
        m.box(-480 + i * 40, 0, -6, 38, 440, 12, "board")
    for y in (-190, 0, 190):
        m.box(0, y, -34, 1000, 34, 44, "beam")
    for x in (-400, -135, 135, 400):
        for y in (-190, 190):
            m.beam((x, y * 1.16, -470), (x, y, -56), 34, "cedar")
        m.box(x, 0, -90, 34, 470, 34, "cedar")
        m.beam((x, -200, -400), (x, 200, -130), 18, "beam")
    for s in sides:
        y = s * 224
        m.box(0, y, 78, 1000, 18, 18, "red")
        m.box(0, y, 42, 1000, 12, 12, "red")
        m.box(0, y, -6, 1000, 30, 30, "red")
        for x in spaced(960, 7):
            m.put(x, y, -30, 28, 28, 126, "red")
            m.drum(x, y, 96, 16, 10, "brass", 8)
            m.drum(x, y, 106, 13, 26, "brass", 8, 2)
        for i in range(6):
            m.put(-400 + i * 160 + m.rng.uniform(-20, 20), y, 87, m.rng.uniform(50, 100), 20, 8, "snow")
        m.solid(0, y, 1000, 34, 100)
    for s in sides:
        chochin(m, s * 480, -246, 60, 1.1)
    m.solid(0, 0, 1000, 500, 40, -40)
    return m


# Rooms ----------------------------------------------------------------------------------------------------------------


def irori(m, x, y, s=150):
    """The sunken hearth every room is built round."""
    m.put(x, y, 0, s + 34, s + 34, 7, "beam")
    m.put(x, y, 7, s, s, 2, "cap")
    with m.at(x, y):
        fire(m, 0, 0, 8, 0.8)
        for i in range(3):
            a = tau * i / 3 + 0.5
            m.beam((46 * cos(a), 46 * sin(a), 8), (0, 0, 96), 5, "iron")
        m.drum(0, 0, 50, 19, 20, "iron", 8, 14)
        m.drum(0, 0, 70, 7, 6, "iron", 8)
    m.light(x, y, 70, "ff9a4a")
    m.solid(x, y, s + 20, s + 20, 40)


def zabuton(m, x, y, color="indigo", turn=0):
    m.put(x, y, 0, 54, 54, 9, color, rz=turn)


def lowtable(m, x, y, w=170, d=80, color="lacquer", seats=("indigo", "red"), turn=0):
    """A knee-high table with cushions on both long sides."""
    with m.at(x, y, 0, turn):
        m.box(0, 0, 38, w, d, 9, color)
        for s in sides:
            for t in sides:
                m.put(s * (w / 2 - 10), t * (d / 2 - 10), 0, 10, 10, 34, "beam")
            for i, u in enumerate(spaced(w - 74, max(2, round(w / 100)))):
                zabuton(m, u, s * (d / 2 + 34), seats[i % len(seats)])
        m.drum(0, 0, 42, 11, 14, "iron", 8, 8)
        for i, u in enumerate(spaced(w - 50, max(2, round(w / 60)))):
            m.drum(u, d * 0.22 * (-1) ** i, 42, 8, 8, ("red", "linen")[i % 2], 8, 12)
        m.solid(0, 0, w, d, 45)


def futon(m, x, y, turn=0, cover="indigo"):
    """The pillow is at local +Y."""
    with m.at(x, y, 0, turn):
        m.put(0, 0, 0, 104, 206, 12, "linen")
        m.put(0, -24, 10, 110, 150, 12, cover)
        m.put(0, 44, 10, 110, 22, 14, "linen")
        m.put(0, 80, 12, 62, 28, 12, "straw")
        m.solid(0, 0, 104, 206, 25)


def screen(m, x, y, turn=0, n=4, h=150, mark=None, color="paper"):
    """A folding screen."""
    with m.at(x, y, 0, turn):
        for i in range(n):
            u = (i - (n - 1) / 2) * 62
            with m.at(u, 0, 0, 16 * (-1) ** i):
                m.put(0, 0, 0, 62, 6, h, "beam")
                m.put(0, -3, 8, 54, 4, h - 16, color)
                m.box(0, -6, h * 0.35 + 12 * (i % 2), 40, 2, 12, INDIGO)
                m.box(8 * (-1) ** i, -6, h * 0.5, 26, 2, 9, "8fa6b8")
        if mark:
            m.emblem(0, -20, h * 0.62, mark, 7, INK)
        m.solid(0, 0, n * 62, 26, h)


def paperwall(m, w, skip=(), lit=True, gap=150, z=112, h=150):
    """Shoji along the back wall."""
    n = max(2, round((w - 60) / gap))
    for i, x in enumerate(spaced((w - 60) * (n - 1) / n, n)):
        if not any(a < x < b for a, b in skip):
            shoji(m, x, z, (w - 60) / n - 26, h, lit and i % 3 != 1)


def floorlamp(m, x, y, h=90):
    m.put(x, y, 0, 40, 40, 6, "lacquer")
    m.put(x, y, 6, 32, 32, h - 12, "light")
    for i in sides:
        for j in sides:
            m.put(x + i * 17, y + j * 17, 6, 5, 5, h - 6, "lacquer")
    m.put(x, y, h - 6, 40, 40, 5, "lacquer")
    m.light(x, y - 24, h * 0.7, "ffc489")
    m.solid(x, y, 42, 42, h)


def room_house():
    m = make_room("RoomHouse", 780, 620, floor="tatami", tile=95, wall="paper", trim="beam", mat=INDIGO)
    with back(m):
        paperwall(m, 780, ((-400, -230), (140, 400)))
        m.box(-290, -5, 128, 90, 5, 150, "indigo")
        m.box(-290, -8, 128, 70, 4, 124, "paper")
        m.emblem(-290, -12, 130, DROP, 7, {"w": INKBLACK})
    m.put(-290, 280, 0, 160, 60, 22, "cedar")
    pot(m, -250, 280, 22, 13, 30, "2f4577", "leaf")
    m.solid(-290, 280, 160, 60, 60)
    irori(m, -20, 30, 140)
    for x, y, c in ((-135, 30, "indigo"), (95, 30, "red"), (-20, -84, "indigo")):
        zabuton(m, x, y, c)
    futon(m, 310, 170, 0, "indigo")
    futon(m, 190, 176, 0, "red")
    chest(m, 330, -40, -90, "lacquer", "brass")
    shelf(m, -360, 20, 160, 90, ("cloth", "jars", "scrolls"), h=150, rows=3)
    floorlamp(m, 90, 260)
    screen(m, 270, -190, 0, 3)
    for i in range(3):
        basket(m, -340, -120 - i * 56, 0, 23, ("rice", "leaf", "d98a3c")[i], "straw")
    m.solid(-340, -176, 50, 160, 30)
    m.spot("guest", -130, -120, 45)
    m.spot("keeper", -20, 180, 180)
    m.spot("table", 100, 30, 270)
    m.spot("bed", 250, 40, 0)
    m.spot("chest", 250, -40, 90)
    m.light(0, 0, 190)
    return m


def room_shop():
    m = make_room("RoomShop", 880, 660, floor="board", wall="paper", trim="beam", mat=RED)
    with back(m):
        paperwall(m, 880, ((-420, -140), (140, 420)))
    counter(m, 0, 60, 340, 64, color="cedar", ware=lambda: (
        [m.box(-140 + i * 20, 0, 8, 14, 44, 14, ("paper", INDIGO, "paper", RED)[i % 4]) for i in range(6)],
        [m.drum(20 + i * 34, 0, 0, 9, 13, ("red", "lacquer")[i % 2], 8, 16) for i in range(3)],
        m.put(140, 0, 0, 40, 34, 8, "lacquer"), m.put(140, 0, 8, 28, 22, 5, INKBLACK)))
    shelf(m, -290, 306, 240, 0, ("scrolls", "paper", "scrolls", "jars"))
    shelf(m, 290, 306, 240, 0, ("red", "lacquer", "cloth", "red"))
    washi(m, -375, 10, 90, 3, 150)
    m.solid(-375, 10, 40, 190, 150)
    for i in range(3):
        x = 350 - (i % 2) * 70
        m.put(x, -60 - i * 62, 0, 62, 54, 26 + 22 * (i % 2), "lacquer" if i % 2 else "red")
        m.put(x, -60 - i * 62, 26 + 22 * (i % 2), 66, 58, 6, "gold")
        m.solid(x, -60 - i * 62, 62, 54, 60)
    for i, x in enumerate((-330, -270, -210)):
        m.drum(x, -250, 0, 24, 34, "cedar", 10, 27)
        m.drum(x, -250, 32, 23, 4, (INKBLACK, RED, INDIGO)[i], 10)
        m.solid(x, -250, 50, 50, 40)
    rug(m, 0, -90, 300, 130, INDIGO, "f3ead8", RED)
    for x in (-60, 60):
        chochin(m, x, 290, 188, 1.1, rope=10)
    m.spot("keeper", 0, 170, 180)
    m.spot("guest", 0, -50, 0)
    m.spot("chest", 230, -30, 90)
    m.light(0, 30, 200)
    return m


def room_inn():
    m = make_room("RoomInn", 1420, 940, floor="tatami", tile=95, wall="paper", trim="beam", mat=RED)
    with back(m):
        paperwall(m, 1420, ((300, 700),))
    irori(m, -300, 70, 230)
    for i in range(8):
        a = tau * (i + 0.5) / 8
        zabuton(m, -300 + 190 * cos(a), 70 + 176 * sin(a), ("indigo", "red")[i % 2], a)
    counter(m, 430, 250, 420, 64, color="cedar", ware=lambda: (
        [m.drum(-170 + i * 44, 0, 0, 8, 22, ("linen", "indigo")[i % 2], 8, 5) for i in range(5)],
        m.drum(120, 0, 0, 30, 24, "iron", 10, 34), m.drum(120, 0, 22, 28, 4, "steam", 10)))
    shelf(m, 430, 446, 420, 0, ("jars", "red", "jars", "linen"))
    # The indoor cedar bath.
    with m.at(500, -210):
        m.put(0, 0, 0, 340, 230, 52, "board")
        m.put(0, 0, 46, 306, 196, 8, "water")
        for x, y in ((-90, 30), (10, -30), (100, 34)):
            puff(m, x, y, 62, 20)
        m.solid(0, 0, 340, 230, 60)
        m.drum(-200, 40, 0, 20, 24, "board", 10, 22)
        m.solid(-200, 40, 44, 44, 30)
    screen(m, 480, 10, 0, 6, 150)
    for x in (-560, -420):
        futon(m, x, -300, 0, "indigo" if x < -500 else "red")
    screen(m, -330, -290, 90, 3, 130)
    lowtable(m, -40, -230, 220, 90)
    lowtable(m, 60, 100, 170, 80)
    noticeboard(m, -696, 20, 90, 130)
    for x, y in ((-650, 400), (170, 420), (-640, -140)):
        floorlamp(m, x, y, 100)
    for i in range(3):
        m.drum(660, 60 + i * 74, 0, 33, 64, "straw", 10)
        m.box(626, 60 + i * 74, 32, 4, 30, 30, RED)
    m.solid(660, 134, 70, 220, 66)
    m.spot("keeper", 430, 350, 180)
    m.spot("guest", 400, 130, 0)
    m.spot("board", -620, 20, 270)
    m.spot("table", -300, -170, 0)
    m.spot("bench", 60, 210, 180)
    m.spot("bed", -490, -140, 180)
    m.light(0, 0, 220)
    m.light(430, 220, 190)
    return m


def room_hall():
    m = make_room("RoomHall", 1760, 1120, floor="cedar", wall="lacquer", trim="red", mat=INKBLACK)
    with back(m):
        paperwall(m, 1760, ((-420, 420),), z=112, h=140)
        for x in (-300, 300):
            m.banner(x, 214, 110, 180, INKBLACK, RED, DROP, INK)
        m.box(0, -6, 124, 230, 7, 180, "red")
        m.box(0, -11, 124, 210, 5, 162, WHITE)
        m.emblem(0, -16, 126, DROP, 17, {"w": INKBLACK})
    m.put(0, 450, 0, 760, 200, 18, "lacquer")
    m.put(0, 450, 18, 740, 180, 4, "tatami")
    m.solid(0, 450, 760, 200, 22)
    with m.at(z=22):
        for x, c in ((-170, "indigo"), (0, "red"), (170, "indigo")):
            m.put(x, 470, 0, 66, 60, 12, c)
            m.box(x, 502, 44, 60, 6, 64, "lacquer")
        m.box(0, 400, 26, 210, 46, 8, "lacquer")
        for s in sides:
            m.put(s * 90, 400, 0, 9, 40, 24, "red")
        for i in range(3):
            m.box(-50 + i * 48, 400, 32, 34, 26, 4, "paper")
        m.solid(0, 400, 210, 46, 32)
    # The ink pool in the floor, with a bell hung over it.
    m.put(0, -10, 0, 560, 340, 24, "stone")
    m.put(0, -10, 20, 500, 280, 7, INKBLACK)
    for i in range(6):
        m.box(-190 + i * 74, 40 - (i % 3) * 56, 28, 60, 4, 2, "8d8bb0")
    for s in sides:
        m.put(s * 230, 40, 0, 26, 26, 210, "red")
        m.solid(s * 230, 40, 26, 26, 210)
    m.box(0, 40, 206, 520, 24, 22, "red")
    m.put(0, 40, 162, 5, 5, 40, "rope")
    divebell(m, 0, 40, 44, 0.8)
    m.solid(0, -10, 560, 340, 60)
    # Dive gear along the west wall, drying sheets along the east.
    for i in range(4):
        y = 320 - i * 150
        with m.at(-820, y, 0, 90):
            m.put(0, 0, 0, 90, 70, 12, "beam")
            m.put(0, 0, 12, 12, 12, 90, "beam")
            m.box(0, 0, 80, 64, 26, 74, "indigo")
            m.drum(0, 0, 118, 24, 12, "brass", 10)
            m.drum(0, 0, 130, 20, 20, "brass", 10, 21)
            m.drum(0, 0, 150, 21, 12, "brass", 10, 9)
            m.prism([(10 * cos(tau * k / 8), 142 + 10 * sin(tau * k / 8)) for k in range(8)], -27, -14, "glass")
            m.solid(0, 0, 90, 70, 160)
    washi(m, 830, 190, -90, 5, 150)
    m.solid(830, 190, 50, 320, 150)
    riverboat(m, 640, -180, 0, 460, 120)
    m.solid(640, -190, 130, 470, 60)
    lowtable(m, 560, 260, 230, 90)
    noticeboard(m, -600, 546, 0, 170, papers="paper")
    chest(m, 760, 470, -30, "lacquer", "brass")
    for s in sides:
        for y in (-360, 280):
            m.put(s * 420, y, 0, 30, 30, 210, "red")
            m.solid(s * 420, y, 30, 30, 210)
            chochin(m, s * 420, y - 30, 160, 1.4, rope=30)
    for i in range(3):
        m.drum(-800 + i * 62, -470, 0, 26, 40, "cedar", 10, 29)
        m.drum(-800 + i * 62, -470, 38, 25, 4, INKBLACK, 10)
    m.solid(-738, -470, 190, 60, 44)
    rug(m, 0, -330, 180, 210, INKBLACK, "f3ead8", RED)
    m.spot("master", 0, 300, 180)
    m.spot("envoy", 0, -240, 0)
    m.spot("board", -600, 450, 0)
    m.spot("table", 560, 370, 180)
    m.spot("bench", -350, 120, 90)
    m.spot("chest", 690, 400, 45)
    m.spot("guest", -400, -200, 45)
    m.spot("keeper", 730, 20, 90)
    m.light(0, 40, 230)
    return m


def room_court():
    m = make_room("RoomCourt", 2150, 1450, floor="tatami", tile=108, wall="paper", trim="cedar", mat=RED)
    with back(m):
        paperwall(m, 2150, ((-470, 470),), h=150)
        for x in (-360, 360):
            m.banner(x, 214, 120, 184, RED, "gold", SEAL, {"r": WHITE})
        m.box(0, -6, 124, 220, 7, 186, "lacquer")
        m.box(0, -11, 124, 200, 5, 168, WHITE)
        m.emblem(0, -16, 124, SEAL, 16, INK)
    m.put(0, 570, 0, 1100, 280, 20, "cedar")
    m.put(0, 590, 20, 860, 230, 14, "lacquer")
    m.put(0, 590, 34, 830, 210, 4, "tatami")
    m.solid(0, 570, 1100, 280, 20)
    m.solid(0, 590, 860, 230, 38)
    with m.at(z=38):
        for i, x in enumerate((-300, -150, 0, 150, 300)):
            m.put(x, 620, 0, 70, 62, 12, "red" if i == 2 else "indigo")
            m.box(x, 654, 44 + 12 * (i == 2), 64, 6, 66 + 24 * (i == 2), "lacquer")
            m.box(x, 540, 26, 116, 44, 8, "lacquer")
            for s in sides:
                m.put(x + s * 48, 540, 0, 9, 38, 24, "red")
            m.box(x, 540, 32, 60, 30, 4, "paper")
        m.solid(0, 540, 720, 46, 34)
    # Every judgment is kept: paper stacks in log cages down both sides.
    for s in sides:
        for y in (330, 30, -270):
            with m.at(s * 860, y):
                for k in range(8):
                    z = 16 + k * 22
                    for t in sides:
                        m.box(0, t * 96, z, 230, 13, 19, "wood")
                        m.box(t * 100, 0, z + 11, 13, 214, 19, "wood")
                for i in range(3):
                    for j in range(3):
                        h = m.rng.uniform(90, 178)
                        m.put(-58 + i * 58, -56 + j * 56, 0, 50, 46, h, "paper")
                        m.put(-58 + i * 58, -56 + j * 56, h, 52, 48, 4, m.rng.choice((RED, INDIGO, "lacquer")))
                m.solid(0, 0, 230, 220, 190)
        for y in (-520, -120, 180, 470):
            m.put(s * 640, y, 0, 32, 32, 216, "red")
            m.put(s * 640, y, 0, 46, 46, 14, "stone")
            m.solid(s * 640, y, 46, 46, 216)
            chochin(m, s * 640 - s * 36, y, 160, 1.5, rope=30)
        for y in (-80, -230, -380):
            for i in range(4):
                zabuton(m, s * (230 + i * 88), y, ("indigo", "red")[(i + (y == -230)) % 2])
    # The melt runs through the floor before the bench; a petitioner speaks across it.
    channel(m, 0, 270, 1080, 0, 60, bridge=0)
    m.solid(-300, 270, 490, 100, 20)
    m.solid(300, 270, 490, 100, 20)
    m.put(0, 90, 0, 150, 110, 8, "paper")
    rug(m, 0, -290, 210, 560, RED, "gold", "f3ead8")
    noticeboard(m, -880, 712, 0, 180, papers="paper")
    chest(m, 860, 660, 0, "lacquer", "brass")
    screen(m, 880, -560, 0, 4)
    screen(m, -880, -560, 0, 4)
    m.spot("master", 0, 470, 180, 20)
    m.spot("envoy", 0, 90, 0)
    m.spot("keeper", 400, 380, 180)
    m.spot("board", -880, 610, 0)
    m.spot("bench", -300, -160, 0)
    m.spot("table", 300, 160, 0)
    m.spot("chest", 860, 570, 0)
    m.spot("guest", 230, -520, 0)
    m.light(0, 260, 250, "ffc489")
    return m


MAKERS = dict(House0=house0, House1=house1, House2=house2, House3=house3, House4=house4, Shop0=shop0, Shop1=shop1,
              Shop2=shop2, Inn=inn, Hall=hall, Court=court, Landmark=landmark, Tower=tower, WallTower=wall_tower,
              Gate=gate, Wall=wall, Well=well, Stall0=stall0, Stall1=stall1, Bridge=bridge, Dock=dock, Lamp=lamp,
              Fence=fence, Prop0=prop0, Prop1=prop1, Prop2=prop2, Prop3=prop3, Prop4=prop4, Prop5=prop5,
              RoomHouse=room_house, RoomShop=room_shop, RoomInn=room_inn, RoomHall=room_hall, RoomCourt=room_court)

if __name__ == "__main__":
    build("Enshu", MAKERS, "a7b5b0")
