"""Ur Empire: sun-dried brick, wind towers, domes and shaded courts, after Yazd.

blender -b --factory-startup --python-exit-code 1 -P Art/World/ur.py -- --sheet
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit_east import Asset, Room, run, sides

LANCE = ["....#....", "...###...", "...###...", "....#....", ".#######.", "#...#...#", "#...#...#", "#.#####.#", "#.#oooo##",
         "#.#oooo##", ".#######.", "....#...."]
STAR = ["..#..", ".#o#.", "#ooo#", ".#o#.", "..#.."]
TILES = ["#o.o#o.o", ".#o.o#o.", "o.#o.o#o"]


class Ur(Asset):
    paint = {
        "mud": "cc9c68 c79762 d1a371 c4935e",
        "mudlight": "dbb282 d6ab79",
        "muddark": "b38455 ab7d4e",
        "brick": "b9794d c28557 ae6e45 c98f60",
        "roof": "d7ae7e d0a574",
        "tile": "1f9a9c 2aa8a4 178a92",
        "tileblue": "24569a 2f66ad",
        "white": "f0e4cb ebdcc0",
        "teal": "1f7f86 23888e",
        "saffron": "e09a2c e8a83c",
        "madder": "a8322d b23c34",
        "indigo": "2b3f7c 33498a",
        "door": "6b4128 744930",
        "sand": "d9b98a",
        "well": "3fb4bd 4cc0c6",
    }

    def arch(self, x, z, w, h, fill="dark", frame="mudlight", out=7, steps=4, thick=9):
        """A pointed arch on the wall at y 0, standing on z."""
        wide = (0.96, 0.8, 0.55, 0.24)
        rise = h * 0.34
        self.box(x, 0, z + (h - rise) / 2, w, 5, h - rise, fill)
        for s in sides:
            self.box(x + s * (w / 2 + thick / 2), -out / 2, z + (h - rise) / 2, thick, out + 4, h - rise, frame)
        for i in range(steps):
            k = z + h - rise + (i + 0.5) * rise / steps
            self.box(x, 0, k, w * wide[i], 5, rise / steps + 0.5, fill)
            inner = w / 2 * wide[i]
            outer = w / 2 + thick if i == 0 else w / 2 * wide[i - 1] + thick * 0.8
            for s in sides:
                self.box(x + s * (inner + outer) / 2, -out / 2, k, outer - inner, out + 4, rise / steps + 0.5, frame)
        self.box(x, -out / 2, z + h + thick / 2, w * 0.24 + thick * 1.6, out + 4, thick, frame)

    def gate_leaf(self, x, z, w, h, color="door"):
        """Double doors with studs under a pointed arch."""
        self.arch(x, z, w, h, "dark", "white", 10, thick=11)
        for s in sides:
            self.box(x + s * w / 4, -4, z + h * 0.32, w / 2 - 3, 6, h * 0.64, color)
            for t in (0.12, 0.3, 0.48):
                self.box(x + s * w / 4, -8, z + h * t, w / 2 - 8, 3, 5, "brass")
            self.box(x + s * 9, -9, z + h * 0.36, 7, 5, 11, "gold")
        self.box(x, -20, z + 4, w + 34, 40, 9, "brick")

    def lattice(self, x, z, w, h, color="tile", lit=False):
        self.box(x, 0, z, w, 5, h, "light" if lit else "dark")
        for i in range(4):
            self.box(x + ((i + 0.5) / 4 - 0.5) * w, -4, z, 4, 5, h, color)
        for i in range(3):
            self.box(x, -4, z + ((i + 0.5) / 3 - 0.5) * h, w, 6, 4, color)
        for s in sides:
            self.box(x + s * (w / 2 + 4), -4, z, 8, 9, h + 14, "mudlight")
        self.box(x, -4, z + h / 2 + 5, w + 16, 9, 8, "mudlight")
        self.box(x, -7, z - h / 2 - 5, w + 22, 15, 8, "mudlight")

    def mass(self, w, d, z, h, patches=14, base=True):
        """A mudbrick block with a wider foot, worn render and showing brick."""
        self.put(0, 0, z, w, d, h, "mud")
        if base:
            self.put(0, 0, z, w + 12, d + 12, 38, "muddark")
            self.put(0, 0, z + 38, w + 6, d + 6, 24, "mud")
        self.patches(w, d, z + 60, h - 70, "mudlight", patches // 2, (50, 130), 1.4)
        self.patches(w, d, z + 60, h - 70, "muddark", patches // 3, (30, 90), 1.8)
        for _ in range(patches // 4):
            f = self.rng.choice((0, 0, 1, 3))
            span = w if f == 0 else d
            with self.face(f, w, d, z):
                u, v = self.rng.uniform(-span / 2 + 40, span / 2 - 40), self.rng.uniform(70, h - 40)
                for i in range(3):
                    for j in range(2):
                        self.box(u + i * 19 + j * 9, 0, v + j * 9, 17, 6, 7, "brick")

    def terrace(self, w, d, z, rim=34, crest=True):
        """A flat roof: smoothed clay, a rim, corner horns and rain spouts."""
        self.put(0, 0, z, w - 20, d - 20, 5, "roof")
        for _ in range(5):
            a, b = self.rng.uniform(60, w * 0.35), self.rng.uniform(50, d * 0.35)
            self.box(self.rng.uniform(-1, 1) * (w - a - 50) / 2, self.rng.uniform(-1, 1) * (d - b - 50) / 2, z + 5, a, b, 2,
                     self.rng.choice(["mudlight", "mud"]))
        for s in sides:
            self.put(0, s * (d / 2 - 9), z - 4, w + 4, 22, rim + 4, "mud")
            self.put(s * (w / 2 - 9), 0, z - 4, 22, d + 4, rim + 4, "mud")
            self.put(0, s * (d / 2 - 9), z + rim, w + 10, 28, 6, "mudlight")
            self.put(s * (w / 2 - 9), 0, z + rim, 28, d + 10, 6, "mudlight")
            if crest:
                for t in sides:
                    self.put(s * (w / 2 - 9), t * (d / 2 - 9), z + rim, 30, 30, 22, "mudlight")
                    self.put(s * (w / 2 - 9), t * (d / 2 - 9), z + rim + 22, 17, 17, 14, "mudlight")
            self.beam((s * w * 0.32, -d / 2, z + 8), (s * w * 0.32, -d / 2 - 38, z + 2), 9, "wood")

    def badgir(self, x, y, z, w, d, h, bays=4, trim="mudlight", crown=True):
        """A wind tower: a plain shaft, then tall slots on every side under a corbelled cap."""
        with self.at(x, y, z):
            slot = min(h * 0.5, 230)
            foot = h - slot - 34
            self.put(0, 0, 0, w, d, foot, "mud")
            self.patches(w, d, 0, foot, "mudlight", 5, (24, 70))
            self.put(0, 0, foot, w + 14, d + 14, 11, trim)
            self.put(0, 0, foot + 11, w - 26, d - 26, slot, "dark")
            for f in range(4):
                span = w if f % 2 == 0 else d
                n = max(2, round(bays * span / max(w, d)))
                with self.face(f, w, d, foot + 11):
                    for i in range(n + 1):
                        u = (i / n - 0.5) * (span - 13)
                        self.put(u, 7, 0, 13 if i in (0, n) else 8, 15, slot, "mud")
                    for i in range(n):
                        u = ((i + 0.5) / n - 0.5) * (span - 13)
                        self.put(u, 8, slot - 26, (span - 13) / n, 12, 26, "mudlight")
                        self.put(u, 6, slot * 0.36, (span - 13) / n, 8, 7, "mud")
                    for k in sides:
                        self.beam((k * span * 0.27, 10, slot * 0.36), (k * span * 0.27, -34, slot * 0.36), 7, "wood")
            top = foot + 11 + slot
            self.put(0, 0, top, w + 10, d + 10, 9, trim)
            self.put(0, 0, top + 9, w + 24, d + 24, 9, "mud")
            self.put(0, 0, top + 18, w + 8, d + 8, 9, "roof")
            if crown:
                for s in sides:
                    for t in sides:
                        self.put(s * w * 0.42, t * d * 0.42, top + 18, 15, 15, 24, trim)

    def cupola(self, x, y, z, r, rise=None, color="mudlight", ribs=0, eye=True, n=12, steps=7, foot=16, point=1.8):
        rise = rise or r * 0.85
        self.drum(x, y, z, r * 1.08, foot, "mud", n)
        self.dome(x, y, z + foot, r, rise, color, n, steps, point=point)
        for i in range(ribs):
            a = 2 * pi * i / ribs
            for k in range(4):
                t, u = k / 4, (k + 1) / 4
                p, q = [(r * (1 - v ** point) ** (1 / point) + 3, z + foot + v * rise) for v in (t, u * 0.98)]
                self.beam((x + p[0] * cos(a), y + p[0] * sin(a), p[1]), (x + q[0] * cos(a), y + q[0] * sin(a), q[1]), 8, "white")
        if eye:
            self.drum(x, y, z + foot + rise - 6, r * 0.2, 16, "mud", 8)
            self.drum(x, y, z + foot + rise + 9, r * 0.13, 3, "dark", 8)

    def pinnacle(self, x, y, z, color="tile"):
        self.put(x, y, z, 7, 7, 46, "gold")
        self.put(x, y, z + 10, 18, 18, 14, "gold")
        self.put(x, y, z + 30, 12, 12, 10, "gold")

    def court_pool(self, x, y, w, d):
        self.put(x, y, 0, w + 34, d + 34, 20, "white")
        self.put(x, y, 14, w, d, 8, "water")
        self.box(x, y, 24, w * 0.5, 5, 1, "well")
        self.drum(x, y, 20, 17, 16, "white", 8)
        self.drum(x, y, 36, 11, 4, "well", 8)

    def dyed(self, x, y, z, w, colors, drop=150):
        """Dyed cloth on a line between two poles."""
        for s in sides:
            self.put(x + s * w / 2, y, z, 8, 8, drop + 24, "wood")
        self.box(x, y, z + drop + 16, w, 5, 5, "rope")
        n = len(colors)
        for i, c in enumerate(colors):
            u = x + ((i + 0.5) / n - 0.5) * w
            long = drop * self.rng.uniform(0.62, 0.9)
            self.box(u, y, z + drop + 14 - long / 2, w / n - 8, 4, long, c)
            self.box(u, y - 1, z + drop + 14 - long + 10, w / n - 10, 4, 6, "white")

    def stair(self, x, y, w, rise, n, tread, turn=0):
        """An open stair against a wall, climbing north."""
        with self.at(x, y, 0, turn):
            for i in range(n):
                self.put(0, (i + 0.5) * tread, 0, w, tread + 1, rise * (i + 1) / n, "mud" if i % 2 else "mudlight")

    def fig(self, x, y, h=230, r=85, fruit="madder"):
        self.put(x, y, 0, 78, 78, 24, "brick")
        self.put(x, y, 20, 62, 62, 6, "soil")
        self.tree(x, y, 20, h, r, "wood", "leaf", 13, fruit)


class UrRoom(Room, Ur):
    looks = {"floor": "brick", "wall": "mudlight", "trim": "white", "top": "plank", "leg": "door", "cloth": "madder",
             "accent": "saffron"}

    def niches(self, w, d, xs, fill="teal"):
        """Plaster niches with a jar or a lamp along the north wall."""
        with self.at(0, d / 2):
            for i, x in enumerate(xs):
                self.arch(x, 92, 62, 96, fill if i % 2 else "muddark", "white", 6)
                if i % 2:
                    self.jar(x, -10, 92, 12, 34, "copper")
                else:
                    self.lantern(x, -14, 122, 0.8, "brass")
                self.box(x, -10, 90, 74, 24, 6, "white")

    def tileband(self, w, d, z=26):
        for x in range(round(-w / 2 + 20), round(w / 2 - 10), 40):
            c = "tile" if (x // 40) % 2 else "tileblue"
            self.box(x, d / 2 - 2, z, 37, 5, 37, c)
            self.box(x, d / 2 - 4, z, 15, 5, 15, "white", ry=pi / 4)
        for s in sides:
            for y in range(round(-d / 2 + 20), round(d / 2 - 10), 40):
                self.box(s * (w / 2 - 2), y, z, 5, 37, 37, "tile" if (y // 40) % 2 else "tileblue")


# Houses -----------------------------------------------------------------------------------------------


def house0():
    """A single domed room with a stub of a wind tower."""
    m = Ur("House0", 720, 600)
    w, d, h = 720, 600, 300
    m.mass(w, d, 0, h, 18)
    m.terrace(w, d, h)
    m.cupola(-130, 30, h, 185, 130)
    m.badgir(235, 150, h, 130, 120, 330, 3)
    with m.face(0, w, d):
        m.gate_leaf(-130, 0, 112, 225)
        m.lattice(110, 165, 70, 80, "teal")
        m.lattice(255, 165, 70, 80, "teal", True)
        for i in range(9):
            m.box(-130 + (i - 4) * 26, -3, 262, 18, 8, 18, "tile" if i % 2 else "white")
        m.put(150, -34, 0, 190, 58, 40, "mudlight")
        m.jar(95, -34, 40, 17, 48, "clay")
        m.jar(150, -36, 40, 14, 38, "teal")
        m.plant(212, -34, 38, 26, 44, "leaf", 7, "madder")
        m.block(150, -34, 190, 58, 60)
    with m.face(1, w, d):
        m.lattice(60, 170, 60, 70, "teal")
    with m.face(3, w, d):
        m.lattice(-60, 170, 60, 70, "teal", True)
    m.rug(120, -170, h + 6, 150, 100, ["madder", "saffron", "indigo"])
    m.jar(20, -230, h + 5, 15, 40, "clay")
    m.block(0, 0, w + 10, d + 10, h + 90)
    m.light(255, -d / 2 - 40, 170, "ffc070")
    return m


def house1():
    """A courtyard house: rooms round a pool, a summer hall to the north, two fruit trees."""
    m = Ur("House1", 1180, 1000)
    w, d, h = 1180, 1000, 310
    for x, y, a, b, k in ((0, 360, w, 280, h + 60), (-450, -40, 280, 520, h), (450, -40, 280, 520, h), (0, -410, w, 180, 270)):
        with m.at(x, y):
            m.mass(a, b, 0, k, 12)
            m.terrace(a, b, k)
    # The court, open to the sky.
    m.tiles(0, -60, 4, 620, 520, 6, "brick", 65)
    m.court_pool(0, -110, 150, 220)
    m.fig(-215, -150, 210, 80, "madder")
    m.fig(215, -150, 230, 85, "saffron")
    with m.at(0, 220):
        m.arch(0, 0, 210, 330, "teal", "white", 14, thick=16)
        for s in sides:
            m.arch(s * 215, 0, 110, 230, "dark", "white", 9)
            m.arch(s * 215, 255, 60, 80, "tile", "white", 5)
        m.box(0, -3, 354, 560, 8, 15, "tile")
    for s in sides:
        with m.at(s * 310, -40, 0, -s * 90):
            for x in (-150, 0, 150):
                m.arch(x, 0, 96, 220, "dark", "white", 8)
    m.cupola(-450, 60, h, 105, 85)
    m.cupola(-450, -160, h, 82, 64)
    m.badgir(330, 370, h + 60, 190, 150, 520, 4)
    m.dyed(450, -40, h + 5, 190, ["indigo", "madder", "saffron"], 120)
    m.rug(-120, 370, h + 66, 190, 120, ["indigo", "saffron", "madder"])
    m.put(90, 410, h + 65, 110, 70, 26, "door")
    m.put(90, 410, h + 91, 104, 64, 9, "linen")
    with m.face(0, w, d):
        m.put(0, 12, 0, 230, 44, 372, "mud")
        m.put(0, 8, 372, 254, 60, 14, "mudlight")
        for s in sides:
            m.put(s * 106, 6, 386, 26, 44, 24, "mudlight")
        with m.at(0, -10):
            m.gate_leaf(0, 0, 124, 240)
            m.bitmap(0, -4, 318, TILES + TILES[:1], 16, {"#": "tileblue", "o": "tile", ".": "white"})
        for x in (-440, -270, 270, 440):
            m.arch(x, 90, 56, 110, "dark", "mudlight", 7)
        m.jar(-150, -36, 0, 24, 72, "clay")
        m.put(-370, -32, 0, 220, 48, 40, "mudlight")
        m.block(-370, -32, 220, 48, 44)
    m.block(0, 0, w + 10, d + 10, 400)
    m.light(0, -d / 2 - 70, 210, "ffc070")
    return m


def house2():
    """Two storeys with an arched loggia and the tallest household wind tower."""
    m = Ur("House2", 880, 720)
    w, d = 880, 720
    m.mass(w, d, 0, 290, 14)
    m.put(0, 0, 290, w + 16, d + 16, 14, "mudlight")
    with m.at(0, 90, 304):
        m.mass(w - 30, d - 210, 0, 270, 12, False)
        m.terrace(w - 30, d - 210, 270)
        with m.at(0, -(d - 210) / 2):
            for x in (-260, 0, 260):
                m.arch(x, 0, 170, 220, "dark", "white", 12, thick=13)
                m.box(x, 6, 40, 160, 14, 5, "wood")
                for i in range(6):
                    m.put(x - 65 + i * 26, 0, 0, 5, 8, 40, "teal")
            m.box(0, -4, 244, w - 60, 8, 14, "tile")
            m.cloth(130, -14, 160, 62, 105, ["madder", "saffron", "indigo", "white"])
    # The front gallery on the roof of the ground floor.
    m.put(0, -258, 304, w - 10, 190, 5, "roof")
    for i in range(12):
        m.put(((i + 0.5) / 12 - 0.5) * (w - 20), -d / 2 + 14, 304, 30, 18, 46, "mudlight")
    m.box(0, -d / 2 + 14, 354, w, 24, 9, "white")
    m.plant(-330, -270, 306, 34, 60, "leaf", 8, "flower")
    m.jar(330, -280, 306, 20, 56, "teal")
    m.badgir(250, 190, 574, 180, 170, 460, 4)
    m.cupola(-190, 110, 574, 130, 100)
    with m.face(0, w, d):
        m.gate_leaf(250, 0, 120, 235, "teal")
        for x in (-300, -120):
            m.lattice(x, 160, 84, 96, "tile", x < -200)
        m.box(-210, -4, 246, 330, 8, 12, "tileblue")
        m.put(-210, -36, 0, 300, 56, 38, "mudlight")
        m.block(-210, -36, 300, 56, 42)
        m.cloth(20, -8, 235, 80, 150, ["indigo", "white", "madder", "saffron"])
        m.lantern(340, -28, 200, 1, "brass")
        m.box(340, -16, 230, 6, 32, 6, "wood")
    for f in (1, 3):
        with m.face(f, w, d):
            m.lattice(-120, 170, 60, 74, "teal", f == 1)
            m.lattice(110, 430, 60, 74, "teal")
    m.block(0, 0, w + 10, d + 10, 560)
    m.light(340, -d / 2 - 40, 190, "ffc070")
    return m


def house3():
    """An L of low vaulted rooms with an outside stair to a sleeping roof."""
    m = Ur("House3", 1000, 820)
    with m.at(0, 190):
        m.mass(1000, 440, 0, 290, 14)
        for x in (-335, 0, 335):
            m.vault(x, 0, 285, 148, 436, "mudlight", "y", 14)
            m.box(x, -219, 330, 60, 6, 60, "dark")
            for i in range(3):
                m.box(x + (i - 1) * 18, -222, 330, 5, 6, 60, "teal")
        for x in (-500, -168, 168, 500):
            m.put(x * 0.985, 0, 285, 32, 446, 36, "mud")
    with m.at(-300, -215):
        m.mass(400, 390, 0, 260, 10)
        m.terrace(400, 390, 260)
        m.put(-60, 40, 265, 150, 190, 22, "door")
        m.put(-60, 40, 287, 142, 182, 10, "linen")
        m.box(-60, 0, 300, 146, 100, 5, "indigo")
        m.box(-60, 112, 303, 100, 30, 12, "saffron")
        for s in sides:
            for t in sides:
                m.put(-60 + s * 78, 40 + t * 98, 265, 7, 7, 130, "wood")
        for i in range(4):
            m.box(-60, 40 + (i - 1.5) * 52, 397, 170, 50, 4, "white" if i % 2 else "madder")
        m.jar(110, -120, 265, 18, 46, "clay")
    m.stair(-75, -390, 80, 262, 10, 36)
    m.put(-30, -210, 0, 12, 360, 90, "mudlight")
    with m.at(0, -30):
        m.gate_leaf(170, 0, 116, 226)
        m.lattice(350, 160, 76, 84, "tile", True)
    with m.at(-300, -410):
        m.arch(-90, 80, 70, 120, "dark", "white", 8)
        m.arch(70, 80, 70, 120, "dark", "white", 8)
        m.box(-10, -4, 226, 300, 7, 12, "tile")
    # A vine on poles shades the yard.
    for x in (30, 440):
        for y in (-370, -200):
            m.put(x, y, 0, 11, 11, 236, "wood")
    for i in range(7):
        m.box(20 + i * 72, -250, 240, 8, 330, 7, "wood")
    for i in range(26):
        m.box(m.rng.uniform(20, 450), m.rng.uniform(-390, -110), 248 + m.rng.uniform(0, 16), 62, 54, 14, "leaf", rz=i)
        if i % 3 == 0:
            m.box(m.rng.uniform(30, 440), m.rng.uniform(-385, -150), 226, 13, 13, 24, "indigo")
    m.jar(430, -90, 0, 24, 70, "clay")
    m.jar(382, -84, 0, 17, 50, "teal")
    m.put(330, -330, 0, 200, 90, 38, "door")
    m.rug(330, -330, 38, 196, 86, ["madder", "saffron", "indigo"])
    m.block(330, -330, 200, 90, 42)
    m.block(0, 190, 1010, 450, 420)
    m.block(-300, -215, 410, 400, 300)
    m.block(-75, -210, 84, 380, 260)
    m.door = (170, -30)
    m.light(170, -90, 215, "ffc070")
    return m


def house4():
    """A dyer's house: twin domes over a long front, vats and cloth beside the door."""
    m = Ur("House4", 1080, 700)
    w, d, h = 1080, 700, 320
    m.mass(w, d - 60, 0, h, 18)
    m.terrace(w, d - 60, h)
    m.cupola(-320, 20, h, 170, 165, "tile", 8, False, 16, 9)
    m.pinnacle(-320, 20, h + 178)
    m.cupola(20, 20, h, 135, 100)
    m.badgir(330, 130, h, 220, 130, 400, 5)
    m.dyed(330, -190, h + 5, 330, ["indigo", "saffron", "teal", "madder", "white"], 150)
    with m.at(0, -(d - 60) / 2):
        with m.at(-320, 0):
            m.put(0, -6, 0, 250, 36, 392, "mud")
            m.put(0, -8, 392, 272, 48, 14, "white")
            with m.at(0, -26):
                m.arch(0, 0, 150, 330, "tileblue", "white", 12, thick=14)
                m.gate_leaf(0, 0, 100, 205)
                m.box(0, -3, 365, 230, 8, 26, "tile")
                m.bitmap(0, -8, 365, ["#.#.#.#.#.#.#", ".#.#.#.#.#.#."], 13, {"#": "white"})
        for x in (-60, 90, 240, 390):
            m.arch(x, 70, 82, 150, "dark", "mudlight", 9)
            m.box(x, -6, 246, 26, 8, 26, "tile", ry=pi / 4)
        for i, c in enumerate(("indigo", "madder", "saffron")):
            u = 60 + i * 150
            m.drum(u, -62, 0, 54, 46, "brick", 10)
            m.drum(u, -62, 46, 45, 3, c, 10)
            m.block(u, -62, 100, 100, 50)
            m.beam((u - 20, -62, 50), (u + 30, -50, 110), 5, "wood")
    m.block(0, 0, w + 10, d - 50, 420)
    m.door = (-320, -(d - 60) / 2 - 34)
    m.light(-320, -d / 2 - 60, 225, "ffc070")
    return m


