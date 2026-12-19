from math import atan, pi

from kit import (
    Asset,
    beam,
    blue,
    cedar,
    gold,
    grey,
    ink,
    jade,
    lacquer,
    lantern,
    lettering,
    noren,
    plum,
    rail,
    red,
    rice,
    sides,
    spaced,
    stairs,
    stone,
    tile,
)


def gable(m, w, d, z, rise, roof, wall, ornate=False):
    b = m.box
    dark, mid, edge = roof
    n = round(d / 24)
    step = d / (2 * n)
    pitch = rise / (d / 2)
    for j in range(n):
        y = (j + 0.5) * step
        h = z + rise - y * pitch
        b(0, 0, h - 6, w - 86, 2 * y + step, step * pitch, wall)
        for s in sides:
            b(0, s * y, h, w, step, step * pitch + 7, (mid, mid, edge) if j % 3 == 0 else mid)
            for side in sides:
                b(side * (w / 2 - 3), s * y, h + 1, 10, step, step * pitch + 9, dark)
    for s in sides:
        for x in spaced(w - 16, round(w / 14)):
            b(x, s * d / 4, z + rise / 2 + 6, 3, d / 2 * (1 + pitch**2) ** 0.5, 4, dark, rx=-s * atan(pitch))
        b(0, s * d / 2, z, w + 8, 12, 11, dark)
        b(s * (w / 2 - 44), 0, z + rise / 2 - 6, 13, 16, rise - 12, beam if not ornate else wall)
        if ornate:
            for j, u in enumerate([0, 8, 15, 20, 20, 15, 7]):
                b(s * (w / 2 + u), 0, z + rise + 8 * j, 13, 16, 11, dark)
    b(0, 0, z + rise + 5, w + 14, 16, 14, dark)
    b(0, 0, z + rise + 14, w + 16, 8, 6, mid)


def eaves(m, w, d, z, over, roof, trim=False):
    b = m.box
    dark, mid, edge = roof
    n = round(over / 10)
    for i in range(n):
        a = i * over / n
        h = z + int(48 * (i / n) ** 1.55)
        b(0, 0, h, w - 2 * a, d - 2 * a, 13, mid if i % 2 else edge)
    for _ in range(4):
        b(0, -d / 2, z, w + 6, 12, 12, dark)
        if trim:
            b(0, -d / 2 + over, z + 45, w - 2 * over + 14, 10, 9, gold)
        for x in spaced(w - 2 * over, round((w - 2 * over) / 16)):
            m.beam((x, -d / 2, z + 6), (x, -d / 2 + over, z + 47), 4, dark)
        for i in range(n + 2):
            t = i - 2
            h = z + 10 + (int(48 * (t / n) ** 1.55) if t >= 0 else -6 * t)
            b(w / 2 - 10 * t, -d / 2 + 10 * t, h, 15, 15, 9, gold if trim and not i else dark)
        w, d = d, w
        m.angle += pi / 2
    m.angle = 0


def screen(m, x, y, z, w, h, frame=beam, grid=False, door=False, dark=False):
    b = m.box
    b(x, y - 3, z, w, 8, h, ink if dark else "paper")
    for s in sides:
        b(x + s * w / 2, y - 9, z, 8, 12, h + 10, frame)
        b(x, y - 9, z + s * h / 2, w + 16, 15, 9, frame)
    for dx in spaced(w, max(3, round(w / (24 if grid else 31)) + 1))[1:-1]:
        b(x + dx, y - 9, z, 4, 6, h, frame)
    if grid:
        for dz in spaced(h, 6)[1:-1]:
            b(x, y - 9, z + dz, w, 7, 4, frame)
    if door:
        b(x, y - 10, z, 9, 11, h, frame)
        b(x, y - 10, z - h / 2 + 20, w, 8, 40, frame)
        b(x, y - 10, z - h / 2 + 60, w, 8, 5, frame)
        for dx in spaced(w - 13, round(w / 14)):
            b(x + dx, y - 15, z - h / 2 + 20, 7, 3, 33, cedar if frame == beam else red)


def sign(m, x, y, z, w, word, pale=False):
    m.box(x, y, z, w, 12, 54, beam)
    m.box(x, y - 7, z, w - 9, 6, 44, "d5ac71" if pale else "8b5533")
    lettering(m, x, y - 11, z, word, 4.6, ink if pale else rice)


def canopy(m, x, y, z, w, roof):
    for j in range(4):
        m.box(x, y - 9 - 13 * j, z - j * 7, w, 16, 10, roof[1])
    for dx in spaced(w - 4, round(w / 14)):
        m.box(x + dx, y - 28, z - 8, 4, 60, 5, roof[0], rx=0.49)
    m.box(x, y - 54, z - 21, w + 5, 7, 9, roof[0])


