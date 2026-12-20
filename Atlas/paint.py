from PIL import Image, ImageDraw, ImageFont, ImageChops
from world import *
import numpy as np
from scipy.ndimage import distance_transform_edt
from math import sin, cos, pi
import os, sys

D = json.loads(Path("world.js").read_text()[14:-2])
S = int(os.getenv("S", 4))
W, H = 1600 * S, 940 * S
size = (W, H)


def pt(x, y):
    return round(x * S), round(y * S)


def path(p):
    return [pt(x, y) for x, y in p]


def line(p, c, w=0.35):
    d.line(path(p), c, max(1, round(w * S)), joint="curve")


def poly(p, c, b=None, w=0.35):
    d.polygon(path(p), c)
    if b:
        line(p + [p[0]], b, w)


def oval(x, y, r, h, c, b=None, w=0.35):
    d.ellipse((*pt(x - r, y - h), *pt(x + r, y + h)), c, b, max(1, round(w * S)))


def font(s, i=0):
    return ImageFont.truetype(
        "/System/Library/Fonts/Supplemental/"
        + ("SnellRoundhand.ttc" if i == 4 else "Baskerville.ttc"),
        max(1, round(s * S)),
        index=0 if i == 4 else i,
    )


def label(x, y, t, s, c, i=0, stroke=0, halo="#f7e5b7"):
    d.text(
        pt(x, y),
        t,
        c,
        font(s, i),
        anchor="mm",
        stroke_width=int(S * stroke),
        stroke_fill=halo,
    )


ink = "#493628"
sea = "#345c60"


def noise(n):
    return np.array(
        Image.fromarray(
            rand.normal(0, 1, (round(940 / n), round(1600 / n))).astype("f")
        ).resize((1600, 940), Image.Resampling.BICUBIC)
    )


def composite(world=True):
    im = Image.open("vellum.webp").convert("RGB")
    for fn in ["wash", "relief"] + (["margins"] if world else []):
        layer = Image.open(fn + ".webp")
        im.paste(layer, mask=layer.getchannel("A"))
    return im


