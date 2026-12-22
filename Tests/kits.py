"""Checks a realm's building kit: python3 Tests/kits.py [Realm ...]. Without names it checks every realm folder present."""

from math import hypot, isfinite
from pathlib import Path
import struct
import subprocess
import sys

root = Path(__file__).resolve().parents[1] / "Content/Voxels/World"
REALMS = "Vale Rime Osric Toll Enshu".split()
# Built on deeper plinths and wider gates, so they have a checker of their own.
EAST = "Ur Kai Amat Nai Sula Keld".split()
HOMES = "House0 House1 House2 House3 House4 Shop0 Shop1 Shop2 Inn Hall Court".split()
ROOMS = "RoomHouse RoomShop RoomInn RoomHall RoomCourt".split()
PIECES = HOMES + ROOMS + ("Landmark Tower Wall WallTower Gate Well Stall0 Stall1 Lamp Fence Prop0 Prop1 Prop2 Prop3 "
                          "Prop4 Prop5 Dock Bridge").split()
KINDS = "door keeper guest board table bed bench chest envoy master".split()
# Smallest and largest width, depth and height in metres.
SIZES = {
    "House": ((4, 16), (4, 16), (2.5, 16)), "Shop": ((4, 16), (4, 16), (2.5, 16)), "Inn": ((8, 34), (6, 32), (4, 22)),
    "Hall": ((14, 34), (10, 30), (5, 32)), "Court": ((16, 48), (12, 48), (6, 48)), "Landmark": ((2, 62), (2, 62), (2, 46)),
    "Tower": ((2.5, 16), (2.5, 16), (6, 40)), "WallTower": ((3, 14), (3, 14), (4, 26)), "Stall": ((1.5, 7), (1, 7), (1.2, 6)),
    "Well": ((1, 18), (1, 18), (0.4, 9)), "Lamp": ((0.1, 3), (0.1, 3), (0.8, 6)), "Prop": ((0.2, 8), (0.2, 8), (0.1, 8)),
    "Room": ((5, 32), (4.5, 26), (1.8, 9)),
}
# Runs that must tile, as width and depth; None is free.
FIXED = {"Wall": (800, None), "Gate": (800, None), "Fence": (400, None), "Dock": (400, 800), "Bridge": (1000, 500)}
BODY, STEP = 30, 45


def mesh(path):
    data = path.read_bytes()
    assert data[:4] == b"VXM2" and len(data) > 44 and (len(data) - 4) % 40 == 0, f"{path.name}: not a mesh"
    lo, hi, colors, count = [1e9] * 3, [-1e9] * 3, set(), 0
    for face in struct.iter_unpack("<9f4B", data[4:]):
        assert all(map(isfinite, face[:9])), f"{path.name}: broken corner"
        assert face[12] == 255, f"{path.name}: see-through colour"
        colors.add(face[9:12])
        count += 1
        for k in range(3):
            lo[k], hi[k] = min(lo[k], *face[k:9:3]), max(hi[k], *face[k:9:3])
    return lo, hi, colors, count


def hit(boxes, n, e, pad, z=0.0):
    """The first box that stops someone standing at n, e; low ones are steps."""
    for box in boxes:
        if abs(n - box[0]) < box[3] + pad and abs(e - box[1]) < box[4] + pad and box[2] - box[5] < z + 170 \
                and box[2] + box[5] > z + STEP:
            return box
    return None


