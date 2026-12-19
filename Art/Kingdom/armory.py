from random import randint
from blocks import crest, iron, wine, gold, teal, stone, slate, brass
from kit import (
    box,
    ball,
    banner,
    bark,
    base,
    beam,
    boards,
    bone,
    borrow,
    circle,
    coal,
    cream,
    disc,
    fire,
    gem,
    glow,
    honey,
    hoop,
    ice,
    lake,
    lilac,
    place,
    red,
    rod,
    sides,
    silver,
    steel,
    white,
    wood,
)
from village_props import barrel
from keep import gate, wheel


def weapon(kind, strung=True):
    if kind == 'Bows':
        borrow('Weapon4')
        if strung:
            rod((0, 10, -56), (0, 10, 56), 0.35, 0.35, cream)
    elif kind == 'Crossbows':
        box(0, -12, 0, 6, 66, 8, wood)
        for s in sides:
            beam((0, -39, 0), (s * 29, -24, 0), 4, brass)
            rod((s * 29, -24, 0), (0, 1, 1), 0.6, 0.6, cream)
        for y in (11, -4, -34):
            box(0, y, 0, 8, 4, 10, iron)
            box(0, y, 5, 4, 3, 2, gold)
        rod((0, 0, 5), (0, -51, 5), 1, 1, honey)
        rod((0, -47, 5), (0, -58, 5), 4, 0.2, silver, 4)
    elif kind == 'Blades':
        borrow('Weapon1')
    elif kind in ('Lances', 'Polearms'):
        rod((0, 0, -75), (0, 0, 68), 2.6, 2.6, wood)
        for z in (-73, -14, -8, 8, 14, 54, 60):
            disc(0, 0, z, 3.8, 5, gold)
        rod((0, 0, 65), (0, 0, 93), 7, 0.3, silver, 4)
        if kind == 'Lances':
            for j in range(5):
                box(14, j, 55 - j * 4, 28 - j * 2, 3, 4, wine if j != 3 else gold)
        else:
            for s in sides:
                rod((0, 0, 61), (10 * s, 0, 73), 4, 0.4, steel, 4)
    else:
        rod((0, 0, -26), (0, 0, 49), 3, 3, wood)
        for z in (-22, 7, 33):
            disc(0, 0, z, 4, 4, brass)
        gem(0, -5, 43, 4, gold)
        disc(0, 0, -13, 3.8, 14, bark)
        if kind == 'Axes':
            for s in sides:
                rod((0, 0, 43), (16 * s, 0, 43), 5, 12, steel, 4)
                rod((16 * s, 0, 43), (19 * s, 0, 43), 12, 11, silver, 4)
        elif kind == 'Hammer':
            box(0, 0, 41, 28, 13, 16, steel)
            box(0, 0, 41, 7, 15, 17, brass)
        else:
            ball(0, 0, 45, 11, 11, 12, steel)
            for x, y, a in circle(6, 16):
                rod((0, 0, 45), (x, y, 45), 5, 0.3, silver, 4)


def rack():
    for s in sides:
        box(54 * s, 0, 59, 11, 14, 118, bark)
        box(s * 54, 0, 6, 21, 49, 12, wood)
        box(s * 54, 0, 111, 12, 16, 7, brass)
        for t in sides:
            box(s * 54, t * 18, 12, 6, 5, 4, steel)
            beam((s * 54, t * 19, 11), (s * 54, 0, 34), 6, wood)
        box(s * 54, 0, 91, 13, 16, 19, iron)
        box(s * 54, -9, 91, 6, 4, 6, gold)
    for z in (21, 89):
        box(0, 0, z, 107, 14, 13, wood)
        for s in sides:
            box(s * 45, -8, z, 6, 3, 6, gold)


def weapons(n):
    if 'Anvil' in n:
        disc(0, 0, 29, 35, 58, wood, 9)
        for z in (9, 48):
            disc(0, 0, z, 37, 8, iron, 9)
        box(0, 0, 60, 44, 37, 6, steel)
        box(0, 0, 69, 32, 28, 22, iron)
        box(0, 0, 90, 60, 35, 3, silver)
        box(0, 0, 84, 59, 34, 13, steel)
        rod((-29, 0, 82), (-54, 0, 90), 10, 1, silver, 6)
        with place(0, 0, 101, ry=88, scale=0.65):
            weapon('Hammer')
        return
    rack()
    kind = n.removeprefix('WeaponRack')
    if kind == 'Crossbows':
        for z in (36, 72, 108):
            with place(-12, -19, z, ry=90, rz=90):
                weapon(kind)
    else:
        for i in range(-1, 2):
            with place(
                i * 32,
                -17,
                78 if kind in ('Lances', 'Polearms', 'Bows') else 49,
                rz=90 if kind == 'Bows' else 0,
            ):
                weapon(kind)


