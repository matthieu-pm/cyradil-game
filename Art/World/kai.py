"""Kai Confederacy: the canal town's own houses gathered into the kit, with a keep, a fleet hall and a gate in the same style.

blender -b --factory-startup --python-exit-code 1 -P Art/World/kai.py -- --sheet
"""

import sys
from math import atan, atan2, cos, hypot, pi, sin
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path[:0] = [str(here.parent / "Japanese"), str(here.parent)]
import buildings as japan
import props as goods
from buildings import screen
from kit import lantern, lettering, noren, rail

sys.path.append(str(here))
from kit_east import Asset, Room, run, sides

HOUSES = {m.name: m for m in japan.buildings()}
GOODS = {m.name: m for m in goods.props()}

# Three reeds over a wave.
REED = ["....#....", ".#..#..#.", ".#..#..#.", ".##.#.##.", "..#.#.#..", "..#####..", "....#....", "....#....", ".##...##.", "#..###..#",
        "........."]
WAVE = ["..###....", ".#...#...", "#..#..#..", "#...##..#", "#......#.", ".######.."]


class Kai(Asset):
    paint = {
        "tile": "313732 363d37 2c322d",
        "edge": "40463f 474e46",
        "dark": "222622 1f2320",
        "greytile": "63666b 6c6f74 5b5e63",
        "greydark": "45464b",
        "jade": "086247 0c6b4e 075a41",
        "jadedark": "064535",
        "plaster": "fff1cd f9eed1 f4e3bf",
        "cedar": "72402a 7c4830 693a26",
        "beam": "472a20",
        "red": "ab2222 b32a27",
        "lacquer": "751620",
        "ink": "241e21",
        "gold": "efa839",
        "deck": "ac7647 b88657 986942",
        "stone": "656067 786e6c 716b68 71686a 7d7572",
        "cap": "8b8276 958c80",
        "blue": "234979 28518a",
        "plum": "592653",
        "rice": "fff1cd",
        "reed": "bda55c a8924b c9b46e",
        "reeddark": "8f7a3e 9c8646",
        "green": "6f8f43 7fa04c 5f7f3b",
        "pine": "2f5a3c 38684a 274d33",
        "maple": "c4482c d45a34 b03c28",
        "tatami": "c2b678 cbbf83 b9ac6d",
        "hem": "2f4a3a",
        "gravel": "d8cfbb cfc5af",
        "sea": "2f7f86 37898f 2a757c",
        "basalt": "3f4a5c 4a5669 374152",
    }

    def box(self, x, y, z, w, d, h, color, rx=0, ry=0, rz=0):
        # The Japanese helpers pass tuples to choose from and "paper" for a lit screen.
        if isinstance(color, tuple):
            color = self.rng.choice(color)
        super().box(x, y, z, w, d, h, "fff1af" if color == "paper" else color, rx, ry, rz)
        if color == "paper":
            self.parts[-1] = (*self.parts[-1][:-1], True)

    def take(self, name, x=0, y=0, z=0, turn=0, block=None, thrift=False):
        """Merge a finished Japanese model. Thrift leaves out the grain on boards nobody sees from the south."""
        m = HOUSES.get(name) or GOODS[name]
        with self.at(x, y, z, turn):
            a = self.frame[3]
            for (i, j, k), size, (rx, ry, rz), color, lit in m.parts:
                if thrift and (j > -m.footprint[1] / 2 + 20 and min(size) <= 3 and max(size) < 150 or j > 280 and max(size) < 60):
                    continue
                self.parts.append((self.world(i, j, k), size, (rx, ry, rz + a), color, lit))
            if block:
                self.block(0, 0, *m.footprint, block)

    # Roofs ----------------------------------------------------------------------------------------

    def eave(self, w, d, z, over, tone="tile", trim=False, rib=34, lift=48):
        """A swept skirt of tile: w and d are its outer edge, over its run back to the wall."""
        dark = {"tile": "dark", "greytile": "greydark", "jade": "jadedark"}[tone]
        n = max(4, round(over / 17))
        for i in range(n):
            a = i * over / n
            self.box(0, 0, z + lift * (i / n) ** 1.5, w - 2 * a, d - 2 * a, 15, tone if i % 2 else ("edge" if tone == "tile" else tone))
        for f in range(4):
            span, out = (w, d / 2) if f % 2 == 0 else (d, w / 2)
            with self.at(0, 0, 0, f * 90):
                self.box(0, -out, z, span + 6, 13, 13, dark)
                if f != 2:
                    k = max(3, round((span - 2 * over) / rib))
                    for i in range(k):
                        x = ((i + 0.5) / k - 0.5) * (span - 2 * over)
                        self.beam((x, -out, z + 7), (x, -out + over, z + lift), 6, dark)
                for i in range(6):
                    t = i / 5
                    self.box(span / 2 - over * t, -out + over * t, z + 10 + lift * t ** 1.5, over / 4, 17, 11, dark, rz=pi * 0.75)
                self.box(span / 2 + 5, -out - 5, z + 20, 18, 18, 14, "gold" if trim else dark)

    def gable(self, w, d, z, rise, tone="tile", wall="plaster", ornate=False, rib=32, ends=True):
        """A pitched roof with its ridge along X; w and d include the overhang."""
        dark = {"tile": "dark", "greytile": "greydark", "jade": "jadedark"}[tone]
        n = max(4, round(d / 62))
        step, pitch = d / (2 * n), rise / (d / 2)
        for j in range(n):
            y, h = (j + 0.5) * step, z + rise - (j + 0.5) * step * pitch
            if ends:
                self.box(0, 0, h - 8, w - 86, 2 * y + step, step * pitch, wall)
            for s in sides:
                self.box(0, s * y, h, w, step + 2, step * pitch + 8, "edge" if j % 3 == 0 and tone == "tile" else tone)
        a, long = atan(pitch), hypot(d / 2, rise)
        for s in sides:
            for i in range(round(w / rib)):
                x = ((i + 0.5) / round(w / rib) - 0.5) * (w - 16)
                self.box(x, s * (d / 4 + 4), z + rise / 2 + 9, 6, long, 7, dark, rx=-s * a)
            self.box(0, s * d / 2, z, w + 8, 13, 14, dark)
            for e in sides:
                self.box(e * (w / 2 - 2), s * d / 4, z + rise / 2 + 6, 12, long, 20, "gold" if ornate else dark, rx=-s * a)
            if ends:
                self.box(s * (w / 2 - 42), 0, z + rise / 2 - 8, 8, 14, rise - 16, "beam")
                self.box(s * (w / 2 - 42), 0, z + rise * 0.3, 8, d * 0.62, 12, "beam")
        self.box(0, 0, z + rise + 6, w + 14, 20, 18, dark)
        self.box(0, 0, z + rise + 18, w + 16, 11, 8, tone)
        if ornate:
            for s in sides:
                for j, u in enumerate((0, 9, 14, 12, 2)):
                    self.box(s * (w / 2 - 14 + u), 0, z + rise + 26 + 13 * j, 24 - j * 3, 13, 15, "gold")

    def dormer(self, x, y, z, w, rise, out=60, tone="tile"):
        """A triangular gable set into a roof, facing south."""
        dark = {"tile": "dark", "greytile": "greydark", "jade": "jadedark"}[tone]
        a, long = atan2(rise, w / 2), hypot(w / 2, rise)
        with self.at(x, y, z):
            for k in range(5):
                self.put(0, 6, k * rise / 5, w * (1 - (k + 0.4) / 5) - 26, 14, rise / 5 + 1, "plaster")
            for s in sides:
                self.box(s * w / 4, out / 2 - 14, rise / 2 + 8, long + 16, out + 36, 13, tone, ry=s * a)
                self.box(s * w / 4, -34, rise / 2 + 10, long + 20, 12, 19, dark, ry=s * a)
                for i in range(3):
                    t = (i + 0.5) / 3
                    self.box(s * w / 2 * (1 - t), out / 2 - 14, rise * t + 17, 7, out + 34, 7, dark, ry=s * a)
            self.box(0, out / 2 - 16, rise + 12, 17, out + 44, 16, dark)
            self.box(0, -38, rise + 14, 24, 14, 26, "gold")
            self.box(0, -6, rise * 0.36, 26, 9, 26, "gold", ry=pi / 4)

    def thatch(self, w, d, z, rise, over=60):
        """A thick hipped reed roof under a tied ridge."""
        for i in range(12):
            t = i / 12
            self.box(0, 0, z + t * rise + 11, w + 2 * over - t * (w * 0.55 + over), (d + 2 * over) * (1 - t ** 1.15) + 26, rise / 12 + 9,
                     "reed" if i % 2 else "reeddark")
        k = round(w / 46)
        for i in range(k):
            x = ((i + 0.5) / k - 0.5) * (w * 0.55)
            self.box(x, 0, z + rise + 20, 13, 62, 15, "cedar")
        self.box(0, 0, z + rise + 15, w * 0.52 + 30, 40, 20, "reeddark")
        self.beam((-w * 0.33, 0, z + rise + 34), (w * 0.33, 0, z + rise + 34), 13, "beam")
        for i in range(round(w / 13)):
            x = self.rng.uniform(-w / 2 - over * 0.8, w / 2 + over * 0.8)
            self.box(x, -(d / 2 + over + 7), z + 6, 6, 10, self.rng.uniform(14, 30), "reeddark")

    # Walls ----------------------------------------------------------------------------------------

    def tier(self, w, d, h, z=0, wall="plaster", post="beam", front=3, side=2, door=False, grid=False, lit=True, back=False):
        """One storey: plaster, posts, sills and screens."""
        self.put(0, 0, z, w, d, h, wall)
        for f in range(4):
            if f == 2 and not back:
                continue
            span, deep = (w, d) if f % 2 == 0 else (d, w)
            bays = front if f == 0 else side
            with self.at(0, 0, z, f * 90):
                with self.at(0, -deep / 2):
                    for t in (9, h - 9):
                        self.box(0, -5, t, span + 16, 17, 18, post)
                    for i in range(bays + 1):
                        self.box((i / bays - 0.5) * span, -5, h / 2, 18, 20, h, post)
                    for i in range(bays):
                        x = ((i + 0.5) / bays - 0.5) * span
                        gate = door and f == 0 and i == bays // 2
                        tall = h - 48 if gate else h * 0.5
                        screen(self, x, -4, h * 0.5 if not gate else tall / 2 + 14, span / bays * (0.72 if gate else 0.6), tall, grid=grid and not gate, door=gate,
                               dark=not gate and (i + f) % 2 == (0 if lit else 1))

    def ishigaki(self, w, d, h, batter=0.24, faces=(0, 1, 3), size=92, z=0):
        """Battered castle stonework, w and d at its foot."""
        rows = max(2, round(h / 46))
        for k in range(rows):
            f = k * h / rows * batter
            a, b, t = w - 2 * f, d - 2 * f, h / rows
            self.put(0, 0, z + k * t, a - 8, b - 8, t, "stone")
            for i in faces:
                span = a if i % 2 == 0 else b
                n = round(span / size)
                with self.face(i, a, b, z + k * t):
                    for j in range(n):
                        q = span / n
                        x = (j + 0.5 + (k % 2) * 0.3 - 0.15) * q - span / 2
                        self.box(x, -1, t / 2, q - 5, 14 + self.rng.random() * 6, t - 4, "stone", ry=self.rng.uniform(-0.04, 0.04))

    def lamps(self, x, y, z, w, n):
        for i in range(n):
            lantern(self, x + (i / max(1, n - 1) - 0.5) * w, y, z)

    # Gardens --------------------------------------------------------------------------------------

    def pine(self, x, y, z=0, h=260, s=1.0):
        """A trained pine: a leaning trunk with flat clouds of needles."""
        bend = self.rng.uniform(-0.2, 0.2)
        points = [(x, y, z), (x + 30 * s + h * bend * 0.3, y, z + h * 0.4), (x - 10 * s, y - 10, z + h * 0.7), (x + 14 * s, y, z + h)]
        for a, b, t in zip(points, points[1:], (24, 18, 13)):
            self.beam(a, b, t * s, "beam")
        for i, (u, v, k, r) in enumerate(((60, -30, 0.5, 66), (-66, 10, 0.66, 72), (40, 40, 0.8, 60), (-10, -40, 0.9, 62), (14, 0, 1.06, 54))):
            for j in range(2):
                q = r * s * (1 - j * 0.32)
                self.box(x + u * s, y + v * s, z + h * k + j * 16 * s, 2 * q, 1.5 * q, 18 * s, "pine", rz=i + j * 0.5)
        self.block(x, y, 40, 40, h * 0.5)

    def maple(self, x, y, z=0, h=250, s=1.0, color="maple"):
        self.beam((x, y, z), (x + 14 * s, y, z + h * 0.62), 17 * s, "beam")
        self.beam((x + 8 * s, y, z + h * 0.45), (x - 50 * s, y, z + h * 0.8), 10 * s, "beam")
        for i in range(15):
            a, r = i * 2.4, 78 * s * (0.35 + 0.65 * ((i * 7) % 15) / 15)
            q = self.rng.uniform(44, 76) * s
            self.box(x + r * cos(a), y + r * sin(a) * 0.8, z + h * (0.72 + 0.34 * self.rng.random()), q, q, q * 0.5, color, rz=a, rx=0.2)
        self.block(x, y, 36, 36, h * 0.5)

    def reeds(self, x, y, z=0, n=12, r=46, h=120):
        for i in range(n):
            a, q = i * 2.4, r * (0.2 + 0.8 * (i / n))
            t = h * self.rng.uniform(0.6, 1.1)
            u, v = x + q * cos(a), y + q * sin(a) * 0.6
            self.box(u, v, z + t / 2, 6, 6, t, "green", ry=self.rng.uniform(-0.12, 0.12))
            if i % 2 == 0:
                self.box(u, v, z + t, 9, 9, 26, "cedar")

    def punt(self, x, y, z=0, long=420, turn=0, load=True):
        """A flat reed boat with its pole."""
        with self.at(x, y, z, turn):
            self.box(0, 0, 14, long * 0.72, 84, 12, "deck")
            for s in sides:
                self.box(0, s * 44, 26, long * 0.74, 9, 32, "cedar")
                self.beam((s * long * 0.35, 0, 18), (s * long * 0.52, 0, 46), 14, "cedar", 74)
                self.box(s * long * 0.2, 0, 34, 26, 84, 7, "deck")
            self.beam((-long * 0.5, 30, 48), (long * 0.44, -24, 48), 7, "reed")
            if load:
                self.sack(-20, 4, 20, 0.9, "rice", 14)
                self.basket(40, -8, 20, 20, 26, "fish")
            self.block(0, 0, long * 0.9, 96, 50)

    def raft(self, w, d, h=36):
        """The floating foundation: logs lashed over a mat of roots and reed."""
        n = round(d / 40)
        for i in range(n):
            self.box(0, ((i + 0.5) / n - 0.5) * d, h * 0.36, w + (i % 2) * 34, 38, h * 0.7, "cedar")
        self.put(0, 0, h * 0.6, w - 10, d - 8, h * 0.4, "deck")
        for s in sides:
            for i in range(3):
                self.box(s * (w / 2 - 26), (i - 1) * d * 0.33, h * 0.5, 16, 60, h + 5, "reed")
        for i in range(round(w / 60)):
            self.box(((i + 0.5) / round(w / 60) - 0.5) * w, -d / 2 - 9, 7, 54, 32, 14, "reeddark", rz=self.rng.uniform(-0.2, 0.2))
        self.block(0, 0, w, d, h)

    def torii(self, x, y, w, h, thick=34):
        with self.at(x, y):
            for s in sides:
                self.put(s * w / 2, 0, 0, thick * 1.7, thick * 1.7, 30, "ink")
                self.beam((s * w / 2, 0, 0), (s * (w / 2 - 14), 0, h), thick, "red")
                self.beam((s * w / 2, 0, 0), (s * (w / 2 - 14), 0, h), thick, "red", roll=pi / 4)
                self.block(s * w / 2, 0, thick * 1.7, thick * 1.7, h)
                self.beam((s * w * 0.2, 0, h + 34), (s * w * 0.72, 0, h + 62), 24, "ink", 56)
                self.beam((s * w * 0.2, 0, h + 14), (s * w * 0.7, 0, h + 40), 24, "red", 44)
            self.box(0, 0, h + 34, w * 0.46, 56, 24, "ink")
            self.box(0, 0, h + 14, w * 0.46, 44, 24, "red")
            self.box(0, 0, h - 62, w + 70, 26, 34, "red")
            self.box(0, -4, h - 22, 60, 26, 60, "ink")
            lettering(self, 0, -20, h - 22, "水", 5.6, "efa839")
            # The straw rope and its paper.
            for i in range(9):
                u = (i / 8 - 0.5) * (w - 60)
                self.box(u, -20, h - 92 - 22 * (1 - (u * 2 / w) ** 2), w / 8, 17, 17, "straw")
                if i % 2:
                    self.box(u, -28, h - 130, 14, 3, 34, "rice", ry=0.15)


