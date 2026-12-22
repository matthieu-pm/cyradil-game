"""Amat Houses: painted earth, thatched granaries and pinnacled courts, after Tiebele, the Dogon villages and Djenne.

blender -b --factory-startup --python-exit-code 1 -P Art/World/amat.py -- --sheet
"""

import sys
from math import cos, pi, sin, tan
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit_east import Asset, Room, run, sides

HAND = [".#.#.#...", ".#.#.#.#.", ".#.#.#.#.", ".#.#.#.#.", ".#######.", "#.######.", "########.", ".#######.", "..#####..", "..#####.."]
LIZARD = ["...#...", "..###..", "#..#..#", ".#####.", "...#...", "...#...", ".#####.", "#..#..#", "...#...", "...##..", "....##."]
SUN = ["..#..", ".###.", "#####", ".###.", "..#.."]

# Wall patterns, one repeat each: # is black, o red, . is left in the ground colour.
PATTERNS = {
    "teeth": ["...#...", "..###..", ".#####.", "#######"],
    "fangs": ["#######", ".#####.", "..###..", "...#..."],
    "gems": ["...#...", "..#o#..", ".#ooo#.", "..#o#..", "...#..."],
    "check": ["##..", "##..", "..##", "..##"],
    "wave": ["##...", ".##..", "..##.", ".##.."],
    "net": ["#...#.", ".#.#..", "..#...", ".#.#.."],
    "bars": ["#.o.", "#.o.", "#.o.", "#.o."],
    "arrow": ["#...#", ".#.#.", "..#..", "o.#.o", ".o.o.", "..o.."],
}
INKS = {"#": "ink", "o": "rust"}


