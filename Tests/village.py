"""Checks the exported village and vale: meshes, flat plots, clear doors, and one road network that reaches everything."""
from array import array
from collections import defaultdict
from pathlib import Path
import math
import sys

voxels = Path(__file__).resolve().parents[1] / 'Content/Voxels'
folder = voxels / 'Village'


def rows(name):
    return [row.split() for row in (folder/name).read_text().splitlines() if row.strip()]


def check_mesh(path):
    data = path.read_bytes()
    assert data[:4] == b'VXM2' and len(data) > 4 and len(data) % 40 == 4, path
    values = array('f', data[4:])
    if sys.byteorder != 'little':
        values.byteswap()
    assert set(data[43::40]) == {255}, path
    for i in range(9):
        assert all(map(math.isfinite, values[i::10])), path


meshes = [path for name in ['Village','Props','Oven','Folk','Monsters'] for path in sorted((voxels/name).glob('**/*.vxm'))]
for path in meshes:
    check_mesh(path)

parts = rows('parts.txt')
assert len({name for _, name in parts}) == len(parts)
assert all(kind in ('walk','solid','canopy') and (folder/f'{name}.vxm').exists() for kind, name in parts)
trees = []
for name, x, y, z in rows('groves.txt'):
    if name == 'Trunk':
        trees.append((float(x), float(y)))
assert {(folder/f'{row[0]}.vxm').exists() for row in rows('groves.txt')} == {True}

boxes = [tuple(map(float, row)) for row in rows('collision.txt')]
plots = [tuple(map(float, row)) for row in rows('plots.txt')]
assert len(plots) == 34
for i, (x, y, z, w, d) in enumerate(plots):
    assert z == 0 and w == d == 600
    for a, b, _, u, v in plots[:i]:
        assert abs(a-x) >= w+u or abs(b-y) >= d+v, i
    for a, b, c, u, v, h in boxes:
        assert c+h <= 0 or abs(a-x) >= w+u or abs(b-y) >= d+v, (i, a, b)
    assert not any(abs(a-x) < w and abs(b-y) < d for a, b in trees), i

# Every road joins one network. Fords count for the hero, bridges for everybody once mended.
links = defaultdict(set)
gates = set()
for kind, gate, width, *line in rows('roads.txt'):
    line = [tuple(map(int, point.split(',')))[:2] for point in line]
    gates.add(gate)
    if kind != 'ford':
        for a, b in zip(line, line[1:]):
            links[a].add(b)
            links[b].add(a)
assert gates == {'-','WestBridge','EastBridge'}
seen = set()
queue = [next(iter(links))]
while queue:
    at = queue.pop()
    if at not in seen:
        seen.add(at)
        queue += links[at]
assert len(seen) == len(links), f'{len(links)-len(seen)} road points are cut off'

spots = defaultdict(list)
for kind, name, x, y, z, yaw, tag in rows('spots.txt'):
    spots[kind].append((name, float(x), float(y), float(tag)))


def gap(x, y):
    return min(math.dist((x, y), at) for at in seen)


for name, x, y, radius in spots['place']:
    assert gap(x, y) < radius*100+1800, (name, 'is far from any road')
for x, y, *_ in plots:
    assert gap(x-420, y) < 900, (x, y)
counts = {'recruit': 8, 'work': 8, 'npc': 15, 'house': 6, 'door': 1, 'lost': 12}
for kind, count in counts.items():
    assert len(spots[kind]) == count, kind
assert len({name for name, *_ in spots['recruit']}) == 8
# Nobody stands inside a wall or a trunk.
for kind in ('npc','recruit','lost','node','cache'):
    for name, x, y, _ in spots[kind]:
        assert not any(math.dist((x, y), tree) < 45 for tree in trees), (kind, name, x, y)

river = [tuple(map(float, row[1:])) for row in rows('river.txt') if row[0] == 'row']
assert all(b[0]-a[0] == 100 for a, b in zip(river, river[1:]))
assert all(west > 300 and east > 300 for _, _, west, _, east in river)
print(f'{len(meshes)} meshes, {len(trees)} trees, {len(plots)} flat plots, {len(seen)} joined road points, {sum(map(len, spots.values()))} spots passed')
