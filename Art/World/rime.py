"""Rime Crown: turf and salt-lined brick round a thaw pocket, with a tiered stave court."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import *

palette.update({name: shades.split() for name, shades in {
    "turf": "6d7c45 7a8850 87905a 626f3f 8f9660",
    "sod": "5d5238 67593c 544a33 6f6a42 5f6b3d",
    "weather": "7d7a50 6a6b46 5a6a3e",
    "shingle": "43383a 4c4040 3a3134 554746 46403f",
    "tar": "3d3230 463937 352b2a",
    "stone": "7c838b 8b9198 9aa0a4 6f767f 858a8e",
    "cap": "a9b0b5 b7bcbe 9ba3a9",
    "salt": "e4e0d8 d8d4cf ece9e2 cfd0d0",
    "brick": "b8a79b c4b5a8 ad9b91 cdc2b6",
    "wood": "7d5a42 8a6448 6f4f3b 94704f",
    "board": "9c7753 a98460 8f6c4b",
    "beam": "3f322e 483a34",
    "ice": "a9d3e6 bfe2ef 93c4dc cfeaf3",
    "bronze": "9a7440 ad8449 86643a",
    "thaw": "5a8c4c 6a9c55 7dab60 4c7c46",
    "fur": "8d7560 a68d74 6e5a4b c9b8a2",
    "cloth": "2f5d84 8c3a2e e8e2d4 5a7f96 a9843f",
    "fish": "9fb0ba b7c5cc 8798a4",
    "flower": "f3e27a fbfbf2 b79ae0",
}.items()})

BLUE, NIGHT, RED = "2f6694", "26354f", "8f3a2d"
STAR = [".....w.....", "....www....", ".w..www..w.", "..wwwwwww..", "...ww#ww...", "wwww###wwww", "...ww#ww...",
        "..wwwwwww..", ".w..www..w.", "....www....", ".....w....."]
CROWN = ["#...#...#", "#..###..#", "##.#.#.##", "####.####", "#########", ".........", "#########"]
FLAKE = ["...#...", "#.###.#", ".#.#.#.", "###.###", ".#.#.#.", "#.###.#", "...#..."]
FISH = ["...ww...", ".wwwww.w", "wkwwwwww", ".wwwww.w", "...ww..."]
MAP = ["www.www", "wbw.wbw", "wbbbbow", "wwb.bww", "wow.www"]
INK = {"w": "f2f6f8", "#": "ffd27a", "k": "26354f", "o": "8f3a2d", "b": "4f86ad"}


def boards(m, span, z, h, color, step=30, x=0):
    """Upright planking on a wall plane."""
    n = max(3, round(span / step))
    for i in range(n):
        m.box(x + (i + 0.5) * span / n - span / 2, -1 - (i % 2) * 2, z + h / 2, span / n - 1.5, 6, h, color)


def sods(m, span, z, h, x=0):
    """Turf blocks laid herringbone, the way Icelandic walls are built."""
    rows = max(2, round(h / 40))
    for j in range(rows):
        n = max(1, round(span / 70))
        for i in range(n):
            m.box(x + (i + 0.5) * span / n - span / 2, -2, z + (j + 0.5) * h / rows, span / n * 1.05, 12, h / rows * 0.62,
                  "sod" if m.rng.random() < 0.65 else "turf", ry=0.42 if j % 2 else -0.42)


def turf_roof(m, w, d, z, rise, snow=0.35, edge="beam", over=22, side=18, wall=None, tufts=10):
    """Thick turf over boards; snow keeps to the ridge where no warmth reaches."""
    top = m.gable(w, d, z, rise, "turf", over=over, side=side, wall=wall, edge=edge, thick=24, lap=5, snow=snow,
                  cap="snow" if snow else "turf", capsize=30, edgesize=15, rows=max(4, round(hypot(d / 2, rise) / 62)))
    pitch = rise / (d / 2)
    for _ in range(tufts):
        x, t = m.rng.uniform(-w / 2, w / 2), m.rng.uniform(0.15, 0.6)
        y = -(d / 2 + over) * (1 - t)
        m.box(x, y, z + rise + y * pitch + 24 * hypot(1, pitch) + 11, 8, 8, 24, "weather", ry=m.rng.uniform(-0.4, 0.4))
    return top


def horns(m, x, z, s=1.0, color="salt"):
    """Crossed bargeboards at a gable's peak, on the wall plane."""
    for i in sides:
        m.beam((x - i * 26 * s, -30, z - 26 * s), (x + i * 34 * s, -30, z + 42 * s), 9 * s, color, 7)


def dragon(m, x, y, z, s=1.0, turn=0, color="tar"):
    """A carved head rearing off a ridge end towards local -Y."""
    with m.at(x, y, z, turn):
        points = [(0, 20, 0), (0, -26, 26), (0, -44, 66), (0, -62, 92), (0, -98, 98)]
        for i, (a, b) in enumerate(zip(points, points[1:])):
            m.beam(tuple(c * s for c in a), tuple(c * s for c in b), (22 - i * 2) * s, color, (17 - i * 1.5) * s)
        m.box(0, -118 * s, 90 * s, 13 * s, 34 * s, 9 * s, color, rx=-0.25)
        m.box(0, -88 * s, 116 * s, 5 * s, 34 * s, 12 * s, "gold", rx=0.5)
        m.box(0, -50 * s, 88 * s, 5 * s, 12 * s, 26 * s, "gold", rx=0.5)


def front(m, w, d, h, rise, paint, trim="salt", door=None, windows=(), attic=True, snow=0.35, x=0, y=0, step="stone",
          flank=70, base=0, lamp=None):
    """One turf house: thick sod flanks, a stone foot, and a painted wooden gable to the street."""
    with m.at(x, y, base):
        for s in sides:
            m.put(s * (w / 2 - flank / 2 + 10), 0, 0, flank, d - 30, h - 6, "sod")
            with m.at(s * (w / 2 - flank / 2 + 10)), m.face(flank, d - 30, 0):
                sods(m, flank, 26, h - 34)
                m.stones(flank, 0, 30, "stone", 30, 1, out=8, length=1)
            with m.face(w + 20, d - 30, 1 if s > 0 else 3):
                sods(m, d - 40, 26, h - 34)
                m.stones(d - 40, 0, 30, "stone", 30, 0.8, out=8)
        inner = w - 2 * flank + 20
        m.put(0, 0, 0, inner, d - 8, h, paint)
        m.put(0, -d / 2 + 6, 0, inner + 6, 16, 22, "stone")
        with m.at(turn=90):
            top = turf_roof(m, d, w, h, rise, snow, edge=trim, wall=paint)
        with m.face(inner, d, 0):
            boards(m, inner, 22, h - 24, paint)
            m.box(0, -8, h + 4, w - 40, 10, 13, trim)
            for i in spaced(inner - 40, max(3, round(inner / 34))):
                room = rise * (1 - abs(i) / (w / 2)) - 34
                if room > 12 and not (attic and abs(i) < 30):
                    m.box(i, -3 - 12, h + 8 + room / 2, 26, 6, room, paint)
            if attic:
                m.window(0, h + rise * 0.36, min(60, w * 0.13), min(74, rise * 0.34), frame=trim, sill=trim, head=False)
            for u, ww in windows:
                m.window(u, 128, ww, 80, bars=(2 if ww > 70 else 1, 1), frame=trim, sill=trim)
            if door is not None:
                m.doorway(door, 96, 196, RED if paint != RED else NIGHT, trim, step=step, lamp=lamp)
            horns(m, 0, h + rise + 34, 0.9, trim)
        m.solid(0, 0, w + 20, d, h + rise * 0.5)
    return top


def pipe(m, x, y, z, h, r=15, hood=True):
    """A bronze vent pipe that carries the ground's warmth."""
    m.drum(x, y, z, r, h, "bronze", 8)
    for t in (0.2, 0.6):
        m.drum(x, y, z + h * t, r + 4, 8, "bronze", 8)
    if hood:
        m.drum(x, y, z + h + 12, r + 14, 13, "bronze", 8, 5)
        m.drum(x, y, z + h, r * 0.8, 14, "fire", 8)


def thawed(m, x, y, r, n=9):
    """Moss and flowers where the ground stays warm."""
    m.drum(x, y, 0, r, 5, "thaw", 11)
    for i in range(n):
        a = i * 2.4
        q = r * 0.8 * sqrt((i + 0.5) / n)
        s = m.rng.uniform(9, 17)
        m.put(x + q * cos(a), y + q * sin(a), 4, s, s, s * 0.7, "flower" if i % 3 == 0 else "thaw", rz=a)


def fishes(m, x, y, z, w, n, length=44):
    """Split fish hanging by the tail from a rail."""
    for u in spaced(w, n):
        m.box(x + u, y, z - length / 2, 13, 5, length, "fish", ry=m.rng.uniform(-0.08, 0.08))
        m.box(x + u, y, z - length - 3, 8, 5, 9, "fish")


def house0():
    """A family row: three joined gables, the largest holding the hearth room."""
    m = Asset("House0")
    front(m, 420, 700, 235, 290, RED, door=0, x=-10, lamp=1)
    front(m, 340, 620, 205, 230, "e6e0d2", trim=NIGHT, windows=((0, 100),), x=-375, y=-30)
    front(m, 320, 560, 195, 210, "c09a4e", windows=((0, 84),), x=345, y=-60)
    pipe(m, 85, 60, 330, 230)
    crate(m, -230, -385, 46, goods="fish")
    for i in range(3):
        m.box(505 - i * 6, -365 - (i % 2) * 12, 14 + i * 25, 100, 26, 24, "wood")
    return m


