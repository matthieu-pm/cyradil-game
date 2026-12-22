"""Toll Freeholds: pale stone, clay tiles and chain, after Dubrovnik's harbour and the Chatham ropery."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import *

palette.update({name: shades.split() for name, shades in {
    "stone": "d9cdb6 cfc1a8 e2d8c3 c6b89f ddd0b4",
    "lime": "e8dfcc e2d7c1",
    "cap": "f0e8d8 e8dfcd f5efe2",
    "rock": "a39a8b b0a797 958d80",
    "tile": "c2613c b85535 cf7349 ad4e33 d98256",
    "weather": "9a8a63 a8694a 8b7f5a",
    "wood": "7a5a40 8a6748 6d5039 966f4c",
    "board": "a67c52 b48a5d 97704a",
    "beam": "4f3b30 5a4436",
    "tar": "332d30 3c3437 2c282c",
    "iron": "3b404c 454a56",
    "chain": "5a5f69 6b707a 4d525c",
    "sea": "2f7f86 38909a 2a7078",
    "rope": "c9a66a b8945a d8b77c",
    "hemp": "d9c08a cbb079 e3cd9c",
    "cloth": "24406b b8402f f0e6d0 3b7d74 d6a13a",
    "fish": "8fa8b8 b9c9d2 d98a6a 7c94a6",
    "lemon": "f0cf4a e6bd38 f5dc6e",
    "olive": "5f6b3a 6f7b45 4d5a35",
    "vine": "5f8a3f 74a04a 4e7638 8ab356",
    "leaf": "5f8a3f 74a04a 4e7638 8ab356",
    "flower": "d8478a e86aa3 f2d25a",
    "paving": "d8ccb4 cbbea5 e0d6c2 c4b79f",
    "brass": "c98f3e d8a04c",
    "red": "b8402f a93828",
    "clay": "b0623c a1552f c27a4b",
}.items()})

NAVY, RED, GREEN, WHITE = "223a63", "b8402f", "3f7d6c", "f3ead8"
WHEEL = ["....w....", ".w..w..w.", "..wwwww..", "..w.w.w..", "wwwwrwwww", "..w.w.w..", "..wwwww..", ".w..w..w.", "....w...."]
ANCHOR = ["...w...", "..w.w..", "...w...", ".wwwww.", "...w...", "w..w..w", "ww.w.ww", ".wwwww.", "...w..."]
TWIN = ["ww...ww", "ww...ww", "wwwwwww", ".w.w.w.", "wwwwwww", "ww...ww", "ww...ww"]
FISH = ["...ww...", ".wwwww.w", "wkwwwwww", ".wwwww.w", "...ww..."]
COIL = [".ooooo.", "oo...oo", "o.ooo.o", "o.o.o.o", "o.ooo.o", "oo...oo", ".ooooo."]
HELM = ["..ooo..", ".ooooo.", "oo...oo", "o.www.o", "oo...oo", ".ooooo.", "ooooooo"]
INK = {"w": "f3ead8", "r": "e8b23c", "k": "223a63", "o": "e0b36a", "#": "e8b23c"}


def ashlar(m, w, d, z, h, density=0.4, faces=(0, 1, 3), color="stone", course=34):
    for k in faces:
        with m.face(w, d, k):
            m.stones(w if k % 2 == 0 else d, z, h, color, course, density if k == 0 else density * 0.5)


def block_house(m, w, d, h, wall="lime", density=0.35, quoin=True, courses=()):
    m.put(0, 0, 0, w, d, h, wall)
    ashlar(m, w, d, 0, h, density)
    if quoin:
        m.quoins(w, d, 0, h, "cap", 46, 36)
    for z in courses:
        m.box(0, 0, z, w + 12, d + 12, 13, "cap")


def tiles(m, w, d, z, rise, over=26, hip=True, ridge=None, wall="lime", **more):
    """Clay tiles over a cornice."""
    m.put(0, 0, z - 12, w + 26, d + 26, 14, "cap")
    if hip:
        return m.hip(w, d, z, rise, "tile", over=over, ridge=ridge, cap="tile", lap=11, capsize=18, **more)
    return m.gable(w, d, z, rise, "tile", over=over, side=16, wall=wall, edge="cap", cap="tile", lap=11, edgesize=10, **more)


def shutters(m, x, z, w=54, h=84, color=GREEN, lit=True, flowers=False, sill="cap", closed=False):
    """A stone-framed window with louvred shutters."""
    if closed:
        m.box(x, -4, z, w, 8, h, color)
        for i in range(6):
            m.box(x, -9, z - h / 2 + (i + 0.5) * h / 6, w - 8, 3, h / 6 - 5, color)
        m.box(x, -10, z, 4, 4, h, "cap")
        m.box(x, -7, z + h / 2 + 6, w + 20, 13, 12, "cap")
        m.box(x, -9, z - h / 2 - 5, w + 20, 17, 9, sill)
        return
    m.window(x, z, w, h, lit=lit, frame="cap", sill=sill, flowers=flowers)
    for s in sides:
        m.box(x + s * (w * 0.75 + 9), -6, z, w / 2, 6, h + 4, color)
        for i in range(4):
            m.box(x + s * (w * 0.75 + 9), -10, z - h / 2 + (i + 0.5) * h / 4, w / 2 - 8, 3, h / 4 - 8, color)


def balcony(m, x, z, w=170, out=62, flowers=True, color="iron"):
    m.put(x, -out / 2, z - 14, w, out, 14, "cap")
    for s in sides:
        m.prism([(x + s * w * 0.36 - 9, z - 46), (x + s * w * 0.36 + 9, z - 46), (x + s * w * 0.36 + 9, z - 14), (x + s * w * 0.36 - 9, z - 14)],
                -out * 0.7, 0, "cap")
        m.box(x + s * (w / 2 - 4), -out / 2, z + 32, 5, out, 5, color)
    m.box(x, -out + 4, z + 64, w, 6, 6, color)
    m.box(x, -out + 4, z + 8, w, 5, 5, color)
    for u in spaced(w - 8, max(5, round(w / 20))):
        m.put(x + u, -out + 4, z, 4, 4, 64, color)
    if flowers:
        for u in spaced(w - 40, 3):
            m.box(x + u, -out - 8, z + 22, 34, 16, 14, "clay")
            for q in (-10, 0, 10):
                m.box(x + u + q, -out - 9, z + 34, 13, 15, 13, m.rng.choice(("vine", "flower", "flower")))


def washing(m, x0, x1, y, z, n=5):
    m.box((x0 + x1) / 2, y, z, x1 - x0, 3, 3, "rope")
    for i in range(n):
        x = x0 + (i + 0.5) * (x1 - x0) / n
        m.box(x, y - 1, z - 26 - (i % 2) * 6, (x1 - x0) / n * 0.66, 3, 50 + (i % 2) * 12, m.rng.choice(("cloth", WHITE, "cloth")))


def chain(m, points, size=26, color="chain"):
    """Big links along a path, every other one turned on edge."""
    k = 0
    for a, b in zip(points, points[1:]):
        length = sqrt(sum((q - p) ** 2 for p, q in zip(a, b)))
        n = max(1, round(length / (size * 0.95)))
        rz, ry = atan2(b[1] - a[1], b[0] - a[0]), -atan2(b[2] - a[2], hypot(b[0] - a[0], b[1] - a[1]))
        for i in range(n):
            p = lerp(a, b, (i + 0.5) / n)
            flat = k % 2 == 0
            m.box(*p, size * 1.25, size * (0.85 if flat else 0.3), size * (0.3 if flat else 0.85), color, ry=ry, rz=rz)
            k += 1


def coil(m, x, y, z=0, r=34, turns=3, color="rope"):
    """A flemished rope coil."""
    for i in range(turns):
        m.drum(x, y, z + i * 11, r - i * 2 - 2, 2, "beam", 12)
        m.drum(x, y, z + i * 11 + 2, r - i * 2, 9, "rope", 12)
    top, r = z + turns * 11, r - turns * 2 + 2
    for i, q in enumerate((0.8, 0.72, 0.52, 0.44, 0.22)):
        m.drum(x, y, top + i, r * q, 1.5, "rope" if i % 2 else "beam", 12)


def anchor(m, x, y, z, s=1.0, turn=0, tilt=0.0, color="iron"):
    """An anchor lying back or standing in the frame's XZ plane."""
    with m.at(x, y, z, turn):
        t = tilt
        up = lambda a, b: (a * s, b * s * sin(t), b * s * cos(t))
        m.beam(up(0, 0), up(0, 150), 14 * s, color)
        m.beam(up(-44, 124), up(44, 124), 12 * s, "wood")
        for i in sides:
            m.beam(up(0, 4), up(i * 40, 14), 15 * s, color)
            m.beam(up(i * 38, 12), up(i * 64, 48), 13 * s, color)
            m.beam(up(i * 50, 52), up(i * 78, 46), 11 * s, color)
        for i in range(6):
            a = tau * i / 6
            m.beam(up(13 * cos(a), 162 + 13 * sin(a)), up(13 * cos(a + tau / 6), 162 + 13 * sin(a + tau / 6)), 6 * s, color)


def rowboat(m, x, y, z=0, turn=0, flip=False, color=NAVY, length=230, w=84):
    """A clinker boat; flipped, it lies keel up."""
    with m.at(x, y, z, turn):
        stations = [(-0.5, 0.12), (-0.36, 0.66), (-0.15, 0.96), (0.1, 1), (0.34, 0.86), (0.5, 0.6)]
        rows = [(1.0, 46), (0.9, 26), (0.6, 8), (0.12, 0)]
        put = lambda t, q, k: (q * w / 2, t * length, (48 - k) if flip else k + 2)
        for s in sides:
            for (t0, q0), (t1, q1) in zip(stations, stations[1:]):
                for j, ((r0, h0), (r1, h1)) in enumerate(zip(rows, rows[1:])):
                    pts = [put(t0, s * q0 * r0, h0), put(t1, s * q1 * r0, h0), put(t1, s * q1 * r1, h1), put(t0, s * q0 * r1, h1)]
                    # Both skins, so the boat holds from any side.
                    m.panel(pts if (s > 0) ^ flip else pts[::-1], 4, WHITE if j == 0 else color)
                    m.panel(pts[::-1] if (s > 0) ^ flip else pts, 3, "wood")
        m.box(0, length * 0.5, 26, w * 0.6, 6, 44, color)
        m.box(0, -length * 0.5 + 2, 26, w * 0.15, 9, 46, WHITE)
        if flip:
            m.box(0, 0, 49, w * 0.17, length * 0.96, 9, "beam")
        else:
            for t in (-0.18, 0.08, 0.3):
                m.box(0, t * length, 34, w * 0.84, 20, 5, "board")
            for s in sides:
                m.beam((s * 14, -length * 0.3, 42), (s * 20, length * 0.4, 44), 5, "board")


def netting(m, x, z, w, h, floats=5):
    """Nets hung on a wall plane with cork floats."""
    for i in range(round(w / 16)):
        m.box(x - w / 2 + (i + 0.5) * 16, -7, z - h / 2 - 5 * sin(i * 1.3), 3, 3, h, "sea")
    for j in range(round(h / 16)):
        m.box(x, -7, z - 8 - j * 16, w, 3, 3, "sea")
    for u in spaced(w - 20, floats):
        m.drum(x + u, -12, z - 14, 8, 13, "red", 8)


