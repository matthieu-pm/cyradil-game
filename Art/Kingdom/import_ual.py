"""Sample selected in-place Quaternius GLB tracks into a portable motion library."""

import gzip
import json
from pathlib import Path
import sys
import tempfile
import zipfile

import bpy
from mathutils import Matrix

actions = {
    1: [
        'Idle_Loop',
        'Idle_Talking_Loop',
        'Idle_Torch_Loop',
        'Sword_Idle',
        'Sprint_Loop',
        'Jog_Fwd_Loop',
        'Hit_Chest',
        'Hit_Head',
        'Death01',
        'Sword_Attack',
        'Spell_Simple_Enter',
        'Spell_Simple_Shoot',
        'Spell_Simple_Exit',
        'Pistol_Shoot',
        'Punch_Jab',
        'Dance_Loop',
    ],
    2: ['Consume', 'TreeChopping_Loop', 'Sword_Regular_A', 'Sword_Regular_A_Rec', 'Idle_No_Loop'],
}
mirror = {
    'TreeChopping_Loop',
    'Sword_Attack',
    'Sword_Idle',
    'Sword_Regular_A',
    'Sword_Regular_A_Rec',
    'Pistol_Shoot',
}


def sample(rig, mirrored):
    bones = rig.pose.bones
    reflect = Matrix.Diagonal((-1 if mirrored else 1, 1, 1))

    def point(bone):
        return reflect @ bones[bone].head * 100

    def rotation(bone):
        b = bones[bone]
        return reflect @ (b.matrix.to_3x3() @ b.bone.matrix_local.to_3x3().inverted()) @ reflect

    def values(v):
        return [round(x, 6) for x in v]

    mid = (point('thigh_l') + point('thigh_r')) * 0.5
    clearance = min(
        point(bone + side).z - offset
        for side in ('_l', '_r')
        for bone, offset in [('foot', 10.4), ('ball', 1.5), ('ball_leaf', 1.5)]
    )
    frame = {'root': values((mid.x, mid.y - 4, max(0, clearance)))}
    rotations = {'hip': rotation('pelvis'), 'chest': rotation('spine_02'), 'head': rotation('Head')}
    for i, side in enumerate(('l', 'r') if mirrored else ('r', 'l')):
        suffix = '_' + side
        for key, bone in [
            ('leg', 'thigh'),
            ('shin', 'calf'),
            ('foot', 'foot'),
            ('arm', 'upperarm'),
            ('hand', 'lowerarm'),
        ]:
            rotations[key + str(i)] = rotation(bone + suffix)
        if i == 1:
            edge = point('index_01' + suffix) - point('pinky_01' + suffix)
            frame['grip'] = values(edge.normalized())
    frame.update({k: values(m.to_quaternion()) for k, m in rotations.items()})
    return frame


def extract(paths):
    result = {}
    for volume, names in actions.items():
        filename = f'UAL{volume}_Standard.glb'
        with tempfile.TemporaryDirectory() as work:
            for path in paths:
                with zipfile.ZipFile(path) as archive:
                    match = next(
                        (n for n in archive.namelist() if n.endswith('/Unreal-Godot/' + filename)), None
                    )
                    if match:
                        glb = Path(work) / filename
                        glb.write_bytes(archive.read(match))
                        break
            else:
                raise ValueError(f'Missing {filename} in supplied archives')
            bpy.ops.wm.read_factory_settings(use_empty=True)
            scene = bpy.context.scene
            scene.render.fps = 30
            bpy.ops.import_scene.gltf(filepath=str(glb))
            rig = next(o for o in scene.objects if o.type == 'ARMATURE')
            anim = rig.animation_data
            anim.use_nla = False
            for name in names:
                action = bpy.data.actions[name]
                anim.action = action
                anim.action_slot = action.slots[0]
                frames = []
                start, end = map(int, action.frame_range)
                for frame in range(start, end + 1):
                    scene.frame_set(frame)
                    frames.append(sample(rig, name in mirror))
                result[name] = {'volume': volume, 'frames': frames}
    return result


if __name__ == '__main__':
    data = extract(sys.argv[sys.argv.index('--') + 1 :])
    payload = json.dumps(data, separators=(',', ':')).encode()
    Path(__file__).with_name('ual.json.gz').write_bytes(gzip.compress(payload, mtime=0))
    print(len(data), 'library actions sampled')
