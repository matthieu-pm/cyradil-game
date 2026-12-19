"""Fit the supplied Meshy character to Cyradil's articulated heir."""

import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

here = Path(__file__).resolve().parent
stage = here.parents[1] / '.artifacts/meshy'
stage.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
body = next(o for o in scene.objects if o.type == 'MESH')
assert body.parent is None and not body.vertex_groups, 'Start with the unrigged Meshy source'
bpy.context.view_layer.objects.active = body
body.name = 'Ember'
body.data.name = 'Ember'
scene.name = 'Ember'
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 0.01
if len(body.data.polygons) > 81000:
    modifier = body.modifiers.new('Game mesh', 'DECIMATE')
    modifier.ratio = 80000 / len(body.data.polygons)
    modifier.use_collapse_triangulate = True
    bpy.ops.object.modifier_apply(modifier=modifier.name)

scale = 1.1
turn = Matrix.Rotation(math.radians(25), 3, 'Z')
axes = Matrix.Rotation(-math.pi / 2, 3, 'Z')
mesh = body.data
for v in mesh.vertices:
    v.co = turn @ (v.co * 100 + Vector((7, 3, 0)))


def smooth(lo, hi, value):
    t = min(1, max(0, (value - lo) / (hi - lo)))
    return t * t * (3 - 2 * t)


def region(v):
    x, y, z = v
    if z < 40 or (z < 65 and abs(x) < 22 and y < 10):
        return 'Leg' + str(int(x > 0))
    if z < 76 and (abs(x) - 8.5) ** 2 + (y + 2.6) ** 2 < 6.85**2:
        return 'Leg' + str(int(x > 0))
    if z < 82 and (x > 30 or (y > 9 and x > 1 and y < 14 + 0.39 * x) or (x > 14 and y > 8 and z < 66)):
        return 'Tail'
    if z < 102 and (y > 14 + 0.39 * x or x < -28 or (x < -23 and y > 0) or z < 64):
        return 'Cape'
    if z > 129:
        return 'Head'
    if z > 101 and (y > 13 + 0.47 * x or (x < -26 and y > -6)):
        return 'Mane'
    if 64 < z < 115 and x > 0:
        edge = max(10, 16 - 0.235 * (z - 76))
        if x > edge and y > max(-10, -12 + 0.14 * (z - 76)) and y < 13:
            return 'Arm1'
    if 85 < z < 119 and x < 4:
        if y < -14 and z > 102 and x < 3:
            return 'Cuff'
        if x < -10.8 and y < -4 and z < 111:
            return 'Cuff'
        if x < -11 and y < 3 and z < 114:
            return 'Arm0'
    return 'Torso'


