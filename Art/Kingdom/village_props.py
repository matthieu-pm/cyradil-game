from math import sin, cos, hypot, sqrt
from random import randint, uniform, choice
from blocks import crest, iron, wine, moss, gold, teal, jade, stone, slate, brass, oak
from kit import (
    box,
    ashlar,
    ball,
    banner,
    bark,
    base,
    beam,
    boards,
    bone,
    circle,
    coal,
    cream,
    disc,
    fire,
    gem,
    glow,
    grasses,
    honey,
    hoop,
    ice,
    lake,
    leaf,
    lime,
    loft,
    pine,
    place,
    red,
    rod,
    rose,
    sides,
    silver,
    steel,
    thatch,
    trim,
    white,
    wood,
)
from keep import cart, ivy, forge


def candle(x, y, z, h=24):
    disc(x, y, z + h / 2, 4, h, cream)
    disc(x, y, z, 6, 3, brass)
    disc(x, y, z + 2, 5, 2, gold, 8)
    for i in (-1, 1):
        box(x + i * 1.7, y - 3, z + h - 3, 1.8, 2, 6 + i * 3, white)
    disc(x, y, z + h + 1, 0.75, 3, coal, 5)
    loft(
        [(z + h + 1, 1, 1, x, y), (z + h + 4, 3.8, 3.8, x, y), (z + h + 11, 0.2, 0.2, x + 1, y)],
        [glow, white],
        5,
    )


def light(n):
    c = brass if any(k in n for k in ('Gold', 'Candelabra', 'Candle', 'Brass', 'Royal', 'Stained')) else iron
    if n.startswith('Chandelier'):
        hoop(0, 0, 13, 51, 7, 9, c)
        hoop(0, 0, 10, 51, 8, 2, gold if c == brass else steel)
        disc(0, 0, 61, 3, 43, c)
        gem(0, 0, 39, 7, ice if c == brass else gold)
        for x, y, a in circle(8, 51):
            candle(x, y, 18, 16)
            if a % 90 == 0:
                rod((x, y, 14), (0, 0, 81), 2, 2, c)
            if 'Antler' in n:
                rod((x, y, 12), (1.3 * x, 1.3 * y, 29), 4, 1, bone)
                rod((x, y, 14), (1.12 * x, 1.12 * y, 33), 3, 0.4, cream)
            if 'Gold' in n:
                gem(x, y, 4, 5)
        disc(0, 0, 85, 11, 13, c)
    elif n.startswith(('Candle', 'Candelabra', 'SconceCandle')):
        z = 90 if 'Tall' in n else 20 if 'Table' in n else 6
        disc(0, 0, 3, 15, 6, c)
        disc(0, 0, z / 2, 5, z, c)
        disc(0, 0, 5, 14, 2, gold)
        if z > 10:
            for level in (z * 0.32, z * 0.83):
                disc(0, 0, level, 7, 5, gold)
        if 'Sconce' in n:
            box(0, 13, 23, 17, 7, 46, bark)
        if 'Cluster' in n:
            for x, y, a in circle(5, 11):
                candle(x, y, z, randint(11, 26))
        elif 'Candelabra' in n:
            for s in sides:
                beam((0, 0, z - 12), (22 * s, 0, z), 5, gold)
                candle(22 * s, 0, z, 18)
            candle(0, 0, z, 30)
        else:
            candle(0, 0, z, 31)
    elif 'Torch' in n:
        tall = 'Standing' in n
        h = 105 if tall else 37
        if tall:
            for x, y, a in circle(3, 19):
                beam((x, y, 1), (0, 0, 30), 6, iron)
        else:
            box(0, 13, 21, 15, 10, 37, bark)
            box(0, 6, 18, 12, 16, 6, c)
        disc(0, 0, h / 2, 4, h, wood)
        for level in (h - 13, h - 19, 4):
            disc(0, 0, level, 5, 3, brass if c == iron else gold, 8)
        for u, v, a in circle(5, 10):
            rod((u * 0.5, v * 0.5, h - 10), (u, v, h + 5), 2, 1.2, c, 4)
        rod((0, 0, h - 11), (0, 0, h), 6, 12, c)
        disc(0, 0, h, 13, 4, steel if c == iron else gold)
        if 'Burnt' not in n:
            fire(0, 0, h, 9)
        else:
            disc(0, 0, h + 4, 7, 6, coal)
    elif n.startswith(('Brazier', 'FireBeacon', 'Campfire', 'Hearth')):
        r = 34 if 'Camp' in n else 17 if 'Small' in n else 26
        z = 114 if 'Beacon' in n else 60 if 'Royal' in n else 46 if 'Tripod' in n else 15
        if 'Tripod' in n:
            for x, y, a in circle(3, r):
                beam((x, y, 0), (x * 0.55, y * 0.55, z), 7, c)
        elif z > 50:
            base(32, z)
            crest(0, -29, z * 0.55, 4)
        elif 'Camp' in n:
            for x, y, a in circle(11, 37):
                ball(x, y, 8, 11, 11, 10, choice(stone))
        if 'Camp' in n or 'Hearth' in n:
            for s in sides:
                rod((-29, s * 18, 7), (29, -s * 18, 10), 8, 8, wood)
        else:
            rod((0, 0, z - 14), (0, 0, z), r * 0.57, r, c, 12)
            hoop(0, 0, z, r, 5, 7, steel if c == iron else gold, 12)
            disc(0, 0, z - 12, r * 0.74, 4, c, 12)
            for x, y, a in circle(6, r + 2):
                gem(x, y, z, 2.4, gold if c == iron else ice)
        fire(0, 0, z, r * 0.8)
    else:
        z = 145 if 'Post' in n else 49 if 'Watch' in n else 6
        if z > 10:
            base(20, 25)
            disc(0, 0, z / 2, 7, z, iron)
        if 'Hanging' in n:
            disc(0, 0, 59, 3, 42, iron)
            box(0, 0, 80, 31, 21, 6, iron)
        if 'Sconce' in n:
            box(0, 17, 26, 13, 9, 52, bark)
        box(0, 0, z + 17, 24, 24, 32, glow)
        for level in (z + 4, z + 30):
            trim(0, 0, level, 30, 30, 2, gold if c == brass else brass)
        for i in range(4):
            with place(0, 0, z + 17, rz=90 * i):
                if 'Stained' not in n:
                    for side in sides:
                        beam((side * 10, -14, 0), (0, -14, side * 12), 1.6, c)
                        beam((side * 10, -14, 0), (0, -14, -side * 12), 1.6, c)
                gem(0, -15, 0, 3.3, white)
        for s in sides:
            for t in sides:
                box(s * 12, t * 12, z + 16, 4, 4, 37, c)
            box(0, 0, z + 17 + s * 17, 34, 34, 6, c)
            box(0, s * 12, z + 17, 11, 3, 18, ice if 'Stained' in n else white)
        if 'Stained' in n:
            for a in range(4):
                with place(0, 0, z + 16, rz=90 * a):
                    for i in (-1, 1):
                        for j in (-1, 1):
                            box(i * 7, -13, j * 7, 6, 2, 9, jade if i == j else red)
                    gem(0, -14, 0, 6, gold)
        for j in range(3):
            box(0, 0, z + 39 + j * 4, 25 - j * 8, 25 - j * 8, 5, c if j != 2 else gold)