class KaiRoom(Room, Kai):
    looks = {"floor": "tatami", "wall": "plaster", "trim": "beam", "top": "cedar", "leg": "beam", "cloth": "blue", "accent": "rice"}

    def mats(self, w, d, size=96):
        """Borders between the mats, and the timber frame of the back wall."""
        for i in range(1, round(w / size)):
            self.box(i * w / round(w / size) - w / 2, 0, 0.4, 5, d, 2, "hem")
        for i in range(1, round(d / size / 2)):
            self.box(0, i * d / round(d / size / 2) - d / 2, 0.4, w, 5, 2, "hem")
        k = round(w / 190)
        for i in range(k + 1):
            self.box((i / k - 0.5) * (w - 14), d / 2 - 3, 105, 14, 10, 210, "beam")
        self.box(0, d / 2 - 4, 168, w, 12, 12, "beam")

    def shoji(self, x, d, w=150, h=150):
        screen(self, x, d / 2 - 4, h / 2 + 6, w, h, grid=True)

    def alcove(self, x, d, w=170, picture=True):
        """The tokonoma: a raised shelf, one scroll, one branch."""
        self.put(x, d / 2 - 34, 0, w, 64, 16, "cedar")
        self.box(x, d / 2 - 3, 110, w, 6, 190, "gravel")
        for s in sides:
            self.put(x + s * w / 2, d / 2 - 40, 0, 13, 13, 214, "beam")
        if picture:
            self.box(x, d / 2 - 9, 120, 64, 5, 124, "rice")
            self.box(x, d / 2 - 12, 126, 48, 4, 90, "gravel")
            self.bitmap(x, d / 2 - 15, 122, REED, 4.6, {"#": "ink"}, 3)
            for t in sides:
                self.box(x, d / 2 - 10, 120 + t * 64, 76, 9, 7, "lacquer")
        self.jar(x + w * 0.32, d / 2 - 40, 16, 12, 28, "blue")
        self.beam((x + w * 0.32, d / 2 - 40, 40), (x + w * 0.2, d / 2 - 44, 86), 4, "beam")
        for i in range(4):
            self.box(x + w * (0.32 - i * 0.04), d / 2 - 46, 58 + i * 11, 12, 10, 10, "maple")
        self.block(x, d / 2 - 30, w, 70, 60)

    def dummy(self, x, y, turn=0):
        with self.at(x, y, 0, turn):
            self.put(0, 0, 0, 62, 62, 9, "beam")
            self.put(0, 0, 0, 12, 12, 190, "cedar")
            for z, r in ((70, 21), (88, 25), (108, 27), (128, 24)):
                self.drum(0, 0, z, r, 20, "straw", 8)
            self.drum(0, 0, 156, 15, 32, "straw", 8)
            for z in (88, 128, 152):
                self.drum(0, 0, z, 27 if z < 150 else 12, 5, "red", 8)
            self.box(0, 0, 134, 104, 12, 12, "cedar")
            self.block(0, 0, 60, 60, 190)

    def futon(self, x, y, turn=0, cloth="blue", spot=True):
        with self.at(x, y, 0, turn):
            self.put(0, 0, 0, 104, 206, 13, "rice")
            self.put(0, -24, 13, 108, 146, 11, cloth)
            self.box(0, 40, 26, 109, 20, 5, "rice")
            self.put(0, 78, 13, 56, 30, 14, "ink")
            self.bitmap(0, -30, 25, WAVE, 8, {"#": "rice"}, 2, True)
            self.block(0, 0, 104, 206, 36)


