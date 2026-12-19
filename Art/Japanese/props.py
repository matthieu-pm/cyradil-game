from math import cos, pi, sin

from buildings import gable
from kit import (
    Asset,
    beam,
    blue,
    cedar,
    clay,
    gold,
    ink,
    lantern,
    lettering,
    noren,
    rail,
    red,
    rice,
    sides,
    spaced,
    stone,
)


def tree():
    m = Asset("CamphorTree", 87, 87)
    b = m.box
    for i in range(5):
        b(0, 0, 85 - i * 16, 80 + i * 11, 80 + i * 10, 170 - i * 32, beam)
    b(0, 0, 241, 73, 71, 222, beam)
    for f in range(4):
        m.angle = f * pi / 2
        for i in range(6):
            b(16 + i * 19, 0, 205 + 22 * i, 39, 44, 32, beam)
            b(32 + i * 9, 8, 66 - i * 11, 22, 37, 128 - i * 22, beam)
        for j in range(6):
            x, y = m.rng.randint(25, 164), m.rng.randint(-6, 133)
            z = 477 - (x + y) * 0.43 + m.rng.randint(-37, 23)
            w = m.rng.randint(65, 136)
            for k, c in enumerate(("13392a", "195436", "236341", ("277646", "307a43", "33814c"))):
                b(x, y, z + k * 25, w + min(k, 3 - k) * 5, w * 0.9 + min(k, 3 - k) * 5, 29, c)
            b(x + 8, y, z + 92, w * 0.73, w * 0.68, 7, "388554")
    m.angle = 0
    return m


def bamboo(name, h, pot=False):
    m = Asset(name, 140 if pot else 32, 47 if pot else 32)
    b = m.box
    if pot:
        for i in (0, 32):
            b(0, 0, 5 + i, 153, 51, 10, "969288")
        b(0, 0, 23, 144, 44, 28, "706f68")
        for u in spaced(115, 6):
            for s in sides:
                b(u, s * 22, 21, 12, 2, 9, "423f37")
        b(0, 0, 42, 138, 39, 4, beam)
    for x in spaced(110 if pot else 18, 7 if pot else 3):
        y = m.rng.randint(-10, 10)
        z = 44 if pot else 0
        for i in range(m.rng.randint(h - 2, h)):
            b(x, y, z + 16, 7, 7, 32, ("407833", "589430", "84a940"))
            b(x, y, z + 29, 9, 9, 3, "b0c264")
            if i >= h - 4:
                s = m.rng.choice(sides)
                for j in range(3):
                    b(
                        x + s * (4 + 5 * j),
                        y + j * 3,
                        z + 21 + j * 6,
                        7,
                        8,
                        12,
                        ("26602b", "55882f", "6cae3b"),
                    )
            z += 32
    return m


def lamps():
    for tall in (False, True):
        m = Asset("StreetLamp" if tall else "StoneLantern", 38, 38)
        b = m.box
        z = 215 if tall else 37
        if tall:
            b(0, 0, 97, 13, 13, 187, beam)
            b(0, 0, 20, 35, 35, 40, stone)
            b(0, 0, 43, 44, 44, 8, "8b8680")
        c = beam if tall else stone
        b(0, 0, z, 37, 37, 44, "light")
        for s in sides:
            for t in sides:
                b(19 * s, 19 * t, z, 6, 6, 49, c)
                if tall:
                    b(7 * s, 19 * t, z, 3, 3, 48, c)
                    b(19 * t, 7 * s, z, 3, 3, 48, c)
            b(0, 0, z + 24 * s, 51, 51, 7, c)
            b(0, 0, z + 8 * s, 43, 43, 3, c)
        if tall:
            for i in range(7):
                for s in sides:
                    b(s * i * 5, 0, z + 54 - i * 4, 8, 65, 8, ink)
        else:
            b(0, 0, 7, 40, 40, 14, stone)
            for i in range(4):
                b(0, 0, z + 29 + i * 5, 58 - i * 12, 58 - i * 12, 6, stone)
        yield m
    m = Asset("PaperLantern")
    lantern(m, 0, 0, 30)
    yield m


