"""Street furniture, market stalls, waterfront structures, trees and carried tools."""

from math import cos, pi, sin

from kit import Asset, banner, sides, spaced
from plan import BED, BRIDGES, PIER_HEAD, PIERS, WATER

DECK = 25


def lit(m, *args):
    m.light(*args)


def lamp_post():
    m = Asset("LampPost", 60, 60)
    b = m.box
    for i in range(3):
        b(0, 0, 12 + i * 22, 50 - i * 8, 50 - i * 8, 22, "stone")
    b(0, 0, 160, 18, 18, 250, "iron")
    b(0, -30, 270, 10, 70, 10, "iron")
    m.lantern(0, -60, 240)
    b(0, 0, 292, 26, 26, 12, "iron")
    lit(m, 0, -60, 250)
    m.block(0, 0, 50, 50, 260)
    return m


def wall_lantern():
    m = Asset("WallLantern")
    m.lantern(0, 0, 0)
    m.box(0, 26, 30, 8, 52, 8, "iron")
    lit(m, 0, -20, 0, 600)
    return m


def stall(name, color, goods):
    m = Asset(name, 320, 220)
    b = m.box
    rng = m.rng
    for s in sides:
        for t in sides:
            b(s * 145, t * 95, 130, 14, 14, 260, "beam")
    b(0, -60, 85, 320, 90, 14, "plank")
    b(0, -60, 45, 300, 80, 80, "plank")
    b(0, -104, 45, 310, 6, 70, color)
    for i in range(8):
        b((i - 3.5) * 40, -10, 266 + (i % 2) * 6, 38, 250, 10, color if i % 2 else "linen", rx=0.24)
    for i in range(8):
        b((i - 3.5) * 40, -132, 238, 38, 6, 26 + 6 * (i % 2), color if i % 2 else "linen")
    for i in range(7):
        x = (i - 3) * 40
        kind = goods[i % len(goods)]
        if kind == "produce":
            b(x, -60, 102, 34, 50, 18, "plank")
            for j in range(4):
                b(x + rng.uniform(-10, 10), -60 + rng.uniform(-14, 14), 114, 12, 12, 12,
                  rng.choice(["e05656", "ffda63", "92a33e", "f08a2a"]))
        elif kind == "cloth":
            b(x, -60, 104 + 6 * (i % 2), 34, 54, 20 + 12 * (i % 2), rng.choice(["3c4a6b", "9c3943", "d6a24b", "2f5a52"]))
        elif kind == "pots":
            b(x, -60, 112, 24, 24, 38, rng.choice(["b86b42", "a35c3a", "c27b4f"]))
            b(x, -60, 133, 16, 16, 6, "black")
        elif kind == "bread":
            b(x, -60, 100, 34, 22, 14, "c8923f")
            b(x, -50, 108, 30, 18, 12, "d6a24b")
        elif kind == "fish":
            b(x, -60, 96, 36, 56, 6, "linen")
            for j in range(3):
                b(x, -76 + j * 16, 102, 30, 10, 8, rng.choice(["8f9aa6", "a5b2bd", "c58f72"]))
    b(80, 60, 40, 60, 60, 80, "plank")
    b(-90, 60, 30, 50, 50, 60, "plank", rz=0.3)
    m.lantern(140, -120, 210)
    lit(m, 140, -120, 210, 380, "ffb066", 1400)
    m.block(0, -60, 320, 100, 150)
    return m


def fountain():
    m = Asset("Fountain", 420, 420)
    b = m.box
    m.ring(0, 0, 40, 190, 40, 80, "cap", 16)
    m.ring(0, 0, 84, 196, 56, 10, "stone", 16)
    b(0, 0, 30, 360, 360, 40, "water")
    b(0, 0, 52, 330, 330, 4, "shallow")
    b(0, 0, 110, 70, 70, 140, "stone")
    b(0, 0, 190, 150, 150, 20, "cap")
    b(0, 0, 230, 40, 40, 60, "stone")
    b(0, 0, 268, 80, 80, 14, "cap")
    for a in range(4):
        x, y = 70 * cos(a * pi / 2), 70 * sin(a * pi / 2)
        b(x, y, 170, 12, 12, 30, "aqua")
        b(x * 1.4, y * 1.4, 120, 10, 10, 60, "shallow")
    m.crest(0, -40, 230, 4)
    m.block(0, 0, 420, 420, 100)
    return m