class Amat(Asset):
    paint = {
        "earth": "b06f42 aa683c b7774a a5633a",
        "earthlight": "c98d58 c28550",
        "earthdark": "8a4f30 834a2c",
        "chalk": "eee0c8 e6d6ba",
        "ink": "2e2523 352a27",
        "rust": "a03a24 aa4229",
        "thatch": "c79f55 bd944a d1ab62 b48a42",
        "thatchdark": "9c7738 a5803e",
        "toron": "5c3c28 68452e 513423",
        "log": "7c573a 6d4b31",
        "ochre": "d99a34 e0a63e",
        "saffron": "f0b63a e9a92e",
        "mat": "cdab68 c29d58",
        "egg": "f8f0e0",
        "gourd": "d9a24e c88d3c",
        "roof": "c99a68 c2925f",
        "millet": "a5522e b9663a",
        "fibre": "e4d2a8",
    }

    # Paint ----------------------------------------------------------------------------------------

    def stripe(self, w, z, kind, unit=9, ground="chalk", ink=INKS, edge="rust"):
        """A painted band across the wall at y 0. The wall must be about w wide."""
        rows = PATTERNS[kind]
        n = max(1, round(w / unit / 1.35 / len(rows[0])))
        h = len(rows) * unit
        self.box(0, 0, z + h / 2, w, 3, h + 6, ground)
        for t in (z - 6, z + h + 6):
            self.box(0, -0.5, t, w, 4, 6, edge)
        self.bitmap(0, -1.5, z + h / 2, [r * n for r in rows], w / n / len(rows[0]) * 0.999, ink, 3)
        return h + 18

    def round_stripe(self, r, z, kind, unit=9, n=16, ground="chalk", ink=INKS, edge="rust", bare=None, hollow=False):
        """The same band round a many-sided wall. The facets in bare, by default the back, get no pattern."""
        rows = PATTERNS[kind]
        h = len(rows) * unit
        w = 2 * r * tan(pi / n)
        bare = range(n // 2 - n // 5, n // 2 + n // 5 + 1) if bare is None else bare
        for low, out, tall, color in ((z - 9, 2, h + 18, edge), (z - 3, 3, h + 6, ground)):
            if hollow:
                self.ring(0, 0, low, r + out, 6, tall, color, n)
            else:
                self.drum(0, 0, low, r + out, tall, color, n)
        for i in self.around(r + 2.5, n):
            if i not in bare:
                k = max(1, round(w / unit / 1.2 / len(rows[0])))
                self.bitmap(0, -1.5, z + h / 2, [q * k for q in rows], w / k / len(rows[0]) * 0.99, ink, 3)

    # Parts ----------------------------------------------------------------------------------------

    def low_door(self, x=0, z=0, w=88, h=165, frame="chalk", leaf=False):
        """A low doorway with a thick moulded rim and a sill to step over."""
        self.box(x, 0, z + h / 2, w, 6, h, "ink")
        self.box(x, 0, z + h + 4, w * 0.6, 6, 16, "ink")
        for s in sides:
            self.box(x + s * (w / 2 + 9), -5, z + h / 2, 18, 18, h, frame)
            self.box(x + s * (w / 2 - 2), -5, z + h + 6, 24, 18, 20, frame)
        self.box(x, -5, z + h + 19, w * 0.72, 18, 14, frame)
        self.box(x, -10, z + 9, w + 40, 28, 18, "earthdark")
        if leaf:
            for i in range(5):
                self.box(x + (i - 2) * w / 5, -3, z + h * 0.42, w / 5 - 2, 5, h * 0.84, "log")
            self.box(x + w * 0.28, -7, z + h * 0.45, 10, 8, 34, "toron")
            self.box(x + w * 0.28, -9, z + h * 0.45, 34, 6, 8, "toron")

    def slit(self, x, z, w=26, h=40):
        self.box(x, 0, z, w, 5, h, "ink")
        for s in sides:
            self.box(x + s * (w / 2 + 4), -3, z, 8, 10, h + 14, "earthlight")
        self.box(x, -3, z + h / 2 + 5, w + 14, 10, 9, "earthlight")

    def mass(self, w, d, z, h, color="earth", patches=10):
        self.put(0, 0, z, w, d, h, color)
        if z == 0:
            self.put(0, 0, 0, w + 14, d + 14, 26, "earthdark")
        self.patches(w, d, z + 30, h - 40, "earthlight", patches, (40, 110), 1.2)

    def parapet(self, w, d, z, rim=30, horns=True, color="earth"):
        """A trodden roof inside a rounded rim with raised corners."""
        self.put(0, 0, z, w - 30, d - 30, 5, "roof")
        for s in sides:
            self.put(0, s * (d / 2 - 13), z - 4, w + 4, 28, rim + 4, color)
            self.put(s * (w / 2 - 13), 0, z - 4, 28, d + 4, rim + 4, color)
            self.put(0, s * (d / 2 - 13), z + rim, w - 6, 18, 8, "earthlight")
            self.put(s * (w / 2 - 13), 0, z + rim, 18, d - 6, 8, "earthlight")
            if horns:
                for t in sides:
                    self.put(s * (w / 2 - 14), t * (d / 2 - 14), z + rim, 34, 34, 20, color)
                    self.put(s * (w / 2 - 14), t * (d / 2 - 14), z + rim + 20, 20, 20, 16, "chalk")

    def round_wall(self, r, z, h, n=16, color="earth"):
        """A solid round block with a slightly wider foot."""
        self.drum(0, 0, z, r, h, color, n)
        if z == 0:
            self.drum(0, 0, 0, r + 9, 24, "earthdark", n)

    def round_roof(self, r, z, rim=28, n=16, color="earth"):
        self.drum(0, 0, z, r - 14, 5, "roof", n)
        self.ring(0, 0, z - 3, r + 2, 26, rim, color, n)
        self.ring(0, 0, z + rim - 3, r - 3, 16, 8, "earthlight", n)

    def thatch(self, x, y, z, r, h, n=12, steps=9, knot=True, ribs=16, bend=0.92):
        """A straw cone: an underlayer, shaggy courses, binding ribs and a tied top."""
        self.drum(x, y, z - 10, r * 0.97, 14, "thatchdark", n)
        self.cone(x, y, z, r, h, "thatch", n, steps, bend=bend)
        for i in range(ribs):
            a = 2 * pi * (i + 0.5) / ribs
            mid = ((1 - 0.5) ** bend * r * 1.04, z + h * 0.5)
            for p, q in (((r * 1.05, z + 6), mid), (mid, (r * 0.1, z + h))):
                self.beam((x + p[0] * cos(a), y + p[0] * sin(a), p[1] + 4), (x + q[0] * cos(a), y + q[0] * sin(a), q[1] + 6), 6,
                          "thatchdark")
        if knot:
            self.drum(x, y, z + h - 2, r * 0.12 + 5, 20, "thatchdark", 8)
            self.drum(x, y, z + h + 16, r * 0.07 + 4, 22, "thatch", 8)
            self.jar(x, y, z + h + 34, 11, 26, "clay")

    def granary(self, x, y, r=85, h=220, roof=120, kind="teeth", square=False):
        """A grain store on stones under a pointed straw hat, with a carved hatch."""
        with self.at(x, y):
            for a in range(6):
                self.put(r * 0.72 * cos(a * pi / 3), r * 0.72 * sin(a * pi / 3), 0, 34, 34, 34, "stone")
            self.boards(0, 0, 44, r * 1.9, r * 1.9, 12, "log", 26)
            if square:
                self.put(0, 0, 44, r * 1.75, r * 1.75, h, "earth")
                with self.face(0, r * 1.75, r * 1.75, 44):
                    self.stripe(r * 1.7, h * 0.66, kind, 8)
            else:
                self.drum(0, 0, 44, r, h * 0.5, "earth", 12)
                self.drum(0, 0, 44 + h * 0.5, r * 1.03, h * 0.5, "earth", 12)
                self.round_stripe(r * 1.03, 44 + h * 0.66, kind, 6, 12)
            with self.at(0, -r * (0.88 if square else 1.0), 44):
                self.box(0, -2, h * 0.36, 48, 8, 58, "toron")
                self.box(0, -6, h * 0.36, 36, 6, 46, "log")
                self.box(0, -9, h * 0.36, 8, 6, 40, "chalk")
                self.box(13, -9, h * 0.36, 10, 8, 10, "toron")
            self.thatch(0, 0, 44 + h, r * 1.38, roof, 12, 7, True, 12)
            self.round_block(0, 0, r * 1.05, h + 60)

    def ladder(self, x, y, z, lean=70, turn=0):
        """A notched log ladder climbing north."""
        with self.at(x, y, 0, turn):
            self.beam((0, 0, 0), (0, lean, z + 30), 24, "log")
            n = round(z / 34)
            for i in range(n):
                t = (i + 0.6) / n
                self.box(0, lean * t - 10, z * t + 4, 32, 18, 9, "toron")

    def torons(self, w, z, n, out=46, y=0):
        for i in range(n):
            x = ((i + 0.5) / n - 0.5) * w
            self.box(x, y - out / 2 + 6, z, 10, out + 12, 10, "toron")

    def spike(self, x, y, z, r, h, egg=False, color="earth"):
        """A Sahelian pinnacle."""
        for i in range(3):
            self.drum(x, y, z + i * h * 0.27, r * (1 - i * 0.24), h * 0.27 + 1, color, 6, 30 * (i % 2))
        self.put(x, y, z + h * 0.8, r * 0.5, r * 0.5, h * 0.2, "earthlight")
        if egg:
            self.put(x, y, z + h, r * 0.4, r * 0.4, r * 0.55, "egg")
            self.put(x, y, z + h, r * 0.4, r * 0.4, r * 0.55, "egg", rz=pi / 4)

    def buttress(self, x, h, w=64, out=44, spike=80, egg=False):
        """A rib up the wall at y 0 that ends in a pinnacle."""
        self.put(x, -out / 2 + 6, 0, w + 12, out + 18, h * 0.3, "earthdark")
        self.put(x, -out / 2 + 8, 0, w, out + 10, h, "earth")
        self.put(x, -out / 2 + 10, h * 0.55, w - 14, out + 16, h * 0.38, "earthlight")
        self.spike(x, -out / 2 + 10, h, w * 0.6, spike, egg)

    def shade(self, x, y, w, d, h, layers=3, posts=3, carved=True, thick=20):
        """A flat roof of stacked millet stalks on forked posts."""
        with self.at(x, y):
            for s in sides:
                for i in range(posts):
                    u = ((i / (posts - 1)) - 0.5) * (w - 50)
                    self.put(u, s * (d / 2 - 26), 0, 20, 20, h, "toron")
                    if carved:
                        self.put(u, s * (d / 2 - 26), h * 0.3, 27, 27, 12, "chalk")
                        self.put(u, s * (d / 2 - 26), h * 0.55, 30, 25, 26, "log")
                    self.put(u, s * (d / 2 - 26), h - 12, 34, 28, 12, "toron")
                self.box(0, s * (d / 2 - 26), h + 6, w - 10, 16, 14, "log")
            n = round(w / 55)
            for i in range(n):
                self.box(((i + 0.5) / n - 0.5) * (w - 10), 0, h + 18, 12, d - 6, 12, "log")
            for k in range(layers):
                a, b = w - k * 34, d - k * 34
                m = round(a / 40)
                for i in range(m):
                    self.box(((i + 0.5) / m - 0.5) * a, self.rng.uniform(-5, 5), h + 24 + (k + 0.5) * thick, a / m - 1,
                             b + self.rng.uniform(-8, 12), thick + self.rng.uniform(-3, 4), "thatch")
            for t in (-0.3, 0, 0.3):
                self.box(0, t * d, h + 28 + layers * thick, w - layers * 34, 9, 7, "thatchdark")

    def calabash(self, x, y, z, r, color="gourd"):
        self.drum(x, y, z, r * 0.72, r * 0.4, color, 8)
        self.drum(x, y, z + r * 0.35, r, r * 0.55, color, 8)
        self.drum(x, y, z + r * 0.85, r * 0.66, r * 0.35, color, 8)
        self.put(x, y, z + r * 1.15, r * 0.3, r * 0.3, r * 0.5, "toron")

    def pots(self, x, y, z=0, big=26):
        """A tower of cooking pots, largest below, as every kitchen keeps."""
        for i in range(4):
            r = big * (1 - i * 0.17)
            self.jar(x, y, z, r, r * 1.35, ["clay", "ink", "clay", "rust"][i])
            z += r * 1.12

    def stool(self, x, y, h=32):
        self.drum(x, y, 0, 17, 6, "log", 8)
        self.put(x, y, 6, 14, 14, h - 14, "toron")
        self.drum(x, y, h - 8, 21, 8, "log", 8)

    def mortar(self, x, y):
        self.drum(x, y, 0, 26, 14, "log", 8)
        self.drum(x, y, 14, 17, 18, "toron", 8)
        self.drum(x, y, 32, 28, 34, "log", 8)
        self.drum(x, y, 66, 21, 3, "grain", 8)
        self.beam((x - 4, y, 60), (x + 34, y + 10, 190), 11, "toron")
        self.beam((x + 4, y + 6, 60), (x - 30, y + 20, 178), 11, "log")

    def yard_wall(self, x, y, length, turn=0, h=92, kind=None):
        with self.at(x, y, 0, turn):
            self.put(0, 0, 0, length, 34, h, "earth")
            self.put(0, 0, h, length + 4, 24, 12, "earthlight")
            with self.at(0, -17):
                if kind:
                    self.stripe(length - 8, h * 0.3, kind, 10)
                else:
                    self.box(0, 0, h * 0.5, length - 8, 4, h * 0.36, "chalk")
                    self.box(0, -1, h * 0.5, length - 8, 4, h * 0.12, "ink")
            self.block(0, 0, length, 36, h + 12)


class AmatRoom(Room, Amat):
    looks = {"floor": "roof", "wall": "earth", "trim": "chalk", "top": "log", "leg": "toron", "cloth": "rust", "accent": "ochre"}

    def murals(self, w, d, kinds=("gems", "teeth"), z=66, unit=10):
        """Painted bands on the north and side walls."""
        for f, span in ((2, w), (1, d), (3, d)):
            # Walls are seen from inside, so the frame faces inwards.
            with self.at(*((0, d / 2) if f == 2 else ((w / 2, 0) if f == 1 else (-w / 2, 0))), 0, {2: 0, 1: -90, 3: 90}[f]):
                top = self.stripe(span - 6, z, kinds[0], unit)
                self.stripe(span - 6, z + top, kinds[1], unit * 0.8)
                self.box(0, 0, 14, span, 5, 28, "ink")

    def mudbench(self, x, y, w, turn=0, kind="bench"):
        with self.at(x, y, 0, turn):
            self.put(0, 0, 0, w, 56, 38, "earthlight")
            self.box(0, -29, 19, w - 8, 3, 22, "chalk")
            n = max(1, round(w / 60))
            for i in range(n):
                self.box(((i + 0.5) / n - 0.5) * w, -31, 19, 22, 3, 22, "rust", ry=pi / 4)
                self.box(((i + 0.5) / n - 0.5) * w, 2, 41, w / n - 8, 46, 6, ["mat", "ochre", "mat", "rust"][i % 4])
            self.block(0, 0, w, 60, 48)
            if kind:
                u, v, _ = self.world(0, -72)
                self.spot(kind, u, v, round(180 - turn))

    def hearth(self, x, y):
        for i in range(3):
            a = i * 2.1 + 0.5
            self.put(x + 24 * cos(a), y + 24 * sin(a), 0, 22, 22, 22, "stone", rz=a)
        self.drum(x, y, 0, 40, 5, "ink", 8)
        self.drum(x, y, 5, 18, 12, "ember", 8)
        self.box(x - 6, y, 18, 16, 14, 14, "fire")
        self.jar(x, y, 22, 26, 42, "ink")
        self.round_block(x, y, 38, 60)
        self.light(x, y, 60, "ff8a3a")


# Houses -----------------------------------------------------------------------------------------------


def house0():
    """The round house of a young couple."""
    m = Amat("House0", 700, 660)
    m.round_wall(285, 0, 290)
    m.round_stripe(285, 40, "check", 13)
    m.round_stripe(285, 122, "gems", 11)
    m.round_stripe(285, 208, "teeth", 11)
    m.thatch(0, 0, 288, 345, 270, 16, 10, True, 24)
    with m.at(0, -290):
        m.low_door(0, 0, 92, 168)
    m.put(-215, -270, 0, 170, 60, 36, "earthlight", rz=-0.55)
    m.pots(222, -262, 0, 27)
    m.calabash(170, -305, 0, 19)
    m.calabash(-240, -262, 36, 15)
    m.block(222, -270, 60, 60, 110)
    m.block(-215, -270, 150, 90, 40)
    m.round_block(0, 0, 290, 420)
    m.door = (0, -300)
    m.lantern(86, -322, 180, 0.9, "toron", True)
    m.beam((86, -280, 206), (86, -330, 206), 7, "toron")
    return m


def house1():
    """The square house of a married son: a painted front and a roof to sleep and dry grain on."""
    m = Amat("House1", 840, 720)
    w, d, h = 840, 640, 290
    m.mass(w, d, 0, h)
    m.parapet(w, d, h, 34)
    for f in (0, 1, 3):
        with m.face(f, w, d):
            span = (w if f == 0 else d) - 10
            m.stripe(span, 36, "bars", 13, "earthlight")
            m.stripe(span, 112, "arrow", 12)
            m.stripe(span, 208, "fangs", 12)
    with m.face(0, w, d):
        with m.at(-90, -8):
            m.put(0, 6, 0, 210, 20, 268, "earth")
            m.low_door(0, 0, 98, 175)
            m.bitmap(0, -6, 236, ["#..#..#", ".##.##.", "#..#..#"], 16, {"#": "chalk"})
        m.slit(230, 170, 30, 44)
        m.bitmap(330, -5, 168, LIZARD, 9, {"#": "ink"}, 7)
        m.put(230, -32, 0, 260, 54, 36, "earthlight")
        m.block(230, -32, 260, 54, 40)
        m.stool(-330, -50)
        m.torons(w - 60, h - 8, 9, 34)
    # The upper room and the drying floor.
    with m.at(210, 120, h + 5):
        m.mass(330, 300, 0, 180, patches=3)
        m.parapet(330, 300, 180, 22)
        with m.face(0, 330, 300):
            m.stripe(320, 126, "teeth", 9)
            m.low_door(-60, 0, 70, 105)
    m.box(-190, 60, h + 9, 300, 330, 4, "mat")
    for i in range(6):
        for j in range(3):
            m.box(-300 + i * 44, -40 + j * 90, h + 17, 32, 72, 14, ["millet", "grain"][(i + j) % 2], rz=0.1)
    m.ladder(-355, -430, h + 30, 110)
    m.pots(330, -250, h + 5, 22)
    m.block(0, 0, w + 10, d + 10, 340)
    m.block(-355, -400, 40, 90, 200)
    m.door = (-90, -d / 2 - 14)
    m.lantern(10, -d / 2 - 44, 190, 0.9, "toron", True)
    m.beam((10, -d / 2, 216), (10, -d / 2 - 50, 216), 7, "toron")
    return m


def house2():
    """The figure of eight, home of the grandmother and the children."""
    m = Amat("House2", 1000, 640)
    for x, y, r, h, first in ((-215, 0, 265, 250, "net"), (235, 30, 225, 225, "check")):
        with m.at(x, y):
            m.round_wall(r, 0, h)
            m.round_stripe(r, 34, first, 13)
            m.round_stripe(r, 108, "gems" if x < 0 else "wave", 12)
            m.round_stripe(r, h - 62, "teeth" if x < 0 else "fangs", 9)
            m.round_roof(r, h, 32)
            for i in m.around(r - 10, 8, 22.5):
                m.put(0, 4, h + 34, 32, 26, 22, "earth")
                m.put(0, 4, h + 56, 18, 18, 12, "chalk")
            m.round_block(0, 0, r + 2, h + 40)
    m.put(20, -40, 0, 170, 370, 262, "earth")
    m.put(20, -40, 262, 150, 350, 12, "roof")
    m.block(20, -40, 170, 370, 280)
    with m.at(20, -225):
        m.stripe(164, 206, "gems", 9)
        m.low_door(0, 0, 80, 140, leaf=True)
    m.thatch(-215, 0, 262, 118, 110, 12, 6, False, 10)
    m.drum(-215, 0, 250, 88, 30, "earthlight", 12)
    m.box(250, 40, 232, 220, 190, 4, "mat")
    for i in range(7):
        m.calabash(180 + i % 4 * 46, -10 + i // 4 * 60 + i % 2 * 18, 234, 15, ["gourd", "rust", "chalk"][i % 3])
    m.ladder(420, -290, 236, 110, 28)
    m.put(-170, -300, 0, 220, 50, 34, "earthlight")
    m.pots(-260, -304, 0, 25)
    m.calabash(-110, -300, 34, 17)
    m.block(-190, -300, 260, 56, 60)
    m.mortar(180, -300)
    m.block(180, -300, 56, 50, 120)
    m.door = (20, -240)
    m.light(20, -280, 190)
    m.lantern(20, -262, 206, 0.9, "toron")
    return m


def house3():
    """A family compound: a painted yard wall round two houses, a granary and a hearth."""
    m = Amat("House3", 1200, 1000)
    for y, x, length, turn, k in ((-470, -365, 440, 0, "teeth"), (-470, 365, 440, 0, "teeth"), (490, 0, 1160, 180, None),
                                  (10, 575, 940, 90, None), (10, -575, 940, -90, None)):
        m.yard_wall(x, y, length, turn, 105, k)
    for s in sides:
        m.drum(s * 135, -470, 0, 38, 170, "earth", 10)
        with m.at(s * 135, -470):
            m.round_stripe(38, 100, "check", 7, 10)
        m.spike(s * 135, -470, 170, 34, 60, True)
        m.block(s * 135, -470, 70, 70, 200)
    m.box(0, -60, 1, 1080, 820, 3, "earthlight")
    with m.at(-300, 190):
        m.round_wall(215, 0, 220)
        m.round_stripe(215, 60, "gems", 13)
        m.thatch(0, 0, 220, 285, 220, 14, 9, True, 20)
        with m.at(0, -220):
            m.low_door(0, 0, 80, 150)
        m.round_block(0, 0, 220, 380)
    with m.at(270, 240):
        m.mass(480, 400, 0, 250, patches=6)
        m.parapet(480, 400, 250, 30)
        for f in (0, 1, 3):
            with m.face(f, 480, 400):
                m.stripe((480 if f == 0 else 400) - 8, 44, "arrow", 12)
                m.stripe((480 if f == 0 else 400) - 8, 150, "teeth", 14)
        with m.face(0, 480, 400):
            m.low_door(60, 0, 88, 160)
            m.torons(440, 240, 6, 30)
        m.box(-60, 20, 258, 240, 220, 4, "mat")
        for i in range(8):
            m.box(-150 + i % 4 * 58, -40 + i // 4 * 110, 266, 40, 84, 12, "millet" if i % 2 else "grain")
        m.pots(160, -110, 255, 22)
        m.block(0, 0, 490, 410, 300)
    m.granary(-440, -190, 74, 170, 110, "check")
    m.mortar(390, -200)
    m.block(390, -200, 56, 50, 120)
    m.drum(110, -210, 3, 44, 8, "ink", 10)
    m.drum(110, -210, 10, 20, 12, "ember", 8)
    m.jar(110, -210, 16, 26, 44, "ink")
    m.round_block(110, -210, 40, 60)
    for i in range(3):
        m.stool(200, -140 - i * 75, 30)
    m.tree(470, -360, 0, 320, 120, "log", "leaf", 15, "fruit")
    m.block(470, -360, 40, 40, 200)
    m.door = (-300, -50)
    m.light(110, -210, 70, "ff8a3a")
    m.light(-300, -90, 170)
    return m


def house4():
    """The house of an elder: a tall front of niches between two straw-hatted granaries."""
    m = Amat("House4", 1100, 720)
    w, d, h = 620, 560, 470
    m.mass(w, d, 0, h, patches=8)
    m.parapet(w, d, h, 28, False)
    with m.face(0, w, d):
        for i in range(6):
            x = (i - 2.5) * 116
            m.put(x, -8, 0, 34, 34, h + 20, "earthlight")
            m.spike(x, -8, h + 20, 24, 60)
        for j in range(4):
            for i in range(5):
                x = (i - 2) * 116
                if j == 0 and i == 2:
                    continue
                m.box(x, -2, 100 + j * 96, 68, 6, 58, "ink")
                m.box(x, -8, 66 + j * 96, 80, 22, 9, "chalk")
                if (i + j) % 3 == 0:
                    m.jar(x, -12, 71 + j * 96, 13, 34, "clay")
                elif (i + j) % 3 == 1:
                    m.bitmap(x, -5, 100 + j * 96, SUN, 9, {"#": "ochre"})
                else:
                    m.box(x, -5, 100 + j * 96, 30, 5, 30, "chalk", ry=pi / 4)
            m.box(0, -3, 148 + j * 96, w - 6, 6, 14, "rust" if j % 2 else "chalk")
        with m.at(0, -18):
            m.low_door(0, 0, 76, 128, leaf=True)
        m.put(0, -44, 0, 200, 60, 16, "stone")
    for f in (1, 3):
        with m.face(f, w, d):
            m.stripe(d - 10, 60, "bars", 20)
            m.stripe(d - 10, 300, "fangs", 18)
    m.granary(-440, -40, 90, 230, 150, "gems", True)
    m.granary(440, -70, 82, 200, 140, "teeth", True)
    m.granary(425, 190, 70, 170, 120, "check")
    m.block(0, 0, w + 8, d + 20, 520)
    m.box(-60, 40, h + 9, 360, 300, 4, "mat")
    for i in range(9):
        m.box(-180 + i % 5 * 62, -20 + i // 5 * 120, h + 18, 44, 90, 14, "millet" if i % 2 else "grain")
    m.pots(220, 170, h + 5, 24)
    m.door = (0, -d / 2 - 30)
    m.lantern(-58, -d / 2 - 46, 176, 0.9, "toron", True)
    return m


# Shops ------------------------------------------------------------------------------------------------


def bay(m, w, d, h, kind="teeth"):
    """An open-fronted room with painted cheeks and a millet-stalk shade."""
    m.put(0, d / 2 - 22, 0, w, 44, h, "earth")
    for s in sides:
        m.put(s * (w / 2 - 45), 0, 0, 90, d, h, "earth")
        m.block(s * (w / 2 - 45), 0, 90, d, h)
        with m.at(s * (w / 2 - 45), -d / 2):
            m.stripe(86, 30, "check", 11)
            m.stripe(86, 104, "gems", 12)
            m.stripe(86, 190, "teeth", 12)
        with m.at(s * w / 2, 0, 0, s * 90):
            m.stripe(d - 8, 40, "arrow", 13)
            m.stripe(d - 8, 160, kind, 14)
    m.put(0, -d / 2 + 26, h - 54, w, 52, 54, "earth")
    m.put(0, 0, 0, w - 60, d - 40, 10, "roof")
    m.box(0, d / 2 - 46, h / 2, w - 180, 4, h - 20, "earthdark")
    m.put(0, 0, h - 8, w, d, 10, "roof")
    m.parapet(w, d, h, 32)
    with m.at(0, -d / 2):
        m.torons(w - 60, h - 20, 9, 40)
    m.block(0, d / 2 - 22, w, 44, h)


def reed_shade(m, x, y, z, w, out, drop):
    """A short lean-to of stalks over a shop front."""
    n = round(w / 26)
    for i in range(n):
        u = x + ((i + 0.5) / n - 0.5) * w
        k = m.rng.uniform(-8, 10)
        m.beam((u, y, z), (u, y - out - k, z - drop), 10, "thatch", w / n - 1)
    for t in (0.3, 0.8):
        m.box(x, y - out * t, z - drop * t + 8, w + 8, 8, 6, "thatchdark")
    for s in sides:
        m.put(x + s * (w / 2 - 12), y - out + 12, 0, 13, 13, z - drop, "toron")


def shop0():
    """The potter and calabash carver."""
    m = Amat("Shop0", 860, 600)
    w, d, h = 860, 600, 280
    bay(m, w, d, h)
    with m.at(0, -d / 2):
        reed_shade(m, 0, 0, 262, 640, 110, 44)
    for j in range(3):
        m.box(0, d / 2 - 70, 60 + j * 66, 560, 40, 8, "log")
        for i in range(8):
            m.jar(-240 + i * 68, d / 2 - 72, 64 + j * 66, 18, 40, ["clay", "rust", "ink", "gourd"][(i + j) % 4])
    m.block(0, d / 2 - 66, 580, 50, 240)
    for s in sides:
        with m.at(s * 190, -d / 2 - 62):
            m.put(0, 0, 0, 210, 100, 40, "earthlight")
            m.box(0, -52, 20, 200, 4, 26, "chalk")
            for i in range(5):
                m.box(-80 + i * 40, -54, 20, 16, 4, 16, "rust", ry=pi / 4)
            for i in range(4):
                if s < 0:
                    m.jar(-76 + i * 50, 8, 40, 24, 52 + i % 2 * 14, ["clay", "ink", "rust", "clay"][i], "chalk" if i % 2 else None)
                else:
                    m.calabash(-76 + i * 50, 8, 40, 21, ["gourd", "chalk", "rust", "ochre"][i])
            m.block(0, 0, 216, 106, 90)
    m.pots(-400, -d / 2 - 60, 0, 34)
    m.jar(388, -d / 2 - 60, 0, 40, 96, "clay", "log")
    m.block(-400, -d / 2 - 60, 70, 70, 130)
    m.block(388, -d / 2 - 60, 80, 80, 100)
    # The sign is a giant pot on the roof.
    m.jar(0, -d / 2 + 60, h + 30, 70, 150, "clay")
    for a in range(8):
        with m.at(0, -d / 2 + 60, 0, a * 45):
            m.box(0, -62, h + 96, 26, 6, 26, "chalk", ry=pi / 4)
    m.lantern(0, -d / 2 - 60, 200, 1, "toron", True)
    m.door = (0, -d / 2 + 30)
    return m


def shop1():
    """The pigment and saffron house, round under a painted rim."""
    m = Amat("Shop1", 840, 720)
    r, h = 330, 270
    # A round wall left open to the south.
    m.ring(0, 40, 0, r, 44, h, "earth", 16, skip=(0, 1, 15))
    m.ring(0, 40, h - 50, r, 44, 50, "earth", 16)
    m.drum(0, 40, 0, r - 30, 10, "roof", 16)
    with m.at(0, 40):
        for i in m.around(r, 16):
            w = 2 * r * tan(pi / 16)
            if 1 < i < 15:
                m.box(0, 0, 110, w, 3, 120, "ochre" if i % 2 else "chalk")
                if i < 6 or i > 10:
                    m.bitmap(0, -2, 110, SUN if i % 2 else PATTERNS["gems"], 17, {"#": "ink" if i % 2 else "rust", "o": "ink"}, 3)
            m.box(0, 0, h - 18, w, 4, 44, "chalk")
            if i < 6 or i > 10:
                m.bitmap(0, -2, h - 18, [q * 2 for q in PATTERNS["teeth"]], 9, INKS, 3)
        m.thatch(0, 0, h, r + 70, 290, 16, 11, True, 24)
        for i in range(3, 14):
            a = -pi / 2 + i * pi / 8
            m.block(r * 0.93 * cos(a), r * 0.93 * sin(a), 120, 120, h)
    with m.at(0, -300):
        for i, c in enumerate(("saffron", "rust", "ochre", "ink", "chalk", "millet")):
            x = -290 + i * 92 if i < 3 else -170 + i * 92
            m.drum(x, 0, 0, 40, 12, "log", 8)
            m.basket(x, 0, 12, 38, 24, None)
            m.heap(x, 0, 36, 33, 46, c)
        m.block(-198, 0, 266, 84, 70)
        m.block(198, 0, 266, 84, 70)
    m.put(0, 230, 10, 340, 60, 80, "earthlight")
    for i in range(6):
        m.calabash(-140 + i * 56, 230, 90, 18, ["gourd", "saffron", "rust"][i % 3])
    m.block(0, 230, 340, 70, 100)
    for s in sides:
        m.put(s * 360, -330, 0, 16, 16, 230, "toron")
        m.banner(s * 360, -342, 226, 66, 140, "chalk", "rust", HAND, 5, {"#": "ochre"})
    m.lantern(0, -170, 214, 1.1, "toron", True)
    m.door = (0, -230)
    return m


def shop2():
    """The grain bank: scales, sacks and three family granaries."""
    m = Amat("Shop2", 1000, 640)
    w, d, h = 640, 560, 280
    with m.at(-150, 20):
        bay(m, w, d, h, "gems")
        with m.at(0, -d / 2):
            reed_shade(m, 0, 0, 262, 430, 104, 40)
        for i in range(4):
            m.sack(-160 + i * 104, d / 2 - 90, 10, 1.5, "fibre", i * 9, ["rust", "ochre"][i % 2])
            m.sack(-110 + i * 90, d / 2 - 84, 80, 1.3, "fibre", -i * 9, "rust")
        m.block(0, d / 2 - 80, 440, 90, 130)
        for i, c in enumerate(("grain", "millet", "saffron")):
            x = -160 + i * 90
            m.basket(x, -d / 2 - 66, 0, 40, 36, c, n=5)
            m.heap(x, -d / 2 - 66, 36, 34, 30, c)
        m.block(-70, -d / 2 - 66, 266, 84, 60)
        # The balance on the roof is the shop's sign.
        m.put(0, -d / 2 + 40, h, 16, 16, 170, "toron")
        m.box(0, -d / 2 + 40, h + 160, 250, 12, 14, "log")
        for s in sides:
            for t in sides:
                m.beam((s * 116, -d / 2 + 40, h + 156), (s * 116 + t * 30, -d / 2 + 40, h + 92), 4, "rope")
            m.drum(s * 116, -d / 2 + 40, h + 82, 40, 10, "brass", 8)
            m.heap(s * 116, -d / 2 + 40, h + 92, 30, 24, "grain" if s < 0 else "millet")
    m.granary(330, 170, 92, 230, 150, "gems")
    m.granary(375, -90, 78, 190, 120, "check")
    m.lantern(-150, -d / 2 - 36, 200, 1, "toron", True)
    m.sack(250, -260, 0, 1.4, "fibre", 20, "rust")
    m.sack(320, -290, 0, 1.2, "fibre", -10, "ochre")
    m.block(285, -275, 150, 90, 60)
    m.door = (-10, -d / 2 + 60)
    return m


# Great buildings --------------------------------------------------------------------------------------


def inn():
    """The strangers' house: two great thatched rounds joined by a painted room and a deep veranda."""
    m = Amat("Inn", 1700, 1100)
    for s in sides:
        with m.at(s * 560, 90):
            m.round_wall(275, 0, 310)
            m.round_stripe(275, 44, "check" if s < 0 else "net", 14)
            m.round_stripe(275, 122, "gems", 13)
            m.round_stripe(275, 220, "teeth", 12)
            m.thatch(0, 0, 308, 338, 290, 16, 10, True, 24)
            with m.at(0, -279):
                m.slit(0, 160, 40, 60)
            m.round_block(0, 0, 280, 480)
    with m.at(0, 170):
        m.mass(760, 560, 0, 330)
        m.parapet(760, 560, 330, 36)
        with m.face(0, 760, 560):
            m.stripe(740, 36, "bars", 14, "earthlight")
            m.stripe(740, 116, "arrow", 13)
            m.stripe(740, 216, "gems", 14)
            with m.at(0, -8):
                m.put(0, 6, 0, 240, 20, 300, "earth")
                m.low_door(0, 0, 118, 196)
                m.bitmap(0, -6, 262, SUN, 15, {"#": "ochre"})
            m.torons(720, 318, 10, 40)
        m.block(0, 0, 770, 570, 380)
        # Beds for hot nights.
        for i in range(4):
            x = -270 + i * 180
            m.put(x, 90, 335, 110, 210, 20, "log")
            m.put(x, 90, 355, 100, 200, 8, ["rust", "ochre", "chalk", "millet"][i])
            m.put(x, 170, 363, 70, 30, 12, "fibre")
        m.shade(0, 90, 740, 280, 540, 2, 3, False)
        m.pots(320, -190, 335, 26)
    m.shade(0, -290, 900, 330, 235, 2, 5)
    drop_posts(m, 0, -290, 234)
    for u in (-425, -212, 0, 212, 425):
        for t in sides:
            if u:
                m.block(u, -290 + t * 139, 26, 26, 235)
    for x in (-290, 290):
        m.put(x, -240, 0, 200, 90, 36, "log")
        m.box(x, -240, 38, 190, 80, 6, "mat")
        m.block(x, -240, 200, 90, 44)
    m.drum(0, -640, 0, 74, 8, "stone", 10)
    m.drum(0, -640, 8, 30, 14, "ember", 8)
    m.jar(0, -640, 20, 40, 70, "ink")
    m.round_block(0, -640, 60, 90)
    for i in range(5):
        a = pi * (0.1 + i * 0.2)
        m.stool(130 * cos(a), -630 + 130 * sin(a) * 0.9, 30) if i != 2 else None
    m.light(0, -640, 90, "ff8a3a")
    # The sign: a red calabash ladle on a tall pole.
    m.put(-520, -330, 0, 18, 18, 380, "toron")
    m.calabash(-520, -330, 370, 46, "rust")
    m.block(-520, -330, 24, 24, 300)
    for x in (-90, 90):
        m.lantern(x, -430, 196, 1.1, "toron", True)
    m.door = (0, -140)
    return m


def drop_posts(m, x, y, h):
    """Remove the shade's posts nearest a point so that a doorway stays open."""
    m.parts = [p for p in m.parts if not (abs(p[0][0] - x) < 30 and abs(p[0][1] - y) < 170 and p[0][2] < h and p[1][0] < 40)]


def hall():
    """The Ochre Hands' lodge: a pinnacled earth hall whose forecourt is printed with the hands of every member."""
    m = Amat("Hall", 2200, 1600)
    w, d, h = 1500, 900, 460
    with m.at(0, 260):
        m.mass(w, d, 0, h, patches=26)
        m.parapet(w, d, h, 44, False)
        with m.face(0, w, d):
            m.put(0, -20, 0, 560, 70, 610, "earth")
            m.put(0, -24, 610, 580, 78, 16, "chalk")
            for s in sides:
                for x in (290, 470, 640):
                    m.buttress(s * x, h + (150 if x == 290 else 30), 74, 60, 110, True)
                with m.at(s * 380, -2):
                    m.stripe(100, 60, "check", 13)
                    m.bitmap(0, -6, 230, HAND, 11, {"#": "ochre"}, 8)
                    m.stripe(100, 330, "teeth", 12)
                with m.at(s * 555, -2):
                    m.stripe(96, 60, "check", 13)
                    m.bitmap(0, -6, 230, HAND, 11, {"#": "chalk"}, 8)
                    m.stripe(96, 330, "teeth", 12)
            with m.at(0, -56):
                m.box(0, 0, 440, 500, 6, 300, "chalk")
                m.bitmap(0, -5, 456, HAND, 25, {"#": "ochre"}, 12)
                for s in sides:
                    m.bitmap(s * 180, -4, 450, LIZARD, 20, {"#": "ink"}, 8)
                m.stripe(500, 246, "gems", 11)
                m.low_door(0, 0, 160, 210, leaf=True)
                for s in sides:
                    m.box(s * 190, -3, 120, 130, 6, 200, "rust")
                    m.bitmap(s * 190, -8, 120, HAND, 13, {"#": "ochre"}, 6)
            for z in (380, 520):
                m.torons(520, z + 60, 8, 60, -56)
            for s in sides:
                with m.at(s * 520):
                    m.torons(400, h - 40, 5, 50)
        for f in (1, 3):
            with m.face(f, w, d):
                m.stripe(d - 20, 90, "teeth", 26)
                m.torons(d - 60, h - 40, 9, 46)
        for i in range(5):
            m.spike((i - 2) * 330, d / 2 - 20, h + 40, 38, 100, True)
        # A thatched council loft rises through the roof.
        with m.at(0, 90, h):
            m.drum(0, 0, 0, 230, 150, "earth", 16)
            m.round_stripe(230, 40, "gems", 13)
            m.thatch(0, 0, 150, 310, 270, 16, 11, True, 24)
        for s in sides:
            m.box(s * 480, 60, h + 10, 330, 420, 5, "mat")
            for i in range(10):
                m.box(s * 480 - 130 + i % 5 * 64, -40 + i // 5 * 170, h + 18, 46, 120, 14, ["millet", "grain", "saffron"][(i + i // 5) % 3])
        m.block(0, 0, w + 10, d + 10, 560)
        m.block(0, -d / 2 - 20, 600, 90, 600)
    for s in sides:
        with m.at(s * 900, 140):
            m.round_wall(190, 0, 330)
            m.round_stripe(190, 60, "check", 13)
            m.round_stripe(190, 150, "teeth", 15)
            m.round_stripe(190, 250, "gems", 11)
            m.thatch(0, 0, 330, 255, 230, 14, 9, True, 18)
            m.round_block(0, 0, 195, 480)
        # Low walls printed with hands close the forecourt.
        with m.at(s * 640, -740):
            m.put(0, 0, 0, 800, 44, 120, "chalk")
            m.put(0, 0, 120, 810, 52, 14, "rust")
            for i in range(7):
                m.bitmap(-342 + i * 114, -24, 62, HAND, 8.8, {"#": ["ochre", "rust", "ink"][i % 3]}, 5)
            m.block(0, 0, 800, 50, 134)
        with m.at(s * 1040, -400, 0, s * 90):
            m.put(0, 0, 0, 680, 44, 120, "earth")
            m.put(0, 0, 120, 690, 52, 14, "rust")
            with m.at(0, -22):
                m.stripe(670, 34, "teeth", 15)
            m.block(0, 0, 680, 50, 134)
        m.drum(s * 236, -740, 0, 44, 230, "earth", 12)
        with m.at(s * 236, -740):
            m.round_stripe(44, 130, "check", 9, 12)
        m.spike(s * 236, -740, 230, 42, 90, True)
        m.block(s * 236, -740, 80, 80, 300)
        m.granary(s * 820, -330, 74, 180, 120, "gems")
        # Grinding stones where the pigment is made.
        for i, c in enumerate(("ochre", "rust", "saffron")):
            x, y = s * (330 + i * 120), -420 + i % 2 * 70
            m.put(x, y, 0, 80, 58, 26, "stone")
            m.put(x, y, 26, 58, 38, 4, c)
            m.beam((x - 20, y, 36), (x + 20, y, 36), 12, "stone")
            m.heap(x + s * 20, y - 60, 0, 28, 24, c)
        m.block(s * 450, -410, 340, 150, 45)
        m.banner(s * 190, -330, 330, 80, 180, "rust", "ochre", HAND, 6.5, {"#": "saffron"})
        m.put(s * 190, -322, 0, 14, 14, 340, "toron")
        m.block(s * 190, -326, 24, 24, 300)
        m.lantern(s * 236, -800, 200, 1.4, "toron", True)
    m.box(0, -400, 1, 2020, 640, 3, "earthlight")
    m.door = (0, -270)
    m.light(0, -330, 220)
    return m


def court():
    """The House of Weights: a great earth court with three towers, set on a plinth above the market."""
    m = Amat("Court", 3600, 2600)
    base = 36
    m.put(0, 180, 0, 3500, 2000, base - 24, "earthdark")
    m.put(0, 180, base - 24, 3440, 1940, 24, "earthlight")
    m.block(0, 180, 3500, 2000, base)
    m.put(0, -840, 0, 900, 60, 18, "chalk")
    m.block(0, -840, 900, 60, 18)
    # A low painted wall edges the plinth either side of the way in.
    for s in sides:
        with m.at(s * 1100, -790, base):
            m.put(0, 0, 0, 1290, 50, 88, "earth")
            m.put(0, 0, 88, 1300, 58, 12, "chalk")
            with m.at(0, -25):
                m.stripe(1280, 20, "teeth", 13)
            m.block(0, 0, 1290, 54, 100)
        m.put(s * 420, -790, 0, 80, 80, 190, "earth")
        m.spike(s * 420, -790, 190, 44, 110, True)
        m.block(s * 420, -790, 80, 80, 260)
        for i in range(3):
            m.put(s * (620 + i * 330), -640, base, 200, 90, 34, "log")
            m.box(s * (620 + i * 330), -640, base + 37, 190, 80, 6, "mat")
            m.block(s * (620 + i * 330), -640, 200, 90, 40, base)
        m.tree(s * 1600, -560, base, 520, 200, "log", "leaf", 18)
        m.block(s * 1600, -560, 50, 50, 300)
    w, d, h = 2900, 1300, 560
    with m.at(0, 360, base):
        # A ring of roofed aisles round an open court.
        for x, y, a, b in ((0, -390, w, 520), (0, 520, w, 260), (-1280, 0, 340, d), (1280, 0, 340, d)):
            m.put(x, y, 0, a, b, h, "earth")
            m.put(x, y, h, a - 40, b - 40, 6, "roof")
        for s in sides:
            for y, k in ((-d / 2 + 14, w), (d / 2 - 14, w)):
                m.put(0, y, h, k, 28, 40, "earth")
            m.put(s * (w / 2 - 14), 0, h, 28, d, 40, "earth")
            m.put(s * 1112, 130, h, 22, 540, 30, "earth")
        m.put(0, -142, h, 2240, 22, 30, "earth")
        m.put(0, 402, h, 2240, 22, 30, "earth")
        m.box(0, 130, 6, 2230, 520, 6, "earthlight")
        for i in range(9):
            x = (i - 4) * 235
            with m.at(x, 392):
                m.box(0, 0, 150, 130, 8, 300, "ink")
                m.box(0, -4, 312, 90, 8, 30, "ink")
            m.put(x + 117, 386, 0, 46, 30, h, "earthlight")
        for x in (-700, 700):
            m.tree(x, 130, 0, 460, 190, "log", "leaf", 18)
        m.drum(0, 130, 6, 110, 40, "chalk", 14)
        m.drum(0, 130, 40, 92, 8, "water", 14)
        # Vent pots over the prayer aisles.
        for i in range(12):
            for y in (-490, -290):
                m.drum((i - 5.5) * 215, y, h + 6, 24, 16, "clay", 8)
        with m.face(0, w, d):
            # Three towers.
            for x, a, k, top in ((0, 420, 1130, 190), (-790, 340, 930, 160), (790, 340, 930, 160)):
                m.put(x, 0, 0, a, 300, k * 0.72, "earth")
                m.put(x, 0, k * 0.72, a - 50, 260, k * 0.28, "earth")
                m.put(x, 0, k, a - 30, 280, 26, "earthlight")
                for s in sides:
                    m.put(x + s * (a / 2 - 26), -150, 0, 58, 60, k * 0.72, "earthlight")
                    m.spike(x + s * (a / 2 - 26), -150, k * 0.72, 32, 90)
                    m.put(x + s * (a / 2 - 26) * 0.42, -146, 0, 40, 44, k * 0.8, "earthlight")
                    m.spike(x + s * (a / 2 - 26) * 0.42, -146, k * 0.8, 24, 70)
                    for t in sides:
                        m.spike(x + s * (a / 2 - 50), t * 100, k + 26, 34, 84)
                m.spike(x, 0, k + 26, a * 0.24, top, True)
                for z in range(200 if x else 440, round(k) - 40, 120):
                    with m.at(x, -148 if z < k * 0.7 else -130):
                        m.torons(a - 40, z, 5 if x else 6, 70)
                with m.at(x, -152):
                    for z in range(260, round(k * 0.68), 110):
                        for t in (-0.12, 0.12) if x else (-0.13, 0.13):
                            m.box(t * a, 0, z + 5, 34, 6, 56, "ink")
            # Ribs between the towers.
            for i in range(-13, 14):
                x = i * 108
                if abs(x) < 240 or 600 < abs(x) < 980:
                    continue
                m.buttress(x, h + 60, 52, 50, 100, i % 2 == 0)
            for z in (200, 330, 460):
                for x in (-1200, -440, 440, 1200):
                    with m.at(x):
                        m.torons(300, z, 3 if abs(x) < 500 else 4, 74)
            for x in (-1296, -1188, -1080, -540, -432, -324, 324, 432, 540, 1080, 1188, 1296):
                m.box(x + (54 if x < 0 else -54), 0, 250, 40, 8, 90, "ink")
            with m.at(0, -150):
                m.box(0, 0, 190, 210, 8, 380, "rust")
                m.stripe(200, 290, "gems", 13)
                m.low_door(0, 0, 150, 240, leaf=True)
            for s in sides:
                with m.at(s * 790, -150):
                    m.stripe(150, 60, "check", 13)
                    m.stripe(150, 140, "gems", 13)
        for f in (1, 3):
            with m.face(f, w, d):
                for i in range(-3, 4):
                    m.buttress(i * 190, h + 30, 60, 44, 80)
                m.torons(d - 60, 430, 10, 66)
        for i in range(-4, 5):
            m.spike(i * 330, d / 2 - 14, h + 40, 32, 80)
    # Painted forecourt with the low council shelter and the public balance.
    for s in sides:
        for i in range(3):
            m.granary(s * (1080 + i * 250), -1080 - i % 2 * 60, 82, 200, 130, ["gems", "teeth", "check"][i])
        m.put(s * 560, -1090, 0, 20, 20, 420, "toron")
        m.banner(s * 560, -1104, 410, 120, 260, "rust", "ochre", SUN, 16, {"#": "saffron"})
        m.block(s * 560, -1090, 30, 30, 300)
        m.lantern(s * 420, -850, 180, 1.7, "toron", True)
    m.put(-740, -1130, 0, 20, 20, 260, "log")
    m.box(-740, -1130, 262, 300, 14, 16, "toron")
    for s in sides:
        for t in sides:
            m.beam((-740 + s * 136, -1130, 256), (-740 + s * 136 + t * 34, -1130, 130), 4, "rope")
        m.drum(-740 + s * 136, -1130, 118, 46, 12, "brass", 10)
        m.heap(-740 + s * 136, -1130, 130, 34, 30, "grain" if s < 0 else "saffron")
    m.block(-740, -1130, 380, 90, 260)
    for i in range(6):
        m.sack(700 + i % 3 * 74, -1120 + i // 3 * 60, 0, 1.3, "fibre", i * 13, ["rust", "ochre"][i % 2])
    m.block(774, -1090, 240, 130, 60)
    m.block(0, 360, w + 40, d + 60, 800)
    m.block(0, -330, 440, 100, 1000)
    m.door = (0, -480)
    return m


def landmark():
    """The word shelter under the first baobab: a roof too low for anyone to stand up and shout."""
    m = Amat("Landmark", 1300, 1100)
    m.drum(0, 60, 0, 620, 10, "earthlight", 16)
    m.drum(0, 60, 0, 640, 6, "stone", 16)
    # The baobab
    with m.at(0, 270):
        for i, (r, h) in enumerate(((190, 60), (158, 90), (142, 120), (150, 130), (138, 80))):
            z = sum((60, 90, 120, 130, 80)[:i])
            m.drum(0, 0, z, r, h + 1, "log" if i % 2 else "bark", 14, 12 * i)
        for i in range(9):
            a = 2 * pi * i / 9 + 0.2
            m.beam((60 * cos(a), 60 * sin(a), 430), (260 * cos(a), 250 * sin(a), 640 + i % 3 * 40), 62, "bark", roll=pi / 4)
            m.beam((240 * cos(a), 230 * sin(a), 630 + i % 3 * 40), (430 * cos(a + 0.2), 400 * sin(a + 0.2), 740 + i % 3 * 50), 34, "bark")
            m.beam((240 * cos(a), 230 * sin(a), 630 + i % 3 * 40), (370 * cos(a - 0.35), 350 * sin(a - 0.35), 790), 28, "bark")
            for b, q, z in ((a + 0.2, 430, 760 + i % 3 * 50), (a - 0.35, 370, 810), (a, 210, 800)):
                m.plant(q * cos(b), q * 0.93 * sin(b), z, 135, 60, "leaf", 7)
            m.box(400 * cos(a + 0.2), 370 * sin(a + 0.2), 690 + i % 3 * 50, 18, 18, 40, "gourd")
        m.round_block(0, 0, 185, 480)
        for i in m.around(188, 14):
            if i < 4 or i > 10:
                m.box(0, 2, 118, 60, 8, 40, ["rust", "ochre", "chalk"][i % 3])
    m.shade(0, -250, 700, 380, 135, 5, 4, True, 24)
    for x in (-325, -108, 108, 325):
        for y in (-414, -86):
            m.block(x, y, 30, 30, 135)
    for x in (-210, 0, 210):
        m.put(x, -250, 10, 150, 60, 26, "log")
        m.block(x, -250, 150, 60, 50)
    for s in sides:
        m.put(s * 470, -330, 0, 46, 46, 160, "toron")
        m.put(s * 470, -330, 160, 34, 34, 44, "log")
        m.box(s * 470, -350, 184, 24, 10, 8, "ink")
        m.put(s * 470, -330, 40, 52, 52, 16, "chalk")
        m.put(s * 470, -330, 100, 52, 52, 16, "ochre")
        m.block(s * 470, -330, 50, 50, 200)
        m.drum(s * 540, -170, 10, 34, 70, "rust", 8)
        m.drum(s * 540, -170, 80, 38, 8, "fibre", 8)
        m.block(s * 540, -170, 70, 70, 90)
    m.light(0, -250, 100)
    m.lantern(0, -452, 120, 1, "toron")
    m.door = (0, -480)
    return m


Amat.paint["bark"] = "8d7059 96785f 84674f"


# Streets ----------------------------------------------------------------------------------------------


def tower():
    """The watch granary: grain below, a lookout under straw above."""
    m = Amat("Tower", 520, 520)
    for i in range(8):
        m.drum(0, 0, i * 90, 215 - i * 9, 91, "earth", 14)
    m.drum(0, 0, 0, 226, 34, "earthdark", 14)
    for z, r, k in ((70, 212, "check"), (300, 190, "gems"), (560, 164, "teeth")):
        m.round_stripe(r, z, k, 13, 14)
    for z in (230, 430, 660):
        for i in m.around(200 - z * 0.09, 7, 12):
            m.box(0, -10, z, 11, 60, 11, "toron")
    m.boards(0, 0, 734, 390, 390, 14, "log", 30)
    for s in sides:
        for t in sides:
            m.put(s * 160, t * 160, 734, 17, 17, 170, "toron")
        m.box(0, s * 176, 790, 370, 9, 9, "log")
        m.box(s * 176, 0, 790, 9, 370, 9, "log")
    m.drum(100, 60, 734, 34, 60, "rust", 8)
    m.drum(100, 60, 794, 38, 7, "fibre", 8)
    m.thatch(0, 0, 904, 285, 230, 14, 9, True, 18)
    with m.at(0, -215):
        m.low_door(0, 0, 84, 160, leaf=True)
    m.ladder(150, -300, 420, 110)
    m.block(150, -270, 40, 70, 160)
    m.round_block(0, 0, 215, 800)
    m.lantern(-80, -250, 180, 1, "toron", True)
    m.door = (0, -226)
    return m


def wall():
    m = Amat("Wall", 800, 170)
    m.put(0, 0, 0, 800, 170, 60, "earthdark")
    m.put(0, 0, 0, 800, 146, 330, "earth")
    m.put(0, 0, 330, 800, 120, 60, "earthlight")
    m.put(0, 0, 390, 800, 80, 10, "roof")
    for f in sides:
        with m.at(0, f * 73, 0, 0 if f < 0 else 180):
            m.stripe(798, 84, "teeth" if f < 0 else "wave", 17)
            if f < 0:
                m.stripe(798, 180, "gems", 14)
            m.torons(780, 300, 10, 50)
    for i in range(8):
        x = (i - 3.5) * 100
        m.put(x, 0, 390, 62, 110, 44, "earth")
        m.spike(x, 0, 434, 34, 56, i % 2 == 0)
    m.block(0, 0, 800, 172, 420)
    return m


def wall_tower():
    m = Amat("WallTower", 460, 460)
    for i in range(6):
        m.drum(0, 0, i * 92, 218 - i * 9, 93, "earth", 14)
    m.drum(0, 0, 0, 228, 40, "earthdark", 14)
    m.round_stripe(212, 84, "teeth", 16, 14)
    m.round_stripe(203, 180, "gems", 14, 14)
    m.round_stripe(182, 440, "check", 12, 14)
    for z in (300, 390):
        for i in m.around(196 - (z - 300) * 0.1, 10, 9):
            m.box(0, -10, z, 11, 64, 11, "toron")
    m.drum(0, 0, 552, 186, 16, "earthlight", 14)
    for i in m.around(150, 7):
        m.spike(0, 0, 566, 36, 80, i % 2 == 0)
    m.spike(0, 20, 566, 90, 210, True)
    m.round_block(0, 0, 215, 620)
    return m


def gate():
    m = Amat("Gate", 1360, 520)
    for s in sides:
        with m.at(s * 465, 0):
            m.put(0, 0, 0, 400, 440, 60, "earthdark")
            m.put(0, 0, 0, 380, 420, 420, "earth")
            m.put(0, 0, 420, 340, 370, 230, "earth")
            m.put(0, 0, 650, 350, 380, 16, "earthlight")
            for x in (-130, 0, 130):
                for y in (-140, 0, 140):
                    if x or y:
                        m.spike(x, y, 666, 36, 90, x == 0)
            m.spike(0, 0, 666, 84, 220, True)
            for f, y in ((0, -210), (180, 210)):
                with m.at(0, y, 0, f):
                    m.stripe(372, 80, "teeth", 17)
                    m.stripe(372, 180, "gems", 15)
                    m.torons(350, 300, 5, 60)
                    m.torons(330, 390, 5, 60)
                    with m.at(0, 22):
                        m.torons(320, 520, 5, 60)
                        m.stripe(330, 570, "check", 12)
                        m.torons(320, 460, 5, 60)
            m.block(0, 0, 390, 430, 700)
    m.put(0, 0, 480, 580, 330, 130, "earth")
    m.put(0, 0, 610, 600, 344, 14, "earthlight")
    for i in range(7):
        m.box(-240 + i * 80, 0, 470, 26, 380, 22, "toron")
    for y, f in ((-165, 0), (165, 180)):
        with m.at(0, y, 0, f):
            m.stripe(540, 510, "arrow", 12)
    for i in range(5):
        m.spike((i - 2) * 110, -110, 624, 32, 74, i % 2 == 0)
    for s in sides:
        for y in (-150, 150):
            m.put(s * 262, y, 0, 26, 40, 470, "toron")
            m.put(s * 262, y, 180, 32, 46, 20, "chalk")
            m.put(s * 262, y, 320, 32, 46, 20, "ochre")
    m.boards(0, 0, 4, 540, 420, 8, "earthlight", 70, "x")
    m.lantern(0, -190, 400, 1.8, "toron", True)
    m.box(0, -190, 450, 5, 5, 40, "rope")
    m.door = (0, 0)
    return m


def well():
    m = Amat("Well", 360, 330)
    m.drum(0, 0, 0, 142, 12, "stone", 12)
    m.ring(0, 0, 12, 96, 26, 66, "earth", 14)
    m.drum(0, 0, 12, 72, 26, "water", 12)
    m.ring(0, 0, 78, 102, 38, 12, "chalk", 14)
    m.round_stripe(96, 28, "teeth", 8, 14, hollow=True)
    # The sweep pole and its counterweight.
    m.put(140, 50, 0, 24, 24, 170, "toron")
    for s in sides:
        m.beam((140, 50 + s * 4, 160), (140, 50 + s * 26, 200), 13, "toron")
    m.beam((250, 100, 110), (-20, -20, 270), 15, "log")
    m.put(246, 98, 70, 44, 44, 40, "stone")
    m.box(-14, -16, 180, 3, 3, 170, "rope")
    m.calabash(-14, -16, 78, 17)
    m.jar(-140, -120, 0, 24, 62, "clay")
    m.jar(-86, -150, 0, 18, 46, "rust")
    m.round_block(0, 0, 100, 90)
    m.block(140, 50, 34, 60, 200)
    return m


def stall(name, front, goods):
    """A counter under a flat stalk roof on forked poles."""
    m = Amat(name, 300, 230)
    m.put(0, -10, 0, 250, 90, 62, "earthlight")
    with m.at(0, -55):
        m.stripe(246, 14, front, 8)
    m.block(0, -10, 250, 92, 76)
    for s in sides:
        m.put(s * 128, 80, 0, 13, 13, 236, "toron")
        m.put(s * 128, -66, 0, 13, 13, 208, "toron")
        m.beam((s * 128, 90, 236), (s * 128, -84, 206), 12, "log")
    for i in range(9):
        u = (i - 4) * 33
        k = m.rng.uniform(-10, 10)
        m.beam((u, 104 + k, 252), (u, -66 + k, 220), 12, "thatch", 32)
    m.box(0, 60, 254, 306, 7, 6, "thatchdark")
    m.box(0, -30, 238, 306, 7, 6, "thatchdark")
    goods(m)
    return m


def stall0():
    def goods(m):
        for i in range(4):
            m.basket(-90 + i * 60, -18, 62, 26, 15, ["fruit", "millet", "leaf", "ochre"][i])
        m.calabash(150, -40, 0, 28)
        m.calabash(165, 20, 0, 22, "rust")
        for i in range(5):
            m.box(-60 + i * 30, 70, 190, 9, 9, 40, "fruit")
        m.block(155, -10, 50, 100, 50)
    return stall("Stall0", "teeth", goods)


def stall1():
    def goods(m):
        for i in range(5):
            m.drum(-96 + i * 48, -22, 62, 20, 9, "log", 8)
            m.heap(-96 + i * 48, -22, 71, 16, 26, ["saffron", "rust", "ink", "ochre", "chalk"][i])
        for i, c in enumerate((["rust", "chalk", "ink", "ochre"], ["ink", "chalk", "rust", "ochre"])):
            m.cloth(-60 + i * 120, 66, 224, 100, 130, c, 5)
        m.pots(-168, -20, 0, 24)
        m.block(-168, -20, 50, 50, 90)
        m.lantern(100, -70, 186, 0.9, "toron", True)
    return stall("Stall1", "check", goods)


def lamp():
    m = Amat("Lamp", 60, 60)
    m.drum(0, 0, 0, 27, 34, "earth", 8)
    m.drum(0, 0, 34, 22, 8, "chalk", 8)
    m.put(0, 0, 30, 15, 15, 190, "toron")
    for z in (90, 130):
        m.put(0, 0, z, 21, 21, 12, ["ochre", "chalk"][z // 130])
    m.beam((0, 8, 214), (0, -50, 226), 11, "toron")
    m.box(0, -44, 206, 3, 3, 30, "rope")
    m.drum(0, -44, 152, 15, 10, "gourd", 8)
    m.drum(0, -44, 162, 19, 22, "lamp", 8)
    m.drum(0, -44, 184, 15, 10, "gourd", 8)
    m.light(0, -44, 172)
    m.block(0, 0, 44, 44, 220)
    return m


def fence():
    """Woven millet stalks between posts."""
    m = Amat("Fence", 400, 40)
    for i in range(20):
        m.put(-190 + i * 20, m.rng.uniform(-3, 3), 0, 18, 9, m.rng.uniform(88, 112), "thatch")
    for z in (30, 74):
        m.box(0, -7, z, 400, 7, 8, "thatchdark")
        m.box(0, 7, z, 400, 7, 8, "thatchdark")
    for x in (-190, -64, 64, 190):
        m.put(x, 0, 0, 16, 20, 124, "toron")
    m.block(0, 0, 400, 34, 110)
    return m


def prop0():
    m = Amat("Prop0", 260, 260)
    m.granary(0, 0, 88, 210, 140, "gems")
    m.ladder(70, -160, 130, 70)
    return m


def prop1():
    m = Amat("Prop1", 230, 150)
    m.mortar(-60, 10)
    m.basket(40, 20, 0, 34, 24, "millet")
    m.basket(88, -34, 0, 24, 18, "grain")
    m.calabash(20, -48, 0, 16)
    m.block(-60, 10, 60, 56, 120)
    m.block(56, 0, 110, 90, 45)
    return m


def prop2():
    m = Amat("Prop2", 240, 130)
    m.pots(-76, 10, 0, 32)
    m.pots(4, 24, 0, 28)
    m.jar(78, 14, 0, 36, 90, "clay", "log")
    m.jar(40, -40, 0, 20, 44, "rust")
    m.calabash(-20, -42, 0, 18)
    m.block(0, 14, 220, 76, 110)
    return m


def prop3():
    """Three grinding stones and their pigment."""
    m = Amat("Prop3", 300, 170)
    m.put(0, 20, 0, 290, 90, 40, "earthlight")
    with m.at(0, -25):
        m.stripe(286, 8, "check", 7)
    for i, c in enumerate(("ochre", "rust", "saffron")):
        x = -96 + i * 96
        m.box(x, 22, 46, 64, 60, 14, "stone", rx=0.12)
        m.box(x, 22, 54, 44, 46, 4, c, rx=0.12)
        m.beam((x - 20, 26, 62), (x + 20, 26, 62), 13, "stone")
        m.heap(x, -56, 0, 26, 28, c)
    m.block(0, 6, 294, 130, 60)
    return m


def prop4():
    """Drums and carved ancestors."""
    m = Amat("Prop4", 280, 130)
    for x, h, c in ((-104, 200, "ochre"), (104, 176, "rust")):
        m.put(x, 20, 0, 34, 34, h - 40, "toron")
        m.put(x, 20, h - 40, 26, 28, 36, "log")
        m.box(x, 4, h - 20, 18, 8, 6, "ink")
        m.box(x, 2, h - 28, 6, 10, 16, "log")
        for z in (30, 70, 110):
            m.put(x, 20, z, 40, 40, 10, ["chalk", c, "ink"][z // 40])
        for s in sides:
            m.beam((x + s * 14, 8, h - 60), (x + s * 20, -2, h - 110), 9, "log")
        m.block(x, 20, 40, 44, h)
    for x, r, h, c in ((-34, 30, 84, "rust"), (36, 26, 66, "ochre")):
        m.drum(x, 10, 0, r * 0.7, h * 0.5, "log", 8)
        m.drum(x, 10, h * 0.5, r, h * 0.5, c, 8)
        m.drum(x, 10, h, r * 1.08, 6, "fibre", 8)
        m.round_block(x, 10, r, h)
    return m


def prop5():
    """A rack of drying millet."""
    m = Amat("Prop5", 340, 130)
    for s in sides:
        m.put(s * 150, 0, 0, 15, 15, 210, "toron")
        m.beam((s * 150, -50, 0), (s * 150, 0, 150), 10, "toron")
    for z in (90, 150, 206):
        m.box(0, 0, z, 330, 11, 11, "log")
        for i in range(8):
            m.box(-128 + i * 36, -4, z - 26, 26, 18, 42, "millet" if (i + z // 60) % 2 else "grain", rx=0.1)
            m.box(-128 + i * 36, -4, z - 2, 9, 12, 10, "thatch")
    m.block(0, 0, 330, 60, 210)
    return m


def dock():
    m = Amat("Dock", 400, 800)
    m.boards(0, 0, 120, 400, 800, 16, "log", 27, "x")
    for s in sides:
        m.box(s * 150, 0, 94, 26, 790, 26, "toron")
        for y in (-360, -120, 120, 360):
            m.put(s * 188, y, -260, 28, 28, 460 if abs(y) > 200 else 420, "toron")
            m.put(s * 188, y, 172 if abs(y) > 200 else 140, 34, 34, 12, "chalk")
        for y in (-240, 0, 240):
            m.beam((s * 186, y - 110, -60), (s * 186, y + 110, 80), 14, "log")
    for i in range(5):
        m.sack(-120 + i % 3 * 70, 280 - i // 3 * 62, 120, 1.25, "fibre", i * 11, ["rust", "ochre"][i % 2])
    m.jar(120, 300, 120, 28, 72, "clay")
    m.basket(120, 220, 120, 30, 24, "fish")
    m.lantern(-188, -392, 176, 1, "toron", True)
    # A net dries on the east rail.
    for i in range(7):
        m.box(196, -290 + i * 24, 132, 5, 5, 90, "rope")
    for z in (100, 130, 160):
        m.box(196, -218, z, 5, 170, 5, "rope")
    m.block(0, 0, 400, 800, 40, 80)
    m.block(-50, 250, 220, 130, 70, 120)
    m.block(120, 260, 70, 140, 80, 120)
    return m


def bridge():
    m = Amat("Bridge", 1000, 500)
    m.boards(0, 0, 0, 1000, 460, 20, "log", 33)
    for y in (-190, 0, 190):
        m.box(0, y, -34, 1000, 30, 28, "toron")
    for x in (-420, 0, 420):
        m.put(x, 0, -400, 130, 470, 350, "earth")
        m.put(x, 0, -400, 160, 510, 190, "earthdark")
        for s in sides:
            with m.at(x, s * 235, 0, 0 if s < 0 else 180):
                m.torons(110, -120, 3, 60)
                m.stripe(126, -100, "gems", 9)
                m.spike(0, 4, 0, 44, 130, True)
                m.put(0, 4, -50, 96, 60, 60, "earth")
    for s in sides:
        for x in (-315, -210, -105, 105, 210, 315):
            m.put(x, s * 236, -40, 17, 17, 118, "toron")
        for z in (40, 72):
            m.box(0, s * 236, z, 1000, 11, 11, "rope" if z == 40 else "log")
        for x in (-490, 490):
            m.put(x, s * 236, -40, 19, 19, 130, "toron")
        m.block(0, s * 236, 1000, 40, 110)
    m.lantern(-490, -236, 108, 1, "toron", True)
    m.block(0, 0, 1000, 500, 80, -80)
    return m


# Rooms ------------------------------------------------------------------------------------------------


def room_house():
    m = AmatRoom("RoomHouse")
    w, d = 640, 540
    m.shell(w, d, "tiles", 90)
    m.murals(w, d)
    m.box(0, 20, 2, 250, 190, 4, "mat")
    m.box(0, 20, 4, 210, 150, 4, "rust")
    m.box(0, 20, 6, 180, 120, 4, "mat")
    m.hearth(180, -30)
    m.table(-10, 20, 110, 80, 32, None)
    for x, y, yaw in ((-105, 20, 90), (0, -75, 0)):
        m.spot("table", x, y, yaw)
    m.stool(-80, 78)
    m.stool(80, 90)
    m.bed(-262, 130, 100, 210, spot="right")
    m.chest(-110, 236, 0)
    for i, x in enumerate((30, 100, 170, 240)):
        m.pots(x, 236, 0, 30 - i * 2)
    m.block(135, 236, 270, 64, 130)
    m.mortar(270, -190)
    m.block(270, -190, 60, 60, 130)
    m.mudbench(290, 90, 200, -90)
    m.basket(-280, -110, 0, 32, 26, "millet")
    m.basket(-280, -190, 0, 28, 22, "grain")
    m.block(-280, -150, 66, 150, 44)
    m.spot("guest", 80, -170, -40)
    m.lantern(-10, 20, 190, 1.1, "toron", True)
    return m


def room_shop():
    m = AmatRoom("RoomShop")
    w, d = 760, 560
    m.shell(w, d, "tiles", 95)
    m.murals(w, d, ("teeth", "check"))
    m.counter(-20, 50, 420, 64, color="earthlight")
    for i, c in enumerate(("saffron", "rust", "ochre", "millet", "grain")):
        m.drum(-180 + i * 66, 50, 96, 25, 6, "log", 8)
        m.heap(-180 + i * 66, 50, 102, 20, 28, c)
    m.put(165, 50, 96, 7, 7, 60, "toron")
    m.box(165, 50, 152, 76, 6, 6, "log")
    for s in sides:
        m.box(165 + s * 34, 50, 134, 2, 2, 34, "rope")
        m.drum(165 + s * 34, 50, 112, 15, 5, "brass", 8)
    m.shelf(-210, 258, 240, ["jar", "bowl", "food", "bolt"])
    m.shelf(60, 258, 240, ["bolt", "jar", "sack", "bowl"])
    m.spot("keeper", -20, 140, 180)
    m.spot("guest", -20, -60, 0)
    for i in range(3):
        m.pots(330, 200 - i * 74, 0, 30)
    m.block(330, 126, 66, 220, 130)
    for i in range(3):
        m.sack(-320 + i * 76, -215, 0, 1.4, "fibre", i * 8, ["rust", "ochre"][i % 2])
    m.block(-244, -215, 230, 66, 70)
    m.basket(320, -180, 0, 34, 28, "fruit")
    m.basket(250, -210, 0, 30, 24, "gourd")
    m.block(290, -194, 130, 90, 45)
    with m.at(-w / 2, 60, 0, 90):
        m.cloth(-60, -6, 200, 96, 150, ["rust", "chalk", "ink", "ochre"])
        m.cloth(60, -6, 200, 96, 150, ["ink", "chalk", "ochre", "rust"])
    m.lantern(-120, -40, 200, 1.1, "toron", True)
    m.lantern(210, -60, 200, 1.1, "toron", True)
    return m


def room_inn():
    m = AmatRoom("RoomInn")
    w, d = 1080, 780
    m.shell(w, d, "tiles", 100)
    m.murals(w, d, ("arrow", "teeth"))
    m.counter(-360, 200, 280, 64, color="earthlight")
    for i in range(3):
        m.calabash(-450 + i * 80, 200, 96, 18, ["gourd", "rust", "ochre"][i])
    m.shelf(-360, 368, 280, ["jar", "bowl", "food", "bowl"])
    m.spot("keeper", -360, 285, 180)
    m.spot("guest", -360, 100, 0)
    m.box(-60, -60, 2, 420, 380, 4, "mat")
    m.drum(-60, -60, 4, 62, 10, "stone", 10)
    m.hearth(-60, -60)
    for a in range(6):
        x, y = -60 + 140 * cos(a * pi / 3 + 0.5), -60 + 130 * sin(a * pi / 3 + 0.5)
        m.stool(x, y)
    m.spot("table", -205, -60, 90)
    m.spot("table", 85, -60, -90)
    m.spot("guest", -60, -215, 0)
    m.table(-350, -210, 200, 90, 70)
    for i, y in enumerate((250, 20, -210)):
        m.bed(440, y, 100, 205, 90, ["rust", "ochre", "millet"][i], spot=False)
        m.spot("bed", 305, y, 90)
    m.mudbench(40, 355, 260, 0)
    m.pots(215, 352, 0, 34)
    m.block(215, 352, 60, 60, 130)
    m.chest(255, -330, 180, spot=False)
    for x, y in ((-300, -60), (180, 160)):
        m.lantern(x, y, 200, 1.2, "toron", True)
    return m


def room_hall():
    m = AmatRoom("RoomHall")
    w, d = 1400, 980
    m.shell(w, d, "tiles", 110)
    m.murals(w, d, ("gems", "teeth"), 60, 11)
    with m.at(0, d / 2 - 4):
        m.box(0, 0, 110, 320, 8, 216, "chalk")
        m.bitmap(0, -6, 112, HAND, 19, {"#": "ochre"}, 8)
        for s in sides:
            m.banner(s * 230, -8, 214, 90, 160, "rust", "ochre", HAND, 7, {"#": "saffron"})
    m.box(0, 40, 2, 440, 560, 4, "mat")
    m.box(0, 40, 4, 380, 500, 4, "rust")
    m.box(0, 40, 6, 340, 460, 4, "mat")
    m.put(0, 330, 0, 240, 84, 70, "earthlight")
    m.box(0, 330, 74, 256, 100, 10, "log")
    m.box(-60, 326, 80, 50, 50, 4, "paper", rz=0.2)
    m.heap(60, 330, 79, 20, 18, "ochre")
    m.block(0, 330, 256, 100, 90)
    m.spot("master", 0, 420, 180)
    m.spot("envoy", 0, 215, 0)
    m.board(-430, 456, 0, 220)
    m.spot("keeper", -290, 385, 180)
    # The hand stone: every member dips a palm here on joining.
    m.drum(0, -20, 6, 66, 40, "stone", 12)
    m.drum(0, -20, 46, 54, 5, "ochre", 12)
    m.round_block(0, -20, 68, 60)
    for s in sides:
        for y in (-300, 0, 300):
            m.put(s * 480, y, 0, 40, 40, 206, "toron")
            m.put(s * 480, y, 60, 48, 48, 18, "chalk")
            m.put(s * 480, y, 120, 48, 48, 18, "ochre")
            m.put(s * 480, y, 190, 70, 56, 18, "log")
            m.block(s * 480, y, 48, 48, 220)
        m.table(s * 330, -190, 220, 90, 66)
        m.mudbench(s * 664, -140, 420, -s * 90)
        m.lantern(s * 330, -190, 206, 1.4, "toron", True)
        m.lantern(s * 330, 150, 206, 1.4, "toron", True)
    m.mudbench(-664, 260, 260, 90, None)
    m.rack(400, 462, 200, 0, 7, "ochre")
    m.chest(560, 450, 0)
    for i, c in enumerate(("ochre", "rust", "saffron")):
        m.jar(655, 180 + i * 70, 0, 30, 66, "clay")
        m.heap(655, 180 + i * 70, 60, 18, 14, c)
    m.block(655, 250, 70, 210, 80)
    m.spot("guest", 190, -330, -30)
    return m


def room_court():
    m = AmatRoom("RoomCourt")
    w, d = 1600, 1160
    m.shell(w, d, "tiles", 115, 200)
    m.murals(w, d, ("gems", "fangs"), 56, 13)
    m.put(0, 440, 0, 720, 270, 18, "earthlight")
    m.put(0, 450, 18, 620, 240, 16, "chalk")
    m.box(0, 440, 36, 460, 190, 4, "rust")
    m.box(0, 440, 38, 420, 150, 4, "mat")
    m.block(0, 440, 720, 270, 34)
    # The senior aunts sit on carved stools under the seed sign.
    with m.at(0, 480, 34):
        m.throne(0, 0, 140, "ochre")
        for s in sides:
            m.stool(s * 170, -10, 44)
            m.stool(s * 260, -20, 40)
    with m.at(0, d / 2 - 4):
        m.box(0, 0, 150, 260, 8, 130, "chalk")
        m.bitmap(0, -6, 150, SUN, 22, {"#": "ochre"}, 8)
        for s in sides:
            m.banner(s * 430, -8, 214, 120, 170, "rust", "ochre", SUN, 15, {"#": "saffron"})
    m.spot("master", 0, 265, 180)
    m.spot("envoy", 0, 130, 0)
    # The public balance.
    m.drum(0, -110, 0, 90, 14, "stone", 12)
    m.put(0, -110, 14, 20, 20, 170, "toron")
    m.box(0, -110, 184, 260, 14, 14, "log")
    for s in sides:
        for t in sides:
            m.beam((s * 118, -110, 180), (s * 118 + t * 28, -110, 96), 3, "rope")
        m.drum(s * 118, -110, 86, 38, 9, "brass", 10)
        m.heap(s * 118, -110, 95, 28, 24, "grain" if s < 0 else "saffron")
    m.block(0, -110, 320, 90, 190)
    for s in sides:
        for y in (-330, -20, 290):
            m.drum(s * 440, y, 0, 40, 22, "earthdark", 10)
            m.drum(s * 440, y, 22, 30, 180, "earth", 10)
            with m.at(s * 440, y):
                m.round_stripe(30, 70, "check", 9, 10)
                m.round_stripe(30, 130, "teeth", 7, 10)
            m.put(s * 440, y, 196, 76, 76, 18, "chalk")
            m.block(s * 440, y, 66, 66, 220)
            if y != -20:
                m.lantern(s * 330, y, 204, 1.5, "toron", True)
        m.mudbench(s * 762, -230, 460, -s * 90)
        m.mudbench(s * 762, 270, 360, -s * 90)
        m.box(s * 260, -330, 2, 220, 160, 4, "mat")
        m.stool(s * 260, -330)
        m.spot("guest", s * 260, -250, 180)
    m.shelf(-620, 545, 220, ["jar", "sack", "bowl", "scroll"])
    for i in range(6):
        m.sack(560 + i % 3 * 76, 530 - i // 3 * 64, 0, 1.4, "fibre", i * 9, ["rust", "ochre"][i % 2])
    m.block(636, 500, 240, 130, 70)
    m.jar(-520, -480, 0, 40, 100, "clay")
    m.jar(520, -480, 0, 40, 100, "clay")
    m.block(-520, -480, 80, 80, 100)
    m.block(520, -480, 80, 80, 100)
    m.spot("keeper", -620, 440, 180)
    return m


pieces = [house0(), house1(), house2(), house3(), house4(), shop0(), shop1(), shop2(), inn(), hall(), court(), landmark(), tower(),
          wall(), wall_tower(), gate(), well(), stall0(), stall1(), lamp(), fence(), prop0(), prop1(), prop2(), prop3(), prop4(),
          prop5(), dock(), bridge(), room_house(), room_shop(), room_inn(), room_hall(), room_court()]

if __name__ == "__main__":
    run("Amat", pieces, "a08a56")
