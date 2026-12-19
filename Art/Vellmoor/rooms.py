"""Interiors. Each room's exit is in the middle of its north wall; the south wall stays low for the camera."""

from math import cos, pi, sin

from kit import Asset, banner, sides, spaced

WALL = 430


class Room(Asset):
    def __init__(self, name, w, d, floor="plank", wall="lime", trim="beam"):
        super().__init__(name, w, d)
        self.spots = {"in": (0, d / 2 - 40, 180)}
        b = self.box
        rng = self.rng
        tiles = 60 if floor != "plank" else 30
        if floor == "plank":
            for i in range(round(w / tiles)):
                b(-w / 2 + (i + 0.5) * tiles, 0, -6, tiles - 1.5, d, 12, "plank")
        else:
            for i in range(round(w / tiles)):
                for j in range(round(d / tiles)):
                    b(-w / 2 + (i + 0.5) * tiles, -d / 2 + (j + 0.5) * tiles, -6, tiles - 2, tiles - 2, 12, floor)
        b(0, 0, -16, w + 80, d + 80, 8, "black")
        for s in sides:
            b(s * (w / 2 + 20), 0, WALL / 2, 40, d + 80, WALL, wall)
            for y in spaced(d - 40, max(2, round(d / 300) + 1)):
                b(s * (w / 2 - 6), y, WALL / 2, 16, 20, WALL, trim)
            self.block(s * (w / 2 + 20), 0, 40, d + 80, WALL)
        b(0, d / 2 + 20, WALL / 2, w + 80, 40, WALL, wall)
        for x in spaced(w - 40, max(2, round(w / 300) + 1)):
            if abs(x) > 140:
                b(x, d / 2 - 6, WALL / 2, 20, 16, WALL, trim)
        b(0, d / 2 - 2, WALL - 10, w, 20, 20, trim)
        b(0, -d / 2 - 20, 30, w + 80, 40, 60, wall)
        self.block(0, d / 2 + 20, w + 80, 40, WALL)
        self.block(0, -d / 2 - 20, w + 80, 40, WALL)
        # The way out: a lit doorway in the north wall.
        b(0, d / 2 + 2, 120, 140, 10, 240, "light")
        b(0, d / 2 - 4, 120, 120, 4, 230, "plank")
        for s in sides:
            b(s * 78, d / 2 - 8, 125, 18, 20, 250, trim)
        b(0, d / 2 - 8, 258, 180, 20, 20, trim)
        b(0, d / 2 - 70, 1, 170, 110, 3, "9c3943")
        self.light(0, d / 2 - 120, 280, 500, "ffb066", 1800)

    def spot(self, name, x, y, yaw):
        self.spots[name] = (x, y, yaw)

    def table(self, x, y, w=240, d=110, benches=True):
        b = self.box
        rng = self.rng
        b(x, y, 76, w, d, 10, "plank")
        for s in sides:
            for t in sides:
                b(x + s * (w / 2 - 15), y + t * (d / 2 - 15), 36, 12, 12, 72, "beam")
            if benches:
                b(x, y + s * (d / 2 + 40), 44, w, 36, 8, "plank")
                for t in sides:
                    b(x + t * (w / 2 - 20), y + s * (d / 2 + 40), 20, 12, 28, 40, "beam")
        for i in range(round(w / 70)):
            u, v = x + rng.uniform(-w / 2 + 20, w / 2 - 20), y + rng.uniform(-d / 2 + 15, d / 2 - 15)
            b(u, v, 90, 14, 14, 20, rng.choice(["ochre", "linen", "brass"]))
        b(x, y, 86, 30, 30, 8, "brass")
        b(x, y, 98, 10, 10, 16, "candle")
        self.block(x, y, w, d + (160 if benches else 0), 90)

    def counter(self, x, y, w, d=80, color="plank", along_x=True):
        b = self.box
        if not along_x:
            w, d = d, w
        b(x, y, 50, w, d, 100, color)
        b(x, y, 104, w + 14, d + 14, 10, "beam")
        self.block(x, y, w, d, 110)

    def shelf(self, x, y, w, goods, face=0):
        b = self.box
        rng = self.rng
        horizontal = face % 2 == 0
        sw, sd = (w, 40) if horizontal else (40, w)
        b(x, y, 130, sw, sd, 260, "beam")
        for z in (40, 100, 160, 220):
            b(x, y, z, sw + 6, sd + 6, 8, "plank")
            for u in spaced(w - 40, round(w / 34)):
                gx, gy = (x + u, y) if horizontal else (x, y + u)
                kind = rng.choice(goods)
                if kind == "bottle":
                    b(gx, gy, z + 18, 14, 14, 28, rng.choice(["glass", "stained", "2f5a52", "9c3943"]))
                elif kind == "jar":
                    b(gx, gy, z + 14, 20, 20, 20, rng.choice(["b86b42", "lime", "c27b4f"]))
                elif kind == "book":
                    b(gx, gy, z + 22, 10, 26, 36, rng.choice(["1e3a5c", "5a2f35", "33463a", "6b5a2f"]))
                elif kind == "bolt":
                    b(gx, gy, z + 16, 30, 30, 26, rng.choice(["3c4a6b", "9c3943", "d6a24b", "2f5a52", "linen"]))
                elif kind == "helm":
                    b(gx, gy, z + 18, 24, 24, 26, rng.choice(["a5b2bd", "8f9aa6", "iron"]))
        self.block(x, y, sw, sd, 260)

    def hearth(self, x, y, face=1):
        b = self.box
        horizontal = face % 2 == 0
        w, d = (260, 80) if horizontal else (80, 260)
        b(x, y, 150, w, d, 300, "stone")
        fx, fy = (x, y + (50 if face == 2 else -50)) if horizontal else (x + (50 if face == 1 else -50), y)
        b(fx, fy, 50, 130 if horizontal else 30, 30 if horizontal else 130, 80, "fire")
        b(fx, fy, 70, 100 if horizontal else 24, 24 if horizontal else 100, 40, "light")
        self.light(fx, fy, 90, 700, "ff8a3a", 3200)
        self.block(x, y, w, d, 300)

    def chandelier(self, x, y, z=330):
        b = self.box
        b(x, y, z + 50, 6, 6, 100, "iron")
        self.ring(x, y, z, 60, 10, 10, "iron", 10)
        for i in range(6):
            a = i * pi / 3
            b(x + 60 * cos(a), y + 60 * sin(a), z + 14, 8, 8, 18, "candle")
        self.light(x, y, z - 20, 900, "ffc070", 2600)

    def rug(self, x, y, w, d, color, edge="gold"):
        self.box(x, y, 1, w, d, 3, color)
        self.box(x, y, 2.5, w - 30, d - 30, 2, edge)
        self.box(x, y, 3.5, w - 44, d - 44, 2, color)


