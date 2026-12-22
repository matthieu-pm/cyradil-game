"""Nai Commons: raised halls under sweeping saddle roofs, rice barns and glass arbours, after Toraja and Toba.

blender -b --factory-startup --python-exit-code 1 -P Art/World/nai.py -- --sheet
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit_east import Asset, Room, run, sides

BELL = ["....###....", "o..#####..o", ".o.#####.o.", "o..#####..o", ".o.#####.o.", "..#######..", ".....o....."]
SPIRAL = ["#####.", "....#.", "###.#.", "#.#.#.", "#...#.", "#####."]
SUN = ["..#..#..", "#..##..#", "..####..", ".##oo##.", ".##oo##.", "..####..", "#..##..#", "..#..#.."]


class Nai(Asset):
    paint = {
        "bamboo": "7d5b45 87644b 71513d 8f6d52 7a5a48",
        "sedge": "3c3335 45393a 352d30 4c4040",
        "russet": "9a4a33 a4533a 8d422e ad5c40",
        "moss": "66793f 5a6d39 748747",
        "ebon": "2a2022 32272a",
        "blood": "a2352a ad3d30",
        "yolk": "e2a93c ebb54a",
        "bone": "f0e6d2 e7dbc3",
        "post": "5b3b2c 65432f 523527",
        "deck": "a37449 97693f ad7e52",
        "cane": "c4a25c b8954f cfae69",
        "canedark": "8f7440 83693a",
        "quartz": "cfc9dc bfb8d0 ddd8e6 b1aac6",
        "pane": "8fd3dc a6e0e2 7cc3d6 b9a7e0 9adfc8 c6b8ea",
        "paneblue": "7cc3d6 8fd3dc",
        "paneviolet": "a994d8 b9a7e0",
        "lead": "4a4358 554d64",
        "violet": "5c4591 66509d",
        "cyan": "58c3d2",
        "rice": "e6d08a dcc478",
        "bark": "6c5242 755a48 624a3c",
        "canopy": "3f7a4c 4c8a55 5b9a5d 386c46",
        "stonegrey": "8d8a93 9a97a0 807d88",
    }

    # Roofs ----------------------------------------------------------------------------------------

    def saddle(self, w, eave, ridge, rise, lift, color="bamboo", trim="blood", n=14, front=True, back=True, moss=0.1, pinch=0.2,
               thick=13, art=True):
        """A saddle roof with its ridge along Y and its eaves at z 0. The ridge outruns the eaves and sweeps up at both ends."""
        fs = (0, 0.28, 0.62, 1)

        def spot(t, f, s=1):
            bow = abs(t) ** 2.3
            return (s * w / 2 * f * (1 - pinch * bow), t * (ridge / 2 + (eave - ridge) / 2 * f ** 0.8),
                    rise * (1 - f) ** 1.35 + lift * bow * (1 - 0.6 * f))

        for i in range(n):
            t0, t1 = i / n * 2 - 1, (i + 1) / n * 2 - 1
            for f0, f1 in zip(fs, fs[1:]):
                for s in sides:
                    a, b = spot((t0 + t1) / 2, f0, s), spot((t0 + t1) / 2, f1, s)
                    p, q = spot(t0, (f0 + f1) / 2, s), spot(t1, (f0 + f1) / 2, s)
                    tint = "moss" if self.rng.random() < moss else color
                    self.patch(a, b, [v - u for u, v in zip(p, q)], thick, tint, 4, (i + round(f0 * 5)) % 3 * 1.6)
            self.beam(*((0, y, z + 10) for _, y, z in (spot(t0, 0), spot(t1, 0))), 34, "ebon", 36)
        for i in range(0, n, 2):
            for s in sides:
                a, b = spot(i / n * 2 - 1, 1, s), spot((i + 2) / n * 2 - 1, 1, s)
                self.beam((a[0], a[1], a[2] - 6), (b[0], b[1], b[2] - 6), 13, trim)
        rows = 8
        for t, show in ((-1, front), (1, back)):
            if not show:
                continue
            for s in sides:
                for f0, f1 in zip(fs, fs[1:]):
                    a, b = spot(t, f0, s), spot(t, f1, s)
                    self.beam((a[0], a[1] + t * 5, a[2] + 5), (b[0], b[1] + t * 5, b[2] + 5), 24, trim, 15)
            shade = ["ebon", "blood", "ebon", "yolk", "ebon", "blood", "bone", "ebon"]
            for j in range(rows):
                f0, f1 = 1 - j / rows, 1 - (j + 1) / rows
                a, b = spot(t, f0), spot(t, max(f1, 0.02))
                wide = a[0] + b[0]
                self.box(0, (a[1] + b[1]) / 2 - t * 14, (a[2] + b[2]) / 2, max(wide, 10), 14, b[2] - a[2] + 2,
                         shade[j % 8] if t < 0 else "ebon")
                if art and t < 0 and j < rows - 2:
                    k = max(1, round(wide / 95))
                    for i in range(k):
                        self.box(((i + 0.5) / k - 0.5) * wide * 0.9, (a[1] + b[1]) / 2 - t * 14 - 8, (a[2] + b[2]) / 2,
                                 min(30, wide / k * 0.6), 6, min(30, (b[2] - a[2]) * 0.6),
                                 ["yolk", "bone", "blood"][(j + i) % 3], ry=pi / 4)
        return spot(-1, 0)

    def horns(self, x, y, z, s=1.0):
        """A pair of buffalo horns."""
        self.box(x, y, z, 26 * s, 13 * s, 18 * s, "bone")
        for t in sides:
            self.beam((x + t * 10 * s, y, z), (x + t * 48 * s, y, z + 4 * s), 12 * s, "bone")
            self.beam((x + t * 46 * s, y, z + 2 * s), (x + t * 62 * s, y, z + 34 * s), 9 * s, "ebon")

    def crown_post(self, y, top, count, foot=0):
        """The post that carries the front of the ridge, hung with horns."""
        self.put(0, y, foot, 22, 22, top - foot, "post")
        self.put(0, y, foot, 32, 32, 34, "stonegrey")
        for i in range(count):
            self.horns(0, y - 14, foot + 120 + i * 46, 1.1 - i * 0.05)

    def bull(self, x, y, z, s=1.0):
        """The carved buffalo head over a door."""
        self.box(x, y - 12 * s, z, 30 * s, 26 * s, 34 * s, "ebon")
        self.box(x, y - 26 * s, z - 14 * s, 20 * s, 22 * s, 22 * s, "ebon")
        self.box(x, y - 38 * s, z - 16 * s, 16 * s, 4 * s, 10 * s, "bone")
        for t in sides:
            self.box(x + t * 11 * s, y - 26 * s, z + 5 * s, 6 * s, 4 * s, 6 * s, "bone")
        self.horns(x, y - 8 * s, z + 22 * s, s)

    # Bodies ---------------------------------------------------------------------------------------

    def carve(self, w, h, z, cols=6, rows=3, ground="ebon"):
        """Carved and painted panels on the wall at y 0."""
        self.box(0, 0, z + h / 2, w, 8, h, ground)
        for j in range(rows + 1):
            self.box(0, -4, z + j * h / rows, w + 4, 8, 6, "blood" if j % rows else "yolk")
        for i in range(cols):
            for j in range(rows):
                x, k = ((i + 0.5) / cols - 0.5) * w, z + (j + 0.5) * h / rows
                s = min(w / cols, h / rows)
                kind = (i + 2 * j) % 3
                if kind == 0:
                    self.box(x, -5, k, s * 0.5, 5, s * 0.5, "yolk", ry=pi / 4)
                    self.box(x, -7, k, s * 0.24, 5, s * 0.24, "blood", ry=pi / 4)
                elif kind == 1:
                    self.box(x, -5, k, s * 0.62, 5, s * 0.62, "blood")
                    self.box(x, -7, k, s * 0.34, 5, s * 0.34, "bone")
                else:
                    self.box(x, -5, k, s * 0.7, 5, s * 0.14, "bone")
                    self.box(x, -5, k, s * 0.14, 5, s * 0.7, "bone")
                    self.box(x, -7, k, s * 0.26, 5, s * 0.26, "yolk")

    def pane(self, x, z, w, h, lit=False, color="paneblue"):
        """A leaded window on the wall at y 0."""
        self.box(x, -4, z, w, 6, h, "sky" if lit else color)
        for s in sides:
            self.box(x + s * (w / 2 + 4), -7, z, 8, 10, h + 14, "yolk")
        self.box(x, -7, z + h / 2 + 4, w + 16, 10, 8, "yolk")
        self.box(x, -9, z - h / 2 - 4, w + 20, 16, 8, "yolk")
        self.box(x, -8, z, 4, 4, h, "lead")
        self.box(x, -8, z, w, 4, 4, "lead")

    def portal(self, x, z, w=96, h=170):
        for s in sides:
            self.box(x + s * w / 4, -6, z + h / 2, w / 2 - 2, 6, h, "post")
            for t in (0.3, 0.72):
                self.box(x + s * w / 4, -10, z + h * t, w / 2 - 16, 4, h * 0.3, "blood")
                self.box(x + s * w / 4, -12, z + h * t, 14, 4, 14, "yolk", ry=pi / 4)
            self.box(x + s * (w / 2 + 8), -9, z + h / 2, 16, 18, h + 8, "blood")
        self.box(x, -9, z + h + 10, w + 50, 20, 18, "blood")
        self.box(x, -11, z + h + 24, w + 66, 24, 10, "yolk")

    def piles(self, w, l, h, nx=3, ny=4, color="post"):
        """The open post floor under a raised house, tied both ways."""
        for i in range(nx):
            for j in range(ny):
                x, y = (i / (nx - 1) - 0.5) * (w - 30), (j / (ny - 1) - 0.5) * (l - 30)
                self.put(x, y, 0, 44, 44, 14, "stonegrey")
                self.put(x, y, 10, 25, 25, h - 10, color)
        for t in (0.42, 0.86):
            for j in range(ny):
                self.box(0, (j / (ny - 1) - 0.5) * (l - 30), h * t, w + 26, 13, 17, color)
            for i in range(nx):
                self.box((i / (nx - 1) - 0.5) * (w - 30), 0, h * t + 9, 13, l + 26, 17, color)

    def body(self, w, l, z, h, cols=5, rows=3, windows=1, sidecols=6):
        """The carved box of a house, standing on z."""
        self.put(0, 0, z, w + 40, l + 40, 14, "deck")
        self.put(0, 0, z + 14, w - 6, l - 6, h - 14, "post")
        for f in range(4):
            with self.face(f, w, l, z + 14):
                span = w if f % 2 == 0 else l
                if f == 2:
                    self.box(0, 0, h / 2, span, 6, h - 16, "post")
                    self.box(0, -4, h * 0.7, span, 6, 14, "blood")
                    continue
                self.carve(span, h - 14, 0, cols if f == 0 else sidecols, rows)
                for i in range(windows if f else 0):
                    x = ((i + 0.5) / windows - 0.5) * span
                    self.pane(x, h * 0.55, 56, 70, i % 2 == 0)
                for s in sides:
                    self.box(s * span / 2, -3, h / 2, 18, 18, h, "blood")

    def flight(self, y, z, w=110, out=0.75, rail=True):
        """A timber stair going down to the south from a floor at z. Returns the y of its foot."""
        n = max(3, round(z / 26))
        run_ = z * out
        for s in sides:
            self.beam((s * w / 2, y, z - 6), (s * w / 2, y - run_, 4), 10, "post", 14)
            if rail:
                self.beam((s * w / 2, y, z + 74), (s * w / 2, y - run_, 84), 8, "blood", 9)
                for t in (0.04, 0.96):
                    self.put(s * w / 2, y - run_ * t, z * (1 - t), 13, 13, 92, "blood")
                    self.put(s * w / 2, y - run_ * t, z * (1 - t) + 92, 18, 18, 10, "yolk")
        for i in range(n):
            t = (i + 0.5) / n
            self.box(0, y - run_ * t, z * (1 - t), w, run_ / n + 7, 8, "deck")
        self.block(0, y - run_ / 2, w + 20, run_, z)
        return y - run_

    def railing(self, x, y, w, z, turn=0, h=70):
        with self.at(x, y, z, turn):
            for t in (0.45, 1):
                self.box(0, 0, h * t, w, 8, 8, "blood")
            n = max(2, round(w / 60)) + 1
            for i in range(n):
                self.put((i / (n - 1) - 0.5) * w, 0, 0, 10, 10, h + 6, "post")

    # Glass ----------------------------------------------------------------------------------------

    def arbour(self, x, y, w, l, h, n=4, turn=0, colors=("paneblue", "paneviolet", "pane"), ends=True, glow=0.18, z=0):
        """A pointed glass tunnel along Y in a dark frame."""
        shape = [(1, 0), (1, 0.44), (0.86, 0.7), (0.52, 0.9), (0, 1.0)]
        with self.at(x, y, z, turn):
            for i in range(n):
                v = ((i + 0.5) / n - 0.5) * l
                for k, (a, b) in enumerate(zip(shape, shape[1:])):
                    for s in sides:
                        c = "sky" if self.rng.random() < glow else colors[(i + k) % len(colors)]
                        self.beam((s * a[0] * w / 2, v, a[1] * h), (s * b[0] * w / 2, v, b[1] * h), 5, c, l / n - 7)
            for i in range(n + 1):
                v = (i / n - 0.5) * l
                for a, b in zip(shape, shape[1:]):
                    for s in sides:
                        self.beam((s * a[0] * w / 2, v, a[1] * h), (s * b[0] * w / 2, v, b[1] * h), 11, "lead")
            for a in shape[1:]:
                for s in sides if a[0] else (1,):
                    self.box(s * a[0] * w / 2, 0, a[1] * h, 10, l + 8, 10, "lead")
            for s in sides:
                self.put(s * w / 2, 0, 0, 22, l + 14, 26, "quartz")
            if ends:
                self.box(0, l / 2, h * 0.38, w - 8, 5, h * 0.76, "paneviolet")
            self.box(0, -l / 2, h + 14, 14, 14, 34, "yolk")

    def bell(self, x, y, z, s=1.0, color="brass"):
        """A bell hanging from z."""
        self.box(x, y, z - 5 * s, 6 * s, 6 * s, 10 * s, "iron")
        for f, t, g in ((0.55, 10, 10), (0.8, 20, 14), (0.9, 34, 12), (1.15, 46, 7)):
            self.drum(x, y, z - (t + g) * s, 17 * f * s, (g + 1) * s, color, 8)
        self.box(x, y, z - 58 * s, 7 * s, 7 * s, 10 * s, "iron")

    def chimes(self, x, y, z, w, n=7, long=90, colors=("cyan", "paneviolet", "bone")):
        """Glass pipes hung from a bar at z."""
        self.box(x, y, z, w + 20, 9, 9, "post")
        for i in range(n):
            u = x + ((i + 0.5) / n - 0.5) * w
            k = long * (0.5 + 0.5 * abs(2 * (i + 0.5) / n - 1))
            self.box(u, y, z - 8 - k / 2, w / n * 0.45, w / n * 0.45, k, colors[i % len(colors)])

    def prism(self, x, y, z, s, color="sky", h=2.2):
        self.box(x, y, z + s * h / 2, s, s, s * h * 0.7, color, rz=pi / 4)
        self.box(x, y, z + s * h / 2, s * 0.6, s * 0.6, s * h, color, rz=pi / 4)

    def ear(self, x, y, z, r, turn=0, color="cyan"):
        """A glass listening horn opening to the south."""
        with self.at(x, y, z, turn):
            for i in range(4):
                f = (i + 1) / 4
                a = f ** 1.6 * r
                for k in range(4):
                    self.box(0, -i * r * 0.42, 0, 2 * a, r * 0.42, 2 * a * 0.414, color, ry=k * pi / 4)
            for k in range(4):
                self.box(0, -r * 1.5, 0, r * 2.12, r * 0.1, r * 0.878, "yolk", ry=k * pi / 4)
                self.box(0, -r * 1.56, 0, r * 1.7, r * 0.1, r * 0.7, "lead", ry=k * pi / 4)
            self.box(0, r * 0.4, 0, r * 0.3, r * 0.9, r * 0.3, "brass")

    def barn(self, x=0, y=0, turn=0, w=250, l=330, roof="bamboo", lift=95, plain=False):
        """A rice barn: six round legs with rat discs, a carved store and a deep saddle roof."""
        with self.at(x, y, 0, turn):
            for i in sides:
                for j in (-1, 0, 1):
                    self.put(i * w * 0.32, j * l * 0.34, 0, 40, 40, 12, "stonegrey")
                    self.drum(i * w * 0.32, j * l * 0.34, 10, 14, 150, "post", 6)
                    self.drum(i * w * 0.32, j * l * 0.34, 150, 27, 8, "deck", 8)
            self.boards(0, 0, 58, w * 0.86, l * 0.88, 12, "deck", 30)
            self.put(0, 0, 160, w * 0.8, l * 0.84, 16, "post")
            self.put(0, 0, 176, w * 0.72, l * 0.76, 110, "post")
            with self.at(0, -l * 0.38, 0):
                self.carve(w * 0.72, 108, 177, 4, 2)
                self.box(0, -9, 226, 44, 6, 54, "blood")
                self.box(0, -12, 226, 14, 6, 14, "yolk", ry=pi / 4)
            for s in sides:
                with self.at(s * w * 0.36, 0, 0, s * 90):
                    if plain:
                        self.box(0, 0, 230, l * 0.76, 8, 60, "blood")
                    else:
                        self.carve(l * 0.76, 108, 177, 5, 2)
            with self.at(0, 0, 286):
                self.saddle(w * 1.16, l * 1.0, l * 1.62, 190, lift, roof, n=8 if plain else 10, moss=0.12)
            self.block(0, 0, w * 0.86, l * 0.9, 330)

    def sheaf(self, x, y, z, s=1.0):
        self.put(x, y, z, 14 * s, 14 * s, 26 * s, "rice")
        self.put(x, y, z + 24 * s, 20 * s, 20 * s, 8 * s, "canedark")
        for k in range(3):
            self.box(x, y, z + 44 * s, 26 * s, 16 * s, 26 * s, "rice", ry=(k - 1) * 0.35, rz=k)


class NaiRoom(Room, Nai):
    looks = {"floor": "deck", "wall": "post", "trim": "blood", "top": "deck", "leg": "post", "cloth": "violet", "accent": "yolk"}

    def panels(self, w, d, windows=()):
        """Carved panels along the walls and tall leaded windows between them."""
        with self.at(0, d / 2, 0, 0):
            self.carve(w - 10, 78, 20, round(w / 82), 1)
            self.box(0, -3, 170, w, 8, 12, "blood")
            for i, x in enumerate(windows):
                self.pane(x, 154, 62, 86, i % 2 == 0, "paneviolet")
        for s in sides:
            with self.at(s * w / 2, 0, 0, -s * 90):
                self.carve(d - 10, 78, 20, round(d / 82), 1)
                self.box(0, -3, 170, d, 8, 12, "blood")
                for x in (-d / 4, d / 4):
                    self.pane(x, 154, 56, 80, True, "paneblue")


# Houses -----------------------------------------------------------------------------------------------


def house0():
    """A young family's house: one room, a russet roof and a loom in the shade below."""
    m = Nai("House0", 640, 940)
    with m.at(0, 90):
        m.piles(330, 520, 170, 3, 4)
        m.body(360, 560, 170, 210, 5, 3, 2)
        with m.at(0, 0, 392):
            m.saddle(590, 640, 960, 330, 150, "russet", moss=0.06)
        with m.face(0, 360, 560, 184):
            m.portal(0, 0, 90, 150)
        m.bull(0, -290, 372, 1.0)
        m.block(0, 0, 400, 600, 600)
        for s in sides:
            m.basket(s * 90, -210, 0, 30, 26, "rice" if s < 0 else "fruit")
    foot = m.flight(-210, 176, 104)
    m.door = (0, foot)
    for s in sides:
        m.sheaf(s * 110, foot + 60, 0, 1.3)
    m.jar(150, -230, 0, 24, 62, "clay")
    m.jar(-150, -250, 0, 20, 50, "clay")
    m.lantern(120, -240, 270, 1.1, "brass", True)
    m.box(120, -222, 300, 7, 40, 7, "post")
    return m


