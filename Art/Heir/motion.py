"""Bakes Universal Animation Library clips onto the heir's rigid voxel parts.

Run from the repository root:
    blender -b --factory-startup --python-exit-code 1 -P Art/Heir/motion.py

Writes Content/Voxels/Heir/motion.bin. Pass -- --analyze to print hand speed
peaks for every clip instead, which is how attack contact times were chosen.
"""
import math
import struct
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Quaternion, Vector

here = Path(__file__).resolve().parent
root = here.parents[1]
library = here / 'Library'
output = root / 'Content/Voxels/Heir/motion.bin'
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
FPS = 30

# Blender (forward -Y, character right -X) to the game model frame (forward -X, weapon hand +Y).
P = Matrix(((0, 1, 0), (-1, 0, 0), (0, 0, 1)))
HIP = 101
THIGH, SHIN = 48, 42

# Side 0 is the library's left side (-Y in game), side 1 its right side (the weapon hand).
PARTS = ['Hips', 'Torso', 'Head']
for s in (0, 1):
    PARTS += [f'Arm{s}', f'Forearm{s}', f'Hand{s}']
for s in (0, 1):
    PARTS += [f'Thigh{s}', f'Shin{s}', f'Foot{s}']

BONE = {'Hips': 'pelvis', 'Torso': 'spine_03', 'Head': 'Head'}
PARENT = {'Torso': 'Hips', 'Head': 'Torso'}
# Part: (bone, child bone, game rest direction). Rotates the library's rest
# segment onto the voxel segment so a T-pose maps to arms hanging at the sides.
ALIGN = {'Torso': ('spine_01', 'neck_01', (0, 0, 1))}
for s in (0, 1):
    y, l = (1 if s else -1), 'lr'[s]
    BONE.update({f'Arm{s}': f'upperarm_{l}', f'Forearm{s}': f'lowerarm_{l}', f'Hand{s}': f'hand_{l}',
                 f'Thigh{s}': f'thigh_{l}', f'Shin{s}': f'calf_{l}', f'Foot{s}': f'foot_{l}'})
    PARENT.update({f'Arm{s}': 'Torso', f'Forearm{s}': f'Arm{s}', f'Hand{s}': f'Forearm{s}',
                   f'Thigh{s}': 'Hips', f'Shin{s}': f'Thigh{s}', f'Foot{s}': f'Shin{s}'})
    ALIGN.update({f'Arm{s}': (f'upperarm_{l}', f'lowerarm_{l}', (-2, 5 * y, -29)),
                  f'Forearm{s}': (f'lowerarm_{l}', f'hand_{l}', (-7, 7 * y, -22)),
                  f'Hand{s}': (f'hand_{l}', f'middle_01_{l}', (-7, 7 * y, -22)),
                  f'Thigh{s}': (f'thigh_{l}', f'calf_{l}', (0, 0, -1)),
                  f'Shin{s}': (f'calf_{l}', f'foot_{l}', (0, 0, -1))})
# Left children inherit the mirrored scale of the left sleeve and thigh, so the
# game reads their rotations through that mirror.
MIRRORED = {'Forearm0', 'Hand0', 'Shin0', 'Foot0'}
EXTRA = ['spine_01', 'neck_01', 'index_01_r', 'pinky_01_r', 'middle_01_l', 'middle_01_r', 'thigh_l', 'calf_l', 'foot_l', 'hand_l', 'hand_r']

