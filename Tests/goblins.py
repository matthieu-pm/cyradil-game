import math
from pathlib import Path
import struct

folder = Path(__file__).resolve().parents[1] / 'Content/Voxels/Goblins'
names = ['Knuckle', 'Shard', 'Bog', 'Kettle', 'Thorn']
clips = ['Idle', 'Walk', 'Attack', 'Hit', 'Death']


def check_mesh(path):
    data = path.read_bytes()
    assert data[:4] == b'VXM2' and len(data) > 4, path
    for face in struct.iter_unpack('<9f4B', data[4:]):
        assert all(map(math.isfinite, face)) and face[-1] == 255, path
        assert len({face[i:i+3] for i in (0, 3, 6)}) == 3, path


def same_pose(a, b):
    for first, last in zip(a, b):
        if math.dist(first[:3], last[:3]) > .001:
            return False
        dot = sum(x*y for x, y in zip(first[3:], last[3:]))
        if abs(dot) < .99999:
            return False
    return True


def check_model(folder, name):
    root = folder / name
    raw = (root / 'motion.bin').read_bytes()
    magic, count, *lengths = struct.unpack_from('<4s6I', raw)
    assert magic == b'GOB1' and lengths == [60, 30, 36, 18, 45], name
    assert 0 < count == len(list(root.glob('*.vxm'))), name
    for i in range(count):
        check_mesh(root / f'{name}_{i:02}.vxm')
    poses = list(struct.iter_unpack('<7f', raw[28:]))
    assert len(poses) == count * (sum(lengths) + len(clips)), name
    for pose in poses:
        assert all(map(math.isfinite, pose)), name
        assert abs(math.hypot(*pose[3:]) - 1) < .00001, name
    offset = 0
    for clip, length in zip(clips, lengths):
        frames = [poses[i:i+count] for i in range(offset, offset+(length+1)*count, count)]
        assert any(not same_pose(frames[0], f) for f in frames[1:-1]), (name, clip)
        assert same_pose(frames[0], frames[-1]) == (clip != 'Death'), (name, clip)
        offset += (length+1)*count
    print(f'{name} passed with {count} parts and {len(clips)} motions')


if __name__ == '__main__':
    check_mesh(folder / 'Studio.vxm')
    for name in names:
        check_model(folder, name)
