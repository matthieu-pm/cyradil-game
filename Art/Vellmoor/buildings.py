"""Vellmoor's houses, landmarks and fortifications."""

from math import atan2, cos, hypot, pi, sin

from kit import (SHUTTERS, Asset, banner, chimney, door, frame, gable, hip, masonry, sides, sign, spaced,
                 window)

# Width along the street, depth, storeys, and a style seed.
HOUSES = [
    (500, 650, 3), (550, 700, 3), (600, 650, 2), (600, 750, 3), (650, 700, 3), (650, 800, 2),
    (700, 750, 3), (700, 850, 2), (750, 800, 3), (800, 750, 2), (800, 850, 3), (450, 600, 3),
    (550, 800, 3), (600, 600, 2), (750, 700, 2), (500, 750, 3), (700, 650, 3), (850, 800, 3),
]


def house(index):
    w, d, floors = HOUSES[index]
    m = Asset(f"House{index}", w, d)
    rng = m.rng
    b = m.box
    stone_base = rng.random() < 0.55
    wall = rng.choice(["chalk", "chalk", "lime", "plaster"])
    shutter = rng.choice(SHUTTERS)
    roof = "dusk" if index % 6 == 4 else "roof"
    ground = 300
    upper = 265
    jetty = 16 if rng.random() < 0.7 else 0
    if stone_base:
        masonry(m, w, d, 0, ground)
    else:
        b(0, 0, ground / 2, w - 8, d - 8, ground, wall)
        frame(m, w, d, 0, ground, braces=False)
    z = ground
    for f in range(1, floors):
        ww, dd = w + 2 * jetty * f, d + 2 * jetty * f
        b(0, 0, z + 6, ww + 6, dd + 6, 12, "beam")
        b(0, 0, z + upper / 2, ww - 8, dd - 8, upper, wall)
        frame(m, ww, dd, z, upper, braces=f == 1 or rng.random() < 0.5)
        for face in range(4):
            span = ww if face % 2 == 0 else dd
            n = max(1, round(span / 260))
            for x in spaced(span - 220, n):
                lit = rng.random() < 0.72
                px, py = [(x, -dd / 2), (ww / 2, x), (-x, dd / 2), (-ww / 2, -x)][face]
                window(m, px, py, z + upper * 0.52, 50, 78, lit, shutter if rng.random() < 0.5 else None, face)
        z += upper
    ww, dd = w + 2 * jetty * (floors - 1), d + 2 * jetty * (floors - 1)
    along = rng.random() < 0.6 or w >= d
    rise = (dd if along else ww) * rng.uniform(0.42, 0.55)
    if along:
        gable(m, ww, dd, z, rise, roof)
    else:
        m.angle = pi / 2
        gable(m, dd, ww, z, rise, roof)
        m.angle = 0
    if rng.random() < 0.5 and along and ww > 850:
        dormer(m, rng.choice([-1, 1]) * ww * 0.18, -dd / 2 + 60, z + 40, roof)
    cx = rng.choice(sides) * (ww / 2 - 70)
    chimney(m, cx, rng.uniform(-0.2, 0.2) * dd, z + rise * 0.3, rise * 0.75 + 40)
    # Ground floor front: door, windows and a little life.
    dx = rng.choice([-1, 0, 1]) * (w / 2 - 150) if w > 760 else 0
    door(m, dx, -d / 2, 0, 105, 210, rng.choice(["plank", "beam", shutter]))
    for x in spaced(w - 160, max(2, round(w / 260))):
        if abs(x - dx) > 150:
            window(m, x, -d / 2, 150, 56, 70, rng.random() < 0.8, shutter, 0, "stone")
            if rng.random() < 0.5:
                flowerbox(m, x, -d / 2 - 14, 104)
    for face, span in ((1, d), (3, d), (2, w)):
        for x in spaced(span - 240, max(1, round(span / 330))):
            if rng.random() < 0.6:
                px, py = [(0, 0), (w / 2, x), (-x, d / 2), (-w / 2, -x)][face]
                window(m, px, py, 150, 50, 66, rng.random() < 0.6, None, face, "stone")
    if rng.random() < 0.35:
        sign(m, dx + 90 * (1 if dx <= 0 else -1), -d / 2, 260, shutter, rng.choice(["gold", "brass", "linen"]))
    m.block(0, 0, w, d, 420)
    return m


