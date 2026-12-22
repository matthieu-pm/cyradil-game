"""Osric March: baked brick, tilework and March copper, after Bukhara and Khiva."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import *

palette.update({name: shades.split() for name, shades in {
    "stone": "b99a72 c2a57d ad8d66 c9ae88 b3946b",
    "cap": "d8c29a cdb58b e0cda8",
    "adobe": "cfa878 c79f6e d5b083",
    "wash": "e0c497 d8ba8b",
    "brick": "b98a5c c39566 ae7f53 cba172 b58860",
    "copper": "b8683a c27444 a85c33 cc8050 b06a40",
    "patina": "5f9d8c 6fae9a 548c7e 7db8a4 4f8478",
    "aged": "b8683a a85c33 5f9d8c 6fae9a 8a7a56 c27444",
    "tile": "2f8f9b 3ba0a8 27768c 4fb3b5",
    "cobalt": "2b5c9a 34699f 254f86",
    "wood": "7a4d2e 865735 6d4429 91613c",
    "board": "9c6b3f a97749 8f6038",
    "beam": "5a3a26 644230",
    "iron": "3a3438 453d40",
    "cloth": "a83a2c d08a2e 2b5c9a e6d3a8 6b3a62 3b8a86",
    "saffron": "e0982c eaa93c d48a22",
    "spice": "c8432b e0982c 8c5a2b d9c25a a8472a",
    "sand": "d9bb8a cfae7c e2c899",
    "melon": "7fa04a 93b356 d6b84a",
    "leaf": "6f8f45 5d7d3c 85a552 9bb562",
    "clay": "b5653c a65a35 c47a4e",
    "ore": "4f8f7c 7a5a44 63a08c 8a6b50",
    "paving": "cdb28a c4a87f d6bd97 bca076",
}.items()})

INDIGO, OX = "27305c", "8a2f2a"
HORSE = ["......##...", ".....####..", "...##o####.", "..#########", ".#####.####", "####....##.", ".##....###.",
         "......####.", ".....#####.", "....######.", "...########"]
SUN = ["#....#....#", ".#...#...#.", "...#####...", "..##ooo##..", "..#ooooo#..", "###ooooo###", "..#ooooo#..", "..##ooo##..",
       "...#####...", ".#...#...#.", "#....#....#"]
POT = ["..www..", "...w...", ".wwwww.", "wwbbbww", "wwwwwww", ".wwwww.", "..www.."]
KNOT = ["w#w#w#w", "#w#w#w#", "w##o##w", "#wo#ow#", "w##o##w", "#w#w#w#", "w#w#w#w"]
BELL = ["..#..", ".###.", ".###.", ".###.", "#####", "..o.."]
INK = {"#": "e08a45", "o": "ffd27a", "w": "f1e3c2", "b": "2b5c9a"}


def bricks(m, w, d, z, h, density=0.35, faces=(0, 1, 3), color="brick"):
    for k in faces:
        with m.face(w, d, k):
            m.stones(w if k % 2 == 0 else d, z, h, color, 28, density if k == 0 else density * 0.5, length=2.3)


def parapet(m, w, d, z, h=46, color="cap", merlon=None, faces=(0, 1, 2, 3)):
    """A flat roof's edge, with stepped merlons where the owner can afford them."""
    for k in faces:
        with m.face(w, d, k, z):
            span = w if k % 2 == 0 else d
            m.box(0, 9, h / 2, span, 18, h, color)
            m.box(0, 8, h + 4, span + 8, 27, 8, "cap")
            if merlon and k != 2:
                n = max(2, round(span / merlon))
                for i in range(n):
                    x = (i + 0.5) * span / n - span / 2
                    m.put(x, 9, h + 8, span / n * 0.62, 16, 18, color)
                    m.put(x, 9, h + 26, span / n * 0.32, 16, 14, color)


def band(m, span, z, h=16, color="tile", x=0, out=-3):
    """A course of glazed tile: a plain strip with diamonds set in it."""
    m.box(x, out, z, span, 7, h, color)
    n = max(3, round(span / (h * 2.6)))
    for i in range(n):
        m.box(x + (i + 0.5) * span / n - span / 2, out - 3, z, h * 0.52, 5, h * 0.52, "cap" if i % 2 else "cobalt", ry=pi / 4)


def niche(m, x, z, w, h, arch, back="tile", frame="cap", lit=False, lattice=True):
    """A pointed blind arch, tiled or latticed."""
    m.prism(outline(w, h, arch, x, z), -3, 3, "light" if lit else back)
    m.voussoirs(x, z, w, h, arch, frame, 9, -7, 12)
    if lattice:
        for i in spaced(w * 0.66, 3):
            m.box(x + i, -5, z + h * 0.5 + arch * 0.3, 4, 4, h + arch * 0.6, frame)
        for t in (0.3, 0.7):
            m.box(x, -5, z + h * t + arch * 0.2, w, 4, 4, frame)


def portal(m, w, h, depth, arch_w, spring, arch, base="wash", z=0, trim="tile", emblem=None):
    """A pishtaq: a tall screen round a deep pointed arch, outlined in tile. Drawn on the wall plane, jutting south."""
    side = (w - arch_w) / 2
    for s in sides:
        m.put(s * (arch_w / 2 + side / 2), -depth / 2, z, side, depth, h, base)
        with m.at(s * (arch_w / 2 + side / 2), -depth, 0):
            m.box(0, -3, z + h / 2, side * 0.36, 6, h - 60, trim)
            for i in range(max(3, round(h / 80))):
                m.box(0, -7, z + 60 + i * (h - 120) / max(2, round(h / 80) - 1), side * 0.26, 5, side * 0.26, "cap" if i % 2 else "cobalt", ry=pi / 4)
    points = outline(arch_w, spring, arch, 0, z)[2:]
    top = z + h
    for (a, c), (e, f) in zip(points, points[1:]):
        if a - e > 1:
            m.prism([(e, f), (a, c), (a, top), (e, top)], -depth, 0, base)
    m.voussoirs(0, z, arch_w, spring, arch, "cap", 15, -depth - 3, 14)
    m.box(0, -depth - 3, top - 26, w - 20, 7, 24, trim)
    band(m, w - 20, top - 26, 24, trim, out=-depth - 4)
    m.box(0, -depth / 2, top + 8, w + 16, depth + 16, 16, "cap")
    if emblem:
        rows, unit = emblem
        m.box(0, -depth - 5, z + spring + arch + (h - spring - arch) * 0.42, unit * 13, 8, unit * 12, INDIGO)
        m.emblem(0, -depth - 11, z + spring + arch + (h - spring - arch) * 0.42, rows, unit * 0.95, INK)


def cupola(m, x, y, z, r, color="copper", drum=36, n=14, rows=5, shape="round", rise=0.85, lit=True, finial="gold"):
    """A copper dome on a tiled drum. The base ring catches dew for the cistern."""
    m.drum(x, y, z, r * 1.02, drum, "wash", n)
    m.drum(x, y, z + drum * 0.5, r * 1.04, drum * 0.34, "tile", n)
    if lit and drum > 30:
        for i in range(n):
            a = tau * i / n
            if sin(a) < 0.3 and i % 2 == 0:
                m.box(x + r * 1.02 * cos(a), y + r * 1.02 * sin(a), z + drum * 0.5, 7, r * 0.12, drum * 0.5, "light", rz=a)
    m.drum(x, y, z + drum, r * 1.1, 9, "cap", n)
    m.dome(x, y, z + drum + 7, r, r * rise, color, n, rows, shape, finial=finial, ribs="copper" if r > 130 else None, ribsize=6)


def roofscape(m, x, y, w, d, z, items="", tint="adobe"):
    """Life on a flat roof: worn pavers and whatever the household keeps up there."""
    nx, ny = max(2, round(w / 130)), max(2, round(d / 110))
    for i in range(nx):
        for j in range(ny):
            if m.rng.random() < 0.55:
                m.put(x - w / 2 + (i + 0.5) * w / nx, y - d / 2 + (j + 0.5) * d / ny, z - 1, w / nx - 5, d / ny - 5, 3.5, tint)
    spots = [(x - w * 0.3, y - d * 0.22), (x + w * 0.3, y + d * 0.24), (x + w * 0.02, y - d * 0.24), (x - w * 0.3, y + d * 0.26),
             (x + w * 0.32, y - d * 0.24)]
    for kind, (u, v) in zip(items, spots):
        with m.at(u, v, z + 2):
            if kind == "r":
                m.put(0, 0, 0, 170, 110, 4, m.rng.choice((OX, "2b5c9a", "3b8a86")))
                m.put(0, 0, 1, 146, 88, 4, "saffron")
                m.put(0, 0, 2, 132, 74, 4, m.rng.choice((OX, "2b5c9a")))
                for t in sides:
                    m.put(t * 44, 22, 5, 40, 24, 13, "cloth")
                m.drum(0, -10, 5, 18, 5, "copper", 10)
            elif kind == "j":
                for a, b, q in ((-34, 10, 18), (6, 18, 21), (40, 0, 16), (-6, -22, 15)):
                    pot(m, a, b, 0, q, q * 2, "clay" if q != 16 else "tile")
            elif kind == "f":
                m.put(0, 0, 0, 150, 100, 4, "sand")
                pile(m, 0, 0, 2, 136, 88, m.rng.choice(("saffron", "c8432b", "melon")), 19, 0.85)
            elif kind == "h":
                m.put(0, 0, 0, 110, 90, 60, "wash")
                m.put(0, 0, 60, 122, 102, 9, "cap")
                m.put(0, -46, 4, 56, 4, 50, "wood")
            elif kind == "w":
                for t in sides:
                    m.put(t * 90, 0, 0, 8, 8, 120, "wood")
                m.box(0, 0, 116, 190, 5, 5, "wood")
                for i, c in enumerate(("a83a2c", "e6d3a8", "2b5c9a")):
                    m.box(-56 + i * 56, 0, 80, 48, 4, 68, c)


def beamends(m, span, z, n=None, out=26):
    """Roof poles poking through the wall."""
    for x in spaced(span - 70, n or max(3, round(span / 80))):
        m.box(x, -out / 2, z, 13, out, 13, "beam")


