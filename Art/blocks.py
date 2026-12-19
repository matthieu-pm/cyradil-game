import bpy
import random

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.scale_length = 0.01
random.seed(762)
pick = random.choice
rand = random.randint
mat = bpy.data.materials.new('Pigment')
mat.use_nodes = True
nodes = mat.node_tree.nodes
paint = nodes.new('ShaderNodeVertexColor')
paint.layer_name = 'Pigment'
bsdf = nodes.get('Principled BSDF')
mat.node_tree.links.new(paint.outputs[0], bsdf.inputs['Base Color'])
bsdf.inputs['Roughness'].default_value = 0.85


def rgba(code):
    return tuple((v/255)**2.2 for v in bytes.fromhex(code)) + (1.0,)


verts, faces, colors = [], [], []


def box(x, y, z, w, d, h, color):
    n = len(verts)
    verts.extend((x+i*w/2, y+j*d/2, z+k*h/2)
                 for k in (-1, 1) for j in (-1, 1) for i in (-1, 1))
    faces.extend(tuple(n+i for i in f) for f in (
        (0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4),
        (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)))
    colors.extend(rgba(color) * 24)


def mesh(name, pos=(0, 0, 0), hidden=False):
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    data.update()
    data.color_attributes.new(name='Pigment', type='BYTE_COLOR', domain='CORNER').data.foreach_set('color', colors)
    data.materials.append(mat)
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    obj.location = pos
    obj.hide_render = hidden
    obj.hide_set(hidden)
    verts.clear()
    faces.clear()
    colors.clear()
    return obj


def block(x, y, w, d, h=220):
    obj = bpy.data.objects.new('Barrier', None)
    scene.collection.objects.link(obj)
    obj.empty_display_type = 'CUBE'
    obj.location = x, y, h/2
    obj.scale = w/2, d/2, h/2
    obj.hide_render = True
    obj.hide_set(True)
    return obj


def light(pos, tint, watts, size):
    data = bpy.data.lights.new('Glow', 'POINT')
    data.energy = watts * 10000
    data.color = rgba(tint)[:3]
    data.shadow_soft_size = size
    obj = bpy.data.objects.new('Glow', data)
    scene.collection.objects.link(obj)
    obj.location = pos


oak = ['754337', '864c38', '93583b', '6d4036', '814635']
slate = ['424556', '565767', '646273', '555369', '484c62']
stone = ['777582', '827987', '8c8490', '696a7a']
dark, iron, gold, brass = '392734', '343345', 'ffc573', 'b97743'
teal, jade, wine = '154453', '368b87', '9c3943'
moss = ['345849', '6d904e', '829a51', '426b51']


def crest(x, y, z, unit):
    for j, row in enumerate(['...#...', '..###..', '.##.##.', '##...##',
                             '.##.##.', '..###..', '#..#..#', '.#####.', '...#...']):
        for i, c in enumerate(row):
            if c == '#':
                box(x+(i-3)*unit, y, z+(4-j)*unit, unit, 4, unit, gold)
