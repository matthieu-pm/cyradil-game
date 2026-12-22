"""Vale Moot: a close-studded wool town with grain scales, after Lavenham."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import *

palette.update({name: shades.split() for name, shades in {
    "slate": "3f535f 485c6a 445664 516576 4a6171 566d7a",
    "oldslate": "4d5358 585f5f 50595e 626a66 48504f",
    "tile": "a75337 b45f3d 9c4a33 bb6a44",
    "lime": "f0e4c8 ebdcbc",
    "rose": "dc9f86 d8977c",
    "ochre": "dca84f d59d44",
    "sage": "b9bf93 b1b88a",
    "beam": "4b322b 53382e",
    "weather": "5f6d4a 6d7a50 7d8288",
    "cloth": "3f6a4a b5472f d8a23c 3d5f86 efe2c4 7c4468",
    "wheat": "e2b34a d29f38 edc566",
    "wool": "f3ead6 e9dec5 fbf5e6",
}.items()})

GREEN, GOLD = "2f5a3c", "ffc857"
HEARTH = ["..#######..", ".##.....##.", "##...o...##", "#...oo....#", "#...ooo...#", "#..ooooo..#", "#.ooo.ooo.#",
          "#.oo.w.oo.#", "#..owwwo..#", "###########"]
HEARTH_INK = {"#": GOLD, "o": "ff8a3a", "w": "fff0b0"}
SHEAF = ["o..o.o..o", "oo.ooo.oo", ".ooooooo.", "..ooooo..", "...ooo...", "..#####..", "...ooo...", "..ooooo..", ".ooo.ooo."]
FLEECE = [".www...", "wwwwww.", "wwwwwk.", "wwwwwkk", ".wwww..", ".k..k.."]
TANKARD = [".www...", "wwwww..", "ooooo##", "ooooo.#", "ooooo##", "ooooo.."]
SHEARS = ["#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", ".#.#."]
INK = {"o": "ffc857", "#": "efe3d1", "w": "fbf5e6", "k": "3a2a28"}


def storey(m, w, d, z, h, wall, gap=48, posts=4, rails=(0, 1), brace=0, faces=(0, 1, 3), skip=()):
    """A plastered storey with close studding on the faces the camera can see."""
    m.put(0, 0, z, w, d, h, wall)
    for k in faces:
        with m.face(w, d, k, z):
            m.timber(w if k % 2 == 0 else d, 0, h, gap if k == 0 else gap * 2, posts, rails=rails, brace=brace,
                     skip=skip if k == 0 else ())


def jetty(m, w, d, z, out=20):
    """Joist ends and the carved bressumer under an overhanging floor."""
    m.put(0, 0, z - 10, w + 2 * out + 4, d + 2 * out + 4, 14, "beam")
    for x in spaced(w - 20, round(w / 60)):
        m.put(x, -d / 2 - out / 2, z - 22, 13, out + 12, 14, "wood")


def plinth(m, w, d, h=36):
    m.put(0, 0, 0, w + 14, d + 14, h, "stone")
    for k in (0, 1, 3):
        with m.face(w + 14, d + 14, k):
            m.stones(w if k == 0 else d, 0, h, "stone", h / 2, 0.7)


def oriel(m, x, z, w=120, h=96, lights=4, lit=True, shutter=None):
    """A shallow bay window on brackets, many lights wide."""
    m.box(x, -12, z, w + 14, 26, h + 16, "beam")
    for i in range(lights):
        u = x + (i + 0.5) * w / lights - w / 2
        m.box(u, -27, z, w / lights - 7, 4, h, "light" if lit else "glass")
        m.box(u, -29, z + h * 0.18, w / lights - 5, 3, 4, "beam")
    m.box(x, -15, z - h / 2 - 12, w + 26, 38, 9, "wood")
    m.panel([(x - w / 2 - 14, -38, z + h / 2 + 8), (x + w / 2 + 14, -38, z + h / 2 + 8), (x + w / 2 + 8, 0, z + h / 2 + 26),
             (x - w / 2 - 8, 0, z + h / 2 + 26)], 6, "slate")
    for s in sides:
        m.beam((x + s * w * 0.35, -2, z - h / 2 - 44), (x + s * w * 0.35, -26, z - h / 2 - 16), 9, "beam")
        if shutter:
            m.box(x + s * (w / 2 + 25), -4, z, 30, 6, h, shutter)


def house0():
    """Clothier's house: jettied, with a gabled wing over the parlour."""
    m = Asset("House0")
    w, d = 920, 620
    plinth(m, w, d)
    storey(m, w, d, 36, 230, "lime", skip=((20, 150),))
    jetty(m, w, d, 268)
    storey(m, w + 40, d + 40, 266, 215, "lime", brace=70)
    m.gable(w + 40, d + 40, 481, 285, "slate", wall="lime")
    with m.at(-270, -40, 0):
        storey(m, 340, d + 40, 36, 235, "rose", gap=44)
        jetty(m, 340, d + 40, 272, 16)
        storey(m, 372, d + 72, 272, 225, "rose", gap=42)
        with m.at(turn=90):
            m.gable(d + 72, 372, 497, 250, "slate", wall="rose", rows=5)
        with m.face(372, d + 72, 0):
            oriel(m, 0, 392, 170, 100, 5, shutter="37584a")
            m.window(0, 610, 50, 64)
            for s in sides:
                m.beam((s * 150, -4, 505), (s * 45, -4, 665), 10, "beam", 5)
        with m.face(340, d + 40, 0):
            oriel(m, 0, 165, 190, 90, 5)
    with m.face(w, d, 0):
        m.doorway(85, 104, 205, "2f5f55", lamp=1)
        m.window(300, 160, 100, 84, bars=(2, 1), flowers=True)
    with m.face(w + 40, d + 40, 0):
        oriel(m, 85, 380, 130, 92, 4)
        m.window(320, 385, 84, 84, bars=(2, 1), shutter="37584a")
    m.chimney(330, 60, 540, 320)
    m.dormer(190, -240, 560, 130, 105, 200, "slate", "lime")
    bale(m, 380, -365, 0, 78, 48, 44, "wool", "beam")
    m.solid(0, 0, w, d, 480)
    m.solid(-270, -40, 340, d + 40, 480)
    return m


def house1():
    """Weaver's long house: low, with a wide north-light workroom window and cloth on the tenter rail."""
    m = Asset("House1")
    w, d = 1180, 560
    plinth(m, w, d, 44)
    storey(m, w, d, 44, 236, "ochre", gap=58, rails=(0, 0.5, 1), skip=((-440, -330), (-260, 180)))
    top = m.gable(w, d, 280, 300, "oldslate", wall="ochre")
    with m.face(w, d, 0):
        m.doorway(-385, 100, 200, "8a3f32", lamp=-1)
        m.box(-40, -3, 170, 420, 8, 118, "beam")
        for i in range(9):
            m.box(-40 + (i - 4) * 45, -8, 170, 37, 5, 104, "light" if i % 3 else "glass")
        for z in (152, 192):
            m.box(-40, -11, z, 408, 3, 4, "beam")
        m.box(-40, -14, 106, 440, 26, 9, "wood")
        m.window(330, 170, 90, 84, shutter="8a3f32", bars=(2, 1), flowers=True)
    for x in (-300, 90):
        m.dormer(x, -250, 330, 140, 110, 190, "oldslate", "ochre")
    m.chimney(440, 40, 380, 300)
    for x in (60, 260, 460):
        m.put(x, -365, 0, 10, 10, 120, "wood")
    m.box(260, -365, 116, 420, 8, 8, "wood")
    for i, c in enumerate(("b5472f", "d8a23c", "3d5f86", "efe2c4")):
        m.box(110 + i * 98, -366, 74, 84, 5, 82, c)
    m.solid(0, 0, w, d, 420)
    m.solid(260, -365, 420, 24, 120)
    return m


