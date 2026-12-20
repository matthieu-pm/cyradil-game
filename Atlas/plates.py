from paint import *
import paint
from PIL import ImageFilter

kinds = "capital port village town home fort guild pass shrine dungeon mine monster ruin boss secret wild quest".split()


def draw_mark(k):
    tile = Image.new("RGBA", (S * 40, S * 40))
    paint.d = ImageDraw.Draw(tile)
    dark = "#35241b"
    gold = "#ecc376"
    red = "#93332a"
    white = "#ffedbd"
    blue = "#265460"

    def rect(x, y, w, h, c):
        poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], c, dark, 0.8)

    def tower(x, y, w, h, roof=True):
        rect(x - w, y, w * 2, h, white)
        rect(x, y, w, h, "#c89e6a")
        if roof:
            poly([(x - w - 1, y), (x, y - w * 2.35), (x + w + 1, y)], red, dark, 0.9)
            line([(x, y - w * 1.78), (x + w * 0.48, y - 0.9)], gold, 0.64)
        else:
            for j in [-1, 0, 1]:
                rect(x + j * w * 0.85 - 0.75, y - 2, 1.5, 2, white)
        line([(x - 1, y + 1), (x - 1, y + 3.6)], dark, 1.2)

    if k in ["capital", "town", "village", "fort", "shrine"]:
        oval(20, 33, 16, 2, "#ac8c55", dark, 0.8)
        if k in ["capital", "fort"]:
            tower(19, 14, 4, 17, k != "fort")
            line([(19, 7), (19, 1)], dark, 0.9)
            poly([(19, 1), (29, 3), (19, 5)], red, dark, 0.6)
            tower(11, 21, 3, 11)
            tower(28, 18, 3.2, 14)
            rect(12, 25, 15, 8, white)
            for x in [13, 17, 22, 26]:
                rect(x - 1, 23, 2, 3, white)
        else:
            tower(14, 24, 5, 9)
            tower(23, 15 if k == "shrine" else 22, 4, 18 if k == "shrine" else 11)
            tower(28, 26, 4, 7)
        oval(20, 31, 2, 3, dark)
    elif k in ["home", "guild"]:
        poly(
            [(5, 7), (20, 3), (35, 7), (33, 25), (29, 31), (20, 37), (11, 31), (7, 25)],
            gold,
            dark,
            1.3,
        )
        poly(
            [
                (8, 9),
                (20, 6),
                (32, 9),
                (30, 24),
                (26, 29),
                (20, 33),
                (14, 29),
                (10, 24),
            ],
            red if k == "home" else blue,
            dark,
            0.7,
        )
        poly(
            [
                (20, 9),
                (23, 19),
                (30, 20),
                (23, 22),
                (20, 30),
                (17, 22),
                (10, 20),
                (17, 19),
            ],
            white,
        )
    else:
        color = (
            "#92500d"
            if k == "quest"
            else "#3d5347"
            if k == "mine"
            else red
            if k in ["boss", "monster", "dungeon"]
            else blue
            if k in ["port", "wild"]
            else dark
        )
        oval(20, 21, 14, 14, white, dark, 1)
        oval(20, 21, 12, 12, color)
        if k == "quest":
            rect(14, 13, 12, 16, white)
            line([(16, 17), (24, 17)], dark, 1.3)
            line([(16, 21), (21, 21)], dark, 1.3)
            oval(24, 26, 3.8, 3.8, red, gold, 0.75)
        elif k == "mine":
            line([(13, 29), (25, 14)], gold, 2.7)
            line([(16, 13), (21, 14), (25, 17), (28, 21), (29, 26)], white, 2.6)
        elif k == "port":
            oval(20, 15, 2, 2, None, white, 1.6)
            line([(20, 17), (20, 29)], white, 2)
            line([(14, 19), (26, 19)], white, 1.8)
            line([(12, 23), (15, 27), (20, 29), (25, 27), (28, 23)], white, 2)
        elif k in ["boss", "monster"]:
            oval(20, 20, 7, 6, white)
            rect(17, 24, 6, 4, white)
            for x in [17, 23]:
                oval(x, 20, 1.85, 2, color)
        elif k in ["ruin", "dungeon"]:
            oval(20, 20, 7, 7, white)
            rect(13, 20, 14, 8, white)
            oval(20, 20, 4, 4, color)
            rect(16, 20, 8, 8, color)
        else:
            poly([(12, 22), (20, 12), (28, 22), (20, 29)], gold, dark)
    halo = tile.getchannel("A").filter(ImageFilter.MaxFilter(9))
    out = Image.new("RGBA", tile.size, white)
    out.putalpha(halo)
    out.alpha_composite(tile)
    return out


