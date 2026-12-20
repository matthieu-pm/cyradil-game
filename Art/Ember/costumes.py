"""Fit the three supplied Meshy T-poses to Ember's shared gameplay rig."""

import math
import sys
from pathlib import Path
from runpy import run_path

import bmesh
import bpy
from mathutils import Matrix

here = Path(__file__).resolve().parent
stage = here.parents[1] / '.artifacts/meshy'
stage.mkdir(parents=True, exist_ok=True)
helpers = run_path(str(here.parent / 'Heir/fit_outfit.py'))
smooth, blend = helpers['smooth'], helpers['blend']
bind = run_path(str(here.parent / 'Heir/rig_tpose.py'))['bind']
# Source shoulder height, elbow and palm reach, palm depth, body offset.
profiles = {
    'EmberWayfarer': (145, 37, 59, -1, 6),
    'EmberCelestial': (133, 34, 54, -3, 3),
    'EmberSwimwear': (146, 38, 60, 1, 0),
}
name, source = sys.argv[sys.argv.index('--') + 1:][:2]
shoulder, elbow, palm, depth, offset = profiles[name]
robe = name == 'EmberCelestial'
boots = name == 'EmberWayfarer'


def robe_regions(mesh):
    bm = bmesh.new()
    bm.from_mesh(mesh)
    labels = [None] * len(bm.verts)
    # Follow the mesh through the overlapping silhouettes of sleeves, hair and tail.
    for label, start, inside in [
        ('Sleeve', lambda x, y, z: abs(x) > 46, lambda x, y, z: abs(x) > 12 and 72 < z < 141),
        ('Tail', lambda x, y, z: y > 18, lambda x, y, z: (abs(x) > 10 and 60 < z < 94) or y > 14.5),
    ]:
        queue = [v for v in bm.verts if start(*v.co)]
        for v in queue:
            if labels[v.index]:
                continue
            labels[v.index] = label
            queue.extend(e.other_vert(v) for e in v.link_edges if inside(*e.other_vert(v).co))
    bm.free()
    return labels


def fit(v, region):
    x, y, z = v.co
    r = abs(x)
    side = '1' if x > 0 else '0'
    sign = 1 if x > 0 else -1
    v.co.y += offset
    v.co.z += (140 - shoulder) * smooth(100, shoulder, z) * (1 - smooth(shoulder, 200, z))
    arm = region == 'Sleeve' if robe else r > 11 and shoulder - 12 < z < shoulder + 12
    if arm:
        weight = smooth(11, 22, r)
        if boots:
            weight *= smooth(12, 4, abs(z - shoulder)) if r < 24 else 1
        reach = 17 + (r - 16) * 25 / (elbow - 16) if r < elbow else 42 + (r - elbow) * 24 / (palm - elbow)
        v.co.x += sign * weight * (reach - r)
        drop = shoulder - z - (0 if robe else .1 * (r - 17))
        turn = 1.48 * smooth(2, 15, drop) if robe else 0
        # The long sleeves fall behind the forearms when the T-pose lowers.
        v.co.y += weight * ((y - depth) * math.cos(turn) + drop * math.sin(turn) - v.co.y)
        v.co.z += weight * (140 + (y - depth) * math.sin(turn) - drop * math.cos(turn) - v.co.z)
        if weight < 1:
            return blend('Torso', 'Arm' + side, weight)
        bend = smooth(elbow - 6, elbow + 6, r)
        if robe:
            bend += (.64 - bend) * smooth(3, 31, drop)
        return blend('Arm' + side, 'Forearm' + side, bend)
    if z >= 105:
        return blend('Torso', 'Head', smooth(136 if robe else 144, 151 if robe else 158, z))
    if z >= 94:
        return blend('Hips', 'Torso', smooth(94, 105, z))
    if region == 'Tail' or (boots and (y > 6 or r > 24)) or (not boots and not robe and (y > 11 or r > 21)):
        return {'Hips': 1}
    if robe:
        v.co.x += sign * 4 * smooth(0, 4, r) * smooth(98, 56, z)
        # Blend the central embroidery across both legs instead of splitting it down the middle.
        center = smooth(15, 2, r) * smooth(30, 45, z) * max(smooth(-7, -16, y), smooth(49, 77, z))
        if center:
            swing = smooth(94, 74, z)
            right = smooth(-14, 14, x)
            knee = smooth(41, 62, z)
            return {
                'Hips': 1 - swing,
                'Panel0': swing * center * (1 - right),
                'Panel1': swing * center * right,
                'Shin' + side: swing * (1 - center) * (1 - knee),
                'Thigh' + side: swing * (1 - center) * knee,
            }
    if z < 26:
        return blend('Foot' + side, 'Shin' + side, smooth(6, 17, z))
    if z < 70:
        return blend('Shin' + side, 'Thigh' + side, smooth(41, 62, z))
    return blend('Thigh' + side, 'Hips', smooth(76, 94, z))


bpy.ops.wm.open_mainfile(filepath=str(Path(source).resolve()), load_ui=False, use_scripts=False)
scene = bpy.context.scene
scene.name = name
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = .01
body, = [o for o in scene.objects if o.type == 'MESH']
bpy.context.view_layer.objects.active = body
body.select_set(True)
mesh = body.data
mesh.transform(Matrix.Scale(200 / body.dimensions.z, 4) @ body.matrix_world)
mesh.transform(Matrix.Translation((0, 0, -min(v.co.z for v in mesh.vertices))))
body.matrix_world = Matrix.Identity(4)
body.name = mesh.name = name
texture = bpy.data.images['Image_0']
assert mesh.uv_layers and texture.packed_file and tuple(texture.size) == (4096, 4096)
print(name, len(mesh.polygons), texture.packed_file.data[:8], flush=True)
mesh.materials.clear()
material = bpy.data.materials.new(name + 'Body')
node = material.node_tree.nodes.new('ShaderNodeTexImage')
node.location = (-400, 300)
node.image = texture
material.node_tree.nodes.active = node
material.node_tree.links.new(node.outputs['Color'], material.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
mesh.materials.append(material)
bpy.ops.outliner.orphans_purge(do_recursive=True)
texture.filepath_raw = f'//T_{name}.jpg'
modifier = body.modifiers.new('Game mesh', 'DECIMATE')
modifier.ratio = 540000 / len(mesh.polygons)
modifier.use_collapse_triangulate = True
bpy.ops.object.modifier_apply(modifier=modifier.name)
print(name, len(mesh.polygons), flush=True)
regions = robe_regions(mesh) if robe else [None] * len(mesh.vertices)
bind(body, regions, fit, here, stage, '--neutral' in sys.argv)
