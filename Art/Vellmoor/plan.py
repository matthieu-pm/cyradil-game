"""Vellmoor's ground plan in centimetres. X runs east, Y north and Z up, as in Blender."""

from math import atan2, cos, degrees, hypot, pi, radians, sin

# The walled town is an ellipse that fills most of the map. A river runs right along its walls from the north-west
# round to the harbour bay in the south-east corner; the wooded hill rises to the north-east corner.
CX, CY, A, B = -800, -400, 6800, 5200
WEST, EAST, SOUTH, NORTH = -11100, 8900, -9600, 10400
WATER = -45
BED = -170
CELL = 100


def ellipse(t):
    return CX + A * cos(radians(t)), CY + B * sin(radians(t))


def ring(x, y, grow=0):
    """Normalised radius of the wall ellipse widened by grow centimetres."""
    return hypot((x - CX) / (A + grow), (y - CY) / (B + grow))


# Gates sit on the wall. Each faces outward: 0 south, 1 east, 2 north, 3 west.
GATES = {
    "South": (-90, 0),
    "East": (-10, 1),
    "North": (95, 2),
    "West": (180, 3),
}


def gate(name):
    t, turn = GATES[name]
    x, y = ellipse(t)
    return round(x), round(y), turn


def tower_angles():
    angles = [t for t in range(0, 360, 15) if all(abs((t - g[0] + 180) % 360 - 180) > 9 for g in GATES.values())]
    return [t if t <= 180 else t - 360 for t in angles]


def rect(x0, y0, x1, y1):
    return min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)


def inside(box, x, y, pad=0):
    x0, y0, x1, y1 = box
    return x0 - pad <= x <= x1 + pad and y0 - pad <= y <= y1 + pad


def overlap(a, b, pad=0):
    return a[0] < b[2] + pad and b[0] < a[2] + pad and a[1] < b[3] + pad and b[1] < a[3] + pad


def street(x0, y0, x1, y1, w):
    return rect(x0 - w / 2 if x0 == x1 else x0, y0 - w / 2 if y0 == y1 else y0,
                x1 + w / 2 if x0 == x1 else x1, y1 + w / 2 if y0 == y1 else y1)


sx, sy, _ = gate("South")
ex, ey, _ = gate("East")
nx, ny, _ = gate("North")
wx, wy, _ = gate("West")
PLAZA = rect(-2300, -1800, 700, 600)
STREETS = {
    "Main": street(sx, sy, sx, PLAZA[1], 600),
    "West": street(wx, wy, PLAZA[0], wy, 500),
    "East": street(PLAZA[2], ey, ex, ey, 500),
    "North": street(nx, PLAZA[3], nx, ny, 500),
    "Chapel": street(900, PLAZA[3], 900, 1500, 400),
    "Tanners": street(sx, -3300, -5200, -3300, 400),
    "Coopers": street(sx, -3300, 3700, -3300, 400),
    "Weavers": street(nx, 2600, -5000, 2600, 400),
    "Dyers": street(-3900, wy, -3900, -3300, 400),
    "Chandlers": street(2300, ey, 2300, -3300, 400),
    "Bakers": street(-3900, wy, -3900, 2600, 400),
}
# The cathedral stands on a raised terrace in the north-east. Stairs climb north from the end of the chapel lane
# to a landing that joins the terrace.
TERRACE = rect(1500, 900, 5400, 3800)
LANDING = rect(700, 2300, 1500, 2800)
TERRACE_HEIGHT = 300
STAIRS = rect(700, 1500, 1500, 2300)
FORECOURT = rect(1500, 1500, 1800, 2800)


def on_terrace(x, y):
    return (inside(TERRACE, x, y) or inside(LANDING, x, y)) and ring(x, y) < 0.95


QUAY = rect(5400, -3000, 7100, 500)
STORE_YARD = rect(5800, 0, 7800, 1500)
QUAY_ROAD = rect(ex, ey - 300, QUAY[2], ey + 300)