# Houses -----------------------------------------------------------------------------------------------


def house0():
    """The townhouse of the canal street."""
    m = Kai("House0", 620, 600)
    m.take("Townhouse", 0, 20, block=650)
    m.put(0, -262, 0, 350, 70, 14, "cap")
    m.take("BambooPlanter", -190, -262)
    m.block(-190, -262, 130, 46, 90)
    m.barrel(205, -258, 0, 28, 66, "cedar", "reed", "sea")
    m.block(205, -258, 56, 56, 70)
    m.door = (0, -230)
    return m


def house1():
    """A boatman's cottage on its raft, under reed thatch."""
    m = Kai("House1", 760, 660)
    m.raft(700, 540)
    with m.at(-30, 60, 36):
        m.tier(440, 300, 200, 0, front=3, side=2, door=True, grid=True)
        m.block(0, 0, 450, 310, 330)
        m.thatch(440, 300, 196, 170)
        m.box(0, -186, 188, 470, 60, 7, "reed", rx=0.3)
        for s in sides:
            m.put(s * 210, -206, 0, 14, 14, 186, "cedar")
    with m.at(0, 0, 36):
        rail(m, -225, -252, 0, 220, 60)
        rail(m, 225, -252, 0, 220, 60)
        for s in sides:
            m.block(s * 225, -252, 230, 14, 70)
        lantern(m, 120, -150, 150)
        m.take("PaperLantern", -190, -150, 110)
        for i in range(4):
            m.beam((250 + i * 13, 170, 0), (268 + i * 15, 120, 330 + i * 16), 6, "reed")
        m.basket(270, 20, 0, 30, 34, "fish")
        m.basket(285, -60, 0, 24, 26)
        m.block(276, -20, 70, 150, 50)
    m.put(0, -300, 0, 170, 60, 20, "cedar")
    m.block(0, -300, 170, 60, 20)
    m.punt(-190, -345, 0, 330, 4)
    m.reeds(330, -300, 0, 12)
    m.reeds(-400, 210, 0, 10)
    m.door = (0, -330)
    return m


def house2():
    """The storehouse, plum curtain and all."""
    m = Kai("House2", 660, 860)
    m.take("Storehouse", 0, 20, block=650, thrift=True)
    m.put(0, -350, 0, 300, 80, 14, "cap")
    for i, (x, z) in enumerate(((-200, 0), (-140, 0), (-170, 56))):
        m.barrel(x, -350, z, 28, 56, "deck", "reed")
    m.block(-170, -350, 120, 58, 110)
    m.door = (0, -315)
    return m


def house3():
    """A pilot's house round a raked garden."""
    m = Kai("House3", 1120, 960)
    m.put(0, 0, 0, 1080, 920, 10, "cap")
    with m.at(-60, 270, 10):
        m.put(0, 0, 0, 860, 380, 32, "cedar")
        m.put(0, 0, 30, 850, 370, 6, "deck")
        with m.at(0, 20, 34):
            m.tier(780, 280, 230, 0, front=5, side=2, door=True)
            m.gable(900, 420, 226, 160, "tile", rib=36)
        m.lamps(0, -176, 226, 640, 4)
        m.block(0, 0, 860, 380, 420)
    with m.at(390, 10, 10):
        with m.at(0, 0, 0, 90):
            m.put(0, 0, 0, 560, 270, 34, "cedar")
            m.put(0, 0, 32, 520, 240, 200, "plaster")
            m.gable(620, 360, 226, 130, "greytile", rib=36)
        with m.at(0, -260, 34):
            screen(m, 0, 0, 96, 150, 150, grid=True)
            for s in sides:
                m.box(s * 116, -4, 98, 16, 18, 196, "beam")
        with m.face(3, 240, 520, 34):
            for x in (-150, 0, 150):
                screen(m, x, -2, 100, 104, 140, dark=x == 0)
        m.block(0, 0, 270, 560, 400)
    # The garden.
    with m.at(-150, -170, 10):
        m.put(0, 0, 0, 640, 400, 5, "gravel")
        for i in range(8):
            m.box(0, -170 + i * 48, 6, 620, 6, 3, "rice")
        for i in range(5):
            m.drum(150 + (i % 2) * 26, 160 - i * 84, 5, 34, 7, "stone", 8)
        m.box(-160, 20, 24, 130, 84, 50, "basalt", rz=0.3)
        m.box(-100, -20, 16, 70, 54, 34, "basalt", rz=-0.4)
        m.box(-170, 30, 52, 70, 50, 8, "green", rz=0.3)
        m.block(-140, 10, 170, 120, 60)
        m.maple(-230, 110, 4, 270, 1.05)
        m.take("StoneLantern", 20, -110, 5)
        m.block(20, -110, 40, 40, 90)
    for x, w in ((-330, 420), (260, 560)):
        m.put(x, -430, 10, w, 20, 90, "plaster")
        m.put(x, -430, 100, w + 14, 52, 13, "tile")
        m.put(x, -430, 113, w + 10, 26, 10, "dark")
        m.block(x, -430, w, 24, 120)
    for x in (-110, -30):
        m.put(x, -430, 0, 20, 24, 210, "beam")
    m.box(-70, -430, 216, 180, 90, 14, "tile")
    m.box(-70, -430, 228, 170, 44, 14, "dark")
    m.door = (-70, -440)
    return m