def dormer(m, x, y, z, roof):
    b = m.box
    b(x, y, z + 70, 150, 120, 140, "chalk")
    window(m, x, y - 60, z + 72, 54, 70, True, None, 0)
    m.box(x, y - 62, z + 74, 150, 6, 12, "beam")
    for s in sides:
        b(x + s * 45, y, z + 160 - 22, 92, 150, 16, roof, ry=s * 0.62)
    b(x, y, z + 168, 20, 150, 14, "dusk")


def flowerbox(m, x, y, z):
    m.box(x, y, z, 70, 20, 18, "plank")
    for i in range(5):
        m.box(x - 28 + i * 14, y, z + 15, 13, 14, 14, m.rng.choice(["leaf", "leaf", "flower"]))


# Fortifications --------------------------------------------------------------------------------

def tower(spire):
    m = Asset("Tower" if spire else "Bastion", 640, 640)
    courses = 11 if spire else 8
    for i in range(courses):
        m.ring(0, 0, 60 + i * 115, 300, 70, 116, "rampart", 18, start=(i % 2) * pi / 18)
    top = 115 * courses
    m.box(0, 0, top / 2, 460, 460, top, "rampart")
    m.ring(0, 0, top, 318, 64, 46, "cap", 18)
    for i in range(16):
        a = i * 2 * pi / 16
        m.box(315 * cos(a), 315 * sin(a), top + 55, 66, 66, 76, "cap", rz=a)
        if i % 2 == 0:
            m.box(336 * cos(a), 336 * sin(a), top - 160, 14, 36, 118, "light" if spire else "black", rz=a)
    if spire:
        m.cone(0, 0, top + 72, 285, 1040, "spire", trim="beam")
    m.block(0, 0, 620, 620, top + 90)
    return m


def gatehouse():
    m = Asset("Gatehouse", 1500, 820)
    b = m.box
    for s in sides:
        m.angle = 0
        x = s * 530
        for i in range(9):
            for t in sides:
                b(x + t * 205, 0, 55 + i * 110, 40, 800, 108, "rampart")
            for t in sides:
                b(x, t * 380, 55 + i * 110, 380, 40, 108, "rampart")
        b(x, 0, 500, 400, 760, 1000, "base")
        for i in range(4):
            for t in sides:
                b(x + t * 160, -400, 1035, 70, 60, 70, "rampart")
                b(x + t * 160, 400, 1035, 70, 60, 70, "rampart")
        b(x, -410, 760, 70, 14, 110, "light")
        b(x, -416, 700, 90, 18, 12, "beam")
        m.cone(x, 0, 1060, 260, 880, "spire", trim="cap")
    for i in range(6):
        b(0, 0, 610 + i * 80, 660, 760, 80, "rampart")
    for i, a in enumerate(range(0, 181, 15)):
        r = 300
        b(r * cos(pi - pi * a / 180), -392, 460 + 150 * sin(pi * a / 180), 60, 40, 40, "cap")
    for i in range(7):
        b(-270 + i * 90, -410, 1110, 54, 70, 80, "rampart")
    for i in range(6):
        b(-250 + i * 100, -394, 520, 10, 10, 120, "iron")
    b(0, -394, 470, 560, 12, 10, "iron")
    for s in sides:
        b(s * 260, 160, 200, 30, 230, 390, "plank", rz=s * 0.15)
    b(0, 0, 4, 600, 820, 8, "paving")
    m.crest(0, -420, 860, 9)
    for s in sides:
        m.lantern(s * 380, -470, 300)
        m.light(s * 380, -500, 300, 700)
        b(s * 380, -440, 335, 8, 60, 8, "iron")
        banner(m, s * 530, -420, 980, "teal", 240, 90)
        m.block(s * 530, 0, 440, 820, 1000)
    return m


