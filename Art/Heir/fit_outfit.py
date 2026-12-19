"""Separate Meshy outfit sections and bind the character to the gameplay rig."""

from runpy import run_path

import bmesh
import bpy
from mathutils import Matrix


def islands(bm):
    seen = set()
    for v in bm.verts:
        if v in seen:
            continue
        seen.add(v)
        part = [v]
        for point in part:
            for edge in point.link_edges:
                other = edge.other_vert(point)
                if other not in seen:
                    seen.add(other)
                    part.append(other)
        yield part


def separate(mesh, elbow, label, knee, prepare):
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=0.0001)
    if prepare:
        prepare(bm)
    groups = {}
    for part in list(islands(bm)):
        group = label(part)
        groups.update(dict.fromkeys(part, group))
        if group not in ('Arm', 'Leg'):
            continue
        axis = 0 if group == 'Arm' else 2
        cuts = (-elbow, elbow) if group == 'Arm' else (knee,)
        for cut in cuts:
            if not min(v.co[axis] for v in part) < cut < max(v.co[axis] for v in part):
                continue
            edges = {e for v in part for e in v.link_edges}
            faces = {f for e in edges for f in e.link_faces}
            plane = (cut, 0, 0) if axis == 0 else (0, 0, cut)
            normal = (1, 0, 0) if axis == 0 else (0, 0, 1)
            result = bmesh.ops.bisect_plane(
                bm, geom=[*part, *edges, *faces], plane_co=plane, plane_no=normal, dist=0.0001
            )
            for point in result['geom_cut']:
                if isinstance(point, bmesh.types.BMVert) and point not in groups:
                    groups[point] = group
                    part.append(point)
    labels = {}
    for f in bm.faces:
        group = labels[f] = groups[f.verts[0]]
        center = f.calc_center_median()
        if group in ('Head', 'Neck'):
            f.material_index = 0
        elif group == 'Arm' and abs(center.x) > elbow:
            f.material_index = 2
        elif group == 'Leg' and center.z < knee:
            f.material_index = 3
        else:
            f.material_index = 1
    seams = [e for e in bm.edges if len({f.material_index for f in e.link_faces}) > 1]
    bmesh.ops.split_edges(bm, edges=seams)
    groups = {v: labels[v.link_faces[0]] for v in bm.verts}
    rim = [
        e
        for e in bm.edges
        if e.is_boundary
        and all(abs(v.co.z - knee) < 0.001 or abs(abs(v.co.x) - elbow) < 0.001 for v in e.verts)
    ]
    uv = bm.loops.layers.uv.active
    for face in bmesh.ops.holes_fill(bm, edges=rim, sides=0)['faces']:
        neighbor = next(f for e in face.edges for f in e.link_faces if f in labels)
        face.material_index = neighbor.material_index
        for loop in face.loops:
            loop[uv].uv = neighbor.loops[0][uv].uv
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.verts.index_update()
    result = [groups[v] for v in bm.verts]
    bm.to_mesh(mesh)
    bm.free()
    return result


def smooth(a, b, z):
    t = min(1, max(0, (z - a) / (b - a)))
    return t * t * (3 - 2 * t)


def blend(a, b, t):
    return {a: 1 - t, b: t}


def build(name, here, source, elbow, label, fit, neutral, knee=52, prepare=None):
    stage = here.parents[1] / '.artifacts/meshy'
    stage.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source))
    scene = bpy.context.scene
    scene.name = name
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 0.01
    (body,) = [o for o in scene.objects if o.type == 'MESH']
    mesh = body.data
    mesh.transform(Matrix.Scale(200 / body.dimensions.z, 4) @ body.matrix_world)
    mesh.transform(Matrix.Translation((0, 0, -min(v.co.z for v in mesh.vertices))))
    body.matrix_world = Matrix.Identity(4)
    body.name = mesh.name = name
    texture = bpy.data.images['Image_0']
    assert texture.packed_file and texture.size[0] == 2048
    texture.filepath_raw = '//Image_0.png'
    mesh.materials[0].name = name + 'Body'
    for part in ('Coat', 'Gloves', 'Boots'):
        material = mesh.materials[0].copy()
        material.name = name + part
        mesh.materials.append(material)

    bind = run_path(str(here.parent / 'Heir/rig_tpose.py'))['bind']
    bind(body, separate(mesh, elbow, label, knee, prepare), fit, here, stage, neutral)