def house1():
    """The clan house: the longest ridge in the row, with the horns of nine feasts on its post."""
    m = Nai("House1", 780, 1240)
    with m.at(0, 150):
        m.piles(400, 700, 200, 4, 5)
        m.body(430, 740, 200, 230, 6, 3, 3, 8)
        with m.at(0, 0, 442):
            tip = m.saddle(720, 840, 1340, 400, 260, "bamboo", n=18, moss=0.16)
        with m.face(0, 430, 740, 214):
            m.portal(0, 0, 100, 160)
            for s in sides:
                m.pane(s * 150, 120, 54, 80, True)
        m.bull(0, -380, 420, 1.3)
        m.crown_post(tip[1] + 60, 442 + tip[2] - 40, 9)
        m.block(0, tip[1] + 60, 36, 36, 300)
        m.block(0, 0, 470, 780, 700)
    with m.at(165):
        foot = m.flight(-240, 206, 110)
    m.door = (165, foot)
    for x in (-150, -80):
        m.sheaf(x, -330, 0, 1.4)
    m.jar(-210, -300, 0, 28, 76, "clay")
    m.block(-150, -315, 190, 70, 70)
    m.lantern(-120, -262, 300, 1.2, "brass", True)
    m.box(-120, -240, 334, 7, 50, 7, "post")
    return m