def balcony(m, x, z, w=170, h=150, lit=True):
    """A closed latticed balcony on brackets."""
    m.put(x, -34, z, w, 68, 12, "beam")
    m.put(x, -30, z + 12, w - 14, 58, h, "wood")
    for i in spaced(w - 24, 5):
        m.box(x + i, -61, z + 12 + h / 2, 7, 5, h, "beam")
    for i in range(4):
        u = x + (i - 1.5) * (w - 24) / 4
        m.box(u, -60, z + 12 + h * 0.62, (w - 24) / 4 - 9, 4, h * 0.5, "light" if lit and i % 3 else "glass")
        m.box(u, -61, z + 12 + h * 0.18, (w - 24) / 4 - 9, 5, h * 0.24, "tile")
        for t in (0.5, 0.74):
            m.box(u, -63, z + 12 + h * t, (w - 24) / 4 - 8, 3, 4, "beam")
    m.panel([(x - w / 2 - 14, -84, z + h + 8), (x + w / 2 + 14, -84, z + h + 8), (x + w / 2 + 6, 0, z + h + 42),
             (x - w / 2 - 6, 0, z + h + 42)], 7, "copper")
    for s in sides:
        m.beam((x + s * w * 0.36, -2, z - 52), (x + s * w * 0.36, -56, z - 2), 11, "beam")


def palm(m, x, y, z=0, h=190):
    points = [(x, y, z), (x + 8, y, z + h * 0.5), (x + 22, y - 4, z + h)]
    for a, b in zip(points, points[1:]):
        m.beam(a, b, 17, "wood")
    for i in range(8):
        a = tau * i / 8 + 0.2
        p = points[-1]
        q = (p[0] + 58 * cos(a), p[1] + 58 * sin(a), p[2] + 18)
        m.beam(p, q, 6, "leaf", 24)
        m.beam(q, (p[0] + 100 * cos(a), p[1] + 100 * sin(a), p[2] - 24), 5, "leaf", 17)


def carpet(m, x, z, w, h, color=OX, y=-6):
    """A rug hung over a wall or rail."""
    m.box(x, y, z - h / 2, w, 5, h, color)
    m.box(x, y - 1, z - h / 2, w - 14, 5, h - 14, "saffron")
    m.box(x, y - 2, z - h / 2, w - 22, 5, h - 22, color)
    for t in (-0.22, 0.22):
        m.box(x, y - 4, z - h / 2 + t * h, w * 0.24, 4, w * 0.24, "cobalt", ry=pi / 4)


def house0():
    """Courtyard house: a tiled portal, a wind-shaded court with a pool, one copper dome over the summer room."""
    m = Asset("House0")
    w, d = 1000, 860
    m.put(0, 230, 0, w, 400, 330, "adobe")
    with m.at(0, 230):
        parapet(m, w, 400, 330, 34, "wash")
        with m.face(w, 400, 0):
            for x in (-360, -120, 120, 360):
                niche(m, x, 60, 120, 110, 60, lit=x in (-120, 360), back="glass")
    for s in sides:
        m.put(s * 420, -170, 0, 160, 420, 270, "adobe")
        with m.at(s * 420, -170):
            parapet(m, 160, 420, 270, 30, "wash")
            m.solid(0, 0, 160, 420, 300)
    m.put(0, -350, 0, 700, 60, 230, "adobe")
    m.put(0, -350, 230, 710, 70, 12, "cap")
    m.put(0, -110, 0, 680, 420, 6, "paving")
    m.put(0, -100, 6, 220, 150, 12, "cap")
    m.put(0, -100, 14, 180, 110, 6, "water")
    palm(m, -210, -160, 6, 210)
    pot(m, 170, -30, 6, 20, 34, "clay", "leaf")
    with m.face(w, 760, 0):
        portal(m, 250, 330, 70, 130, 130, 76)
        for s in sides:
            niche(m, s * 420, 80, 70, 70, 40, back="glass", lit=s > 0)
    with m.at(0, -390, 0):
        m.doorway(0, 116, 180, "3b8a86", "beam", metal="brass", lamp=1, step=None)
    m.stairs(0, -500, 180, 1, 9, 40, "cap")
    m.enter(0, -520)
    cupola(m, 230, 230, 330, 150, "copper", 50)
    with m.at(-250, 230, 330):
        m.put(0, 0, 0, 240, 200, 6, OX)
        for x in (-60, 60):
            m.put(x, 30, 6, 90, 60, 16, "cloth")
        m.box(0, -60, 20, 60, 40, 24, "board")
    for x, h in ((-440, 0), (445, 0)):
        pot(m, x, -430, h, 19, 40, "clay", "leaf" if x < 0 else None)
    m.solid(0, 230, w, 400, 360)
    m.solid(0, -350, 700, 60, 230)
    for s in sides:
        m.solid(s * 95, -415, 60, 70, 330)
    return m


def house1():
    """A tall merchant's house: brick below, washed plaster above, two closed balconies."""
    m = Asset("House1")
    w, d = 680, 640
    m.put(0, 0, 0, w, d, 290, "brick")
    bricks(m, w, d, 0, 290, 0.45)
    m.put(0, 0, 290, w + 24, d + 24, 14, "beam")
    m.put(0, 0, 304, w, d, 270, "wash")
    parapet(m, w, d, 574, 44, "wash", 64)
    with m.face(w, d, 0):
        m.doorway(-170, 108, 190, "3b8a86", "cap", arch=50, metal="brass", lamp=1)
        niche(m, 130, 80, 150, 80, 76, back="glass", lit=True)
        for x in (-170, 170):
            balcony(m, x, 350, 190, 150)
        band(m, w, 560, 20)
        m.box(0, -4, 420, 96, 9, 130, "cap")
        niche(m, 0, 370, 66, 70, 40, back="tile")
        beamends(m, w, 526, 7)
    roofscape(m, 0, 0, 600, 560, 574, "r...j")
    for x, y, r in ((-150, 100, 110), (160, 40, 85)):
        cupola(m, x, y, 574, r, "patina" if x < 0 else "copper", 34, 12, 4)
    m.solid(0, 0, w, d, 620)
    return m


