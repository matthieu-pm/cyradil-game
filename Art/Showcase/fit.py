"""Fit in units of one percent of source height, facing -Y."""

from math import radians

import bpy
import numpy as np
from mathutils import Matrix, Vector


def alignment(name):
    yaw, center = {
        'Adventurer': (19, -1),
        'AdventurerFemale': (17, -6),
        'Rimeclaw': (0, 0),
    }[name]
    return Matrix.Rotation(radians(-yaw), 4, 'Z') @ Matrix.Translation((0, -center, 0))


def simplify(body, budget, name, fitted=False):
    mod = body.modifiers.new('Reduce', 'DECIMATE')
    mod.ratio = budget / len(body.data.polygons)
    mod.use_collapse_triangulate = True
    group = None
    if name.startswith('Adventurer'):
        # Keep the source topology and UV seams around the face and fringe.
        transform = Matrix.Identity(4) if fitted else Matrix.Scale(1.8, 4) @ alignment(name)
        chin = 121 if name == 'AdventurerFemale' else 134
        group = body.vertex_groups.new(name='Reduce outside portrait')
        positions = (transform @ v.co for v in body.data.vertices)
        group.add(
            [i for i, (x, y, z) in enumerate(positions) if z < chin or y > -6 or abs(x) > 18], 1, 'REPLACE'
        )
        mod.vertex_group = group.name
        mod.vertex_group_factor = 1000
    bpy.ops.object.modifier_move_to_index(modifier=mod.name, index=0)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    if group:
        body.vertex_groups.remove(body.vertex_groups['Reduce outside portrait'])


def biped(name, mesh):
    mesh.transform(alignment(name))
    bear = name == 'Rimeclaw'
    female = name == 'AdventurerFemale'
    hip, neck = (45, 80) if bear else (45, 69) if female else (46, 74)
    bones = {}

    def add(key, parent, start, end):
        bones[key] = (parent, Vector(start), Vector(end))

    add('Hips', None, (0, 0, hip), (0, 0, hip + 5))
    add('Torso', 'Hips', (0, 0, hip), (0, 0, neck))
    add('Head', 'Torso', (0, 0, neck), (0, 0, 98))
    if female:
        add('Ponytail', 'Head', (1, 10, 90), (3, 19, 70))

    for i, s in enumerate((1, -1)):
        arm, fore, hand, thigh, shin, foot = [
            f'{p}{i}' for p in ('Arm', 'Forearm', 'Hand', 'Thigh', 'Shin', 'Foot')
        ]
        if bear:
            a, b, c, d = (20 * s, 0, 73), (26 * s, 0, 55), (27 * s, -4, 42), (27 * s, -8, 32)
            e, f, g = (10 * s, 0, hip), (13 * s, -2, 24), (16 * s, 2, 8)
        else:
            a, b, c, d = (10 * s, 0, neck - 6), (15 * s, 0, 52), (18 * s, -1, 40), (18 * s, -2, 33)
            e, f, g = (6 * s, 0, hip), (8 * s, -1, 25), (10 * s, 0, 9)
        add(arm, 'Torso', a, b)
        add(fore, arm, b, c)
        add(hand, fore, c, d)
        add(thigh, 'Hips', e, f)
        add(shin, thigh, f, g)
        add(foot, shin, g, (g[0], -10, 4))

    def region(x, y, z):
        side = '1' if x < 0 else '0'
        r = abs(x)
        if female and y > 11 and z > 65:
            return 'Ponytail'
        if z > neck and (not bear or r < 11):
            return 'Head'
        if bear:
            reach = 18.5 if z < 55 else 16
            if abs(x) < 6 and y < -9 and 19 < z < 46:
                return 'Hips'
        else:
            reach = max(8, 13 - max(z - 45, 0) * 0.20)
            if y > 5 or y < -6:
                reach = 100
                if z > 39:
                    return 'Torso' if z > hip else 'Hips'
        if r > reach and 30 < z < neck + (6 if bear else -2):
            if z < bones['Hand' + side][1].z:
                return 'Hand' + side
            return ('Forearm' if z < bones['Forearm' + side][1].z else 'Arm') + side
        if z >= hip - 3:
            return 'Torso' if z > hip + 4 else 'Hips'
        if z > bones['Shin' + side][1].z:
            return 'Thigh' + side
        return ('Shin' if z > 9 else 'Foot') + side

    return bones, region