def legs(w, d, h, c):
    for s in sides:
        for t in sides:
            box(s * (w / 2 - 8), t * (d / 2 - 8), h / 2, 11, 11, h, c)
            box(s * (w / 2 - 8), t * (d / 2 - 8), 7, 14, 14, 6, brass if c == wood else c)

        box(s * (w / 2 - 8), 0, h - 9, 8, d - 16, 9, c)
        for t in sides:
            box(s * (w / 2 - 8), t * (d / 2 - 8), h - 9, 13, 13, 5, brass if c == bark else c)
    for t in sides:
        box(0, t * (d / 2 - 8), h - 8, w - 15, 9, 10, c)


def book(x, y, z):
    for dz, c in [(0, wine), (4, cream), (8, wine)]:
        box(x, y, z + dz, 36, 26, 4, c)
    box(x, y, z + 11, 8, 8, 3, gold)
    box(x - 16, y, z + 4, 5, 27, 13, bark)
    for s in sides:
        box(x - 16, y + s * 8, z + 4, 6, 3, 14, brass)
    box(x + 8, y - 10, z + 5, 4, 19, 2, teal)


def furniture(n):
    royal = 'Royal' in n
    c = brass if royal else bark
    if 'Bed' in n or 'Cot' in n:
        w = 130 if royal else 85 if 'Cot' in n else 110
        legs(w, 200, 170 if 'Bunk' in n else 41, c)
        for z in [36, 129] if 'Bunk' in n else [36]:
            boards(0, 0, z, w, 200, 11, 7)
            box(0, 0, z + 12, w - 8, 192, 15, bone)
            box(0, -26, z + 19, w - 5, 143, 12, lake if z > 100 or 'Cot' in n else wine)
            box(0, 72, z + 25, w * 0.7, 34, 15, cream)
            for s in sides:
                box(s * (w / 2 - 9), -26, z + 25, 3, 141, 2, gold if royal else honey)
                for j in range(5):
                    box(s * (w / 2 - 3), j * 27 - 80, z + 20, 5, 5, 11, brass if royal else bark)
            if royal:
                with place(0, -27, z + 26, rx=-90):
                    crest(0, 0, 0, 6)
            for y in (-83, 35):
                box(0, y, z + 25, w - 4, 6, 3, gold if royal else honey)
        if royal:
            box(0, 96, 55, w, 10, 73, teal)
            crest(0, 89, 72, 4)
        if 'Bunk' in n:
            for x in (11, 46):
                box(x, -103, 73, 6, 8, 146, bark)
            for z in range(19, 140, 21):
                box(28, -105, z, 35, 6, 6, wood)
    elif n.startswith(('Bookshelf', 'Cabinet', 'Dresser', 'Wardrobe', 'Tavern')):
        books = n.startswith('Bookshelf')
        h = 190 if books or 'Wardrobe' in n else 150 if 'Tap' in n else 103
        w = 174 if 'Tavern' in n else 125
        box(0, 12, h / 2, w, 38, h - 5, bark)
        for s in sides:
            box(s * (w / 2 - 5), 0, h / 2, 10, 59, h - 2, wood)
            box(0, 0, h / 2 + s * (h / 2 - 6), w + 9, 66, 12, wood)
        if 'Wardrobe' not in n:
            box(0, 0, h + 1, w + 10, 67, 4, honey if royal else wood)
        for s in sides:
            for level in (10, h - 10):
                box(s * (w / 2 - 6), -31, level, 14, 4, 13, c)
                box(s * (w / 2 - 6), -34, level, 5, 3, 5, gold)
        if books:
            for j in range(5):
                z = j * 34 + 14
                box(0, 0, z, w, 60, 6, wood)
                for i in range(11):
                    x = (i - 5) * 10
                    if 'Scrolls' in n:
                        for k in range(randint(1, 3)):
                            rod((x, -6, z + 8 + k * 9), (x, -29, z + 8 + k * 9), 4, 4, choice([bone, cream]))
                    else:
                        size = randint(18, 28)
                        box(x, -18, z + 3 + size / 2, 9, 21, size, choice([wine, teal, lake, honey, pine]))
                        box(x, -29, z + 9, 9, 2, 2, gold)
        elif 'Tavern' in n:
            for j in range(10):
                box(j * 16 - 72, -18, h / 2, 15, 25, h - 24, choice(oak))
            for j in range(4):
                x = j * 34 - 51
                if 'Tap' in n:
                    rod((x, -25, 92), (x, -48, 92), 9, 7, brass)
                    box(x, -47, 86, 8, 8, 18, gold)
                else:
                    disc(x, 0, h + 9, 8, 18, brass)
                    disc(x, 0, h + 19, 8, 3, cream)
        else:
            rows = 1 if 'Wardrobe' in n else 4 if 'Cabinet' in n else 3
            for s in sides:
                for j in range(rows):
                    z = 12 + (h - 24) * (j + 0.5) / rows
                    box(26 * s, -18, z, 49, 21, (h - 24) / rows - 3, choice(oak))
                    box(26 * s, -29, z, 38, 3, (h - 24) / rows - 9, wood)
                    box(26 * s, -32, z, 9, 6, 7, gold)
                    if rows == 1:
                        for a in (-1, 1):
                            gem(26 * s, -30, z + a * 46, 8, brass)
            if 'Dresser' in n:
                book(21, 0, h)
    elif 'Fireplace' in n:
        forge()
        box(0, 0, 114, 169, 96, 13, ashlar[0])
        crest(0, -9, 162, 7)
    elif 'Stove' in n:
        box(0, 0, 42, 84, 71, 84, iron)
        box(0, -36, 38, 61, 6, 53, coal)
        for x in range(-23, 26, 12):
            box(x, -40, 38, 5, 5, 42, steel)
        disc(0, 22, 116, 14, 72, steel)
        for z in (96, 148):
            disc(0, 22, z, 16, 6, iron)
        for z in (6, 79):
            box(0, 0, z, 88, 75, 7, steel)
        for x in (-18, 6):
            box(x, -40, 38, 4, 3, 32, glow)
        disc(0, -13, 94, 18, 20, brass)
    elif 'Lectern' in n or 'Altar' in n:
        altar = 'Altar' in n
        base(44 if altar else 32, 26)
        box(0, 0, 60, 98 if altar else 27, 42, 68, stone[1] if altar else wood)
        with place(z=95, rx=0 if altar else 21):
            box(0, 0, 0, 134 if altar else 64, 63, 11, ashlar[0] if altar else bark)
            book(0, 0, 7)
            if altar:
                for s in sides:
                    candle(s * 48, 0, 7)
                box(0, -32, -20, 54, 5, 59, teal)
                crest(0, -36, -20, 5)
    elif 'Round' in n or 'Chopping' in n or 'ThreeLeg' in n:
        r = 80 if 'Council' in n else 54 if 'Round' in n else 36 if 'Chop' in n else 23
        h = 42 if r < 30 else 74
        for x, y, a in circle(3 if r < 30 else 4, r * 0.72):
            beam((x, y, 1), (x * 0.7, y * 0.7, h - 6), 12, bark)
        disc(0, 0, h - 7, r, 24 if 'Chop' in n else 12, wood, 16)
        hoop(0, 0, h - 6, r, 4, 8, brass if 'Council' in n else iron)
        if 'Chop' not in n:
            for i in (-2, -1, 0, 1, 2):
                box(i * r * 0.31, 0, h - 1, 1.1, 1.86 * sqrt(r * r - (i * r * 0.31) ** 2), 0.9, bark)
        for x, y, a in circle(8, r):
            box(x, y, h - 6, 4, 4, 4, gold if 'Council' in n else steel)
        if 'Chop' in n:
            box(3, 0, h + 13, 22, 3, 17, silver)
            beam((-26, 0, h + 18), (14, 0, h + 21), 5, bark)
        if 'Council' in n:
            with place(z=h, rx=90):
                crest(0, 0, 0, 8)
    else:
        table = n.startswith(('Table', 'Desk'))
        seat = n.startswith(('Chair', 'Throne', 'Pew'))
        rock = 'Stone' in n
        w = (
            216
            if 'Banquet' in n
            else 155
            if n.startswith(('Table', 'Bench', 'Pew'))
            else 116
            if table
            else 72
            if 'Throne' in n
            else 54
        )
        d, h = (89, 76) if table else (53, 44)
        if rock:
            c = stone[1]
        legs(w, d, h, c)
        boards(0, 0, h, w, d, 11, 5, ashlar if rock else oak)
        if seat:
            high = 104 if 'Throne' in n else 61 if royal else 42
            box(0, 22, h + high / 2, w, 10, high, c)
            box(0, 16, h + high / 2, w - 14, 6, high - 10, wine if royal else ashlar[0] if rock else wood)
            for s in sides:
                box(s * (w / 2 - 4), 20, h + high / 2, 8, 16, high + 5, c)
                box(s * (w / 2 - 4), 20, h + high, 11, 18, 8, gold if royal else c)
            if 'Throne' in n:
                crest(0, 9, 114, 5)
                for s in sides:
                    box(31 * s, 0, 58, 12, 56, 31, c)
                    gem(s * 29, 20, 149, 7)
        if royal or 'Padded' in n or 'Pew' in n or 'Velvet' in n:
            box(0, -4, 54, w - 8, 38, 10, wine)
            trim(0, -4, 58, w - 9, 37, 2, brass)
            for x in (-1, 1):
                for y in (-1, 1):
                    box(x * (w - 20) / 2, -4 + y * 12, 59, 3, 3, 2, gold)
        if 'Desk' in n:
            book(-26, 0, 83)
            candle(42, 22, 83)
            box(17, -14, 82, 28, 37, 2, cream)
            for j in range(5):
                box(16, -23 + j * 5, 83, 14 + j % 3 * 3, 1.5, 1, bark)
            disc(42, -7, 86, 6, 10, iron)
            rod((42, -7, 89), (51, -7, 113), 1, 3, white, 4)
        if 'Map' in n:
            box(0, 0, 82, 131, 75, 2, bone)
            for i in range(17):
                box(i * 7 - 56, 11 * sin(i * 0.46), 84, 8, 6, 2, jade)
            for s in sides:
                for i in range(5):
                    disc(i * 21 - 45, s * 24, 87, 5, 9, lake if s > 0 else wine)
        if 'Banquet' in n:
            box(0, 0, 83, w, 32, 4, wine)
            for i in range(-2, 3):
                disc(i * 39, 0, 86, 6, 3, gold, 4)