def bench():
    m = Asset("Bench", 200, 70)
    b = m.box
    for i in range(3):
        b(0, -14 + i * 14, 46, 190, 13, 8, "plank")
    for s in sides:
        b(s * 78, 0, 22, 16, 50, 44, "beam")
        b(s * 78, 26, 66, 12, 12, 70, "beam")
    b(0, 28, 84, 190, 8, 24, "plank")
    m.block(0, 0, 190, 60, 90)
    return m


def tavern_table():
    m = Asset("TavernTable", 260, 260)
    b = m.box
    rng = m.rng
    b(0, 0, 76, 220, 110, 10, "plank")
    for s in sides:
        for t in sides:
            b(s * 90, t * 40, 36, 12, 12, 72, "beam")
        b(0, s * 105, 44, 220, 40, 8, "plank")
        for t in sides:
            b(t * 90, s * 105, 20, 12, 30, 40, "beam")
    for i in range(4):
        x, y = rng.uniform(-80, 80), rng.uniform(-30, 30)
        b(x, y, 92, 14, 14, 22, "ochre")
        b(x, y, 104, 16, 16, 4, "linen")
    b(0, 0, 86, 50, 50, 10, "brass")
    b(0, 0, 98, 14, 14, 18, "candle")
    m.block(0, 0, 220, 230, 90)
    return m


def crates():
    m = Asset("Crates", 200, 160)
    b = m.box
    rng = m.rng
    for x, y, z, s in ((-50, 0, 0, 90), (50, 10, 0, 80), (-40, 5, 90, 70), (60, -50, 0, 60)):
        b(x, y, z + s / 2, s, s, s, "plank", rz=rng.uniform(-0.15, 0.15))
        b(x, y - s / 2 - 1, z + s / 2, s + 2, 3, 10, "beam", rz=0)
        b(x, y - s / 2 - 1, z + s / 2, 10, 3, s, "beam")
    m.block(0, 0, 200, 140, 120)
    return m


def barrels():
    m = Asset("Barrels", 200, 140)
    for x, y in ((-55, 0), (55, 10), (0, -60)):
        m.ring(x, y, 50, 30, 14, 100, "plank", 10)
        for z in (15, 50, 85):
            m.ring(x, y, z, 32, 8, 8, "iron", 10)
        m.box(x, y, 98, 58, 58, 6, "beam")
    m.block(0, -10, 190, 140, 110)
    return m


