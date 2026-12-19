"""Vellmoor's ground plan in centimetres. X runs east, Y north and Z up, as in Blender."""

from math import atan2, cos, degrees, hypot, pi, radians, sin

# The walled town is an ellipse that fills most of the map. A river runs right along its walls from the north-west
# round to the harbour bay in the south-east corner; the wooded hill rises to the north-east corner.
CX, CY, A, B = -800, -400, 6800, 5200
WEST, EAST, SOUTH, NORTH = -11500, 8500, -9600, 10400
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
QUAY = rect(4700, -3500, EAST, 1500)
QUAY_ROAD = rect(ex, ey - 300, EAST, ey + 300)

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
    "SouthBridge": rect(sx - 250, sy - 3300, sx + 250, sy - 650),
    "WestBridge": rect(wx - 1700, wy - 250, wx - 650, wy + 250),
    "NorthBridge": rect(-5050, 7350, -4550, 9400),
}
# Dry landings in front of the south and west gates, where the bridges meet the moat.
APRONS = [rect(sx - 650, sy - 700, sx + 650, sy), rect(wx - 700, wy - 650, wx, wy + 650)]
# Piers run south from the quay into the bay: x and length. Each starts a little inland so no strip of water
# separates it from the quay.
PIERS = [(5800, 2700), (6900, 2400), (8000, 2100)]
PIER_HEAD = 900
PIER_ROOT = QUAY[1] + 150


def piers():
    for x, length in PIERS:
        yield rect(x - 150, PIER_ROOT - length, x + 150, PIER_ROOT + 40)
        yield rect(x - PIER_HEAD / 2, PIER_ROOT - length, x + PIER_HEAD / 2, PIER_ROOT - length + 300)


# The water starts just past the towers, which stand 320 cm proud of the wall line.
BANK = 360
# How far the river reaches beyond the bank, by wall angle in degrees: 0 east, 90 north, 180 west, 270 south. It stops
# short of the north gate, hugs the west wall and fills the south down to the pines.
MOAT = [(0, 3000), (40, 3000), (56, 0), (104, 0), (112, 1000), (200, 1000), (235, 3200), (360, 3200)]
# The outer arm leaves the moat south of the west gate, runs up the west edge and back along the north to rejoin it
# below the north gate, making an island of the land in between.
OUTER = [(-8700, -2600), (-10300, -1000), (-10500, 2500), (-9900, 5600), (-8200, 7500), (-5800, 8500), (-3700, 8000),
         (-3700, 6500), (-3500, 5200)]


def moat(t):
    """The moat's reach beyond the bank at wall angle t."""
    t %= 360
    for (t0, w0), (t1, w1) in zip(MOAT, MOAT[1:]):
        if t0 <= t <= t1:
            return w0 + (w1 - w0) * (t - t0) / (t1 - t0)
    return 0


def shore(x, y):
    """Dry land kept along the map edges: pines on the west, north and south, and the bay's south-east corner."""
    return (x < WEST + 700 + 150 * sin(y / 600) or y < SOUTH + 900 + 150 * sin(x / 500)
            or y > NORTH - 900 + 150 * sin(x / 700) or (EAST - x) + (y - SOUTH) < 3200 + 300 * sin(x / 400))


def bay(x, y):
    """The harbour bay south of the quay, open to the east edge of the map."""
    return x > -2600 + 300 * sin(y / 700) and y < -1000


def water(x, y):
    """Whether (x, y) is open water, before carving bridges and piers."""
    if inside(QUAY, x, y) or any(inside(a, x, y) for a in APRONS) or ring(x, y, BANK) < 1 or shore(x, y):
        return False
    if bay(x, y) or path_distance(x, y, OUTER) < 650 + 120 * sin(x / 500 + y / 800):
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
    """A steep wooded hill rising to a crest in the north-east corner of the map."""
    u, v = (x - WEST) / (EAST - WEST), (y - SOUTH) / (NORTH - SOUTH)
    rise = max(0.0, min(1.0, (0.514 * u + 0.857 * v - 0.97 + 0.02 * sin(x / 1700)) / 0.4))
    return 3200 * rise ** 1.4


# A switchback track climbs the hill to the woodcutters' clearing; cottages sit beside it.
FOREST_PATH = [(nx, ny + 300), (nx + 900, 6100), (nx - 500, 7000), (nx + 900, 7900), (nx + 300, 8700)]
CLEARING = (nx + 800, 9350, 850)
HILL_HOMES = [(nx + 1650, 6250, 3), (nx - 1100, 7950, 1), (nx + 1800, 7950, 3)]
SOUTH_ROAD = rect(sx - 300, SOUTH, sx + 300, sy - 3300)
# The island road runs from the west bridge past the hamlet to the north bridge.
HAMLET_ROAD = [(wx - 1700, wy), (-9500, wy), (-9400, 1800), (-8200, 4300), (-6400, 5400), (-4800, 5900), (-4800, 7350)]
# Dirt roads outside the walls, as polylines with a width.
ROADS = [
    ([(sx, SOUTH), (sx, sy - 3300)], 600),
    (HAMLET_ROAD, 400),
    ([(-4800, 9400), (-4800, NORTH)], 400),
    ([(ex, ey), (EAST, ey)], 600),
    ([(5900, -3450), (5900, -2600), (ex, ey - 300)], 500),
]
HAMLET = rect(-9500, 3600, -5000, 7000)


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