def barrel(c=wood, water=False):
    for x, y, a in circle(14, 29):
        with place(x, y, 0, rz=a):
            box(0, 0, 40, 13, 6, 80, choice(oak) if c == wood else c)
    for z in (8, 42, 73):
        hoop(0, 0, z, 32, 4, 7, iron if c == wood else brass, 14)
        hoop(0, 0, z + 3, 32, 4.6, 1.4, steel if c == wood else gold, 14)
        for x, y, a in circle(7, 34):
            box(x, y, z, 3, 3, 3, brass if c == wood else gold)
    disc(0, 0, 72 if water else 79, 29, 3, jade if water else c, 14)
    if not water:
        for x in (-18, -6, 6, 18):
            box(x, 0, 80.5, 1.2, 2 * sqrt(27**2 - x * x), 0.8, bark)
        disc(11, 5, 82, 5, 4, bone)
    else:
        for i in (-1, 1):
            box(i * 10, i * 8, 73.6, 15, 2, 0.8, ice)
    if c == wine:
        crest(0, -35, 39, 4)


def apples(count):
    for i in range(count):
        for j in range(count):
            x, y = (i - count / 2 + 0.5) * 12, (j - count / 2 + 0.5) * 12
            ball(x, y, 0, 7, 7, 7, choice([wine, red, lime]), 6)
            box(x + 2, y, 7, 5, 4, 3, leaf)


