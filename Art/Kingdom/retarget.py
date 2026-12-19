"""Fit Quaternius library motion onto Cyradil's rigid character parts."""

import gzip
import json
from math import sin, pi, tau, radians
from pathlib import Path
from mathutils import Matrix, Vector, Quaternion

library = json.loads(gzip.decompress(Path(__file__).with_name('ual.json.gz').read_bytes()))
for action in library.values():
    action['frames'] = [
        {
            key: Vector(value) if len(value) == 3 else Quaternion(value).normalized()
            for key, value in frame.items()
        }
        for frame in action['frames']
    ]

cast_spell = ('Spell_Simple_Enter', 'Spell_Simple_Shoot', 'Spell_Simple_Exit')
chop = ('TreeChopping_Loop',)
shoot = ('Pistol_Shoot',)
jab = ('Punch_Jab',)
attacks = {
    'Bows': shoot,
    'Crossbows': shoot,
    'Lances': jab,
    'Polearms': jab,
    'Staff': cast_spell,
    'Scepter': cast_spell,
    'Mug': ('Consume',),
    'Bells': ('Dance_Loop',),
    'Blades': ('Sword_Attack',),
    'Axes': chop,
    'Hammer': chop,
    'Pick': chop,
}
stances = {
    'CharCourtWizard': 'Idle_Torch_Loop',
    'CharQueenRegent': 'Idle_Talking_Loop',
    'CharKnightPaladin': 'Sword_Idle',
    'CharRoyalGuard': 'Idle_Torch_Loop',
    'NpcInnkeeper': 'Idle_Talking_Loop',
    'NpcMonkCleric': 'Idle_Torch_Loop',
    'NpcJester': 'Idle_No_Loop',
    'NpcBlacksmith': 'Idle_No_Loop',
}


def actions(name, item):
    return {
        'Idle': (stances.get(name, 'Idle_Loop'),),
        'Run': ('Jog_Fwd_Loop' if item in ('Staff', 'Scepter', 'Mug', 'Lances', 'Axes') else 'Sprint_Loop',),
        'Attack': ('Sword_Regular_A', 'Sword_Regular_A_Rec')
        if name == 'CharKingSovereign'
        else attacks[item],
        'Hit': (
            'Hit_Head' if item in ('Bows', 'Staff', 'Lances', 'Bells', 'Pick', 'Hammer') else 'Hit_Chest',
        ),
        'Death': ('Death01',),
    }


def ease(x, lo, hi):
    u = max(0, min(1, (x - lo) / (hi - lo)))
    return u * u * (3 - 2 * u)


def mix(a, b, u):
    if u <= 0:
        return a
    if u >= 1:
        return b
    return {k: x.slerp(b[k], u) if isinstance(x, Quaternion) else x.lerp(b[k], u) for k, x in a.items()}


def sample(sequence, t):
    strips = [library[key]['frames'] for key in sequence]
    f = t * sum(len(strip) - 1 for strip in strips)
    for strip in strips:
        if f <= len(strip) - 1:
            i = min(int(f), len(strip) - 2)
            return mix(strip[i], strip[i + 1], f - i)
        f -= len(strip) - 1
    return strips[-1][-1]


def sword_time(t, start, end):
    # Reserve additional samples for the fastest part of the cut.
    a, b = start - 0.055, start + 0.17
    if t < a:
        return t * start / a
    if t < b:
        return start + (end - start) * (t - a) / (b - a)
    return end + (1 - end) * (t - b) / (1 - b)


def pose(actions, clip, t):
    rest = sample(actions['Idle'], 0)
    if clip == 'Hit':
        u = max(0, min(1, (t - 0.09) / 0.65))
        return mix(rest, sample(actions[clip], u), ease(t, 0, 0.1) - ease(t, 0.63, 1))
    if clip == 'Attack':
        seq = actions[clip]
        u = t
        if seq == ('Sword_Attack',):
            u = sword_time(t, 0.21, 0.31)
        elif seq[0] == 'Sword_Regular_A':
            u = sword_time(t, 0.125, 0.225)
        elif seq == shoot:
            u = ease(t, 0.42, 0.76)
        if seq == chop:
            u = (t + 0.87) % 1
        return mix(rest, sample(seq, u), ease(t, 0, 0.16) - ease(t, 0.79, 1))
    if clip == 'Death':
        return mix(rest, sample(actions[clip], t), ease(t, 0, 0.13))
    frame = sample(actions[clip], t)
    return mix(frame, sample(actions[clip], 0), ease(t, 0.97, 1))


def rot(x=0, y=0, z=0):
    return (
        Quaternion((0, 0, 1), radians(z))
        @ Quaternion((0, 1, 0), radians(y))
        @ Quaternion((1, 0, 0), radians(x))
    )


def attach(pos, q):
    return Matrix.Translation(pos) @ q.to_matrix().to_4x4()