def wall_segment(name, a, c, lanterns=True):
    """A curtain wall between two points in world space, built in place."""
    m = Asset(name)
    (x0, y0), (x1, y1) = a, c
    length = hypot(x1 - x0, y1 - y0)
    ang = atan2(y1 - y0, x1 - x0)
    ux, uy = cos(ang), sin(ang)
    vx, vy = -uy, ux
    # The ellipse centre lies to the left of a counter-clockwise run, so +v points into town.

    def put(s, o, z, l, t, h, color):
        m.box(x0 + ux * s + vx * o, y0 + uy * s + vy * o, z, l, t, h, color, rz=ang)

    rows = 12
    for j in range(rows):
        shift = 40 if j % 2 else 0
        n = max(1, round(length / 120))
        for i in range(n):
            s = (i + 0.5) * length / n + shift
            if s < length:
                put(min(s, length - 30), -120, 35 + j * 70, length / n - 2, 28, 68, "rampart")
                put(min(s, length - 30), 120, 35 + j * 70, length / n - 2, 28, 68, "rampart")
    put(length / 2, 0, 420, length, 230, 840, "base")
    put(length / 2, 0, 846, length + 10, 300, 24, "cap")
    n = max(2, round(length / 106))
    for i in range(n):
        s = (i + 0.5) * length / n
        put(s, -125, 895, 58, 60, 76, "cap")
        if i % 2 == 0:
            put(s, -148, 410, 56, 42, 820, "rampart")
        if i % 3 == 1:
            put(s, -150, 500, 12, 16, 80, "black")
    put(length / 2, 125, 876, length, 30, 46, "rampart")
    # Timber hoarding and walkway posts on the town side.
    for i in range(max(2, round(length / 220))):
        s = (i + 0.5) * length / max(2, round(length / 220))
        put(s, 200, 430, 16, 16, 860, "beam")
        put(s, 160, 800, 16, 80, 12, "beam")
    if lanterns and length > 1100:
        s = length / 2
        m.lantern(x0 + ux * s - vx * 180, y0 + uy * s - vy * 180, 520)
        m.light(x0 + ux * s - vx * 220, y0 + uy * s - vy * 220, 520, 700)
        put(s, -150, 560, 10, 50, 10, "iron")
    steps = max(1, round(length / 100))
    for i in range(steps + 1):
        s = i * length / steps
        m.solid.append((x0 + ux * s, y0 + uy * s, 300, 300, 900))
    return m


# Landmarks ---------------------------------------------------------------------------------------

def guild_hall():
    w, d = 1900, 1300
    m = Asset("GuildHall", w, d)
    b = m.box
    masonry(m, w, d, 0, 360)
    b(0, 0, 360 + 290, w + 30, d + 30, 580, "chalk")
    frame(m, w + 30, d + 30, 360, 290)
    frame(m, w + 30, d + 30, 650, 290)
    for z in (505, 795):
        for face in range(4):
            span = w if face % 2 == 0 else d
            for x in spaced(span - 260, round(span / 240)):
                px, py = [(x, -(d + 30) / 2), ((w + 30) / 2, x), (-x, (d + 30) / 2), (-(w + 30) / 2, -x)][face]
                window(m, px, py, z, 58, 96, True, "1e3a5c", face)
    gable(m, w + 30, d + 30, 940, 620, "roof", "chalk", 40)
    for x in (-560, 560):
        dormer(m, x, -(d + 30) / 2 + 70, 990, "roof")
    for x in (-760, 760):
        chimney(m, x, 200, 1200, 420)
    # Grand entrance with a porch, steps and the guild's lantern-and-key banners.
    b(0, -d / 2 - 90, 20, 640, 180, 40, "cap")
    b(0, -d / 2 - 150, 10, 760, 120, 20, "stone")
    door(m, 0, -d / 2, 40, 230, 290, "1e3a5c", lamp=False)
    for s in sides:
        b(s * 260, -d / 2 - 160, 190, 46, 46, 380, "beam")
        m.lantern(s * 260, -d / 2 - 200, 300)
        m.light(s * 260, -d / 2 - 220, 300, 650)
        banner(m, s * 560, -d / 2 - 8, 640, "1e3a5c", 300, 110)
        for x in (s * 230, s * 800):
            window(m, x, -d / 2, 190, 70, 110, True, None, 0, "stone")
    b(0, -d / 2 - 140, 400, 640, 220, 24, "roof", rx=-0.35)
    b(0, -d / 2 - 40, 470, 500, 16, 90, "1e3a5c")
    b(0, -d / 2 - 48, 470, 440, 6, 64, "gold")
    m.crest(0, -d / 2 - 52, 470, 6)
    m.block(0, 0, w, d, 600)
    m.block(0, -d / 2 - 90, 640, 180, 30)
    return m