def crate(n):
    c = iron if 'Iron' in n else bark
    for s in sides:
        for j in range(4):
            box(0, s * 32, 8 + 14 * j, 63, 6, 13, choice(oak))
            box(s * 32, 0, 8 + 14 * j, 6, 65, 13, choice(oak))
        for t in sides:
            box(s * 31, t * 31, 29, 9, 9, 58, c)
            for z in (7, 51):
                box(s * 31, t * 31, z, 11, 11, 9, iron)
                box(s * 31, t * 37, z, 4, 3, 4, brass)
        beam((-29, s * 36, 6), (29, s * 36, 52), 7, c)
    boards(0, 0, 3, 66, 66, 6, 5)
    if 'Apples' in n:
        with place(z=55):
            apples(5)
    elif 'Bolts' in n:
        for i in range(22):
            x, y = randint(-23, 23), randint(-23, 23)
            rod((x, y, 6), (x, y, 65), 2, 2, honey)
            rod((x, y, 64), (x, y, 77), 4, 0.2, silver, 4)
    else:
        boards(0, 0, 56, 66, 66, 7, 6)
        trim(0, 0, 59, 68, 68, 6, c)


def storage(n):
    if 'Barrel' in n or 'Bucket' in n:
        if 'Stack' in n or 'Wine' in n:
            for x, z in [(-34, 34), (34, 34), (0, 94)] if 'Stack' in n else [(0, 40)]:
                with place(x, 40, z, rx=90):
                    barrel()
            box(0, 0, 6, 89, 75, 12, bark)
        elif 'Bucket' in n:
            with place(scale=0.57):
                barrel(water=True)
            with place(z=46, rx=90):
                hoop(0, 0, 0, 20, 4, 5, iron)
        else:
            barrel(wine if 'Powder' in n else wood, 'Water' in n)
    elif 'Crate' in n:
        crate(n)
        if 'Stack' in n:
            with place(7, 3, 60, rz=18):
                crate('Iron')
    elif 'Sack' in n:
        for x, y, z in [(-22, 0, 0), (20, 6, 0), (0, 0, 47)] if 'Stack' in n else [(0, 0, 0)]:
            ball(x, y, z + 24, 24, 25, 26, bone)
            for level in (19, 26):
                hoop(x, y, z + level, 23, 2, 3, brass if 'Stack' in n else teal, 8)
            for i in range(4):
                box(x, y - 24, z + 14 + i * 5, 4, 3, 2, cream)
            disc(x, y, z + 47, 9, 8, wood)
            rod((x, y, z + 50), (x, y, z + 58), 6, 13, cream)
    elif 'Urn' in n:
        loft([(0, 14, 14), (24, 28, 28), (42, 23, 23), (49, 10, 10), (56, 13, 13)], [red, wine, red, brass])
        hoop(0, 0, 25, 27, 3, 5, brass, 10)
        hoop(0, 0, 39, 24, 2, 3, gold, 10)
        disc(0, 0, 56, 10, 1, coal, 10)
        for u, v, a in circle(10, 26):
            gem(u, v, 32, 3.6, cream)
        for s in sides:
            with place(22 * s, 0, 42, rx=90):
                hoop(0, 0, 0, 10, 4, 4, honey)
    else:
        rich = 'Royal' in n or 'Gold' in n
        metal = 'Iron' in n
        c = wine if rich else steel if metal else wood
        band = brass if rich else iron
        for s in sides:
            box(0, s * 25, 17, 84, 5, 34, c)
            box(s * 39, 0, 17, 6, 46, 34, c)
            for z in (12, 29):
                box(s * 31, -31, z, 4, 4, 4, gold if rich else silver)
            box(s * 43, 0, 20, 5, 28, 8, band)
            with place(s * 45, 0, 15, rx=90, rz=90):
                hoop(0, 0, 0, 9, 3, 4, brass, 8)
        box(0, 0, 3, 81, 51, 6, coal)
        trim(0, 0, 32, 86, 57, 4, band)
        trim(0, 0, 6, 90, 61, 6, band)
        for s in sides:
            box(31 * s, 0, 18, 8, 60, 36, band)
        with place(0, 27, 34, rx=-105 if 'Open' in n else 0):
            for i in range(3):
                box(
                    0,
                    -27,
                    4 + i * 8,
                    85,
                    56 - i * 11,
                    8,
                    c if i != 1 else choice(oak) if not metal else silver,
                )
                for s in sides:
                    box(s * 31, -27, 4 + i * 8, 8, 59 - i * 11, 9, band)
        box(0, -31, 31, 17, 8, 19, gold)
        box(0, -36, 30, 4, 3, 9, coal)
        if 'Open' in n:
            if rich:
                box(0, 0, 31, 73, 45, 5, honey)
                for i in range(45):
                    disc(randint(-31, 31), randint(-17, 17), randint(36, 43), 5, 4, choice([gold, honey]))
        if 'Jewel' in n:
            gem(0, -36, 48, 9)
        if 'Tax' in n:
            for s in sides:
                box(s * 17, 0, 31, 5, 62, 62, brass)
            box(0, 0, 59, 28, 24, 3, gold)
        if 'Strong' in n:
            trim(0, 0, 36, 90, 61, 6, steel)


