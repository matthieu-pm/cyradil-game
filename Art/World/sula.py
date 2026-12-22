"""Sula Admiralty: white barrel vaults and blue doors riding stone hulls above the salt pans, after Oia and Piran.

blender -b --factory-startup --python-exit-code 1 -P Art/World/sula.py -- --sheet
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit_east import Asset, Room, run, sides

# Two crossed salt rakes over a crystal.
RAKES = ["##.......##", ".##.....##.", "..##...##..", "...##.##...", "....###....", "...##o##...", "..##ooo##..", ".##..o..##.",
         "####...####", "#.#.....#.#"]
ANCHOR = ["...#...", "..#.#..", "...#...", ".#####.", "...#...", "#..#..#", "##.#.##", ".#####.", "...#..."]
WAVES = ["..##....", ".#..#...", "#....###"]


class Sula(Asset):
    paint = {
        "white": "f3efe6 ebe7dc f7f4ec",
        "shade": "d9d6cf cfccc6",
        "blue": "2b62b6 3570c2 2657a4",
        "dome": "2f68bf 3570c6",
        "sea": "4aa3c0 58b0ca",
        "aqua": "6fc0c6",
        "blush": "e3a68e dd9b83",
        "honey": "e6bd74 dfb267",
        "basalt": "4d4853 57515d 443f4a 605964",
        "tuff": "8f5546 9c6152 824b3e",
        "deck": "a9855f b28e67 9d7a55",
        "tar": "3a3236 453b3f",
        "salt": "ffffff fafcfb",
        "brine": "a9dbdb 9ad2d6 b5e0dc",
        "rose": "d8b3bf cfa5b4",
        "bloom": "d3408c c23380 e0599f",
        "sail": "f6ecd6 efe3c8",
        "pave": "cfc9c0 c4beb5 d8d3ca",
        "ropeblue": "2b62b6",
    }

    # Hulls ----------------------------------------------------------------------------------------

    def hull(self, w, d, h, bow=130, tiers=3, stern=True, ribs=True):
        """A stone boat along X with its deck at h: flared courses, stepped bows, timber wales and rocker stones."""
        for k in range(tiers):
            f = 0.88 + 0.12 * (k + 1) / tiers
            z, t = k * h / tiers, h / tiers
            c = "basalt" if k != 1 else "tuff"
            n = max(3, round(w / 190))
            for i in range(n):
                self.put(((i + 0.5) / n - 0.5) * w * f, 0, z, w * f / n - 2, d * f, t - 1.5, c)
            self.put(0, 0, z, w * f - 8, d * f - 8, t, "basalt")
            for s in sides if stern else (1,):
                for i in range(4):
                    a = 1 - (i + 0.5) / 4.6
                    self.put(s * (w * f / 2 + (i + 0.5) * bow * f / 4), 0, z, bow * f / 4 + 1, d * f * a, t - 1, c)
        for s in sides:
            self.beam((-w / 2, s * d / 2, h - 9), (w / 2, s * d / 2, h - 9), 17, "tar", 14)
            for t in sides if stern else (1,):
                self.beam((t * w / 2, s * d / 2, h - 9), (t * (w / 2 + bow), s * d * 0.05, h - 5), 17, "tar", 14)
        for t in sides if stern else (1,):
            for i in range(4):
                a = 1 - (i + 0.5) / 4.6
                self.put(t * (w / 2 + (i + 0.5) * bow / 4), 0, h - 1, bow / 4 - 3, d * a - 26, 7, "deck")
            self.put(t * (w / 2 + bow * 0.98), 0, h * 0.2, 30, 34, h * 1.25, "tar")
            self.put(t * (w / 2 + bow * 0.98), 0, h * 1.45, 36, 40, 12, "deck")
        if ribs:
            for i in range(round(w / 150)):
                x = ((i + 0.5) / round(w / 150) - 0.5) * w
                self.box(x, -d / 2 + 2, h * 0.55, 15, 20, h * 0.9, "tar", rx=-0.12)
        self.put(0, 0, h, w - 10, d - 10, 5, "pave")
        self.block(0, 0, w, d, h)
        for t in sides if stern else (1,):
            self.block(t * (w / 2 + bow * 0.3), 0, bow * 0.6, d * 0.62, h)

    def disc(self, x, y, z, r, thick, color, n=12):
        """An upright round plate facing south."""
        c = self.tint(color)
        for i in range(n // 2):
            self.box(x, y, z, 2 * r, thick, 2 * r * 0.2679 if n == 12 else 2 * r * 0.4142, c, ry=i * 2 * pi / n)
            if color in ("lamp", "light"):
                self.parts[-1] = (*self.parts[-1][:-1], True)

    # Openings -------------------------------------------------------------------------------------

    def arch_door(self, x=0, z=0, w=100, h=215, color="blue", frame="shade", step=True):
        r = w / 2
        self.disc(x, -2, z + h - r, r + 13, 12, frame)
        self.box(x, -2, z + (h - r) / 2, w + 26, 12, h - r, frame)
        self.disc(x, -5, z + h - r, r, 12, "tar")
        self.disc(x, -7, z + h - r, r - 6, 12, color)
        for i in range(4):
            self.box(x + (i - 1.5) * w / 4, -6, z + (h - r) / 2, w / 4 - 2, 13, h - r, color)
        for t in (0.25, 0.7):
            self.box(x, -13, z + (h - r) * t, w - 8, 3, 7, "tar")
        self.box(x + w * 0.3, -15, z + h * 0.42, 8, 6, 10, "brass")
        if step:
            self.box(x, -22, z + 5, w + 50, 44, 10, "pave")

    def window(self, x, z, w=54, h=84, arch=True, lit=False, shutters=False, color="blue"):
        """A small deep window with a blue frame."""
        r = w / 2
        if arch:
            self.disc(x, -1, z + h / 2, r + 9, 8, "shade", 8)
            self.disc(x, -3, z + h / 2, r, 8, "light" if lit else "tar", 8)
        self.box(x, -1, z, w + 18, 8, h, "shade")
        self.box(x, -3, z, w, 8, h, "light" if lit else "tar")
        for s in sides:
            self.box(x + s * (r - 3), -6, z, 6, 7, h, color)
            if shutters:
                self.box(x + s * (w * 0.78), -6, z, w * 0.5, 6, h, color)
                for i in range(3):
                    self.box(x + s * (w * 0.78), -9, z + (i - 1) * h * 0.3, w * 0.4, 4, 4, "sea")
        self.box(x, -6, z, 5, 7, h, color)
        self.box(x, -6, z + h * 0.1, w, 7, 5, color)
        self.box(x, -9, z - h / 2 - 4, w + 24, 18, 8, "white")

    def porthole(self, x, z, r=24, lit=False):
        self.disc(x, -2, z, r + 9, 8, "blue", 8)
        self.disc(x, -5, z, r, 8, "light" if lit else "tar", 8)
        self.box(x, -10, z, 2 * r, 4, 5, "white")
        self.box(x, -10, z, 5, 4, 2 * r, "white")

    # Masses ---------------------------------------------------------------------------------------

    def cell(self, w, l, h, z=0, color="white", rim="white", front=True, eye=True, skylights=1):
        """One vaulted room along Y with a rounded front: walls to h, then a half barrel."""
        r = w / 2
        self.put(0, 0, z, w, l, h, color)
        self.vault(0, 0, z + h, r, l - 6, color, "y", 16)
        n = 12
        for end in (-1, 1) if front else ():
            for i in range(n):
                a = pi * (i + 0.5) / n
                self.box((r + 4) * cos(a), end * (l / 2 - 13), z + h + (r + 4) * sin(a), 20, 34, 2 * (r + 14) * 0.1317 + 2, rim, ry=-a)
            for s in sides:
                self.put(s * (r + 2), end * (l / 2 - 13), z, 16, 34, h + 4, rim)
        if eye:
            with self.at(0, -l / 2, z):
                self.porthole(0, h + r * 0.42, min(30, r * 0.17), True)
        for i in range(skylights):
            y = ((i + 0.6) / skylights - 0.5) * l * 0.7
            self.put(0, y, z + h + r - 12, 54, 54, 34, "white")
            self.put(0, y, z + h + r + 22, 38, 38, 4, "sea")

    def flat(self, w, l, h, z=0, color="white", rail=40, trim="white", floor="pave"):
        """A flat-roofed block with a softened parapet."""
        self.put(0, 0, z, w, l, h, color)
        self.put(0, 0, z + h, w - 36, l - 36, 4, floor)
        for s in sides:
            self.put(0, s * (l / 2 - 10), z + h - 2, w + 4, 24, rail, color)
            self.put(s * (w / 2 - 10), 0, z + h - 2, 24, l + 4, rail, color)
            self.put(0, s * (l / 2 - 10), z + h + rail - 2, w - 4, 15, 6, trim)
            self.put(s * (w / 2 - 10), 0, z + h + rail - 2, 15, l - 4, 6, trim)

    def cupola(self, x, y, z, r, drum=40, cross=True, windows=0, n=16, steps=9):
        self.drum(x, y, z, r * 1.06, drum, "white", n)
        self.drum(x, y, z + drum, r * 1.12, 10, "shade", n)
        with self.at(x, y):
            for i in self.around(r * 1.06, windows or 1):
                if windows:
                    self.box(0, -1, z + drum * 0.5, r * 0.18, 6, drum * 0.62, "tar")
                    self.box(0, -4, z + drum * 0.5, 4, 5, drum * 0.62, "blue")
        self.dome(x, y, z + drum + 8, r, r * 0.92, "dome", n, steps)
        self.drum(x, y, z + drum + 4 + r * 0.92, r * 0.16, 18, "white", 8)
        if cross:
            self.put(x, y, z + drum + 20 + r * 0.92, 7, 7, 46, "gold")
            self.prism(x, y, z + drum + 56 + r * 0.92, 12, "salt")

    def prism(self, x, y, z, s, color="salt", h=2.2):
        self.box(x, y, z + s * h / 2, s, s, s * h * 0.66, color, rz=pi / 4)
        self.box(x, y, z + s * h / 2, s * 0.6, s * 0.6, s * h, color, rz=pi / 4)

    def flue(self, x, y, z, h=60, w=40):
        """A white chimney with pierced sides."""
        self.put(x, y, z, w, w, h, "white")
        self.put(x, y, z + h, w + 12, w + 12, 8, "white")
        for s in sides:
            for t in sides:
                self.put(x + s * w * 0.36, y + t * w * 0.36, z + h + 8, 10, 10, 18, "white")
        self.put(x, y, z + h + 8, w * 0.4, w * 0.4, 6, "tar")
        self.put(x, y, z + h + 26, w + 12, w + 12, 8, "white")

    def stairs(self, x, y, z, w=130, base=0, tread=30, walls=True):
        """White steps down to the south from (y, z). Returns the y of the foot."""
        n = max(2, round((z - base) / 20))
        for i in range(n):
            k = (z - base) * (n - i) / (n + 1)
            self.put(x, y - (i + 0.5) * tread, base, w, tread + 1, k, "white" if i % 2 else "pave")
            if base == 0:
                self.block(x, y - (i + 0.5) * tread, w, tread, k)
        if walls:
            for s in sides:
                for i in range(n):
                    k = (z - base) * (n - i) / (n + 1)
                    self.put(x + s * (w / 2 + 9), y - (i + 0.5) * tread, base, 19, tread + 1, k + 26, "white")
                self.block(x + s * (w / 2 + 9), y - n * tread / 2, 19, n * tread, z * 0.6 + 40)
        return y - n * tread

    def flower(self, x, y, z, s=1.0, color="bloom"):
        self.jar(x, y, z, 22 * s, 40 * s, "clay")
        self.plant(x, y, z + 32 * s, 32 * s, 50 * s, "leaf", 6, color)

    def vine(self, x, y, z, w, drop=110, n=12):
        """Bougainvillea spilling over a wall."""
        for i in range(n):
            u, k = self.rng.uniform(-w / 2, w / 2), self.rng.random()
            s = self.rng.uniform(26, 46)
            self.box(x + u, y - self.rng.uniform(4, 16), z - k * drop * (1 - abs(u) / w), s, 20, s * 0.8, "bloom" if i % 4 else "leaf",
                     ry=self.rng.uniform(-0.5, 0.5))

    def pergola(self, x, y, z, w, d, h=210, cover="bloom"):
        for s in sides:
            for t in sides:
                self.put(x + s * (w / 2 - 10), y + t * (d / 2 - 10), z, 18, 18, h, "white")
            self.box(x, y + s * (d / 2 - 10), z + h + 6, w + 30, 12, 12, "deck")
        n = round(w / 42)
        for i in range(n):
            self.box(x + ((i + 0.5) / n - 0.5) * w, y, z + h + 17, 9, d + 34, 10, "deck")
        for i in range(round(w * d / 2300)):
            s = self.rng.uniform(24, 42)
            self.box(x + self.rng.uniform(-w, w) * 0.47, y + self.rng.uniform(-d, d) * 0.47, z + h + 28, s, s, 16,
                     cover if i % 3 else "leaf", rz=self.rng.random() * 3)

    def oar(self, x, y, z, h=260, color="blue", lean=0.0, turn=0):
        """A carved voting oar standing on its handle."""
        with self.at(x, y, z, turn):
            top = (lean * h, 0, h * 0.62)
            self.beam((0, 0, 0), top, 9, "deck")
            self.box(lean * h * 0.81, 0, h * 0.81, 27, 8, h * 0.4, color, ry=lean)
            for k in range(2):
                self.box(lean * h * (0.74 + 0.14 * k), -4, h * (0.74 + 0.14 * k), 15, 5, 15, "salt", ry=lean + pi / 4)

    def heap(self, x, y, z, r, h, color="salt", n=10, steps=6):
        super().heap(x, y, z, r, h, color, n, steps)

    def rake(self, x, y, z, length=200, turn=0, lean=0.5):
        with self.at(x, y, z, turn):
            self.beam((0, 0, 6), (length * cos(lean), 0, length * sin(lean)), 7, "deck")
            self.box(0, 0, 8, 8, 86, 22, "deck")

    def net(self, x, y, z, w, h, turn=0):
        """A net hung to dry with cork floats."""
        with self.at(x, y, z, turn):
            n = round(w / 26)
            for i in range(n + 1):
                self.box((i / n - 0.5) * w, 0, h / 2, 3, 3, h, "ropeblue" if i % 3 == 0 else "rope")
            for i in range(round(h / 26)):
                self.box(0, 0, h - i * 26, w, 3, 3, "rope")
            for i in range(round(w / 50)):
                self.box((i + 0.5) / round(w / 50) * w - w / 2, 0, h + 3, 15, 13, 13, ["bloom", "honey", "white"][i % 3])


class SulaRoom(Room, Sula):
    looks = {"floor": "pave", "wall": "white", "trim": "white", "top": "deck", "leg": "tar", "cloth": "blue", "accent": "white"}

    def niches(self, xs, d, lit=True):
        with self.at(0, d / 2):
            for i, x in enumerate(xs):
                self.disc(x, -2, 146, 36, 8, "sea" if i % 2 else "shade")
                self.box(x, -2, 116, 72, 8, 60, "sea" if i % 2 else "shade")
                self.box(x, -12, 84, 88, 28, 7, "white")
                if i % 2:
                    self.jar(x, -14, 88, 13, 38, "blue")
                else:
                    self.lantern(x, -16, 112, 0.8, "brass")

    def dado(self, w, d):
        """Blue skirting with a painted wave line."""
        self.box(0, d / 2 - 2, 22, w, 6, 44, "blue")
        for i in range(round(w / 56)):
            self.box((i + 0.5) * 56 - w / 2, d / 2 - 5, 48 + (i % 2) * 8, 40, 5, 7, "sea")
        for s in sides:
            self.box(s * (w / 2 - 2), 0, 22, 6, d, 44, "blue")


# Houses -----------------------------------------------------------------------------------------------


def house0():
    """One vault on a small hull, for a rower who owns a door and two windows."""
    m = Sula("House0", 780, 700)
    m.hull(560, 560, 78, 110)
    with m.at(0, 70, 78):
        m.cell(360, 400, 190)
        with m.at(0, -200):
            m.arch_door(0, 0, 92, 196)
            for s in sides:
                m.window(s * 112, 122, 46, 74, True, s > 0)
        m.block(0, 0, 370, 410, 380)
        m.flue(-120, 110, 330, 60)
    for s in sides:
        m.put(s * 180, -262, 82, 190, 22, 44, "white")
        m.block(s * 180, -262, 190, 22, 130)
    m.flower(-215, -215, 83, 1.0)
    m.oar(222, -120, 82, 240, "blue", 0.05)
    m.put(235, 40, 82, 60, 130, 38, "white")
    m.sack(235, 20, 120, 0.9, "salt", 80, "blue")
    m.vine(-160, -128, 300, 90, 120, 10)
    foot = m.stairs(0, -278, 78, 130)
    m.door = (0, foot)
    m.lantern(76, -146, 250, 1, "brass", True)
    return m


def house1():
    """Two vaults of different years with a stair to the roof between them."""
    m = Sula("House1", 1080, 780)
    m.hull(860, 620, 84, 110)
    with m.at(-190, 60, 84):
        m.cell(400, 460, 200, rim="blush", skylights=2)
        with m.at(0, -230):
            m.arch_door(0, 0, 100, 208)
            for s in sides:
                m.window(s * 128, 128, 50, 80, True, s < 0)
        m.block(0, 0, 410, 470, 410)
    with m.at(215, 120, 84):
        m.cell(300, 340, 150, skylights=1)
        with m.at(0, -170):
            m.arch_door(-40, 0, 80, 170, "sea")
            m.window(80, 104, 44, 60, False, True)
        m.block(0, 0, 310, 350, 310)
    with m.at(390, 120, 84):
        for i in range(8):
            m.put(0, -150 + i * 36, 0, 66, 37, 26 * (i + 1), "white" if i % 2 else "pave")
        m.block(0, 0, 70, 330, 160)
    m.flue(-290, 190, 420, 60)
    m.flue(150, 220, 340, 46, 34)
    m.vine(20, -112, 330, 110, 170, 14)
    # A drying line of octopus and washing across the terrace.
    m.put(80, -250, 88, 10, 10, 170, "deck")
    m.put(400, -250, 88, 10, 10, 170, "deck")
    m.box(240, -250, 252, 320, 4, 4, "rope")
    for i, c in enumerate(("white", "sea", "bloom", "white", "blue")):
        m.box(120 + i * 60, -250, 214, 46, 4, 70 + i % 2 * 20, c)
    for x, s in ((-390, 1.1), (-340, 0.8)):
        m.flower(x, -250, 89, s)
    foot = m.stairs(-190, -308, 84, 150)
    m.door = (-190, foot)
    m.lantern(-108, -188, 270, 1, "brass", True)
    return m


def house2():
    """A captain's house: two tall storeys, a blush front, a balcony and a small blue lantern dome."""
    m = Sula("House2", 960, 820)
    m.hull(720, 640, 96, 120)
    with m.at(0, 60, 96):
        m.flat(560, 460, 520, 0, "blush", 44)
        for z in (252, 512):
            m.box(0, 0, z, 584, 484, 16, "white")
        with m.face(0, 560, 460):
            for s in sides:
                m.put(s * 268, -8, 0, 30, 22, 520, "white")
                m.window(s * 160, 134, 64, 104, True, s < 0)
                m.window(s * 160, 384, 64, 110, False, s > 0, True)
            m.arch_door(0, 0, 112, 226)
            m.arch_door(0, 262, 90, 196, "blue", step=False)
            m.box(0, -44, 260, 230, 90, 12, "white")
            for i in range(9):
                m.put(-104 + i * 26, -84, 266, 7, 7, 60, "blue")
            m.box(0, -84, 330, 224, 10, 9, "blue")
            for s in sides:
                m.box(s * 108, -44, 330, 8, 84, 9, "blue")
                m.beam((s * 80, -78, 252), (s * 80, 0, 200), 12, "white")
            m.vine(-250, -10, 480, 90, 230, 14)
        for f in (1, 3):
            with m.face(f, 560, 460):
                for x in (-120, 120):
                    m.window(x, 134, 54, 90, True)
                    m.window(x, 384, 54, 100, False, x > 0, True)
        m.cupola(-120, 60, 524, 100, 60, windows=8, n=12, steps=7)
        m.flue(190, 150, 520, 90)
        m.pergola(150, -90, 526, 190, 160, 150)
        m.block(0, 0, 580, 480, 700)
    m.flower(-290, -230, 101, 1.2)
    m.flower(290, -230, 101, 1.2, "white")
    foot = m.stairs(0, -318, 96, 170)
    m.door = (0, foot)
    for s in sides:
        m.lantern(s * 92, -210, 290, 1.1, "brass", s < 0)
    return m


