import base64
import json
import math
import struct
from pathlib import Path

from goblins import check_model

root = Path(__file__).resolve().parents[1]
folder = root / 'Content/Voxels/Skeletons'
page = (root / 'Art/Skeletons/Skeletons.html').read_text()
models = json.loads(page.split('const models=', 1)[1].splitlines()[0])
assert [model['name'] for model in models] == ['Rattle', 'Skitter', 'Bastion', 'Veil', 'Regent']
for model in models:
    name = model['name']
    check_model(folder, name)
    raw = (folder / name / 'motion.bin').read_bytes()
    count, *lengths = struct.unpack_from('<6I', raw, 4)
    assert len(model['meshes']) == count
    for i, mesh in enumerate(model['meshes']):
        size = (folder / name / f'{name}_{i:02}.vxm').stat().st_size
        assert len(base64.b64decode(mesh)) == (size-4)//40*21
    assert len(model['motions']) == len(lengths)
    transforms = struct.iter_unpack('<7f', raw[28:])
    for motion, length in zip(model['motions'], lengths):
        matrices = base64.b64decode(motion)
        assert len(matrices) == (length+1)*count*48
        for matrix in struct.iter_unpack('<12f', matrices):
            assert all(map(math.isfinite, matrix))
            y, x, z, b, a, c, w = next(transforms)
            a, b, c = -a, -b, -c
            expected = (1-2*(b*b+c*c), 2*(a*b-c*w), 2*(a*c+b*w), x,
                        2*(a*b+c*w), 1-2*(a*a+c*c), 2*(b*c-a*w), y,
                        2*(a*c-b*w), 2*(b*c+a*w), 1-2*(a*a+b*b), z)
            assert math.dist(expected, matrix) < .001, name
