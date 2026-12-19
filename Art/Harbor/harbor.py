import itertools
import sys
from math import hypot, radians
from random import choice, seed, uniform

import bpy
from blocks import box, mesh, wine
from fleet import cord
from kit import cream, forms, gold, place, shade, teal
from mathutils import Vector


def shore():
    seed(241)
    sand = ["ca9e62", "d2ab73", "deb977", "e7c688"]
    for j in range(-73, 74):
        for i in range(-78, 79):
            x, y = i * 80, j * 80
            quay = hypot(max(0, abs(x) - 2360), max(0, abs(y - 1070) - 760))
            isle = hypot((x - 2090) * 0.79, y + 1260)
            shoal = hypot(x + 2590, (y + 354) * 0.76)
            dune = hypot(max(0, abs(x) - 2180), y - 1770)
            dist = min(quay, isle - 400, shoal - 282, dune - 356)
            depth = min(1, max(0, (dist + uniform(-73, 73)) / 1250))
            c = bytes(
                round(near * (1 - depth) + far * depth) for near, far in zip((44, 172, 164), (14, 80, 113))
            ).hex()
            tint = shade(c, uniform(0.945, 1.055))
            forms["poly"](
                [(x - 40, y - 40, 0), (x + 40, y - 40, 0), (x + 40, y + 40, 0), (x - 40, y + 40, 0)], tint
            )
            bank = min(isle - 421, shoal - 312, dune - 390) + uniform(-43, 43)
            if bank < 0:
                h = min(81, 11 - bank * 0.59)
                box(x, y, h / 2 - 5, 80, 80, h + 10, choice(sand))
            elif min(quay, bank) < 82 and uniform(0, 1) < 0.64:
                box(x, y, 1, 77, 74, 2, choice(["8edfc3", "80ceba", "b7e5cd"]))
            elif uniform(0, 1) < 0.09 and abs(x) < 4300 and abs(y) < 3430:
                box(x, y, 1, uniform(21, 83), uniform(5, 14), 2, shade(tint, uniform(1.23, 1.8)))
    for x, y, a, w, r in [
        (-1250, -1805, 10, 1740, 260),
        (712, -1874, 23, 1050, 160),
        (473, -337, 74, 740, 130),
        (-1380, -298, -88, 801, 171),
    ]:
        with place(x, y, rz=a):
            for side in (-1, 1):
                for i in range(34):
                    u = uniform(-0.5, 0.5)
                    v = r * (1 - 0.28 * max(0, -4 * u - 1) ** 2 - 0.87 * max(0, (u - 0.06) / 0.44) ** 1.8)
                    box(
                        u * w,
                        side * (v + uniform(0, 51)),
                        2,
                        uniform(21, 83),
                        uniform(6, 16),
                        3,
                        choice(["6fbfc3", "ade1d9", "459694"]),
                    )
    sea = mesh("Tidal flats")
    sea["preview"] = True


def bunting(posts):
    for left, right in itertools.pairwise(posts):
        n = round((right - left) / 59)

        def knot(i, start=left, end=right, count=n):
            t = i / count
            return start + (end - start) * t, 367, 349 - 256 * t * (1 - t)

        for i in range(n):
            cord(knot(i), knot(i + 1), 2)
            x, y, z = knot(i + 0.5)
            for k in range(4):
                box(x, y, z - 6 - 10 * k, 38 - 9 * k, 4, 11, (teal, cream, wine, gold)[i % 4])
    mesh("Festival flags")["preview"] = True


