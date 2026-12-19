from math import degrees
from random import choice

from blocks import box as block
from blocks import crest, wine
from fleet import cord, flag, helm
from grid import Model, masonry, palette
from kit import (
    ashlar,
    banner,
    bark,
    beam,
    boards,
    box,
    brass,
    circle,
    coal,
    cream,
    disc,
    fire,
    gem,
    glow,
    gold,
    honey,
    hoop,
    iron,
    oak,
    place,
    rod,
    shade,
    sides,
    steel,
    teal,
    tiles,
    trim,
    white,
    wood,
)
from village import door, house, roof, window
from village_props import barrel, crate


def build(model):
    for center, size, angles, tint, _ in model.parts:
        with place(*center, *map(degrees, angles)):
            block(0, 0, 0, *size, tint)


def lamp(x, y, z):
    with place(x, y, z):
        box(0, 0, 0, 29, 29, 42, glow)
        for s in sides:
            for t in sides:
                box(s * 14, t * 14, 0, 4, 4, 47, iron)
            box(0, 0, s * 23, 36, 36, 7, brass)
        box(0, 0, 31, 26, 26, 11, teal)
        box(0, 0, 41, 12, 12, 10, gold)


def post(x, y, low, high, size=21):
    box(x, y, (low + high) / 2, size, size, high - low, bark)
    for h in (high - 17, high - 10):
        box(x, y, h, size + 3, size + 3, 6, honey)
    box(x, y, high, size + 1, size + 1, 5, wood)


def ladder(w, h):
    for s in sides:
        box(s * w / 2, 0, h / 2, 9, 13, h, wood)
    for z in range(18, h, 27):
        box(0, -5, z, w + 8, 11, 8, honey)


def pier(kind):
    stairs = kind == "LandingSteps"
    boards(0, 0, -8, 400, 240, 16, 16)
    for s in sides:
        box(0, 96 * s, -25, 400, 22, 22, bark)
        for t in sides:
            post(182 * s, 101 * t, -169, 38, 26)
            beam((182 * s, 101 * t, -102), (99 * s, 101 * t, -26), 13, wood)
        if kind == "RopePier":
            post(0, s * 103, 0, 92)
            for t in sides:
                post(t * 182, s * 103, 0, 92)
                for j in range(7):

                    def knot(k, t=t, s=s):
                        return t * k * 26, s * 103, 80 - 2 * k * (7 - k)

                    cord(knot(j), knot(j + 1), 4)
        if stairs:
            beam((s * 80, -106, 59), (s * 80, -247, -16), 10, honey)
            post(s * 80, -114, -121, 73)
            post(s * 80, -242, -122, 0)
    if stairs:
        for i in range(6):
            box(0, -132 - i * 22, -11 - 13 * i, 153, 23, 19, choice(oak))
        lamp(-182, 101, 64)
    if kind == "PierCorner":
        with place(80, 260, rz=90):
            boards(0, 0, -8, 280, 240, 16, 12)
            for s in sides:
                post(119, s * 97, -169, 38)


def cannon():
    for s in sides:
        box(0, 30 * s, 37, 137, 16, 46, wood)
        box(0, 30 * s, 61, 86, 17, 14, honey)
        for x in (-45, 45):
            with place(x, s * 44, 21, rx=90):
                disc(0, 0, 0, 21, 14, bark)
                disc(0, 0, 0, 16, 15, wood)
                disc(0, 0, 0, 7, 21, brass)
    box(0, 0, 26, 128, 60, 11, bark)
    rod((0, -44, 67), (0, 44, 67), 11, 11, brass)
    with place(0, 0, 71, ry=82):
        rod((0, 0, -69), (0, 0, 118), 29, 18, iron, 10)
        for z, r in [(-67, 31), (-38, 30), (19, 26), (109, 23)]:
            disc(0, 0, z, r, 9, brass if z == -38 else steel, 10)
        disc(0, 0, 119, 14, 3, coal)
        disc(0, 0, -81, 11, 21, brass)
        gem(0, -27, -12, 7, gold)