def house4():
    """A tall canal house, one room to a floor and a balcony on each."""
    m = Kai("House4", 700, 680)
    m.ishigaki(560, 500, 46, 0.1, (0, 1, 3))
    m.block(0, 0, 560, 500, 46)
    with m.at(0, 30, 44):
        m.tier(420, 360, 230, 0, front=3, side=2, door=True, grid=True)
        m.eave(580, 520, 232, 92, "jade")
        with m.at(0, 0, 274):
            m.tier(370, 310, 190, 0, front=3, side=2, door=False)
            rail(m, 0, -200, 0, 430, 56, "ab2222")
            m.put(0, -178, -8, 440, 60, 12, "cedar")
            m.gable(500, 440, 190, 170, "jade", rib=34)
        m.block(0, 0, 430, 370, 640)
        m.lamps(0, -238, 210, 400, 3)
    noren(m, 0, -170, 254, 150, 60, "234979")
    m.put(0, -270, 0, 200, 50, 22, "cap")
    m.block(0, -270, 200, 50, 22)
    with m.at(215, -190, 46):
        m.jar(0, 0, 0, 24, 48, "blue")
        m.plant(0, 0, 40, 34, 60, "green", 6)
        m.block(0, 0, 50, 50, 60)
    m.door = (0, -300)
    return m


# Shops ------------------------------------------------------------------------------------------------


def table(m, x, y, w=220, d=80):
    m.put(x, y, 0, w - 16, d - 14, 52, "beam")
    m.box(x, y, 56, w, d, 9, "deck")
    m.box(x, y - d / 2 + 2, 34, w - 30, 4, 34, "cedar")
    m.block(x, y, w, d, 84)


def shop0():
    """The Machiya greengrocer with its boxes out on the street."""
    m = Kai("Shop0", 640, 780)
    with m.at(0, 90):
        m.take("Machiya", block=650, thrift=True)
    for s, names in ((-1, (("fruit", "leaf", "flower"), ("leaf", "clay", "fruit"))), (1, (("fish", "fruit", "fish"),))):
        for j, row in enumerate(names):
            table(m, s * 175 - 20 * (s < 0), -275 - j * 80, 230, 76)
            for i, c in enumerate(row):
                m.basket(s * 175 - 20 * (s < 0) - 72 + i * 72, -275 - j * 80, 60, 31, 17, c)
    m.take("PaperLantern", -20, -240, 180)
    m.crate(275, -350, 0, 56, "deck", 12, "leaf")
    m.block(275, -350, 64, 64, 60)
    m.take("RedBanner", 300, -210)
    m.door = (20, -180)
    return m


def shop1():
    """The rice merchant, sacks to the door."""
    m = Kai("Shop1", 660, 900)
    with m.at(0, 70):
        m.take("RiceMerchant", block=650, thrift=True)
    for s in sides:
        for k in range(3):
            for i in range(3 - k):
                m.sack(s * (190 + i * 62 + k * 31), -318 + (i % 2) * 6, k * 30, 1.15, "rice", i * 7 - 6, "red" if s > 0 else "blue")
        m.block(s * 240, -318, 210, 64, 110)
    for i in range(3):
        m.barrel(-250 + i * 74, -392, 0, 32, 52, "deck", "reed", ["rice", "grain", "rice"][i])
        m.box(-250 + i * 74, -426, 66, 34, 3, 24, "rice")
    m.block(-176, -392, 220, 64, 70)
    m.take("Handcart", 220, -440, 0, 90)
    m.block(210, -440, 230, 110, 90)
    m.door = (0, -262)
    return m


def shop2():
    """Two shopfronts under one roof: cloth on one side, lacquer and sake on the other."""
    m = Kai("Shop2", 1120, 840)
    with m.at(0, 90):
        m.take("DoubleShop", block=650, thrift=True)
    table(m, -290, -285, 280)
    for i, c in enumerate(("blue", "plum", "red", "jade", "gold")):
        m.beam((-394 + i * 52, -316, 74), (-394 + i * 52, -254, 74), 27, c)
        m.beam((-394 + i * 52, -320, 74), (-394 + i * 52, -250, 74), 8, "deck")
    for i, c in enumerate(("red", "rice", "blue")):
        m.box(-470, -250 - i * 44, 104 - i * 4, 7, 40, 130, c)
    m.beam((-470, -230, 172), (-470, -370, 172), 8, "beam")
    for y in (-232, -368):
        m.put(-470, y, 0, 9, 9, 176, "beam")
    m.block(-470, -300, 20, 150, 170)
    table(m, 60, -285, 240)
    m.take("RedCase", -10, -285, 61)
    m.take("BlueCase", 62, -285, 61)
    m.take("GreenCase", 134, -285, 61)
    for i, (x, z) in enumerate(((400, 0), (462, 0), (431, 58))):
        m.barrel(x, -300, z, 29, 58, "rice", "reed")
        m.box(x, -331, z + 30, 30, 3, 26, "red" if i % 2 else "ink")
    m.block(431, -300, 126, 62, 110)
    m.door = (240, -195)
    return m


# Great buildings --------------------------------------------------------------------------------------


def inn():
    """The riverside inn on its deck."""
    m = Kai("Inn", 1160, 1160)
    with m.at(0, 90):
        m.take("RiversideInn")
        m.block(0, 0, 530, 530, 700)
        m.block(0, 0, 820, 820, 64)
        m.block(0, -470, 190, 130, 34)
    m.maple(-480, -230, 0, 300, 1.15)
    m.pine(500, 60, 0, 290, 1.1)
    for s in sides:
        m.take("StoneLantern", s * 170, -400)
        m.block(s * 170, -400, 40, 40, 90)
    m.take("BlueBanner", 190, -450)
    with m.at(-330, -440):
        m.drum(0, 0, 0, 40, 9, "stone", 10)
        m.put(0, 0, 0, 170, 60, 40, "beam")
        m.box(0, 0, 43, 190, 74, 7, "red")
        for i in range(3):
            m.drum(-50 + i * 50, 4, 47, 9, 11, "blue", 8)
        m.block(0, 0, 190, 74, 56)
    m.punt(420, -400, 0, 360, 12)
    m.reeds(520, -300, 0, 14, 60)
    m.door = (0, -475)
    m.light(0, -340, 210, "ff9a5a")
    return m


def hall():
    """The Reed Fleet's house: a pole school under one great roof, with its boats drawn up beside the door."""
    m = Kai("Hall", 2200, 1600)
    m.ishigaki(2160, 1540, 40, 0.1, (0,), 110)
    m.put(0, 0, 36, 2140, 1520, 6, "cap")
    m.block(0, 0, 2160, 1540, 40)
    m.put(0, -790, 0, 420, 60, 22, "cap")
    m.block(0, -790, 420, 60, 22)
    with m.at(0, 0, 42):
        with m.at(0, 260):
            m.put(0, 0, 0, 1500, 860, 34, "cedar")
            m.boards(0, 0, 40, 1500, 860, 8, "deck", 44, "x")
            m.block(0, 60, 1500, 740, 900)
            m.block(0, 0, 1500, 860, 40)
            with m.at(0, 60, 40):
                m.tier(1300, 620, 280, 0, front=7, side=3, door=True, grid=True)
                m.eave(1640, 960, 284, 150, "tile", True, 38, 62)
                m.put(0, 0, 300, 1200, 520, 110, "plaster")
                for i in range(14):
                    m.box((i - 6.5) * 88, -262, 366, 46, 8, 60, "light" if i % 3 else "ink")
                    m.box((i - 6.5) * 88 + 44, -264, 366, 12, 12, 100, "beam")
                m.gable(1420, 780, 402, 290, "tile", "plaster", True, 40)
                m.dormer(0, -300, 430, 420, 170, 160)
            # Verandah posts and lanterns.
            for i in range(8):
                x = (i - 3.5) * 200
                m.put(x, -400, 40, 24, 24, 290, "red")
                m.put(x, -400, 40, 34, 34, 30, "stone")
            m.lamps(0, -440, 292, 1300, 8)
            m.box(0, -424, 300, 330, 14, 84, "beam")
            m.box(0, -432, 300, 312, 8, 68, "blue")
            m.bitmap(0, -438, 300, REED, 6, {"#": "rice"}, 5)
            for s in sides:
                m.bitmap(s * 100, -438, 296, WAVE, 8, {"#": "rice"}, 5)
                m.banner(s * 500, -420, 292, 120, 236, "blue", "gold", REED, 10, {"#": "rice"})
                m.banner(s * 300, -420, 292, 120, 236, "rice", "blue", REED, 10, {"#": "blue"})
        m.put(0, -210, 0, 300, 90, 20, "cap")
        m.block(0, -210, 300, 90, 20)
        # The water yard: poles to stand on, as the pupils do.
        for s in sides:
            with m.at(s * 640, -450):
                m.put(0, 0, 0, 660, 400, 16, "stone")
                m.put(0, 0, 4, 620, 360, 16, "sea")
                m.block(0, 0, 660, 400, 110)
                for i in range(7):
                    u, v = -250 + i * 82, 90 * sin(i * 1.9)
                    m.put(u, v, 0, 20, 20, 70 + (i * 37) % 60, "cedar")
                    m.drum(u, v, 70 + (i * 37) % 60, 17, 9, "red" if i % 3 == 0 else "deck", 8)
                for i in range(7):
                    m.box(-240 + i * 76, -110 + (i * 53) % 210, 21, 60, 5, 2, "gravel")
                m.reeds(s * 250, 110, 16, 14, 50, 130)
            m.punt(s * 640, -540, 58, 440, s * 6, s > 0)
            m.pine(s * 940, 260, 0, 330, 1.35)
            for i in range(3):
                m.punt(s * 910, 520 - i * 14, i * 44, 300, 90, False)
            # Practice weapons on a rack.
            for x in (-90, 90):
                m.put(s * 250 + x, -640, 0, 12, 12, 120, "beam")
            m.box(s * 250, -640, 110, 200, 10, 10, "beam")
            for i in range(6):
                m.beam((s * 250 - 70 + i * 28, -656, 0), (s * 250 - 70 + i * 28, -636, 210), 6, "reed")
            m.block(s * 250, -640, 210, 40, 190)
    m.door = (0, -820)
    return m