def assemble(scene, models, camera, group):
    shore()
    copies = group(scene, "Linked instances")
    placed = set()

    def put(name, x, y, z=90, yaw=0):
        obj = models[name]
        if name in placed:
            obj = obj.copy()
            obj.asset_clear()
            obj["preview"] = True
            copies.objects.link(obj)
        placed.add(name)
        obj.location = x, y, z
        obj.rotation_euler.z = radians(yaw)
        return obj

    for j in range(4):
        for i in range(12):
            put("QuayTile", -2200 + 400 * i, 500 + 400 * j)
    for name, x, y in [
        ("HarborWarehouse", -1870, 1309),
        ("RumTavern", -908, 1331),
        ("SeaGate", -61, 1540),
        ("GovernorManor", 896, 1374),
        ("FortBattery", 1955, 1348),
    ]:
        put(name, x, y)
    for x in (-2330, -1380, -465, 335, 1460, 2310):
        put("TallPalm", x, 1810, 90, x % 360)
        put("Hibiscus", x, 1702)
        put("TwinPalms", x + 35, 1970, 81)
    for x in range(-2160, 2200, 330):
        put("Hibiscus", x, 1994, 81, x % 90)
    posts = (-2060, -1360, -550, 452, 1360, 2280)
    bunting(posts)
    for x in posts:
        put("LanternPost", x, 367)
        put("Hibiscus", x, 501)
    for x in (-2333, -1369, -432, 310, 1428, 2350):
        put("BeachShells", x, 839)
        put("Hibiscus", x, 920)
    for name, x, y, angle in [
        ("CargoCrates", -2201, 777, 0),
        ("SpiceSacks", -2107, 687, 19),
        ("TimberStack", -1659, 782, 0),
        ("SailRolls", -1479, 727, 12),
        ("ShipsWheel", -1265, 713, 0),
        ("RumBarrels", -1070, 642, 0),
        ("WaterCask", -732, 705, 0),
        ("DyeMerchant", -271, 640, -7),
        ("Wayfinder", -162, 981, 0),
        ("ShipsBell", 221, 1082, 0),
        ("FishMarket", 176, 628, 7),
        ("FishTray", 488, 650, 18),
        ("DryingNet", 836, 519, 0),
        ("LobsterPot", 741, 404, 17),
        ("LobsterPot", 922, 410, 0),
        ("Hawser", 1045, 527, 0),
        ("OarStand", 1226, 674, 9),
        ("ShipAnchor", 1521, 641, -38),
        ("PowderKeg", 1822, 794, 0),
        ("DeckCannon", 2075, 687, -80),
        ("SignalFire", 2296, 936, 0),
        ("BlackFlag", 1579, 875, 0),
        ("Lookout", -2243, 482, 0),
        ("DockCrane", -1538, 407, -79),
    ]:
        put(name, x, y, 90, angle)
    for x, y, n in [
        (-1730, 571, "CargoCrates"),
        (-1180, 477, "WaterCask"),
        (-889, 434, "SpiceSacks"),
        (-695, 560, "WaterCask"),
        (-180, 420, "SailRolls"),
        (63, 398, "LobsterPot"),
        (650, 624, "FishTray"),
        (1217, 496, "Hawser"),
        (1606, 582, "CargoCrates"),
        (2177, 918, "PowderKeg"),
        (2312, 722, "WaterCask"),
        (-2011, 806, "CargoCrates"),
        (140, 1241, "TallPalm"),
        (-277, 1229, "TallPalm"),
        (126, 1154, "Hibiscus"),
        (-335, 1154, "Hibiscus"),
        (-889, 657, "SpiceSacks"),
        (-1521, 581, "SpiceSacks"),
        (1858, 621, "LobsterPot"),
    ]:
        put(n, x, y)
    for x in (-1920, -453, 1181):
        for j in range(3 if x == -1920 else 2):
            put("RopePier" if j == 1 else "PierStraight", x, 100 - 400 * j, 90, 90)
        put("Bollards", x, 195, 90, 90)
        put("HerringGull", x, 249, 178.5)
        put("Hawser", x, -75)
    put("LandingSteps", -1920, -1020)
    put("PierCorner", 1101, -900)
    put("LandingSteps", 701, -900)
    put("Capstan", 1168, -898)
    put("CargoCrates", 976, -929)
    put("DockLadder", -373, -742, -113)
    put("PierStraight", -373, -620)
    put("LanternPost", -205, -648)
    put("DockCrane", -402, -608, 90, 30)
    put("Gangway", -830, 118, 65).rotation_euler.x = radians(8)
    put("RumBarrels", -1925, -645)
    put("LanternPost", -1920, -939)
    put("ShipAnchor", -1926, 36)
    put("WaterCask", -1864, -795)
    put("CargoCrates", -1929, -478)
    put("OarStand", -398, -194, 90, 90)
    put("FishTray", -462, -332)
    put("SailRolls", 1175, -561)
    put("ShipsBell", 1175, -162)
    put("RumBarrels", 718, -871)
    put("LobsterPot", -257, -543)
    put("SaltBarge", -1380, -298, 0, -88)
    put("Rowboat", -834, -248, 0, -82)
    put("ReefSkiff", -1340, -961, 0, -11)
    put("PearlCutter", 473, -337, 0, 74)
    put("CorsairGalleon", -1250, -1805, 0, 10)
    put("GuildSloop", 712, -1874, 0, 23)
    put("StiltHut", -2587, -88, 81)
    put("Shipwreck", -2653, -932, -32, -53)
    put("TreasureChest", -2460, -490, 81, -25)
    put("TwinPalms", -2682, -518, 81)
    put("Driftwood", -2460, -660, 22)
    put("Slipway", 1900, -137, 28)
    put("TimberStack", 1771, 459)
    put("CargoCrates", 2126, 433)
    put("Lighthouse", 2100, -1179, 81)
    put("TallPalm", 1845, -1184, 81, 161)
    put("Hibiscus", 1791, -1132, 81)
    put("TwinPalms", 2324, -1328, 81, -75)
    put("BeachShells", 1932, -1451, 78)
    put("Driftwood", 2200, -1539, 71, 22)
    for x, y in [(1750, -1510), (2474, -1096), (2392, -1593), (-2478, -704), (-2809, -599), (-2781, 113)]:
        put("BeachShells", x, y, 1)
        put("MarshReeds", x - 24, y - 31, 0)
        put("FanCoral", x + 120, y - 68, -8)
    for j in range(3):
        put("Breakwater", 2460, 111 - 411 * j, 0, 90)
    for x, y in [(-63, -1287), (1499, -1824), (-2816, -1508), (1570, -515), (-321, -2166)]:
        put("ChannelBuoy", x, y, 0)
    for x, y, z in [
        (-1336, -1253, 1032),
        (-1491, -1202, 1110),
        (-412, 103, 826),
        (1655, -1164, 743),
        (1549, -1113, 772),
        (2138, 914, 881),
        (-768, -2231, 794),
    ]:
        put("SoaringGull", x, y, z, x % 87)
    for x, y in [(-1763, -1031), (845, -953), (1218, -691), (-325, -710), (2020, 389)]:
        put("HerringGull", x, y, 90, x % 180)
    assert placed == models.keys(), models.keys() - placed
    camera.data.ortho_scale = 7020
    offset = Vector((0.44, -1, 0.87))
    camera.location = Vector((0, -28, 240)) + offset * 12000
    camera.rotation_euler = offset.to_track_quat("Z", "Y").to_euler()
    scene.render.resolution_x = 3200
    scene.render.resolution_y = 2240
    if "--quick" in sys.argv:
        scene.render.resolution_percentage = 42
        scene.cycles.samples = 3
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            view = area.spaces.active
            view.clip_end = 50000
            view.region_3d.view_perspective = "CAMERA"
            view.shading.color_type = "VERTEX"
            view.overlay.show_overlays = False
