from math import pi, sin
from random import choice

from blocks import box as block
from blocks import crest, wine
from kit import (
    bark,
    beam,
    box,
    brass,
    coal,
    cream,
    disc,
    forms,
    gem,
    gold,
    honey,
    hoop,
    iron,
    jade,
    oak,
    place,
    rod,
    shade,
    sides,
    steel,
    teal,
    white,
    wood,
)

poly = forms["poly"]


def cord(a, b, r=2, color="c99355"):
    rod(a, b, r, r, color, 5)


def flag(c=coal, skull=True):
    for i in range(10):
        y = 2 * sin(i * 0.7)
        h = 74 if i < 8 else 67
        box(i * 12 + 6, y, -37, 12, 6, h, shade(c, 0.93 + 0.1 * sin(i * 0.7)))
        block(i * 12 + 6, y - 3, -5, 12, 2, 4, brass)
    pattern = [
        "  ####  ",
        " ###### ",
        " # ## # ",
        "  ####  ",
        "   ##   ",
        " ##  ## ",
        "   ##   ",
        " ##  ## ",
    ]
    if skull:
        for j, row in enumerate(pattern):
            for i, pixel in enumerate(row):
                if pixel == "#":
                    block(33 + 6 * i, -5, -17 - 6 * j, 6, 3, 6, white)
    else:
        crest(56, -5, -37, 6)


def sail(x, z, width, height, c, marked):
    with place(x, 0, z, rz=52):
        cord((-width * 0.57, 0, 0), (width * 0.57, 0, 0), 6, bark)
        for s in sides:
            disc(s * width * 0.55, 0, 0, 8, 16, brass)
            cord((s * width * 0.5, 0, -6), (s * width * 0.45, -16, -height), 2)
        for j in range(9):
            u = j / 8
            y = -14 - 31 * sin(u * pi)
            w = width * (1 - u * 0.1)
            for i in range(-4, 5):
                tint = (
                    (gold if j == 8 else c) if abs(i) == 4 or j in (0, 8) else cream if c == wine else white
                )
                block(
                    i * w / 9,
                    y,
                    -height * (j + 0.5) / 9,
                    w / 9,
                    14,
                    height / 9 + 0.1,
                    shade(tint, 1 - 0.026 * ((i + 4) % 3)),
                )
        if marked:
            with place(0, -53, -height * 0.5, scale=min(height / 137, width / 112)):
                box(0, 0, 0, 82, 8, 90, c)
                for s in sides:
                    box(0, 0, s * 48, 62, 7, 7, brass)
                crest(0, -5, 0, 8)


def triangular(x, z, w, h):
    for j in range(20):
        u = (j + 1) / 20
        block(
            x + w * u / 2,
            -8 - 18 * sin(pi * u),
            z - (j + 0.5) * h / 20,
            w * u,
            12,
            h / 20 + 0.1,
            cream if j % 4 else "e4cc98",
        )
        block(x + w * u, -8 - 18 * sin(pi * u), z - (j + 0.5) * h / 20, 12, 13, h / 20 + 0.1, wine)
    cord((x, 0, z + 8), (x + w, 0, z - h), 3)


def helm():
    box(0, 8, 49, 17, 17, 98, bark)
    box(0, 8, 12, 48, 35, 24, wood)
    with place(0, -6, 86, rx=90):
        hoop(0, 0, 0, 40, 8, 8, wood)
        disc(0, 0, 0, 14, 24, brass)
        disc(0, 0, 13, 9, 4, gold)
        for i in range(8):
            with place(rz=i * 45):
                box(0, 29, 0, 5, 55, 5, honey)
                box(0, 52, 0, 9, 13, 9, bark)
                disc(0, 40, 5, 3, 3, gold, 6)


