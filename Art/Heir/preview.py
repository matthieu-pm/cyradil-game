"""Renders contact sheets of the baked heir motion with the real voxel parts.

    blender -b --factory-startup --python-exit-code 1 -P Art/Heir/preview.py -- OUT_DIR [CLIP ...]

Each sheet shows eight evenly spaced frames of one clip, left to right. The
pose is assembled the same way AHeir::Animate does at runtime.
"""
import math
import struct
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Quaternion, Vector

root = Path(__file__).resolve().parents[2]
voxels = root / 'Content/Voxels'
args = sys.argv[sys.argv.index('--') + 1:]
out = Path(args[0])
wanted = set(args[1:])
COLUMNS = 8


def read_motion():
    raw = (voxels / 'Heir/motion.bin').read_bytes()
    magic, count, parts, fps = struct.unpack_from('<4s3i', raw)
    offset = 16
    grip = struct.unpack_from('<4f', raw, offset)
    offset += 16
    clips = {}
    for _ in range(count):
        name, frames, speed, contact, loop = struct.unpack_from('<32si2fi', raw, offset)
        offset += 48
        data = []
        for _ in range(frames):
            values = struct.unpack_from(f'<{parts * 4 + 3}f', raw, offset)
            offset += (parts * 4 + 3) * 4
            quats = [Quaternion((values[i + 3], values[i], values[i + 1], values[i + 2])) for i in range(0, parts * 4, 4)]
            data.append((quats, Vector(values[-3:])))
        clips[name.rstrip(b'\0').decode()] = (data, contact, loop)
    return clips, Quaternion((grip[3], grip[0], grip[1], grip[2]))


def voxel_mesh(name):
    raw = (voxels / f'{name}.vxm').read_bytes()
    verts, faces, colors = [], [], []
    for face in struct.iter_unpack('<9f4B', raw[4:]):
        base = len(verts)
        verts += [face[0:3], face[3:6], face[6:9]]
        faces.append((base, base + 2, base + 1))
        colors += [tuple(c / 255 for c in face[9:13])] * 3
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    attr = mesh.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
    for i, loop in enumerate(mesh.loops):
        attr.data[i].color = colors[loop.vertex_index]
    return mesh


meshes = {}


def node(name, parent, mesh=None, location=(0, 0, 0), scale=(1, 1, 1)):
    if mesh and mesh not in meshes:
        meshes[mesh] = voxel_mesh(mesh)
    obj = bpy.data.objects.new(name, meshes.get(mesh))
    bpy.context.scene.collection.objects.link(obj)
    obj.parent = parent
    obj.rotation_mode = 'QUATERNION'
    obj.location = location
    obj.scale = scale
    return obj


def build(stage):
    model = node('Model', stage)
    hips = node('Hips', model)
    torso = node('Torso', hips)
    head = node('Head', torso)
    for part in ('Face', 'Eyes', 'Hair0', 'Ears', 'Hood0'):
        node(part, head, part, (0, 0, -144))
    for part in ('Tunic00', 'Belt0', 'Cape0'):
        node(part, torso, part)
    rig = {'Model': model, 'Hips': hips, 'Torso': torso, 'Head': head}
    for s in (0, 1):
        y = 1 if s else -1
        arm = node(f'Arm{s}', torso, 'Sleeve0', (0, 18 * y, 140), (1, y, 1))
        forearm = node(f'Forearm{s}', arm, 'Glove0', (-2, 5, -29))
        hand = node(f'Hand{s}', forearm, None, (-7, 7, -22))
        thigh = node(f'Thigh{s}', hips, 'Thigh', (0, 11 * y, 0), (1, y, 1))
        shin = node(f'Shin{s}', thigh, 'Boot0', (0, 0, -48))
        foot = node(f'Foot{s}', shin, 'Foot0', (0, 0, -42))
        rig.update({f'Arm{s}': arm, f'Forearm{s}': forearm, f'Hand{s}': hand,
                    f'Thigh{s}': thigh, f'Shin{s}': shin, f'Foot{s}': foot})
    rig['Weapon'] = node('Weapon', rig['Hand1'], 'Weapon1')
    return rig


ORDER = ['Hips', 'Torso', 'Head', 'Arm0', 'Forearm0', 'Hand0', 'Arm1', 'Forearm1', 'Hand1',
         'Thigh0', 'Shin0', 'Foot0', 'Thigh1', 'Shin1', 'Foot1']


def pose(rig, frame, grip):
    quats, shift = frame
    q = dict(zip(ORDER, quats))
    rig['Hips'].location = Vector((0, 0, 101)) + shift
    for name in ORDER[1:]:
        rig[name].rotation_quaternion = q[name]
    rig['Hips'].rotation_quaternion = q['Hips']
    rig['Torso'].location = q['Torso'] @ Vector((0, 0, -101))
    rig['Head'].location = Vector((0, 0, 144))
    rig['Weapon'].rotation_quaternion = grip
    rig['Weapon'].location = -(grip @ Vector((-5, 0, 0)))


def main():
    clips, grip = read_motion()
    scene = bpy.context.scene
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj)
    scene.render.engine = 'BLENDER_WORKBENCH'
    scene.display.shading.light = 'STUDIO'
    scene.display.shading.color_type = 'VERTEX'
    scene.display.shading.show_shadows = False
    scene.render.resolution_x = 2400
    scene.render.resolution_y = 820
    world = bpy.data.worlds.new('Paper')
    world.color = (.8, .78, .72)
    scene.world = world
    rigs = []
    for i in range(COLUMNS):
        # The exporter swaps X and Y, so the same swap shows the game's handedness.
        stage = bpy.data.objects.new(f'Stage{i}', None)
        scene.collection.objects.link(stage)
        stage.matrix_world = Matrix.Translation((i * 150 - (COLUMNS - 1) * 75, 0, 0)) @ \
            Matrix(((0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))) @ Matrix.Rotation(math.radians(-60), 4, 'Z')
        rigs.append(build(stage))
    cam_data = bpy.data.cameras.new('Camera')
    cam_data.type = 'ORTHO'
    cam_data.ortho_scale = 1250
    cam_data.clip_end = 10000
    camera = bpy.data.objects.new('Camera', cam_data)
    scene.collection.objects.link(camera)
    camera.location = (0, -2000, 290)
    camera.rotation_euler = (math.radians(84.5), 0, 0)
    scene.camera = camera
    out.mkdir(parents=True, exist_ok=True)
    for name, (frames, contact, loop) in clips.items():
        if wanted and name not in wanted:
            continue
        for i, rig in enumerate(rigs):
            pose(rig, frames[round(i * (len(frames) - 1) / (COLUMNS - 1))], grip)
        bpy.context.view_layer.update()
        scene.render.filepath = str(out / f'{name}.png')
        bpy.ops.render.render(write_still=True)
        print('Rendered', name)


main()