def guild_room():
    r = Room("GuildRoom", 2400, 1700, "stone", "lime")
    b = r.box
    rng = r.rng
    r.rug(0, 100, 380, 1500, "1e3a5c")
    for x in (-650, 650):
        r.table(x, 300, 520, 120)
        r.table(x, -350, 520, 120)
    # Reception desk and the board left of the door, like the hall at home but busy.
    r.counter(-950, 650, 360, 90)
    r.spot("clerk", -950, 740, 180)
    r.spot("desk", -950, 560, 0)
    b(-520, 845, 200, 420, 12, 260, "plank")
    for i in range(16):
        b(-520 + rng.uniform(-180, 180), 836, rng.uniform(100, 300), rng.uniform(32, 48), 3, rng.uniform(36, 52),
          rng.choice(["linen", "fff6de", "e8dac4"]))
    b(-520, 834, 345, 300, 4, 36, "1e3a5c")
    r.spot("board", -520, 730, 0)
    r.block(-520, 845, 420, 30, 300)
    # Guildmaster's desk under the banners.
    b(950, 620, 80, 300, 120, 12, "plank")
    for s in sides:
        b(950 + s * 130, 620, 38, 20, 100, 76, "beam")
    b(950, 620, 96, 60, 40, 20, "1e3a5c")
    b(1000, 620, 100, 14, 14, 30, "candle")
    r.block(950, 620, 300, 120, 100)
    r.spot("master", 950, 730, 180)
    r.spot("report", 950, 500, 0)
    for x in (780, 1120):
        banner(r, x, 838, 380, "1e3a5c", 220, 90)
    # Training ring with a dummy in the south-east.
    r.ring(900, -450, 4, 300, 20, 8, "rampart", 20)
    b(900, -450, 90, 30, 30, 180, "beam")
    b(900, -450, 150, 70, 40, 80, "linen")
    b(900, -450, 205, 40, 40, 40, "ochre")
    r.block(900, -450, 60, 60, 200)
    r.spot("spar0", 780, -560, 45)
    r.spot("spar1", 1020, -340, -135)
    b(1170, -100, 90, 30, 220, 180, "beam")
    r.block(1170, -100, 40, 220, 180)
    r.hearth(-1170, -200, 1)
    for x, y in ((-650, -20), (650, -20), (0, 500), (0, -450)):
        r.chandelier(x, y)
    for x in (-1100, 1100):
        r.shelf(x, 300, 260, ["book", "jar"], 1)
    r.spot("west", -650, 120, 0)
    r.spot("east", 650, 120, 0)
    r.spot("bench0", -800, 115, 0)
    r.spot("bench1", -500, 485, 180)
    r.spot("bench2", 520, -535, 0)
    r.spot("bench3", 800, -165, 180)
    r.spot("hearth", -950, -200, -90)
    return r