def court():
    """The Tidal Assembly: a white keep in black tile over the water stairs."""
    m = Kai("Court", 3700, 2700)
    m.put(0, 0, 0, 3600, 2560, 10, "gravel")
    with m.at(0, 560, 0):
        m.ishigaki(1900, 1220, 260, 0.26, (0, 1, 3), 120)
        m.block(0, 0, 1900, 1220, 1500)
        with m.at(0, 0, 258):
            m.put(0, 0, 0, 1780, 1100, 10, "cap")
            m.tier(1420, 820, 270, 6, front=7, side=4, door=True)
            m.eave(1720, 1120, 278, 170, "greytile", True, 40, 66)
            for s in sides:
                m.dormer(s * 400, -520, 300, 400, 170, 200, "greytile")
            m.tier(1130, 620, 210, 340, front=6, side=3)
            m.eave(1400, 890, 552, 150, "greytile", True, 40, 60)
            m.dormer(0, -400, 570, 520, 210, 210, "greytile")
            m.tier(850, 460, 190, 610, front=5, side=3)
            m.eave(1080, 690, 800, 130, "greytile", True, 40, 52)
            with m.at(0, 0, 850):
                m.put(0, 0, 0, 760, 420, 14, "cedar")
                rail(m, 0, -206, 10, 740, 54, "ab2222")
                m.tier(600, 320, 180, 10, front=5, side=2)
                m.gable(840, 540, 190, 230, "greytile", "plaster", True, 36)
                m.dormer(0, -216, 214, 260, 110, 110, "greytile")
            # Gold bosses under the lowest eave.
            for i in range(8):
                m.box((i - 3.5) * 190, -424, 246, 26, 10, 26, "gold", ry=pi / 4)
    # Water stairs up to the door.
    foot = -50 - 11 * 36
    for i in range(11):
        h = 260 * (11 - i) / 12
        m.put(0, -50 - (i + 0.5) * 36, 0, 420, 37, h, "cap" if i % 2 else "stone")
        for s in sides:
            m.put(s * 232, -50 - (i + 0.5) * 36, 0, 46, 37, h + 40, "stone")
            m.put(s * 232, -50 - (i + 0.5) * 36, h + 40, 56, 38, 12, "cap")
    m.block(0, -50 - 200, 510, 400, 200)
    for s in sides:
        # Turrets joined to the keep by roofed corridors.
        with m.at(s * 1370, 640):
            m.ishigaki(700, 660, 170, 0.22, (0, 1 if s > 0 else 3), 110)
            with m.at(0, 0, 168):
                m.tier(520, 480, 220, 0, front=3, side=3)
                m.eave(720, 680, 224, 115, "tile", False, 38, 50)
                m.tier(400, 360, 170, 270, front=3, side=2, lit=False)
                m.gable(580, 540, 440, 190, "tile", "plaster", True, 38)
            m.block(0, 0, 700, 660, 900)
        with m.at(s * 985, 720):
            m.put(0, 0, 0, 240, 200, 330, "plaster")
            m.box(0, 0, 338, 260, 260, 16, "tile")
            m.box(0, 0, 354, 260, 130, 18, "dark")
            m.block(0, 0, 260, 200, 360)
        # Outer walls.
        for x, y, w, turn in ((1060, -1230, 1360, 0), (1740, -440, 1560, 90)):
            with m.at(s * x, y, 0, turn):
                m.put(0, 0, 0, w, 90, 60, "stone")
                m.put(0, 0, 60, w - 6, 56, 130, "plaster")
                m.box(0, 0, 196, w + 16, 124, 14, "tile")
                m.box(0, 0, 210, w + 12, 76, 14, "edge")
                m.box(0, 0, 224, w + 8, 28, 14, "dark")
                for i in range(round(w / 150)):
                    u = ((i + 0.5) / round(w / 150) - 0.5) * w
                    m.box(u, -30 * (1 if turn == 0 else s), 126, 20, 8, 34, "ink")
                    m.box(u + 75, -30 * (1 if turn == 0 else s), 126, 10, 8, 130, "beam")
                m.block(0, 0, w, 90, 230)
        # Koi ponds and the assembly's five banners.
        with m.at(s * 900, -480):
            m.put(0, 0, 8, 760, 500, 22, "stone")
            m.put(0, 0, 12, 700, 440, 22, "sea")
            for i in range(9):
                m.box(-280 + i * 68, 150 * sin(i * 2.1), 35, 34, 13, 3, "maple" if i % 3 else "rice", rz=i)
            for i in range(6):
                m.drum(-260 + i * 100, 170 * cos(i * 2.6), 34, 25, 4, "green", 8)
            m.box(170, 90, 50, 120, 90, 60, "basalt", rz=0.4)
            m.box(250, 60, 40, 70, 60, 40, "basalt", rz=-0.3)
            m.reeds(-280, 150, 34, 14, 60, 130)
            m.reeds(290, -140, 34, 10, 46, 110)
            m.block(0, 0, 760, 500, 60)
            # An arched red bridge along the pond.
            for i in range(11):
                u, z = (i - 5) * 46, 110 - 2.7 * (i - 5) ** 2
                m.box(-40, u, z, 130, 48, 12, "cedar", rx=(5 - i) * 0.055)
                for t in sides:
                    m.box(-40 + t * 64, u, z + 34, 11, 47, 9, "red", rx=(5 - i) * 0.055)
                    if i % 2 == 0:
                        m.put(-40 + t * 64, u, z, 13, 13, 46, "red")
        m.pine(s * 1480, -240, 8, 400, 1.7)
        m.pine(s * 1470, -960, 8, 340, 1.4)
        m.maple(s * 520, -180, 8, 300, 1.2)
        for i in range(5):
            x, y = s * (480 + i * 200), -1090
            m.put(x, y, 8, 11, 11, 330, "beam")
            m.box(x + 34, y, 330, 76, 8, 8, "beam")
            c = ("blue", "red", "jade", "plum", "gold")[i]
            m.box(x + 38, y - 3, 222, 62, 5, 204, c)
            m.box(x + 38, y - 7, 270, 34, 4, 34, "rice", ry=pi / 4)
            m.box(x + 38, y - 7, 150, 62, 4, 14, "rice")
            m.block(x, y, 24, 24, 300)
        for y in (-560, -820, -1080):
            m.take("StoneLantern", s * 250, y, 8)
            m.block(s * 250, y, 40, 40, 90)
    # The outer gate stands open.
    with m.at(0, -1230):
        for s in sides:
            m.put(s * 250, 0, 0, 74, 110, 330, "beam")
            m.block(s * 280, 0, 200, 110, 330)
            m.put(s * 330, 10, 0, 130, 70, 280, "plaster")
            m.box(s * 186, 90, 150, 12, 150, 280, "cedar", rz=s * 0.2)
        m.box(0, 0, 340, 700, 90, 34, "beam")
        m.gable(860, 340, 366, 130, "tile", "plaster", True, 40)
        m.box(0, -62, 316, 170, 14, 74, "ink")
        lettering(m, 0, -74, 316, "水市", 6.4, "efa839")
        m.lamps(0, -110, 270, 330, 2)
    for i in range(9):
        m.put(0, -560 - i * 74, 8, 330, 70, 6, "cap" if i % 2 else "stone")
    m.door = (0, foot)
    m.light(0, -200, 420, "ffb066")
    return m


def landmark():
    """The Assembly pagoda on its island, a torii at the water's edge."""
    m = Kai("Landmark", 1160, 1160)
    m.drum(0, 0, 0, 560, 14, "sea", 16)
    m.drum(0, 60, 0, 490, 34, "stone", 16)
    m.drum(0, 60, 34, 470, 8, "green", 16)
    with m.at(0, 90, 40):
        m.put(0, 0, 0, 690, 690, 22, "cap")
        m.take("JadePagoda", 0, 0, 16, block=1300)
    m.torii(0, -440, 330, 330, 28)
    for i in range(4):
        m.put(0, -330 - i * 52, 0, 190, 46, 44 - i * 10, "cap")
    m.round_block(0, 60, 480, 42)
    for s in sides:
        m.take("StoneLantern", s * 150, -330, 42)
        m.block(s * 150, -330, 40, 40, 130)
        m.reeds(s * 470, -210, 10, 12, 40, 110)
        m.maple(s * 400, -90, 42, 240, 0.85)
    m.door = (0, -520)
    m.light(0, -330, 250, "ff9a5a")
    return m