def house2():
    """A narrow three-storey frontage: gable to the street, each floor stepping out."""
    m = Asset("House2")
    w, d = 560, 760
    plinth(m, w, d)
    storey(m, w, d, 36, 226, "sage", gap=44, skip=((-200, -90),))
    jetty(m, w, d, 264, 18)
    storey(m, w + 36, d + 36, 264, 205, "sage", gap=44, brace=60)
    jetty(m, w + 36, d + 36, 470, 18)
    storey(m, w + 72, d + 72, 470, 190, "lime", gap=44, brace=60)
    with m.at(turn=90):
        m.gable(d + 72, w + 72, 660, 330, "tile", wall="lime", side=40)
    with m.face(w, d, 0):
        m.doorway(-145, 100, 200, "6a4a2c", lamp=1)
        oriel(m, 105, 160, 210, 96, 5)
    with m.face(w + 36, d + 36, 0):
        for x in (-140, 140):
            oriel(m, x, 372, 130, 92, 4, shutter="6c3c34")
    with m.face(w + 72, d + 72, 0):
        for x in (-165, 0, 165):
            m.window(x, 570, 62, 84, lit=x != 0)
        m.window(0, 770, 74, 84, bars=(2, 1))
        for s in sides:
            m.beam((s * 250, -4, 675), (s * 60, -4, 880), 11, "beam", 5)
        m.box(0, -4, 712, 560, 6, 12, "beam")
        m.box(0, -30, 905, 14, 70, 14, "wood")
    m.chimney(170, 210, 760, 260)
    barrel(m, 240, -440, 24, 66)
    m.solid(0, 0, w, d, 640)
    return m


def house3():
    """The miller's cottage: one storey of weatherboard under a big hipped roof, corn sacks by the door."""
    m = Asset("House3")
    w, d = 700, 560
    plinth(m, w, d, 50)
    m.put(0, 0, 50, w, d, 210, "board")
    for k in (0, 1, 3):
        with m.face(w, d, k, 50):
            for i in range(7):
                m.box(0, -2, 15 + i * 30, (w if k == 0 else d) + 5, 5, 26, "board", rx=0.07)
            for s in sides:
                m.box(s * ((w if k == 0 else d) / 2 - 4), -3, 105, 16, 12, 210, "beam")
    m.hip(w, d, 260, 290, "slate", over=34, ridge=200)
    with m.face(w, d, 0):
        m.doorway(30, 100, 200, "35586b", lamp=-1)
        m.window(-210, 160, 92, 80, shutter="efe3d1", flowers=True)
        m.window(235, 160, 80, 80, shutter="efe3d1")
        # A lean-to porch on two posts.
        m.lean(230, -130, 232, 0, 272, "oldslate", rows=3, cols=3)
    for s in sides:
        m.put(30 + s * 100, -d / 2 - 118, 0, 12, 12, 226, "beam")
    m.chimney(-180, 60, 380, 230)
    for x, s in ((200, 1.0), (252, 1.15)):
        sack(m, x, -345, 0, s)
    sack(m, 226, -385, 0, 0.9, open_top="wheat")
    m.drum(-300, -350, 0, 62, 20, "stone", 14)
    m.drum(-300, -350, 20, 12, 6, "black", 8)
    m.solid(0, 0, w, d, 400)
    return m


def house4():
    """Farmhouse with a wool loft: an L with an outside stair, a hoist and a cart door."""
    m = Asset("House4")
    w, d = 760, 560
    plinth(m, w, d, 40)
    storey(m, w, d, 40, 230, "lime", gap=62, skip=((-160, -50),))
    m.gable(w, d, 270, 300, "slate", wall="lime")
    with m.at(330, -110, 0):
        ww, dd = 420, 780
        m.put(0, 0, 0, ww, dd, 250, "stone")
        for k in (0, 1, 3):
            with m.face(ww, dd, k):
                m.stones(ww if k == 0 else dd, 0, 250, "stone", 36, 0.55)
        m.quoins(ww, dd, 0, 250, "cap")
        jetty(m, ww, dd, 252, 12)
        storey(m, ww + 24, dd + 24, 252, 200, "rose", gap=48, brace=70)
        with m.at(turn=90):
            m.gable(dd + 24, ww + 24, 452, 260, "slate", wall="rose")
        with m.face(ww, dd, 0):
            m.doorway(0, 190, 205, "wood", arch=30, double=True, main=False, step=None)
        with m.face(ww + 24, dd + 24, 0):
            m.doorway(0, 96, 150, "wood", main=False, step=None, z=275)
            m.box(0, -60, 560, 16, 130, 16, "beam")
            m.box(0, -110, 505, 3, 3, 100, "straw")
            bale(m, 0, -110, 415, 74, 48, 44, "wool", "beam")
            m.window(0, 600, 50, 60)
            for s in sides:
                m.beam((s * 170, -4, 462), (s * 50, -4, 620), 10, "beam", 5)
        m.solid(0, 0, ww, dd, 500)
    with m.face(w, d, 0):
        m.doorway(-105, 100, 200, "37584a", lamp=-1)
        m.window(-275, 160, 96, 84, bars=(2, 1), shutter="37584a", flowers=True)
        m.window(40, 160, 70, 80)
    m.dormer(-190, -230, 325, 130, 105, 190, "slate", "lime")
    m.chimney(-290, 60, 380, 280)
    m.solid(0, 0, w, d, 420)
    return m


def shopfront(m, w, z=200, out=95, cloth=("b5472f", "efe2c4"), gap=0, top="wheat"):
    """A let-down board under an awning, the way a wool town traded: the shop is the open window."""
    m.box(0, 24, 142, w, 70, 130, "black")
    m.box(0, 52, 142, w - 10, 6, 122, "d9a65a", lit=False)
    for s in sides:
        m.box(s * (w / 2 + 5), -3, 128, 14, 18, 176, "beam")
    m.box(0, -3, 214, w + 24, 18, 14, "beam")
    m.box(0, -34, 76, w, 74, 9, "board")
    for x in spaced(w - 30, 3):
        m.beam((x, 0, 40), (x, -58, 70), 8, "beam")
    m.awning(0, 240, w + 40, out, cloth)


def shop0():
    """Clothier: bolts of dyed cloth on the board and a fleece sign."""
    m = Asset("Shop0")
    w, d = 780, 620
    plinth(m, w, d)
    storey(m, w, d, 36, 232, "lime", gap=52, skip=((-320, 130), (190, 320)))
    jetty(m, w, d, 270, 18)
    storey(m, w + 36, d + 36, 268, 205, "lime", brace=70)
    m.gable(w + 36, d + 36, 473, 280, "tile", wall="lime")
    with m.face(w, d, 0):
        with m.at(-100, 0, 0):
            shopfront(m, 400, cloth=("37584a", "efe2c4"))
            for i in range(9):
                m.box(-172 + i * 43, -36, 91, 34, 58, 20, "cloth")
                if i % 2:
                    m.box(-172 + i * 43, -30, 108, 32, 44, 15, "cloth")
            for i in range(6):
                m.box(-155 + i * 62, 34, 160, 44, 8, 84, "cloth")
        m.doorway(255, 100, 200, "8a3f32")
        m.sign(150, 330, "37584a", FLEECE, INK, 86, 58)
        m.light(-100, -60, 190, "ffc27a")
    with m.face(w + 36, d + 36, 0):
        for x in (-250, 0, 250):
            oriel(m, x, 380, 126, 92, 4, lit=x != 0)
    m.dormer(-160, -220, 550, 130, 105, 200, "tile", "lime")
    m.dormer(160, -220, 550, 130, 105, 200, "tile", "lime")
    m.chimney(300, 80, 540, 290)
    for i, c in enumerate(("cloth", "wool", "cloth")):
        with m.at(-330 + i * 40, -365, 0):
            m.drum(0, 0, 0, 15, 95, c, 8)
            m.drum(0, 0, 95, 5, 8, "wood", 6)
    m.solid(0, 0, w, d, 470)
    m.solid(-100, -d / 2 - 36, 410, 76, 110)
    return m