def tavern_room():
    r = Room("TavernRoom", 1800, 1300, "plank", "plaster")
    b = r.box
    r.counter(620, 150, 700, 70, "plank", along_x=False)
    for y in spaced(600, 4):
        b(840, y + 150, 60, 80, 90, 120, "plank")
        b(800, y + 150, 80, 10, 10, 10, "brass")
    r.block(840, 150, 90, 700, 130)
    for x, y in ((-500, 250), (-500, -300), (50, 300), (50, -320)):
        r.table(x, y, 260, 110)
    r.hearth(-860, 0, 1)
    for x, y in ((-250, 0), (300, 100)):
        r.chandelier(x, y)
    r.shelf(870, 480, 200, ["bottle", "jar"], 1)
    r.spot("keeper", 720, 150, -90)
    r.spot("bar", 520, 150, 90)
    # Drinkers stand just off the benches, facing their table.
    r.spot("seat0", -500, 85, 0)
    r.spot("seat1", -500, 415, 180)
    r.spot("seat2", 50, 135, 0)
    r.spot("seat3", 50, -485, 0)
    r.spot("seat4", -500, -135, 180)
    r.spot("seat5", 50, 465, 180)
    r.spot("hearth", -700, 0, -90)
    r.spot("bard", -150, -50, 180)
    return r