# Streets ----------------------------------------------------------------------------------------------


def tower():
    """The gong tower that calls the tide."""
    m = Kai("Tower", 560, 560)
    m.ishigaki(480, 480, 90, 0.2)
    m.block(0, 0, 480, 480, 90)
    H = 680
    for s in sides:
        for t in sides:
            m.beam((s * 170, t * 170, 80), (s * 105, t * 105, H), 26, "cedar")
        for k in range(3):
            f = 170 - 22 * k
            g = 170 - 22 * (k + 1)
            z = 90 + k * 200
            m.box(0, s * (f - 4), z + 40, 2 * f + 40, 14, 18, "beam")
            m.box(s * (f - 4), 0, z + 40, 14, 2 * f + 40, 18, "beam")
            for q in sides:
                m.beam((q * f, s * f, z + 40), (-q * g, s * g, z + 230), 11, "beam")
                m.beam((s * f, q * f, z + 40), (s * g, -q * g, z + 230), 11, "beam")
    m.block(0, 0, 330, 330, 900)
    m.put(0, 0, H, 380, 380, 18, "deck")
    with m.at(0, 0, H + 18):
        for f in range(4):
            with m.at(0, 0, 0, f * 90):
                rail(m, 0, -180, 0, 350, 60, "ab2222")
        for s in sides:
            for t in sides:
                m.put(s * 120, t * 120, 0, 18, 18, 220, "red")
        m.box(0, -150, 184, 260, 14, 14, "beam")
        for s in sides:
            m.put(s * 122, -150, 0, 14, 14, 190, "beam")
        # The gong hangs to the south.
        for i in range(6):
            m.box(0, -152, 100, 124, 16, 124 * 0.268, "gold", ry=i * pi / 6)
            m.box(0, -163, 100, 48, 8, 13, "lacquer", ry=i * pi / 6)
        for s in sides:
            m.box(s * 40, -152, 170, 4, 4, 30, "rope")
        m.eave(430, 430, 222, 90, "tile", True, 34, 40)
        for i in range(6):
            m.put(0, 0, 268 + i * 22, 260 * (1 - i / 6) ** 1.2 + 16, 260 * (1 - i / 6) ** 1.2 + 16, 24, "tile" if i % 2 else "edge")
        m.put(0, 0, 396, 18, 18, 46, "gold")
    # A ladder up the front.
    for s in sides:
        m.beam((s * 24, -230, 0), (s * 24, -128, H), 8, "deck")
    for i in range(17):
        t = (i + 0.7) / 17
        m.box(0, -230 + 102 * t, H * t, 50, 8, 7, "deck")
    lantern(m, -90, -190, H - 40)
    lantern(m, 90, -190, H - 40)
    m.light(0, -200, H + 40, "ff9a5a")
    m.door = (0, -260)
    return m


def wall():
    m = Kai("Wall", 800, 190)
    m.ishigaki(800, 190, 140, 0.16, (0,), 100)
    m.put(0, 0, 0, 800, 150, 140, "stone")
    m.put(0, 0, 138, 800, 96, 190, "plaster")
    m.box(0, 0, 150, 800, 108, 18, "beam")
    for i in range(5):
        m.box((i - 2) * 200, -50, 234, 16, 14, 170, "beam")
    for i in range(4):
        x = (i - 1.5) * 200
        if i % 2:
            m.box(x, -48, 240, 44, 8, 44, "ink", ry=pi / 4)
        else:
            m.box(x, -48, 240, 30, 8, 60, "ink")
    for k, (d, c) in enumerate(((190, "tile"), (140, "edge"), (90, "tile"), (44, "dark"))):
        m.box(0, 0, 336 + k * 17, 800 + k * 0.2, d, 19, c)
    for i in range(20):
        for s in sides:
            m.beam(((i - 9.5) * 40, s * 96, 346), ((i - 9.5) * 40, s * 14, 398), 7, "dark")
    m.block(0, 0, 800, 190, 400)
    return m


def wall_tower():
    m = Kai("WallTower", 600, 600)
    m.ishigaki(560, 560, 230, 0.2)
    with m.at(0, 0, 228):
        m.tier(420, 420, 200, 0, front=3, side=3)
        m.eave(600, 600, 204, 105, "tile", False, 34, 46)
        m.tier(330, 330, 130, 248, front=3, side=3, lit=False)
        m.gable(480, 470, 378, 160, "tile", "plaster", True, 34)
    m.block(0, 0, 560, 560, 700)
    return m


def gate():
    """The town gate behind its torii."""
    m = Kai("Gate", 1300, 760)
    for s in sides:
        with m.at(s * 430, 60):
            m.ishigaki(400, 420, 230, 0.12, (0, 3 if s > 0 else 1, 1 if s > 0 else 3), 96)
            m.block(0, 0, 400, 420, 600)
        m.put(s * 222, 60, 0, 34, 300, 330, "beam")
        m.box(s * 212, -200, 150, 16, 190, 290, "cedar", rz=s * 0.12)
        for z in (60, 150, 240):
            m.box(s * 204, -200, z, 10, 180, 12, "gold", rz=s * 0.12)
        m.block(s * 226, -200, 30, 190, 290)
    m.box(0, 60, 344, 1180, 380, 34, "beam")
    with m.at(0, 60, 360):
        m.tier(1000, 300, 200, 0, front=7, side=2, grid=True)
        m.eave(1240, 540, 204, 125, "tile", True, 38, 50)
        m.gable(1080, 420, 254, 200, "tile", "plaster", True, 38)
        m.box(0, -172, 100, 210, 14, 100, "ink")
        m.box(0, -180, 100, 194, 8, 84, "blue")
        m.bitmap(0, -186, 100, REED, 7, {"#": "rice"}, 6)
        m.lamps(0, -206, 176, 900, 6)
    m.torii(0, -330, 500, 470, 40)
    m.tiles(0, 0, 8, 390, 740, 10, "cap", 78)
    m.light(0, -200, 260, "ff9a5a")
    m.door = (0, 0)
    return m


def well():
    m = Kai("Well", 300, 300)
    m.tiles(0, 0, 9, 280, 280, 9, "cap", 70)
    for f in range(4):
        with m.at(0, 0, 0, f * 90):
            for k in range(4):
                m.box(0, -62, 20 + k * 20, 150, 16, 18, "cedar" if k % 2 else "deck")
    m.put(0, 0, 9, 112, 112, 50, "sea")
    m.block(0, 0, 150, 150, 90)
    for s in sides:
        m.put(s * 84, 0, 0, 14, 14, 220, "beam")
    m.box(0, 0, 200, 190, 12, 12, "beam")
    m.gable(230, 180, 216, 64, "greytile", "cedar", rib=30, ends=False)
    m.drum(0, 0, 150, 15, 22, "deck", 8)
    m.box(0, 0, 184, 3, 3, 30, "rope")
    m.drum(-104, -96, 9, 20, 30, "deck", 8)
    m.drum(-104, -96, 34, 16, 6, "sea", 8)
    m.reeds(116, -100, 9, 6, 18, 70)
    return m


def stall(name, source):
    m = Kai(name, 290, 220)
    m.take(source, 23, 0)
    m.block(0, 0, 230, 90, 100)
    m.light(0, -40, 170, "ff9a5a")
    return m


def lamp():
    m = Kai("Lamp", 70, 50)
    m.take("StreetLamp")
    m.light(0, 0, 215, "ff9a5a")
    m.block(0, 0, 40, 40, 240)
    return m


def fence():
    m = Kai("Fence", 400, 30)
    rail(m, 0, 0, 0, 390)
    for i in range(12):
        m.put((i - 5.5) * 33, 3, 8, 13, 6, 56, "reed" if i % 2 else "reeddark")
    m.block(0, 0, 400, 26, 100)
    return m


def prop0():
    m = Kai("Prop0", 160, 280)
    m.take("Handcart")
    m.block(0, 10, 120, 230, 100)
    return m


def prop1():
    m = Kai("Prop1", 130, 260)
    m.take("Rickshaw", 0, 30)
    m.block(0, 40, 116, 190, 150)
    return m


def prop2():
    """Bamboo, a lantern and a stone."""
    m = Kai("Prop2", 260, 160)
    m.take("BambooPlanter", -50, 30)
    m.take("StoneLantern", 70, -10)
    m.box(110, 46, 18, 56, 44, 40, "basalt", rz=0.4)
    m.box(20, -44, 10, 44, 34, 22, "basalt", rz=-0.3)
    m.reeds(-100, -30, 0, 8, 24, 70)
    m.block(-45, 30, 140, 50, 110)
    m.block(85, 10, 90, 80, 90)
    m.light(70, -20, 70, "ff9a5a")
    return m


