"""Contact sheets of the horse from its exported files: blender -b --factory-startup -P Art/Horse/preview.py -- [Coats|Idle|Walk|Gallop|Rear ...]

Coats shows the three horses, two of them ridden, from the game's camera. A clip name shows eight frames of that clip from the side.
"""
import math
import struct
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Quaternion, Vector

here = Path(__file__).resolve().parent
voxels = here.parents[1]/'Content/Voxels'
wanted = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
names = ('Idle', 'Walk', 'Gallop', 'Rear')

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
mat = bpy.data.materials.new('Pigment')
mat.use_nodes = True
nodes, links = mat.node_tree.nodes, mat.node_tree.links
paint = nodes.new('ShaderNodeVertexColor')
paint.layer_name = 'Col'
links.new(paint.outputs[0], nodes['Principled BSDF'].inputs['Base Color'])
nodes['Principled BSDF'].inputs['Roughness'].default_value = .85
meshes = {}


def load(name):
    if name not in meshes:
        raw = (voxels/f'{name}.vxm').read_bytes()
        verts, faces, colors = [], [], []
        for f in struct.iter_unpack('<9f4B', raw[4:]):
            n = len(verts)
            verts += [f[:3], f[3:6], f[6:9]]
            faces.append((n, n+2, n+1))
            colors += [c/255 for c in f[9:13]]*3
        data = bpy.data.meshes.new(name)
        data.from_pydata(verts, [], faces)
        data.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER').data.foreach_set(
            'color', [c for loop in data.loops for c in colors[loop.vertex_index*4:loop.vertex_index*4+4]])
        data.materials.append(mat)
        meshes[name] = data
    return meshes[name]


def node(name, parent, data=None, at=(0, 0, 0), scale=(1, 1, 1)):
    obj = bpy.data.objects.new(name, load(data) if data else None)
    scene.collection.objects.link(obj)
    obj.parent = parent
    obj.rotation_mode = 'QUATERNION'
    obj.location = at
    obj.scale = scale
    return obj


def stage(x, y, turn):
    """Unreal's axes seen the right way round, with the animal heading turn degrees from the right of the sheet."""
    root = bpy.data.objects.new('Stage', None)
    scene.collection.objects.link(root)
    root.matrix_world = Matrix.Translation((x, y, 0)) @ Matrix(((0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))) @ Matrix.Rotation(math.radians(turn), 4, 'Z')
    return root


class Beast:
    def __init__(self, coat, parent):
        lines = (voxels/f'Horse/{coat}.txt').read_text().split('\n')
        head = list(map(int, lines[0].split()))
        self.counts = dict(zip(names, head[1:]))
        self.parts = [p for p in lines[1:] if p]
        self.data = list(struct.iter_unpack('<10f', (voxels/f'Horse/{coat}.poses').read_bytes()))
        self.root = parent
        self.nodes = [node(p, parent, f'Horse/{p}') for p in self.parts]
        self.saddle = self.nodes[self.parts.index(f'{coat}.saddle')]

    def pose(self, clip, u):
        first = 0
        for n in names:
            if n == clip:
                break
            first += self.counts[n]
        row = (first+round(u*(self.counts[clip]-1)))*len(self.parts)
        for obj, v in zip(self.nodes, self.data[row:row+len(self.parts)]):
            obj.location = v[:3]
            obj.rotation_quaternion = (v[6], v[3], v[4], v[5])
            obj.scale = v[7:]


order = ['Hips', 'Torso', 'Head', 'Arm0', 'Forearm0', 'Hand0', 'Arm1', 'Forearm1', 'Hand1', 'Thigh0', 'Shin0', 'Foot0', 'Thigh1', 'Shin1', 'Foot1']