def ship_lantern(m, x, y, z, s=1.0):
    m.drum(x, y, z - 18 * s, 12 * s, 36 * s, "light", 8, 15 * s)
    m.drum(x, y, z - 24 * s, 17 * s, 7 * s, "brass", 8)
    m.drum(x, y, z + 18 * s, 19 * s, 12 * s, "brass", 8, 6 * s)
    m.drum(x, y, z + 30 * s, 4 * s, 9 * s, "iron", 6)
    m.light(x, y - 12, z)


def house0():
    """A quay house: three tall storeys, green shutters, a flowered balcony and the week's washing."""
    m = Asset("House0")
    w, d = 640, 620
    block_house(m, w, d, 700, courses=(236, 466))
    tiles(m, w, d, 700, 170)
    with m.face(w, d, 0):
        m.doorway(-160, 106, 176, GREEN, "cap", arch=50, lamp=1)
        shutters(m, 140, 130, 84, 90, flowers=True)
        balcony(m, 0, 268, 250)
        m.doorway(0, 92, 170, GREEN, "cap", main=False, step=None, z=268, glass=True)
        for x in (-215, 215):
            shutters(m, x, 345, 54, 90, lit=x > 0)
        for x in (-200, 0, 200):
            shutters(m, x, 572, 54, 88, lit=x != 0, closed=x == 0)
        washing(m, -270, 270, -42, 510, 7)
        for s in sides:
            m.box(s * 274, -24, 510, 5, 48, 5, "iron")
    m.dormer(0, -190, 726, 110, 88, 160, "tile", "lime", "cap")
    m.chimney(210, 120, 780, 130, "lime", "cap", 50)
    pot(m, 60, -360, 0, 20, 36, "clay", "vine")
    m.solid(0, 0, w, d, 760)
    return m


def house1():
    """A captain's house: a three-arched loggia below, a look-out terrace above, a brass glass on its rail."""
    m = Asset("House1")
    w, d = 900, 620
    m.put(0, 90, 0, w, d - 180, 250, "lime")
    m.put(0, 0, 0, w, d, 8, "paving")
    with m.face(w, d, 0):
        m.arches(w, 0, 256, 4, "lime", "cap", thick=40, pier=46)
        m.box(0, -8, 214, 62, 12, 72, NAVY)
        m.emblem(0, -16, 214, ANCHOR, 6.5, INK)
    for s in sides:
        m.put(s * (w / 2 - 20), -220, 0, 40, 180, 256, "lime")
    m.put(0, 0, 250, w + 20, d + 20, 14, "cap")
    m.put(140, 0, 264, w - 280, d, 240, "lime")
    with m.at(140):
        ashlar(m, w - 280, d, 264, 240, 0.4)
        m.quoins(w - 280, d, 264, 240, "cap", 44, 34)
        tiles(m, w - 280, d, 504, 150)
        with m.face(w - 280, d, 0):
            for x in (-190, 0, 190):
                shutters(m, x, 385, 62, 100, "2f5f8a", lit=x != 190)
    # The look-out terrace.
    with m.at(-310, 0, 264):
        m.put(0, 0, 0, 270, d - 20, 5, "paving")
        for x, y, sx, sy in ((0, -d / 2 + 10, 270, 0), (-130, 0, 0, d - 20)):
            m.box(x, y, 84, sx or 16, sy or 16, 12, "cap")
            for u in spaced((sx or sy) - 20, round((sx or sy) / 36)):
                m.drum(x + (u if sx else 0), y + (u if sy else 0), 4, 8, 76, "cap", 8, 7)
        for i in range(3):
            a = tau * i / 3
            m.beam((-50 + 34 * cos(a), -200 + 34 * sin(a), 4), (-50, -200, 104), 6, "wood")
        m.beam((-50, -160, 100), (-50, -262, 132), 15, "brass")
        for i in range(5):
            m.box(-90 + i * 50, 60, 196, 10, 330, 9, "wood")
        for s in sides:
            for y in (-90, 210):
                m.put(s * 110, y, 0, 12, 12, 190, "wood")
        for i in range(16):
            m.box(m.rng.uniform(-110, 110), 60 + m.rng.uniform(-150, 150), 206, 52, 46, 14, "vine", rz=m.rng.random())
        table(m, 0, 60, 90, 90)
    with m.at(0, -130, 0), m.face(w, 0.1, 0):
        m.doorway(-112, 104, 200, NAVY, "cap", main=False, step=None, glass=True)
        for x in (-335, 112, 335):
            m.window(x, 130, 90, 100, frame="cap", sill="cap", lit=x != 112)
    m.enter(-112, -d / 2 - 55)
    m.light(0, -220, 190)
    pot(m, 330, -350, 0, 22, 40, "clay", "flower")
    pot(m, -430, -345, 0, 22, 40, "clay", "vine")
    m.chimney(400, 130, 560, 130, "lime", "cap", 50)
    m.solid(0, 90, w, d - 180, 520)
    for i in range(5):
        m.solid(-450 + i * 225, -290, 50, 40, 250)
    return m


def house2():
    """A pilot's house over its boat store: an outside stair, a vine pergola and a skiff in the arch."""
    m = Asset("House2")
    w, d = 720, 600
    block_house(m, w, d, 490, density=0.5, courses=(246,))
    tiles(m, w, d, 490, 260, hip=False)
    with m.face(w, d, 0):
        m.prism(outline(200, 110, 88, -235), -9, 4, "tar")
        m.voussoirs(-235, 0, 200, 110, 88, "cap", 20, -8, 22)
        shutters(m, -245, 370, 58, 90, "2f5f8a", flowers=True)
        shutters(m, -45, 370, 58, 90, "2f5f8a", lit=False)
        shutters(m, 285, 370, 54, 90, "2f5f8a", closed=True)
        m.doorway(135, 98, 188, "2f5f8a", "cap", main=False, step=None, z=250, lamp=1)
        m.doorway(-30, 96, 190, "2f5f8a", "cap", lamp=None)
    rowboat(m, -235, -345, 0, 0, color=RED, length=230)
    # The stair runs down along the front, so its steps show from the south.
    m.put(160, -d / 2 - 45, 236, 210, 100, 14, "cap")
    m.put(68, -d / 2 - 82, 0, 22, 22, 236, "cap")
    m.box(160, -d / 2 - 92, 312, 210, 6, 6, "iron")
    for u in spaced(204, 8):
        m.put(160 + u, -d / 2 - 92, 250, 4, 4, 62, "iron")
    for i in range(8):
        m.put(282 + i * 34, -d / 2 - 45, 0, 34, 96, 220 - i * 28, "stone")
        m.put(282 + i * 34, -d / 2 - 45, 220 - i * 28, 36, 100, 8, "cap")
        m.put(282 + i * 34, -d / 2 - 92, 228 - i * 28, 4, 4, 62, "iron")
    m.beam((262, -d / 2 - 92, 314), (524, -d / 2 - 92, 94), 6, "iron")
    barrel(m, 130, -d / 2 - 50, 26, 66)
    barrel(m, 200, -d / 2 - 54, 26, 66, "tar", lid="tar")
    m.chimney(-240, 60, 600, 170, "lime", "cap", 50)
    m.solid(0, 0, w, d, 560)
    m.solid(-235, -355, 100, 220, 60)
    m.solid(300, -d / 2 - 46, 490, 100, 250)
    return m


def house3():
    """A net-mender's cottage: low, whitewashed, its porch the upturned hull of the old boat."""
    m = Asset("House3")
    w, d = 700, 500
    block_house(m, w, d, 240, wall="f2ecdf", density=0.16)
    tiles(m, w, d, 240, 180, hip=False, wall="f2ecdf")
    with m.face(w, d, 0):
        m.doorway(-40, 100, 190, RED, "cap", lamp=-1)
        shutters(m, -240, 135, 74, 80, RED, flowers=True)
        shutters(m, 225, 135, 74, 80, RED)
    with m.at(-40, -d / 2 - 60, 214):
        rowboat(m, 0, 0, 0, 90, flip=True, color=NAVY, length=250, w=150)
    for s in sides:
        m.put(-40 + s * 112, -d / 2 - 112, 0, 12, 12, 216, "wood")
    m.chimney(230, 60, 330, 130, "f2ecdf", "cap", 54)
    # Nets drying on poles.
    for x in (150, 380):
        m.put(x, -d / 2 - 130, 0, 10, 10, 150, "wood")
    with m.at(265, -d / 2 - 126, 0):
        m.box(0, 0, 146, 240, 7, 7, "wood")
        netting(m, 0, 144, 210, 100, 6)
    crate(m, -300, -d / 2 - 60, 50, goods="fish")
    m.solid(0, 0, w, d, 360)
    m.solid(265, -d / 2 - 130, 240, 26, 150)
    m.solid(-300, -d / 2 - 60, 52, 52, 45)
    return m


def house4():
    """A salt-and-oil merchant's walled house: L-plan, a lemon court, a cistern and a stubby look-out."""
    m = Asset("House4")
    m.put(60, 180, 0, 900, 360, 470, "lime")
    with m.at(60, 180):
        ashlar(m, 900, 360, 0, 470, 0.35)
        m.quoins(900, 360, 0, 470, "cap", 46, 36)
        tiles(m, 900, 360, 470, 130)
        with m.face(900, 360, 0):
            for x in (-60, 120, 300):
                shutters(m, x, 350, 56, 88, lit=x != 120)
            m.doorway(-50, 104, 196, GREEN, "cap", main=False, step=None, lamp=1)
            shutters(m, 230, 130, 74, 84)
        m.solid(0, 0, 900, 360, 540)
    with m.at(-310, -30):
        m.put(0, 0, 0, 340, 660, 600, "lime")
        ashlar(m, 340, 660, 0, 600, 0.4)
        m.quoins(340, 660, 0, 600, "cap", 46, 36)
        m.box(0, 0, 250, 352, 672, 12, "cap")
        with m.at(turn=90):
            tiles(m, 660, 340, 600, 120)
        with m.face(340, 660, 0):
            shutters(m, 0, 130, 88, 90, flowers=True)
            balcony(m, 0, 290, 200)
            m.doorway(0, 90, 170, GREEN, "cap", main=False, step=None, z=290, glass=True)
            shutters(m, 0, 535, 60, 70, lit=False)
        m.solid(0, 0, 340, 660, 660)
    # The lemon court behind its wall.
    m.put(185, -160, 0, 650, 320, 7, "paving")
    for x, ww in ((-60, 160), (330, 360)):
        m.put(x, -320, 0, ww, 34, 150, "stone")
        m.put(x, -320, 150, ww + 6, 44, 12, "cap")
        m.solid(x, -320, ww, 40, 160)
    m.put(500, -160, 0, 34, 330, 150, "stone")
    m.put(500, -160, 150, 44, 336, 12, "cap")
    m.solid(500, -160, 40, 340, 160)
    for x in (32, 138):
        m.put(x, -322, 0, 34, 44, 220, "cap")
    m.box(85, -322, 226, 160, 50, 16, "cap")
    m.enter(85, -400)
    for x, y in ((250, -160), (400, -110)):
        m.drum(x, y, 7, 34, 34, "clay", 8, 42)
        m.put(x, y, 40, 12, 12, 70, "wood")
        bush(m, x, y, 96, 62, "vine", 7, "lemon")
        for i in range(6):
            m.box(x + 40 * cos(i * 1.05), y - 34 + 8 * sin(i), 122 + 14 * (i % 3), 11, 11, 13, "lemon")
        m.solid(x, y, 70, 70, 140)
    m.chimney(420, 220, 560, 140, "lime", "cap", 50)
    return m