def prop3():
    """Sake casks stacked for the assembly."""
    m = Kai("Prop3", 300, 160)
    for k in range(3):
        for i in range(3 - k):
            x = (i - (2 - k) / 2) * 66
            m.barrel(x, 20, k * 58, 31, 57, "rice", "reed")
            m.box(x, -12, k * 58 + 29, 36, 4, 30, ("red", "blue", "ink")[(i + k) % 3])
            m.box(x, -15, k * 58 + 29, 13, 4, 13, "rice", ry=pi / 4)
    m.take("WoodenCrate", 128, -20, 0, 20)
    m.sack(-124, -40, 0, 1.1, "rice", 14, "blue")
    m.block(0, 20, 200, 66, 170)
    m.block(128, -20, 90, 90, 80)
    return m


def prop4():
    """A reed punt on trestles, with the pupils' poles."""
    m = Kai("Prop4", 460, 200)
    for x in (-120, 120):
        m.put(x, 0, 0, 16, 110, 36, "beam")
    m.punt(0, 0, 34, 440)
    m.solid.clear()
    for i in range(4):
        m.beam((-170 + i * 14, 74, 0), (-130 + i * 16, 58, 250 + i * 14), 6, "reed")
    m.reeds(170, 70, 0, 9, 26, 90)
    m.block(0, 10, 420, 130, 110)
    return m


def prop5():
    """Nets, floats and salt fish on a drying frame."""
    m = Kai("Prop5", 340, 150)
    for s in sides:
        m.put(s * 150, 0, 0, 12, 12, 210, "cedar")
        m.beam((s * 150, -50, 0), (s * 150, 0, 120), 9, "cedar")
    m.box(0, 0, 204, 330, 9, 9, "cedar")
    m.box(0, 0, 130, 310, 7, 7, "cedar")
    for i in range(8):
        m.box(-130 + i * 37, -3, 168, 15, 7, 58, "fish" if i % 3 else "clay")
        m.box(-130 + i * 37, -3, 137, 23, 6, 9, "fish")
    for i in range(10):
        m.box(-135 + i * 30, 2, 70, 3, 3, 112, "rope")
    for i in range(5):
        m.box(0, 2, 24 + i * 24, 290, 3, 3, "rope")
    for i in range(3):
        m.drum(-90 + i * 34, -44, 0, 13, 24, ("jade", "blue", "jade")[i], 8)
    m.basket(110, -40, 0, 28, 30, "fish")
    m.block(0, -10, 330, 70, 200)
    return m


def dock():
    m = Kai("Dock", 400, 800)
    m.boards(0, 0, 120, 396, 800, 16, "deck", 34, "x")
    for s in sides:
        m.box(s * 188, 0, 96, 20, 800, 28, "beam")
        for y in (-340, -115, 115, 340):
            m.put(s * 160, y, -270, 28, 28, 384, "cedar")
            m.beam((s * 160, y, -120), (s * 60, y, 92), 14, "beam")
        for y in (-340, 0, 340):
            m.put(s * 184, y, 100, 18, 18, 86, "cedar")
            m.put(s * 184, y, 186, 24, 24, 7, "beam")
            m.box(s * 184, y, 150, 24, 24, 14, "rope")
    for y in (-340, 340):
        m.box(0, y, 88, 380, 22, 24, "beam")
    m.punt(-275, -180, -14, 380, 90)
    m.solid.clear()
    for i, (x, z) in enumerate(((-120, 120), (-60, 120), (-90, 176))):
        m.barrel(x, 320, z, 28, 56, "rice", "reed")
    m.take("WoodenCrate", 110, 320, 120)
    m.sack(110, 240, 120, 1.1, "rice", 20, "blue")
    m.put(172, -384, 120, 12, 12, 150, "beam")
    lantern(m, 146, -384, 226)
    m.box(160, -384, 262, 50, 7, 7, "beam")
    m.light(140, -384, 220, "ff9a5a")
    m.block(0, 0, 400, 800, 40, 80)
    m.block(-90, 320, 130, 64, 110, 120)
    m.block(110, 290, 90, 170, 80, 120)
    return m


def bridge():
    """A flat red bridge wide enough for two carts."""
    m = Kai("Bridge", 1000, 500)
    m.boards(0, 0, 0, 1000, 470, 14, "deck", 40, "y")
    for y in (-200, 0, 200):
        m.box(0, y, -32, 1000, 26, 36, "beam")
    for x in (-440, -150, 150, 440):
        for y in (-190, 0, 190):
            m.put(x, y, -400, 34, 34, 356, "cedar")
        m.box(x, 0, -66, 40, 500, 32, "beam")
        m.box(x, 0, -210, 22, 440, 24, "beam")
        m.put(x, 0, -400, 90, 490, 90, "stone")
    for s in sides:
        m.box(0, s * 240, -6, 1000, 20, 30, "red")
        for t, k in ((36, 9), (70, 13)):
            m.box(0, s * 236, t, 1000, 13, k, "red")
        for i in range(9):
            x = (i - 4) * 120
            m.put(x, s * 236, 0, 20, 20, 88, "red")
            if i % 2 == 0:
                m.drum(x, s * 236, 88, 13, 9, "gold", 8)
                m.drum(x, s * 236, 97, 9, 12, "gold", 8)
        m.block(0, s * 236, 1000, 30, 110)
    for x in (-480, 480):
        m.put(x, -236, 88, 9, 9, 60, "beam")
        lantern(m, x, -236, 166)
        m.light(x, -250, 160, "ff9a5a")
    m.block(0, 0, 1000, 500, 80, -80)
    return m


# Rooms ------------------------------------------------------------------------------------------------


def room_house():
    m = KaiRoom("RoomHouse")
    w, d = 640, 560
    m.shell(w, d, "tiles", 96)
    m.mats(w, d)
    m.alcove(-60, d)
    m.shoji(100, d, 130)
    m.rug(-40, 10, 1, 260, 210, ["blue", "rice", "blue"])
    m.table(-40, 10, 150, 90, 40, seats="cushion")
    m.futon(240, 120, 0, "blue")
    m.spot("bed", 150, 110, 90)
    m.chest(-270, 60, 90)
    m.shelf(-250, 256, 120, ["bowl", "jar", "book", "scroll"])
    # The sunken hearth.
    m.put(210, -150, 0, 120, 120, 8, "beam")
    m.put(210, -150, 3, 92, 92, 8, "gravel")
    m.put(210, -150, 8, 34, 34, 6, "ember")
    m.box(210, -150, 120, 5, 5, 150, "beam")
    m.drum(210, -150, 30, 20, 24, "ink", 8)
    m.block(210, -150, 120, 120, 40)
    m.light(200, -150, 60, "ff9a5a")
    m.spot("guest", 95, -130, 80)
    m.jar(-290, -220, 0, 20, 50, "blue")
    m.reeds(-290, -220, 40, 6, 10, 80)
    m.block(-285, -215, 50, 50, 70)
    lantern(m, -40, 10, 200)
    return m


def room_shop():
    m = KaiRoom("RoomShop")
    w, d = 760, 580
    m.shell(w, d, "boards")
    k = round(w / 190)
    for i in range(k + 1):
        m.box((i / k - 0.5) * (w - 14), d / 2 - 3, 105, 14, 10, 210, "beam")
    noren(m, 250, d / 2 - 12, 206, 170, 130, "ab2222", "市")
    m.counter(-40, 60, 400, 64)
    for i, c in enumerate(("blue", "plum", "red", "gold")):
        m.beam((-200 + i * 40, 36, 108), (-200 + i * 40, 86, 108), 24, c)
    m.take("RedCase", 20, 60, 96)
    m.take("BlueCase", 94, 60, 96)
    m.shelf(-240, 268, 230, ["bolt", "jar", "bolt", "bowl"])
    m.shelf(30, 268, 230, ["scroll", "bowl", "jar", "bolt"])
    m.spot("keeper", -40, 155, 180)
    m.spot("guest", -40, -60, 0)
    for i in range(3):
        m.barrel(320, 60 - i * 78, 0, 32, 58, "rice", "reed", None if i else "rice")
        m.box(286, 60 - i * 78, 30, 4, 34, 28, "red" if i % 2 else "ink")
    m.block(320, -18, 72, 230, 70)
    for i in range(3):
        m.sack(-330 + i * 70, -230, 0, 1.2, "rice", i * 8, "blue")
    m.block(-262, -230, 220, 60, 60)
    m.basket(-330, -60, 0, 34, 30, "fruit")
    m.basket(-330, 20, 0, 34, 30, "leaf")
    m.block(-330, -20, 72, 150, 40)
    m.chest(200, -235, 180, spot=False)
    lantern(m, -40, -20, 200)
    lantern(m, 220, 40, 200)
    m.light(-40, -20, 170, "ffb066")
    return m