def house1():
    """An old longhouse, its turf running to the ground; the salt-brick front was added by a tax clerk."""
    m = Asset("House1")
    w, d = 1080, 600
    m.put(0, 0, 0, w, d, 190, "sod")
    for k in (0, 1, 3):
        with m.face(w, d, k):
            sods(m, w if k == 0 else d, 24, 166)
            m.stones(w if k == 0 else d, 0, 28, "stone", 28, 0.9, out=12)
    turf_roof(m, w, d, 190, 300, 0.4, over=40, tufts=22)
    # Brick bay with its own cross gable.
    with m.at(-150, -130):
        ww, dd = 420, 480
        m.put(0, 0, 0, ww, dd, 250, "brick")
        with m.face(ww, dd, 0):
            m.stones(ww, 0, 250, "salt", 26, 0.5, out=5, length=2.4)
            m.doorway(-95, 98, 200, NIGHT, "salt", lamp=-1)
            m.window(95, 135, 120, 92, bars=(2, 1), frame="salt", sill="salt")
            m.window(0, 315, 66, 80, arch=30, frame="salt", sill="salt")
            horns(m, 0, 480, 1, NIGHT)
        m.quoins(ww, dd, 0, 250, "salt", 40, 32)
        with m.at(turn=90):
            turf_roof(m, dd, ww, 250, 220, 0.3, wall="brick", edge=NIGHT, tufts=4)
        m.solid(0, 0, ww, dd, 350)
    for x in (230, 400):
        m.dormer(x, -270, 232, 110, 100, 200, "turf", RED, "salt")
    pipe(m, 330, 20, 440, 130)
    pipe(m, -430, 20, 440, 100, 12)
    bench(m, 300, -372, 160)
    m.solid(0, 0, w, d, 330)
    return m


def house2():
    """Ice merchant's house: two storeys of salt-lined brick with a boarded gable and a hoist."""
    m = Asset("House2")
    w, d = 640, 680
    m.put(0, 0, 0, w, d, 440, "brick")
    for k in (0, 1, 3):
        with m.face(w, d, k):
            span = w if k == 0 else d
            m.stones(span, 0, 440, "salt", 28, 0.3 if k == 0 else 0.15, length=2.4)
            m.stones(span, 0, 60, "stone", 30, 0.9, out=10)
            m.box(0, -6, 226, span + 8, 14, 14, "salt")
    m.quoins(w, d, 0, 440, "salt", 46, 34)
    with m.at(turn=90):
        turf_roof(m, d, w, 440, 330, 0.4, wall=BLUE, edge="salt", tufts=6)
    with m.face(w, d, 0):
        m.doorway(-150, 104, 205, RED, "salt", lamp=1)
        m.window(110, 135, 150, 92, bars=(3, 1), frame="salt", sill="salt", shutter=BLUE)
        for x in (-200, 0, 200):
            m.window(x, 325, 66, 92, frame="salt", sill="salt", shutter=BLUE if x else None)
        for x in spaced(420, 13):
            room = 330 * (1 - abs(x) / (w / 2)) - 60
            m.box(x, -6, 462 + room / 2, 30, 8, room, BLUE)
        m.box(0, -9, 452, w - 30, 12, 13, "salt")
        m.window(0, 545, 70, 90, frame="salt", sill="salt")
        m.box(0, -46, 672, 15, 120, 15, "wood")
        m.box(0, -96, 640, 4, 4, 60, "straw")
        m.box(0, -96, 585, 52, 40, 48, "ice")
        horns(m, 0, 805, 1.1, "salt")
    pipe(m, 190, 100, 620, 200)
    for x, z in ((230, 0), (285, 0), (256, 42)):
        m.put(x, -385, z, 52, 44, 41, "ice")
    m.solid(0, 0, w, d, 640)
    m.solid(256, -385, 110, 46, 80)
    return m


def house3():
    """A fisher's earth house, one low gable dug into its own mound, with a rack of drying cod."""
    m = Asset("House3")
    for i, (r, h) in enumerate(((400, 70), (360, 130), (310, 180))):
        m.drum(0, 60, 0, r, h, "turf" if i != 1 else "sod", 12, r - 26, squash=0.86)
    front(m, 440, 560, 200, 270, "7f8f96", trim="salt", door=60, windows=((-90, 70),), y=-60, snow=0.5, lamp=1)
    pipe(m, -100, 100, 330, 150)
    for x in (250, 400):
        m.beam((x, -330, 0), (x, -290, 170), 9, "wood")
        m.beam((x, -250, 0), (x, -290, 170), 9, "wood")
    m.box(325, -290, 168, 200, 8, 8, "wood")
    fishes(m, 325, -290, 162, 150, 7, 50)
    barrel(m, -290, -330, 24, 60, lid="fish")
    m.solid(0, 60, 560, 500, 170)
    m.solid(325, -290, 190, 70, 170)
    return m


def house4():
    """A stabbur: food store and guest loft on stone mushrooms, wider above than below."""
    m = Asset("House4")
    w, d = 560, 520
    for x in (-220, 0, 220):
        for y in (-200, 200):
            m.drum(x, y, 0, 36, 50, "stone", 8, 28)
            m.drum(x, y, 50, 46, 14, "cap", 8)
    m.put(0, 0, 64, w, d, 18, "beam")
    m.put(0, 0, 82, w, d, 200, "wood")
    for k in (0, 1, 3):
        with m.face(w, d, k, 82):
            for i in range(7):
                m.box(0, -3, 14 + i * 29, (w if k == 0 else d) + 34, 14, 25, "wood")
    for s in sides:
        for t in sides:
            m.put(s * (w / 2 + 6), t * (d / 2 + 6), 82, 26, 26, 200, "beam")
    ww, dd = w + 170, d + 150
    m.put(0, 0, 282, ww, dd, 18, "beam")
    m.put(0, 0, 300, ww - 10, dd - 10, 190, RED)
    for k in (0, 1, 3):
        with m.face(ww, dd, k):
            span = ww if k == 0 else dd
            boards(m, span, 300, 180, RED, 36)
            m.box(0, -8, 480, span + 10, 12, 14, "salt")
            for x in spaced(span - 14, 4):
                m.box(x, -9, 392, 15, 12, 186, "salt")
    turf_roof(m, ww, dd, 490, 270, 0.42, edge="salt", wall=RED, over=30, tufts=14)
    with m.face(ww, dd, 0):
        for x in (-230, 0, 230):
            m.window(x, 385, 76, 80, frame="salt", sill="salt", lit=x != 230)
    with m.face(w, d, 0, 82):
        m.doorway(0, 100, 176, NIGHT, "salt", step=None, main=False)
        m.lantern(100, -30, 120, hook=True)
    m.stairs(0, -d / 2 - 150, 150, 4, 20, 34, "cap")
    m.enter(0, -d / 2 - 190)
    for x in (-250, 250):
        m.put(x, -d / 2 - 44, 64, 22, 22, 226, "beam")
    barrel(m, 215, -d / 2 - 70, 26, 66)
    m.solid(0, 0, w + 40, d + 30, 500)
    return m


def counterfront(m, x, w, d, goods, cloth, z=0):
    """An open hatch with a goods board under a hide awning."""
    with m.at(x, 0, 0), m.face(0.1, d, 0):
        m.box(0, -3, 140, w, 6, 120, "black")
        for s in sides:
            m.box(s * (w / 2 + 7), -8, 128, 14, 18, 166, "salt")
        m.box(0, -8, 206, w + 28, 18, 14, "salt")
        m.box(0, -36, 74, w + 10, 74, 9, "board")
        for u in spaced(w - 30, 3):
            m.beam((u, -2, 40), (u, -62, 68), 8, "beam")
        m.awning(0, 232, w + 50, 92, cloth, n=max(4, round(w / 60)))
        goods(m)
        m.light(0, -60, 180)


def shop0():
    """Fish and ice: cod on the board, blocks sweating on the step, a fish sign."""
    m = Asset("Shop0")
    front(m, 620, 640, 260, 300, "5a7f96", door=-190, windows=(), lamp=-1)

    def goods(m):
        for i in range(8):
            m.box(-118 + i * 34, -38, 84, 20, 60, 10, "fish", rz=0.15 * (-1) ** i)
        for i in range(3):
            m.box(-90 + i * 88, -8, 92, 50, 26, 26, "ice")
        fishes(m, 0, -6, 196, 220, 8, 36)
    counterfront(m, 85, 270, 640, goods, ("e6e0d2", BLUE))
    with m.face(620, 640, 0):
        m.sign(-60, 268, NIGHT, FISH, INK, 70, 60)
    pipe(m, 150, 120, 380, 180)
    for x, y, z in ((330, -380, 0), (386, -376, 0), (356, -380, 44), (338, -430, 0)):
        m.put(x, y, z, 50, 46, 43, "ice")
    barrel(m, -340, -350, 26, 68, lid="fish")
    m.solid(85, -360, 280, 76, 100)
    m.solid(356, -395, 110, 90, 86)
    return m