def battery():
    m = Model("Battery", 790, 552)
    masonry(m, 790, 552, 0, 90)
    masonry(m, 722, 484, 90, 201)
    door(m, 0, -242, "wood")
    build(m)
    box(0, 0, 291, 764, 517, 26, ashlar[0])
    trim(0, 0, 324, 743, 502, 40, steel)
    for s in sides:
        for i in range(-4, 5):
            box(i * 83, s * 231, 365, 45, 43, 60, choice(ashlar))
        for i in range(-2, 3):
            box(s * 349, i * 83, 365, 43, 45, 60, choice(ashlar))
        with place(172 * s, -255, 145, scale=1.5):
            banner(teal)
    for i in (-249, -83, 83, 249):
        with place(i, -121, 304, rz=-90):
            cannon()
    post(0, 155, 304, 703)
    with place(0, 155, 696, scale=1.6):
        flag(teal, False)


def lighthouse():
    for x, y, a in circle(18, 188):
        if y < -90 and abs(x) < 141:
            continue
        with place(x, y, rz=a):
            box(0, 0, 19, 84, 119, 38, choice(tiles))
            box(0, 11, 45, 71, 86, choice([23, 46, 74]), choice(ashlar))
    for k in range(23):
        r = 154 - k * 2.7
        c = choice(ashlar) if k % 8 < 5 else wine
        with place(rz=k % 2 * 11.25):
            disc(0, 0, 17 + k * 34, r, 34, c, 16)
            for x, y, a in circle(16, r - 4):
                with place(x, y, 17 + k * 34, rz=a):
                    block(0, 0, 0, r * 0.38, 10, 32, shade(c, choice([1, 0.96, 1.08])))
    for k in (0, 5, 13, 21):
        disc(0, 0, 15 + 34 * k, 168 - 2.7 * k, 24, steel, 16)
    for i in range(3):
        with place(0, 0, 298 + i * 186, rz=i * 60):
            box(0, -137 + 15 * i, 0, 53, 24, 87, bark)
            box(0, -150 + 15 * i, 0, 32, 6, 66, glow)
            box(0, -155 + 15 * i, -40, 63, 29, 14, ashlar[1])
    for z, r, h, c in [
        (774, 121, 42, ashlar[1]),
        (804, 163, 24, steel),
        (818, 158, 9, brass),
        (902, 82, 151, glow),
        (904, 79, 156, white),
        (987, 134, 25, teal),
    ]:
        disc(0, 0, z, r, h, c, 12)
    for x, y, a in circle(12, 150):
        box(x, y, 852, 7, 7, 67, iron)
        box(0.62 * x, 0.62 * y, 902, 12, 12, 158, bark)
    hoop(0, 0, 883, 150, 9, 10, brass, 12)
    for i in range(6):
        disc(0, 0, 1010 + i * 19, 121 - i * 19, 22, choice(palette["tile"]), 12)
    disc(0, 0, 1137, 8, 65, brass)
    gem(0, 0, 1177, 18, gold)
    m = Model("Porch", 262, 181)
    masonry(m, 262, 181, 0, 234)
    door(m, 0, -91)
    roof(m, 0, 0, 245, 323, 241, "tile", 0.59)
    for i in range(-4, 5):
        m.box(i * 29, 0, 245, 30, 181, 155 - abs(i) * 29, "cream")
    with place(0, -175, 0):
        build(m)


def awning(width, depth, c):
    for i in range(11):
        x = (i - 5) * width / 11
        tint = c if i % 2 else cream
        for s in sides:
            beam((x, 0, 297), (x, s * depth / 2, 245), width / 11, tint, 10)
            box(x, s * depth / 2, 234, width / 11, 9, 24 if i % 2 else 32, tint)
            box(x, s * depth / 2, 222 if i % 2 else 218, width / 11, 11, 5, gold)
    box(0, 0, 301, width + 19, 13, 13, bark)


def tavern():
    build(house("Tavern", 738, 576, "tile", 2))
    boards(0, -389, 299, 682, 208, 19, 26)
    for s in sides:
        post(s * 310, -464, 0, 393)
        lamp(s * 310, -464, 419)
        for i in range(6):
            box(s * (63 + 42 * i), -481, 346, 10, 10, 81, wood)
        box(s * 178, -481, 389, 287, 13, 13, honey)
        box(s * 322, -384, 389, 12, 187, 13, honey)
    with place(0, -490, 249, scale=1.22):
        helm()


