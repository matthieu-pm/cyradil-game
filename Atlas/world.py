from outlines import *
import math, random, json, ast
from shapely.geometry import Point, LineString
from pathlib import Path

random.seed(1719)
rng = random.uniform


def crinkle(a, b, amp):
    x, y = a
    u, v = b
    if math.hypot(u - x, v - y) < 1.1:
        return [a]
    r = rng(-amp, amp)
    f = rng(0.34, 0.66)
    m = (x + (u - x) * f + r * (v - y), y + (v - y) * f - r * (u - x))
    return crinkle(a, m, 0.25) + crinkle(m, b, 0.25)


def trace(p, amp=0.16):
    return sum([crinkle(a, b, amp) for a, b in zip(p, p[1:])], []) + [p[-1]]


def coast(p):
    shape = Polygon(trace(list(p.exterior.coords))).buffer(0)
    if shape.geom_type != "Polygon":
        shape = max(shape.geoms, key=lambda g: g.area)
    return [[round(x, 2), round(y, 2)] for x, y in shape.exterior.coords]


names = ["Ordelain", "Sairu", "Namarra", "Vesk"]
boxes = [
    [20, 8, 925, 568],
    [925, 40, 640, 700],
    [386, 428, 650, 505],
    [0, 410, 438, 476],
]
continents = []
for i, p in enumerate(lands):
    shell = coast(p)
    islands = []
    anchors = [
        [
            (117, 152, 19),
            (76, 179, 8),
            (380, 367, 11),
            (851, 212, 16),
            (841, 410, 17),
            (627, 469, 9),
            (462, 69, 6),
            (605, 69, 11),
        ],
        [
            (1453, 351, 26),
            (1480, 319, 11),
            (1461, 384, 10),
            (1329, 591, 15),
            (1141, 624, 11),
            (1036, 192, 9),
            (982, 363, 12),
            (1519, 293, 8),
        ],
        [
            (544, 802, 19),
            (578, 821, 11),
            (959, 633, 18),
            (934, 688, 7),
            (721, 500, 8),
            (491, 593, 6),
            (815, 865, 7),
            (609, 864, 10),
        ],
        [
            (381, 615, 15),
            (319, 624, 9),
            (100, 725, 14),
            (129, 758, 9),
            (264, 837, 15),
            (68, 609, 8),
            (391, 779, 9),
        ],
    ][i]
    for x, y, r in anchors:
        for j in range(10):
            a, b, t = (
                (x, y, r)
                if not j
                else (x + rng(-2, 2) * r, y + rng(-2, 2) * r, rng(0.07, 0.31) * r)
            )
            ring = coast(
                affinity.rotate(
                    affinity.scale(Point(a, b).buffer(t, quad_segs=2), 0.68, 1.22),
                    rng(-50, 50),
                )
            )
            if Polygon(shell).distance(Polygon(ring)) > 1 and all(
                Polygon(l).distance(Polygon(ring)) > 1 for l in islands
            ):
                islands.append(ring)
    continents.append(
        dict(
            name=names[i],
            frame=boxes[i],
            coast=shell,
            islands=islands,
            lakes=[coast(lake)] if not i else [],
        )
    )


def shape(c):
    from shapely.ops import unary_union

    return unary_union(
        [Polygon(c["coast"], c["lakes"])] + [Polygon(l) for l in c["islands"]]
    )


areas = [shape(c).area for c in continents]
for c, a in zip(continents, areas):
    c["share"] = round(100 * a / sum(areas), 2)
print([c["share"] for c in continents])


def lines(s):
    return [points(l) for l in s.strip().splitlines()]


ridges = lines("""
168 246 220 202 233 145 277 105 316 97
237 231 277 210 300 181 366 162 390 120 446 128 491 109 555 125 611 164 650 174
412 272 436 308 483 332 521 380 531 425
650 266 724 300 779 310
1092 216 1143 179 1192 144 1239 113
1248 243 1217 300 1238 341 1211 382 1239 434 1219 476 1239 538 1234 597
1267 266 1324 265 1372 286
539 641 601 622 642 635 693 617 753 620 820 574 867 550
712 688 701 736 731 783 707 838
74 510 133 553 183 571 170 633 185 691 224 735 293 766 342 791
220 553 292 526 331 537
""")
waters = lines("""
268 214 285 232 284 245 295 261 295 282 308 304 294 325 301 367
235 167 213 222 232 247 213 263 170 276 138 259 91 267
369 169 348 197 360 236 342 267 295 282
456 126 444 162 476 198
557 129 543 171 524 213
448 296 481 292 507 251
604 205 636 218 651 250 627 281 629 312 607 334 584 370 617 411
719 302 746 333 774 362
499 338 535 339 565 358 584 370
521 401 546 419 531 466 542 505
1118 195 1132 219 1108 255 1120 288 1101 307 1058 319 1027 319
1229 267 1191 302 1178 330 1157 351 1153 389 1120 425 1118 503
1226 349 1240 376 1289 391
1317 265 1338 252 1376 264 1437 257 1457 284
1240 435 1273 468 1325 443 1337 419 1372 429 1401 411 1427 422
1234 523 1261 539 1259 574 1286 599
1219 479 1195 496 1167 551
608 620 583 649 550 673 508 688 474 719 456 741
662 625 639 661 656 683 633 739
763 612 775 655 801 674 796 702
723 779 750 787 751 823 765 851
172 561 156 533 161 502
278 533 287 561 249 574 236 618
175 641 192 669 210 692 260 702
""")
borders = lines("""
325 108 366 162 383 225 419 260 454 239
419 260 412 272 436 308 416 395
568 228 629 312 666 352 671 424
1004 297 1110 278 1217 300 1286 254 1336 178
1217 300 1238 341 1211 382 1239 434 1188 462 1145 499
680 538 693 617 712 688 679 762 649 804
94 584 170 599 257 610
""")
from shapely.ops import unary_union, nearest_points