# Shops ------------------------------------------------------------------------------------------------


def bay(m, w, d, h, wall="mud"):
    """An open-fronted shop: back, sides and a lintel, with a lit back wall."""
    m.put(0, d / 2 - 20, 0, w, 40, h, wall)
    for s in sides:
        m.put(s * (w / 2 - 25), 0, 0, 50, d, h, wall)
        m.block(s * (w / 2 - 25), 0, 50, d, h)
    m.put(0, -d / 2 + 30, h - 66, w, 60, 66, wall)
    m.put(0, 0, 0, w - 40, d - 40, 12, "brick")
    m.box(0, d / 2 - 42, h / 2, w - 100, 4, h - 20, "muddark")
    m.put(0, 0, h - 8, w, d, 14, "roof")
    m.put(0, 0, 0, w + 10, d + 10, 8, "muddark")
    m.block(0, d / 2 - 20, w, 40, h)


def shop0():
    """The carpet and dye seller."""
    m = Ur("Shop0", 860, 640)
    w, d, h = 860, 640, 330
    bay(m, w, d, h)
    m.terrace(w, d, h + 4)
    m.cupola(-190, 60, h + 6, 130, 110)
    m.cupola(140, 60, h + 6, 130, 110)
    sets = [["madder", "saffron", "indigo", "white"], ["indigo", "white", "madder", "saffron"], ["teal", "white", "saffron", "madder"],
            ["saffron", "madder", "white", "indigo"], ["madder", "white", "teal", "saffron"]]
    for i in range(5):
        m.cloth(-280 + i * 140, d / 2 - 46, 262, 112, 220, sets[i])
    for i, x in enumerate((-250, -134, 134, 250)):
        for k in range(4):
            m.box(x, -356, 10 + k * 15, 100, 110, 14, sets[(i + k) % 5][k % 3])
            m.box(x, -412, 10 + k * 15, 64, 3, 8, "white")
            m.beam((x - 36 + k * 24, -250, 14), (x - 36 + k * 24, -190, 170), 20, sets[(i + k) % 5][(k + 1) % 4])
        m.block(x, -330, 104, 170, 80)
    for i, x in enumerate((-330, 330)):
        m.cloth(x + (25 if x > 0 else -25), -d / 2 - 6, 290, 92, 210, sets[3 - i * 2])
    m.awning(0, -d / 2 + 2, 312, 590, 110, 52, ["madder", "white"], 10, "wood")
    with m.at(-330, -d / 2 - 160, 0):
        m.rug(0, 0, 0, 170, 110, ["madder", "saffron", "indigo"])
    m.put(0, -d / 2 - 2, h - 10, 280, 12, 62, "door")
    m.bitmap(0, -d / 2 - 11, h + 21, ["#..o..#..o..#", ".#o#o#.#o#o#.", "..#...#...#..", ".#o#o#.#o#o#.", "#..o..#..o..#"], 9,
             {"#": "gold", "o": "saffron"})
    m.lantern(0, 40, 240, 1.2, "brass")
    m.light(0, -40, 230, "ffc070")
    m.door = (0, -d / 2 + 40)
    return m