def shopfront(m, x, w, goods, cloth, z=0):
    """A stone arch with a counter across it, under a sail-cloth awning."""
    with m.at(x, 0, 0):
        m.box(0, -2, 110, w, 6, 220, "tar")
        m.box(0, -4, 150, w - 30, 4, 90, "b98a4a")
        for s in sides:
            m.put(s * (w / 2 + 12), -8, 0, 26, 24, 220, "cap")
        m.box(0, -8, 230, w + 56, 26, 22, "cap")
        m.put(0, -42, 0, w - 6, 72, 66, "board")
        for u in spaced(w - 20, max(3, round(w / 60))):
            m.put(u, -79, 0, 7, 4, 66, "beam")
        m.box(0, -44, 71, w + 8, 86, 9, "cap")
        with m.at(0, -44, 76):
            goods(m)
        m.awning(0, 262, w + 60, 116, cloth, drop=44, n=max(4, round(w / 44)))
        m.light(0, -90, 180)


def fishrow(m, w, n, color="fish"):
    for i in range(n):
        x = (i + 0.5) * w / n - w / 2
        m.box(x, 0, 5, 14, 52, 9, color, rz=0.12 * (-1) ** i)
        m.box(x + 2, 30, 5, 20, 9, 5, color, rz=0.12 * (-1) ** i)


def shop0():
    """Fishmonger: the morning's catch on marble, baskets of oysters, a net over the wall."""
    m = Asset("Shop0")
    w, d = 700, 600
    block_house(m, w, d, 480, density=0.35, courses=(262,))
    tiles(m, w, d, 480, 160)

    def goods(m):
        fishrow(m, 200, 8)
        m.put(140, 0, 0, 60, 60, 12, "clay")
        pile(m, 140, 0, 8, 50, 50, "rock", 12)
    with m.face(w, d, 0):
        shopfront(m, 90, 360, goods, ("2f5f8a", WHITE))
        m.doorway(-230, 100, 176, "2f5f8a", "cap", arch=48, lamp=-1)
        m.sign(-125, 268, NAVY, FISH, INK, 74, 60)
        for x in (-220, 0, 220):
            shutters(m, x, 372, 58, 92, "2f5f8a", lit=x != 0)
    for i, x in enumerate((-20, 40, 100)):
        basket(m, x, -d / 2 - 140, 0, 27, ("fish", "rock", "d98a6a")[i], "rope", h=26)
    barrel(m, 320, -d / 2 - 70, 27, 60, lid="fish")
    m.dormer(130, -190, 505, 100, 84, 150, "tile", "lime", "cap")
    m.chimney(-230, 100, 560, 130, "lime", "cap", 50)
    m.solid(0, 0, w, d, 560)
    m.solid(90, -d / 2 - 42, 370, 86, 80)
    m.solid(320, -d / 2 - 70, 54, 54, 60)
    m.solid(40, -d / 2 - 140, 180, 54, 40)
    return m


def shop1():
    """Ship's chandler: rope by the coil, lanterns by the row, an anchor against the wall."""
    m = Asset("Shop1")
    w, d = 820, 560
    block_house(m, w, d, 270, wall="lime", density=0.5)
    m.put(-150, 0, 270, 520, d, 210, "lime")
    with m.at(-150):
        ashlar(m, 520, d, 270, 210, 0.35)
        m.quoins(520, d, 270, 210, "cap", 44, 34)
        tiles(m, 520, d, 480, 150)
        with m.face(520, d, 0):
            for x in (-150, 0, 150):
                shutters(m, x, 380, 56, 90, RED, lit=x != -150)
    with m.at(265):
        m.lean(330, -d / 2 - 30, 290, d / 2, 440, "tile", lap=11, cols=4)
        m.prism([(-155, 270), (155, 270), (155, 272), (-155, 272)], -d / 2, d / 2, "lime")

    def goods(m):
        for i in range(4):
            coil(m, -140 + i * 62, 0, 4, 26, 2)
        for x in (105, 145):
            ship_lantern(m, x, -4, 28, 0.8)
    with m.face(w, d, 0):
        shopfront(m, -140, 360, goods, (RED, WHITE))
        m.doorway(155, 104, 178, RED, "cap", arch=48, lamp=None)
        m.sign(65, 270, NAVY, COIL, INK, 74, 60)
        for i, z in enumerate((190, 190, 190)):
            m.box(262 + i * 46, -16, z + 34, 5, 32, 5, "iron")
            ship_lantern(m, 262 + i * 46, -30, z, 0.8)
    anchor(m, 330, -d / 2 - 40, 0, 1.05, tilt=0.16)
    chain(m, [(330, -d / 2 - 22, 170), (270, -d / 2 - 50, 60), (240, -d / 2 - 70, 12)], 16)
    coil(m, -365, -d / 2 - 80, 0, 38, 4)
    coil(m, -300, -d / 2 - 150, 0, 32, 2)
    m.solid(0, 0, w, d, 420)
    m.solid(-140, -d / 2 - 42, 370, 86, 80)
    m.solid(330, -d / 2 - 40, 130, 60, 150)
    m.solid(-365, -d / 2 - 80, 70, 70, 50)
    return m


def shop2():
    """Salvage dealer: a figurehead for a sign, brass from the deep, a diver's helmet in the window."""
    m = Asset("Shop2")
    w, d = 620, 680
    block_house(m, w, d, 500, wall="lime", density=0.4, courses=(262,))
    with m.at(turn=90):
        tiles(m, d, w, 500, 230, hip=False)

    def goods(m):
        for i, x in enumerate((-110, -52, 6)):
            m.drum(x, 0, 0, 16, 12, "brass", 10, 21)
            m.drum(x, 0, 12, 21, 18, "brass", 10, 12)
            m.box(x, -20, 18, 16, 6, 12, "glass")
        for i in range(3):
            m.box(60 + i * 34, 4, 12, 22, 34, 24, "brass" if i % 2 else "sea")
    with m.face(w, d, 0):
        shopfront(m, 75, 320, goods, ("3b7d74", WHITE))
        m.doorway(-205, 100, 178, NAVY, "cap", arch=48, lamp=-1)
        for x in (-175, 175):
            shutters(m, x, 385, 58, 92, "3b7d74", lit=x > 0)
        shutters(m, 0, 385, 58, 92, "3b7d74")
        m.window(0, 590, 60, 60, arch=30, frame="cap", sill="cap")
        m.sign(-100, 268, NAVY, HELM, INK, 74, 60)
    # The figurehead leans out from the corner.
    with m.at(w / 2 - 20, -d / 2, 300, 0):
        m.beam((0, 6, -20), (0, -50, 40), 34, "3b7d74", 34)
        m.beam((0, -46, 36), (0, -70, 78), 30, "e8c9a2", 30)
        m.box(0, -78, 100, 30, 32, 34, "e8c9a2")
        m.box(0, -68, 108, 38, 34, 36, "e0b36a")
        for s in sides:
            m.beam((s * 18, -52, 60), (s * 24, -20, 10), 10, "e8c9a2")
    with m.at(-345, -d / 2 - 30, 0):
        m.drum(0, 0, 0, 38, 44, "brass", 10, 30)
        m.drum(0, 0, 44, 30, 16, "brass", 10, 12)
        m.box(0, 0, 66, 10, 10, 14, "iron")
    for i in range(5):
        m.box(170 + i * 24, -d / 2 - 130 - (i % 2) * 14, 12, 40, 60, 10, "wood", rz=0.5 * i, rx=0.1)
    m.chimney(-200, 140, 600, 160, "lime", "cap", 50)
    m.solid(0, 0, w, d, 600)
    m.solid(75, -d / 2 - 42, 330, 86, 80)
    m.solid(-345, -d / 2 - 30, 76, 76, 70)
    return m


def inn():
    """The Slack Tide: an arcaded quay front, a sail-shaded terrace and a ship's stern built into the wall."""
    m = Asset("Inn")
    w, d = 1500, 760
    m.put(0, 60, 0, w, d - 120, 260, "lime")
    with m.face(w, d, 0):
        m.arches(w, 0, 262, 7, "lime", "cap", thick=44, pier=48)
    for s in sides:
        m.put(s * (w / 2 - 22), -320, 0, 44, 120, 262, "lime")
    m.put(0, 0, 0, w, d, 8, "paving")
    m.put(0, 0, 258, w + 24, d + 24, 16, "cap")
    m.put(0, 20, 274, w, d - 40, 440, "lime")
    with m.at(0, 20):
        ashlar(m, w, d - 40, 274, 440, 0.3)
        m.quoins(w, d - 40, 274, 440, "cap", 50, 36)
        m.box(0, 0, 500, w + 12, d - 28, 12, "cap")
        tiles(m, w, d - 40, 714, 200, cols=14)
        with m.face(w, d - 40, 0):
            for x in (-640, -500, 500, 640):
                shutters(m, x, 385, 54, 96, NAVY, lit=abs(x) > 550)
            for x in (-640, -500, -340, 340, 500, 640):
                shutters(m, x, 600, 54, 90, NAVY, lit=x in (-500, 340, 640), closed=x == -340)
            for x in (-330, 330):
                balcony(m, x, 290, 180)
                m.doorway(x, 90, 170, NAVY, "cap", main=False, step=None, z=290, glass=True)
    # The stern gallery of a wreck, windows blazing.
    with m.at(0, -330, 0):
        m.prism([(-190, 300), (190, 300), (230, 560), (-230, 560)], -110, 60, NAVY)
        m.prism([(-230, 560), (230, 560), (190, 640), (-190, 640)], -120, 60, WHITE)
        m.prism([(-150, 262), (150, 262), (190, 300), (-190, 300)], -80, 60, "wood")
        for z, ww, n in ((350, 340, 5), (470, 390, 5)):
            for i in range(n):
                x = (i + 0.5) * ww / n - ww / 2
                m.box(x, -112, z, ww / n - 14, 6, 74, "light")
                m.box(x, -115, z, 4, 4, 74, WHITE)
                m.box(x, -115, z + 8, ww / n - 14, 4, 4, WHITE)
            m.box(0, -116, z - 48, ww + 30, 16, 14, "brass")
        m.box(0, -124, 598, 250, 9, 60, NAVY)
        m.emblem(-76, -131, 598, ANCHOR, 5.4, INK)
        m.emblem(0, -131, 598, WHEEL, 5.4, INK)
        m.emblem(76, -131, 598, ANCHOR, 5.4, INK)
        m.hip(400, 210, 640, 70, "tile", over=20, cap="brass", rows=3, cols=4)
        for s in sides:
            ship_lantern(m, s * 205, -130, 670, 1.5)
    with m.at(0, -240, 0), m.face(w, 0.1, 0):
        m.doorway(0, 150, 200, NAVY, "cap", double=True, main=False, step=None, glass=True)
        for x in (-642, -428, -214, 214, 428, 642):
            m.window(x, 130, 110, 110, bars=(2, 1), frame="cap", sill="cap", lit=x not in (-214, 642))
    m.enter(0, -d / 2 - 90)
    for x in (-480, 480):
        for t in sides:
            m.put(x + t * 200, -d / 2 - 260, 0, 11, 11, 220, "wood")
        m.panel([(x - 210, -d / 2 - 270, 214), (x + 210, -d / 2 - 270, 214), (x + 180, -d / 2 - 14, 270), (x - 180, -d / 2 - 14, 270)], 5,
                WHITE if x < 0 else "d8674f")
        for i in range(3):
            q = -d / 2 - 214 + i * 70
            m.panel([(x - 206 + i * 8, q, 230 + i * 15), (x + 206 - i * 8, q, 230 + i * 15), (x + 205 - i * 8, q + 24, 236 + i * 15), (x - 205 + i * 8, q + 24, 236 + i * 15)], 5, NAVY)
        for u in (-90, 90):
            table(m, x + u, -d / 2 - 160, 110, 74)
            m.solid(x + u, -d / 2 - 160, 110, 74, 76)
            stool(m, x + u, -d / 2 - 226)
        m.light(x, -d / 2 - 160, 190)
    for x in (-720, 720):
        barrel(m, x, -d / 2 - 60, 28, 72)
        m.solid(x, -d / 2 - 60, 54, 54, 72)
    for x in (-560, 560):
        m.chimney(x, 180, 830, 150, "lime", "cap", 56)
    m.solid(0, 70, w, d - 140, 760)
    for i in range(8):
        m.solid(-w / 2 + i * w / 7, -d / 2 + 22, 48, 44, 260)
    return m


