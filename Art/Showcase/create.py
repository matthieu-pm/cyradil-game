"""Generate editable, textured rigs and stage them for the Unreal importer."""

import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
import fit
import motion

root = here.parents[1]
stage = root / '.artifacts/showcase'
stage.mkdir(parents=True, exist_ok=True)
manifest = root / 'Content/Voxels/Showcase'
manifest.mkdir(parents=True, exist_ok=True)
scale = 1.8


def bind(body, bones):
    bpy.ops.object.armature_add(enter_editmode=True)
    rig = bpy.context.object
    rig.name = 'Armature'
    edit = rig.data.edit_bones
    for key, (parent, start, end) in bones.items():
        bone = edit.new(key) if parent else edit[0]
        bone.name = key
        bone.head, bone.tail = start * scale, end * scale
        if parent:
            bone.parent = edit[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    body.data.transform(Matrix.Scale(scale, 4))
    body.parent = rig
    body.modifiers.new('Skin', 'ARMATURE').object = rig
    return rig


def animate(scene, rig, body, clips):
    scene.render.fps = 30
    frame = 1
    bases = {b.name: b.matrix_local.to_quaternion() for b in rig.data.bones}
    root_bone = rig.pose.bones[0]
    for title, frames in clips:
        scene.timeline_markers.new(title, frame=frame)
        for pose, shift in frames:
            for b in rig.pose.bones:
                basis = bases[b.name]
                q = basis.inverted() @ pose[b.name] @ basis
                if b.rotation_quaternion.dot(q) < 0:
                    q.negate()
                b.rotation_quaternion = q
                b.keyframe_insert('rotation_quaternion', frame=frame, group=b.name)
            root_bone.location = (0, 0, 0)
            bpy.context.view_layer.update()
            posed = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
            coords = np.empty(len(posed.data.vertices) * 3, np.float32)
            posed.data.vertices.foreach_get('co', coords)
            delta = shift * scale
            delta.z = -float(coords[2::3].min())
            root_bone.location = bases[root_bone.name].inverted() @ delta
            root_bone.keyframe_insert('location', frame=frame, group=root_bone.name)
            frame += 1
    scene.frame_end = frame - 1
    scene.frame_set(1)


def export(scene):
    name = scene.name
    markers = sorted(scene.timeline_markers, key=lambda m: m.frame)
    lines = [f'{m.name} {m.frame - 1}' for m in markers]
    (manifest / f'{name}.txt').write_text('\n'.join(lines) + '\n')
    (stage / f'T_{name}.png').write_bytes(bpy.data.images['Color'].packed_file.data)
    bpy.ops.export_scene.fbx(
        filepath=str(stage / f'SK_{name}.fbx'),
        object_types={'ARMATURE', 'MESH'},
        add_leaf_bones=False,
        bake_anim=True,
        bake_anim_use_all_actions=False,
        bake_anim_use_nla_strips=False,
        bake_anim_simplify_factor=0,
        axis_forward='-Y',
        axis_up='Z',
        apply_unit_scale=True,
        use_mesh_modifiers=False,
        mesh_smooth_type='FACE',
        path_mode='STRIP',
    )


def create(name):
    bpy.ops.wm.open_mainfile(filepath=str(stage / f'{name}.blend'))
    scene = bpy.context.scene
    scene.name = name
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 0.01
    (body,) = scene.objects
    body.name = name
    bpy.data.orphans_purge(do_recursive=True)
    image = bpy.data.images.load(str(stage / f'T_{name}.png'))
    image.name = 'Color'
    image.pack()
    material = bpy.data.materials.new(name + 'Body')
    material.use_nodes = True
    tree = material.node_tree
    tex = tree.nodes.new('ShaderNodeTexImage')
    tex.image = image
    tex.location = (-600, 300)
    tree.links.new(tex.outputs['Color'], tree.nodes.get('Principled BSDF').inputs['Base Color'])
    body.data.materials.append(material)
    bones, region = fit.hydra(body.data) if name == 'Hydra' else fit.biped(name, body.data)
    fit.weights(body, bones, region)
    rig = bind(body, bones)
    clips = (
        motion.heirs(root / 'Content/Voxels/Heir/motion.bin', bones)
        if name.startswith('Adventurer')
        else motion.enemies(name)
    )
    animate(scene, rig, body, clips)
    rig.hide_set(True)
    bpy.context.view_layer.objects.active = body
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            space = area.spaces.active
            space.shading.color_type = 'TEXTURE'
            space.overlay.show_overlays = False
            view = space.region_3d
            view.view_location = (0, 0, 90)
            view.view_distance = 380
            view.view_rotation = Vector((0.45, 1, -0.2)).to_track_quat('-Z', 'Y')
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(here / f'{name}.blend'), compress=True)
    rig.hide_set(False)
    export(scene)


args = sys.argv[sys.argv.index('--') + 1 :] if '--' in sys.argv else []
if args == ['export']:
    bpy.data.objects['Armature'].hide_set(False)
    export(bpy.context.scene)
else:
    for model in args or ['Rimeclaw', 'Hydra', 'Adventurer', 'AdventurerFemale']:
        create(model)