def house2():
    """A long house broadside to the green, with a gallery to sit and watch from."""
    m = Nai("House2", 1200, 800)
    with m.at(0, 90):
        m.piles(860, 420, 160, 6, 3)
        m.body(860, 400, 160, 210, 11, 3, 1, 5)
        with m.at(0, 0, 382, 90):
            m.saddle(600, 960, 1330, 310, 170, "sedge", "yolk", n=18, moss=0.05)
        with m.at(0, -205, 174):
            m.portal(0, 0, 100, 160)
            for x in (-330, -190, 190, 330):
                m.pane(x, 112, 66, 84, abs(x) == 190, "paneviolet")
        m.block(0, 0, 900, 440, 560)
    # The gallery
    m.boards(0, -210, 166, 900, 170, 12, "deck", 34)
    for i in range(6):
        x = (i / 5 - 0.5) * 860
        m.put(x, -286, 0, 20, 20, 340, "blood")
        m.put(x, -286, 0, 34, 34, 16, "stonegrey")
        m.put(x, -286, 316, 34, 28, 18, "yolk")
    for s in sides:
        m.railing(s * 260, -290, 350, 172)
        m.railing(s * 446, -210, 160, 172, 90)
    m.block(0, -210, 910, 180, 240)
    foot = m.flight(-292, 172, 130)
    m.door = (0, foot)
    for x in (-300, 300):
        m.put(x, -190, 172, 160, 50, 30, "deck")
        m.box(x, -190, 204, 150, 44, 6, "violet" if x < 0 else "blood")
    m.chimes(-120, -286, 330, 90, 5, 54)
    m.lantern(120, -286, 300, 1.1, "brass", True)
    m.lantern(-390, -286, 300, 1.1, "brass")
    m.plant(-300, -345, 0, 44, 50, "leaf", 8, "flower")
    m.plant(330, -345, 0, 50, 54, "leaf", 9, "paneviolet")
    return m


def house3():
    """A glass grinder's home: a small house joined to a working arbour, with its barn across the yard."""
    m = Nai("House3", 1120, 960)
    with m.at(-270, 120):
        m.piles(300, 440, 140, 3, 3)
        m.body(330, 470, 140, 200, 4, 3, 1, 5)
        with m.at(0, 0, 332):
            m.saddle(560, 560, 860, 300, 150, "russet", "yolk", n=12, moss=0.18)
        with m.face(0, 330, 470, 154):
            m.portal(0, 0, 88, 144)
        m.bull(0, -245, 336, 0.9)
        m.block(0, 0, 370, 510, 540)
    with m.at(-270):
        foot = m.flight(-136, 146, 104)
    m.door = (-270, foot)
    m.arbour(170, 170, 330, 430, 300, 5)
    m.block(170, 170, 340, 440, 300)
    m.put(-40, 170, 0, 90, 200, 220, "post")
    m.box(-40, 170, 226, 110, 220, 14, "blood")
    with m.at(170, -52):
        m.box(0, 0, 120, 312, 6, 236, "lead")
        for x in (-108, 0, 108):
            for z in (60, 176):
                m.box(x, -5, z, 90, 5, 100, "sky" if x else "paneviolet")
        m.box(0, -9, 60, 100, 6, 112, "post")
        m.box(34, -13, 62, 8, 6, 8, "yolk")
    # Grinding wheel and glass blanks
    m.put(190, -190, 0, 130, 60, 50, "post")
    for k in range(4):
        m.box(190, -190, 84, 84, 20, 35, "quartz", ry=k * pi / 4)
    m.box(190, -190, 84, 16, 60, 16, "iron")
    m.block(190, -190, 140, 70, 110)
    for i in range(4):
        m.prism(60 + i * 36, -250, 0, 20, ["cyan", "paneviolet", "sky", "bone"][i])
    m.barn(420, -260, 0, 200, 260, "bamboo", 70)
    m.lantern(-170, -170, 250, 1, "brass", True)
    return m


def house4():
    """A trader's house in two tiers, a hipped skirt below and a small saddle above."""
    m = Nai("House4", 960, 880)
    with m.at(0, 90):
        m.courses(620, 520, 0, 110, "quartz", 36, 2.4, "stonegrey")
        m.body(560, 460, 104, 210, 7, 3, 2, 6)
        m.block(0, 0, 640, 540, 700)
        for i in range(9):
            f = i / 9
            m.put(0, 0, 318 + i * 17, 830 - i * 46, 730 - i * 46, 19, "sedge" if i % 3 else "bamboo")
        for s in sides:
            for t in sides:
                m.beam((s * 415, t * 365, 336), (s * 200, t * 150, 480), 18, "yolk")
            m.box(0, s * 367, 324, 846, 12, 14, "blood")
            m.box(s * 417, 0, 324, 12, 746, 14, "blood")
        m.put(0, 0, 466, 420, 330, 130, "post")
        for f in (0, 1, 3):
            with m.face(f, 420, 330, 472):
                span = 420 if f == 0 else 330
                m.box(0, 0, 60, span, 6, 116, "ebon")
                for i in range(4 if f == 0 else 3):
                    n = 4 if f == 0 else 3
                    m.pane(((i + 0.5) / n - 0.5) * span, 66, span / n - 34, 84, i % 2 == 0, "paneviolet")
        with m.at(0, 0, 598, 90):
            m.saddle(440, 480, 800, 210, 130, "russet", "yolk", n=12, moss=0.04)
        with m.face(0, 560, 460, 118):
            m.portal(0, 0, 104, 160)
            for s in sides:
                m.pane(s * 180, 112, 80, 90, s < 0)
    foot = m.flight(-170, 110, 150, 1.0)
    m.door = (0, foot)
    for s in sides:
        m.put(s * 250, -240, 0, 200, 60, 46, "quartz")
        m.plant(s * 250, -240, 44, 40, 50, "leaf", 9, ["flower", "paneviolet"][s > 0])
        m.block(s * 250, -240, 200, 60, 60)
        m.lantern(s * 110, -200, 260, 1.1, "brass", s > 0)
        m.box(s * 110, -170, 294, 7, 70, 7, "post")
    return m


# Shops ------------------------------------------------------------------------------------------------


def shop0():
    """The glass seller: an arbour full of colour with a counter of instruments."""
    m = Nai("Shop0", 860, 720)
    m.put(0, 60, 0, 700, 560, 12, "quartz")
    m.arbour(0, 80, 600, 500, 430, 5, ends=True, glow=0.25)
    for s in sides:
        m.block(s * 296, 80, 40, 520, 400)
        m.arbour(s * 370, 170, 130, 300, 230, 3, glow=0.1)
        m.block(s * 370, 170, 140, 310, 230)
    m.block(0, 330, 640, 30, 400)
    with m.at(0, -174):
        for s in sides:
            m.put(s * 250, 0, 0, 100, 16, 190, "lead")
            m.box(s * 250, -10, 104, 80, 6, 150, "paneblue")
        m.box(0, 0, 214, 610, 22, 26, "blood")
        m.put(0, 4, 226, 300, 14, 120, "ebon")
        m.bitmap(0, -8, 286, BELL, 15, {"#": "yolk", "o": "cyan"}, 6)
        m.chimes(0, -8, 200, 380, 9, 40)
    for s in sides:
        m.put(s * 170, -250, 0, 230, 80, 66, "post")
        m.box(s * 170, -250, 70, 240, 90, 9, "deck")
        m.block(s * 170, -250, 240, 90, 90)
        for i in range(5):
            x = s * 170 - 88 + i * 44
            if (i + s) % 2:
                m.prism(x, -250, 75, 20, ["cyan", "sky", "paneviolet", "bone", "sky"][i])
            else:
                m.jar(x, -250, 75, 14, 36, ["paneviolet", "cyan", "blood"][i % 3])
    for x in (-150, 0, 150):
        m.put(x, 260, 12, 110, 60, 90, "post")
        for i in range(3):
            m.prism(x - 34 + i * 34, 260, 102, 22, ["sky", "cyan", "paneviolet"][i])
    m.block(0, 260, 420, 70, 140)
    m.light(0, 60, 240, "9fe4f0")
    m.door = (0, -190)
    return m


