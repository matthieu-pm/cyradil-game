"""Photographs every biome as a small dressed patch, and the gathering models side by side."""
import math
import random
from pathlib import Path

import bpy
from mathutils import Vector
from blocks import scene, rgba, mat
import blocks

here = Path(__file__).resolve().parent
W, D = 22, 15


def glowing():
    glow = mat.copy()
    glow.name = 'Glow'
    nodes = glow.node_tree.nodes
    paint = next(n for n in nodes if n.type == 'VERTEX_COLOR')
    bsdf = nodes.get('Principled BSDF')
    glow.node_tree.links.new(paint.outputs[0], bsdf.inputs['Emission Color'])
    bsdf.inputs['Emission Strength'].default_value = 1.6
    return glow


def place(name, x, y, z, turn, size):
    made = []
    for part in (name, name+'Glow'):
        source = bpy.data.objects.get(part)
        if source:
            obj = bpy.data.objects.new(part+' site', source.data)
            scene.collection.objects.link(obj)
            obj.location, obj.rotation_euler, obj.scale = (x, y, z), (0, 0, turn), (size,)*3
            made.append(obj)
    return made


def floor(cx, cy, w, d, tones, rng):
    for i in range(-w//2, w//2+w % 2):
        for j in range(-d//2, d//2+d % 2):
            wave = math.sin(i/4+j/6)+math.cos(j/3-i/7)
            k = max(0, min(len(tones)-1, round((len(tones)-1)/2+wave*.7+rng.uniform(-1.2, 1.2))))
            n = len(blocks.verts)
            x, y = cx+i*100, cy+j*100
            blocks.verts.extend([(x, y, 0), (x+100, y, 0), (x+100, y+100, 0), (x, y+100, 0)])
            blocks.faces.append((n, n+1, n+2, n+3))
            blocks.colors.extend(rgba(tones[k])*4)


def patch(nature, biome, cx, cy):
    rng = random.Random(biome)
    ground, cliff, shore, _ = nature.land[biome]
    floor(cx, cy, W, D, ground.split(), rng)
    blocks.mesh('Floor '+biome)
    made, taken = [], []
    for name, dense, close in nature.growth(biome):
        kind, trunk, _ = nature.book[name]
        count = max(1 if dense > .1 else 0, round(dense*W*D/100))
        hearts = [(rng.uniform(-W/2, W/2), rng.uniform(-D/2, D/2)) for _ in range(max(1, count//7))]
        room = {'tree': 3.1, 'bush': 1.6, 'rock': 1.5, 'cover': .35}[kind]
        for i in range(count):
            for _ in range(60):
                if rng.random() < close:
                    a, b = rng.choice(hearts)
                    x, y = rng.gauss(a, 1.9), rng.gauss(b, 1.9)
                else:
                    x, y = rng.uniform(-W/2, W/2), rng.uniform(-D/2, D/2)
                if close == 0:
                    x, y = (round(x/4.4)*4.4, round(y/3.6)*3.6) if kind == 'tree' else (round(x/2.5)*2.5, round(y/2.4)*2.4)
                if abs(x) < W/2-.4 and abs(y) < D/2-.4 and all(math.hypot(x-p, y-q) > (room+r)/2 for p, q, r in taken):
                    break
            else:
                continue
            taken.append((x, y, room))
            made += place(name, cx+x*100, cy+y*100, 0, 0 if name == 'Vine' else rng.uniform(0, math.tau), rng.uniform(.85, 1.15))
    return made


def look(x, y, scale, w, h, path, samples=20):
    camera = scene.camera
    aim = Vector((x, y, 0))
    camera.location = aim+Vector((0, -math.cos(math.radians(49)), math.sin(math.radians(49))))*9000
    camera.rotation_euler = (aim-camera.location).to_track_quat('-Z', 'Y').to_euler()
    camera.data.ortho_scale = scale
    scene.render.resolution_x, scene.render.resolution_y = w, h
    scene.cycles.samples = samples
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def stage():
    glow = glowing()
    for obj in scene.objects:
        if obj.name.endswith('Glow'):
            obj.data.materials[0] = glow
    sun = bpy.data.lights.new('Sun', 'SUN')
    sun.energy, sun.angle, sun.color = 3.9, .03, (1, .9, .78)
    lamp = bpy.data.objects.new('Sun', sun)
    scene.collection.objects.link(lamp)
    lamp.rotation_euler = Vector((.3, .44, -.85)).to_track_quat('-Z', 'Y').to_euler()
    world = scene.world or bpy.data.worlds.new('Sky')
    scene.world = world
    world.use_nodes = True
    world.node_tree.nodes['Background'].inputs[0].default_value = (.62, .7, .95, 1)
    world.node_tree.nodes['Background'].inputs[1].default_value = .42
    scene.camera = bpy.data.objects.new('View', bpy.data.cameras.new('View'))
    scene.collection.objects.link(scene.camera)
    scene.camera.data.type = 'ORTHO'
    scene.camera.data.clip_end = 60000
    scene.render.engine = 'CYCLES'
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 3
    scene.view_settings.view_transform = 'Standard'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    try:
        prefs.compute_device_type = 'METAL'
        prefs.get_devices()
        for device in prefs.devices:
            device.use = True
        scene.cycles.device = 'GPU'
    except TypeError:
        pass


def render(nature, only):
    stage()
    names = [n for n in only if n in nature.BIOMES] or nature.BIOMES
    wide = 4 if len(names) > 6 else 3 if len(names) > 4 else min(2, len(names))
    gap_x, gap_y = W*100+150, 2400
    rows = math.ceil(len(names)/wide)
    for i, biome in enumerate(n for n in names if n in nature.BIOMES):
        patch(nature, biome, (i % wide)*gap_x, -(i//wide)*gap_y)
    if not only or 'Nodes' in only:
        nodes = [n for n, (kind, *_) in nature.book.items() if kind == 'node']
        rng = random.Random(5)
        for i, name in enumerate(nodes):
            x, y = 60000+(i % 8)*330, -(i//8)*400
            place(name, x, y, 0, 0, 1)
        floor(60000+7*165, -400, 30, 15, ['8f9468', '979c6e', '9fa474'], rng)
        blocks.mesh('Shelf')
        look(60000+7*165, -350, 2720, 1800, 680, here/'Gathering.png')
        # As the camera sees them from 25 metres.
        look(60000+7*165, -380, 2550*1.6, 1440, 700, '/tmp/ct/nature/far.png')
    if not only or set(only) & set(nature.BIOMES):
        w = wide*gap_x
        path = here/'Nature.png' if not only else '/tmp/ct/nature/some.png'
        px = 2000 if not only else 1900
        tall = rows*gap_y*math.sin(math.radians(49))+500
        look((wide-1)*gap_x/2, -(rows-1)*gap_y/2+180, max(w, tall), px if w >= tall else round(px*w/tall), round(px*tall/w) if w >= tall else px, path)
