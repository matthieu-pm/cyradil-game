"""Stage the edited Ember mesh and texture for Unreal import."""

from pathlib import Path

import bpy
from mathutils import Matrix

stage = Path(__file__).resolve().parents[2] / '.artifacts/meshy'
stage.mkdir(parents=True, exist_ok=True)
body = bpy.data.objects['Ember']
rig = body.parent
assert rig.type == 'ARMATURE' and len(rig.data.bones) == 18
assert all(v.groups for v in body.data.vertices)
assert [m.name for m in body.data.materials] == [
    'EmberBody',
    'EmberCoat',
    'EmberGloves',
    'EmberBoots',
    'EmberCape',
]
cape = set()
rest = set()
for face in body.data.polygons:
    (cape if face.material_index == 4 else rest).update(face.vertices)
assert cape and cape.isdisjoint(rest)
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
(stage / 'T_Ember.jpg').write_bytes(bpy.data.images['Image_0'].packed_file.data)
bpy.ops.export_scene.fbx(
    filepath=str(stage / 'SK_Ember.fbx'),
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