def hall():
    """Sound Pilots: gig-boat arches, a great wheel over the door and the lamp tower that calls the harbour."""
    m = Asset("Hall")
    w, d = 2150, 1200
    m.put(0, 60, 0, w, d - 120, 470, "lime")
    m.solid(0, 60, w, d - 120, 560)
    with m.at(0, 60):
        ashlar(m, w, d - 120, 0, 470, 0.4)
        m.quoins(w, d - 120, 0, 470, "cap", 60, 38)
        m.box(0, 0, 262, w + 14, d - 106, 16, "cap")
        tiles(m, w, d - 120, 470, 330, cols=18, rows=13, ridge=1300)
        with m.face(w, d - 120, 0):
            for s in sides:
                for i, x in enumerate((420, 680, 940)):
                    m.prism(outline(190, 120, 88, s * x), -9, 4, "tar")
                    m.voussoirs(s * x, 0, 190, 120, 88, "cap", 18, -8, 22)
                    shutters(m, s * x, 372, 66, 104, NAVY, lit=i != 1)
                for x in (550, 810):
                    m.banner(s * x, 440, 82, 200, NAVY, WHITE, WHEEL, INK, y=-20)
    for s in sides:
        rowboat(m, s * 420, -590, 0, 0, color=(NAVY if s > 0 else RED), length=280, w=100)
        rowboat(m, s * 940, -590, 0, 0, color=("3b7d74" if s > 0 else NAVY), length=280, w=100)
        m.solid(s * 420, -590, 100, 270, 60)
        m.solid(s * 940, -590, 100, 270, 60)
        coil(m, s * 680, -550, 0, 40, 4)
        m.solid(s * 680, -550, 78, 78, 50)
    # The pilot tower rises straight out of the front.
    with m.at(0, -430, 0):
        s0 = 560
        m.put(0, 0, 0, s0, 420, 760, "stone")
        ashlar(m, s0, 420, 0, 760, 0.45)
        m.quoins(s0, 420, 0, 760, "cap", 60, 40)
        for z in (300, 760):
            m.box(0, 0, z, s0 + 24, 444, 20, "cap")
        m.put(0, 0, 770, s0 - 130, 330, 330, "stone")
        with m.at(0, 0):
            ashlar(m, s0 - 130, 330, 770, 330, 0.45)
            m.quoins(s0 - 130, 330, 770, 330, "cap", 50, 38)
        with m.face(s0, 420, 0):
            m.doorway(0, 180, 170, NAVY, "cap", arch=92, double=True, lamp=None, step=None, main=False)
            for t in sides:
                m.box(t * 190, -14, 250, 6, 40, 6, "iron")
                ship_lantern(m, t * 190, -30, 212, 1.4)
            # The wheel: a real ship's wheel, taller than a door.
            with m.at(0, -22, 520):
                for i in range(16):
                    a = tau * i / 16
                    m.box(130 * cos(a), 0, 130 * sin(a), 24, 18, 53, "wood", ry=-a)
                    if i % 2 == 0:
                        m.beam((20 * cos(a), 0, 20 * sin(a)), (186 * cos(a), 0, 186 * sin(a)), 13, "wood")
                        m.box(168 * cos(a), 0, 168 * sin(a), 40, 17, 17, "board", ry=-a)
                    m.box(108 * cos(a), -8, 108 * sin(a), 8, 6, 43, "brass", ry=-a)
                m.prism([(36 * cos(tau * i / 10), 36 * sin(tau * i / 10)) for i in range(10)], -16, 8, "brass")
        with m.face(s0 - 130, 330, 0):
            for t in sides:
                m.window(t * 110, 900, 70, 110, arch=34, frame="cap", sill="cap")
        # The lamp room.
        m.put(0, 0, 1100, 500, 400, 20, "cap")
        for k in range(4):
            with m.face(490, 390, k, 1120):
                span = 490 if k % 2 == 0 else 390
                m.box(0, 8, 62, span, 8, 8, "iron")
                for x in spaced(span - 6, 9 if k == 0 else 4):
                    m.put(x, 8, 0, 6, 6, 60, "iron")
        m.drum(0, 0, 1120, 120, 40, "cap", 12)
        m.drum(0, 0, 1160, 96, 130, "light", 12)
        for i in range(12):
            a = tau * i / 12
            m.put(100 * cos(a), 100 * sin(a), 1160, 10, 10, 130, "iron", rz=a)
        m.drum(0, 0, 1221, 101, 8, "iron", 12)
        m.drum(0, 0, 1290, 130, 16, "cap", 12)
        m.dome(0, 0, 1306, 122, 110, "sea", 12, 5, ribs="brass", ribsize=7)
        m.light(0, -140, 1230, "ffd9a0")
        m.solid(0, 0, s0, 420, 900)
    m.stairs(0, -700, 320, 1, 9, 60, "cap")
    m.enter(0, -720)
    for x in (-760, 760):
        m.chimney(x, 200, 660, 190, "lime", "cap", 66)
    return m