def shop1():
    """The bell caster, under an open barn roof."""
    m = Nai("Shop1", 820, 860)
    w, l = 560, 560
    with m.at(0, 90):
        m.put(0, 0, 0, w + 60, l + 40, 14, "stonegrey")
        for i in sides:
            for j in (-1, 0, 1):
                m.put(i * (w / 2 - 20), j * (l / 2 - 20), 0, 34, 34, 330, "post")
                m.put(i * (w / 2 - 20), j * (l / 2 - 20), 270, 42, 42, 24, "yolk")
                m.block(i * (w / 2 - 20), j * (l / 2 - 20), 40, 40, 320)
        for s in sides:
            m.box(s * (w / 2 - 20), 0, 316, 26, l + 20, 26, "blood")
            m.box(0, s * (l / 2 - 20), 318, w + 40, 26, 26, "blood")
            with m.at(s * (w / 2 - 20), 60, 0, s * 90):
                m.carve(l - 160, 150, 14, 6, 2)
            m.block(s * (w / 2 - 20), 60, 30, l - 140, 180)
        with m.at(0, l / 2 - 20):
            m.carve(w - 40, 250, 14, 7, 3)
        m.block(0, l / 2 - 20, w, 30, 300)
        with m.at(0, 0, 336):
            m.saddle(760, 660, 1020, 330, 190, "sedge", "blood", n=14, moss=0.03)
        # The pit furnace and the great bell waiting on its chain.
        m.drum(120, 120, 14, 80, 74, "stonegrey", 10)
        m.drum(120, 120, 88, 60, 5, "ember", 10)
        m.round_block(120, 120, 82, 100)
        m.light(120, 80, 130, "ff8a3a")
        m.bell(-110, 60, 300, 3.0, "bronze")
    with m.at(0, -205):
        m.box(0, 0, 300, w - 60, 16, 16, "post")
        for i in range(6):
            m.bell(-190 + i * 76, 0, 292, 1.35 - i * 0.12, ["brass", "bronze"][i % 2])
    for s in sides:
        m.put(s * 200, -300, 0, 170, 80, 54, "post")
        m.box(s * 200, -300, 57, 180, 90, 8, "deck")
        for i in range(3):
            z = 61
            for f, t, g in ((1.2, 0, 6), (0.95, 6, 14), (0.7, 20, 12), (0.4, 32, 8)):
                m.drum(s * 200 - 54 + i * 54, -300, z + t, 20 * f, g + 1, ["brass", "bronze", "copper"][i], 8)
        m.block(s * 200, -300, 180, 90, 90)
        m.lantern(s * 306, -230, 230, 1.1, "brass", s < 0)
    m.door = (0, -230)
    return m


def shop2():
    """The weaver and coffee seller, trading between the legs of a rice barn."""
    m = Nai("Shop2", 900, 820)
    with m.at(0, 80):
        for i in (-1, 0, 1):
            for j in sides:
                m.put(i * 270, j * 190, 0, 52, 52, 14, "stonegrey")
                m.drum(i * 270, j * 190, 12, 22, 258, "post", 8)
                m.drum(i * 270, j * 190, 238, 38, 10, "deck", 8)
                if i or j > 0:
                    m.block(i * 270, j * 190, 46, 46, 260)
        # The front middle leg would block the counter, so a beam spans it.
        m.parts = [p for p in m.parts if not (abs(p[0][0]) < 30 and p[0][1] < 0)]
        m.box(0, -190, 236, 560, 30, 30, "blood")
        m.put(0, 0, 254, 680, 500, 18, "deck")
        m.put(0, 0, 272, 620, 440, 150, "post")
        for f in (0, 1, 3):
            with m.face(f, 620, 440, 274):
                m.carve(620 if f == 0 else 440, 144, 0, 8 if f == 0 else 6, 2)
        with m.at(0, 0, 424, 90):
            m.saddle(620, 700, 1040, 290, 190, "bamboo", "yolk", n=15, moss=0.14)
        m.box(0, 190, 130, 560, 8, 230, "ebon")
        for i in range(5):
            m.cloth(-220 + i * 110, 182, 236, 96, 210, [["blood", "yolk", "ebon", "bone"], ["violet", "bone", "blood", "yolk"],
                                                         ["ebon", "blood", "yolk", "bone"]][i % 3])
        m.block(0, 190, 580, 24, 250)
    for s in sides:
        with m.at(s * 190, -200):
            m.put(0, 0, 0, 220, 90, 62, "post")
            m.box(0, 0, 66, 232, 100, 9, "deck")
            m.block(0, 0, 232, 100, 90)
            for i in range(4):
                if s < 0:
                    for k in range(3):
                        m.box(-78 + i * 52, 0, 77 + k * 13, 44, 70, 12, ["violet", "blood", "yolk", "bone", "ebon"][(i + k * 2) % 5])
                else:
                    m.basket(-78 + i * 52, 0, 70, 24, 16, ["canedark", "rice", "blood", "canedark"][i])
        m.beam((s * 330, -262, 0), (s * 330, -230, 250), 10, "cane")
    for s, c in ((-1, ["violet", "bone", "blood", "yolk"]), (1, ["blood", "yolk", "ebon", "bone"])):
        m.cloth(s * 366, -150, 240, 84, 190, c)
        m.box(s * 366, -146, 244, 100, 7, 7, "cane")
        m.put(s * 412, -146, 0, 9, 9, 248, "cane")
    m.jar(90, -300, 0, 26, 64, "brass")
    m.lantern(-60, -160, 196, 1.1, "brass", True)
    m.door = (0, -120)
    return m


# Great buildings --------------------------------------------------------------------------------------


def inn():
    """A guest longhouse: three roofs in a row over one gallery, music hanging at the door."""
    m = Nai("Inn", 1700, 1200)
    with m.at(0, 170):
        m.piles(1240, 560, 190, 7, 4)
        m.body(1260, 560, 190, 230, 15, 3, 2, 7)
        m.block(0, 0, 1300, 600, 800)
        for x, w, k, c in ((-430, 520, 0, "russet"), (430, 520, 0, "russet"), (0, 640, 70, "bamboo")):
            if k:
                m.put(x, -10, 420, 470, 560, 80, "post")
                with m.at(x, -290, 424):
                    m.carve(470, 74, 0, 7, 1)
            with m.at(x, -20, 432 + k):
                m.saddle(w, 700, 1060 + k * 2, 320 + k * 0.7, 190 + k, c, "yolk", n=14, moss=0.08)
        with m.at(0, -282, 204):
            m.portal(0, 0, 130, 176)
            for x in (-520, -390, -260, 260, 390, 520):
                m.pane(x, 118, 80, 96, x % 260 == 0, "paneviolet" if x % 260 else "paneblue")
        m.bull(0, -300, 434, 1.4)
    m.boards(0, -200, 200, 1300, 190, 14, "deck", 40)
    for i in range(8):
        x = (i / 7 - 0.5) * 1260
        m.put(x, -286, 0, 24, 24, 400, "blood")
        m.put(x, -286, 0, 40, 40, 18, "stonegrey")
        m.put(x, -286, 372, 40, 34, 20, "yolk")
    for s in sides:
        m.railing(s * 370, -290, 540, 206)
        m.railing(s * 640, -200, 180, 206, 90)
        for x in (200, 420):
            m.put(s * x, -190, 206, 130, 70, 44, "deck")
            m.block(s * x, -190, 130, 70, 260)
            m.jar(s * x, -190, 250, 11, 26, "clay")
        m.lantern(s * 120, -290, 320, 1.4, "brass", True)
        m.lantern(s * 460, -290, 330, 1.2, "brass")
    m.block(0, -200, 1310, 200, 280)
    foot = m.flight(-294, 206, 190)
    m.door = (0, foot)
    # A long table under a glass arbour in the garden.
    m.arbour(480, -470, 250, 330, 230, 4, 90, ends=False, glow=0.12)
    for y in (-585, -355):
        m.block(480, y, 340, 24, 200)
    m.put(480, -470, 0, 250, 60, 60, "deck")
    m.block(480, -470, 250, 60, 66)
    m.chimes(-420, -440, 230, 240, 9, 110)
    for x in (-550, -290):
        m.put(x, -440, 0, 14, 14, 240, "post")
        m.block(x, -440, 20, 20, 230)
    m.jar(-420, -430, 0, 40, 100, "clay")
    m.jar(-340, -470, 0, 28, 66, "clay")
    m.block(-390, -445, 140, 90, 90)
    # The sign: a giant cup of glass on a post.
    m.put(-180, -520, 0, 16, 16, 240, "post")
    m.drum(-180, -520, 240, 40, 46, "cyan", 8)
    m.drum(-180, -520, 286, 46, 8, "yolk", 8)
    m.block(-180, -520, 30, 30, 240)
    return m


def organ(m, w, n, top, z=0, colors=("cyan", "paneviolet", "paneblue")):
    """Tall glass pipes, highest in the middle, against the wall at y 0."""
    for i in range(n):
        t = abs(2 * (i + 0.5) / n - 1)
        x = ((i + 0.5) / n - 0.5) * w
        h = top * (1 - 0.5 * t)
        m.put(x, -10, z, w / n * 0.72, 22, h, "sky" if i % 4 == 2 else colors[i % len(colors)])
        m.put(x, -10, z + h, w / n * 0.8, 26, 9, "yolk")
        m.put(x, -10, z, w / n * 0.8, 26, 24, "yolk")
        m.box(x, -23, z + h * 0.2, w / n * 0.4, 4, 16, "ebon")


