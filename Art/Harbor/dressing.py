from random import choice, uniform

from blocks import box as block
from blocks import wine
from fleet import cord, flag
from kit import (
    ashlar,
    ball,
    bark,
    beam,
    boards,
    bone,
    box,
    brass,
    coal,
    cream,
    disc,
    gem,
    gold,
    honey,
    hoop,
    ice,
    iron,
    jade,
    leaf,
    lime,
    oak,
    pine,
    place,
    red,
    rose,
    shade,
    sides,
    silver,
    steel,
    teal,
    white,
    wood,
)
from quay import awning, lamp, post
from village_props import barrel, crate, storage


def fish(x, y, z, c):
    with place(x, y, z):
        ball(0, 0, 0, 10, 26, 8, c, 6)
        block(0, 0, 6, 6, 27, 4, teal)
        for s in sides:
            block(s * 5, 25, 0, 9, 13, 4, c)
            block(s * 7, -12, 4, 4, 4, 4, coal)
            block(s * 11, 0, 0, 7, 10, 3, jade)


def catch():
    boards(0, 0, 4, 101, 72, 8, 7)
    for s in sides:
        for i in range(2):
            box(s * 48, 0, 11 + 9 * i, 6, 74, 8, wood)
            box(0, s * 34, 11 + 9 * i, 96, 6, 8, honey)
    for i in range(16):
        block(uniform(-39, 39), uniform(-24, 24), 14, 11, 11, 12, white)
    for i in range(4):
        fish(-33 + 22 * i, 0, 24, choice([silver, rose, ice]))


def stall(dye=False):
    for s in sides:
        for t in sides:
            post(139 * s, 88 * t, 0, 250, 14)
            beam((139 * s, 88 * t, 201), (91 * s, 88 * t, 249), 11, wood)
        box(0, s * 88, 247, 299, 14, 14, wood)
        box(s * 139, 0, 246, 14, 211, 12, bark)
        box(s * 139, 0, 273, 11, 11, 54, wood)
    awning(341, 232, teal if dye else wine)
    boards(0, -55, 90, 322, 92, 12, 18)
    for i in range(5):
        box(0, -94, 11 + 16 * i, 286, 9, 15, choice(oak))
    if dye:
        for i in range(6):
            with place(i * 48 - 123, -51, 97, scale=0.84):
                storage("Urn")
                disc(0, 0, 57, 9, 3, [jade, red, lime, ice, rose, gold][i])
        for i in range(5):
            c = [wine, jade, gold, teal, cream][i]
            box(i * 46 - 92, 72, 187, 41, 9, 129, c)
            box(i * 46 - 92, 65, 136, 41, 6, 7, gold)
    else:
        for i in range(3):
            with place((i - 1) * 104, -56, 96):
                catch()
        for i in range(-2, 3):
            cord((i * 46, 64, 244), (i * 46, 64, 192))
            with place(i * 46, 64, 174, rx=90, scale=1.5):
                fish(0, 0, 0, silver)
    lamp(139, -104, 196)


def net():
    for s in sides:
        post(s * 141, 0, 0, 196, 14)
        box(s * 141, 0, 8, 38, 67, 16, bark)
    box(0, 0, 176, 302, 17, 13, wood)
    for j in range(7):
        for i in range(14):
            x = -130 + i * 19
            z = 169 - 18 * j - (7 - abs(7 - i)) * 3
            cord((x, -8, z), (x + 18, -8, z - 21), 1.5, bone)
            cord((x + 18, -8, z), (x, -8, z - 21), 1.5, bone)
            if j == 0 and i % 2 == 0:
                disc(x, -10, z, 9, 18, red, 6)
                disc(x, -10, z, 10, 6, cream, 6)
            if j == 6:
                box(x, -9, z - 22, 7, 7, 11, steel)


def bollards():
    for s in sides:
        post(54 * s, 0, 0, 86, 32)
        box(s * 54, 0, 13, 39, 39, 16, iron)
        box(s * 54, 0, 83, 41, 41, 9, iron)
        for i in range(3):
            hoop(54 * s, 0, 39 + i * 7, 23, 7, 6, bone, 10)
        beam((54 * s, -23, 41), (0, -23, 23), 6, bone)


def anchor():
    box(0, 0, 105, 19, 21, 159, iron)
    for s in sides:
        beam((0, 0, 18), (s * 58, 0, 48), 16, steel)
        beam((s * 58, 0, 48), (s * 68, 0, 82), 15, iron)
        with place(s * 64, 0, 83, ry=12 * s):
            for i in range(4):
                box(0, 0, i * 7, 31 - 7 * i, 17, 8, steel)
    box(0, 0, 149, 129, 24, 17, wood)
    for x in (-51, 0, 51):
        box(x, 0, 149, 12, 27, 21, brass)
    with place(0, 0, 199, rx=90):
        hoop(0, 0, 0, 21, 9, 11, iron, 10)
    gem(0, 0, 14, 11, brass)