def court():
    """The Magistrate's harbour court: a loggia of carved arches, a sea-fort drum and the freeholds' clock."""
    m = Asset("Court")
    m.put(0, 0, 0, 3700, 2300, 36, "stone")
    m.put(0, 0, 36, 3640, 2240, 10, "paving")
    m.quoins(3700, 2300, 0, 36, "cap", 90, 36)
    with m.at(0, 150, 46):
        # The palace: open arcade below, paired windows above.
        w, d = 2000, 1300
        m.put(0, 120, 0, w, d - 240, 340, "lime")
        with m.face(w, d, 0):
            m.arches(w, 0, 344, 9, "lime", "cap", thick=56, pier=52)
        for s in sides:
            m.put(s * (w / 2 - 28), -540, 0, 56, 240, 344, "lime")
        m.put(0, 0, 340, w + 34, d + 34, 22, "cap")
        m.put(0, 0, 362, w, d, 350, "lime")
        ashlar(m, w, d, 362, 350, 0.3)
        m.quoins(w, d, 362, 350, "cap", 60, 40)
        with m.face(w, d, 0):
            for i, x in enumerate(spaced(w - 260, 8)):
                for t in sides:
                    m.window(x + t * 34, 510, 50, 130, arch=30, frame="cap", sill="cap", lit=(i + (t > 0)) % 3 != 0, bars=(0, 2))
                m.drum(x, -8, 440, 6, 140, "cap", 6)
                m.voussoirs(x, 440, 140, 152, 70, "cap", 12, -10, 14, jambs=False)
        tiles(m, w, d, 712, 300, cols=16, rows=11)
        m.solid(0, 110, w, d - 220, 900)
        for i in range(10):
            m.solid(-w / 2 + i * w / 9, -d / 2 + 28, 52, 56, 340)
        # Centre: the clock gable and the magistrates' balcony.
        with m.at(0, -d / 2 + 40, 0):
            ww = 620
            m.put(0, 0, 362, ww, 180, 560, "stone")
            with m.face(ww, 180, 0):
                m.stones(ww, 362, 560, "stone", 38, 0.5)
                balcony(m, 0, 400, 430, 90, flowers=False, color="cap")
                m.doorway(0, 130, 160, NAVY, "cap", arch=70, main=False, step=None, z=400, double=True, glass=True)
                for t in sides:
                    m.banner(t * 235, 660, 100, 230, RED, "gold", TWIN, INK, y=-14)
                n = 18
                for q, y, c in ((112, -12, "cap"), (94, -16, NAVY), (12, -26, "gold")):
                    m.prism([(q * cos(tau * i / n), 770 + q * sin(tau * i / n)) for i in range(n)], y, y + 10, c)
                for i in range(12):
                    a = tau * i / 12
                    m.box(78 * cos(a), -19, 770 + 78 * sin(a), 8, 5, 18 if i % 3 else 26, "gold", ry=pi / 2 - a)
                m.beam((0, -22, 770), (40, -22, 806), 9, "gold", 5)
                m.beam((0, -22, 770), (-16, -22, 838), 7, "gold", 5)
            m.put(0, 0, 922, ww + 36, 216, 22, "cap")
            m.prism([(-ww / 2 - 10, 944), (ww / 2 + 10, 944), (0, 1090)], -90, 90, "stone")
            for t in sides:
                m.beam((t * (ww / 2 + 16), -92, 946), (0, -92, 1100), 22, "cap", 24)
            m.finial(0, -80, 1100, "gold", 2.4)
            for t in sides:
                m.drum(t * (ww / 2 - 6), 0, 944, 26, 60, "cap", 8, 10)
        with m.at(0, -340, 0), m.face(w, 0.1, 0):
            m.doorway(0, 190, 210, NAVY, "cap", arch=96, double=True, main=False, step=None)
            for x in (-890, -667, -444, 444, 667, 890):
                m.window(x, 180, 100, 140, arch=50, frame="cap", sill="cap", lit=abs(x) != 667)
        for x in (-444, 0, 444):
            m.light(x, -500, 230)
        # East: the sea-fort drum with cannon ports and a chained mast.
        with m.at(1380, -60, 0):
            for i in range(9):
                m.ring(0, 0, i * 74, 440 - i * 6, 50, 73, "stone", 20, start=(i % 2) * pi / 20)
            m.drum(0, 0, 0, 440, 660, "lime", 20, 392)
            m.drum(0, 0, 666, 448, 26, "cap", 20)
            m.drum(0, 0, 692, 392, 5, "paving", 20)
            for i in range(20):
                a = tau * i / 20
                m.put(414 * cos(a), 414 * sin(a), 692, 50, 82, 60, "stone", rz=a)
            for a in (-2.3, -1.57, -0.84):
                with m.at(430 * cos(a), 430 * sin(a), 0, a * 180 / pi + 90):
                    m.window(0, 420, 74, 74, arch=30, frame="cap", sill="cap", lit=a == -1.57)
                    if a == -1.57:
                        m.banner(0, 344, 90, 200, RED, "gold", TWIN, INK, y=-34)
            m.drum(0, 0, 696, 190, 170, "lime", 14)
            m.cone(0, 0, 866, 240, 250, "tile", 14, 6)
            m.solid(0, 0, 820, 820, 760)
        # West: the bell tower.
        with m.at(-1330, 120, 0):
            s = 430
            m.put(0, 0, 0, s, s, 1250, "stone")
            ashlar(m, s, s, 0, 1250, 0.4)
            m.quoins(s, s, 0, 1250, "cap", 56, 42)
            for z in (420, 840, 1250):
                m.box(0, 0, z, s + 26, s + 26, 20, "cap")
            with m.face(s, s, 0):
                m.window(0, 250, 70, 130, arch=36, frame="cap", sill="cap")
                m.window(0, 620, 70, 130, arch=36, frame="cap", sill="cap", lit=False)
                m.window(0, 1010, 70, 130, arch=36, frame="cap", sill="cap")
            for i in sides:
                for j in sides:
                    m.put(i * 170, j * 170, 1260, 80, 80, 220, "stone")
            m.drum(0, 0, 1330, 88, 96, "brass", 12, 46)
            m.put(0, 0, 1420, 380, 26, 24, "wood")
            m.put(0, 0, 1480, s + 40, s + 40, 22, "cap")
            m.hip(s, s, 1502, 250, "tile", over=26, ridge=0, cap="tile", rows=6, cols=5)
            m.finial(0, 0, 1770, "gold", 2.6)
            m.solid(0, 0, s, s, 1300)
        m.put(-1080, 180, 0, 120, 700, 420, "lime")
        with m.at(-1080, 180), m.at(turn=90):
            tiles(m, 700, 120, 420, 60, over=16)
    # A compass rose laid into the forecourt, and cypresses along the terrace.
    for i in range(16):
        a, long = tau * i / 16, 250 if i % 4 == 0 else 180 if i % 2 == 0 else 120
        m.beam((40 * cos(a), -830 + 40 * sin(a), 45), (long * cos(a), -830 + long * sin(a), 45), 5,
               NAVY if i % 4 == 0 else "tile" if i % 2 == 0 else "sea", 42 if i % 2 == 0 else 24)
    m.ring(0, -830, 44, 300, 22, 4, "rock", 24, gap=0)
    m.drum(0, -830, 44, 54, 5, "cap", 16)
    for s in sides:
        for y in (-1040, -560, -300, 760, 1000):
            with m.at(s * 1720, y, 46):
                m.drum(0, 0, 0, 40, 12, "cap", 8)
                m.drum(0, 0, 10, 40, 150, "olive", 7, 54)
                m.drum(0, 0, 160, 54, 260, "olive", 7, 4)
                m.solid(0, 0, 70, 70, 300)
    # The first harbour chain laid in a ring round a great anchor.
    for s in sides:
        with m.at(s * 1020, -830, 46):
            m.drum(0, 0, 0, 190, 26, "cap", 14)
            m.drum(0, 0, 26, 160, 8, "sea", 14)
            if s < 0:
                m.drum(0, 0, 26, 70, 40, "rock", 8)
                anchor(m, 0, 0, 60, 2.0, tilt=0.12)
            else:
                for i in range(3):
                    m.drum(0, 0, 26 + i * 34, 64 - i * 12, 34, "rock", 8)
                m.drum(0, 0, 128, 60, 34, "chain", 10)
                m.box(0, 0, 145, 190, 22, 22, "wood")
                m.box(0, 0, 145, 22, 190, 22, "wood")
            chain(m, [(214 * cos(a), 214 * sin(a), 12) for a in (tau * i / 12 for i in range(13))], 26)
            m.solid(0, 0, 330, 330, 200)
        for y in (-1080, -620):
            m.put(s * 420, y, 46, 60, 60, 40, "cap")
            m.drum(s * 420, y, 86, 14, 150, "iron", 8, 10)
            ship_lantern(m, s * 420, y, 262, 1.5)
            m.solid(s * 420, y, 60, 60, 240)
    m.stairs(0, -1240, 800, 3, 15, 34, "cap")
    m.enter(0, -1275)
    return m


def landmark():
    """The Long Walk: sixty metres of ropewalk, a hemp tower at one end, strands laid in the open bays."""
    m = Asset("Landmark", (6000, 1000))
    L, d = 5100, 520
    with m.at(400, 120, 0):
        m.put(0, 60, 0, L, d - 120, 300, "lime")
        m.put(0, 0, 0, L, d, 10, "paving")
        m.put(0, 0, 300, L, d, 230, "lime")
        m.box(0, 0, 306, L + 14, d + 14, 18, "cap")
        with m.face(L, d, 0):
            # Alternate closed brick and open bays where the rope is laid.
            n = 17
            for i in range(n + 1):
                x = -L / 2 + i * L / n
                m.put(min(max(x, -L / 2 + 28), L / 2 - 28), 24, 0, 56, 60, 300, "stone")
                m.put(min(max(x, -L / 2 + 28), L / 2 - 28), 22, 262, 72, 70, 18, "cap")
            m.stones(L, 324, 200, "stone", 40, 0.2)
            for i in range(n):
                x = -L / 2 + (i + 0.5) * L / n
                m.window(x, 425, 80, 120, bars=(2, 2), frame="cap", sill="cap", lit=i % 3 != 1)
                m.box(x, 14, 292, L / n - 40, 40, 20, "wood")
        with m.at(0, -140, 0), m.face(L, 0.1, 0):
            for i in range(17):
                x = -L / 2 + (i + 0.5) * L / 17
                if i % 4 == 2:
                    m.window(x, 170, 120, 110, bars=(3, 1), frame="cap", sill="cap")
        # Three strands running the whole length, on trestles.
        for j in range(3):
            m.box(0, -215 + j * 34, 84, L - 340, 13, 13, "rope")
        for i in range(17):
            x = -L / 2 + 200 + i * (L - 400) / 16
            m.put(x, -182, 0, 14, 130, 70, "beam")
            m.box(x, -182, 74, 22, 144, 10, "wood")
            for j in range(4):
                m.put(x, -240 + j * 38, 78, 8, 8, 24, "wood")
        for s in sides:
            with m.at(s * (L / 2 - 130), -182, 0):
                m.put(0, 0, 0, 90, 130, 60, "tar")
                m.drum(0, 0, 60, 16, 40, "iron", 8)
                wheel(m, -s * 52, 0, 96, 66, "wood", "iron", 12)
        m.gable(L, d, 530, 230, "tile", over=30, side=20, wall="lime", edge="cap", cap="tile", lap=11, rows=8, cols=38)
        for i in range(8):
            m.dormer(-L / 2 + 330 + i * (L - 660) / 7, -220, 566, 120, 92, 160, "tile", "lime", "cap", lit=i % 2 == 0)
        m.solid(0, 0, L, d, 700)
        # Finished rope and cart along the quay side.
        for i, x in enumerate((-1900, -1000, 300, 1500)):
            for q in range(2):
                coil(m, x + q * 96, -d / 2 - 70, 0, 44, 4 - q)
            m.solid(x + 48, -d / 2 - 70, 180, 88, 55)
        for i in range(8):
            m.light(-L / 2 + (2 * i + 1.5) * L / 17, -200, 220)
        for x in (-1450, 900, 2100):
            for t in sides:
                m.drum(x + t * 40, -d / 2 - 80, 0, 34, 7, "wood", 10)
                m.drum(x + t * 40, -d / 2 - 80, 7, 22, 60, "rope", 10)
                m.drum(x + t * 40, -d / 2 - 80, 67, 34, 7, "wood", 10)
            m.solid(x, -d / 2 - 80, 150, 70, 74)
    # The hatchelling house, where hemp is combed.
    with m.at(-2560, 40, 0):
        w, dd = 780, 820
        m.put(0, 0, 0, w, dd, 860, "lime")
        for k in (0, 1, 3):
            with m.face(w, dd, k):
                span = w if k == 0 else dd
                m.stones(span, 0, 860, "stone", 40, 0.35 if k == 0 else 0.2)
                for z in (290, 570):
                    m.box(0, -5, z, span + 12, 16, 18, "cap")
        m.quoins(w, dd, 0, 860, "cap", 60, 40)
        with m.face(w, dd, 0):
            m.doorway(0, 220, 170, NAVY, "cap", arch=108, double=True, lamp=1)
            for x in (-270, 270):
                m.window(x, 160, 110, 120, bars=(2, 2), arch=30, frame="cap", sill="cap")
            for z in (430, 710):
                for x in (-270, -90, 90, 270):
                    m.window(x, z, 86, 130, bars=(2, 2), frame="cap", sill="cap", lit=(x + z) % 4 != 0)
            m.box(0, -9, 566, 330, 12, 76, NAVY)
            m.emblem(-110, -17, 566, COIL, 8, INK)
            m.emblem(0, -17, 566, ANCHOR, 7, INK)
            m.emblem(110, -17, 566, COIL, 8, INK)
        tiles(m, w, dd, 860, 220, ridge=160, cols=8)
        m.put(0, 0, 1050, 190, 190, 130, "lime")
        with m.face(190, 190, 0):
            m.window(0, 1115, 90, 70, frame="cap", sill="cap")
        m.hip(190, 190, 1180, 110, "tile", over=22, ridge=0, cap="tile", rows=3, cols=3)
        m.beam((0, 0, 1290), (0, 0, 1420), 8, "iron")
        m.box(34, 0, 1400, 70, 5, 34, RED)
        m.solid(0, 0, w, dd, 900)
        for x, y, z in ((-300, -470, 0), (-215, -480, 0), (-258, -475, 50)):
            bale(m, x, y, z, 80, 58, 48, "hemp", "wood")
        m.solid(-258, -475, 180, 64, 90)
    return m