def house3():
    """A family cluster: one vault set across another, a courtyard under flowers and a cistern dome."""
    m = Sula("House3", 1180, 960)
    m.hull(940, 800, 70, 120)
    with m.at(60, 230, 70):
        with m.at(0, 0, 0, 90):
            m.cell(320, 720, 210, eye=False, skylights=3)
        with m.at(0, -160):
            for x in (-230, 230):
                m.window(x, 130, 54, 80, True, x > 0)
            m.arch_door(60, 0, 96, 200)
        m.block(0, 0, 730, 330, 380)
    with m.at(-300, -90, 70):
        m.cell(280, 420, 170, rim="honey", skylights=1)
        with m.at(0, -210):
            m.arch_door(0, 0, 84, 182, "sea")
            m.window(92, 110, 40, 60)
        m.block(0, 0, 290, 430, 320)
    m.pergola(30, -20, 75, 260, 190)
    m.put(30, 0, 75, 150, 70, 40, "deck")
    m.box(30, 0, 118, 140, 60, 5, "white")
    with m.at(330, -130, 70):
        m.drum(0, 0, 0, 130, 60, "white", 14)
        m.dome(0, 0, 60, 122, 70, "white", 14, 5)
        m.put(0, 0, 124, 40, 40, 18, "blue")
        m.round_block(0, 0, 130, 110)
    for i, (x, y) in enumerate(((180, -330), (240, -340), (400, -320), (-120, -345))):
        m.flower(x, y, 75, 0.9 + i % 2 * 0.3, ["bloom", "white", "honey"][i % 3])
    m.put(300, -390, 70, 330, 20, 40, "white")
    m.flue(320, 300, 380, 60)
    foot = m.stairs(30, -398, 70, 160)
    m.block(300, -390, 330, 22, 116)
    m.door = (30, foot)
    m.lantern(180, 44, 260, 1, "brass", True)
    m.oar(-440, -330, 74, 250, "blue", 0.04)
    m.oar(-410, -340, 74, 230, "bloom", -0.03)
    return m