def shop(name, kind, roof):
    w, d = [(500, 660), (490, 530), (480, 460), (960, 550)][kind]
    m = Asset(name, w, d)
    b = m.box
    wall = ("ecead6", "875034", "d4a471", "daa477")[kind]
    b(0, 0, 246, w, d, 492, wall)
    for face in range(4):
        m.angle = face * pi / 2
        span, y = (w, -d / 2) if face % 2 == 0 else (d, -w / 2)
        for z in (12, 221, 258, 480):
            b(0, y - 6, z, span + 18, 18, 18, beam)
        for x in spaced(span, round(span / 240) + 1):
            b(x, y - 6, 246, 19, 21, 492, beam)
            b(x, y - 7, 18, 22, 22, 36, stone)
        if kind != 2:
            for j in range(12):
                z = j * 16 + 29
                b(0, y - 2, z, span - 10, 7, 15, ("693a26", "784632", "824b31", "73432b"))
                b(m.rng.uniform(-0.35, 0.35) * span, y - 6, z, span * 0.21, 2, 3, cedar)
            for x in spaced(span - 32, round(span / 28)):
                b(x, y - 7, 238, 5, 6, 21, cedar)
        if kind == 1:
            for j in range(14):
                b(0, y - 2, 273 + j * 15, span - 18, 6, 13, ("82492c", "995a34", "83492b"))
        if face:
            count = 2 if span > 500 else 1
            for i in range(count):
                x = span * ((i + 0.5) / count - 0.5)
                screen(m, x, y - 7, 368, span / count * 0.59, 112)
                canopy(m, x, y - 18, 449, span / count * 0.65, roof)
            if kind == 2:
                screen(m, 0, y - 8, 120, 145, 129, grid=True, dark=True)
    m.angle = 0
    y = -d / 2 - 13
    if kind == 0:
        for s in sides:
            screen(m, s * 119, y, 374, 160, 119)
            canopy(m, s * 119, y - 12, 457, 181, roof)
        screen(m, 0, y, 108, 230, 205, door=True, dark=True)
        noren(m, 0, y - 22, 193, 221, 178, plum)
        sign(m, 0, y - 9, 249, 285, "山川米屋")
        screen(m, 0, y, 204, 205, 9)
        m.angle = 3 * pi / 2
        screen(m, 135, -w / 2 - 11, 90, 166, 156, dark=True)
        for j in range(3):
            b(135, -w / 2 - 19, 28 + j * 40, 167, 31, 9, cedar)
            for i in range(3):
                b(80 + i * 54, -w / 2 - 18, 48 + j * 40, 44, 19, 27, ("e9a23c", "dfc175"))
        m.angle = pi / 2
        gable(m, d + 100, w + 96, 494, 174, roof, wall)
        m.angle = 0
    else:
        if kind == 2:
            screen(m, 0, y, 110, 310, 204, door=True)
            screen(m, 0, y, 369, 304, 137, grid=True, dark=True)
            for x in (-219, 219):
                lantern(m, x, y - 16, 191)
        else:
            if kind == 3:
                screen(m, w * 0.21, y, 375, 207, 122, grid=True)
                rail(m, w * 0.21, y - 35, 310, 215, 44, "be542a")
            screen(m, w * 0.27, y, 110, 172, 208, door=True)
            screen(m, -w * 0.22, y, 116, w * 0.41, 126, grid=True)
            canopy(m, 0, y, 283, w + 35, roof)
            sign(m, 0, y - 8, 312, 235, "山口屋" if kind == 1 else "三井屋", True)
            if kind == 1:
                screen(m, 0, y - 1, 393, 208, 96, grid=True)
                rail(m, 0, y - 39, 345, 215, 40, "ca6136")
                noren(m, 0, y - 52, 248, w - 26, 92, red, "山口屋")
            else:
                screen(m, -w * 0.25, y, 375, 306, 120)
                noren(m, w * 0.25, y - 52, 248, w / 2 - 23, 89, blue, "三井屋")
                noren(m, -w * 0.28, y - 27, 203, 251, 181, red)
        gable(m, w + 94, d + 109, 494, 179, roof, "ebe6d0" if kind == 1 else wall)
        for x in spaced(w - 24, round(w / 52)):
            if kind != 1 or abs(x) > w * 0.36:
                lantern(m, x, y - 26, 459)
    return m


