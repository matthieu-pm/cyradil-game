"""Keld Cantons: low slate rings under turf, warmed by one long bronze main, after Skara Brae and the Faroes.

blender -b --factory-startup --python-exit-code 1 -P Art/World/keld.py -- --sheet
"""

import sys
from math import atan, cos, hypot, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit_east import Asset, Room, run, sides

# A flame with a wing: the runners carry heat and letters.
FLAME = ["......#....", ".....##....", "....###..#.", "...####.##.", "..##o#####.", ".###oo####.", ".##oooo###.", ".##ooooo##.", "..##ooo##..",
         "...#####...", "#.........#", "###.....###", ".####.####.", "...##.##..."]
# Seven houses on one ring of pipe.
CANTON = ["....##....", ".##....##.", ".#..oo..#.", "#..oooo..#", "#..oooo..#", ".#..oo..#.", ".##....##.", "....##...."]


class Keld(Asset):
    paint = {
        "slate": "626d78 6e7a85 56616c 78838d 666f74",
        "deep": "39424c 424c56 333b45",
        "flag": "76828a 828e94 6b777f",
        "lichen": "a9a45c c08a3e 8f9a5e",
        "turf": "587634 66853c 4d6a2f 728f48 5d7a37",
        "moss": "8aa552 97b05c",
        "tar": "2f2b30 383338 29262b",
        "chalk": "ece7da e2dccd",
        "drift": "8d7a68 9b8876 7f6d5c",
        "pipe": "b57a38 c68a44 a56c30",
        "joint": "8a5a28 7a4e22",
        "verd": "5f9c8a 6dab97",
        "silk": "dd6a2a e67c36",
        "char": "33303a 3c3843",
        "peat": "4a352a 553d30 3f2d25",
        "steam": "f4f1ea fbf8f2",
        "hot": "f0b64a",
        "wool": "d9cfbb e6ddca",
        "sea": "5b8fa0 6b9fae",
    }

    # Stone ----------------------------------------------------------------------------------------

    def drystone(self, x, y, r, h, n=16, course=38, z=0, batter=0.05, skip=()):
        """A round slate wall in broken courses over a solid core."""
        rows = max(2, round(h / course))
        for k in range(rows):
            f = 1 - batter * k / rows
            self.ring(x, y, z + k * h / rows, r * f, 26, h / rows - 2, "slate" if self.rng.random() > 0.2 else "deep", n, (k % 2) * pi / n, skip)

    def turf_dome(self, x, y, z, r, rise, n=16, layers=8, tufts=1.0, hole=True, glow=True):
        """A grown roof: turf laid in rings, tufts and flowers, a bronze smoke hole with the fire under it."""
        self.drum(x, y, z, r + 20, 11, "flag", n)
        top = 0.17 if hole else 0.0
        for i in range(layers):
            t = i / layers
            self.drum(x, y, z + 9 + t * rise, (r + 8) * max(top, (1 - t ** 1.7) ** 0.62), rise / layers + 3, "turf", n, (i % 2) * 180 / n)
        for i in range(round(r / 6 * tufts)):
            a, u = self.rng.uniform(-pi, 0.3), self.rng.uniform(0.3, 0.98)
            zz = z + 9 + rise * (1 - u ** (1 / 0.62)) ** (1 / 1.7)
            s = self.rng.uniform(14, 34)
            c = ("moss", "turf", "moss", "flower", "moss", "chalk")[i % 6]
            if i % 6 in (3, 5):
                s = 9
            self.box(x + r * u * cos(a), y + r * u * sin(a), zz + 4, s, s, 14 if s < 10 else 10, c, rz=a)
        if hole:
            q = max(20, r * 0.13)
            self.drum(x, y, z + rise + 4, q + 12, 16, "joint", 10)
            self.drum(x, y, z + rise + 18, q + 5, 16, "pipe", 10)
            self.drum(x, y, z + rise + 30, q - 5, 5, "ember" if glow else "deep", 10)

    def ringhouse(self, r, h=150, rise=130, n=16, tufts=1.0, hole=True, main=True, glow=True):
        """One low slate ring with its turf roof and a hoop of heating pipe."""
        self.drum(0, 0, 0, r - 12, h, "deep", n)
        self.drystone(0, 0, r, h, n)
        self.turf_dome(0, 0, h, r, rise, n, max(6, round(rise / 17)), tufts, hole, glow)
        if main:
            self.ring(0, 0, h * 0.52, r + 17, 17, 17, "pipe", n, 0, (0, 1, n - 1))
            for i in self.around(r + 8, n // 2, 180 / n * 3, 360):
                if 1 <= i < n // 2 - 1 or i == 0:
                    self.box(0, 0, h * 0.52 + 8, 12, 30, 26, "joint")
        self.round_block(0, 0, r, h + rise * 0.7)

    def porch(self, y, w=108, h=196, run=3, lit=True):
        """A dressed door with its lintel, and the sunken passage that keeps the wind off it."""
        with self.at(0, y):
            for s in sides:
                for k in range(4):
                    self.put(s * (w / 2 + 25), 6, k * h / 4, 50, 96 - k % 2 * 8, h / 4 - 1.5, "slate" if k % 2 else "deep")
                self.block(s * (w / 2 + 25), 6, 50, 96, h)
            self.put(0, 10, 0, w, 50, h, "tar")
            self.box(0, -8, h + 8, w + 130, 112, 18, "flag")
            self.box(0, 2, h + 24, w + 96, 92, 18, "turf")
            self.box(-20, -8, h + 36, w * 0.7, 60, 10, "moss")
            self.leaf(0, -20, w, h, lit)
            self.block(0, 16, w, 60, h)
            for i in range(run):
                yy, k = -76 - i * 62, 118 - i * 34
                self.put(0, yy + 6, 0, w + 4, 60, 5, "deep" if i % 2 else "flag")
                for s in sides:
                    self.put(s * (w / 2 + 24), yy, 0, 50, 62, k, "slate" if (i + (s > 0)) % 2 else "deep")
                    self.put(s * (w / 2 + 26), yy, k, 60, 63, 13, "turf")
                    self.block(s * (w / 2 + 24), yy, 50, 62, k)
            return y - 58 - run * 62

    def leaf(self, x, y, w, h, lit=True):
        """A driftwood door strapped in bronze."""
        for i in range(4):
            self.box(x + (i - 1.5) * w / 4, y, h / 2 - 2, w / 4 - 2, 10, h - 6, "drift")
        for t in (0.22, 0.72):
            self.box(x, y - 7, h * t, w - 8, 5, 12, "pipe")
        self.drum_face(x, y - 6, h * 0.84, 13, "light" if lit else "deep")
        self.box(x + w * 0.32, y - 9, h * 0.46, 9, 8, 22, "joint")

    def drum_face(self, x, y, z, r, color, thick=8, rim="pipe"):
        """A round light set in a wall facing south."""
        for c, k, t in ((rim, r + 8, 0), (color, r, -3)):
            tone = self.tint(c)
            for i in range(4):
                self.box(x, y + t, z, 2 * k, thick, 2 * k * 0.4142, tone, ry=i * pi / 4)
                if c in ("light", "fire", "ember", "lamp"):
                    self.parts[-1] = (*self.parts[-1][:-1], True)

    # Heat -----------------------------------------------------------------------------------------

    def main(self, points, r=13, color="pipe", flange=150):
        """A bronze main with flanged joints."""
        self.pipe(points, r, color, "joint")
        for a, b in zip(points, points[1:]):
            long = hypot(*(q - p for p, q in zip(a, b)))
            n = int(long / flange)
            for i in range(1, n + 1):
                t = i / (n + 1)
                p = [u + (v - u) * t for u, v in zip(a, b)]
                e = [(v - u) / long * 6 for u, v in zip(a, b)]
                self.beam([u - v for u, v in zip(p, e)], [u + v for u, v in zip(p, e)], r * 2.7, "joint")

    def valve(self, x, y, z, r=22, color="silk"):
        """A hand wheel facing south."""
        self.box(x, y + 10, z, 9, 26, 9, "joint")
        for i in range(4):
            a = i * pi / 4
            self.box(x + r * 0.92 * cos(a), y, z + r * 0.92 * sin(a), 7, 7, r * 0.8, color, ry=-a)
            self.box(x - r * 0.92 * cos(a), y, z - r * 0.92 * sin(a), 7, 7, r * 0.8, color, ry=-a)
        self.box(x, y, z, 2 * r, 5, 5, color)
        self.box(x, y, z, 5, 5, 2 * r, color)

    def vent(self, x, y, z=0, s=70, shine=False, turn=0):
        """A grating over the hot main."""
        with self.at(x, y, z, turn):
            self.put(0, 0, 0, s + 26, s + 26, 10, "deep")
            self.put(0, 0, 9, s, s, 5, "ember")
            for i in range(4):
                self.put((i - 1.5) * s / 4, 0, 12, 7, s + 6, 7, "pipe")
            for t in sides:
                self.put(0, t * s / 2, 12, s + 12, 9, 9, "joint")
        if shine:
            self.light(x, y, z + 50, "ff7a30")

    def stack(self, x, y, z, r, h, glow=True, n=10):
        """A flue: bronze drums narrowing up to a glowing throat."""
        k = max(2, round(h / 95))
        for i in range(k):
            f = 1 - 0.22 * i / k
            self.drum(x, y, z + i * h / k, r * f, h / k + 1, "pipe", n)
            self.drum(x, y, z + i * h / k, r * f + 6, 12, "joint", n)
        self.drum(x, y, z + h, r * 1.02, 20, "joint", n)
        self.drum(x, y, z + h + 18, r * 0.72, 5, "fire" if glow else "deep", n)

    def boiler(self, x, y, z, r, h, face=True):
        """A riveted copper-bellied boiler with its fire door."""
        self.drum(x, y, z, r + 10, 26, "deep", 12)
        self.drum(x, y, z + 26, r, h, "copper", 12)
        for t in (0.0, 0.5, 0.96):
            self.drum(x, y, z + 26 + h * t, r + 6, 11, "joint", 12)
        self.dome(x, y, z + 26 + h, r - 4, r * 0.5, "copper", 12, 4)
        if face:
            self.put(x, y - r - 2, z + 34, r * 0.9, 20, h * 0.36, "deep")
            self.put(x, y - r - 9, z + 42, r * 0.66, 14, h * 0.24, "fire")
            for i in range(4):
                self.put(x + (i - 1.5) * r * 0.17, y - r - 15, z + 42, 5, 6, h * 0.24, "iron")
            self.drum_face(x + r * 0.05, y - r - 3, z + 26 + h * 0.72, r * 0.24, "chalk")
            self.box(x + r * 0.05 + 3, y - r - 12, z + 28 + h * 0.74, 4, 4, r * 0.3, "red", ry=0.5)

    # Timber houses --------------------------------------------------------------------------------

    def longhouse(self, w, d, h, rise, base=70, tufts=1.0, over=34, solid=True, gable=True):
        """A tarred timber house on slate footings, its ridge along X, roofed in thick turf."""
        self.courses(w + 14, d + 14, 0, base, "slate", 35, 2.0, "deep", (0, 1, 3))
        self.put(0, 0, base, w, d, h - base, "tar")
        n = round(w / 34)
        for i in range(n):
            self.box(((i + 0.5) / n - 0.5) * w, -d / 2 - 2, (h + base) / 2, 6, 6, h - base, "char")
        for s in sides:
            for i in range(round(d / 44)):
                self.box(s * (w / 2 + 2), ((i + 0.5) / round(d / 44) - 0.5) * d, (h + base) / 2, 6, 6, h - base, "char")
            if gable:
                for k in range(5):
                    self.put(s * (w / 2 - 16), 0, h + k * rise / 5, 30, d * (1 - (k + 0.35) / 5), rise / 5, "tar" if k % 2 else "char")
        a = atan(rise / (d / 2))
        long = hypot(d / 2, rise) + over
        cols, rows = max(3, round(w / 120)), 3
        for s in sides:
            for i in range(cols):
                for j in range(rows if s < 0 else 1):
                    m = rows if s < 0 else 1
                    t = (j + 0.5) / m * long
                    x = ((i + 0.5) / cols - 0.5) * (w + 60)
                    self.box(x, s * t * cos(a), h + rise + 16 - t * sin(a), (w + 60) / cols + 2, long / m + 3, 26 + (i + j) % 2 * 3, "turf", rx=-s * a)
            self.box(0, s * (long - 4) * cos(a), h + rise + 18 - (long - 4) * sin(a), w + 74, 14, 26, "drift", rx=-s * a)
        for i in range(round(w / 16 * tufts)):
            t, q = self.rng.uniform(0.06, 0.94) * long, self.rng.uniform(16, 38)
            c = ("moss", "moss", "turf", "flower", "moss", "chalk")[i % 6]
            q = 9 if i % 6 in (3, 5) else q
            self.box(self.rng.uniform(-w, w) * 0.5, -t * cos(a) - 14 * sin(a), h + rise + 32 - t * sin(a), q, q, 10, c, rx=a)
        self.box(0, 0, h + rise + 28, w + 56, 40, 14, "moss")
        for s in sides:
            for t in sides:
                self.box(s * (w / 2 + 28), t * long / 2 * cos(a), h + rise + 14 - long / 2 * sin(a), 9, long, 34, "drift", rx=-t * a)
        if solid:
            self.block(0, 0, w + 14, d + 14, h + rise * 0.6)

    def window(self, x, z, w=54, h=66, lit=False, y=0):
        self.box(x, y - 2, z, w + 16, 9, h + 16, "chalk")
        self.box(x, y - 5, z, w, 8, h, "light" if lit else "deep")
        self.box(x, y - 9, z, 5, 5, h, "chalk")
        self.box(x, y - 9, z + h * 0.08, w, 5, 5, "chalk")
        self.box(x, y - 9, z - h / 2 - 9, w + 24, 16, 6, "drift")

    def entry(self, x, z=0, w=100, h=196, lit=True, y=0):
        with self.at(x, y, z):
            for s in sides:
                self.put(s * (w / 2 + 8), -4, 0, 16, 16, h + 8, "chalk")
            self.box(0, -4, h + 14, w + 40, 18, 16, "chalk")
            self.leaf(0, -4, w, h, lit)
            self.put(0, -34, 0, w + 40, 60, 9, "flag")

    # Yard goods -----------------------------------------------------------------------------------

    def peats(self, x, y, z=0, n=5, rows=5, turn=0):
        """Cut peat stacked to dry."""
        with self.at(x, y, z, turn):
            for k in range(rows):
                m = n - k // 2
                for i in range(m):
                    self.box((i - (m - 1) / 2) * 34, 0, k * 14 + 7, 31, 58 - k * 4, 13, "peat", rx=(k % 2) * 0.05)

    def stones(self, x, y, z=0, n=5, r=26, hot=False):
        for i in range(n):
            a = i * 2.4
            q = 0 if i == 0 else r
            self.box(x + q * cos(a), y + q * sin(a), z + 11, 28, 24, 20, "ember" if hot and i % 2 else "deep", rz=a, rx=0.2)

    def monolith(self, x, y, h, w=54, turn=0, lean=0.0, runes=False):
        with self.at(x, y, 0, turn):
            for k in range(3):
                self.box(lean * h * (k + 0.5) / 3, 0, h * (k + 0.5) / 3, w * (1 - k * 0.14), 26, h / 3 + 3, "flag" if k == 1 else "slate", ry=lean + (k - 1) * 0.03)
            self.box(lean * h, 4, h + 6, w * 0.5, 22, 20, "slate", ry=0.3)
            self.box(-w * 0.2, -14, h * 0.28, w * 0.3, 4, h * 0.12, "lichen")
            if runes:
                for i in range(4):
                    self.box(lean * h * 0.5, -15, h * (0.4 + i * 0.12), w * 0.36, 4, 5, "ember", ry=(i % 2 - 0.5) * 1.1)

    def silks(self, x, y, z, w, h, n=4, colors=("silk", "hot", "char", "red")):
        """Bolts of heatproof silk hung from a pipe."""
        self.main([(x - w / 2 - 14, y, z), (x + w / 2 + 14, y, z)], 7, flange=9999)
        for i in range(n):
            q = w / n
            drop = h * (0.8 + 0.2 * ((i * 2) % 3) / 2)
            u = x - w / 2 + q * (i + 0.5)
            c = self.tint(colors[i % len(colors)])
            self.box(u, y - 7, z - drop / 2, q - 6, 5, drop, c)
            self.box(u, y - 10, z - drop + 14, q - 6, 4, 7, "gold")

    def pick(self, x, y, z=0, h=150, lean=0.1):
        self.beam((x, y, z), (x + lean * h, y, z + h), 6, "drift")
        self.box(x + lean * h, y, z + h, 52, 7, 9, "iron", ry=0.2)


class KeldRoom(Room, Keld):
    looks = {"floor": "flag", "wall": "slate", "trim": "drift", "top": "drift", "leg": "deep", "cloth": "silk", "accent": "hot"}

    def corners(self, w, d, r=100):
        """Rounds the back corners off, so every room still feels like the inside of a ring."""
        for s in sides:
            for k in range(5):
                self.box(s * (w / 2 + 26 - r * 0.72), d / 2 + 26 - r * 0.72, k * 44 + 21, r, r, 42, "slate" if k % 2 else "deep", rz=pi / 4)
            self.block(s * (w / 2 - 20), d / 2 - 20, 70, 70, 220)

    def dado(self, w, d):
        """Pipe along the skirting, with flanges and one glowing leak of light."""
        y = d / 2 - 14
        for z, r in ((30, 10), (196, 7)):
            self.main([(-w / 2 + 70, y, z), (w / 2 - 70, y, z)], r, flange=130)
        for s in sides:
            self.main([(s * (w / 2 - 12), -d / 2 + 30, 30), (s * (w / 2 - 12), d / 2 - 80, 30)], 9, flange=170)

    def hearth(self, x, y, w=150, d=100, shine=True):
        """The square stone hearth in the middle of a Keld house."""
        for s in sides:
            self.put(x + s * (w / 2 - 9), y, 0, 18, d, 26, "deep")
            self.put(x, y + s * (d / 2 - 9), 0, w, 18, 26, "slate")
        self.put(x, y, 0, w - 34, d - 34, 13, "ember")
        for i in range(5):
            self.box(x + (i - 2) * w * 0.14, y + (i % 2 - 0.5) * d * 0.2, 20, 26, 20, 15, "peat" if i % 2 else "fire", rz=i)
        self.block(x, y, w, d, 40)
        if shine:
            self.light(x, y, 70, "ff8a3a")

    def boxbed(self, x, y, turn=0, spot=True, cloth="silk"):
        """A stone box bed with curtain posts."""
        with self.at(x, y, 0, turn):
            for s in sides:
                self.put(s * 62, 0, 0, 14, 214, 62, "slate")
            self.put(0, 104, 0, 136, 14, 100, "flag")
            self.put(0, -104, 0, 136, 14, 46, "flag")
        self.bed(x, y, 104, 192, turn, cloth, spot=spot)

    def dresser(self, x, y, goods, turn=0):
        """The stone dresser faces the door, as at Skara Brae."""
        with self.at(x, y, 0, turn):
            for z in (0, 66, 128):
                for i in range(3):
                    self.put((i - 1) * 92, 0, z, 18, 44, 56, "deep")
                self.put(0, 0, z + 54, 224, 52, 11, "flag")
            for k, z in enumerate((65, 127, 193)):
                for i in range(4):
                    self.good(goods[(i + k) % len(goods)], -78 + i * 52, 0, z) if k < 2 else self.jar(-78 + i * 52, 0, z, 12, 26 + i % 2 * 8, "clay")
            self.block(0, 0, 224, 54, 200)


# Houses -----------------------------------------------------------------------------------------------


def house0():
    """One ring, one vent, one door."""
    m = Keld("House0", 760, 820)
    with m.at(0, 90):
        m.ringhouse(300, 150, 130)
        foot = m.porch(-300)
        m.vent(-250, -330, 0, 64, True)
        m.main([(-190, -240, 86), (-250, -290, 60), (-250, -330, 20)], 11)
        m.valve(-222, -278, 90)
        m.peats(230, -300, 0, 4, 5, -24)
        m.block(230, -300, 130, 70, 70)
        m.monolith(330, -210, 130, 44, 20, 0.06)
    m.door = (0, 90 + foot)
    m.stones(-330, -60, 0, 4)
    return m


def house1():
    """Twin rings grown together, the small one for the sheep and the wash."""
    m = Sheep("House1", 1120, 860)
    with m.at(-150, 90):
        m.ringhouse(320, 165, 150, main=False)
        foot = m.porch(-320)
        m.main([(-250, -220, 90), (-330, -60, 90), (-300, 150, 90)], 11)
        m.valve(-262, -224, 98)
    with m.at(320, 130):
        m.ringhouse(215, 125, 95, 14, glow=False, main=False)
        with m.at(0, -200):
            m.put(0, 0, 0, 104, 50, 120, "slate")
            m.put(0, -10, 0, 76, 40, 96, "deep")
            m.box(0, -14, 126, 150, 80, 14, "flag")
            for z in (24, 56):
                m.box(0, -34, z, 90, 8, 12, "drift")
    m.main([(90, -110, 190), (90, -110, 270), (230, -40, 270), (230, -40, 180)], 13)
    m.valve(160, -96, 270, 24)
    # The fold.
    for i in range(5):
        a = -0.2 - i * 0.42
        m.box(330 + 220 * cos(a), -130 + 200 * sin(a) * 0.8, 26, 104, 40, 52, "slate" if i % 2 else "deep", rz=a + pi / 2)
        m.block(330 + 220 * cos(a), -130 + 200 * sin(a) * 0.8, 80, 60, 60)
    m.sheep(270, -160, 0, 20)
    m.sheep(380, -210, 0, -50)
    m.vent(-440, -300, 0, 60, True)
    m.door = (-150, 90 + foot)
    return m


class Sheep(Keld):
    def sheep(self, x, y, z=0, turn=0):
        with self.at(x, y, z, turn):
            self.box(0, 0, 44, 70, 42, 40, "wool")
            self.box(-4, 0, 58, 54, 34, 24, "wool")
            self.box(42, 0, 58, 26, 22, 24, "char")
            for s in sides:
                for t in sides:
                    self.put(s * 24, t * 12, 0, 8, 8, 26, "char")


def house2():
    """A tarred longhouse: the shipmaster's, with white windows and a boat on the wall."""
    m = Keld("House2", 960, 720)
    with m.at(0, 70):
        m.longhouse(780, 420, 250, 200)
        with m.at(0, -212):
            m.entry(-90)
            for x, lit in ((-300, True), (90, False), (200, True), (310, False)):
                m.window(x, 154, 58, 70, lit)
        with m.at(-90, -212, 0):
            # A dormer over the door.
            m.put(0, 60, 250, 170, 130, 90, "tar")
            m.window(0, 296, 60, 56, True)
            for s in sides:
                m.box(s * 52, 40, 372, 134, 190, 20, "turf", ry=s * 0.62)
            m.box(0, 40, 404, 40, 190, 14, "moss")
        m.stack(250, 60, 400, 30, 120)
        m.main([(-390, -232, 40), (-200, -232, 40)], 11)
        m.main([(20, -232, 40), (410, -232, 40), (410, 100, 40)], 11)
        m.valve(130, -250, 52, 22)
    m.vent(300, -250, 0, 66, True)
    m.box(-380, -200, 60, 34, 60, 120, "sea", rx=0.2)
    m.barrel(-330, -220, 0, 30, 70, "drift", "joint", "sea")
    m.block(-350, -216, 90, 80, 90)
    m.peats(180, -250, 0, 4, 4)
    m.block(180, -250, 130, 60, 60)
    m.door = (-90, -230)
    return m


def house3():
    """Four families round a warm yard: the vent in the middle is theirs together."""
    m = Keld("House3", 1240, 1120)
    with m.at(0, 270):
        m.ringhouse(270, 170, 140)
        with m.at(0, -262):
            m.put(0, 10, 0, 190, 60, 200, "slate")
            m.leaf(0, -24, 104, 190)
            m.box(0, -14, 206, 230, 90, 16, "flag")
            m.box(0, -6, 222, 200, 74, 14, "turf")
            m.block(0, 0, 190, 70, 200)
    for s in sides:
        with m.at(s * 390, 60 + (s > 0) * 30):
            m.ringhouse(208 - (s > 0) * 14, 138, 105, 14, main=False, glow=s < 0)
            with m.at(0, 0, 0, s * 52):
                with m.at(0, -200 + (s > 0) * 14):
                    m.put(0, 6, 0, 170, 50, 184, "deep")
                    m.leaf(0, -22, 96, 176, s < 0)
                    m.box(0, -14, 190, 204, 84, 14, "flag")
                    m.box(0, -6, 204, 180, 66, 12, "turf")
        with m.at(s * 370, -290):
            m.ringhouse(150, 105, 76, 12, main=False, hole=False)
            m.drum_face(-s * 60, -138, 62, 16, "light")
    m.drum(0, -130, 0, 150, 7, "flag", 14)
    m.drum(0, -130, 7, 62, 22, "deep", 12)
    m.drum(0, -130, 29, 44, 5, "ember", 12)
    for i in range(3):
        m.box(0, -130, 38, 110, 9, 9, "pipe", rz=i * pi / 3)
    m.round_block(0, -130, 56, 40)
    m.light(0, -130, 80, "ff7a30")
    for s in sides:
        m.main([(s * 60, -130, 20), (s * 180, -120, 20), (s * 230, -60, 60)], 12)
    m.door = (0, -20)
    return m


def house4():
    """The pipe fitter's: a stout two-storey ring with its own boiler and too much copper."""
    m = Keld("House4", 1060, 860)
    with m.at(-130, 100):
        m.drum(0, 0, 0, 268, 320, "deep", 16)
        m.drystone(0, 0, 280, 320, 16, 40, 0, 0.12)
        m.turf_dome(0, 0, 320, 250, 100, 16, 6)
        m.round_block(0, 0, 280, 400)
        foot = m.porch(-280, run=2)
        for a in (-42, 40):
            with m.at(262 * sin(a * pi / 180), -262 * cos(a * pi / 180), 0, a):
                m.drum_face(0, -4, 250, 24, "light")
        for z in (118, 296):
            m.ring(0, 0, z, 296 - z * 0.08, 16, 16, "pipe", 16, 0, (0,) if z < 200 else ())
    with m.at(300, 60):
        m.boiler(0, 0, 0, 125, 190)
        m.stack(0, 0, 270, 40, 230)
        m.round_block(0, 0, 134, 400)
        m.light(0, -190, 90, "ff8a3a")
        for z in (170, 210):
            m.main([(-110, -30, z), (-250, -60, z)], 12)
        m.main([(100, 40, 130), (180, 40, 130), (180, -150, 130), (180, -150, 0)], 14)
        m.valve(180, -172, 100, 26)
    for i, (x, z) in enumerate(((0, 14), (34, 14), (68, 14), (17, 42), (51, 42))):
        m.main([(150 + x * 1.0, -330, z), (150 + x * 1.0, -170, z)], 13, "verd" if i % 2 else "pipe", 9999)
    m.block(184, -250, 110, 170, 60)
    m.vent(-390, -280, 0, 66, True)
    m.crate(330, -250, 0, 56, "drift", 14, "copper")
    m.block(330, -250, 66, 66, 60)
    m.door = (-130, 100 + foot)
    return m


# Shops ------------------------------------------------------------------------------------------------


def shed(m, w, d, front=270, back=190, posts=4):
    """An open-fronted slate shed, its turf roof falling away to the north so the goods stand in the light."""
    m.put(0, 0, 0, w, d, 8, "flag")
    m.put(0, d / 2 - 22, 0, w, 44, back, "slate")
    for k in range(4):
        for i in range(round(w / 110)):
            n = round(w / 110)
            m.box(((i + 0.5 + k % 2 * 0.3) / n - 0.5) * (w - 60), d / 2 - 46, 24 + k * 44, w / n - 12, 8, 38, "slate" if (i + k) % 3 else "deep")
    for s in sides:
        for k in range(5):
            h = back + (front - back) * 0.4
            m.drum(s * (w / 2 - 26), d / 2 - 40, k * back / 5, 60 - k * 2, back / 5 - 1, "slate" if k % 2 else "deep", 10)
            m.put(s * (w / 2 - 22), -10, k * h / 5, 46 - k % 2 * 5, d - 40, h / 5 - 1, "slate" if k % 2 else "deep")
        m.block(s * (w / 2 - 22), 0, 46, d, front)
    m.block(0, d / 2 - 22, w, 50, back)
    a = atan((front - back) / d)
    cols = round(w / 130)
    for i in range(cols):
        for j in range(3):
            m.box(((i + 0.5) / cols - 0.5) * (w + 50), (j - 1) * (d + 50) / 3, front - (front - back) / 2 + 14 - (j - 1) * (front - back) / 3, (w + 50) / cols + 2,
                  (d + 50) / 3 + 3, 26 + (i + j) % 2 * 3, "turf", rx=-a)
    for i in range(round(w / 18)):
        y = m.rng.uniform(-d / 2, d / 2)
        c = ("moss", "turf", "moss", "flower", "moss", "chalk")[i % 6]
        s = 9 if i % 6 in (3, 5) else m.rng.uniform(16, 36)
        m.box(m.rng.uniform(-w, w) * 0.48, y, front - (front - back) * (y / d + 0.5) + 30, s, s, 10, c, rx=-a)
    m.box(0, -d / 2 - 22, front + 8, w + 60, 20, 34, "drift")
    for i in range(posts):
        x = ((i / (posts - 1)) - 0.5) * (w - 40)
        m.put(x, -d / 2 + 4, 0, 20, 20, front, "drift")
        m.put(x, -d / 2 + 4, 0, 34, 34, 20, "deep")


def shop0():
    """Heatproof silk, dyed the colour of what it stops."""
    m = Keld("Shop0", 900, 700)
    with m.at(0, 80):
        shed(m, 780, 460, 290, 200)
        with m.at(0, -240):
            m.silks(-245, -26, 262, 210, 190, 3)
            m.silks(245, -26, 262, 210, 190, 3, ("hot", "red", "silk"))
            m.box(0, -24, 330, 240, 14, 86, "char")
            for i, c in enumerate(("silk", "hot", "silk")):
                m.box((i - 1) * 66, -34, 330, 50, 6, 60 - i % 2 * 10, c)
                m.box((i - 1) * 66, -39, 330 - 20, 50, 5, 7, "gold")
        for s in sides:
            for i in range(4):
                m.box(s * (120 + i * 62), 150, 80, 52, 40, 24, ["silk", "hot", "red", "char"][i])
                m.box(s * (120 + i * 62), 150, 108, 52, 36, 24, ["hot", "char", "silk", "hot"][i])
            m.put(s * 215, 150, 0, 270, 60, 66, "drift")
        m.block(0, 156, 700, 80, 120)
    with m.at(0, -250):
        for s in sides:
            m.put(s * 220, 0, 0, 230, 84, 60, "slate")
            m.box(s * 220, 0, 66, 246, 96, 11, "flag")
            m.block(s * 220, 0, 246, 96, 100)
            for i in range(4):
                c = ["silk", "hot", "char", "red"][(i + (s > 0)) % 4]
                m.beam((s * 220 - 84 + i * 56, -34, 88), (s * 220 - 84 + i * 56, 34, 88), 30, c)
                m.beam((s * 220 - 84 + i * 56, -38, 88), (s * 220 - 84 + i * 56, 38, 88), 9, "drift")
    m.vent(0, -330, 0, 60, True)
    m.main([(-400, -190, 40), (-400, 120, 40)], 11)
    m.lantern(0, -190, 210, 1.2, "pipe", True)
    m.door = (0, -190)
    return m


def shop1():
    """Steam and iron: the fitter's counter, with the forge lit behind it."""
    m = Keld("Shop1", 1000, 740)
    with m.at(-60, 80):
        shed(m, 760, 480, 300, 200)
        m.boiler(-210, 70, 8, 84, 120)
        m.round_block(-210, 60, 100, 200)
        m.stack(-210, 70, 200, 32, 250)
        m.light(-160, -90, 120, "ff8a3a")
        # The anvil.
        m.put(20, -60, 8, 50, 50, 46, "wood")
        m.box(20, -60, 64, 92, 32, 20, "steel")
        m.box(74, -60, 68, 34, 16, 10, "steel")
        m.box(10, -60, 78, 40, 9, 6, "ember")
        m.block(20, -60, 96, 50, 80)
        for i in range(5):
            m.drum_face(120 + i % 3 * 80, 188, 150 - i // 3 * 74, 25, "deep", 10, ["pipe", "silk", "verd"][i % 3])
        with m.at(0, -250):
            m.box(0, -22, 344, 300, 16, 84, "deep")
            m.main([(-120, -40, 344), (120, -40, 344)], 15, flange=60)
            m.valve(0, -62, 344, 34)
    with m.at(210, -260):
        m.put(0, 0, 0, 260, 84, 62, "drift")
        m.box(0, 0, 68, 276, 96, 10, "tar")
        m.block(0, 0, 276, 96, 100)
        for i in range(4):
            x = -100 + i * 66
            m.drum(x, -14, 73, 24, 10, "pipe" if i % 2 else "verd", 8)
            m.drum(x, -14, 83, 12, 18, "joint", 8)
            m.box(x + 8, 28, 80, 34, 12, 12, "iron")
    with m.at(-240, -260):
        for i in range(3):
            for k in range(3 - i):
                m.main([(-100, -26 + k * 34 + i * 17, 16 + i * 29), (110, -26 + k * 34 + i * 17, 16 + i * 29)], 14, "verd" if (i + k) % 3 == 2 else "pipe", 9999)
                m.box(111, -26 + k * 34 + i * 17, 16 + i * 29, 4, 15, 15, "tar")
        m.block(0, 8, 230, 110, 100)
    with m.at(420, 40):
        m.main([(0, 170, 0), (0, 170, 210), (0, 0, 210), (0, 0, 60), (0, -120, 60), (0, -120, 0)], 20)
        m.valve(0, -146, 72, 30)
        m.valve(0, -26, 170, 30, "verd")
        m.block(0, 20, 60, 330, 220)
    m.lantern(40, -190, 220, 1.1, "pipe", True)
    m.door = (0, -180)
    return m


def shop2():
    """The warm larder: hot stones by the pair, smoked fish and bread baked on the main."""
    m = Keld("Shop2", 880, 780)
    with m.at(-60, 110):
        shed(m, 640, 440, 270, 190, 3)
        with m.at(0, -236):
            for i in range(9):
                m.box(-250 + i * 62, -20, 222, 15, 10, 56, "fish" if i % 3 else "copper")
                m.box(-250 + i * 62, -20, 190, 24, 7, 11, "fish")
            m.box(0, -24, 316, 150, 14, 70, "deep")
            m.box(-10, -34, 316, 80, 8, 32, "fish")
            m.box(44, -34, 316, 24, 8, 44, "fish", ry=pi / 4)
        for i in range(3):
            m.barrel(-180 + i * 90, 140, 8, 38, 86, "drift", "joint", ["sea", "grain", "fish"][i])
        m.block(-90, 140, 270, 80, 90)
    # The oven is a small turf ring of its own.
    with m.at(330, 80):
        m.drum(0, 0, 0, 120, 110, "deep", 12)
        m.drystone(0, 0, 130, 110, 12, 36)
        m.turf_dome(0, 0, 110, 120, 70, 12, 5)
        m.put(0, -124, 14, 84, 30, 72, "deep")
        m.put(0, -132, 20, 62, 24, 52, "fire")
        m.box(0, -140, 92, 130, 60, 12, "flag")
        m.round_block(0, 0, 134, 170)
        m.light(0, -190, 70, "ff8a3a")
    with m.at(0, -250):
        m.put(-200, 0, 0, 260, 90, 58, "slate")
        m.box(-200, 0, 64, 276, 102, 11, "flag")
        m.block(-200, 0, 276, 102, 90)
        for i in range(4):
            m.box(-294 + i * 62, -10, 76, 44, 30, 18, "straw", rz=0.2)
            m.box(-294 + i * 62, -10, 87, 32, 20, 8, "grain", rz=0.2)
        m.put(190, 0, 0, 230, 90, 40, "deep")
        m.box(190, 0, 44, 210, 74, 6, "ember")
        for i in range(8):
            m.box(110 + i % 4 * 54, -18 + i // 4 * 38, 56, 34, 27, 20, "deep" if i % 3 else "lichen", rz=i)
        m.block(190, 0, 230, 90, 80)
        m.light(190, -30, 100, "ff7a30")
    m.basket(385, -170, 0, 34, 34, "straw")
    m.lantern(-60, -160, 200, 1.1, "pipe", True)
    m.door = (-10, -180)
    return m


# Great buildings --------------------------------------------------------------------------------------


def inn():
    """The bath inn: a ring of steam with a longhouse on each arm and a hot pool in the yard."""
    m = Sheep("Inn", 1820, 1300)
    with m.at(0, 260):
        m.drum(0, 0, 0, 400, 260, "deep", 20)
        m.drystone(0, 0, 414, 260, 20, 40, 0, 0.08)
        m.turf_dome(0, 0, 260, 380, 200, 20, 11, 1.2)
        m.round_block(0, 0, 414, 460)
        with m.at(0, -414):
            for s in sides:
                m.put(s * 100, 10, 0, 60, 110, 280, "slate")
                m.put(s * 100, 0, 0, 74, 120, 34, "deep")
                m.lantern(s * 100, -62, 190, 1.4, "pipe", True)
            m.put(0, 20, 0, 150, 80, 260, "tar")
            m.leaf(0, -26, 136, 226)
            m.box(0, 0, 292, 320, 150, 24, "flag")
            m.box(0, 8, 314, 280, 120, 20, "turf")
            m.block(0, 10, 270, 110, 280)
        for a in (-48, -30, 30, 48):
            with m.at(396 * sin(a * pi / 180), -396 * cos(a * pi / 180), 0, a):
                m.drum_face(0, -8, 150, 26, "light")
    for s in sides:
        with m.at(s * 620, 150 + (s > 0) * 40):
            m.longhouse(480, 420, 250, 190)
            with m.at(0, -212):
                for x, lit in ((-150, True), (0, s > 0), (150, True)):
                    m.window(x, 158, 58, 72, lit)
            m.stack(s * 130, 60, 400, 28, 110)
        m.main([(s * 380, -84, 60), (s * 420, -84, 60), (s * 420, -84, 0)], 13)
    # The pool.
    with m.at(-420, -350):
        m.drum(0, 0, 0, 230, 34, "slate", 14)
        m.ring(0, 0, 34, 236, 44, 12, "flag", 14)
        m.drum(0, 0, 34, 192, 5, "verd", 14)
        for i in range(7):
            m.box(130 * cos(i * 2.3), 120 * sin(i * 1.7), 41, 60, 12, 3, "steam", rz=i)
        m.stones(150, 60, 40, 3, 24)
        m.main([(-60, 330, 90), (-60, 215, 90), (-60, 170, 90), (-60, 170, 60)], 18)
        m.valve(-60, 190, 122, 26)
        m.round_block(0, 0, 226, 60)
        for x, y in ((-250, -40), (240, -80)):
            m.vent(x, y, 0, 50, x < 0)
    # Benches, a table and the washing.
    with m.at(420, -330):
        m.drum(0, 0, 0, 220, 6, "flag", 14)
        m.put(0, 0, 0, 200, 80, 66, "deep")
        m.box(0, 0, 72, 230, 96, 11, "drift")
        for i in range(4):
            m.drum(-80 + i * 52, -12 + i % 2 * 26, 78, 12, 16, "clay", 8)
        m.block(0, 0, 230, 96, 90)
        for t in sides:
            m.box(0, t * 96, 42, 220, 38, 10, "drift")
            for q in sides:
                m.put(q * 80, t * 96, 0, 20, 30, 38, "deep")
            m.block(0, t * 96, 220, 38, 46)
        for x in (-250, 260):
            m.put(x, -130, 0, 12, 12, 200, "drift")
        m.box(5, -130, 194, 500, 4, 4, "rope")
        for i, c in enumerate(("chalk", "silk", "wool", "chalk", "hot", "chalk")):
            m.box(-190 + i * 74, -130, 156, 56, 5, 74 - i % 2 * 16, c)
    # The sign: a kettle on a slate post.
    m.monolith(-150, -330, 250, 56, 0, 0.0, False)
    m.beam((-150, -336, 236), (-60, -336, 236), 10, "pipe")
    m.drum(-70, -336, 160, 30, 40, "copper", 10)
    m.dome(-70, -336, 200, 28, 16, "copper", 10, 3)
    m.box(-36, -336, 184, 26, 8, 8, "copper", ry=-0.6)
    m.block(-150, -330, 60, 40, 250)
    m.door = (0, -230)
    return m


def hall():
    """The Ash Runners' house: horned walls round a forecourt, a beacon that must never go out, sledges at the ready."""
    m = Keld("Hall", 2200, 1600)
    with m.at(0, 260):
        m.drum(0, 0, 0, 480, 330, "deep", 24)
        m.drystone(0, 0, 496, 330, 24, 42, 0, 0.08)
        m.ring(0, 0, 250, 484, 20, 20, "pipe", 24)
        m.turf_dome(0, 0, 330, 456, 230, 24, 12, 1.3, hole=False)
        m.round_block(0, 0, 496, 560)
        # The beacon.
        m.drum(0, 0, 540, 150, 34, "joint", 14)
        m.drum(0, 0, 574, 130, 40, "pipe", 14)
        m.drum(0, 0, 610, 112, 8, "ember", 14)
        for i in m.around(128, 7):
            m.beam((0, 0, 600), (0, 24, 740), 13, "pipe")
        for i, (r, h) in enumerate(((78, 60), (58, 80), (34, 70))):
            m.drum(0, 0, 616 + i * 48, r, h, "fire", 8, i * 20)
        m.ring(0, 0, 736, 116, 20, 18, "joint", 14)
        m.light(0, -40, 700, "ff8a3a")
        # The mouth.
        with m.at(0, -496):
            for s in sides:
                for k in range(5):
                    m.put(s * 146, 10, k * 76, 96 - k * 6, 130, 74, "slate" if k % 2 else "deep")
                m.banner(s * 146, -62, 344, 84, 250, "char", "silk", FLAME, 6.4, {"#": "silk", "o": "hot"})
            m.put(0, 30, 0, 210, 90, 380, "tar")
            m.leaf(0, -20, 184, 270)
            m.box(0, 0, 398, 430, 170, 34, "flag")
            m.box(0, 10, 432, 380, 140, 24, "turf")
            m.box(0, -22, 330, 190, 14, 96, "char")
            m.bitmap(0, -32, 330, FLAME, 6.6, {"#": "silk", "o": "hot"}, 7)
            m.block(0, 10, 390, 140, 400)
    # Horn walls, stepping down as they come forward.
    for s in sides:
        for i in range(9):
            x, y = s * (470 + 420 * sin(i * 0.21)), 250 - i * 104
            h = 270 - i * 20
            t = s * (0.95 - i * 0.12)
            for k in range(3):
                m.box(x, y, h * (k + 0.5) / 3, 118 - k * 6, 134, h / 3 - 2, "slate" if (i + k) % 2 else "deep", rz=-t)
            m.box(x, y, h + 10, 136, 142, 22, "turf", rz=-t)
            m.box(x + s * 14, y, h + 24, 60, 60, 12, "moss", rz=i)
            m.block(x, y, 124, 120, h)
        m.main([(s * 420, 60, 210), (s * 660, -150, 200), (s * 770, -420, 150), (s * 790, -600, 120)], 17)
        # Side rings: letters on the west, boots and silk on the east.
        with m.at(s * 850, 330):
            m.ringhouse(230, 150, 110, 14, main=False)
            with m.at(0, -222):
                m.put(0, 6, 0, 170, 50, 190, "deep")
                m.leaf(0, -22, 100, 182)
                m.box(0, -14, 198, 210, 84, 15, "flag")
        m.monolith(s * 860, -640, 230, 74, s * 12, s * 0.05, True)
        m.block(s * 860, -640, 80, 50, 230)
    # The forecourt: a runner's track of vents to the door.
    for i in range(4):
        for s in sides:
            m.vent(s * 190, -330 - i * 120, 0, 54, i == 1)
        m.put(0, -350 - i * 120, 0, 230, 112, 5, "flag" if i % 2 else "deep")
    for s in sides:
        with m.at(s * 440, -300, 0, s * 24):
            sledge(m, s > 0)
        with m.at(s * 480, -560):
            m.main([(-110, 0, 0), (-110, 0, 170), (110, 0, 170), (110, 0, 0)], 11)
            for i in range(4):
                m.box(-78 + i * 52, -9, 120, 34, 26, 84, ["silk", "char", "hot", "red"][i])
                m.box(-78 + i * 52, -24, 136, 26, 8, 30, "joint")
            m.block(0, 0, 240, 40, 180)
    m.door = (0, -330)
    return m


def sledge(m, full=True):
    """A mail sledge on bronze runners."""
    for s in sides:
        m.box(0, s * 36, 8, 210, 9, 9, "pipe")
        m.beam((104, s * 36, 10), (140, s * 36, 50), 9, "pipe")
        for x in (-70, 0, 70):
            m.put(x, s * 36, 10, 8, 8, 26, "drift")
    m.box(0, 0, 40, 200, 88, 9, "drift")
    m.beam((-96, -40, 40), (-130, -40, 130), 8, "drift")
    m.beam((-96, 40, 40), (-130, 40, 130), 8, "drift")
    m.box(-130, 0, 130, 9, 96, 9, "drift")
    for i in range(3 if full else 2):
        m.box(-54 + i * 56, 0, 64, 48, 64, 40, ["silk", "char", "red"][i])
        m.box(-54 + i * 56, -34, 62, 20, 5, 20, "hot")
        m.box(-54 + i * 56, 0, 86, 50, 12, 5, "joint")
    m.block(0, 0, 220, 96, 90)


def court():
    """The council ring: every canton's house on one bronze main, and the great hearth all of them pay for."""
    m = Keld("Court", 3700, 2800)
    # Yard floor and its rings of paving.
    m.drum(0, -60, 0, 1000, 5, "deep", 24)
    m.drum(0, -60, 5, 960, 2, "flag", 24)
    m.drum(0, -60, 7, 700, 2, "deep", 24)
    m.drum(0, -60, 9, 660, 2, "flag", 24)
    # The great hearth house.
    with m.at(0, 640):
        m.drum(0, 0, 0, 620, 380, "deep", 24)
        m.drystone(0, 0, 640, 380, 24, 48, 0, 0.08)
        for z in (160, 300):
            m.ring(0, 0, z, 640 - z * 0.1, 24, 24, "pipe", 24, 0, (0, 1, 23) if z < 200 else ())
        m.turf_dome(0, 0, 380, 590, 290, 24, 13, 1.3, hole=False)
        m.round_block(0, 0, 640, 700)
        for i in m.around(560, 9, 18):
            m.stack(0, 0, 390, 34, 180 + (i % 3) * 40, True, 8)
        # A bronze lantern crown over the oculus.
        m.drum(0, 0, 640, 250, 50, "joint", 16)
        m.drum(0, 0, 690, 224, 130, "light", 16)
        for i in m.around(228, 16):
            m.put(0, 0, 690, 18, 18, 134, "pipe")
        m.drum(0, 0, 820, 262, 26, "joint", 16)
        m.dome(0, 0, 846, 240, 110, "verd", 16, 6)
        m.drum(0, 0, 950, 62, 26, "joint", 10)
        m.stack(0, 0, 970, 44, 150)
        m.light(0, -260, 760, "ff9a4a")
        with m.at(0, -640):
            for s in sides:
                for k in range(6):
                    m.put(s * 190, 10, k * 74, 130 - k * 8, 190, 72, "slate" if k % 2 else "deep")
                m.banner(s * 190, -92, 390, 104, 280, "deep", "hot", CANTON, 9, {"#": "pipe", "o": "hot"})
                m.lantern(s * 104, -100, 270, 1.9, "pipe", True)
            m.put(0, 40, 0, 270, 130, 420, "tar")
            m.leaf(0, -34, 210, 310)
            m.box(0, 0, 464, 580, 240, 44, "flag")
            m.box(0, 14, 508, 520, 200, 28, "turf")
            m.box(-90, -40, 540, 180, 90, 12, "moss")
            for i in range(5):
                m.drum_face(-88 + i * 44, -40, 372, 15, "ember")
            m.block(0, 20, 520, 190, 460)
    # Six canton houses, three to a side, each on the main.
    for s in sides:
        for i, (x, y, r, h, rise) in enumerate(((930, 640, 270, 180, 130), (1290, 210, 300, 190, 150), (1230, -430, 270, 170, 130))):
            with m.at(s * x, y):
                m.ringhouse(r, h, rise, 16, 0.9, main=False)
                turn = s * (25 + i * 22)
                with m.at(0, 0, 0, turn):
                    with m.at(0, -r + 6):
                        m.put(0, 6, 0, 180, 60, 210, "deep")
                        m.leaf(0, -28, 104, 196)
                        m.box(0, -16, 216, 230, 100, 17, "flag")
                        m.box(0, -8, 232, 200, 80, 14, "turf")
                        m.box(0, -34, 250, 90, 12, 40, ["silk", "hot", "verd", "red", "sea", "chalk"][i * 2 + (s > 0)])
        # The main rides on slate pylons from house to house.
        points = [(s * 520, 420, 440), (s * 700, 470, 440), (s * 980, 330, 420), (s * 1010, -120, 420), (s * 900, -560, 400), (s * 700, -820, 380)]
        m.main(points, 30, flange=190)
        for x, y, z in points[1:]:
            for k in range(4):
                m.put(x, y, k * (z - 40) / 4, 100 - k * 12, 100 - k * 12, (z - 40) / 4 - 1, "slate" if k % 2 else "deep")
            m.put(x, y, z - 42, 90, 90, 20, "flag")
            m.block(x, y, 100, 100, z)
        m.main([(s * 700, -820, 380), (s * 700, -820, 20)], 26)
        m.valve(s * 700, -874, 230, 46)
        m.vent(s * 700, -960, 0, 110, True)
        for x, y in ((1010, 40), (980, -330)):
            m.main([(s * x, y, 410), (s * (x + 130), y + 40, 330), (s * (x + 170), y + 40, 250)], 16, flange=9999)
        # Outer wall of the ring, open to the south.
        for i in range(8):
            a = 0.62 - i * 0.24
            x, y = s * 1640 * cos(a), 80 + 1240 * sin(a)
            for k in range(3):
                m.box(x, y, 34 + k * 66, 110 - k * 8, 330, 64, "slate" if (i + k) % 2 else "deep", rz=s * (a * 0.9))
            m.box(x, y, 208, 124, 334, 20, "turf", rz=s * (a * 0.9))
            m.block(x, y, 130, 300, 210)
        # Standing stones, one for each strike that was won.
        for i in range(4):
            a = 0.5 - i * 0.42
            m.monolith(s * 620 * cos(a), -60 + 560 * sin(a), 210 + i % 2 * 50, 76, s * (70 - i * 22), 0.03, True)
            m.block(s * 620 * cos(a), -60 + 560 * sin(a), 80, 70, 220)
    # The strike pit: benches in a ring round the open vent.
    with m.at(0, -520):
        m.ring(0, 0, 9, 330, 62, 36, "slate", 16, 0, (0, 8))
        m.ring(0, 0, 45, 334, 70, 9, "flag", 16, 0, (0, 8))
        for i in m.around(298, 16):
            if i not in (0, 8):
                m.block(0, 0, 100, 60, 52)
        m.drum(0, 0, 9, 170, 30, "deep", 16)
        m.drum(0, 0, 39, 140, 6, "ember", 16)
        for i in range(4):
            m.box(0, 0, 54, 320, 16, 14, "pipe", rz=i * pi / 4)
        m.ring(0, 0, 44, 166, 22, 20, "joint", 16)
        m.drum(0, 0, 50, 46, 60, "pipe", 10)
        m.drum(0, 0, 110, 34, 6, "fire", 10)
        m.round_block(0, 0, 166, 100)
        m.light(0, -40, 160, "ff7a30")
    for s in sides:
        m.monolith(s * 230, -1170, 330, 110, 0, s * 0.03, True)
        m.block(s * 230, -1170, 116, 60, 330)
        m.main([(s * 230, -1150, 120), (s * 480, -1080, 120), (s * 700, -960, 60)], 16)
    m.door = (0, -125)
    return m


def landmark():
    """Flue Nine: the stack the council forbids, breathing through a split in the ground."""
    m = Keld("Landmark", 1040, 1040)
    m.drum(0, 60, 0, 470, 14, "deep", 16)
    for i in range(13):
        a = i * 2 * pi / 13
        m.box(420 * cos(a), 60 + 420 * sin(a), 22, 120, 90, 40, "turf" if i % 3 else "slate", rz=a + 0.3)
    # The split.
    for i in range(9):
        x = -330 + i * 82
        m.box(x, -40 + 34 * sin(i * 1.7), 16, 92, 54 + 20 * sin(i * 2.2), 6, "ember" if i % 2 else "fire", rz=0.3 * sin(i))
        for s in sides:
            m.box(x, -40 + 34 * sin(i * 1.7) + s * 58, 26, 80, 38, 34 + i % 3 * 10, "deep", rz=0.3 * sin(i * 2), rx=s * 0.3)
    with m.at(0, 120):
        for k in range(4):
            m.drum(0, 0, 14 + k * 50, 230 - k * 22, 50, "slate" if k % 2 else "deep", 14)
        m.stack(0, 0, 214, 118, 660, True, 14)
        for i in m.around(176, 6):
            m.stack(0, 0, 160, 40, 260 + (i % 3) * 120, True, 8)
        for z in (330, 520, 700):
            m.ring(0, 0, z, 150, 20, 18, "verd", 14)
        for a, z in ((-40, 420), (30, 600)):
            with m.at(118 * sin(a * pi / 180), -112 * cos(a * pi / 180), 0, a):
                m.drum_face(0, -8, z, 22, "ember")
        m.valve(0, -196, 260, 58)
        m.round_block(0, 0, 226, 860)
    m.main([(-150, 60, 120), (-330, -100, 120), (-330, -260, 60), (-330, -260, 0)], 26)
    m.main([(150, 60, 120), (340, -60, 120), (340, -220, 0)], 26)
    m.round_block(-330, -190, 60, 120)
    m.round_block(340, -140, 60, 120)
    for i, a in enumerate((200, 232, 308, 340)):
        m.monolith(440 * cos(a * pi / 180), 40 + 420 * sin(a * pi / 180), 210 + i % 2 * 60, 70, (a - 270) * 0.8, 0.05, True)
        m.block(440 * cos(a * pi / 180), 40 + 420 * sin(a * pi / 180), 74, 60, 230)
    m.light(0, -80, 90, "ff6a2a")
    m.light(0, 60, 900, "ff8a3a")
    # The council's bar across the way, and the runners' knot on it.
    m.main([(-90, -330, 0), (-90, -330, 100), (90, -330, 100), (90, -330, 0)], 10)
    m.box(0, -340, 74, 70, 8, 60, "silk")
    m.block(0, -330, 200, 30, 110)
    m.door = (0, -400)
    return m


# Streets ----------------------------------------------------------------------------------------------


def tower():
    """A broch with the watch fire on top."""
    m = Keld("Tower", 640, 640)
    m.drum(0, 0, 0, 236, 700, "deep", 16)
    for k in range(15):
        r = 290 - 62 * (1 - (1 - k / 15) ** 2)
        m.ring(0, 0, k * 48, r, 60, 46, "slate" if k % 4 else "deep", 16, (k % 2) * pi / 16)
    m.drum(0, 0, 720, 250, 20, "flag", 16)
    for i in m.around(228, 12):
        m.put(0, 6, 740, 66, 36, 44, "slate")
    m.drum(0, 0, 740, 90, 40, "joint", 12)
    m.drum(0, 0, 780, 80, 10, "ember", 12)
    for i, (r, h) in enumerate(((56, 50), (40, 60), (22, 56))):
        m.drum(0, 0, 786 + i * 36, r, h, "fire", 8, i * 20)
    for a, z in ((-26, 330), (20, 470), (-14, 600), (48, 380)):
        r = 290 - 62 * (1 - (1 - z / 720) ** 2)
        with m.at(r * sin(a * pi / 180), -r * cos(a * pi / 180), 0, a):
            m.drum_face(0, -2, z, 18, "light")
    m.round_block(0, 0, 288, 740)
    m.light(0, 0, 860, "ff8a3a")
    foot = m.porch(-288, run=1)
    m.main([(210, -190, 0), (200, -170, 300), (170, -150, 700)], 13)
    m.valve(214, -210, 130)
    m.door = (0, foot)
    return m


def wall():
    m = Keld("Wall", 800, 180)
    m.put(0, 0, 0, 796, 130, 300, "deep")
    for k in range(7):
        d = 172 - k * 6
        n = 7 + k % 2
        for i in range(n):
            m.put(((i + 0.5) / n - 0.5) * 800, 0, k * 44, 800 / n - 3, d - m.rng.uniform(0, 8), 42, "slate" if m.rng.random() > 0.25 else "deep")
    for i in range(6):
        m.put(((i + 0.5) / 6 - 0.5) * 800, 0, 308, 800 / 6 + 1, 158 + i % 2 * 8, 24 + i % 2 * 5, "turf")
    for i in range(14):
        c = ("moss", "moss", "flower", "moss", "chalk")[i % 5]
        s = 9 if i % 5 in (2, 4) else m.rng.uniform(18, 40)
        m.box(m.rng.uniform(-380, 380), m.rng.uniform(-60, 60), 336, s, s, 12, c)
    m.main([(-400, -98, 200), (400, -98, 200)], 17, flange=160)
    for x in (-200, 200):
        m.box(x, -88, 178, 24, 40, 20, "flag")
    m.drum_face(0, -92, 110, 18, "ember")
    m.block(0, 0, 800, 190, 330)
    return m


def wall_tower():
    m = Keld("WallTower", 540, 540)
    m.drum(0, 0, 0, 216, 470, "deep", 16)
    for k in range(10):
        m.ring(0, 0, k * 48, 250 - k * 4, 50, 46, "slate" if k % 3 else "deep", 16, (k % 2) * pi / 16)
    m.drum(0, 0, 480, 226, 18, "flag", 16)
    m.turf_dome(0, 0, 490, 196, 90, 16, 5)
    m.ring(0, 0, 200, 262, 24, 24, "pipe", 16)
    for a in (-38, 0, 38):
        with m.at(236 * sin(a * pi / 180), -236 * cos(a * pi / 180), 0, a):
            m.drum_face(0, -4, 350, 20, "light" if a else "ember")
    m.round_block(0, 0, 250, 560)
    return m


def gate():
    """Two brochs with the main carried over the road."""
    m = Keld("Gate", 1420, 620)
    for s in sides:
        with m.at(s * 475, 0):
            m.drum(0, 0, 0, 216, 470, "deep", 16)
            for k in range(11):
                m.ring(0, 0, k * 48, 262 - k * 5, 56, 46, "slate" if k % 3 else "deep", 16, (k % 2) * pi / 16)
            m.turf_dome(0, 0, 528, 206, 110, 16, 6)
            m.banner(-s * 10, -262, 430, 96, 220, "deep", "hot", CANTON, 8.4, {"#": "pipe", "o": "hot"})
            for a in (-44, 44):
                with m.at(240 * sin(a * pi / 180), -240 * cos(a * pi / 180), 0, a):
                    m.drum_face(0, -4, 330, 18, "light")
            m.block(0, 0, 400, 400, 600)
            m.block(s * 20, 0, 480, 200, 600)
    # A lintel laid like a stone circle's, with turf along it.
    for i in range(3):
        m.put((i - 1) * 206, 0, 396, 202, 250, 58, "flag" if i % 2 else "slate")
    m.put(0, 0, 454, 610, 230, 26, "turf")
    for i in range(9):
        m.box(m.rng.uniform(-280, 280), m.rng.uniform(-90, 80), 484, 34, 30, 12, "moss")
    m.main([(-300, -150, 250), (-300, -150, 510), (300, -150, 510), (300, -150, 250)], 24, flange=130)
    m.valve(0, -184, 510, 50)
    m.drum(0, -60, 480, 74, 24, "joint", 12)
    m.drum(0, -60, 504, 58, 10, "fire", 12)
    m.light(0, -170, 330, "ff8a3a")
    m.tiles(0, 0, 8, 440, 560, 10, "deep", 88)
    for s in sides:
        m.vent(s * 172, -240, 0, 44)
        m.lantern(s * 196, -160, 260, 1.6, "pipe", True)
    m.door = (0, 0)
    return m


def well():
    """A hot spring tap: the bucket comes up steaming."""
    m = Keld("Well", 340, 340)
    m.drum(0, 0, 0, 150, 9, "flag", 12)
    m.drum(0, 0, 9, 96, 20, "deep", 12)
    m.drystone(0, 0, 108, 74, 12, 37, 9)
    m.ring(0, 0, 82, 116, 38, 12, "flag", 12)
    m.drum(0, 0, 29, 80, 32, "verd", 12)
    for i in range(3):
        m.box(24 * cos(i * 2), 30 * sin(i * 2), 63, 40, 9, 3, "steam", rz=i)
    m.main([(0, 110, 0), (0, 110, 170), (0, 10, 170), (0, 10, 130)], 15)
    m.valve(0, 92, 200, 26)
    m.drum(-124, -90, 9, 24, 36, "drift", 8)
    m.drum(-124, -90, 40, 20, 7, "verd", 8)
    m.vent(128, -100, 0, 40)
    m.round_block(0, 0, 110, 100)
    m.block(0, 110, 40, 40, 200)
    return m


def stall(name, cloth, goods):
    m = Keld(name, 290, 240)
    for k in range(2):
        for i in range(4):
            m.put((i - 1.5) * 61, -10, k * 32, 59, 92, 31, "slate" if (i + k) % 2 else "deep")
    m.box(0, -10, 69, 260, 108, 10, "flag")
    m.block(0, -10, 260, 108, 80)
    m.awning(0, 84, 250, 290, 130, 40, cloth, 8, "pipe")
    for s in sides:
        m.main([(s * 137, 84, 0), (s * 137, 84, 250)], 6, flange=9999)
    goods(m)
    return m


def stall0():
    def goods(m):
        for i in range(5):
            m.box(-98 + i * 49, -28, 86, 40, 40, 22, ["silk", "hot", "char", "red", "silk"][i])
            m.box(-98 + i * 49, 6, 94, 40, 26, 34, ["hot", "red", "silk", "char", "hot"][i])
        for i in range(4):
            m.box(-90 + i * 60, 60, 186, 44, 5, 90, ["red", "silk", "hot", "silk"][i])
        m.basket(166, -20, 0, 30, 34, "silk")
        m.block(166, -20, 56, 56, 40)
    return stall("Stall0", ["char", "silk"], goods)


def stall1():
    def goods(m):
        m.box(-62, -14, 78, 116, 80, 6, "ember")
        for i in range(6):
            m.box(-100 + i % 3 * 38, -34 + i // 3 * 38, 89, 27, 24, 18, "deep", rz=i)
        for i in range(3):
            m.drum(34 + i * 34, -26, 74, 14, 24 + i % 2 * 8, "copper", 8)
            m.box(38 + i * 34, 14, 82, 30, 22, 16, "straw", rz=0.2)
        for i in range(5):
            m.box(-100 + i * 50, 60, 196, 13, 8, 48, "fish")
        m.crate(168, -10, 0, 48, "drift", 10, "peat")
        m.block(168, -10, 56, 56, 50)
        m.light(-60, -60, 120, "ff7a30")
    return stall("Stall1", ["verd", "chalk"], goods)


def lamp():
    m = Keld("Lamp", 70, 70)
    m.put(0, 0, 0, 56, 56, 20, "slate")
    m.main([(0, 0, 20), (0, 0, 180), (0, -26, 206)], 8, flange=60)
    m.drum(0, -26, 194, 20, 12, "joint", 8)
    m.drum(0, -26, 206, 14, 30, "fire", 8)
    for i in range(4):
        m.put(cos(i * pi / 2 + 0.78) * 18, -26 + sin(i * pi / 2 + 0.78) * 18, 204, 5, 5, 36, "pipe")
    m.drum(0, -26, 240, 22, 9, "joint", 8)
    m.drum(0, -26, 249, 12, 10, "verd", 8)
    m.valve(0, -14, 96, 13)
    m.light(0, -26, 222, "ff9a4a")
    m.block(0, 0, 50, 50, 220)
    return m


def fence():
    """A warm rail: pipe carried on slate uprights."""
    m = Keld("Fence", 400, 50)
    for i in range(5):
        x = (i - 2) * 96
        m.box(x, 0, 48 + i % 2 * 6, 38, 22, 96 + i % 2 * 12, "slate" if i % 2 else "flag", rz=0.05 * (i % 3 - 1))
        if i < 4:
            m.box(x + 48, 4, 15, 66, 26, 30, "deep")
            m.box(x + 48, 4, 34, 50, 22, 9, "turf")
    m.main([(-200, -16, 76), (200, -16, 76)], 9, flange=96)
    m.block(0, 0, 400, 44, 110)
    return m


def prop0():
    """Peat, cut and stacked."""
    m = Keld("Prop0", 340, 180)
    m.peats(-60, 20, 0, 6, 7)
    m.peats(110, -30, 0, 3, 3, 30)
    m.basket(120, 50, 0, 34, 50, "peat")
    m.pick(-150, -40, 0, 140, 0.2)
    m.block(-60, 20, 210, 66, 100)
    m.block(114, 0, 110, 130, 50)
    return m


def prop1():
    """A manifold: five valves, one of them illegal."""
    m = Keld("Prop1", 440, 220)
    m.put(0, 20, 0, 400, 130, 12, "deep")
    m.main([(-190, 40, 0), (-190, 40, 130), (190, 40, 130), (190, 40, 0)], 22, flange=95)
    m.main([(-120, 40, 130), (-120, 40, 210), (60, 40, 210), (60, 40, 130)], 15, flange=90)
    m.main([(130, 40, 130), (130, -40, 60), (130, -70, 12)], 15)
    for i, c in enumerate(("silk", "silk", "verd", "silk")):
        m.valve(-150 + i * 74, -2, 130, 26, c)
    m.valve(-30, 12, 210, 20)
    m.drum_face(0, 14, 172, 12, "chalk")
    m.vent(-60, -56, 0, 60, True)
    m.box(130, -70, 16, 34, 34, 8, "ember")
    m.block(0, 40, 420, 60, 220)
    return m


def prop2():
    """Fish split and hung in the warm draught."""
    m = Keld("Prop2", 360, 160)
    for s in sides:
        for t in sides:
            m.beam((s * 150, t * 50, 0), (s * 150, 0, 210), 9, "drift")
    for z, y in ((206, 0), (130, -24), (130, 24)):
        m.box(0, y, z, 330, 7, 7, "drift")
        for i in range(8):
            m.box(-133 + i * 38, y - 2, z - 34, 15, 8, 54, "fish" if (i + z) % 3 else "copper")
            m.box(-133 + i * 38, y - 2, z - 63, 24, 6, 10, "fish")
    m.vent(0, 0, 0, 60)
    m.block(0, 0, 330, 100, 200)
    return m


def prop3():
    """A mail sledge, loaded for Keld Eyr."""
    m = Keld("Prop3", 320, 160)
    with m.at(0, 0, 0, 14):
        sledge(m)
    return m


def prop4():
    """Standing stones with the old tariff cut in them."""
    m = Keld("Prop4", 320, 180)
    m.monolith(-90, 20, 210, 70, 8, -0.05, True)
    m.monolith(20, 30, 260, 78, -4, 0.02, True)
    m.monolith(116, 0, 150, 58, -16, 0.1)
    m.box(-20, -50, 12, 100, 44, 24, "flag", rz=0.2)
    for i in range(7):
        m.box(-120 + i * 42, -26 + i % 3 * 16, 7, 34, 30, 14, "turf" if i % 2 else "moss", rz=i)
    m.block(0, 14, 290, 60, 220)
    return m


def prop5():
    """Silk drying on the main."""
    m = Keld("Prop5", 380, 140)
    for s in sides:
        m.main([(s * 170, 0, 0), (s * 170, 0, 200)], 9, flange=70)
        m.put(s * 170, 0, 0, 50, 50, 16, "slate")
    m.silks(0, 0, 200, 310, 160, 5, ("silk", "hot", "red", "char", "silk"))
    m.vent(-70, -54, 0, 44)
    m.vent(70, -54, 0, 44)
    m.basket(150, -50, 0, 24, 28, "hot")
    m.block(0, 0, 370, 40, 200)
    return m


def dock():
    m = Keld("Dock", 400, 800)
    m.tiles(0, 0, 120, 372, 800, 26, "flag", 92, 3)
    m.put(0, 0, 70, 360, 790, 26, "deep")
    for s in sides:
        for y in (-330, -110, 110, 330):
            for k in range(4):
                m.put(s * 130, y, -260 + k * 84, 116 - k * 6, 126 - k * 6, 82, "slate" if k % 2 else "deep")
        m.box(s * 188, 0, 108, 26, 800, 30, "drift")
        for y in (-370, -20, 340):
            m.drum(s * 184, y, 118, 15, 40, "joint", 8)
            m.drum(s * 184, y, 156, 21, 10, "pipe", 8)
    m.main([(-196, -400, 82), (-196, 400, 82)], 13, flange=160)
    m.vent(-60, -40, 119, 60, True)
    with m.at(80, 300, 120, 90):
        sledge_box(m)
    m.peats(-110, 330, 120, 4, 4)
    m.lantern(176, -384, 200, 1.1, "pipe", True)
    m.put(176, -384, 120, 10, 10, 60, "pipe")
    m.block(0, 0, 400, 800, 40, 80)
    m.block(80, 300, 90, 140, 70, 120)
    m.block(-110, 330, 140, 60, 60, 120)
    return m


def sledge_box(m):
    for i, c in enumerate(("silk", "char", "red")):
        m.put(-44 + i * 46, 0, 0, 42, 62, 44, c)
        m.box(-44 + i * 46, 0, 46, 44, 12, 5, "joint")
    m.put(-20, 0, 48, 42, 58, 40, "drift")


def bridge():
    """A clapper bridge, with the main for a handrail."""
    m = Keld("Bridge", 1000, 500)
    for i in range(6):
        for j in range(3):
            m.put(((i + 0.5) / 6 - 0.5) * 1000, (j - 1) * 150, -30, 1000 / 6 - 3, 147, 30, "flag" if (i + j) % 2 else "slate")
    m.put(0, 0, -62, 996, 440, 34, "deep")
    for x in (-470, -157, 157, 470):
        w = 60 if abs(x) > 400 else 110
        for k in range(5):
            m.put(x, 0, -400 + k * 68, w + 30 - k * 8, 520 - k * 18, 66, "slate" if k % 2 else "deep")
        for s in sides:
            m.box(x, s * 246, -200, w * 0.7, 60, 390, "deep", rx=s * 0.08)
    for s in sides:
        for i in range(7):
            x = (i - 3) * 161
            m.put(x, s * 234, -10, 46, 30, 116 + i % 2 * 12, "slate" if i % 2 else "flag")
        m.main([(-500, s * 212, 78), (500, s * 212, 78)], 13, flange=161)
        m.block(0, s * 230, 1000, 46, 110)
        for i in range(6):
            m.box((i - 2.5) * 161, s * 238, 4, 90, 24, 12, "turf")
    m.valve(0, -238, 78, 26)
    for x in (-483, 483):
        m.put(x, -234, 106, 10, 10, 50, "pipe")
        m.lantern(x, -234, 170, 1.2, "pipe", True)
    m.block(0, 0, 1000, 500, 80, -80)
    return m


# Rooms ------------------------------------------------------------------------------------------------


def room_house():
    m = KeldRoom("RoomHouse")
    w, d = 640, 560
    m.shell(w, d, "tiles", 74)
    m.corners(w, d)
    m.dado(w, d)
    m.rug(0, 30, 0, 290, 230, ["char", "silk", "hot"])
    m.hearth(0, 40)
    m.dresser(0, 244, ["bowl", "jar", "food", "metal"])
    m.boxbed(-245, 60, 0, False)
    m.spot("bed", -140, 60, -90)
    m.boxbed(250, 80, 0, False, "sea")
    m.table(190, -180, 130, 76, 72, seats=None)
    m.drum(190, -108, 0, 20, 42, "drift", 8)
    m.block(190, -108, 40, 40, 42)
    m.spot("table", 85, -170, 90)
    m.chest(-270, -120, 90)
    m.spot("guest", -90, -100, 20)
    m.peats(-266, -226, 0, 3, 5)
    m.block(-266, -226, 104, 60, 74)
    m.lantern(0, 40, 206, 1.1, "pipe", True)
    return m


def room_shop():
    m = KeldRoom("RoomShop")
    w, d = 760, 580
    m.shell(w, d, "tiles", 74)
    m.corners(w, d)
    m.dado(w, d)
    m.counter(-30, 60, 400, 64, color="slate")
    for i in range(3):
        m.drum(-180 + i * 62, 60, 97, 20, 10, ["pipe", "verd", "pipe"][i], 8)
        m.drum(-180 + i * 62, 60, 107, 10, 16, "joint", 8)
    for i in range(3):
        m.box(30 + i * 54, 60, 108, 44, 40, 22, ["silk", "hot", "red"][i])
    m.shelf(-150, 268, 230, ["metal", "jar", "bolt", "metal"])
    m.shelf(110, 268, 230, ["bolt", "metal", "glass", "bolt"])
    m.spot("keeper", -30, 155, 180)
    m.spot("guest", -30, -60, 0)
    m.boiler(300, 120, 0, 58, 110)
    m.stack(300, 120, 162, 20, 60)
    m.round_block(300, 116, 72, 200)
    m.light(290, 0, 80, "ff8a3a")
    with m.at(-352, -60, 0, 90):
        m.silks(0, 0, 186, 230, 150, 4)
        m.block(0, 0, 250, 30, 190)
    with m.at(290, -190):
        for i in range(3):
            for k in range(3 - i):
                m.main([(-70, -30 + k * 32 + i * 16, 14 + i * 27), (76, -30 + k * 32 + i * 16, 14 + i * 27)], 13, "verd" if (i + k) % 3 == 1 else "pipe", 9999)
        m.block(0, 2, 160, 100, 90)
    m.chest(-320, -220, 90, spot=False)
    m.lantern(-30, -30, 206, 1.2, "pipe", True)
    return m


def room_inn():
    m = KeldRoom("RoomInn")
    w, d = 1080, 800
    m.shell(w, d, "tiles", 78)
    m.corners(w, d)
    m.dado(w, d)
    m.counter(-330, 210, 280, 64, color="slate")
    m.boiler(-380, 340, 0, 40, 96, False)
    m.main([(-340, 340, 90), (-250, 340, 90), (-250, 300, 90)], 9)
    m.block(-380, 340, 90, 90, 160)
    m.shelf(-180, 378, 170, ["bowl", "jar", "food", "bowl"])
    m.spot("keeper", -300, 280, 180)
    m.spot("guest", -330, 110, 0)
    m.hearth(-40, 60, 180, 130)
    m.table(-300, -90, 200, 84)
    m.table(-10, -190, 200, 84)
    # The bath is in the room, because the inn grew round it.
    m.drum(150, 270, 0, 124, 40, "slate", 14)
    m.ring(150, 270, 40, 128, 30, 10, "flag", 14)
    m.drum(150, 270, 40, 98, 5, "verd", 14)
    for i in range(4):
        m.box(150 + 54 * cos(i * 1.8), 270 + 48 * sin(i * 1.8), 47, 44, 9, 3, "steam", rz=i)
    m.main([(80, 384, 90), (80, 330, 90), (80, 330, 60)], 12)
    m.round_block(150, 270, 124, 60)
    for i, y in enumerate((250, 10, -230)):
        m.boxbed(456, y, 0, False, ["silk", "hot", "sea"][i])
        m.spot("bed", 350, y, 90)
    m.peats(-480, -320, 0, 3, 6)
    m.block(-480, -320, 110, 60, 90)
    m.barrel(-490, 60, 0, 32, 78, "drift", "joint", "sea")
    m.block(-490, 60, 66, 66, 80)
    m.lantern(-300, -90, 208, 1.2, "pipe", True)
    m.lantern(-10, -190, 208, 1.2, "pipe", True)
    return m


def room_hall():
    m = KeldRoom("RoomHall")
    w, d = 1400, 980
    m.shell(w, d, "tiles", 88)
    m.corners(w, d, 120)
    m.dado(w, d)
    with m.at(0, d / 2 - 6):
        m.box(0, -6, 128, 190, 14, 176, "char")
        for s in sides:
            m.box(s * 98, -8, 128, 12, 18, 186, "pipe")
        m.bitmap(0, -16, 128, FLAME, 11, {"#": "silk", "o": "hot"}, 8)
        for s in sides:
            m.banner(s * 210, -10, 212, 100, 164, "char", "silk", FLAME, 7, {"#": "silk", "o": "hot"})
    m.rug(0, 60, 0, 400, 620, ["char", "silk", "hot"])
    m.put(0, 300, 0, 240, 84, 72, "slate")
    m.box(0, 300, 78, 260, 100, 12, "flag")
    m.box(-50, 296, 85, 60, 44, 3, "paper", rz=0.15)
    m.drum(78, 300, 84, 16, 14, "pipe", 8)
    m.drum(78, 300, 98, 10, 12, "fire", 8)
    m.block(0, 300, 260, 100, 90)
    m.spot("master", 0, 400, 180)
    m.spot("envoy", 0, 190, 0)
    m.board(-400, 458, 0, 220)
    m.spot("keeper", -290, 370, 180)
    m.hearth(0, -40, 230, 170)
    for s in sides:
        for y in (-300, 10, 300):
            m.monolith(s * 530, y, 206, 74, s * -8, 0, y == 10)
            m.block(s * 530, y, 76, 40, 210)
        m.table(s * 268, -270, 220, 90)
        m.lantern(s * 280, -270, 208, 1.4, "pipe", True)
        m.lantern(s * 250, 130, 208, 1.3, "pipe", True)
    # Pigeonholes for the post, a sledge being mended, silk coats on pegs.
    with m.at(-672, 0, 0, 90):
        m.put(0, 0, 0, 420, 44, 190, "drift")
        for i in range(8):
            for k in range(4):
                m.box(-182 + i * 52, -22, 28 + k * 44, 42, 6, 34, "tar")
                if (i * 3 + k) % 4:
                    m.box(-182 + i * 52, -26, 20 + k * 44, 30, 6, 16, ["paper", "silk", "hot"][(i + k) % 3])
        m.block(0, 0, 420, 50, 190)
    with m.at(600, 170, 0, 90):
        sledge(m)
    with m.at(684, -130, 0, -90):
        m.main([(-130, 0, 180), (130, 0, 180)], 7, flange=9999)
        for i in range(5):
            m.box(-104 + i * 52, -10, 128, 40, 18, 96, ["silk", "char", "hot", "red", "silk"][i])
    m.chest(560, 450, 0)
    m.spot("guest", 215, -90, -70)
    return m


def room_court():
    m = KeldRoom("RoomCourt")
    w, d = 1600, 1160
    m.shell(w, d, "tiles", 96, 200)
    m.corners(w, d, 140)
    m.dado(w, d)
    m.put(0, 450, 0, 700, 250, 20, "deep")
    m.put(0, 466, 20, 600, 210, 16, "flag")
    m.rug(0, 460, 36, 420, 170, ["silk", "char", "hot"])
    m.block(0, 450, 700, 250, 36)
    with m.at(0, 500, 36):
        m.throne(0, 0, 140, "silk")
        for s in sides:
            for i in range(4):
                m.drum(s * (110 + i * 44), 34, 0, 18, 170 - i * 24, "pipe", 8)
                m.drum(s * (110 + i * 44), 34, 170 - i * 24, 21, 9, "joint", 8)
                m.drum(s * (110 + i * 44), 34, 179 - i * 24, 12, 3, "ember", 8)
    with m.at(0, d / 2 - 6):
        for s in sides:
            m.banner(s * 420, -10, 214, 124, 172, "deep", "hot", CANTON, 11.5, {"#": "pipe", "o": "hot"})
    m.spot("master", 0, 285, 180)
    m.spot("envoy", 0, 180, 0)
    # The council sits in a ring; the seat nearest the door is kept for the coldest house.
    with m.at(0, -90):
        m.drum(0, 0, 0, 330, 5, "deep", 20)
        m.drum(0, 0, 5, 300, 2, "flag", 20)
        m.drum(0, 0, 0, 96, 30, "deep", 14)
        m.drum(0, 0, 30, 78, 5, "ember", 14)
        for i in range(3):
            m.box(0, 0, 42, 170, 11, 11, "pipe", rz=i * pi / 3)
        m.ring(0, 0, 32, 98, 18, 14, "joint", 14)
        m.round_block(0, 0, 98, 60)
        m.light(0, 0, 110, "ff7a30")
        for i in m.around(268, 10, 36, 360):
            if i in (4, 9):
                continue
            c = ["silk", "hot", "verd", "red", "sea", "chalk", "silk", "hot", "verd", "red"][i]
            m.put(0, 0, 0, 86, 50, 40, "slate")
            m.put(0, 0, 40, 92, 56, 9, "flag")
            m.put(0, 0, 49, 70, 40, 6, c)
            m.block(0, 0, 88, 54, 56)
    for s in sides:
        for y in (-380, 0, 330):
            for k in range(5):
                m.drum(s * 540, y, k * 44, 50 - k * 2, 43, "slate" if k % 2 else "deep", 10)
            m.ring(s * 540, y, 150, 56, 12, 14, "pipe", 10)
            m.block(s * 540, y, 84, 84, 220)
            m.lantern(s * 440, y + 30, 208, 1.5, "pipe", True) if y else None
        m.seat(s * 756, -200, -s * 90, "bench", 260, "silk")
        m.seat(s * 756, 150, -s * 90, "bench", 260, "hot")
        m.spot("guest", s * 420, -90, -s * 90)
        m.monolith(s * 700, -480, 180, 66, 0, 0, True)
        m.block(s * 700, -480, 70, 40, 180)
    m.shelf(-560, 548, 200, ["scroll", "book", "scroll"])
    with m.at(600, 540):
        m.main([(-110, 0, 0), (-110, 0, 150), (110, 0, 150), (110, 0, 0)], 14)
        for i in range(3):
            m.valve(-66 + i * 66, -26, 150, 24, ["silk", "verd", "silk"][i])
        m.block(0, 0, 250, 50, 180)
    m.spot("keeper", 600, 450, 0)
    return m


pieces = [house0(), house1(), house2(), house3(), house4(), shop0(), shop1(), shop2(), inn(), hall(), court(), landmark(), tower(),
          wall(), wall_tower(), gate(), well(), stall0(), stall1(), lamp(), fence(), prop0(), prop1(), prop2(), prop3(), prop4(),
          prop5(), dock(), bridge(), room_house(), room_shop(), room_inn(), room_hall(), room_court()]

if __name__ == "__main__":
    run("Keld", pieces, "8f8f7c")