def segment(mesh):
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.faces.ensure_lookup_table()
    labels = [region(f.calc_center_median()) for f in bm.faces]
    for _ in range(5):
        changes = {}
        for f in bm.faces:
            adjacent = [labels[g.index] for e in f.edges for g in e.link_faces if g != f]
            if adjacent and labels[f.index] not in adjacent:
                changes[f.index] = max(adjacent, key=adjacent.count)
        for i, k in changes.items():
            labels[i] = k
    for f in bm.faces:
        f.material_index = regions.index(labels[f.index])

    def boundary(material):
        if material in ('Head', 'Mane', 'Torso', 'Cape', 'Tail'):
            return 'Body'
        if material in ('Arm0', 'Cuff'):
            return 'Left'
        return material

    # Keep isolated triangles attached to the surrounding garment.
    unseen = set(bm.faces)
    islands = []
    while unseen:
        seed = unseen.pop()
        value = boundary(labels[seed.index])
        island = [seed]
        border = []
        for f in island:
            for e in f.edges:
                for g in e.link_faces:
                    if boundary(labels[g.index]) != value:
                        border.append(g)
                    elif g in unseen:
                        unseen.remove(g)
                        island.append(g)
        if border:
            islands.append((island, border))
    for island, border in sorted(islands, key=lambda pair: len(pair[0])):
        if len(island) < 250:
            names = [labels[g.index] for g in border]
            label = max(names, key=names.count)
            for f in island:
                labels[f.index] = label
                f.material_index = regions.index(label)
    cuts = [e for e in bm.edges if len({boundary(labels[f.index]) for f in e.link_faces}) > 1]
    bmesh.ops.split_edges(bm, edges=cuts)
    rim = [e for e in bm.edges if e.is_boundary]
    uv = bm.loops.layers.uv.active
    assert rim, 'Expected fused Meshy arm and coat seams'
    caps = bmesh.ops.holes_fill(bm, edges=rim, sides=0)['faces']
    for face in caps:
        adjacent = [e.link_faces[0] if e.link_faces[0] != face else e.link_faces[-1] for e in face.edges]
        labels_here = [f.material_index for f in adjacent]
        face.material_index = max(labels_here, key=labels_here.count)
    # A constant swatch avoids sampling across unrelated UV islands.
    dark = min(
        (l for f in bm.faces if f.material_index == regions.index('Arm1') for l in f.loops),
        key=lambda l: (l.vert.co - Vector((24, -5, 98))).length,
    )[uv].uv.copy()
    for f in caps:
        for loop in f.loops:
            loop[uv].uv = dark
    bmesh.ops.triangulate(bm, faces=caps)
    # The bent sleeve was fused to the chest. Mirror the free sleeve for motion.
    right = [f for f in bm.faces if f.material_index == regions.index('Arm1')]
    copied = bmesh.ops.duplicate(bm, geom=right)['geom']
    for elem in copied:
        if isinstance(elem, bmesh.types.BMVert):
            elem.co.x *= -1
        if isinstance(elem, bmesh.types.BMFace):
            elem.normal_flip()
            elem.material_index = regions.index('Sleeve')
    # Coat fragments under the fused hand share its skin color.
    image = bpy.data.images['Image_0']
    pixels = np.empty(len(image.pixels), np.float32)
    image.pixels.foreach_get(pixels)
    colors = pixels.reshape(image.size[1], image.size[0], 4)
    for f in bm.faces:
        x, y, z = f.calc_center_median()
        if f.material_index == 0 and -21 < x < 2 and 96 < z < 118 and y < -8:
            u, v = f.loops[0][uv].uv
            r, g, b, _ = colors[
                int(v * image.size[1]) % image.size[1], int(u * image.size[0]) % image.size[0]
            ]
            if r > 0.42 and g > 0.21 and b > 0.15:
                for loop in f.loops:
                    loop[uv].uv = dark
    bm.verts.index_update()
    groups = []
    for v in bm.verts:
        names = [regions[f.material_index] for f in v.link_faces]
        groups.append(max(names, key=names.count) if names else 'Torso')
    for f in bm.faces:
        f.material_index = 0
    bm.to_mesh(mesh)
    bm.free()
    return groups


def connected(seed, accepts):
    faces = [seed]
    seen = {seed}
    for face in faces:
        for edge in face.edges:
            for other in edge.link_faces:
                if other not in seen and accepts(other):
                    seen.add(other)
                    faces.append(other)
    return faces


def sever(bm, faces, point, normal):
    edges = {e for f in faces for e in f.edges}
    verts = {v for e in edges for v in e.verts}
    cut = bmesh.ops.bisect_plane(
        bm,
        geom=[*faces, *edges, *verts],
        plane_co=point,
        plane_no=normal,
        dist=0.0001,
    )['geom_cut']
    rim = [e for e in cut if isinstance(e, bmesh.types.BMEdge)]
    assert all(sum(e in rim for e in v.link_edges) == 2 for v in cut if isinstance(v, bmesh.types.BMVert))
    bmesh.ops.split_edges(bm, edges=rim)
    return [
        e
        for e in bm.edges
        if e.is_boundary and all(abs((v.co - Vector(point)).dot(Vector(normal))) < 0.0005 for v in e.verts)
    ]


