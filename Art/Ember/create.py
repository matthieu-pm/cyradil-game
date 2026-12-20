"""Fit the Angel Elf FBX and its matching base color to Ember's gameplay pose."""

import math
import sys
from pathlib import Path
from runpy import run_path

import bmesh
import bpy
from mathutils import Matrix, Vector

here = Path(__file__).resolve().parent
stage = here.parents[1] / '.artifacts/meshy'
stage.mkdir(parents=True, exist_ok=True)
source = Path(sys.argv[sys.argv.index('--') + 1]).resolve()
helpers = run_path(str(here.parent / 'Heir/fit_outfit.py'))
smooth, blend = helpers['smooth'], helpers['blend']

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.fbx_import(filepath=str(source))
scene = bpy.context.scene
scene.name = 'Ember'
body, = [o for o in scene.objects if o.type == 'MESH']
bpy.context.view_layer.objects.active = body
mesh = body.data
assert len(mesh.polygons) == 2276650 and mesh.uv_layers
mesh.transform(Matrix.Scale(200 / body.dimensions.z, 4) @ body.matrix_world)
mesh.transform(Matrix.Translation((0, 0, -min(v.co.z for v in mesh.vertices))))
body.matrix_world = Matrix.Identity(4)
output = stage / 'full' if '--full' in sys.argv else here
output.mkdir(exist_ok=True)
if '--full' not in sys.argv:
    modifier = body.modifiers.new('Game mesh', 'DECIMATE')
    # The imported skeletal mesh must fit in one 100 MiB GitHub file.
    modifier.ratio = 598000 / len(mesh.polygons)
    modifier.use_collapse_triangulate = True
    bpy.ops.object.modifier_apply(modifier=modifier.name)
