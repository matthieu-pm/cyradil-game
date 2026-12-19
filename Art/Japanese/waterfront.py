from kit import Asset, beam, cedar, rail, sides, spaced, stone


def bridge():
    m = Asset("CanalBridge")
    b = m.box
    for j in range(32):
        y = (j - 15.5) * 25
        z = deck(y)
        b(0, y, z - 15, 310, 25, 30, ("6e6766", "716968", "685f5f"))
        for s in sides:
            b(s * 149, y, z, 18, 25, 19, stone)
    for s in sides:
        for i in range(-4, 5):
            y = i * 98
            z = deck(y)
            b(s * 145, y, z + 36, 14, 14, 86, stone)
            b(s * 145, y, z + 79, 18, 18, 6, "817872")
            if i % 2 == 0:
                b(s * 140, y, z - 127, 27, 17, 260, beam)
            if i < 4:
                for h in (29, 63):
                    m.beam((s * 145, y, z + h), (s * 145, y + 98, deck(y + 98) + h), 7, "322522")
    return m


def deck(y):
    return round(34 * (1 - (y / 400) ** 2))


def dock():
    m = Asset("Wharf")
    b = m.box
    for x in spaced(380, 20):
        b(x, 0, -80, 19, 117, 16, ("72442c", "815037", "633820"))
    for s in sides:
        b(0, s * 51, -100, 400, 15, 28, beam)
        for t in sides:
            b(s * 122, t * 43, -205, 24, 24, 254, cedar)
            b(s * 124, t * 46, -201, 11, 26, 238, beam)
        m.beam((s * 123, -43, -170), (s * 58, -43, -110), 14, cedar)
    rail(m, 0, -50, -72, 381, 60)
    return m


def terrain():
    yield bridge()
    yield dock()
    m = Asset("QuayWall")
    for x in spaced(375, 16):
        m.box(x, 0, -140, 25, 29, 281, ("656067", "786e6c", "716b68", "71686a"))
        m.box(x, -2, -7, 24, 35, 16, "8b8276")
        for _ in range(5):
            m.box(x + m.rng.randint(-9, 9), -15, m.rng.randint(-235, -19), 4, 2, m.rng.randint(9, 53), stone)
    yield m
    m = Asset("CanalWater")
    m.box(0, 0, -247, 5600, 4800, 80, "236067")
    for _ in range(300):
        m.box(
            m.rng.randint(-2710, 2710),
            m.rng.randint(-2390, 2390),
            -207,
            m.rng.randint(14, 116),
            m.rng.randint(4, 11),
            1,
            ("447f83", "327277", "488589"),
        )
    yield m
    m = Asset("Earth")
    m.box(0, 0, -134, 400, 400, 268, "b48760")
    for i in range(20):
        for j in range(20):
            if m.rng.random() < 0.72:
                m.box(
                    i * 20 - 190,
                    j * 20 - 190,
                    0,
                    m.rng.randint(6, 19),
                    m.rng.randint(5, 18),
                    0.42,
                    ("b99069", "ab7f58", "ac805b", "c59568"),
                )
    yield m
    m = Asset("Moss")
    for j in range(95):
        m.box(
            m.rng.randint(-139, 139),
            m.rng.randint(-126, 126),
            1,
            m.rng.randint(36, 111),
            m.rng.randint(27, 102),
            m.rng.uniform(1, 2),
            ("597238", "66883c", "698337", "768e42"),
        )
    for _ in range(85):
        m.box(m.rng.randint(-146, 146), m.rng.randint(-135, 135), 3, 9, 7, 3, ("81983a", "90a24f", "4f6833"))
    yield m
    m = Asset("SteppingStones")
    for i in range(5):
        for j in range(5):
            x = i * 44 - 88 + m.rng.randint(-6, 6)
            y = j * 37 - 74 + m.rng.randint(-4, 4)
            c = m.rng.choice(("cfb693", "a89884", "c1ae95", "ded2b7"))
            w = m.rng.randint(24, 38)
            m.box(x, y, 2, w, 22, 4, c)
            m.box(x, y, 2, w - 9, 31, 4.2, c)
    yield m
    m = Asset("WoodenFence", 206, 12)
    rail(m, 0, 0, 0, 193)
    yield m
