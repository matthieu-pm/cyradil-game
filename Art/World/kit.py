"""Shared geometry for the western building kits. Centimetres, X east, Y north, Z up, fronts towards -Y.

Each realm script fills the palette, builds one Asset per piece and calls build(). The geometry is plain Python, so
`python3 Art/World/vale.py` rewrites the meshes and kit.txt in seconds; Blender is only needed for the contact sheet:
`blender -b --factory-startup --python-exit-code 1 -P Art/World/vale.py -- --preview`.
"""

import struct
import sys
from contextlib import contextmanager
from math import atan2, ceil, cos, hypot, pi, radians, sin, sqrt, tau
from pathlib import Path
from random import Random

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "Content/Voxels/World"
sides = (-1, 1)

PIECES = ("House0 House1 House2 House3 House4 Shop0 Shop1 Shop2 Inn Hall Court Landmark Tower WallTower Gate Wall "
          "Well Stall0 Stall1 Bridge Dock Lamp Fence Prop0 Prop1 Prop2 Prop3 Prop4 Prop5 "
          "RoomHouse RoomShop RoomInn RoomHall RoomCourt").split()

palette = {name: shades.split() for name, shades in {
    "stone": "86827a 888884 9d9588 a49683 797b7c 787675",
    "cap": "b4ae98 a89d89 968d7b c3b295",
    "base": "565767 646273 555369 484c62",
    "wood": "724635 804c34 925637 6c4033 9e603b",
    "board": "9b5b39 a96a40 b9804b",
    "beam": "462e2a 4e332c",
    "iron": "343345 3b3b4c",
    "black": "28232b",
    "glass": "375263 2f4a5c 41606b",
    "light": "ffcc64 ffad42 ffd98a",
    "fire": "f48a2a ed5223 ffbd55",
    "gold": "ffc573",
    "brass": "b97743 c98a4e",
    "linen": "e9dcc0 f2e6cf dfd0b0",
    "straw": "b58a3d ba9745 a18236 d5a651",
    "leaf": "54813b 799647 95aa4c 6b943d",
    "moss": "3c653b 618032 507336 426b51",
    "flower": "f8d163 fff5cc e88853 d96a6f",
    "soil": "684637 77513c 81583e",
    "water": "227083 207889 237b8c 24788b",
    "snow": "eef3f6 e2ebf1 f7fafb d8e4ec",
    "paving": "bca985 b5a080 a89b81 c6b592 a99c86",
    "books": "7a3b3b 3b5a7a 4d6b3f a5813f 5a4470 d8c79a",
    "clay": "b0623c a1552f c27a4b",
}.items()}
GLOWING = {"light", "fire"}


def rotate(x, y, a):
    return x * cos(a) - y * sin(a), x * sin(a) + y * cos(a)


def spaced(length, n):
    return [0.0] if n < 2 else [(i / (n - 1) - 0.5) * length for i in range(n)]


def lerp(a, b, t):
    return tuple(i + (j - i) * t for i, j in zip(a, b))


def normal(a, b, c):
    u, v = [q - p for p, q in zip(a, b)], [q - p for p, q in zip(a, c)]
    n = u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]
    size = sqrt(sum(i * i for i in n)) or 1
    return tuple(i / size for i in n)


CUBE = ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5))