def sacks():
    m = Asset("Sacks", 160, 120)
    rng = m.rng
    for i in range(5):
        x, y, z = (i % 3 - 1) * 48, (i // 3) * 40 - 20, (i // 3) * 40
        m.box(x, y, z + 28, 46, 40, 56, "linen", rz=rng.uniform(-0.3, 0.3))
        m.box(x, y, z + 60, 16, 16, 12, "ochre")
    m.block(0, 0, 150, 100, 100)
    return m


def cart():
    m = Asset("Cart", 340, 180)
    b = m.box
    b(0, 0, 90, 260, 150, 14, "plank")
    for s in sides:
        b(0, s * 80, 120, 260, 10, 50, "plank")
        for i in range(12):
            a = i * pi / 6
            b(0 + 46 * cos(a), s * 92, 60 + 46 * sin(a), 26, 10, 14, "beam", ry=-a)
        b(0, s * 92, 60, 16, 14, 16, "iron")
    b(-40, 0, 130, 120, 100, 60, "linen")
    b(70, 10, 120, 50, 50, 50, "plank")
    for s in sides:
        m.beam((130, s * 50, 92), (260, s * 40, 60), 10, "beam")
    m.block(0, 0, 320, 180, 160)
    return m


def notice_board():
    m = Asset("NoticeBoard", 260, 80)
    b = m.box
    rng = m.rng
    for s in sides:
        b(s * 110, 0, 130, 16, 16, 260, "beam")
    b(0, 0, 160, 210, 10, 140, "plank")
    b(0, 0, 252, 250, 70, 12, "roof", rx=0.2)
    for i in range(9):
        b(rng.uniform(-80, 80), -7, rng.uniform(110, 210), rng.uniform(26, 40), 2, rng.uniform(30, 44),
          rng.choice(["linen", "linen", "fff6de", "e8dac4"]))
    b(0, -9, 210, 60, 2, 30, "1e3a5c")
    m.block(0, 0, 240, 40, 260)
    return m


def forge():
    m = Asset("Forge", 300, 220)
    b = m.box
    rng = m.rng
    for i in range(4):
        b(0, 40, 25 + i * 28, 200, 140, 28, "stone")
    b(0, 40, 128, 150, 100, 12, "fire")
    b(0, 40, 136, 110, 70, 8, "light")
    for i in range(5):
        b(0, 70, 170 + i * 40, 90 - i * 6, 70 - i * 4, 40, "stone")
    b(-120, -40, 40, 90, 40, 80, "beam")
    b(-120, -40, 86, 70, 28, 14, "iron")
    b(-120, -40, 100, 40, 20, 12, "iron")
    b(120, -30, 50, 60, 60, 100, "plank")
    b(120, -30, 110, 8, 8, 30, "iron")
    lit(m, 0, 40, 170, 520, "ff8a3a", 3400)
    m.block(0, 20, 300, 180, 160)
    return m


def weapon_rack():
    m = Asset("WeaponRack", 220, 60)
    b = m.box
    for s in sides:
        b(s * 100, 0, 90, 14, 40, 180, "beam")
    for z in (60, 150):
        b(0, 0, z, 210, 20, 10, "plank")
    for i in range(6):
        x = -80 + i * 32
        b(x, -8, 110, 8, 4, 150, "iron" if i % 2 else "a5b2bd")
        b(x, -8, 52, 22, 8, 6, "brass")
    m.block(0, 0, 220, 50, 180)
    return m


def crane():
    m = Asset("Crane", 400, 400)
    b = m.box
    for s in sides:
        for t in sides:
            b(s * 120, t * 120, 220, 30, 30, 440, "beam")
    b(0, 0, 450, 300, 300, 20, "plank")
    m.beam((0, 0, 460), (0, -520, 900), 34, "beam")
    m.beam((0, 0, 900), (0, -520, 900), 12, "beam")
    m.beam((0, 0, 460), (0, 0, 900), 30, "beam")
    b(0, -520, 640, 4, 4, 520, "linen")
    b(0, -520, 360, 90, 90, 70, "plank")
    m.ring(0, 0, 160, 150, 26, 40, "plank", 14)
    m.block(0, 0, 300, 300, 440)
    return m


def haystack():
    m = Asset("Woodpile", 260, 120)
    for i in range(14):
        x, z = (i % 5 - 2) * 46, (i // 5) * 40
        m.box(x, 0, 22 + z, 40, 110, 40, "plank", rx=0.05 * (i % 3))
        m.box(x, -56, 22 + z, 30, 2, 30, "ochre")
    m.block(0, 0, 250, 110, 130)
    return m


def linden():
    m = Asset("Linden", 160, 160)
    rng = m.rng
    m.box(0, 0, 100, 30, 30, 200, "wood")
    for i in range(26):
        a, r = rng.uniform(0, 2 * pi), rng.uniform(0, 130)
        m.box(r * cos(a), r * sin(a), 240 + rng.uniform(-60, 80), rng.uniform(60, 110), rng.uniform(60, 110),
              rng.uniform(50, 90), "oak")
    m.ring(0, 0, 15, 70, 20, 30, "stone", 10)
    m.block(0, 0, 60, 60, 300)
    return m


def tree(name, index, h):
    m = Asset(name)
    rng = m.rng
    m.box(0, 0, h * 0.12, 34, 34, h * 0.24, "wood")
    shade = ["223332", "2c4239", "192934", "283638"][index]
    if name == "Alder":
        for i in range(46):
            a = i * 2.4
            r = rng.uniform(30, 180)
            z = rng.uniform(0.38, 0.94) * h
            span = 196 - abs(z - h * 0.6) * 0.35
            m.box(r * cos(a), r * sin(a), z, span, span, span, rng.choice(["324239", "334e32", "1f3930"]), rz=a)
        return m
    tiers = 10
    for i in range(tiers):
        f = i / tiers
        r = (0.15 + 0.03 * (index % 2)) * h * (1 - f) ** 0.8
        z = h * (0.19 + 0.08 * i)
        for j in range(5):
            a = (j + f) * 2 * pi / 5
            reach = r * rng.uniform(0.42, 0.8)
            m.box(reach * cos(a), reach * sin(a), z + rng.uniform(-20, 20),
                  r * 1.18, r * 0.92, h * 0.13, rng.choice([shade, shade, "274335", "17282a"]), ry=0.28, rz=a)
    m.box(0, 0, h * 0.95, 32, 32, h * 0.14, shade)
    return m


def bridge(name, length, width=500):
    """A stone arch bridge along Y with its deck at DECK."""
    m = Asset(name, width, length)
    b = m.box
    b(0, 0, DECK - 12, width, length, 24, "paving")
    for i in range(round(length / 50)):
        y = (i + 0.5) * length / round(length / 50) - length / 2
        b(0, y, DECK + 1, width - 70, length / round(length / 50) - 3, 2, "paving")
    for s in sides:
        for i in range(round(length / 60)):
            y = (i + 0.5) * length / round(length / 60) - length / 2
            b(s * (width / 2 - 20), y, DECK + 40, 40, length / round(length / 60) - 2, 56, "rampart")
        b(s * (width / 2 - 20), 0, DECK + 72, 50, length, 10, "cap")
        m.block(s * (width / 2 - 20), 0, 40, length, 200)
    spans = max(2, round(length / 800))
    for i in range(spans + 1):
        y = (i / spans - 0.5) * length
        if 0 < i < spans:
            b(0, y, (BED + DECK) / 2, width + 40, 160, DECK - BED, "rampart")
            for s in sides:
                b(s * (width / 2 + 40), y, (BED + DECK) / 2 - 20, 60, 120, DECK - BED - 40, "cap")
    for i in range(spans):
        y0 = (i / spans - 0.5) * length
        for j in range(9):
            t = (j + 0.5) / 9
            z = DECK - 30 - 100 * sin(pi * t)
            b(0, y0 + t * length / spans, (z + DECK) / 2, width - 4, length / spans / 9 + 2, DECK - z, "rampart")
    for y in spaced(length - 80, spans + 1):
        for s in sides:
            b(s * (width / 2 - 20), y, DECK + 100, 60, 60, 130, "cap")
            m.lantern(s * (width / 2 - 20), y, DECK + 200)
            lit(m, s * (width / 2 - 20), y, DECK + 210, 680, "ff9955", 5200)
    return m


def pier(name, length, head=1400):
    """A plank pier running east from x = 0 with a cross-head at the far end."""
    m = Asset(name)
    b = m.box
    rng = m.rng

    def deck(x0, x1, y0, y1, along_x):
        if along_x:
            for i in range(round((y1 - y0) / 30)):
                y = y0 + (i + 0.5) * 30
                b((x0 + x1) / 2, y, DECK - 6, x1 - x0, 29, 12, "plank")
        else:
            for i in range(round((x1 - x0) / 30)):
                x = x0 + (i + 0.5) * 30
                b(x, (y0 + y1) / 2, DECK - 6, 29, y1 - y0, 12, "plank")
        for x in spaced(x1 - x0 - 30, max(2, round((x1 - x0) / 260) + 1)):
            for y in (y0 + 10, y1 - 10):
                b((x0 + x1) / 2 + x, y, (BED + DECK) / 2, 22, 22, DECK - BED, "beam")
                b((x0 + x1) / 2 + x, y, DECK + 30, 26, 26, 50, "beam")

    deck(0, length - 300, -150, 150, False)
    deck(length - 300, length, -head / 2, head / 2, True)
    for x in spaced(length - 200, round(length / 500)):
        b(length / 2 + x, -160, DECK + 14, 40, 6, 6, "iron")
    for y in (-head / 2 + 30, head / 2 - 30):
        b(length - 150, y, DECK + 40, 36, 36, 60, "black")
        m.lantern(length - 150, y, DECK + 140)
        b(length - 150, y, DECK + 80, 12, 12, 70, "beam")
        lit(m, length - 150, y, DECK + 140, 560)
    b(length * 0.4, 90, DECK + 40, 80, 80, 80, "plank")
    b(length * 0.6, -100, DECK + 30, 60, 60, 60, "plank", rz=0.3)
    m.ring(length - 60, 0, DECK + 30, 26, 12, 60, "plank", 8)
    # The stem's side rails stop where the cross-head opens out.
    m.solid += [((length - 300) / 2, y * 170, length - 300, 20, 200) for y in sides]
    m.solid += [(length - 300 - 10, y * (head / 2 + 150) / 2, 20, head / 2 - 150, 200) for y in sides]
    m.solid += [(length + 10, 0, 20, head, 200)]
    m.solid += [(length - 150, y * (head / 2 + 10), 300, 20, 200) for y in sides]
    return m


def tool(name):
    m = Asset(name)
    b = m.box
    if name == "ToolCrate":
        b(0, 0, -40, 44, 50, 40, "plank")
        b(0, 0, -16, 46, 52, 6, "beam")
        b(0, 0, -6, 8, 30, 8, "beam")
    elif name == "ToolBasket":
        b(0, 0, -44, 40, 36, 26, "ochre")
        b(0, 0, -30, 34, 30, 8, "e05656")
        for s in sides:
            b(0, s * 16, -16, 6, 4, 40, "ochre")
        b(0, 0, 2, 6, 34, 6, "ochre")
    elif name == "ToolSack":
        b(0, 0, -44, 38, 34, 50, "linen")
        b(0, 0, -14, 12, 12, 16, "ochre")
    elif name == "ToolMug":
        b(0, 0, 4, 12, 12, 18, "ochre")
        b(0, 0, 14, 13, 13, 3, "linen")
        b(0, 8, 4, 4, 4, 12, "ochre")
    elif name == "ToolBroom":
        b(0, 0, 10, 5, 5, 130, "plank")
        b(0, 0, -64, 22, 10, 30, "ochre")
    elif name == "ToolLantern":
        b(0, 0, -6, 4, 4, 16, "iron")
        b(0, 0, -28, 18, 18, 24, "light")
        b(0, 0, -16, 22, 22, 4, "iron")
        b(0, 0, -42, 22, 22, 4, "iron")
    elif name == "ToolFish":
        b(0, 0, -14, 3, 3, 26, "linen")
        for i in range(3):
            b(0, (i - 1) * 9, -36, 6, 8, 30, ["8f9aa6", "a5b2bd", "c58f72"][i])
    elif name == "ToolLedger":
        b(0, 0, 2, 28, 6, 36, "1e3a5c")
        b(0, -3, 2, 24, 2, 32, "linen")
    elif name == "ToolHammer":
        b(0, 0, 10, 6, 6, 54, "plank")
        b(0, 0, 36, 12, 26, 12, "iron")
    return m


TOOLS = ["ToolCrate", "ToolBasket", "ToolSack", "ToolMug", "ToolBroom", "ToolLantern", "ToolFish", "ToolLedger",
         "ToolHammer"]
TREES = {"Alder": 650, "Pine1": 910, "Pine2": 1310, "Pine3": 1640}


def props():
    yield lamp_post()
    yield wall_lantern()
    yield stall("StallRed", "9c3943", ["produce", "produce", "bread"])
    yield stall("StallBlue", "3c4a6b", ["cloth"])
    yield stall("StallGreen", "2f5a52", ["pots", "produce"])
    yield stall("StallGold", "c8923f", ["bread", "fish"])
    yield stall("StallFish", "33463a", ["fish"])
    yield fountain()
    yield bench()
    yield tavern_table()
    yield crates()
    yield barrels()
    yield sacks()
    yield cart()
    yield notice_board()
    yield forge()
    yield weapon_rack()
    yield crane()
    yield haystack()
    yield linden()
    for i, (name, h) in enumerate(TREES.items()):
        yield tree(name, i, h)
    for name, key in (("BridgeSouth", "SouthBridge"), ("BridgeWest", "WestBridge"),
                      ("BridgeOuter", "OuterBridge"), ("BridgeNorth", "NorthBridge")):
        x0, y0, x1, y1 = BRIDGES[key]
        yield bridge(name, max(x1 - x0, y1 - y0))
    for _, length in PIERS:
        yield pier(f"Pier{length}", length, PIER_HEAD)
    for name in TOOLS:
        yield tool(name)
