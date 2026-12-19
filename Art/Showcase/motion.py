"""Local joint rotations in the model's rest axes."""

import struct
from math import cos, radians, sin, tau

from mathutils import Euler, Matrix, Quaternion, Vector

enemy_frames = {'Idle': 60, 'Walk': 30, 'Attack': 36, 'Hit': 18, 'Death': 48}


def rotate(x=0, y=0, z=0):
    return Euler(tuple(map(radians, (x, y, z)))).to_quaternion()


def heirs(path, bones):
    axes = Matrix(((0, -1, 0), (1, 0, 0), (0, 0, 1)))
    order = ['Hips', 'Torso', 'Head']
    adjust = {}
    for parts in [('Arm', 'Forearm', 'Hand'), ('Thigh', 'Shin', 'Foot')]:
        for side in ('0', '1'):
            order.extend(p + side for p in parts)
    for key in order:
        _, start, end = bones[key]
        s = 1 if key.endswith('0') else -1
        if key.startswith(('Thigh', 'Shin')):
            target = (0, 0, -1)
        elif key.startswith('Arm'):
            target = (5 * s, -2, -29)
        elif key.startswith(('Forearm', 'Hand')):
            target = (7 * s, -7, -22)
        else:
            adjust[key] = Quaternion()
            continue
        adjust[key] = (end - start).rotation_difference(Vector(target))
    with path.open('rb') as f:
        magic, count, parts, fps = struct.unpack('<4s3i16x', f.read(32))
        assert magic == b'HMO1' and parts == len(order) and fps == 30
        for _ in range(count):
            title, length = struct.unpack('<32si12x', f.read(48))
            frames = []
            for i in range(length):
                pose = {}
                for key in order:
                    x, y, z, w = struct.unpack('<4f', f.read(16))
                    if key in ('Forearm0', 'Hand0', 'Shin0', 'Foot0'):
                        x, z = -x, -z
                    q = Quaternion((w, *(axes @ Vector((x, y, z)))))
                    parent = bones[key][0]
                    pose[key] = adjust.get(parent, Quaternion()).inverted() @ q @ adjust[key]
                if 'Ponytail' in bones:
                    pose['Ponytail'] = rotate(
                        6 * sin(tau * i / (length - 1)), 4 * cos(tau * i / (length - 1))
                    )
                shift = axes @ Vector(struct.unpack('<3f', f.read(12))) * (bones['Hips'][1].z / 101)
                frames.append((pose, shift))
            yield title.rstrip(b'\0').decode(), frames


def ease(start, end, t):
    x = max(0, min(1, (t - start) / (end - start)))
    return x * x * (3 - 2 * x)


def pulse(t, peak, width):
    return ease(0, width, width - abs(t - peak))