def tower():
    """A chain tower: the harbour chain runs in through its mouth to a capstan, a beacon burns on top."""
    m = Asset("Tower")
    m.drum(0, 0, 0, 340, 90, "rock", 16, 320)
    for i in range(10):
        m.ring(0, 0, 80 + i * 76, 290 - i * 7, 46, 75, "stone", 18, start=(i % 2) * pi / 18)
    m.drum(0, 0, 80, 296, 760, "lime", 18, 222)
    m.drum(0, 0, 840, 262, 30, "cap", 18)
    for i in range(18):
        a = tau * i / 18
        m.put(238 * cos(a), 238 * sin(a), 780, 60, 30, 60, "cap", rz=a)
    for i in range(12):
        a = tau * i / 12
        m.put(238 * cos(a), 238 * sin(a), 870, 44, 74, 54, "stone", rz=a)
    m.drum(0, 0, 870, 130, 110, "lime", 12)
    m.drum(0, 0, 980, 150, 16, "cap", 12)
    m.drum(0, 0, 996, 60, 26, "iron", 10, 92)
    fire(m, 0, 0, 1020, 2.2)
    m.light(0, -80, 1080, "ff9a4a")
    with m.at(0, -306, 0):
        m.prism(outline(130, 60, 62, -86, 70), -8, 6, "tar")
        m.voussoirs(-86, 70, 130, 60, 62, "cap", 20, -10, 24)
    m.put(100, -300, 0, 140, 100, 236, "stone")
    m.put(100, -302, 236, 160, 116, 14, "cap")
    with m.at(0, -350, 0):
        m.doorway(100, 92, 160, NAVY, "cap", arch=42, lamp=1)
    with m.at(0, -290, 0):
        for z, lit in ((360, True), (560, False)):
            m.window(0, z, 50, 100, arch=26, frame="cap", sill="cap", lit=lit)
        for s in sides:
            m.banner(s * 118, 640, 78, 210, RED, "gold", TWIN, INK, y=12)
    chain(m, [(-86, -300, 110), (-100, -350, 56), (-150, -400, 14), (-300, -430, 12)], 34)
    m.put(-300, -430, 0, 90, 70, 40, "rock")
    m.solid(0, 0, 600, 600, 900)
    m.solid(-300, -430, 90, 70, 50)
    return m


def wall():
    """Battered curtain wall of pale stone with a paved walk and swallow-tail merlons."""
    m = Asset("Wall", (800, 300))
    m.put(0, 20, 0, 800, 180, 520, "lime")
    for i in range(4):
        m.put(0, -70 - (3 - i) * 5, i * 60, 800, 30 + (3 - i) * 10, 60, "stone")
        with m.at(0, -85 - (3 - i) * 10, 0):
            m.stones(800, i * 60, 60, "stone", 30, 0.6)
    with m.at(0, -70, 0):
        m.stones(800, 240, 280, "stone", 40, 0.5)
        m.box(0, -4, 492, 800, 22, 18, "cap")
        for x in spaced(720, 10):
            m.box(x, -8, 470, 22, 28, 26, "cap")
    m.put(0, 10, 520, 800, 220, 14, "paving")
    m.put(0, -84, 534, 800, 34, 44, "stone")
    for i in range(6):
        x = -400 + (i + 0.5) * 800 / 6
        m.put(x, -84, 578, 76, 34, 44, "stone")
        m.put(x, -84, 622, 84, 42, 9, "cap")
    m.put(0, 108, 534, 800, 20, 40, "stone")
    m.solid(0, 5, 800, 230, 640)
    return m


def wall_tower():
    m = Asset("WallTower")
    for i in range(8):
        m.ring(0, 0, i * 80, 312 - i * 8, 44, 79, "stone", 18, start=(i % 2) * pi / 18)
    m.drum(0, 0, 0, 312, 640, "lime", 18, 252)
    m.drum(0, 0, 640, 296, 26, "cap", 18)
    for i in range(14):
        a = tau * i / 14
        m.put(270 * cos(a), 270 * sin(a), 666, 40, 78, 58, "stone", rz=a)
        m.put(270 * cos(a), 270 * sin(a), 724, 48, 86, 9, "cap", rz=a)
    m.drum(0, 0, 666, 150, 130, "lime", 12)
    with m.at(0, -146, 0):
        m.window(0, 735, 60, 70, frame="cap", sill="cap")
    m.cone(0, 0, 796, 200, 190, "tile", 14, 5)
    with m.at(0, -310, 0):
        m.window(0, 300, 40, 100, arch=22, frame="cap", sill="cap")
        m.banner(0, 580, 96, 210, RED, "gold", TWIN, INK, y=10)
    m.solid(0, 0, 590, 590, 720)
    return m


def gate():
    m = Asset("Gate", (800, 560))
    for s in sides:
        with m.at(s * 300):
            m.put(0, 0, 0, 200, 500, 640, "lime")
            ashlar(m, 200, 500, 0, 640, 0.5)
            m.quoins(200, 500, 0, 640, "cap", 50, 40)
            m.box(0, 0, 330, 212, 512, 16, "cap")
            m.solid(0, 0, 200, 500, 720)
            with m.face(200, 500, 0):
                m.window(0, 470, 44, 96, arch=24, frame="cap", sill="cap")
                ship_lantern(m, 0, -34, 236, 1.3)
                m.box(0, -18, 276, 6, 36, 6, "iron")
        # Chains that once dropped the drawbridge.
        chain(m, [(s * 170, -252, 470), (s * 186, -276, 200)], 18)
    points = outline(400, 250, 190)[2:]
    for (a, c), (e, f) in zip(points, points[1:]):
        if a - e > 1:
            m.prism([(e, f), (a, c), (a, 640), (e, 640)], -220, 220, "lime")
    with m.at(0, -220, 0):
        m.voussoirs(0, 0, 396, 250, 190, "cap", 28, -8, 30, jambs=False)
        for i in range(8):
            m.box(-172 + i * 49, 60, 390, 10, 10, 130, "iron")
        m.box(0, 60, 372, 390, 10, 10, "iron")
        m.box(0, -8, 545, 150, 12, 130, RED)
        m.emblem(0, -16, 545, TWIN, 15, INK)
    m.put(0, 0, 640, 800, 520, 22, "cap")
    with m.at(0, -238, 662):
        m.crenels(790, 0, "stone", 56, 52, 40)
    m.put(0, 40, 662, 520, 300, 130, "lime")
    with m.at(0, 40):
        with m.face(520, 300, 0):
            for x in (-160, 0, 160):
                m.window(x, 730, 60, 76, frame="cap", sill="cap")
        m.hip(520, 300, 792, 130, "tile", over=28, cap="tile")
    return m


def well():
    """A domed town fountain: water from carved masks into a ring of basins."""
    m = Asset("Well")
    m.drum(0, 0, 0, 310, 14, "cap", 16)
    m.drum(0, 0, 14, 270, 14, "stone", 16)
    m.ring(0, 0, 28, 236, 26, 50, "stone", 16, gap=0)
    m.ring(0, 0, 78, 238, 36, 10, "cap", 16, gap=0)
    m.drum(0, 0, 28, 224, 34, "sea", 16)
    m.drum(0, 0, 28, 150, 210, "lime", 16)
    for i in range(16):
        a = tau * i / 16
        m.drum(150 * cos(a), 150 * sin(a), 28, 12, 200, "cap", 8)
        b = a + pi / 16
        if sin(b) < 0.3 and i % 2 == 0:
            with m.at(150 * cos(b), 150 * sin(b), 0, b * 180 / pi + 90):
                m.box(0, -4, 146, 38, 12, 42, "rock")
                m.box(0, -14, 136, 9, 24, 8, "brass")
                m.box(0, -28, 100, 8, 5, 66, "a5d3d6")
    m.drum(0, 0, 238, 178, 20, "cap", 16)
    m.dome(0, 0, 258, 166, 130, "stone", 16, 6, finial="gold")
    m.solid(0, 0, 440, 440, 300)
    return m


def stall0():
    def goods(m):
        with m.at(-40, -40, 82):
            fishrow(m, 180, 7)
        with m.at(98, -40, 82):
            m.put(0, 0, 0, 76, 70, 12, "wood")
            pile(m, 0, 0, 8, 64, 58, "d98a6a", 14)
        basket(m, -110, -116, 0, 25, "rock", "rope")
        basket(m, -52, -116, 0, 25, "fish", "rope")
    return make_stall("Stall0", goods, ("2f5f8a", WHITE))


def stall1():
    def goods(m):
        for i, g in enumerate(("lemon", "olive", "lemon", "d8674f")):
            m.box(-99 + i * 66, -40, 90, 60, 76, 14, "board", rx=0.18)
            with m.at(-99 + i * 66, -40, 92):
                pile(m, 0, 0, 0, 52, 64, g, 14)
        for x in (-112, -72):
            pot(m, x, -118, 0, 17, 44, "clay")
        crate(m, 100, -118, 48, goods="lemon")
    return make_stall("Stall1", goods, ("d6a13a", WHITE))


def lamp():
    m = Asset("Lamp")
    m.drum(0, 0, 0, 27, 30, "cap", 8, 22)
    m.drum(0, 0, 30, 9, 190, "iron", 8, 7)
    m.drum(0, 0, 90, 13, 10, "brass", 8)
    m.box(26, 0, 222, 66, 7, 7, "iron")
    m.beam((4, 0, 180), (44, 0, 220), 5, "iron")
    m.drum(0, 0, 220, 10, 20, "brass", 8, 2)
    ship_lantern(m, 52, 0, 178, 1.15)
    m.solid(0, 0, 44, 44, 240)
    return m


def fence():
    """Quay bollards slung with chain."""
    m = Asset("Fence", (400, 44))
    for x in (-180, 0, 180):
        m.drum(x, 0, 0, 20, 12, "cap", 8)
        m.drum(x, 0, 12, 15, 72, "stone", 8, 12)
        m.drum(x, 0, 84, 19, 14, "cap", 8, 8)
    for a in (-180, 0):
        points = [(a + 180 * t, 0, 70 - 120 * t * (1 - t)) for t in (0, 0.25, 0.5, 0.75, 1)]
        chain(m, points, 14)
    for s in sides:
        m.box(s * 192, 0, 70, 16, 5, 12, "chain")
    m.solid(0, 0, 400, 40, 100)
    return m


def prop0():
    """A ship's anchor and its chain, hauled up to dry."""
    m = Asset("Prop0")
    m.put(0, 20, 0, 170, 60, 26, "rock")
    anchor(m, 0, -20, 24, 1.15, tilt=0.42)
    chain(m, [(0, 74, 180), (60, 60, 90), (110, 20, 14), (90, -60, 12), (10, -84, 12), (-90, -60, 12), (-120, 20, 12)], 22)
    m.solid(0, 20, 190, 110, 150)
    return m


def prop1():
    """A capstan with its bars shipped, and a fathom or two of new rope."""
    m = Asset("Prop1")
    m.drum(0, 0, 0, 74, 14, "wood", 12)
    m.drum(0, 0, 14, 36, 66, "wood", 10, 28)
    for i in range(6):
        a = tau * i / 6
        m.beam((36 * cos(a), 36 * sin(a), 14), (28 * cos(a), 28 * sin(a), 80), 7, "iron")
        m.beam((26 * cos(a), 26 * sin(a), 96), (120 * cos(a), 120 * sin(a), 96), 9, "board")
    m.drum(0, 0, 80, 42, 28, "tar", 12)
    m.drum(0, 0, 108, 30, 8, "brass", 12)
    m.drum(0, 0, 30, 40, 26, "rope", 12, 38)
    coil(m, 128, -76, 0, 36, 3)
    m.solid(0, 0, 150, 150, 110)
    m.solid(128, -76, 70, 70, 45)
    return m