def market(n):
    if 'Cart' in n:
        cart()
        with place(-24, 0, 61, scale=0.82):
            crate('Apples')
        with place(27, 22, 61, scale=0.75):
            barrel()
    elif 'Scale' in n:
        disc(0, 0, 5, 18, 10, brass)
        disc(0, 0, 33, 4, 66, gold)
        disc(0, 0, 12, 10, 5, honey)
        gem(0, -4, 56, 5, ice)
        box(0, 0, 57, 71, 6, 6, brass)
        for s in sides:
            for t in sides:
                rod((s * 29, 0, 57), (s * 29, t * 14, 26), 1, 1, gold)
            rod((s * 29, 0, 20), (s * 29, 0, 26), 9, 16, brass)
    elif 'Sign' in n:
        base(20)
        box(-19, 0, 69, 9, 11, 119, bark)
        box(4, 0, 125, 72, 11, 11, wood)
        with place(16, 0, 40, scale=0.67):
            banner()
    else:
        w = 144 if 'Awning' in n else 180
        h = 131 if 'Awning' in n else 196
        c = (
            teal
            if 'Cobalt' in n
            else wine
            if 'Crimson' in n
            else honey
            if 'Baker' in n
            else bark
            if 'Armorer' in n
            else pine
        )
        for s in sides:
            for t in sides:
                box(s * (w / 2 - 10), t * 44, h / 2, 10, 11, h, bark)
        for s in sides:
            box(s * (w / 2 - 10), 44, h, 12, 14, 30, bark)
            gem(s * (w / 2 - 10), 44, h + 19, 7, gold)
            beam((s * (w / 2 - 10), -44, h - 59), (s * (w / 2 - 10), -12, h - 8), 7, wood)
        box(0, -23, 34, w, 56, 68, wood)
        for z in (8, 58):
            box(0, -56, z, w + 1, 6, 8, bark)
            for i in range(6):
                box(w * (i - 2.5) / 6, -60, z, 5, 3, 5, brass)
        boards(0, -21, 68, w + 8, 69, 8, 10)
        for i in range(12):
            x = (i - 5.5) * w / 12
            fabric = c if i % 2 else cream
            beam((x, -69, h - 19), (x, 60, h + 16), w / 12 - 0.2, fabric, 7)
            box(x, -68, h - 25, w / 12 - 0.3, 7, 17 if i % 2 else 22, fabric)
            box(x, -72, h - (31 if i % 2 else 34), w / 12 - 0.4, 2, 3, gold)
            box(x, -52, 32, w / 12 - 1, 4, 61, choice(oak))
        for x in (-48, 0, 48):
            with place(x, -20, 80, scale=0.8):
                if 'Armorer' in n:
                    disc(0, 0, 9, 19, 32, steel)
                    box(0, -18, 11, 30, 4, 5, coal)
                elif 'Baker' in n:
                    for i in (-1, 0, 1):
                        ball(i * 14, 0, 0, 8, 22, 9, honey)
                elif 'Cobalt' in n:
                    book(0, 0, 0)
                    book(4, 1, 11)
                else:
                    apples(4)