def shop1():
    """The surveyors' map shop: charts pinned under the eave, a brass instrument over the door."""
    m = Asset("Shop1")
    w, d = 760, 560
    m.put(0, 0, 0, w, d, 270, "brick")
    for k in (0, 1, 3):
        with m.face(w, d, k):
            m.stones(w if k == 0 else d, 0, 270, "salt", 28, 0.3, length=2.4)
            m.stones(w if k == 0 else d, 0, 34, "stone", 32, 0.9, out=9)
    m.quoins(w, d, 0, 270, "salt", 44, 34)
    turf_roof(m, w, d, 270, 280, 0.42, wall="brick", edge="salt", tufts=14)

    def goods(m):
        for i in range(5):
            m.box(-130 + i * 65, -38, 80, 52, 54, 3, "salt", rz=0.1 * (-1) ** i)
            m.box(-130 + i * 65, -38, 82, 30, 30, 2, BLUE if i % 2 else "a9843f", rz=0.4)
        for i in range(4):
            m.box(-100 + i * 68, -12, 92, 48, 9, 9, "salt")
        for x in (-105, -35, 35, 105):
            m.box(x, -8, 158, 60, 3, 62, "salt")
            m.box(x, -10, 158 + 6, 34, 2, 26, "5a7f96", ry=0.3)
    counterfront(m, 120, 340, d, goods, (BLUE, "e6e0d2"))
    with m.face(w, d, 0):
        m.doorway(-215, 100, 200, NIGHT, "salt", lamp=-1)
        m.sign(-95, 262, BLUE, MAP, INK, 74, 60)
    with m.at(120, -40, 0):
        m.put(0, 0, 440, 150, 150, 130, "salt")
        m.put(0, 0, 570, 190, 190, 14, "wood")
        m.dome(0, 0, 584, 86, 78, "bronze", 10, 4, finial="gold")
        m.beam((0, -40, 610), (0, -170, 690), 24, "brass")
        m.beam((0, -160, 684), (0, -184, 698), 32, "gold")
    pipe(m, -260, 60, 440, 130)
    m.solid(0, 0, w, d, 420)
    m.solid(120, -d / 2 - 36, 350, 76, 100)
    return m


def shop2():
    """Furrier and lamp-oil seller, under a long porch hung with pelts."""
    m = Asset("Shop2")
    front(m, 460, 600, 240, 280, "c09a4e", door=0, x=-250, lamp=-1)
    front(m, 460, 600, 240, 280, RED, x=215, windows=())
    with m.at(215, -300, 0):
        m.lean(470, -150, 214, 6, 262, "turf", rows=3, cols=4, thick=18, snow=0.5)
        for s in sides:
            m.put(s * 215, -138, 0, 15, 15, 206, "beam")
        m.box(0, -138, 204, 450, 14, 14, "beam")
        for i, c in enumerate(("fur", "fur", "c9b8a2", "fur", "6e5a4b")):
            m.box(-165 + i * 82, -130, 158, 56, 8, 76, c)
            for s in sides:
                m.box(-165 + i * 82 + s * 25, -130, 112, 14, 8, 26, c)
        m.put(0, -46, 0, 380, 70, 80, "wood")
        m.put(0, -46, 80, 396, 86, 8, "board")
        for i in range(6):
            m.drum(-150 + i * 60, -52, 88, 13, 22, "bronze" if i % 2 else "glass", 8, 9)
            m.drum(-150 + i * 60, -52, 110, 4, 8, "fire", 6)
        m.solid(0, -46, 396, 86, 90)
        m.light(0, -90, 170)
    with m.at(-250, -300, 0):
        m.sign(120, 236, NIGHT, FLAKE, INK, 66, 54)
    for x, y in ((470, -420), (425, -455)):
        barrel(m, x, y, 26, 66, color="tar", lid="bronze")
    pipe(m, 300, 90, 380, 170)
    return m


def inn():
    """The Warm Quay: five joined gables behind one porch, a steaming bath house at the end."""
    m = Asset("Inn")
    for i, (paint, ww, h, rise) in enumerate(((BLUE, 340, 250, 230), ("e6e0d2", 360, 280, 260), (RED, 460, 330, 330),
                                              ("c09a4e", 360, 280, 260))):
        x = (-560, -205, 210, 625)[i]
        front(m, ww, 760, h, rise, paint, trim="salt" if paint != "e6e0d2" else NIGHT,
              windows=((0, 120),) if i != 2 else ((-120, 70), (120, 70)), door=0 if i == 2 else None, x=x, snow=0.4)
    with m.at(210, -380, 0):
        m.lean(420, -170, 236, 10, 300, "turf", rows=3, cols=4, thick=18, snow=0.4)
        for s in sides:
            m.put(s * 185, -156, 0, 20, 20, 228, "beam")
            dragon(m, s * 185, -166, 236, 0.55)
            m.lantern(s * 130, -160, 178)
        with m.at(0, -172, 0):
            m.box(0, -4, 262, 230, 10, 56, NIGHT)
            m.emblem(-62, -11, 262, FLAKE, 6.6, INK)
            m.emblem(0, -11, 262, CROWN, 6, INK)
            m.emblem(62, -11, 262, FLAKE, 6.6, INK)
    # The bath: a round salt-brick pool room with a bronze lantern roof.
    with m.at(-930, -110, 0):
        m.drum(0, 0, 0, 215, 215, "brick", 14)
        m.ring(0, 0, 0, 214, 14, 40, "stone", 18)
        m.ring(0, 0, 60, 214, 10, 26, "salt", 18)
        m.ring(0, 0, 118, 214, 10, 26, "salt", 18, start=0.17)
        m.ring(0, 0, 196, 216, 26, 20, "salt", 18)
        m.shell(0, 0, 216, 246, 170, "turf", [(1, 0), (0.72, 0.42), (0.36, 0.8)], 14, thick=18)
        m.drum(0, 0, 350, 92, 46, "fire", 10)
        for i in range(10):
            a = tau * i / 10
            m.put(90 * cos(a), 90 * sin(a), 344, 12, 12, 60, "bronze", rz=a)
        m.dome(0, 0, 400, 118, 74, "bronze", 10, 4)
        with m.at(0, -212, 0):
            m.window(-0.1, 140, 80, 70, arch=30, frame="salt", sill="salt")
        m.solid(0, 0, 420, 420, 380)
        m.light(0, -120, 380, "ff9a4a")
    thawed(m, -860, -385, 60)
    thawed(m, -990, -370, 44)
    for x in (-380, 440):
        table(m, x, -480, 150, 64)
        m.solid(x, -480, 150, 64, 76)
        stool(m, x - 50, -540)
        stool(m, x + 45, -540)
    pipe(m, -100, 80, 420, 230)
    pipe(m, 520, 80, 420, 230)
    m.stairs(210, -625, 240, 1, 9, 70, "cap")
    return m


def hall():
    """White Survey: a log hall with an observatory turret, star banners and a vault porch."""
    m = Asset("Hall")
    w, d = 2100, 1080
    m.put(0, 0, 0, w + 40, d + 40, 90, "stone")
    for k in (0, 1, 3):
        with m.face(w + 40, d + 40, k):
            m.stones(w if k == 0 else d, 0, 90, "stone", 45, 0.75)
    m.put(0, 0, 90, w, d, 330, "tar")
    for k in (0, 1, 3):
        with m.face(w, d, k):
            span = w if k == 0 else d
            for i in range(9):
                m.box(0, -5, 108 + i * 36, span + 50, 18, 31, "wood")
            for x in spaced(span - 20, 7 if k == 0 else 4):
                m.box(x, -14, 255, 30, 26, 330, "tar")
    turf_roof(m, w, d, 420, 470, 0.36, over=36, side=50, edge="salt", wall="tar", tufts=46)
    for s in sides:
        dragon(m, s * (w / 2 + 40), 0, 900, 1.5, 90 * s)
    with m.face(w, d + 26, 0):
        for s in sides:
            for x in (420, 700, 960):
                m.window(s * x, 250, 110, 130, bars=(2, 2), frame="salt", sill="salt")
            for x in (560, 830):
                m.banner(s * x, 396, 92, 230, BLUE, "salt", STAR, INK, y=-22)
    # The vault porch, brick and salt with a stepped gable.
    with m.at(0, -d / 2 - 110, 0):
        ww, dd = 560, 380
        for s in sides:
            m.put(s * 215, 0, 0, 130, dd, 400, "brick")
            with m.at(s * 215), m.face(130, dd, 0):
                m.stones(130, 0, 400, "salt", 32, 0.45)
            with m.face(ww, dd, 1 if s > 0 else 3):
                m.stones(dd, 0, 400, "salt", 32, 0.3)
            m.solid(s * 215, 0, 130, dd, 400)
            m.lantern(s * 215, -dd / 2 - 24, 215, hook=True)
        m.quoins(ww, dd, 0, 400, "salt", 48, 40)
        with m.face(ww, dd, 0):
            m.voussoirs(0, 0, 288, 200, 144, "salt", 28, 6, 40)
            for i in range(6):
                u = -120 + i * 48
                low = 200 + 144 * sqrt(max(0, 1 - (u / 150) ** 2))
                m.put(u, 60, low, 48, 120, 402 - low, "brick")
        m.put(0, 0, 400, ww + 20, dd + 20, 16, "salt")
        with m.at(0, 60, 0), m.at(turn=90):
            turf_roof(m, dd + 160, ww, 416, 300, 0.35, edge="salt", wall="brick", tufts=6)
        with m.face(ww, dd, 0):
            m.box(0, -16, 505, 190, 18, 176, BLUE)
            for s in sides:
                m.box(s * 98, -18, 505, 10, 22, 190, "salt")
                m.box(0, -18, 505 + s * 92, 206, 22, 10, "salt")
            m.emblem(0, -28, 505, STAR, 14, INK)
        dragon(m, 0, -dd / 2 - 20, 740, 1.2)
    with m.face(w, d, 0):
        m.doorway(0, 210, 240, BLUE, "salt", double=True, main=False, z=0, step=None, glass=True)
    m.stairs(0, -d / 2 - 370, 300, 2, 9, 34, "cap")
    m.enter(0, -d / 2 - 410)
    # The observatory.
    with m.at(560, 60, 0):
        m.put(0, 0, 700, 380, 380, 300, "salt")
        for k in (0, 1, 3):
            with m.face(380, 380, k):
                m.stones(380, 700, 300, "brick", 34, 0.35)
                m.window(0, 880, 120, 120, bars=(2, 1), frame="tar", sill="tar")
        m.quoins(380, 380, 700, 300, "stone", 44, 34)
        m.put(0, 0, 1000, 450, 450, 22, "wood")
        for k in range(4):
            with m.face(440, 440, k):
                for x in spaced(420, 6):
                    m.put(x, 8, 1022, 10, 10, 50, "beam")
                m.box(0, 8, 1074, 440, 12, 9, "salt")
        m.drum(0, 0, 1022, 150, 60, "wood", 12)
        m.dome(0, 0, 1082, 158, 150, "bronze", 12, 5, ribs="gold", ribsize=7)
        m.beam((0, -70, 1130), (0, -290, 1260), 44, "brass")
        m.beam((0, -270, 1248), (0, -320, 1278), 58, "gold")
    for x in (-760, -480):
        pipe(m, x, 90, 760, 230, 22)
    m.solid(0, 0, w + 30, d + 30, 600)
    return m