marks = {k: draw_mark(k) for k in kinds}
sheet = Image.new("RGBA", (40 * S * len(kinds), 40 * S))
for j, img in enumerate(marks.values()):
    sheet.alpha_composite(img, (40 * S * j, 0))
sheet.save("marks.png")
if "marks" in sys.argv:
    quit()


def plate(index):
    global d
    world = index < 0
    title = "Cyradil" if world else names[index]
    x, y, w, h = [0, 0, 1600, 940] if world else boxes[index]
    z = 1 if world else 1150 / max(w, h)
    paper = base.crop((*pt(x, y), *pt(x + w, y + h))).resize(
        pt(w * z, h * z), Image.Resampling.LANCZOS
    )
    w, h = w * z, h * z
    page = Image.new("RGB", pt(w + 54, h + 128), "#e7d2a4")
    page.paste(paper, pt(27, 83))
    d = paint.d = ImageDraw.Draw(page)
    for i, sw in [(6, 1.5), (10, 0.6), (14, 0.35), (22, 0.9), (24, 0.32)]:
        a, b = (i, i) if i < 20 else (i, i + 56)
        line(
            [
                (a, b),
                (w + 54 - a, b),
                (w + 54 - a, h + 128 - i),
                (a, h + 128 - i),
                (a, b),
            ],
            ink,
            sw,
        )
    for a in [18, w + 36]:
        for b in [18, h + 110]:
            oval(a, b, 8, 8, "#edd5a1", ink, 1)
            poly([(a, b - 7), (a + 4, b), (a, b + 7), (a - 4, b)], "#833b21", ink)
    label(w / 2 + 27, 49, "  ".join(title.upper()), 41, ink, 0)
    import ornaments

    ornaments.arms(56, 47, index)
    label(162, 48, "THE GUILD   /   FIELD SURVEY", 11, ink, 1)
    label(
        w - 37, 48, "F O L I O    " + ["I", "II", "III", "IV", "V"][index + 1], 12, ink
    )

    def loc(u, v):
        return (u - x) * z + 27, (v - y) * z + 83

    if not world:
        import ornaments

        a, b = [(80, 76), (1458, 632), (485, 852), (354, 690)][index]
        ornaments.rose(*loc(a, b), 39)
        ornaments.ship(
            *loc(*[(414, 433), (1369, 135), (887, 800), (332, 666)][index]), 1.43
        )
        ornaments.serpent(
            *loc(*[(881, 100), (1022, 604), (935, 721), (80, 807)][index]), 0.97
        )
    for l in D["routes"]:
        if world and l["kind"] != "sea":
            continue
        route = LineString([loc(*p) for p in l["points"]]).intersection(
            Polygon([(28, 84), (w + 26, 84), (w + 26, h + 82), (28, h + 82)])
        )
        if route.is_empty:
            continue
        for seg in getattr(route, "geoms", [route]):
            for f in np.arange(0, seg.length, 5 if l["kind"] == "sea" else 3):
                u, v = seg.interpolate(f).coords[0]
                oval(u, v, 0.87, 0.87, sea if l["kind"] == "sea" else "#97452c")
    boxes_used = []

    def place(a, b, t, s, i=0, col=ink, offsets=None, halo="#f5e3b8"):
        tw = font(s, i).getlength(t) / S + 5
        for dx, dy in offsets or [(0, 0)]:
            u = a + dx * (tw * 0.5 + 9)
            v = b + dy
            box = (u - tw * 0.5, v - s * 0.57, u + tw * 0.5, v + s * 0.57)
            if box[0] < 30 or box[2] > w + 24 or box[1] < 86 or box[3] > h + 80:
                continue
            if any(
                box[2] > r[0] and box[0] < r[2] and box[1] < r[3] and box[3] > r[1]
                for r in boxes_used
            ):
                continue
            boxes_used.append(box)
            label(u, v, t, s, col, i, 1.6, halo)
            return True

    if world:
        for i, (u, v) in enumerate([(445, 258), (1227, 308), (674, 666), (197, 578)]):
            place(*loc(u, v), " ".join(names[i].upper()), [34, 34, 29, 25][i], 1)
        for u, v, t in [
            (935, 452, "T H E    B E N T    S O U N D"),
            (1157, 829, "I V O R Y    D E E P"),
            (441, 609, "M a i l    S e a"),
            (918, 185, "F i r s t    S t r a i t"),
            (511, 213, "Sea of Names"),
        ]:
            place(*loc(u, v), t, 15, 2, sea, halo="#b6ceba")
    pts = sorted(
        [
            p
            for p in D["places"]
            if (
                world
                and p["rank"] <= 1
                or not world
                and p["c"] == index
                and p["rank"] < 3
            )
        ],
        key=lambda p: p["rank"],
    )
    for p in pts:
        a, b = loc(p["x"], p["y"])
        size = 31 if p["kind"] in ["home", "capital"] else 19
        if not world and p["rank"] == 3 and p["kind"] != "home":
            size = 10
        img = marks[p["kind"]].resize(pt(size, size), Image.Resampling.LANCZOS)
        boxes_used.append(
            (a - size * 0.34, b - size * 0.65, a + size * 0.34, b + size * 0.18)
        )
        page.paste(img, pt(a - size / 2, b - size * 0.68), img)
    for p in pts:
        a, b = loc(p["x"], p["y"])
        if not world and p["rank"] == 3:
            continue
        for s in [15 if p["kind"] in ["home", "capital"] else 13, 11, 9]:
            if place(
                a,
                b,
                p["name"],
                s,
                1 if p["kind"] in ["capital", "home"] else 0,
                offsets=[(0, -26), (-1, -8), (1, -8)]
                if p["kind"] == "home"
                else [
                    (0, 15),
                    (1, -4),
                    (-1, -4),
                    (0, -26),
                    (-1, 15),
                    (1, 15),
                    (1, -18),
                    (-1, -18),
                ],
            ):
                break
        else:
            print(title, "skipped", p["name"])
    notes = [
        (151, 449, "Take soundings before the thaw."),
        (1066, 650, "No shelter on this shore."),
        (889, 759, "The echoes precede us here."),
        (123, 839, "Warm ash under snow."),
        (1122, 743, "The water sings at dusk."),
    ]
    u, v, t = notes[index]
    label(*loc(u, v), t, 21, ink, 4)
    a, b = w / 2 + 27, h + 93
    length = (100 if world else 50) * z
    for j in range(4):
        u = a - length * 0.5 + j * length * 0.25
        poly(
            [(u, b), (u + length * 0.25, b), (u + length * 0.25, b + 4), (u, b + 4)],
            ink if j % 2 else "#fff1be",
            ink,
            0.65,
        )
    label(a + length * 0.5 + 27, b + 2, "500 km" if world else "250 km", 11, ink)
    label(117, b + 2, "CYRADIL    •    HEIR’S EDITION", 10, ink)
    label(w - 95, b + 2, "NORTH ABOVE    /    AT THE EQUATOR", 10, ink)
    page.save("plates/" + title + ".jpg", quality=95, subsampling=0)


base = composite()
plate(-1)
base = composite(False)
for i in range(4):
    plate(i)