def separate_cape(mesh, groups):
    bm = bmesh.new()
    bm.from_mesh(mesh)
    labels = {v: groups[v.index] for v in bm.verts}
    uv = bm.loops.layers.uv.active
    for v in bm.verts:
        v.co = turn.transposed() @ v.co

    def nearest(point):
        return min(bm.faces, key=lambda f: (f.calc_center_median() - Vector(point)).length_squared)

    def cap(edges, color, index):
        caps = bmesh.ops.holes_fill(bm, edges=edges, sides=0)['faces']
        for face in caps:
            face.material_index = index
            for loop in face.loops:
                loop[uv].uv = color
        bmesh.ops.triangulate(bm, faces=caps)

    def swatch(point):
        face = nearest(point)
        return sum((l[uv].uv for l in face.loops), Vector((0, 0))) / len(face.loops)

    lining = swatch((0, 24, 65))
    reds = [swatch((x, 24, 70)) for x in (-14, -9, 9, 14)]
    crimson = swatch((23, 9, 55))
    shade = swatch((22, 20, 115))

    # At the back of the knee the tail and lining share a small bridge.
    def bridge(face):
        x, y, z = face.calc_center_median()
        return 12 < x < 30 and y > 2 and 54 < z < 72

    tail = connected(nearest((20, 7, 63)), bridge)

    def seam(v):
        x, y, z = v.co
        return y - max(
            4,
            12.55
            - 0.067 * (z - 63)
            + min(1.3, 0.075 * (z - 63) ** 2)
            - max(0, x - 18.7 + 0.55 * (z - 63)) * 0.96,
        )

    verts = {v: v.co.copy() for f in tail for v in f.verts}
    for v in verts:
        v.co.y = seam(v)
    rim = sever(bm, tail, (0, 0, 0), (0, 1, 0))
    for v in {v for e in rim for v in e.verts}:
        v.co.y = -seam(v)
    for v, p in verts.items():
        v.co = p
    cap(rim, crimson, 0)
    tail = connected(nearest((24, 9, 55)), lambda f: f.calc_center_median().z < 74)
    assert 400 < len(tail) < 4000
    tail_verts = {v for f in tail for v in f.verts}
    # Fit the contact patch back to the four flat sides of the tail.
    for v in tail_verts:
        x, y, z = v.co
        labels[v] = 'Tail'
        if 55 < z < 72 and x < 30:
            center = Vector((19.5 - 0.54 * (z - 63), 9.2 - 0.054 * (z - 63)))
            delta = Vector((x, y)) - center
            distance = abs(delta.x) / 3.7 + abs(delta.y) / 3.18
            t = smooth(55, 59, z) * (1 - smooth(68, 72, z))
            if distance > 0.1:
                v.co.xy = center + delta * (1 - t + t / distance)
    for f in tail:
        if 58 < f.calc_center_median().z < 70 and f.calc_center_median().x < 30:
            for loop in f.loops:
                loop[uv].uv = crimson

    back = connected(nearest((0, 27, 105)), lambda f: 95 < f.calc_center_median().z < 121)
    rim = sever(bm, back, (0, 0, 105), (0, 0, 1))
    cape = connected(nearest((0, 26, 88)), lambda f: True)
    hair = connected(nearest((0, 27, 112)), lambda f: f.calc_center_median().z < 133)
    assert 4000 < len(cape) < 7000 and 2200 < len(hair) < 5000
    cape_verts = {v for f in cape for v in f.verts}
    hair_verts = {v for f in hair for v in f.verts}
    assert cape_verts.isdisjoint(hair_verts)
    for name in ['EmberCoat', 'EmberGloves', 'EmberBoots', 'EmberCape']:
        material = mesh.materials[0].copy()
        material.name = name
        mesh.materials.append(material)
    mesh.materials[0].name = 'EmberBody'

    for v in bm.verts:
        if v not in labels or labels[v] == 'Cape':
            labels[v] = 'Tail' if v.co.z < 83 else 'Torso'
    tail_set = set(tail)
    for face in bm.faces:
        names = [labels[v] for v in face.verts]
        group = max(names, key=names.count)
        z = face.calc_center_median().z
        if group.startswith('Leg'):
            face.material_index = 3 if z < 52.5 else 1
        elif group in ('Sleeve', 'Arm1'):
            face.material_index = 2 if z < 94.5 else 1
        elif group in ('Cuff', 'Arm0'):
            face.material_index = 1
        elif z >= 131 or face in tail_set:
            face.material_index = 0
        else:
            face.material_index = 1

    # Extend the mantle up under the hair and taper it toward the shoulders.
    for f in cape:
        f.material_index = 4
        x, y, z = f.calc_center_median()
        if z > 77:
            color = reds[min(3, max(0, int((x + 30) / 15)))]
            for loop in f.loops:
                loop[uv].uv = color
    for v in cape_verts:
        x, y, z = v.co
        t = smooth(75, 105, z)
        v.co = (x * (1 - 0.46 * t), y * (1 - 0.50 * t) + 3.5 * t, z + 25 * t)
        labels[v] = 'Mantle'
    cap([e for e in rim if e.verts[0] in cape_verts], lining, 4)

    # The source texture also paints the inside of the hair red.
    for f in hair:
        f.material_index = 0
        x, y, z = f.calc_center_median()
        if z < 123 and y < 22 - 0.012 * x * x:
            for loop in f.loops:
                loop[uv].uv = shade
    for v in hair_verts:
        x, y, z = v.co
        t = 1 - smooth(105, 124, z)
        tip = 5 + 7 * smooth(20, 25, abs(x)) + 6 * (1 - smooth(6, 9, abs(x)))
        v.co = (x * (1 - 0.045 * t), y + 3 * t, z - tip * t)
        labels[v] = 'Mane'
    cap([e for e in rim if e.verts[0] in hair_verts], shade, 0)
    for v in bm.verts:
        v.co = turn @ v.co
    bm.verts.index_update()
    groups = [labels[v] for v in bm.verts]
    bm.to_mesh(mesh)
    bm.free()
    return groups