def cathedral():
    w, d = 1250, 2600
    m = Asset("Cathedral", w, d)
    b = m.box
    nave = 880
    front = 600
    body = d - front
    yc = -d / 2 + front + body / 2
    base = Asset("Nave")
    masonry(base, nave, body, 0, 160, "lime")
    m.add(base, 0, yc)
    b(0, yc, 820, nave - 10, body - 10, 1320, "chalk")
    bays = 4
    for i in range(bays):
        y = -d / 2 + front + 150 + (i + 0.5) * (body - 300) / bays
        for s in sides:
            b(s * (nave / 2 + 45), y - 210, 540, 90, 100, 1080, "lime")
            b(s * (nave / 2 + 70), y - 210, 1110, 60, 80, 100, "cap")
            m.cone(s * (nave / 2 + 70), y - 210, 1160, 50, 180, "spire")
            for j in range(6):
                b(s * nave / 2, y, 790 + j * 82, 16, 222 - max(0, j - 3) * 68, 84, "stained")
            b(s * (nave / 2 + 10), y, 892, 16, 10, 430, "lime")
            b(s * (nave / 2 + 12), y, 745, 12, 228, 14, "lime")
            b(s * (nave / 2 + 12), y, 730, 32, 254, 24, "cap")
    gable_part = Asset("NaveRoof")
    gable(gable_part, body, nave, 1480, 760, "roof", "chalk", 46)
    for (cx, cy, cz), size, (rx, ry, rz), tint, lit in gable_part.parts:
        m.parts.append(((-cy, cx + yc, cz), size, (rx, ry, rz + pi / 2), tint, lit))
    # Apse at the far end.
    for i in range(9):
        a = pi * i / 8
        x, y = 420 * cos(a), d / 2 - 300 + 260 * sin(a)
        b(x, y, 700, 160, 160, 1400, "chalk", rz=a)
        b(x * 1.08, y + 20 * sin(a), 780, 22, 64, 340, "stained", rz=a)
    m.cone(0, d / 2 - 320, 1400, 460, 620, "roof")
    # West front with two black-spired towers and a rose window.
    ty = -d / 2 + front / 2
    for s in sides:
        t = Asset("CathedralTower")
        masonry(t, 400, front, 0, 2200, "lime")
        m.add(t, s * 430, ty)
        for z in (1100, 1820):
            window(m, s * 632, ty, z, 156, 354, True, None, 1 if s > 0 else 3, "cap")
            window(m, s * 430, -d / 2, z, 140, 340, True, None, 0, "cap")
        for i in range(5):
            b(s * 430 + (i - 2) * 80, -d / 2 - 4, 2240, 50, 30, 80, "lime")
        m.cone(s * 430, ty, 2240, 225, 1480, "spire", trim="cap")
        b(s * 430, ty, 1510, 438, front + 32, 44, "cap")
        for t in sides:
            m.cone(s * 430 + t * 170, ty - 260, 2220, 60, 500, "spire")
    b(0, ty, 1150, 470, front - 20, 2300, "chalk")
    b(0, -d / 2 + 6, 1500, 340, 12, 340, "stained")
    for i in range(12):
        a = i * pi / 6
        b(200 * cos(a), -d / 2 + 2, 1500 + 200 * sin(a), 44, 12, 44, "cap", ry=a)
    m.pyramid(0, ty, 2300, 470, front - 20, 420, "roof")
    for i, r in enumerate((280, 240, 200, 170)):
        b(0, -d / 2 - 10 - i * 8, 300 + i * 14, r * 1.4, 16, 620 - i * 40, ["cap", "lime", "cap", "lime"][i])
    door(m, 0, -d / 2 - 40, 0, 210, 360, "plank", lamp=False)
    for s in sides:
        m.lantern(s * 220, -d / 2 - 70, 280)
        m.light(s * 220, -d / 2 - 100, 280, 700)
    b(0, -d / 2 - 150, 10, 760, 220, 20, "cap")
    m.light(0, -d / 2 - 200, 1500, 900, "ffb070", 2200)
    m.block(0, yc, nave + 180, body, 1300)
    m.block(0, ty, w, front, 2200)
    return m