def hall():
    """The Glass Choir's lodge: a great gable with a glass organ for a front, between two arbours."""
    m = Nai("Hall", 2200, 1600)
    m.put(0, 60, 0, 2100, 1300, 14, "quartz")
    m.block(0, 60, 2100, 1300, 14)
    with m.at(0, 230):
        m.courses(960, 900, 0, 130, "quartz", 42, 2.4, "stonegrey", (0, 1, 3))
        m.body(860, 840, 124, 300, 9, 3, 3, 9)
        m.block(0, 0, 980, 920, 1000)
        with m.at(0, 0, 436):
            tip = m.saddle(1240, 960, 1560, 600, 330, "sedge", "yolk", n=20, moss=0.03, art=False)
        with m.at(0, -484, 440):
            m.bitmap(0, -24, 170, BELL, 34, {"#": "yolk", "o": "sky"}, 16)
        with m.face(0, 860, 840, 138):
            for s in sides:
                with m.at(s * 270, -10):
                    organ(m, 280, 9, 270)
            m.portal(0, 0, 150, 200)
        m.put(0, tip[1] + 150, 0, 30, 30, 436 + tip[2] - 150, "post")
        m.block(0, tip[1] + 150, 40, 40, 400)
        for i in range(6):
            m.horns(0, tip[1] + 130, 250 + i * 60, 1.4)
    with m.at(-150):
        foot = m.flight(-224, 138, 170, 1.0)
    m.door = (-150, foot)
    for s in sides:
        m.arbour(s * 790, 210, 420, 820, 420, 7, glow=0.2)
        m.block(s * 790, 210, 440, 840, 420)
        with m.at(s * 790, -206):
            m.box(0, 0, 160, 396, 6, 300, "lead")
            for i in range(4):
                for j in range(2):
                    m.box(-145 + i * 97, -5, 92 + j * 138, 82, 5, 122, ["paneviolet", "paneblue", "sky"][(i + j) % 3])
            m.portal(0, 0, 110, 190)
        with m.at(s * 545, 200, 0):
            m.put(0, 0, 0, 90, 300, 240, "post")
            m.box(0, 0, 250, 110, 320, 18, "blood")
        # The forecourt: tuned stones, banners and listening horns.
        m.banner(s * 560, -330, 420, 110, 260, "violet", "yolk", BELL, 8, {"#": "yolk", "o": "cyan"})
        m.put(s * 560, -322, 0, 18, 18, 430, "post")
        m.block(s * 560, -322, 24, 24, 400)
        m.put(s * 860, -430, 0, 90, 90, 90, "quartz")
        m.put(s * 860, -430, 90, 20, 20, 120, "brass")
        m.ear(s * 860, -410, 230, 62, s * 24)
        m.block(s * 860, -430, 100, 130, 280)
        for i in range(5):
            m.put(s * (330 + i * 62), -520, 14, 44, 40, 60 + i * 26, "quartz")
            m.prism(s * (330 + i * 62), -520, 74 + i * 26, 17, "sky" if i % 2 else "cyan", 1.8)
        m.block(s * 454, -520, 310, 50, 160)
        m.lantern(s * 250, -420, 200, 1.7, "brass", True)
        m.put(s * 250, -420, 0, 18, 18, 176, "post")
        m.block(s * 250, -420, 26, 26, 200)
        m.plant(s * 990, -510, 14, 60, 80, "leaf", 10, "paneviolet")
    return m


def court():
    """The Commons' palace: three clan roofs over one raised court, glass arbours to carry the arguments, barns facing."""
    m = Nai("Court", 3700, 2900)
    m.put(0, 250, 0, 3500, 1900, 18, "quartz")
    m.block(0, 250, 3500, 1900, 18)
    m.tiles(0, -980, 14, 3500, 620, 12, "stonegrey", 300, 4)
    m.block(0, -980, 3500, 620, 14)
    # Two wings broadside to the green.
    for s in sides:
        with m.at(s * 1080, 520):
            m.piles(1000, 560, 190, 6, 3)
            m.body(1040, 560, 190, 250, 10, 3, 2, 4)
            m.block(0, 0, 1080, 600, 900)
            with m.at(0, 0, 454, 90):
                m.saddle(860, 1140, 1640, 440, 270, "russet", "yolk", n=15, moss=0.07, art=False)
            with m.at(0, -284, 204):
                for x in (-390, -130, 130, 390):
                    m.pane(x, 124, 90, 110, x % 260 == 0, "paneviolet")
            m.boards(0, -350, 200, 1060, 130, 14, "deck", 53)
            for i in range(6):
                x = (i / 5 - 0.5) * 1020
                m.put(x, -404, 0, 26, 26, 390, "blood")
                m.put(x, -404, 366, 42, 36, 20, "yolk")
            m.railing(0, -406, 1040, 206)
            m.block(0, -350, 1070, 140, 280)
    # The high house in the middle.
    with m.at(0, 380):
        m.courses(1100, 1100, 0, 220, "quartz", 73, 2.4, "stonegrey", (0, 1, 3))
        m.body(980, 1000, 214, 330, 9, 3, 3, 5)
        m.block(0, 0, 1120, 1120, 1400)
        with m.at(0, 0, 556):
            tip = m.saddle(1460, 1160, 2060, 760, 520, "bamboo", "blood", n=18, moss=0.12, art=False)
        with m.at(0, -590, 560):
            m.bitmap(0, -20, 200, SUN, 44, {"#": "yolk", "o": "sky"}, 18)
            for s in sides:
                m.bitmap(s * 330, -10, 90, SPIRAL if s > 0 else [r[::-1] for r in SPIRAL], 22, {"#": "bone"}, 14)
        with m.face(0, 980, 1000, 228):
            m.portal(0, 0, 190, 230)
            for s in sides:
                for x in (210, 350):
                    m.pane(s * x, 150, 96, 150, x == 210, "paneviolet")
        for s in sides:
            m.bull(s * 160, -510, 520, 1.6)
        # Two great posts hold the prow, thick with horns.
        for s in sides:
            m.put(s * 90, tip[1] + 260, 0, 40, 40, 556 + 700, "post")
            m.put(s * 90, tip[1] + 260, 0, 70, 70, 60, "stonegrey")
            for i in range(9):
                m.horns(s * 90, tip[1] + 236, 330 + i * 74, 1.35)
            m.block(s * 90, tip[1] + 260, 60, 60, 500)
        m.box(0, tip[1] + 260, 1190, 260, 50, 40, "yolk")
    # The stair of assembly: broad enough for a whole village.
    for i in range(9):
        z = 228 - i * 25
        m.put(0, -210 - i * 34, 0, 620, 36, z, "quartz" if i % 2 else "stonegrey")
    for s in sides:
        m.beam((s * 326, -180, 250), (s * 326, -500, 60), 36, "blood", 40)
        for y, z in ((-190, 0), (-510, 0)):
            m.put(s * 326, y, z, 56, 56, 330 if y > -300 else 130, "quartz")
        m.prism(s * 326, -190, 330, 40, "sky")
        m.prism(s * 326, -510, 130, 40, "sky")
    m.block(0, -350, 700, 330, 228)
    m.door = (0, -520)
    # Listening arbours run from the palace to the green.
    for s in sides:
        m.arbour(s * 620, -330, 260, 700, 330, 6, glow=0.22)
        m.block(s * 620, -330, 280, 710, 330)
        with m.at(s * 620, -686):
            m.box(0, 0, 130, 240, 6, 240, "lead")
            for i in range(3):
                m.box(-74 + i * 74, -5, 130, 62, 5, 224, ["paneviolet", "sky", "paneblue"][i])
        m.ear(s * 940, -470, 250, 86, s * 18, "cyan")
        m.put(s * 940, -450, 0, 110, 110, 110, "quartz")
        m.put(s * 940, -450, 110, 24, 24, 110, "brass")
        m.block(s * 940, -460, 120, 160, 330)
        m.banner(s * 1270, -440, 460, 130, 300, "violet", "yolk", SUN, 12, {"#": "yolk", "o": "cyan"})
        m.put(s * 1270, -430, 0, 22, 22, 470, "post")
        m.block(s * 1270, -430, 30, 30, 400)
        # The rice barns that face the palace.
        for i, x in enumerate((820, 1420)):
            m.barn(s * x, -1060, 0, 300, 360, ["bamboo", "russet"][i], 120, True)
        m.lantern(s * 420, -760, 240, 2, "brass", True)
        m.put(s * 420, -760, 0, 22, 22, 206, "post")
        m.block(s * 420, -760, 30, 30, 240)
        m.lantern(s * 1140, -790, 240, 2, "brass")
        m.put(s * 1140, -790, 0, 22, 22, 206, "post")
        m.block(s * 1140, -790, 30, 30, 240)
    return m


def landmark():
    """The listening tree: galleries hang in its crown and glass drops hold every word said below."""
    m = Nai("Landmark", 1500, 1400)
    m.drum(0, 0, 0, 640, 12, "stonegrey", 20)
    m.drum(0, 0, 12, 600, 6, "quartz", 20)
    m.ring(0, 0, 0, 660, 60, 44, "quartz", 20, skip=(0, 5, 15))
    for i in m.around(630, 20):
        if i not in (0, 5, 15):
            m.block(0, 0, 100, 60, 46)
    m.drum(0, 0, 12, 330, 14, "moss", 14)
    # Trunk and buttress roots
    for i, r in enumerate((150, 118, 104, 98, 104, 116)):
        m.drum(0, 0, i * 105, r, 106, "bark", 12, 10 * i)
    for i in range(9):
        a = i * 2 * pi / 9 + 0.2
        m.beam((90 * cos(a), 90 * sin(a), 190), (270 * cos(a + 0.15), 270 * sin(a + 0.15), 18), 48, "bark", 40)
        m.beam((80 * cos(a), 80 * sin(a), 560), (330 * cos(a), 330 * sin(a), 800 + i % 3 * 30), 54, "bark", roll=pi / 4)
        m.beam((320 * cos(a), 320 * sin(a), 790 + i % 3 * 30), (560 * cos(a + 0.25), 560 * sin(a + 0.25), 880), 30, "bark")
    m.round_block(0, 0, 200, 600)
    # Crown: a broad ring of leaf with the heart left open to show the galleries.
    for i in range(44):
        a = i * 2.39996
        q = 250 + 400 * ((i + 0.5) / 44) ** 0.6
        s = m.rng.uniform(150, 215)
        # A gap in the crown lets the camera see the galleries.
        if sin(a) < -0.45 and abs(q * cos(a)) < 330:
            continue
        m.box(q * cos(a), q * sin(a), 930 + 150 * (1 - (q / 660) ** 2) + m.rng.uniform(-20, 40), s, s, 78, "canopy", rz=a)
    for i in range(16):
        a, q = i * 2.4, 230 * ((i + 0.5) / 16) ** 0.5
        if sin(a) < -0.3:
            continue
        m.box(q * cos(a), q * sin(a), 1060 + m.rng.uniform(-10, 40), 150, 150, 80, "canopy", rz=a)
    # Two ring galleries on rope, each with a rail and its own stair.
    for z, r, n in ((330, 300, 12), (600, 235, 10)):
        for i in m.around(r, n):
            m.box(0, 45, z, 2 * r * 0.27, 100, 10, "deck")
            m.box(0, 4, z + 70, 2 * r * 0.27, 8, 8, "blood")
            m.put(-r * 0.26, 4, z, 11, 11, 76, "post")
            m.box(-r * 0.26, 4, z + 210, 4, 4, 300, "rope")
            if i % 2 == 0:
                m.box(0, 0, z - 34, 3, 3, 60, "rope")
                m.prism(0, 0, z - 96, 17, "sky" if i % 4 else "cyan")
    for i in range(12):
        a = -0.9 + i * 0.13
        m.box(330 * sin(a), -330 * cos(a), 26 + i * 26, 74, 90, 9, "deck", rz=a)
    # Glass drops in the crown.
    for i in range(26):
        a, q = i * 2.4 + 1, 300 + 320 * ((i + 0.5) / 26)
        z = 700 + (i * 37) % 110
        m.box(q * cos(a), q * sin(a), z + 90, 3, 3, 150, "rope")
        m.prism(q * cos(a), q * sin(a), z - 20, 20, ["sky", "cyan", "paneviolet"][i % 3])
    for s in sides:
        m.ear(s * 400, -330, 170, 66, s * 40)
        m.put(s * 400, -310, 18, 22, 22, 140, "brass")
        m.block(s * 400, -320, 100, 100, 230)
        m.put(s * 200, -470, 18, 190, 56, 36, "deck")
        m.box(s * 200, -470, 57, 180, 48, 6, "violet")
        m.block(s * 200, -470, 190, 56, 62)
    m.light(0, -330, 250, "9fe4f0")
    m.light(260, 200, 400, "9fe4f0")
    m.light(-260, 200, 400, "c6b8ff")
    m.door = (0, -560)
    return m


