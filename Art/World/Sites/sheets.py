"""Contact sheets seen the way the game's camera sees the world: looking north, 49 degrees down."""
import math

import bpy
from mathutils import Vector

from blocks import mat, rgba, scene

pitch = math.radians(49)
grounds = {'Boss grounds': 'c5cbd2', 'Water': '4b8190'}

def stage():
    """One sun, a soft sky, and materials that hide back faces, as the game does."""
    tree = mat.node_tree
    nodes, links = tree.nodes, tree.links
    paint, bsdf = nodes['Color Attribute'], nodes['Principled BSDF']
    out = nodes['Material Output']
    back, mixer, side = nodes.new('ShaderNodeBsdfTransparent'), nodes.new('ShaderNodeMixShader'), nodes.new('ShaderNodeNewGeometry')
    links.new(side.outputs['Backfacing'], mixer.inputs[0])
    links.new(bsdf.outputs[0], mixer.inputs[1])
    links.new(back.outputs[0], mixer.inputs[2])
    links.new(mixer.outputs[0], out.inputs[0])
    shine = bpy.data.materials.new('Shine')
    shine.use_nodes = True
    glow = shine.node_tree.nodes
    paint = glow.new('ShaderNodeVertexColor')
    paint.layer_name = 'Pigment'
    lamp = glow.new('ShaderNodeEmission')
    lamp.inputs[1].default_value = 1.7
    shine.node_tree.links.new(paint.outputs[0], lamp.inputs[0])
    shine.node_tree.links.new(lamp.outputs[0], glow['Material Output'].inputs[0])
    world = bpy.data.worlds.new('Sky')
    world.use_nodes = True
    world.node_tree.nodes['Background'].inputs[0].default_value = (.62, .74, 1, 1)
    world.node_tree.nodes['Background'].inputs[1].default_value = .75
    scene.world = world
    sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN'))
    sun.data.energy = 3.4
    sun.data.color = (1, .93, .8)
    sun.data.angle = .03
    sun.rotation_euler = (math.radians(42), math.radians(-30), 0)
    scene.collection.objects.link(sun)
    camera = bpy.data.objects.new('View', bpy.data.cameras.new('View'))
    camera.data.type = 'ORTHO'
    camera.data.clip_end = 1e6
    scene.collection.objects.link(camera)
    scene.camera = camera
    scene.render.engine = 'CYCLES'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    try:
        prefs.compute_device_type = 'METAL'
        prefs.get_devices()
        for device in prefs.devices:
            device.use = True
        scene.cycles.device = 'GPU'
    except TypeError:
        pass
    scene.cycles.samples = 12
    scene.cycles.use_denoising = True
    scene.view_settings.view_transform = 'Standard'
    return camera, shine


def label(text, at, size, made):
    curve = bpy.data.curves.new(text, 'FONT')
    curve.body = text
    curve.size = size
    curve.align_x = 'CENTER'
    curve.materials.append(ink())
    obj = bpy.data.objects.new(text, curve)
    obj.location = at
    obj.rotation_euler = (math.pi/2-pitch, 0, 0)
    scene.collection.objects.link(obj)
    made.append(obj)


def ink():
    found = bpy.data.materials.get('Ink')
    if not found:
        found = bpy.data.materials.new('Ink')
        found.use_nodes = True
        n = found.node_tree
        e = n.nodes.new('ShaderNodeEmission')
        e.inputs[0].default_value = (1, 1, 1, 1)
        n.links.new(e.outputs[0], n.nodes['Material Output'].inputs[0])
    return found


def figure(x, y, made):
    """Somebody the hero's height, for scale."""
    from . import tools
    tools.box(x, y, 45, 34, 20, 90, '3b4a63')
    tools.box(x, y, 118, 46, 26, 58, '7b3b3f')
    tools.box(x, y-2, 164, 28, 28, 32, 'e2b48c')
    tools.box(x, y+2, 180, 32, 32, 12, '5a3a28')
    made.append(tools.mesh('Figure'))


camera = shine = None


def shoot(path, centre, width, height, pixels=1500):
    camera.data.ortho_scale = max(width, height)
    camera.rotation_euler = (math.pi/2-pitch, 0, 0)
    camera.location = Vector(centre)-Vector((0, math.cos(pitch), -math.sin(pitch)))*200000
    scene.render.resolution_x = pixels
    scene.render.resolution_y = round(pixels*height/width)
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def floor(color, made):
    data = bpy.data.meshes.new('Floor')
    s = 90000
    data.from_pydata([(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], [], [(0, 1, 2, 3)])
    data.color_attributes.new(name='Pigment', type='BYTE_COLOR', domain='CORNER').data.foreach_set('color', rgba(color)*4)
    data.materials.append(mat)
    obj = bpy.data.objects.new('Floor', data)
    scene.collection.objects.link(obj)
    made.append(obj)


def begin():
    global camera, shine
    if not camera:
        camera, shine = stage()
    for obj in scene.objects:
        if obj.type in ('MESH', 'FONT'):
            obj.hide_render = True


def sheet(title, chosen, path, wrap=None):
    """Pieces in rows, each row far enough back that nothing hides what stands behind it."""
    begin()
    made = []
    lean = math.cos(pitch)/math.sin(pitch)
    entries = [(name, objs, *map(int, size)) for name, objs, size, _ in chosen]
    gap = max(90, sum(e[3] for e in entries)/len(entries)*.22)
    area = sum((w+gap)*(d*math.sin(pitch)+h*math.cos(pitch)+gap*1.6) for _, _, d, w, h in entries)
    limit = wrap or max(max(e[3] for e in entries)+gap, math.sqrt(area*1.75))
    rows, width = [[]], 0
    for e in entries:
        if width+e[3]+gap > limit*1.06 and rows[-1]:
            rows.append([])
            width = 0
        rows[-1].append(e)
        width += e[3]+gap
    text = limit*.0125
    widest = max(sum(e[3]+gap for e in row) for row in rows)
    back, top = 0, 0
    for k, row in enumerate(rows):
        deep = max(e[2] for e in row)
        # The tallest piece's top must stay below the label of the row behind.
        back -= max(e[4]*lean*.8+e[2]/2 for e in row) if k else 0
        if not k:
            top = max(e[4]*lean+e[2]/2 for e in row)
        x = -sum(e[3]+gap for e in row)/2
        for name, objs, d, w, h in row:
            for obj in objs:
                obj.location.x, obj.location.y = x+gap/2+w/2, back
                obj.hide_render = False
                if obj.name.endswith('Glow'):
                    obj.data.materials[0] = shine
            label(name, (x+gap/2+w/2, back-deep/2-text*2.2, 3), text*1.25, made)
            figure(x+gap/2+w+gap*.3, back-d*.42, made)
            x += w+gap
        back -= deep/2+text*4.5
    floor(grounds.get(title, '8c9464'), made)
    high, low = top+gap*.4, back
    shoot(path, (0, (high+low)/2, 0), widest+gap*.6, (high-low)*math.sin(pitch))
    for obj in made:
        obj.hide_render = True
    print('Sheet', path.name)