def food(n):
    if 'Stein' in n or 'Chalice' in n or 'Pitcher' in n:
        boards(0, 0, 2, 70, 37, 4, 5)
        trim(0, 0, 4, 70, 37, 2, brass)
        for x in (-19, 19):
            if 'Stein' in n:
                disc(x, 0, 17, 11, 26, wood)
                for z in (8, 25):
                    disc(x, 0, z, 12, 4, iron)
                disc(x, 0, 31, 11, 5, white)
                for i in (-5, 1, 6):
                    disc(x + i, -9, 30, 2, 9 + i * 0.5, cream, 6)
                with place(x + 11, 0, 17, rx=90):
                    hoop(0, 0, 0, 7, 3, 4, steel, 8)
            elif 'Pitcher' in n and x > 0:
                ball(x, 0, 18, 14, 14, 16, steel)
                disc(x, 0, 34, 8, 15, silver)
                disc(x, 0, 42, 7, 2, wine)
            else:
                disc(x, 0, 7, 9, 5, brass)
                disc(x, 0, 15, 3, 14, gold)
                rod((x, 0, 19), (x, 0, 31), 5, 12, gold)
                disc(x, 0, 31, 10, 2, wine)
                hoop(x, 0, 31, 11, 2, 2, cream, 10)
                gem(x, -9, 26, 2.7, ice)
    elif 'Apple' in n:
        rod((0, 0, 0), (0, 0, 25), 22, 30, wood, 14)
        hoop(0, 0, 24, 29, 5, 6, honey)
        for u, v, a in circle(14, 29):
            beam((u * 0.74, v * 0.74, 1), (u, v, 24), 3, brass)
        hoop(0, 0, 9, 25, 2, 3, honey, 14)
        with place(z=27):
            apples(4)
    elif 'Pie' in n:
        disc(0, 0, 8, 32, 16, honey)
        disc(0, 0, 17, 29, 4, wine)
        for u, v, a in circle(22, 30):
            with place(u, v, 17, rz=a):
                box(0, 0, 0, 8, 6, 6, bone)
        hoop(0, 0, 6, 32, 3, 7, red, 12)
        for i in range(-2, 3):
            size = 2 * sqrt(30**2 - (i * 11) ** 2)
            box(i * 11, 0, 20, 6, size, 4, bone)
            box(0, i * 11, 21, size, 6, 4, bone)
    elif 'Keg' in n:
        with place(0, 22, 22, rx=90, scale=0.55):
            barrel()
        box(0, -29, 21, 6, 16, 7, gold)
        box(0, 0, 5, 46, 41, 10, bark)
    else:
        boards(0, 0, 3, 72, 48, 6, 5)
        if 'Stew' in n:
            rod((-13, 0, 5), (-13, 0, 29), 13, 21, iron)
            disc(-13, 0, 30, 18, 3, red)
            hoop(-13, 0, 29, 21, 3, 4, steel, 6)
            beam((-18, 3, 14), (-34, 3, 48), 3, honey)
            for i in range(10):
                box(randint(-24, -3), randint(-10, 10), 32, 6, 6, 4, choice([leaf, bone, honey]))
            ball(22, 0, 15, 11, 17, 10, honey)
        elif 'Cheese' in n:
            for x in (-17, 17):
                disc(x, 0, 14, 16, 16, gold)
                disc(x, 0, 23, 16, 4, honey)
            disc(4, 0, 33, 14, 16, gold)
            for x, y, z in [(0, 2, 41), (7, -5, 41), (-20, -8, 25), (21, 4, 25)]:
                disc(x, y, z, 3, 1, brass, 6)
            for x in (-17, 17):
                disc(x, 0, 9, 16.3, 3, honey)
        elif 'Bread' in n:
            for x in (-21, 0, 21):
                ball(x, 0, 15, 11, 21, 10, honey)
                box(x, -7, 8, 21, 20, 5, brass)
                for y in (-10, 0, 10):
                    box(x, y, 24, 11, 4, 3, bone)
        else:
            for x in range(-29, 30, 10):
                ball(x, -14, 9, 7, 7, 5, leaf)
            for i in range(-2, 3):
                box(11 * i, 15, 10, 9, 10, 7, red if i % 2 else lime)
            ball(0, 0, 20, 26, 16, 14, red if 'Ham' in n else wood)
            if 'Boar' in n:
                ball(22, -6, 20, 14, 14, 12, wood)
                box(31, -13, 19, 12, 11, 7, rose)
                ball(23, -18, 23, 2, 2, 2, coal)
            elif 'Ham' in n:
                box(25, 0, 24, 25, 7, 7, bone)
            else:
                for x in (-12, 0, 12):
                    box(x, 0, 32, 8, 19, 5, gold)