def mansion():
    m = house("Governor", 824, 712, "slate", 2)
    build(m)
    for s in sides:
        with place(350 * s, -300):
            for i in range(16):
                disc(0, 0, i * 40 + 20, 112, 40, choice(ashlar), 8)
            for z in (29, 271, 604, 631):
                disc(0, 0, z, 123, 24, steel, 8)
            for a in range(0, 360, 90):
                with place(rz=a):
                    for z in (154, 462):
                        box(0, -108, z, 56, 19, 99, teal)
                        box(0, -118, z, 33, 6, 72, glow)
                        box(0, -121, z - 51, 72, 22, 11, cream)
            for i in range(10):
                disc(0, 0, 656 + 24 * i, 147 - i * 15, 26, choice(tiles), 8)
            gem(0, 0, 913, 19, gold)
        with place(s * 153, -392, 337, scale=1.82):
            banner()
        for u in (-399, -554):
            box(s * 182, u, 144, 31, 31, 288, ashlar[0])
            for z in (36, 260):
                box(s * 182, u, z, 51, 51, 46, cream)
    box(0, -462, 298, 452, 246, 35, teal)
    trim(0, -462, 321, 455, 249, 12, brass)
    for z in (30, 58):
        box(0, -502 + z, z / 2, 477 - z, 299 - z, z, ashlar[2])