def room_inn():
    m = KaiRoom("RoomInn")
    w, d = 1080, 800
    m.shell(w, d, "tiles", 98)
    m.mats(w, d)
    m.counter(-340, 210, 290, 64)
    for i in range(4):
        m.barrel(-470 + i * 72, 352, 0, 31, 58, "rice", "reed")
        m.box(-470 + i * 72, 319, 30, 30, 3, 26, ("red", "ink", "blue", "red")[i])
    m.block(-362, 352, 290, 66, 70)
    m.spot("keeper", -330, 275, 180)
    m.spot("guest", -340, 110, 0)
    m.alcove(-90, d, 190)
    m.shoji(100, d, 150)
    m.rug(-110, 40, 1, 230, 190, ["blue", "rice", "blue"])
    m.table(-110, 40, 170, 90, 40, seats="cushion")
    m.table(-360, -150, 170, 90, 40, seats="cushion")
    m.table(-90, -210, 170, 90, 40, seats="cushion")
    # Three sleeping places behind painted screens.
    for i, y in enumerate((250, 0, -250)):
        m.futon(420, y, 90, ("blue", "plum", "red")[i])
        m.spot("bed", 280, y, 90)
        if i:
            m.put(420, y + 124, 0, 220, 9, 126, "beam")
            for j in range(3):
                m.box(420 + (j - 1) * 72, y + 119, 66, 64, 7, 108, "rice")
                m.box(420 + (j - 1) * 72, y + 114, 40, 40, 5, 34 + j * 8, "pine" if i > 1 else "sea")
            m.block(420, y + 124, 220, 14, 126)
    m.take("ShortBamboo", -480, -330)
    m.take("TallBamboo", -440, -350)
    m.block(-460, -340, 110, 60, 120)
    for x, y in ((-110, 40), (-360, -150), (-90, -210)):
        lantern(m, x, y, 200)
    m.light(-200, -80, 170, "ffb066")
    return m


def room_hall():
    m = KaiRoom("RoomHall")
    w, d = 1400, 980
    m.shell(w, d, "boards")
    k = 7
    for i in range(k + 1):
        m.box((i / k - 0.5) * (w - 14), d / 2 - 3, 105, 16, 10, 210, "beam")
    m.box(0, d / 2 - 4, 180, w, 12, 14, "beam")
    # The practice floor is matted; the rest is bare board.
    m.put(0, -60, 0, 560, 620, 3, "hem")
    for i in range(4):
        for j in range(3):
            m.put((i - 1.5) * 136, -60 + (j - 1) * 202, 1, 130, 196, 5, "tatami")
    with m.at(0, d / 2 - 6):
        m.box(0, -6, 128, 220, 12, 150, "blue")
        m.box(0, -4, 128, 236, 10, 166, "gold")
        m.bitmap(0, -14, 128, REED, 12, {"#": "rice"}, 6)
        for s in sides:
            m.banner(s * 220, -10, 214, 104, 166, "rice", "blue", REED, 9, {"#": "blue"})
    m.put(0, 330, 0, 260, 90, 54, "beam")
    m.box(0, 330, 58, 280, 104, 9, "cedar")
    m.box(-60, 326, 63, 70, 48, 3, "rice", rz=0.12)
    m.drum(80, 330, 62, 12, 16, "ink", 8)
    m.beam((80, 330, 70), (92, 326, 100), 4, "reed")
    m.block(0, 330, 280, 104, 84)
    m.spot("master", 0, 425, 180)
    m.spot("envoy", 0, 215, 0)
    m.board(-430, 458, 0, 220)
    m.spot("keeper", -300, 380, 180)
    for s in sides:
        for y in (-190, 30, 340):
            m.put(s * 520, y, 0, 40, 40, 14, "stone")
            m.put(s * 520, y, 14, 28, 28, 200, "red")
            m.block(s * 520, y, 40, 40, 214)
        m.dummy(s * 400, 130, -s * 90)
        m.table(s * 410, -330, 190, 90, 40, seats="cushion")
        lantern(m, s * 410, -330, 200)
        lantern(m, s * 180, 210, 200)
    m.rack(-655, -60, 260, 90, 8, "steel")
    # The school's poles and a hull being ribbed.
    with m.at(640, -60, 0, 90):
        m.punt(0, 0, 30, 340, 0, False)
        for x in (-90, 90):
            m.put(x, 0, 0, 14, 100, 34, "beam")
        m.block(0, 0, 330, 100, 90)
    m.chest(600, 450, 0)
    m.spot("guest", 330, -110, -60)
    m.light(0, 100, 190, "ffb066")
    m.light(0, -300, 190, "ffb066")
    return m


def room_court():
    m = KaiRoom("RoomCourt")
    w, d = 1600, 1160
    m.shell(w, d, "tiles", 100, 200)
    m.mats(w, d, 114)
    m.put(0, 440, 0, 840, 270, 20, "cedar")
    m.put(0, 460, 20, 760, 230, 16, "ink")
    for i in range(6):
        m.put((i - 2.5) * 122, 460, 34, 117, 220, 4, "tatami")
    m.block(0, 440, 840, 270, 38)
    # A gold screen of cranes over water behind the speaker.
    for i in range(6):
        m.box((i - 2.5) * 106, d / 2 - 14 - (i % 2) * 8, 130, 102, 7, 180, "gold", rz=(i % 2 - 0.5) * 0.16)
        m.box((i - 2.5) * 106, d / 2 - 24 - (i % 2) * 8, 62, 96, 5, 40 + (i * 17) % 30, "sea")
    for x, z in ((-210, 150), (-60, 176), (170, 156)):
        m.box(x, d / 2 - 34, z, 54, 5, 13, "rice", ry=0.3)
        m.box(x + 26, d / 2 - 34, z + 12, 36, 5, 9, "rice", ry=-0.5)
        m.box(x - 30, d / 2 - 34, z + 6, 16, 5, 6, "ink")
    with m.at(0, 480, 38):
        m.put(0, 0, 0, 170, 130, 14, "red")
        m.put(0, 0, 14, 110, 90, 12, "gold")
        m.put(0, 54, 0, 120, 12, 80, "ink")
        m.block(0, 20, 170, 100, 60)
        for s in sides:
            m.put(s * 150, 0, 0, 12, 12, 120, "beam")
            lantern(m, s * 150, 0, 148)
    m.spot("master", 0, 265, 180)
    m.spot("envoy", 0, 140, 0)
    m.rug(0, -150, 1, 320, 620, ["red", "gold", "lacquer"])
    for s in sides:
        for y in (-400, -60, 280):
            m.put(s * 500, y, 0, 58, 58, 20, "stone")
            m.drum(s * 500, y, 20, 24, 170, "red", 10)
            m.put(s * 500, y, 190, 70, 70, 26, "lacquer")
            m.box(s * 500, y, 184, 74, 74, 7, "gold")
            m.block(s * 500, y, 60, 60, 220)
        # The wards sit in two facing rows on cushions, each with its own colour.
        for i in range(5):
            y = -380 + i * 122
            m.put(s * 300, y, 0, 84, 84, 14, ("blue", "plum", "red", "jade", "gold")[i])
            m.put(s * 300, y, 14, 24, 24, 4, "rice")
            m.block(s * 300, y, 80, 80, 14)
        for x in (560, 712):
            screen(m, s * x, d / 2 - 4, 90, 128, 160, grid=True)
        m.banner(s * 410, d / 2 - 22, 214, 100, 170, "blue", "gold", WAVE, 9, {"#": "rice"})
        m.seat(s * 752, -220, -s * 90, "bench", 260, "blue")
        m.seat(s * 752, 110, -s * 90, "bench", 260, "red")
        m.spot("guest", s * 210, -140, -s * 90)
        m.jar(s * 730, -500, 0, 34, 70, "blue")
        m.maple(s * 730, -500, 50, 150, 0.6)
        m.block(s * 730, -500, 80, 80, 100)
        lantern(m, s * 400, -230, 206)
        lantern(m, s * 400, 110, 206)
    m.table(-640, 420, 150, 80, 40, seats=None)
    m.box(-640, 420, 46, 80, 50, 3, "rice")
    m.spot("keeper", -640, 330, 0)
    m.light(0, 280, 190, "ffb066")
    m.light(0, -250, 190, "ffb066")
    return m


pieces = [house0(), house1(), house2(), house3(), house4(), shop0(), shop1(), shop2(), inn(), hall(), court(), landmark(), tower(),
          wall(), wall_tower(), gate(), well(), stall("Stall0", "RiceStall"), stall("Stall1", "NoodleStall"), lamp(), fence(), prop0(),
          prop1(), prop2(), prop3(), prop4(), prop5(), dock(), bridge(), room_house(), room_shop(), room_inn(), room_hall(), room_court()]

if __name__ == "__main__":
    run("Kai", pieces, "a99c86")
