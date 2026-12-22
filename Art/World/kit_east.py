"""Shared geometry, furniture, rows, export and contact sheets for the six eastern realms.

Centimetres, X east, Y north, Z up. Fronts face -Y (south). The models are plain Python; only run() needs Blender.
"""

import sys
from contextlib import contextmanager
from math import atan2, ceil, cos, dist, hypot, pi, radians, sin, sqrt, tan
from pathlib import Path
from random import Random

here = Path(__file__).resolve().parent
sides = (-1, 1)

NAMES = [*(f"House{i}" for i in range(5)), *(f"Shop{i}" for i in range(3)), "Inn", "Hall", "Court", "Landmark", "Tower",
         "Wall", "WallTower", "Gate", "Well", "Stall0", "Stall1", "Lamp", "Fence", *(f"Prop{i}" for i in range(6)),
         "Dock", "Bridge", "RoomHouse", "RoomShop", "RoomInn", "RoomHall", "RoomCourt"]

common = {
    "stone": "86827a 888884 9d9588 a49683 797b7c 787675",
    "beam": "4a3026 523529",
    "wood": "724635 804c34 8a5237 6c4033",
    "plank": "8f5f3d 99683f 84573a a0704a",
    "iron": "343345 3b3b4c",
    "steel": "9aa5ae 8b97a2",
    "black": "28232b",
    "dark": "2c2224",
    "gold": "ffc573",
    "brass": "b97743 c5834a",
    "copper": "b8643a c8734a a95a35",
    "bronze": "8f6a34 a07a3e 7f5d2e",
    "cream": "e4cc98 ecd8ad",
    "linen": "eadcc0 f2e6cf",
    "paper": "f2e6cf fff6de e8dac4",
    "clay": "a8603c b86b42 9b5636",
    "leaf": "54813b 799647 6b943d 45743e",
    "bush": "3f6338 45743e 547b37 32573b",
    "flower": "f8d163 fff5cc e88853 e06a6a",
    "water": "2f8f96 37989c 2a858f",
    "soil": "684637 77513c 5f4033",
    "rope": "b99a63 a98a55",
    "straw": "c49a4a cfa755 b88f43",
    "grain": "d9b45c e2c06c cfa850",
    "red": "a83a32 b5453a",
    "blue": "2d5f8f 356b9c",
    "fruit": "d9622b e8a33a b8322f 7ea03c",
    "fish": "9fb4bd 8aa3b0 b5c4c8",
}
# Boxes in these colours also go into the glowing mesh.
glows = {
    "light": "ffcc64 ffbe58",
    "fire": "ff8a2a f5662a ffb648",
    "ember": "ff5a24 ff7a30",
    "lamp": "ffd98a ffe0a0",
    "sky": "7fe6ff 9beeff",
}