ground = unary_union([shape(c) for c in continents])
rivers = []
for i, l in enumerate(waters):
    if i == 6:
        l[0] = (584, 208)
    course = LineString(trace(l, 0.094)).intersection(ground)
    if course.geom_type != "LineString":
        course = max(course.geoms, key=lambda g: g.length)
    l = list(course.coords)
    if i not in (2, 8) and ground.boundary.distance(Point(l[-1])) > 0.02:
        l.append(nearest_points(Point(l[-1]), ground.boundary)[1].coords[0])
    rivers.append(l)
polities = [
    ("The Vale Moot", "Hearth Wardens", 306, 249, "#953925"),
    ("Rime Crown", "White Survey", 452, 150, "#465888"),
    ("Osric March", "Copper Riders", 535, 315, "#ac6828"),
    ("Toll Freeholds", "Sound Pilots", 729, 333, "#207774"),
    ("Enshu Courts", "Ink Divers", 1196, 236, "#893849"),
    ("Ur Empire", "Well Lancers", 1128, 370, "#974d23"),
    ("Kai Confederacy", "Reed Fleet", 1290, 461, "#116a69"),
    ("Amat Houses", "Ochre Hands", 588, 667, "#9b481f"),
    ("Nai Commons", "Glass Choir", 798, 629, "#415780"),
    ("Sula Admiralty", "Salt Sisters", 223, 550, "#236357"),
    ("Keld Cantons", "Ash Runners", 189, 691, "#943426"),
]


def build():
    places = []
    for row in Path("gazetteer.txt").read_text().splitlines():
        if not row:
            continue
        pos, name, note = row.split("|")
        f, x, y, kind, level, rank = pos.split()
        i = int(f)
        c = 0 if i < 4 else 1 if i < 7 else 2 if i < 9 else 3
        loc = Point(float(x), float(y))
        dist = shape(continents[c]).distance(loc)
        if dist > 0:
            print(name, "off", round(dist, 2))
        places.append(
            dict(
                name=name,
                x=loc.x,
                y=loc.y,
                kind=kind,
                level=level,
                rank=int(rank),
                f=i,
                c=c,
                note=note,
            )
        )
    routes = []
    for row in Path("passages.txt").read_text().splitlines():
        if not row:
            continue
        kind, name, path, note = row.split("|")
        pts = []
        stops = []
        for t in path.split(">"):
            if t[0].isdigit():
                pts.extend(points(t))
            else:
                p = next(p for p in places if p["name"] == t)
                stops.append(t)
                pts.append((p["x"], p["y"]))
        if kind in ("road", "trail"):
            bends = [pts[0]]
            for a, b in zip(pts, pts[1:]):
                x, y = a
                dx, dy = b[0] - x, b[1] - y
                steps = max(3, round(math.hypot(dx, dy) / 2))
                candidates = []
                for j in range(1, steps):
                    t = j / steps
                    offset = 0.072 * math.sin(2 * math.pi * t) * math.sin(
                        math.pi * t
                    ) + 0.014 * math.sin(5 * math.pi * t)
                    candidates.append(
                        (
                            round(x + t * dx + offset * dy, 2),
                            round(y + t * dy - offset * dx, 2),
                        )
                    )
                if ground.covers(LineString([a, *candidates, b])):
                    bends.extend(candidates)
                bends.append(b)
            pts = bends
        routes.append(dict(kind=kind, name=name, points=pts, note=note, stops=stops))
    village = Path("../Content/Voxels/Village")

    def coords(file):
        for row in (village / (file + ".txt")).read_text().splitlines():
            if file == "groves" and not row.startswith("Trunk "):
                continue
            n, e, h, *size = map(float, row.removeprefix("Trunk ").split())
            if abs(e) <= 22500 and abs(n) <= 17500:
                yield [e / 100, -n / 100, *[v / 100 for v in size[::-1]]]

    scope = {"math": math}
    tree = ast.parse(Path("../Art/highlands.py").read_text())
    for line in tree.body:
        if (
            isinstance(line, ast.Assign)
            and getattr(line.targets[0], "id", None)
            in ["crossings", "orchards", "fields"]
            or isinstance(line, ast.FunctionDef)
            and line.name in ["river", "channel"]
        ):
            exec(
                compile(ast.Module([line], type_ignores=[]), "highlands", "exec"), scope
            )
    local = dict(
        plots=list(coords("plots")),
        trees=list(coords("groves")),
        water=[scope["river"](n) for n in range(175, -176, -1)],
        **{k: scope[k] for k in ["crossings", "orchards", "fields"]},
    )
    data = dict(
        continents=continents,
        polities=polities,
        ridges=ridges,
        rivers=[[[round(x, 2), round(y, 2)] for x, y in l] for l in rivers],
        borders=borders,
        places=places,
        routes=routes,
        local=local,
    )
    Path("world.js").write_text(
        "const atlas = "
        + json.dumps(data, ensure_ascii=False, separators=(",", ":"))
        + ";\n"
    )


if __name__ == "__main__":
    build()
