"""Ground, water, forest and dressing generated from the plan."""

from math import hypot, pi
from random import Random

from Medieval.grid import palette
from plan import (BED, CELL, CLEARING, EAST, GRADE, HILL_HOMES, NORTH, PLAZA, QUAY, QUAY_ROAD,
                  ROADS, SOUTH, STAIRS, STORE_YARD, STREETS, TERRACE_HEIGHT, WATER, WEST, hill, inside, near_water, on_island, on_terrace,
                  path_distance, path_height, ring, segment_distance, walkway, water)
from props import TREES

CHUNK = 2000


def height(x, y):
    """Ground height at the centre of the cell containing (x, y)."""
    i, j = (x - WEST) // CELL, (y - SOUTH) // CELL
    return ground(WEST + (i + 0.5) * CELL, SOUTH + (j + 0.5) * CELL)[0]


def road(x, y):
    return any(min(segment_distance(x, y, a, b) for a, b in zip(points, points[1:])) < width / 2
               for points, width in ROADS)


def ground(x, y):
    """The surface height and colour family at a cell centre."""
    if water(x, y):
        return BED, "bed"
    h = hill(x, y) * max(0, min(1, (ring(x, y, 550) - 1) * 3))
    track = path_distance(x, y)
    distance = hypot(x - CLEARING[0], y - CLEARING[1]) - CLEARING[2]
    if distance < 1100:
        h = GRADE[-1] + (h - GRADE[-1]) * max(0, distance) / 1100
    elif track < 460:
        graded = path_height(x, y)
        h = graded if track < 280 else graded + (h - graded) * (track - 280) / 180
    for hx, hy, _ in HILL_HOMES:
        gap = max(abs(x - hx) - 560, abs(y - hy) - 520)
        if gap < 500:
            h += (path_height(hx, hy) - h) * (1 - max(0, gap) / 500)
    if inside(STAIRS, x, y):
        step = int((y - STAIRS[1]) // CELL) + 1
        return round(TERRACE_HEIGHT * step / ((STAIRS[3] - STAIRS[1]) / CELL) / 20) * 20, "steps"
    if on_terrace(x, y):
        return TERRACE_HEIGHT, "terrace"
    h = round(h / 20) * 20
    if inside(PLAZA, x, y):
        return h, "plaza"
    if any(inside(s, x, y) for s in STREETS.values()) or inside(QUAY_ROAD, x, y):
        return h, "street"
    if (inside(QUAY, x, y) or inside(STORE_YARD, x, y)) and ring(x, y) > 1:
        return h, "quay"
    if road(x, y) or track < 220 or distance < 0:
        return h, "road"
    if ring(x, y, 250) < 1 and ring(x, y, -250) > 1:
        return h, "rampart"
    if ring(x, y) < 1:
        return h, "yard"
    if near_water(x, y):
        return h, "bank"
    if h > 40:
        return h, "forest"
    return h, "meadow"


COLORS = {
    "bed": ["4b4035", "524536", "463b31"],
    "plaza": palette["paving"],
    "street": ["a47c51", "ae895a", "b08a5a", "ad8258"],
    "quay": ["745044", "795547", "714941"],
    "road": ["a47c51", "ae895a", "b08a5a", "ad8258", "9c774f"],
    "rampart": ["6b5a46", "736049", "5f5040"],
    "terrace": ["a99c86", "b4a485", "9d917c", "aea08a"],
    "steps": ["b4ae98", "a89d89"],
    "yard": ["5e7a3c", "66813f", "557236", "6f8744", "7a5a40"],
    "bank": ["789445", "91a75e", "6e8746", "667f43"],
    "forest": ["2d4a32", "33503a", "2a4630", "3a5638", "2f4b2e"],
    "meadow": ["5a7a3b", "62823f", "6b8a43", "547437", "6f8b46"],
}


def grid():
    rng = Random(91)
    cells = {}
    for i in range(int((EAST - WEST) / CELL)):
        for j in range(int((NORTH - SOUTH) / CELL)):
            x, y = WEST + (i + 0.5) * CELL, SOUTH + (j + 0.5) * CELL
            h, kind = ground(x, y)
            colors = COLORS[kind]
            if kind == "plaza":
                tint = colors[(i * 7 + j * 3) % len(colors)] if (i + j) % 5 else "a1937a"
            else:
                tint = rng.choice(colors)
            cells[i, j] = (h, kind, tint)
    # Packed dirt spills unevenly into the grass beside paths, as in Briarwell.
    for (i, j), (h, kind, tint) in cells.items():
        if kind in ("yard", "meadow", "bank") and rng.random() < 0.35 and any(
                cells.get((i + di, j + dj), (0, ""))[1] in ("street", "road", "plaza")
                for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            cells[i, j] = (h, kind, rng.choice(COLORS["road"]))
    return cells


def quad(verts, faces, colors, corners, tint):
    n = len(verts)
    verts.extend(corners)
    faces.append((n, n + 1, n + 2, n + 3))
    colors.append(tint)


def chunks(cells):
    """Yield (name, verts, faces, colours) for each 20 m ground chunk with its cliffs."""
    cols = int((EAST - WEST) / CELL)
    rows = int((NORTH - SOUTH) / CELL)
    per = int(CHUNK / CELL)
    for ci in range(0, cols, per):
        for cj in range(0, rows, per):
            verts, faces, colors = [], [], []
            for i in range(ci, min(ci + per, cols)):
                for j in range(cj, min(cj + per, rows)):
                    h, kind, tint = cells[i, j]
                    x0, y0 = WEST + i * CELL, SOUTH + j * CELL
                    x1, y1 = x0 + CELL, y0 + CELL
                    quad(verts, faces, colors, [(x0, y0, h), (x1, y0, h), (x1, y1, h), (x0, y1, h)], tint)
                    side = ("3b3129" if kind in ("bed", "bank") else
                            ("8b7466" if (i + j) % 2 else "7f6a5d") if kind in ("terrace", "steps") else "4a3b2f")
                    for (di, dj), edge in (((1, 0), [(x1, y0), (x1, y1)]), ((-1, 0), [(x0, y1), (x0, y0)]),
                                           ((0, 1), [(x1, y1), (x0, y1)]), ((0, -1), [(x0, y0), (x1, y0)])):
                        low = cells.get((i + di, j + dj), (BED - 60,))[0]
                        if low < h:
                            (ax, ay), (bx, by) = edge
                            quad(verts, faces, colors, [(ax, ay, low), (bx, by, low), (bx, by, h), (ax, ay, h)], side)
            yield f"Ground{ci // per:02d}{cj // per:02d}", verts, faces, colors


def runs(cells, test):
    """Merge cells passing test into rectangles of (i0, j0, i1, j1) cell indices, inclusive."""
    cols = int((EAST - WEST) / CELL)
    rows = int((NORTH - SOUTH) / CELL)
    strips = {}
    for j in range(rows):
        i = 0
        while i < cols:
            if test(i, j):
                start = i
                while i + 1 < cols and test(i + 1, j):
                    i += 1
                strips[start, i, j] = True
            i += 1
    rects = []
    open_ = {}
    for j in range(rows + 1):
        current = {(a, b) for (a, b, jj) in strips if jj == j}
        for key in list(open_):
            if key not in current:
                a, b = key
                rects.append((a, open_.pop(key), b, j - 1))
        for key in current:
            open_.setdefault(key, j)
    return rects


def water_sheet(cells):
    verts, faces, colors = [], [], []
    for i0, j0, i1, j1 in runs(cells, lambda i, j: cells[i, j][1] == "bed"):
        x0, y0 = WEST + i0 * CELL, SOUTH + j0 * CELL
        x1, y1 = WEST + (i1 + 1) * CELL, SOUTH + (j1 + 1) * CELL
        quad(verts, faces, colors, [(x0, y0, WATER), (x1, y0, WATER), (x1, y1, WATER), (x0, y1, WATER)], "c1d9e3")
    return verts, faces, colors


def water_barriers(cells):
    def blocked(i, j):
        if cells[i, j][1] != "bed":
            return False
        x, y = WEST + (i + 0.5) * CELL, SOUTH + (j + 0.5) * CELL
        return not walkway(x, y)

    for i0, j0, i1, j1 in runs(cells, blocked):
        x0, y0 = WEST + i0 * CELL, SOUTH + j0 * CELL
        x1, y1 = WEST + (i1 + 1) * CELL, SOUTH + (j1 + 1) * CELL
        yield (x0 + x1) / 2, (y0 + y1) / 2, BED, x1 - x0, y1 - y0, 400


def forest(cells, taken):
    """Pines and alders with their position, ground height, yaw and scale."""
    rng = Random(4471)
    names = list(TREES)
    step = 320
    for i in range(int((EAST - WEST) / step)):
        for j in range(int((NORTH - SOUTH) / step)):
            x = WEST + (i + 0.5) * step + rng.uniform(-115, 115)
            y = SOUTH + (j + 0.5) * step + rng.uniform(-115, 115)
            ci, cj = int((x - WEST) / CELL), int((y - SOUTH) / CELL)
            if (ci, cj) not in cells:
                continue
            h, kind, _ = cells[ci, cj]
            edge = min(x - WEST, EAST - x, y - SOUTH, NORTH - y)
            if kind in ("bed", "plaza", "street", "quay", "road", "yard", "rampart", "terrace", "steps"):
                continue
            if ring(x, y, 580) < 1 or edge < 100:
                continue
            if path_distance(x, y) < 520 or hypot(x - CLEARING[0], y - CLEARING[1]) < CLEARING[2] + 150:
                continue
            if any(min(segment_distance(x, y, a, b) for a, b in zip(p, p[1:])) < w / 2 + 160 for p, w in ROADS):
                continue
            if any(inside(t, x, y, 155) for t in taken):
                continue
            if any(abs(x - hx) < 750 and abs(y - hy) < 700 for hx, hy, _ in HILL_HOMES):
                continue
            if (x < -8200 and -1250 < y < 400) or (y < -7600 and abs(x + 800) < 810):
                continue
            if (-6200 < x < -4000 and y > 6600) or (x > 5000 and 0 < y < 2950):
                continue
            if x < WEST + 1600 or y < SOUTH + 1600:
                chance = 0.97 if edge < 570 else 0.14
            elif on_island(x, y):
                chance = 0.46
            elif kind == "forest" or y > 4500:
                chance = 0.76
            else:
                chance = 0.3
            if rng.random() < chance:
                name = rng.choice([*names, names[0]])
                scale = rng.uniform(0.76, 1.18)
                if edge < 600 and (y < SOUTH + 600 or x < WEST + 600):
                    scale *= 0.94
                if h > 1120 and rng.random() < 0.6:
                    name = names[-1]
                if x < -8000 and 2600 < y < 4700:
                    name = "Alder"
                if 2400 < x < 4000 and y < -8500:
                    name = "Pine1"
                yield name, round(x), round(y), h, rng.randrange(0, 90), round(scale, 2)

    for x, y in [(1780, 1070), (2190, 1140), (2530, 1090), (3530, 1150), (3920, 1160), (4400, 1180)]:
        yield "Alder", x, y, height(x, y), rng.randrange(90), round(rng.uniform(0.86, 1.18), 2)


# Paving stones by ground kind: how many of the running-bond slots hold a stone, and their colours. Briarwell's
# paths use the same stone sizes and colours over packed dirt.
STONES = {
    "street": (0.9, ["bca985", "b5a080", "a89b81", "c6b592", "a99c86", "b4a485"]),
    "plaza": (0.94, ["bca985", "b5a080", "a89b81", "c6b592", "a99c86", "b4a485", "9e9282"]),
    "quay": (0.9, ["8d8273", "978b7a", "857a6c", "a09381", "7f7466"]),
    "terrace": (0.94, ["cfc5b2", "d8cdb9", "c3b9a6", "bdb29e"]),
    "road": (0.5, ["bca985", "b5a080", "a89b81", "c6b592", "a99c86"]),
}


def paving(cells, solids, box):
    """Raised paving stones in staggered rows over the streets, plaza, quay, terrace and roads, clear of solid props."""
    rng = Random(2027)
    covered = set()
    for sx, sy, _, w, d, _ in solids:
        x0, y0, x1, y1 = sx - w / 2, sy - d / 2, sx + w / 2, sy + d / 2
        for i in range(int((x0 - 20 - WEST) // CELL), int((x1 + 20 - WEST) // CELL) + 1):
            for j in range(int((y0 - 20 - SOUTH) // CELL), int((y1 + 20 - SOUTH) // CELL) + 1):
                covered.add((i, j))
    for row in range(int((NORTH - SOUTH) / 46)):
        y = SOUTH + 23 + row * 46
        for slot in range(int((EAST - WEST) / 68)):
            x = WEST + 34 + slot * 68 + (row % 2) * 34
            ci, cj = int((x - WEST) // CELL), int((y - SOUTH) // CELL)
            h, kind, _ = cells.get((ci, cj), (0, "bed", ""))
            if kind not in STONES or (ci, cj) in covered:
                continue
            density, tints = STONES[kind]
            # A stone straddling a step or a cell of another kind would poke out; at a paving edge, stones thin out.
            footprint = {(int((x + dx - WEST) // CELL), int((y + dy - SOUTH) // CELL))
                         for dx in (-32, 32) for dy in (-21, 21)}
            neighbours = [cells.get(c, (BED, "bed", "")) for c in footprint]
            if any(n[0] != h for n in neighbours):
                continue
            if any(n[1] != kind for n in neighbours):
                density *= 0.45
            if rng.random() > density:
                continue
            t = rng.uniform(4, 9)
            box(x + rng.uniform(-2, 2), y, h + t / 2 - 2, rng.uniform(56, 65), rng.uniform(35, 44), t, rng.choice(tints))


def dressing(cells, taken, box):
    """Tufts, flowers and stones on open ground, as boxes."""
    rng = Random(707)
    flowers = ["f8d163", "fff5cc", "e88853", "b4a1db", "e05656"]
    for _ in range(9000):
        x, y = rng.uniform(WEST + 200, EAST - 200), rng.uniform(SOUTH + 200, NORTH - 200)
        ci, cj = int((x - WEST) / CELL), int((y - SOUTH) / CELL)
        h, kind, _ = cells[ci, cj]
        if kind not in ("meadow", "yard", "forest", "bank") or any(inside(t, x, y, 40) for t in taken):
            continue
        if kind == "yard" and rng.random() < 0.5:
            continue
        for _ in range(rng.randint(2, 5)):
            a, b = x + rng.uniform(-30, 30), y + rng.uniform(-30, 30)
            t = rng.uniform(8, 26)
            box(a, b, h + t / 2, rng.uniform(10, 26), rng.uniform(10, 26), t,
                rng.choice(["4f7a35", "6b8f3e", "3f6a35", "7f9a46"] if kind != "forest" else ["2d4f33", "3c5d3a"]))
        if kind in ("meadow", "yard") and rng.random() < 0.3:
            box(x, y, h + 24, 10, 10, 10, rng.choice(flowers))
        if kind in ("bank", "forest") and rng.random() < 0.25:
            s = rng.uniform(20, 60)
            box(x, y, h + s / 3, s, s * 0.8, s * 0.6, rng.choice(palette["rock"]))