def cathedral_room():
    r = Room("CathedralRoom", 1400, 2800, "stone", "chalk", "lime")
    b = r.box
    r.rug(0, 0, 220, 2600, "9c3943")
    for j in range(8):
        y = 1000 - j * 220
        for s in sides:
            b(s * 370, y, 44, 440, 40, 8, "plank")
            b(s * 370, y + 22, 70, 440, 8, 50, "plank")
            for t in sides:
                b(s * 370 + t * 210, y, 22, 12, 36, 44, "beam")
            r.block(s * 370, y + 5, 440, 60, 80)
    for j in range(5):
        y = 1150 - j * 520
        for s in sides:
            r.ring(s * 640, y, 215, 40, 20, 430, "lime", 10)
            r.block(s * 640, y, 100, 100, 430)
            b(s * 692, y - 260, 250, 10, 90, 260, "stained")
    b(0, -1150, 40, 700, 300, 80, "cap")
    b(0, -1200, 120, 300, 100, 80, "linen")
    b(0, -1200, 166, 320, 110, 10, "gold")
    r.block(0, -1170, 700, 280, 160)
    for x in (-110, -50, 50, 110):
        b(x, -1200, 190, 10, 10, 40, "candle")
    for i in range(6):
        b(-300 + i * 120, -1290, 80, 16, 16, 160, "candle")
    r.light(0, -1150, 260, 900, "ffd27a", 3600)
    r.light(0, 0, 350, 1200, "ffcfa0", 2200)
    r.light(0, 800, 350, 900, "ffcfa0", 1800)
    r.crest(0, -1360, 320, 10)
    r.spot("altar", 0, -1000, 0)
    for j in range(6):
        r.spot(f"pew{j}", (-1 if j % 2 else 1) * (300 + 40 * j), 1000 - 220 * (j // 2 + 1) - 150, 180)
    r.spot("aisle0", 0, 700, 180)
    r.spot("aisle1", 0, -800, 0)
    return r


def shop_room(name, w, d, goods, extra):
    r = Room(name, w, d, "plank" if extra != "Apothecary" else "stone", "lime")
    r.counter(0, -40, w * 0.5, 80)
    r.spot("keeper", 0, -150, 0)
    r.spot("customer", w * 0.28, 110, 160)
    for x in (-w / 2 + 50, w / 2 - 50):
        r.shelf(x, 100, d * 0.6, goods, 1)
    r.shelf(-w / 4, -d / 2 + 50, w * 0.35, goods, 0)
    r.shelf(w / 4, -d / 2 + 50, w * 0.35, goods, 0)
    r.chandelier(0, 50, 320)
    b = r.box
    if extra == "Apothecary":
        r.ring(-300, 320, 40, 50, 14, 80, "iron", 10)
        b(-300, 320, 70, 90, 90, 10, "2f5a52")
        b(-300, 320, 76, 70, 70, 4, "glass")
        for i in range(8):
            b(-200 + i * 50, 430, 300, 8, 8, 40, "leaf")
        r.block(-300, 320, 120, 120, 100)
    elif extra == "Armory":
        for x in (-250, 250):
            b(x, 300, 90, 40, 30, 180, "beam")
            b(x, 300, 150, 90, 50, 90, "a5b2bd")
            b(x, 300, 205, 40, 40, 34, "8f9aa6")
            r.block(x, 300, 90, 60, 200)
        b(-w / 2 + 200, -100, 40, 100, 40, 80, "beam")
        b(-w / 2 + 200, -100, 86, 80, 28, 14, "iron")
        r.block(-w / 2 + 200, -100, 100, 40, 100)
    elif extra == "Trading":
        for x, y in ((-300, 300), (300, 320), (-200, -250)):
            b(x, y, 40, 80, 80, 80, "plank")
            b(x + 20, y, 110, 60, 60, 60, "plank")
            r.block(x, y, 100, 100, 140)
        b(150, -40, 125, 70, 30, 30, "brass")
    elif extra == "Importer":
        for x, y in ((-450, 320), (-450, 100), (420, 330)):
            b(x, y, 1, 220, 140, 3, "9c3943")
            b(x, y, 2.5, 180, 100, 2, "c8923f")
        for x in (-150, 150):
            r.ring(x, 330, 50, 34, 14, 100, "plank", 10)
            r.block(x, 330, 90, 90, 110)
        b(420, 330, 60, 200, 80, 100, "plank")
        b(420, 330, 160, 160, 20, 100, "linen")
        r.block(420, 330, 200, 80, 200)
    return r


def rooms():
    yield guild_room()
    yield tavern_room()
    yield cathedral_room()
    yield shop_room("ApothecaryRoom", 1100, 900, ["bottle", "bottle", "jar"], "Apothecary")
    yield shop_room("ArmoryRoom", 1200, 1000, ["helm", "book", "helm"], "Armory")
    yield shop_room("TradingRoom", 1200, 1000, ["jar", "bolt", "bolt"], "Trading")
    yield shop_room("ImporterRoom", 1500, 1100, ["bolt", "bottle", "jar"], "Importer")