def street():
    for name, color in [("Blue", blue), ("Plum", "ab2463"), ("Yellow", "fdc441"), ("Red", red)]:
        m = Asset(name + "Banner", 23, 23)
        b = m.box
        b(0, 0, 14, 21, 21, 28, cedar)
        b(0, 0, 29, 16, 16, 4, beam)
        for j in range(25):
            x = j * 2
            b(x, 0, 33 + 8 * j, 5, 5, 9, ink)
            if j >= 5:
                b(x + 26, 0, 33 + 8 * j, 50, 3, 8, color)
        for i, char in enumerate("大吉市"):
            lettering(m, 65 - i * 13, -2, 199 - i * 51, char, 4.7, rice if name != "Yellow" else ink)
        yield m
    m = Asset("WaveCurtain")
    noren(m, 0, 0, 160, 197, 160, red)
    yield m
    m = Asset("TempleScreen", 210, 25)
    for s in sides:
        m.box(s * 96, 0, 119, 17, 17, 238, red)
        m.box(s * 96, 0, 20, 24, 24, 40, stone)
        m.box(s * 96, 0, 238, 24, 24, 7, red)
    for z in (42, 175):
        rail(m, 0, 0, z, 182, 54, red, True)
    yield m


def wheel(m, x, y, z, r, c):
    for i in range(20):
        a = i * pi / 10
        m.box(x, y + sin(a) * (r - 4), z + cos(a) * (r - 4), 10, r * 0.33, 8, c, rx=-a)
        if i % 2 == 0:
            m.box(
                x,
                y + sin(a) * r * 0.47,
                z + cos(a) * r * 0.47,
                5,
                5,
                r * 0.88,
                cedar if c != ink else "969d92",
                rx=-a,
            )
    m.box(x, y, z, 18, 14, 14, c)


def vehicles():
    m = Asset("Rickshaw", 115, 213)
    b = m.box
    b(0, 13, 48, 98, 108, 11, ink)
    b(0, 29, 64, 86, 67, 25, "c51f21")
    b(0, 58, 98, 87, 16, 76, red, rx=-0.13)
    b(0, -29, 55, 80, 40, 4, "a99e8f")
    for s in sides:
        wheel(m, s * 56, 30, 51, 51, ink)
        b(s * 46, 25, 79, 8, 81, 59, ink)
        b(s * 45, 55, 119, 6, 6, 89, ink)
        b(s * 33, -97, 43, 7, 140, 8, ink)
        b(s * 33, -148, 22, 7, 7, 44, ink)
        for i in range(5):
            b(s * (38 + i * 4), 30, 171 - i * 5, 8, 91, 7, stone)
            b(s * 44, 18 + i * 11, 141, 5, 6, 43, "8c8885")
    b(0, 30, 171, 76, 91, 7, stone)
    b(0, -145, 43, 71, 7, 7, ink)
    yield m
    m = Asset("Handcart", 125, 264)
    b = m.box
    b(0, 32, 40, 96, 164, 9, cedar)
    for s in sides:
        for t in sides:
            wheel(m, s * 56, 32 + t * 52, 32, 32, beam)
            b(s * 43, 32 + t * 76, 60, 8, 8, 51, beam)
        for z in (51, 69, 82):
            b(s * 47, 32, z, 6, 163, 11, "99653d")
            b(0, 32 + s * 79, z, 91, 6, 11, "99653d")
        b(s * 33, -89, 38, 7, 104, 7, cedar)
    m.add(basket(True), 0, 74, 45)
    for j in range(3):
        m.add(sack(j % 2), 0, -5, 45 + j * 16)
    yield m