if __name__ == "__main__":
    rand = np.random.default_rng(856)
    random.seed(100)
    mask = Image.new("L", size)
    d = ImageDraw.Draw(mask)
    for c in continents:
        for ring in [c["coast"]] + c["islands"]:
            poly(ring, 255)
        for ring in c["lakes"]:
            poly(ring, 0)

    def raster(p, w=1):
        im = Image.new("L", (1600, 940), 255)
        for l in p:
            ImageDraw.Draw(im).line(l, 0, w)
        return distance_transform_edt(im)

    m = np.asarray(mask.resize((1600, 940))) > 130
    dist = distance_transform_edt(~m)
    inland = distance_transform_edt(m)
    r = raster(ridges)
    water = raster([[(int(x), int(y)) for x, y in l] for l in rivers])
    y, x = np.mgrid[:940, :1600]
    warp = noise(24) * 5 + noise(7) * 2 + noise(2) * 1.5
    height = np.exp(-((r / 19) ** 2)) * 0.75 + noise(16) * 0.08
    lat = abs(y - 470 + warp)

    def rgb(code):
        return np.array(list(bytes.fromhex(code)), dtype="f")

    def mix(a, b, t):
        return a + (b - a) * np.clip(t, 0, 1)[:, :, None]

    def band(center, width):
        return np.exp(-(((lat - center) / width) ** 2))

    def patch(a, b, w, h):
        return np.exp(-(((x - a) / w) ** 2 + ((y - b) / h) ** 2))

    wet = (
        band(0, 85) * 0.9
        + band(245, 65) * 0.75
        + band(320, 55) * 0.34
        + noise(44) * 0.14
        + noise(9) * 0.055
    )
    wet += (
        patch(197, 235, 88, 83) * 0.5
        + patch(1351, 435, 99, 104) * 0.7
        + patch(810, 572, 98, 86) * 0.6
        + patch(270, 553, 99, 54) * 0.6
    )
    wet -= (
        patch(514, 141, 100, 63) * 0.74
        + patch(1124, 353, 99, 89) * 0.88
        + patch(569, 663, 96, 55) * 0.57
        + patch(766, 762, 45, 75) * 0.59
    )
    wet += (
        patch(1252, 589, 50, 75) * 0.59
        + patch(247, 361, 61, 57) * 0.33
        + patch(320, 270, 82, 60) * 0.28
    )
    wet += 0.46 * np.exp(-((water / 9) ** 2))
    biome = mix(rgb("e49d4b"), rgb("eed595"), wet + 0.27)
    biome = mix(biome, rgb("95af76"), (wet - 0.23) * 1.3)
    biome = mix(biome, rgb("508968"), (wet - 0.76) * 1.05)
    biome = mix(biome, rgb("74938a"), (lat - 258) / 65)
    biome = mix(biome, rgb("d5e5e3"), (lat - 319) / 52)
    biome = mix(biome, rgb("b59371"), height * 0.75)
    biome = mix(biome, rgb("f6f1db"), (lat + height * 129 - 332) / 45)
    biome = mix(biome, rgb("a98472"), patch(178, 626, 47, 94))
    biome = mix(
        biome, rgb("83b9aa"), patch(1358, 431, 68, 34) + patch(785, 645, 53, 33)
    )

    def textured(a):
        field = noise(93) * 5 + noise(23) * 4 + noise(6) * 3 + noise(1) * 4
        im = Image.fromarray(np.uint8(np.clip(a + field[:, :, None], 0, 255))).resize(
            size, Image.Resampling.BICUBIC
        )
        grain = Image.fromarray(np.uint8(np.clip(rand.normal(128, 7, (H, W)), 0, 255)))
        return ImageChops.add(im, Image.merge("RGB", (grain,) * 3), 1, -128)

    if "ink" not in sys.argv:
        base = mix(rgb("b8d2bb"), rgb("669fa2"), (dist + warp * 0.45) / 45)
        base = mix(base, rgb("a8c6b6"), (dist - 38 + warp) / 124)
        edge = np.minimum.reduce([x, 1600 - x, y, 940 - y])
        base = mix(base, rgb("ead4a6"), np.exp(-edge / 46) * 0.91)
        base = mix(base, rgb("f1dfb6"), np.exp(-dist / 6) * 0.84)
        im = textured(base)
        d = ImageDraw.Draw(im, "RGBA")
        for a, b in [(1387, 745), (904, 151), (358, 524), (75, 824)]:
            for i in range(32):
                t = i * pi / 16
                line(
                    [(a, b), (a + 1800 * cos(t), b + 1800 * sin(t))],
                    (67, 66, 34, 32),
                    0.25,
                )
        for n in range(2500):
            a, b = rng(0, 1600), rng(0, 940)
            if dist[int(b), int(a)] > 11:
                for j in range(random.randint(1, 4)):
                    u = a + rng(-6, 6)
                    line(
                        [(u, b + j * 1.6), (u + rng(2, 12), b + j * 1.6 - 0.25)],
                        (38, 71, 62, 69),
                        0.23,
                    )
        paper = textured(mix(rgb("f2dfb6"), rgb("d8bc85"), np.exp(-inland / 6)))
        im.paste(paper, mask=mask)
        im.save("vellum.webp", quality=84)
        wash = textured(mix(biome, rgb("f7e3b2"), 0.17 + 0.6 * np.exp(-inland / 8)))
        wash.putalpha(mask)
        wash.save("wash.webp", quality=85)
        del wash, paper, im
    im = Image.new("RGBA", size)
    d = ImageDraw.Draw(im)
    for c in continents:
        for ring in [c["coast"]] + c["islands"] + c["lakes"]:
            for w, col in [
                (6, "#35596045"),
                (5, "#eddbaea3"),
                (3.1, "#36646992"),
                (2.4, "#ffecb9"),
                (1.05, "#513821"),
            ]:
                line(ring, col, w)
    for l in rivers:
        line(l, "#f5e4bd", 1.8)
        for j in range(len(l) - 1):
            line(l[j : j + 2], "#407e87", 0.47 + j / len(l) * 0.88)

    def tree(a, b, s, pine):
        dark = "#364c38"
        line([(a, b), (a, b - s)], dark, 0.46)
        line([(a - s * 0.5, b + 0.14), (a + s * 0.24, b + 0.14)], "#5e6240", 0.26)
        col = random.choice(
            ["#738755", "#697c50", "#829354", "#85915e"]
            if not pine
            else ["#486856", "#69816a", "#65816d"]
        )
        if pine:
            for j in [0, 0.23, 0.42]:
                w = s * (0.35 - j * 0.33)
                q = b - s * (0.21 + j)
                poly(
                    [(a - w, q), (a, q - s * 0.55), (a + w, q), (a, q - 0.08 * s)],
                    col,
                    dark,
                    0.24,
                )
                line([(a, q - s * 0.43), (a + w * 0.65, q - 0.1 * s)], "#b6b376", 0.26)
        else:
            oval(a, b - s * 0.56, s * 0.39, s * 0.39, col, dark, 0.28)
            line(
                [
                    (a - s * 0.28, b - s * 0.51),
                    (a - 0.19 * s, b - 0.78 * s),
                    (a, b - s * 0.86),
                ],
                "#ddca83",
                0.38,
            )
            line(
                [(a + 0.14 * s, b - s * 0.31), (a + 0.3 * s, b - s * 0.58)], dark, 0.27
            )

    def peak(a, b, s, frost, lava):
        w = s * rng(0.58, 0.97)
        t = a + rng(-0.26, 0.26) * w
        top = b - s
        lt = [
            (a - w, b),
            (a - w * 0.54, b - s * 0.4),
            (a - w * 0.44, b - s * 0.43),
            (t, top),
        ]
        rt = [
            (t, top),
            (a + w * 0.45, b - s * 0.52),
            (a + w * 0.52, b - s * 0.5),
            (a + w, b),
        ]
        mid = [
            (t, top),
            (t - 0.09 * w, top + 0.34 * s),
            (a + 0.1 * w, b - 0.55 * s),
            (a - 0.09 * w, b - 0.4 * s),
            (a + w * 0.16, b - 0.17 * s),
        ]
        muted = "#a5afab" if frost else "#aa8764"
        poly(lt + rt[1:], "#eddfbc" if not frost else "#f7f0da")
        poly(mid + rt[::-1], muted if not lava else "#94513b")
        line(lt, ink, 0.55)
        line(rt, ink, 0.59)
        line(mid, ink, 0.37)
        for j in range(2, 14):
            h = j / 16
            u = t + (a + w - t) * h
            v = top + h * s
            line(
                [
                    (u, v),
                    (u - w * 0.35 * h, v + s * 0.09),
                    (u - w * 0.58 * h, v + s * 0.12),
                ],
                "#64513e",
                0.31,
            )
            if j % 2:
                line(
                    [(t - w * 0.24 * h, v), (a - w * h * 0.93, v + s * 0.1)],
                    "#a68259",
                    0.28,
                )
        if frost or s > 23:
            poly(
                [
                    (t, top + 0.5),
                    (t - w * 0.26, top + s * 0.35),
                    (t - 0.08 * w, top + s * 0.26),
                    (t + 0.07 * w, top + s * 0.39),
                    (t + 0.12 * w, top + s * 0.22),
                    (t + 0.29 * w, top + s * 0.34),
                ],
                "#fff8e4",
            )
        if lava:
            oval(t, top + 0.2, 0.14 * w, 1, "#de682b", ink)
        for j in range(5):
            u = a + rng(-1, 1) * w
            v = b + rng(-0.06, 0.08) * s
            line([(u, v), (u + 2, v - 0.3)], "#735c41", 0.28)

    features = []
    woods = wet + noise(11) * 0.26 + noise(4) * 0.08
    for j in range(0, 940, 4):
        for i in range(0, 1600, 4):
            if inland[j, i] < 6 or water[j, i] < 2:
                continue
            if r[j, i] < 26 and random.random() < 0.14:
                features.append((j, i, 1, rng(5, 11)))
            elif woods[j, i] > 0.66 and lat[j, i] < 341 and random.random() < 0.62:
                features.append((j, i, 0, rng(4, 8.4)))
            elif wet[j, i] < 0.25 and random.random() < 0.15:
                a, b = i, j
                line(
                    [(a - 3, b), (a, b - 1.6), (a + 2, b), (a + 0.2, b - 0.5)],
                    "#a87643",
                    0.34,
                )
    for l in ridges:
        spine = LineString(l)
        for j in np.arange(0, spine.length, 9):
            p = spine.interpolate(j)
            features.append(
                (int(p.y + rng(1, 12)), int(p.x + rng(-5, 5)), 1, rng(13, 27))
            )
    for b, a, k, s in sorted(features):
        if k:
            peak(a, b, s, lat[b, a] > 246, a < 225 and b > 500)
        else:
            tree(
                a + rng(-2, 2),
                b + rng(-1, 1),
                s,
                lat[b, a] > 238 or height[b, a] > 0.37,
            )
    exec(Path("wonders.py").read_text())
    im.save("relief.webp", lossless=True)

    import ornaments, paint

    im = Image.new("RGBA", size)
    paint.d = ImageDraw.Draw(im)
    ornaments.rose(1365, 749, 68)
    for q in [
        (928, 256, 1.1),
        (418, 524, 0.92),
        (1086, 689, 1.35),
        (105, 389, 0.78),
        (1370, 140, 0.9),
        (878, 774, 0.77),
    ]:
        ornaments.ship(*q)
    ornaments.serpent(994, 806, 1.22)
    ornaments.serpent(920, 121, 0.68)
    im.save("margins.webp", lossless=True)