def bow_parts(out, fingers, t):
    bow = out['Held']
    draw = ease(t, 0.15, 0.43) - ease(t, 0.48, 0.54)
    nock = (bow @ Vector((0, 8, 0))).lerp(fingers, draw)
    for i, side in enumerate((-1, 1)):
        line = bow @ Vector((0, 8, side * 60)) - nock
        out['String' + str(i)] = attach(nock, line.to_track_quat('Z', 'Y')) @ Matrix.Diagonal(
            (1, 1, line.length, 1)
        )
    flight = ease(t, 0.50, 0.66) - ease(t, 0.7, 0.9)
    size = 0.002 + 0.998 * (ease(t, 0.06, 0.24) - ease(t, 0.60, 0.69))
    aim = (bow @ Vector((0, -6, 0)) - nock).normalized()
    out['Arrow'] = attach(nock + aim * flight * 112, aim.to_track_quat('-Y', 'Z')) @ Matrix.Scale(size, 4)


def gather_hem(out, bounds):
    # Gather only the cloth below the belt so a long robe cannot lift either foot.
    sole = min((out[k] @ v).z for k in ('Foot0', 'Foot1') for v in bounds[k])
    for key in ('Panel0', 'Panel1'):
        m = out[key]
        if m[2][2] <= 0:
            continue
        scale = 1
        for v in bounds[key]:
            if v.z < 0:
                excess = sole - (m @ v).z
                scale = min(scale, 1 + excess / (m[2][2] * v.z))
        out[key] = m @ Matrix.Diagonal((1, 1, max(0.75, scale), 1))


def motion(actions, item, p, clip, t):
    f = pose(actions, clip, t)
    run = clip == 'Run'
    death = ease(t, 0.12, 0.54) if clip == 'Death' else 0
    attack = t if clip == 'Attack' else 0
    strike = ease(attack, 0, 0.16) - ease(attack, 0.79, 1)
    origin = f['root'].copy()
    origin.z = 100
    hip = f['hip']
    chest = f['chest']
    body = attach(origin, chest)
    out = {'Body': body}

    def child(key, parent, q):
        out[key] = attach(out[parent] @ (p[key] - p[parent]), q)

    settle = ease(t, 0.32, 0.56) if clip == 'Death' else 0
    child('Head', 'Body', f['head'] @ rot(18 * settle))
    if 'Cape' in p:
        lift = 27 + 8 * sin(2 * tau * t) if run else 6 + 3 * sin(tau * t) + 10 * strike
        child('Cape', 'Body', chest @ rot(lift * (1 - death) - 18 * death))
    for i, s in enumerate((-1, 1)):
        k = str(i)
        drop = rot(9 * settle)
        leg = drop @ f['leg' + k]
        out['Leg' + k] = attach(origin + hip @ (p['Leg' + k] - p['Body']), leg)
        child('Shin' + k, 'Leg' + k, drop @ f['shin' + k])
        child('Foot' + k, 'Shin' + k, f['foot' + k])
        swing = (hip.inverted() @ leg).to_euler().x
        if not run:
            swing = min(0, swing)
        child('Panel' + k, 'Body', hip @ Quaternion((1, 0, 0), swing * 0.92 - 0.16 * strike))
        arm = f['arm' + k] @ (p['Hand' + k] - p['Arm' + k]).rotation_difference(Vector((s, 0, 0)))
        wrist = p['Held'].copy()
        wrist.x *= s
        hand = f['hand' + k] @ (wrist - p['Hand' + k]).rotation_difference(Vector((s, 0, 0)))
        if item == 'Bows' and strike:
            arm = arm.slerp(rot(-85 if s > 0 else 21, -s * 7, 12 if s > 0 else 35), strike)
            hand = hand.slerp(rot(-78 if s > 0 else -125, 0, 0 if s > 0 else 14), strike)
        child('Arm' + k, 'Body', arm)
        child('Hand' + k, 'Arm' + k, hand)
        grip = out['Hand' + k] @ (wrist - p['Hand' + k])
        if i == 0:
            fingers = grip
    direction = f['grip'].normalized()
    blade = Vector((0, 0, 1)).rotation_difference(direction)
    if item in ('Blades', 'Axes', 'Pick', 'Hammer'):
        held = rot(37 if run else 27, 19)
        if actions['Idle'] == ('Sword_Idle',) and clip in ('Idle', 'Attack'):
            held = blade
        held = held.slerp(blade, strike)
    elif item in ('Lances', 'Polearms'):
        held = rot((25 if run else 8) + 82 * strike, 10 + 16 * strike)
    elif item == 'Crossbows':
        held = rot(31 * (1 - strike) - 8 * sin(pi * ease(attack, 0.46, 0.66)), 4, 0)
    elif item == 'Bows':
        held = rot(3, 10 * (1 - strike))
    elif item == 'Mug':
        held = rot(-43 * sin(pi * attack), -14 * strike)
    else:
        held = rot(12 + 54 * sin(pi * attack), 12 + 5 * strike)
    if run:
        held = held @ rot(7 * sin(tau * t), 0, 3 * sin(tau * t))
    down = rot(0, 0, 22) if item in ('Crossbows', 'Mug') else rot(90, 0, 30)
    held = held.slerp(down, death)
    out['Held'] = attach(grip, held)
    if item == 'Bows':
        bow_parts(out, fingers, attack)
    # The source toe markers hover a fraction of a millimetre during stance.
    return out, f['root'].z if run and f['root'].z > 0.05 else 0