# Streets ----------------------------------------------------------------------------------------------


def tower():
    """The listening tower: a braced timber mast with glass horns turned to the four winds."""
    m = Nai("Tower", 540, 560)
    m.courses(400, 400, 0, 100, "quartz", 34, 2.2, "stonegrey", (0, 1, 3))
    for s in sides:
        for t in sides:
            m.beam((s * 165, t * 165, 90), (s * 112, t * 112, 830), 34, "post")
        for z, a in ((100, 164), (340, 147), (590, 130)):
            for f in range(4):
                with m.at(0, 0, 0, f * 90):
                    if s > 0:
                        m.box(0, -a, z + 8, 2 * a + 20, 18, 22, "blood")
                    m.beam((s * a, -a, z + 16), (-s * (a - 16), -(a - 16), z + 230), 14, "post", 12)
    for z in (330, 580):
        m.boards(0, 0, z + 10, 250, 250, 12, "deck", 42)
    m.boards(0, 0, 844, 420, 420, 16, "deck", 38)
    for f in range(4):
        with m.at(0, 0, 844, f * 90):
            m.railing(0, -196, 390, 0)
            m.ear(0, -120, 80, 48, 0, ["cyan", "paneviolet"][f % 2])
        for s in sides:
            if f % 2 == 0:
                m.put(s * 150, (f - 1) * 150, 844, 20, 20, 200, "blood")
    with m.at(0, 0, 1044):
        m.saddle(500, 440, 760, 230, 140, "russet", "yolk", n=12, moss=0.05)
    m.bell(0, 0, 1050, 1.8, "brass")
    with m.at(0, -200):
        m.portal(0, 0, 96, 170)
    m.block(0, 0, 410, 410, 900)
    m.lantern(96, -236, 190, 1.1, "brass", True)
    m.box(96, -215, 224, 7, 44, 7, "post")
    m.door = (0, -214)
    return m


def wall():
    m = Nai("Wall", 800, 160)
    m.courses(800, 150, 0, 150, "quartz", 38, 2.3, "stonegrey", (0, 2))
    for i in range(20):
        x = (i - 9.5) * 40
        m.put(x, 0, 140, 36, 36, 230 + (i % 2) * 14, "post")
        m.put(x, 0, 370 + (i % 2) * 14, 20, 20, 24, "bone" if i % 5 == 2 else "post")
    for z in (200, 320):
        for s in sides:
            m.box(0, s * 24, z, 800, 14, 20, "blood")
    with m.at(0, -32):
        for i in range(5):
            x = (i - 2) * 160
            m.box(x, 0, 260, 84, 10, 84, "ebon")
            m.box(x, -6, 260, 50, 8, 50, "yolk", ry=pi / 4)
            m.box(x, -9, 260, 26, 8, 26, "blood", ry=pi / 4)
    for x in (-400, 0, 400):
        k = 0.95 if x else 1
        m.put(x * k, 0, 0, 40, 60, 420, "blood")
        m.prism(x * k, 0, 420, 24, "sky")
    m.block(0, 0, 800, 156, 400)
    return m


def wall_tower():
    m = Nai("WallTower", 470, 470)
    m.courses(400, 400, 0, 230, "quartz", 42, 2.2, "stonegrey", (0, 1, 3))
    m.put(0, 0, 230, 430, 430, 18, "deck")
    m.put(0, 0, 248, 330, 330, 210, "post")
    for f in range(4):
        with m.face(f, 330, 330, 250):
            if f != 2:
                m.carve(330, 200, 0, 5, 3)
                m.pane(0, 110, 70, 90, True, "paneviolet")
        with m.at(0, 0, 248, f * 90):
            m.railing(0, -204, 400, 0, h=62)
    with m.at(0, 0, 470):
        m.saddle(500, 440, 760, 260, 150, "sedge", "yolk", n=12, moss=0.05)
    m.block(0, 0, 410, 410, 620)
    return m


def gate():
    m = Nai("Gate", 1320, 620)
    for s in sides:
        with m.at(s * 440, 0):
            m.courses(330, 440, 0, 190, "quartz", 42, 2.2, "stonegrey")
            m.put(0, 0, 190, 280, 390, 270, "post")
            for f in range(4):
                with m.face(f, 280, 390, 194):
                    m.carve(280 if f % 2 == 0 else 390, 262, 0, 4 if f % 2 == 0 else 5, 3)
                    if f == 0:
                        m.pane(0, 140, 80, 110, True, "paneviolet")
            m.block(0, 0, 340, 450, 470)
            for y in (-190, 190):
                m.put(-s * 176, y, 0, 40, 40, 520, "blood")
        with m.at(s * 440, 0, 462):
            m.saddle(460, 520, 780, 220, 130, "russet", "yolk", n=10, moss=0.06)
    # The high roof over the road.
    for y in (-190, 0, 190):
        m.box(0, y, 500, 600, 34, 34, "blood")
    m.put(0, 0, 514, 620, 420, 100, "post")
    for f, y in ((0, -210), (180, 210)):
        with m.at(0, y, 516, f):
            m.carve(620, 96, 0, 9, 1)
            m.bull(0, -4, 60, 1.6)
    with m.at(0, 0, 616):
        m.saddle(820, 580, 960, 380, 240, "bamboo", "blood", n=14, moss=0.1)
    for x in (-170, 170):
        m.chimes(x, -205, 484, 130, 5, 80)
    m.lantern(0, -205, 420, 1.8, "brass", True)
    m.box(0, -205, 470, 5, 5, 40, "rope")
    m.boards(0, 0, 4, 520, 440, 8, "stonegrey", 74, "x")
    m.door = (0, 0)
    return m


def well():
    m = Nai("Well", 340, 340)
    m.drum(0, 0, 0, 150, 12, "stonegrey", 12)
    m.ring(0, 0, 12, 92, 26, 68, "quartz", 12)
    m.drum(0, 0, 12, 68, 28, "water", 12)
    m.ring(0, 0, 80, 98, 36, 10, "bone", 12)
    for s in sides:
        m.put(s * 112, 0, 0, 22, 22, 226, "blood")
        m.put(s * 112, 0, 0, 38, 38, 16, "stonegrey")
    m.box(0, 0, 176, 224, 14, 14, "post")
    m.box(0, 0, 130, 3, 3, 80, "rope")
    m.drum(0, 0, 76, 16, 24, "cyan", 8)
    with m.at(0, 0, 226):
        m.saddle(250, 200, 360, 110, 70, "bamboo", "yolk", n=8, moss=0.15, thick=9, art=False)
    m.prism(-112, -34, 90, 13)
    m.jar(120, -110, 0, 20, 54, "clay")
    m.round_block(0, 0, 106, 90)
    m.block(0, 0, 250, 30, 230)
    return m


def stall(name, roof, goods):
    m = Nai(name, 290, 260)
    m.put(0, -20, 0, 240, 90, 58, "post")
    with m.at(0, -66):
        m.carve(236, 46, 6, 6, 1)
    m.box(0, -20, 62, 252, 102, 9, "deck")
    m.block(0, -20, 252, 102, 76)
    for s in sides:
        for y in (-60, 80):
            m.put(s * 118, y, 0, 13, 13, 212, "blood")
    with m.at(0, 24, 216, 90):
        m.saddle(210, 250, 370, 96, 62, roof, "yolk", n=9, moss=0.05, thick=9, art=False)
    goods(m)
    return m


def stall0():
    def goods(m):
        for i in range(4):
            m.basket(-84 + i * 56, -36, 66, 24, 14, ["fruit", "rice", "leaf", "blood"][i])
        m.sheaf(150, -20, 0, 1.2)
        m.sheaf(170, 24, 0, 1.1)
        m.block(158, 0, 46, 80, 60)
    return stall("Stall0", "russet", goods)