def ship(name):
    big = name == "CorsairGalleon"
    small = name in ("Rowboat", "ReefSkiff")
    wreck = name == "Shipwreck"
    length, radius, deck, paint = {
        "CorsairGalleon": (1840, 260, 184, wine),
        "GuildSloop": (1060, 162, 100, teal),
        "Rowboat": (365, 76, 23, honey),
        "Shipwreck": (1080, 177, 70, wood),
        "ReefSkiff": (470, 85, 32, jade),
        "SaltBarge": (810, 175, 62, teal),
        "PearlCutter": (770, 130, 79, wine),
    }[name]
    n = 20 if big else 14
    rail = 27 if small else 63
    barge = name == "SaltBarge"

    def station(i):
        u = i / n
        span = (
            1 - 0.34 * abs(2 * u - 1) ** 3
            if barge
            else 1 - 0.37 * max(0, 1 - 4 * u) ** 2 - 0.97 * max(0, (u - 0.56) / 0.44) ** 1.8
        )
        rise = 0 if barge else (2.1 if big and i < 4 else 0.8 if big and i < 6 else 0.08 if small else 0)
        return (u - 0.5) * length, radius * span, deck + rail * (rise + max(0, (u - 0.78) * 3))

    bottom = -deck * 0.64

    def edge(u, v, h, f, t):
        return (u, v * f, bottom + (h - bottom) * t)

    for i in range(n):
        x, r, z = station(i)
        X, R, Z = station(i + 1)
        if wreck and i > 9 and i != 13:
            continue
        for s in sides:
            for j in range(6):
                f, g = [0.45, 0.65, 0.82, 0.92, 0.97, 1, 1][j : j + 2]
                a, b = j / 6, (j + 1) / 6
                points = [
                    edge(x, s * r, z, f, a),
                    edge(X, s * R, Z, f, a),
                    edge(X, s * R, Z, g, b),
                    edge(x, s * r, z, g, b),
                ]
                poly(points if s < 0 else points[::-1], choice(oak) if j != 5 else paint)
            for h, w, c in [(0, 6, brass), (rail, 7, honey), (-deck * 0.22, 4, bark)]:
                beam((x, s * r, z + h), (X, s * R, Z + h), w if not small else 4, c)
            if i % 2 == 0 or wreck:
                box(x, s * r, z + rail * 0.5, 9, 10, rail + 8, bark)
                box(x, s * r, z + rail + 4, 11, 12, 6, gold)
            if big and 3 <= i <= 15:
                with place((x + X) / 2, s * (r + R) * 0.49, z - 62):
                    box(0, 0, 0, 51, 13, 46, brass)
                    box(0, s * 7, 0, 43, 9, 38, coal)
                    rod((0, 0, 0), (0, s * 37, 0), 14, 11, iron, 8)
                    rod((0, s * 36, 0), (0, s * 39, 0), 8, 8, coal, 8)
        plank_count = round(radius / 13)
        for j in range(plank_count):
            a, b = 2 * j / plank_count - 1, 2 * (j + 1) / plank_count - 1
            poly(
                [(x, a * r, z), (X, a * R, Z), (X, b * R, Z), (x, b * r, z)],
                choice(["ab6c43", "b47541", "c6884d", "bb7647"]),
            )
        poly(
            [(x, r * 0.45, bottom), (X, R * 0.45, bottom), (X, -R * 0.45, bottom), (x, -r * 0.45, bottom)],
            bark,
        )
        if i == 0 or i == n - 1 or (wreck and i in (9, 13)):
            for k in [0] if i == 0 else [i, i + 1] if i == 13 and wreck else [i + 1]:
                u, v, h = station(k)
                for j in range(6):
                    width = [0.65, 0.82, 0.92, 0.97, 1, 1][j]
                    box(
                        u,
                        0,
                        bottom + (h - bottom) * (j + 0.5) / 6,
                        9,
                        2 * v * width,
                        (h - bottom) / 6,
                        bark,
                    )
                box(u, 0, h + rail / 2, 9, 2 * v, rail, paint)
                box(u, 0, h + rail, 12, 2 * v + 3, 7, gold)
        if small and i in (2, 6, 10):
            box(x, 0, z + 15, 42, r * 1.95, 9, honey)
    if small:
        for s in sides:
            beam((-105, 156 * s, 1), (57, 30 * s, deck + 37), 6, bark)
            beam((-110, 160 * s, 0), (-75, 133 * s, 12), 14, honey, 8)
        if name == "ReefSkiff":
            disc(0, 0, deck + 149, 6, 300, bark)
            triangular(6, deck + 282, 175, 226)
        return
    if wreck:
        for i in range(5, 13):
            x, r, z = station(i)
            for s in sides:
                beam((x, s * r * 0.55, -40), (x - 22, s * r, z + 35 * (i % 4)), 17, bark)
        beam((-259, 0, deck), (-68, 10, 401), 24, wood)
        beam((-150, 4, 270), (220, -215, 0), 13, bark)
        cord((-70, 10, 400), (-401, -128, deck))
        return
    if barge:
        from village_props import barrel, crate

        for i in range(5):
            for j in sides:
                with place((i - 2) * 88, j * 68, deck):
                    if i % 2:
                        barrel()
                    else:
                        crate("Iron")
        return
    from quay import lamp

    with place(-length * 0.39, 0, deck + 280 if big else station(2)[2], rz=90):
        helm()
    for s in sides:
        x, r, z = station(1)
        lamp(x, s * r, z + rail + 24)
        if big:
            beam((-921, s * 215, deck + 302), (-641, s * 215, deck + 302), 10, brass)
            for x in range(-919, -639, 53):
                box(x, s * 215, deck + 287, 9, 10, 38, bark)
            for x in (-282, 245):
                box(x, s * 122, deck + 13, 154, 106, 26, bark)
                for j in range(-4, 5):
                    box(x + j * 15, s * 122, deck + 27, 10, 91, 5, steel)
                for j in (-1, 0, 1):
                    box(x, s * 122 + j * 31, deck + 31, 121, 7, 5, iron)
        elif name == "GuildSloop":
            box(-183, 61 * s, deck + 9, 148, 88, 18, bark)
            for i in range(7):
                box(-245 + i * 21, 61 * s, deck + 21, 14, 81, 8, wood)
    if big:
        box(-785, 0, deck + 262, 286, 427, 12, brass)
        box(-922, 0, deck + 190, 12, 414, 142, bark)
        with place(-930, 0, deck + 192, rz=-90):
            box(0, 0, 0, 152, 10, 128, teal)
            crest(0, -7, 0, 12)
        for x in (-339, 368):
            for s in sides:
                with place(x, s * 201, deck, scale=0.82):
                    from village_props import barrel

                    barrel()
        for x in (94, -99):
            for s in sides:
                lamp(x, s * radius, deck + rail + 24)
    bow = length * 0.65
    beam((length * 0.39, 0, deck), (bow, 0, deck + 143), 14, honey)
    gem(bow, 0, deck + 143, 16)
    masts = [(-510, 1110, 345, 2), (0, 1350, 485, 3), (503, 1020, 387, 2)] if big else [(0, 912, 433, 1)]
    if name == "PearlCutter":
        masts = [(-130, 716, 301, 2), (201, 534, 220, 1)]
    for x, top, w, count in masts:
        rod((x, 0, deck), (x, 0, top), 17, 8, bark, 8)
        for level in (top, top - 97, deck + 28):
            disc(x, 0, level, 19, 18, brass)
        with place(x, 0, top - 10, rz=-14, scale=1.28 if big else 1):
            flag(coal if big else teal, big)
        height = (top - deck - 225) / count
        for j in range(count):
            if name == "GuildSloop":
                with place(x - 14, 0, top - 142, rz=180):
                    triangular(0, 0, 452, 530)
                with place(-144, -40, top - 490, scale=1.55):
                    box(0, 0, 0, 91, 9, 104, teal)
                    crest(0, -6, 0, 10)
            else:
                sail(x, top - 120 - j * height, w * (0.79 + 0.21 * j), height - 24, paint, j == count - 1)
        for s in sides:
            for t in sides:
                cord((x, 0, top - 96), (x + t * w * 0.41, s * radius * 0.91, deck), 2.6, bark)
            for k in range(1, 11):
                u = k / 11
                h = top - 96 - (top - 96 - deck) * u
                cord(
                    (x - w * 0.41 * u, s * radius * 0.91 * u, h),
                    (x + w * 0.41 * u, s * radius * 0.91 * u, h),
                    1.7,
                    bark,
                )
        if big:
            disc(x, 0, top - 95, 48, 29, wood)
            disc(x, 0, top - 79, 51, 6, gold)
    x, top, _, _ = masts[-1]
    cord((x, 0, top - 58), (bow, 0, deck + 143), 4)
    if not big:
        triangular(x + 17, top - 123, bow - x - 76, top - deck - 254)
    if big:
        for s in sides:
            box(-785, s * 207, deck + 190, 277, 19, 150, bark)
            for k in range(5):
                box(-883 + 49 * k, s * 219, deck + 192, 37, 8, 81, "ffbd4e")
            box(-785, s * 213, deck + 272, 306, 30, 19, gold)
        box(-785, 0, deck + 271, 290, 419, 17, wood)
        for i in range(11):
            box(-916 + i * 26, 0, deck + 280, 24, 414, 3, choice(oak))
