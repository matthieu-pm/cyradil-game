"""Shared geometry for Vellmoor. Centimetres, front towards -Y."""

from math import atan, cos, hypot, pi, sin, tan

from Medieval.grid import Model, palette, sides

palette.update({
    "roof": "8f2c27 9c332c a63a30 862826 b2432f".split(),
    "dusk": "3b2d3a 46343f 2f2631 51394a".split(),
    "spire": "2a2230 33293a 3d3043".split(),
    "rampart": "8b7466 7f6a5d 95806f 76645b 9c8774".split(),
    "chalk": "efe3d1 e8dac4 f4eadb".split(),
    "plank": "6f4a33 7c5338 66432f 85593b".split(),
    "lime": "d9cbb0 cfc0a3 e3d6bd".split(),
    "ochre": "c8923f d6a24b".split(),
    "linen": "eadcc0 f2e6cf".split(),
    "stained": "e8563f ffcf5a 4b8de8 b04ad8 ff9b45".split(),
})
for name in ("stained", "candle"):
    palette.setdefault(name, ["ffd27a"])
GLOWING = {"glass", "light", "fire", "stained", "candle"}
SHUTTERS = ["2f5a52", "5a2f35", "3c4a6b", "6b5a2f", "33463a"]


class Asset(Model):
    def __init__(self, name, w=0, d=0):
        super().__init__(name, w, d)
        self.solid = []
        self.lights = []

    def light(self, x, y, z, radius=520, color="ffb066", strength=2600):
        """A point light the game adds wherever the model is placed."""
        self.lights.append((x, y, z, radius, color, strength))

    def box(self, x, y, z, w, d, h, color, rx=0, ry=0, rz=0):
        super().box(x, y, z, w, d, h, color, rx, ry, rz)
        center, size, rotation, tint, lit = self.parts[-1]
        self.parts[-1] = (center, size, rotation, tint, lit or color in GLOWING)

    def add(self, other, x=0, y=0, z=0):
        for (i, j, k), size, rotation, tint, lit in other.parts:
            self.parts.append(((i + x, j + y, k + z), size, rotation, tint, lit))

    def block(self, x, y, w, d, h=260):
        """A collision box in model space."""
        self.solid.append((x, y, w, d, h))

    def ring(self, x, y, z, r, t, h, color, n=16, start=0):
        chord = 2 * (r + t / 2) * tan(pi / n) + 1.5
        for i in range(n):
            a = start + i * 2 * pi / n
            self.box(x + r * cos(a), y + r * sin(a), z, t, chord, h, color, rz=a)

    def cone(self, x, y, z, r, h, color, steps=None, trim=None):
        steps = steps or max(6, round(h / 32))
        for i in range(steps):
            f = 1 - i / steps
            s = 2 * r * f + 6
            for a in (0, pi / 4):
                self.box(x, y, z + (i + 0.5) * h / steps, s, s, h / steps + 1, color, rz=a)
            if trim and i == 0:
                for a in (0, pi / 4):
                    self.box(x, y, z + 4, s + 14, s + 14, 10, trim, rz=a)
        self.box(x, y, z + h + 18, 8, 8, 40, "gold")
        self.box(x, y, z + h + 30, 18, 4, 4, "gold")

    def pyramid(self, x, y, z, w, d, h, color, steps=None):
        steps = steps or max(5, round(h / 30))
        for i in range(steps):
            f = 1 - i / steps
            self.box(x, y, z + (i + 0.5) * h / steps, w * f + 8, d * f + 8, h / steps + 1, color)
        self.box(x, y, z + h + 14, 8, 8, 30, "gold")


def spaced(length, n):
    return [0.0] if n < 2 else [(i / (n - 1) - 0.5) * length for i in range(n)]


def gable(m, w, d, z, rise, roof="roof", wall="chalk", over=34, cap="dusk"):
    """A stepped tile roof with its ridge along X and slopes facing ±Y."""
    b = m.box
    n = max(4, round(d / 2 / 26))
    step = (d / 2 + over) / n
    pitch = rise / (d / 2 + over)
    shade = m.rng.choice(palette[roof])
    for j in range(n):
        y = (j + 0.5) * step
        h = z + rise - y * pitch
        if y - step / 2 < d / 2:
            for s in sides:
                b(0, s * y, (z + h) / 2 - 2, w - 6, step, h - z, wall)
        for s in sides:
            row = shade if j % 3 else roof
            b(0, s * y, h, w + 2 * over, step + 1, step * pitch + 9, row)
            b(0, s * (y + step * 0.5 - 2), h - step * pitch * 0.5 - 4, w + 2 * over + 2, 4, 6, "dusk")
    for s in sides:
        for t in sides:
            m.beam((s * (w / 2 + over - 2), t * (d / 2 + over), z + 4), (s * (w / 2 + over - 2), 0, z + rise + 8), 12,
                   "beam", 8)
    b(0, 0, z + rise + 6, w + 2 * over + 10, 22, 14, cap)


def hip(m, w, d, z, rise, roof="roof", over=30):
    """A stepped hipped roof."""
    n = max(4, round(min(w, d) / 2 / 24))
    shade = m.rng.choice(palette[roof])
    for i in range(n):
        f = i / n
        m.box(0, 0, z + (i + 0.5) * rise / n, (w + 2 * over) * (1 - f) + 30 * f, (d + 2 * over) * (1 - f) + 30 * f,
              rise / n + 2, shade if i % 2 else roof)
    m.box(0, 0, z + rise + 5, max(30, w - d + 30), 26, 12, "dusk")