def tier(m, w, d, z, h, windows=0, gap=54):
    """One storey of the stave court: upright staves, corner columns, carved rail."""
    m.put(0, 0, z, w, d, h, "tar")
    for k in (0, 1, 3):
        with m.face(w, d, k, z):
            span = w if k % 2 == 0 else d
            n = round(span / (gap if k == 0 else gap * 3))
            for x in spaced(span - 24, n):
                m.box(x, -4, h / 2, 13, 9, h, "wood" if k == 0 else "tar")
            m.box(0, -7, h - 12, span + 10, 14, 22, "beam")
            for x in spaced(span - 20, 2):
                m.box(x, -4, h / 2, 34, 26, h, "beam")
            for x in spaced(span * 0.72, windows):
                m.window(x, h * 0.52, 54, h * 0.42, frame="gold", sill="beam", arch=22, bars=(1, 1))


def court():
    """The Crown's stave court: gallery, aisles, nave and spire, each roof rising out of the last."""
    m = Asset("Court")
    m.put(0, 0, 0, 2900, 2500, 100, "brick")
    for k in (0, 1, 3):
        with m.face(2900, 2500, k):
            m.stones(2900 if k == 0 else 2500, 0, 100, "salt", 34, 0.5, length=2.6)
            m.box(0, -4, 104, (2900 if k == 0 else 2500) + 20, 30, 14, "cap")
    m.quoins(2900, 2500, 0, 100, "stone", 80, 34)
    with m.at(0, 40, 0):
        # The open gallery round the foot.
        w, d = 2300, 2000
        m.put(0, 0, 100, w - 260, d - 260, 230, "tar")
        for k in (0, 1, 3):
            with m.face(w, d, k, 100):
                span = w if k == 0 else d
                m.box(0, 8, 46, span, 16, 92, "wood")
                m.box(0, 4, 96, span + 6, 26, 12, "beam")
                for x in spaced(span - 24, 15 if k == 0 else 9):
                    m.put(x, 8, 100, 20, 20, 140, "beam")
                m.box(0, 8, 236, span + 6, 26, 20, "beam")
                if k == 0:
                    for x in spaced(span - 24 - 160, 14):
                        m.box(x, 6, 214, 100, 12, 26, "wood")
        m.skirt(w + 90, d + 90, 338, 1690, 1390, 590, "shingle", snow=0.42, cols=15, rows=6)
        tier(m, 1640, 1340, 560, 210, windows=9)
        m.skirt(1790, 1490, 762, 1080, 780, 1010, "shingle", snow=0.42, cols=12, rows=6)
        tier(m, 1000, 860, 980, 240, windows=5)
        with m.at(turn=90):
            m.gable(860, 1000, 1215, 620, "shingle", over=44, side=50, wall="tar", edge="gold", snow=0.35, cols=7, rows=10,
                    cap="gold")
        with m.face(1000, 860, 0):
            for x in spaced(780, 15):
                room = 600 * (1 - abs(x) / 500) - 60
                m.box(x, -4, 1230 + room / 2, 14, 9, room, "wood")
            m.window(0, 1390, 120, 130, arch=60, frame="gold", bars=(2, 1))
        dragon(m, 0, -470, 1840, 2.4)
        dragon(m, 0, 470, 1840, 2.4, 180)
        # Cross gables over the aisles.
        for s in sides:
            with m.at(s * 780, 0, 0):
                m.gable(520, 520, 770, 330, "shingle", over=34, side=30, wall="tar", edge="gold", snow=0.35, rows=5, cols=4)
                dragon(m, s * 300, 0, 1110, 1.5, 90 * s)
        # The ridge turret in three shrinking stages.
        z = 1700
        for size, h in ((330, 250), (230, 190), (140, 150)):
            m.put(0, 0, z, size, size, h, "tar")
            for k in (0, 1, 3):
                with m.face(size, size, k, z):
                    for x in spaced(size - 14, 5):
                        m.box(x, -3, h / 2, 13, 8, h, "beam")
                    m.box(0, -2, h * 0.62, size * 0.5, 4, h * 0.36, "light")
                    m.box(0, -5, h * 0.62, 7, 6, h * 0.36, "beam")
            m.skirt(size + 130, size + 130, z + h - 26, size * 0.62, size * 0.62, z + h + 90, "shingle", cols=4, rows=3, snow=0.4)
            z += h + 40
        m.cone(0, 0, z - 10, 120, 420, "shingle", 8, 7, finial=None)
        m.finial(0, 0, z + 400, "gold", 2.4)
        # The royal porch.
        with m.at(0, -d / 2 - 90, 100):
            ww, dd = 560, 420
            for s in sides:
                m.put(s * 235, 0, 0, 70, dd, 300, "tar")
                with m.at(s * 235), m.face(70, dd, 0):
                    # Interlaced serpents, simplified to a running braid.
                    for i in range(9):
                        for t in sides:
                            m.box(t * 13, -4, 24 + i * 30, 12, 8, 34, "gold", ry=0.6 * t * (-1) ** i)
                m.solid(s * 235, 0, 70, dd, 300)
                m.lantern(s * 235, -dd / 2 - 26, 200, hook=True)
            m.box(0, -dd / 2 + 24, 292, ww, 48, 40, "beam")
            with m.at(0, 80, 0), m.at(turn=90):
                m.gable(dd + 200, ww, 310, 340, "shingle", over=44, side=40, wall="tar", edge="gold", snow=0.35, rows=7, cols=7)
            with m.face(ww, dd, 0):
                m.box(0, -8, 395, 160, 12, 124, NIGHT)
                m.emblem(0, -17, 395, CROWN, 15, INK)
            dragon(m, 0, -dd / 2 - 40, 650, 1.8)
        with m.at(0, 130, 0), m.face(0.1, d, 0, 100):
            m.doorway(0, 230, 260, RED, "gold", double=True, main=False, step=None)
    for s in sides:
        with m.at(s * 760, -970, 100):
            m.banner(0, 232, 96, 190, NIGHT, "gold", FLAKE, INK, y=-26)
        with m.at(s * 1180, -1050, 114):
            m.drum(0, 0, 0, 60, 34, "stone", 8)
            m.drum(0, 0, 34, 20, 90, "bronze", 8)
            m.drum(0, 0, 124, 34, 34, "bronze", 10, 74)
            fire(m, 0, 0, 158, 1.5)
            m.light(0, -30, 210, "ff9040")
        thawed(m, s * 1100, -1330, 80)
        m.solid(s * 875, 0, 1150, 2500, 100)
    m.stairs(0, -1500, 620, 6, 17, 42, "cap", cheeks="stone")
    m.enter(0, -1545)
    m.solid(0, 160, 620, 2180, 100)
    m.solid(0, 40, 2300, 2000, 1200)
    return m