def shop1():
    """The spice seller under a vault."""
    m = Ur("Shop1", 700, 700)
    w, d, h = 700, 700, 250
    bay(m, w, d, h)
    m.vault(0, 20, h, 300, d - 60, "mudlight", "y", 16)
    m.put(0, -d / 2 + 24, h, w, 46, 200, "mud")
    m.put(0, -d / 2 + 24, h + 200, 420, 46, 90, "mud")
    m.put(0, -d / 2 + 22, h + 290, 440, 54, 12, "white")
    for s in sides:
        m.put(s * 280, -d / 2 + 22, h + 200, 140, 54, 12, "white")
        m.badgir(s * 285, d / 2 - 70, h + 6, 110, 110, 260, 3)
    with m.at(0, -d / 2):
        m.arch(0, 184, 330, 250, "tileblue", "white", 12, thick=16)
        m.bitmap(0, -8, 330, STAR, 24, {"#": "saffron", "o": "white"})
        m.awning(0, -4, 262, 520, 100, 48, ["saffron", "white"], 9, "wood")
        m.block(0, -72, 480, 100, 90)
        # Spice cones in brass trays along the counter.
        m.put(0, -72, 0, 480, 96, 66, "door")
        m.box(0, -121, 34, 470, 4, 46, "tile")
        for i in range(6):
            u = -195 + i * 78
            m.drum(u, -80, 66, 36, 7, "brass", 8)
            m.heap(u, -80, 73, 31, 46, ["saffron", "madder", "7d8f35", "c96a2a", "f0e4cb", "6b3a22"][i])
    for i in range(5):
        x = -230 + i * 115
        m.put(x, d / 2 - 80, 12, 100, 56, 70, "door")
        m.sack(x, d / 2 - 82, 82, 1.1, "linen", i * 7, ["madder", "teal", "saffron"][i % 3])
        m.jar(x, d / 2 - 60, 150, 17, 42, "clay")
    m.block(0, d / 2 - 80, 580, 70, 120)
    for i in range(3):
        m.basket(260, -d / 2 - 30 - i * 62 - 100, 0, 26, 26, ["madder", "saffron", "leaf"][i])
        m.sack(-272, -d / 2 - 130 - i * 60, 0, 0.9, "linen", 90, "madder")
    m.block(262, -d / 2 - 192, 60, 190, 50)
    m.block(-272, -d / 2 - 190, 60, 180, 50)
    m.door = (0, -d / 2 - 125)
    m.light(0, -d / 2 - 60, 170, "ffc070")
    m.lantern(0, -d / 2 - 90, 196, 1, "brass")
    return m


def shop2():
    """The coppersmith under a tall dome."""
    m = Ur("Shop2", 900, 660)
    w, d, h = 900, 660, 310
    bay(m, w, d, h, "brick")
    m.terrace(w, d, h + 4)
    m.drum(-170, 40, h, 205, 60, "brick", 8, 22.5)
    m.cupola(-170, 40, h + 60, 185, 165, "well", 8, False, 16, 9)
    m.pinnacle(-170, 40, h + 236)
    # The forge flue doubles as a wind tower.
    m.badgir(270, 120, h, 150, 150, 300, 3)
    with m.at(0, -d / 2):
        m.awning(-120, 0, 300, 560, 96, 48, ["teal", "white"], 9, "wood")
        m.put(290, -8, h - 110, 170, 14, 120, "door")
        with m.at(290, -18, h - 52):
            for a in range(4):
                m.box(0, 0, 0, 78, 6, 32, "copper", ry=a * pi / 4)
            m.box(0, -4, 0, 30, 6, 30, "gold", ry=pi / 4)
        for i in range(6):
            u = -350 + i * 92
            m.box(u, -20, 216, 3, 3, 40, "iron")
            m.jar(u, -20, 156, 19, 42, ["copper", "brass"][i % 2])
        m.put(-160, -58, 0, 400, 74, 62, "door")
        m.block(-160, -58, 400, 74, 90)
        for i in range(6):
            m.jar(-324 + i * 65, -58, 62, 25 - i % 3 * 4, 60 - i % 2 * 22, ["copper", "brass", "copper"][i % 3])
        for i in range(3):
            m.drum(250 + i * 6, -52, i * 26, 48 - i * 9, 27, "copper", 10)
        m.block(255, -52, 96, 96, 80)
    m.put(280, 60, 12, 160, 150, 90, "brick")
    m.box(280, -18, 60, 80, 8, 50, "fire")
    m.block(280, 60, 160, 150, 100)
    for i in range(4):
        m.drum(-300 + i * 100, d / 2 - 48, 180, 36, 5, "copper", 10)
        m.box(-300 + i * 100, d / 2 - 50, 130, 70, 5, 70, ["copper", "brass"][i % 2], ry=pi / 4)
    m.put(-150, 10, 12, 60, 40, 50, "wood")
    m.put(-150, 10, 62, 76, 26, 18, "iron")
    m.block(-150, 10, 70, 50, 80)
    m.light(280, -60, 90, "ff9a4a")
    m.light(-120, -d / 2 - 80, 190, "ffc070")
    m.door = (125, -d / 2 + 30)
    return m