def basket(tall):
    m = Asset("RiceBasket" if tall else "SmallBasket", 54, 54)
    b = m.box
    h = 63 if tall else 33
    b(0, 0, h / 2, 48, 48, h, "d6b763")
    for f in range(4):
        m.angle = f * pi / 2
        for i in range(h // 6):
            for j in range(4):
                b(-21 + j * 12 + 6 * (i % 2), -24, 3 + i * 6, 6, 2, 6, "f8df99")
    b(0, 0, h, 56, 56, 9, "f3d577")
    b(0, 0, h + 6, 44, 44, 6, rice)
    b(0, 0, h + 11, 34, 32, 6, "fffaf0")
    return m


def sack(pale):
    m = Asset("RiceSack" if pale else "MilletSack", 60, 47)
    c = "f7e9ae" if pale else "efab4a"
    m.box(0, 0, 8, 58, 46, 16, c)
    m.box(0, 0, 16, 47, 37, 4, c)
    for s in sides:
        m.box(s * 29, 0, 9, 5, 51, 6, "ffdc8c")
        m.box(s * 15, -8 * s, 18, 10, 3, 2, "d19d50")
    return m


def containers():
    m = Asset("Cask", 62, 62)
    for i in range(12):
        a = i * pi / 6
        m.box(27 * sin(a), 27 * cos(a), 36, 16, 6, 72, ("875127", "995e33", "753f22"), rz=-a)
        for z in (16, 53):
            m.box(29 * sin(a), 29 * cos(a), z, 17, 7, 9, "759289", rz=-a)
    for i in range(-3, 4):
        m.box(0, i * 7, 67, 2 * (27**2 - (i * 7) ** 2) ** 0.5, 7, 5, cedar)
    yield m
    m = Asset("WoodenCrate", 80, 80)
    for f in range(4):
        m.angle = f * pi / 2
        for j in range(8):
            m.box(j * 9 - 31.5, -35, 40, 9, 7, 74, ("794830", "6f402c", "875639"))
        for s in sides:
            if f % 2:
                m.box(s * 36, -36, 40, 9, 9, 80, "bd925b")
            m.box(0, -36, 40 + s * 36, 63, 9, 8, "bd925b")
        m.beam((-32, -37, 8), (32, -37, 72), 7, "bd925b")
    m.box(0, 0, 74, 66, 66, 6, cedar)
    m.beam((-32, -32, 78), (32, 32, 78), 6, "bd925b")
    yield m
    for name, color in [("Green", "489737"), ("Blue", "096676"), ("Red", "c52e32")]:
        m = Asset(name + "Case", 66, 48)
        m.box(0, 0, 3, 65, 47, 6, color)
        for s in sides:
            for t in sides:
                m.box(30 * s, 21 * t, 21, 7, 7, 43, color)
            for z, h in ((14, 24), (39, 6)):
                m.box(0, s * 21, z, 62, 5, h, color)
                m.box(s * 30, 0, z, 6, 43, h, color)
            for x in (-13, 0, 13):
                m.box(x, s * 24, 11, 10, 2, 3, rice)
                m.box(x + 4, s * 24, 15, 3, 2, 6, rice)
        for x in (-20, 0, 20):
            for y in sides:
                m.add(bottle(), x, y * 10, 6)
        yield m


def produce():
    for name, colors in [
        ("Apples", ("d02328", "e19a27", "eb5221")),
        ("Greens", ("62982e", "89b944", "32672e")),
        ("Oranges", ("ffa624", "e77b13", "ffc537")),
        ("Roots", ("f5dda4", "d8b287", "eed4a7")),
        ("Pickles", ("ef9828", "ffbc37")),
    ]:
        w = 44 if name == "Pickles" else 82
        m = Asset(name, w, w)
        b = m.box
        b(0, 0, 11, w - 6, w - 6, 21, beam)
        for s in sides:
            for j in range(3):
                b(0, s * (w / 2 - 2), 6 + j * 11, w, 5, 11, ("78452c", "63341f", "895839"))
                b(s * (w / 2 - 2), 0, 6 + j * 11, 5, w - 6, 11, cedar)
        n = round(w / 12)
        for i in spaced(w - 20, n):
            for j in spaced(w - 20, n):
                z = m.rng.randint(24, 32)
                b(i, j, z, 10, 10, 15, colors)
                if name == "Apples":
                    b(i, j, z + 9, 3, 3, 4, beam)
        yield m


def bottle():
    m = Asset("Bottle")
    m.box(0, 0, 10, 12, 12, 20, "175333")
    m.box(0, 0, 11, 13, 13, 8, gold)
    m.box(0, 0, 23, 7, 7, 10, "12452e")
    m.box(0, 0, 29, 8, 8, 3, cedar)
    return m


def service():
    yield bottle()
    m = Asset("Stool", 32, 32)
    m.box(0, 0, 51, 35, 35, 7, cedar)
    for s in sides:
        for t in sides:
            m.box(12 * s, 12 * t, 24, 5, 5, 48, beam)
        m.box(0, 12 * s, 18, 24, 4, 4, beam)
        m.box(12 * s, 0, 18, 4, 24, 4, beam)
    yield m
    m = Asset("SoupBowl")
    m.box(0, 0, 4, 19, 19, 8, rice)
    m.box(0, 0, 8, 21, 21, 2, "b7551c")
    for s in sides:
        m.box(0, 11 * s, 10, 24, 3, 6, rice)
        m.box(11 * s, 0, 10, 3, 19, 6, rice)
    yield m
    m = Asset("TeaCup")
    m.box(0, 0, 6, 10, 10, 12, ink)
    m.box(0, 0, 12, 11, 11, 4, "f9d69f")
    yield m
    m = Asset("Chopsticks")
    for s in sides:
        m.box(0, 3 * s, 1, 25, 2, 2, "d59655")
    yield m
    m = Asset("CookingPot")
    m.box(0, 0, 8, 31, 31, 16, ink)
    m.box(0, 0, 16, 36, 36, 5, "383136")
    m.box(0, 0, 21, 11, 9, 7, ink)
    yield m


def stalls():
    stool, bowl, cup, sticks, pot = list(service())[1:]
    for name in ("MarketStall", "NoodleStall", "RiceStall"):
        m = Asset(name, 194, 88)
        b = m.box
        b(0, 0, 42, 183, 76, 84, beam)
        for j in range(15):
            b(j * 12 - 84, -39, 43, 11, 6, 77, ("965636", "814228", "74412b"))
        for h in (6, 79, 93):
            b(0, 0, h, 196, 91, 9, cedar)
        for s in sides:
            for t in sides:
                b(87 * s, 33 * t, 156, 9, 9, 135, cedar)
        gable(m, 218, 122, 217, 48, clay, beam)
        b(-114, 0, 215, 69, 7, 7, beam)
        lantern(m, -138, 0, 189)
        if name == "RiceStall":
            for x in sides:
                m.add(basket(False), x * 46, 0, 98)
        if name == "NoodleStall":
            b(0, -47, 98, 205, 38, 5, red)
            b(0, 40, 177, 170, 4, 65, beam)
            noren(m, 0, 32, 211, 172, 46, red, "山川")
            b(57, 0, 107, 42, 43, 18, "ccc3ac")
            m.add(pot, 57, 0, 116)
            m.add(cup, -67, 0, 98)
            for x in (-40, 23):
                m.add(bowl, x, -46, 101)
                m.add(sticks, x, -61, 101)
            for x in (-65, 0, 65):
                m.add(stool, x, -94, 0)
        yield m


def props():
    return [
        tree(),
        bamboo("TallBamboo", 7),
        bamboo("ShortBamboo", 4),
        bamboo("BambooPlanter", 5, True),
        *lamps(),
        *street(),
        *vehicles(),
        *stalls(),
        *containers(),
        *produce(),
        basket(False),
        basket(True),
        sack(False),
        sack(True),
        *service(),
    ]