# Game clip name: (source action, mode, start s, contact s, end s, mirror).
# Modes: loop (in place, phase-aligned), ground (pin lowest sole each frame),
# once (play once, grounded on the first frame).
CLIPS = {
    'Idle': ('Idle_Loop', 'loop'),
    'Walk': ('Walk_Loop', 'loop'),
    'Jog': ('Jog_Fwd_Loop', 'loop'),
    'Sprint': ('Sprint_Loop', 'loop'),
    'Talk': ('Idle_Talking_Loop', 'loop'),
    'Listen': ('Idle_FoldArms_Loop', 'loop'),
    'Nod': ('Yes', 'ground'),
    'SwordReady': ('Sword_Idle', 'loop'),
    'SpellReady': ('Spell_Simple_Idle_Loop', 'loop'),
    'HitChest': ('Hit_Chest', 'ground'),
    'HitHead': ('Hit_Head', 'ground'),
    'Death': ('Death01', 'once'),
    'Harvest': ('Farm_Harvest', 'ground'),
    'Plant': ('Farm_PlantSeed', 'ground'),
    'Water': ('Farm_Watering', 'ground'),
    'Draw': ('Interact', 'ground'),
    'Hammer': ('TreeChopping_Loop', 'ground'),
    'Kneel': ('Fixing_Kneeling', 'ground'),
}
# Attacks: game clip name: (source action, start s, contact s, end s).
# Every strike uses the library's right hand, which holds the weapon. Contact is
# where that hand crosses in front of the pelvis, so the blow lands on the target.
# Punch_Jab and Spell_Simple_Shoot strike with the left hand and are left out.
ATTACKS = {
    # Longsword
    'Sword0': ('Sword_Regular_A', 0.0, 0.24, 0.36),
    'Sword1': ('Sword_Regular_B', 0.1, 0.24, 0.53),
    'Sword2': ('Sword_Attack', 0.1, 0.41, 0.9),
    'Sword3': ('Sword_Heavy_Combo', 0.1, 0.46, 0.55),
    'Sword4': ('Sword_Regular_C', 0.55, 0.66, 1.0),
    # Dirk
    'Dirk0': ('Punch_Cross', 0.0, 0.25, 0.7),
    'Dirk1': ('Melee_Hook', 0.05, 0.26, 0.47),
    'Dirk2': ('Zombie_Scratch', 0.3, 0.61, 1.1),
    'Dirk3': ('Sword_Regular_B', 0.1, 0.24, 0.53),
    'Dirk4': ('Sword_Regular_A', 0.0, 0.24, 0.36),
    # Staff and scepter
    'Spell0': ('OverhandThrow', 0.0, 0.35, 0.8),
    'Spell1': ('Sword_Attack', 0.1, 0.41, 0.9),
    'Spell2': ('Punch_Cross', 0.0, 0.25, 0.7),
    'Spell3': ('Sword_Regular_B', 0.1, 0.24, 0.53),
    'Spell4': ('Melee_Hook', 0.05, 0.26, 0.47),
}


def load():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = FPS
    actions, rigs = {}, []
    for name in ('UAL1_Standard.glb', 'UAL2_Standard.glb'):
        before = set(bpy.data.actions)
        bpy.ops.import_scene.gltf(filepath=str(library / name))
        rig = next(o for o in bpy.context.scene.objects if o.type == 'ARMATURE' and o not in [r for r, _ in rigs])
        rigs.append((rig, name))
        for action in set(bpy.data.actions) - before:
            actions.setdefault(action.name.split('.')[0], (rig, action))
    return scene, actions


def sample(scene, rig, action, frame):
    data = rig.animation_data
    if data.action != action:
        data.action = action
        if hasattr(data, 'action_slot') and action.slots:
            data.action_slot = action.slots[0]
    scene.frame_set(int(math.floor(frame)), subframe=frame - math.floor(frame))
    pose = {}
    for name in set(BONE.values()) | EXTRA_BONES:
        m = rig.matrix_world @ rig.pose.bones[name].matrix
        pose[name] = ((P @ m.to_3x3().normalized() @ P.transposed()).to_quaternion(), P @ m.translation * 100)
    return pose


EXTRA_BONES = set(EXTRA) | {a for a, b, _ in ALIGN.values()} | {b for a, b, _ in ALIGN.values()}


class Retarget:
    def __init__(self, ref):
        self.ref = ref
        self.scale = HIP / ref['thigh_l'][1].z
        self.align = {}
        for part, (a, b, rest) in ALIGN.items():
            d = (ref[b][1] - ref[a][1]).normalized()
            self.align[part] = d.rotation_difference(Vector(rest).normalized())
        # Blade direction and flat normal in the right hand's rest frame.
        hand = self.world(ref)['Hand1']
        grip = (ref['index_01_r'][1] - ref['pinky_01_r'][1]).normalized()
        knuckle = (ref['middle_01_r'][1] - ref['hand_r'][1]).normalized()
        blade = hand.inverted() @ grip
        edge = hand.inverted() @ knuckle
        flat = edge.cross(blade).normalized()
        edge = blade.cross(flat).normalized()
        self.grip = Matrix((flat, edge, blade)).transposed().to_quaternion()

    def world(self, pose):
        out = {}
        for part in PARTS:
            q, _ = pose[BONE[part]]
            q0, _ = self.ref[BONE[part]]
            a = self.align.get(part, Quaternion())
            out[part] = q @ q0.inverted() @ a.inverted()
        return out

    def local(self, pose):
        w = self.world(pose)
        rot = {p: (w[PARENT[p]].inverted() @ w[p] if p in PARENT else w[p]).normalized() for p in PARTS}
        shift = (pose['pelvis'][1] - self.ref['pelvis'][1]) * self.scale
        return rot, shift


