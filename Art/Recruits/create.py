"""Fit the textured T-pose adventurers to the shared 17-bone rig.

    blender -b -Y --factory-startup --python-exit-code 1 -P Art/Recruits/create.py -- Sera [--neutral]
"""

import math
import sys
from pathlib import Path
from runpy import run_path

import bpy
from mathutils import Matrix

here = Path(__file__).resolve().parent
stage = here.parents[1] / '.artifacts/meshy'
stage.mkdir(parents=True, exist_ok=True)
helpers = run_path(str(here.parent / 'Heir/fit_outfit.py'))
smooth, blend = helpers['smooth'], helpers['blend']
bind = run_path(str(here.parent / 'Heir/rig_tpose.py'))['bind']
# Source heights of the knee, crotch, shoulder and neck, then elbow and palm reach, head scale and coat tail.
profiles = {
    'Sera': (33, 60, 113, 127, 44, 74, .84, 0),
    'Juniper': (28, 52, 104, 118, 46, 80, .78, 0),
    'Bastian': (26, 48, 99, 111, 44, 76, .76, 0),
    'Nyx': (40, 62, 129, 138, 44, 72, .9, 1),
    'Orla': (32, 60, 120, 134, 48, 80, .84, 0),
}
name = sys.argv[sys.argv.index('--') + 1]
knee, crotch, shoulder, neck, elbow, palm, crown, tail = profiles[name]
SLIM = .86


def height(z):
    stops = [(0, 0), (6, 9), (knee, 53), (crotch, 90), (shoulder, 140), (neck, 149)]
    for (a, b), (c, d) in zip(stops, stops[1:]):
        if z <= c:
            return b + (z - a) * (d - b) / (c - a)
    return 149 + (z - neck) * crown


def fit(v, region):
    x, y, z = v.co
    y -= middle
    r = abs(x)
    side = '1' if x > 0 else '0'
    sign = 1 if x > 0 else -1
    head = smooth(neck - 4, neck + 3, z)
    if name in ('Juniper', 'Bastian'):
        # Chins and beards hang in front of the collar.
        head = max(head, smooth(neck - 14, neck - 9, z) * smooth(-13, -18, y) * smooth(24, 18, r))
    weight = smooth(15, 26, r) * smooth(20, 13, abs(z - shoulder)) * (1 - head)
    if name in ('Juniper', 'Nyx', 'Sera'):
        weight = smooth(17, 28, r) * smooth(20, 13, abs(z - shoulder)) * (1 - smooth(neck - 1, neck + 4, z))
    if name == 'Bastian' and r > 30 and 78 < z < neck + 6:
        # The cuffs flare well past the arms.
        weight = 1
    up = height(z)
    if head and z < neck:
        up += head * (149 + (z - neck) * crown - up)
    wide = 1 - (1 - crown) * head
    v.co = (x * wide, y * wide, up)
    if weight:
        reach = 17 + (r - 20) * 25 / (elbow - 20) if r < elbow else 42 + (r - elbow) * 24 / (palm - elbow)
        v.co.x += sign * weight * (reach - r)
        v.co.y += weight * ((y - arm_middle) * SLIM - v.co.y)
        v.co.z += weight * (140 + (z - shoulder) * SLIM - v.co.z)
        bend = smooth(elbow - 6, elbow + 6, r)
        return {'Torso': 1 - weight, 'Arm' + side: weight * (1 - bend), 'Forearm' + side: weight * bend}
    if head:
        return {'Torso': 1 - head, 'Head': head}
    if up >= 94:
        return blend('Hips', 'Torso', smooth(94, 105, up))
    if up > 41:
        swing = smooth(94, 76, up)
        if tail and y > 2:
            swing *= smooth(12, 4, y) * .7 + .3 * smooth(90, 60, up)
        spread = max(.01, 11 * smooth(crotch - 14, crotch, z))
        right = smooth(-spread, spread, x)
        bend = smooth(41, 62, up)
        return {'Hips': 1 - swing, 'Thigh0': swing * (1 - right) * bend, 'Thigh1': swing * right * bend,
                'Shin' + side: swing * (1 - bend)}
    return blend('Foot' + side, 'Shin' + side, smooth(6, 17, up))


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(here / f'Source/{name}.glb'))
scene = bpy.context.scene
scene.name = name
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = .01
body, = [o for o in scene.objects if o.type == 'MESH']
mesh = body.data
world = body.matrix_world.copy()
body.parent = None
body.matrix_world = Matrix.Identity(4)
mesh.transform(world)
low = min(v.co.z for v in mesh.vertices)
high = max(v.co.z for v in mesh.vertices)
mesh.transform(Matrix.Scale(200 / (high - low), 4) @ Matrix.Translation((0, 0, -low)))
for other in [o for o in scene.objects if o != body]:
    bpy.data.objects.remove(other)
bpy.context.view_layer.objects.active = body
body.select_set(True)
body.name = mesh.name = name
legs = [v.co.y for v in mesh.vertices if knee < v.co.z < crotch - 4]
middle = (min(legs) + max(legs)) / 2
hands = [v.co.y - middle for v in mesh.vertices if abs(v.co.x) > palm - 10]
arm_middle = (min(hands) + max(hands)) / 2
texture = bpy.data.images['Image_0']
assert mesh.uv_layers and texture.packed_file and tuple(texture.size) == (2048, 2048)
mesh.materials.clear()
material = bpy.data.materials.new(name + 'Body')
material.use_nodes = True
node = material.node_tree.nodes.new('ShaderNodeTexImage')
node.image = texture
material.node_tree.nodes.active = node
material.node_tree.links.new(node.outputs['Color'], material.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
mesh.materials.append(material)
bpy.ops.outliner.orphans_purge(do_recursive=True)
texture.filepath_raw = f'//T_{name}.png'
bind(body, [None] * len(mesh.vertices), fit, here, stage, '--neutral' in sys.argv)
print(name, len(mesh.polygons), 'faces', round(max(v.co.z for v in mesh.vertices)), 'cm')
