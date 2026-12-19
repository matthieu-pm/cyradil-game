import math
import struct
from pathlib import Path

folder = Path(__file__).resolve().parents[1] / 'Content/Voxels/Kingdom'
categories = {}
for row in (folder / 'catalog.txt').read_text().splitlines():
    if row.startswith('['):
        group = categories[row] = []
    else:
        group.append(row)
assert list(map(len, categories.values())) == [75, 18, 16, 24, 32, 22, 8, 12, 12, 13, 8, 8, 17, 4, 14]
entries = {name for group in categories.values() for name in group}
assert len(entries) == 283
meshes = set()
actors = set()
clips = 0


def check_ground(name, parts, data, counts):
    points = []
    for part in parts:
        raw = (folder / (part + '.vxm')).read_bytes()
        points.append({tri[k : k + 3] for tri in struct.iter_unpack('<9f4B', raw[4:]) for k in (0, 3, 6)})
    poses = struct.iter_unpack('<10f', data)
    for clip, count in enumerate(counts):
        contacts = set()
        for frame in range(count):
            ground = math.inf
            feet = math.inf
            for part, vertices in zip(parts, points):
                _, _, z, i, j, k, w, sx, sy, sz = next(poses)
                dx, dy, dz = (
                    2 * (i * k - j * w) * sx,
                    2 * (j * k + w * i) * sy,
                    (1 - 2 * (i * i + j * j)) * sz,
                )
                low = z + min(x * dx + y * dy + h * dz for x, y, h in vertices)
                ground = min(ground, low)
                if '.Foot' in part:
                    feet = min(feet, low)
                    if low < 0.01:
                        contacts.add(part)
            if clip != 4:
                assert abs(feet - ground) < 0.01, (name, clip, frame, 'supported by clothing or gear')
            assert ground >= -0.01, (name, clip, frame, ground)
            if clip != 1:
                assert ground < 0.01, (name, clip, frame, ground)
        if clip == 1:
            assert len(contacts) == 2, (name, 'both feet must make contact during Run')


for name in sorted(entries):
    if not name.startswith(('Char', 'Npc')):
        meshes.add(name)
        continue
    actors.add(name)
    header, *parts = (folder / (name + '.txt')).read_text().splitlines()
    fps, *counts = map(int, header.split())
    assert fps == 30 and counts == [97, 21, 37, 25, 53]
    assert len(set(parts)) == len(parts) >= 5
    assert all(p.startswith(name + '.') for p in parts)
    meshes.update(parts)
    data = (folder / (name + '.poses')).read_bytes()
    stride = len(parts) * 40
    assert len(data) == sum(counts) * stride
    check_ground(name, parts, data, counts)
    start = 0
    for i, count in enumerate(counts):
        frames = [data[j * stride : (j + 1) * stride] for j in range(start, start + count)]
        assert len(set(frames)) > count * 0.4, (name, i)
        if i != 4:
            for a, b in zip(struct.iter_unpack('<10f', frames[0]), struct.iter_unpack('<10f', frames[-1])):
                assert math.dist(a[:3], b[:3]) < 0.002 and math.dist(a[7:], b[7:]) < 0.001, (name, i)
                assert abs(sum(x * y for x, y in zip(a[3:7], b[3:7]))) > 0.99999, (name, i)
        start += count
        clips += 1
    for pose in struct.iter_unpack('<10f', data):
        assert all(map(math.isfinite, pose)) and min(pose[7:]) > 0
        assert abs(math.hypot(*pose[3:7]) - 1) < 1e-5
assert len(actors) == 14 and clips == 70
assert {p.stem for p in folder.glob('*.txt')} == actors | {'catalog'}
assert {p.stem for p in folder.glob('*.poses')} == actors
assert {p.stem for p in folder.glob('*.vxm')} == meshes
triangles = 0
for name in sorted(meshes):
    data = (folder / (name + '.vxm')).read_bytes()
    assert data[:4] == b'VXM2' and len(data) > 4, name
    floor = math.inf
    for face in struct.iter_unpack('<9f4B', data[4:]):
        assert all(map(math.isfinite, face)) and face[-1] == 255, name
        a, b, c = face[:3], face[3:6], face[6:9]
        u = [x - y for x, y in zip(b, a)]
        v = [x - y for x, y in zip(c, a)]
        assert any(abs(u[i] * v[i - 1] - u[i - 1] * v[i]) > 1e-7 for i in range(3)), name
        floor = min(floor, a[2], b[2], c[2])
        triangles += 1
    if name in entries:
        assert abs(floor) < 0.001, name
print(f'{len(entries)} exhibits, {len(meshes)} meshes, {triangles} triangles, {clips} clips passed')