def armor(n):
    if 'Shield' in n:
        rack()
        for s in sides:
            with place(s * 24, -16, 61):
                if 'Round' in n:
                    for x, z, a in circle(8, 19):
                        box(x, -7, z, 3, 4, 3, gold)
                    gem(0, -13, 0, 4, ice)
                    for j, c in enumerate([steel, wood, brass, iron]):
                        rod((0, -j * 3, 0), (0, -j * 3 - 4, 0), [26, 22, 12, 8][j], [26, 22, 12, 8][j], c, 12)
                else:
                    for i in range(-4, 5):
                        box(
                            i * 5,
                            0,
                            abs(i) * 3,
                            5,
                            8,
                            79 - abs(i) * 6,
                            brass if abs(i) == 4 else wine if s == 1 else teal,
                        )
                    crest(0, -5, 9, 4)
                    for x in (-17, 17):
                        for z in (-11, 34):
                            box(x, -5, z, 4, 3, 4, gold)
                    box(0, -4, 39, 45, 4, 4, brass)
        return
    if 'Arrow' in n:
        barrel()
        for i in range(18):
            x, y, z = randint(-18, 18), randint(-18, 18), randint(95, 124)
            rod((x, y, 77), (x, y, z), 1, 1, bone)
            box(x, y, z, 4, 3, 11, red if i % 2 else cream)
        return
    helm = 'Helm' in n
    base(28, 14)
    box(0, 0, 64, 12, 13, 116, bark)
    for z in (18, 26, 66):
        box(0, 0, z, 17, 17, 5, brass)
    for s in sides:
        beam((s * 19, 0, 12), (0, 0, 37), 6, wood)
    if not helm:
        box(0, 0, 107, 94 if 'Dummy' in n else 55, 12, 12, wood)
        with place(z=-32):
            borrow('Tunic' + ('270' if 'Royal' in n else '120' if 'Chain' in n else '210'))
            borrow('Belt0')
            for s in sides:
                with place(s * 18, 0, 140):
                    borrow('Sleeve2', mirror=s < 0)
        if 'Dummy' in n:
            box(0, -14, 91, 31, 5, 32, wine)
            crest(0, -18, 91, 3)
    with place(z=-72 if helm else -33):
        if 'Royal' in n:
            borrow('Hood28')
            disc(0, 0, 161, 15, 27, steel)
        else:
            disc(0, 0, 163, 18, 32, steel, 10)
            box(0, -17, 165, 27, 4, 7, coal)
            box(0, -20, 159, 4, 4, 22, brass)
            disc(0, 0, 178, 19, 6, silver)
            disc(0, 0, 149, 18.5, 4, brass, 10)
            for x in (-11, -7, 7, 11):
                box(x, -16, 156, 2, 4, 6, coal)
            for s in sides:
                box(s * 17, 0, 162, 5, 13, 18, iron)
                box(s * 19, 0, 165, 4, 6, 6, gold)
            if 'Chain' not in n:
                box(0, 6, 185, 6, 31, 12, wine)