def shop1():
    """Corn chandler: scales on the counter, open sacks and a gable full of grain doors."""
    m = Asset("Shop1")
    w, d = 640, 700
    plinth(m, w, d)
    storey(m, w, d, 36, 240, "ochre", gap=46, skip=((-150, 270), (-280, -170)))
    jetty(m, w, d, 278, 20)
    storey(m, w + 40, d + 40, 276, 190, "ochre", gap=46, brace=64)
    with m.at(turn=90):
        m.gable(d + 40, w + 40, 466, 330, "slate", wall="ochre", side=46)
    with m.face(w, d, 0):
        m.doorway(-222, 98, 200, "37584a")
        with m.at(70, 0, 0):
            shopfront(m, 380, cloth=("d8a23c", "efe2c4"))
            scales(m, 0, -40, 81, 1.5)
            for x, g in ((-130, "wheat"), (-70, "c98d52"), (80, "efe2c4"), (140, "8f6b3a")):
                m.box(x, -40, 92, 46, 46, 20, "wood")
                m.box(x, -40, 102, 38, 38, 8, g)
        m.light(70, -60, 190, "ffc27a")
        m.sign(-120, 330, "8a3f32", SHEAF, INK, 86, 60)
    with m.face(w + 40, d + 40, 0):
        for x in (-215, 215):
            m.window(x, 376, 84, 84, bars=(2, 1), shutter="8a3f32")
        m.doorway(0, 100, 140, "wood", main=False, step=None, z=296)
        m.window(0, 600, 70, 84, bars=(2, 1))
        for s in sides:
            m.beam((s * 250, -4, 480), (s * 60, -4, 690), 11, "beam", 5)
        m.box(0, -46, 720, 15, 110, 15, "beam")
        m.box(0, -92, 670, 3, 3, 90, "straw")
        sack(m, 0, -92, 580, 1.0)
    for x, g in ((-60, "wheat"), (0, "c98d52"), (62, "wheat")):
        sack(m, 70 + x * 1.6, -470, 0, 1.05, open_top=g)
    m.solid(0, 0, w, d, 470)
    m.solid(70, -d / 2 - 70, 390, 130, 100)
    return m


def shop2():
    """Cooper and cider seller: an open-fronted workshop with casks to the eaves."""
    m = Asset("Shop2")
    w, d = 900, 560
    plinth(m, w, d)
    m.put(0, 140, 36, w, 280, 240, "lime")
    with m.at(280, 0, 0):
        storey(m, 340, d, 36, 240, "rose", gap=48, skip=((-60, 60),))
    for x in (-442, -262, -82, 98):
        m.put(x, -d / 2 + 10, 0, 18, 18, 276, "beam")
        for s in sides:
            m.beam((x, -d / 2 + 10, 205), (x + s * 55, -d / 2 + 10, 268), 10, "beam")
    m.box(-170, -d / 2 + 10, 268, 560, 20, 20, "beam")
    m.put(-170, -140, 36, 540, 270, 4, "board")
    m.gable(w, d, 276, 300, "oldslate", wall="lime")
    for i in range(5):
        with m.at(-405 + i * 100, -40, 78):
            cask(m, 40)
    for i in range(4):
        with m.at(-355 + i * 100, -40, 148):
            cask(m, 38, color="wood", lid="board")
    with m.face(w, d, 0):
        with m.at(280, 0, 0):
            m.doorway(0, 100, 200, "35586b", lamp=1)
        m.sign(125, 262, "8a3f32", TANKARD, INK, 90, 60)
        m.light(-170, -30, 220, "ffc27a")
        m.awning(-170, 300, 520, 90, ("b5472f", "efe2c4"), drop=30)
    for x, z in ((-390, 42), (-304, 42), (-347, 114)):
        with m.at(x, -350, z):
            cask(m, 41, 84)
    m.box(-347, -396, 34, 6, 14, 6, "brass")
    m.put(-347, -350, 0, 190, 70, 9, "beam")
    counter(m, -120, -325, 210, 54, ware=lambda: [m.drum(x, 0, 0, 8, 18, "brass", 8) for x in (-80, -50, 40, 75)])
    barrel(m, 40, -345, 27, 74)
    barrel(m, 72, -400, 24, 66)
    m.dormer(280, -230, 335, 130, 105, 190, "oldslate", "rose")
    m.chimney(380, 90, 380, 270)
    m.solid(0, 0, w, d, 400)
    m.solid(-347, -350, 190, 84, 150)
    m.solid(-120, -325, 220, 64, 104)
    m.solid(56, -370, 90, 110, 74)
    return m


def inn():
    """The Fleece: a galleried front between two gabled wings, with a cart arch."""
    m = Asset("Inn")
    w, d = 1560, 760
    plinth(m, w, d)
    storey(m, w, d, 36, 240, "lime", gap=60, posts=3, skip=((-70, 70), (-420, -160), (160, 420)))
    m.put(0, -d / 2 - 50, 262, 760, 130, 14, "wood")
    storey(m, w, d, 276, 225, "lime", gap=52, brace=0)
    m.gable(w, d, 501, 330, "slate", wall="lime", cols=12)
    # The gallery rail and its posts.
    for x in spaced(740, 7):
        m.put(x, -d / 2 - 108, 0 if x else 276, 14, 14, 480 if x else 60, "beam")
    for z in (300, 342):
        m.box(0, -d / 2 - 108, z, 750, 9, 9, "beam")
    for x in spaced(720, 28):
        m.put(x, -d / 2 - 108, 296, 7, 5, 44, "wood")
    m.lean(790, -d / 2 - 135, 470, -d / 2 + 20, 520, "slate", rows=3)
    for s in sides:
        with m.at(s * 585, -90, 0):
            ww, dd = 420, 780
            plinth(m, ww, dd)
            storey(m, ww, dd, 36, 240, "ochre", gap=46)
            jetty(m, ww, dd, 278, 18)
            storey(m, ww + 36, dd + 36, 276, 225, "ochre", gap=46, brace=64)
            with m.at(turn=90):
                m.gable(dd + 36, ww + 36, 501, 270, "slate", wall="ochre", side=44)
            with m.face(ww, dd, 0):
                oriel(m, 0, 160, 230, 100, 6)
            with m.face(ww + 36, dd + 36, 0):
                oriel(m, 0, 392, 200, 100, 5, shutter="8a3f32")
                m.window(0, 610, 56, 66)
                for t in sides:
                    m.beam((t * 170, -4, 512), (t * 50, -4, 680), 10, "beam", 5)
            m.solid(0, 0, ww, dd, 500)
    with m.face(w, d, 0):
        m.doorway(0, 150, 215, "8a3f32", double=True, lamp=1, glass=True)
        for x in (-285, 285):
            m.window(x, 160, 170, 100, bars=(4, 1), flowers=True)
        for x in (-270, -90, 90, 270):
            m.window(x, 385, 70, 100, lit=x != 90)
    with m.at(0, -d / 2 - 112, 0):
        m.box(0, -8, 405, 300, 12, 70, "8a3f32")
        m.emblem(-95, -16, 405, FLEECE, 9, INK)
        m.emblem(95, -16, 405, TANKARD, 9, INK)
        m.emblem(0, -16, 405, SHEAF, 8.5, INK)
    m.chimney(-320, 120, 640, 320)
    m.chimney(330, 120, 640, 320)
    for x in (-160, 160):
        table(m, x * 1.55, -d / 2 - 190, 150, 64, benches=False)
        m.solid(x * 1.55, -d / 2 - 190, 150, 64, 76)
    for x in (-345, -300):
        barrel(m, x, -d / 2 - 55, 25, 70)
    m.solid(0, 0, w, d, 520)
    return m


