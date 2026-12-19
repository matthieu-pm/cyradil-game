"""Fit the supplied Meshy T-pose FBX to Cyradil's gameplay joints."""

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
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(source), use_anim=False)
scene = bpy.context.scene
scene.name = 'Ash'
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 0.01
body = next(o for o in scene.objects if o.type == 'MESH')
original = body.find_armature()
assert original and original.data.bones.get('LeftHand')
original.data.pose_position = 'REST'
bpy.context.view_layer.update()
mesh = body.data
mesh.transform(Matrix.Translation((0, 6, 0)) @ Matrix.Scale(100, 4) @ body.matrix_world)
body.modifiers.clear()
body.vertex_groups.clear()
body.parent = None
body.matrix_world = Matrix.Identity(4)
body.name = mesh.name = 'Ash'
bpy.data.objects.remove(original, do_unlink=True)
texture = bpy.data.images['Material_0_baseColor.png']
texture.name = 'Image_0'
assert texture.packed_file and texture.size[0] == 4096
for image in bpy.data.images:
    if image.packed_file:
        image.filepath_raw = '//' + image.name
for node in body.active_material.node_tree.nodes:
    if node.type == 'TEX_IMAGE' and node.image == texture:
        body.active_material.node_tree.nodes.active = node


def smooth(a, b, z):
    t = min(1, max(0, (z - a) / (b - a)))
    return t * t * (3 - 2 * t)


def separate():
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=0.0001)
    uv = bm.loops.layers.uv.active
    # Cut through the neck, cape attachment, armholes, cuffs and knees.
    for z in (45, 68, 106, 123.6):
        bmesh.ops.bisect_plane(
            bm, geom=[*bm.verts, *bm.edges, *bm.faces], plane_co=(0, 0, z), plane_no=(0, 0, 1), dist=0.0001
        )
    for x in (-31, -15, 15, 31):
        faces = [f for f in bm.faces if 95 < f.calc_center_median().z < 123]
        edges = {e for f in faces for e in f.edges}
        verts = {v for e in edges for v in e.verts}
        bmesh.ops.bisect_plane(
            bm, geom=[*faces, *edges, *verts], plane_co=(x, 0, 0), plane_no=(1, 0, 0), dist=0.0001
        )
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    centers = {f: f.calc_center_median() for f in bm.faces}
    labels = dict.fromkeys(bm.faces, 'Coat')

    def at(point):
        p = Vector(point)
        return min(centers, key=lambda f: (centers[f] - p).length_squared)

    def trace(name, seed, accepts):
        patch = [at(seed)]
        labels[patch[0]] = name
        for f in patch:
            for e in f.edges:
                for g in e.link_faces:
                    if labels[g] == 'Coat' and accepts(*centers[g]):
                        labels[g] = name
                        patch.append(g)
        assert len(patch) > 100, name

    trace('Head', (0, -16, 140), lambda x, y, z: z > 123.6)
    trace('Cape', (0, 28, 63), lambda x, y, z: z < 106 and y > 11)
    trace('Tail', (38, 11, 53), lambda x, y, z: x > 10 and (x > 26 or z < 60 or (y > 9 and z < 68)))
    for sign, side in [(-1, '0'), (1, '1')]:
        trace(
            'Arm' + side,
            (sign * 38, 4, 110),
            lambda x, y, z, sign=sign: sign * x > 15 and 96 < z < 122 and y < 11,
        )
        trace(
            'Leg' + side,
            (sign * 12, 0, 30),
            lambda x, y, z, sign=sign: z < 59 or (z < 77 and x * sign > 0 and y < 8 and y > -12),
        )
    for name in ['Coat', 'Gloves', 'Boots', 'Cape']:
        material = mesh.materials[0].copy()
        material.name = 'Ash' + name
        mesh.materials.append(material)
    mesh.materials[0].name = 'AshBody'
    for f, group in labels.items():
        x, y, z = centers[f]
        if group in ('Head', 'Tail'):
            f.material_index = 0
        elif group == 'Cape':
            f.material_index = 4
        elif group.startswith('Leg') and z < 45:
            f.material_index = 3
        elif group.startswith('Arm') and abs(x) > 31:
            f.material_index = 2
        else:
            f.material_index = 1

    def swatch(point):
        face = at(point)
        return sum((loop[uv].uv for loop in face.loops), Vector((0, 0))) / len(face.loops)

    dark = swatch((0, -10, 100))
    lining = swatch((0, 27, 64))
    seams = [e for e in bm.edges if len({(labels[f], f.material_index) for f in e.link_faces}) > 1]
    bmesh.ops.split_edges(bm, edges=seams)
    groups = {v: labels[v.link_faces[0]] for v in bm.verts}
    rim = [e for e in bm.edges if e.is_boundary]
    caps = bmesh.ops.holes_fill(bm, edges=rim, sides=0)['faces']
    for f in caps:
        f.material_index = next(g.material_index for e in f.edges for g in e.link_faces if g in labels)
        for loop in f.loops:
            loop[uv].uv = lining if f.material_index == 4 else dark
    bmesh.ops.triangulate(bm, faces=caps)
    for v in bm.verts:
        x, y, z = v.co
        if groups[v] == 'Cape':
            t = smooth(91, 106, z)
            v.co.z += 6 * t
            v.co.y -= 2 * t
        if groups[v] == 'Tail' and z > 60:
            t = smooth(60, 68, z)
            if x < 23:
                dx, dy = x - (16.5 - 0.42 * (z - 60)), y - (11 - 0.25 * (z - 60))
                shrink = min(1, 3.2 / max(0.1, abs(dx) + abs(dy)))
                v.co.x += dx * (shrink - 1) - 3 * t
                v.co.y += dy * (shrink - 1) - 3 * t
                v.co.z += 14 * t
    # Rebuild the neck hidden inside the fixed collar so any tunic fits under the head.
    neck = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=True,
        segments=8,
        radius1=5.5,
        radius2=5,
        depth=11,
        matrix=Matrix.Translation((0, 0, 121)),
    )['verts']
    for v in neck:
        groups[v] = 'Head'
        for f in v.link_faces:
            for loop in f.loops:
                loop[uv].uv = dark
    for f in bm.faces:
        x, y, z = f.calc_center_median()
        if groups[f.verts[0]] == 'Coat' and y > 7 and z < 95 and abs(x) < 16:
            for loop in f.loops:
                loop[uv].uv = dark if z < 85 else lining
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.verts.index_update()
    result = [groups[v] for v in bm.verts]
    bm.to_mesh(mesh)
    bm.free()
    return result


