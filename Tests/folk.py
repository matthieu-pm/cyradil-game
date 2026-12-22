"""Checks the people of the eleven realms: every part is there, loads, and fits the joints and the size of a person."""
from array import array
from pathlib import Path
import math
import sys

folder = Path(__file__).resolve().parents[1]/'Content/Voxels/Folk'
realms = 'Vale Rime Osric Toll Enshu Ur Kai Amat Nai Sula Keld'.split()
posts = [f'Folk{i}' for i in range(8)]+['Keeper', 'Host', 'Master', 'Ruler', 'Envoy']
# AHeir::Dress hangs these eight on the heir's joints and mirrors the limbs. The heights are the joints' own.
joints = {'Hips': 101, 'Torso': 101, 'Head': 144, 'Arm': 140, 'Forearm': 111, 'Thigh': 101, 'Shin': 53, 'Foot': 11}
# Lowest and highest each part may reach from the ground.
reach = {'Hips': (75, 115), 'Torso': (48, 160), 'Head': (95, 265), 'Arm': (105, 157), 'Forearm': (78, 120),
         'Thigh': (43, 102), 'Shin': (0, 66), 'Foot': (0, 14)}


def load(path):
    data = path.read_bytes()
    assert data[:4] == b'VXM2' and len(data) > 4 and len(data) % 40 == 4, path
    assert set(data[43::40]) == {255}, path
    values = array('f', data[4:])
    if sys.byteorder != 'little':
        values.byteswap()
    axes = [[v for i in range(axis, 9, 3) for v in values[i::10]] for axis in range(3)]
    assert all(math.isfinite(v) for axis in axes for v in axis), path
    return (len(data)-4)//40, [(min(axis), max(axis)) for axis in axes]


looks, heaviest = set(), (0, '')
total = 0
for realm in realms:
    for post in posts:
        name, triangles, look = realm+post, 0, []
        for part, joint in joints.items():
            path = folder/f'{name}.{part}.vxm'
            assert path.exists(), path
            count, ((north, south), (left, right), (low, high)) = load(path)
            floor, ceiling = reach[part]
            assert floor-.01 <= low+joint and high+joint <= ceiling, (path.name, low+joint, high+joint)
            assert -65 < north and south < 65 and -65 < left and right < 65, (path.name, north, south, left, right)
            if part in ('Hips', 'Torso', 'Head'):
                # Straps, tails and tassels may hang to one side, but the body stays over its joint.
                assert left < -15 and right > 15, path.name
            if part in ('Thigh', 'Shin'):
                # The left leg is this one mirrored. Stout trousers press together, but no cloth may cross over.
                assert left >= -14, (path.name, left)
            triangles += count*(1 if part in ('Hips', 'Torso', 'Head') else 2)
            look.append(path.read_bytes())
        assert 600 < triangles < 2500, (name, triangles)
        total += triangles
        heaviest = max(heaviest, (triangles, name))
        looks.add(tuple(look))
assert len(looks) == len(realms)*len(posts), 'two people look the same'

rows = [row.split(maxsplit=3) for row in (folder/'people.txt').read_text().splitlines()]
assert [(kind, name) for kind, name, *_ in rows] == [('person', realm+post) for realm in realms for post in posts]
for _, name, scale, trade in rows:
    scale = float(scale)
    assert trade and (scale < .8 if name.endswith('Folk7') else .93 < scale < 1.07), name
print(f'Validated {len(looks)} people of {len(realms)} realms, {total//len(looks)} triangles each on average, most {heaviest[0]} for {heaviest[1]}')
