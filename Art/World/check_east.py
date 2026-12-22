"""Check the eastern kits on disk: every piece and row, meshes, reachable doors and clear spots.

python3 Art/World/check_east.py [Realm ...]
"""

import struct
import sys
from collections import defaultdict, deque
from math import isfinite
from pathlib import Path

root = Path(__file__).resolve().parents[2] / "Content/Voxels/World"
sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit_east import NAMES

ENTERED = [n for n in NAMES if n.startswith(("House", "Shop")) or n in ("Inn", "Hall", "Court")]
ROOMS = {
    "RoomHouse": {"door", "table", "bed", "chest", "guest"},
    "RoomShop": {"door", "keeper", "guest"},
    "RoomInn": {"door", "keeper", "guest", "table", "bed"},
    "RoomHall": {"door", "keeper", "guest", "board", "table", "chest", "envoy", "master"},
    "RoomCourt": {"door", "envoy", "master", "guest", "bench"},
}
KINDS = {"door", "keeper", "guest", "board", "table", "bed", "bench", "chest", "envoy", "master"}
BODY = 34
faults = []


def mesh(path):
    raw = path.read_bytes()
    assert raw[:4] == b"VXM2" and len(raw) > 4 and (len(raw) - 4) % 480 == 0, path
    low, high = [1e9] * 3, [-1e9] * 3
    for face in struct.iter_unpack("<9f4B", raw[4:]):
        assert all(map(isfinite, face[:9])), path
        for i in range(9):
            low[i % 3] = min(low[i % 3], face[i])
            high[i % 3] = max(high[i % 3], face[i])
    return (len(raw) - 4) // 480, low, high


def blocked(boxes, n, e, body=BODY):
    return any(abs(n - a) < c + body and abs(e - b) < d + body and z - h < 150 and z + h > 45 for a, b, z, c, d, h in boxes)


def flood(boxes, start, reach):
    """Every 20 cm cell a person can walk to from a point."""
    step = 20
    seen = {(round(start[0] / step), round(start[1] / step))}
    line = deque(seen)
    while line:
        n, e = line.popleft()
        for p, q in ((n + 1, e), (n - 1, e), (n, e + 1), (n, e - 1)):
            if (p, q) not in seen and abs(p * step) < reach and abs(q * step) < reach and not blocked(boxes, p * step, q * step):
                seen.add((p, q))
                line.append((p, q))
    return {(p * step, q * step) for p, q in seen}


def check(realm):
    def fault(*what):
        faults.append((realm, *what))

    folder = root / realm
    pieces, boxes, lights, spots = {}, defaultdict(list), defaultdict(list), defaultdict(list)
    for row in (folder / "kit.txt").read_text().splitlines():
        kind, name, *rest = row.split()
        if name not in NAMES:
            fault("unknown piece", row)
        if kind == "piece":
            if name in pieces or len(rest) != 5:
                fault("bad row", row)
            pieces[name] = tuple(map(float, rest))
        elif kind == "box":
            boxes[name].append(tuple(map(float, rest)))
            if len(rest) != 6 or min(boxes[name][-1][3:]) <= 0:
                fault("bad row", row)
        elif kind == "light":
            lights[name].append(rest)
            if len(rest) != 4 or len(rest[3]) != 6 or int(rest[3], 16) < 0:
                fault("bad row", row)
        elif kind == "spot":
            spots[name].append((rest[0], *map(float, rest[1:])))
            if len(rest) != 5 or rest[0] not in KINDS:
                fault("bad row", row)
        else:
            fault("bad row", row)
    if set(pieces) != set(NAMES):
        fault("missing rows", set(NAMES) - set(pieces))
    files = {p.stem for p in folder.glob("*.vxm")}
    if {f for f in files if not f.endswith("Glow")} != set(NAMES) or not {f[:-4] for f in files if f.endswith("Glow")} <= set(NAMES):
        fault("wrong files", files ^ set(NAMES))
    total = 0
    for name in NAMES:
        count, low, high = mesh(folder / f"{name}.vxm")
        if name + "Glow" in files:
            mesh(folder / f"{name}Glow.vxm")
        total += count
        depth, width, height, north, east = pieces[name]
        if abs(high[2] - height) > 12:
            fault(name, "height", height, high[2])
        if name.startswith("House") and count > 950:
            fault(name, "too many boxes", count)
        if name in ("Hall", "Court", "Landmark", "Inn") and count > 2900:
            fault(name, "too many boxes", count)
        # Awnings, eaves and steps may stand out past the footprint, but not far.
        if not name.startswith("Room") and max(high[0] - depth / 2, -low[0] - depth / 2, high[1] - width / 2, -low[1] - width / 2) > 330:
            fault(name, "spreads past its footprint", [round(v) for v in low + high], depth, width)
        if not boxes[name]:
            fault(name, "no collision")
    for name in ENTERED:
        depth, width, _, north, east = pieces[name]
        # Stand just outside the threshold and walk to open ground in the south.
        start = next(((north - out, east) for out in (45, 60, 80, 100) if not blocked(boxes[name], north - out, east)), None)
        if start is None:
            fault(name, "door blocked", north, east)
            continue
        reach = max(depth, width) / 2 + 260
        if min(n for n, _ in flood(boxes[name], start, reach)) > -depth / 2 - 150:
            fault(name, "door shut in")
    for name, need in ROOMS.items():
        have = {s[0] for s in spots[name]}
        if not need <= have:
            fault(name, "missing spots", need - have)
        door = next(s for s in spots[name] if s[0] == "door")
        floor = flood(boxes[name], door[1:3], max(pieces[name][:2]))
        for kind, n, e, z, yaw in spots[name]:
            if blocked(boxes[name], n, e, 22):
                fault(name, kind, "inside a box", n, e)
            elif not any(abs(n - p) < 46 and abs(e - q) < 46 for p, q in floor):
                fault(name, kind, "out of reach", n, e)
        if not lights[name]:
            fault(name, "no light")
    n, e, z, hn, he, hz = max(boxes["Dock"], key=lambda b: b[3] * b[4])
    if (hn, he, z + hz) != (400, 200, 120):
        fault("Dock deck", hn, he, z + hz)
    n, e, z, hn, he, hz = max(boxes["Bridge"], key=lambda b: b[3] * b[4])
    if (hn, he, z + hz) != (250, 500, 0):
        fault("Bridge deck", hn, he, z + hz)
    if any(blocked(boxes["Gate"], y, x, 0) for x in range(-200, 201, 20) for y in range(-600, 601, 40)):
        fault("Gate is not open")
    print(f"{realm}: {total} boxes, {sum(map(len, boxes.values()))} collision boxes, {sum(map(len, lights.values()))} lights, "
          f"{sum(map(len, spots.values()))} spots, {sum(p.stat().st_size for p in folder.iterdir()) / 1e6:.1f} MB")


for realm in sys.argv[1:] or ("Ur", "Kai", "Amat", "Nai", "Sula", "Keld"):
    check(realm)
for row in faults:
    print("FAULT", *row)
sys.exit(bool(faults))
