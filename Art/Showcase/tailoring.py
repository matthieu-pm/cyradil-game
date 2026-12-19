"""Permanent split hems, woven collars and hair in adventurer rest coordinates."""

from math import cos, sin, pi, radians
import bpy
import numpy as np
from mathutils import Vector, Euler


class Details:
    def __init__(self):
        self.vertices = []
        self.faces = []
        self.colors = []
        self.bones = {}
        self.hems = {}

    def loft(self, bone, rings, tones):
        n = len(rings[0])
        base = len(self.vertices)
        self.faces.append(tuple(reversed(range(base, base + n))))
        for j, ring in enumerate(rings):
            start = len(self.vertices)
            self.vertices.extend(ring)
            self.colors.extend([tones[j]] * n)
            self.bones.setdefault(bone, []).extend(range(start, start + n))
            if j:
                for k in range(n):
                    a, b = start + k, start + (k + 1) % n
                    self.faces.append((a - n, b - n, b, a))
        self.faces.append(tuple(range(start, start + n)))

    def lock(self, bone, tone, xyz, size, angle=0, lean=0, taper=0.82):
        x, y, z = size
        mat = Euler((radians(lean), radians(angle), 0)).to_matrix()
        rings = []
        for level, w in [(-0.5, taper * 0.82), (-0.42, taper), (0.4, 1), (0.5, 0.82)]:
            rings.append(
                [
                    Vector(xyz) + mat @ Vector((x * u * 0.5 * w, y * v * 0.5 * w, z * level))
                    for u, v in [
                        (1, 0.7),
                        (0.7, 1),
                        (-0.7, 1),
                        (-1, 0.7),
                        (-1, -0.7),
                        (-0.7, -1),
                        (0.7, -1),
                        (1, -0.7),
                    ]
                ]
            )
        self.loft(bone, rings, [tone * q for q in (0.71, 0.85, 1, 1.08)])

    def hair(self, style, tone, female):
        strand = self.lock
        if style in ('windswept', 'part'):
            for i in range(-2, 3):
                x = i * 5.2
                split = style == 'part'
                tilt = (24 if i < 0 else -24) if split else 35
                z = (155 if female else 164) + (3 - abs(i) if split else i)
                strand(
                    'Head',
                    tone * (1 - 0.05 * abs(i)),
                    (x, -17 + 0.25 * abs(i), z),
                    (6.8, 8, 13),
                    tilt,
                    8,
                    0.64,
                )
        if style == 'knot':
            z = 164 if female else 175
            for i in range(-2, 3):
                strand(
                    'Head',
                    tone * (1 - 0.05 * abs(i)),
                    (i * 4, 7 if female else 1, z + 5 - abs(i) * 2),
                    (6, 16 - abs(i) * 2, 14),
                    -i * 9,
                )
        if style in ('braids', 'long', 'silver'):
            for s in (-1, 1):
                count = (9 if style == 'long' else 6) if female else (5 if style == 'long' else 3)
                for i in range(count):
                    loose = style != 'braids'
                    strand(
                        'Head',
                        tone * (0.97 - 0.04 * (i % 3)),
                        (
                            s * ((18 if female else 16.5) + 1.5 * sin(i * 0.7)) - (1.8 if female else 0),
                            (-7.5 - s * 2.8 if female else -7) + i * 0.35,
                            (142 if female else 150) - i * 4,
                        ),
                        (7 if loose else 5.7, 7, 10 if loose else 7),
                        s * (7 if loose else (1 - 2 * (i % 2)) * 24),
                        taper=0.5 if i == count - 1 else 0.95,
                    )
        if style in ('curls', 'mop', 'waves'):
            for i in range(-3, 4):
                z = (157 if female else 167) - abs(i) * 1.6
                x = i * 5
                strand(
                    'Head',
                    tone * (0.9 + 0.08 * (i % 3)),
                    (x, -18 + 0.47 * abs(i), z + 1.5 * cos(i * 3)),
                    (7.5, 9, 10),
                    -26 if style == 'waves' else i * 8,
                    12,
                    0.73,
                )
        if not female and style in ('silver', 'braids', 'long', 'mop'):
            length = {'silver': 14, 'long': 10, 'braids': 6, 'mop': 3}[style]
            for i in range(-3, 4):
                h = length * (1 - abs(i) * 0.19) + 4
                strand(
                    'Head',
                    tone * (0.78 + 0.07 * (i % 3)),
                    (i * 3.1, -13.1 + 0.28 * abs(i), 137.9 - h * 0.5 + abs(i) ** 2 * 0.52),
                    (4.4, 5.1, h),
                    i * 4,
                    3,
                    0.72,
                )
            if style == 'silver':
                for s in (-1, 1):
                    strand('Head', tone * 0.93, (s * 4, -15.4, 140.7), (4, 3.8, 9), -s * 65)

    def collar(self, pair, female, cape, trim):
        if pair.scarf == 'open':
            return
        z = 113 if female else 124
        wool = pair.scarf == 'wool'
        wide = pair.scarf in ('cowl', 'wool')
        base = trim if pair.scarf in ('tie', 'cowl') else cape * 0.79
        if wool:
            base = trim
        for fold in range(2 if wide else 1):
            rings = []
            for h, r in [(-4, 0.88), (-3, 1), (1, 1.02), (4, 0.9)]:
                ring = []
                for i in range(24):
                    a = i * pi / 12
                    radius = (21 if wide else 18) - fold * 2
                    depth = (19.8 if female else 21.3) - fold * 1.6
                    fall = max(0, cos(a)) ** 2 * (7 if wide else 4)
                    ring.append(
                        (
                            sin(a) * radius * r,
                            -cos(a) * depth * r,
                            z + h + fold * 5 - fall + sin(a) * (2 - fold * 3),
                        )
                    )
                rings.append(ring)
            self.loft('Torso', rings, [base * q for q in (0.62, 0.85, 1, 0.91)])
        if wool:
            for i in range(-7, 8):
                a = i * pi / 14
                self.lock(
                    'Torso',
                    base * (0.91 + 0.045 * (i % 3)),
                    (20 * sin(a), -18 * cos(a), z - 3 - 7 * cos(a) ** 2),
                    (5.5, 5, 9 + i % 3),
                    -i * 5,
                    12,
                    0.38,
                )
        if pair.scarf == 'tie':
            for s in (-1, 1):
                self.lock(
                    'Torso',
                    base * (1 if s > 0 else 0.8),
                    (-9 + s * 3, -18.8, z - 10),
                    (5, 3.4, 17 + s * 3),
                    -s * 15,
                    -8,
                    0.9,
                )
            self.lock('Torso', base, (-9, -19, z - 3), (7, 6, 7), 20)

    def coat(self, pair, female, shirt, trim, cape):
        if pair.cut < 8:
            return
        length = pair.cut + (3 if female else 0)
        long = length >= 14
        for s in (-1, 1):
            bone = 'Thigh0' if s > 0 else 'Thigh1'
            start = 83 if female else 85
            bottom = start - 10 - length
            rings = []
            base = cape if pair.style in ('long', 'silver', 'braids') else shirt
            hem = trim * 0.83
            for z in [bottom, bottom + 1, bottom + 2.6, bottom + 3.1, start - 6, start]:
                t = (start - z) / (start - bottom)
                ring = []
                for i in range(17):
                    angle = -0.88 + 3.58 * i / 16
                    radius = 11.6 + t * (2.5 if long else 1)
                    x = s * (10.3 + 2 * t + radius * sin(angle))
                    y = -4 - (15.2 - t) * cos(angle) - max(0, 1 - i / 4) * 6.8 + 1.15 * cos(i * 1.5) * t
                    y -= max(0, -cos(angle)) * 3.5
                    ring.append((x, y, z + t * (max(0, 5 - i) * 1.6 + 1.2 * sin(i * 1.5))))
                ring += [(x * 0.95, y * 0.93, z) for x, y, z in reversed(ring)]
                rings.append(ring if s > 0 else ring[::-1])
            self.hems[bone] = len(self.vertices)
            self.loft(bone, rings, [base * 0.54, hem, hem, base, base * 0.94, base * 0.6])
            if long and pair.style in ('knot', 'part', 'silver'):
                for j in range(4):
                    self.lock(
                        bone,
                        trim * 0.85,
                        (s * (4.5 + 0.25 * j), -21 + 0.08 * j, start - 5 - j * 4),
                        (1.4, 1.4, 1.4),
                        45,
                    )

    def join(self, body):
        if not self.vertices:
            return
        mesh = bpy.data.meshes.new('Tailoring')
        mesh.from_pydata(self.vertices, [], self.faces)
        obj = bpy.data.objects.new('Tailoring', mesh)
        bpy.context.scene.collection.objects.link(obj)
        obj.parent = body.parent
        for bone, indices in self.bones.items():
            obj.vertex_groups.new(name=bone).add(indices, 1, 'REPLACE')
        if self.hems:
            hips = obj.vertex_groups.new(name='Hips')
            for bone, base in self.hems.items():
                for index in self.bones[bone]:
                    if index < base:
                        continue
                    weight = min(1.0, max(0.0, (self.vertices[index][2] - 61) / 20))
                    if weight:
                        hips.add([index], weight, 'REPLACE')
                        obj.vertex_groups[bone].add([index], 1 - weight, 'REPLACE')
        col = mesh.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT')
        rgb = np.clip(self.colors, 0, 1)
        data = np.column_stack((rgb, np.zeros(len(rgb)))).astype(np.float32)
        col.data.foreach_set('color', data.ravel())
        mesh.uv_layers.new()
        bpy.ops.object.select_all(action='DESELECT')
        body.select_set(True)
        obj.select_set(True)
        bpy.context.view_layer.objects.active = body
        bpy.ops.object.join()