def house4():
    """A salter's house: a long store vault, a loading hatch and a slope of drying salt."""
    m = Sula("House4", 1160, 760)
    m.hull(900, 600, 90, 130)
    with m.at(0, 70, 90):
        with m.at(0, 0, 0, 90):
            m.cell(380, 820, 170, eye=False, rim="shade", skylights=4)
        with m.at(0, -190):
            m.arch_door(-250, 0, 104, 206)
            m.window(-390, 126, 46, 70, True, True)
            for x in (-90, 60):
                m.window(x, 126, 52, 74, True, x < 0)
            # The hatch and chute.
            m.box(260, -3, 120, 170, 10, 170, "tar")
            for s in sides:
                m.box(260 + s * 60, -14, 120, 60, 8, 170, "blue", rz=s * 0.3)
            m.beam((260, -10, 60), (260, -160, -56), 14, "deck", 130)
            for s in sides:
                m.beam((260 + s * 66, -10, 74), (260 + s * 66, -160, -42), 26, "deck", 8)
            m.box(260, -40, 250, 12, 100, 12, "tar")
            m.box(260, -84, 206, 4, 4, 80, "rope")
            m.sack(260, -84, 140, 1.0, "white", 0, "blue")
        m.block(0, 0, 830, 390, 370)
    m.heap(260, -330, 0, 120, 88)
    m.round_block(260, -340, 100, 80)
    m.rake(170, -400, 10, 190, 150, 0.35)
    for x in (-60, 20):
        m.barrel(x, -190, 94, 30, 70, "deck", "blue", "salt")
    m.flower(-420, -190, 95, 1.1)
    m.flue(-330, 150, 400, 70)
    m.vine(-150, -124, 260, 120, 130, 12)
    foot = m.stairs(-250, -298, 90, 150)
    m.door = (-250, foot)
    m.lantern(-168, -148, 270, 1, "brass", True)
    return m


# Shops ------------------------------------------------------------------------------------------------


def open_cell(m, w, l, h, color="white", rim="blue"):
    """A vaulted shop open to the south: back, sides and a barrel carried on them."""
    r = w / 2
    m.put(0, 0, 0, w - 40, l - 20, 12, "pave")
    for s in sides:
        m.put(s * (r - 25), 0, 0, 50, l, h, color)
        m.block(s * (r - 25), 0, 50, l, h + r)
    m.put(0, l / 2 - 20, 0, w, 40, h + r * 0.6, color)
    m.block(0, l / 2 - 20, w, 40, h)
    # The barrel is a shell, so the camera can look in under the front arch.
    n = 14
    for i in range(n):
        a = pi * (i + 0.5) / n
        m.box((r - 14) * cos(a), 0, h + (r - 14) * sin(a), 30, l, 2 * r * 0.1125 + 3, color, ry=-a)
        m.box((r + 5) * cos(a), -l / 2 + 16, h + (r + 5) * sin(a), 24, 46, 2 * (r + 17) * 0.1125 + 2, rim, ry=-a)
    for s in sides:
        m.put(s * (r + 4), -l / 2 + 16, 0, 24, 46, h, rim)


def shop0():
    """The salt seller."""
    m = Sula("Shop0", 860, 740)
    with m.at(0, 60):
        open_cell(m, 560, 560, 170)
        for i in range(3):
            m.heap(-150 + i * 150, 140, 12, 86, 100 + i % 2 * 30, ["salt", "rose", "salt"][i])
        m.block(0, 150, 460, 170, 100)
        m.box(0, -262, 330, 210, 20, 100, "deck")
        m.bitmap(0, -276, 330, RAKES, 8.4, {"#": "blue", "o": "salt"}, 6)
    for s in sides:
        with m.at(s * 186, -268):
            m.put(0, 0, 0, 220, 100, 58, "white")
            m.box(0, 0, 62, 232, 112, 9, "blue")
            m.block(0, 0, 232, 112, 90)
            for i in range(3):
                m.basket(-72 + i * 72, 4, 66, 31, 18, None)
                m.heap(-72 + i * 72, 4, 82, 28, 34, ["salt", "rose", "honey", "salt", "aqua", "salt"][i + (3 if s > 0 else 0)], 8, 4)
        for i in range(3):
            m.sack(s * (350 + i % 2 * 40), 240 - i * 90, 0, 1.4, "white", i * 11, "blue")
        m.block(s * 366, 150, 100, 260, 70)
        m.heap(s * 366, -120, 0, 58, 84)
        m.round_block(s * 366, -120, 50, 70)
    m.rake(320, -190, 6, 210, 60, 0.6)
    m.lantern(0, -180, 230, 1.2, "brass", True)
    m.door = (0, -200)
    return m