def rimeclaw(clip, t):
    phase = tau * t
    breath = sin(phase) if clip == 'Idle' else 0
    stride = sin(phase) if clip == 'Walk' else 0
    wind = pulse(t, 0.30, 0.30) if clip == 'Attack' else 0
    strike = pulse(t, 0.56, 0.26) if clip == 'Attack' else 0
    recoil = pulse(t, 0.31, 0.30) if clip == 'Hit' else 0
    drop = ease(0.04, 0.55, t) if clip == 'Death' else 0
    fall = ease(0.4, 0.9, t) if clip == 'Death' else 0
    pose = {
        'Hips': rotate(-89 * fall, 2 * stride, 5 * stride),
        'Torso': rotate(
            2 * breath + 12 * strike - 12 * wind - 19 * recoil + 23 * drop - 20 * fall,
            -6 * strike,
            -11 * stride - 30 * wind + 34 * strike + 12 * recoil,
        ),
        'Head': rotate(
            -3 * breath + 10 * strike - 16 * recoil + 18 * drop, 0, 5 * stride + 15 * wind - 20 * strike
        ),
    }
    for i, s in enumerate((1, -1)):
        step = s * stride
        lift = max(0, -s * cos(phase)) if clip == 'Walk' else 0
        pose[f'Thigh{i}'] = rotate(-24 * step - 14 * lift - 54 * drop + 55 * fall, -5 * drop * s)
        pose[f'Shin{i}'] = rotate(32 * lift + 120 * (drop - fall))
        pose[f'Foot{i}'] = rotate(13 * step - 9 * lift - 55 * (drop - fall))
        arm = 18 * step + 14 * recoil + 18 * drop - 20 * fall
        spread = 3 + 2 * breath + 18 * drop + 15 * fall
        turn = 0
        elbow = -5 * breath
        if i:
            arm += -135 * wind - 84 * strike
            spread += 28 * wind
            turn = 8 * strike - 18 * wind
            elbow += -35 * wind
        else:
            arm += -39 * wind + 32 * strike
            elbow -= 30 * wind
        pose[f'Arm{i}'] = rotate(arm, -s * spread, turn)
        pose[f'Forearm{i}'] = rotate(elbow)
        pose[f'Hand{i}'] = rotate(8 * recoil - 12 * strike)
    return pose, Vector((1.6 * stride, 5 * wind - 9 * strike + 7 * recoil + 25 * fall, 0))


def hydra(clip, t):
    phase = tau * t
    walk = clip == 'Walk'
    wave = sin(phase) if walk else 0
    hit = pulse(t, 0.32, 0.32) if clip == 'Hit' else 0
    dead = ease(0.04, 0.7, t) if clip == 'Death' else 0
    attack = pulse(t, 0.56, 0.34) if clip == 'Attack' else 0
    pose = {
        'Body': rotate(0, 3 * wave),
        'Chest': rotate(-2 * wave - 8 * attack + 9 * hit + 2 * dead, 0, 4 * wave),
    }
    for i in range(3):
        cycle = phase + 1.8 * i
        sway = sin(cycle) if walk or clip == 'Idle' else 0
        aim = pulse(t, 0.24 + 0.06 * i, 0.23) if clip == 'Attack' else 0
        bite = pulse(t, 0.50 + 0.075 * i, 0.25) if clip == 'Attack' else 0
        slump = ease(0.15 + 0.08 * i, 0.78 + 0.08 * i, t) if clip == 'Death' else 0
        pose[f'Neck{i}'] = rotate(
            4 * sway - 24 * aim + 35 * bite - 21 * hit + 66 * slump, 4 * sway + (i - 1) * 11 * slump
        )
        pose[f'Bend{i}'] = rotate(
            -2 * sway + 15 * bite - 9 * hit + 42 * slump, -6 * sway, (1 - i) * 12 * bite
        )
        pose[f'Head{i}'] = rotate(4 * sway + 18 * aim - 19 * bite + 17 * hit - 24 * slump, 6 * hit, 7 * sway)
    for i in range(4):
        swing = 1 if i in (0, 3) else -1
        lift = max(0, -swing * cos(phase)) if walk else 0
        pose[f'Leg{i}'] = rotate(23 * wave * swing - 19 * lift - 54 * dead)
        pose[f'Knee{i}'] = rotate(40 * lift + 99 * dead)
        pose[f'Paw{i}'] = rotate(-16 * wave * swing - 14 * lift - 45 * dead)
        sweep = sin(phase - i * 0.78) if walk or clip == 'Idle' else 0
        pose[f'Tail{i + 1}'] = rotate(2 * sweep + 3 * hit + 2 * attack, 0, 7 * sweep - 8 * attack + 9 * dead)
    return pose, Vector((2 * wave, 5 * hit - 6 * attack, 0))


def enemies(name):
    for clip, length in enemy_frames.items():

        def sample(t):
            return hydra(clip, t) if name == 'Hydra' else rimeclaw(clip, t)

        yield clip, [sample(i / length) for i in range(length + 1)]