# Landmarks: footprint centre, width along X and depth along Y before turning, and turn.
LANDMARKS = {
    "GuildHall": (-250, 1500, 1700, 1300, 0),
    "Cathedral": (3100, 2050, 1250, 2600, 3),
    "Belfry": (420, 330, 520, 520, 0),
    "Tavern": (-3000, 620, 1400, 1050, 0),
    "Apothecary": (1350, -380, 800, 900, 3),
    "Armory": (-1950, -2550, 1000, 1100, 1),
    "TradingPost": (380, -2550, 1000, 1100, 3),
    "Warehouse": (6900, 950, 1500, 900, 0),
}


def footprint(name, x=None, y=None, w=None, d=None, turn=None):
    if x is None:
        x, y, w, d, turn = LANDMARKS[name]
    if turn % 2:
        w, d = d, w
    return rect(x - w / 2, y - d / 2, x + w / 2, y + d / 2)


def front(x, y, w, d, turn, out=0):
    """The middle of a building's front edge, plus out centimetres."""
    step = d / 2 + out
    return [(x, y - step), (x + step, y), (x, y + step), (x - step, y)][turn]


# Walkways cross water: the gate bridges, the island's north bridge and the piers.
BRIDGES = {
    "SouthBridge": rect(sx - 250, sy - 3150, sx + 250, sy - 650),
    "WestBridge": rect(wx - 1700, wy - 250, wx - 650, wy + 250),
    "OuterBridge": rect(-10750, wy - 250, -9650, wy + 250),
    "NorthBridge": rect(-5050, 7350, -4550, 9400),
}
# Dry landings in front of the south and west gates, where the bridges meet the moat.
APRONS = [rect(sx - 650, sy - 700, sx + 650, sy), rect(wx - 700, wy - 650, wx, wy + 650),
          rect(-9700, wy - 300, -9250, wy + 300),
          rect(sx - 550, SOUTH, sx + 550, BRIDGES["SouthBridge"][1] + 100)]
# East-facing piers, from the fish market to the warehouse.
PIERS = [(-2600, 1500), (-1400, 1200), (-200, 1050)]
PIER_HEAD = 900
PIER_ROOT = QUAY[2] - 100


def piers():
    for y, length in PIERS:
        tip = PIER_ROOT + length
        yield rect(PIER_ROOT, y - 150, tip, y + 150)
        yield rect(tip - 300, y - PIER_HEAD / 2, tip, y + PIER_HEAD / 2)


# The water starts just past the towers, which stand 320 cm proud of the wall line.
BANK = 360
# How far the river reaches beyond the bank, by wall angle in degrees: 0 east, 90 north, 180 west, 270 south. It stops
# short of the north gate, hugs the west wall and fills the south down to the pines.
MOAT = [(104, 0), (112, 1750), (150, 1250), (180, 1100), (202, 1200)]
OUTER = [(-8530, -3100), (-9990, -1350), (-10250, 0), (-10250, 2600), (-9530, 5400),
         (-7930, 7400), (-5800, 8300), (-4200, 8300), (-3400, 7300), (-3500, 5200)]


def moat(t):
    """The moat's reach beyond the bank at wall angle t."""
    t %= 360
    for (t0, w0), (t1, w1) in zip(MOAT, MOAT[1:]):
        if t0 <= t <= t1:
            return w0 + (w1 - w0) * (t - t0) / (t1 - t0)
    return 0


def shore(x, y):
    """Dry land kept along the map edges: pines on the west, north and south, and the bay's south-east corner."""
    return (x < WEST + 540 + 90 * sin(y / 600) or y < SOUTH + 810 + 95 * sin(x / 500)
            or x - WEST + y - SOUTH < 4900 + 300 * sin(y / 530)
            or y > NORTH - 900 + 150 * sin(x / 700) or (EAST - x) + (y - SOUTH) < 2250 + 300 * sin(x / 400))


def inlet(x):
    return 4240 - 0.27 * x + 130 * sin(x / 480)