def hydra(mesh):
    mesh.transform(Matrix.Translation((-14, 20, 0)))
    bones = {}

    def chain(parent, names, points):
        for key, start, end in zip(names, points, points[1:]):
            bones[key] = parent, Vector(start), Vector(end)
            parent = key

    chain(None, ['Body', 'Chest'], [(0, 20, 25), (0, -19, 27), (0, -40, 30)])
    chain(
        'Body',
        ['Tail1', 'Tail2', 'Tail3', 'Tail4'],
        [(0, 36, 24), (-2, 57, 21), (-5, 80, 18), (-11, 101, 19), (-19, 122, 34)],
    )
    for i, (x, u, v, w, h) in enumerate(
        [(-17, -20, -32, -53, 78), (-3, -3, -4, -12, 86), (14, 17, 18, 19, 79)]
    ):
        chain(
            'Chest',
            [f'Neck{i}', f'Bend{i}', f'Head{i}'],
            [(x, -39, 34), (u, -43, 61), (v, -45, h), (w, -62 if i == 0 else -76, h - 5)],
        )
    for i, x in enumerate((-16, 17, -12, 12)):
        y = -38 if i < 2 else 39
        chain(
            'Chest' if i < 2 else 'Body',
            [f'Leg{i}', f'Knee{i}', f'Paw{i}'],
            [(x, y, 24), (x, y + 1, 14), (x, y - 2, 6), (x, y - 12, 2)],
        )

    def region(x, y, z):
        if z > 47 or (z > 36 and y < -26):
            i = 0 if x < -11 - max(0, z - 66) * 0.42 else 1 if x < 7 else 2
            if z > (78 if i == 1 else 72) or y < -55 or x < -34:
                return f'Head{i}'
            return f'Bend{i}' if z > 60 else f'Neck{i}'
        if z < 16 or z < 26 and abs(x) > 10:
            if -54 < y < -24 or 21 < y < 52:
                i = int(x > 0) + 2 * int(y > 0)
                return ('Paw' if z < 6 else 'Knee' if z < 14 else 'Leg') + str(i)
        if y > 38:
            return 'Tail' + str(1 + int(y > 57) + int(y > 80) + int(y > 101))
        return 'Body' if y > -19 else 'Chest'

    return bones, region


def weights(body, bones, region):
    mesh = body.data
    names = list(bones)
    values = np.zeros((len(mesh.vertices), len(names)), np.float32)
    for v in mesh.vertices:
        values[v.index, names.index(region(*v.co))] = 1
    # Diffuse across surface neighbors so close limbs don't share weights through air.
    edges = np.empty(2 * len(mesh.edges), np.int32)
    mesh.edges.foreach_get('vertices', edges)
    a, b = edges.reshape(-1, 2).T
    degree = np.bincount(edges, minlength=len(values)).reshape(-1, 1)
    for _ in range(30):
        total = values * 2
        np.add.at(total, a, values[b])
        np.add.at(total, b, values[a])
        values[:] = total / (degree + 2)
    if body.name.startswith('Adventurer'):
        positions = np.empty((len(values), 3), np.float32)
        mesh.vertices.foreach_get('co', positions.ravel())
        _, y, z = positions.T
        female = 'Ponytail' in names
        chin = 67 if female else 74
        head = np.clip((z - chin + 2) / 2, 0, 1)
        values *= 1 - head[:, None]
        values[:, names.index('Head')] += head
        if female:
            # Leave the tie fixed to the skull. Only the free end swings.
            tail = np.clip((y - 12) / 6, 0, 1)
            tail = head * tail * tail * (3 - 2 * tail)
            values[:, names.index('Head')] -= tail
            values[:, names.index('Ponytail')] += tail
    values[values < 0.012] = 0
    values /= values.sum(axis=1, keepdims=True)
    for name, row in zip(names, values.T):
        group = body.vertex_groups.new(name=name)
        indices = np.flatnonzero(row)
        assert len(indices), name
        for i in indices:
            group.add([int(i)], float(row[i]), 'REPLACE')