def hall():
    """Hearth Wardens: a great barn-hall with a smoking hearth louvre and green banners."""
    m = Asset("Hall")
    w, d = 2100, 1240
    m.put(0, 0, 0, w + 30, d + 30, 110, "stone")
    for k in (0, 1, 3):
        with m.face(w + 30, d + 30, k):
            m.stones(w if k == 0 else d, 0, 110, "stone", 36, 0.6)
    storey(m, w, d, 110, 290, "lime", gap=66, posts=4, rails=(0, 0.55, 1), brace=110, skip=((-190, 190),))
    m.put(0, 0, 398, w + 26, d + 26, 16, "beam")
    top = m.gable(w, d, 410, 560, "slate", wall="lime", over=36, side=44, cols=20, rows=16, capsize=30)
    # The hearth louvre on the ridge.
    m.put(0, 0, top - 60, 300, 230, 60, "beam")
    for x in spaced(260, 5):
        for s in sides:
            m.put(x, s * 95, top, 16, 16, 120, "beam")
    m.box(0, 0, top + 55, 220, 150, 90, "fire")
    m.light(0, -160, top + 70, "ff9a4a")
    with m.at(0, 0, 0):
        m.gable(290, 230, top + 120, 120, "slate", over=26, side=26, rows=3, cols=3, wall="lime")
    # The porch: a two-storey gable with the emblem.
    with m.at(0, -d / 2 - 90, 0):
        ww, dd = 470, 320
        for s in sides:
            m.put(s * (ww / 2 - 26), -dd / 2 + 26, 0, 52, 52, 280, "stone")
            m.put(s * (ww / 2 - 26), 60, 0, 52, dd - 120, 280, "stone")
            with m.face(ww, dd, 0):
                m.stones(52, 0, 280, "cap", 32, 0.6, s * (ww / 2 - 26))
        m.box(0, -dd / 2 + 24, 262, ww, 44, 34, "beam")
        for s in sides:
            m.beam((s * 175, -dd / 2 + 24, 180), (s * 90, -dd / 2 + 24, 250), 18, "beam", 20)
        jetty(m, ww, dd, 288, 16)
        storey(m, ww + 32, dd + 32, 286, 210, "lime", gap=46)
        with m.at(0, 100, 0):
            with m.at(turn=90):
                m.gable(dd + 232, ww + 32, 496, 300, "slate", wall="lime", side=44)
        with m.face(ww + 32, dd + 32, 0):
            m.box(0, -7, 392, 176, 8, 168, GREEN)
            for s in sides:
                m.box(s * 92, -8, 392, 9, 12, 180, "gold")
                m.window(s * 175, 392, 70, 110, bars=(1, 2))
            m.box(0, -8, 480, 194, 12, 9, "gold")
            m.box(0, -8, 304, 194, 12, 9, "gold")
            m.emblem(0, -13, 392, HEARTH, 14, HEARTH_INK)
            m.window(0, 620, 70, 90, bars=(2, 1))
            for s in sides:
                m.beam((s * 235, -5, 508), (s * 50, -5, 715), 13, "beam", 6)
    with m.face(w, d, 0):
        m.doorway(0, 200, 235, GREEN, double=True, main=False, z=8)
        for s in sides:
            for x in (380, 640, 900):
                m.window(s * x, 280, 120, 150, bars=(3, 2), frame="beam")
            for x in (510, 770):
                m.banner(s * x, 385, 84, 220, GREEN, "gold", HEARTH, HEARTH_INK, y=-16)
            m.lantern(s * 285, -200, 200)
    m.stairs(0, -d / 2 - 300, 330, 1, 9, 60, "cap")
    m.enter(0, -d / 2 - 330)
    for s in sides:
        m.chimney(s * 800, 160, 600, 420, size=80)
        m.dormer(s * 430, -470, 560, 170, 140, 260, "slate", "lime")
        m.dormer(s * 780, -470, 560, 170, 140, 260, "slate", "lime")
        for i in range(4):
            m.box(s * (1010 - (i % 2) * 30), -d / 2 - 60 - i * 5, 18 + i * 30, 90, 30, 28, "wood")
        m.solid(s * 209, -d / 2 - 90, 60, 320, 480)
    m.solid(0, 0, w, d, 600)
    return m


def court():
    """The Moot: a guildhall raised over an open grain market, two cross wings and a bell turret with scales."""
    m = Asset("Court")
    w, d = 2300, 1200
    # Ground floor: an open arcade of oak posts over a paved corn floor, closed at the back.
    m.put(0, 0, 0, w + 40, d + 40, 12, "paving")
    m.put(0, 330, 0, w, 540, 340, "ochre")
    for x in spaced(w - 40, 9):
        if abs(x) < 10:
            continue
        for y in (-d / 2 + 24, -200):
            m.put(x, y, 0, 50, 50, 26, "cap")
            m.put(x, y, 26, 34, 34, 300, "beam")
            for s in sides:
                m.beam((x, y, 230), (x + s * 95, y, 325), 16, "beam", 20)
    m.box(0, -d / 2 + 24, 330, w, 40, 26, "beam")
    with m.at(0, 60, 0):
        with m.face(w, 0.1, 0):
            for x in spaced(w - 360, 6):
                if abs(x) > 250:
                    m.window(x, 180, 110, 120, bars=(2, 1))
    for x, g in ((-820, "wheat"), (-600, "c98d52"), (-380, "wheat"), (400, "efe2c4"), (620, "wheat"), (840, "8f6b3a")):
        m.put(x, -330, 12, 130, 110, 52, "wood")
        m.put(x, -330, 60, 116, 96, 14, g)
        sack(m, x + 80, -420, 12, 1.0, open_top=g)
    # The jettied council floor.
    jetty(m, w, d, 360, 34)
    storey(m, w + 68, d + 68, 358, 280, "lime", gap=50, posts=4, brace=100, rails=(0, 0.12, 1))
    with m.face(w + 68, d + 68, 0):
        for x in (-620, -400, 400, 620):
            oriel(m, x, 510, 160, 130, 5)
    m.gable(w + 68, d + 68, 638, 520, "slate", wall="lime", over=34, cols=16, rows=13, capsize=30)
    for s in sides:
        with m.at(s * 1190, -150, 0):
            ww, dd = 640, 1560
            m.put(0, 0, 0, ww, dd, 340, "stone")
            for k in (0, 1, 3):
                with m.face(ww, dd, k):
                    m.stones(ww if k == 0 else dd, 0, 340, "stone", 38, 0.45)
            m.quoins(ww, dd, 0, 340, "cap", 56, 38)
            with m.face(ww, dd, 0):
                m.window(0, 170, 170, 130, bars=(3, 1), arch=70, frame="cap", sill="cap")
                for t in sides:
                    m.window(t * 205, 170, 80, 120, arch=36, frame="cap", sill="cap")
            jetty(m, ww, dd, 352, 30)
            storey(m, ww + 60, dd + 60, 350, 290, "rose", gap=48, brace=100, rails=(0, 0.12, 1))
            jetty(m, ww + 60, dd + 60, 646, 18)
            with m.at(turn=90):
                m.gable(dd + 96, ww + 96, 652, 480, "slate", wall="rose", side=44, cols=8)
            with m.face(ww + 60, dd + 60, 0):
                oriel(m, 0, 505, 300, 150, 7)
                for t in sides:
                    m.window(t * 250, 505, 80, 130, bars=(1, 2))
            with m.face(ww + 96, dd + 96, 0):
                m.window(0, 800, 150, 130, bars=(3, 1))
                m.box(0, -5, 722, 560, 8, 14, "beam")
                m.box(0, -5, 892, 330, 8, 14, "beam")
                for t in sides:
                    m.beam((t * 340, -5, 668), (t * 60, -5, 1040), 16, "beam", 7)
                    for q in (130, 190, 250):
                        m.box(t * q, -4, 800 - (q - 130) * 0.6, 11, 6, 150 - (q - 130) * 1.2, "beam")
            m.solid(0, 0, ww, dd, 640)
    # The gate gable with the stair up to the moot chamber.
    with m.at(0, -d / 2 - 60, 0):
        ww, dd = 560, 420
        for s in sides:
            m.put(s * 235, 0, 0, 90, dd, 360, "stone")
            with m.face(ww, dd, 0):
                m.stones(90, 0, 350, "cap", 36, 0.65, s * 235)
            m.solid(s * 235, 0, 90, dd, 360)
        m.box(0, -dd / 2 + 20, 336, 390, 36, 44, "beam")
        for s in sides:
            m.beam((s * 185, -dd / 2 + 20, 215), (s * 80, -dd / 2 + 20, 322), 22, "beam", 26)
        jetty(m, ww, dd, 366, 24)
        storey(m, ww + 48, dd + 48, 364, 300, "lime", gap=48, rails=(0, 0.12, 1))
        with m.at(0, 200, 0), m.at(turn=90):
            m.gable(dd + 448, ww + 48, 664, 420, "slate", wall="lime", side=54, cols=7)
        with m.face(ww + 48, dd + 48, 0):
            oriel(m, 0, 520, 300, 160, 7)
            for s in sides:
                m.window(s * 235, 520, 80, 140, bars=(1, 2))
                m.beam((s * 290, -5, 680), (s * 60, -5, 985), 16, "beam", 7)
            # Gilt scales over the oriel.
            m.box(0, -14, 790, 180, 8, 11, "gold")
            m.box(0, -14, 770, 12, 8, 130, "gold")
            for s in sides:
                m.box(s * 84, -14, 748, 4, 6, 78, "gold")
                m.box(s * 84, -15, 706, 62, 14, 10, "gold")
                m.box(s * 84, -15, 715, 30, 10, 12, "wheat")
    m.enter(0, -d / 2 - 330)
    with m.at(0, 60, 0), m.face(400, 0.1, 0):
        m.doorway(0, 210, 250, "8a3f32", double=True, main=False, step=None)
    # The bell turret.
    with m.at(0, 120, 0):
        m.put(0, 0, 1000, 330, 330, 330, "lime")
        for k in (0, 1, 3):
            with m.face(330, 330, k, 1000):
                m.timber(330, 60, 270, 48, 3, brace=60, rails=(0, 0.45, 1))
        with m.face(330, 330, 0, 1000):
            m.prism([(74 * sin(tau * i / 16) * -1, 245 - 74 * cos(tau * i / 16) * -1) for i in range(16)][::-1], -13, -4, "gold")
            m.prism([(64 * -sin(tau * i / 16), 245 + 64 * cos(tau * i / 16)) for i in range(16)][::-1], -16, -12, "linen")
            m.box(0, -18, 266, 6, 4, 46, "black")
            m.box(16, -18, 245, 36, 4, 6, "black")
        m.put(0, 0, 1330, 380, 380, 18, "beam")
        for s in sides:
            for t in sides:
                m.put(s * 150, t * 150, 1348, 26, 26, 150, "beam")
        m.drum(0, 0, 1385, 62, 60, "brass", 10, 34)
        m.put(0, 0, 1445, 14, 14, 50, "iron")
        m.put(0, 0, 1498, 380, 380, 16, "beam")
        m.cone(0, 0, 1514, 250, 420, "slate", 8, 8)
    for x in (-760, 760):
        m.chimney(x, 260, 860, 380, size=80)
    for x in (-720, -420, 420, 720):
        m.dormer(x, -440, 800, 160, 140, 260, "slate", "lime")
    for s in sides:
        m.lantern(s * 235, -d / 2 - 300, 230)
    m.solid(0, 330, w, 540, 640)
    for x in spaced(w - 40, 9):
        if abs(x) > 300:
            m.solid(x, -d / 2 + 24, 50, 50, 330)
    for s in sides:
        m.solid(s * 610, -340, 600, 160, 80)
    return m