# Great buildings --------------------------------------------------------------------------------------


def inn():
    """A caravanserai: arcades round a court with a trough, entered through a tall portal."""
    m = Ur("Inn", 1500, 1240)
    w, d, h = 1500, 1240, 320
    for x, y, a, b in ((0, 500, w, 240), (-630, -10, 240, 780), (630, -10, 240, 780), (0, -500, w, 240)):
        with m.at(x, y):
            m.mass(a, b, 0, h, 12)
            m.terrace(a, b, h, crest=False)
    m.tiles(0, 0, 4, 1020, 760, 6, "brick", 85)
    with m.at(0, 380):
        for x in (-390, -210, 210, 390):
            m.arch(x, 0, 120, 250, "dark", "white", 9, thick=11)
        m.put(0, 6, 0, 230, 40, 430, "mud")
        m.put(0, 6, 430, 256, 52, 14, "white")
        with m.at(0, -16):
            m.arch(0, 0, 160, 360, "tile", "white", 12, thick=15)
    for s in sides:
        with m.at(s * 510, 0, 0, -s * 90):
            for x in (-270, -90, 90, 270):
                m.arch(x, 0, 120, 250, "dark", "white", 9, thick=11)
    m.put(-130, -40, 0, 330, 90, 44, "brick")
    m.put(-130, -40, 36, 300, 60, 10, "water")
    for i in range(5):
        m.sack(240 + (i % 3) * 66, 120 + (i // 3) * 60, 0, 1.1, "linen", i * 20, ["madder", "teal", "saffron"][i % 3])
    m.palm(320, -170, 0, 420, 150)
    m.palm(-370, 180, 0, 350, 135)
    for x in (-560, -320, -80, 160, 400):
        m.cupola(x + 80, 510, h, 92, 74, eye=x % 160 == 0)
    for y in (-260, -20, 220):
        m.cupola(630, y, h, 86, 70)
    m.badgir(-630, 130, h, 170, 170, 460, 4)
    m.badgir(-630, -170, h, 130, 130, 330, 3)
    m.rug(-420, -500, h + 6, 210, 130, ["madder", "saffron", "indigo"])
    m.rug(420, -500, h + 6, 210, 130, ["indigo", "white", "madder"])
    for x in (-470, 370):
        m.box(x, -500, h + 20, 60, 60, 24, "saffron")
    with m.at(0, -620):
        m.put(0, 20, 0, 380, 90, 520, "mud")
        m.put(0, 16, 520, 410, 104, 16, "white")
        for s in sides:
            m.put(s * 186, -4, 0, 52, 66, 540, "mudlight")
            m.cupola(s * 186, -4, 540, 32, 34, "tile", 0, False, 8, 5, 8)
        with m.at(0, -28):
            m.arch(0, 0, 250, 440, "tileblue", "white", 14, thick=18)
            m.gate_leaf(0, 0, 150, 270)
            m.bitmap(0, -4, 336, STAR, 17, {"#": "saffron", "o": "white"})
            m.box(0, -4, 484, 300, 8, 34, "tile")
            m.bitmap(0, -9, 484, ["#..#..#..#..#..#", ".##.##.##.##.##."], 15, {"#": "white"})
        for x in (-600, -440, -290, 290, 440, 600):
            m.arch(x, 80, 80, 170, "dark", "mudlight", 9)
        # The inn's sign is a lit kettle on a bracket.
        m.box(250, -52, 300, 8, 100, 8, "wood")
        m.jar(250, -86, 226, 26, 58, "brass")
        m.box(250, -86, 288, 3, 3, 20, "iron")
        for x in (-440, 440):
            m.put(x, -40, 0, 260, 70, 42, "door")
            m.rug(x, -40, 42, 250, 64, ["madder", "saffron", "indigo"])
            m.block(x, -40, 260, 70, 46)
        for x in (-240, 240):
            m.lantern(x, -60, 210, 1.3, "brass", True)
            m.box(x, -40, 250, 6, 60, 6, "wood")
    m.block(0, 0, w + 10, d + 10, 520)
    m.door = (0, -d / 2 - 28)
    return m


def hall():
    """The Well Lancers' lodge: a lance court behind a tiled gate, four wind towers, a turquoise dome."""
    m = Ur("Hall", 2200, 1600)
    w, d, h = 2200, 1600, 400
    with m.at(0, 200):
        m.mass(w, 1200, 0, h, 40)
        m.terrace(w, 1200, h, 44)
    # Dome over the lance hall.
    m.put(0, 300, h, 700, 620, 120, "mud")
    m.put(0, 300, h + 120, 724, 644, 14, "white")
    for i in range(4):
        with m.at(0, 300, h, i * 90):
            for x in (-190, 0, 190):
                m.arch(x, -(310 if i % 2 == 0 else 350) + 90 - 90, 80, 96, "dark", "white", 8)
    m.drum(0, 300, h + 134, 292, 70, "tileblue", 16)
    m.drum(0, 300, h + 204, 300, 10, "white", 16)
    m.dome(0, 300, h + 210, 286, 300, "well", 16, 13, point=1.7)
    for i in range(16):
        a = 2 * pi * i / 16
        for k in range(5):
            t, u = k / 5, (k + 1) / 5 * 0.98
            p, q = [(286 * (1 - v ** 1.7) ** (1 / 1.7) + 4, h + 210 + v * 300) for v in (t, u)]
            m.beam((p[0] * cos(a), 300 + p[0] * sin(a), p[1]), (q[0] * cos(a), 300 + q[0] * sin(a), q[1]), 9, "white" if i % 2 else "saffron")
    m.pinnacle(0, 300, h + 505)
    for s in sides:
        m.badgir(s * 860, 560, h, 230, 200, 620, 5, "white")
        m.badgir(s * 860, 40, h, 190, 170, 460, 4, "white")
        for y in (180, 420):
            m.cupola(s * 560, y, h, 110, 86)
        m.rug(s * 560, -190, h + 6, 240, 150, ["teal", "saffron", "indigo"])
    # Two wings hold the forecourt.
    for s in sides:
        with m.at(s * 880, -560):
            m.mass(420, 420, 0, 330, 10)
            m.terrace(420, 420, 330)
            m.cupola(0, 0, 330, 150, 120, "mudlight", 8)
            with m.at(0, -210):
                m.arch(0, 40, 170, 240, "tile", "white", 12, thick=16)
                m.bitmap(0, -8, 140, LANCE, 13, {"#": "saffron", "o": "white"})
        with m.at(s * 670, -560, 0, -s * 90):
            m.arch(-90, 0, 110, 220, "dark", "white", 9)
            m.arch(90, 0, 110, 220, "dark", "white", 9)
    m.tiles(0, -590, 6, 1330, 390, 8, "brick", 95)
    for i in range(3):
        m.put(0, -430 - i * 26, 6, 640 + i * 60, 60, 30 - i * 9, "white")
        m.block(0, -430 - i * 26, 640 + i * 60, 60, 36 - i * 9)
    # The portal.
    with m.at(0, -400):
        m.put(0, 0, 0, 620, 130, 700, "mud")
        m.put(0, -4, 700, 656, 150, 20, "white")
        for i in range(7):
            m.put((i - 3) * 88, -30, 720, 50, 50, 40, "tile")
        for s in sides:
            m.put(s * 300, -30, 0, 66, 90, 760, "mudlight")
            for z in range(90, 720, 105):
                m.box(s * 300, -76, z, 50, 6, 50, "tile" if (z // 105) % 2 else "tileblue")
                m.box(s * 300, -79, z, 24, 6, 24, "white", ry=pi / 4)
            m.cupola(s * 300, -30, 760, 44, 50, "well", 0, False, 8, 5, 8)
            m.pinnacle(s * 300, -30, 812)
        with m.at(0, -65):
            m.arch(0, 30, 400, 610, "tileblue", "white", 18, thick=26)
            m.gate_leaf(0, 30, 190, 330, "teal")
            m.bitmap(0, -7, 480, LANCE, 17, {"#": "gold", "o": "well"}, 8)
            for x in (-150, 150):
                m.banner(x, -14, 420, 84, 240, "teal", "saffron", LANCE, 7, {"#": "gold", "o": "white"})
    with m.at(0, -400):
        for s in sides:
            m.arch(s * 460, 60, 110, 220, "dark", "white", 9)
            m.banner(s * 585, -14, 390, 96, 270, "teal", "saffron", LANCE, 8, {"#": "gold", "o": "white"})
            # Lances stand ready in the forecourt.
            with m.at(s * 470, -110):
                m.put(0, 0, 0, 220, 34, 60, "door")
                for i in range(7):
                    m.put(-90 + i * 30, 0, 40, 6, 6, 250, "wood")
                    m.put(-90 + i * 30, 0, 290, 12, 6, 32, "steel")
                    m.box(-90 + i * 30 + 10, 0, 268, 16, 3, 20, "teal" if i % 2 else "saffron")
                m.block(0, 0, 220, 40, 150)
            m.lantern(s * 235, -150, 250, 1.6, "brass", True)
            m.put(s * 235, -150, 6, 16, 16, 212, "wood")
            m.block(s * 235, -150, 24, 24, 260)
    m.drum(0, -690, 6, 70, 44, "white", 12)
    m.drum(0, -690, 46, 56, 6, "water", 12)
    m.round_block(0, -690, 72, 60)
    m.block(0, 200, w + 10, 1210, 600)
    m.block(0, -400, 660, 140, 700)
    for s in sides:
        m.block(s * 880, -560, 430, 430, 420)
    m.door = (0, -480)
    return m


def court():
    """The Water Court: three tiers of arches between minarets, a tiled dome and the great eight-sided wind tower."""
    m = Ur("Court", 3800, 2500)
    h = 470
    with m.at(0, 420):
        m.mass(3500, 1500, 0, h, 24)
        m.terrace(3500, 1500, h, 50)
    # The facade: tiers of niches that step in towards the portal.
    front = -400
    for tier, (half, z, tall, n) in enumerate(((1750, 0, 330, 6), (1450, 330, 280, 5), (1010, 610, 250, 3))):
        with m.at(0, front):
            for s in sides:
                a, b = 330, half
                m.put(s * (a + b) / 2, 0, z, b - a, 150, tall, "mud")
                m.put(s * (a + b) / 2, -4, z + tall - 18, b - a + 12, 168, 18, "white")
                for i in range(n):
                    x = s * (a + (i + 0.5) * (b - a) / n)
                    with m.at(0, -75):
                        m.arch(x, z + 16, (b - a) / n * 0.66, tall - 66, "dark" if tier else "muddark", "white", 16, thick=13)
                        if tier == 0:
                            m.put(x, -6, z, 88, 8, 168, "white")
                            m.put(x, -10, z, 70, 8, 156, "tileblue")
                        else:
                            m.box(x, -6, z + 46, (b - a) / n * 0.66, 9, 9, "tile")
                            m.box(x, -3, z + 30, (b - a) / n * 0.62, 6, 24, "tile")
                        m.box(x, -4, z + tall - 32, (b - a) / n * 0.8, 9, 16, "tile" if i % 2 else "tileblue")
                for i in range(n):
                    m.put(s * (a + (i + 0.5) * (b - a) / n), -40, z + tall, 60, 34, 28, "mudlight")
    with m.at(0, front - 40):
        m.put(0, 0, 0, 720, 230, 1040, "mud")
        m.put(0, -4, 1040, 760, 250, 26, "white")
        for i in range(8):
            m.put((i - 3.5) * 92, -60, 1066, 56, 56, 48, "tile")
        with m.at(0, -115):
            for s in sides:
                m.box(s * 318, -5, 500, 74, 12, 1000, "tileblue")
                for z in range(60, 1010, 92):
                    m.box(s * 318, -12, z, 40, 8, 40, "white", ry=pi / 4)
                    m.box(s * 318, -16, z, 20, 8, 20, "saffron", ry=pi / 4)
            m.box(0, -5, 986, 560, 12, 74, "tileblue")
            m.bitmap(0, -13, 986, ["#..o..#..o..#..o..#", ".#o#o#.#o#o#.#o#o#.", "#..o..#..o..#..o..#"], 24, {"#": "white", "o": "well"})
            m.arch(0, 50, 500, 860, "tile", "white", 24, thick=30)
            m.arch(0, 50, 330, 640, "tileblue", "white", 18, thick=20)
            m.gate_leaf(0, 50, 200, 380, "door")
            m.bitmap(0, -12, 560, ["...#...", "..#.#..", ".#.o.#.", "#.ooo.#", ".#.o.#.", "..#.#..", "...#..."], 26, {"#": "gold", "o": "white"}, 8)
        # Minarets
        for s in sides:
            with m.at(s * 330, 20, 1066):
                m.drum(0, 0, 0, 68, 44, "white", 12)
                for i in range(9):
                    m.drum(0, 0, 44 + i * 76, 58 - i * 1.6, 77, ["mud", "tile", "mud", "tileblue"][i % 4], 8, 22.5 * (i % 2))
                m.drum(0, 0, 728, 82, 16, "white", 12)
                for a in m.around(74, 12):
                    m.put(0, 0, 744, 10, 8, 44, "tile")
                m.drum(0, 0, 744, 40, 100, "mudlight", 12)
                m.drum(0, 0, 788, 80, 8, "white", 12)
                m.cupola(0, 0, 844, 56, 76, "well", 0, False, 12, 6, 10)
                m.pinnacle(0, 0, 926)
    # The domed audience chamber behind the portal.
    m.drum(0, 330, h, 520, 130, "mud", 16)
    m.drum(0, 330, h + 130, 535, 18, "white", 16)
    for i in m.around(520, 16, 0):
        if 4 < i < 12:
            continue
        with m.at(0, 330):
            m.arch(0, h + 14, 110, 104, "dark" if i % 2 else "light", "white", 8)
    m.drum(0, 330, h + 148, 440, 110, "tileblue", 16)
    m.drum(0, 330, h + 258, 452, 14, "white", 16)
    m.dome(0, 330, h + 266, 430, 450, "well", 16, 13, point=1.7)
    for i in range(12):
        a = 2 * pi * (i + 0.5) / 12
        for k in range(5):
            t, u = k / 5, (k + 1) / 5 * 0.98
            p, q = [(430 * (1 - v ** 1.7) ** (1 / 1.7) + 5, h + 266 + v * 450) for v in (t, u)]
            m.beam((p[0] * cos(a), 330 + p[0] * sin(a), p[1]), (q[0] * cos(a), 330 + q[0] * sin(a), q[1]), 12, "white" if i % 2 else "saffron")
    m.pinnacle(0, 330, h + 712)
    # The eight-sided wind tower.
    with m.at(1180, 600, h):
        m.put(0, 0, 0, 420, 420, 110, "mud")
        m.put(0, 0, 110, 440, 440, 12, "white")
        for i in range(8):
            m.drum(0, 0, 122 + i * 78, 172 - i * 3, 79, "mud" if i % 2 else "mudlight", 8, 22.5)
        m.drum(0, 0, 746, 172, 14, "white", 8, 22.5)
        m.drum(0, 0, 760, 118, 400, "dark", 8, 22.5)
        for i in m.around(150, 8, 0):
            for x in (-58, -20, 20, 58):
                m.put(x, 14, 760, 13, 26, 400, "mud")
            m.put(0, 14, 1096, 126, 24, 64, "mudlight")
            m.put(0, 14, 900, 126, 12, 9, "mud")
            m.beam((38, 10, 900), (38, -50, 900), 8, "wood")
        m.drum(0, 0, 1160, 178, 16, "white", 8, 22.5)
        m.drum(0, 0, 1176, 190, 14, "tile", 8, 22.5)
        m.cupola(0, 0, 1190, 130, 80, "mudlight", 0, True, 8, 6)
    for x, y, a, k in ((-1180, 760, 260, 620), (-1500, 200, 200, 470), (-820, 1020, 180, 430), (1540, 1000, 200, 460)):
        m.badgir(x, y, h, a, a * 0.86, k, 4, "white")
    for x, y, r in ((-800, 560, 130), (-1500, 620, 120), (740, 850, 130), (1560, 160, 110), (820, 60, 120), (-700, 40, 100)):
        m.cupola(x, y, h, r, r * 0.8, steps=5)
    # A roof garden round a star pool, and the scribes' shaded terrace.
    with m.at(-1130, 280, h + 5):
        m.tiles(0, 0, 6, 520, 560, 8, "white", 90)
        for i in range(4):
            with m.at(0, 0, 0, i * 90):
                for t in sides:
                    m.put(t * 165, -185, 6, 130, 120, 24, "tile")
                    m.put(t * 165, -185, 28, 112, 102, 6, "soil")
                    m.plant(t * 165, -185, 34, 48, 40, "leaf", 6, ["madder", "saffron", "flower", "white"][i])
        for a in (0, 45):
            m.put(0, 0, 6, 170, 170, 14, "tileblue", rz=a * pi / 180)
            m.put(0, 0, 14, 146, 146, 9, "water", rz=a * pi / 180)
        m.drum(0, 0, 20, 18, 20, "white", 8)
        m.tree(-190, 210, 8, 260, 85, "wood", "leaf", 14, "madder")
        m.tree(190, 210, 8, 230, 80, "wood", "leaf", 14, "saffron")
    with m.at(1180, 60, h + 5):
        for x in (-230, 0, 230):
            for y in (-140, 140):
                m.put(x, y, 0, 16, 16, 220, "wood")
        for i in range(9):
            c = ["madder", "white", "teal"][i % 3]
            m.beam((-240 + i * 60, 145, 232), (-240 + i * 60, 0, 200), 5, c, 60)
            m.beam((-240 + i * 60, 0, 200), (-240 + i * 60, -145, 226), 5, c, 60)
        m.rug(0, -200, 0, 380, 130, ["indigo", "saffron", "madder"])
        for x in (-110, 0, 110):
            m.put(x, -200, 6, 50, 50, 20, "saffron")
    # The forecourt: a long basin, palms and the hour stone where shade is auctioned.
    m.tiles(0, -860, 8, 3300, 760, 10, "brick", 190, 3)
    m.put(0, -960, 0, 460, 480, 30, "white")
    m.put(0, -960, 24, 400, 420, 10, "water")
    m.box(0, -960, 35, 8, 380, 1, "well")
    for y in (-1100, -960, -820):
        m.drum(0, y, 30, 24, 18, "white", 8)
        m.drum(0, y, 48, 8, 34, "well", 6)
    m.block(0, -960, 460, 480, 60)
    for s in sides:
        for x in (520, 1000, 1480):
            m.put(s * x, -1040, 0, 120, 120, 34, "white")
            m.put(s * x, -1040, 30, 100, 100, 6, "soil")
            m.palm(s * x, -1040, 30, 440 + x % 90, 165, fronds=7)
            m.block(s * x, -1040, 120, 120, 200)
        for x in (760, 1240):
            m.put(s * x, -1040, 0, 22, 22, 250, "wood")
            m.lantern(s * x, -1040, 282, 1.9, "brass", True)
            m.block(s * x, -1040, 30, 30, 250)
        m.banner(s * 760, front - 100, 326, 110, 250, "tileblue", "saffron", STAR, 14, {"#": "gold", "o": "white"})
        m.banner(s * 1230, front - 100, 326, 110, 250, "tileblue", "saffron", STAR, 14, {"#": "gold", "o": "white"})
    m.block(0, 420, 3510, 1510, 800)
    m.block(0, front, 3510, 170, 900)
    m.block(0, front - 40, 730, 240, 1100)
    m.door = (0, front - 170)
    return m


def landmark():
    """The public cistern: a sunk dome with four wind towers and a stair down to the cold water."""
    m = Ur("Landmark", 1300, 1500)
    with m.at(0, 180):
        m.drum(0, 0, 0, 560, 60, "muddark", 16)
        m.drum(0, 0, 60, 540, 26, "brick", 16)
        m.dome(0, 0, 86, 470, 380, "mudlight", 16, 17, point=1.85)
        for i in range(8):
            a = 2 * pi * (i + 0.5) / 8
            for k in range(7):
                t, u = k / 7, (k + 1) / 7 * 0.98
                p, q = [(470 * (1 - v ** 1.85) ** (1 / 1.85) + 5, 86 + v * 380) for v in (t, u)]
                m.beam((p[0] * cos(a), p[0] * sin(a), p[1]), (q[0] * cos(a), q[0] * sin(a), q[1]), 13, "brick")
        m.drum(0, 0, 460, 74, 26, "white", 12)
        m.drum(0, 0, 486, 50, 6, "dark", 12)
        for s in sides:
            for t in sides:
                m.badgir(s * 440, t * 430, 0, 190, 190, 900, 4, "white")
                m.block(s * 440, t * 430, 200, 200, 900)
        m.round_block(0, 0, 560, 400)
    # The stair house.
    with m.at(0, -470):
        for s in sides:
            m.put(s * 185, 0, 0, 90, 380, 250, "mud")
            m.put(s * 185, 0, 250, 104, 394, 14, "white")
            m.block(s * 185, 0, 94, 384, 260)
            for y in (-110, 0, 110):
                with m.at(s * 140, y, 0, -s * 90):
                    m.arch(0, 70, 62, 110, "tile", "white", 6)
        for i in range(9):
            m.put(0, -170 + i * 38, 0, 284, 39, 34 - i * 3.6 + 1, "white" if i % 2 else "mudlight")
        m.put(0, 170, 0, 460, 60, 400, "mud")
        m.put(0, 166, 400, 490, 76, 16, "white")
        with m.at(0, 140):
            m.arch(0, 0, 230, 340, "tileblue", "white", 14, thick=18)
            m.arch(0, 0, 150, 230, "well", "white", 9)
            m.bitmap(0, -8, 288, STAR, 11, {"#": "gold", "o": "white"})
        m.block(0, 170, 460, 70, 400)
        for s in sides:
            m.jar(s * 280, -120, 0, 28, 84, "clay")
            m.jar(s * 290, -56, 0, 20, 58, "teal")
            m.lantern(s * 185, -200, 300, 1.3, "brass", True)
            m.put(s * 185, -170, 264, 20, 20, 60, "wood")
    m.door = (0, -390)
    return m


# Streets ----------------------------------------------------------------------------------------------


def tower():
    """A pigeon tower: a tapering drum full of roosts, crowned with little turrets."""
    m = Ur("Tower", 520, 520)
    for i in range(9):
        m.drum(0, 0, i * 96, 250 - i * 8, 97, ["mud", "mudlight"][i % 2], 16)
    for z, r, c in ((190, 238, "white"), (480, 214, "tile"), (770, 192, "white")):
        m.drum(0, 0, z, r, 18, c, 16)
    for z in (270, 560):
        for i in m.around(232 - z * 0.078, 8, 22.5 if z > 300 else 0):
            for x in (-26, 0, 26):
                for k in range(2):
                    m.box(x, 2, z + k * 34, 14, 10, 18, "dark")
                    m.box(x, -6, z + k * 34 - 13, 20, 16, 5, "wood")
    m.drum(0, 0, 864, 206, 16, "white", 16)
    m.drum(0, 0, 880, 184, 12, "roof", 16)
    for i in m.around(180, 8):
        m.put(0, 6, 880, 44, 30, 70, "mudlight")
        m.put(0, 6, 950, 26, 22, 20, "mudlight")
    m.drum(0, 0, 890, 84, 130, "mud", 8)
    m.cupola(0, 0, 1020, 88, 74, "well", 0, False, 12, 6)
    m.pinnacle(0, 0, 1108)
    with m.at(0, -246):
        m.gate_leaf(0, 0, 100, 206)
        m.lantern(84, -34, 200, 1, "brass", True)
        m.box(84, -14, 234, 6, 44, 6, "wood")
    for x, y, z in ((60, -120, 960), (-110, -96, 960), (120, 40, 958), (-60, -230, 890)):
        m.put(x, y, z, 12, 22, 12, "linen")
        m.put(x, y - 12, z + 8, 8, 9, 10, "linen")
    m.round_block(0, 0, 250, 900)
    m.door = (0, -250)
    return m


def merlons(m, w, y, z, pitch=62):
    n = round(w / pitch)
    for i in range(n):
        x = ((i + 0.5) / n - 0.5) * w
        m.put(x, y, z, 38, 30, 34, "mudlight")
        m.put(x, y, z + 34, 22, 26, 20, "mudlight")


def wall():
    m = Ur("Wall", 800, 160)
    m.put(0, 0, 0, 800, 170, 110, "muddark")
    m.put(0, 0, 110, 800, 146, 150, "mud")
    m.put(0, 0, 260, 800, 126, 150, "mud")
    m.patches(800, 146, 30, 330, "mudlight", 14, (50, 140), 4, (0, 2))
    m.patches(800, 172, 10, 90, "brick", 8, (26, 60), 3, (0, 2))
    m.box(0, 0, 360, 800, 134, 12, "white")
    for s in sides:
        m.put(0, s * 52, 410, 800, 24, 34, "mud")
        merlons(m, 800, s * 52, 440)
    m.put(0, 0, 408, 800, 90, 6, "roof")
    for x in (-300, -100, 100, 300):
        with m.at(x, -73):
            m.arch(0, 160, 34, 90, "dark", "mudlight", 7)
        m.put(x - 100, -70, 0, 60, 44, 300, "mud")
    m.block(0, 0, 800, 172, 440)
    return m


def wall_tower():
    m = Ur("WallTower", 440, 440)
    for i in range(6):
        m.drum(0, 0, i * 92, 214 - i * 6, 93, ["muddark", "mud", "mudlight", "mud"][min(i, 3)], 16)
    m.drum(0, 0, 330, 200, 16, "tile", 16)
    m.drum(0, 0, 552, 202, 16, "white", 16)
    m.drum(0, 0, 566, 180, 8, "roof", 16)
    for i in m.around(186, 14):
        m.put(0, 8, 566, 44, 30, 46, "mudlight")
        m.put(0, 8, 612, 26, 26, 20, "mudlight")
    for i in m.around(190, 6):
        m.arch(0, 400, 40, 100, "dark", "white", 7)
    m.put(0, 0, 570, 10, 10, 260, "wood")
    m.box(52, 0, 790, 100, 4, 64, "teal")
    m.box(52, 0, 790, 40, 6, 24, "saffron")
    m.round_block(0, 0, 214, 620)
    return m


def gate():
    m = Ur("Gate", 1320, 560)
    for s in sides:
        with m.at(s * 460, 0):
            for i in range(7):
                m.drum(0, 0, i * 100, 212 - i * 5, 101, ["muddark", "mud", "mudlight"][min(i, 1) + i % 2], 16)
            for z, c in ((300, "tile"), (560, "tileblue"), (690, "white")):
                m.drum(0, 0, z, 212 - z * 0.05 + 6, 20, c, 16)
            m.drum(0, 0, 704, 186, 10, "roof", 16)
            for i in m.around(184, 14):
                m.put(0, 6, 704, 44, 30, 50, "mudlight")
                m.put(0, 6, 754, 24, 24, 20, "mudlight")
            m.cupola(0, 0, 712, 116, 100, "well", 0, False, 12, 7, 20)
            m.pinnacle(0, 0, 832)
            m.round_block(0, 0, 212, 700)
            for i in m.around(200, 6, 30):
                m.arch(0, 400, 44, 110, "dark", "white", 7)
    # The passage: 520 wide and open, with the arch carried high above the road.
    for s in sides:
        m.put(s * 275, 0, 0, 50, 420, 560, "mud")
        m.block(s * 275, 0, 50, 420, 560)
    m.put(0, 0, 560, 620, 420, 170, "mud")
    m.put(0, 0, 726, 640, 440, 16, "white")
    for s in sides:
        merlons(m, 600, s * 200, 740)
        with m.at(0, s * 210, 0, 0 if s < 0 else 180):
            for i, (a, b) in enumerate(((250, 0), (232, 1), (198, 2), (146, 3), (70, 4))):
                for t in sides:
                    m.put(t * (250 + a) / 2 if i else t * 250, 14, 400 + b * 33, 262 - a if i else 20, 34, 34, "white")
            m.box(0, -4, 640, 520, 8, 90, "tileblue")
            m.bitmap(0, -9, 640, ["#..o..#..o..#..o..#", ".#o#o#.#o#o#.#o#o#.", "..#...#...#...#...#", ".#o#o#.#o#o#.#o#o#.", "#..o..#..o..#..o..#"], 15, {"#": "white", "o": "well"})
        for t in sides:
            m.box(t * 236, s * 90, 180, 22, 170, 360, "door")
            for z in (60, 180, 300):
                m.box(t * 224, s * 90, z, 6, 160, 10, "brass")
    m.boards(0, 0, 4, 500, 420, 8, "brick", 60, "x")
    m.lantern(0, -190, 470, 2, "brass", True)
    m.box(0, -190, 535, 5, 5, 60, "iron")
    for s in sides:
        m.banner(s * 460, -222, 540, 90, 210, "teal", "saffron", STAR, 11, {"#": "gold", "o": "white"})
    m.door = (0, 0)
    return m


def well():
    m = Ur("Well", 330, 330)
    m.drum(0, 0, 0, 150, 16, "brick", 12)
    m.ring(0, 0, 16, 96, 26, 74, "brick", 14)
    m.drum(0, 0, 16, 74, 30, "water", 12)
    m.ring(0, 0, 90, 102, 36, 12, "white", 14)
    for s in sides:
        for t in sides:
            m.put(s * 112, t * 112, 0, 30, 30, 250, "mud")
            m.put(s * 112, t * 112, 0, 40, 40, 26, "tile")
    m.put(0, 0, 250, 280, 280, 20, "white")
    m.cupola(0, 0, 270, 122, 104, "well", 8, False, 12, 7, 12)
    m.pinnacle(0, 0, 384)
    m.box(0, 0, 176, 210, 16, 16, "wood")
    m.box(0, 0, 130, 3, 3, 80, "rope")
    m.drum(0, 0, 78, 17, 26, "door", 8)
    m.jar(-60, -150, 0, 19, 54, "clay")
    m.jar(130, -160, 0, 15, 42, "teal")
    m.block(0, 0, 260, 260, 250)
    return m


def stall(name, cloths, goods):
    m = Ur(name, 280, 220)
    m.put(0, 0, 0, 240, 90, 70, "door")
    m.box(0, -47, 38, 236, 5, 50, cloths[0])
    m.box(0, -50, 38, 236, 3, 8, "white")
    m.awning(0, 80, 262, 280, 124, 36, cloths, 7, "wood")
    for s in sides:
        m.put(s * 132, 80, 0, 9, 9, 260, "wood")
    m.block(0, 0, 240, 90, 80)
    goods(m)
    return m


def stall0():
    def goods(m):
        for i in range(4):
            m.basket(-88 + i * 58, -8, 70, 26, 14, ["fruit", "madder", "leaf", "saffron"][i])
        for i in range(3):
            m.drum(-80 + i * 60, 60, 0, 28, 40, "leaf", 8)
            m.drum(-80 + i * 60, 60, 40, 22, 8, "leaf", 8)
        m.crate(150, 20, 0, 56, "plank", 12, "madder")
        m.block(150, 20, 60, 60, 60)
    return stall("Stall0", ["teal", "white"], goods)


def stall1():
    def goods(m):
        for i in range(4):
            m.jar(-90 + i * 58, 6, 70, 20 - i % 2 * 5, 52 - i % 3 * 10, ["teal", "clay", "tileblue", "copper"][i])
            m.drum(-90 + i * 58, -30, 70, 15, 5, ["white", "tile"][i % 2], 8)
        m.cloth(-150, -60, 170, 44, 120, ["indigo", "white", "saffron", "madder"])
        m.put(-150, -56, 0, 6, 6, 176, "wood")
        m.lantern(60, -90, 186, 0.9, "brass", True)
        m.jar(150, 0, 0, 24, 74, "clay")
    return stall("Stall1", ["saffron", "madder"], goods)


def lamp():
    m = Ur("Lamp", 60, 60)
    m.put(0, 0, 0, 58, 58, 18, "brick")
    m.put(0, 0, 18, 42, 42, 130, "mud")
    m.put(0, 0, 70, 46, 46, 16, "tile")
    m.put(0, 0, 148, 54, 54, 10, "white")
    for s in sides:
        for t in sides:
            m.put(s * 19, t * 19, 158, 10, 10, 58, "mud")
    m.put(0, 0, 160, 20, 20, 44, "lamp")
    m.put(0, 0, 214, 54, 54, 9, "white")
    m.cupola(0, 0, 222, 22, 26, "well", 0, False, 8, 4, 4)
    m.light(0, 0, 190)
    m.block(0, 0, 50, 50, 230)
    return m


def fence():
    """A garden wall of pierced brick."""
    m = Ur("Fence", 400, 44)
    m.put(0, 0, 0, 400, 40, 34, "muddark")
    for j in range(3):
        for i in range(11 - j % 2):
            m.put((i - (10 - j % 2) / 2) * 37, 0, 34 + j * 15, 21, 28, 15, "brick")
    m.put(0, 0, 79, 400, 38, 12, "mudlight")
    for s in sides:
        m.put(s * 190, 0, 0, 40, 46, 104, "mud")
        m.put(s * 190, 0, 104, 30, 34, 14, "white")
    m.block(0, 0, 400, 44, 110)
    return m


def prop0():
    """A roofed length of alley: two walls, three buttress arches and a sleeping room over the shade."""
    m = Ur("Prop0", 640, 700)
    for s in sides:
        m.put(s * 270, 0, 0, 100, 700, 330, "mud")
        m.block(s * 270, 0, 100, 700, 330)
        for y in (-230, 0, 230):
            with m.at(s * 220, y, 0, -s * 90):
                m.arch(0, 0, 130, 210, "muddark", "white", 8)
    for y in (-300, 300):
        m.put(0, y, 300, 640, 90, 70, "mud")
        m.put(0, y, 370, 650, 100, 12, "white")
        for s in sides:
            for i, x in enumerate((205, 170, 120)):
                m.put(s * x, y, 270 - 0 + i * 12 - 24, 60, 80, 40, "mudlight")
    m.put(0, 70, 330, 520, 340, 190, "mud")
    with m.at(0, 70, 520):
        m.terrace(520, 340, 0, 26)
        m.cupola(0, 0, 0, 100, 74)
    with m.at(0, -100):
        for x in (-150, 0, 150):
            m.lattice(x, 430, 74, 90, "teal", x == 0)
    for y in (-190,):
        for x in range(-180, 200, 60):
            m.beam((x, -255, 345), (x, -100, 345), 14, "wood")
    m.lantern(0, -250, 250, 1.2, "brass", True)
    m.box(0, -250, 295, 4, 4, 30, "iron")
    m.door = (0, 0)
    return m


def prop1():
    """Water jars waiting for the evening share."""
    m = Ur("Prop1", 230, 160)
    m.put(0, 26, 0, 210, 76, 24, "brick")
    for i, (x, y, z, r, h, c) in enumerate(((-72, 28, 24, 32, 94, "clay"), (0, 34, 24, 28, 80, "clay"), (68, 26, 24, 32, 90, "teal"),
                                            (-38, -38, 0, 23, 62, "clay"), (30, -44, 0, 19, 48, "tileblue"), (84, -40, 0, 22, 56, "clay"))):
        m.jar(x, y, z, r, h, c, "wood" if i % 2 else None)
    m.box(-88, -46, 5, 44, 10, 10, "copper")
    m.block(0, 14, 220, 100, 90)
    m.block(20, -40, 160, 44, 55)
    return m


def prop2():
    """Dye vats and drying cloth."""
    m = Ur("Prop2", 480, 330)
    m.dyed(0, 90, 0, 420, ["indigo", "saffron", "madder", "teal", "white", "indigo"], 200)
    m.dyed(30, 150, 0, 380, ["madder", "white", "teal", "saffron"], 180)
    for i, c in enumerate(("indigo", "madder", "saffron")):
        x = -140 + i * 130
        m.drum(x, -50, 0, 56, 50, "brick", 12)
        m.ring(x, -50, 50, 58, 12, 7, "white", 12)
        m.drum(x, -50, 50, 46, 3, c, 12)
        m.beam((x - 24, -50, 54), (x + 26, -30, 126), 6, "wood")
        m.round_block(x, -50, 56, 60)
    m.heap(200, -100, 0, 34, 34, "indigo")
    m.block(0, 120, 440, 90, 200)
    return m


def prop3():
    """The hour stone: shade is measured on its steps and auctioned by the handspan."""
    m = Ur("Prop3", 300, 300)
    m.drum(0, 0, 0, 148, 14, "white", 16)
    m.drum(0, 0, 14, 128, 6, "mudlight", 16)
    for i in m.around(108, 12):
        m.box(0, 0, 21, 12, 34 if i % 3 else 46, 3, "tileblue" if i % 3 else "madder")
    m.put(0, 20, 20, 40, 40, 60, "brick")
    for i in range(6):
        m.put(0, 52 - i * 22, 20, 14, 23, 172 - i * 28, "tile")
        m.put(0, 52 - i * 22, 192 - i * 28, 20, 24, 6, "white")
    m.put(0, 66, 20, 34, 26, 190, "mud")
    m.cupola(0, 66, 210, 20, 22, "well", 0, False, 8, 4, 4)
    m.block(0, 20, 60, 150, 200)
    return m


def prop4():
    """A caravan rest: bales, a saddle and a water skin under a pole."""
    m = Ur("Prop4", 260, 200)
    for i, (x, y, z, c) in enumerate(((-70, 30, 0, "linen"), (10, 36, 0, "madder"), (-32, 32, 54, "indigo"), (80, 30, 0, "linen"))):
        m.put(x, y, z, 74, 62, 52, c)
        for t in (-20, 20):
            m.put(x + t, y, z, 6, 66, 54, "rope")
        m.box(x, y, z + 26, 78, 66, 5, "rope")
    m.beam((-90, -40, 40), (50, -40, 40), 30, "door")
    m.box(-20, -40, 60, 90, 52, 12, "saffron")
    m.box(-20, -40, 68, 60, 56, 8, "madder")
    for x in (-60, 20):
        m.put(x, -40, 0, 10, 50, 30, "wood")
    m.jar(104, -44, 0, 20, 56, "clay")
    m.block(0, 30, 230, 70, 110)
    m.block(-10, -40, 200, 60, 70)
    return m


def prop5():
    """A pomegranate in a tiled planter with a bench round it."""
    m = Ur("Prop5", 260, 260)
    m.put(0, 0, 0, 250, 250, 36, "mudlight")
    m.put(0, 0, 36, 256, 256, 8, "white")
    m.put(0, 0, 44, 150, 150, 26, "tile")
    m.put(0, 0, 66, 134, 134, 6, "soil")
    for i in range(4):
        with m.face(i, 150, 150, 57):
            m.bitmap(0, -2, 0, ["#.#.#.#", ".#.#.#."], 11, {"#": "white"})
    m.tree(0, 0, 60, 300, 120, "wood", "leaf", 18, "madder")
    m.block(0, 0, 250, 250, 200)
    return m


def dock():
    m = Ur("Dock", 400, 800)
    m.boards(0, 0, 120, 400, 800, 14, "plank", 40, "x")
    for s in sides:
        m.box(s * 188, 0, 98, 24, 800, 30, "wood")
        for y in (-330, 0, 330):
            m.put(s * 170, y, -260, 54, 60, 350, "brick")
            m.put(s * 170, y, -30, 62, 68, 14, "muddark")
        for y in (-380, -130, 130, 380):
            m.put(s * 190, y, 90, 20, 20, 74, "wood")
            m.put(s * 190, y, 164, 24, 24, 8, "tile")
    # The clay pipe that fills the cisterns.
    m.pipe([(-120, -390, 140), (-120, 390, 140)], 17, "clay")
    for y in range(-320, 400, 160):
        m.box(-120, y, 134, 48, 20, 28, "brick")
    m.jar(120, 250, 120, 24, 70, "clay")
    m.jar(130, 180, 120, 18, 52, "teal")
    m.crate(110, -260, 120, 64, "plank", 10)
    m.lantern(190, -380, 196, 1, "brass", True)
    m.block(0, 0, 400, 800, 40, 80)
    m.block(-120, 0, 50, 780, 40, 120)
    m.block(125, 215, 60, 130, 70, 120)
    m.block(110, -260, 70, 70, 60, 120)
    return m


def bridge():
    m = Ur("Bridge", 1000, 500)
    m.tiles(0, 0, 0, 1000, 440, 26, "brick", 74, 2)
    m.put(0, 0, -70, 1000, 470, 46, "mud")
    for x in (-500, -250, 0, 250, 500):
        a = abs(x) == 500
        m.put(x * (0.95 if a else 1), 0, -420, 50 if a else 70, 470, 352, "mud")
        m.put(x * (0.95 if a else 1), 0, -420, 62 if a else 92, 520, 200, "muddark")
    for s in sides:
        for x in (-375, -125, 125, 375):
            with m.at(x, s * 235, 0, 0 if s < 0 else 180):
                for i, (a, z) in enumerate(((84, -150), (70, -124), (48, -100), (20, -78))):
                    for t in sides:
                        m.box(t * (90 + a) / 2, 20, z, 92 - a, 40, 27, "mudlight")
                m.box(0, -5, -46, 40, 8, 40, "tile", ry=pi / 4)
        m.put(0, s * 236, -20, 1000, 34, 78, "mud")
        m.put(0, s * 236, 58, 1000, 42, 10, "white")
        for x in (-480, -240, 0, 240, 480):
            m.put(x, s * 236, 0, 46, 48, 92, "mudlight")
            m.put(x, s * 236, 92, 30, 32, 14, "tile")
        m.block(0, s * 236, 1000, 40, 110)
        m.lantern(s * 480, -236, 126, 1, "brass", True)
    m.block(0, 0, 1000, 500, 80, -80)
    return m


# Rooms ------------------------------------------------------------------------------------------------


def room_house():
    m = UrRoom("RoomHouse")
    w, d = 640, 520
    m.shell(w, d, "tiles", 54)
    m.niches(w, d, (-230, -110, 10, 130))
    m.tileband(w, d)
    m.rug(-40, -10, 0, 250, 180, ["madder", "saffron", "indigo"])
    m.table(-40, -10, 130, 90, 36, "cushion", spot="table")
    m.bed(250, 140, 100, 200, spot=True)
    m.chest(-260, 195, 0)
    m.shelf(-296, -10, 140, ["jar", "bowl", "food", "bolt"], 90)
    m.put(265, -90, 0, 90, 130, 80, "mudlight")
    m.box(224, -90, 34, 8, 60, 44, "fire")
    m.drum(265, -90, 80, 32, 5, "brass", 10)
    m.jar(265, -90, 85, 17, 36, "copper")
    m.block(265, -90, 90, 130, 90)
    m.light(200, -90, 60, "ff9a4a")
    m.jar(-275, -150, 0, 24, 70, "clay", "wood")
    m.jar(-275, -212, 0, 18, 50, "teal", "wood")
    m.block(-275, -178, 56, 110, 60)
    m.lantern(-40, -10, 195, 1.1, "brass", True)
    m.seat(80, 236, 0, "bench", 150)
    m.spot("guest", 60, -140, -60)
    return m


def room_shop():
    m = UrRoom("RoomShop")
    w, d = 760, 560
    m.shell(w, d, "tiles", 58)
    m.tileband(w, d)
    m.counter(0, 60, 420, 64)
    for i in range(5):
        u = -160 + i * 66
        m.drum(u, 60, 96, 24, 6, "brass", 8)
        m.heap(u, 60, 102, 20, 30, ["saffron", "madder", "7d8f35", "c96a2a", "6b3a22"][i])
    m.box(185, 60, 116, 5, 5, 40, "brass")
    m.box(185, 60, 136, 60, 5, 4, "brass")
    for s in sides:
        m.box(185 + s * 28, 60, 118, 2, 2, 34, "brass")
        m.drum(185 + s * 28, 60, 100, 13, 3, "brass", 8)
    m.shelf(-200, 258, 240, ["jar", "bolt", "metal", "glass"])
    m.shelf(80, 258, 240, ["bolt", "bolt", "jar", "bowl"])
    m.spot("keeper", 0, 145, 180)
    m.spot("guest", 0, -50, 0)
    for i in range(3):
        with m.at(-w / 2, -150 + i * 130, 0, 90):
            m.cloth(0, -4, 190, 104, 160, [["madder", "saffron", "indigo", "white"], ["teal", "white", "saffron", "madder"],
                                            ["indigo", "white", "madder", "saffron"]][i])
    for i in range(4):
        m.box(300, -60 - i * 0.1, 8 + i * 15, 110, 150, 14, ["madder", "indigo", "saffron", "teal"][i])
    m.block(300, -60, 112, 152, 66)
    m.chest(300, 200, 0)
    m.sack(-300, -210, 0, 1.2, "linen", 0, "madder")
    m.sack(-235, -222, 0, 1.0, "linen", 20, "teal")
    m.block(-270, -214, 140, 56, 50)
    m.lantern(-110, 60, 200, 1.1, "brass", True)
    m.lantern(230, -120, 200, 1, "brass", True)
    return m


def room_inn():
    m = UrRoom("RoomInn")
    w, d = 1080, 760
    m.shell(w, d, "tiles", 62)
    m.niches(w, d, (-460, -340, -220), "teal")
    m.tileband(w, d)
    m.counter(-375, 210, 280, 64)
    m.jar(-450, 210, 96, 18, 46, "copper")
    m.jar(-290, 210, 96, 15, 36, "brass")
    m.spot("keeper", -375, 300, 180)
    m.spot("guest", -375, 105, 0)
    for x, y in ((-300, -90), (60, -110)):
        m.rug(x, y, 0, 290, 220, ["madder", "saffron", "indigo"])
        m.table(x, y, 160, 90, 36, "cushion")
    # A hookah platform under a canopy.
    m.put(60, 250, 0, 340, 200, 26, "door")
    m.rug(60, 250, 26, 330, 190, ["indigo", "saffron", "madder"])
    for s in sides:
        m.box(60 + s * 140, 250, 42, 40, 150, 24, "saffron")
        m.box(60 + s * 90, 330, 42, 90, 26, 26, "madder")
    m.jar(60, 240, 30, 16, 50, "tile")
    m.box(60, 240, 88, 5, 5, 30, "brass")
    m.block(60, 250, 340, 200, 60)
    for i, y in enumerate((230, -20, -270)):
        m.bed(420, y, 100, 200, 90, ["teal", "madder", "indigo"][i], spot=False)
        m.spot("bed", 290, y, 90)
    m.chest(-480, -250, 90)
    m.drum(-190, -310, 0, 44, 24, "brick", 10)
    m.drum(-190, -310, 24, 34, 12, "ember", 8)
    m.jar(-190, -310, 34, 20, 40, "copper")
    m.round_block(-190, -310, 46, 60)
    m.lantern(-300, -90, 200, 1.3, "brass", True)
    m.lantern(60, -110, 200, 1.3, "brass", True)
    m.light(-190, -310, 60, "ff8a3a")
    return m


def room_hall():
    m = UrRoom("RoomHall")
    w, d = 1400, 980
    m.shell(w, d, "tiles", 70)
    m.tileband(w, d)
    m.niches(w, d, (-560, -440, 440, 560), "teal")
    with m.at(0, d / 2):
        m.arch(0, 0, 300, 214, "tileblue", "white", 14, thick=18)
        m.bitmap(0, -8, 122, LANCE, 13, {"#": "gold", "o": "white"}, 6)
        for s in sides:
            m.banner(s * 230, -10, 212, 84, 150, "teal", "saffron", LANCE, 7, {"#": "gold", "o": "white"})
    # The lodge meets round its own well.
    m.drum(0, -40, 0, 150, 12, "white", 16)
    m.ring(0, -40, 12, 92, 24, 56, "tile", 14)
    m.drum(0, -40, 12, 72, 28, "water", 12)
    m.ring(0, -40, 68, 97, 32, 9, "white", 14)
    m.round_block(0, -40, 100, 80)
    m.rug(0, 270, 0, 380, 200, ["teal", "saffron", "indigo"])
    m.put(0, 330, 0, 220, 80, 74, "door")
    m.box(0, 330, 78, 234, 92, 9, "plank")
    for i in range(4):
        m.box(-70 + i * 45, 325, 84, 34, 46, 3, "paper", rz=i * 0.3)
    m.block(0, 330, 226, 86, 86)
    m.spot("master", 0, 415, 180)
    m.spot("envoy", 0, 215, 0)
    m.board(-430, 458, 0, 220)
    m.spot("keeper", -300, 380, 180)
    for s in sides:
        m.rack(s * 650, 60, 260, -s * 90, 8)
        m.rack(s * 650, -260, 260, -s * 90, 8)
        m.table(s * 400, -230, 260, 90)
        m.lantern(s * 400, -230, 206, 1.4, "brass", True)
        m.lantern(s * 330, 180, 206, 1.4, "brass", True)
    m.table(400, 130, 220, 90)
    m.table(-400, 130, 220, 90)
    m.chest(470, 440, 0)
    m.seat(620, 340, -90, "bench", 170)
    m.spot("guest", 160, -180, -45)
    m.light(0, -40, 100, "7fdcf0")
    return m


def room_court():
    m = UrRoom("RoomCourt")
    w, d = 1600, 1160
    m.shell(w, d, "tiles", 80, 200)
    m.tileband(w, d)
    m.niches(w, d, (-660, -520, 520, 660), "tileblue")
    with m.at(0, d / 2):
        m.arch(0, 40, 420, 176, "tile", "white", 14, thick=18)
        for s in sides:
            m.banner(s * 330, -10, 212, 110, 160, "tileblue", "saffron", STAR, 14, {"#": "gold", "o": "white"})
    m.put(0, 440, 0, 640, 270, 20, "white")
    m.put(0, 440, 20, 560, 220, 18, "tileblue")
    m.rug(0, 430, 38, 420, 180, ["madder", "saffron", "indigo"])
    with m.at(0, 470, 38):
        m.throne(0, 0, 150, "madder")
    m.bitmap(0, 484, 182, STAR, 9, {"#": "gold", "o": "saffron"})
    m.block(0, 440, 640, 270, 38)
    m.spot("master", 0, 270, 180)
    m.spot("envoy", 0, 130, 0)
    # Water runs down the middle of the chamber in a tiled channel.
    m.put(0, -90, 0, 110, 330, 8, "white")
    m.put(0, -90, 4, 76, 300, 6, "water")
    m.drum(0, -90, 6, 48, 26, "white", 12)
    m.drum(0, -90, 30, 38, 5, "well", 12)
    m.block(0, -90, 110, 330, 40)
    for s in sides:
        for y in (-330, -20, 290):
            m.put(s * 430, y, 0, 62, 62, 20, "white")
            m.drum(s * 430, y, 20, 23, 176, "mudlight", 8)
            m.drum(s * 430, y, 80, 25, 30, "tile", 8)
            m.put(s * 430, y, 196, 60, 60, 24, "white")
            m.block(s * 430, y, 62, 62, 220)
            m.lantern(s * 330, y, 200, 1.5, "brass", y != -20)
        m.rug(s * 230, -90, 0, 150, 420, ["indigo", "saffron", "madder"])
        for y in (-240, -90, 60):
            m.drum(s * 230, y, 5, 30, 18, "madder" if y == -90 else "saffron", 8)
        m.seat(s * 760, -240, -s * 90, "bench", 240, "teal")
        m.seat(s * 760, 80, -s * 90, "bench", 240, "teal")
        m.palm(s * 700, -480, 20, 130, 66, fronds=7)
        m.put(s * 700, -480, 0, 60, 60, 34, "tile")
        m.block(s * 700, -480, 64, 64, 60)
    m.shelf(-600, 545, 200, ["scroll", "scroll", "book"])
    m.table(590, 330, 200, 100, seats=None)
    m.box(590, 330, 78, 90, 70, 3, "paper")
    m.jar(530, 330, 74, 14, 40, "brass")
    m.chest(-600, 360, 90)
    m.spot("guest", -230, -330, 0)
    m.spot("guest", 230, -330, 0)
    m.spot("keeper", 590, 430, 180)
    return m


pieces = [house0(), house1(), house2(), house3(), house4(), shop0(), shop1(), shop2(), inn(), hall(), court(), landmark(), tower(),
          wall(), wall_tower(), gate(), well(), stall0(), stall1(), lamp(), fence(), prop0(), prop1(), prop2(), prop3(), prop4(),
          prop5(), dock(), bridge(), room_house(), room_shop(), room_inn(), room_hall(), room_court()]

if __name__ == "__main__":
    run("Ur", pieces, "a5875f")
