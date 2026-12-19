"""Bind a fitted T-pose mesh to the gameplay pivots."""

import math

import bpy
from mathutils import Matrix, Vector


def bind(body, groups, fit, here, stage, neutral):
    scene = bpy.context.scene
    mesh = body.data
    axes = Matrix.Rotation(-math.pi / 2, 3, 'Z')
    pivots = {
        'Hips': ((0, 0, 101), (0, 0, 101)),
        'Torso': ((0, 0, 101), (0, 0, 101)),
        'Head': ((0, 0, 144), (0, 0, 144)),
        'Cape': ((0, 14, 113), (0, 14, 113)),
        'Panel0': ((0, -10, 104), (0, -10, 104)),
        'Panel1': ((0, -10, 104), (0, -10, 104)),
    }
    parents = {'Torso': 'Hips', 'Head': 'Torso', 'Cape': 'Torso', 'Panel0': 'Hips', 'Panel1': 'Hips'}
    rotations = {}
    for sign, side in [(-1, '0'), (1, '1')]:
        arm, elbow, thigh, shin, foot = [part + side for part in ('Arm', 'Forearm', 'Thigh', 'Shin', 'Foot')]
        parents.update({arm: 'Torso', elbow: arm, thigh: 'Hips', shin: thigh, foot: shin})
        pivots.update(
            {
                arm: ((17 * sign, 0, 140), (17 * sign, 0, 140)),
                elbow: ((42 * sign, 0, 140), (22 * sign, -2, 111)),
                thigh: ((11 * sign, 0, 101), (11 * sign, 0, 101)),
                shin: ((11 * sign, 0, 53), (11 * sign, 0, 53)),
                foot: ((11 * sign, 0, 11), (11 * sign, 0, 11)),
            }
        )
        for name, offset in [(arm, (5 * sign, -2, -29)), (elbow, (7 * sign, -7, -22))]:
            rotations[name] = Vector(offset).rotation_difference(Vector((sign, 0, 0))).to_matrix()

    bpy.ops.object.armature_add(enter_editmode=True)
    rig = bpy.context.object
    rig.name = 'Armature'
    rig.data.name = scene.name
    bones = rig.data.edit_bones
    root = bones[0]
    root.name = 'Root'
    root.head, root.tail = (0, 0, 0), (0, 5, 0)
    for name, (source, _) in pivots.items():
        bone = bones.new(name)
        bone.parent = bones[parents.get(name, 'Root')]
        bone.tail = (0, 6, 0)
        bone.matrix = (
            Matrix.Translation(axes @ Vector(source))
            @ (axes @ rotations.get(name, Matrix.Identity(3)) @ axes.transposed()).to_4x4()
        )
        body.vertex_groups.new(name=name)
    bpy.ops.object.mode_set(mode='OBJECT')
    for v, group in zip(mesh.vertices, groups):
        for name, value in fit(v, group).items():
            if value > 0.0001:
                body.vertex_groups[name].add([v.index], value, 'REPLACE')
        v.co = axes @ v.co
    body.parent = rig
    body.modifiers.new('Heir', 'ARMATURE').object = rig
    mesh.update()
    bpy.context.view_layer.update()

    if neutral:
        for name, (_, target) in pivots.items():
            rig.pose.bones[name].matrix = Matrix.Translation(axes @ Vector(target))
            bpy.context.view_layer.update()
        output = stage / f'{scene.name}Neutral.blend'
    else:
        output = here / f'{scene.name}.blend'

    rig.hide_set(True)
    bpy.context.view_layer.objects.active = body
    bpy.context.view_layer.update()
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            space = area.spaces.active
            space.shading.color_type = 'TEXTURE'
            space.overlay.show_overlays = False
            view = space.region_3d
            view.view_location = (0, 0, 100)
            view.view_distance = 330
            view.view_rotation = Vector((4, 0, -0.5)).to_track_quat('-Z', 'Y')
            view.view_perspective = 'PERSP'
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(output), compress=True)
