"""Fit textured Meshy costumes to the shared gameplay rig."""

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
helpers = run_path(str(here / 'fit_outfit.py'))
smooth, blend = helpers['smooth'], helpers['blend']
bind = run_path(str(here / 'rig_tpose.py'))['bind']
# Source shoulder height, elbow and palm reach, palm depth, body offset.
profiles = {
    'EmberAdventurer': (132, 38, 59, -12, 14),
    'AshBasic': (134, 38, 60, -2, 1),
    'AshApprentice': (136, 39, 61, -15, 15),
    'AshDivine': (136, 38, 58, -16, 16),
    'AshArcane': (131, 40, 62, -9, 9),
    'EmberWayfarer': (145, 37, 59, -1, 6),
    'EmberCelestial': (133, 34, 54, -3, 3),
    'EmberSwimwear': (146, 38, 60, 1, 0),
}
name, source = sys.argv[sys.argv.index('--') + 1:][:2]
shoulder, elbow, palm, depth, offset = profiles[name]
robe = name == 'EmberCelestial'
boots = name == 'EmberWayfarer'
owner = 'Ash' if name.startswith('Ash') else 'Ember'
long_coat = name in ('AshArcane', 'AshDivine')
bell_sleeves = robe or name == 'AshArcane'


def trim_tail(bm):
    # The second arrowhead grows from the bend of the long tail.
    faces = [f for f in bm.faces if all(abs(v.co.x) < 12 and v.co.y > 10 and 73 < v.co.z < 111 for v in f.verts)]
    edges = {e for f in faces for e in f.edges}
    verts = {v for f in faces for v in f.verts}
    cut = bmesh.ops.bisect_plane(bm, geom=[*verts, *edges, *faces], plane_co=(0, 19.7, 85),
                                 plane_no=(0, 1, .6), clear_outer=True)
    rim = [e for e in cut['geom_cut'] if isinstance(e, bmesh.types.BMEdge) and e.is_boundary]
    assert rim
    uv = bm.loops.layers.uv.active
    red = rim[0].link_loops[0][uv].uv.copy()
    cap = bmesh.ops.holes_fill(bm, edges=rim)['faces']
    for face in cap:
        for loop in face.loops:
            loop[uv].uv = red
    bmesh.ops.triangulate(bm, faces=cap)
    assert all(not e.is_boundary for e in rim)
    for v in verts:
        if v.is_valid:
            x, y, z = v.co
            v.co.x += smooth(9, 1, abs(z - 84)) * smooth(14, 19, y) * (2.6 - x) * .5
    bm.verts.index_update()


def free_boots(bm):
    # The Arcane robe is fused to both shoes just above their soles.
    shoes = {v for v in bm.verts if v.co.z < .5}
    queue = list(shoes)
    for v in queue:
        for edge in v.link_edges:
            other = edge.other_vert(v)
            if other.co.z < 10.5 and other not in shoes:
                shoes.add(other)
                queue.append(other)
    faces = {f for v in shoes for f in v.link_faces if all(p in shoes for p in f.verts)}
    rim = {e for f in faces for e in f.edges if any(g not in faces for g in e.link_faces)}
    bmesh.ops.split_edges(bm, edges=list(rim))
    border = [e for f in faces for e in f.edges if e.is_boundary]
    cuff = bmesh.ops.extrude_edge_only(bm, edges=border)
    for v in cuff['geom']:
        if isinstance(v, bmesh.types.BMVert):
            v.co.x = .55 * v.co.x + (6 if v.co.x > 0 else -6)
            v.co.y = .55 * v.co.y - 3
            v.co.z = 33
    bmesh.ops.triangulate(bm, faces=[f for f in cuff['geom'] if isinstance(f, bmesh.types.BMFace)])
    bm.verts.index_update()


