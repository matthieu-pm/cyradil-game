from kit import sides
from waterfront import deck


def layout():
    yield "CanalWater", 0, 0, 0
    for s in sides:
        yield "CanalBridge", s * 1400, 0, 0
        for x in range(-2200, 2400, 400):
            for y in range(600, 2400, 400):
                yield "Earth", x, s * y, 0
            yield "QuayWall", x, s * 400, 1 - s
            yield "QuayWall", x, s * 2400, 1 + s
            if abs(x) != 1400:
                yield "Wharf", x, s * 326, 1 - s
        for y in range(600, 2400, 400):
            for t in sides:
                yield "QuayWall", t * 2400, s * y, t
        for t in sides:
            for x in (1190, 1610):
                yield "StreetLamp", t * x, s * 460, 0

    yield from [
        ("Shrine", -1940, 1010, 0),
        ("Machiya", -1130, 1020, 0),
        ("RiceMerchant", -467, 1030, 0),
        ("DoubleShop", 535, 1040, 0),
        ("Townhouse", 1560, 1040, 0),
        ("RiversideInn", -1820, 1890, 0),
        ("Storehouse", -861, 1910, 1),
        ("TempleHall", 260, 1930, 0),
        ("BlackPagoda", 1750, 1910, 0),
        ("Townhouse", -1960, -925, 1),
        ("TempleHall", -625, -916, 0),
        ("RiversideInn", 690, -1030, 0),
        ("JadePagoda", 1900, -963, 0),
        ("Machiya", -1890, -1830, 1),
        ("Storehouse", 959, -2000, 2),
        ("Shrine", 1870, -1940, 1),
        ("Rickshaw", -2275, 602, 0),
        ("Handcart", -803, 993, 0),
        ("Rickshaw", 116, -1121, 0),
        ("Handcart", -871, -2130, 1),
        ("MarketStall", -1470, 827, 1),
        ("RiceStall", -106, 717, 0),
        ("NoodleStall", -1106, -1670, 0),
        ("MarketStall", -690, -1808, 0),
        ("RiceStall", -108, -1842, 0),
        ("NoodleStall", 278, -2110, 0),
        ("NoodleStall", -1477, -2104, 1),
        ("TempleScreen", 1084, 2110, 0),
        ("TempleScreen", 1084, 2313, 0),
        ("BambooPlanter", 1116, 745, 0),
        ("BambooPlanter", -2260, 1430, 1),
        ("RedBanner", -1380, 633, 0),
        ("PlumBanner", -755, 586, 0),
        ("BlueBanner", 50, 623, 0),
        ("YellowBanner", 1810, 688, 0),
        ("BlueBanner", -1313, -1690, 1),
        ("RedBanner", 36, -1820, 0),
        ("StreetLamp", -174, 466, 0),
        ("StreetLamp", -2100, 467, 0),
        ("StreetLamp", 2160, 489, 0),
        ("StreetLamp", -1900, -1420, 0),
        ("StreetLamp", -565, -479, 0),
        ("StreetLamp", -365, -2182, 0),
        ("StreetLamp", -1261, -1985, 0),
        ("StreetLamp", -432, -1440, 0),
        ("StreetLamp", 1501, -2254, 0),
        ("Cask", -250, 643, 0),
        ("Cask", -316, 643, 0),
        ("RedCase", -637, 643, 0),
        ("GreenCase", -707, 643, 0),
        ("BlueCase", -1282, -1770, 0),
        ("RiceBasket", -780, 1264, 0),
        ("SmallBasket", -760, 1198, 0),
        ("RiceSack", -917, 1440, 1),
        ("MilletSack", -852, 1440, 1),
        ("WoodenCrate", -2240, -1570, 0),
        ("WoodenCrate", -2220, -1680, 0),
        ("Cask", 1194, -1570, 0),
        ("Cask", 1129, -1570, 0),
        ("Stool", -671, -1900, 0),
    ]
    for x, y in [(-1043, 641), (639, 649), (-722, -1705), (-203, -1960)]:
        for i, name in enumerate(("Apples", "Oranges", "Greens", "Roots")):
            yield name, x - 129 + 86 * i, y, 0
    yield "Pickles", -198, -2040, 0
    for x, y in [
        (-2274, -520),
        (-1410, -1266),
        (-2244, -2158),
        (110, -614),
        (2252, -1514),
        (1390, -1640),
        (2106, 990),
        (2270, 2240),
        (1130, 1620),
        (-402, 1513),
        (-1384, 1488),
        (-1305, 2235),
    ]:
        yield "Moss", x, y, 0
        yield "CamphorTree", x, y, 0
    for x, y in [
        (-2220, 863),
        (-1445, 975),
        (-103, 1060),
        (1193, 1140),
        (2078, 1355),
        (-2100, 2065),
        (1111, 2197),
        (-1572, -863),
        (-2265, -1261),
        (334, -852),
        (2245, -1153),
        (1990, -2136),
        (1389, -1945),
        (-1109, -1824),
        (-2037, -2182),
    ]:
        yield "Moss", x, y, 0
    for x, y in [(-1970, 577), (-477, 546), (1526, 608), (246, 1419), (-633, -1506), (695, -1685)]:
        yield "SteppingStones", x, y, 0
    for x, y in [
        (1530, 764),
        (-1810, 1440),
        (690, -1480),
        (1748, 1556),
        (-1940, 654),
        (-616, -1291),
        (254, 1565),
        (1900, -610),
    ]:
        for s in sides:
            yield "StoneLantern", x + s * 204, y, 0
    for x, y in [(1334, 703), (944, -1498), (-1962, 1380), (-1680, 1380), (-2303, -846), (1331, -2071)]:
        yield "TallBamboo", x, y, 0
        yield "ShortBamboo", x + 43, y, 0
    for x in (-2210, -2000, -1790, 1780, 1990, 2200):
        yield "WoodenFence", x, -2344, 0


def barriers(models):
    for s in sides:
        yield 0, s * 1400, -100, 4800, 2000, 200
        yield 0, s * 2410, 140, 4800, 20, 280
        yield s * 2410, 0, 140, 20, 4800, 280
        yield s * 1975, 0, 140, 850, 800, 280
        for j in range(32):
            y = j * 25 - 387.5
            height = deck(y) + 40
            yield s * 1400, y, height / 2 - 40, 310, 25, height
        for t in sides:
            yield s * 1400 + t * 145, 0, 65, 20, 800, 130
    yield 0, 0, 140, 2498, 800, 280
    for name, x, y, turn in layout():
        w, d = models[name].footprint
        if w and d:
            if turn % 2:
                w, d = d, w
            yield x, y, 110, w, d, 220
