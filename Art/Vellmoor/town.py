"""Placements, collision, lights and named spots for Vellmoor."""

from math import atan2, cos, degrees, hypot, pi, sin
from random import Random

from buildings import HOUSES, wall_segment
from plan import (A, B, BRIDGES, PIER_ROOT, CLEARING, CX, CY, FOREST_PATH, FORECOURT, HILL_HOMES, LANDMARKS, QUAY, EAST,
                  LANDING, PIERS, PLAZA, QUAY_ROAD, STAIRS, STREETS, TERRACE_HEIGHT, WATER, ellipse, footprint, front,
                  gate, inside, overlap, path_height, rect, ring, tower_angles)
from props import DECK
from terrain import height

ROOM_ORIGIN = (-12000, -40000)
ROOM_STEP = 4500
ROOMS = ["GuildRoom", "TavernRoom", "CathedralRoom", "ApothecaryRoom", "ArmoryRoom", "TradingRoom", "ImporterRoom"]
# Enterable buildings and the room each opens into.
DOORS = {
    "GuildHall": "GuildRoom",
    "Tavern": "TavernRoom",
    "Cathedral": "CathedralRoom",
    "Apothecary": "ApothecaryRoom",
    "Armory": "ArmoryRoom",
    "TradingPost": "TradingRoom",
    "Warehouse": "ImporterRoom",
}
OUTWARD = [180, 90, 0, -90]


def turned(x, y, turn):
    for _ in range(turn % 4):
        x, y = -y, x
    return x, y