def water(x, y):
    """Whether (x, y) is open water, before carving bridges and piers."""
    if ring(x, y, BANK) < 1 or shore(x, y) or any(inside(a, x, y) for a in [QUAY, STORE_YARD, *APRONS]):
        return False
    if x > 0:
        return y < inlet(x)
    if y < -1100 + 175 * sin(x / 420):
        return True
    if path_distance(x, y, OUTER) < 570 + 80 * sin(x / 500 + y / 800):
        return True
    t = degrees(atan2((y - CY) / B, (x - CX) / A))
    reach = moat(t)
    return reach > 0 and ring(x, y, BANK + reach + 150 * sin(radians(t) * 9)) < 1


# The outer arm and the city's north-west quarter enclose the island.
ISLAND = [*OUTER, (-3500, 4000), (-6500, 2000), (-7800, -1000)]


def on_island(x, y):
    """The wooded island between the moat and the outer arm."""
    inside_arm = False
    for (ax, ay), (bx, by) in zip(ISLAND, ISLAND[1:] + ISLAND[:1]):
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            inside_arm = not inside_arm
    return inside_arm and ring(x, y) > 1 and not water(x, y)


def walkway(x, y):
    return any(inside(b, x, y) for b in [*BRIDGES.values(), *piers()])


def hill(x, y):
    """Grade the wooded hillside down to the inlet."""
    u, v = (x - WEST) / (EAST - WEST), (y - SOUTH) / (NORTH - SOUTH)
    rise = max(0.0, min(1.0, (0.514 * u + 0.857 * v - 0.97 + 0.02 * sin(x / 1700)) / 0.4))
    slope = min(1.0, max(0.0, (y - inlet(x)) / 3300))
    return 1390 * rise ** 1.45 * slope


# A switchback track climbs the hill to the woodcutters' clearing; cottages sit beside it.
FOREST_PATH = [(nx, ny + 300), (nx + 900, 6100), (nx - 500, 7000), (nx + 900, 7900), (nx + 300, 8700)]
CLEARING = (nx + 800, 9350, 850)
HILL_HOMES = [(nx + 1650, 6250, 3), (nx - 1100, 7950, 1), (nx + 1800, 7950, 3)]
# The island road runs from the west bridge past the hamlet to the north bridge.
HAMLET_ROAD = [(wx - 1700, wy), (-9500, wy), (-9400, 1800), (-8200, 4300), (-6400, 5400), (-4800, 5900), (-4800, 7350)]
# Dirt roads outside the walls, as polylines with a width.
ROADS = [
    ([(sx, SOUTH), (sx, sy - 3150)], 600),
    (HAMLET_ROAD, 400),
    ([(WEST, wy), (-10750, wy)], 500),
    ([(-4800, 9400), (-4800, NORTH)], 400),
]


def segment_distance(x, y, a, b):
    (ax, ay), (bx, by) = a, b
    dx, dy = bx - ax, by - ay
    t = max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
    return hypot(x - ax - t * dx, y - ay - t * dy)


def path_distance(x, y, points=FOREST_PATH):
    return min(segment_distance(x, y, a, b) for a, b in zip(points, points[1:]))


def _grade():
    """Heights at each forest path vertex, climbing no faster than the heir can walk."""
    heights = [0.0]
    for a, b in zip(FOREST_PATH, FOREST_PATH[1:]):
        heights.append(min(hill(*b), heights[-1] + 0.33 * hypot(b[0] - a[0], b[1] - a[1])))
    return heights


GRADE = _grade()


def path_height(x, y):
    """The track's height at its closest point to (x, y)."""
    best, h = 1e18, 0.0
    for (a, b), ha, hb in zip(zip(FOREST_PATH, FOREST_PATH[1:]), GRADE, GRADE[1:]):
        (ax, ay), (bx, by) = a, b
        dx, dy = bx - ax, by - ay
        t = max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        d = hypot(x - ax - t * dx, y - ay - t * dy)
        if d < best:
            best, h = d, ha + t * (hb - ha)
    return h


def near_water(x, y):
    return any(water(x + dx, y + dy) for dx, dy in ((350, 0), (-350, 0), (0, 350), (0, -350)))


def angle_to(ax, ay, bx, by):
    return atan2(by - ay, bx - ax)


TAU = 2 * pi