def prop2():
    """A skiff keel-up on trestles, half painted."""
    m = Asset("Prop2")
    for y in (-70, 70):
        for s in sides:
            m.beam((s * 50, y, 0), (s * 22, y, 48), 8, "wood")
        m.box(0, y, 46, 110, 10, 9, "wood")
    rowboat(m, 0, 0, 48, 0, flip=True, color=RED, length=250, w=100)
    m.drum(86, -80, 0, 13, 20, "chain", 8, 15)
    m.drum(86, -80, 18, 12, 3, RED, 8)
    m.beam((84, -80, 14), (96, -86, 44), 4, "wood")
    m.solid(0, 0, 110, 230, 100)
    return m


def prop3():
    """Crab pots stacked by a heap of nets and floats."""
    m = Asset("Prop3")
    for x, y, z in ((-60, 20, 0), (24, 24, 0), (-18, 22, 50), (-70, -46, 0)):
        with m.at(x, y, z):
            m.put(0, 0, 0, 74, 54, 6, "wood")
            for i in range(5):
                u = -32 + i * 16
                m.beam((u, -25, 4), (u, -14, 42), 4, "board")
                m.beam((u, 25, 4), (u, 14, 42), 4, "board")
            for y2, z2 in ((-26, 14), (-20, 28), (0, 44), (-14, 42), (14, 42)):
                m.box(0, y2, z2, 74, 4, 4, "rope")
            m.box(0, 0, 18, 60, 36, 24, "sea")
    for i in range(12):
        a = i * 2.4
        q = 40 * sqrt((i + 0.5) / 12)
        m.box(100 + q * cos(a), -20 + q * 1.2 * sin(a), 10 + 14 * (1 - q / 44), 42, 38, 15, "sea", rz=a)
    for i in range(5):
        m.drum(88 + 20 * (i % 3), -56 + 24 * (i % 4), 22, 10, 14, "red" if i % 2 else WHITE, 8, 8)
    m.solid(-24, 10, 180, 130, 90)
    m.solid(100, -20, 90, 100, 40)
    return m


def prop4():
    """Tar barrels, oars and a caulker's brazier."""
    m = Asset("Prop4")
    barrel(m, -70, 30, 28, 76, "tar", lid="tar")
    barrel(m, -10, 40, 28, 76, "tar", lid="tar")
    barrel(m, -42, -24, 26, 70, "wood")
    for i in range(4):
        m.beam((30 + i * 13, 60, 0), (56 + i * 12, 80, 190), 6, "board")
        m.beam((54 + i * 12, 78, 172), (62 + i * 12, 84, 222), 5, WHITE if i % 2 else RED, 15)
    for x in (34, 122):
        m.put(x, 84, 0, 11, 11, 130, "wood")
    for z in (60, 124):
        m.box(78, 88, z, 100, 8, 9, "wood")
    with m.at(88, -30):
        for i in range(3):
            a = tau * i / 3
            m.beam((28 * cos(a), 28 * sin(a), 0), (12 * cos(a), 12 * sin(a), 44), 5, "iron")
        m.drum(0, 0, 40, 20, 20, "iron", 10, 32)
        fire(m, 0, 0, 52, 0.7)
        m.light(0, -20, 90, "ff9040")
    m.solid(-40, 14, 130, 130, 76)
    m.solid(74, 80, 110, 30, 180)
    m.solid(88, -30, 64, 64, 70)
    return m


def prop5():
    """A salvaged bell buoy, weed and all."""
    m = Asset("Prop5")
    m.drum(0, 0, 0, 40, 18, "red", 10, 72)
    m.drum(0, 0, 18, 72, 34, "red", 10)
    m.drum(0, 0, 52, 72, 12, WHITE, 10, 54)
    for i in range(4):
        a = tau * (i + 0.5) / 4
        m.beam((44 * cos(a), 44 * sin(a), 62), (14 * cos(a), 14 * sin(a), 176), 8, "iron")
    m.drum(0, 0, 100, 26, 34, "brass", 10, 14)
    m.put(0, 0, 134, 6, 6, 40, "iron")
    m.drum(0, 0, 174, 20, 8, "iron", 8)
    ship_lantern(m, 0, 0, 204, 0.8)
    for i in range(7):
        a = -2.7 + i * 0.36
        m.beam((70 * cos(a), 70 * sin(a), 44), (76 * cos(a), 76 * sin(a), 4), 8, "olive")
    chain(m, [(56, -40, 14), (110, -70, 10), (130, -10, 10)], 18)
    m.solid(0, 0, 140, 140, 180)
    return m


def dock():
    """A quay pier: dressed stone piers, plank deck, mooring rings."""
    m = Asset("Dock", (400, 800))
    for i in range(20):
        m.box(0, -380 + i * 40, 114, 400, 37, 12, "board")
    for x in (-160, 0, 160):
        m.box(x, 0, 96, 26, 800, 24, "beam")
    for y in (-290, 0, 290):
        m.put(0, y, -430, 380, 90, 510, "stone")
        with m.at(0, y - 45, 0):
            m.stones(380, -200, 280, "stone", 36, 0.5)
        m.put(0, y, 66, 396, 108, 18, "cap")
    for s in sides:
        for y in (-360, -120, 120, 360):
            m.drum(s * 176, y, 120, 17, 40, "iron", 8, 13)
            m.drum(s * 176, y, 158, 21, 10, "iron", 8)
        m.box(s * 200, 0, 108, 8, 800, 18, "cap")
    coil(m, -120, 240, 120, 36, 3)
    crate(m, 110, 250, 58, z=120, goods="lemon")
    ship_lantern(m, -176, -120, 200, 0.9)
    m.solid(0, 0, 400, 800, 40, 80)
    m.solid(-120, 240, 70, 70, 50, 120)
    m.solid(110, 250, 60, 60, 60, 120)
    return m


def bridge():
    """A single broad arch of pale stone."""
    m = Asset("Bridge", (1000, 500))
    m.box(0, 0, -20, 1000, 460, 24, "rock")
    for i in range(20):
        for j in range(6):
            m.box(-475 + i * 50, -190 + j * 76, -5, 48, 74, 10, "paving")
    points = outline(820, 60, 330, 0, -440)[2:]
    points = [(500, -470)] + [(max(-410, min(410, x)), z) for x, z in points] + [(-500, -470)]
    for s in sides:
        y = s * 235
        for (a, c), (e, f) in zip(points, points[1:]):
            if a - e > 1:
                low = (-470, -470) if max(abs(a), abs(e)) > 420 else (f, c)
                m.prism([(e, low[0]), (a, low[1]), (a, -8), (e, -8)], y - 15, y + 15, "stone")
        with m.at(0, y - 15, 0):
            m.voussoirs(0, -440, 806, 60, 326, "cap", 32, -4, 16, jambs=False)
        m.put(0, y, -8, 1000, 40, 22, "cap")
        m.put(0, y, 14, 1000, 26, 66, "stone")
        m.put(0, y, 80, 1000, 42, 13, "cap")
        for t in sides:
            m.put(t * 470, y, 0, 58, 54, 112, "stone")
            m.put(t * 470, y, 112, 68, 62, 12, "cap")
            ship_lantern(m, t * 470, y, 152, 1.1)
        m.solid(0, y, 1000, 42, 100)
    m.box(0, -262, -70, 60, 16, 80, NAVY)
    with m.at(0, -272, 0):
        m.emblem(0, 0, -70, ANCHOR, 6, INK)
    m.solid(0, 0, 1000, 500, 40, -40)
    return m


# Rooms ----------------------------------------------------------------------------------------------------------------


def seawindow(m, x, w=100, lit=True):
    m.window(x, 146, w, 86, lit=lit, frame="cap", sill="cap", bars=(2 if w > 80 else 1, 1))
    for s in sides:
        m.box(x + s * (w / 2 + 22), -6, 146, 28, 6, 92, GREEN)


def hammock(m, x, y, turn=0, cover="cloth", length=210):
    """Slung between two posts, feet towards local -Y."""
    with m.at(x, y, 0, turn):
        for s in sides:
            m.put(0, s * length / 2, 0, 13, 13, 150, "wood")
            m.beam((0, s * length / 2, 120), (0, s * length * 0.34, 84), 4, "rope")
        for i in range(5):
            y0 = (i - 2.5) * length * 0.136
            sag = 14 * (1 - ((i - 2) / 2.4) ** 2)
            m.box(0, y0 + length * 0.068, 78 - sag, 74, length * 0.137, 9, "linen" if i == 4 else cover, rx=0.14 * (i - 2))
        block(m, 76, length + 10, 90)


def room_house():
    m = make_room("RoomHouse", 780, 620, floor="paving", tile=58, wall="lime", trim="cap", posts=False, mat=NAVY)
    with back(m):
        m.stones(780, 0, 210, "stone", 36, 0.35)
        seawindow(m, 40, 110)
        m.emblem(200, -8, 150, FISH, 7, {"w": "2f5f8a", "k": "f3ead8"})
    hearth(m, -240, 270, 0, "stone", 160, 200, 66)
    rug(m, 0, 10, 270, 190, NAVY, "f3ead8", RED)
    table(m, 0, 20, 170, 84, benches=True)
    hammock(m, 310, 160, 0, NAVY)
    chest(m, 330, -40, -90, metal="brass")
    shelf(m, -355, 50, 150, 90, ("jars", "sea", "jars"))
    with side_wall(m, 1, 80):
        netting(m, 0, 205, 180, 90)
    coil(m, -330, -200, 0, 34, 3)
    m.solid(-330, -200, 66, 66, 40)
    basket(m, -250, -235, 0, 26, "lemon", "rope")
    pot(m, 330, -220, 0, 22, 44, "clay", "vine")
    m.solid(330, -220, 50, 50, 60)
    m.spot("guest", -50, -130, 0)
    m.spot("keeper", -240, 170, 0)
    m.spot("table", 130, 20, 270)
    m.spot("bed", 230, 140, 90)
    m.spot("chest", 250, -40, 90)
    m.light(0, 0, 190)
    return m


def room_shop():
    m = make_room("RoomShop", 880, 660, floor="board", wall="lime", trim="cap", posts=False, mat=RED)
    with back(m):
        m.stones(880, 0, 210, "stone", 36, 0.3)
        seawindow(m, 0, 120)
    counter(m, 0, 60, 330, 62, ware=lambda: (coil(m, -110, 0, 0, 24, 2), ship_lantern(m, 0, 0, 24, 0.8),
                                             scales(m, 100, 0, 0, 1.0)))
    shelf(m, -280, 306, 230, 0, ("jars", "rope", "brass", "rope"), rows=4)
    shelf(m, 280, 306, 230, 0, ("cloth", "jars", "sea", "scrolls"), rows=4)
    for i, (x, y) in enumerate(((-370, 60), (-370, -30), (-300, -200), (-375, -190))):
        coil(m, x, y, 0, 38 - i * 2, 4 - i % 2)
        m.solid(x, y, 70, 70, 45)
    anchor(m, 370, 40, 4, 0.95, -90, 0.2)
    m.solid(385, 40, 60, 140, 150)
    barrel(m, 370, -210, 27, 70, "tar", lid="tar")
    barrel(m, 310, -240, 27, 70, "tar", lid="tar")
    for i in range(3):
        m.box(-40 + i * 60, 300, 200, 4, 40, 4, "iron")
        ship_lantern(m, -40 + i * 60, 284, 176, 0.7)
    rug(m, 0, -90, 300, 130, NAVY, "f3ead8", RED)
    m.spot("keeper", 0, 170, 180)
    m.spot("guest", 0, -50, 0)
    m.spot("chest", -270, -110, 270)
    m.light(0, 30, 200)
    return m