class Rider:
    def __init__(self, saddle):
        self.clips = self.read()
        j = self.joints = {}
        j['Hips'] = node('Hips', saddle)
        j['Torso'] = node('Torso', j['Hips'])
        j['Head'] = node('Head', j['Torso'], at=(0, 0, 144))
        folk = 'Folk/Mira.'
        node('Pelvis', j['Hips'], folk+'Hips')
        node('Chest', j['Torso'], folk+'Torso', (0, 0, 101))
        node('Face', j['Head'], folk+'Head')
        for s in (0, 1):
            y = 1 if s else -1
            j[f'Arm{s}'] = node('Arm', j['Torso'], folk+'Arm', (0, 17*y, 140), (1, y, 1))
            j[f'Forearm{s}'] = node('Forearm', j[f'Arm{s}'], folk+'Forearm', (-2, 5, -29))
            j[f'Hand{s}'] = node('Hand', j[f'Forearm{s}'], None, (-7, 7, -22))
            j[f'Thigh{s}'] = node('Thigh', j['Hips'], folk+'Thigh', (0, 11*y, 0), (1, y, 1))
            j[f'Shin{s}'] = node('Shin', j[f'Thigh{s}'], folk+'Shin', (0, 0, -48))
            j[f'Foot{s}'] = node('Foot', j[f'Shin{s}'], folk+'Foot', (0, 0, -42))

    def read(self):
        raw = (voxels/'Heir/riding.bin').read_bytes()
        _, count, parts, _ = struct.unpack_from('<4s3i', raw)
        at, out = 32, {}
        for _ in range(count):
            name, frames, *_ = struct.unpack_from('<32si2fi', raw, at)
            at += 48
            rows = []
            for _ in range(frames):
                v = struct.unpack_from(f'<{parts*4+3}f', raw, at)
                at += (parts*4+3)*4
                rows.append(([Quaternion((v[i+3], v[i], v[i+1], v[i+2])) for i in range(0, parts*4, 4)], Vector(v[-3:])))
            out[name.rstrip(b'\0').decode()] = rows
        return out

    def pose(self, clip, u):
        rows = self.clips[clip]
        quats, shift = rows[round(u*(len(rows)-1))]
        for n, q in zip(order, quats):
            self.joints[n].rotation_quaternion = q
        self.joints['Hips'].location = shift
        self.joints['Torso'].location = quats[1] @ Vector((0, 0, -101))


def look(pitch, yaw, width, centre, res):
    data = bpy.data.cameras.new('Camera')
    data.type, data.ortho_scale, data.clip_end = 'ORTHO', width, 20000
    cam = bpy.data.objects.new('Camera', data)
    scene.collection.objects.link(cam)
    cam.rotation_euler = (math.radians(90-pitch), 0, math.radians(yaw))
    cam.location = Vector(centre)+cam.rotation_euler.to_matrix() @ Vector((0, 0, 4000))
    scene.camera = cam
    scene.render.resolution_x, scene.render.resolution_y = res


def light(samples):
    world = bpy.data.worlds.new('Sky')
    world.use_nodes = True
    world.node_tree.nodes['Background'].inputs[0].default_value = (.62, .74, .92, 1)
    world.node_tree.nodes['Background'].inputs[1].default_value = .75
    scene.world = world
    sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN'))
    sun.data.energy, sun.data.angle, sun.data.color = 3.4, .03, (1, .9, .76)
    sun.rotation_euler = (math.radians(44), 0, math.radians(-38))
    scene.collection.objects.link(sun)
    bpy.ops.mesh.primitive_plane_add(size=40000)
    ground = bpy.context.object
    grass = bpy.data.materials.new('Grass')
    grass.use_nodes = True
    grass.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.33, .4, .19, 1)
    ground.data.materials.append(grass)
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.view_settings.view_transform = 'Standard'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'METAL'
    prefs.get_devices()
    for d in prefs.devices:
        d.use = True
    scene.cycles.device = 'GPU'


def shoot(path):
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    print('Sheet', path.name)


light(14)
ridden = (voxels/'Heir/riding.bin').exists()
kept = set(scene.objects)
for what in wanted or ('Coats', *names):
    for obj in set(scene.objects)-kept:
        bpy.data.objects.remove(obj)
    if what == 'Coats':
        spots = [('Bay', 0, 0, 160, 'Idle', .02, 1), ('Grey', 340, 0, 215, 'Walk', .3, 1), ('Black', 690, 0, 300, 'Idle', .5, 0),
                 ('Grey', 0, -430, 90, 'Idle', .8, 0), ('Black', 340, -430, 130, 'Gallop', .3, 1), ('Bay', 690, -430, 180, 'Rear', .5, 1)]
        for coat, x, y, turn, clip, u, rider in spots:
            b = Beast(coat, stage(x, y, turn))
            b.pose(clip, u)
            if rider and ridden:
                Rider(b.saddle).pose({'Idle': 'Ride', 'Rear': 'RideRear'}.get(clip, 'Ride'+clip), u)
        look(49, 0, 1080, (345, -190, 60), (1600, 1180))
    else:
        for i in range(8):
            b = Beast('Bay', stage((i % 4)*330, -(i//4)*700, 90))
            b.pose(what, i/8 if what != 'Rear' else i/7)
            if ridden:
                Rider(b.saddle).pose({'Idle': 'Ride'}.get(what, 'Ride'+what), i/8 if what != 'Rear' else i/7)
        look(22, 0, 1340, (495, -350, 60), (1800, 960))
    shoot(here/f'Horse{what}.png')