def belfry():
    m = Asset("Belfry", 520, 520)
    b = m.box
    masonry(m, 520, 520, 0, 900)
    b(0, 0, 1100, 500, 500, 400, "chalk")
    frame(m, 500, 500, 900, 400, 120)
    for face in range(4):
        m.angle = face * pi / 2
        b(0, -252, 1110, 210, 8, 210, "linen")
        b(0, -258, 1110, 180, 4, 180, "chalk")
        for i in range(12):
            a = i * pi / 6
            b(80 * cos(a), -260, 1110 + 80 * sin(a), 10, 4, 10, "black")
        b(-25, -262, 1110, 50, 4, 8, "black")
        b(0, -262, 1135, 8, 4, 54, "black")
        b(0, -256, 640, 60, 8, 150, "light")
        b(0, -262, 560, 80, 12, 10, "beam")
    m.angle = 0
    b(0, 0, 1330, 560, 560, 40, "beam")
    for s in sides:
        for t in sides:
            b(s * 230, t * 230, 1450, 40, 40, 240, "beam")
    b(0, 0, 1440, 140, 140, 150, "brass")
    b(0, 0, 1372, 180, 180, 16, "brass")
    b(0, 0, 1460, 200, 200, 200, "light")
    m.light(0, 0, 1460, 900, "ffc070", 3000)
    m.pyramid(0, 0, 1570, 600, 600, 1150, "spire")
    m.block(0, 0, 520, 520, 900)
    return m


def tavern():
    w, d = 1400, 1050
    m = Asset("Tavern", w, d)
    b = m.box
    masonry(m, w, d, 0, 320)
    b(0, 0, 320 + 140, w + 24, d + 24, 280, "lime")
    frame(m, w + 24, d + 24, 320, 280)
    for face in range(4):
        span = w if face % 2 == 0 else d
        for x in spaced(span - 240, round(span / 250)):
            px, py = [(x, -(d + 24) / 2), ((w + 24) / 2, x), (-x, (d + 24) / 2), (-(w + 24) / 2, -x)][face]
            window(m, px, py, 470, 58, 84, True, "5a2f35", face)
    gable(m, w + 24, d + 24, 600, 520, "roof", "lime")
    dormer(m, -380, -(d + 24) / 2 + 70, 640, "roof")
    dormer(m, 380, -(d + 24) / 2 + 70, 640, "roof")
    chimney(m, w / 2 - 120, 0, 800, 400)
    door(m, -260, -d / 2, 0, 140, 230, "5a2f35")
    for x in (-600, 120, 540):
        window(m, x, -d / 2, 170, 120, 100, True, None, 0, "stone")
    sign(m, -440, -d / 2, 300, "5a2f35", "ochre", 110)
    m.light(-260, -d / 2 - 120, 250, 700)
    b(-445, -d / 2 - 100, 300, 6, 20, 20, "ochre")
    m.block(0, 0, w, d, 520)
    return m