def window(m, x, y, z, w=52, h=74, lit=True, shutter=None, face=0, sill="beam"):
    """A window on a wall facing -Y (face 0), +X (1), +Y (2) or -X (3)."""
    a = m.angle
    m.angle = a + face * pi / 2
    u, v = rotate(x, y, -face * pi / 2)
    b = m.box
    b(u, v - 3, z, w, 6, h, "light" if lit else "glass")
    b(u, v - 6, z, 5, 4, h, "beam")
    b(u, v - 6, z + 6, w, 4, 5, "beam")
    for s in sides:
        b(u + s * (w / 2 + 3), v - 5, z, 7, 8, h + 10, "beam")
    b(u, v - 8, z - h / 2 - 6, w + 18, 14, 8, sill)
    b(u, v - 5, z + h / 2 + 5, w + 14, 9, 8, "beam")
    if shutter:
        for s in sides:
            b(u + s * (w * 0.75 + 6), v - 6, z, w / 2, 4, h, shutter)
            b(u + s * (w * 0.75 + 6), v - 9, z, w / 2 - 10, 2, 4, "iron")
    m.angle = a


def rotate(x, y, a):
    return x * cos(a) - y * sin(a), x * sin(a) + y * cos(a)


def door(m, x, y, z=0, w=110, h=215, color="plank", face=0, lamp=True):
    a = m.angle
    m.angle = a + face * pi / 2
    u, v = rotate(x, y, -face * pi / 2)
    b = m.box
    b(u, v - 4, z + h / 2, w, 8, h, color)
    for i in spaced(w - 24, 4):
        b(u + i, v - 9, z + h / 2, 4, 3, h - 10, "beam")
    for t in (0.25, 0.75):
        b(u, v - 10, z + h * t, w - 8, 3, 9, "iron")
    b(u + w * 0.3, v - 12, z + h * 0.5, 8, 6, 8, "brass")
    for s in sides:
        b(u + s * (w / 2 + 8), v - 7, z + h / 2 + 5, 16, 14, h + 10, "beam")
    b(u, v - 8, z + h + 12, w + 40, 18, 18, "beam")
    b(u, v - 22, z + 6, w + 40, 44, 12, "stone")
    if lamp:
        m.lantern(u + w / 2 + 44, v - 30, z + h - 10)
        b(u + w / 2 + 44, v - 15, z + h + 20, 6, 30, 6, "iron")
    m.angle = a


def frame(m, w, d, z, h, posts=150, braces=True):
    """Timber framing over a plastered storey of the given footprint."""
    b = m.box
    for face in range(4):
        m.angle = face * pi / 2
        span, back = (w, d) if face % 2 == 0 else (d, w)
        count = max(2, round(span / posts) + 1)
        xs = spaced(span - 10, count)
        for x in xs:
            b(x, -back / 2 - 3, z + h / 2, 12, 8, h, "beam")
        for t in (6, h - 6):
            b(0, -back / 2 - 4, z + t, span + 8, 10, 12, "beam")
        if braces:
            for i, (p, q) in enumerate(zip(xs, xs[1:])):
                if (i + face) % 3 == 1:
                    s = 1 if i % 2 else -1
                    m.beam((p + 8, -back / 2 - 3, z + (12 if s > 0 else h - 12)),
                           (q - 8, -back / 2 - 3, z + (h - 12 if s > 0 else 12)), 8, "beam", 7)
    m.angle = 0


def masonry(m, w, d, z, h, color="rampart", course=34):
    rows = max(1, round(h / course))
    height = h / rows
    m.box(0, 0, z + h / 2, w - 12, d - 12, h, "base")
    for face in range(4):
        m.angle = face * pi / 2
        span, back = (w, d) if face % 2 == 0 else (d - 24, w)
        count = max(2, round(span / (course * 2.3)))
        for j in range(rows):
            ends = [0] + [(i + 0.5 * (j % 2)) * span / count for i in range(1 - j % 2, count)] + [span]
            for a, c in zip(ends, ends[1:]):
                m.box((a + c - span) / 2, 7 - back / 2, z + (j + 0.5) * height, c - a - 1.6, 14, height - 1.6, color)
    m.angle = 0


def chimney(m, x, y, z, h):
    for i in range(round(h / 30)):
        m.box(x, y, z + i * 30 + 15, 64, 64, 29, "stone")
    m.box(x, y, z + h + 6, 76, 76, 12, "cap")
    m.box(x, y, z + h + 16, 34, 34, 14, "black")


def banner(m, x, y, z, color, length=170, width=70, emblem="gold"):
    b = m.box
    b(x, y, z + 6, width + 26, 10, 10, "iron")
    b(x, y + 2, z - length / 2, width, 5, length, color)
    for s in sides:
        b(x + s * (width / 2 - 7), y - 1, z - length / 2, 8, 5, length, "gold")
    b(x, y - 2, z - length * 0.45, width * 0.4, 3, width * 0.5, emblem)
    b(x, y - 2, z - length * 0.45 + width * 0.32, width * 0.16, 3, 14, emblem)
    for i in range(3):
        b(x + (i - 1) * width / 3, y + 2, z - length - 6, width / 3 - 6, 5, 12, color)


def sign(m, x, y, z, color, emblem, out=80):
    b = m.box
    b(x, y - out / 2, z + 40, 8, out, 8, "iron")
    b(x, y - out + 10, z, 6, 60, 52, color)
    b(x, y - out + 10, z, 8, 50, 42, "plank")
    b(x - 5, y - out + 10, z, 3, 26, 26, emblem)
    for s in sides:
        b(x, y - out + 10 + s * 18, z + 34, 3, 3, 18, "iron")
