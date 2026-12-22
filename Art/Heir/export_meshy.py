"""Stage the edited heir mesh and texture for Unreal import."""

from pathlib import Path

import bpy
from mathutils import Matrix

stage = Path(__file__).resolve().parents[2] / '.artifacts/meshy'
stage.mkdir(parents=True, exist_ok=True)
name = bpy.context.scene.name
costume = name.startswith(('Ember', 'Ash')) and name not in ('Ember', 'Ash')
recruit = name in ('Sera', 'Juniper', 'Bastian', 'Nyx', 'Orla')
assert costume or recruit or name in ('Ash', 'Ember', 'HumanFemale', 'HumanMale', 'ElfFemale', 'ElfMale')
has_cape = name in ('Ash', 'Ember')
body = bpy.data.objects[name]
rig = body.parent
assert rig.type == 'ARMATURE' and len(rig.data.bones) == 17
assert all(v.groups for v in body.data.vertices)
parts = ['Body'] if costume or recruit else ['Body', 'Coat', 'Gloves', 'Boots']
if has_cape:
    parts.append('Cape')
assert [m.name for m in body.data.materials] == [name + part for part in parts]
owners = {}
for face in body.data.polygons:
    for index in face.vertices:
        assert owners.setdefault(index, face.material_index) == face.material_index
cape = set()
rest = set()
for face in body.data.polygons:
    (cape if face.material_index == 4 else rest).update(face.vertices)
assert bool(cape) == has_cape and cape.isdisjoint(rest)
for vertex in body.data.vertices:
    names = {body.vertex_groups[g.group].name for g in vertex.groups}
    if vertex.index in cape:
        assert names <= {'Cape', 'Torso'}
    else:
        assert 'Cape' not in names
rig.hide_set(False)
for bone in rig.pose.bones:
    bone.matrix_basis = Matrix.Identity(4)
bpy.context.view_layer.update()
image = bpy.data.images['Image_0'].packed_file.data
assert image.startswith(b'\xff\xd8' if costume else b'\x89PNG')
(stage / (f'T_{name}.jpg' if costume else f'T_{name}.png')).write_bytes(image)
bpy.ops.export_scene.fbx(
    filepath=str(stage / f'SK_{name}.fbx'),
    object_types={'ARMATURE', 'MESH'},
    add_leaf_bones=False,
    bake_anim=False,
    axis_forward='-Y',
    axis_up='Z',
    apply_unit_scale=True,
    use_mesh_modifiers=False,
    mesh_smooth_type='FACE',
    path_mode='STRIP',
)