class Town:
    def __init__(self, models):
        self.models = models
        self.rows = []
        self.solid = []
        self.lights = []
        self.spots = {}
        self.taken = []
        self.rng = Random(1187)

    def place(self, name, x, y, turn=0, z=None, flags="", yaw=None):
        z = height(x, y) if z is None else z
        yaw = -90 * turn if yaw is None else yaw
        model = self.models.get(name)
        self.rows.append((name, x, y, z, yaw, flags))
        if model is None:
            return
        for bx, by, w, d, h in model.solid:
            if yaw % 90 == 0:
                bx, by = turned(bx, by, round(-yaw / 90))
                if round(yaw / 90) % 2:
                    w, d = d, w
            self.solid.append((x + bx, y + by, z, w, d, h))
            if not name.endswith("Room"):
                self.taken.append(rect(x + bx - w / 2, y + by - d / 2, x + bx + w / 2, y + by + d / 2))
        for lx, ly, lz, radius, color, strength in model.lights:
            lx, ly = turned(lx, ly, round(-yaw / 90)) if yaw % 90 == 0 else (lx, ly)
            self.lights.append((x + lx, y + ly, z + lz, radius, color, strength))

    def spot(self, name, x, y, yaw=0, z=None):
        self.spots[name] = (round(x), round(y), round(height(x, y) if z is None else z), round(yaw))

    def free(self, box, pad=40):
        return not any(overlap(box, t, pad) for t in self.taken)

    # The curtain wall and its towers ------------------------------------------------------------

    def walls(self):
        nodes = [(t, "tower", ellipse(t)) for t in tower_angles()]
        for name in ("South", "East", "North", "West"):
            gx, gy, turn = gate(name)
            t = degrees(atan2((gy - CY) / B, (gx - CX) / A))
            nodes.append((t, name, (gx, gy)))
        nodes.sort()
        ends = []
        for t, kind, (x, y) in nodes:
            if kind == "tower":
                self.place("Tower", round(x), round(y), 0, 0, "o")
                ends.append(((x, y), 290, None))
            else:
                gx, gy, turn = gate(kind)
                self.place("Gatehouse", gx, gy, turn, 0, "o")
                self.taken.append(rect(gx - 800, gy - 800, gx + 800, gy + 800))
                half = [(750, 0), (0, 750)][turn % 2]
                ends.append(((gx, gy), 0, [(gx - half[0], gy - half[1]), (gx + half[0], gy + half[1])]))
        count = 0
        for i, (a, ra, ga) in enumerate(ends):
            b, rb, gb = ends[(i + 1) % len(ends)]
            p, q = a, b
            if ga:
                p = min(ga, key=lambda e: hypot(e[0] - b[0], e[1] - b[1]))
            if gb:
                q = min(gb, key=lambda e: hypot(e[0] - a[0], e[1] - a[1]))
            length = hypot(q[0] - p[0], q[1] - p[1])
            ux, uy = (q[0] - p[0]) / length, (q[1] - p[1]) / length
            p = (p[0] + ux * ra, p[1] + uy * ra)
            q = (q[0] - ux * rb, q[1] - uy * rb)
            name = f"Wall{count:02d}"
            self.models[name] = wall_segment(name, p, q)
            self.place(name, 0, 0, 0, 0, "o")
            count += 1

    # Landmarks, houses and street life ----------------------------------------------------------

    def landmarks(self):
        for name, (x, y, w, d, turn) in LANDMARKS.items():
            z = TERRACE_HEIGHT if name == "Cathedral" else 0
            self.place(name, x, y, turn, z, "o")
            box = footprint(name)
            self.taken.append(box)
            if name in DOORS:
                fx, fy = front(x, y, w, d, turn, 170 if name != "Cathedral" else 260)
                self.spot(f"door.{name}", fx, fy, OUTWARD[turn], z)
        x0, y0, x1, y1 = footprint("Cathedral")
        apron = rect(x0 - 500, y0 - 250, x1 + 250, y1 + 250)
        for box in [PLAZA, FORECOURT, STAIRS, LANDING, apron, *STREETS.values()]:
            self.taken.append(box)

    def lots(self):
        rng = self.rng
        order = list(range(len(HOUSES)))
        for street in ("Main", "West", "East", "North", "Tanners", "Coopers", "Weavers", "Chapel", "Dyers",
                       "Chandlers", "Bakers"):
            x0, y0, x1, y1 = STREETS[street]
            horizontal = x1 - x0 > y1 - y0
            for side in (-1, 1):
                cursor = (x0 if horizontal else y0) + 150
                end = x1 if horizontal else y1
                while cursor < end - 300:
                    index = rng.choice(order)
                    w, d, _ = HOUSES[index]
                    gap = rng.choice([0, 0, 0, 10, 40])
                    if horizontal:
                        cx = cursor + w / 2
                        cy = (y1 + 30 + d / 2) if side > 0 else (y0 - 30 - d / 2)
                        turn = 0 if side > 0 else 2
                    else:
                        cy = cursor + w / 2
                        cx = (x1 + 30 + d / 2) if side > 0 else (x0 - 30 - d / 2)
                        turn = 3 if side > 0 else 1
                    if self.house(index, cx, cy, turn, pad=4):
                        cursor += w + gap
                    else:
                        cursor += 60
        # Back lots: sweep the town row by row and wedge a house into each free corner, so blocks fill solid.
        for y in range(CY - B, CY + B + 1, 50):
            for x in range(CX - A, CX + A + 1, 50):
                if ring(x, y) > 0.93:
                    continue
                for index in rng.sample(order, 6):
                    w, d, _ = HOUSES[index]
                    turn = self.facing(x + w / 2, y + d / 2)
                    fw, fd = (d, w) if turn % 2 else (w, d)
                    if self.house(index, x + fw / 2, y + fd / 2, turn, pad=0):
                        break

    def facing(self, x, y):
        best, turn = 1e9, 0
        for box in [PLAZA, *STREETS.values()]:
            for gap, t in ((y - box[3], 0), (box[1] - y, 2), (x - box[2], 3), (box[0] - x, 1)):
                if 0 < gap < best and (box[0] <= x <= box[2] if t % 2 == 0 else box[1] <= y <= box[3]):
                    best, turn = gap, t
        return turn

    def house(self, index, x, y, turn, pad=24):
        w, d, _ = HOUSES[index]
        box = footprint(None, x, y, w, d, turn)
        corners = [(box[0], box[1]), (box[0], box[3]), (box[2], box[1]), (box[2], box[3])]
        if any(ring(cx, cy) > 0.93 for cx, cy in corners) or not self.free(box, pad):
            return False
        # Houses sit on flat ground: the town floor or the cathedral terrace, never across its edge.
        levels = {height(cx, cy) for cx, cy in [*corners, (x, y)]}
        if len(levels) > 1:
            return False
        self.taken.append(box)
        self.place(f"House{index}", round(x), round(y), turn, levels.pop(), "o")
        return True

    def market(self):
        fx, fy = -800, -600
        self.place("Fountain", fx, fy)
        self.spot("fountain", fx, fy - 330, 0)
        self.spot("fountain.w", fx - 330, fy, 90)
        self.spot("fountain.e", fx + 330, fy, -90)
        stalls = [("StallRed", -1950, -1300, 1), ("StallBlue", -1950, -650, 1), ("StallGreen", 350, -1250, 3),
                  ("StallGold", -1500, -1600, 2), ("StallBlue", -400, -1650, 2), ("StallRed", 300, -500, 3)]
        for i, (name, x, y, turn) in enumerate(stalls):
            self.place(name, x, y, turn)
            ox, oy = turned(0, 45, turn)
            self.spot(f"stall{i}.keeper", x + ox, y + oy, OUTWARD[turn])
            ox, oy = turned(0, -240, turn)
            self.spot(f"stall{i}.buyer", x + ox, y + oy, OUTWARD[turn] + 180)
        for x, y in ((-2250, 550), (650, -1750), (-2250, -1750)):
            self.place("LampPost", x, y)
        self.place("Linden", -1650, 480)
        self.place("Linden", 550, -1550)
        self.place("NoticeBoard", -2050, 560, 0)
        self.spot("board.out", -2050, 400, 0)
        self.spot("board.out2", -1920, 420, -20)
        self.place("Bench", -1250, 560, 0)
        self.place("Bench", 0, -1820, 2)
        for i, (x, y) in enumerate(((-2000, 100), (-1600, 380))):
            self.place("TavernTable", x, y)
            self.spot(f"terrace{i}.a", x - 170, y, 90)
            self.spot(f"terrace{i}.b", x + 170, y, -90)
        self.spot("guild.steps", -100, 620, 180)
        self.spot("guild.chat0", -450, 300, -120)
        self.spot("guild.chat1", -300, 380, 60)
        self.spot("plaza.sw", -2150, -1000, 0)
        self.spot("plaza.se", 150, -1550, 0)
        self.spot("plaza.nw", -2200, 300, 0)
        self.spot("plaza.e", 300, -150, 0)
        self.spot("plaza.ne", -300, 450, 0)
        self.spot("plaza.c", -800, -1150, 0)

    def streets(self):
        sx, sy, _ = gate("South")
        ex, ey, _ = gate("East")
        nx, ny, _ = gate("North")
        wx, wy, _ = gate("West")
        for i, y in enumerate(range(sy + 700, PLAZA[1] - 200, 900)):
            self.place("LampPost", sx + (420 if i % 2 else -420), y, 1 if i % 2 else 3)
        for x in range(wx + 900, PLAZA[0] - 300, 1300):
            self.place("LampPost", x, wy + 360, 2)
        for x in range(PLAZA[2] + 700, ex - 400, 1300):
            self.place("LampPost", x, ey - 360, 0)
        for y in range(PLAZA[3] + 900, ny - 500, 1200):
            self.place("LampPost", nx + 360, y, 3)
        # The armourer's yard and the trading post's porch spill into the street.
        ax, ay = -1950, -2550
        self.place("Forge", -1270, ay - 380, 1)
        self.place("WeaponRack", -1300, ay + 380, 1)
        self.spot("smith", -1130, ay - 500, -90)
        self.place("Crates", -290, -2150, 3)
        self.place("Sacks", -290, -2950, 3)
        self.place("Cart", 6450, -450, 1)
        self.place("Barrels", -1200, -3700, 0)
        self.spot("main.s", sx, sy + 500, 0)
        self.spot("main.lanes", sx, -3300, 0)
        self.spot("main.n", sx, PLAZA[1] - 100, 0)
        self.spot("gate.s.out", sx, sy - 3550, 180)
        self.spot("bridge.s", sx, sy - 1700, 180, DECK)
        self.spot("gate.s.guard0", sx - 420, sy - 600, 180)
        self.spot("gate.s.guard1", sx + 420, sy - 600, 180)
        self.spot("west.e", PLAZA[0] + 100, wy, 0)
        self.spot("west.w", wx + 500, wy, 0)
        self.spot("gate.w.out", wx - 600, wy, -90)
        self.spot("bridge.w", -8600, wy, -90, DECK)
        self.spot("hamlet", -9450, wy, -90)
        self.spot("hamlet.s", -9430, 1300, 0)
        self.spot("hamlet.mid", -8750, 3150, 30)
        self.spot("hamlet.n", -7000, 5200, 0)
        self.spot("east.w", PLAZA[2] + 100, ey, 0)
        self.spot("east.e", ex - 500, ey, 0)
        self.spot("gate.e.out", ex + 600, ey, 90)
        self.spot("north.s", nx, PLAZA[3] + 150, 0)
        self.spot("north.n", nx, ny - 500, 0)
        self.spot("gate.n.out", nx, ny + 700, 0)
        self.spot("chapel", 900, 800, 0)
        self.spot("belfry.n", 300, 730, 0)
        self.spot("stairs.foot", 1000, 1420, 0)
        self.spot("stairs.top", 1000, 2550, 90)
        self.spot("forecourt.n", 1650, 2550, 180)
        self.spot("forecourt", 1650, 1750, 90)
        self.spot("tanners.w", -4400, -3300, 0)
        self.spot("coopers.e", 3000, -3300, 0)
        self.spot("weavers.w", -4300, 2500, 0)
        self.spot("weavers.e", nx, 2500, 0)
        for name in ("main.s", "main.lanes", "main.n"):
            assert inside(STREETS["Main"], *self.spots[name][:2])

    def harbor(self):
        ex, ey, _ = gate("East")
        y_road = (QUAY_ROAD[1] + QUAY_ROAD[3]) / 2
        edge = QUAY[1]
        # The piers run south into the bay.
        for i, (x, length) in enumerate(PIERS):
            self.place(f"Pier{length}", x, PIER_ROOT, 3, 0, "w")
            self.spot(f"pier{i}.root", x, edge - 300, 180, DECK)
            self.spot(f"pier{i}.head", x, PIER_ROOT - length + 150, 180, DECK)
            self.spot(f"pier{i}.end", x + 300, PIER_ROOT - length + 150, 90, DECK)
            self.spot(f"quay{i}", x, edge + 300, 180)
        boats = [("Harbor/GuildSloop", 6350, -4700, 90), ("Harbor/ReefSkiff", 7450, -4400, 90),
                 ("Harbor/Rowboat", 5300, -4100, 90), ("Harbor/Rowboat", 8330, -4300, -90),
                 ("Harbor/Rowboat", 4500, -5300, 60)]
        for name, x, y, yaw in boats:
            self.place(name, x, y, z=WATER + 8, yaw=yaw)
        self.place("Crane", 7450, edge + 250, 0)
        self.place("Crates", 6500, -2700, 0)
        self.place("Barrels", 6700, -2450, 0)
        self.place("Sacks", 8150, -2100, 0)
        self.place("Harbor/CargoCrates", 7900, -500, z=0, yaw=0)
        self.place("Harbor/Bollards", 6350, edge + 80, z=0, yaw=0)
        self.place("StallFish", 7000, -2700, 0)
        self.spot("fish.keeper", 7000, -2700 + 45, 180)
        self.spot("fish.buyer", 7000, -2700 - 240, 0)
        self.spot("fish.side", 7450, -2950, 0)
        for x in range(ex + 800, EAST - 200, 1000):
            self.place("LampPost", x, y_road + 380, 2)
        self.place("LampPost", 8350, edge + 150, 0)
        self.place("Barrels", 6450, -3250, 1)
        self.spot("quay.road", 7200, y_road, 90)
        self.spot("warehouse.yard", 6900, -500, 0)
        self.spot("quay.s", 5900, -3200, 180)
        self.spot("quay.e", 7550, -2600, 90)
        # Ships under sail follow this loop round the bay.
        for i in range(10):
            a = 2 * pi * i / 10
            self.spot(f"sail{i}", 3200 + 2000 * cos(a), -7000 + 1000 * sin(a), 0, WATER)

    def outskirts(self):
        sx, sy, _ = gate("South")
        nx, ny, _ = gate("North")
        for name, key, turn in (("BridgeSouth", "SouthBridge", 0), ("BridgeWest", "WestBridge", 1),
                                ("BridgeNorth", "NorthBridge", 0)):
            x0, y0, x1, y1 = BRIDGES[key]
            self.place(name, (x0 + x1) / 2, (y0 + y1) / 2, turn, 0, "w")
        # The fishing hamlet on the island across the west bridge, along the road to the north bridge.
        for x, y, turn in ((-8900, 4100, 1), (-7000, 6000, 0), (-5600, 6550, 0)):
            self.place("Cottage", x, y, turn, flags="o")
        self.place("Woodshed", -7900, 6300, 0, flags="o")
        self.place("Crates", -9200, 2800, 0)
        self.place("Barrels", -6300, 6150, 0)
        for x, y, turn in ((-9150, 600, 1), (-8650, 3000, 1), (-6000, 5200, 0), (-4500, 6700, 3)):
            self.place("LampPost", x, y, turn)
        # Cottages tucked into the hill beside the switchback track, then the woodcutters' clearing.
        for i, (x, y, turn) in enumerate(HILL_HOMES):
            z = path_height(x, y)
            self.place("Cottage", x, y, turn, z, "o")
            self.spot(f"hillhome{i}", x + (520 if turn == 1 else -520), y, OUTWARD[turn], z)
        cx, cy, r = CLEARING
        for name, x, y, turn in (("Cottage", cx - 650, cy + 350, 0), ("Woodshed", cx + 650, cy + 400, 0),
                                 ("Cottage", cx + 700, cy - 450, 3)):
            self.place(name, x, y, turn, flags="o")
        self.place("Woodpile", cx - 100, cy - 300, 0)
        self.spot("woodpile", cx - 100, cy - 450, 0)
        self.spot("clearing", cx, cy, 180)
        for i, (x, y) in enumerate(FOREST_PATH[1:]):
            self.spot(f"forest{i}", x, y, 180)
            self.place("LampPost", x + 300, y, 3)
        self.spot("start", sx, sy - 3800, 0)
        self.place("LampPost", sx - 420, sy - 3450, 3)
        self.place("LampPost", sx + 420, sy - 3450, 1)

    def interiors(self, rooms):
        for i, name in enumerate(ROOMS):
            ox, oy = ROOM_ORIGIN[0] + i * ROOM_STEP, ROOM_ORIGIN[1]
            room = rooms[name]
            self.place(name, ox, oy, 0, 0, "w")
            for spot, (x, y, yaw) in room.spots.items():
                self.spots[f"{name}.{spot}"] = (round(ox + x), round(oy + y), 0, round(yaw))

    def build(self, rooms):
        self.landmarks()
        self.walls()
        self.market()
        self.streets()
        self.lots()
        self.harbor()
        self.outskirts()
        self.interiors(rooms)
        return self


