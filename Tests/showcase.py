"""Run in Blender to verify the rig files against the viewer's clip tables."""

from pathlib import Path
import struct
import sys

import bpy
import numpy as np

root = Path(__file__).resolve().parents[1]
content = root / 'Content/Voxels'
heirs = {}
with (content / 'Heir/motion.bin').open('rb') as f:
    magic, count, parts, fps = struct.unpack('<4s3i16x', f.read(32))
    assert magic == b'HMO1' and fps == 30
    for _ in range(count):
        name, length = struct.unpack('<32si12x', f.read(48))
        heirs[name.rstrip(b'\0').decode()] = length
        f.seek(length * (parts * 4 + 3) * 4, 1)


def check_portrait(body, female):
    head = body.vertex_groups['Head'].index
    chin = 124 if female else 135
    # The upper neck blends into the torso behind the jaw.
    portrait = [
        v
        for v in body.data.vertices
        if v.co.y < 17 and (v.co.z > chin + 4 or (v.co.z > chin and (v.co.y < -6 or abs(v.co.x) > 10)))
    ]
    assert len(portrait) > 18000, body.name
    assert all(any(g.group == head and g.weight > 0.9999 for g in v.groups) for v in portrait), body.name
    if female:
        pony = body.vertex_groups['Ponytail'].index
        assert any(any(g.group == pony and g.weight > 0.9 for g in v.groups) for v in body.data.vertices)


for name in ['Adventurer', 'AdventurerFemale', 'Rimeclaw', 'Hydra']:
    bpy.ops.wm.open_mainfile(filepath=str(root / 'Art/Showcase' / f'{name}.blend'))
    scene = bpy.context.scene
    body = bpy.data.objects[name]
    rig = body.parent
    assert rig.type == 'ARMATURE' and body.find_armature() == rig
    assert bpy.data.images['Color'].packed_file
    if name.startswith('Adventurer'):
        assert len(body.data.polygons) <= 360000
        check_portrait(body, name.endswith('Female'))
    else:
        assert len(body.data.polygons) <= 110000
    assert all(abs(sum(g.weight for g in v.groups) - 1) < 0.001 for v in body.data.vertices)
    assert scene.render.fps == 30
    table = (content / 'Showcase' / f'{name}.txt').read_text().splitlines()
    markers = sorted(scene.timeline_markers, key=lambda m: m.frame)
    assert table == [f'{m.name} {m.frame - 1}' for m in markers]
    expected = (
        heirs if name.startswith('Adventurer') else dict.fromkeys(['Idle', 'Walk', 'Attack', 'Hit', 'Death'])
    )
    assert [m.name for m in markers] == list(expected)
    points = np.empty(3 * len(body.data.vertices), np.float32)
    for marker, end in zip(markers, [m.frame - 1 for m in markers[1:]] + [scene.frame_end]):
        if expected[marker.name]:
            assert end - marker.frame + 1 == expected[marker.name]
        movement = 0
        for frame in range(marker.frame, end + 1):
            scene.frame_set(frame)
            body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices.foreach_get('co', points)
            assert np.isfinite(points).all() and abs(points[2::3].min()) < 0.002, (
                name,
                marker.name,
                frame,
                points[2::3].min(),
            )
            if frame == marker.frame:
                first = points.copy()
            movement = max(movement, np.max(np.abs(points - first)))
        assert movement > 0.005, (name, marker.name)
    print(name, len(markers), 'clips checked')


rows = [line.split() for line in (content / 'Showcase/Travelers.txt').read_text().splitlines()]
assert len(rows) == 10 and all(len(row) == 3 for row in rows)
assert len({role for role, _, _ in rows}) == 10
assert len({name for row in rows for name in row[1:]}) == 20
for field, base in enumerate(('Adventurer', 'AdventurerFemale'), 1):
    for page in (1, 2):
        path = root / 'Art/Showcase/Travelers' / f'{base}{page}.blend'
        bpy.ops.wm.open_mainfile(filepath=str(path))
        scene = bpy.context.scene
        assert scene.render.fps == 30 and bpy.data.images['Color'].packed_file
        markers = sorted(scene.timeline_markers, key=lambda m: m.frame)
        assert [m.name for m in markers] == list(heirs)
        rig = bpy.data.objects['Armature']
        names = {row[field] for row in rows[(page - 1) * 5 : page * 5]}
        assert {obj.name for obj in rig.children} == names
        samples = {}
        for body in rig.children:
            body.hide_set(False)
            assert body.find_armature() == rig
            assert len(body.data.materials) == 1 and body.data.uv_layers.active
            assert body.data.color_attributes['Color'].domain == 'POINT'
            assert len(body.data.polygons) <= 205000
            assert all(abs(sum(g.weight for g in v.groups) - 1) < 0.001 for v in body.data.vertices)
            check_portrait(body, field == 2)
            rest = np.empty(3 * len(body.data.vertices), np.float32)
            body.data.vertices.foreach_get('co', rest)
            rest = rest.reshape(-1, 3)
            pick = np.flatnonzero((rest[:, 2] > (130 if field == 2 else 136)) & (rest[:, 1] < -7))[::16]
            samples[body.name] = pick, rest[pick]
        for marker in markers:
            duration = heirs[marker.name]
            frames = (
                range(duration) if marker.name == 'Death' or '--all-frames' in sys.argv else [duration // 2]
            )
            for offset in frames:
                scene.frame_set(marker.frame + offset)
                depsgraph = bpy.context.evaluated_depsgraph_get()
                head = np.array(
                    rig.pose.bones['Head'].matrix @ rig.data.bones['Head'].matrix_local.inverted()
                )
                for body in rig.children:
                    points = np.empty(3 * len(body.data.vertices), np.float32)
                    body.evaluated_get(depsgraph).data.vertices.foreach_get('co', points)
                    assert np.isfinite(points).all() and abs(points[2::3].min()) < 4, (
                        body.name,
                        marker.name,
                        offset,
                        points[2::3].min(),
                    )
                    pick, rest = samples[body.name]
                    expected = rest @ head[:3, :3].T + head[:3, 3]
                    assert np.max(np.abs(points.reshape(-1, 3)[pick] - expected)) < 0.001, (
                        body.name,
                        marker.name,
                    )
        print(path.name, len(names), 'travelers checked across', len(markers), 'motions', flush=True)