def house2():
    """A potter's house of small rooms stepping up to a roof terrace, its beehive kiln to the side."""
    m = Asset("House2")
    m.put(-120, 60, 0, 720, 560, 250, "adobe")
    with m.at(-120, 60):
        parapet(m, 720, 560, 250, 28, "adobe")
    m.put(-280, 140, 250, 400, 400, 210, "wash")
    with m.at(-280, 140):
        parapet(m, 400, 400, 460, 30, "wash", 70)
        with m.face(400, 400, 0):
            niche(m, -90, 310, 80, 60, 42, back="glass", lit=True)
            niche(m, 70, 310, 80, 60, 42, back="glass")
            beamends(m, 400, 430, 5)
    with m.at(-120, 60), m.face(720, 560, 0):
        m.doorway(-100, 104, 180, OX, "beam", arch=46, lamp=-1, metal="brass")
        niche(m, -270, 90, 90, 64, 46, back="glass", lit=True)
        niche(m, 110, 90, 90, 64, 46, back="glass")
        beamends(m, 720, 218, 9)
        carpet(m, 250, 262, 110, 120)
    roofscape(m, -280, 140, 340, 340, 460, "r")
    roofscape(m, 80, 20, 260, 420, 250)
    # Outside stair to the terrace.
    for i in range(8):
        m.put(270, -110 + i * 34, 0, 96, 34, (i + 1) * 31, "adobe")
    # Terrace awning and drying pots.
    for i in range(6):
        pot(m, 20 + (i % 3) * 56, 60 - (i // 3) * 60, 250, 17, 34, "clay")
    m.beam((-60, 280, 400), (180, 280, 400), 7, "wood")
    for x in (-60, 180):
        m.put(x, 280, 250, 9, 9, 154, "wood")
    for i, c in enumerate(("a83a2c", "e6d3a8", "2b5c9a")):
        m.box(-10 + i * 72, 280, 360, 60, 4, 76, c)
    # The kiln.
    with m.at(400, -70):
        m.drum(0, 0, 0, 130, 60, "brick", 12, 126)
        m.shell(0, 0, 60, 126, 170, "brick", [(1, 0), (0.95, 0.3), (0.74, 0.65), (0.36, 0.95)], 12)
        m.drum(0, 0, 220, 46, 50, "adobe", 10, 40)
        m.drum(0, 0, 268, 32, 3, "black", 10)
        with m.at(0, -122):
            m.prism(outline(70, 40, 36), -16, 0, "fire")
            m.voussoirs(0, 0, 70, 40, 36, "cap", 13, -16, 18)
        m.light(0, -170, 50, "ff9040")
        m.solid(0, 0, 250, 250, 240)
    for i, (x, y) in enumerate(((330, -290), (376, -270), (420, -300), (350, -330), (462, -262))):
        pot(m, x, y, 0, 18 + i % 3 * 3, 38 + i % 2 * 12, "clay" if i % 3 else "tile")
    m.solid(-120, 60, 720, 560, 330)
    m.solid(270, 10, 96, 280, 200)
    m.solid(400, -295, 170, 80, 50)
    return m


def house3():
    """A well-keeper's round house: thick mud walls and one great patinated collector dome."""
    m = Asset("House3")
    m.drum(0, 30, 0, 330, 40, "stone", 18, 322)
    m.drum(0, 30, 40, 306, 190, "adobe", 18, 296)
    m.drum(0, 30, 196, 304, 22, "tile", 18)
    m.drum(0, 30, 230, 338, 16, "cap", 18)
    m.dome(0, 30, 246, 312, 235, "aged", 18, 7, ribs="copper", ribsize=9)
    # Gutter and downpipe to the jar.
    m.ring(0, 30, 246, 326, 14, 16, "copper", 18)
    m.beam((250, -170, 246), (290, -250, 80), 13, "copper")
    m.drum(300, -272, 0, 48, 70, "clay", 10, 56)
    m.drum(300, -272, 70, 56, 16, "clay", 10, 42)
    m.drum(300, -272, 84, 36, 3, "water", 10)
    with m.at(0, -270, 0):
        with m.face(0.1, 0.1, 0):
            portal(m, 230, 290, 90, 122, 126, 70)
    with m.at(0, -300, 0):
        m.doorway(0, 116, 176, OX, "beam", metal="brass", lamp=None, step=None)
    m.stairs(0, -400, 200, 1, 9, 40, "cap")
    m.enter(0, -420)
    m.lantern(100, -376, 170)
    for a in (-0.72, 0.72):
        with m.at(306 * sin(a), 30 - 306 * cos(a), 0, a * 180 / pi):
            niche(m, 0, 80, 70, 56, 38, back="glass", lit=a < 0)
    pot(m, -210, -290, 0, 20, 40, "tile", "leaf")
    bench(m, -330, -190, 120, 40)
    m.solid(0, 30, 610, 440, 300)
    m.solid(0, 30, 440, 610, 300)
    m.solid(300, -272, 104, 104, 90)
    return m


def house4():
    """A rider's house: stable yard under a reed shade, horse at the trough, brick rooms behind."""
    m = Asset("House4")
    w, d = 1080, 640
    m.put(-230, 90, 0, 620, 460, 300, "brick")
    with m.at(-230, 90):
        bricks(m, 620, 460, 0, 300, 0.4)
        parapet(m, 620, 460, 300, 40, "brick", 62)
        with m.face(620, 460, 0):
            band(m, 620, 280, 20)
            m.doorway(-60, 110, 186, "3b8a86", "cap", arch=50, metal="brass", lamp=1)
            niche(m, -215, 90, 96, 70, 48, back="glass", lit=True)
            niche(m, 185, 90, 120, 70, 60, back="glass", lit=True)
    roofscape(m, -230, 90, 560, 400, 300)
    cupola(m, -370, 110, 300, 120, "copper", 44)
    cupola(m, -90, 110, 300, 120, "copper", 44)
    # The stable.
    m.put(310, 250, 0, 460, 140, 230, "adobe")
    for s in sides:
        m.put(310 + s * 215, 40, 0, 40, 300, 60, "adobe")
    for x in (110, 310, 510):
        m.put(x, -110, 0, 18, 18, 214, "beam")
    m.box(310, -110, 220, 440, 16, 16, "beam")
    for i in range(12):
        m.box(100 + i * 38, 40, 236 + 3 * (i % 2), 30, 330, 9, "straw", rx=0.05)
    m.put(440, -190, 0, 150, 50, 40, "wood")
    m.put(440, -190, 36, 134, 36, 6, "water")
    horse(m, 235, -185, 80)
    m.solid(330, -188, 360, 60, 120)
    for i in range(3):
        bale(m, 500, 110 - i * 5, i * 38, 86, 60, 36, "straw", "wood")
    m.box(180, -128, 160, 60, 14, 40, OX)
    m.solid(-230, 90, 620, 460, 340)
    m.solid(310, 100, 460, 440, 230)
    return m


def horse(m, x, y, turn=0, coat="8a5a3a", mane="3a2a24", saddle=OX):
    """A March horse in tack, facing local -Y."""
    with m.at(x, y, 0, turn):
        for i in sides:
            for t in (-42, 44):
                m.put(i * 13, t, 0, 11, 13, 62, coat)
                m.put(i * 13, t, 0, 13, 15, 10, mane)
        m.box(0, 0, 86, 42, 122, 48, coat)
        m.beam((0, -48, 98), (0, -88, 142), 26, coat, 22)
        m.box(0, -106, 142, 20, 46, 22, coat, rx=0.45)
        m.beam((0, -34, 122), (0, -76, 160), 9, mane, 8)
        for i in sides:
            m.box(i * 7, -88, 164, 5, 5, 13, coat)
        m.beam((0, 62, 102), (0, 78, 40), 12, mane)
        m.box(0, 4, 112, 48, 58, 7, saddle)
        m.box(0, 4, 119, 26, 40, 11, "wood")


def bazaar(m, w, d, goods, cloth, x=0):
    """An open bay in a south wall: dark within, lit from the back, a counter to the street."""
    with m.at(x, 0, 0):
        m.prism(outline(w, 120, w * 0.42), -4, 3, "3a2a26")
        m.prism(outline(w - 40, 90, w * 0.32, 0, 40), -6, -3, "b98a4a")
        m.voussoirs(0, 0, w, 120, w * 0.42, "cap", 17, -9, 18)
        m.put(0, -38, 0, w - 8, 70, 62, "wood")
        m.put(0, -40, 62, w + 6, 82, 8, "board")
        carpet(m, 0, 58, w * 0.5, 56, y=-76)
        with m.at(0, -40, 70):
            goods(m)
        if cloth:
            m.awning(0, 128 + w * 0.42 + 24, w + 50, 100, cloth, drop=40, n=max(4, round(w / 44)))
        m.light(0, -80, 150)


def shop0():
    """Coppersmith: trays and ewers shining in the arch, a brazier at the step."""
    m = Asset("Shop0")
    w, d = 800, 560
    m.put(0, 0, 0, w, d, 330, "brick")
    bricks(m, w, d, 0, 330, 0.4)
    parapet(m, w, d, 330, 40, "wash", 62)

    def goods(m):
        for i, (x, r, h) in enumerate(((-120, 18, 34), (-78, 14, 26), (-36, 20, 30), (12, 13, 40), (60, 22, 24), (112, 16, 36))):
            m.drum(x, -8, 0, r * 0.7, h * 0.5, "copper", 10, r)
            m.drum(x, -8, h * 0.5, r, h * 0.35, "copper", 10, r * 0.4)
            m.drum(x, -8, h * 0.85, r * 0.45, h * 0.2, "gold", 8, r * 0.55)
        for i, x in enumerate((-100, 0, 100)):
            with m.at(x, 32, 92):
                n = 14
                m.prism([(34 * cos(tau * k / n), 34 * sin(tau * k / n)) for k in range(n)], -4, 0, "copper")
                m.prism([(22 * cos(tau * k / n), 22 * sin(tau * k / n)) for k in range(n)], -6, -3, "gold")
    with m.face(w, d, 0):
        bazaar(m, 330, d, goods, None, 90)
        m.doorway(-245, 104, 180, "3b8a86", "cap", arch=48, metal="brass", lamp=-1)
        band(m, w, 306, 22)
        m.sign(-130, 256, INDIGO, POT, {**INK, "w": "e08a45"}, 70, 58)
    roofscape(m, -40, 0, 680, 480, 330, "j")
    cupola(m, 90, 30, 330, 190, "copper", 54, 16, 6)
    for x, y, r in ((-250, 60, 90), (-250, -140, 0)):
        if r:
            cupola(m, x, y, 330, r, "copper", 34, 12, 4)
    with m.at(330, -360):
        for i in range(3):
            a = tau * i / 3
            m.beam((30 * cos(a), 30 * sin(a), 0), (12 * cos(a), 12 * sin(a), 50), 7, "iron")
        m.drum(0, 0, 46, 22, 22, "copper", 10, 38)
        fire(m, 0, 0, 62, 0.8)
        m.solid(0, 0, 70, 70, 80)
    m.solid(0, 0, w, d, 380)
    m.solid(90, -d / 2 - 40, 340, 84, 76)
    return m


def shop1():
    """Spice and dye merchant: cones of colour under a striped awning, sacks to the kerb."""
    m = Asset("Shop1")
    w, d = 640, 680
    m.put(0, 0, 0, w, d, 300, "wash")
    parapet(m, w, d, 300, 36, "wash")

    def goods(m):
        for i in range(6):
            for j in range(2):
                x = -140 + i * 56
                m.drum(x, 14 - j * 36, 0, 21, 9, "copper", 10)
                m.drum(x, 14 - j * 36, 8, 18, 26, ("c8432b", "e0982c", "2b5c9a", "d9c25a", "8c5a2b", "6b3a62", "5d7d3c")[(i + j * 3) % 7], 10, 1)
    with m.face(w, d, 0):
        bazaar(m, 340, d, goods, ("a83a2c", "e6d3a8"), 80)
        m.doorway(-215, 104, 180, OX, "cap", arch=48, metal="brass", lamp=-1)
        band(m, w, 284, 18, "cobalt")
    m.put(-140, 130, 300, 320, 380, 190, "wash")
    with m.at(-140, 130):
        parapet(m, 320, 380, 490, 28, "wash", 60)
        with m.face(320, 380, 0):
            balcony(m, 0, 320, 180, 120)
    roofscape(m, 0, 0, 560, 600, 300, "...jf")
    roofscape(m, -140, 130, 270, 330, 490, "..w")
    cupola(m, 160, 60, 300, 130, "patina", 40, 14, 5)
    for i, g in enumerate(("c8432b", "e0982c", "d9c25a", "8c5a2b")):
        sack(m, -40 + i * 66, -485 - (i % 2) * 20, 0, 1.05, "sand", open_top=g)
    with m.face(w, d, 0):
        m.sign(-130, 262, OX, SUN, INK, 70, 58)
    m.solid(0, 0, w, d, 340)
    m.solid(80, -d / 2 - 40, 350, 84, 76)
    m.solid(60, -495, 260, 66, 50)
    return m


def shop2():
    """Carpet seller: rugs over every rail, rolls stacked under a pillared iwan."""
    m = Asset("Shop2")
    w, d = 960, 560
    m.put(0, 60, 0, w, d - 120, 350, "adobe")
    with m.at(0, 60):
        parapet(m, w, d - 120, 350, 36, "wash")
    # The pillared porch.
    m.put(-120, -240, 0, 720, 170, 12, "cap")
    for x in spaced(660, 4):
        m.put(-120 + x, -300, 12, 36, 36, 26, "stone")
        m.drum(-120 + x, -300, 38, 15, 130, "wood", 8, 11)
        m.drum(-120 + x, -300, 168, 13, 60, "wood", 8, 11)
        m.drum(-120 + x, -300, 226, 12, 26, "beam", 8, 30)
        m.drum(-120 + x, -300, 156, 19, 12, "gold", 8)
    m.put(-120, -230, 252, 760, 200, 18, "beam")
    m.put(-120, -230, 270, 770, 210, 10, "wash")
    # Rugs thrown over the porch roof, their ends hanging down to the street.
    for i, c in enumerate((OX, "2b5c9a", "3b8a86", OX, "6b3a62")):
        x = -412 + i * 146
        for q, k, c2 in ((118, 0, c), (100, 2, "saffron"), (88, 4, c)):
            m.put(x, -230, 281 + k, q, 214 - k * 5, 3, c2)
        for t in (-60, 0, 60):
            m.put(x, -230 + t, 288, 24, 24, 3, "cobalt" if c != "2b5c9a" else "saffron", rz=pi / 4)
        with m.at(x, -336, 0):
            carpet(m, 0, 284, 118, 84 + (i % 2) * 24, c)
    for j in range(3):
        for i in range(4 - j):
            x = 60 + i * 42 + j * 21
            with m.at(x, -250, 32 + j * 34):
                r = 20
                m.prism([(r * cos(tau * k / 8), r * sin(tau * k / 8)) for k in range(8)], -62, 62, "cloth")
                m.prism([(r * 0.6 * cos(tau * k / 8), r * 0.6 * sin(tau * k / 8)) for k in range(8)], -64, 0, "sand")
    for i in range(5):
        m.put(-400, -240, 12 + i * 9, 130, 90, 8, "cloth")
    with m.at(0, 60), m.face(w, d - 120, 0):
        m.doorway(365, 108, 186, "3b8a86", "cap", arch=50, metal="brass", lamp=1)
        band(m, w, 328, 22)
        m.sign(245, 262, INDIGO, KNOT, INK, 80, 60)
    m.light(-120, -290, 180)
    for x, r, c in ((-300, 110, "copper"), (0, 130, "patina"), (300, 110, "copper")):
        cupola(m, x, 80, 350, r, c, 38, 12, 5)
    m.solid(0, 60, w, d - 120, 400)
    m.solid(-120, -240, 720, 150, 90)
    return m


def inn():
    """The caravanserai: a walled court of arches with corner domes, camels' packs piled by the pool."""
    m = Asset("Inn")
    w, d = 1700, 1500
    m.put(0, 0, 0, w, d, 8, "paving")
    for s in sides:
        # East and west ranges face into the court.
        m.put(s * (w / 2 - 130), 0, 0, 260, d, 340, "brick")
        with m.at(s * (w / 2 - 130), 0):
            with m.face(260, d, 1 if s > 0 else 3):
                m.stones(d, 0, 340, "brick", 30, 0.25)
            with m.face(260, d, 3 if s > 0 else 1):
                for y in spaced(d - 700, 4):
                    niche(m, y, 14, 130, 120, 66, back="glass", lit=abs(y) < 200)
            parapet(m, 260, d, 340, 36, "wash", faces=(0, 1, 3))
            m.solid(0, 0, 260, d, 380)
            with m.face(260, d, 0):
                m.stones(260, 0, 340, "brick", 30, 0.45)
                niche(m, 0, 70, 130, 110, 66, lit=False)
                band(m, 260, 312, 24)
    m.put(0, 610, 0, w - 520, 280, 340, "brick")
    m.solid(0, 610, w - 520, 280, 380)
    with m.at(0, 610):
        parapet(m, w - 520, 280, 340, 36, "wash", faces=(0,))
        with m.face(w - 520, 280, 0):
            for x in (-470, -300, 300, 470):
                niche(m, x, 14, 130, 120, 66, back="glass", lit=abs(x) > 400)
                niche(m, x, 232, 80, 40, 34, back="tile", lattice=False)
            portal(m, 330, 470, 60, 210, 210, 120)
            m.prism(outline(206, 210, 118), -3, 2, "tile")
            m.doorway(0, 120, 190, OX, "beam", metal="brass", main=False, step=None)
    # South range and the great gate.
    for s in sides:
        m.put(s * 395, -620, 0, 390, 260, 340, "brick")
        m.solid(s * 395, -620, 390, 260, 380)
        with m.at(s * 395, -620):
            parapet(m, 390, 260, 340, 36, "wash", 60)
            with m.face(390, 260, 0):
                m.stones(390, 0, 340, "brick", 30, 0.45)
                band(m, 390, 312, 24)
                for x in (-95, 95):
                    niche(m, x, 70, 110, 110, 58, back="glass", lit=x * s < 0)
    with m.at(0, -750, 0):
        portal(m, 480, 620, 90, 280, 250, 160, emblem=None)
        m.put(0, 80, 412, 400, 260, 190, "brick")
        m.box(0, -98, 500, 250, 9, 86, OX)
        m.emblem(-76, -105, 500, SUN, 6.4, INK)
        m.emblem(0, -105, 500, POT, 9, {**INK, "w": "e08a45"})
        m.emblem(76, -105, 500, SUN, 6.4, INK)
        for s in sides:
            m.lantern(s * 190, -110, 230)
            m.solid(s * 190, 0, 100, 330, 600)
            m.put(s * 132, -10, 0, 14, 150, 300, "3b8a86")
    m.enter(0, -910)
    # The court.
    m.put(0, 30, 8, 360, 270, 14, "cap")
    m.put(0, 30, 16, 300, 210, 10, "water")
    m.drum(0, 30, 16, 30, 40, "cap", 10)
    m.drum(0, 30, 56, 44, 10, "tile", 10, 54)
    m.solid(0, 30, 360, 270, 60)
    for s in sides:
        palm(m, s * 260, 220, 8, 240)
        palm(m, s * 290, -180, 8, 200)
    for x, y in ((-420, -330), (-370, -380), (-470, -390), (420, 330), (470, 380)):
        bale(m, x, y, 8, 74, 56, 46, "cloth", "wood")
    m.solid(-420, -365, 170, 120, 60)
    m.solid(445, 355, 130, 110, 60)
    horse(m, 380, -330, 60)
    m.solid(380, -330, 130, 130, 120)
    for s in sides:
        for t in sides:
            cupola(m, s * (w / 2 - 130), t * 610, 340, 128, "copper", 50, 12, 5)
        cupola(m, s * (w / 2 - 130), 0, 340, 110, "patina", 40, 12, 4)
        cupola(m, s * 395, -620, 340, 95, "patina", 36, 12, 4)
        cupola(m, s * 395, 640, 340, 105, "patina", 36, 12, 4)
    for s in sides:
        roofscape(m, s * (w / 2 - 130), 300, 190, 460, 340)
        roofscape(m, s * (w / 2 - 130), -300, 190, 460, 340, "r" if s > 0 else "")
    cupola(m, 0, 660, 340 + 130, 130, "copper", 50, 14, 5)
    return m


def hall():
    """Copper Riders: a domed riding hall behind a horse-head portal, flanked by stable arcades."""
    m = Asset("Hall")
    w, d = 2200, 1200
    m.put(0, 60, 0, w, d - 120, 400, "brick")
    m.solid(0, 60, w, d - 120, 440)
    with m.at(0, 60):
        bricks(m, w, d - 120, 0, 400, 0.4)
        parapet(m, w, d - 120, 400, 48, "wash", 74)
        with m.face(w, d - 120, 0):
            band(m, w, 372, 28)
            m.box(0, -4, 20, w + 10, 16, 40, "stone")
            for s in sides:
                for i, x in enumerate((420, 620, 820, 1010)):
                    niche(m, s * x, 60, 130, 150, 74, back="glass", lit=i % 2 == 0)
                for x in (520, 720, 915):
                    m.banner(s * x, 330, 62, 200, INDIGO, "copper", HORSE, INK, y=-16)
    # The portal, with the riders' horse over the arch.
    with m.at(0, -480, 0):
        portal(m, 640, 760, 150, 330, 270, 190, emblem=(HORSE, 15))
        m.prism(outline(328, 270, 188), 0, 4, "tile")
        for i in range(5):
            m.voussoirs(0, 0, 328 - i * 34, 268 - i * 14, 186 - i * 18, "cap" if i % 2 else "tile", 12, -8 - i * 2, 12, jambs=False)
        m.doorway(0, 170, 220, INDIGO, "copper", double=True, metal="brass", main=False, step=None)
        for s in sides:
            m.solid(s * 242, -75, 156, 150, 760)
            m.drum(s * 330, -90, 0, 52, 800, "brick", 10, 44)
            for z in (200, 440, 680):
                m.drum(s * 330, -90, z, 54 - z * 0.008, 26, "tile", 10)
            m.drum(s * 330, -90, 800, 62, 14, "cap", 10)
            m.dome(s * 330, -90, 814, 52, 74, "copper", 10, 5, "onion")
            m.lantern(s * 200, -170, 240)
    m.stairs(0, -720, 420, 1, 9, 60, "cap")
    m.enter(0, -740)
    # Bronze horses on plinths.
    for s in sides:
        m.put(s * 480, -660, 0, 130, 190, 60, "stone")
        m.put(s * 480, -660, 60, 146, 206, 10, "cap")
        with m.at(s * 480, -660, 70):
            horse(m, 0, 0, 62 * -s, "copper", "gold", "gold")
        m.solid(s * 480, -660, 146, 206, 200)
    for s in sides:
        roofscape(m, s * 700, 60, 700, 980, 400, "...j" if s > 0 else "r.w")
    cupola(m, 0, 110, 400, 360, "copper", 130, 20, 8, rise=0.9)
    for s in sides:
        for x, r, c in ((560, 170, "patina"), (900, 150, "copper")):
            cupola(m, s * x, 120, 400, r, c, 60, 14, 5)
    return m


def court():
    """Tor Oss: the well court. A terraced drum, a ribbed copper dome that waters the city, four minaret stacks."""
    m = Asset("Court")
    m.put(0, 0, 0, 3400, 2500, 40, "stone")
    m.put(0, 0, 40, 3340, 2440, 14, "paving")
    w, d = 2900, 1900
    with m.at(0, 160, 54):
        m.put(0, 0, 0, w, d, 430, "brick")
        bricks(m, w, d, 0, 430, 0.16)
        parapet(m, w, d, 430, 54, "wash", 150)
        with m.face(w, d, 0):
            band(m, w, 400, 32)
            m.box(0, -5, 24, w + 12, 20, 48, "stone")
            for s in sides:
                for i, x in enumerate((640, 860, 1080, 1300)):
                    m.box(s * x, -4, 210, 190, 9, 330, "wash")
                    with m.at(0, -9, 0):
                        niche(m, s * x, 80, 130, 150, 80, back="tile" if i % 2 else "glass", lit=i % 2 == 0)
        for k in (1, 3):
            with m.face(w, d, k):
                band(m, d, 400, 32)
                for y in spaced(d - 500, 4):
                    niche(m, y, 80, 130, 150, 80, back="glass", lattice=False)
        # Second terrace, set back.
        m.put(0, 60, 430, 2050, 1450, 260, "wash")
        with m.at(0, 60):
            parapet(m, 2050, 1450, 690, 50, "wash", 150)
            with m.face(2050, 1450, 0):
                band(m, 2050, 664, 28, "cobalt")
                for s in sides:
                    for x in (560, 740, 920):
                        niche(m, s * x, 480, 100, 90, 60, back="glass", lit=x != 740)
        for s in sides:
            roofscape(m, s * 820, 60, 340, 1300, 690)
            roofscape(m, s * 1230, 0, 300, 1000, 430)
        # The great dome on its sixteen-windowed drum.
        m.drum(0, 60, 690, 640, 70, "brick", 16)
        m.drum(0, 60, 760, 590, 190, "wash", 16)
        m.drum(0, 60, 900, 596, 34, "tile", 16)
        for i in range(16):
            a = tau * (i + 0.5) / 16 - pi / 2 - pi / 16
            if sin(a) < 0.35:
                with m.at(576 * cos(a), 60 + 576 * sin(a), 0, a * 180 / pi + 90):
                    niche(m, 0, 780, 80, 60, 44, lit=True)
        m.drum(0, 60, 946, 630, 18, "cap", 16)
        m.dome(0, 60, 960, 590, 640, "copper", 24, 10, "pointed", ribs="patina", ribsize=20, finial=None)
        m.drum(0, 60, 1580, 60, 70, "gold", 10, 34)
        m.finial(0, 60, 1650, "gold", 3.4)
        # Copper gutters lead the dew down to the pools.
        for s in sides:
            m.beam((s * 400, -370, 940), (s * 640, -640, 745), 30, "copper")
            m.beam((s * 640, -640, 745), (s * 640, -960, 470), 30, "copper")
            for t in sides:
                x, y = s * 1300, t * 800
                m.drum(x, y, 0, 120, 960, "brick", 12, 86)
                for i, z in enumerate((250, 470, 690, 900)):
                    m.drum(x, y, z, 118 - z * 0.035, 34, "tile" if i % 2 else "cobalt", 12)
                m.drum(x, y, 960, 118, 24, "cap", 12)
                for i in range(8):
                    a = tau * i / 8
                    m.put(x + 84 * cos(a), y + 84 * sin(a), 984, 16, 16, 90, "wash", rz=a)
                m.drum(x, y, 1074, 112, 18, "cap", 12)
                m.dome(x, y, 1090, 98, 130, "copper", 12, 6, "onion")
                m.light(x, y - 100, 1030)
            cupola(m, s * 1060, 60, 430, 190, "patina", 80, 14, 6)
        m.solid(0, 0, w, d, 1000)
        # The portal.
        with m.at(0, -d / 2, 0):
            portal(m, 940, 960, 170, 460, 380, 260)
            m.prism(outline(458, 380, 258), -1, 4, "tile")
            for i in range(6):
                m.voussoirs(0, 0, 456 - i * 44, 376 - i * 18, 254 - i * 24, "cap" if i % 2 else "cobalt", 15, -10 - i * 3, 16, jambs=False)
            m.doorway(0, 210, 250, "copper", "gold", double=True, metal="brass", main=False, step=None)
            m.box(0, -178, 790, 230, 14, 190, INDIGO)
            m.emblem(0, -190, 790, SUN, 16, INK)
            for s in sides:
                m.solid(s * 350, -85, 240, 170, 900)
                m.box(s * 310, -178, 790, 120, 10, 120, "tile", ry=pi / 4)
                m.box(s * 310, -184, 790, 66, 10, 66, "cap", ry=pi / 4)
                m.lantern(s * 260, -200, 280, s=1.4)
    # Forecourt pools fed by the gutters, with their steps.
    for s in sides:
        with m.at(s * 1010, -1010, 54):
            m.put(0, 0, 0, 900, 280, 24, "cap")
            m.put(0, 0, 14, 820, 200, 14, "water")
            m.drum(s * -370, 90, 0, 40, 90, "copper", 10, 30)
            m.solid(0, 0, 900, 280, 60)
        palm(m, s * 480, -1090, 54, 260)
        palm(m, s * 1560, -1060, 54, 240)
    m.stairs(0, -1330, 700, 3, 18, 40, "cap", cheeks="stone")
    m.enter(0, -1370)
    return m


def landmark():
    """The Coppersmiths' Crossing: two bazaar streets meet under a sixteen-window dome."""
    m = Asset("Landmark")
    span, road = 1500, 420
    pier = (span - road) / 2
    top = 430
    for s in sides:
        for t in sides:
            x, y = s * (road / 2 + pier / 2), t * (road / 2 + pier / 2)
            # Each corner block has its outer corner cut, so the plan reads as an octagon with four doors.
            c = pier / 2
            m.put(x - s * 90, y, 0, pier - 180, pier, top, "brick")
            m.put(x, y - t * 90, 0, pier, pier - 180, top, "brick")
            with m.at(x + s * (c - 180), y + t * (c - 180), 0):
                m.put(0, 0, 0, 180, 180, top - 60, "brick")
            m.solid(x, y, pier, pier, 520)
            with m.at(x, y):
                m.put(0, 0, top, pier - 40, pier - 40, 30, "wash")
            cupola(m, x + s * 40, y + t * 40, top + 20, 185, "patina" if s * t > 0 else "copper", 56, 14, 5)
    # Vaulted passages: arches on all four sides.
    for k in range(4):
        with m.face(span, span, k):
            points = outline(road, 240, 190)[2:]
            for (a, c), (e, f) in zip(points, points[1:]):
                if a - e > 1:
                    m.prism([(e, f), (a, c), (a, 610), (e, 610)], 0, span / 2 - road / 2, "brick")
            if k != 2:
                m.voussoirs(0, 0, road - 8, 240, 190, "cap", 26, -5, 22)
                for s in sides:
                    m.put(s * (road / 2 + 70), -14, 0, 120, 44, 610, "wash")
                    m.box(s * (road / 2 + 70), -38, 310, 44, 6, 520, "tile")
                    for i in range(5):
                        m.box(s * (road / 2 + 70), -42, 90 + i * 110, 34, 5, 34, "cap" if i % 2 else "cobalt", ry=pi / 4)
                band(m, road + 260, 580, 34, "tile", out=-20)
            if k != 2:
                m.box(0, 10, 618, road + 280, 60, 18, "cap")
            if k == 0:
                for s in sides:
                    # Shop bays under the corner domes, facing the street.
                    x = s * (road / 2 + pier / 2 + 60)
                    niche(m, x, 0, 210, 140, 100, back="3a2a26", lattice=False)
                    m.put(x, -34, 0, 200, 64, 58, "wood")
                    m.put(x, -36, 58, 214, 76, 8, "board")
                    carpet(m, x, 54, 90, 48, y=-70)
                    for i in range(5):
                        if s < 0:
                            m.drum(x - 80 + i * 40, -38, 66, 9, 14, "copper", 8, 14)
                            m.drum(x - 80 + i * 40, -38, 80, 14, 12, "copper", 8, 5)
                        else:
                            m.drum(x - 80 + i * 40, -38, 66, 16, 24, ("c8432b", "e0982c", "2b5c9a", "d9c25a", "6b3a62")[i], 8, 1)
                    m.awning(x, 268, 250, 90, (OX, "e6d3a8") if s < 0 else ("3b8a86", "e6d3a8"), drop=34, n=6)
                    m.lantern(s * (road / 2 + 70), -64, 250)
                    m.solid(x, -36, 214, 76, 70)
    # The drum and the great ribbed dome over the crossing.
    m.put(0, 0, 606, 860, 860, 40, "brick")
    m.drum(0, 0, 640, 470, 60, "wash", 8, 440, start=0.5)
    m.drum(0, 0, 700, 400, 120, "wash", 16)
    for i in range(16):
        a = tau * i / 16 + pi / 16
        if sin(a) < 0.5:
            with m.at(393 * cos(a), 393 * sin(a), 0, a * 180 / pi + 90):
                niche(m, 0, 716, 62, 44, 32, lit=True, lattice=False)
    m.drum(0, 0, 800, 408, 22, "tile", 16)
    m.drum(0, 0, 822, 426, 14, "cap", 16)
    m.dome(0, 0, 834, 396, 400, "copper", 24, 9, "pointed", ribs="aged", ribsize=16, finial=None)
    m.drum(0, 0, 1220, 40, 46, "gold", 8, 24)
    m.finial(0, 0, 1262, "gold", 2.4)
    m.light(0, 0, 420)
    for i in range(4):
        a = tau * i / 4 + pi / 4
        m.lantern(110 * cos(a), 110 * sin(a), 420, s=1.3)
        m.put(110 * cos(a), 110 * sin(a), 446, 3, 3, 170, "iron")
    return m


def tower():
    """A banded minaret where inspectors watch the ore roads."""
    m = Asset("Tower")
    m.drum(0, 0, 0, 250, 60, "stone", 8, 236)
    m.drum(0, 0, 60, 190, 900, "brick", 14, 130)
    for i, z in enumerate((130, 270, 410, 550, 690, 830)):
        r = 190 - (z - 60) / 900 * 60
        m.drum(0, 0, z, r + 5, 40, "tile" if i % 2 else "cobalt", 14, r + 2)
        if i % 2:
            for j in range(14):
                a = tau * (j + 0.5) / 14 - pi / 2
                if sin(a) < 0.3:
                    m.box((r + 2) * cos(a), (r + 2) * sin(a), z + 20, 8, 22, 22, "cap", rz=a, rx=0)
    m.drum(0, 0, 940, 140, 40, "wash", 14, 200)
    m.drum(0, 0, 980, 206, 14, "cap", 14)
    m.ring(0, 0, 994, 190, 12, 44, "wood", 16)
    for i in range(8):
        a = tau * i / 8
        m.drum(120 * cos(a), 120 * sin(a), 994, 13, 170, "wash", 6)
    m.drum(0, 0, 994, 70, 170, "adobe", 8)
    m.drum(0, 0, 1040, 74, 70, "fire", 8)
    m.light(0, -110, 1080)
    m.drum(0, 0, 1164, 172, 16, "cap", 14)
    m.dome(0, 0, 1180, 150, 170, "copper", 14, 7, "onion", finial="gold")
    with m.at(0, -186, 0):
        with m.face(0.1, 0.1, 0):
            portal(m, 200, 270, 70, 104, 120, 60)
    with m.at(0, -200, 0):
        m.doorway(0, 100, 170, OX, "beam", metal="brass", main=False, step=None)
    m.enter(0, -330)
    m.solid(0, 0, 420, 420, 1000)
    return m


def wall():
    """Battered mud-brick rampart with stepped merlons."""
    m = Asset("Wall", (800, 260))
    m.prism([(-400, 0), (400, 0), (400, 460), (-400, 460)], -70, 90, "adobe")
    for i in range(6):
        out = (6 - i) * 7
        m.put(0, -70 - out / 2, i * 76, 800, out + 1, 76, "adobe")
        with m.at(0, -70 - out, 0):
            m.stones(800, i * 76, 76, "brick", 38, 0.3)
    m.put(0, 6, 460, 800, 190, 14, "cap")
    for i in range(4):
        x = -300 + i * 200
        m.drum(x, -84, 0, 48, 440, "adobe", 8, 34)
        m.drum(x, -84, 440, 40, 14, "cap", 8)
    for i in range(10):
        x = -360 + i * 80
        m.put(x, -76, 474, 54, 30, 44, "adobe")
        m.put(x, -76, 518, 28, 30, 22, "adobe")
    m.box(0, -92, 434, 800, 7, 18, "tile")
    m.solid(0, -10, 800, 210, 560)
    return m


def wall_tower():
    m = Asset("WallTower")
    m.drum(0, 0, 0, 330, 640, "adobe", 16, 260)
    for j in range(8):
        r = 326 - j * 9
        for i in range(16):
            a = tau * (i + (j % 2) * 0.5) / 16
            if sin(a) < 0.4 and m.rng.random() < 0.5:
                m.box(r * cos(a) * 0.985, r * sin(a) * 0.985, 40 + j * 78, 12, r * 0.32, 34, "brick", rz=a)
    m.drum(0, 0, 560, 274, 34, "tile", 16)
    m.drum(0, 0, 640, 296, 18, "cap", 16)
    for i in range(16):
        a = tau * i / 16
        m.put(268 * cos(a), 268 * sin(a), 658, 32, 62, 46, "adobe", rz=a)
        m.put(268 * cos(a), 268 * sin(a), 704, 32, 32, 22, "adobe", rz=a)
    m.drum(0, 0, 658, 190, 60, "wash", 14)
    m.dome(0, 0, 716, 190, 170, "aged", 14, 6, ribs="copper", ribsize=7)
    with m.at(0, -300, 0):
        niche(m, 0, 300, 60, 80, 40, lit=True)
        m.banner(-130, 560, 78, 230, OX, "gold", SUN, INK, y=-4)
        m.banner(130, 560, 78, 230, OX, "gold", SUN, INK, y=-4)
    m.solid(0, 0, 580, 580, 700)
    return m


def gate():
    m = Asset("Gate", (800, 520))
    for s in sides:
        m.drum(s * 300, -130, 0, 104, 560, "adobe", 12, 84)
        m.drum(s * 300, -130, 440, 92, 34, "tile", 12)
        m.drum(s * 300, -130, 560, 100, 16, "cap", 12)
        m.dome(s * 300, -130, 576, 82, 96, "copper", 12, 5, "onion")
        m.put(s * 300, 40, 0, 190, 340, 520, "adobe")
        m.solid(s * 300, -20, 200, 440, 600)
        m.lantern(s * 206, -190, 250)
    with m.at(0, -120, 0):
        portal(m, 560, 660, 60, 400, 260, 180)
        m.box(0, -68, 545, 180, 10, 110, INDIGO)
        m.emblem(0, -76, 545, SUN, 9.4, INK)
    points = outline(400, 260, 180)[2:]
    for (a, c), (e, f) in zip(points, points[1:]):
        if a - e > 1:
            m.prism([(e, f), (a, c), (a, 600), (e, 600)], -120, 200, "adobe")
    m.put(0, 40, 600, 780, 330, 16, "cap")
    with m.at(0, 40):
        parapet(m, 780, 330, 600, 34, "wash", 78)
    cupola(m, 0, 60, 600, 150, "copper", 50, 14, 5)
    for s in sides:
        m.put(s * 194, 70, 0, 14, 190, 330, "copper")
    return m


def well():
    """A stepped pool: tiers of pale stone going down to green water, a spout house at the head."""
    m = Asset("Well")
    w, d = 1200, 900
    # The ground cannot be dug here, so the tiers rise as a low rim and step back down inside.
    for i in range(3):
        for k in range(4):
            with m.face(w - i * 90, d - i * 90, k):
                span = (w if k % 2 == 0 else d) - i * 90
                m.put(0, 24, 0, span, 48, 18 * (i + 1) if i < 2 else 46, "cap" if i % 2 else "stone")
    for i, (a, b, h) in enumerate(((930, 630, 34), (850, 550, 22), (770, 470, 10))):
        for k in range(4):
            with m.face(a, b, k):
                m.put(0, 22, 0, a if k % 2 == 0 else b, 44, h, "cap" if i % 2 else "paving")
    m.put(0, 0, 0, 690, 390, 7, "3f9a8c")
    m.put(-60, 30, 5, 420, 220, 4, "5fb5a2")
    for s in sides:
        for t in sides:
            m.put(s * 540, t * 390, 0, 90, 90, 64, "stone")
            m.drum(s * 540, t * 390, 64, 30, 46, "copper", 10, 22)
            m.lantern(s * 540, t * 390, 134)
    with m.at(0, 400, 40):
        for s in sides:
            for y in (-50, 50):
                m.drum(s * 110, y, 0, 15, 180, "wash", 8)
        m.put(0, 30, 0, 160, 60, 130, "tile")
        m.drum(0, -16, 60, 9, 6, "copper", 8)
        m.box(0, -26, 78, 22, 50, 12, "copper")
        m.box(0, -52, 34, 14, 6, 80, "7cc7c2")
        m.put(0, 0, 180, 290, 170, 16, "cap")
        m.dome(0, 0, 196, 86, 74, "copper", 12, 5)
    m.solid(0, 0, w, d, 40)
    m.solid(0, 0, 820, 520, 90)
    m.solid(0, 400, 290, 150, 250)
    for x, y in ((-430, -400), (380, -410)):
        pot(m, x, y, 18, 18, 36, "clay")
    return m


def stall0():
    def goods(m):
        for i in range(6):
            for j in range(2):
                m.drum(-112 + i * 45, -18 - j * 40, 82, 18, 8, "copper", 8)
                m.drum(-112 + i * 45, -18 - j * 40, 89, 15, 24, ("c8432b", "e0982c", "d9c25a", "8c5a2b", "2b5c9a", "6b3a62", "5d7d3c")[(i + 3 * j) % 7], 8, 1)
        for x in (-110, 100):
            sack(m, x, -118, 0, 0.85, "sand", open_top="spice")
    return make_stall("Stall0", goods, ("a83a2c", "e0982c"))


def stall1():
    def goods(m):
        for i in range(5):
            with m.at(-112 + i * 50, -38, 82):
                pile(m, 0, 0, 0, 40, 70, "melon", 24)
        for i in range(4):
            m.drum(-90 + i * 60, -80, 82, 9, 13, "copper", 8, 13)
        pot(m, -118, -118, 0, 19, 40, "tile")
        pot(m, 110, -116, 0, 21, 44, "clay")
    return make_stall("Stall1", goods, ("3b8a86", "e6d3a8"))


def lamp():
    m = Asset("Lamp")
    m.drum(0, 0, 0, 30, 24, "stone", 8, 26)
    m.drum(0, 0, 24, 9, 170, "copper", 8, 7)
    m.drum(0, 0, 96, 14, 14, "patina", 8)
    for s in sides:
        m.beam((0, 0, 186), (s * 40, 0, 206), 6, "copper")
        m.drum(s * 42, 0, 158, 11, 30, "light", 6, 14)
        m.drum(s * 42, 0, 188, 16, 12, "copper", 6, 3)
        m.drum(s * 42, 0, 150, 6, 8, "copper", 6, 12)
    m.drum(0, 0, 194, 13, 38, "light", 6, 17)
    m.dome(0, 0, 232, 21, 26, "copper", 8, 4, "onion", finial=None)
    m.put(0, 0, 254, 4, 4, 18, "gold")
    m.light(0, -30, 200)
    m.solid(0, 0, 44, 44, 260)
    return m


def fence():
    """Low mud wall with a pierced brick crest."""
    m = Asset("Fence", (400, 40))
    m.put(0, 0, 0, 400, 34, 62, "adobe")
    m.put(0, 0, 62, 400, 40, 7, "cap")
    for i in range(10):
        m.put(-180 + i * 40, 0, 69, 16, 26, 26, "brick")
    m.put(0, 0, 95, 400, 36, 9, "cap")
    for s in sides:
        m.put(s * 184, 0, 0, 32, 40, 112, "brick")
    with m.at(0, -17):
        m.stones(340, 0, 60, "brick", 20, 0.4)
    m.solid(0, 0, 400, 38, 110)
    return m


def prop0():
    """Pack camel resting beside its load."""
    m = Asset("Prop0")
    fur, dark = "c39a62", "9c7443"
    with m.at(-30, 10, 0, 78):
        # Kneeling in profile, neck up, a load slung either side.
        m.box(0, 14, 48, 56, 150, 46, fur)
        for y in (-18, 44):
            m.drum(0, y, 68, 25, 24, fur, 8, 17)
            m.drum(0, y, 92, 17, 14, dark, 8, 6)
        for s in sides:
            m.box(s * 25, -48, 13, 18, 62, 24, dark)
            m.box(s * 27, 66, 14, 20, 60, 26, dark)
        m.beam((0, -52, 56), (0, -96, 46), 27, fur, 24)
        m.beam((0, -90, 40), (0, -122, 118), 21, fur, 20)
        m.box(0, -142, 124, 22, 50, 20, fur, rx=0.18)
        m.box(0, -164, 117, 18, 12, 15, dark)
        for s in sides:
            m.box(s * 9, -124, 139, 6, 8, 12, dark)
            m.box(s * 38, 14, 52, 20, 62, 44, "cloth")
        m.box(0, 14, 80, 66, 26, 10, OX)
        m.box(0, -130, 124, 26, 5, 24, "a83a2c")
        m.beam((0, 88, 60), (0, 100, 26), 7, dark)
    bale(m, 120, -66, 0, 74, 54, 44, "cloth", "wood", 12)
    bale(m, 46, -84, 0, 66, 46, 38, "sand", "wood", -8)
    bale(m, 116, -64, 44, 60, 46, 34, "cloth", "wood", 4)
    m.solid(-20, 10, 240, 90, 110)
    m.solid(90, -72, 140, 70, 70)
    return m


def prop1():
    """Water jars at a copper cistern tap."""
    m = Asset("Prop1")
    m.drum(-30, 20, 0, 62, 14, "stone", 12)
    m.drum(-30, 20, 14, 52, 110, "copper", 12, 50)
    for z in (30, 70, 108):
        m.drum(-30, 20, z, 55, 7, "patina", 12)
    m.dome(-30, 20, 124, 50, 40, "copper", 12, 4)
    m.box(-30, -40, 48, 10, 26, 8, "gold")
    for x, y, r, h in ((-34, -78, 15, 32), (40, -50, 19, 44), (80, -20, 22, 52), (76, -70, 16, 34), (64, 30, 18, 42)):
        pot(m, x, y, 0, r, h, "clay" if x != 76 else "tile")
    m.solid(-30, 20, 110, 110, 150)
    m.solid(66, -20, 70, 130, 45)
    return m


def prop2():
    """Ore for the weighing: green copper stone in panniers and a stamped ingot stack."""
    m = Asset("Prop2")
    for x, y in ((-90, 20), (-34, 34)):
        basket(m, x, y, 0, 32, "ore", h=40)
    for j in range(3):
        for i in range(4 - j):
            m.box(50 + i * 34 + j * 17, 10, 9 + j * 17, 30, 74, 15, "copper")
    for i in range(12):
        m.box(m.rng.uniform(-120, 0), m.rng.uniform(-60, -20), 9, 20, 18, 17, "ore", rz=m.rng.random() * 3, rx=0.3)
    m.put(70, -62, 0, 80, 40, 40, "wood")
    scales(m, 70, -62, 40, 1.0, "copper")
    m.solid(-60, 20, 130, 80, 60)
    m.solid(98, 0, 150, 130, 60)
    return m


def prop3():
    """A tapchan: the raised tea bed with rug, bolsters and a tray."""
    m = Asset("Prop3")
    for s in sides:
        for t in sides:
            m.put(s * 104, t * 74, 0, 14, 14, 66, "beam")
            m.drum(s * 104, t * 74, 66, 10, 12, "gold", 6, 3)
    m.put(0, 0, 34, 220, 160, 9, "wood")
    m.box(0, 74, 62, 206, 8, 10, "wood")
    for s in sides:
        m.box(s * 104, 0, 62, 8, 146, 10, "wood")
    rug(m, 0, 0, 190, 130, OX, "saffron")
    m.parts = [([(x, y, z + (43 if color and z < 3 and abs(x) < 97 and abs(y) < 76 else 0)) for x, y, z in p], f, color, lit)
               for p, f, color, lit in m.parts]
    for s in sides:
        m.put(s * 78, 24, 45, 24, 70, 20, "cloth")
    m.put(0, 50, 45, 90, 24, 20, "cloth")
    m.drum(0, -14, 45, 28, 5, "copper", 12)
    m.drum(0, -14, 50, 8, 18, "tile", 8, 5)
    for a in (0.6, 2.4, 4.4):
        m.drum(20 * cos(a), -14 + 20 * sin(a), 50, 4, 6, "linen", 6, 6)
    m.solid(0, 0, 220, 160, 70)
    return m


def prop4():
    """A tiled planter with a young palm and desert flowers."""
    m = Asset("Prop4")
    m.drum(0, 0, 0, 84, 40, "stone", 8, 78)
    m.drum(0, 0, 12, 85, 16, "tile", 8, 82)
    m.drum(0, 0, 40, 88, 8, "cap", 8)
    m.drum(0, 0, 47, 72, 4, "soil", 8)
    palm(m, -8, 6, 44, 170)
    for i in range(9):
        a = i * 2.4
        bush(m, 48 * cos(a), 48 * sin(a), 48, 14, "leaf", 2, "e0653a" if i % 2 else "ead26a")
    m.solid(0, 0, 160, 160, 60)
    return m


def prop5():
    """A copper cart: scrap domes and gutters on the way to be recast."""
    m = Asset("Prop5")

    def load():
        m.dome(0, 26, 0, 40, 36, "patina", 10, 4, finial=None)
        for i in range(4):
            m.beam((-30 + i * 18, -78, 16 + i * 3), (-22 + i * 14, 70, 30 + i * 4), 11, "aged")
        for i in range(5):
            m.box(m.rng.uniform(-30, 30), -40 + i * 9, 12 + i * 3, 38, 34, 6, "aged", rx=m.rng.uniform(-0.4, 0.4), rz=m.rng.random() * 3)
    cart(m, 0, 0, -16, load)
    m.solid(0, 0, 150, 200, 110)
    return m


def dock():
    m = Asset("Dock", (400, 800))
    m.put(0, 0, 96, 392, 800, 12, "stone")
    for i in range(16):
        for j in range(5):
            m.box(-160 + j * 80, -375 + i * 50, 113, 78, 48, 14, "paving")
    for y in (-300, 0, 300):
        m.put(0, y, -420, 340, 110, 516, "brick")
        m.put(0, y, 70, 370, 140, 26, "cap")
    for s in sides:
        for y in (-380, -130, 130, 380):
            m.drum(s * 180, y, 120, 17, 46, "copper", 8, 13)
            m.drum(s * 180, y, 166, 19, 8, "patina", 8)
        with m.at(s * 198, 0, 0, 90 * s):
            band(m, 780, 100, 16)
    pot(m, 130, 250, 120, 24, 52, "clay")
    pot(m, 90, 280, 120, 19, 40, "clay")
    bale(m, -120, 240, 120, 80, 60, 46, "cloth", "wood")
    m.solid(0, 0, 400, 800, 40, 80)
    m.solid(115, 262, 90, 80, 60, 120)
    m.solid(-120, 240, 86, 66, 50, 120)
    return m


def bridge():
    """Pointed brick arches with tiled parapets and copper lamp domes."""
    m = Asset("Bridge", (1000, 500))
    m.box(0, 0, -22, 1000, 470, 28, "brick")
    for i in range(20):
        for j in range(6):
            m.box(-475 + i * 50, -185 + j * 74, -5, 48, 72, 10, "paving")
    for s in sides:
        y = s * 235
        for c in (-333, 0, 333):
            points = outline(250, 60, 210, c, -430)[2:]
            points = [(c + 167, -430)] + points + [(c - 167, -430)]
            for (a, e), (f, g) in zip(points, points[1:]):
                if a - f > 1:
                    low0, low1 = (-470 if abs(a - c) > 126 else e), (-470 if abs(f - c) > 126 else g)
                    if abs(a - c) > 126 or abs(f - c) > 126:
                        low0 = low1 = -470
                    m.prism([(f, low1), (a, low0), (a, -8), (f, -8)], y - 15, y + 15, "brick")
            if s < 0:
                with m.at(0, y - 15, 0):
                    m.voussoirs(c, -430, 246, 60, 208, "cap", 16, -3, 12, jambs=False)
        m.put(0, y, -8, 1000, 34, 70, "wash")
        m.put(0, y, 62, 1000, 44, 10, "cap")
        with m.at(0, y - 17 * 1, 0):
            band(m, 960, 26, 24)
        for t in sides:
            m.put(t * 474, y, 0, 52, 52, 118, "brick")
            m.dome(t * 474, y, 118, 30, 30, "copper", 8, 4)
        m.solid(0, y, 1000, 40, 100)
    m.solid(0, 0, 1000, 500, 40, -40)
    return m


# Rooms ----------------------------------------------------------------------------------------------------------------


def dado(m, h=70, arches=(), color="tile"):
    """Glazed tiling round the foot of the walls."""
    w, d = m.inner
    with back(m):
        band(m, w - 12, h + 4, 18, "cobalt", out=-6)
        n = round(w / 58)
        for i in range(n):
            m.box(-w / 2 + (i + 0.5) * w / n, -4, h / 2, w / n - 3, 5, h - 8, color)
        for x, ww, lit in arches:
            niche(m, x, 96, ww, 54, ww * 0.42, back="glass", lit=lit)


def divan(m, x, y, w, turn=0, color=OX):
    """A low cushioned bench against a wall, its back at local +Y."""
    with m.at(x, y, 0, turn):
        m.put(0, 0, 0, w, 78, 24, "wood")
        m.put(0, -2, 24, w - 6, 74, 14, color)
        for i in range(max(2, round(w / 72))):
            m.put((i + 0.5) * w / max(2, round(w / 72)) - w / 2, 28, 36, w / max(2, round(w / 72)) - 8, 20, 34, "cloth")
        block(m, w, 78, 50)


def lowtable(m, x, y, r=46):
    """A round copper tray on a folding stand, cushions about it."""
    m.drum(x, y, 0, r * 0.5, 34, "wood", 8, r * 0.4)
    m.drum(x, y, 34, r, 6, "copper", 14)
    m.drum(x, y, 40, 9, 22, "tile", 8, 5)
    for i in range(4):
        a = tau * (i + 0.5) / 4
        m.drum(x + r * 0.62 * cos(a), y + r * 0.62 * sin(a), 40, 5, 7, "linen", 6, 7)
        m.put(x + (r + 32) * cos(a), y + (r + 32) * sin(a), 0, 40, 40, 13, "cloth", rz=a)
    if m.room:
        m.solid(x, y, r * 1.8, r * 1.8, 60)


def lamps(m, x, y, z=170):
    """A hanging copper lamp, its chain running up out of sight."""
    m.drum(x, y, z, 12, 30, "light", 8, 17)
    m.drum(x, y, z + 30, 20, 14, "copper", 8, 4)
    m.drum(x, y, z - 9, 5, 9, "copper", 8, 13)
    m.put(x, y, z + 44, 2, 2, 30, "gold")
    m.light(x, y, z)


def room_house():
    m = make_room("RoomHouse", 780, 620, floor="paving", tile=52, wall="wash", trim="cap", posts=False, mat=OX)
    dado(m, 66, ((-250, 90, True), (250, 90, True)))
    rug(m, 0, 40, 330, 230, OX, "saffron", "2b5c9a")
    lowtable(m, 0, 50, 52)
    divan(m, 0, 265, 330)
    divan(m, -345, 60, 240, 90, "2b5c9a")
    bed(m, 325, 190, 0, OX, frame="wood")
    chest(m, 330, 30, -90, metal="copper")
    shelf(m, -270, 292, 130, 0, ("jars", "cloth", "jars"), rows=4)
    for i, (x, y) in enumerate(((-340, -170), (-296, -205), (-345, -230))):
        pot(m, x, y, 0, 22 - i, 48 - i * 5, "clay" if i else "tile")
    m.solid(-325, -205, 100, 110, 45)
    with m.at(330, -170):
        m.drum(0, 0, 0, 36, 60, "brick", 10, 30)
        m.drum(0, 0, 58, 18, 5, "fire", 8)
        m.drum(0, 0, 63, 24, 20, "copper", 10, 18)
        m.solid(0, 0, 76, 76, 84)
        m.light(0, -20, 80, "ff9040")
    lamps(m, 110, 20)
    m.spot("guest", -40, -120, 0)
    m.spot("keeper", 250, -170, 90)
    m.spot("table", 120, 50, 270)
    m.spot("bed", 245, 190, 90)
    m.spot("chest", 250, 30, 90)
    m.spot("bench", -250, 60, 90)
    return m


def room_shop():
    m = make_room("RoomShop", 880, 660, floor="paving", tile=52, wall="wash", trim="cap", posts=False, mat="2b5c9a")
    dado(m, 66, ((0, 110, True),))

    def ware():
        for i, x in enumerate((-120, -76, -30)):
            m.drum(x, 0, 0, 12, 16, "copper", 10, 18)
            m.drum(x, 0, 16, 18, 12, "copper", 10, 7)
        scales(m, 70, 0, 0, 1.2, "copper")
    counter(m, 0, 60, 330, 62, ware=ware)
    shelf(m, -270, 306, 230, 0, ("jars", "copper", "jars", "spice"), rows=4)
    shelf(m, 270, 306, 230, 0, ("cloth", "jars", "cloth", "copper"), rows=4)
    with side_wall(m, 1, 60):
        for i, c in enumerate((OX, "2b5c9a", "3b8a86")):
            carpet(m, -150 + i * 130, 205, 110, 150, c)
    for i in range(4):
        with m.at(-390, 120 - i * 50):
            m.drum(0, 0, 0, 20, 110 - i * 10, "cloth", 8)
    m.solid(-390, 45, 50, 210, 110)
    for i, g in enumerate(("c8432b", "e0982c", "d9c25a")):
        sack(m, -385 + i * 54, -200, 0, 1.0, "sand", open_top=g)
    for j in range(2):
        for i in range(3 - j):
            m.box(330 + i * 34 + j * 17 - 34, -190, 9 + j * 17, 30, 90, 15, "copper")
    m.solid(330, -190, 110, 95, 40)
    rug(m, 0, -90, 320, 130, OX, "saffron", "2b5c9a")
    lamps(m, 0, 0, 180)
    m.spot("keeper", 0, 170, 180)
    m.spot("guest", 0, -50, 0)
    m.spot("chest", 330, -100, 180)
    return m


def room_inn():
    m = make_room("RoomInn", 1400, 940, floor="paving", tile=64, wall="wash", trim="cap", posts=False, mat=OX)
    dado(m, 70, ((-560, 100, True), (-380, 100, False), (-200, 100, True), (560, 100, True)))
    # An open cistern in the middle cools the room.
    m.put(-140, 60, 0, 260, 200, 22, "cap")
    m.put(-140, 60, 18, 210, 150, 8, "water")
    m.drum(-140, 60, 22, 18, 26, "tile", 8, 26)
    m.solid(-140, 60, 260, 200, 60)
    counter(m, 380, 250, 360, 62, ware=lambda: [m.drum(x, 0, 0, 9, 24, "copper" if i % 2 else "tile", 8, 5) for i, x in enumerate((-140, -100, -60, 30, 90, 130))])
    shelf(m, 380, 448, 360, 0, ("jars", "copper", "jars"), rows=4)
    for x, y in ((-470, 190), (-470, -170), (-130, -230), (290, -200)):
        rug(m, x, y, 250, 220, m.rng.choice((OX, "2b5c9a", "3b8a86")), "saffron")
        lowtable(m, x, y, 48)
        lamps(m, x + 20, y + 40, 180)
    divan(m, -655, 190, 300, 90, OX)
    divan(m, -655, -190, 300, 90, "2b5c9a")
    for y in (140, -80, -300):
        bed(m, 640 - 50, y, -90, "cloth", w=90, length=190)
    noticeboard(m, -60, 456, 0, 130, papers="sand")
    for x, y in ((130, 430), (170, 400)):
        pot(m, x, y, 0, 24, 54, "clay")
    m.solid(150, 415, 90, 80, 50)
    m.spot("keeper", 380, 350, 180)
    m.spot("guest", 380, 150, 0)
    m.spot("board", -60, 360, 0)
    m.spot("table", -330, 190, 270)
    m.spot("bench", -570, -300, 270)
    m.spot("bed", 450, -80, 90)
    m.light(-140, 20, 160)
    return m


def room_hall():
    m = make_room("RoomHall", 1760, 1100, floor="paving", tile=70, wall="wash", trim="cap", posts=False, mat=INDIGO)
    dado(m, 74, ((-700, 110, True), (-500, 110, True), (500, 110, True), (700, 110, True)))
    with back(m):
        m.prism(outline(300, 130, 80), -7, 0, "tile")
        m.voussoirs(0, 0, 300, 130, 80, "copper", 16, -12, 16)
        m.emblem(0, -14, 128, HORSE, 13, INK)
        for x in (-270, 270):
            m.banner(x, 214, 100, 180, INDIGO, "copper", HORSE, INK)
    m.put(0, 440, 0, 640, 200, 16, "cap")
    m.solid(0, 440, 640, 200, 16)
    with m.at(z=16):
        chair(m, 0, 455, 0, "copper", INDIGO, 30)
        for s in sides:
            divan(m, s * 190, 455, 200, 0, INDIGO)
    # A sand ring where young riders learn, a horse standing in it.
    m.ring(0, 20, 0, 230, 20, 30, "wood", 20)
    m.drum(0, 20, 0, 222, 4, "sand", 20)
    horse(m, 20, 40, 60, "8a5a3a", "2f2320", INDIGO)
    m.solid(20, 40, 150, 130, 160)
    for s in sides:
        for y in (-300, 60, 380):
            m.put(s * 420, y, 0, 50, 50, 24, "stone")
            m.drum(s * 420, y, 24, 18, 160, "wood", 8, 14)
            m.drum(s * 420, y, 184, 14, 36, "copper", 8, 34)
            m.solid(s * 420, y, 50, 50, 220)
            lamps(m, s * 420 - s * 50, y, 150)
        rug(m, s * 640, 60, 260, 420, OX if s > 0 else "2b5c9a", "saffron", "3b8a86")
    lowtable(m, 640, 170, 50)
    lowtable(m, 640, -60, 50)
    table(m, -640, 60, 150, 260, ware=False)
    m.box(-640, 60, 82, 120, 200, 3, "sand")
    m.box(-650, 80, 84, 60, 90, 2, "tile", rz=0.4)
    # Saddles and lances.
    for i in range(3):
        with m.at(-820, 300 - i * 130, 0, 90):
            m.put(0, 0, 0, 12, 60, 76, "beam")
            m.box(0, 0, 84, 40, 64, 18, OX)
            m.box(0, 22, 98, 34, 14, 16, "copper")
            m.solid(0, 0, 50, 70, 100)
    for i in range(5):
        m.beam((820, -340 + i * 26, 0), (862, -340 + i * 26, 210), 6, "wood")
        m.beam((862, -340 + i * 26, 206), (868, -340 + i * 26, 238), 9, "copper")
    m.solid(842, -290, 60, 140, 200)
    noticeboard(m, -560, 536, 0, 160, papers="sand")
    chest(m, 800, 400, -90, metal="copper")
    shelf(m, 560, 526, 200, 0, ("scrolls", "books", "copper"), rows=4)
    m.spot("master", 0, 300, 180)
    m.spot("envoy", 0, -330, 0)
    m.spot("board", -560, 440, 0)
    m.spot("table", -510, 60, 270)
    m.spot("bench", 520, -60, 90)
    m.spot("chest", 710, 400, 90)
    m.spot("guest", 300, -260, 315)
    m.spot("keeper", 730, -290, 90)
    return m


def room_court():
    m = make_room("RoomCourt", 2150, 1450, floor="paving", tile=76, wall="wash", trim="cap", posts=False, mat=OX)
    dado(m, 78, ((-940, 120, True), (-720, 120, True), (-500, 120, False), (500, 120, False), (720, 120, True), (940, 120, True)))
    with back(m):
        m.prism(outline(420, 120, 96), -7, 0, "cobalt")
        for i in range(3):
            m.voussoirs(0, 0, 420 - i * 46, 118 - i * 12, 94 - i * 12, "copper" if i % 2 == 0 else "cap", 16, -12 - i * 2, 16)
        m.emblem(0, -20, 130, SUN, 13, INK)
        for x in (-330, 330):
            m.banner(x, 214, 110, 180, OX, "gold", SUN, INK)
    m.put(0, 580, 0, 900, 260, 18, "cap")
    m.put(0, 610, 18, 560, 200, 16, "tile")
    m.solid(0, 580, 900, 260, 18)
    m.solid(0, 610, 560, 200, 34)
    with m.at(0, 640, 34):
        m.put(0, 0, 0, 220, 110, 40, "copper")
        m.put(0, 0, 40, 200, 100, 14, OX)
        m.put(0, 44, 54, 200, 24, 56, "saffron")
        for s in sides:
            m.put(s * 104, 0, 40, 20, 110, 30, "copper")
            m.drum(s * 104, -46, 70, 12, 16, "gold", 8, 4)
        m.solid(0, 0, 230, 110, 90)
    # The Tor's charter well, open in the floor under a small copper dome.
    with m.at(0, 60):
        m.drum(0, 0, 0, 200, 18, "cap", 16)
        m.ring(0, 0, 18, 142, 30, 44, "tile", 16)
        m.drum(0, 0, 10, 128, 16, "water", 16)
        for i in range(4):
            a = tau * (i + 0.5) / 4
            m.drum(150 * cos(a), 150 * sin(a), 18, 13, 170, "copper", 8)
        m.ring(0, 0, 188, 150, 18, 14, "gold", 16)
        m.solid(0, 0, 330, 330, 80)
        m.light(0, 0, 150)
    for s in sides:
        for y in (-520, -180, 160, 500):
            m.put(s * 640, y, 0, 64, 64, 28, "stone")
            m.drum(s * 640, y, 28, 24, 150, "wash", 10, 20)
            m.drum(s * 640, y, 178, 20, 42, "tile", 10, 46)
            m.solid(s * 640, y, 64, 64, 220)
        for y in (-350, -10, 330):
            lamps(m, s * 640, y, 160)
        divan(m, s * 1030, 140, 520, -90 * s, OX if s < 0 else "2b5c9a")
        rug(m, s * 850, 140, 210, 500, OX, "saffron", "2b5c9a")
        lowtable(m, s * 850, 230, 46)
        lowtable(m, s * 850, 20, 46)
        for i in range(4):
            pot(m, s * (420 + i * 46), 670, 0, 20, 46, "clay" if i % 2 else "tile")
        m.solid(s * 490, 670, 190, 50, 50)
        for y in (-330, -470):
            bench(m, s * 380, y, 260, 180)
    rug(m, 0, -400, 220, 480, OX, "saffron", "2b5c9a")
    table(m, -340, 330, 190, 90, ware=False)
    scales(m, -370, 330, 78, 1.3, "copper")
    for i in range(3):
        m.box(-290 + i * 6, 330, 86 + i * 12, 40, 60, 11, "copper")
    noticeboard(m, 800, 712, 0, 170, papers="sand")
    chest(m, -800, 680, 0, metal="copper")
    m.spot("master", 0, 510, 180, 34)
    m.spot("envoy", 0, 270, 0)
    m.spot("keeper", -340, 420, 180)
    m.spot("board", 800, 610, 0)
    m.spot("table", -340, 250, 0)
    m.spot("bench", 380, -260, 0)
    m.spot("chest", -800, 600, 0)
    m.spot("guest", 190, -560, 0)
    return m


MAKERS = dict(House0=house0, House1=house1, House2=house2, House3=house3, House4=house4, Shop0=shop0, Shop1=shop1,
              Shop2=shop2, Inn=inn, Hall=hall, Court=court, Landmark=landmark, Tower=tower, WallTower=wall_tower,
              Gate=gate, Wall=wall, Well=well, Stall0=stall0, Stall1=stall1, Bridge=bridge, Dock=dock, Lamp=lamp,
              Fence=fence, Prop0=prop0, Prop1=prop1, Prop2=prop2, Prop3=prop3, Prop4=prop4, Prop5=prop5,
              RoomHouse=room_house, RoomShop=room_shop, RoomInn=room_inn, RoomHall=room_hall, RoomCourt=room_court)

if __name__ == "__main__":
    build("Osric", MAKERS, "d9bd8e")