def landmark():
    """The Great Thaw: a bronze blossom vent in a ring of green, ice shut out beyond its kerb."""
    m = Asset("Landmark")
    for i in range(18):
        a = tau * i / 18
        r = 500 + 26 * (i % 2)
        s = m.rng.uniform(70, 130)
        m.put(r * cos(a), r * sin(a), 0, 90, 100, s * 0.55, "snow", rz=a)
        if i % 3 == 0:
            m.put(r * cos(a), r * sin(a), 0, 44, 50, s, "ice", rz=a + 0.4)
    m.drum(0, 0, 0, 470, 14, "stone", 18)
    m.drum(0, 0, 14, 430, 6, "thaw", 18)
    m.ring(0, 0, 0, 450, 44, 34, "cap", 24)
    for i in range(46):
        a, q = i * 2.4, 170 + 245 * sqrt((i + 0.5) / 46)
        s = m.rng.uniform(16, 34)
        m.put(q * cos(a), q * sin(a), 18, s, s, s * 0.6, "flower" if i % 4 == 0 else "thaw", rz=a)
    m.drum(0, 0, 14, 190, 40, "stone", 12)
    m.drum(0, 0, 54, 160, 6, "water", 12)
    m.ring(0, 0, 54, 172, 26, 16, "cap", 12)
    # Petals of bronze opening round the vent throat.
    m.drum(0, 0, 54, 74, 200, "bronze", 12, 56)
    m.drum(0, 0, 250, 62, 18, "gold", 12)
    for ring, (n, r0, r1, z0, z1, wide) in enumerate(((8, 60, 190, 230, 380, 78), (8, 50, 130, 250, 500, 66), (6, 40, 74, 260, 590, 52))):
        for i in range(n):
            a = tau * (i + 0.5 * (ring % 2)) / n
            with m.at(turn=a * 180 / pi):
                for t in range(3):
                    u, v = t / 3, (t + 1) / 3
                    p = [(0, -(r0 + (r1 - r0) * k ** 1.6), z0 + (z1 - z0) * k ** 0.7) for k in (u, v)]
                    s0, s1 = (wide * (1 - abs(k - 0.45) * 1.1) for k in (u, v))
                    m.panel([(-s0 / 2, p[0][1], p[0][2]), (-s1 / 2, p[1][1], p[1][2]), (s1 / 2, p[1][1], p[1][2]),
                             (s0 / 2, p[0][1], p[0][2])], 9, "bronze")
                m.beam((0, -r0 - 4, z0), (0, -r1 - 4, z1), 6, "gold")
    m.drum(0, 0, 268, 44, 60, "fire", 8, 20)
    m.light(0, -60, 420, "ffa050")
    for i in range(4):
        a = tau * (i + 0.5) / 4
        with m.at(turn=a * 180 / pi):
            m.beam((0, -70, 90), (0, -330, 26), 30, "bronze")
            m.put(0, -330, 14, 48, 48, 26, "bronze")
            bench(m, 0, -385, 150, color="wood")
    m.solid(0, 0, 340, 340, 300)
    return m


def tower():
    """Signal tower on the ice divide: salt brick, a bell stage and a fire basket."""
    m = Asset("Tower")
    s = 420
    m.put(0, 0, 0, s + 50, s + 50, 60, "stone")
    m.put(0, 0, 60, s, s, 640, "brick")
    for k in (0, 1, 3):
        with m.face(s + 50, s + 50, k):
            m.stones(s, 0, 60, "stone", 30, 0.8)
        with m.face(s, s, k):
            m.stones(s, 60, 640, "salt", 34, 0.4 if k == 0 else 0.2)
            m.box(0, -5, 380, s + 14, 18, 18, "salt")
    m.quoins(s, s, 60, 640, "salt", 50, 36)
    m.put(0, 0, 700, 560, 560, 20, "wood")
    for i in sides:
        for j in sides:
            m.put(i * 190, j * 190, 720, 30, 30, 230, "beam")
    for k in range(4):
        with m.face(550, 550, k, 720):
            for x in spaced(520, 9 if k == 0 else 5):
                m.put(x, 8, 0, 10, 10, 64, "beam")
            m.box(0, 8, 68, 550, 14, 12, "wood")
    m.drum(0, 0, 800, 74, 84, "bronze", 10, 40)
    m.put(0, 0, 880, 16, 16, 70, "iron")
    m.box(0, 0, 940, 410, 24, 22, "beam")
    m.skirt(620, 620, 950, 170, 170, 1150, "shingle", snow=0.45, cols=6)
    m.put(0, 0, 1130, 120, 120, 90, "tar")
    m.put(0, 0, 1220, 190, 190, 16, "bronze")
    fire(m, 0, 0, 1236, 1.9)
    m.light(0, -60, 1290, "ff9040")
    with m.face(s, s, 0):
        m.doorway(0, 100, 200, RED, "salt", arch=40, lamp=1)
        for z in (340, 540):
            m.window(0, z, 44, 90, arch=24, frame="salt", sill="salt")
        m.banner(-120, 660, 72, 190, NIGHT, "gold", CROWN, INK)
        m.banner(120, 660, 72, 190, NIGHT, "gold", CROWN, INK)
    m.solid(0, 0, s + 50, s + 50, 900)
    return m


def bank(m, w, d, h):
    """A turf rampart on a stone foot."""
    m.prism([(-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h)], -d / 2, d / 2, "sod")
    for j in range(5):
        for i in range(11):
            m.box(-w / 2 + (i + 0.5) * w / 11, -d / 2 + 4, 46 + (j + 0.5) * (h - 46) / 5, w / 11 - 1, 26, (h - 46) / 5 - 2,
                  "sod" if m.rng.random() < 0.55 else "turf")
    with m.at(0, -d / 2, 0):
        m.stones(w, 0, 46, "stone", 46, 0.95, out=26)
    for i in range(9):
        m.put(-w / 2 + (i + 0.5) * w / 9, 0, h, w / 9 + 1, d + 20, m.rng.uniform(10, 22), "turf")


def wall():
    m = Asset("Wall", (800, 260))
    bank(m, 800, 200, 330)
    for i in range(17):
        h = m.rng.uniform(150, 180)
        x = -400 + (i + 0.5) * 800 / 17
        m.put(x, -40, 330, 43, 34, h, "wood")
        m.box(x, -40, 330 + h + 4, 26, 24, 20, "snow")
    for z in (380, 460):
        m.box(0, -62, z, 800, 12, 18, "beam")
    for i in range(7):
        m.put(-340 + i * 113, 40, 340, m.rng.uniform(60, 116), 110, m.rng.uniform(12, 24), "snow")
    m.solid(0, 0, 800, 230, 480)
    return m


def wall_tower():
    m = Asset("WallTower")
    m.drum(0, 0, 0, 290, 60, "stone", 14)
    m.drum(0, 0, 60, 270, 420, "sod", 14, 250)
    for j in range(7):
        m.ring(0, 0, 60 + j * 60, 268 - j * 3, 18, 57, "sod" if j % 2 else "turf", 16, start=j * 0.2)
    m.ring(0, 0, 0, 286, 26, 58, "stone", 18)
    m.drum(0, 0, 480, 300, 18, "wood", 14)
    m.drum(0, 0, 498, 200, 150, "tar", 12)
    m.ring(0, 0, 498, 280, 18, 66, "wood", 20)
    for i in range(12):
        a = tau * i / 12
        m.put(204 * cos(a), 204 * sin(a), 498, 14, 26, 150, "beam", rz=a)
    with m.at(0, -200, 0):
        m.window(0, 590, 90, 64, frame="salt", sill="salt")
    m.cone(0, 0, 640, 300, 330, "shingle", 12, 7, finial="gold")
    for i in range(12):
        a, b = tau * i / 12, tau * (i + 1) / 12
        t = m.rng.uniform(0.35, 0.65)
        m.panel([(306 * t * cos(a), 306 * t * sin(a), 660 + 330 * (1 - t)), (306 * t * cos(b), 306 * t * sin(b), 660 + 330 * (1 - t)),
                 (8 * cos(b), 8 * sin(b), 984), (8 * cos(a), 8 * sin(a), 984)], 9, "snow")
    with m.at(0, -272, 0):
        m.banner(0, 440, 100, 260, NIGHT, "gold", CROWN, INK, y=-20)
    m.solid(0, 0, 540, 540, 600)
    return m


def gate():
    m = Asset("Gate", (800, 480))
    for s in sides:
        with m.at(s * 300):
            bank(m, 200, 340, 330)
            m.solid(0, 0, 200, 400, 500)
        for y in (-190, 0, 190):
            m.put(s * 192, y, 0, 40, 40, 430, "tar")
        m.put(s * 192, 0, 0, 24, 380, 330, "wood")
        with m.at(s * 192, -214, 0):
            for i in range(11):
                for t in sides:
                    m.box(t * 9, -2, 60 + i * 32, 10, 8, 36, "gold", ry=0.6 * t * (-1) ** i)
        m.lantern(s * 250, -236, 230)
    m.box(0, -190, 420, 470, 46, 40, "beam")
    m.box(0, 190, 420, 470, 46, 40, "beam")
    m.put(0, 0, 440, 800, 460, 20, "wood")
    m.put(0, 0, 460, 700, 380, 190, "tar")
    with m.face(700, 380, 0, 460):
        for x in spaced(670, 16):
            m.box(x, -4, 95, 14, 10, 190, "wood")
        for x in (-250, -150, 150, 250):
            m.window(x, 92, 54, 74, frame="gold", sill="beam")
        m.box(0, -12, 95, 130, 12, 130, NIGHT)
        m.emblem(0, -20, 95, CROWN, 12, INK)
    m.skirt(800, 480, 640, 420, 190, 790, "shingle", snow=0.4, cols=9)
    with m.at(0, 0, 0):
        m.gable(420, 200, 780, 170, "shingle", over=30, side=20, wall="tar", edge="gold", snow=0.5, rows=4, cols=5)
    for s in sides:
        dragon(m, s * 230, 0, 950, 1.2, 90 * s)
    return m