regions = ['Torso', 'Head', 'Mane', 'Cape', 'Tail', 'Arm0', 'Cuff', 'Arm1', 'Leg0', 'Leg1', 'Sleeve']
groups = separate_cape(mesh, segment(mesh))
pivots = {
    'Hips': ((0, 0, 92), (0, 0, 101)),
    'Torso': ((0, 0, 92), (0, 0, 101)),
    'Head': ((0, 1, 131), (0, 0, 144)),
    'Cape': ((0, 14, 103), (0, 14, 113)),
    'Panel0': ((0, -9, 94), (0, -10, 104)),
    'Panel1': ((0, -9, 94), (0, -10, 104)),
    'Portrait': ((-14, -2, 119), (-14, -2, 119)),
    'Arm0': ((-14, 0, 119), (-17, 0, 140)),
    'Forearm0': ((-19, 1, 94), (-22, -2, 111)),
    'Arm1': ((14, 0, 119), (17, 0, 140)),
    'Forearm1': ((19, 1, 94), (22, -2, 111)),
    'Thigh0': ((-8, -2, 91), (-11, 0, 101)),
    'Shin0': ((-9, 1, 52), (-11, 0, 53)),
    'Foot0': ((-9, 7, 10), (-11, 0, 11)),
    'Thigh1': ((9, -3, 91), (11, 0, 101)),
    'Shin1': ((13, 0, 52), (11, 0, 53)),
    'Foot1': ((20, 4, 10), (11, 0, 11)),
}
parents = {'Portrait': 'Torso', 'Torso': 'Hips', 'Head': 'Torso', 'Cape': 'Torso'}
rotations = {k: Matrix.Identity(3) for k in pivots}
rotations['Head'] = Matrix.Rotation(math.radians(36), 3, 'Z')
for s in ('0', '1'):
    parents.update(
        {
            'Arm' + s: 'Torso',
            'Forearm' + s: 'Arm' + s,
            'Thigh' + s: 'Hips',
            'Shin' + s: 'Thigh' + s,
            'Foot' + s: 'Shin' + s,
            'Panel' + s: 'Hips',
        }
    )
    for a, b in [('Arm', 'Forearm'), ('Thigh', 'Shin'), ('Shin', 'Foot')]:
        source, target = [Vector(pivots[b + s][i]) - Vector(pivots[a + s][i]) for i in (0, 1)]
        rotations[a + s] = target.rotation_difference(source).to_matrix()
