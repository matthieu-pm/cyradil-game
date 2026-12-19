from math import sin, cos, pi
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
    blue,
    boards,
    bone,
    circle,
    coal,
    cream,
    disc,
    fire,
    gem,
    glow,
    honey,
    hoop,
    place,
    rod,
    sides,
    silver,
    steel,
    thatch,
    tiles,
    trim,
    wood,
)


def masonry(width, h, d, gap=0, sill=0, top=0, arch=False, ruin=False):
    if not ruin:
        for a, b in [(-width / 2, -gap / 2), (gap / 2, width / 2)] if gap else [(-width / 2, width / 2)]:
            if b - a > 3:
                box((a + b) / 2, 0, h / 2, b - a - 2, d - 4, h - 1, coal)
        if gap:
            for lo, hi in ((0, sill), (top, h)):
                if hi > lo:
                    box(0, 0, (lo + hi) / 2, gap + 3, d - 5, hi - lo, coal)
    for j in range(h // 20):
        z = j * 20 + 10
        cut = gap / 2 if sill < z < top else 0
        if arch and z > top - gap * 0.35:
            cut = max(0, cut - (z - top + gap * 0.35) * 0.82)
        edges = [-width / 2] + list(range(-width // 2 + 20 + 20 * (j % 2), width // 2, 40)) + [width / 2]
        for a, b in zip(edges, edges[1:]):
            if ruin and z > 47 + abs(a + b) * 0.71:
                continue
            for l, r in [(a, min(b, -cut)), (max(a, cut), b)] if cut else [(a, b)]:
                if r - l > 1:
                    box(
                        (l + r) / 2,
                        0,
                        z,
                        r - l - 1.15,
                        d - uniform(0, 0.9),
                        19.1,
                        choice(ashlar if j == h // 20 - 1 else stone),
                    )
    if not ruin and h >= 180:
        for s in sides:
            for u in (-width / 2 + 13, width / 2 - 13):
                box(u, s * d / 2, h - 9, 24, 4, 16, ashlar[0])
                box(u, s * (d / 2 + 2), h - 9, 6, 3, 6, slate[1])
            box(0, s * d / 2, h - 21, width, 4, 4, slate[0])
    if gap:
        for s in sides:
            for z in range(sill + 10, top, 20):
                offset = max(0, z - top + gap * 0.35) * 0.82 if arch else 0
                box(s * (gap / 2 + 7 - offset), 0, z, 15, d + 5, 19, choice(ashlar))
        if arch:
            box(0, 0, top + 7, 24, d + 9, 26, brass)
            gem(0, -d / 2 - 6, top + 7, 6)


def ivy(x, y, z):
    for j in range(6):
        u = x + j * 10
        for i in range(randint(3, 10)):
            u += randint(-5, 5)
            box(u, y - randint(0, 5), z - i * 9, randint(10, 18), 8, 12, choice(moss))


def timber(n):
    h = 300 if 'Tall' in n else 200
    if 'Arch' not in n:
        box(0, 0, h / 2, 188, 12, h, bone)
    for s in sides:
        box(s * 93, 0, h / 2, 14, 20, h, bark)
        if 'Arch' in n:
            beam((s * 90, 0, 146), (s * 49, 0, 192), 10, wood)
            box(s * 92, 0, 24, 16, 24, 48, stone[0])
        else:
            beam((s * 88, -8, 18), (s * 16, -8, 91), 11, bark)
            beam((s * 90, -8, h - 12), (0, -8, 100), 10, bark)
    for z in [h - 7] if 'Arch' in n else [8, 99, h - 7]:
        box(0, 0, z, 200, 23, 14, bark)
        for s in sides:
            box(s * 90, -12, z, 16, 4, 19, iron)
            box(s * 90, -15, z, 6, 3, 6, brass)
    if 'Sloped' in n:
        for i in range(-9, 10):
            height = 100 - abs(i) * 10
            box(i * 10, 0, h + height / 2, 10, 14, height, bone)
        for s in sides:
            beam((0, 0, 300), (s * 98, 0, 198), 13, bark, 22)
    if 'Window' in n:
        box(0, -15, 125, 94, 12, 106, coal)
        for s in sides:
            for t in sides:
                box(s * 19, -22, 125 + t * 21, 34, 4, 36, glow if t > 0 else brass)
            box(s * 59, -21, 125, 27, 10, 102, teal)
            box(0, -22, 125 + s * 50, 110, 24, 9, wood)


def wall(n):
    if 'Timber' in n:
        timber(n)
        if 'Corner' in n:
            with place(-90, 90, rz=90):
                timber(n)
        return
    h = 300 if 'Tall' in n else 100 if 'Half' in n else 200
    arch = 'Arch' in n or 'Dungeon' in n
    window = 'Window' in n or 'Glass' in n
    gap = (
        (156 if 'Wide' in n else 140 if 'Gatehouse' in n else 120)
        if arch
        else 60
        if window
        else 14
        if 'Arrowslit' in n
        else 0
    )
    sill = 0 if arch else 80
    top = h - 20 if arch else h - 40
    masonry(200, h, 20, gap, sill, top, arch or window, 'Ruined' in n)
    if 'Gatehouse' in n:
        for s in sides:
            for j in range(9):
                box(s * 85, -11, 10 + j * 20, 30, 22, 19, choice(ashlar))
        box(0, -12, 193, 200, 24, 14, slate[0])
    if 'Dungeon' in n or window:
        for x in range(-gap // 2 + 10, gap // 2, 20):
            box(x, 0, (sill + top) / 2, 5, 6, top - sill, iron)
        for z in range(sill + 30, top, 50):
            box(0, -4, z, gap, 5, 5, iron)
        if 'Glass' in n:
            for i in range(6):
                for j in range(8):
                    box(i * 10 - 25, 2, 85 + j * 10, 10, 2, 10, [teal, blue, jade, wine][(i + j) % 4])
            crest(0, -8, 119, 6)
    if 'Corner' in n or 'Cross' in n or 'Junction' in n:
        with place(-90 if 'Corner' in n else 0, 0 if 'Cross' in n else 90, rz=90):
            masonry(200 if 'Cross' in n else 180, h, 19)
    if 'Mossy' in n:
        ivy(-95, -12, 110)
        ivy(10, -12, 191)
    if 'Buttress' in n:
        for j in range(10):
            box(0, -14, 10 + j * 20, 54 - j * 2, 50 - j * 3, 19.5, choice(ashlar))
    if 'Murder' in n:
        for x in range(-75, 100, 50):
            box(x, -12, 135, 13, 6, 54, coal)
            box(x, -14, 144, 31, 5, 9, coal)
    if 'Paneling' in n:
        for i in range(10):
            box(-90 + i * 20, -14, 50, 19, 11, 100, choice(oak))
        for z in (8, 96):
            box(0, -20, z, 200, 9, 10, brass)
    if 'Tapestry' in n:
        with place(0, -18, 31, scale=1.2):
            banner()
    if 'Hearth' in n:
        box(0, -13, 42, 110, 8, 84, coal)
        for s in sides:
            box(s * 60, -17, 44, 18, 24, 88, ashlar[0])
        box(0, -19, 90, 155, 32, 14, ashlar[1])
        fire(0, -26, 5, 28)
        crest(0, -14, 140, 6)


def rail(n):
    if 'Palisade' in n or 'Hoarding' in n:
        for i in range(12):
            x = (i - 5.5) * 16.66
            h = 115 if 'Hoarding' in n else randint(163, 180)
            box(x, 0, h / 2, 16, 21, h, choice(oak))
            rod((x, 0, h), (x, 0, h + 20), 10, 2, honey, 5)
        for z in (29, 98):
            box(0, -14, z, 200, 11, 13, wood)
            for x in range(-90, 100, 30):
                box(x, -20, z, 5, 3, 5, iron)
        if 'Hoarding' in n:
            for i in range(5):
                box(0, 27 - i * 14, 139 - i * 6, 200, 17, 9, choice(tiles))
        return
    if 'Battlement' in n:
        masonry(200, 80, 30)
        box(0, 0, 9, 200, 34, 13, slate[1])
        box(0, 0, 69, 200, 34, 6, slate[0])
        box(0, 0, 78, 200, 39, 9, ashlar[1])
        for x in (-75, 0, 75):
            if 'Arrowslit' in n:
                for s in sides:
                    box(x + s * 15, 0, 105, 20, 32, 50, choice(stone))
            else:
                box(x, 0, 100, 46, 32, 40, choice(stone))
            box(x, 0, 135 if 'Arrowslit' in n else 119, 50, 40, 10, ashlar[0])
            if 'Machicolation' in n:
                for i in range(3):
                    box(x, -18 - i * 5, 45 + i * 12, 32, 16 + i * 10, 12, ashlar[1])
        return
    c = wood if 'Oak' in n else ashlar[0]
    for z in (11, 90):
        box(0, 0, z, 200, 30, 20, c)
        box(0, 0, z - 6, 200, 31, 4, bark if c == wood else slate[2])
    for i in range(-4, 5):
        x = i * 22
        box(x, 0, 50, 11, 15, 62, bark if c == wood else stone[1])
        for z in (25, 74):
            box(x, 0, z, 16, 20, 13, c)
        if 'Balcony' in n and i % 2 == 0:
            beam((x, 0, 4), (x, 65, 41), 17, stone[1])
    if 'Balcony' in n:
        box(0, 43, 42, 200, 100, 12, stone[2])


def floor(n):
    if 'Oak' in n or 'Coffer' in n:
        boards(0, 0, 10, 200, 200, 16, 10)
        for s in sides:
            box(0, s * 78, 10, 200, 16, 20, bark)
        if 'Coffer' in n:
            for w in (185, 110, 70):
                trim(0, 0, 19, w, w, 4, brass)
        return
    box(0, 0, 7, 200, 200, 14, slate[0])
    count = 10 if 'Cobble' in n else 5
    size = 200 / count
    for i in range(count):
        for j in range(count):
            x, y = (i + 0.5) * size - 100, (j + 0.5) * size - 100
            c = choice(stone if count == 5 else slate + stone)
            if 'Mossy' in n and i + j < 4:
                c = choice(moss)
            if 'Tile' in n:
                c = (teal, ashlar[0])[(i + j) % 2]
            box(x, y, 16, size - 1, size - 1, 8, c)
    if 'Grate' in n:
        box(0, 0, 20, 120, 120, 2, coal)
        for i in range(-3, 4):
            box(i * 18, 0, 22, 6, 120, 4, steel)
            box(0, i * 18, 23, 120, 5, 4, iron)
    if 'Ribbed' in n:
        for s in sides:
            beam((-95, 95 * s, 18), (95, -95 * s, 18), 10, ashlar[1])
    if 'Cracked' in n:
        p = (-90, -96, 20)
        for j in range(10):
            q = (-68 + j * 15 + randint(-12, 12), -77 + j * 19, 20)
            beam(p, q, 3, coal)
            p = q
    if 'Carpet' in n or 'Tile' in n:
        carpet = 'Carpet' in n
        if carpet:
            box(0, 0, 21, 106, 200, 2, wine)
        trim(0, 0, 22, 99 if carpet else 190, 196, 3, gold)
        with place(0, 0, 22, rx=-90):
            crest(0, 0, 0, 8)


def roof(n):
    straw = 'Thatch' in n
    if 'Gable' in n:
        for i in range(-9, 10):
            h = 100 - abs(i) * 10
            box(i * 10, 0, h / 2, 10, 15, h, bone)
        for s in sides:
            beam((s * 96, 0, 4), (0, 0, 103), 11, honey, 28)
        box(0, 0, 50, 10, 22, 100, bark)
        return
    ridge = 'Ridge' in n
    for s in sides if ridge else [1]:
        for j in range(4 if ridge else 10):
            span = 200 - j * 18 if 'Hip' in n else 200
            count = (12 if straw else 6) + j % 2
            box(
                0,
                s * ((j - 3.5) * 10 if ridge else j * 20 - 90),
                j * 11 + 3,
                span - 2,
                11 if ridge else 21,
                6,
                bark if straw else coal,
            )
            for i in range(count):
                x = (i + 0.5) * span / count - span / 2
                box(
                    x,
                    s * ((j - 3.5) * 10 if ridge else j * 20 - 90),
                    j * 11 + 6,
                    span / count - 0.4,
                    12 if ridge else 22,
                    12,
                    choice(thatch if straw else tiles),
                )
        for x in (-95, 95):
            if 'Hip' not in n:
                beam(
                    (x, -s * (36 if ridge else 93), 1),
                    (x, s * (0 if ridge else 92), 39 if ridge else 104),
                    9,
                    bark,
                )
    if 'Dormer' in n:
        box(0, -31, 65, 65, 67, 65, bark)
        for s in sides:
            box(s * 12, -66, 72, 19, 4, 32, glow)
            beam((s * 39, -68, 90), (0, -68, 120), 9, steel, 47)
    if ridge:
        box(0, 0, 46, 200, 15, 11, steel)
        for i in (-84, 0, 84):
            gem(i, 0, 54, 6, gold)


def architecture(n):
    if n.startswith('Wall'):
        wall(n)
    elif n.startswith(('Railing', 'Balcony', 'Palisade', 'Battlement')):
        rail(n)
        if 'Corner' in n or 'Turn' in n:
            with place(-83, 83, rz=90):
                rail(n)
    elif n.startswith(('Floor', 'Ceiling')):
        floor(n)
    elif n.startswith('Roof'):
        roof(n)
    elif n.startswith(('Pillar', 'Chimney')):
        base(29)
        count = 5 if 'Broken' in n else 11 if 'Chimney' in n else 8
        for j in range(count):
            z = j * 20 + 30
            if 'Round' in n or 'Royal' in n:
                disc(0, 0, z, 20, 19.5, choice(ashlar if 'Royal' in n else stone))
                if 'Royal' in n and j % 3 == 0:
                    disc(0, 0, z, 23, 4, gold)
            else:
                box(0, 0, z, 39, 39, 19.6, choice(oak if 'Oak' in n else stone))
        for z in (28, 15 + count * 20):
            if 'Round' in n or 'Royal' in n:
                disc(0, 0, z, 23, 7, brass if 'Royal' in n else slate[2])
            else:
                box(0, 0, z, 44, 44, 8, iron if 'Oak' in n else slate[1])
                for s in sides:
                    box(0, s * 22, z, 5, 3, 5, brass)
        if 'Broken' in n:
            ivy(-23, -19, 87)
            box(10, 3, 126, 17, 27, 16, stone[1])
        else:
            box(0, 0, 25 + 20 * count, 48, 48, 10, brass if 'Royal' in n else slate[0])
            box(0, 0, 35 + 20 * count, 58, 58, 10, wood if 'Oak' in n else ashlar[0])
            if 'Chimney' in n:
                box(0, 0, 41 + 20 * count, 35, 35, 3, coal)
    elif n.startswith('Tower'):
        spire = 'Spire' in n
        for j in range(12 if spire else 5 if 'Parapet' in n else 10):
            r = 92 - j * 7 if spire else 88
            z = 10 + 20 * j
            disc(0, 0, z, r + 3 if spire else 96, 19.96, coal if spire else slate[0], 32)
            with place(rz=11.25 * (j % 2)):
                for x, y, a in circle(16, r):
                    with place(x, y, z, rz=a):
                        box(0, 0, 0, r * 0.39, 13 if spire else 20, 19, choice(tiles if spire else stone))
            if spire:
                disc(0, 0, z - 8, r + 8, 4, tiles[0], 16)
            elif j in (0, 4, 9):
                disc(0, 0, z + 5, 100, 10, ashlar[1], 32)
                disc(0, 0, z - 2, 99, 4, slate[1], 32)
        if spire:
            gem(0, 0, 246, 11, gold)
        elif 'Parapet' in n:
            for x, y, a in circle(8, 84):
                with place(x, y, 120, rz=a):
                    box(0, 0, 0, 36, 28, 40, ashlar[1])
                    box(0, 0, 16, 40, 31, 8, ashlar[0])
        elif 'Base' in n:
            disc(0, 0, 12, 99.6, 24, slate[2], 32)
        else:
            for x, y, a in circle(8, 97):
                with place(x, y, 128, rz=a):
                    box(0, 0, 12, 10, 7, 53, coal)
                    for s in sides:
                        box(0, 0, 12 + s * 28, 22, 9, 7, ashlar[0])
    elif 'Spiral' in n:
        disc(0, 0, 100, 22, 200, stone[1])
        for i in range(16):
            with place(rz=i * 22.5):
                box(55, 0, i * 12 + 6, 78, 30, 12, choice(ashlar))
                box(54, -13, i * 12 + 10, 77, 5, 4, slate[2])
    elif 'Landing' in n or 'Rampart' in n or 'Bridge' in n:
        h = 80 if 'Oak' in n else 120 if 'Bridge' in n else 200
        with place(z=h - 20):
            floor('Oak' if 'Oak' in n else 'Stone')
        for s in sides:
            if 'StoneArch' in n:
                with place(0, s * 84):
                    masonry(200, 100, 25, 120, 0, 80, True)
            else:
                for t in sides:
                    for z in (10, h - 38):
                        box(s * 80, t * 80, z, 36, 36, 16, iron if 'Oak' in n else ashlar[1])
                    box(s * 80, t * 80, (h - 20) / 2, 28, 28, h - 20, wood if 'Oak' in n else stone[0])
                box(0, s * 80, h - 23, 200, 25, 16, bark if 'Oak' in n else ashlar[0])
    else:
        short = 'Short' in n
        w = 200 if short or 'Wide' in n else 100
        for j in range(6 if short else 10):
            y = j * 20 - (50 if short else 90)
            z = (j + 1) * (15 if short else 20)
            if 'Oak' in n:
                box(0, y, z - 6, w, 21, 12, choice(oak))
            else:
                box(0, y, z / 2, w, 20, z, choice(stone))
                box(0, y, z - 3, w, 21, 6, ashlar[0])
            if 'Wide' in n:
                box(0, y - 1, z - 8, 90, 22, 20, wine)
                for s in sides:
                    box(s * 42, y - 1, z - 7, 5, 23, 20, gold)
        if 'Oak' in n:
            for s in sides:
                beam((s * 38, -96, 0), (s * 38, 92, 181), 13, bark)


def gate(n):
    if 'Secret' in n:
        masonry(120, 200, 25)
        gem(24, -14, 99, 4, brass)
        return
    if 'Trapdoor' in n:
        trim(0, 0, 9, 100, 100, 18, bark)
        with place(0, 32, 12, rx=-67 if 'Open' in n else 0):
            for i in range(-3, 4):
                box(i * 9, -32, 0, 8, 64, 8, choice(oak))
            for s in sides:
                box(s * 23, -32, 4, 6, 63, 4, iron)
                for y in (-10, -52):
                    box(s * 23, y, 7, 4, 4, 3, silver)
            box(0, -54, 7, 12, 5, 7, brass)
            hoop(0, -47, 10, 8, 3, 4, gold, 8)
        return
    draw = 'Drawbridge' in n
    w = 120 if n.startswith(('Cell', 'Door')) and 'Double' not in n else 200
    h = 300 if 'KeepDouble' in n else 200
    gap = w - 36
    if 'Palisade' not in n and 'Tavern' not in n:
        masonry(w, h, 26, gap, 0, h - 20, 'Arch' in n)
    if 'Portcullis' in n or 'Cell' in n:
        start = 100 if 'Raised' in n else 0
        for x in range(-gap // 2 + 7, gap // 2, 16):
            box(x, 0, (start + 180) / 2, 7, 9, 180 - start, steel)
            rod((x, 0, start + 15), (x, 0, start), 7, 0.3, silver, 4)
        for z in range(start + 28, 180, 40):
            box(0, -6, z, gap, 7, 10, iron)
            for x in range(-gap // 2 + 7, gap // 2, 16):
                box(x, -10, z, 4, 3, 4, brass)
        return
    royal = 'Royal' in n
    metal = brass if royal else iron
    with place(-gap / 2, 0, 0, rz=-85 if 'StuddedOpen' in n else 0, rx=90 if n == 'DrawbridgeOpen' else 0):
        top = h - 20
        for i in range(10):
            x = gap * (i + 0.5) / 10
            box(x, 0, top / 2, gap / 10 - 0.9, 12, top, choice(slate if 'Iron' in n else oak))
        for z in (22, top * 0.51, top - 22):
            box(gap / 2, -8, z, gap, 6, 12, metal)
            for i in range(6):
                box(gap * (i + 0.5) / 6, -12, z, 4, 4, 5, gold if royal else silver)
            for side in sides:
                u = gap / 2 + side * (gap / 2 - 6)
                box(u, -9, z, 10, 11, 21, metal)
                box(u, -15, z, 5, 3, 6, gold if royal else brass)
        if 'Double' in n or royal:
            for i in (0, 0.5, 1):
                box(gap * i, -9, top / 2, 6, 8, top, metal)
            for s in sides:
                box(gap / 2 + s * 11, -15, top / 2, 7, 7, 28, gold)
                if royal or 'Keep' in n:
                    box(gap / 2 + s * 38, -10, top * 0.73, 44, 7, 51, teal)
                    crest(gap / 2 + s * 38, -16, top * 0.73, 5)
        elif not draw:
            box(gap * 0.77, -11, 94, 12, 12, 22, brass)
            with place(gap * 0.77, -19, 89, rx=90):
                hoop(0, 0, 0, 8, 3, 4, gold, 8)
    if 'KeepArch' in n:
        for j in range(-4, 5):
            box(j * 16, -15, 153 - abs(j) * 4, 15, 7, 17, ashlar[0])
        crest(0, -16, 115, 6)
    if draw:
        for s in sides:
            for j in range(20):
                box(s * 78, -15 - j * (8 if 'Open' in n else 0), 170 - j * 8, 6 + j % 2 * 4, 11, 9, steel)


def wheel(x, y, z, r):
    with place(x, y, z, ry=90):
        hoop(0, 0, 0, r - 4, 9, 11, bark)
        hoop(0, 0, 0, r, 3, 12, iron)
        for u, v, a in circle(8, r):
            beam((0, 0, 0), (u, v, 0), 5, wood)
        disc(0, 0, 0, r * 0.26, 18, brass)
        disc(0, 0, 0, r * 0.15, 22, steel, 8)


def cart(w=120, d=150):
    boards(0, 0, 54, w, d, 13, 7)
    for s in sides:
        box(0, s * d * 0.32, 34, w + 10, 13, 16, bark)
        for t in sides:
            wheel(s * (w / 2 + 6), t * d * 0.32, 30, 30)
        box(s * w * 0.34, -d * 0.54, 47, 10, d * 0.86, 12, bark)


def forge():
    base(70, 26)
    for j in range(8):
        box(0, 29, 39 + j * 26, 114 - j * 8, 55, 25, choice(stone))
    for s in sides:
        box(s * 55, -18, 53, 24, 71, 55, slate[1])
    for z in (78, 184, 231):
        box(0, 29, z, 137 - z * 0.29, 60, 8, slate[1])
    box(0, -18, 33, 90, 68, 14, coal)
    for x in range(-36, 37, 12):
        box(x, -38, 43, 5, 36, 6, steel)
    fire(0, -23, 41, 26)
    box(0, 16, 243, 79, 71, 14, ashlar[0])
    box(0, 15, 250, 51, 44, 2, coal)


def structures(n):
    if 'Archery' in n:
        for s in sides:
            beam((s * 34, 0, 0), (s * 18, 0, 110), 10, bark)
        box(0, 0, 31, 67, 8, 8, wood)
        beam((0, 42, 0), (0, 0, 102), 10, wood)
        for i, c in enumerate([wood, cream, wine, bone, teal, gold]):
            rod((0, -i * 3, 94), (0, -i * 3 - 5, 94), 44 - i * 7, 44 - i * 7, c, 16)
    elif 'Ladder' in n:
        for s in sides:
            box(s * 28, 0, 155, 9, 12, 310, bark)
            box(s * 28, 10, 310, 11, 33, 13, iron)
            box(s * 28, 24, 298, 11, 9, 22, steel)
        for j in range(12):
            box(0, 0, 15 + 25 * j, 55, 8, 9, choice(oak))
            for s in sides:
                box(s * 28, 0, 15 + 25 * j, 11, 14, 7, brass if j % 3 == 0 else iron)
    elif 'Gallows' in n or 'Pillory' in n:
        stocks = 'Pillory' in n
        h = 137 if stocks else 245
        boards(0, 0, 13, 150, 95, 26, 10)
        for s in sides:
            box(56 * s, 0, h / 2, 15, 18, h, bark)
            for z in (35, h - 13):
                box(56 * s, 0, z, 18, 23, 15, iron)
                box(56 * s, -12, z, 6, 4, 6, brass)
        box(0, 0, h - 12, 144, 20, 20, wood)
        if stocks:
            box(0, 0, 99, 116, 14, 36, wood)
            for x in (-34, 0, 34):
                rod((x, 0, 99), (x, -9, 99), 8 if x else 14, 8 if x else 14, coal, 10)
        else:
            box(0, 0, 206, 3, 3, 41, honey)
            with place(0, 0, 169, rx=90):
                hoop(0, 0, 0, 17, 4, 4, honey)
            for j in range(3):
                box(0, -50 - j * 11, 24 - j * 9, 55, 15, 7, wood)
    elif 'Shrine' in n:
        base(62, 59)
        box(0, 0, 114, 42, 48, 110, stone[0])
        for s in sides:
            box(s * 25, 0, 163, 26, 42, 43, ashlar[1])
            beam((s * 31, -8, 158), (s * 6, -37, 139), 18, ashlar[0])
        disc(0, 0, 200, 24, 47, ashlar[1], 8)
        disc(0, 0, 217, 26, 6, slate[2], 8)
        box(0, -22, 199, 6, 7, 31, ashlar[0])
        box(0, -23, 201, 35, 6, 6, slate[0])
        box(0, -39, 112, 11, 7, 108, silver)
        box(0, -39, 132, 51, 8, 7, brass)
        crest(0, -58, 30, 5)
    elif 'Mantlet' in n or 'SiegeTower' in n:
        tower = 'Tower' in n
        h = 330 if tower else 168
        d = 146 if tower else 52
        for s in sides:
            wheel(s * 74, 0, 24, 24)
            box(s * 59, 0, h / 2 + 23, 15, d, h, bark)
            for z in range(54, h, 85):
                beam((s * 62, -d / 2 - 9, z), (0, -d / 2 - 9, z + 72), 9, wood)
        for i in range(11):
            box(i * 12 - 60, -d / 2, h / 2 + 23, 11, 12, h, choice(oak))
        for z in range(35, h + 20, 77):
            box(0, -d / 2 - 8, z, 136, 9, 12, iron)
        if tower:
            boards(0, 0, h + 25, 157, 160, 12, 9)
            for i in range(-2, 3):
                box(33 * i, -71, h + 46, 21, 17, 37, wood)
        with place(0, -d / 2 - 16, h - 100, scale=0.77):
            banner(wine)
    elif 'Forge' in n:
        forge()
    elif 'Windmill' in n:
        for j in range(14):
            disc(0, 0, j * 20 + 10, 81 - 2 * j, 19.5, choice(stone))
        with place(z=279, scale=0.59):
            architecture('TowerTurretSpire')
        box(0, -74, 54, 49, 11, 108, bark)
        for i in range(4):
            with place(0, -84, 246, ry=24 + i * 90):
                box(0, 0, 72, 8, 10, 145, bark)
                for j in range(9):
                    box(15, 0, 42 + j * 12, 32, 5, 11, bone)
        rod((0, -54, 246), (0, -99, 246), 16, 10, brass)
    elif n.startswith(('Stable', 'Water', 'Well', 'Battering')):
        if 'Water' in n:
            box(0, 1, 92, 176, 139, 184, bone)
            for x in (-48, 48):
                box(x, -73, 101, 58, 9, 65, bark)
                for s in sides:
                    for t in sides:
                        box(x + 12 * s, -79, 101 + 13 * t, 20, 6, 21, glow)
            box(0, -75, 36, 187, 12, 56, stone[1])
            for s in sides:
                box(0, -76, 102 + 65 * s, 192, 15, 12, bark)
            box(0, -76, 99, 13, 16, 134, bark)
            box(120, 0, 5, 71, 179, 10, jade)
        if 'Battering' in n:
            cart(130, 192)
            rod((0, 109, 91), (0, -117, 91), 21, 21, bark, 10)
            rod((0, -106, 91), (0, -139, 91), 26, 23, steel, 10)
            for y in (-60, 60):
                box(0, y, 126, 6, 6, 71, iron)
        elif 'Well' in n:
            for j in range(4):
                hoop(0, 0, j * 17 + 9, 62, 20, 16, choice(stone))
            disc(0, 0, 27, 60, 8, teal)
            box(0, 0, 122, 175, 12, 12, wood)
            box(0, 0, 86, 3, 3, 72, brass)
            disc(0, 0, 63, 16, 23, wood)
            for z in (54, 72):
                disc(0, 0, z, 17, 4, iron)
            for x in range(-12, 13, 4):
                rod((x, 0, 122), (x + 3, 0, 122), 10, 10, honey, 8)
        else:
            if 'Water' not in n:
                timber('WallTimberArch')
            box(0, 77, 88, 198, 12, 176, bone)
            for s in sides:
                box(s * 93, 0, 64, 12, 155, 128, wood)
            if 'Water' in n:
                wheel(118, 0, 81, 78)
                for y, z, a in circle(12, 75):
                    with place(119, y, 81 + z, rx=a):
                        box(0, 0, 0, 44, 9, 27, wood)
            else:
                box(0, -70, 43, 156, 15, 86, wood)
                beam((-70, -80, 10), (70, -80, 74), 10, bark)
        for s in sides:
            for t in sides:
                box(s * 78, t * 72, 87, 11, 12, 174, bark)
            for i in range(9):
                for j in range(6):
                    box(
                        s * (i * 12 + 6),
                        j * 36 - 90,
                        244 - i * 9,
                        13,
                        35,
                        12,
                        choice(thatch if 'Stable' in n else tiles),
                    )
            beam((s * 106, -106, 164), (0, -106, 247), 13, bark)
    else:
        cart()
        if 'Supply' in n:
            for s in sides:
                box(s * 56, 0, 85, 11, 142, 58, wood)
            for j in range(-7, 8):
                a = j * pi / 14
                box(60 * sin(a), 0, 110 + 55 * cos(a), 15, 155, 15, bone if j % 2 else cream)
        elif 'Powder' in n:
            for x, y in [(-26, 12), (26, 16), (0, -37)]:
                disc(x, y, 89, 25, 62, wine)
                for z in (67, 107):
                    disc(x, y, z, 27, 6, iron)
                disc(x, y, 124, 5, 9, honey)
        elif 'Cannon' in n:
            for s in sides:
                box(s * 38, 0, 76, 15, 88, 50, wood)
            for y, r, c in [
                (57, 35, steel),
                (30, 38, iron),
                (13, 35, steel),
                (-66, 37, iron),
                (-80, 25, coal),
            ]:
                rod((0, y, 108), (0, y - (20 if y > 14 else 82 if y == 13 else 16), 108), r, r, c, 12)
        else:
            high = 'Trebuchet' in n
            h = 195 if high else 121
            for s in sides:
                for t in sides:
                    beam((s * 41, t * 66, 55), (s * 41, 0, h), 14, bark)
            box(0, 0, h, 121, 15, 15, iron)
            beam((0, -80, h - 49), (0, 103, h + 97), 14, wood)
            if high:
                box(0, -80, h - 49, 65, 41, 64, stone[1])
                beam((0, 103, h + 97), (0, 132, h + 44), 4, brass)
                ball(0, 132, h + 37, 16, 16, 15, slate[1])
            else:
                disc(0, 103, h + 97, 25, 12, wood)
                ball(0, 103, h + 114, 18, 19, 18, stone[1])