def well():
    """A stone-rimmed hot pool, sheltered by a small stave roof."""
    m = Asset("Well")
    m.drum(0, 0, 0, 230, 8, "thaw", 14)
    for i in range(14):
        a = tau * i / 14
        s = m.rng.uniform(44, 62)
        m.put(170 * cos(a), 170 * sin(a), 0, s, s * 1.3, m.rng.uniform(26, 48), "stone", rz=a + m.rng.uniform(-0.2, 0.2))
        if i % 3 == 0:
            m.put(208 * cos(a), 208 * sin(a), 6, 20, 20, 14, "flower", rz=a)
    m.drum(0, 0, 8, 150, 12, "3f9aa8", 14)
    m.drum(0, 0, 20, 104, 2, "62b9bd", 12)
    for x in (-86, 86):
        m.put(x, 120, 0, 18, 18, 230, "beam")
        m.beam((x, 116, 150), (x, 20, 226), 10, "beam")
    m.lean(260, -10, 220, 190, 280, "shingle", rows=4, cols=4, snow=0.55)
    dragon(m, 0, 0, 236, 0.7)
    pipe(m, 190, 60, 0, 90, 13)
    m.drum(-196, -80, 0, 18, 30, "wood", 8, 20)
    m.solid(0, 0, 330, 330, 60)
    return m


def hide_roof(m):
    """Stitched hides over poles, snow caught along the back."""
    for i, c in enumerate(("fur", "c9b8a2", "fur", "a68d74")):
        u = -123 + i * 82
        m.panel([(u - 41, -110, 188), (u + 41, -110, 188), (u + 41, 10, 262), (u - 41, 10, 262)], 6, c)
        m.panel([(u - 41, 10, 262), (u + 41, 10, 262), (u + 41, 100, 222), (u - 41, 100, 222)], 6, c)
        m.box(u, -110, 178 - (i % 2) * 6, 74, 4, 22, c)
    m.snowcap((-164, -110, 192), (164, -110, 192), (164, 10, 262), (-164, 10, 262), 0.45, step=40)
    for s in sides:
        m.beam((s * 150, -118, 190), (s * 150, 24, 282), 9, "beam")


def stall0():
    def goods(m):
        for i in range(9):
            m.box(-116 + i * 29, -46, 87, 17, 62, 9, "fish", rz=0.14 * (-1) ** i)
        for i in range(4):
            m.box(-90 + i * 60, -4, 95, 42, 26, 26, "ice")
        fishes(m, -20, -90, 176, 190, 7, 38)
        barrel(m, -120, -112, 22, 50, lid="fish")
    return make_stall("Stall0", goods, roof=hide_roof)


def stall1():
    def goods(m):
        for i in range(5):
            m.box(-112 + i * 56, -40, 92, 46, 66, 20, "fur")
            m.box(-112 + i * 56, -36, 108, 40, 52, 12, "fur")
        for i in range(4):
            m.drum(-84 + i * 56, -78, 82, 9, 20, "bronze", 8, 6)
        basket(m, 100, -112, 0, 24, "2f2a2c")
        basket(m, -100, -114, 0, 24, "2f2a2c")
    return make_stall("Stall1", goods, (NIGHT, "e6e0d2"))


def lamp():
    """Oil lamp in a hollowed salt block."""
    m = Asset("Lamp")
    m.put(0, 0, 0, 50, 50, 26, "stone")
    m.put(0, 0, 26, 18, 18, 170, "tar")
    m.put(0, 0, 196, 46, 46, 10, "beam")
    m.put(0, 0, 206, 30, 30, 42, "light")
    for i in sides:
        for j in sides:
            m.put(i * 17, j * 17, 206, 10, 10, 44, "salt")
    m.put(0, 0, 250, 52, 52, 10, "tar")
    m.put(0, 0, 260, 44, 44, 12, "snow")
    m.light(0, -30, 228)
    for s in sides:
        m.beam((s * 8, 0, 150), (s * 26, 0, 196), 7, "gold")
    m.solid(0, 0, 44, 44, 260)
    return m


def fence():
    m = Asset("Fence", (400, 60))
    for i in range(8):
        for j in range(2):
            m.put(-175 + i * 50 + j * 10 * (1 if i < 7 else -1), 0, j * 27, 47, 46 - j * 6, 26, "stone")
    for i in range(8):
        m.put(-175 + i * 50, 0, 54, 50, 44, m.rng.uniform(8, 16), "turf" if m.rng.random() < 0.6 else "snow")
    for x in (-150, 0, 150):
        m.put(x, 0, 54, 11, 11, 56, "beam")
    m.box(0, 0, 98, 400, 8, 10, "wood")
    m.solid(0, 0, 400, 46, 110)
    return m


def prop0():
    """A sledge of cut ice."""
    m = Asset("Prop0")
    with m.at(0, 0, 0, 12):
        for s in sides:
            m.box(s * 42, 10, 10, 9, 230, 9, "wood")
            m.beam((s * 42, -104, 10), (s * 42, -140, 44), 9, "wood")
            for y in (-70, 20, 100):
                m.put(s * 42, y, 12, 9, 9, 24, "beam")
        m.put(0, 14, 36, 108, 210, 8, "board")
        for i in range(3):
            for s in sides:
                m.put(s * 26, -52 + i * 64, 44, 48, 58, 42, "ice")
        m.put(-4, 14, 86, 48, 58, 40, "ice")
        m.box(0, 14, 88, 112, 8, 5, "straw")
        m.box(0, -142, 44, 100, 7, 7, "wood")
    m.solid(0, 10, 130, 220, 100)
    return m


def prop1():
    """Stockfish on a drying rack."""
    m = Asset("Prop1")
    for x in (-150, 150):
        for s in sides:
            m.beam((x, s * 70, 0), (x, 0, 190), 10, "wood")
    for y, z in ((0, 188), (-34, 112), (34, 112)):
        m.box(0, y, z, 340, 8, 8, "wood")
    fishes(m, 0, 0, 184, 250, 9, 52)
    fishes(m, -10, -36, 108, 240, 8, 46)
    m.box(0, 0, 196, 330, 14, 8, "snow")
    basket(m, 110, -96, 0, 26, "fish")
    m.solid(0, 0, 330, 120, 180)
    return m


def prop2():
    """A small thaw vent with its patch of summer."""
    m = Asset("Prop2")
    thawed(m, 0, 0, 120, 26)
    for i in range(9):
        a = tau * i / 9
        m.put(118 * cos(a), 118 * sin(a), 0, 44, 50, m.rng.uniform(14, 34), "snow" if i % 2 else "stone", rz=a)
    pipe(m, 0, 10, 0, 100, 22)
    m.beam((0, 10, 40), (70, -30, 20), 14, "bronze")
    m.light(0, -20, 110, "ffa050")
    m.solid(0, 10, 60, 60, 120)
    return m


def prop3():
    """Ice blocks packed in straw, tongs left on top."""
    m = Asset("Prop3")
    m.put(0, 0, 0, 250, 140, 8, "straw")
    for i, (x, y, z) in enumerate(((-80, 30, 0), (-14, 32, 0), (54, 30, 0), (-46, 32, 50), (24, 30, 50), (-10, 30, 100), (-84, -34, 0), (62, -32, 0))):
        m.put(x, y, z + 4, 62, 58, 48, "ice", rz=m.rng.uniform(-0.06, 0.06))
    for i in range(12):
        m.box(m.rng.uniform(-110, 110), m.rng.uniform(-66, -20), 9, 34, 5, 5, "straw", rz=m.rng.uniform(0, 3))
    for s in sides:
        m.beam((54 + s * 6, 26, 60), (54 + s * 18, 0, 78), 5, "iron")
    m.solid(0, 0, 210, 130, 110)
    return m


def prop4():
    """A survey station: brass instrument on its tripod beside a chart table."""
    m = Asset("Prop4")
    for i in range(3):
        a = tau * i / 3 + 0.5
        m.beam((-70 + 52 * cos(a), 52 * sin(a), 0), (-70, 0, 130), 8, "wood")
    m.drum(-70, 0, 128, 18, 10, "brass", 10)
    m.put(-70, 0, 138, 8, 8, 26, "brass")
    m.beam((-70, 34, 164), (-70, -52, 184), 15, "brass")
    m.drum(-70, 0, 146, 22, 5, "gold", 10)
    table(m, 70, 0, 130, 86, ware=False)
    m.box(70, 0, 82, 100, 66, 3, "salt", rz=0.06)
    m.box(62, 4, 84, 50, 34, 2, "5a7f96", rz=0.5)
    m.box(112, 20, 88, 13, 40, 11, "salt")
    for i, c in enumerate(("salt", RED, "salt", RED, "salt")):
        m.put(160, 40, i * 40, 9, 9, 40, c)
    m.solid(-70, 0, 70, 70, 160)
    m.solid(70, 0, 130, 86, 80)
    return m


def prop5():
    """Winter fuel: split logs under snow, charcoal baskets, shed antlers."""
    m = Asset("Prop5")
    for j in range(4):
        for i in range(7 - j % 2):
            with m.at(-100 + i * 31 + (j % 2) * 15, 24, 15 + j * 27):
                r = 15
                m.prism([(r * cos(tau * k / 7), r * sin(tau * k / 7)) for k in range(7)], -45, 45, "wood")
                m.prism([(r * 0.8 * cos(tau * k / 7), r * 0.8 * sin(tau * k / 7)) for k in range(7)], -46.5, -44, "board")
    for i in range(5):
        m.put(-88 + i * 44, 26, 108, 46, 84, m.rng.uniform(9, 18), "snow")
    basket(m, 140, -10, 0, 28, "2f2a2c", h=32)
    basket(m, 150, 50, 0, 26, "2f2a2c", h=30)
    for s in sides:
        m.beam((60, -52, 6), (60 + s * 40, -60, 40), 7, "salt")
        m.beam((60 + s * 26, -56, 28), (60 + s * 24, -70, 62), 6, "salt")
        m.beam((60 + s * 40, -60, 40), (60 + s * 62, -58, 78), 5, "salt")
    m.solid(-10, 24, 230, 100, 120)
    m.solid(145, 20, 60, 110, 40)
    return m