def landmark():
    """The Great Scales of Wickbarrow: a weigh-beam under its own roof, grain on one side, bronze weights on the other."""
    m = Asset("Landmark")
    m.drum(0, 0, 0, 470, 16, "paving", 16)
    m.ring(0, 0, 0, 440, 46, 30, "cap", 24)
    m.drum(0, 0, 16, 340, 18, "stone", 16)
    m.drum(0, 0, 34, 170, 40, "cap", 12)
    for s in sides:
        m.put(s * 62, 0, 70, 44, 60, 640, "beam")
        m.beam((s * 150, 0, 74), (s * 70, 0, 330), 26, "beam")
        for t in sides:
            m.beam((s * 62, t * 130, 74), (s * 62, t * 26, 300), 22, "beam")
    m.box(0, 0, 330, 180, 70, 26, "wood")
    m.box(0, 0, 700, 190, 80, 28, "wood")
    # The beam, tilted a little towards the grain.
    lean = 0.06
    m.box(0, 0, 610, 900, 34, 44, "wood", ry=-lean)
    m.box(0, 0, 610, 60, 74, 60, "brass")
    for s in sides:
        z = 610 + s * 440 * lean
        m.box(s * 435, 0, z, 34, 46, 60, "brass")
        for i in sides:
            for j in sides:
                m.beam((s * 435, 0, z - 26), (s * 435 + i * 105, j * 105, z - 330), 5, "iron")
        m.put(s * 435, 0, z - 352, 250, 250, 16, "wood")
        m.put(s * 435, 0, z - 358, 262, 262, 8, "iron")
        with m.at(s * 435, 0, z - 336):
            if s < 0:
                for i, j, g in ((-60, 40, None), (0, 50, None), (62, 40, None), (-34, -30, "wheat"), (36, -34, "wheat")):
                    sack(m, i, j, 0, 1.25, open_top=g)
                sack(m, 0, 40, 48, 1.1)
            else:
                for i, j, r in ((-55, 30, 38), (45, 40, 32), (0, -45, 42)):
                    m.drum(i, j, 0, r, r * 1.5, "brass", 8, r * 0.75)
                    m.drum(i, j, r * 1.5, r * 0.3, 16, "brass", 6)
    with m.at(0, 0, 0):
        m.hip(330, 190, 726, 130, "slate", over=60, ridge=140, rows=4, cols=5)
    m.finial(0, 0, 890, "gold", 1.4)
    with m.at(0, -40, 0):
        m.banner(0, 560, 92, 210, GREEN, "gold", SHEAF, INK, y=-14)
    for i in range(6):
        a = tau * (i + 0.5) / 6
        m.put(390 * cos(a), 390 * sin(a), 16, 34, 34, 70, "cap")
        m.lantern(390 * cos(a), 390 * sin(a), 108)
    m.solid(0, 0, 300, 280, 700)
    for s in sides:
        m.solid(s * 435, 0, 260, 260, 420)
    return m


def tower():
    """Flood-watch tower: stone foot, studded lookout and slate cap."""
    m = Asset("Tower")
    s = 440
    for i in range(4):
        q = s - i * 14
        m.put(0, 0, i * 150, q, q, 150, "stone")
        for k in (0, 1, 3):
            with m.face(q, q, k, i * 150):
                m.stones(q, 0, 150, "stone", 38, 0.6)
        m.quoins(q, q, i * 150, 150, "cap", 50, 38)
    jetty(m, 398, 398, 612, 34)
    storey(m, 466, 466, 610, 220, "lime", gap=46, brace=80, rails=(0, 0.4, 1))
    with m.face(466, 466, 0):
        for x in (-130, 0, 130):
            m.window(x, 755, 70, 96, bars=(1, 1))
    m.hip(466, 466, 830, 380, "slate", over=50, ridge=0, rows=8, cols=5)
    m.finial(0, 0, 1220, "gold", 1.6)
    with m.face(s, s, 0):
        m.doorway(0, 100, 200, "wood", arch=36, frame="cap", lamp=1)
        m.window(0, 380, 40, 90, arch=24, frame="cap", sill="cap")
        m.window(0, 530, 40, 80, arch=24, frame="cap", sill="cap", lit=False)
        for i in range(8):
            m.box(180, -10, 40 + i * 48, 26, 8, 8 if i % 2 else 22, "linen" if i % 2 else "8a3f32")
    m.solid(0, 0, s, s, 900)
    return m


def wall_tower():
    m = Asset("WallTower")
    s = 500
    m.put(0, 0, 0, s, s, 640, "stone")
    for k in (0, 1, 3):
        with m.face(s, s, k):
            m.stones(s, 0, 640, "stone", 40, 0.55)
    m.quoins(s, s, 0, 640, "cap", 60, 40)
    m.put(0, 0, 640, s + 50, s + 50, 26, "cap")
    for k in range(4):
        with m.face(s + 50, s + 50, k):
            m.crenels(s + 50, 666, "stone", 60, 56, 36, y=18)
    m.put(0, 0, 666, 300, 300, 150, "lime")
    with m.face(300, 300, 0, 666):
        m.timber(300, 0, 150, 48, 3)
    m.hip(300, 300, 816, 250, "slate", over=44, ridge=0, rows=6, cols=4)
    with m.face(s, s, 0):
        for z in (230, 450):
            m.window(0, z, 34, 110, arch=20, frame="cap", sill="cap", lit=z > 300)
        m.banner(-140, 560, 80, 220, "8a3f32", "gold", SHEAF, INK, y=-14)
        m.banner(140, 560, 80, 220, "8a3f32", "gold", SHEAF, INK, y=-14)
    m.solid(0, 0, s, s, 700)
    return m


def wall():
    """8 m of flood wall: stone below, a roofed timber walk above."""
    m = Asset("Wall", (800, 200))
    m.put(0, 0, 0, 800, 140, 330, "stone")
    with m.face(800, 140, 0):
        m.stones(800, 0, 330, "stone", 40, 0.6)
        for x in (-300, -100, 100, 300):
            m.put(x, -16, 0, 50, 40, 230, "stone")
            m.prism([(x - 25, 230), (x + 25, 230), (x + 25, 262), (x - 25, 262)], -14, 4, "cap")
    with m.face(800, 140, 2):
        m.stones(800, 0, 330, "stone", 40, 0.25)
    m.put(0, 0, 330, 800, 170, 16, "wood")
    m.put(0, -72, 346, 800, 14, 62, "board")
    for x in spaced(760, 5):
        for s in sides:
            m.put(x, s * 72, 346, 14, 14, 150, "beam")
    for x in spaced(700, 14):
        m.put(x, -80, 346, 7, 5, 62, "beam")
    m.gable(800, 150, 490, 90, "slate", over=20, side=0, rows=3, cols=7, edge=None, cap="beam")
    m.solid(0, 0, 800, 170, 560)
    return m