rotations['Forearm1'] = Vector((7, -7, -22)).rotation_difference(Vector((6, -1, -25))).to_matrix()
rotations['Forearm0'] = Vector((-7, -7, -22)).rotation_difference(Vector((-6, -1, -25))).to_matrix()


def blend(a, b, t):
    return {a: 1 - t, b: t}


def weights(v, group):
    x, _, z = v
    if group.startswith('Leg'):
        s = group[-1]
        if z < 30:
            return blend('Foot' + s, 'Shin' + s, smooth(7, 15, z))
        return blend('Shin' + s, 'Thigh' + s, smooth(47, 58, z))
    if group == 'Sleeve':
        return blend('Forearm0', 'Arm0', smooth(90, 99, z))
    if group == 'Arm1':
        return blend('Forearm1', 'Arm1', smooth(90, 99, z))
    if group in ('Cuff', 'Arm0'):
        return {'Portrait': 1}
    if group == 'Tail':
        return {'Hips': 1}
    if group == 'Mantle':
        return blend('Cape', 'Torso', smooth(91, 129, z))
    if group == 'Mane' or z > 120:
        return blend('Torso', 'Head', smooth(112, 139, z))
    if z < 93:
        return blend('Panel' + str(int(x > 0)), 'Hips', smooth(66, 93, z))
    return {'Torso': 1}


bpy.ops.object.armature_add(enter_editmode=True)
rig = bpy.context.object
rig.name = 'Armature'
rig.data.name = 'Ember'
bones = rig.data.edit_bones
root = bones[0]
root.name = 'Root'
root.head, root.tail = (0, 0, 0), (0, 5, 0)
for name, (source, target) in pivots.items():
    bone = bones.new(name)
    bone.parent = bones[parents.get(name, 'Root')]
    bone.tail = (0, 6, 0)
    bone.matrix = (
        Matrix.Translation(axes @ Vector(source) * scale)
        @ (axes @ rotations[name] @ axes.transposed()).to_4x4()
    )
    body.vertex_groups.new(name=name)
bpy.ops.object.mode_set(mode='OBJECT')
for v, group in zip(mesh.vertices, groups):
    for name, value in weights(v.co, group).items():
        if value > 0.0001:
            body.vertex_groups[name].add([v.index], value, 'REPLACE')
    v.co = axes @ v.co * scale
body.parent = rig
body.modifiers.new('Heir', 'ARMATURE').object = rig
mesh.update()
bpy.context.view_layer.update()


def neutral():
    for name, (_, target) in pivots.items():
        bone = rig.pose.bones[name]
        bone.matrix = Matrix.Translation(axes @ Vector(target))
        bpy.context.view_layer.update()
    rig.pose.bones['Portrait'].scale = (0,) * 3


if '--neutral' in sys.argv:
    neutral()
    output = stage / 'Neutral.blend'
else:
    rig.pose.bones['Arm0'].scale = (0,) * 3
    output = here / 'Ember.blend'

rig.hide_set(True)
bpy.context.view_layer.objects.active = body
bpy.context.view_layer.update()
for node in body.active_material.node_tree.nodes:
    if node.type == 'TEX_IMAGE' and node.image.name == 'Image_0':
        body.active_material.node_tree.nodes.active = node

for area in bpy.context.screen.areas:
    if area.type == 'VIEW_3D':
        space = area.spaces.active
        space.shading.color_type = 'TEXTURE'
        space.overlay.show_overlays = False
        view = space.region_3d
        view.view_location = (0, 0, 100)
        view.view_distance = 330
        view.view_rotation = Vector((4, 3.35, -1)).to_track_quat('-Z', 'Y')
        view.view_perspective = 'PERSP'
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(output), compress=True)