def dock():
    m = Asset("Dock", (400, 800))
    for i in range(20):
        m.box(0, -380 + i * 40, 114, 400, 37, 12, "wood")
        if m.rng.random() < 0.4:
            m.put(m.rng.choice(sides) * m.rng.uniform(120, 170), -380 + i * 40, 119, m.rng.uniform(50, 90), 38, 5, "snow")
    for x in (-150, 0, 150):
        m.box(x, 0, 98, 22, 800, 20, "beam")
    for y in (-370, -125, 125, 370):
        for s in sides:
            m.put(s * 185, y, -420, 34, 34, 600, "tar")
            m.put(s * 185, y, 180, 38, 38, 12, "snow")
            m.put(s * 185, y, -10, 56, 56, 24, "ice")
        m.box(0, y, 80, 380, 20, 18, "beam")
        m.beam((-180, y, -60), (180, y, 70), 13, "beam")
    pipe(m, 140, 250, 120, 80, 14)
    crate(m, -120, 250, 56, z=120, goods="fish")
    m.put(-120, 180, 120, 52, 46, 42, "ice")
    m.solid(0, 0, 400, 800, 40, 80)
    m.solid(-120, 220, 70, 130, 60, 120)
    m.solid(140, 250, 50, 50, 100, 120)
    return m


def bridge():
    """Tarred trestle bridge with carved posts."""
    m = Asset("Bridge", (1000, 500))
    for i in range(25):
        m.box(-480 + i * 40, 0, -7, 37, 440, 14, "wood")
    for y in (-190, -60, 60, 190):
        m.box(0, y, -30, 1000, 26, 32, "beam")
    for s in sides:
        for x in spaced(940, 7):
            m.put(x, s * 225, -40, 22, 22, 150, "tar")
        m.box(0, s * 225, 104, 1000, 24, 14, "wood")
        m.box(0, s * 225, 60, 1000, 10, 12, "wood")
        for i in range(8):
            m.put(-440 + i * 125, s * 225, 111, m.rng.uniform(50, 110), 26, 8, "snow")
        for t in sides:
            m.put(t * 478, s * 225, -10, 42, 42, 176, "tar")
            dragon(m, t * 478, s * 225, 160, 0.6)
        m.solid(0, s * 225, 1000, 34, 110)
    for x in (-330, 0, 330):
        for s in sides:
            m.beam((x, s * 230, -470), (x, s * 130, -40), 34, "tar")
        m.beam((x, -215, -380), (x, 160, -110), 18, "beam")
        m.box(x, 0, -56, 36, 470, 26, "beam")
        m.box(x, 0, -300, 26, 420, 22, "beam")
    m.solid(0, 0, 1000, 500, 40, -40)
    return m


# Rooms ----------------------------------------------------------------------------------------------------------------


def planked(m, color="wood", low=74):
    """Upright boarding above the skirting on the back wall."""
    w, _ = m.inner
    with back(m):
        for i in range(round(w / 44)):
            m.box(-w / 2 + (i + 0.5) * w / round(w / 44), -1, low + (220 - low) / 2, w / round(w / 44) - 2, 5, 220 - low, color)


def boxbed(m, x, y, turn=0, cover="fur"):
    """A cupboard bed built into the wall, open towards local -Y."""
    with m.at(x, y, 0, turn):
        w, d = 210, 104
        m.put(0, 0, 0, w, d, 40, "wood")
        m.put(0, -4, 40, w - 14, d - 14, 14, "linen")
        m.put(-26, -6, 46, w - 66, d - 10, 16, cover)
        m.put(74, -4, 54, 40, d - 30, 12, "salt")
        for s in sides:
            m.put(s * (w / 2 - 5), 0, 0, 10, d, 190, "board")
        m.put(0, 0, 182, w + 10, d + 8, 12, "beam")
        m.box(0, -d / 2, 172, w, 7, 26, RED)
        for i in range(5):
            m.box(-80 + i * 40, -d / 2 - 4, 172, 14, 3, 14, "gold", ry=pi / 4)
        block(m, w, d, 190)


def stove(m, x, y, turn=0):
    """A salt-brick stove fed by a thaw pipe."""
    with m.at(x, y, 0, turn):
        m.put(0, 0, 0, 150, 90, 14, "stone")
        m.put(0, 0, 14, 130, 76, 120, "brick")
        with m.at(0, -38, 14):
            m.stones(130, 0, 120, "salt", 24, 0.5, length=1.6)
            m.prism(outline(56, 26, 26, 0, 12), -7, 0, "fire")
            m.voussoirs(0, 12, 56, 26, 26, "stone", 9, -8, 10)
        m.put(0, 0, 134, 146, 90, 12, "cap")
        m.drum(0, 12, 146, 22, 90, "bronze", 8)
        m.drum(0, 12, 170, 27, 8, "gold", 8)
        m.light(0, -60, 70, "ff9040")
        block(m, 150, 92, 200)


def room_house():
    m = make_room("RoomHouse", 760, 600, floor="board", wall="sod", skirt="wood", trim="beam", mat="fur")
    planked(m, "wood")
    with back(m):
        m.window(60, 146, 84, 74, frame="salt", sill="salt")
    stove(m, -90, 246)
    boxbed(m, 262, 240, 0, RED)
    boxbed(m, -318, 80, 90, BLUE)
    rug(m, 40, 10, 270, 190, "fur", "salt")
    table(m, 40, 20, 170, 84)
    for s in sides:
        stool(m, 40 + s * 46, -64)
        stool(m, 40 + s * 46, 100)
    chest(m, 322, -60, -90, metal="bronze")
    shelf(m, 362, 80, 130, -90, ("jars", "fur", "jars"))
    fishes(m, -290, 270, 200, 90, 4, 46)
    barrel(m, -330, 250, 24, 62, lid="fish")
    for x, y in ((-335, -190), (-288, -230)):
        basket(m, x, y, 0, 26, "2f2a2c" if x < -300 else "fish", h=30)
    m.solid(-312, -210, 100, 100, 40)
    m.spot("guest", -60, -110, 45)
    m.spot("keeper", -90, 160, 0)
    m.spot("table", 40, -115, 0)
    m.spot("bed", 262, 150, 0)
    m.spot("chest", 255, -60, 90)
    m.light(40, 0, 190)
    return m


def room_shop():
    m = make_room("RoomShop", 860, 640, floor="board", wall="brick", skirt="wood", mat=BLUE)
    with back(m):
        m.stones(860, 78, 140, "salt", 26, 0.45, length=2.4)
        for x in (-110, 0, 110):
            m.box(x, -5, 150, 86, 4, 84, "salt")
            m.box(x, -8, 155, 56, 3, 40, "5a7f96" if x else "a9843f", ry=0.25)
    counter(m, 0, 60, 320, 62, ware=lambda: (m.box(-70, 0, 2, 110, 44, 4, "salt"), m.box(-76, 0, 5, 50, 26, 2, BLUE, rz=0.4),
                                             scales(m, 90, 0, 0, 1.0, "bronze")))
    shelf(m, -290, 298, 200, 0, ("scrolls", "jars", "scrolls"), rows=4)
    shelf(m, 290, 298, 200, 0, ("fur", "jars", "ice", "fur"), rows=4)
    shelf(m, 406, 40, 190, -90, ("jars", "fur"), rows=4)
    for i, y in enumerate((120, 40, -40)):
        m.box(-424, y, 140, 6, 62, 84, "fur")
        m.box(-424, y, 88, 6, 22, 26, "fur")
    for x, y, z in ((-370, -170, 0), (-318, -176, 0), (-346, -172, 42)):
        m.put(x, y, z, 50, 46, 41, "ice")
    m.solid(-344, -173, 106, 52, 82)
    barrel(m, 370, -200, 26, 66, lid="fish")
    barrel(m, 312, -230, 26, 66, lid="fish")
    rug(m, 0, -90, 290, 130, BLUE, "salt", "f2f6f8")
    m.spot("keeper", 0, 160, 180)
    m.spot("guest", 0, -40, 0)
    m.spot("chest", -260, -110, 270)
    m.light(0, 40, 200)
    return m


