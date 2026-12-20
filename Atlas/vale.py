from PIL import Image, ImageDraw
from world import rivers, ground, LineString, rng, random, math
from shapely import contains_xy, Point

streams = [LineString(l) for l in rivers[:3]]
import numpy as np

random.seed(272)
S = 16
width, height = 192, 144


def pixel(x, y):
    return round((x - 204) * S), round((y - 186) * S)


def line(p, c, w):
    d.line([pixel(*q) for q in p], c, max(1, round(w * S)), joint="curve")


def polygon(p, c, b):
    d.polygon([pixel(*q) for q in p], c)
    line(p + [p[0]], b, 0.09)


def oval(x, y, r, h, c, b):
    d.ellipse((*pixel(x - r, y - h), *pixel(x + r, y + h)), c, b, 2)


w, h = width * S, height * S
im = (
    Image.open("wash.webp")
    .crop((204 * 4, 186 * 4, 396 * 4, 330 * 4))
    .convert("RGB")
    .resize((w, h), Image.Resampling.BICUBIC)
)
d = ImageDraw.Draw(im, "RGBA")
for i in range(3100):
    x, y = rng(204, 396), rng(186, 330)
    line([(x, y), (x + 0.44, y - 0.16), (x + 0.9, y)], "#6a723b71", 0.07)
for x, y, n in [
    (297, 261, 8),
    (285, 245, 6),
    (303, 259, 7),
    (295, 282, 13),
    (300, 274, 4),
    (341, 267, 9),
    (309, 270, 5),
]:
    for j in range(2 * n):
        a, b = x + rng(-n, n), y + rng(-n * 0.68, n * 0.68)
        u, v = rng(1, 3), rng(0.85, 2.4)
        polygon(
            [(a, b), (a + u, b - 0.4), (a + u + 0.4, b + v - 0.4), (a + 0.4, b + v)],
            random.choice(["#deb668", "#d9c67f", "#a6b764"]),
            "#87764c",
        )
        for k in range(1, 5):
            f = k / 5
            line(
                [(a + 0.4 * f, b + v * f), (a + u + 0.4 * f, b + v * f - 0.4)],
                "#fbdf9999",
                0.08,
            )
for course in rivers[:3]:
    for c, t in [
        ("#6d6942", 1.33),
        ("#ffedbf", 1.15),
        ("#528995", 0.91),
        ("#78b3b0", 0.5),
    ]:
        line(course, c, t)
for i in range(580):
    x, y = rng(206, 393), rng(189, 327)
    if y > 288 and rng(0, 1) < 0.78:
        continue
    for j in range(19):
        u, v = x + rng(-6, 6), y + rng(-3, 3)
        if (
            min(
                math.hypot(u - a, v - b)
                for a, b in [(295, 261), (302, 259), (295, 282), (284, 245), (341, 267)]
            )
            < 5
        ):
            continue
        if any(l.distance(Point(u, v)) < 1.6 for l in streams):
            continue
        s = rng(0.5, 1.22)
        color = random.choice(["#788e53", "#5f7c46", "#8c9d57", "#738d51"])
        line([(u - 0.25, v), (u + 0.3, v)], "#615a32", 0.09)
        line([(u, v), (u, v - s)], "#45371e", 0.13)
        if y < 224:
            polygon(
                [
                    (u - 0.55 * s, v - s * 0.3),
                    (u, v - 2 * s),
                    (u + 0.55 * s, v - s * 0.3),
                ],
                "#4d7257",
                "#374335",
            )
        else:
            oval(u, v - s, s * 0.73, s * 0.78, color, "#415032")
        line(
            [(u - 0.32 * s, v - s), (u - 0.18 * s, v - s * 1.35), (u, v - s * 1.43)],
            "#ced588",
            0.11,
        )
for n in range(4):
    for j in range(7):
        a, b = 298.2 + j * 0.59, 259 + n * 0.74
        oval(a, b, 0.22, 0.21, "#576e39", "#3c552e")
        oval(a + 0.06, b, 0.07, 0.07, "#b64727", None)
x, y = np.meshgrid(np.linspace(-1, 1, width * 4), np.linspace(-1, 1, height * 4))
fade = (1 - (x * x + y * y)) / 0.38
mask = contains_xy(ground.buffer(-3), 300 + x * 96, 258 + y * 72)
im.putalpha(Image.fromarray(np.uint8(255 * mask * np.clip(fade, 0, 1))).resize((w, h)))
im.save("vale.webp", quality=92)
