"""Centimetres, front towards -Y. Reuse the game's seeded block builder."""

from math import cos, pi, sin

from Medieval.grid import Model, sides

ink = "241e21"
beam = "472a20"
cedar = "72402a"
red = "ab2222"
lacquer = "751620"
rice = "fff1cd"
gold = "efa839"
stone = "55555a"
blue = "234979"
plum = "592653"
tile = ("222622", "313732", "40463f")
jade = ("064535", "086247", "167957")
grey = ("45464b", "63666b", "848489")
clay = ("55301e", "904524", "b8662e")


class Asset(Model):
    def __init__(self, name, w=0, d=0):
        super().__init__(name, w, d)

    def box(self, x, y, z, w, d, h, color, **angles):
        if isinstance(color, tuple):
            color = self.rng.choice(color)
        super().box(x, y, z, w, d, h, "fff1af" if color == "paper" else color, **angles)
        center, size, rotation, tint, lit = self.parts[-1]
        self.parts[-1] = (center, size, rotation, tint, lit or color == "paper")

    def add(self, item, x, y, z, turn=0):
        a = self.angle
        for (i, j, k), size, (rx, ry, rz), color, lit in item.parts:
            for _ in range(turn):
                i, j = -j, i
            pos = (x + i) * cos(a) - (y + j) * sin(a), (x + i) * sin(a) + (y + j) * cos(a), z + k
            self.parts.append((pos, size, (rx, ry, rz + a + turn * pi / 2), color, lit))


def spaced(length, n):
    return [(i / (n - 1) - 0.5) * length for i in range(n)]


glyphs = {
    "山": [8, 8, 73, 73, 73, 73, 127],
    "川": [33, 41, 41, 41, 41, 41, 65],
    "口": [127, 65, 65, 65, 65, 65, 127],
    "米": [42, 8, 127, 28, 42, 73, 8],
    "屋": [127, 65, 127, 94, 100, 94, 127],
    "酒": [95, 10, 95, 85, 23, 81, 95],
    "日": [62, 34, 34, 62, 34, 34, 62],
    "本": [8, 8, 127, 28, 42, 93, 8],
    "市": [8, 127, 8, 62, 42, 42, 8],
    "大": [8, 8, 127, 8, 20, 34, 65],
    "吉": [8, 127, 8, 62, 0, 62, 34, 62],
    "千": [6, 56, 8, 127, 8, 8, 8],
    "寺": [8, 62, 8, 127, 4, 127, 36, 20],
    "月": [62, 34, 62, 34, 62, 34, 66],
    "三": [62, 0, 0, 28, 0, 0, 127],
    "木": [8, 8, 127, 28, 42, 73, 8],
    "井": [20, 127, 20, 20, 127, 20, 36],
    "一": [0, 0, 0, 127, 0, 0, 0],
    "田": [127, 73, 73, 127, 73, 73, 127],
    "水": [8, 9, 106, 28, 42, 73, 24],
}


def lettering(m, x, y, z, word, pitch, color):
    for i, c in enumerate(word):
        for j, row in enumerate(glyphs[c]):
            for k in range(7):
                if row & (64 >> k):
                    m.box(
                        x + ((i - (len(word) - 1) / 2) * 10 + k - 3) * pitch,
                        y,
                        z + (3 - j) * pitch,
                        pitch,
                        1,
                        pitch,
                        color,
                    )


def lantern(m, x, y, z):
    b = m.box
    b(x, y, z, 24, 24, 28, "ef3231")
    for s in sides:
        b(x, y, z + s * 14, 19, 19, 5, red)
        b(x, y, z + s * 18, 16, 16, 4, ink)
        b(x + s * 12, y, z, 4, 16, 23, "d72124")
        b(x, y + s * 12, z, 16, 4, 23, "d72124")
        b(x + s * 14, y, z, 2, 5, 15, "light")
        b(x, y + s * 14, z, 5, 2, 15, "light")
    b(x, y, z - 23, 9, 9, 7, gold)
    b(x, y, z - 28, 4, 4, 5, gold)
    b(x, y, z + 23, 4, 4, 8, ink)


def noren(m, x, y, z, w, h, color, word=""):
    b = m.box
    b(x, y, z, w + 14, 5, 5, beam)
    n = 2 * len(word) - 1 if word else 2
    for i in range(n):
        u = x + w * ((i + 0.5) / n - 0.5)
        b(u, y, z - h / 2, w / n - 2, 3, h, color)
        for t in (5, 10):
            b(u, y - 1.6, z - t, w / n - 2, 1, 2, rice)
        if word:
            if i % 2 == 0:
                lettering(m, u, y - 2, z - h * 0.56, word[i // 2], min(h / 11, w / n / 10), rice)
            for dx in spaced(w / n - 10, 7):
                b(u + dx, y - 2, z - h + 4, 2, 1, 2, rice)
        else:
            for r in range(2):
                for j in range(16):
                    f = (j + 4 * r) % 8
                    b(
                        u + (j - 7.5) * (w / 2 - 3) / 16,
                        y - 2,
                        z - h + 5 + r * 14 + min(f, 7 - f) * 3,
                        (w / 2 - 3) / 16,
                        1,
                        4,
                        rice,
                    )


def rail(m, x, y, z, w, h=70, paint=cedar, detail=False):
    b = m.box
    for u in spaced(w, max(3, round(w / 87) + 1)):
        b(x + u, y, z + h * 0.54, 10, 10, h * 1.08, paint)
        b(x + u, y, z + h * 1.08, 13, 13, 4, paint)
    for t in (0.33, 0.88):
        b(x, y, z + h * t, w + 14, 8, 7, paint)
    if detail:
        b(x, y, z + 5, w, 6, 5, paint)
        n = round(w / 35)
        for i in range(n):
            u = x + w * ((i + 0.5) / n - 0.5)
            b(u, y, z + 13, 17, 6, 4, paint)
            for s in sides:
                b(u + 7 * s, y, z + 9, 4, 5, 9, paint)


def stairs(m, y, z, w, n):
    for j in range(n):
        h = z * (n - j) / n
        m.box(0, y - 13 - j * 26, h / 2, w, 26, h, "78726a")
        m.box(0, y - 14 - j * 26, h - 1, w, 27, 3, "a6a091")