def room_inn():
    m = make_room("RoomInn", 1420, 940, floor="board", wall="lime", trim="cap", posts=False, mat=NAVY)
    with back(m):
        m.stones(1420, 0, 210, "stone", 36, 0.25)
        for x in (-300, -120, 60):
            seawindow(m, x, 100, x != -120)
        m.box(-540, -8, 188, 150, 8, 52, NAVY)
        m.emblem(-540, -14, 188, ANCHOR, 5, INK)
    hearth(m, -540, 426, 0, "stone", 200, 160, 70)
    # The bar is the bow half of a boat.
    with m.at(400, 200):
        for (x0, y0), (x1, y1) in (((-230, 40), (-190, -30)), ((-190, -30), (-110, -62)), ((-110, -62), (110, -62)), ((110, -62), (190, -30)), ((190, -30), (230, 40))):
            for j in range(3):
                m.beam((x0, y0 - j * 3 + 6, 16 + j * 30), (x1, y1 - j * 3 + 6, 16 + j * 30), 28, (NAVY, WHITE, RED)[j], 12)
        m.prism([(-240, 92), (240, 92), (240, 102), (-240, 102)], -44, 40, "board")
        m.box(0, -56, 97, 250, 40, 10, "board")
        for x in (-150, -110, 20, 70, 150):
            m.drum(x, 0, 102, 7, 18, "brass", 8)
        m.solid(0, -10, 480, 110, 104)
    shelf(m, 400, 446, 400, 0, ("jars", "brass", "jars"), rows=4)
    for i, (x, y) in enumerate(((-470, 120), (-140, 160), (-470, -180), (-140, -160), (230, -190))):
        table(m, x, y, 180, 80, benches=True, cloth=("24406b", "b8402f")[i % 2])
    for y in (-60, -290):
        hammock(m, 640, y, 0, NAVY if y < -100 else RED)
    noticeboard(m, -696, -40, 90, 130)
    barrel(m, -640, -390, 28, 74)
    barrel(m, -575, -405, 28, 74)
    rowboat(m, 460, -330, 0, 78, color="3b7d74", length=240, w=90)
    m.solid(460, -330, 240, 120, 60)
    m.spot("keeper", 400, 320, 180)
    m.spot("guest", 400, 80, 0)
    m.spot("board", -620, -40, 270)
    m.spot("table", 110, -190, 90)
    m.spot("bench", -300, 0, 45)
    m.spot("bed", 560, -90, 90)
    m.light(0, 0, 220)
    m.light(400, 180, 190)
    return m


def room_hall():
    m = make_room("RoomHall", 1760, 1120, floor="board", wall="lime", trim="cap", posts=False, mat=NAVY)
    with back(m):
        m.stones(1760, 0, 210, "stone", 36, 0.25)
        for x in (-740, -530, 530, 740):
            seawindow(m, x, 110)
        for x in (-280, 280):
            m.banner(x, 214, 104, 180, NAVY, WHITE, WHEEL, INK)
        m.box(0, -8, 152, 170, 9, 130, NAVY)
        m.emblem(0, -14, 152, WHEEL, 13, INK)
    m.put(0, 440, 0, 660, 210, 16, "wood")
    m.solid(0, 440, 660, 210, 16)
    with m.at(z=16):
        chair(m, 0, 460, 0, "wood", NAVY, 40)
        for s in sides:
            chair(m, s * 150, 460, 0, "wood", RED, 10)
    # The sounding table: the harbour in relief, lead lines and pilot flags.
    m.put(0, 50, 0, 500, 270, 60, "wood")
    m.put(0, 50, 60, 520, 290, 12, "board")
    m.put(0, 50, 72, 480, 250, 5, "sea")
    for i in range(22):
        x, y = m.rng.choice(sides) * m.rng.uniform(110, 225), m.rng.uniform(-112, 112)
        m.put(x, 50 + y, 76, 44, 40, m.rng.uniform(6, 30), "stone" if i % 3 else "vine", rz=m.rng.random())
    for x, y, c in ((-40, 90, RED), (30, 10, WHITE), (-10, -40, "e8b23c"), (70, 80, RED)):
        m.put(x, y, 76, 3, 3, 36, "iron")
        m.box(x + 9, y, 106, 17, 2, 11, c)
    m.box(0, 20, 79, 200, 4, 3, "chain")
    m.solid(0, 50, 520, 290, 90)
    # A gig hangs in its cradle down the west side.
    for y in (-60, 160):
        m.put(-640, y, 0, 150, 14, 40, "wood")
    rowboat(m, -640, 50, 38, 0, color=RED, length=420, w=130)
    m.solid(-640, 50, 150, 430, 90)
    for i in range(6):
        with side_wall(m, -1, 300 - i * 44):
            m.box(0, -10, 120, 6, 6, 190, "board")
            m.box(0, -10, 196, 16, 5, 46, WHITE if i % 2 else NAVY)
    for s in sides:
        for y in (-330, 300):
            m.drum(s * 420, y, 0, 30, 20, "cap", 10)
            m.drum(s * 420, y, 20, 20, 180, "wood", 10, 16)
            for z in (40, 100, 160):
                m.drum(s * 420, y, z, 23, 9, "rope", 10)
            ship_lantern(m, s * 420 - s * 34, y - 6, 160)
            m.solid(s * 420, y, 50, 50, 210)
    table(m, 640, 80, 120, 360)
    for t in sides:
        bench(m, 640 + t * 92, 80, 340, 90)
    noticeboard(m, -530, 546, 0, 170)
    shelf(m, 856, -240, 280, -90, ("scrolls", "books", "brass"), rows=4)
    chest(m, 800, 440, -60, metal="brass")
    coil(m, -790, -440, 0, 44, 4)
    coil(m, -700, -470, 0, 38, 3)
    m.solid(-745, -455, 180, 110, 50)
    rug(m, 0, -300, 180, 280, NAVY, "f3ead8", RED)
    m.spot("master", 0, 290, 180)
    m.spot("envoy", 0, -150, 0)
    m.spot("board", -530, 450, 0)
    m.spot("table", 480, 80, 90)
    m.spot("bench", 640, -170, 0)
    m.spot("chest", 710, 380, 45)
    m.spot("guest", -350, -140, 45)
    m.spot("keeper", 760, -240, 270)
    m.light(0, 40, 230)
    return m


def room_court():
    m = make_room("RoomCourt", 2150, 1450, floor="paving", tile=78, wall="lime", trim="cap", posts=False, mat=RED)
    with back(m):
        m.stones(2150, 0, 210, "stone", 40, 0.25)
        for x in (-940, -740, -540, 540, 740, 940):
            m.window(x, 130, 100, 90, arch=36, frame="cap", sill="cap", bars=(2, 1))
        for x in (-320, 320):
            m.banner(x, 214, 116, 184, RED, "gold", TWIN, INK)
        m.box(0, -8, 152, 160, 9, 130, RED)
        m.emblem(0, -14, 152, TWIN, 16, INK)
    m.put(0, 570, 0, 1050, 270, 18, "wood")
    m.put(0, 600, 18, 760, 210, 16, "board")
    m.solid(0, 570, 1050, 270, 18)
    m.solid(0, 600, 760, 210, 34)
    with m.at(z=34):
        chair(m, 0, 640, 0, "wood", RED, 60)
        for x in (-260, -130, 130, 260):
            chair(m, x, 640, 0, "wood", NAVY, 15)
        m.put(-215, 560, 0, 270, 50, 84, "wood")
        m.put(-215, 560, 84, 284, 62, 8, "board")
        m.put(215, 560, 0, 270, 50, 84, "wood")
        m.put(215, 560, 84, 284, 62, 8, "board")
        m.solid(-215, 560, 284, 60, 90)
        m.solid(215, 560, 284, 60, 90)
    # The harbour chain itself crosses the floor to twin capstans: whoever holds a bar may speak.
    for s in sides:
        with m.at(s * 560, 220):
            m.drum(0, 0, 0, 100, 20, "cap", 14)
            m.drum(0, 0, 20, 44, 76, "wood", 12, 34)
            m.drum(0, 0, 44, 50, 30, "chain", 12)
            m.drum(0, 0, 96, 50, 24, "tar", 12)
            m.drum(0, 0, 120, 34, 8, "brass", 12)
            for i in range(8):
                a = tau * i / 8
                m.beam((36 * cos(a), 36 * sin(a), 108), (120 * cos(a), 120 * sin(a), 108), 9, "board")
            m.solid(0, 0, 200, 200, 120)
    chain(m, [(-520, 220, 62), (-430, 205, 14), (-150, 200, 11), (150, 200, 11), (430, 205, 14), (520, 220, 62)], 32)
    for s in sides:
        for y in (-520, -140, 480):
            m.put(s * 900, y, 0, 70, 70, 26, "cap")
            m.drum(s * 900, y, 26, 26, 170, "stone", 12)
            m.drum(s * 900, y, 196, 26, 24, "cap", 12, 42)
            ship_lantern(m, s * 900 - s * 44, y, 165, 1.1)
            m.solid(s * 900, y, 70, 70, 220)
        for y in (-60, -240, -420):
            for x in (330, 660):
                bench(m, s * x, y, 280, 180, back=True)
        shelf(m, s * 1050, 200, 320, -90 * s, ("scrolls", "books"), rows=4)
    rowboat(m, 960, -350, 0, 0, color=NAVY, length=230, w=90)
    m.solid(960, -350, 100, 240, 60)
    rug(m, 0, -270, 230, 640, RED, "gold", "f3ead8")
    noticeboard(m, -840, 712, 0, 180)
    chest(m, 800, 670, 0, metal="brass")
    m.spot("master", 0, 520, 180, 34)
    m.spot("envoy", 0, 90, 0)
    m.spot("keeper", 380, 400, 180)
    m.spot("board", -840, 615, 0)
    m.spot("bench", -330, 30, 0)
    m.spot("table", -560, 80, 0)
    m.spot("chest", 800, 590, 0)
    m.spot("guest", 190, -560, 0)
    m.light(0, 260, 250)
    return m


MAKERS = dict(House0=house0, House1=house1, House2=house2, House3=house3, House4=house4, Shop0=shop0, Shop1=shop1,
              Shop2=shop2, Inn=inn, Hall=hall, Court=court, Landmark=landmark, Tower=tower, WallTower=wall_tower,
              Gate=gate, Wall=wall, Well=well, Stall0=stall0, Stall1=stall1, Bridge=bridge, Dock=dock, Lamp=lamp,
              Fence=fence, Prop0=prop0, Prop1=prop1, Prop2=prop2, Prop3=prop3, Prop4=prop4, Prop5=prop5,
              RoomHouse=room_house, RoomShop=room_shop, RoomInn=room_inn, RoomHall=room_hall, RoomCourt=room_court)

if __name__ == "__main__":
    build("Toll", MAKERS, "b9b7a4")