def room_inn():
    m = make_room("RoomInn", 1380, 920, floor="board", wall="sod", skirt="wood", mat=RED)
    planked(m, "wood")
    with back(m):
        for x in (-560, -330, 60):
            m.window(x, 150, 92, 74, frame="salt", sill="salt")
        m.banner(-190, 208, 84, 130, NIGHT, "gold", CROWN, INK)
    # The long fire down the middle, benches either side.
    m.put(-180, 20, 0, 420, 110, 16, "stone")
    m.put(-180, 20, 16, 380, 74, 4, "black")
    for x in (-310, -180, -50):
        fire(m, x, 20, 18, 1.1)
    m.light(-180, 0, 80, "ff9040")
    m.solid(-180, 20, 420, 110, 50)
    for y in (-150, 190):
        table(m, -180, y, 420, 70)
        for t in sides:
            bench(m, -180, y + t * 58, 400)
    counter(m, 430, 230, 380, 62, ware=lambda: [m.drum(x, 0, 0, 7, 18, "bronze", 8) for x in (-140, -100, 20, 60, 130)])
    shelf(m, 430, 438, 380, 0, ("jars", "jars", "fur"), rows=4)
    boxbed(m, 626, -60, -90, BLUE)
    boxbed(m, 626, -290, -90, RED)
    boxbed(m, -626, 200, 90, "fur")
    noticeboard(m, -676, -60, 90, 120)
    for x, y in ((-630, -380), (-572, -400), (-625, -320)):
        barrel(m, x, y, 26, 68, color="tar", lid="fish")
    fishes(m, 200, 440, 200, 70, 3, 46)
    rug(m, 330, -140, 260, 190, "fur", "salt")
    table(m, 330, -140, 140, 80)
    m.spot("keeper", 430, 330, 180)
    m.spot("guest", 430, 130, 0)
    m.spot("board", -600, -60, 270)
    m.spot("table", 200, -140, 90)
    m.spot("bench", 100, 60, 270)
    m.spot("bed", 510, -290, 90)
    m.light(0, 0, 220)
    m.light(430, 220, 190)
    return m


def room_hall():
    m = make_room("RoomHall", 1700, 1080, floor="board", wall="tar", skirt="wood", mat=BLUE)
    planked(m, "wood")
    with back(m):
        for x in (-680, -470, 470, 680):
            m.window(x, 150, 100, 84, frame="salt", sill="salt", bars=(2, 1))
        for x in (-250, 250):
            m.banner(x, 212, 100, 170, BLUE, "salt", STAR, INK)
        m.box(0, -8, 150, 170, 8, 134, BLUE)
        m.emblem(0, -14, 150, STAR, 11.5, INK)
    m.put(0, 430, 0, 680, 210, 16, "wood")
    m.solid(0, 430, 680, 210, 16)
    with m.at(z=16):
        chair(m, 0, 450, 0, "tar", BLUE, 40)
        for s in sides:
            chair(m, s * 150, 450, 0, "tar", BLUE, 10)
    # The great relief chart of the ice, always being corrected.
    m.put(0, 60, 0, 460, 270, 66, "wood")
    m.put(0, 60, 66, 480, 290, 9, "beam")
    m.put(0, 60, 75, 440, 250, 4, "salt")
    for i in range(34):
        x, y = m.rng.uniform(-200, 200), m.rng.uniform(-105, 105)
        h = max(4, 44 - (abs(x - 60) + abs(y - 30)) * 0.22) * m.rng.uniform(0.6, 1.1)
        m.put(x, 60 + y, 78, 36, 34, h, "snow" if h > 18 else "ice", rz=m.rng.random())
    m.box(-90, 40, 81, 150, 22, 3, "4f86ad", rz=0.3)
    for x, y in ((-150, 110), (30, -20), (170, 100)):
        m.put(x, y, 80, 3, 3, 50, "iron")
        m.box(x + 10, y, 122, 18, 2, 12, RED)
    m.solid(0, 60, 480, 290, 90)
    for s in sides:
        for y in (-300, 320):
            m.put(s * 400, y, 0, 46, 46, 30, "stone")
            m.put(s * 400, y, 30, 32, 32, 190, "tar")
            for i in range(5):
                m.box(s * 400, y - 17, 60 + i * 30, 22, 4, 8, "gold", ry=0.7 * (-1) ** i)
            m.lantern(s * 400, y - 32, 170)
            m.solid(s * 400, y, 46, 46, 220)
        stove(m, s * 770, 200, -90 * s)
    table(m, -590, 60, 100, 380)
    for t in sides:
        bench(m, -590 + t * 84, 60, 360, 90)
    # Instruments and rolled charts.
    shelf(m, 560, 518, 230, 0, ("scrolls", "books", "scrolls"), rows=4)
    shelf(m, 826, -140, 260, -90, ("scrolls", "books"), rows=4)
    with m.at(600, -110):
        for i in range(3):
            a = tau * i / 3 + 0.5
            m.beam((52 * cos(a), 52 * sin(a), 0), (0, 0, 120), 8, "wood")
        m.beam((0, 40, 130), (0, -70, 170), 20, "brass")
        m.drum(0, 0, 118, 20, 9, "gold", 10)
        m.solid(0, 0, 80, 80, 160)
    noticeboard(m, -590, 520, 0, 170)
    chest(m, 770, 440, -45, metal="bronze")
    rug(m, 0, -290, 180, 260, BLUE, "salt", "f2f6f8")
    for i in range(3):
        m.put(-800, -440 + i * 54, 0, 50, 46, 42, "ice")
    m.solid(-800, -386, 60, 160, 42)
    m.spot("master", 0, 285, 180)
    m.spot("envoy", 0, -140, 0)
    m.spot("board", -590, 430, 0)
    m.spot("table", -430, 60, 270)
    m.spot("bench", -700, -200, 0)
    m.spot("chest", 690, 380, 45)
    m.spot("guest", 300, -60, 315)
    m.spot("keeper", 650, -240, 45)
    m.light(0, 60, 230)
    return m


def room_court():
    m = make_room("RoomCourt", 2050, 1400, floor="board", wall="tar", skirt="wood", mat=NIGHT)
    planked(m, "wood")
    with back(m):
        for x in (-880, -690, -500, 500, 690, 880):
            m.window(x, 145, 70, 80, frame="gold", sill="beam", arch=26)
        for x in (-280, 280):
            m.banner(x, 214, 110, 180, NIGHT, "gold", CROWN, INK)
    m.put(0, 520, 0, 1000, 340, 18, "wood")
    m.put(0, 560, 18, 620, 250, 16, "wood")
    m.solid(0, 520, 1000, 340, 18)
    m.solid(0, 560, 620, 250, 34)
    with m.at(0, 600, 34):
        # The throne under crossed dragons.
        m.put(0, 0, 0, 120, 90, 46, "tar")
        m.put(0, 40, 0, 130, 18, 170, "tar")
        m.put(0, -6, 46, 100, 70, 12, NIGHT)
        m.emblem(0, 28, 120, CROWN, 10, INK)
        for s in sides:
            m.put(s * 58, -4, 40, 16, 84, 40, "tar")
            dragon(m, s * 74, 30, 90, 0.75, 35 * s)
        m.solid(0, 0, 150, 90, 170)
    for s in sides:
        chair(m, s * 220, 570, 0, "tar", BLUE, 20)
        # Summer heat held as debt: glowing jars on racks.
        with m.at(s * 760, 600):
            m.put(0, 0, 0, 260, 70, 30, "stone")
            for j in range(2):
                m.put(0, 10, 30 + j * 80, 250, 54, 8, "wood")
                for u in spaced(190, 4):
                    m.drum(u, 0, 38 + j * 80, 20, 42, "fire" if (u > 0) ^ bool(j) else "ice", 8, 14)
                    m.drum(u, 0, 80 + j * 80, 10, 8, "bronze", 8)
            m.solid(0, 0, 260, 80, 190)
            m.light(0, -40, 110, "ffa050")
        for y in (-480, -160, 160):
            m.put(s * 640, y, 0, 60, 60, 26, "stone")
            m.drum(s * 640, y, 26, 24, 194, "tar", 10)
            m.drum(s * 640, y, 150, 28, 12, "gold", 10)
            m.lantern(s * 640 - s * 40, y, 165)
            m.solid(s * 640, y, 60, 60, 220)
        for y in (-420, -240, -60):
            bench(m, s * 400, y, 300, 180, back=True)
        stove(m, s * 960, 100, -90 * s)
        shelf(m, s * 1000, -250, 280, -90 * s, ("scrolls", "books"), rows=4)
    rug(m, 0, -120, 230, 860, NIGHT, "gold", "f2f6f8")
    table(m, -420, 260, 220, 90, ware=False)
    m.box(-420, 260, 82, 150, 60, 3, "salt")
    scales(m, -350, 262, 82, 1.1, "bronze")
    noticeboard(m, -420, 684, 0, 150)
    chest(m, 420, 650, 0, metal="bronze")
    m.spot("master", 0, 480, 180, 34)
    m.spot("envoy", 0, 220, 0)
    m.spot("keeper", -420, 345, 180)
    m.spot("board", -420, 600, 0, 18)
    m.spot("bench", 400, 30, 0)
    m.spot("table", -420, 170, 0)
    m.spot("chest", 420, 570, 0, 18)
    m.spot("guest", 170, -560, 0)
    m.light(0, 300, 240)
    return m


MAKERS = dict(House0=house0, House1=house1, House2=house2, House3=house3, House4=house4, Shop0=shop0, Shop1=shop1,
              Shop2=shop2, Inn=inn, Hall=hall, Court=court, Landmark=landmark, Tower=tower, WallTower=wall_tower,
              Gate=gate, Wall=wall, Well=well, Stall0=stall0, Stall1=stall1, Bridge=bridge, Dock=dock, Lamp=lamp,
              Fence=fence, Prop0=prop0, Prop1=prop1, Prop2=prop2, Prop3=prop3, Prop4=prop4, Prop5=prop5,
              RoomHouse=room_house, RoomShop=room_shop, RoomInn=room_inn, RoomHall=room_hall, RoomCourt=room_court)

if __name__ == "__main__":
    build("Rime", MAKERS, "b9c6cf")