def inn():
    m = Asset("RiversideInn", 540, 510)
    b = m.box
    b(0, 0, 30, 820, 820, 60, cedar)
    for i in range(41):
        b(i * 20 - 400, 0, 61, 19, 818, 5, ("ac7647", "b88657", "986942"))
    stairs(m, -410, 64, 190, 5)
    for f in range(4):
        m.angle = f * pi / 2
        if f:
            rail(m, 0, -402, 62, 790)
        else:
            for s in sides:
                rail(m, s * 252, -402, 62, 290)
    for z, w in ((64, 510), (365, 413)):
        b(0, 0, z + 122, w, w, 244, "f4e3bf")
        for f in range(4):
            m.angle = f * pi / 2
            y = -w / 2
            for x in spaced(w, 5):
                b(x, y, z + 122, 16, 22, 244, beam)
            for h in (9, 229):
                b(0, y - 5, z + h, w + 23, 15, 16, beam)
            screen(m, 0, y - 11, z + 110, w * 0.55, 203, door=True)
            if z == 64:
                for x in spaced(w - 15, 9):
                    lantern(m, x, y - 48, z + 199)
            else:
                rail(m, 0, -262, z, 521, 80)
    m.angle = 0
    b(0, 0, 352, 540, 540, 24, beam)
    eaves(m, 650, 650, 301, 100, grey)
    gable(m, 530, 545, 604, 157, grey, "f4e3bf")
    return m


def temple(name, levels, roof, hall=False):
    w, d = (1070, 521) if hall else (500, 500)
    base = 70 if hall else 18
    m = Asset(name, w + 90, d + 90)
    b = m.box
    b(0, 0, base / 2, w + 140, d + 140, base, stone)
    b(0, 0, base - 3, w + 146, d + 146, 7, "807c74")
    if hall:
        stairs(m, -d / 2 - 70, base, 295, 5)
    z = base
    for level in range(levels):
        h = 290 if hall else (250 if level == 0 else 214)
        b(0, 0, z + h / 2, w, d, h, "f9eed1")
        for f in range(4):
            m.angle = f * pi / 2
            span, y = (w, -d / 2) if f % 2 == 0 else (d, -w / 2)
            for u in spaced(span, round(span / 118) + 1):
                b(u, y, z + h / 2, 18, 23, h, red)
                b(u, y, z + 14, 22, 25, 28, lacquer)
                b(u, y, z + h - 24, 36, 32, 14, lacquer)
            for t in (32, h - 11):
                b(0, y - 6, z + t, span + 20, 18, 17, lacquer)
            if f == 0 or level > 0 or levels > 2:
                screen(
                    m,
                    0,
                    y - 12,
                    z + h * 0.43,
                    248 if hall else 190,
                    h * 0.82,
                    lacquer,
                    door=True,
                    dark=levels <= 2 or (level == 0 and f == 0),
                )
            if level > 0:
                rail(m, 0, y - 49, z, span + 96, 83, red, True)
            if hall:
                for u in spaced(span, round(span / 180) + 1):
                    b(u, y - 54, z + h / 2, 23, 22, h, red)
                    b(u, y - 54, z + 20, 27, 26, 40, "aaa295")
                if f % 2 == 0:
                    for s in sides:
                        rail(m, s * 352, y - 54, z, 342, 59, red, True)
                    for x in spaced(w - 60, 15):
                        lantern(m, x, y - 68, z + h - 37)
        m.angle = 0
        z += h
        eaves(m, w + 210, d + 210, z, 120, roof, levels > 2)
        z += 52
        if level < levels - 1:
            b(0, 0, z, w + 70, d + 70, 14, roof[0])
            w -= 24
            d -= 24
    if levels > 2:
        for face in range(2):
            m.angle = face * pi / 2
            for j in range(20):
                r = w * 0.47 * (1 - j / 20) ** 1.45
                b(0, 0, z + j * 9, w - 44, r * 2, 11, rice)
                for s in sides:
                    b(0, s * r, z + j * 9, w - 27, 39, 14, roof[1] if j % 3 else roof[0])
                    if j == 8:
                        b(s * (w / 2 - 21), 0, z + 71, 10, 27, 27, gold)
            b(0, 0, z + 181, w - 15, 13, 14, roof[0])
        m.angle = 0
        b(0, 0, z + 250, 9, 9, 146, gold)
        for j in range(10):
            b(0, 0, z + 194 + 12 * j, 38 - 2 * j, 38 - 2 * j, 6, gold)
    else:
        if hall:
            b(0, 0, z + 43, w - 38, d - 38, 91, rice)
            for s in sides:
                for x in spaced(w - 52, 19):
                    b(x, s * (d / 2 - 15), z + 40, 19, 17, 85, red)
            sign(m, 0, -d / 2 - 22, z + 43, 293, "大山寺", True)
            z += 80
            eaves(m, w + 105, d + 105, z, 90, roof)
            z += 40
        gable(m, w + 88, d + 88, z, 165, roof, rice, True)
    return m


def buildings():
    return [
        temple("BlackPagoda", 4, tile),
        temple("JadePagoda", 4, jade),
        temple("TempleHall", 1, tile, True),
        temple("Shrine", 2, tile),
        inn(),
        shop("RiceMerchant", 0, jade),
        shop("Storehouse", 0, tile),
        shop("Machiya", 1, tile),
        shop("Townhouse", 2, grey),
        shop("DoubleShop", 3, tile),
    ]