def coil():
    for i in range(5):
        hoop(0, 0, 4 + i * 6, 39 - i * 2, 8, 7, choice([bone, honey]), 16)
    for i in range(3):
        hoop(0, 0, 4 + i * 6, 26, 8, 7, bone, 16)
    cord((38, 0, 6), (55, -41, 4), 4)
    cord((55, -41, 4), (94, -45, 4), 4)


def capstan():
    disc(0, 0, 10, 63, 20, bark)
    for i in range(5):
        disc(0, 0, 29 + i * 18, [48, 41, 33, 38, 43][i], 19, iron if i in (0, 4) else wood)
    for i in range(3):
        with place(rz=i * 60):
            box(0, 0, 86, 238, 11, 12, honey)
            for s in sides:
                box(s * 106, 0, 86, 14, 15, 15, brass)
    disc(0, 0, 118, 45, 19, teal)
    disc(0, 0, 131, 32, 8, brass)


def trap():
    for i in range(11):
        for s in sides:
            beam((i * 10 - 50, 32 * s, 2), (i * 10 - 50, 23 * s, 48), 6, wood)
        box(i * 10 - 50, 0, 49, 6, 49, 6, honey)
    for x in (-51, 0, 51):
        for z in (5, 45):
            box(x, 0, z, 9, 68 if z == 5 else 54, 9, bark)
    for s in sides:
        for i in range(5):
            box(s * 49, 0, i * 9 + 5, 4, 52, 4, bone)
    for z in (10, 16):
        ball(0, 0, z, 21, 16, 9, red, 6)
    for x in (-28, 28):
        box(x, -9, 12, 13, 24, 12, red)


def cargo():
    for x, y, z in [(-37, 0, 0), (37, 0, 0), (-32, 0, 62)]:
        with place(x, y, z):
            crate("")
    with place(49, -59, 0, scale=0.78):
        storage("Sack")
    with place(-1, -55, 0, scale=0.7):
        storage("Urn")


def treasure():
    storage("ChestRoyalOpen")
    for i in range(5):
        gem(-26 + i * 13, (-1) ** i * 9, 45, 7, [jade, ice, red][i % 3])
    for i in range(11):
        disc(uniform(-36, 54), uniform(-52, -38), 2, 5, 4, gold, 8)


def powder():
    with place(55, 5):
        barrel(wine)
    box(-25, 0, 4, 76, 76, 8, bark)
    for k in range(3):
        for i in range(3 - k):
            for j in range(3 - k):
                ball(-25 + (i - 1 + k * 0.5) * 22, (j - 1 + k * 0.5) * 22, 19 + k * 17, 11, 11, 11, iron)


def rum():
    storage("BarrelStack")
    with place(103, 14):
        barrel()
        with place(z=85, scale=0.5):
            storage("Urn")


def pole(pirate=False):
    box(0, 0, 21, 58, 58, 42, ashlar[1])
    box(0, 0, 47, 63, 63, 12, steel)
    post(0, 0, 51, 356 if pirate else 268, 18)
    if pirate:
        with place(0, 0, 337, scale=1.55):
            flag()
        gem(0, 0, 372, 16, gold)
    else:
        box(0, -36, 256, 17, 111, 15, wood)
        beam((0, 0, 188), (0, -61, 254), 10, wood)
        with place(0, -77, 195, scale=1.27):
            lamp(0, 0, 0)
        box(0, 0, 87, 25, 25, 19, brass)


def palm():
    for j in range(15):
        x = j * j * 0.39
        box(x, 0, 15 + j * 28, 41, 42, 31, choice(oak))
        box(x, 0, 26 + j * 28, 44, 44, 8, bark)
    for i in range(12):
        with place(80, 0, 418, rz=i * 137.5):
            length = uniform(0.73, 1.12)
            for j in range(9):
                z = 20 * j - 3.8 * j * j if i % 2 else 31 * j - 4 * j * j
                c = choice([pine, "386940", "447a43"] if i % 2 else [leaf, "62933f", "819d43"])
                block(j * 23 * length, 0, z, 27, 32, 26, c)
                for s in sides:
                    block(j * 23 * length - 4, s * 22, z - 9, 17, 35 - 3 * j, 23, shade(c, 1.13))
    for i in range(5):
        ball(55 + i * 12, -22, 395 - 17 * (i % 2), 17, 18, 21, honey, 6)


def palms():
    for s in sides:
        with place(106 * s, 0, rz=82 * s, scale=0.68 + s * 0.12):
            palm()


def shells():
    for x, y, k in [(-48, 24, 1), (39, -4, 0.64), (-83, -23, 0.37)]:
        with place(x, y, scale=k):
            for i in range(3):
                box(i * 5, 0, 19 + 28 * i, 117 - i * 19, 93 - i * 18, 38, choice(ashlar))
            box(23, 16, 96, 42, 35, 13, leaf)
    for i in range(6):
        with place(uniform(-76, 101), uniform(-89, -64), rz=i * 63):
            for s in (-1, 0, 1):
                box(7 * s, 0, 5, 7, 25 - abs(s) * 8, 10, rose if i % 2 else white)