def warehouse():
    m = Model("Warehouse", 864, 572)
    masonry(m, 864, 572, 0, 378)
    for s in sides:
        for j in (-1, 0, 1):
            m.angle = s * 1.57079632679
            window(m, j * 170, -436, 193, False, j == 0)
            m.angle = 0
        for i in range(10):
            m.box(230 * s + (i - 4.5) * 24, -295, 145, 23, 23, 290, "wood")
        for z in (27, 246, 302):
            m.box(230 * s, -310, z, 269, 16, 18, "beam")
        m.beam((230 * s - 105, -315, 38), (230 * s + 105, -315, 237), 15, "beam")
        for i in (-1, 1):
            m.box(230 * s + i * 133, -294, 154, 21, 41, 308, "beam")
    for i in range(-10, 11):
        m.box(0, i * 28, 377, 864, 28, 343 - abs(i) * 31, "plaster")
    m.angle = 1.57079632679
    roof(m, 0, 0, 384, 660, 938, "tile", 0.59)
    build(m)
    box(0, -383, 359, 26, 246, 23, bark)
    cord((0, -481, 355), (0, -481, 159), 4)
    with place(0, -481, 95):
        crate("Iron")
    for i in range(3):
        with place(-356 + i % 2 * 84, -374, i // 2 * 63):
            crate("")
    for s in sides:
        lamp(s * 73, -322, 228)


def stilt():
    with place(z=139, scale=0.77):
        build(house("Fisher", 620, 540, "straw"))
    boards(0, -66, 128, 595, 634, 21, 24)
    for s in sides:
        for y in (-354, -69, 194):
            post(275 * s, y, -101, 204, 23)
        post(112 * s, -354, -101, 204, 23)
        box(s * 195, -354, 193, 162, 12, 10, honey)
        box(s * 275, -80, 193, 11, 561, 10, honey)
        beam((275 * s, -354, 11), (162 * s, -354, 118), 14, wood)
    with place(0, -389, -67):
        ladder(87, 204)
    with place(183, -273, 139):
        barrel(water=True)


def slipway():
    m = Model("Slipway", 490, 776)
    roof(m, 0, 0, 395, 560, 872, "tile", 0.57)
    build(m)
    for s in sides:
        for y in (-381, 0, 381):
            post(s * 219, y, -156, 421)
            beam((219 * s, y, 308), (111 * s, y, 405), 17, wood)
            box(0, y, 404, 467, 22, 18, bark)
        box(s * 219, 0, 385, 22, 824, 23, wood)
        box(s * 170, 0, 21, 72, 836, 24, wood)
        beam((s * 79, -451, -67), (s * 79, 419, 86), 17, steel)
        cord((s * 88, 0, 391), (s * 88, 0, 168), 5)
        lamp(s * 219, -405, 267)
    for j in range(12):
        box(0, -414 + j * 74, -70 + 13 * j, 382, 32, 16, choice(oak))
    for j in range(7):
        y = j * 66 - 177
        for s in sides:
            beam((0, y, 95), (s * (119 - abs(j - 3) * 14), y, 199), 15, honey)
    box(0, 21, 95, 21, 510, 19, bark)


def lookout():
    for s in sides:
        for t in sides:
            post(s * 109, t * 109, 0, 798, 23)
            for z in (35, 266, 487, 658):
                box(s * 109, t * 109, z, 29, 29, 23, iron)
            beam((s * 109, t * 109, 274), (s * 109, -t * 109, 475), 14, wood)
            for z in range(575, 666, 21):
                box(s * 111, 0, z, 13, 225, 19, wood)
                box(0, s * 111, z, 225, 13, 19, wood)
        beam((-109, s * 109, 46), (109, s * 109, 265), 17, wood)
    boards(0, 0, 554, 294, 294, 22, 13)
    for i in range(8):
        box(0, 0, 781 + i * 18, 340 - i * 43, 340 - i * 43, 22, choice(tiles))
    with place(0, -131):
        ladder(61, 612)
    post(0, 0, 905, 1057, 12)
    with place(0, 0, 1046):
        flag(teal, False)
    lamp(108, -126, 723)


def crane():
    disc(0, 0, 15, 91, 30, steel)
    disc(0, 0, 38, 81, 17, brass)
    post(0, 0, 42, 463, 41)
    box(102, 0, 417, 393, 31, 31, wood)
    beam((0, 0, 182), (217, 0, 417), 25, honey)
    cord((-89, 0, 428), (0, 0, 462), 5)
    cord((0, 0, 462), (295, 0, 427), 5)
    for x, z in [(0, 147), (281, 423)]:
        with place(x, 0, z, rx=90):
            disc(0, 0, 0, 31, 42, iron)
            disc(0, 0, 0, 19, 46, brass)
    cord((281, 0, 411), (281, 0, 159), 4)
    for s in sides:
        cord((281, 0, 159), (281 + 39 * s, 0, 91), 3)
    with place(281, 0, 35):
        crate("Iron")
    with place(0, -37, 55):
        helm()
    with place(-76, 0, 326):
        barrel()


def gangway():
    boards(0, 0, -8, 144, 370, 16, 8)
    for i in range(-5, 6):
        box(0, 31 * i, 4, 126, 9, 7, honey)
    for s in sides:
        for i in (-1, 0, 1):
            post(s * 63, i * 174, 0, 81, 12)
        cord((s * 63, -174, 70), (s * 63, 174, 70), 4)


def gate():
    for s in sides:
        m = Model("Gate", 181, 212)
        masonry(m, 181, 212, 0, 432)
        with place(s * 236):
            build(m)
            box(0, 0, 421, 215, 242, 31, steel)
            for i in range(7):
                box(0, 0, 449 + 18 * i, 261 - 35 * i, 282 - 36 * i, 22, choice(tiles))
            gem(0, 0, 592, 16, gold)
            with place(0, -121, 164, scale=1.7):
                banner()
            lamp(0, -133, 99)
        for i in range(4):
            box(s * (149 - i * 11), 0, 291 + i * 30, 49 + i * 17, 188, 30, choice(ashlar))
    box(0, 0, 417, 321, 177, 71, bark)
    box(0, 0, 464, 335, 211, 26, brass)
    box(0, -93, 417, 286, 13, 51, teal)
    crest(0, -103, 421, 7)


def paving():
    block(0, 0, -83, 382, 382, 144, "726767")
    for j in range(8):
        for i in range(5):
            block(-160 + i * 80, -175 + j * 50, -7, 79, 49, 14, choice(palette["paving"]))
    for s in sides:
        for j in range(4):
            for i in range(5):
                c = choice(ashlar if j > 1 else tiles)
                block(-160 + i * 80, s * 194, -22 - j * 37, 79, 12, 35, c)
                block(s * 195, -150 + i * 75, -22 - j * 37, 10, 74, 35, c)


def breakwater():
    for j in range(3):
        for i in range(7 - j):
            box(
                (i - 3 + j * 0.5) * 61,
                0,
                j * 41 - 42,
                63,
                152 - 33 * j,
                58,
                choice(tiles if not j else ashlar),
            )
    for s in sides:
        post(s * 161, 0, -62, 136, 23)


def brazier():
    for i in range(6):
        disc(0, 0, 13 + i * 26, 47 - i * 3, 26, choice(ashlar), 8)
    for i in range(4):
        disc(0, 0, 162 + i * 12, 32 + i * 8, 13, iron if i % 2 else brass, 8)
    fire(0, 0, 202, 48)


def sign():
    post(0, 0, 0, 248)
    for i in range(3):
        s = (-1) ** i
        box(s * 19, -15, 207 - i * 43, 165, 11, 38, teal if i % 2 else wine)
        for j in range(3):
            box(s * (106 + 8 * j), -15, 207 - i * 43, 9, 11, 32 - 9 * j, gold)
        crest(0, -23, 207 - i * 43, 3)