def gate():
    m = Asset("Gate", (800, 460))
    for s in sides:
        m.put(s * 305, 0, 0, 190, 420, 420, "stone")
        with m.at(s * 305), m.face(190, 420, 0):
            m.stones(190, 0, 420, "stone", 40, 0.6)
        with m.at(s * 305):
            m.quoins(190, 420, 0, 420, "cap", 52, 40)
        m.lantern(s * 305, -240, 250, hook=True)
        m.solid(s * 305, 0, 190, 420, 500)
        m.put(s * 200, 60, 0, 12, 170, 330, "wood")
    with m.face(420, 420, 0):
        m.voussoirs(0, 0, 412, 230, 150, "cap", 30, 10, 60, jambs=False)
        for i in range(7):
            u = -180 + i * 60
            top = 230 + 150 * max(0, 1 - (u / 206) ** 2) ** 0.5
            m.put(u, 210, top, 60, 400, 432 - top, "stone")
    jetty(m, 760, 400, 432, 20)
    m.put(0, 0, 428, 800, 440, 14, "beam")
    storey(m, 780, 440, 442, 200, "lime", gap=48, brace=70)
    m.gable(780, 440, 642, 250, "slate", wall="lime", side=10, over=40)
    with m.face(780, 440, 0):
        for x in (-280, -160, 160, 280):
            m.window(x, 545, 66, 90)
        m.box(0, -9, 545, 150, 10, 150, "8a3f32")
        m.emblem(0, -16, 545, SHEAF, 17, INK)
    m.dormer(0, -190, 690, 150, 120, 200, "slate", "lime")
    return m


def well():
    """A covered town well with a windlass."""
    m = Asset("Well")
    m.drum(0, 0, 0, 170, 10, "paving", 14)
    m.ring(0, 0, 10, 92, 30, 34, "stone", 12)
    m.ring(0, 0, 44, 92, 30, 30, "stone", 12, start=0.26)
    m.ring(0, 0, 74, 92, 38, 12, "cap", 12)
    m.drum(0, 0, 10, 80, 44, "water", 12)
    for s in sides:
        m.put(s * 122, 0, 10, 20, 24, 240, "beam")
        m.beam((s * 122, 0, 190), (s * 66, 0, 248), 11, "beam")
        m.beam((s * 122, -60, 12), (s * 122, -10, 110), 11, "beam")
    m.box(0, 0, 160, 250, 13, 13, "wood")
    m.box(0, 0, 160, 80, 24, 24, "straw")
    m.box(142, 0, 160, 10, 60, 10, "iron")
    m.box(14, 0, 120, 3, 3, 70, "straw")
    m.drum(14, 0, 78, 17, 28, "board", 8, 20)
    m.gable(260, 170, 250, 110, "slate", over=30, side=26, rows=4, cols=4, wall=None)
    pot(m, -140, -96, 10, 16, 30, "clay", "flower")
    m.solid(0, 0, 240, 210, 230)
    return m


def stall0():
    def goods(m):
        for i, g in enumerate(("c2402f", "wheat", "6f9a3a", "d86a35", "8a4a7a")):
            m.box(-112 + i * 56, -40, 90, 52, 78, 14, "wood", rx=0.2)
            with m.at(-112 + i * 56, -40, 92):
                pile(m, 0, 0, 0, 44, 66, g, 15)
        basket(m, -110, -112, 0, 24, "6f9a3a")
        basket(m, 90, -112, 0, 24, "wheat")
    return make_stall("Stall0", goods, ("b5472f", "efe2c4"))


def stall1():
    def goods(m):
        for i in range(6):
            m.box(-115 + i * 46, -36, 91, 38, 74, 18, "cloth")
            m.box(-115 + i * 46, -30, 107, 36, 56, 14, "cloth")
        m.box(0, 66, 200, 260, 6, 6, "wood")
        for i in range(5):
            m.box(-100 + i * 50, 66, 158, 42, 5, 80, "cloth")
        bale(m, -80, -118, 0, 76, 44, 40, "wool", "beam")
        for x in (60, 100):
            with m.at(x, -112):
                m.drum(0, 0, 0, 16, 26, "wool", 8)
                m.drum(0, 0, 26, 12, 12, "wool", 8, 4)
    return make_stall("Stall1", goods, ("37584a", "efe2c4"))


def lamp():
    m = Asset("Lamp")
    m.put(0, 0, 0, 44, 44, 34, "stone")
    m.put(0, 0, 34, 52, 52, 9, "cap")
    m.put(0, 0, 43, 17, 17, 220, "beam")
    m.box(0, -28, 252, 13, 84, 13, "beam")
    m.beam((0, -4, 200), (0, -48, 246), 9, "beam")
    m.box(0, -60, 238, 4, 4, 18, "iron")
    m.lantern(0, -60, 204, s=1.15)
    m.box(0, 0, 268, 30, 30, 9, "slate")
    m.solid(0, 0, 44, 44, 260)
    return m


def fence():
    m = Asset("Fence", (400, 24))
    for x in (-188, -63, 63, 188):
        m.put(x, 0, 0, 14, 16, 104, "beam")
        m.put(x, 0, 104, 18, 20, 6, "wood")
    for z in (34, 62, 90):
        m.box(0, -2 if z != 62 else 3, z, 400, 7, 11, "wood", ry=0.012 * (1 if z == 62 else -1))
    m.solid(0, 0, 400, 24, 110)
    return m


def prop0():
    """A wool wagon loaded with fleeces."""
    m = Asset("Prop0")

    def load():
        for i, (x, y) in enumerate(((-22, -50), (24, -50), (-22, 5), (24, 5), (-22, 58), (24, 58))):
            bale(m, x, y, 0, 46, 52, 44, "wool", "beam")
        for y in (-24, 32):
            bale(m, 0, y, 44, 60, 50, 38, "wool", "beam")
    cart(m, 0, 0, 14, load)
    m.solid(0, 0, 150, 200, 130)
    return m


def prop1():
    """Weighing out grain: a tripod scale, sacks and measures."""
    m = Asset("Prop1")
    for i in range(3):
        a = tau * i / 3 + 0.5
        m.beam((70 * cos(a), 70 * sin(a), 0), (0, 0, 200), 9, "beam")
    m.box(0, -4, 176, 150, 7, 8, "wood", ry=0.08)
    for s, z in ((-1, 104), (1, 92)):
        m.box(s * 70, -4, z + 34, 3, 3, 74, "iron")
        m.drum(s * 70, -4, z - 8, 18, 9, "brass", 10, 30)
        m.drum(s * 70, -4, z, 22, 12, "wheat", 8, 8) if s > 0 else m.drum(s * 70, -4, z, 12, 24, "brass", 8, 9)
    for x, y, s, g in ((-110, 50, 1.2, None), (-70, 80, 1.1, None), (115, 40, 1.2, "wheat"), (95, -70, 1.0, "c98d52")):
        sack(m, x, y, 0, s, open_top=g)
    barrel(m, -100, -70, 22, 40)
    m.solid(0, 0, 230, 160, 90)
    return m


def prop2():
    """Dyed cloth drying on a tenter frame."""
    m = Asset("Prop2")
    for x in (-190, 0, 190):
        m.put(x, 0, 0, 12, 12, 170, "beam")
        m.beam((x, 50, 0), (x, 4, 100), 8, "wood")
    for z in (60, 162):
        m.box(0, 0, z, 400, 8, 9, "wood")
    for x, c in ((-143, "b5472f"), (-48, "d8a23c"), (48, "3d5f86"), (143, "3f6a4a")):
        m.box(x, -5, 111, 84, 4, 92, c)
        m.box(x, -8, 96, 84, 4, 6, "efe2c4")
    barrel(m, -140, -60, 34, 44, lid="b5472f")
    barrel(m, 130, -56, 34, 44, lid="3d5f86")
    m.solid(0, -10, 390, 60, 170)
    return m