def check(realm):
    folder, bad = root / realm, []

    def want(ok, text):
        if not ok:
            bad.append(f"{realm} {text}")

    pieces, boxes, spots, lights = {}, {}, {}, 0
    for number, line in enumerate((folder / "kit.txt").read_text().splitlines(), 1):
        words = line.split()
        if not words or words[0].startswith("#"):
            continue
        kind, name = words[0], words[1] if len(words) > 1 else ""
        want(name in PIECES, f"kit.txt:{number} unknown piece {name}")
        try:
            if kind == "piece":
                want(name not in pieces and len(words) == 7, f"kit.txt:{number} bad or repeated piece row")
                pieces[name] = tuple(map(float, words[2:7]))
            elif kind == "box":
                row = tuple(map(float, words[2:8]))
                want(len(words) == 8 and min(row[3:]) > 0, f"kit.txt:{number} bad box")
                boxes.setdefault(name, []).append(row)
            elif kind == "light":
                n, e, z = map(float, words[2:5])
                want(len(words) == 6 and len(words[5]) == 6 and int(words[5], 16) > 0, f"kit.txt:{number} bad light")
                if name in pieces:
                    d, w, h = pieces[name][:3]
                    want(abs(n) < d / 2 + 60 and abs(e) < w / 2 + 60 and z < h + 60, f"{name}: light outside the piece")
                lights += 1
            elif kind == "spot":
                want(name in ROOMS and words[2] in KINDS and len(words) == 7, f"kit.txt:{number} bad spot")
                spots.setdefault(name, []).append((words[2], *map(float, words[3:7])))
            else:
                want(False, f"kit.txt:{number} unknown row {kind}")
        except (ValueError, IndexError):
            want(False, f"kit.txt:{number} unreadable: {line}")

    total = 0
    for name in PIECES:
        path = folder / f"{name}.vxm"
        if not path.exists() or name not in pieces:
            want(False, f"{name}: {'no piece row' if path.exists() else 'no mesh'}")
            continue
        try:
            lo, hi, colors, count = mesh(path)
            if (folder / f"{name}Glow.vxm").exists():
                mesh(folder / f"{name}Glow.vxm")
        except AssertionError as error:
            want(False, str(error))
            continue
        total += count
        d, w, h, door_n, door_e = pieces[name]
        want(count <= (62000 if name in ("Court", "Landmark") else 42000), f"{name}: {count} triangles")
        want(len(colors) >= 3, f"{name}: only {len(colors)} colours")
        want((0, 0, 0) not in colors, f"{name}: pure black")
        want(abs(hi[2] - h) < 40, f"{name}: height row {h:.0f}, mesh {hi[2]:.0f}")
        for k, size, axis in ((0, d, "deep"), (1, w, "wide")):
            want(hi[k] < size / 2 + 130 and lo[k] > -size / 2 - 130, f"{name}: mesh {lo[k]:.0f}..{hi[k]:.0f}, row {size:.0f} {axis}")
            want(abs(hi[k] + lo[k]) < 160, f"{name}: origin is not in the middle ({lo[k]:.0f}..{hi[k]:.0f} {axis})")
        if name not in ("Dock", "Bridge"):
            want(-40 < lo[2] < 12, f"{name}: lowest point {lo[2]:.0f}")
        if name in FIXED:
            for size, fixed in zip((w, d), FIXED[name]):
                want(fixed is None or abs(size - fixed) < 1, f"{name}: {size:.0f} should be {fixed}")
        else:
            limits = SIZES["WallTower" if name == "WallTower" else name.rstrip("0123456789") if name[:4] != "Room" else "Room"]
            for size, (least, most), axis in zip((w, d, h), limits, ("wide", "deep", "high")):
                want(least * 100 <= size <= most * 100, f"{name}: {size:.0f} cm {axis}")
        solid = boxes.get(name, [])
        want(solid or name.startswith("Prop"), f"{name}: no collision")
        for n, e, z, a, b, _ in solid:
            want(abs(n) + a < d / 2 + 110 and abs(e) + b < w / 2 + 110, f"{name}: box at {n:.0f} {e:.0f} outside the piece")
        if name in HOMES:
            want(any(b[2] + b[5] > 170 for b in solid), f"{name}: can be walked through")
            want(door_n < 0, f"{name}: the door is not on the south side")
            want(hit(solid, door_n, door_e, -4) is None, f"{name}: door inside {hit(solid, door_n, door_e, -4)}")
            for step in (40, 90, 140, 200, 260):
                stop = hit(solid, door_n - step, door_e, BODY)
                want(stop is None, f"{name}: way to the door blocked {step} cm out by {stop}")
        if name == "Gate":
            for n in range(-int(d / 2) - 60, int(d / 2) + 61, 20):
                stop = hit(solid, n, 0, 140)
                want(stop is None, f"Gate: road blocked at {n} by {stop}")
        if name in ROOMS:
            here = spots.get(name, [])
            kinds = [spot[0] for spot in here]
            want(kinds.count("door") == 1, f"{name}: needs one door spot")
            need = {"RoomHouse": "bed", "RoomShop": "keeper", "RoomInn": "keeper", "RoomHall": "master", "RoomCourt": "master"}
            want(need[name] in kinds, f"{name}: no {need[name]} spot")
            want(name != "RoomCourt" or "envoy" in kinds, "RoomCourt: no envoy spot")
            for kind, n, e, z, yaw in here:
                want(abs(n) < d / 2 and abs(e) < w / 2, f"{name}: {kind} outside the room")
                stop = hit(solid, n, e, 22, z)
                want(stop is None, f"{name}: {kind} at {n:.0f} {e:.0f} inside {stop}")
            bad.extend(f"{realm} {name}: no way from the door to {kind} at {n:.0f} {e:.0f}" for kind, n, e in unreachable(solid, here, d, w))
    return bad, len(pieces), total, lights


def unreachable(solid, spots, d, w, grid=20):
    """Flood the floor from the door and return the spots it never comes near."""
    doors = [s for s in spots if s[0] == "door"]
    if not doors:
        return []
    cell = lambda n, e: (round(n / grid), round(e / grid))
    seen, queue = {cell(*doors[0][1:3])}, [cell(*doors[0][1:3])]
    while queue:
        i, j = queue.pop()
        for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if (a, b) not in seen and abs(a * grid) < d / 2 and abs(b * grid) < w / 2 and hit(solid, a * grid, b * grid, 24) is None:
                seen.add((a, b))
                queue.append((a, b))
    return [(kind, n, e) for kind, n, e, *_ in spots
            if not any(hypot(a * grid - n, b * grid - e) < 45 for a, b in seen)]


if __name__ == "__main__":
    wanted = sys.argv[1:] or REALMS + EAST
    names = [name for name in wanted if name in REALMS]
    east = [name for name in wanted if name in EAST]
    assert len(names) + len(east) == len(wanted), "no such realm"
    failed = bool(east) and subprocess.run([sys.executable, root.parents[2] / "Art/World/check_east.py", *east]).returncode != 0
    for realm in names:
        bad, count, total, lights = check(realm)
        failed |= bool(bad)
        print(f"{realm}: {'ok' if not bad else str(len(bad)) + ' problems'}, {count} pieces, {total} triangles, {lights} lights")
        for text in bad:
            print("  " + text)
    sys.exit(failed)
