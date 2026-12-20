from paint import *


def rose(a, b, R):
    def xy(i, r):
        return a + R * r * sin(pi * i / 16), b - R * r * cos(pi * i / 16)

    for k in [1, 0.96, 0.78, 0.74, 0.54, 0.49]:
        oval(a, b, k * R, k * R, None, ink, 0.5 if k != 0.96 else 1.2)
    for i in range(128):
        line([xy(i / 4, 0.96), xy(i / 4, 0.905 if i % 4 else 0.84)], ink, 0.34)
    for i in list(range(2, 32, 4)) + list(range(4, 32, 8)) + list(range(0, 32, 8)):
        tip = xy(i, 0.73 if i % 4 else 0.92 if i % 8 else 1.24)
        for side in (-1, 1):
            poly(
                [(a, b), xy(i + side * 2.1, 0.22 if i % 4 else 0.29), tip],
                ("#fff1bd" if side < 0 else "#974333" if i % 8 == 0 else "#304848"),
                ink,
                0.65,
            )
    for r, col in [(0.15, "#f3d288"), (0.105, ink), (0.075, "#e1aa48")]:
        oval(a, b, r * R, r * R, col, ink, 0.8)
    for i, t in enumerate("NESW"):
        label(*xy(i * 8, 1.46), t, R * 0.27, ink, 2)


def ship(a, b, s):
    def tr(p):
        return [(a + x * s, b + y * s) for x, y in p]

    def ln(p, w=0.55):
        line(tr(p), ink, w * s)

    def fill(p, c):
        poly(tr(p), c, ink, 0.65 * s)

    fill(
        [
            (-18, -6),
            (-16, 0),
            (-11, 4),
            (12, 4),
            (21, -4),
            (5, -1),
            (-9, -2),
            (-10, -5),
        ],
        "#a86a41",
    )
    ln([(-16, -1), (0, 2), (14, 1)])
    ln([(15, 0), (26, -10)])
    for x, h, w in [(-11, -22, 4), (0, -31, 8), (12, -23, 5)]:
        ln([(x, 0), (x, h)], 1)
        fill([(x, h), (x - 8, h + 1), (x, h + 3)], "#943d29")
        for v, k in [(h + 5, 0.72), (h * 0.53, 1)]:
            v2 = v - h * 0.33
            fill(
                [
                    (x - w * k, v),
                    (x + w * k, v),
                    (x + w * k + 2, v2 - 4),
                    (x + w * k, v2),
                    (x, v2 - 1),
                    (x - w * k, v2),
                    (x - w * k + 1, v + 4),
                ],
                "#f5deaa",
            )
            ln(
                [
                    (x - w * k + 2, v + 1),
                    (x - w * k + 3, v + 4),
                    (x - w * k + 2, v2 - 1),
                ],
                0.38,
            )
    ln([(-3, -10), (3, -10)])
    ln([(0, -13), (0, -7)])
    for j in range(9):
        x = rng(-26, 12)
        ln([(x, j + 3), (x + 8, j + 2.7), (x + 14, j + 3)], 0.4)


def serpent(a, b, s):
    def tr(p):
        return [(a + x * s, b + y * s) for x, y in p]

    def ln(p, w=0.45):
        line(tr(p), ink, w * s)

    def fill(p, c):
        poly(tr(p), c, ink, 0.7 * s)

    for x, r in [(8, 16), (34, 11)]:
        arc = [(x + r * cos(j * pi / 30), -r * sin(j * pi / 30)) for j in range(31)]
        fill(
            arc
            + [
                (x + (r - 6) * cos(j * pi / 30), -(r - 6) * sin(j * pi / 30))
                for j in range(30, -1, -1)
            ],
            "#54817a",
        )
        for j in range(1, 30, 3):
            u, v = arc[j]
            fill([arc[j - 1], (u + 2, v - 3), arc[j + 1]], "#9c6a37")
            ln([(u, v), (x + (u - x) * 0.8, v * 0.8)])
    fill(
        [
            (-28, 0),
            (-24, -8),
            (-25, -15),
            (-33, -17),
            (-42, -17),
            (-46, -22),
            (-39, -23),
            (-31, -28),
            (-20, -26),
            (-13, -18),
            (-10, -8),
            (-13, 0),
        ],
        "#63887a",
    )
    fill([(-29, 0), (-23, -10), (-27, -17), (-21, -14), (-19, -8), (-22, 0)], "#e5c285")
    for j in range(6):
        ln([(-24 - j * 0.6, -11 + j * 2), (-19 - j * 0.49, -10 + j * 2)])
    for j in range(7):
        x = -26 + j * 2.6
        y = -27 + j * j * 0.5
        fill([(x, y), (x + 6, y - 5), (x + 2.6, y + j)], "#bd7543")
    oval(*tr([(-32, -23)])[0], 2 * s, 1.8 * s, "#edc970", ink)
    oval(*tr([(-32, -23)])[0], s, s, ink)
    ln([(-46, -21), (-39, -19), (-31, -20)])
    for j in range(21):
        x = rng(-54, 40)
        y = rng(0, 8)
        ln([(x, y), (x + 4, y - 0.6), (x + 6, y), (x + 12, y - 0.6)])


def arms(a, b, i):
    gilt = "#f3ce78"
    fill = ["#883e2c", "#24645c", "#484371", "#333e42", "#29484a"][i]
    for r, c in [(1, gilt), (0.84, fill)]:
        poly(
            [
                (a + x * r, b + y * r)
                for x, y in [
                    (-16, -16),
                    (0, -19),
                    (16, -16),
                    (15, 4),
                    (10, 12),
                    (0, 20),
                    (-10, 12),
                    (-15, 4),
                ]
            ],
            c,
            ink,
            0.88,
        )
    if i == 0:
        oval(a, b + 1, 7, 6, gilt)
        line([(a, b), (a + 1, b - 8), (a + 6, b - 11)], gilt, 1.4)
        oval(a - 3, b - 7, 3, 1.5, gilt)
    if i == 1:
        for j in range(3):
            y = b - 6 + j * 5
            line([(a - 9, y), (a - 5, y - 2), (a + 4, y + 2), (a + 8, y)], gilt, 1.7)
    if i == 2:
        for x, h in [(-6, 4), (0, 10), (6, 4)]:
            poly(
                [(a + x, b - h - 2), (a + x + 2, b), (a + x, b + h), (a + x - 2, b)],
                gilt,
            )
    if i == 3:
        line(
            [(a - 8, b + 4), (a - 2, b - 9), (a + 4, b + 4), (a - 8, b + 4)], gilt, 1.6
        )
        line(
            [(a + 4, b - 11), (a + 1, b - 5), (a + 6, b - 3), (a + 2, b + 8)],
            "#f38752",
            2.2,
        )
    if i == -1:
        poly(
            [
                (a, b - 13),
                (a + 2, b - 2),
                (a + 9, b),
                (a + 2, b + 2),
                (a, b + 13),
                (a - 2, b + 2),
                (a - 9, b),
                (a - 2, b - 2),
            ],
            gilt,
        )