def blend(a, b, t):
    return {a: 1 - t, b: t}


def fit(v, group):
    x, y, z = v.co
    s = group[-1]
    sign = 1 if x > 0 else -1
    v.co = (x * 1.17, y * 1.17, z * 1.19)
    if group.startswith('Arm'):
        reach = abs(x)
        length = 17 + (reach - 15) * 25 / 16 if reach < 31 else 42 + (reach - 31) * 1.24
        t = smooth(15, 21, reach)
        v.co = (sign * length, (y - 2) * 1.18, 140 + (z - 112) * (0.65 + 0.53 * t))
        return blend('Arm' + s, 'Forearm' + s, smooth(27, 34, reach))
    if group.startswith('Leg'):
        v.co.x -= sign * (3 - 2 * smooth(40, 70, z))
        if z < 30:
            return blend('Foot' + s, 'Shin' + s, smooth(5, 14, z))
        return blend('Shin' + s, 'Thigh' + s, smooth(39, 51, z))
    if group == 'Tail':
        return {'Hips': 1}
    if group == 'Head':
        return {'Head': 1}
    if group == 'Cape':
        return blend('Cape', 'Torso', smooth(81, 112, z))
    if z < 85:
        return blend('Panel' + str(int(x > 0)), 'Hips', smooth(58, 85, z))
    return {'Torso': 1}


bind = run_path(str(here.parent / 'Heir/rig_tpose.py'))['bind']
bind(body, separate(), fit, here, stage, '--neutral' in sys.argv)