body.name = mesh.name = 'Ember'
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 0.01
mesh.materials.clear()
texture = bpy.data.images.load(str(source.with_suffix('.png')))
assert tuple(texture.size) == (4096, 4096)
texture.name = 'Image_0'
texture.pack()
texture.filepath_raw = '//T_Ember.png'
material = bpy.data.materials.new('EmberBody')
node = material.node_tree.nodes.new('ShaderNodeTexImage')
node.location = (-400, 300)
node.image = texture
material.node_tree.nodes.active = node
material.node_tree.links.new(node.outputs['Color'], material.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
mesh.materials.append(material)
for part in ('Coat', 'Gloves', 'Boots', 'Cape'):
    slot = material.copy()
    slot.name = 'Ember' + part
    mesh.materials.append(slot)
bpy.ops.outliner.orphans_purge(do_recursive=True)


def region(bm, start, inside):
    points = [v for v in bm.verts if start(*v.co)]
    seen = set(points)
    for v in points:
        for edge in v.link_edges:
            other = edge.other_vert(v)
            if other not in seen and inside(*other.co):
                seen.add(other)
                points.append(other)
    return seen


def remove_rear_ears(bm):
    # Meshy repeated the ears and earrings behind the side locks.
    rear = [
        v for v in bm.verts if 151 < v.co.z < 166.7 and abs(v.co.x) > 13.4
        and v.co.y > (0.25 if v.co.z > 159 else -1.55)
    ]
    bmesh.ops.delete(bm, geom=list({f for v in rear for f in v.link_faces}), context='FACES')
    uv = bm.loops.layers.uv.active
    hair = min(bm.faces, key=lambda f: (f.calc_center_median() - Vector((13, 5, 170))).length_squared)
    tone = hair.loops[0][uv].uv.copy()
    rim = [e for e in bm.edges if e.is_boundary]
    for f in bmesh.ops.holes_fill(bm, edges=rim, sides=0)['faces']:
        for loop in f.loops:
            loop[uv].uv = tone
    for f in bm.faces:
        x, y, z = f.calc_center_median()
        if 147 < z < 165 and abs(x) > 11 and y > -1.8:
            for loop in f.loops:
                loop[uv].uv = tone
    for sign in (-1, 1):
        previous = []
        for x, y, z, width, depth in [
            (12, 3, 172, 2, 1), (12, 3, 166, 4.5, 3), (13, 2, 160, 4.2, 3.2),
            (14, 1, 152, 3.9, 3.2), (15, 2, 147, 2.6, 2), (17, 3, 140, .1, .1)
        ]:
            ring = []
            for i in range(8):
                angle = math.tau * i / 8
                ring.append(bm.verts.new((sign * x + width * math.cos(angle), y + depth * math.sin(angle), z)))
            if previous:
                for i in range(8):
                    f = bm.faces.new((previous[i], previous[i - 1], ring[i - 1], ring[i]))
                    f.smooth = True
                    for loop in f.loops:
                        loop[uv].uv = tone
            previous = ring


def separate():
    bm = bmesh.new()
    bm.from_mesh(mesh)
    remove_rear_ears(bm)
    # The sleeves overlap the hip feathers in projection. Follow the surface from each hand.
    arms = region(bm, lambda x, y, z: abs(x) > 50, lambda x, y, z: abs(x) > 12.5 and z < 145.5)
    trains = region(
        bm,
        lambda x, y, z: abs(x) > 22 and 53 < z < 67 and y < 0,
        lambda x, y, z: z < 102 and (z < 46 or abs(x) > 14.4 + 3.2 * smooth(70, 85, z)),
    )
    assert arms.isdisjoint(trains)
    groups = {}
    for face in bm.faces:
        x, y, z = face.calc_center_median()
        if all(v in arms for v in face.verts):
            group = 'Arm'
            face.material_index = 2 if abs(x) > 34 else 1
        elif all(v in trains for v in face.verts):
            group = 'Cape'
            face.material_index = 4
        elif z > 145 or (z > 112 and y > -3) or (z < 104 and y > 3):
            group = 'Body'
            face.material_index = 0
        else:
            group = 'Coat'
            face.material_index = 3 if z < 71 else 1
        groups[face] = group
    seams = [e for e in bm.edges if len({(groups[f], f.material_index) for f in e.link_faces}) > 1]
    bmesh.ops.split_edges(bm, edges=seams)
    uv = bm.loops.layers.uv.active

    def swatch(point):
        target = Vector(point)
        face = min(bm.faces, key=lambda f: (f.calc_center_median() - target).length_squared)
        return face.loops[0][uv].uv.copy()

    skin = swatch((15, -8, 142))
    gold = swatch((22, -9, 141))
    cloth = swatch((38, -8, 118))
    trim = [
        f for f in bm.faces if groups[f] == 'Arm'
        and abs(f.calc_center_median().x) < 21.5 and f.calc_center_median().z > 134
    ]
    bmesh.ops.delete(bm, geom=trim, context='FACES')

    # The hair is fused to both shoulders. Rebuild the joint under the sleeve with continuous rings.
    def tube(sign, rings):
        previous = []
        for x, y, z, width, height, color in rings:
            ring = []
            for i in range(24):
                angle = sign * math.tau * i / 24
                ring.append(bm.verts.new((sign * x, y + width * math.cos(angle), z + height * math.sin(angle))))
            if previous:
                for i in range(24):
                    f = bm.faces.new((previous[i - 1], previous[i], ring[i], ring[i - 1]))
                    groups[f] = 'Shoulder'
                    f.smooth = True
                    f.material_index = 1
                    for loop in f.loops:
                        loop[uv].uv = color
            previous = ring

    for sign in (-1, 1):
        tube(sign, [(x, y, z, width, height, skin) for x, y, z, width, height in [
            (9, 3.6, 142.6, 4.5, 3.6), (11.5, 3.35, 142.4, 4.95, 4),
            (13.5, 3, 141.8, 4.85, 4.25), (15, 2.45, 141, 4.8, 4.65),
            (16.5, 1.8, 140.6, 4.6, 5), (18, 1, 140.35, 4.4, 4.9),
            (20, .5, 140.1, 4.15, 4.4), (22, .25, 140, 3.95, 4),
            (24, .1, 140, 3.65, 3.6), (27, 0, 140, 3.25, 3.3)
        ]])
        tube(sign, [(x, 0, 140, radius, radius, color) for x, radius, color in [
            (23, 3.2, gold), (23, 4.7, gold), (23.3, 5, gold), (25.1, 5, gold),
            (25.4, 4.8, gold), (25.4, 4.55, gold), (28, 4.3, cloth), (31, 3.8, cloth)
        ]])
    labels = [groups[v.link_faces[0]] for v in bm.verts]
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.to_mesh(mesh)
    bm.free()
    return labels


def fit(v, group):
    x, y, z = v.co
    side = str(int(x > 0))
    sign = 1 if x > 0 else -1
    reach = abs(x)
    if group == 'Shoulder':
        return blend('Torso', 'Arm' + side, smooth(11, 23, reach))
    v.co.y += 8
    if group == 'Cape':
        t = smooth(100, 40, z)
        v.co.x += sign * 6 * t
        v.co.y += 9 * t
        return blend('Cape', 'Torso', smooth(66, 102, z))
    arm = group == 'Arm'
    if z < 105 and not arm:
        if y > 3:
            return {'Hips': 1}
        v.co.x += sign * smooth(0, 6, reach) * (3.8 - 3.8 * smooth(53, 101, z))
        if z < 28:
            return blend('Foot' + side, 'Shin' + side, smooth(5, 16, z))
        if z < 75:
            return blend('Shin' + side, 'Thigh' + side, smooth(44, 62, z))
        return blend('Thigh' + side, 'Hips', smooth(88, 104, z))
    if group == 'Body':
        return blend('Torso', 'Head', smooth(123, 154, z))
    if arm:
        t = smooth(14, 21, reach)
        length = 17 + (reach - 15) * 25 / 19 if reach < 34 else 42 + (reach - 34) * 23 / 19
        # Turn the hanging feather fans behind the elbows as the T-pose arms lower.
        drop = 140 - .18 * (reach - 28) - z
        angle = 1.48 * smooth(2, 20, drop)
        depth = y + 4.5
        v.co.x += sign * t * (length - reach + .36 * max(0, drop - 6))
        v.co.y += t * (depth * math.cos(angle) + drop * math.sin(angle) * .8 - v.co.y)
        v.co.z += t * (140 + depth * math.sin(angle) - drop * math.cos(angle) - z)
        if t < 1:
            return blend('Torso', 'Arm' + side, t)
        feather = smooth(8, 34, drop)
        elbow = smooth(29, 39, reach) * (1 - feather) + .45 * feather
        return blend('Arm' + side, 'Forearm' + side, elbow)
    return {'Torso': 1}


bind = run_path(str(here.parent / 'Heir/rig_tpose.py'))['bind']
bind(body, separate(), fit, output, stage, '--neutral' in sys.argv)