class Asset:
    def __init__(self, name, size=None, room=False):
        """size = (width, depth) keeps the origin where it is; otherwise the model is centred on its own bounds."""
        self.name, self.size, self.room = name, size, room
        self.parts, self.solids, self.lamps, self.spots = [], [], [], []
        self.door = None
        self.rng = Random(name)
        self.frame = 0.0, 0.0, 0.0, 0.0

    # Placement --------------------------------------------------------------------------------

    @contextmanager
    def at(self, x=0, y=0, z=0, turn=0):
        """Everything made inside is moved, then turned counter-clockwise by `turn` degrees."""
        before = self.frame
        self.frame = (*self.world(x, y, z), before[3] + radians(turn))
        yield self
        self.frame = before

    def face(self, w, d, k, z=0):
        """The wall plane of a w by d block: 0 south, 1 east, 2 north, 3 west. Local x runs along it, -y is outside."""
        x, y = ((0, -d / 2), (w / 2, 0), (0, d / 2), (-w / 2, 0))[k]
        return self.at(x, y, z, k * 90)

    def world(self, x, y, z):
        ox, oy, oz, a = self.frame
        x, y = rotate(x, y, a)
        return ox + x, oy + y, oz + z

    def tint(self, color):
        return self.rng.choice(palette[color]) if color in palette else color

    def part(self, points, faces, color, lit=False):
        self.parts.append(([self.world(*p) for p in points], faces, self.tint(color), lit or color in GLOWING))

    # Solids -----------------------------------------------------------------------------------

    def box(self, x, y, z, w, d, h, color, rx=0, ry=0, rz=0, lit=False):
        """A box about its centre, tilted by rx, ry, rz radians."""
        assert min(w, d, h) > 0, (self.name, w, d, h)
        points = [(i * w / 2, j * d / 2, k * h / 2) for k in sides for j in sides for i in sides]
        if rx or ry or rz:
            turned = []
            for a, b, c in points:
                b, c = rotate(b, c, rx)
                c, a = rotate(c, a, ry)
                a, b = rotate(a, b, rz)
                turned.append((a, b, c))
            points = turned
        self.part([(a + x, b + y, c + z) for a, b, c in points], CUBE, color, lit)

    def put(self, x, y, z, w, d, h, color, **turn):
        """A box standing on z."""
        self.box(x, y, z + h / 2, w, d, h, color, **turn)

    def beam(self, a, b, width, color, depth=None):
        x, y, z = (q - p for p, q in zip(a, b))
        self.box(*lerp(a, b, 0.5), sqrt(x * x + y * y + z * z), depth or width, width, color,
                 ry=-atan2(z, hypot(x, y)), rz=atan2(y, x))

    def prism(self, outline, y0, y1, color, lit=False):
        """A convex (x, z) outline, counter-clockwise seen from the south, pushed from y0 north to y1."""
        n = len(outline)
        points = [(x, y, z) for y in (y0, y1) for x, z in outline]
        faces = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
        faces += [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]
        self.part(points, faces, color, lit)

    def drum(self, x, y, z, r, h, color, n=10, top=None, lit=False, squash=1, start=0.5):
        """An upright n-sided column standing on z, tapering to radius `top`."""
        top = r if top is None else max(top, 0.5)
        points = [(x + q * sin(tau * (i + start) / n), y - q * squash * cos(tau * (i + start) / n), z + k)
                  for q, k in ((r, 0), (top, h)) for i in range(n)]
        faces = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
        faces += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        self.part(points, faces, color, lit)

    def panel(self, corners, thick, color):
        """A flat slab under three or four corners given counter-clockwise from above."""
        corners = [p for i, p in enumerate(corners) if sum(abs(a - b) for a, b in zip(p, corners[i - 1])) > 0.5]
        n = len(corners)
        if n < 3:
            return
        up = normal(*corners[:3])
        points = corners + [tuple(p - u * thick for p, u in zip(q, up)) for q in corners]
        faces = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
        faces += [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]
        self.part(points, faces, color)

    def ring(self, x, y, z, r, t, h, color, n=16, gap=1.5, start=0, arc=tau):
        """Upright blocks round a circle, standing on z."""
        chord = 2 * (r + t / 2) * sin(pi / (n * tau / arc)) + 1 - gap
        for i in range(n):
            a = start + (i + 0.5) * arc / n
            self.put(x + r * cos(a), y + r * sin(a), z, t, chord, h, color, rz=a)

    # Roofs ------------------------------------------------------------------------------------

    def slope(self, a, b, c, d, rows, cols, color, thick=9, lap=9, wander=0.25):
        """Lapped courses from the eave a-b (left to right seen from outside) up to the ridge d-c."""
        up = normal(a, b, c if c != b else d)
        lift = tuple(i * lap for i in up)

        def spot(u, t, raised):
            p = lerp(lerp(a, b, u), lerp(d, c, u), t)
            return tuple(i + j for i, j in zip(p, lift)) if raised else p

        for j in range(rows):
            low, high = j / rows, min(1, (j + 1.12) / rows)
            cuts = [0] + [(i + (0.5 if j % 2 else 0) + self.rng.uniform(-wander, wander)) / cols
                          for i in range(1 - j % 2, cols)] + [1]
            cuts = sorted(min(1, max(0, i)) for i in cuts)
            for u, v in zip(cuts, cuts[1:]):
                if v - u > 0.004:
                    self.panel([spot(u, low, True), spot(v, low, True), spot(v, high, False), spot(u, high, False)],
                               thick, "weather" if "weather" in palette and self.rng.random() < 0.05 else color)

    def snowcap(self, a, b, c, d, cover, thick=9, step=70, color="snow"):
        """Snow lying from the ridge d-c down a slope, with a ragged lower edge."""
        up = normal(a, b, c if c != b else d)
        span = hypot(b[0] - a[0], b[1] - a[1])
        n = max(3, round(span / (step + span / 40)))
        depth = cover
        for i in range(n):
            depth = min(1.0, max(0.03, depth * 0.45 + cover * self.rng.uniform(0.15, 1.0)))
            low = 1 - depth
            corners = [lerp(lerp(a, b, u), lerp(d, c, u), t) for u, t in
                       ((i / n, low), ((i + 1) / n, low), ((i + 1) / n, 1), (i / n, 1))]
            self.panel([tuple(p + q * (9 + thick) for p, q in zip(k, up)) for k in corners], thick, color)

    def skirt(self, w, d, z, w1, d1, z1, color, rows=None, cols=None, cap="beam", thick=9, lap=8, snow=0, capsize=13,
              faces=(0, 1, 2, 3)):
        """A roof ring from the eave rectangle w by d at z up to w1 by d1 at z1, all sizes outer."""
        for k in faces:
            (span, back), (top, inner) = ((w, d), (w1, d1)) if k % 2 == 0 else ((d, w), (d1, w1))
            with self.at(turn=90 * k):
                a, b = (-span / 2, -back / 2, z), (span / 2, -back / 2, z)
                c, e = (top / 2, -inner / 2, z1), (-top / 2, -inner / 2, z1)
                self.slope(a, b, c, e, rows or max(2, round(hypot((back - inner) / 2, z1 - z) / 40)),
                           cols or max(3, round(span / 95)), color, thick, lap)
                if snow:
                    self.snowcap(a, b, c, e, snow)
                if cap:
                    self.beam((b[0], b[1], z + lap), (c[0], c[1], z1 + lap), capsize, cap)

    def gable(self, w, d, z, rise, color, over=28, side=28, rows=None, cols=None, wall=None, edge="beam", cap=None,
              thick=9, lap=9, capsize=22, edgesize=13, snow=0):
        """A pitched roof with its ridge along X. The slopes meet the wall tops at z. Returns the ridge height."""
        pitch = rise / (d / 2)
        up = thick * hypot(1, pitch)
        low, top = z - over * pitch + up, z + rise + up
        x, y = w / 2 + side, d / 2 + over
        length = hypot(y, top - low)
        rows, cols = rows or max(4, round(length / 40)), cols or max(3, round(2 * x / 95))
        self.slope((-x, -y, low), (x, -y, low), (x, 0, top), (-x, 0, top), rows, cols, color, thick, lap)
        self.slope((x, y, low), (-x, y, low), (-x, 0, top), (x, 0, top), rows, max(2, cols // 2), color, thick, lap)
        if snow:
            self.snowcap((-x, -y, low), (x, -y, low), (x, 0, top), (-x, 0, top), snow)
            self.snowcap((x, y, low), (-x, y, low), (-x, 0, top), (x, 0, top), snow)
        if wall:
            with self.at(turn=90):
                self.prism([(-d / 2, z - 2), (d / 2, z - 2), (0, z + rise)], -w / 2, w / 2, wall)
        if edge:
            for s in sides:
                for t in sides:
                    self.beam((s * (x - 3), t * (y + 2), low - 3), (s * (x - 3), 0, top + 3), edgesize, edge, 9)
        self.put(0, 0, top - capsize * 0.25, 2 * x + 6, capsize, capsize * 0.7, cap or edge or color)
        return top

    def hip(self, w, d, z, rise, color, over=28, ridge=None, rows=None, cols=None, cap="beam", thick=9, lap=9,
            capsize=15, upturn=0, snow=0):
        """A hipped roof; ridge is its length along X (0 makes a pyramid)."""
        ridge = max(0, w - d) if ridge is None else ridge
        up = thick * hypot(1, rise / (d / 2))
        low, top = z - over * rise / (d / 2) + up, z + rise + up
        x, y, r = w / 2 + over, d / 2 + over, ridge / 2
        rows = rows or max(4, round(hypot(y, top - low) / 40))
        cols = cols or max(3, round(2 * x / 95))
        south, east = [(-x, -y, low), (x, -y, low)], [(x, -y, low), (x, y, low)]
        north, west = [(x, y, low), (-x, y, low)], [(-x, y, low), (-x, -y, low)]
        left, right = (-r, 0, top), (r, 0, top)
        self.slope(*south, right, left, rows, cols, color, thick, lap)
        self.slope(*east, right, right, rows, max(2, round(cols * d / w)), color, thick, lap)
        self.slope(*north, left, right, rows, max(2, cols // 2), color, thick, lap)
        self.slope(*west, left, left, rows, max(2, round(cols * d / w)), color, thick, lap)
        if snow:
            for (p, q), k, t in ((south, right, left), (east, right, right), (north, left, right), (west, left, left)):
                self.snowcap(p, q, k, t, snow)
        if cap:
            for s, end in ((-1, left), (1, right)):
                for t in sides:
                    self.beam((s * (x + 3), t * (y + 3), low + lap + upturn), (end[0], 0, top + lap), capsize, cap)
                    if upturn:
                        self.put(s * (x + 3), t * (y + 3), low + upturn, capsize, capsize, capsize * 1.4, cap)
            if ridge:
                self.box(0, 0, top + 5, ridge + 20, capsize + 6, capsize, cap)
        return top

    def lean(self, w, y0, z0, y1, z1, color, rows=None, cols=None, thick=8, lap=6, edge="beam", snow=0):
        """One slope rising from y0, z0 to y1, z1 (north of y0)."""
        rows = rows or max(2, round(hypot(y1 - y0, z1 - z0) / 46))
        self.slope((-w / 2, y0, z0), (w / 2, y0, z0), (w / 2, y1, z1), (-w / 2, y1, z1), rows,
                   cols or max(2, round(w / 120)), color, thick, lap)
        if snow:
            self.snowcap((-w / 2, y0, z0), (w / 2, y0, z0), (w / 2, y1, z1), (-w / 2, y1, z1), snow)
        if edge:
            for s in sides:
                self.beam((s * (w / 2 - 3), y0 - 2, z0 - 3), (s * (w / 2 - 3), y1, z1 - 3), 11, edge, 8)

    def shell(self, x, y, z, r, h, color, profile, n=16, thick=8, lap=4, half=False, start=0):
        """Rings of panels following (radius, height) fractions: domes, cones and spires."""
        for j, ((r0, h0), (r1, h1)) in enumerate(zip(profile, profile[1:])):
            for i in range(n):
                a, b = (tau * (i + k + start + (j % 2) * 0) / n for k in (0, 1))
                if half and sin((a + b) / 2) > 0.2:
                    continue
                corner = [(x + q * r * cos(e), y + q * r * sin(e), z + k * h)
                          for q, k, e in ((r0, h0, a), (r0, h0, b), (r1, h1, b), (r1, h1, a))]
                self.panel([(p[0] + cos((a + b) / 2) * lap * (k < 2), p[1] + sin((a + b) / 2) * lap * (k < 2), p[2])
                            for k, p in enumerate(corner)], thick, color)

    def dome(self, x, y, z, r, h, color, n=16, rows=6, shape="round", ribs=None, finial="gold", ribsize=9):
        if shape == "round":
            profile = [(cos(pi / 2 * j / rows), sin(pi / 2 * j / rows)) for j in range(rows + 1)]
        elif shape == "onion":
            profile = [(0.94, 0), (1.05, 0.14), (1.06, 0.28), (0.95, 0.45), (0.72, 0.62), (0.4, 0.77), (0.16, 0.89),
                       (0.03, 1)]
        else:
            profile = [(1 - (j / rows) ** 2.1, j / rows) for j in range(rows + 1)]
        profile = [(max(q, 0.02), k) for q, k in profile]
        self.shell(x, y, z, r, h, color, profile, n)
        if ribs:
            for i in range(n):
                a = tau * i / n
                for (r0, h0), (r1, h1) in zip(profile, profile[1:]):
                    self.beam((x + (r * r0 + 4) * cos(a), y + (r * r0 + 4) * sin(a), z + h * h0),
                              (x + (r * r1 + 4) * cos(a), y + (r * r1 + 4) * sin(a), z + h * h1), ribsize, ribs)
        if finial:
            self.finial(x, y, z + h, finial, max(0.7, r / 260))

    def cone(self, x, y, z, r, h, color, n=12, rows=None, finial="gold", flare=0.0):
        rows = rows or max(4, round(h / 55))
        profile = [(max(0.02, (1 - j / rows) + flare * (1 - j / rows) ** 4), j / rows) for j in range(rows + 1)]
        self.shell(x, y, z, r, h, color, profile, n, lap=6)
        if finial:
            self.finial(x, y, z + h, finial, 1)

    def finial(self, x, y, z, color, s=1.0):
        self.drum(x, y, z - 8 * s, 5 * s, 62 * s, color, 6, 2 * s)
        self.drum(x, y, z + 6 * s, 9 * s, 10 * s, color, 8, 13 * s)
        self.drum(x, y, z + 16 * s, 13 * s, 10 * s, color, 8, 6 * s)

    def dormer(self, x, y, z, w, h, depth, roof, wall, frame="beam", lit=True):
        """A small gabled window set into a south slope, its front at y."""
        with self.at(x, y, z):
            self.put(0, depth / 2, 0, w, depth, h, wall)
            self.window(0, h * 0.52, w * 0.56, h * 0.62, lit=lit, frame=frame, sill=frame)
            with self.at(0, depth / 2, 0, 90):
                self.gable(depth, w, h, w * 0.42, roof, over=12, side=12, rows=3, cols=2, wall=wall, edge=frame,
                           thick=7, lap=4, capsize=12, edgesize=9)

    # Walls. These draw on the plane y = 0 of a face() or at() frame. ----------------------------------------

    def stones(self, span, z, h, color, course=36, density=0.5, x=0, out=4, length=2.1):
        """Scattered blocks standing slightly proud of a plain wall."""
        rows = max(1, round(h / course))
        height = h / rows
        count = max(1, round(span / (course * length)))
        for j in range(rows):
            ends = [0] + [(i + 0.5 * (j % 2)) * span / count for i in range(1 - j % 2, count)] + [span]
            for a, b in zip(ends, ends[1:]):
                if self.rng.random() < density:
                    self.box(x + (a + b - span) / 2, -out / 2 + 1, z + (j + 0.5) * height, b - a - 3, out + 2,
                             height - 3, color)

    def quoins(self, w, d, z, h, color, size=44, course=34, faces=(-1,)):
        """Corner blocks on the south corners of a block."""
        for i in range(max(1, round(h / course))):
            long = size * (1.25 if i % 2 else 0.8)
            for s in sides:
                self.box(s * (w / 2 - long / 2 + 5), -d / 2 + size / 2 - 5, z + (i + 0.5) * course, long, size,
                         course - 2, color)

    def timber(self, span, z, h, gap=50, posts=None, color="beam", rails=(0, 1), brace=0, skip=(), size=11, out=5):
        """Studs every `gap` cm, heavier posts, rails at fractions of the height and corner braces."""
        for t in rails:
            self.box(0, -out / 2, z + min(max(t * h, size / 2), h - size / 2), span + 6, out + 4, size + 2, color)
        count = max(2, round(span / gap) + 1)
        for i, x in enumerate(spaced(span - size, count)):
            if any(a < x < b for a, b in skip):
                continue
            big = i in (0, count - 1) or (posts and i % posts == 0)
            self.box(x, -out / 2 + (0 if big else 1), z + h / 2, size + 4 if big else size - 2, out + (3 if big else 0),
                     h, color)
        if brace:
            for s in sides:
                self.beam((s * (span / 2 - 8), -out / 2 - 1, z + h * 0.35), (s * (span / 2 - brace), -out / 2 - 1, z + h - 6),
                          size, color, out)

    def window(self, x, z, w=54, h=74, lit=True, frame="beam", shutter=None, sill="wood", bars=(1, 1), flowers=False,
               arch=0, head=True):
        """A window centred at x, z. bars = how many uprights and cross bars; arch = extra height of a pointed head."""
        b = self.box
        pane = "light" if lit else "glass"
        if arch:
            self.prism(outline(w, h, arch, x, z - h / 2), -4, 2, pane)
            self.voussoirs(x, z - h / 2, w, h, arch, frame, 9, -8)
        else:
            b(x, -2, z, w, 5, h, pane)
            if head:
                b(x, -6, z + h / 2 + 4, w + 18, 11, 9, frame)
        for i in spaced(w - w / (bars[0] + 1) * 2, bars[0]) if bars[0] > 1 else [0] * bars[0]:
            b(x + i, -5, z, 4, 5, h, frame)
        for i in range(bars[1]):
            b(x, -5, z - h / 2 + h * (i + 1) / (bars[1] + 1), w, 4, 4, frame)
        for s in sides:
            b(x + s * (w / 2 + 3), -5, z, 7, 9, h + 4, frame)
            if shutter:
                b(x + s * (w * 0.75 + 7), -5, z, w / 2, 5, h, shutter)
                b(x + s * (w * 0.75 + 7), -8, z + h * 0.28, w / 2 - 5, 2, 5, "iron")
        if sill:
            b(x, -9, z - h / 2 - 5, w + 20, 17, 8, sill)
        if flowers:
            b(x, -17, z - h / 2 - 8, w + 6, 20, 15, "wood")
            for i in spaced(w - 6, 4):
                b(x + i, -17, z - h / 2 + 4, 14, 16, 13, self.rng.choice(("leaf", "flower", "flower")))

    def voussoirs(self, x, z, w, h, arch, color, size=14, y=-6, depth=12, jambs=True):
        """Blocks round an arched opening whose straight sides are h tall."""
        points = outline(w + size, h, arch + size / 2, x, z)
        points = points[1:] + points[:1] if jambs else points[2:]
        for (a, c), (e, f) in zip(points, points[1:]):
            if hypot(e - a, f - c) > 2:
                self.beam((a, y, c), (e, y, f), size, color, depth)

    def doorway(self, x=0, w=100, h=205, color="wood", frame="beam", arch=0, step="cap", lamp=None, double=False,
                metal="iron", glass=False, main=True, z=0):
        """A door in the wall plane. The main one sets the piece's door row to the ground just outside."""
        b = self.box
        with self.at(x, 0, z):
            if arch:
                self.prism(outline(w, h, arch), -6, 4, color)
                self.voussoirs(0, 0, w, h, arch, frame, 15, -7, 16)
            else:
                b(0, -4, h / 2, w, 9, h, color)
                for s in sides:
                    b(s * (w / 2 + 7), -5, h / 2 + 3, 14, 16, h + 6, frame)
                b(0, -7, h + 9, w + 34, 20, 16, frame)
            for i in spaced(w - 22, max(3, round(w / 28))):
                b(i, -8, h / 2, 3, 3, h - 8, "beam")
            for t in (0.22, 0.78):
                b(0, -9, h * t, w - 8, 3, 8, metal)
            if double:
                b(0, -9, h / 2, 5, 5, h, frame)
                for s in sides:
                    b(s * 12, -13, h * 0.48, 7, 7, 16, "brass")
            else:
                b(w * 0.32, -12, h * 0.48, 8, 7, 9, "brass")
            if glass:
                b(0, -8, h * 0.8, w * 0.4, 4, 26, "light")
            if step:
                self.put(0, -26, 0 if not z else -z, w + 44, 56, 9 + z, step)
            if lamp:
                self.lantern(lamp * (w / 2 + 38), -24, h - 22, hook=True)
            if main:
                self.enter(0, -62)

    def enter(self, x, y):
        """Marks where someone stands to use the door."""
        self.door = self.world(x, y, 0)[:2]

    def arches(self, span, z, h, n, color, trim, thick=30, rise=0.5, pier=36, back=None, pointed=1.0):
        """An open arcade along the wall plane: n bays, the wall filling in above each arch up to height h."""
        bay = span / n
        w = bay - pier
        spring = h * 0.9 - w * rise * pointed
        for i in range(n + 1):
            self.put(-span / 2 + i * bay, thick / 2, z, pier, thick, h, color)
            self.put(-span / 2 + i * bay, thick / 2 - 3, z + spring - 8, pier + 8, thick + 6, 10, trim)
        for i in range(n):
            x = -span / 2 + (i + 0.5) * bay
            points = outline(w, spring, w * rise * pointed)[2:]
            points = [(w / 2, spring)] + points + [(-w / 2, spring)]
            for (a, c), (e, f) in zip(points, points[1:]):
                if a - e > 1:
                    self.prism([(x + e, z + f), (x + a, z + c), (x + a, z + h), (x + e, z + h)], 0, thick, color)
            self.voussoirs(x, z, w - 6, spring, w * rise * pointed, trim, 9, -2, 8, jambs=False)
            if back:
                self.prism([(x - w / 2, z), (x + w / 2, z), (x + w / 2, z + h * 0.9), (x - w / 2, z + h * 0.9)],
                           thick + 60, thick + 64, back)

    # Fittings ---------------------------------------------------------------------------------

    def light(self, x, y, z, color="ffb066"):
        self.lamps.append((*self.world(x, y, z), color))

    def solid(self, x, y, w, d, h, z=0):
        """A collision box standing on z. Turned frames keep their bounding box."""
        points = [self.world(x + i * w / 2, y + j * d / 2, z) for i in sides for j in sides]
        lo, hi = [min(p[k] for p in points) for k in (0, 1)], [max(p[k] for p in points) for k in (0, 1)]
        base = points[0][2]
        self.solids.append(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, base + h / 2,
                            (hi[0] - lo[0]) / 2, (hi[1] - lo[1]) / 2, h / 2))

    def spot(self, kind, x, y, yaw=0, z=0):
        """Where someone stands in a room. yaw is a compass bearing: 0 faces north, 90 east."""
        turn = self.frame[3] * 180 / pi
        self.spots.append((kind, *self.world(x, y, z), (yaw - turn) % 360))

    def lantern(self, x, y, z, hook=False, s=1.0, color="light", glow=True, tint="ffb066"):
        b = self.box
        b(x, y, z, 20 * s, 20 * s, 30 * s, color, lit=glow)
        for i in sides:
            for j in sides:
                b(x + i * 10 * s, y + j * 10 * s, z, 4 * s, 4 * s, 34 * s, "iron")
            b(x, y, z + i * 17 * s, 27 * s, 27 * s, 5 * s, "iron")
        b(x, y, z + 23 * s, 15 * s, 15 * s, 7 * s, "iron")
        if hook:
            b(x, y / 2, z + 32 * s, 5, abs(y) + 6, 5, "iron")
        self.light(x, y - 12, z, tint)

    def emblem(self, x, y, z, rows, unit, colors, depth=3):
        """Pixel art on a south-facing plane, centred on x, z. colors maps characters to pigments."""
        for j, row in enumerate(rows):
            i = 0
            while i < len(row):
                n = 1
                while i + n < len(row) and row[i + n] == row[i]:
                    n += 1
                if row[i] in colors:
                    self.box(x + (i + n / 2 - len(row) / 2) * unit, y, z + (len(rows) / 2 - j - 0.5) * unit, n * unit,
                             depth, unit, colors[row[i]])
                i += n

    def banner(self, x, z, w, h, field, trim, rows, colors, y=-12, tails=3, pole="iron"):
        """Cloth hanging from z on the wall plane, with the guild's emblem."""
        b = self.box
        b(x, y, z + 4, w + 24, 8, 8, pole)
        for s in sides:
            b(x + s * (w / 2 + 14), y, z + 4, 10, 12, 12, "gold")
        b(x, y, z - h / 2, w, 4, h, field)
        for s in sides:
            b(x + s * (w / 2 - 4), y - 1, z - h / 2, 5, 5, h, trim)
        b(x, y - 1, z - 8, w, 5, 6, trim)
        for i in range(tails):
            b(x + (i - (tails - 1) / 2) * w / tails, y, z - h - 7 - (6 if i % 2 else 0), w / tails - 5, 4,
              16 + (12 if i % 2 else 0), field)
        self.emblem(x, y - 4, z - h * 0.48, rows, (w - 20) / len(rows[0]), colors)

    def sign(self, x, z, field, rows, colors, out=62, size=52):
        """A hanging shop sign on an iron arm, painted on both sides and facing the street."""
        b = self.box
        b(x, -out / 2, z + size / 2 + 12, 6, out, 6, "iron")
        with self.at(x, -out + size * 0.1, z):
            b(0, 0, 0, size + 10, 7, size + 10, "wood")
            b(0, -4, 0, size, 3, size, field)
            self.emblem(0, -7, 0, rows, (size - 8) / max(len(rows), len(rows[0])), colors)
            for s in sides:
                b(s * size * 0.35, 0, size / 2 + 8, 3, 3, 12, "iron")

    def awning(self, x, z, w, out, colors, drop=34, posts=False, y=0, n=None, valance=14):
        """Striped cloth sloping down from the wall plane."""
        n = n or max(4, round(w / 34))
        for i in range(n):
            u = x + (i + 0.5) * w / n - w / 2
            c = colors[i % len(colors)]
            self.panel([(u - w / n / 2, y - out, z - drop), (u + w / n / 2, y - out, z - drop), (u + w / n / 2, y, z),
                        (u - w / n / 2, y, z)], 4, c)
            self.box(u, y - out, z - drop - valance / 2, w / n - 2, 3, valance, c)
        for s in sides:
            if posts:
                self.put(x + s * (w / 2 - 6), y - out + 6, 0, 9, 9, z - drop - 4, "wood")
            else:
                self.beam((x + s * (w / 2 - 6), y - 2, z - drop - 26), (x + s * (w / 2 - 6), y - out + 6, z - drop - 6), 5,
                          "iron")

    def chimney(self, x, y, z, h, color="stone", cap="cap", size=58, smoke=False):
        n = max(2, round(h / 34))
        for i in range(n):
            self.put(x, y, z + i * h / n, size - (i % 2) * 3, size - (i % 2) * 3, h / n - 1, color)
        self.put(x, y, z + h, size + 13, size + 13, 10, cap)
        self.put(x, y, z + h + 10, size * 0.55, size * 0.55, 16, "clay")
        self.put(x, y, z + h + 26, size * 0.36, size * 0.36, 2, "black")

    def stairs(self, x, y, w, n, rise, run, color, z=0, cheeks=None):
        """Steps climbing north; the foot of the flight is at y."""
        for i in range(n):
            self.put(x, y + (i + 0.5) * run + (n - i - 1) * run / 2, z + i * rise, w, (n - i) * run, rise - 0.5, color)
        if cheeks:
            for s in sides:
                self.put(x + s * (w / 2 + 12), y + n * run / 2, z, 24, n * run, n * rise + 10, cheeks)

    def crenels(self, span, z, color, size=52, h=48, d=36, y=0, skip=()):
        n = max(2, round(span / size / 2) * 2 + 1)
        for i in range(0, n, 2):
            u = (i + 0.5) * span / n - span / 2
            if not any(a < u < c for a, c in skip):
                self.put(u, y, z, span / n, d, h, color)


def outline(w, h, arch, x=0, z=0, n=None):
    """An opening: straight sides h tall under a head that rises by arch, round when arch is about w / 2."""
    n = n or 8
    points = [(x - w / 2, z), (x + w / 2, z)]
    sharp = arch > w * 0.56
    for i in range(n + 1):
        t = i / n
        if sharp:
            u = 1 - 2 * t
            k = (1 - abs(u) ** 1.7) ** 0.75
        else:
            u, k = cos(pi * t), sin(pi * t)
        points.append((x + u * w / 2, z + h + k * arch))
    return points


# Furniture and street goods. In rooms each also adds its collision box. ---------------------------------------------


def block(m, w, d, h, x=0, y=0):
    if m.room:
        m.solid(x, y, w, d, h)


def barrel(m, x, y, r=24, h=70, color="wood", hoop="iron", z=0, lid="board"):
    with m.at(x, y, z):
        m.drum(0, 0, 0, r * 0.84, h * 0.5, color, 10, r)
        m.drum(0, 0, h * 0.5, r, h * 0.5, color, 10, r * 0.84)
        for t in (0.14, 0.42, 0.78):
            m.drum(0, 0, h * t, r + 1.5 - abs(t - 0.45) * 7, 6, hoop, 10)
        m.drum(0, 0, h - 1, r * 0.72, 3, lid, 10)
        block(m, r * 1.8, r * 1.8, h)


def cask(m, r, length=80, color="board", lid="wood"):
    """A barrel on its side, end to the south, about the frame's origin."""
    ring = lambda q: [(q * cos(tau * i / 10), q * sin(tau * i / 10)) for i in range(10)]
    m.prism(ring(r), -length / 2, length / 2, color)
    m.prism(ring(r * 0.82), -length / 2 - 2, -length / 2 + 1, lid)
    for t in sides:
        m.prism(ring(r + 3), t * length * 0.36 - 4, t * length * 0.36 + 4, "iron")


def crate(m, x, y, s=52, h=None, color="board", z=0, turn=0, goods=None):
    h = h or s * 0.85
    with m.at(x, y, z, turn):
        m.put(0, 0, 2, s - 5, s - 5, h - 4, color)
        for i in sides:
            for j in sides:
                m.put(i * (s / 2 - 3), j * (s / 2 - 3), 0, 8, 8, h, "beam")
            m.box(0, i * (s / 2 - 2), h - 5, s, 6, 8, "wood")
            m.box(i * (s / 2 - 2), 0, h - 5, 6, s, 8, "wood")
        m.beam((-s / 2 + 6, -s / 2, 6), (s / 2 - 6, -s / 2, h - 10), 6, "wood", 4)
        if goods:
            pile(m, 0, 0, h - 4, s - 12, s - 12, goods)
        block(m, s, s, h)


def pile(m, x, y, z, w, d, goods, size=13, density=0.95):
    """Loose round goods filling a tray."""
    for i in range(max(1, round(w / size))):
        for j in range(max(1, round(d / size))):
            if m.rng.random() < density:
                m.box(x - w / 2 + (i + 0.5) * w / max(1, round(w / size)), y - d / 2 + (j + 0.5) * d / max(1, round(d / size)),
                      z + size * m.rng.uniform(0.2, 0.55), size * 0.95, size * 0.95, size * 0.9, goods, rz=m.rng.random())


def sack(m, x, y, z=0, s=1.0, color="linen", open_top=None, turn=0):
    with m.at(x, y, z, turn):
        m.drum(0, 0, 0, 20 * s, 14 * s, color, 8, 24 * s)
        m.drum(0, 0, 14 * s, 24 * s, 24 * s, color, 8, 15 * s)
        if open_top:
            m.drum(0, 0, 38 * s, 17 * s, 5 * s, color, 8, 19 * s)
            m.drum(0, 0, 41 * s, 14 * s, 5 * s, open_top, 8, 6 * s)
        else:
            m.drum(0, 0, 38 * s, 7 * s, 10 * s, color, 6, 12 * s)
            m.drum(0, 0, 38 * s, 9 * s, 4 * s, "wood", 6)
        block(m, 44 * s, 44 * s, 44 * s)


def basket(m, x, y, z=0, r=20, goods="leaf", color="straw", h=22):
    m.drum(x, y, z, r * 0.75, h, color, 8, r)
    m.drum(x, y, z + h - 3, r + 2, 5, "wood", 8)
    pile(m, x, y, z + h - 3, r * 1.25, r * 1.25, goods, 12)


def pot(m, x, y, z=0, r=16, h=36, color="clay", plant=None):
    m.drum(x, y, z, r * 0.6, h * 0.45, color, 8, r)
    m.drum(x, y, z + h * 0.45, r, h * 0.4, color, 8, r * 0.55)
    m.drum(x, y, z + h * 0.85, r * 0.65, h * 0.15, color, 8, r * 0.75)
    if plant:
        bush(m, x, y, z + h, r * 1.5, plant)


def bush(m, x, y, z, r, color="leaf", n=6, flower=None):
    for i in range(n):
        a = i * 2.4
        q = r * 0.55 * (i / n) ** 0.5 * (1 if i else 0)
        s = r * m.rng.uniform(0.75, 1.1)
        m.box(x + q * cos(a), y + q * sin(a), z + s * 0.5 + m.rng.uniform(0, r * 0.4), s, s, s, color, rz=m.rng.random())
        if flower:
            m.box(x + q * cos(a) * 1.5, y + q * sin(a) * 1.5 - s * 0.3, z + s * 1.05, 7, 7, 7, flower)


def bale(m, x, y, z=0, w=80, d=52, h=50, color="linen", tie="wood", turn=0):
    with m.at(x, y, z, turn):
        m.put(0, 0, 0, w, d, h, color)
        m.put(0, 0, h * 0.12, w + 5, d + 5, h * 0.76, color)
        for t in (-0.27, 0.27):
            m.put(t * w, 0, -0.5, 6, d + 9, h + 2, tie)
        block(m, w, d, h)


def wheel(m, x, y, z, r, color="wood", rim="iron", thick=9, spokes=8, turn=0):
    """A wheel standing upright, its axle along local X."""
    with m.at(x, y, z, turn):
        n = 12
        for i in range(n):
            a = tau * i / n
            m.box(0, r * cos(a), r * sin(a), thick, r * 0.56, r * 0.16, rim, rx=a + pi / 2)
        for i in range(spokes // 2):
            m.box(0, 0, 0, thick * 0.6, r * 1.9, r * 0.09, color, rx=pi * i / (spokes // 2))
        m.box(0, 0, 0, thick * 1.7, r * 0.3, r * 0.3, rim)


def cart(m, x, y, turn=0, load=None, color="board", length=170, w=96):
    """A two-wheeled cart, shafts towards local -Y."""
    with m.at(x, y, 0, turn):
        m.put(0, 0, 46, w, length, 9, color)
        for s in sides:
            m.put(s * (w / 2), 0, 54, 6, length, 26, color)
            m.beam((s * (w / 2 - 12), -length / 2, 48), (s * (w / 2 - 20), -length / 2 - 120, 12), 8, "wood")
            wheel(m, s * (w / 2 + 11), 10, 38, 38)
            for t in (-0.45, 0, 0.45):
                m.put(s * (w / 2 + 1), t * length, 44, 9, 9, 48, "wood")
        m.put(0, length / 2, 54, w, 6, 26, color)
        m.box(0, 10, 38, w + 24, 9, 9, "iron")
        if load:
            with m.at(z=55):
                load()


def bench(m, x, y, w=140, turn=0, color="wood", back=False, h=44, d=34):
    with m.at(x, y, 0, turn):
        m.box(0, 0, h - 4, w, d, 8, color)
        for s in sides:
            m.put(s * (w / 2 - 14), 0, 0, 10, d - 6, h - 6, "beam")
        if back:
            m.box(0, d / 2, h + 26, w, 6, 40, color)
        block(m, w, d, h)


def stool(m, x, y, color="wood", r=17, h=42):
    m.drum(x, y, h - 7, r, 7, color, 8)
    for i in range(3):
        a = tau * i / 3
        m.beam((x + r * 0.5 * cos(a), y + r * 0.5 * sin(a), h - 6), (x + r * 0.9 * cos(a), y + r * 0.9 * sin(a), 0), 5, "beam")


def table(m, x, y, w=170, d=80, turn=0, color="board", h=76, ware=True, cloth=None, legs="beam", benches=False):
    with m.at(x, y, 0, turn):
        m.box(0, 0, h - 4, w, d, 9, color)
        for s in sides:
            for t in sides:
                m.put(s * (w / 2 - 10), t * (d / 2 - 10), 0, 10, 10, h - 8, legs)
            if benches:
                bench(m, 0, s * (d / 2 + 34), w - 10)
        m.box(0, 0, h * 0.3, w - 24, 6, 7, legs)
        if cloth:
            m.box(0, 0, h + 1.5, w * 0.4, d + 4, 3, cloth)
        if ware:
            m.drum(0, 0, h, 5, 16, "linen", 6)
            m.box(0, 0, h + 21, 5, 5, 8, "fire")
            for i in range(max(2, round(w / 60))):
                u = -w / 2 + (i + 0.5) * w / max(2, round(w / 60))
                v = m.rng.choice(sides) * d * 0.25
                m.drum(u, v, h + 0.5, 11, 3, "linen", 8, 13)
                m.drum(u + 18, v * 0.7, h + 0.5, 5, 12, "brass", 6)
        block(m, w, d, h)


def chair(m, x, y, turn=0, color="wood", cushion=None, tall=0):
    """Its back is towards local +Y."""
    with m.at(x, y, 0, turn):
        m.box(0, 0, 42, 44, 42, 7, color)
        for s in sides:
            m.put(s * 18, -17, 0, 6, 6, 42, color)
            m.put(s * 18, 18, 0, 7, 7, 96 + tall, color)
        m.box(0, 18, 76 + tall / 2, 34, 5, 34 + tall, color)
        if cushion:
            m.box(0, -2, 48, 38, 34, 6, cushion)
        block(m, 44, 42, 50)


def bed(m, x, y, turn=0, cover="9c3943", w=96, length=196, frame="wood"):
    """The pillow is at local +Y."""
    with m.at(x, y, 0, turn):
        m.put(0, 0, 14, w, length, 20, frame)
        m.put(0, 0, 32, w - 8, length - 10, 14, "linen")
        m.put(0, -length * 0.14, 34, w - 2, length * 0.68, 17, cover)
        m.put(0, length * 0.19, 36, w - 2, 16, 17, "linen")
        m.put(0, length * 0.38, 44, w * 0.62, 32, 13, "linen")
        m.put(0, length / 2, 0, w + 6, 9, 92, frame)
        m.put(0, -length / 2, 0, w + 6, 8, 54, frame)
        block(m, w, length, 60)


def chest(m, x, y, turn=0, color="wood", metal="iron", w=88):
    with m.at(x, y, 0, turn):
        m.put(0, 0, 0, w, 50, 36, color)
        m.put(0, 0, 36, w, 46, 10, color)
        m.put(0, 0, 46, w, 32, 7, color)
        for t in (-0.36, 0.36):
            m.put(t * w, 0, 0, 8, 53, 48, metal)
        m.box(0, -26, 36, 14, 5, 16, "gold")
        block(m, w, 52, 55)


def shelf(m, x, y, w=150, turn=0, goods=("books",), h=190, color="wood", rows=4, d=36):
    """Shelves against a wall, open towards local -Y. goods are palette names or callables(m, x, z, width)."""
    with m.at(x, y, 0, turn):
        m.put(0, d / 2 - 2, 0, w, 4, h, "beam")
        for s in sides:
            m.put(s * (w / 2 - 3), 0, 0, 7, d, h, color)
        gap = (h - 14) / rows
        for j in range(rows + 1):
            m.box(0, 0, 8 + j * gap, w, d, 5, color)
        for j in range(rows):
            item, z = goods[j % len(goods)], 11 + j * gap
            u = -w / 2 + 14
            while u < w / 2 - 16:
                step = goods_on(m, u, z, item, gap - 10)
                u += step
        block(m, w, d + 6, h)


def goods_on(m, x, z, item, room):
    """One thing on a shelf; returns how much width it took."""
    r = m.rng
    if item == "books":
        w = r.uniform(7, 12)
        m.box(x + w / 2, -2, z + room * 0.36, w - 1, 22, room * r.uniform(0.6, 0.78), "books")
        return w if r.random() < 0.9 else w + 14
    if item == "scrolls":
        m.box(x + 7, -4, z + 6, 12, 26, 12, "linen")
        m.box(x + 7, -4, z + 18, 11, 25, 11, "linen")
        return 15
    if item == "jars":
        m.drum(x + 9, -3, z, 9, room * 0.5, r.choice(("clay", "brass", "glass", "linen")), 8, 7)
        m.drum(x + 9, -3, z + room * 0.5, 6, 5, "wood", 8)
        return 24
    if item == "cloth":
        m.box(x + 17, -2, z + room * 0.2, 32, 28, room * 0.38, "cloth")
        m.box(x + 17, -2, z + room * 0.55, 30, 26, room * 0.3, "cloth")
        return 38
    m.box(x + 11, -3, z + 9, 20, 22, 18, item)
    return 27


def counter(m, x, y, w=220, d=60, turn=0, color="wood", top="board", h=94, ware=None):
    with m.at(x, y, 0, turn):
        m.put(0, 0, 0, w, d, h, color)
        for u in spaced(w - 14, max(3, round(w / 60))):
            m.put(u, -d / 2 - 1, 0, 9, 5, h, "beam")
        m.put(0, 0, h, w + 14, d + 14, 9, top)
        if ware:
            with m.at(z=h + 9):
                ware()
        block(m, w + 8, d + 8, h + 9)


def scales(m, x, y, z, s=1.0, metal="brass"):
    """A beam balance, the sign of honest trade."""
    with m.at(x, y, z):
        m.put(0, 0, 0, 26 * s, 18 * s, 5 * s, "wood")
        m.put(0, 0, 0, 5 * s, 5 * s, 52 * s, metal)
        m.box(0, 0, 50 * s, 64 * s, 4 * s, 4 * s, metal, ry=0.1)
        for i, t in ((-1, 3), (1, -3)):
            m.put(i * 30 * s, 0, 24 * s + t * s, 2 * s, 2 * s, 25 * s, "iron")
            m.drum(i * 30 * s, 0, 20 * s + t * s, 7 * s, 5 * s, metal, 8, 13 * s)


def hearth(m, x, y, turn=0, color="stone", w=150, h=200, d=64, cap="cap"):
    """A fireplace against a wall, opening towards local -Y."""
    with m.at(x, y, 0, turn):
        for s in sides:
            m.put(s * (w / 2 - 18), 0, 0, 36, d, 104, color)
            m.stones(36, 0, 100, color, 26, 0.6, s * (w / 2 - 18))
        m.put(0, d / 2 - 6, 0, w - 60, 12, 104, "black")
        m.put(0, 0, 104, w + 14, d + 12, 16, cap)
        m.put(0, 6, 120, w * 0.72, d * 0.8, (h - 120) * 0.5, color)
        m.put(0, 9, 120 + (h - 120) * 0.5, w * 0.5, d * 0.68, (h - 120) * 0.5, color)
        m.put(0, -8, 0, w + 4, d + 28, 5, cap)
        fire(m, 0, 4, 5, 1)
        m.light(0, -40, 60, "ff9040")
        block(m, w, d + 12, h)


def fire(m, x, y, z, s=1.0):
    for i, a in enumerate((0.4, -0.5, 0.05)):
        m.box(x, y + (i - 1) * 8 * s, z + 6 * s, 56 * s, 11 * s, 11 * s, "wood", rz=a)
    for i in range(6):
        m.box(x + (i - 2.5) * 8 * s, y + (i % 2 - 0.5) * 11 * s, z + (18 + 8 * (i % 3)) * s, 11 * s, 11 * s,
              (20 + 11 * (i % 3)) * s, "fire", ry=0.2 * (i % 2 - 0.5), rz=0.6 * i)


def rug(m, x, y, w, d, color, trim, inner=None, turn=0):
    with m.at(x, y, 0, turn):
        m.put(0, 0, 0, w, d, 1.6, color)
        for s in sides:
            m.put(s * (w / 2 - 7), 0, 0.4, 4, d - 10, 1.8, trim)
            m.put(0, s * (d / 2 - 7), 0.4, w - 10, 4, 1.8, trim)
            for i in range(round(w / 12)):
                m.put(-w / 2 + (i + 0.5) * 12, s * (d / 2 + 3), 0, 4, 7, 1.2, trim)
        if inner:
            for i in spaced(d - 70 if d > w else w - 70, max(1, round(max(w, d) / 85))):
                m.box(*((0, i) if d > w else (i, 0)), 1.6, 26, 26, 1.6, inner, rz=pi / 4)


def noticeboard(m, x, y, turn=0, w=130, wall=True, color="wood", papers="linen"):
    """A board of jobs. Free-standing with two legs unless it hangs on a wall."""
    with m.at(x, y, 0, turn):
        for s in sides:
            m.put(s * (w / 2 - 4), 0, 0 if not wall else 70, 9, 9, 175 if not wall else 105, "beam")
        m.box(0, 0, 122, w, 6, 88, color)
        m.box(0, 0, 169, w + 16, 14, 8, "beam")
        for i in range(8):
            m.box(-w * 0.36 + (i % 4) * w * 0.24, -5, 142 - (i // 4) * 40 + m.rng.uniform(-4, 4), 20, 2,
                  m.rng.uniform(22, 30), papers, ry=m.rng.uniform(-0.12, 0.12))
            m.box(-w * 0.36 + (i % 4) * w * 0.24, -7, 152 - (i // 4) * 40, 4, 3, 4, "9c3943")
        block(m, w, 14, 175)


def candles(m, x, y, h=120, color="iron", n=3):
    """A standing candle tree."""
    m.drum(x, y, 0, 15, 5, color, 8)
    m.put(x, y, 0, 5, 5, h, color)
    m.box(x, y, h, 44, 5, 5, color)
    for i in spaced(40, n):
        m.put(x + i, y, h + 2, 7, 7, 13, "linen")
        m.put(x + i, y, h + 15, 5, 5, 8, "fire")
    m.light(x, y, h + 20)
    if m.room:
        m.solid(x, y, 24, 24, h)


def make_stall(name, goods, stripes=None, roof=None, w=300, d=170, post="beam", counter="wood", top="board", front=192,
               peak=262, tail=228, lamp=True, tint="ffb066"):
    """A market stall: a counter under striped cloth, or under whatever roof(m) builds."""
    m = Asset(name)
    for s in sides:
        m.put(s * (w / 2 - 8), -70, 0, 12, 12, front + 8, post)
        m.put(s * (w / 2 - 8), 74, 0, 12, 12, tail + 10, post)
    m.put(0, -34, 0, w - 24, 78, 74, counter)
    for x in spaced(w - 40, 7):
        m.put(x, -74, 0, 6, 4, 74, post)
    m.put(0, -38, 74, w - 10, 96, 8, top)
    if roof:
        roof(m)
    else:
        n = 9
        half = (w + 32) / n / 2
        for i in range(n):
            u, c = -w / 2 - 16 + (2 * i + 1) * half, stripes[i % len(stripes)]
            m.panel([(u - half, -108, front), (u + half, -108, front), (u + half, 10, peak), (u - half, 10, peak)], 5, c)
            m.panel([(u - half, 10, peak), (u + half, 10, peak), (u + half, 98, tail), (u - half, 98, tail)], 5, c)
            m.box(u, -109, front - 8, half * 2 - 2, 3, 20, c)
    goods(m)
    if lamp:
        m.lantern(w / 2 - 40, -92, front - 32, s=0.8, tint=tint)
    m.solid(0, -20, w - 10, 130, 90)
    return m


# Rooms ----------------------------------------------------------------------------------------------------------------


def make_room(name, w, d, floor="wood", wall="linen", trim="beam", tile=None, high=220, skirt=None, posts=True, mat="9c3943",
              south=30, plank=34):
    """Floor, back and side walls, a low south wall and a doorway in its middle."""
    m = Asset(name, (w + 60, d + 60), room=True)
    m.inner = w, d
    b = m.box
    if tile:
        nx, ny = max(1, round(w / tile)), max(1, round(d / tile))
        m.put(0, 0, -10, w, d, 9, trim)
        for i in range(nx):
            for j in range(ny):
                b(-w / 2 + (i + 0.5) * w / nx, -d / 2 + (j + 0.5) * d / ny, -4, w / nx - 2, d / ny - 2, 8, floor)
    else:
        rows = round(d / plank)
        m.put(0, 0, -10, w, d, 9, "beam")
        for j in range(rows):
            n = max(2, round(w / 380))
            cuts = [0, *((i + m.rng.uniform(-0.3, 0.3)) / n for i in range(1, n)), 1]
            for a, c in zip(cuts, cuts[1:]):
                b((a + c - 1) * w / 2, -d / 2 + (j + 0.5) * d / rows, -4, (c - a) * w - 1.5, d / rows - 1.5, 8, floor)
    t = 30
    m.put(0, d / 2 + t / 2, -10, w + 2 * t, t, high + 10, wall)
    b(0, d / 2 + t / 2, high + 3, w + 2 * t + 6, t + 8, 9, trim)
    for s in sides:
        m.put(s * (w / 2 + t / 2), 0, -10, t, d, high + 10, wall)
        b(s * (w / 2 + t / 2), 0, high + 3, t + 8, d + 4, 9, trim)
        m.solid(s * (w / 2 + t / 2), 0, t, d + 2 * t, high)
        # The low front wall stops at the doorway.
        side = w / 2 + t - 75
        m.put(s * (75 + side / 2), -d / 2 - t / 2, -10, side, t, south + 10, wall)
        b(s * (75 + side / 2), -d / 2 - t / 2, south + 2, side, t + 6, 6, trim)
        m.put(s * 75, -d / 2 - t / 2, 0, 16, t + 10, south + 26, trim)
    m.solid(0, d / 2 + t / 2, w + 2 * t, t, high)
    m.solid(0, -d / 2 - t / 2, w + 2 * t, t, high)
    m.put(0, -d / 2 - t / 2, -10, 150, t, 10, "cap")
    if skirt:
        m.put(0, d / 2 - 2, 0, w, 5, 70, skirt)
        b(0, d / 2 - 4, 72, w, 8, 6, trim)
        for s in sides:
            m.put(s * (w / 2 - 2), 0, 0, 5, d, 70, skirt)
            b(s * (w / 2 - 4), 0, 72, 8, d, 6, trim)
    if posts:
        for x in spaced(w - 12, max(2, round(w / 230) + 1)):
            m.put(x, d / 2 - 4, 0, 14, 10, high, trim)
        for y in spaced(d - 12, max(2, round(d / 260) + 1)):
            for s in sides:
                m.put(s * (w / 2 - 4), y, 0, 10, 14, high, trim)
    if mat:
        rug(m, 0, -d / 2 + 62, 120, 80, mat, "gold")
    m.spot("door", 0, -d / 2 + 70, 0)
    m.door = 0, -d / 2
    return m


def back(m, x=0):
    """The inner plane of a room's north wall, for windows, banners and signs."""
    return m.at(x, m.inner[1] / 2, 0)


def side_wall(m, s, y=0):
    """The inner plane of the east (1) or west (-1) wall."""
    return m.at(s * m.inner[0] / 2, y, 0, -90 * s)


# Export ---------------------------------------------------------------------------------------------------------------


def linear(code):
    return [round((v / 255) ** 2.2 * 255) for v in bytes.fromhex(code)] + [255]


def triangles(parts, grow=0.0):
    """North, east, up corners of every triangle. Faces lying on the ground are never seen, so they stay out."""
    for points, faces, color, lit in parts:
        rgb = linear(color)
        if grow:
            mid = [sum(p[k] for p in points) / len(points) for k in range(3)]
            # Points level with the middle stay put, or rounding would push them differently on each Python.
            points = [tuple(c + (grow if c > q + 0.01 else -grow if c < q - 0.01 else 0) for c, q in zip(p, mid)) for p in points]
        for face in faces:
            if all(abs(points[i][2]) < 0.6 for i in face) and normal(*(points[i] for i in face[:3]))[2] < 0:
                continue
            for i in range(1, len(face) - 1):
                a, b, c = points[face[0]], points[face[i]], points[face[i + 1]]
                yield struct.pack("<9f4B", *(v for x, y, z in (a, b, c) for v in (y, x, z)), *rgb)


def settle(m):
    """Centre a free-size model on its bounds and return width, depth and height."""
    points = [p for part in m.parts for p in part[0]]
    lo, hi = [min(p[k] for p in points) for k in range(3)], [max(p[k] for p in points) for k in range(3)]
    if m.size:
        return (*m.size, hi[2])
    dx, dy = (-(lo[k] + hi[k]) / 2 for k in (0, 1))
    m.parts = [([(x + dx, y + dy, z) for x, y, z in p], f, c, lit) for p, f, c, lit in m.parts]
    m.solids = [(x + dx, y + dy, *rest) for x, y, *rest in m.solids]
    m.lamps = [(x + dx, y + dy, *rest) for x, y, *rest in m.lamps]
    m.door = m.door and (m.door[0] + dx, m.door[1] + dy)
    return hi[0] - lo[0], hi[1] - lo[1], hi[2]


def write(realm, models):
    folder = OUT / realm
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob("*.vxm"):
        old.unlink()
    rows = []
    for m in models:
        w, d, h = settle(m)
        m.bounds = w, d, h
        door = m.door or (0, -d / 2 - 40)
        (folder / f"{m.name}.vxm").write_bytes(b"VXM2" + b"".join(triangles(m.parts)))
        lit = [part for part in m.parts if part[3]]
        if lit:
            (folder / f"{m.name}Glow.vxm").write_bytes(b"VXM2" + b"".join(triangles(lit, 0.4)))
        rows.append(f"piece {m.name} {d:.0f} {w:.0f} {h:.0f} {door[1]:.0f} {door[0]:.0f}")
        rows += [f"box {m.name} {y:.0f} {x:.0f} {z:.0f} {b:.0f} {a:.0f} {c:.0f}" for x, y, z, a, b, c in m.solids]
        rows += [f"light {m.name} {y:.0f} {x:.0f} {z:.0f} {color}" for x, y, z, color in m.lamps]
        rows += [f"spot {m.name} {kind} {y:.0f} {x:.0f} {z:.0f} {yaw:.0f}" for kind, x, y, z, yaw in m.spots]
    (folder / "kit.txt").write_text("\n".join(rows) + "\n")


def build(realm, makers, ground):
    """makers maps each piece name to a function returning its Asset; ground is the sheet's backdrop pigment."""
    models = [makers[name]() for name in PIECES]
    assert [m.name for m in models] == PIECES
    write(realm, models)
    print(realm, " ".join(f"{m.name}:{len(m.parts)}" for m in models))
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--preview" in args:
        from kit_sheet import render
        render(models, ground, HERE / f"{realm}.png")
    if "--close" in args:
        # Close-ups for reviewing: --close <folder> [Piece,Piece ...], one picture per group.
        from kit_sheet import render
        folder, *groups = args[args.index("--close") + 1:]
        for i, names in enumerate(groups or [",".join(PIECES[a:b]) for a, b in ((0, 9), (9, 18), (18, 29), (29, 34))]):
            render([m for m in models if m.name in names.split(",")], ground, Path(folder) / f"{realm}{i}.png", close=True)