def regions_for(mesh):
    bm = bmesh.new()
    bm.from_mesh(mesh)
    if name == 'AshArcane':
        free_boots(bm)
        bm.to_mesh(mesh)
    if name == 'AshBasic':
        trim_tail(bm)
        bm.to_mesh(mesh)
    labels = [None] * len(bm.verts)
    # Follow the mesh through the overlapping silhouettes of sleeves, hair and tail.
    searches = [
        ('Sleeve', lambda x, y, z: abs(x) > 46, lambda x, y, z: abs(x) > 12 and 72 < z < 141),
        ('Tail', lambda x, y, z: y > 18, lambda x, y, z: (abs(x) > 10 and 60 < z < 94) or y > 14.5),
    ] if robe else []
    if name == 'AshBasic':
        searches.append(('Tail', lambda x, y, z: y > 17 and z < 104, lambda x, y, z: (y > 9 or abs(x) > 25) and 49 < z < 100))
    if name in ('AshApprentice', 'EmberAdventurer'):
        searches.append(('Tail', lambda x, y, z: y > 14 and z < 100, lambda x, y, z: y > 2 and 23 < z < 100))
    if long_coat:
        searches.append(('Boot', lambda x, y, z: z < .5, lambda x, y, z: z < 49))
    for label, start, inside in searches:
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
    weight = smooth(11, 22, r) if arm else 0
    if name == 'EmberAdventurer':
        hair = smooth(31, 19, r) * smooth(-9, 0, y)
        weight = smooth(12, 27, r) * (1 - hair) * smooth(21, 11, abs(z - shoulder))
    if name == 'AshBasic':
        weight = smooth(12, 24, r) * smooth(16, 8, abs(z - shoulder))
    if name == 'AshApprentice':
        weight = smooth(13, 30, r) * smooth(22, 10, abs(z - shoulder))
    if name == 'AshDivine':
        weight = smooth(16, 40, r) * smooth(95, 119, z) * smooth(155, 144, z)
    if name == 'AshArcane':
        weight = smooth(14, 28, r) * smooth(99, 108, z) * max(smooth(140, 135, z), smooth(33, 39, r) * smooth(145, 137, z))
    if weight:
        if boots:
            weight *= smooth(12, 4, abs(z - shoulder)) if r < 24 else 1
        reach = 17 + (r - 16) * 25 / (elbow - 16) if r < elbow else 42 + (r - elbow) * 24 / (palm - elbow)
        v.co.x += sign * weight * (reach - r)
        drop = shoulder - z
        if name in ('EmberWayfarer', 'EmberSwimwear'):
            drop -= .1 * (r - 17)
        turn = 1.48 * smooth(2, 15, drop) if bell_sleeves else 0
        # The long sleeves fall behind the forearms when the T-pose lowers.
        v.co.y += weight * ((y - depth) * math.cos(turn) + drop * math.sin(turn) - v.co.y)
        v.co.z += weight * (140 + (y - depth) * math.sin(turn) - drop * math.cos(turn) - v.co.z)
        bend = smooth(elbow - 6, elbow + 6, r)
        if bell_sleeves:
            bend += (.64 - bend) * smooth(3, 31, drop)
        return {'Torso': 1 - weight, 'Arm' + side: weight * (1 - bend), 'Forearm' + side: weight * bend}
    if z >= 105:
        return blend('Torso', 'Head', smooth(136 if robe else 144, 151 if robe else 158, z))
    if z >= 94:
        return blend('Hips', 'Torso', smooth(94, 105, z))
    if region == 'Tail' or (boots and (y > 6 or r > 24)) or (name == 'EmberSwimwear' and (y > 11 or r > 21)):
        return {'Hips': 1}
    if name in ('AshBasic', 'AshApprentice', 'EmberAdventurer') and z > 41:
        swing = smooth(94, 76, z)
        spread = max(.01, 11 * smooth(41, 75, z))
        right = smooth(-spread, spread, x)
        knee = smooth(41, 62, z)
        return {'Hips': 1 - swing, 'Thigh0': swing * (1 - right) * knee, 'Thigh1': swing * right * knee,
                'Shin' + side: 1 - knee}
    if long_coat:
        # Let the hem swing with both legs and leave the boots free to bend.
        right = smooth(-18, 18, x)
        swing = smooth(96, 68, z)
        hem = smooth(2, 47, z) if region == 'Boot' else 1
        if name == 'AshArcane' and region == 'Boot':
            return blend('Foot' + side, 'Shin' + side, smooth(6, 17, z))
        # Keep tails on the hips while only the front panels follow the knees.
        swing *= smooth(6, -16, y) if name == 'AshArcane' else smooth(9, -18, y)
        return {
            'Hips': (1 - swing) * hem,
            'Panel0': swing * hem * (1 - right),
            'Panel1': swing * hem * right,
            'Foot' + side: (1 - hem) * smooth(17, 6, z),
            'Shin' + side: (1 - hem) * smooth(6, 17, z),
        }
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
regions = regions_for(mesh)
bind(body, regions, fit, here.parent / owner, stage, '--neutral' in sys.argv)