# Routes walk between spots in straight lines, then walk back the same way.
ROUTES = {
    "porter0": ["pier0.head", "pier0.root", "quay0", "quay.road", "warehouse.yard"],
    "porter1": ["pier1.head", "pier1.root", "quay1", "quay.e", "quay.road", "warehouse.yard"],
    "porter2": ["pier2.end", "pier2.head", "pier2.root", "quay2", "warehouse.yard"],
    "carter": ["quay.road", "gate.e.out", "east.e", "east.w", "plaza.se", "main.n", "main.lanes"],
    "patrol0": ["main.s", "main.lanes", "main.n", "plaza.c", "plaza.sw", "west.e", "west.w"],
    "patrol1": ["north.n", "north.s", "plaza.ne", "plaza.e", "east.w", "east.e"],
    "shopper0": ["stall0.buyer", "stall1.buyer", "fountain.w", "stall3.buyer"],
    "shopper1": ["stall2.buyer", "stall5.buyer", "fountain.e", "stall4.buyer"],
    "shopper2": ["stall4.buyer", "plaza.c", "stall3.buyer", "plaza.c", "main.n", "main.lanes", "coopers.e"],
    "water": ["plaza.c", "main.n", "main.lanes", "tanners.w"],
    "adventurers": ["guild.steps", "plaza.ne", "plaza.e", "plaza.c", "main.n", "main.lanes", "main.s", "gate.s.out"],
    "lamplighter": ["west.w", "west.e", "plaza.nw", "north.s", "north.n", "weavers.e", "weavers.w"],
    "pilgrim": ["door.Cathedral", "forecourt", "forecourt.n", "stairs.top", "stairs.foot", "chapel", "belfry.n", "plaza.ne",
                "plaza.e", "plaza.c", "main.n"],
    "woodcutter": ["woodpile", "forest3", "forest2", "forest1", "forest0", "gate.n.out", "north.n"],
    "hillfolk": ["hillhome2", "forest3", "forest2", "hillhome1", "forest1", "forest0", "hillhome0"],
    "fisher": ["hamlet.s", "hamlet", "hamlet.mid", "hamlet.n", "hamlet.mid", "hamlet", "bridge.w", "gate.w.out"],
    "traveller": ["start", "gate.s.out", "bridge.s", "main.s", "main.lanes", "coopers.e"],
    "dockhand": ["quay.s", "fish.buyer", "fish.side", "quay.road"],
    "monk": ["CathedralRoom.aisle0", "CathedralRoom.aisle1"],
    "barmaid": ["TavernRoom.bar", "TavernRoom.seat2", "TavernRoom.seat4", "TavernRoom.bard"],
}