def crown(x, y, z, r, fruit=False):
    for i in range(-2, 3):
        for j in range(-2, 3):
            dist = i * i + j * j
            if dist > 5:
                continue
            h = r * (1.9 - dist * 0.17) * uniform(0.81, 1.08)
            u, v = x + i * r * 0.38, y + j * r * 0.38
            box(u, v, z, r * 0.43, r * 0.43, h, choice([pine, leaf, moss[3]]))
            box(u, v, z + h * 0.47, r * 0.42, r * 0.42, r * 0.28, choice(grasses))
            if dist > 2 and r > 22:
                box(
                    u + i * r * 0.095,
                    v + j * r * 0.09,
                    z + h * 0.26,
                    r * 0.23,
                    r * 0.23,
                    r * 0.32,
                    grasses[(i + j) % 4],
                )
            if fruit and j < 0 and randint(0, 1):
                box(u, v - r * 0.22, z + h * 0.2, 7, 7, 8, red)


def plants(n):
    if 'Tree' in n:
        if 'Pine' in n or 'Cypress' in n:
            tall = 'Cypress' in n
            disc(0, 0, 112, 12, 224, bark, 7)
            if tall:
                base(29, 34)
            for i in range(12):
                r = 28 - i if tall else 69 - i * 4
                if i % 2 == 0:
                    for u, v, a in circle(7, r * 0.82):
                        rod(
                            (u, v, 58 + i * 17),
                            (u * 0.48, v * 0.48, 98 + i * 17),
                            r * 0.24,
                            1,
                            leaf if i > 5 else pine,
                            5,
                        )
                rod((0, 0, 60 + i * 17), (0, 0, 124 + i * 17), r, 4, choice([pine, leaf, moss[0]]), 8)
            return
        bent = 'Gnarled' in n
        top = (-31 if bent else 0, 0, 151)
        rod((0, 0, 0), top, 24 if bent else 17, 11, bark, 7)
        for x, y, a in circle(6, 43):
            beam((x * 0.32, y * 0.32, 25), (top[0] + x * 0.22, y * 0.22, 135), 6, wood)
            if bent:
                rod((x * 0.5 + top[0], y * 0.5, 123), (x * 1.52 + top[0], y * 1.52, 155), 8, 3, bark, 5)
            rod((0, 0, 40), (x, y, 3), 13, 4, wood, 5)
            p = (x + top[0], y, 164 + int(a) % 38)
            rod(top, p, 12, 5, wood, 6)
            crown(*p, 39, 'Apple' in n)
        crown(top[0], 0, 226, 52, 'Apple' in n)
    elif 'Trellis' in n:
        for i in range(-2, 3):
            box(i * 27, 0, 82, 6, 8, 164, wood)
            box(0, 0, 82 + i * 36, 119, 9, 6, bark)
        ivy(-51, -7, 154)
        ivy(-3, -8, 160)
        ivy(-41, -7, 87)
    elif 'FlowerBed' in n:
        box(0, 0, 9, 145, 67, 18, bark)
        trim(0, 0, 18, 153, 75, 11, ashlar[0])
        for i in range(22):
            x, y = randint(-62, 62), randint(-24, 24)
            box(x, y, 26, 6, 6, 21, leaf)
            box(x + 4, y, 31, 10, 6, 4, moss[2])
            box(x, y, 42, 5, 5, 5, gold)
            box(x, y, 37, 11, 10, 10, choice([wine, red, rose]))
    elif 'Topiary' in n:
        base(29, 35)
        disc(0, 0, 83, 7, 108, bark)
        for i in range(22):
            crown(16 * cos(i * 0.74), 16 * sin(i * 0.74), 39 + i * 5, 15)
    elif 'Boxwood' in n:
        bend = 'Bend' in n
        for i in range(10 if not bend else 9):
            x, y = (min(i, 4) * 23 - 46, max(0, i - 4) * 23 - 46) if bend else (i * 20 - 90, 0)
            box(x, y, 36, 23, 42, 72, choice(moss))
            for j in range(3):
                box(x + 5 * (j - 1), y - 20, 21 + j * 21, 11, 8, 13, moss[(i + j) % 4])
            box(x, y, 75, 23, 43, randint(12, 21), choice(grasses))
    else:
        if 'Flowering' in n:
            disc(0, 0, 17, 28, 34, wood)
            hoop(0, 0, 7, 28, 2, 4, iron, 12)
            hoop(0, 0, 29, 28, 2, 4, brass, 12)
            crown(0, 0, 57, 38, True)
        else:
            crown(0, 0, 30, 34)