class Asset:
    paint = {}

    def __init__(self, name, w=0, d=0, door=None):
        self.name = name
        self.w, self.d = w, d
        self.door = (0, -d / 2) if door is None else door
        self.parts = []
        self.solid = []
        self.lights = []
        self.spots = []
        self.rng = Random(name + type(self).__module__)
        self.frame = (0, 0, 0, 0)
        self.tints = {k: v.split() for k, v in {**common, **glows, **self.paint}.items()}

    # Placement ------------------------------------------------------------------------------------

    @contextmanager
    def at(self, x=0, y=0, z=0, turn=0):
        """Draw in a frame moved to a point and turned by degrees anticlockwise."""
        old = self.frame
        u, v, w = self.world(x, y, z)
        self.frame = (u, v, w, old[3] + radians(turn))
        yield self
        self.frame = old

    def face(self, i, w, d, z=0):
        """The frame of a wall: 0 south, 1 east, 2 north, 3 west. Outside is -Y."""
        x, y = ((0, -d / 2), (w / 2, 0), (0, d / 2), (-w / 2, 0))[i]
        return self.at(x, y, z, i * 90)

    def world(self, x, y, z=0):
        ox, oy, oz, a = self.frame
        return ox + x * cos(a) - y * sin(a), oy + x * sin(a) + y * cos(a), oz + z

    def tint(self, color):
        return self.rng.choice(self.tints[color]) if color in self.tints else color

    def box(self, x, y, z, w, d, h, color, rx=0, ry=0, rz=0):
        """A box around its centre."""
        assert min(w, d, h) > 0, (self.name, w, d, h)
        # Faces that share a plane would flicker, so no two neighbours are exactly the same size.
        e = len(self.parts) % 11 * 0.06
        self.parts.append((self.world(x, y, z), (w + e, d + e, h + e), (rx, ry, rz + self.frame[3]), self.tint(color),
                           color in glows))

    def put(self, x, y, z, w, d, h, color, rz=0):
        """A box standing on z."""
        self.box(x, y, z + h / 2, w, d, h, color, rz=rz)

    def add(self, other, x=0, y=0, z=0, turn=0, solid=True):
        with self.at(x, y, z, turn):
            a = self.frame[3]
            for (i, j, k), size, (rx, ry, rz), color, lit in other.parts:
                self.parts.append((self.world(i, j, k), size, (rx, ry, rz + a), color, lit))
            for i, j, k, color in other.lights:
                self.light(i, j, k, color)
            if solid:
                for i, j, k, w, d, h in other.solid:
                    self.block(i, j, w, d, h, k)

    # Rows -----------------------------------------------------------------------------------------

    def block(self, x, y, w, d, h=260, z=0):
        """A collision box standing on z."""
        a = self.frame[3]
        c, s = abs(cos(a)), abs(sin(a))
        u, v, k = self.world(x, y, z)
        self.solid.append((u, v, k, w * c + d * s, w * s + d * c, h))

    def round_block(self, x, y, r, h=260, z=0):
        for p, q in ((1.88, 0.75), (0.75, 1.88), (1.42, 1.42)):
            self.block(x, y, r * p, r * q, h, z)

    def light(self, x, y, z, color="ffb066"):
        self.lights.append((*self.world(x, y, z), color))

    def spot(self, kind, x, y, yaw=0):
        """A place to stand. Yaw 0 looks north, 90 east."""
        self.spots.append((kind, x, y, yaw))

    # Shapes ---------------------------------------------------------------------------------------

    def beam(self, start, end, width, color, depth=None, roll=0):
        x, y, z = [b - a for a, b in zip(start, end)]
        mid = [(a + b) / 2 for a, b in zip(start, end)]
        self.box(*mid, dist(start, end), depth or width, width, color, roll, -atan2(z, hypot(x, y)), atan2(y, x))

    def patch(self, a, b, along, thick, color, lap=2.0, lift=0.0):
        """A slab from a down to b whose width follows the vector along, laid square and lapped to cover the skew."""
        d = [q - p for p, q in zip(a, b)]
        long = dist(a, b)
        d = [i / long for i in d]
        skew = sum(i * j for i, j in zip(along, d))
        yaw, pitch = atan2(d[1], d[0]), -atan2(d[2], hypot(d[0], d[1]))
        side = (-sin(yaw), cos(yaw), 0)
        up = (sin(pitch) * cos(yaw), sin(pitch) * sin(yaw), cos(pitch))
        across, rise = (sum(i * j for i, j in zip(along, k)) for k in (side, up))
        roll = atan2(rise, across) if across > 0 else atan2(-rise, -across)
        mid = [(p + q) / 2 + lift * u for p, q, u in zip(a, b, up)]
        self.box(*mid, long + abs(skew), hypot(across, rise) + lap, thick, color, roll, pitch, yaw)

    def pipe(self, points, r, color, joint=None):
        for a, b in zip(points, points[1:]):
            for roll in (0, pi / 4):
                self.beam(a, b, r * 1.7, color, roll=roll)
        for p in points[1:-1]:
            self.box(*p, r * 2.3, r * 2.3, r * 2.3, joint or color)

    def drum(self, x, y, z, r, h, color, n=12, turn=0):
        """An upright prism with n sides (n even), standing on z. One colour a drum."""
        c = self.tint(color)
        side = 2 * r * tan(pi / n)
        for i in range(n // 2):
            self.box(x, y, z + h / 2, 2 * r, side, h, c, rz=radians(turn) + 2 * pi * i / n)
            if color in glows:
                self.parts[-1] = (*self.parts[-1][:-1], True)

    def dome(self, x, y, z, r, rise, color, n=12, steps=8, tip=0.0, point=2.0):
        """A stepped dome. A lower point value makes it more pointed."""
        for i in range(steps):
            t = (i + 0.35) / steps
            self.drum(x, y, z + i * rise / steps, max(r * tip, r * (1 - t ** point) ** (1 / point)) + 1, rise / steps + 1,
                      color, n)

    def vault(self, x, y, z, r, length, color, along="x", n=16, squash=1.0):
        """A half barrel whose lower half hides in the walls below the springing line z."""
        for i in range(n // 2):
            a = pi * i / (n // 2)
            w, h = 2 * r * tan(pi / n), 2 * r
            if along == "x":
                self.box(x, y, z, length, w, h, color, rx=a)
            else:
                self.box(x, y, z, w, length, h, color, ry=a)

    def ring(self, x, y, z, r, t, h, color, n=16, start=0.0, skip=()):
        """A round wall of n blocks. The outer face is at r. Block 0 is centred on the south."""
        chord = 2 * r * tan(pi / n) + 1
        for i in range(n):
            if i in skip:
                continue
            a = -pi / 2 + start + i * 2 * pi / n
            self.box(x + (r - t / 2) * cos(a), y + (r - t / 2) * sin(a), z + h / 2, t, chord, h, color, rz=a)

    def around(self, r, n, start=0.0, arc=360.0):
        """Frames spaced round a circle, each facing outwards. The first is the south."""
        for i in range(n):
            a = start + arc * i / n
            with self.at(r * sin(radians(a)), -r * cos(radians(a)), 0, a):
                yield i

    def cone(self, x, y, z, r, h, color, n=12, steps=10, over=1.03, tip=0.03, bend=1.0):
        """A layered thatch cone. Bend over 1 hollows the slope, under 1 swells it."""
        for i in range(steps):
            f = (1 - i / steps) ** bend
            self.drum(x, y, z + i * h / steps, max(r * tip, r * f) * over, h / steps + r * 0.02 + 1, color, n,
                      turn=7 * (i % 2))

    def strands(self, x, y, z, r, h, color, n=20, width=6):
        """Ribs of straw or bamboo down a cone."""
        for i in range(n):
            a = 2 * pi * (i + 0.5) / n
            self.beam((x + r * cos(a), y + r * sin(a), z + 3), (x, y, z + h + 3), width, color)

    def steps(self, x, y, z, w, n, tread, color, edge=None):
        """A flight going down to the south from height z at y."""
        for j in range(n):
            h = z * (n - j) / n
            self.put(x, y - (j + 0.5) * tread, 0, w, tread, h, color)
            if edge:
                self.box(x, y - (j + 1) * tread + 4, h, w + 3, 9, 4, edge)

    def bitmap(self, x, y, z, rows, unit, colors, deep=4, flat=False):
        """A picture from text rows, centred on x and z. Equal cells merge into the largest boxes."""
        tall, wide = len(rows), len(rows[0])
        done = set()
        for j, row in enumerate(rows):
            for i, c in enumerate(row):
                if c not in colors or (i, j) in done:
                    continue
                k = i
                while k < wide and row[k] == c and (k, j) not in done:
                    k += 1
                q = j + 1
                while q < tall and rows[q][i:k] == c * (k - i) and (i == 0 or rows[q][i - 1] != c) and rows[q][k:k + 1] != c:
                    q += 1
                done.update((u, v) for u in range(i, k) for v in range(j, q))
                u, v = x + ((i + k) / 2 - wide / 2) * unit, (tall / 2 - (j + q) / 2) * unit
                if flat:
                    self.box(u, y + v, z, (k - i) * unit, (q - j) * unit, deep, colors[c])
                else:
                    self.box(u, y, z + v, (k - i) * unit, deep, (q - j) * unit, colors[c])

    def patches(self, w, d, z, h, color, n, size=(30, 90), proud=1.6, faces=(0, 1, 2, 3)):
        """Uneven patches of render scattered over the four walls."""
        rng = self.rng
        for i in range(n):
            f = rng.choice(faces)
            span = w if f % 2 == 0 else d
            a, b = rng.uniform(*size), rng.uniform(size[0], size[1]) * 0.6
            if a > span - 20 or b > h - 10:
                continue
            with self.face(f, w, d, z):
                u, v = rng.uniform(-(span - a) / 2 + 5, (span - a) / 2 - 5), rng.uniform(b / 2 + 3, h - b / 2 - 3)
                self.box(u, 0, v, a, proud * 2, b, color)
                if rng.random() < 0.5:
                    self.box(u + a * 0.2, 0, v + b * 0.4, a * 0.6, proud * 2.4, b * 0.6, color)

    def courses(self, w, d, z, h, color, course=34, long=2.2, core="stone", faces=(0, 1, 2, 3)):
        """Coursed masonry over a solid core."""
        rows = max(1, round(h / course))
        height = h / rows
        self.put(0, 0, z, w - 12, d - 12, h, core)
        for f in range(4):
            span = w if f % 2 == 0 else d - 12
            with self.face(f, w, d, z):
                if f not in faces:
                    self.put(0, 5, 0, span, 12, h, color)
                    continue
                count = max(2, round(span / (course * long)))
                for j in range(rows):
                    ends = [0] + [(i + 0.5 * (j % 2)) * span / count for i in range(1 - j % 2, count)] + [span]
                    for a, b in zip(ends, ends[1:]):
                        self.box((a + b - span) / 2, 6, (j + 0.5) * height, b - a - 2, 14, height - 2, color)

    def boards(self, x, y, z, w, d, h, color, pitch=26, along="y"):
        """A deck of planks with its top at z."""
        span = w if along == "y" else d
        n = max(1, round(span / pitch))
        for i in range(n):
            u = (i + 0.5) * span / n - span / 2
            if along == "y":
                self.box(x + u, y, z - h / 2, span / n - 1.5, d, h, color)
            else:
                self.box(x, y + u, z - h / 2, w, span / n - 1.5, h, color)

    def tiles(self, x, y, z, w, d, h, color, size=60, gap=2):
        p, q = max(1, round(w / size)), max(1, round(d / size))
        for i in range(p):
            for j in range(q):
                self.box(x + (i + 0.5) * w / p - w / 2, y + (j + 0.5) * d / q - d / 2, z - h / 2, w / p - gap, d / q - gap,
                         h, color)

    # Small things ---------------------------------------------------------------------------------

    def jar(self, x, y, z, r, h, color, lid=None):
        for f, t, g in ((0.62, 0, 0.2), (0.95, 0.18, 0.45), (0.72, 0.6, 0.2), (0.45, 0.78, 0.14)):
            for a in (0, pi / 4):
                self.put(x, y, z + t * h, r * 1.7 * f, r * 1.7 * f, g * h, color, rz=a)
        self.put(x, y, z + h * 0.9, r * 1.05, r * 1.05, h * 0.09, lid or color)
        if not lid:
            self.put(x, y, z + h * 0.96, r * 0.7, r * 0.7, h * 0.04, "dark")

    def basket(self, x, y, z, r, h, fill=None, color="rope", n=10):
        for i, f in enumerate((0.84, 0.95, 1.0)):
            self.drum(x, y, z + i * h / 3, r * f, h / 3, color, 8, turn=9 * i)
        if fill:
            self.drum(x, y, z + h, r * 0.82, 2, fill, 8)
            for _ in range(n):
                a, q = self.rng.uniform(0, 2 * pi), self.rng.uniform(0, r * 0.62)
                s = r * self.rng.uniform(0.28, 0.42)
                self.box(x + q * cos(a), y + q * sin(a), z + h + s * 0.35, s, s, s, fill, rz=a)

    def sack(self, x, y, z, s=1.0, color="linen", turn=0, band=None):
        with self.at(x, y, z, turn):
            self.put(0, 0, 0, 52 * s, 38 * s, 16 * s, color)
            self.put(0, 0, 8 * s, 58 * s, 44 * s, 30 * s, color)
            self.put(0, 0, 36 * s, 44 * s, 32 * s, 14 * s, color)
            self.put(0, 0, 48 * s, 18 * s, 16 * s, 12 * s, band or color)
            if band:
                self.box(0, 0, 22 * s, 60 * s, 46 * s, 5 * s, band)

    def crate(self, x, y, z, s=60, color="plank", turn=0, fill=None):
        with self.at(x, y, z, turn):
            self.put(0, 0, 0, s - 6, s - 6, s * 0.8, color)
            for t in (0.06, 0.4, 0.74):
                for u in sides:
                    self.put(0, u * (s / 2 - 3), s * t, s, 5, s * 0.2, "wood")
                    self.put(u * (s / 2 - 3), 0, s * t, 5, s, s * 0.2, "wood")
            if fill:
                for i in range(9):
                    self.box((i % 3 - 1) * s * 0.27, (i // 3 - 1) * s * 0.27, s * 0.86, s * 0.25, s * 0.25, s * 0.22, fill,
                             rz=self.rng.random())

    def barrel(self, x, y, z, r, h, color="plank", hoop="iron", top=None):
        for t, f in ((0, 0.86), (0.2, 1), (0.8, 0.86)):
            self.drum(x, y, z + t * h, r * f, h * (0.6 if t == 0.2 else 0.2), color, 8)
        for t in (0.16, 0.74):
            self.drum(x, y, z + t * h, r * 1.05, h * 0.07, hoop, 8)
        self.drum(x, y, z + h, r * 0.74, 2, top or "wood", 8)

    def heap(self, x, y, z, r, h, color, n=8, steps=4):
        for i in range(steps):
            f = 1 - i / steps
            self.drum(x, y, z + i * h / steps, r * f, h / steps + 1, color, n, turn=11 * i)

    def lantern(self, x, y, z, s=1.0, metal="iron", light=False, glow="lamp"):
        """A hanging lantern around its centre."""
        self.box(x, y, z, 22 * s, 22 * s, 30 * s, glow)
        for i in sides:
            for j in sides:
                self.box(x + i * 11 * s, y + j * 11 * s, z, 4 * s, 4 * s, 34 * s, metal)
            self.box(x, y, z + i * 18 * s, 30 * s, 30 * s, 6 * s, metal)
        self.box(x, y, z + 24 * s, 17 * s, 17 * s, 7 * s, metal)
        self.box(x, y, z + 31 * s, 6 * s, 6 * s, 9 * s, metal)
        if light:
            self.light(x, y, z)

    def awning(self, x, y, z, w, out, drop, colors, n=8, poles=None, front=0.0, thick=5):
        """Striped cloth falling to the south from (y, z)."""
        for i in range(n):
            u = x + ((i + 0.5) / n - 0.5) * w
            c = colors[i % len(colors)]
            self.beam((u, y, z), (u, y - out * 0.55, z - drop * 0.42), thick, c, w / n + 0.5)
            self.beam((u, y - out * 0.53, z - drop * 0.4), (u, y - out, z - drop), thick, c, w / n + 0.5)
            self.box(u, y - out, z - drop - 9, w / n - 2, 4, 20, c)
        if poles:
            for s in sides:
                self.put(x + s * (w / 2 - 8), y - out + 6, front, 9, 9, z - drop - front, poles)

    def banner(self, x, y, z, w, h, color, trim, emblem=None, unit=5, ink=None, pole=True):
        """Hanging cloth with its top at z."""
        if pole:
            self.box(x, y, z + 4, w + 24, 8, 8, "wood")
            for s in sides:
                self.box(x + s * (w / 2 + 12), y, z + 4, 12, 12, 12, "gold")
        self.box(x, y, z - h / 2, w, 5, h, color)
        for s in sides:
            self.box(x + s * (w / 2 - 5), y - 1, z - h / 2, 6, 5, h, trim)
        self.box(x, y - 1, z - 12, w - 6, 5, 6, trim)
        for i in range(3):
            self.box(x + (i - 1) * w / 3, y, z - h - 7, w / 3 - 5, 5, 16, color if i % 2 else trim)
        if emblem:
            self.bitmap(x, y - 4, z - h * 0.5, emblem, unit, ink)

    def plant(self, x, y, z, r, h, color="leaf", n=9, bloom=None):
        for i in range(n):
            a, q = self.rng.uniform(0, 2 * pi), self.rng.uniform(0, r * 0.65)
            s = r * self.rng.uniform(0.5, 0.95)
            self.box(x + q * cos(a), y + q * sin(a), z + self.rng.uniform(0.25, 0.8) * h, s, s, s * 0.8, color, rz=a)
        for i in range(n if bloom else 0):
            a, q = self.rng.uniform(0, 2 * pi), self.rng.uniform(0, r * 0.9)
            s = r * 0.24
            self.box(x + q * cos(a), y + q * sin(a), z + self.rng.uniform(0.6, 1.05) * h, s, s, s, bloom)

    def tree(self, x, y, z, h, r, trunk="wood", color="leaf", n=16, fruit=None):
        self.put(x, y, z, r * 0.2, r * 0.2, h * 0.7, trunk)
        for i in range(3):
            a = i * 2.1 + 0.4
            self.beam((x, y, z + h * 0.42), (x + r * 0.55 * cos(a), y + r * 0.55 * sin(a), z + h * 0.72), r * 0.12, trunk)
        with self.at(x, y, z + h * 0.62):
            for i in range(n):
                a, q = i * 2.4, r * 0.75 * sqrt((i + 0.5) / n)
                s = r * self.rng.uniform(0.55, 0.8)
                top = h * 0.36 * (1 - (q / r) ** 2)
                self.box(q * cos(a), q * sin(a), self.rng.uniform(0.2, 1) * top, s, s, s * 0.7, color, rz=a)
            for i in range(n if fruit else 0):
                a, q = i * 2.4 + 0.7, r * 0.95 * sqrt((i + 0.5) / n)
                self.box(q * cos(a), q * sin(a), h * 0.36 * (1 - (q / r) ** 2) * 0.8 + r * 0.22, 13, 13, 13, fruit)

    def palm(self, x, y, z, h, r=130, trunk="wood", color="leaf", fronds=9):
        for i in range(round(h / 34)):
            self.put(x + sin(i * 0.4) * 5, y, z + i * 34, 25 - i * 0.6, 25 - i * 0.6, 35, trunk, rz=i * 0.5)
        for i in range(fronds):
            a = 2 * pi * i / fronds
            p = [(x + r * t * cos(a), y + r * t * sin(a), z + h + k) for t, k in ((0, 5), (0.45, 36), (0.8, 12), (1, -36))]
            for (s, e), w in zip(zip(p, p[1:]), (22, 28, 17)):
                self.beam(s, e, 5, color, w)

    def cloth(self, x, y, z, w, h, colors, bands=5):
        """A patterned carpet or cloth hanging against a wall, top at z."""
        self.box(x, y, z - h / 2, w, 4, h, colors[0])
        self.box(x, y - 1, z - h / 2, w - 12, 4, h - 14, colors[1])
        for i in range(bands):
            v = z - h * (i + 1) / (bands + 1)
            self.box(x, y - 2, v, w * (0.62 if i % 2 else 0.34), 4, h / (bands + 1) * 0.62, colors[2 + i % (len(colors) - 2)])
            if i % 2 == 0:
                self.box(x, y - 2.6, v, w * 0.7, 4, h / (bands + 1) * 0.2, colors[2 + (i + 1) % (len(colors) - 2)])

    def rug(self, x, y, z, w, d, colors):
        self.box(x, y, z + 1, w, d, 3, colors[0])
        self.box(x, y, z + 2, w - 18, d - 18, 3, colors[1])
        self.box(x, y, z + 3, w - 34, d - 34, 3, colors[0])
        for i in range(3):
            v = (i - 1) * (d - 50) / 3
            self.box(x, y + v, z + 4, min(w * 0.4, 70), min(w * 0.4, 70), 3, colors[2], rz=pi / 4)
            self.box(x, y + v, z + 5, min(w * 0.2, 34), min(w * 0.2, 34), 3, colors[1], rz=pi / 4)


# Interiors --------------------------------------------------------------------------------------------


class Room:
    """Mixed into a realm's Asset. Origin on the floor in the middle, door in the south wall."""

    height = 220
    looks = {"floor": "plank", "wall": "cream", "trim": "beam", "top": "plank", "leg": "beam", "cloth": "red", "accent": "gold"}

    def shell(self, w, d, floor="boards", tile=60, gap=150):
        k = self.looks
        self.w, self.d = w, d
        self.door = (0, -d / 2)
        self.gap = gap
        self.put(0, 0, -20, w + 60, d + 60, 8, "dark")
        if floor == "boards":
            self.boards(0, 0, 0, w, d, 10, k["floor"], 32)
        else:
            self.tiles(0, 0, 0, w, d, 10, k["floor"], tile)
        h = self.height
        self.put(0, d / 2 + 15, -12, w + 60, 30, h + 12, k["wall"])
        for s in sides:
            self.put(s * (w / 2 + 15), 0, -12, 30, d, h + 12, k["wall"])
            self.block(s * (w / 2 + 25), 0, 50, d + 100, h + 60)
            side = (w + 60 - gap) / 2
            self.put(s * (gap / 2 + side / 2), -d / 2 - 15, -12, side, 30, 50, k["wall"])
            self.box(s * (gap / 2 + side / 2), -d / 2 - 15, 40, side + 4, 34, 7, k["trim"])
            self.put(s * (gap / 2 + 6), -d / 2 - 15, -12, 14, 36, 70, k["trim"])
        self.block(0, d / 2 + 25, w + 100, 50, h + 60)
        # One long box also closes the doorway: leaving is an action, not a step into the void.
        self.block(0, -d / 2 - 30, w + 100, 50, h + 60)
        self.box(0, d / 2 + 15, h + 3, w + 66, 36, 8, k["trim"])
        for s in sides:
            self.box(s * (w / 2 + 15), 0, h + 3, 36, d, 8, k["trim"])
        self.box(0, -d / 2 - 10, 0, gap - 8, 40, 5, k["trim"])
        self.rug(0, -d / 2 + 62, 0, gap - 20, 78, [k["cloth"], k["accent"], k["cloth"]])
        self.spot("door", 0, -d / 2 + 60, 0)
        return self

    def table(self, x, y, w=160, d=80, h=74, seats="bench", turn=0, spot="table", ware=True):
        k = self.looks
        with self.at(x, y, 0, turn):
            self.box(0, 0, h - 4, w, d, 8, k["top"])
            self.box(0, 0, h - 11, w - 14, d - 14, 7, k["leg"])
            for i in sides:
                for j in sides:
                    self.put(i * (w / 2 - 10), j * (d / 2 - 10), 0, 9, 9, h - 8, k["leg"])
            if ware:
                self.ware(w, d, h)
            self.block(0, 0, w, d, h + 6)
        if seats:
            for s in sides:
                with self.at(x, y, 0, turn):
                    with self.at(0, s * (d / 2 + 34)):
                        if seats == "bench":
                            self.box(0, 0, 42, w - 10, 30, 7, k["top"])
                            for i in sides:
                                self.put(i * (w / 2 - 20), 0, 0, 9, 24, 39, k["leg"])
                            self.block(0, 0, w - 10, 30, 46)
                        else:
                            for i in range(max(1, round(w / 80))):
                                u = (i + 0.5) * w / max(1, round(w / 80)) - w / 2
                                self.drum(u, 0, 0, 20, 14 if seats == "cushion" else 42, k["cloth"] if seats == "cushion" else k["top"], 8)
                    u, v, _ = self.world(-w / 2 - 45 if s < 0 else w / 2 + 45, s * 20)
                    face = self.world(0, 0)
                if spot:
                    self.spot(spot, u, v, round(90 - atan2(face[1] - v, face[0] - u) * 180 / pi))

    def ware(self, w, d, h):
        rng = self.rng
        for i in range(max(2, round(w / 45))):
            u, v = rng.uniform(-w / 2 + 14, w / 2 - 14), rng.choice(sides) * rng.uniform(d * 0.12, d / 2 - 12)
            kind = rng.random()
            if kind < 0.4:
                self.drum(u, v, h, 9, 3, "clay", 8)
                self.box(u, v, h + 5, 8, 8, 5, rng.choice(["fruit", "grain", "leaf"]))
            elif kind < 0.75:
                self.put(u, v, h, 7, 7, 11, rng.choice(["clay", "brass", "wood"]))
            else:
                self.jar(u, v, h, 7, 20, "clay")
        self.put(0, 0, h, 12, 12, 3, "brass")
        self.put(0, 0, h + 3, 5, 5, 12, "lamp")

    def counter(self, x, y, w, d=60, h=96, turn=0, color=None):
        k = self.looks
        with self.at(x, y, 0, turn):
            self.put(0, 0, 0, w, d, h - 8, color or k["wall"])
            self.box(0, 0, h - 4, w + 12, d + 12, 9, k["top"])
            self.box(0, -d / 2, 10, w + 4, 8, 20, k["leg"])
            for i in range(max(2, round(w / 60))):
                self.box(((i + 0.5) / max(2, round(w / 60)) - 0.5) * w, -d / 2, h / 2, 40, 5, h * 0.5, k["top"])
            self.block(0, 0, w + 6, d + 6, h)

    def shelf(self, x, y, w, goods, turn=0, h=180, levels=4, d=36):
        k = self.looks
        rng = self.rng
        with self.at(x, y, 0, turn):
            self.put(0, d / 2 - 3, 0, w, 6, h, k["leg"])
            for s in sides:
                self.put(s * (w / 2 - 3), 0, 0, 7, d, h, k["leg"])
            for j in range(levels):
                z = 14 + j * (h - 14) / levels
                self.box(0, 0, z - 3, w, d, 6, k["top"])
                n = max(2, round(w / 30))
                for i in range(n):
                    if rng.random() < 0.12:
                        continue
                    u = ((i + 0.5) / n - 0.5) * (w - 14)
                    kind = rng.choice(goods)
                    self.good(kind, u, -2, z)
            self.box(0, 0, h, w + 6, d + 4, 7, k["leg"])
            self.block(0, 0, w, d + 6, h)

    def good(self, kind, u, v, z):
        rng = self.rng
        if kind == "jar":
            self.jar(u, v, z, 11, rng.uniform(20, 28), rng.choice(["clay", "cream", "blue"]))
        elif kind == "bolt":
            c = rng.choice(["red", "blue", "gold", "linen", self.looks["cloth"], self.looks["accent"]])
            for i in range(rng.randint(1, 3)):
                self.put(u, v, z + i * 9, 24, 26, 8.5, c)
        elif kind == "book":
            for i in range(4):
                self.put(u - 9 + i * 6, v, z, 5, 20, rng.uniform(20, 28), rng.choice(["red", "blue", "leaf", "wood", "linen"]))
        elif kind == "scroll":
            for i in range(3):
                self.box(u - 7 + i * 7, v, z + 4, 6.5, 26, 6.5, "paper")
            self.box(u - 3, v, z + 11, 6.5, 26, 6.5, "paper")
        elif kind == "bowl":
            for i in range(3):
                self.drum(u, v, z + i * 6, 10 - i * 0.4, 5, rng.choice(["clay", "cream", "brass"]), 8)
        elif kind == "metal":
            self.jar(u, v, z, 10, rng.uniform(16, 26), rng.choice(["copper", "brass", "steel"]))
        elif kind == "glass":
            self.put(u, v, z, 12, 12, 18, rng.choice(["sky", "water", "leaf", "flower"]))
            self.put(u, v, z + 18, 6, 6, 8, "linen")
        elif kind == "sack":
            self.sack(u, v, z, 0.45, "linen")
        elif kind == "food":
            self.basket(u, v, z, 12, 11, rng.choice(["fruit", "grain", "leaf"]), n=4)
        elif kind == "salt":
            self.put(u, v, z, 18, 18, 12, "linen")
            self.put(u, v, z + 12, 11, 11, 7, "fdfdf8")

    def bed(self, x, y, w=95, l=195, turn=0, cloth=None, h=40, spot=True):
        """Head to the north before turning."""
        k = self.looks
        c = cloth or k["cloth"]
        with self.at(x, y, 0, turn):
            self.put(0, 0, h - 16, w, l, 10, k["top"])
            for i in sides:
                for j in sides:
                    self.put(i * (w / 2 - 5), j * (l / 2 - 5), 0, 9, 9, h + (30 if j > 0 else 6), k["leg"])
            self.box(0, l / 2 - 4, h + 14, w - 8, 6, 26, k["top"])
            self.put(0, 0, h - 6, w - 8, l - 8, 13, "linen")
            self.put(0, -l * 0.12, h - 4, w - 2, l * 0.68, 14, c)
            self.box(0, l * 0.18, h + 8, w - 1, 16, 7, k["accent"])
            self.box(0, -l * 0.25, h + 9, w - 1, 9, 4, k["accent"])
            self.put(0, l / 2 - 32, h + 5, w * 0.6, 28, 12, "linen")
            self.block(0, 0, w, l, h + 10)
            u, v, _ = self.world(-w / 2 - 45, 0)
            if spot is True:
                self.spot("bed", u, v, round(90 - turn))
            elif spot == "right":
                u, v, _ = self.world(w / 2 + 45, 0)
                self.spot("bed", u, v, round(-90 - turn))

    def chest(self, x, y, turn=0, w=90, d=52, h=54, spot=True):
        k = self.looks
        with self.at(x, y, 0, turn):
            self.put(0, 0, 0, w, d, h * 0.62, k["top"])
            self.put(0, 0, h * 0.62, w + 3, d + 3, h * 0.2, k["top"])
            self.put(0, 0, h * 0.8, w - 4, d - 8, h * 0.17, k["top"])
            for u in (-0.36, 0.36):
                self.put(u * w, 0, 0, 8, d + 6, h * 0.99, "iron")
            self.box(0, -d / 2 - 2, h * 0.6, 14, 6, 16, "gold")
            self.block(0, 0, w, d, h)
            u, v, _ = self.world(0, -d / 2 - 45)
            if spot:
                self.spot("chest", u, v, round(-turn))

    def board(self, x, y, turn=0, w=190, h=110):
        """The mission board, standing just in front of a wall."""
        k = self.looks
        rng = self.rng
        with self.at(x, y, 0, turn):
            for s in sides:
                self.put(s * w / 2, 0, 0, 12, 14, h + 78, k["leg"])
            self.box(0, 0, 62 + h / 2, w, 8, h, k["top"])
            for t in (60, 62 + h):
                self.box(0, -1, t, w + 24, 16, 9, k["leg"])
            self.box(0, 0, h + 80, w + 40, 30, 8, k["accent"])
            n = round(w / 34)
            for i in range(n):
                for j in range(2):
                    u, v = ((i + 0.5) / n - 0.5) * (w - 16) + rng.uniform(-4, 4), 62 + h * (0.28 + 0.44 * j) + rng.uniform(-5, 5)
                    self.box(u, -6, v, rng.uniform(20, 28), 2, rng.uniform(28, 38), "paper", ry=rng.uniform(-0.08, 0.08))
                    self.box(u, -8, v + 13, 5, 3, 5, "red")
                    self.box(u, -7.6, v - 2, 13, 1.5, 3, k["leg"])
            self.block(0, 0, w + 20, 24, h + 80)
            u, v, _ = self.world(0, -70)
            self.spot("board", u, v, round(-turn))

    def seat(self, x, y, turn=0, kind="bench", w=150, cloth=None):
        """A wall bench facing its own south, with a spot in front."""
        k = self.looks
        with self.at(x, y, 0, turn):
            self.put(0, 0, 0, w, 42, 36, k["leg"])
            self.box(0, 0, 39, w + 4, 46, 7, k["top"])
            self.box(0, 0, 45, w - 8, 38, 7, cloth or k["cloth"])
            for i in range(max(1, round(w / 55))):
                n = max(1, round(w / 55))
                self.box(((i + 0.5) / n - 0.5) * w, 14, 58, 34, 11, 26, k["accent"] if i % 2 else cloth or k["cloth"], rx=0.25)
            self.block(0, 0, w, 44, 48)
            u, v, _ = self.world(0, -65)
            self.spot(kind, u, v, round(180 - turn))

    def throne(self, x, y, w=120, cloth=None):
        k = self.looks
        c = cloth or k["cloth"]
        self.put(x, y, 0, w, 74, 44, k["top"])
        self.box(x, y - 4, 48, w - 24, 62, 9, c)
        self.put(x, y + 34, 0, w + 6, 12, 150, k["top"])
        self.box(x, y + 26, 98, w - 26, 6, 86, c)
        for s in sides:
            self.put(x + s * (w / 2 - 6), y - 2, 40, 13, 70, 34, k["leg"])
            self.put(x + s * (w / 2), y + 34, 150, 15, 15, 18, k["accent"])
        self.box(x, y + 34, 154, w * 0.5, 14, 16, k["accent"])
        self.block(x, y, w + 6, 82, 150)

    def rack(self, x, y, w=140, turn=0, n=5, head="steel", h=190):
        """Upright polearms in a stand."""
        k = self.looks
        with self.at(x, y, 0, turn):
            for t in (18, 112):
                self.box(0, 0, t, w, 26, 9, k["leg"])
            for s in sides:
                self.put(s * w / 2, 0, 0, 10, 26, 122, k["leg"])
            for i in range(n):
                u = ((i + 0.5) / n - 0.5) * w
                self.put(u, -4, 10, 6, 6, h - 30, "wood")
                self.put(u, -4, h - 20, 10, 5, 26, head)
                self.put(u, -4, h - 26, 14, 7, 6, k["accent"])
            self.block(0, 0, w, 32, 130)


# Output -----------------------------------------------------------------------------------------------


def rows(m):
    def n(v):
        return f"{v:.0f}" if abs(v) >= 0.5 else "0"

    top = max(z + h / 2 * abs(cos(rx) * cos(ry)) + w / 2 * abs(sin(ry)) + d / 2 * abs(sin(rx) * cos(ry))
              for (_, _, z), (w, d, h), (rx, ry, _), _, _ in m.parts)
    yield " ".join(["piece", m.name, *map(n, (m.d, m.w, top, m.door[1], m.door[0]))])
    for x, y, z, w, d, h in m.solid:
        yield " ".join(["box", m.name, *map(n, (y, x, z + h / 2, d / 2, w / 2, h / 2))])
    for x, y, z, color in m.lights:
        yield " ".join(["light", m.name, *map(n, (y, x, z)), color])
    for kind, x, y, yaw in m.spots:
        yield " ".join(["spot", m.name, kind, *map(n, (y, x, 0, (yaw + 180) % 360 - 180))])


BANDS = [
    ["Court", "Landmark"],
    ["Hall", "Inn", "Tower"],
    ["House0", "House1", "House2", "House3", "House4"],
    ["Shop0", "Shop1", "Shop2", "WallTower", "Wall"],
    ["Gate", "Bridge", "Dock"],
    ["Well", "Stall0", "Stall1", "Lamp", "Fence", "Prop0", "Prop1", "Prop2", "Prop3", "Prop4", "Prop5"],
    ["RoomCourt", "RoomHall"],
    ["RoomInn", "RoomShop", "RoomHouse"],
]


def run(realm, pieces, ground="b48760", bands=BANDS):
    """Export every piece and, with -- --sheet, render Art/World/<realm>.png. -- --look A,B renders a close view to /tmp."""
    models = {m.name: m for m in pieces}
    assert sorted(models) == sorted(NAMES), sorted(set(NAMES) ^ set(models))
    for name in NAMES:
        m = models[name]
        m.count = len(m.parts)
    print(realm, " ".join(f"{n}:{models[n].count}" for n in NAMES))
    if "bpy" not in sys.modules:
        try:
            import bpy  # noqa: F401
        except ImportError:
            return
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    from studio_east import Studio

    studio = Studio(realm, models, ground)
    folder = here.parents[1] / "Content/Voxels/World" / realm
    studio.export(folder, [row for name in NAMES for row in rows(models[name])])
    if "--look" in args:
        studio.sheet([args[args.index("--look") + 1].split(",")], Path("/tmp/ct/kits-east") / f"{realm}.png")
    if "--sheet" in args:
        studio.sheet(bands, here / f"{realm}.png")