def traps(n):
    if 'Portcullis' in n:
        gate('GatePortcullisIron')
        box(0, -15, 89, 177, 14, 18, steel)
    elif 'Ballista' in n:
        if 'Heavy' in n:
            for s in sides:
                for t in sides:
                    wheel(48 * s, 48 * t, 23, 23)
            boards(0, 0, 39, 95, 118, 12, 7)
        else:
            for x, y, a in circle(3, 55):
                beam((x, y, 0), (0, 0, 63), 12, bark)
            wheel(22, 0, 59, 19)
        disc(0, 0, 61, 17, 48, wood)
        for z in (50, 76):
            disc(0, 0, z, 19, 5, iron)
        with place(0, 21, 93, rx=-11, scale=2.45):
            weapon('Crossbows')
    elif 'Cheval' in n or 'Stakes' in n:
        box(0, 0, 32, 167, 19, 19, bark)
        for x in range(-72, 73, 24):
            for s in sides if 'Cheval' in n else [-1]:
                rod((x, -s * 28, 3), (x, s * 32, 73), 8, 7, wood, 6)
                rod((x, s * 23, 62), (x, s * 28, 68), 8, 8, iron)
                rod((x, s * 32, 73), (x, s * 43, 87), 7, 0.3, silver if 'Cheval' in n else bone, 6)
        if 'Stakes' in n:
            box(0, 24, 7, 170, 23, 14, wood)
    elif 'Winch' in n or 'Chain' in n:
        boards(0, 0, 6, 135, 90, 12, 7)
        for s in sides:
            box(s * 49, 0, 52, 15, 18, 99, bark)
            wheel(61 * s, 0, 78, 35)
        rod((-58, 0, 83), (58, 0, 83), 18, 18, steel, 10)
        for x in range(-36, 37, 8):
            rod((x, 0, 83), (x + 6, 0, 83), 20, 20, iron if 'Chain' in n else honey, 10)
        if 'Chain' in n:
            for j in range(10):
                with place(0, -22, 83 - j * 8, rx=90, rz=90 * (j % 2)):
                    hoop(0, 0, 0, 7, 3, 3, iron, 8)
        else:
            box(74, 0, 53, 8, 9, 46, brass)
            box(86, 0, 31, 29, 7, 7, bark)
    elif 'Caltrops' in n:
        for i in range(9):
            with place(29 * (i % 3 - 1), 29 * (i // 3 - 1), 7, rz=i * 41):
                disc(0, 0, 0, 6, 5, iron, 6)
                for x, y, a in circle(3, 14):
                    rod((0, 0, 0), (x, y, -7), 5, 0.2, steel, 4)
                rod((0, 0, 0), (0, 0, 16), 5, 0.2, silver, 4)
    else:
        base(53, 21)
        box(0, 0, 22, 91, 91, 5, coal)
        for s in sides:
            for t in sides:
                box(s * 43, t * 43, 24, 12, 12, 8, iron)
                box(s * 43, t * 43, 29, 6, 6, 3, brass)
        if 'Spike' in n:
            for i in range(-2, 3):
                for j in range(-2, 3):
                    disc(i * 17, j * 17, 26, 8, 6, steel, 6)
                    rod(
                        (i * 17, j * 17, 23), (i * 17, j * 17, 89 if 'Piston' in n else 49), 7, 0.2, silver, 5
                    )
        elif 'Rotor' in n or 'Blade' in n:
            blade = 'Blade' in n
            disc(0, 0, 49, 16, 51, iron)
            for z in [41, 72] if blade else [42]:
                disc(0, 0, z, 24 if blade else 44, 9, steel)
                for x, y, a in circle(4 if blade else 16, 42):
                    with place(x, y, z, rz=a + 21):
                        box(0, 0, 0, 19 if blade else 12, 48 if blade else 23, 6, silver)
                disc(0, 0, z + 7, 11, 9, brass)
                for x, y, a in circle(6, 17):
                    disc(x, y, z + 5, 2.4, 4, iron, 5)
        elif 'Crushing' in n:
            for s in sides:
                box(43 * s, 36, 79, 11, 11, 120, steel)
            box(0, 0, 131, 99, 92, 16, brass)
            box(0, 0, 108, 76, 71, 31, iron)
            box(0, 0, 91, 82, 76, 7, steel)
            for i in range(-2, 3):
                with place(13 * i, -37, 108, ry=30):
                    box(0, 0, 0, 7, 4, 25, brass)
        elif 'Hatch' in n:
            boards(0, 0, 24, 85, 85, 7, 6)
            for s in sides:
                box(28 * s, 0, 28, 9, 86, 4, iron)
        elif 'Rune' in n:
            hoop(0, 0, 26, 38, 4, 3, ice, 8)
            for u, v, a in circle(8, 32):
                gem(u, v, 27, 3.5, lilac)
            with place(z=26, rx=90):
                crest(0, 0, 0, 6)
        elif 'Jet' in n:
            box(0, 8, 51, 57, 51, 58, slate[1])
            for s in sides:
                box(s * 15, -18, 67, 13, 6, 8, glow)
                rod((s * 21, 2, 76), (s * 36, 9, 98), 9, 1, stone[2])
            with place(0, -19, 45, rx=90):
                fire(r=18)
        else:
            rod((0, 0, 24), (0, 0, 63), 23, 42, iron)
            hoop(0, 0, 63, 42, 6, 7, steel)
            disc(0, 0, 64, 37, 5, glow)
            for x, y, a in circle(6, 18):
                ball(x, y, 66, 7, 7, 6, white)


def decor(n):
    if 'Standing' in n:
        base(26, 19)
        disc(0, 0, 101, 4, 168, bark)
        with place(0, -6, 72):
            banner(wine)
    else:
        banner(
            lake if 'Cobalt' in n else wine if 'Crimson' in n else teal,
            'lion' if 'Lion' in n else 'crown' if 'Crown' in n else '',
        )