def terrain(n):
    if 'Steps' in n:
        for j in range(4):
            for i in range(4):
                box(i * 40 - 60, j * 30 - 45, 6 + j * 6, 39, 30, (j + 1) * 12, choice(stone))
    elif 'Curb' in n or 'Edge' in n:
        for i in range(8):
            box(i * 25 - 87.5, 0, 11, 24, 32 if 'Curb' in n else 87, 22, choice(ashlar))
    elif 'Hay' in n:
        for x, z in [(-25, 15), (25, 15), (0, 45)]:
            box(x, 0, z, 49, 78, 30, choice(thatch))
            for i in range(5):
                box(x, -39, z - 10 + i * 5, 36 - i * 3, 2, 2, thatch[i % 4])
                box(x + i * 8 - 16, 0, z + 15, 4, 68 - i * 3, 2, thatch[i % 4])
            for s in sides:
                box(x, 21 * s, z, 50, 5, 32, wood)
    elif 'Boulder' in n:
        ball(0, 0, 27, 42, 41, 32, stone[1])
        for i in range(24):
            x, y = randint(-24, 24), randint(-24, 24)
            box(x, y, 56 - hypot(x, y) ** 2 * 0.017, 13, 14, 12, choice(moss))
    elif any(k in n for k in ('Cluster', 'Heap', 'Mound')):
        for i in range(30):
            x, y = randint(-39, 39), randint(-37, 37)
            r = 28 - hypot(x, y) * 0.31
            if i % 2:
                box(x * 1.28, y * 1.28, 5, 12, 11, 10, moss[i % 4] if 'Cluster' in n else ashlar[i % 4])
            box(
                x,
                y,
                r * 0.6,
                r * 1.6,
                r * 1.5,
                r * 1.2,
                choice(oak if 'Earth' in n else slate if 'Cluster' in n else stone + ashlar),
            )
    else:
        water = 'Moat' in n
        box(0, 0, 7, 200, 200, 14, teal if water else bark)
        for i in range(10):
            for j in range(10):
                x, y = i * 20 - 90, j * 20 - 90
                palette = grasses
                if water:
                    palette = [teal, jade, '31627c', '387795']
                elif 'Cobble' in n and abs(hypot(x + 100, y + 100) - 100 if 'Curve' in n else x) < 55:
                    palette = stone
                elif 'Mud' in n and abs(x) < 75:
                    palette = [bark] if abs(x) == 50 else oak
                box(x, y, 16, 19.8, 19.8, uniform(5, 8), choice(palette))
                if palette == grasses and (i * 3 + j * 7) % 5 == 0:
                    for k in (-1, 0, 1):
                        rod(
                            (x + k * 3, y, 18),
                            (x + k * 5, y + 2, 25 + k * 2),
                            2,
                            0.35,
                            lime if k else leaf,
                            4,
                        )
                if water and randint(0, 6) == 0:
                    box(x, y, 20, 17, 3, 1, ice)
                    box(x - 3, y + 5, 19.5, 9, 2, 1.4, '57b3cd')
                if water and (i + 3 * j) % 7 == 0:
                    box(x, y - 5, 19, 18, 4, 2, '449bb4')