def shop1():
    """The fishmonger and sponge diver."""
    m = Sula("Shop1", 900, 700)
    w, d, h = 820, 480, 270
    with m.at(0, 80):
        m.put(0, d / 2 - 22, 0, w, 44, h, "white")
        for s in sides:
            m.put(s * (w / 2 - 25), 0, 0, 50, d, h, "white")
            m.block(s * (w / 2 - 25), 0, 50, d, h)
            with m.at(s * w / 2, 0, 0, s * 90):
                m.porthole(-90, 160, 28)
                m.porthole(90, 160, 28, True)
        m.block(0, d / 2 - 22, w, 44, h)
        m.put(0, 0, 0, w - 60, d - 20, 10, "pave")
        m.put(0, -d / 2 + 24, h - 40, w, 48, 40, "blue")
        with m.at(0, 0, h - 12):
            m.flat(w, d, 12, 0, "white", 36, "blue")
        m.cupola(-230, 20, h, 110, 40, windows=0, n=14, steps=7)
        with m.at(0, -d / 2):
            m.awning(0, 0, 250, 700, 120, 46, ["blue", "white"], 12, "deck")
        # A wooden fish over the door.
        with m.at(150, -d / 2 + 10, h + 100):
            m.put(0, 6, -70, 12, 12, 60, "tar")
            for x, a, b in ((-70, 50, 34), (-26, 60, 66), (28, 60, 74), (74, 44, 48)):
                m.box(x, 0, 0, a, 16, b, "sea")
            for s in sides:
                m.box(-108, 0, s * 18, 50, 14, 26, "blue", ry=s * 0.6)
            m.box(74, -9, 8, 12, 5, 12, "white")
            m.box(20, -10, -8, 50, 4, 8, "white")
        for i in range(6):
            m.box(-260 + i * 104, d / 2 - 50, 150, 70, 10, 110, ["honey", "sea", "blush"][i % 3])
            m.plant(-260 + i * 104, d / 2 - 66, 100, 30, 30, "honey", 4)
    for s in sides:
        with m.at(s * 200, -240):
            m.put(0, 0, 0, 270, 96, 54, "white")
            m.box(0, -6, 62, 280, 108, 8, "sea", rx=0.1)
            m.block(0, 0, 280, 108, 80)
            for i in range(10):
                if s < 0:
                    m.box(-108 + i % 5 * 54, 20 - i // 5 * 44, 74 - i // 5 * 4, 16, 38, 9, "fish", rz=0.3)
                    m.box(-108 + i % 5 * 54 + 8, -4 - i // 5 * 44, 73 - i // 5 * 4, 18, 9, 7, "fish", rz=0.3 + pi / 4)
                else:
                    m.plant(-108 + i % 5 * 54, 20 - i // 5 * 44, 66, 18, 20, ["honey", "blush"][i % 2], 3)
    m.basket(380, -230, 0, 34, 30, "fish")
    m.basket(385, -160, 0, 30, 26, "blush")
    m.block(382, -196, 70, 140, 50)
    m.lantern(0, -230, 190, 1.1, "brass", True)
    m.door = (0, -170)
    return m


def shop2():
    """The oar carver and chandler."""
    m = Sula("Shop2", 980, 740)
    with m.at(-140, 70):
        open_cell(m, 520, 560, 180, "honey", "white")
        m.put(-90, -130, 12, 200, 70, 66, "deck")
        m.block(-90, -130, 200, 76, 100)
        m.beam((-190, -135, 88), (-60, -125, 88), 12, "honey")
        m.box(-20, -122, 88, 90, 10, 32, "honey", rz=0.08)
        for i in range(7):
            m.box(-150 + i * 34, -186 - i % 3 * 14, 14, 13, 9, 4, "honey", rz=i)
        m.barrel(170, -120, 12, 30, 70, "deck", "blue")
        for i in range(4):
            m.oar(156 + i * 11, -120 + i % 2 * 12, 20, 200 + i * 12, ["blue", "bloom", "sea", "white"][i], (i - 1.5) * 0.06)
        m.block(170, -120, 62, 62, 90)
        for i in range(4):
            m.box(-90 + i * 60, 232, 160, 34, 8, 190, ["blue", "bloom", "sea", "white"][i])
    with m.at(320, 130):
        m.flat(280, 420, 230, 0, "white", 36, "blue")
        m.block(0, 0, 290, 430, 270)
        with m.at(0, -210):
            m.window(0, 130, 80, 90, False, True, True)
    # Oars stand along the side like a palisade.
    m.box(320, -120, 90, 280, 16, 14, "tar")
    m.box(320, -120, 190, 280, 16, 14, "tar")
    for i in range(7):
        m.oar(200 + i * 40, -136, 0, 290 + i % 3 * 24, ["blue", "bloom", "sea", "honey", "white"][i % 5])
    m.block(320, -130, 290, 40, 290)
    with m.at(-140, -260):
        for s in sides:
            m.put(s * 200, 0, 0, 110, 70, 50, "tar")
            m.drum(s * 200, 0, 50, 30, 10, "rope", 10)
            m.drum(s * 200, 0, 60, 34, 12, "rope", 10)
            m.drum(s * 200, 0, 72, 30, 10, "rope", 10)
            m.block(s * 200, 0, 110, 80, 90)
    # A half-finished blade as long as a boat.
    for x in (60, 260):
        m.put(x, -290, 0, 16, 70, 56, "deck")
    m.beam((-30, -290, 66), (230, -290, 66), 12, "honey")
    m.beam((220, -290, 66), (400, -290, 66), 9, "honey", 54)
    m.block(200, -290, 420, 70, 76)
    m.box(-140, -196, 372, 190, 16, 74, "blue")
    m.beam((-215, -208, 372), (-150, -208, 372), 8, "white")
    m.beam((-150, -208, 372), (-64, -208, 372), 26, "white", 5)
    m.lantern(-140, -170, 240, 1.2, "brass", True)
    m.door = (-140, -190)
    return m


# Great buildings --------------------------------------------------------------------------------------


def inn():
    """The harbour inn: vaults stepping up two terraces, tables under a sail and a pool of sea water."""
    m = Sula("Inn", 1700, 1300)
    m.hull(1380, 980, 80, 160)
    with m.at(0, 0, 80):
        with m.at(0, 250):
            m.flat(1240, 420, 270, 0, "white", 40, "white")
            m.block(0, 0, 1250, 430, 700)
            with m.at(0, -210):
                m.arch_door(0, 0, 124, 236)
                for x in (-520, -390, -250, 250, 390, 520):
                    m.window(x, 140, 60, 96, True, x % 260 == 0)
            for x, w, l, c in ((-430, 300, 330, "white"), (-120, 260, 300, "blush"), (170, 260, 300, "honey")):
                with m.at(x, 40, 270):
                    m.cell(w, l, 130, 0, "white", c, skylights=1)
                    with m.at(0, -l / 2):
                        m.window(0, 86, 50, 74, True, x < 0)
            m.cupola(470, 40, 272, 150, 80, windows=10, n=16, steps=9)
            m.vine(-560, -214, 290, 110, 200, 16)
            for x in (-300, 20, 330):
                m.flower(x, -160, 276, 0.9, ["bloom", "white", "honey"][x % 3])
        # Terrace
        for x in (-470, -230):
            m.drum(x, -170, 5, 10, 60, "white", 8)
            m.drum(x, -170, 65, 58, 7, "blue", 12)
            for a in range(3):
                m.put(x + 86 * cos(a * 2.1), -170 + 86 * sin(a * 2.1), 5, 34, 34, 40, "deck")
            m.round_block(x, -170, 60, 80)
        for i in range(6):
            m.beam((-590 + i * 90, -60, 250), (-590 + i * 90, -290, 200), 5, "sail" if i % 2 else "blue", 90)
        for x in (-620, -100):
            m.put(x, -290, 5, 12, 12, 200, "deck")
        m.put(330, -190, 5, 420, 240, 16, "white")
        m.put(330, -190, 8, 380, 200, 16, "aqua")
        for i in range(5):
            m.box(200 + i * 62, -190 + (i % 2) * 40, 25, 46, 5, 1, "salt")
        m.block(330, -190, 420, 240, 40)
        for x in (180, 330, 480):
            m.put(x, -360, 5, 60, 130, 22, "deck")
            m.box(x, -360, 30, 54, 120, 7, "blue")
        for s in sides:
            m.put(s * 410, -474, 5, 560, 20, 50, "white")
            m.block(s * 410, -474, 560, 22, 60, 0)
    foot = m.stairs(0, -488, 80, 240, tread=36)
    m.door = (0, foot)
    for s in sides:
        m.lantern(s * 88, 20, 310, 1.3, "brass", True)
        m.put(s * 142, -490, 0, 44, 44, 180, "white")
        m.lantern(s * 142, -490, 212, 1.3, "brass", True)
    # The sign: a bowl with a chip in it, on a mast.
    m.put(-640, -400, 80, 16, 16, 330, "deck")
    m.drum(-640, -400, 410, 26, 12, "blue", 10)
    m.drum(-640, -400, 422, 46, 20, "blue", 10)
    m.drum(-640, -400, 442, 60, 16, "white", 10)
    m.put(-610, -444, 446, 26, 26, 18, "blue")
    return m


def bell_wall(m, w, h, bells=3, z=0):
    """A white wall pierced for bells, narrowing to the top."""
    n = bells
    m.put(0, 0, z, w, 56, h * 0.42, "white")
    m.put(0, 0, z + h * 0.42, w + 20, 70, 12, "white")
    pitch = w / n
    for i in range(n + 1):
        m.put((i / n - 0.5) * (w - 22), 0, z + h * 0.42, 24, 50, h * 0.3, "white")
    for i in range(n):
        x = ((i + 0.5) / n - 0.5) * (w - 22)
        m.box(x, 0, z + h * 0.68, 7, 7, 26, "tar")
        for f, t in ((0.5, 0), (0.75, 12), (1.1, 28)):
            m.drum(x, 0, z + h * 0.62 - t, pitch * 0.24 * f, 16, "brass", 8)
        for s in sides:
            m.box(x + s * pitch * 0.32, 0, z + h * 0.7, pitch * 0.24, 50, pitch * 0.24, "white", ry=pi / 4)
    m.put(0, 0, z + h * 0.72, w + 14, 64, 26, "white")
    m.put(0, 0, z + h * 0.72 + 26, w * 0.6, 52, h * 0.14, "white")
    m.put(0, 0, z + h * 0.86 + 26, w * 0.24, 46, h * 0.1, "white")
    m.box(0, 0, z + h * 0.98 + 26, 9, 9, 54, "gold")
    m.prism(0, 0, z + h * 1.02 + 34, 17, "salt")


def hall():
    """The Salt Sisters' house: a blue dome between vaulted dormitories, a wall of bells and a working pan at the door."""
    m = Sula("Hall", 2200, 1600)
    m.hull(1860, 1300, 90, 170, 3)
    with m.at(0, 0, 90):
        with m.at(0, 250):
            m.flat(880, 700, 360, 0, "white", 46, "white")
            m.block(0, 0, 890, 710, 1000)
            m.put(0, 20, 360, 600, 560, 70, "white")
            m.cupola(0, 20, 430, 262, 110, windows=16, n=20, steps=13)
            for s in sides:
                for t in sides:
                    m.cupola(s * 350, 20 + t * 270, 364, 62, 34, False, n=12, steps=5)
            with m.at(0, -350):
                m.put(0, -10, 0, 360, 60, 440, "white")
                m.disc(0, -10, 440, 180, 60, "white", 12)
                with m.at(0, -40):
                    m.arch_door(0, 0, 170, 300)
                    m.disc(0, -2, 430, 108, 10, "blue")
                    m.disc(0, -5, 430, 94, 10, "salt")
                    m.bitmap(0, -14, 432, RAKES, 13, {"#": "blue", "o": "sea"}, 8)
                for s in sides:
                    m.window(s * 260, 170, 70, 120, True, True)
                    m.banner(s * 370, -10, 380, 90, 250, "blue", "white", RAKES, 6.6, {"#": "salt", "o": "aqua"})
        for s in sides:
            for i, x in enumerate((570, 800)):
                with m.at(s * x, 270 - i * 40):
                    m.cell(220, 620 - i * 60, 190 - i * 30, 0, "white", "blue" if i else "white", skylights=2)
                    m.block(0, 0, 230, 630 - i * 60, 330)
                    with m.at(0, -310 + i * 30):
                        m.arch_door(0, 0, 84, 176 - i * 10, "blue" if i else "sea")
            with m.at(s * 690, -210):
                bell_wall(m, 260, 420, 3 if s < 0 else 2)
                m.block(0, 0, 270, 60, 400)
        # The working pan: brine in a grid of low dykes, with the day's salt raked up.
        for s in sides:
            with m.at(s * 450, -430):
                m.put(0, 0, 0, 560, 300, 10, "tar")
                for i in range(4):
                    for j in range(2):
                        m.put(-204 + i * 136, -70 + j * 140, 6, 122, 126, 9, ["brine", "aqua", "rose", "brine"][(i + j) % 4])
                        if (i + 2 * j) % 3 == 0:
                            m.heap(-204 + i * 136, -70 + j * 140, 14, 40, 46)
                m.rake(40, -60, 18, 180, 20 if s > 0 else 150, 0.4)
                m.block(0, 0, 570, 310, 50)
            m.put(s * 530, -630, 5, 780, 22, 48, "white")
            m.block(s * 530, -630, 780, 24, 60)
            m.lantern(s * 150, -640, 200, 1.6, "brass", True)
            m.put(s * 150, -640, 0, 40, 40, 160, "white")
            for i in range(3):
                m.oar(s * (170 + i * 34), -190, 5, 330, ["blue", "sea", "bloom"][i])
            m.block(s * 204, -190, 110, 30, 300)
    foot = m.stairs(0, -648, 90, 260, tread=34)
    m.door = (0, foot)
    m.light(0, -170, 330)
    return m


def court():
    """The Admiralty: a white city carried on one stone ship, with a vote standing in every rack."""
    m = Sula("Court", 3800, 2600)
    m.hull(3000, 1900, 150, 360, 4)
    # The hull's painted eyes and figureheads.
    for s in sides:
        m.put(s * 1850, 0, 190, 70, 70, 190, "tar")
        m.put(s * 1862, 0, 380, 90, 60, 60, "salt")
        m.prism(s * 1862, 0, 440, 40, "aqua")
        with m.at(s * 1180, -952):
            m.disc(0, 0, 84, 52, 8, "salt")
            m.disc(0, -4, 84, 34, 8, "blue")
            m.disc(0, -8, 84, 14, 8, "tar", 8)
    with m.at(0, 0, 150):
        # Lower terrace range
        with m.at(0, 330):
            m.flat(2500, 1000, 330, 0, "white", 50, "white")
            m.block(0, 0, 2510, 1010, 1400)
            with m.at(0, -500):
                for s in sides:
                    for i in range(5):
                        x = s * (330 + i * 200)
                        m.disc(x, -4, 190, 74, 14, "shade")
                        m.box(x, -4, 95, 148, 14, 190, "shade")
                        m.disc(x, -7, 190, 62, 14, "tar" if i % 2 else "sea")
                        m.box(x, -7, 95, 124, 14, 190, "tar" if i % 2 else "sea")
                        m.put(x + s * 100, -14, 0, 34, 34, 310, "white")
                        m.put(x + s * 100, -14, 296, 50, 46, 14, "blue")
        # Second terrace
        with m.at(0, 420, 330):
            m.flat(1500, 720, 290, 0, "white", 46, "white")
            with m.at(0, -360):
                for s in sides:
                    for x in (300, 440, 580):
                        m.window(s * x, 160, 74, 120, True, x == 440, False)
            m.put(0, 10, 290, 820, 640, 90, "white")
            m.cupola(0, 10, 380, 350, 170, windows=20, n=20, steps=14)
            for s in sides:
                for t in sides:
                    m.cupola(s * 580, 10 + t * 210, 294, 110, 60, windows=0, n=14, steps=6)
        # Vaults on the lower roofs, stepped like moored boats.
        for s in sides:
            for i, (x, y, w, l, c) in enumerate(((900, 520, 230, 520, "blush"), (1130, 470, 210, 600, "white"))):
                with m.at(s * x, y, 330):
                    m.cell(w, l, 120, 0, "white", c, skylights=2)
                    with m.at(0, -l / 2):
                        m.arch_door(0, 0, 74, 150, "blue" if i else "sea")
            m.pergola(s * 1000, 20, 336, 420, 200, 170)
            for x in (840, 940, 1060, 1160):
                m.flower(s * x, -90, 336, 1.0, ["bloom", "white", "honey"][x % 3])
        # The portico and its bell wall.
        with m.at(0, -210):
            m.put(0, 40, 0, 560, 190, 470, "white")
            m.put(0, 40, 470, 590, 220, 18, "blue")
            for s in sides:
                for x in (110, 240):
                    m.drum(s * x, -90, 0, 32, 20, "pave", 10)
                    m.drum(s * x, -90, 20, 24, 370, "white", 10)
                    m.drum(s * x, -90, 390, 34, 16, "blue", 10)
            m.put(0, -70, 406, 580, 130, 40, "white")
            m.put(0, -76, 446, 600, 140, 12, "blue")
            for i in range(5):
                m.put(0, -70, 458 + i * 26, 540 - i * 104, 110, 27, "white")
            m.bitmap(0, -134, 500, ANCHOR, 12, {"#": "blue"}, 8)
            with m.at(0, -56):
                m.arch_door(0, 0, 190, 340)
            with m.at(0, 90, 488):
                bell_wall(m, 420, 520, 3)
            m.block(0, 20, 600, 290, 900)
        # Two masts with reefed sails and signal flags carry the admiral's orders.
        for s in sides:
            with m.at(s * 1330, -380):
                m.put(0, 0, 0, 60, 60, 60, "tar")
                for i in range(4):
                    m.drum(0, 0, 40 + i * 290, 24 - i * 4, 291, "deck", 8)
                for z, w in ((560, 520), (930, 360)):
                    m.box(0, -10, z, w, 18, 18, "tar")
                    for i in range(6):
                        x = ((i + 0.5) / 6 - 0.5) * w * 0.94
                        drop = 150 + (3 - abs(i - 2.5)) * 22
                        m.box(x, -34, z - drop / 2, w / 6 - 3, 12, drop, "blue" if i % 2 else "sail", rx=0.12)
                m.drum(0, 0, 700, 58, 16, "deck", 10)
                m.ring(0, 0, 716, 60, 8, 40, "tar", 10)
                m.block(0, 0, 70, 70, 900)
                for i in range(9):
                    t = (i + 0.5) / 9
                    m.box(-s * t * 760, 60 * t, 1140 - 420 * t, 54, 4, 40, ["blue", "honey", "bloom", "white", "aqua"][i % 5], ry=s * 0.5)
                m.beam((0, 0, 1170), (-s * 780, 60, 740), 5, "rope")
        # The voting racks: one carved oar for each crew.
        for s in sides:
            for r in range(2):
                y = -480 - r * 170
                m.box(s * 700, y + 12, 110, 760, 14, 14, "tar")
                for x in (330, 700, 1070):
                    m.put(s * x, y + 12, 5, 18, 18, 124, "tar")
                for i in range(10):
                    m.oar(s * (360 + i * 76), y, 5, 260 + (i * 7 + r) % 4 * 18, ["blue", "sea", "bloom", "honey", "white"][(i + r * 2) % 5])
                m.block(s * 700, y, 780, 36, 240)
            # Tribute salt from the pans, and a moored skiff.
            m.heap(s * 1290, -720, 5, 110, 120, steps=8)
            m.heap(s * 1150, -800, 5, 74, 84, "rose")
            m.round_block(s * 1290, -720, 100, 110)
            m.round_block(s * 1150, -800, 64, 80)
            for i in range(5):
                m.sack(s * (330 + i * 66), -850, 5, 1.3, "white", i * 13, "blue")
            m.block(s * 462, -850, 340, 60, 70)
            m.put(s * 820, -930, 5, 1260, 26, 60, "white")
            m.block(s * 820, -930, 1260, 30, 70)
            m.lantern(s * 178, -930, 250, 2, "brass", True)
            m.put(s * 178, -930, 0, 54, 54, 200, "white")
    foot = m.stairs(0, -948, 150, 300, tread=38)
    m.door = (0, foot)
    m.light(0, -360, 420)
    return m


def landmark():
    """The Counting Mill: its sails turn once for every boat that comes home."""
    m = Sula("Landmark", 1000, 1000)
    m.drum(0, 40, 0, 460, 30, "basalt", 16)
    m.drum(0, 40, 30, 430, 34, "white", 16)
    m.drum(0, 40, 64, 415, 5, "pave", 16)
    with m.at(0, 90, 64):
        for i in range(7):
            m.drum(0, 0, i * 84, 215 - i * 7, 85, "white", 16)
        m.drum(0, 0, 0, 224, 30, "blue", 16)
        m.drum(0, 0, 588, 184, 14, "deck", 16)
        m.cone(0, 0, 600, 212, 190, "straw", 14, 9)
        m.strands(0, 0, 602, 216, 190, "rope", 14, 8)
        with m.at(0, -214):
            m.arch_door(0, 0, 100, 210)
        for a, z in ((-32, 210), (36, 330), (-20, 470), (70, 220)):
            r = 215 - z / 84 * 7
            with m.at(r * sin(a * pi / 180), -r * cos(a * pi / 180), 0, a):
                m.window(0, z, 44, 62, True, z % 20 == 0)
        # Twelve spars and their triangles of cloth.
        hub = (0, -262, 610)
        m.beam((0, -40, 626), (0, -330, 600), 30, "deck")
        m.disc(hub[0], hub[1], hub[2], 26, 34, "blue")
        for i in range(12):
            a = 2 * pi * i / 12 + 0.13
            tip = (400 * cos(a), hub[1], hub[2] + 400 * sin(a))
            m.beam(hub, tip, 9, "tar")
            b = a + 2 * pi / 12
            m.beam(tip, (400 * cos(b), hub[1], hub[2] + 400 * sin(b)), 4, "rope")
            for k in range(5):
                t = 0.24 + k * 0.16
                w = 400 * t * 0.36
                x, z = 400 * t * cos(a), 400 * t * sin(a)
                m.box(x - sin(a) * w * 0.5, hub[1] - 7, hub[2] + z + cos(a) * w * 0.5, 65, 4, w, "sail" if i % 3 else "sea", ry=-a)
            m.beam((0, -345, 600), tip, 3, "rope")
        m.round_block(0, 0, 220, 640)
    for s in sides:
        m.put(s * 260, -250, 69, 200, 60, 40, "white")
        m.block(s * 260, -250, 200, 60, 110)
        m.flower(s * 390, -150, 69, 1.3, "bloom")
        m.heap(s * 330, 0, 69, 60, 70)
    for i in range(2):
        m.sack(-250 + i * 60, -160, 69, 1.1, "white", i * 9, "blue")
    foot = m.stairs(0, -372, 64, 200, tread=34)
    m.round_block(0, 40, 440, 64)
    m.lantern(84, -160, 280, 1.1, "brass", True)
    m.door = (0, foot)
    return m


# Streets ----------------------------------------------------------------------------------------------


def tower():
    """The harbour light."""
    m = Sula("Tower", 560, 560)
    m.drum(0, 0, 0, 260, 70, "basalt", 14)
    m.drum(0, 0, 70, 240, 24, "tuff", 14)
    for i in range(8):
        m.drum(0, 0, 94 + i * 92, 176 - i * 9, 93, "blue" if i in (2, 5) else "white", 14)
    m.drum(0, 0, 830, 150, 18, "white", 14)
    m.drum(0, 0, 848, 142, 8, "pave", 14)
    for i in m.around(142, 14):
        m.put(0, 4, 856, 8, 8, 60, "blue")
        m.box(0, 4, 916, 64, 9, 8, "blue")
    m.drum(0, 0, 856, 66, 26, "white", 10)
    m.drum(0, 0, 882, 52, 100, "lamp", 10)
    for i in m.around(56, 10):
        m.put(0, 0, 882, 7, 7, 100, "tar")
    m.drum(0, 0, 982, 74, 12, "white", 12)
    m.dome(0, 0, 994, 66, 60, "dome", 12, 6)
    m.put(0, 0, 1050, 8, 8, 60, "gold")
    with m.at(0, -180, 90):
        m.arch_door(0, 0, 92, 190)
    for z, a in ((330, -24), (520, 24), (700, -10)):
        r = 176 - (z - 94) / 92 * 9
        with m.at(r * sin(a * pi / 180), -r * cos(a * pi / 180), 0, a):
            m.window(0, z, 40, 60, True, True)
    foot = m.stairs(0, -240, 90, 120, tread=28)
    m.round_block(0, 0, 258, 94)
    m.round_block(0, 0, 176, 850)
    m.light(0, 0, 930, "ffdf9a")
    m.lantern(70, -200, 280, 1, "brass", True)
    m.door = (0, foot)
    return m


def wall():
    m = Sula("Wall", 800, 170)
    for k, (h, d, c) in enumerate(((70, 176, "basalt"), (60, 164, "tuff"), (50, 156, "basalt"))):
        z = (0, 70, 130)[k]
        for i in range(5):
            m.put((i - 2) * 160, 0, z, 158, d, h - 1, c)
        m.put(0, 0, z, 798, d - 8, h, "basalt")
    m.put(0, 0, 180, 800, 140, 200, "white")
    m.box(0, 0, 186, 800, 168, 14, "tar")
    m.put(0, 0, 380, 800, 100, 6, "pave")
    for s in sides:
        m.box(0, s * 71, 330, 800, 6, 22, "blue")
        m.put(0, s * 60, 372, 800, 24, 30, "white")
        for i in range(8):
            x = (i - 3.5) * 100
            m.put(x, s * 60, 402, 58, 26, 22, "white")
            m.drum(x, s * 60, 424, 26, 8, "white", 8)
    with m.at(0, -70):
        for x in (-300, -100, 100, 300):
            m.porthole(x, 262, 22)
    for x in (-400, 400):
        m.put(x * 0.96, 0, 0, 32, 190, 372, "tar")
    m.block(0, 0, 800, 172, 420)
    return m


def wall_tower():
    m = Sula("WallTower", 520, 480)
    for i, c in enumerate(("basalt", "tuff", "basalt")):
        m.drum(0, 0, i * 66, 236 - i * 6, 67, c, 14)
    m.drum(0, 0, 192, 230, 14, "tar", 14)
    for i in range(3):
        m.drum(0, 0, 206 + i * 110, 204 - i * 5, 111, "white", 14)
    m.drum(0, 0, 500, 202, 20, "blue", 14)
    m.drum(0, 0, 536, 212, 20, "white", 14)
    for i in m.around(200, 12):
        m.put(0, 8, 556, 56, 30, 34, "white")
    for i in m.around(202, 7):
        m.window(0, 390, 40, 64, True, i % 2 == 0)
    m.cupola(0, 0, 548, 124, 34, windows=0, n=14, steps=8)
    m.round_block(0, 0, 226, 640)
    return m


def gate():
    m = Sula("Gate", 1360, 560)
    for s in sides:
        with m.at(s * 470, 0):
            for i, c in enumerate(("basalt", "tuff", "basalt")):
                m.put(0, 0, i * 60, 390 - i * 8, 460 - i * 10, 59, c)
            m.box(0, 0, 188, 392, 456, 16, "tar")
            m.put(0, 0, 194, 340, 400, 340, "white")
            m.put(0, 0, 534, 370, 430, 20, "blue")
            m.put(0, 0, 554, 350, 410, 40, "white")
            for y in sides:
                for i in range(4):
                    m.put(-128 + i * 85, y * 190, 594, 46, 28, 26, "white")
            m.cupola(0, 0, 560, 130, 60, windows=10, n=14, steps=8)
            for f, y in ((0, -200), (180, 200)):
                with m.at(0, y, 0, f):
                    m.window(-70, 370, 56, 90, True, True)
                    m.window(70, 370, 56, 90, True, False)
                    m.disc(0, -36, 96, 44, 8, "salt")
                    m.disc(0, -40, 96, 28, 8, "blue")
                    m.disc(0, -44, 96, 12, 8, "tar", 8)
            m.block(0, 0, 394, 462, 600)
    # A round white arch over the road.
    n = 12
    for i in range(n):
        a = pi * (i + 0.5) / n
        m.box(300 * cos(a), 0, 300 + 190 * sin(a), 60, 300, 110, "white", ry=-a * 0.95 - 0.07)
        for s in sides:
            m.box(272 * cos(a), s * 154, 300 + 164 * sin(a), 26, 10, 84, "blue", ry=-a)
    m.put(0, 0, 500, 640, 300, 120, "white")
    m.put(0, 0, 620, 660, 320, 14, "blue")
    with m.at(0, -152):
        m.bitmap(0, -4, 566, [r * 5 for r in WAVES], 13, {"#": "blue"}, 6)
    with m.at(0, 0, 634):
        bell_wall(m, 380, 380, 3)
    m.tiles(0, 0, 8, 540, 460, 10, "pave", 90)
    m.lantern(0, -160, 420, 1.8, "brass", True)
    m.box(0, -160, 466, 5, 5, 40, "tar")
    m.door = (0, 0)
    return m


def well():
    m = Sula("Well", 330, 330)
    m.drum(0, 0, 0, 146, 14, "pave", 12)
    m.ring(0, 0, 14, 92, 24, 72, "white", 14)
    m.drum(0, 0, 14, 70, 28, "water", 12)
    m.ring(0, 0, 86, 98, 34, 12, "blue", 14)
    for s in sides:
        m.put(s * 108, 0, 0, 36, 40, 180, "white")
    for i in range(8):
        a = pi * (i + 0.5) / 8
        m.box(108 * cos(a), 0, 180 + 70 * sin(a), 32, 40, 50, "white", ry=-a)
    m.box(0, 0, 252, 40, 44, 16, "blue")
    m.drum(0, 0, 214, 18, 10, "brass", 8)
    m.box(0, 0, 150, 3, 3, 120, "rope")
    m.drum(0, 0, 74, 16, 24, "blue", 8)
    m.prism(0, 0, 262, 15)
    m.flower(-125, -100, 0, 0.8)
    m.jar(126, -100, 0, 20, 54, "clay")
    m.round_block(0, 0, 100, 96)
    m.block(0, 0, 250, 44, 250)
    return m


def stall(name, cloth, goods):
    m = Sula(name, 290, 240)
    m.put(0, -10, 0, 246, 96, 60, "white")
    m.box(0, -59, 30, 240, 4, 14, "blue")
    m.box(0, -10, 64, 256, 106, 8, "deck")
    m.block(0, -10, 256, 106, 76)
    m.awning(0, 84, 250, 290, 132, 40, cloth, 9, "deck")
    for s in sides:
        m.put(s * 137, 84, 0, 9, 9, 250, "deck")
    goods(m)
    return m


def stall0():
    def goods(m):
        for i in range(4):
            m.basket(-88 + i * 59, -20, 68, 27, 13, ["fish", None, "blush", "fruit"][i])
        m.heap(-29, -20, 79, 23, 28)
        for i in range(6):
            m.box(-110 + i * 44, 40, 200, 12, 7, 36, "fish")
        m.barrel(160, -20, 0, 27, 66, "deck", "blue", "salt")
        m.block(160, -20, 54, 54, 70)
    return stall("Stall0", ["blue", "white"], goods)


def stall1():
    def goods(m):
        for i in range(5):
            m.drum(-96 + i * 48, -22, 68, 21, 8, "blue", 8)
            m.heap(-96 + i * 48, -22, 76, 17, 28, ["honey", "tuff", "bloom", "leaf", "salt"][i], 8, 4)
        m.flower(-168, -20, 0, 0.9)
        m.sack(168, 0, 0, 1.0, "white", 10, "bloom")
        m.block(170, 0, 60, 50, 60)
        m.block(-168, -20, 44, 44, 60)
        m.lantern(96, -44, 186, 0.9, "brass", True)
    return stall("Stall1", ["bloom", "white", "honey", "white"], goods)


def lamp():
    m = Sula("Lamp", 60, 60)
    m.put(0, 0, 0, 54, 54, 26, "basalt")
    m.put(0, 0, 26, 38, 38, 120, "white")
    m.put(0, 0, 100, 42, 42, 14, "blue")
    m.put(0, 0, 146, 50, 50, 9, "white")
    m.put(0, 0, 155, 26, 26, 42, "lamp")
    for s in sides:
        for t in sides:
            m.put(s * 17, t * 17, 155, 6, 6, 44, "tar")
    m.put(0, 0, 198, 48, 48, 8, "tar")
    m.dome(0, 0, 206, 20, 20, "dome", 8, 3)
    m.light(0, 0, 186)
    m.block(0, 0, 50, 50, 220)
    return m


def fence():
    """A low white wall with rope strung between oar posts."""
    m = Sula("Fence", 400, 40)
    m.put(0, 0, 0, 400, 34, 46, "white")
    m.put(0, 0, 46, 404, 40, 9, "white")
    for i in range(5):
        m.put((i - 2) * 97, 0, 40, 14, 14, 74, "deck")
        m.put((i - 2) * 97, 0, 96, 22, 9, 28, "blue" if i % 2 else "sea")
    for i in range(4):
        x = (i - 1.5) * 97
        m.beam((x - 48, 0, 98), (x, 0, 80), 5, "rope")
        m.beam((x, 0, 80), (x + 48, 0, 98), 5, "rope")
    m.block(0, 0, 400, 36, 110)
    return m


def prop0():
    """Salt raked up to drain, with a barrow."""
    m = Sula("Prop0", 420, 260)
    m.heap(-110, 30, 0, 92, 110, steps=8)
    m.heap(30, 60, 0, 70, 84, steps=6)
    m.heap(20, -50, 0, 46, 54, "rose")
    m.rake(-60, -80, 4, 210, 150, 0.42)
    with m.at(150, -10, 0, 20):
        m.box(0, 0, 52, 120, 76, 10, "deck")
        for s in sides:
            m.box(0, s * 38, 66, 124, 6, 26, "blue")
            m.beam((40, s * 34, 46), (130, s * 34, 64), 7, "deck")
            m.put(40, s * 30, 0, 8, 8, 46, "deck")
        m.disc(-50, -8, 24, 24, 9, "tar", 8)
        m.heap(0, 0, 56, 38, 44)
        m.block(10, 0, 140, 90, 90)
    m.round_block(-110, 30, 84, 90)
    m.round_block(30, 60, 60, 70)
    return m


def prop1():
    """A salt pan: low dykes, brine at every strength and small sluices."""
    m = Sula("Prop1", 800, 600)
    m.put(0, 0, 0, 790, 590, 5, "tar")
    for i in range(4):
        for j in range(3):
            c = ["brine", "aqua", "rose", "brine", "salt", "aqua"][(i * 2 + j) % 6]
            m.put(-292 + i * 195, -190 + j * 190, 4, 178, 172, 5, c)
            if (i + j) % 3 == 1:
                m.heap(-292 + i * 195, -190 + j * 190, 8, 44, 50)
            elif (i + j) % 3 == 0:
                for k in range(3):
                    m.box(-292 + i * 195 + (k - 1) * 46, -190 + j * 190, 10, 30, 120, 2, "salt")
    for i in range(5):
        m.put(-390 + i * 195, 0, 0, 16, 590, 17, "deck")
    for j in range(4):
        m.put(0, -286 + j * 190.6, 0, 790, 16, 18, "deck")
    for i, j in ((0, 1), (1, 2), (2, 1), (3, 2)):
        m.put(-292 + i * 195, -286 + j * 190.6, 0, 40, 22, 34, "blue")
    m.rake(-90, -110, 20, 200, 60, 0.4)
    m.block(0, 0, 790, 590, 18)
    return m


def prop2():
    """Nets and the day's octopus drying."""
    m = Sula("Prop2", 340, 140)
    for s in sides:
        m.put(s * 155, 0, 0, 12, 12, 220, "deck")
        m.put(s * 155, 0, 0, 40, 40, 16, "basalt")
    m.box(0, 0, 214, 330, 9, 9, "deck")
    m.net(-60, 0, 60, 170, 150)
    for i in range(3):
        x = 60 + i * 36
        m.box(x, 0, 192, 15, 12, 24, "blush")
        for k in range(3):
            m.box(x + (k - 1) * 8, 0, 162, 5, 5, 44, "blush", ry=(k - 1) * 0.16)
    m.basket(-100, -46, 0, 28, 24, "fish")
    m.box(70, -46, 10, 40, 40, 18, "honey", rz=0.4)
    m.block(0, 0, 330, 34, 210)
    return m


def prop3():
    """Oil jars and flowers in the sun."""
    m = Sula("Prop3", 270, 150)
    m.put(0, 34, 0, 250, 64, 30, "white")
    for i, (x, y, z, r, h, c) in enumerate(((-88, 34, 30, 30, 86, "clay"), (-20, 36, 30, 26, 70, "white"), (44, -30, 0, 26, 66, "clay"))):
        m.jar(x, y, z, r, h, c, "blue" if i == 1 else None)
    m.flower(56, 36, 30, 1.3)
    m.flower(-52, -34, 0, 1.0, "white")
    m.flower(108, -20, 0, 0.8, "honey")
    m.block(0, 34, 250, 70, 100)
    m.block(30, -30, 200, 50, 50)
    return m


def prop4():
    """A rack of voting oars and the urn stone beside it."""
    m = Sula("Prop4", 380, 110)
    for s in sides:
        m.put(s * 150, 14, 0, 16, 16, 140, "tar")
    for z in (50, 124):
        m.box(0, 14, z, 320, 14, 12, "tar")
    for i in range(7):
        m.oar(-126 + i * 42, 0, 0, 230 + i % 3 * 22, ["blue", "bloom", "sea", "honey", "white"][i % 5])
    m.block(0, 8, 330, 40, 230)
    return m


def prop5():
    """A skiff on trestles, half painted."""
    m = Sula("Prop5", 480, 200)
    for x in (-110, 110):
        m.put(x, 0, 0, 18, 130, 40, "deck")
    for k, (z, w, l) in enumerate(((40, 60, 300), (62, 96, 350), (86, 118, 384))):
        for s in sides:
            m.beam((-l * 0.3, s * w / 2, z + 12), (l * 0.3, s * w / 2, z + 12), 24, "blue" if k == 2 else "white", 9)
            m.beam((l * 0.3, s * w / 2, z + 12), (l * 0.56, 0, z + 22), 24, "blue" if k == 2 else "white", 9)
            m.beam((-l * 0.3, s * w / 2, z + 12), (-l * 0.5, s * w * 0.2, z + 16), 24, "blue" if k == 2 else "white", 9)
    m.box(0, 0, 46, 260, 60, 8, "deck")
    m.box(-204, 0, 80, 9, 50, 70, "deck")
    m.box(218, 0, 100, 14, 14, 80, "tar")
    for x in (-90, 20, 110):
        m.box(x, 0, 98, 26, 108, 7, "deck")
    m.beam((-160, -30, 116), (170, 20, 116), 7, "deck")
    m.box(190, 24, 116, 60, 20, 6, "bloom")
    m.drum(-40, -90, 0, 15, 22, "tar", 8)
    m.drum(-40, -90, 22, 12, 2, "blue", 8)
    m.block(0, 0, 430, 130, 110)
    return m


def dock():
    m = Sula("Dock", 400, 800)
    m.boards(0, 0, 120, 360, 800, 14, "deck", 36, "x")
    for s in sides:
        m.box(s * 188, 0, 110, 28, 800, 28, "pave")
        for y in (-320, 0, 320):
            m.put(s * 160, y, -260, 76, 130, 230, "basalt")
            m.put(s * 160, y, -30, 70, 120, 60, "tuff")
            m.put(s * 160, y, 30, 64, 110, 80, "basalt")
        for y in (-360, -120, 120, 360):
            m.drum(s * 186, y, 118, 17, 34, "white", 8)
            m.drum(s * 186, y, 152, 21, 9, "blue", 8)
    for i in range(3):
        m.sack(-120 + i * 64, 330, 120, 1.2, "white", i * 9, "blue")
    m.barrel(110, 330, 120, 30, 72, "deck", "blue", "salt")
    m.barrel(120, 260, 120, 28, 66, "deck", "blue")
    m.drum(-120, -260, 120, 34, 10, "rope", 10)
    m.drum(-120, -260, 130, 28, 9, "rope", 10)
    m.lantern(186, -386, 186, 1, "brass", True)
    m.block(0, 0, 400, 800, 40, 80)
    m.block(-56, 330, 200, 60, 70, 120)
    m.block(114, 296, 70, 140, 80, 120)
    return m


def bridge():
    m = Sula("Bridge", 1000, 500)
    m.tiles(0, 0, 0, 1000, 430, 24, "pave", 84)
    m.put(0, 0, -64, 1000, 470, 42, "white")
    for x in (-470, -157, 157, 470):
        w = 60 if abs(x) > 400 else 90
        m.put(x, 0, -400, w + 26, 520, 180, "basalt")
        m.put(x, 0, -220, w + 8, 490, 24, "tuff")
        m.put(x, 0, -200, w, 460, 140, "white")
    for s in sides:
        for x in (-313, 0, 313):
            for i in range(9):
                a = pi * (i + 0.5) / 9
                m.box(x + 128 * cos(a), s * 226, -196 + 126 * sin(a), 30, 34, 52, "white", ry=-a)
                m.box(x + 112 * cos(a), s * 240, -196 + 110 * sin(a), 14, 14, 44, "blue", ry=-a)
        m.put(0, s * 236, -30, 1000, 32, 88, "white")
        m.put(0, s * 236, 58, 1004, 42, 10, "blue")
        for x in (-484, -157, 157, 484):
            m.put(x, s * 236, 0, 46, 46, 84, "white")
            m.drum(x, s * 236, 84, 25, 10, "white", 8)
            m.dome(x, s * 236, 94, 20, 20, "dome", 8, 3)
        m.block(0, s * 236, 1000, 40, 110)
    m.lantern(-484, -236, 146, 1, "brass", True)
    m.lantern(484, -236, 146, 1, "brass", True)
    m.block(0, 0, 1000, 500, 80, -80)
    return m


# Rooms ------------------------------------------------------------------------------------------------


def room_house():
    m = SulaRoom("RoomHouse")
    w, d = 640, 540
    m.shell(w, d, "tiles", 60)
    m.dado(w, d)
    m.niches((-250, -140, 60), d)
    m.rug(-30, 0, 0, 260, 190, ["blue", "white", "sea"])
    m.table(-30, 0, 140, 90, 72)
    # The bed is a white alcove with a blue curtain.
    m.put(250, 160, 0, 130, 220, 30, "white")
    m.bed(250, 150, 100, 200, cloth="sea")
    m.box(192, 254, 130, 14, 26, 180, "blue")
    m.box(250, 60, 206, 130, 10, 12, "deck")
    m.chest(-200, 236, 0)
    m.shelf(-296, 20, 150, ["jar", "bowl", "salt", "food"], 90)
    m.put(270, -140, 0, 90, 130, 70, "white")
    m.box(224, -140, 30, 6, 60, 40, "fire")
    m.put(290, -140, 70, 50, 80, 150, "white")
    m.jar(262, -160, 70, 18, 34, "copper")
    m.block(270, -140, 94, 134, 200)
    m.light(200, -140, 60, "ff9a4a")
    m.flower(-280, -210, 0, 1.0)
    m.barrel(-280, -140, 0, 28, 66, "deck", "blue", "salt")
    m.block(-280, -175, 60, 130, 70)
    m.seat(70, 246, 0, "bench", 140)
    m.spot("guest", 90, -130, -40)
    m.lantern(-30, 0, 196, 1.1, "brass", True)
    return m


def room_shop():
    m = SulaRoom("RoomShop")
    w, d = 760, 560
    m.shell(w, d, "tiles", 62)
    m.dado(w, d)
    m.niches((270, 340), d)
    m.counter(-50, 50, 400, 64, color="white")
    for i in range(4):
        m.drum(-200 + i * 78, 50, 96, 27, 7, "blue", 8)
        m.heap(-200 + i * 78, 50, 103, 22, 30, ["salt", "rose", "honey", "salt"][i], 8, 4)
    m.box(110, 50, 118, 6, 6, 46, "brass")
    m.box(110, 50, 142, 60, 5, 4, "brass")
    for s in sides:
        m.box(110 + s * 28, 50, 124, 2, 2, 34, "brass")
        m.drum(110 + s * 28, 50, 106, 13, 3, "brass", 8)
    m.shelf(-220, 258, 240, ["salt", "jar", "glass", "salt"])
    m.shelf(50, 258, 240, ["jar", "bolt", "salt", "metal"])
    m.spot("keeper", -50, 145, 180)
    m.spot("guest", -50, -60, 0)
    m.heap(300, -40, 0, 74, 96, steps=8)
    m.round_block(300, -40, 72, 90)
    m.rake(250, -120, 4, 190, 40, 0.6)
    m.chest(310, 150, -90)
    for i in range(3):
        m.sack(-320 + i * 74, -215, 0, 1.3, "white", i * 8, "blue")
    m.block(-246, -215, 230, 64, 70)
    m.box(-374, -20, 110, 8, 200, 12, "tar")
    for i in range(4):
        with m.at(-364, -100 + i * 54, 0, 90):
            m.oar(0, 0, 0, 210, ["blue", "bloom", "sea", "honey"][i])
    m.block(-366, -20, 28, 220, 200)
    m.lantern(-50, -30, 204, 1.2, "brass", True)
    m.lantern(210, -160, 204, 1.0, "brass", True)
    return m


def room_inn():
    m = SulaRoom("RoomInn")
    w, d = 1080, 780
    m.shell(w, d, "tiles", 66)
    m.dado(w, d)
    m.niches((-120, 0, 120, 240), d)
    m.counter(-360, 200, 280, 64, color="white")
    m.barrel(-460, 330, 0, 34, 80, "deck", "blue")
    m.barrel(-385, 336, 0, 34, 80, "deck", "blue")
    m.block(-422, 334, 150, 76, 84)
    m.shelf(-270, 368, 130, ["jar", "bowl", "glass", "food"])
    m.spot("keeper", -330, 262, 180)
    m.spot("guest", -360, 100, 0)
    for x, y in ((-330, -110), (20, -120), (30, 130)):
        m.drum(x, y, 0, 26, 10, "white", 10)
        m.drum(x, y, 10, 11, 60, "white", 8)
        m.drum(x, y, 70, 64, 8, "blue", 12)
        m.put(x, y, 78, 6, 6, 13, "lamp")
        m.drum(x + 28, y + 10, 78, 12, 4, "white", 8)
        m.drum(x - 26, y - 14, 78, 12, 4, "white", 8)
        m.box(x + 28, y + 10, 84, 10, 14, 5, "fish")
        for a in (0.3, 2.4, 4.5):
            m.drum(x + 100 * cos(a), y + 100 * sin(a), 0, 20, 44, "deck", 8)
        m.round_block(x, y, 66, 80)
        m.spot("table", x - 112, y - 30, 75)
        m.lantern(x, y, 208, 1.1, "brass", True)
    for i, y in enumerate((250, 20, -210)):
        m.put(445, y, 0, 190, 130, 26, "white")
        m.bed(440, y, 100, 205, 90, ["sea", "blue", "bloom"][i], spot=False)
        m.spot("bed", 305, y, 90)
        if i:
            m.put(440, y + 115, 0, 200, 14, 116, "white")
            m.block(440, y + 115, 200, 14, 116)
    m.net(-300, -372, 40, 260, 120)
    m.flower(-490, -330, 0, 1.2)
    m.oar(-524, -60, 0, 212, "blue", 0, 90)
    m.oar(-524, -10, 0, 200, "bloom", 0, 90)
    m.block(-490, -330, 50, 50, 70)
    return m


def room_hall():
    m = SulaRoom("RoomHall")
    w, d = 1400, 980
    m.shell(w, d, "tiles", 80)
    m.dado(w, d)
    m.niches((-600, 440, 600), d)
    with m.at(0, d / 2 - 4):
        m.disc(0, 0, 130, 118, 10, "blue")
        m.disc(0, -4, 130, 104, 10, "salt")
        m.bitmap(0, -12, 132, RAKES, 14, {"#": "blue", "o": "sea"}, 8)
        for s in sides:
            m.banner(s * 230, -8, 214, 100, 164, "blue", "white", RAKES, 7, {"#": "salt", "o": "aqua"})
    m.rug(0, 40, 0, 420, 520, ["blue", "white", "sea"])
    m.put(0, 300, 0, 240, 84, 74, "white")
    m.box(0, 300, 78, 256, 98, 9, "deck")
    m.heap(80, 300, 83, 22, 24, "salt", 8, 4)
    m.box(-50, 296, 84, 60, 46, 3, "paper", rz=0.15)
    m.block(0, 300, 256, 98, 88)
    m.spot("master", 0, 398, 180)
    m.spot("envoy", 0, 190, 0)
    m.board(-430, 458, 0, 220)
    m.spot("keeper", -300, 380, 180)
    # The great crystal the sisters founded the house on.
    m.drum(0, -70, 0, 92, 26, "basalt", 12)
    m.drum(0, -70, 26, 80, 10, "brine", 12)
    m.prism(0, -70, 30, 60, "salt", 2.4)
    for a in range(5):
        m.prism(54 * cos(a * 1.257 + 0.3), -70 + 54 * sin(a * 1.257 + 0.3), 30, 24, "salt" if a % 2 else "aqua", 2)
    m.round_block(0, -70, 94, 160)
    for s in sides:
        for y in (-300, 0, 300):
            m.drum(s * 508, y, 0, 38, 20, "blue", 10)
            m.drum(s * 508, y, 20, 27, 170, "white", 10)
            m.drum(s * 508, y, 190, 44, 24, "white", 10)
            m.block(s * 508, y, 60, 60, 220)
        m.table(s * 268, -260, 220, 90)
        with m.at(s * 674, -60, 0, -s * 90):
            for z in (60, 140):
                m.box(0, 20, z, 420, 12, 12, "tar")
            for i in range(8):
                m.oar(-180 + i * 51, 8, 0, 206 + i % 2 * 12, ["blue", "sea", "bloom", "honey"][i % 4])
            m.block(0, 8, 430, 40, 200)
        m.lantern(s * 268, -260, 208, 1.4, "brass", True)
        m.lantern(s * 320, 120, 208, 1.4, "brass", True)
    m.seat(-640, 330, 90, "bench", 200)
    m.chest(540, 440, 0)
    m.heap(630, 300, 0, 52, 66)
    m.round_block(630, 300, 50, 60)
    m.spot("guest", 215, -40, -90)
    return m


def room_court():
    m = SulaRoom("RoomCourt")
    w, d = 1600, 1160
    m.shell(w, d, "tiles", 90, 200)
    m.dado(w, d)
    m.niches((-700, -580, 580, 700), d)
    m.put(0, 440, 0, 760, 270, 20, "white")
    m.put(0, 460, 20, 640, 230, 18, "blue")
    m.rug(0, 450, 38, 460, 180, ["sea", "white", "blue"])
    m.block(0, 440, 760, 270, 38)
    # The admiral's seat is a boat's stern.
    with m.at(0, 490, 38):
        m.throne(0, 0, 150, "sea")
        for s in sides:
            m.beam((s * 90, 30, 0), (s * 130, 30, 170), 20, "tar")
            m.oar(s * 180, 30, 0, 178, "blue")
            m.oar(s * 220, 30, 0, 170, "bloom")
    with m.at(0, d / 2 - 4):
        for s in sides:
            m.banner(s * 430, -8, 214, 120, 172, "blue", "white", ANCHOR, 13, {"#": "salt"})
    m.spot("master", 0, 268, 180)
    m.spot("envoy", 0, 140, 0)
    # A chart table shaped like the hook of islands, with the fleet on it.
    m.put(0, -110, 0, 360, 170, 70, "tar")
    m.box(0, -110, 74, 380, 190, 10, "deck")
    m.box(0, -110, 80, 356, 166, 4, "sea")
    for i in range(9):
        a = i * 0.42
        m.box(-20 + 120 * cos(a), -120 + 56 * sin(a), 86, 34 - i * 2, 26 - i, 12, "leaf" if i % 3 else "basalt", rz=a)
    for i, (x, y) in enumerate(((-120, -80), (-60, -110), (-10, -130), (140, -170))):
        m.box(x, y, 87, 22, 9, 8, "deck")
        m.box(x, y, 100, 3, 14, 20, "white" if i % 2 else "blue")
    m.block(0, -110, 380, 190, 100)
    for s in sides:
        for y in (-330, -20, 290):
            m.drum(s * 440, y, 0, 46, 22, "blue", 12)
            m.drum(s * 440, y, 22, 32, 168, "white", 12)
            m.drum(s * 440, y, 190, 52, 26, "white", 12)
            m.block(s * 440, y, 74, 74, 220)
            if y != -20:
                m.lantern(s * 330, y, 206, 1.5, "brass", True)
        m.seat(s * 756, -200, -s * 90, "bench", 260, "sea")
        m.seat(s * 756, 130, -s * 90, "bench", 260, "sea")
        m.flower(s * 730, -500, 0, 1.5)
        m.block(s * 730, -500, 60, 60, 80)
        m.spot("guest", s * 270, -110, -s * 90)
        with m.at(s * 520, -560):
            for i in range(4):
                m.oar(s * (i * 46), 20, 0, 120 + i * 8, ["blue", "sea", "honey", "bloom"][i])
        m.block(s * 590, -545, 190, 30, 100)
    m.shelf(-640, 545, 200, ["scroll", "book", "scroll"])
    m.table(620, 400, 180, 90, seats=None)
    m.box(620, 400, 78, 100, 66, 3, "paper")
    m.spot("keeper", 620, 490, 180)
    return m


pieces = [house0(), house1(), house2(), house3(), house4(), shop0(), shop1(), shop2(), inn(), hall(), court(), landmark(), tower(),
          wall(), wall_tower(), gate(), well(), stall0(), stall1(), lamp(), fence(), prop0(), prop1(), prop2(), prop3(), prop4(),
          prop5(), dock(), bridge(), room_house(), room_shop(), room_inn(), room_hall(), room_court()]

if __name__ == "__main__":
    run("Sula", pieces, "a89a80")