def bushes():
    for x, y, z in [(-54, 0, 48), (22, 32, 32), (49, -22, 24)]:
        for i in range(10):
            u, v = x + uniform(-32, 32), y + uniform(-28, 28)
            h = z + uniform(0, 34)
            block(u, v, h / 2, 36, 35, h, choice([pine, leaf, "568640"]))
            if i % 2:
                block(u, v, h + 4, 15, 15, 14, choice([red, gold, cream]))


def gull(flying=False):
    block(0, 0, 19, 33, 16, 14, white)
    block(14, 0, 30, 15, 15, 16, cream)
    block(26, 0, 28, 12, 8, 6, gold)
    block(17, 0, 33, 3, 17, 3, coal)
    for s in sides:
        if flying:
            beam((0, 0, 21), (-5, s * 31, 43), 13, cream, 6)
            beam((-5, s * 31, 43), (-16, s * 57, 33), 10, steel, 4)
        else:
            block(-5, s * 9, 20, 26, 5, 10, silver)
            block(-18, s * 9, 21, 11, 5, 8, iron)
            block(1, s * 5, 7, 3, 3, 14, brass)
            block(4, s * 5, 2, 9, 5, 4, gold)


def buoy():
    for i, (r, h, c) in enumerate([(39, 26, iron), (36, 24, red), (28, 21, white), (21, 19, red)]):
        disc(0, 0, -8 + i * 21, r, h, c, 8)
    disc(0, 0, 89, 6, 62, brass)
    with place(z=108, scale=0.63):
        lamp(0, 0, 0)


def coral():
    for i in range(9):
        x, y = uniform(-59, 58), uniform(-29, 28)
        h = uniform(24, 79)
        c = choice([rose, red, "cd6951"])
        box(x, y, h / 2, 11, 12, h, c)
        for s in sides:
            box(x + 9 * s, y, h * 0.53, 21, 11, 9, c)
            box(x + 17 * s, y, h * 0.69, 8, 9, h * 0.39, c)
            box(x + 17 * s, y, h * 0.9, 8, 9, 5, cream)


def reeds():
    for i in range(33):
        x, y = uniform(-71, 71), uniform(-46, 46)
        h = uniform(33, 113)
        beam((x, y, 0), (x * 1.29, y, h), 6, choice([leaf, lime, pine]))
        if i % 4 == 0:
            box(x * 1.29, y, h, 8, 8, 27, honey)


def driftwood():
    with place(z=21, ry=90):
        disc(0, 0, 0, 21, 196, wood, 8)
        disc(0, 0, 0, 17, 198, bone, 8)
    for s in sides:
        beam((32 * s, 0, 24), (62 * s, s * 15, 66), 18, bark)
        box(61 * s, s * 15, 68, 16, 16, 5, bone)


def oars():
    for s in sides:
        post(s * 92, 0, 0, 153, 13)
    for z in (24, 137):
        box(0, 0, z, 202, 18, 11, bark)
    for i in range(5):
        with place(-68 + 34 * i, -13, 0, ry=6):
            box(0, 0, 101, 7, 7, 201, wood)
            box(0, 0, 41, 25, 9, 63, honey)
            for z in (23, 34):
                box(0, 0, z, 26, 10, 7, teal if i % 2 else wine)
            box(0, 0, 198, 16, 11, 7, brass)


def sailcloth():
    for i in range(3):
        with place((i - 1) * 49, 0, 0):
            disc(0, 0, 65, 24, 130, choice([teal, cream, wine]), 8)
            for z in (33, 91):
                hoop(0, 0, z, 24, 5, 11, honey, 8)
            disc(0, 0, 131, 16, 4, bone, 8)
            disc(0, 0, 134, 9, 6, bark, 8)


def bell():
    for s in sides:
        post(s * 56, 0, 0, 156, 15)
        box(s * 56, 0, 8, 29, 72, 15, wood)
    box(0, 0, 153, 156, 22, 17, wood)
    for i, r in enumerate([43, 38, 32, 30, 26, 19, 9]):
        disc(0, 0, 75 + i * 11, r, 12, brass if i % 3 else gold)
    disc(0, 0, 63, 10, 24, iron)
    cord((0, 0, 64), (0, 0, 12), 3)
    gem(0, 0, 19, 7, gold)


def timber():
    for k in range(3):
        for i in range(4 - k):
            with place(0, (i - 1.5 + k * 0.5) * 34, 17 + 29 * k, ry=90):
                disc(0, 0, 0, 17, 268, choice(oak), 8)
                disc(0, 0, 0, 13, 270, bone, 8)
    for s in sides:
        for t in sides:
            cord((s * 78, t * 67, 0), (s * 78, t * 29, 88), 5)
        box(s * 78, 0, 89, 9, 66, 8, bone)