def soles(rot, shift):
    """Heel and toe of both boots in the model frame, in true (unmirrored) space."""
    hips = rot['Hips']
    pelvis = Vector((0, 0, HIP)) + shift
    points = []
    for s in (0, 1):
        y = 1 if s else -1
        thigh = hips @ rot[f'Thigh{s}']
        knee = pelvis + hips @ Vector((0, 11 * y, 0)) + thigh @ Vector((0, 0, -THIGH))
        shin = thigh @ rot[f'Shin{s}']
        ankle = knee + shin @ Vector((0, 0, -SHIN))
        foot = shin @ rot[f'Foot{s}']
        points.append([ankle + foot @ Vector((4, 7 * y, -11)), ankle + foot @ Vector((-13, 7 * y, -11)), ankle])
    return points


def bake(scene, actions, rt, source, start=0.0, end=None, loop=False):
    rig, action = actions[source]
    first, last = action.frame_range
    end = (last - first) / FPS if end is None else end
    count = max(1, round((end - start) * FPS))
    frames = [rt.local(sample(scene, rig, action, first + start * FPS + i * (end - start) * FPS / count))
              for i in range(count + 1)]
    return frames


def ground(frames, mode):
    lows = [min(p.z for side in soles(r, t) for p in side[:2]) for r, t in frames]
    if mode in ('ground', 'attack'):
        for (r, t), low in zip(frames, lows):
            t.z -= low
    elif mode == 'loop':
        low = sum(lows) / len(lows) if max(lows) - min(lows) < 6 else min(lows)
        for r, t in frames:
            t.z -= low
    else:
        for r, t in frames:
            t.z -= lows[0]


def stride(frames):
    """Ground speed implied by the planted boot, in cm/s, and the left-foot-forward frame."""
    total, n = 0.0, 0
    ankles = [[side[2] for side in soles(r, t)] for r, t in frames]
    for i in range(len(frames) - 1):
        lows = [min(p.z for p in side[:2]) for side in soles(*frames[i])]
        s = 0 if lows[0] < lows[1] else 1
        total += ankles[i + 1][s].x - ankles[i][s].x
        n += 1
    forward = min(range(len(frames) - 1), key=lambda i: ankles[i][0].x)
    return max(0.0, total / n * FPS), forward


def analyze(scene, actions, rt):
    for name in sorted(actions):
        rig, action = actions[name]
        first, last = action.frame_range
        prev, speeds = None, []
        for f in range(int(first), int(last) + 1):
            pose = sample(scene, rig, action, f)
            p = pose['hand_r'][1]
            if prev is not None:
                speeds.append(((p - prev).length * FPS, f / FPS))
            prev = p
        top = sorted(speeds, reverse=True)[:3]
        print(f'{name:28} {(last - first) / FPS:5.2f}s  peaks ' +
              '  '.join(f'{t:.2f}s@{v:.0f}' for v, t in sorted(top, key=lambda x: x[1])))


def main():
    scene, actions = load()
    rig, action = actions['A_TPose']
    rt = Retarget(sample(scene, rig, action, action.frame_range[0]))
    if '--analyze' in args:
        analyze(scene, actions, rt)
        return
    clips = []
    for name, (source, mode) in CLIPS.items():
        frames = bake(scene, actions, rt, source)
        ground(frames, mode)
        speed = 0.0
        if mode == 'loop':
            speed, forward = stride(frames)
            if speed > 40:
                frames = frames[forward:-1] + frames[:forward + 1]
            else:
                speed = 0.0
        clips.append((name, frames, speed, -1.0, mode == 'loop'))
    for name, (source, start, contact, end) in ATTACKS.items():
        frames = bake(scene, actions, rt, source, start, end)
        ground(frames, 'attack')
        clips.append((name, frames, 0.0, contact - start, False))
    data = bytearray(struct.pack('<4s3i', b'HMO1', len(clips), len(PARTS), FPS))
    grip = rt.grip
    data += struct.pack('<4f', grip.x, grip.y, grip.z, grip.w)
    for name, frames, speed, contact, loop in clips:
        data += struct.pack('<32si2fi', name.encode(), len(frames), speed, contact, int(loop))
        for rot, shift in frames:
            for part in PARTS:
                q = rot[part]
                if part in MIRRORED:
                    q = Quaternion((q.w, -q.x, q.y, -q.z))
                data += struct.pack('<4f', q.x, q.y, q.z, q.w)
            data += struct.pack('<3f', *shift)
        print(f'{name:12} {len(frames):4} frames  {speed:6.1f} cm/s  contact {contact:5.2f}')
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(data)
    print(f'Wrote {len(clips)} clips, {len(data)} bytes to {output.relative_to(root)}')


main()