def prop3():
    """Hay wain under a rick of sheaves."""
    m = Asset("Prop3")
    for i in range(4):
        for j in range(3 - i // 2):
            m.box(-75 + j * 75 + (i // 2) * 37, (i % 2) * 60 - 30, 28 + (i // 2) * 50, 72, 56, 50, "wheat")
    for x, y in ((130, -40), (165, 10), (120, 40), (150, -5)):
        m.drum(x, y, 0, 18, 44, "wheat", 7, 9)
        m.drum(x, y, 44, 10, 6, "beam", 7)
        m.drum(x, y, 50, 9, 46, "wheat", 7, 26)
    m.beam((-140, -70, 0), (-96, -20, 150), 6, "wood")
    m.box(-94, -18, 158, 36, 5, 5, "iron")
    m.solid(0, 0, 250, 120, 120)
    m.solid(145, 0, 80, 110, 90)
    return m


def prop4():
    """A village trough and pump, the flood mark cut beside it."""
    m = Asset("Prop4")
    m.put(0, 0, 0, 220, 86, 12, "cap")
    for s in sides:
        m.put(0, s * 34, 12, 210, 18, 50, "stone")
        m.put(s * 98, 0, 12, 18, 60, 50, "stone")
    m.put(0, 0, 12, 190, 56, 38, "water")
    m.put(-140, 20, 0, 40, 40, 150, "stone")
    m.put(-140, 20, 150, 50, 50, 12, "cap")
    m.box(-140, -4, 118, 26, 8, 5, "35586b")
    m.box(-140, -4, 92, 32, 8, 5, "35586b")
    m.put(60, 60, 0, 18, 18, 130, "wood")
    m.box(60, 30, 104, 9, 60, 9, "iron")
    m.beam((60, 62, 128), (112, 66, 96), 7, "iron")
    pot(m, 140, -14, 0, 18, 30, "wood", "flower")
    m.solid(0, 8, 230, 100, 70)
    m.solid(-140, 20, 44, 44, 150)
    return m


def prop5():
    """Cider casks on a chock, with crates of apples."""
    m = Asset("Prop5")
    for x, z in ((-64, 40), (18, 40), (-23, 106)):
        with m.at(x, 20, z):
            cask(m, 40, 100)
    m.box(-23, -36, 34, 6, 14, 6, "brass")
    m.box(-23, 20, 5, 190, 90, 10, "beam")
    crate(m, 98, 34, 56, goods="c2402f")
    crate(m, 100, -34, 52, goods="6f9a3a", turn=12)
    crate(m, 98, 30, 46, z=48, goods="d8a23c", turn=-9)
    m.solid(-23, 20, 170, 110, 140)
    m.solid(98, 0, 60, 120, 90)
    return m


def dock():
    m = Asset("Dock", (400, 800))
    for i in range(20):
        m.box(0, -400 + (i + 0.5) * 40, 114, 400, 37, 12, "wood")
    for x in (-150, 0, 150):
        m.box(x, 0, 98, 22, 800, 20, "beam")
    for y in (-370, -125, 125, 370):
        for s in sides:
            m.put(s * 185, y, -420, 30, 30, 610 if s * y > 0 else 560, "beam")
            m.put(s * 185, y, 40, 37, 37, 12, "iron")
        m.box(0, y, 80, 380, 20, 18, "beam")
        m.beam((-180, y, -60), (180, y, 70), 13, "beam")
    for y in (-370, 370):
        m.drum(185 * (1 if y > 0 else -1), y, 148, 21, 12, "straw", 8)
    crate(m, -120, 250, 56, z=120, goods="wheat")
    sack(m, -125, 180, 120, 1.1)
    m.solid(0, 0, 400, 800, 40, 80)
    m.solid(-120, 220, 70, 130, 70, 120)
    return m


def bridge():
    """Three stone arches with a timber rail."""
    m = Asset("Bridge", (1000, 500))
    m.box(0, 0, -20, 1000, 460, 24, "base")
    for i in range(20):
        for j in range(6):
            m.box(-475 + i * 50, -190 + j * 76, -5, 48, 74, 10, "paving")
    for s in sides:
        y = s * 235
        for i in range(20):
            x = -475 + i * 50
            u = ((x + 500) % 333.4) / 333.4 * 2 - 1
            low = -330 + 270 * max(0, 1 - (u / 0.8) ** 2) ** 0.5 if abs(u) < 0.8 else -480
            m.put(x, y, low, 50, 30, -8 - low, "stone")
        m.put(0, y, -8, 1000, 40, 22, "cap")
        for x in spaced(960, 9):
            m.put(x, y, 14, 24, 26, 78, "stone")
        m.box(0, y, 86, 1000, 22, 12, "cap")
        for t in sides:
            m.put(t * 480, y, 0, 46, 50, 118, "stone")
            m.lantern(t * 480, y, 142)
        m.solid(0, y, 1000, 40, 100)
    for x in (-167, 167):
        m.put(x, 0, -480, 66, 560, 330, "stone")
        m.put(x, 0, -150, 74, 580, 14, "cap")
    m.solid(0, 0, 1000, 500, 40, -40)
    return m


# Rooms ----------------------------------------------------------------------------------------------------------------


def studs(m, wall):
    """Close studding on the back wall."""
    w, _ = m.inner
    with back(m):
        for x in spaced(w - 40, round(w / 52)):
            m.box(x, -3, 146, 9, 7, 140, "beam")


def room_house():
    m = make_room("RoomHouse", 780, 620, wall="lime", skirt="board", mat="37584a")
    studs(m, "lime")
    with back(m):
        m.window(-60, 142, 110, 80, bars=(3, 1))
        m.window(270, 142, 80, 80, bars=(2, 1))
    hearth(m, -250, 272, 0)
    rug(m, -60, 20, 260, 190, "b5472f", "d8a23c", "efe2c4")
    table(m, -60, 30, 170, 84, benches=True)
    bed(m, 320, 190, 0, "3d5f86")
    chest(m, 330, 40, -90)
    # The loom by the window light.
    with m.at(120, 240):
        for s in sides:
            for t in sides:
                m.put(s * 62, t * 40, 0, 9, 9, 150 if t > 0 else 100, "wood")
        m.box(0, 40, 146, 140, 12, 12, "wood")
        m.box(0, -40, 84, 140, 14, 14, "wood")
        m.panel([(-54, -40, 92), (54, -40, 92), (54, 40, 142), (-54, 40, 142)], 3, "wool")
        m.panel([(-54, -42, 93), (54, -42, 93), (54, -4, 118), (-54, -4, 118)], 3, "b5472f")
        m.solid(0, 0, 140, 95, 150)
    shelf(m, -355, 60, 150, 90, ("jars", "cloth", "wheat", "jars"))
    basket(m, 210, 130, 0, 22, "wool")
    sack(m, -340, -180, 0, 1.0, open_top="wheat")
    sack(m, -340, -120, 0, 1.1)
    m.spot("guest", -60, -110, 0)
    m.spot("keeper", 120, 150, 0)
    m.spot("table", -205, 30, 90)
    m.spot("bed", 240, 190, 90)
    m.spot("chest", 250, 40, 90)
    m.light(0, 0, 190)
    return m


def room_shop():
    m = make_room("RoomShop", 860, 660, wall="lime", skirt="board", mat="37584a")
    studs(m, "lime")
    with back(m):
        m.window(0, 150, 130, 84, bars=(3, 1))
    counter(m, 0, 60, 330, 62, ware=lambda: (scales(m, -90, 0, 0, 1.2), m.box(60, 0, 8, 80, 40, 14, "b5472f"),
                                             m.box(60, 0, 20, 74, 36, 12, "3d5f86")))
    shelf(m, -250, 306, 220, 0, ("cloth",), rows=4)
    shelf(m, 250, 306, 220, 0, ("cloth", "jars", "cloth", "wool"), rows=4)
    shelf(m, 406, 60, 200, -90, ("cloth",), rows=4)
    for i in range(4):
        with m.at(-385, 130 - i * 46):
            m.drum(0, 0, 0, 18, 100 - i * 8, "cloth", 8)
            m.drum(0, 0, 100 - i * 8, 5, 9, "wood", 6)
    m.solid(-385, 60, 50, 200, 100)
    for x, y, g in ((-370, -160, "wheat"), (-315, -210, "c98d52"), (-380, -225, None)):
        sack(m, x, y, 0, 1.1, open_top=g)
    bale(m, 350, -170, 0, 90, 60, 52, "wool", "beam")
    bale(m, 350, -170, 52, 80, 54, 46, "wool", "beam", 8)
    rug(m, 0, -80, 300, 130, "37584a", "d8a23c", "efe2c4")
    m.spot("keeper", 0, 160, 180)
    m.spot("guest", 0, -50, 0)
    m.spot("chest", 270, -100, 90)
    m.light(0, 40, 200)
    return m


def room_inn():
    m = make_room("RoomInn", 1360, 920, wall="lime", skirt="board", mat="8a3f32")
    studs(m, "lime")
    with back(m):
        for x in (-160, 60, 560):
            m.window(x, 146, 110, 84, bars=(3, 1))
        m.sign(-60, 160, "8a3f32", FLEECE, INK, 20, 50)
    hearth(m, -480, 416, 0, w=190)
    counter(m, 380, 220, 380, 64, ware=lambda: [m.drum(x, 0, 0, 7, 17, "brass", 8) for x in (-150, -120, -40, 60, 130)])
    for i in range(4):
        with m.at(250 + i * 92, 410, 66):
            cask(m, 38, 90)
            m.box(0, -48, -16, 6, 14, 6, "brass")
    m.put(388, 410, 0, 390, 80, 26, "beam")
    m.solid(388, 410, 390, 100, 110)
    rug(m, -200, 60, 330, 260, "8a3f32", "d8a23c", "efe2c4")
    for x, y in ((-470, 160), (-200, 60), (-470, -170), (300, -150), (-130, -280 + 90)):
        table(m, x, y, 180, 80, benches=True)
    stair = m.at(600, -120)
    with stair:
        for i in range(9):
            m.put(0, -130 + i * 34, 0, 110, 33, 20 + i * 20, "wood")
        m.solid(0, 10, 110, 310, 190)
    noticeboard(m, -664, 60, 90, 130)
    barrel(m, 610, -370, 28, 76)
    barrel(m, 550, -390, 28, 76)
    candles(m, 110, 380)
    m.spot("keeper", 380, 310, 180)
    m.spot("guest", 380, 120, 0)
    m.spot("board", -590, 60, 270)
    m.spot("table", -340, 60, 90)
    m.spot("bench", 180, -40, 180)
    m.spot("bed", 520, -330, 0)
    m.light(0, 0, 230)
    m.light(380, 220, 190)
    return m


def room_hall():
    m = make_room("RoomHall", 1700, 1100, floor="wood", wall="lime", skirt="board", mat=GREEN)
    studs(m, "lime")
    with back(m):
        for x in (-640, -400, 400, 640):
            m.window(x, 146, 120, 90, bars=(3, 1))
        for x in (-250, 250):
            m.banner(x, 212, 92, 170, GREEN, "gold", HEARTH, HEARTH_INK)
        m.box(0, -8, 150, 190, 8, 130, GREEN)
        m.emblem(0, -14, 150, HEARTH, 12, HEARTH_INK)
    # The open hearth that gives the guild its name.
    m.ring(0, 60, 0, 120, 34, 30, "stone", 14)
    m.drum(0, 60, 0, 106, 10, "black", 14)
    fire(m, 0, 60, 8, 1.9)
    m.light(0, 30, 90, "ff9040")
    m.solid(0, 60, 260, 260, 60)
    m.put(0, 440, 0, 620, 210, 16, "board")
    m.solid(0, 440, 620, 210, 16)
    with m.at(z=16):
        chair(m, 0, 460, 0, "wood", GREEN, 40)
        for s in sides:
            chair(m, s * 140, 460, 0, "wood", GREEN, 10)
    for s in sides:
        table(m, s * 480, 60, 110, 520, legs="beam", cloth=None)
        for t in sides:
            bench(m, s * 480 + t * 90, 60, 500, 90)
        for y in (-230, 330):
            m.put(s * 270, y, 0, 40, 40, 30, "cap")
            m.put(s * 270, y, 30, 28, 28, 200, "beam")
            m.lantern(s * 270, y - 26, 160)
            m.solid(s * 270, y, 40, 40, 220)
        candles(m, s * 220, 380)
    rug(m, 0, -260, 170, 330, GREEN, "gold", "efe2c4")
    noticeboard(m, -560, 530, 0, 170)
    chest(m, 720, 440, -45)
    chest(m, 790, 300, -90)
    shelf(m, 826, 60, 260, -90, ("books", "scrolls", "jars", "books"))
    # Tools and shields of the Wardens.
    for i in range(4):
        m.box(-838, -330 + i * 90, 130, 9, 56, 66, GREEN if i % 2 else "8a3f32")
        m.box(-832, -330 + i * 90, 130, 5, 14, 40, "gold")
    sack(m, -780, -470, 0, 1.2, open_top="wheat")
    barrel(m, -720, -480, 28, 74)
    m.spot("master", 0, 370, 180)
    m.spot("envoy", 0, -120, 0)
    m.spot("board", -560, 440, 0)
    m.spot("bench", 480, -260, 0)
    m.spot("table", -650, 60, 90)
    m.spot("chest", 690, 300, 90)
    m.spot("guest", -300, -100, 45)
    m.spot("keeper", 730, 160, 225)
    return m


def room_court():
    m = make_room("RoomCourt", 2100, 1400, floor="paving", tile=70, wall="lime", skirt="board", mat="8a3f32")
    studs(m, "lime")
    with back(m):
        for x in (-860, -620, -380, 380, 620, 860):
            m.window(x, 146, 130, 96, bars=(3, 1))
        for x in (-230, 230):
            m.banner(x, 214, 100, 180, "8a3f32", "gold", SHEAF, INK)
    m.put(0, 560, 0, 980, 260, 18, "board")
    m.put(0, 590, 18, 820, 190, 16, "board")
    m.solid(0, 560, 980, 260, 18)
    m.solid(0, 590, 820, 190, 34)
    with m.at(z=34):
        for x in (-300, -150, 0, 150, 300):
            chair(m, x, 620, 0, "wood", "8a3f32", 60 if x == 0 else 20)
        # Gilt scales stand above the moot reeve's chair.
        scales(m, 0, 665, 110, 1.6, "gold")
    # The three grain markets each have a weighing table before the bench.
    for x, g in ((-420, "wheat"), (0, "efe2c4"), (420, "c98d52")):
        table(m, x, 250, 210, 100, ware=False, cloth=("37584a", "8a3f32", "3d5f86")[x // 420 + 1])
        scales(m, x, 250, 78, 1.3)
        m.drum(x - 70, 250, 78, 16, 14, g, 8, 8)
        sack(m, x + 150, 250, 0, 1.1, open_top=g)
    for s in sides:
        for j, y in enumerate((60, -120, -300)):
            for x in (330, 660):
                bench(m, s * x, y, 280, 180, back=True)
        for y in (-520, -60, 400):
            m.put(s * 900, y, 0, 60, 60, 34, "cap")
            m.put(s * 900, y, 34, 38, 38, 190, "beam")
            for t in sides:
                m.beam((s * 900, y, 170), (s * 900, y + t * 60, 222), 14, "beam")
            m.lantern(s * 900 - s * 34, y, 170)
            m.solid(s * 900, y, 60, 60, 220)
        candles(m, s * 520, 520)
        shelf(m, s * 1026, 200, 300, -90 * s, ("scrolls", "books"), rows=4)
    rug(m, 0, -250, 240, 640, "8a3f32", "gold", "efe2c4")
    noticeboard(m, -740, 680, 0, 180)
    chest(m, 780, 600, 0)
    m.spot("master", 0, 445, 180)
    m.spot("envoy", 0, 60, 0)
    m.spot("keeper", -200, 400, 180)
    m.spot("board", -740, 590, 0)
    m.spot("bench", -330, -30, 0)
    m.spot("table", 420, 140, 0)
    m.spot("chest", 780, 520, 0)
    m.spot("guest", 200, -480, 0)
    m.light(0, 300, 260)
    return m


MAKERS = dict(House0=house0, House1=house1, House2=house2, House3=house3, House4=house4, Shop0=shop0, Shop1=shop1,
              Shop2=shop2, Inn=inn, Hall=hall, Court=court, Landmark=landmark, Tower=tower, WallTower=wall_tower,
              Gate=gate, Wall=wall, Well=well, Stall0=stall0, Stall1=stall1, Bridge=bridge, Dock=dock, Lamp=lamp,
              Fence=fence, Prop0=prop0, Prop1=prop1, Prop2=prop2, Prop3=prop3, Prop4=prop4, Prop5=prop5,
              RoomHouse=room_house, RoomShop=room_shop, RoomInn=room_inn, RoomHall=room_hall, RoomCourt=room_court)

if __name__ == "__main__":
    build("Vale", MAKERS, "8a9a5c")