def shopfront(name, w, d, color, wares):
    m = Asset(name, w, d)
    b = m.box
    rng = m.rng
    masonry(m, w, d, 0, 300)
    b(0, 0, 300 + 140, w + 20, d + 20, 280, "chalk")
    frame(m, w + 20, d + 20, 300, 280)
    for face in range(4):
        span = w if face % 2 == 0 else d
        for x in spaced(span - 240, round(span / 250)):
            px, py = [(x, -(d + 20) / 2), ((w + 20) / 2, x), (-x, (d + 20) / 2), (-(w + 20) / 2, -x)][face]
            window(m, px, py, 450, 54, 80, rng.random() < 0.8, color, face)
    gable(m, w + 20, d + 20, 580, (d + 20) * 0.5, "roof")
    chimney(m, -w / 2 + 90, 120, 700, 360)
    door(m, -w / 2 + 160, -d / 2, 0, 110, 220, color)
    m.light(80, -d / 2 - 120, 220, 600, "ffc070", 1800)
    b(80, -d / 2 - 4, 150, w - 420, 10, 130, "light")
    for x in spaced(w - 440, 4):
        b(80 + x, -d / 2 - 10, 150, 8, 6, 140, "beam")
    b(80, -d / 2 - 14, 80, w - 380, 30, 14, "beam")
    for i in range(8):
        b(80 + (i - 3.5) * (w - 400) / 8, -d / 2 - 70, 268 - (i % 2) * 6, (w - 400) / 8 - 2, 140, 10,
          color if i % 2 else "linen", rx=0.28)
    sign(m, -w / 2 + 300, -d / 2, 300, color, wares, 90)
    m.block(0, 0, w, d, 520)
    return m


def warehouse():
    w, d = 1500, 900
    m = Asset("Warehouse", w, d)
    b = m.box
    masonry(m, w, d, 0, 520, "rampart")
    for x in spaced(w - 300, 4):
        for z in (160, 400):
            window(m, x, -d / 2, z, 60, 80, z > 200, "33463a", 0, "stone")
    b(0, -d / 2 - 4, 150, 300, 10, 300, "plank")
    for x in spaced(260, 5):
        b(x, -d / 2 - 10, 150, 8, 6, 300, "beam")
    gable(m, w, d, 520, 420, "dusk", "rampart")
    # Hoist beam over the loading door.
    b(0, -d / 2 - 140, 760, 26, 300, 26, "beam")
    b(0, -d / 2 - 270, 600, 4, 4, 300, "linen")
    b(0, -d / 2 - 270, 440, 60, 60, 50, "plank")
    m.lantern(-240, -d / 2 - 40, 260)
    m.lantern(240, -d / 2 - 40, 260)
    m.light(0, -d / 2 - 80, 260, 800)
    sign(m, 420, -d / 2, 330, "33463a", "gold", 90)
    m.block(0, 0, w, d, 600)
    return m


def cottage(name, w, d):
    m = Asset(name, w, d)
    rng = m.rng
    b = m.box
    masonry(m, w, d, 0, 280)
    for face in range(4):
        span = w if face % 2 == 0 else d
        px, py = [(0, -d / 2), (w / 2, 0), (0, d / 2), (-w / 2, 0)][face]
        if face != 0:
            window(m, px, py, 160, 50, 60, rng.random() < 0.7, "33463a", face, "stone")
    gable(m, w, d, 280, d * 0.55, "roof", "plank")
    chimney(m, w / 2 - 80, 60, 360, 330)
    door(m, -w / 4, -d / 2, 0, 100, 200, "plank")
    window(m, w / 4, -d / 2, 160, 56, 60, True, "33463a", 0, "stone")
    m.block(0, 0, w, d, 400)
    return m


def buildings():
    yield from (house(i) for i in range(len(HOUSES)))
    fishing = house(0)
    fishing.name = "FishingHouse"
    yield fishing
    yield tower(True)
    yield tower(False)
    yield gatehouse()
    yield guild_hall()
    yield cathedral()
    yield belfry()
    yield tavern()
    yield shopfront("Apothecary", 800, 900, "2f5a52", "leaf")
    yield shopfront("Armory", 1000, 1100, "3c4a6b", "iron")
    yield shopfront("TradingPost", 1000, 1100, "6b5a2f", "ochre")
    yield warehouse()
    yield cottage("Cottage", 800, 700)
    yield cottage("Woodshed", 700, 600)