def stall1():
    def goods(m):
        for i in range(6):
            x = -98 + i * 39
            if i % 2:
                m.jar(x, -38, 66, 13, 34, ["cyan", "paneviolet", "bone"][i // 2])
            else:
                m.prism(x, -38, 66, 17, ["sky", "cyan", "paneviolet"][i // 2])
        m.chimes(0, -62, 196, 170, 8, 44)
        m.light(0, -70, 130, "9fe4f0")
    return stall("Stall1", "sedge", goods)


def lamp():
    m = Nai("Lamp", 60, 60)
    m.put(0, 0, 0, 44, 44, 22, "quartz")
    m.put(0, 0, 20, 15, 15, 200, "blood")
    m.put(0, 0, 120, 21, 21, 12, "yolk")
    m.beam((0, 6, 214), (0, -48, 224), 11, "blood")
    m.box(0, -42, 208, 4, 4, 24, "iron")
    for f, z, h in ((0.6, 188, 10), (1, 164, 24), (0.8, 152, 12)):
        m.drum(0, -42, z, 18 * f, h, "sky", 8)
    m.drum(0, -42, 197, 15, 6, "yolk", 8)
    m.light(0, -42, 172, "aee8f2")
    m.block(0, 0, 42, 42, 220)
    return m


def fence():
    m = Nai("Fence", 400, 40)
    for i in range(18):
        m.put(-191 + i * 22.5, 0, 0, 15, 11, 88 + (i % 3) * 9, "cane")
    for z in (32, 76):
        for s in sides:
            m.box(0, s * 9, z, 400, 8, 11, "canedark")
    for x in (-192, 0, 192):
        m.put(x, 0, 0, 20, 24, 122, "post")
        m.put(x, 0, 122, 25, 29, 9, "yolk")
    m.block(0, 0, 400, 36, 112)
    return m


def prop0():
    """A rice barn to stand opposite any house."""
    m = Nai("Prop0", 320, 420)
    m.barn(0, 0, 0, 270, 340, "bamboo", 110)
    m.sheaf(0, -160, 60, 1.0)
    return m


def prop1():
    """A chime frame that sounds before the wind arrives."""
    m = Nai("Prop1", 300, 110)
    for s in sides:
        m.put(s * 128, 0, 0, 18, 18, 230, "blood")
        m.put(s * 128, 0, 0, 40, 64, 20, "quartz")
        m.put(s * 128, 0, 230, 26, 26, 12, "yolk")
    m.box(0, 0, 214, 300, 16, 18, "post")
    m.chimes(0, 0, 200, 220, 9, 130, ("cyan", "sky", "paneviolet"))
    m.block(0, 0, 290, 40, 230)
    return m


def prop2():
    """A back-strap loom and hanging cloth."""
    m = Nai("Prop2", 330, 200)
    for s in sides:
        m.put(s * 150, 50, 0, 11, 11, 220, "cane")
    m.box(0, 50, 216, 330, 10, 10, "cane")
    for i, c in enumerate((["blood", "yolk", "ebon", "bone"], ["violet", "bone", "blood", "yolk"], ["ebon", "blood", "yolk", "bone"])):
        m.cloth(-98 + i * 98, 46, 212, 86, 170, c)
    m.put(-30, -46, 0, 150, 90, 16, "deck")
    m.box(-30, -46, 40, 110, 70, 5, "blood", rx=0.3)
    m.box(-30, -46, 44, 110, 14, 5, "yolk", rx=0.3)
    for t in (-80, -10):
        m.box(-30, t, 34 if t < -40 else 54, 136, 9, 9, "canedark")
    m.basket(100, -40, 0, 26, 22, "violet", n=5)
    m.block(0, 50, 320, 24, 210)
    m.block(0, -44, 240, 90, 60)
    return m


def prop3():
    """Standing stones raised for feasts, tuned by the quartz in them."""
    m = Nai("Prop3", 380, 240)
    for i, (x, y, w, h, t) in enumerate(((-130, 20, 58, 190, 0.05), (-40, 60, 70, 290, -0.04), (56, 30, 62, 230, 0.06), (134, 0, 50, 150, -0.08),
                                         (4, -60, 44, 100, 0.1))):
        m.box(x, y, h * 0.4, w, w * 0.7, h * 0.86, "stonegrey", ry=t, rz=i)
        m.box(x + t * h * 0.5, y, h * 0.86, w * 0.7, w * 0.5, h * 0.24, "stonegrey", ry=t, rz=i + 0.3)
        m.box(x + t * h * 0.2, y - w * 0.4, h * 0.5, w * 0.26, w * 0.3, h * 0.4, "sky" if i % 2 else "quartz", ry=t, rz=0.7)
        m.plant(x - 26, y - 30, 0, 18, 18, "moss", 3)
        m.block(x, y, w, w * 0.8, h)
    return m


def prop4():
    """The harvest: sheaves, baskets and a pounding trough."""
    m = Nai("Prop4", 300, 170)
    for i in range(6):
        m.sheaf(-110 + i % 3 * 46, 50 - i // 3 * 52, 0, 1.2)
    m.box(80, 30, 22, 150, 52, 40, "post")
    m.box(80, 30, 43, 128, 32, 3, "rice")
    for x in (40, 110):
        m.beam((x, 30, 40), (x + 18, 40, 190), 10, "cane")
    m.basket(50, -50, 0, 28, 22, "rice")
    m.basket(114, -46, 0, 24, 20, "rice")
    m.block(-64, 24, 150, 110, 70)
    m.block(80, 0, 156, 130, 60)
    return m


def prop5():
    """A glass blower's kiln with a cooling rack."""
    m = Nai("Prop5", 330, 210)
    for i, r in enumerate((86, 82, 72, 54, 32)):
        m.drum(-70, 20, i * 32, r, 33, "quartz" if i % 2 else "stonegrey", 10)
    m.drum(-70, 20, 160, 18, 70, "stonegrey", 8)
    m.box(-70, -62, 56, 54, 12, 50, "fire")
    m.box(-70, -66, 88, 76, 16, 14, "yolk")
    m.beam((-60, -70, 56), (30, -130, 74), 6, "iron")
    m.prism(34, -132, 58, 22, "sky", 1.6)
    for z in (0, 50, 100):
        m.box(104, 20, z + 34, 120, 60, 7, "deck")
        for i in range(3):
            if z < 100:
                m.prism(68 + i * 36, 20, z + 38, 14, ["cyan", "paneviolet", "bone"][(i + z // 50) % 3])
            else:
                m.jar(68 + i * 36, 20, z + 38, 13, 32, ["paneviolet", "cyan", "blood"][i])
    for s in sides:
        m.put(104 + s * 58, 20, 0, 9, 60, 140, "post")
    m.light(-70, -90, 70, "ff9a4a")
    m.round_block(-70, 20, 86, 160)
    m.block(104, 20, 126, 64, 160)
    return m


def dock():
    m = Nai("Dock", 400, 800)
    m.boards(0, 0, 120, 400, 800, 14, "deck", 32, "x")
    for s in sides:
        for y in (-370, -125, 125, 370):
            for t in (-12, 12):
                m.put(s * 186 + t, y, -260, 20, 20, 380 + (70 if t > 0 else 50), "cane")
            m.box(s * 186, y, 140, 52, 28, 12, "rope")
            m.box(0, y, 94, 390, 18, 20, "post")
        m.box(s * 160, 0, 98, 18, 800, 18, "canedark")
        m.beam((s * 180, -370, -40), (s * 180, -130, 90), 13, "cane")
        m.beam((s * 180, 370, -40), (s * 180, 130, 90), 13, "cane")
    # A horn hears the channel; the highest note marks clear water.
    m.put(120, -330, 120, 26, 26, 110, "brass")
    m.ear(120, -320, 256, 48, 0)
    m.block(120, -330, 90, 110, 200, 120)
    m.crate(-110, 290, 120, 70, "deck", 8, "cyan")
    m.crate(-120, 210, 120, 56, "deck", -10)
    m.basket(110, 300, 120, 32, 26, "fish")
    m.block(-115, 255, 90, 160, 80, 120)
    m.block(110, 300, 66, 66, 60, 120)
    m.put(-180, -385, 120, 13, 13, 90, "blood")
    m.prism(-180, -385, 210, 16)
    m.light(-180, -385, 230, "9fe4f0")
    m.block(0, 0, 400, 800, 40, 80)
    return m


def bridge():
    m = Nai("Bridge", 1000, 500)
    m.boards(0, 0, 0, 1000, 460, 18, "deck", 34)
    for y in (-200, 0, 200):
        m.box(0, y, -32, 1000, 28, 30, "post")
    for x in (-400, 0, 400):
        for y in (-190, 190):
            m.put(x, y, -400, 110, 110, 130, "quartz")
            m.put(x, y, -280, 44, 44, 250, "post")
            for s in sides:
                m.beam((x, y, -190), (x + s * 130, y, -44), 20, "post")
        m.box(x, 0, -70, 40, 460, 36, "post")
    for s in sides:
        for i in range(9):
            x = (i / 8 - 0.5) * 980
            tall = i % 4 == 0
            m.put(x, s * 236, -20, 24, 24, 200 if tall else 104, "blood")
            if tall:
                m.prism(x, s * 236, 184, 24, "sky")
            else:
                m.put(x, s * 236, 84, 30, 30, 9, "yolk")
        for z in (38, 76):
            m.box(0, s * 236, z, 1000, 12, 12, "post")
        m.block(0, s * 236, 1000, 40, 110)
        m.light(s * 490, -236, 205, "9fe4f0")
    m.block(0, 0, 1000, 500, 80, -80)
    return m


# Rooms ------------------------------------------------------------------------------------------------


def room_house():
    m = NaiRoom("RoomHouse")
    w, d = 640, 540
    m.shell(w, d)
    m.panels(w, d, (-120, 60))
    m.rug(-20, 0, 0, 260, 190, ["blood", "yolk", "ebon"])
    m.table(-20, 0, 130, 90, 34, "cushion")
    m.bed(255, 130, 100, 205, cloth="blood")
    m.chest(-150, 236, 0)
    m.shelf(-296, 40, 150, ["bowl", "food", "glass", "bolt"], 90)
    m.put(250, -150, 0, 110, 110, 24, "stonegrey")
    m.drum(250, -150, 24, 34, 10, "ember", 8)
    m.jar(250, -150, 32, 24, 42, "iron")
    m.block(250, -150, 110, 110, 60)
    m.light(250, -150, 80, "ff8a3a")
    m.chimes(-20, 244, 200, 110, 6, 50)
    m.jar(-280, -140, 0, 26, 70, "clay")
    m.sheaf(-285, -210, 0, 1.2)
    m.block(-282, -175, 60, 120, 70)
    m.lantern(-20, 0, 196, 1.1, "brass", True)
    m.seat(50, 246, 0, "bench", 130)
    m.spot("guest", 110, -90, -40)
    m.bull(155, 262, 176, 0.8)
    return m


def room_shop():
    m = NaiRoom("RoomShop")
    w, d = 760, 560
    m.shell(w, d)
    m.panels(w, d, (290,))
    m.counter(-60, 50, 400, 64, color="post")
    for i in range(6):
        if i % 2:
            m.jar(-222 + i * 65, 50, 96, 14, 38, ["cyan", "paneviolet", "blood"][i // 2])
        else:
            m.prism(-222 + i * 65, 50, 96, 20, ["sky", "cyan", "paneviolet"][i // 2])
    m.shelf(-220, 258, 240, ["glass", "glass", "jar", "metal"])
    m.shelf(50, 258, 240, ["bolt", "glass", "scroll", "bowl"])
    m.spot("keeper", -60, 140, 180)
    m.spot("guest", -60, -60, 0)
    with m.at(-w / 2 + 70, -90, 0, 90):
        m.put(-90, 0, 0, 14, 14, 206, "blood")
        m.put(90, 0, 0, 14, 14, 206, "blood")
        m.chimes(0, 0, 196, 160, 8, 110, ("cyan", "sky", "paneviolet"))
        m.block(0, 0, 200, 30, 210)
    m.put(310, -110, 0, 90, 180, 60, "post")
    m.box(310, -110, 64, 100, 190, 8, "deck")
    m.ear(310, -40, 112, 34)
    m.prism(310, -170, 68, 26, "sky")
    m.block(310, -110, 100, 190, 130)
    m.chest(310, 160, -90)
    m.lantern(-120, -50, 204, 1.1, "brass", True)
    m.lantern(160, -80, 204, 1.1, "brass", True)
    m.light(-20, 60, 160, "9fe4f0")
    return m


def room_inn():
    m = NaiRoom("RoomInn")
    w, d = 1080, 780
    m.shell(w, d)
    m.panels(w, d, (-60, 80, 220))
    m.counter(-360, 200, 280, 64, color="post")
    m.jar(-450, 200, 96, 16, 42, "brass")
    m.jar(-300, 200, 96, 14, 34, "cyan")
    m.shelf(-360, 368, 280, ["bowl", "jar", "glass", "food"])
    m.spot("keeper", -360, 285, 180)
    m.spot("guest", -360, 100, 0)
    for x, y in ((-310, -110), (50, -120)):
        m.rug(x, y, 0, 300, 230, ["violet", "yolk", "ebon"] if x < 0 else ["blood", "yolk", "ebon"])
        m.table(x, y, 190, 90, 36, "cushion")
    m.table(60, 150, 230, 90)
    for i, y in enumerate((250, 20, -210)):
        m.bed(440, y, 100, 205, 90, ["blood", "violet", "blood"][i], spot=False)
        m.spot("bed", 305, y, 90)
        with m.at(360, y + 115):
            if i:
                m.box(80, 0, 55, 240, 7, 110, "post")
    m.chimes(80, 380, 200, 200, 9, 70)
    m.chest(-490, -300, 90, spot=False)
    m.put(-130, -335, 0, 100, 60, 40, "post")
    m.bell(-130, -335, 140, 1.5)
    for s in sides:
        m.put(-130 + s * 40, -335, 40, 8, 8, 104, "blood")
    m.box(-130, -335, 144, 100, 9, 9, "blood")
    m.block(-130, -335, 100, 60, 150)
    for x, y in ((-310, -110), (50, -120), (60, 150)):
        m.lantern(x, y, 206, 1.2, "brass", True)
    return m


def room_hall():
    m = NaiRoom("RoomHall")
    w, d = 1400, 980
    m.shell(w, d)
    m.panels(w, d, (-600, 600))
    with m.at(0, d / 2 - 6):
        organ(m, 520, 17, 230)
        m.box(0, -28, 176, 200, 8, 120, "ebon")
        m.bitmap(0, -34, 176, BELL, 15, {"#": "yolk", "o": "cyan"}, 6)
        for s in sides:
            m.banner(s * 340, -10, 214, 90, 160, "violet", "yolk", BELL, 6.5, {"#": "yolk", "o": "cyan"})
    m.block(0, d / 2 - 20, 520, 40, 220)
    m.rug(0, 60, 0, 420, 520, ["violet", "yolk", "ebon"])
    m.put(0, 290, 0, 230, 80, 74, "post")
    m.box(0, 290, 78, 246, 94, 9, "deck")
    m.prism(70, 290, 83, 20)
    m.box(-50, 286, 84, 60, 46, 3, "paper", rz=0.15)
    m.block(0, 290, 246, 94, 90)
    m.spot("master", 0, 385, 180)
    m.spot("envoy", 0, 180, 0)
    m.board(-460, 440, 0, 190)
    m.spot("keeper", -330, 360, 180)
    # The bowl that holds the last note sung in the room.
    m.put(0, -60, 5, 90, 90, 50, "quartz")
    m.drum(0, -60, 55, 40, 14, "cyan", 10)
    m.drum(0, -60, 69, 58, 16, "cyan", 10)
    m.drum(0, -60, 84, 46, 4, "sky", 10)
    m.block(0, -60, 116, 116, 90)
    m.light(0, -60, 130, "9fe4f0")
    for s in sides:
        for y in (-300, -30, 240):
            m.put(s * 480, y, 0, 44, 44, 18, "stonegrey")
            m.put(s * 480, y, 18, 30, 30, 190, "blood")
            m.put(s * 480, y, 186, 60, 50, 20, "yolk")
            m.block(s * 480, y, 46, 46, 220)
            m.horns(s * 480, y - 22, 150, 0.8)
        m.table(s * 330, -230, 210, 90)
        # Choir benches step up along the side walls.
        for i in range(2):
            m.put(s * (600 + i * 52), -90, 0, 50, 460, 34 + i * 30, "deck")
            m.box(s * (600 + i * 52), -90, 37 + i * 30, 44, 450, 6, "violet")
        m.block(s * 626, -90, 104, 460, 70)
        m.spot("bench", s * 536, -160, -s * 90)
        m.lantern(s * 330, -230, 208, 1.4, "brass", True)
        m.lantern(s * 330, 150, 208, 1.4, "brass", True)
    m.chest(560, 440, 0)
    m.chimes(650, 300, 200, 70, 4, 100)
    m.spot("guest", 170, -300, -30)
    return m


def room_court():
    m = NaiRoom("RoomCourt")
    w, d = 1600, 1160
    m.shell(w, d, gap=200)
    m.panels(w, d, (-680, -540, 540, 680))
    m.put(0, 440, 0, 760, 270, 20, "deck")
    m.put(0, 460, 20, 640, 230, 18, "post")
    m.rug(0, 450, 38, 460, 180, ["blood", "yolk", "ebon"])
    m.block(0, 440, 760, 270, 38)
    with m.at(0, 480, 38):
        m.throne(0, 0, 150, "violet")
    with m.at(0, d / 2 - 6):
        m.box(0, 0, 160, 330, 10, 120, "ebon")
        m.bitmap(0, -8, 164, SUN, 14, {"#": "yolk", "o": "sky"}, 8)
        for s in sides:
            m.horns(s * 120, -14, 150, 1.7)
            m.banner(s * 440, -8, 214, 120, 170, "violet", "yolk", SUN, 11, {"#": "yolk", "o": "cyan"})
            with m.at(s * 270, -8):
                organ(m, 150, 6, 200, 0)
    m.spot("master", 0, 268, 180)
    m.spot("envoy", 0, 130, 0)
    # Three listeners sit before the glass that remembers.
    m.drum(0, -120, 0, 120, 16, "quartz", 14)
    m.prism(0, -120, 16, 62, "sky", 2.6)
    for a in range(5):
        m.prism(76 * cos(a * 1.257), -120 + 76 * sin(a * 1.257), 14, 22, ["cyan", "paneviolet"][a % 2], 2)
    m.round_block(0, -120, 122, 180)
    m.light(0, -120, 170, "9fe4f0")
    for s in sides:
        for y in (-330, -20, 290):
            m.put(s * 440, y, 0, 58, 58, 22, "stonegrey")
            m.put(s * 440, y, 22, 40, 40, 184, "blood")
            m.put(s * 440, y, 90, 48, 48, 18, "yolk")
            m.put(s * 440, y, 188, 76, 60, 22, "yolk")
            m.horns(s * 440, y - 30, 146, 1.0)
            m.block(s * 440, y, 60, 60, 220)
            if y != -20:
                m.lantern(s * 330, y, 206, 1.5, "brass", True)
        m.ear(s * 250, -330, 96, 44, 180)
        m.put(s * 250, -340, 0, 60, 60, 54, "post")
        m.block(s * 250, -335, 90, 120, 140)
        for i in range(2):
            m.put(s * (690 + i * 62), -40, 0, 60, 760, 34 + i * 32, "deck")
            m.box(s * (690 + i * 62), -40, 37 + i * 32, 52, 750, 6, ["violet", "blood"][i])
        m.block(s * 722, -40, 124, 760, 72)
        m.spot("bench", s * 616, -180, -s * 90)
        m.spot("bench", s * 616, 140, -s * 90)
        m.spot("guest", s * 150, -300, 0)
    m.shelf(-690, 545, 170, ["scroll", "glass", "scroll"])
    m.shelf(690, 545, 170, ["glass", "scroll", "glass"])
    m.spot("keeper", 600, 460, 180)
    return m


pieces = [house0(), house1(), house2(), house3(), house4(), shop0(), shop1(), shop2(), inn(), hall(), court(), landmark(), tower(),
          wall(), wall_tower(), gate(), well(), stall0(), stall1(), lamp(), fence(), prop0(), prop1(), prop2(), prop3(), prop4(),
          prop5(), dock(), bridge(), room_house(), room_shop(), room_inn(), room_hall(), room_court()]

if __name__ == "__main__":
    run("Nai", pieces, "7d9150")
