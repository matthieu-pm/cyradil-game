"""Checks the exported Vellmoor scene: meshes, placements, trees, lights, spots and walking routes."""

from pathlib import Path
import math
import struct

root = Path(__file__).resolve().parents[1]
voxels = root / 'Content/Voxels'
folder = voxels / 'Vellmoor'


def mesh(name):
    data = (voxels / (name + '.vxm')).read_bytes()
    assert data[:4] == b'VXM2' and len(data) > 44 and (len(data) - 4) % 40 == 0, name
    for face in struct.iter_unpack('<9f4B', data[4:]):
        assert all(map(math.isfinite, face[:9])), name
    return data


rows = [line.split() for line in (folder / 'map.txt').read_text().splitlines()]
assert len(rows) > 150
for name, north, east, z, yaw, flags in rows:
    mesh(name)
    if 'g' in flags:
        mesh(name + 'Glow')
    assert set(flags) <= set('owg-'), flags
    assert abs(float(north)) < 42000 and abs(float(east)) < 16000, name
houses = sum(name.startswith('Vellmoor/House') for name, *_ in rows)
assert houses >= 70, houses
grounds = sorted(path.stem for path in folder.glob('Ground*.vxm'))
assert len(grounds) == 100
for name in grounds + ['Dressing', 'Water']:
    mesh('Vellmoor/' + name)

trees = [line.split() for line in (folder / 'groves.txt').read_text().splitlines()]
assert len(trees) > 300
for name in {row[0] for row in trees}:
    mesh('Vellmoor/' + name)
assert all(len(row) == 6 and 0.7 < float(row[5]) < 1.4 for row in trees)

lights = [line.split() for line in (folder / 'lights.txt').read_text().splitlines()]
assert len(lights) > 80
for north, east, z, radius, color, strength in lights:
    assert len(color) == 6 and int(color, 16) >= 0 and float(radius) > 0 and float(strength) > 0

boxes = []
for line in (folder / 'collision.txt').read_text().splitlines():
    n, e, z, hn, he, hz = map(float, line.split())
    boxes.append((n - hn, e - he, z - hz, n + hn, e + he, z + hz))

spots, routes = {}, {}
for line in (folder / 'places.txt').read_text().splitlines():
    words = line.split()
    if words[0] == 'spot':
        spots[words[1]] = tuple(map(float, words[2:6]))
    else:
        routes[words[1]] = words[2:]
assert len(spots) > 150 and len(routes) >= 20


def blocked(n, e, z, pad):
    """The first solid box a standing figure at (n, e) with feet at z would touch."""
    for box in boxes:
        # Anything under 45 cm is a step the heir and townsfolk climb.
        if box[0] - pad < n < box[3] + pad and box[1] - pad < e < box[4] + pad and box[2] < z + 150 and box[5] > z + 45:
            return box
    return None


for name, (n, e, z, yaw) in spots.items():
    if name.startswith('sail'):
        continue  # The cutter's course, out on the water.
    assert blocked(n, e, z, 30) is None, (name, blocked(n, e, z, 30))

# Townsfolk walk straight lines between route spots, so no leg may pass through a wall or a house.
for route, path in routes.items():
    assert all(name in spots for name in path), route
    for a, b in zip(path, path[1:]):
        (n0, e0, z0, _), (n1, e1, z1, _) = spots[a], spots[b]
        steps = max(1, int(math.hypot(n1 - n0, e1 - e0) / 25))
        for i in range(steps + 1):
            t = i / steps
            hit = blocked(n0 + (n1 - n0) * t, e0 + (e1 - e0) * t, z0 + (z1 - z0) * t, 25)
            assert hit is None, (route, a, b, round(t, 2), hit)

for door in ('GuildHall', 'Tavern', 'Cathedral', 'Apothecary', 'Armory', 'TradingPost', 'Warehouse'):
    assert f'door.{door}' in spots, door
for room in ('GuildRoom', 'TavernRoom', 'CathedralRoom', 'ApothecaryRoom', 'ArmoryRoom', 'TradingRoom', 'ImporterRoom'):
    assert f'{room}.in' in spots and any(name == f'Vellmoor/{room}' and 'w' in flags for name, *_, flags in rows), room
print(f'vellmoor ok: {len(rows)} placements, {houses} houses, {len(trees)} trees, {len(spots)} spots, {len(routes)} routes')
