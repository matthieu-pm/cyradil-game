"""Build one gear slot, export its meshes and render a preview.

blender -b --factory-startup --python-exit-code 1 -P Art/gear/sheet.py -- <slot> [--focus N] [--body 1] [--no-export]

Without --focus it exports the slot's 32 new items to Content/Voxels and renders
Art/gear/<slot>.png, one row per tier. --focus N renders item N on its own from
three angles into /tmp/cyradil-gear/<slot>-N.png and skips the export.
"""
import bpy
import math
import struct
import sys
from pathlib import Path
from mathutils import Vector, Matrix

here = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(here))
from export import save
from blocks import (scene, mat, nodes, paint, bsdf, rgba, verts, faces, colors,
                    box, mesh, block, light, crest, pick, rand, oak, slate, stone,
                    dark, iron, gold, brass, teal, jade, wine, moss)

COUNT = 32
TIERS = ('Common', 'Rare', 'Epic', 'Legendary')
# first new index, meshes per item (name, mirrored copy), meshes replaced on the mannequin
SLOTS = {
    'head': (4, [('Hood{}', 0)], ['Hood0']),
    'cloak': (4, [('Cape{}', 0), ('Train{}', 0)], ['Cape0', 'Train0']),
    'torso': (3, [('Tunic{}{body}', 0), ('Panel{}0', 0), ('Panel{}1', 0), ('Sleeve{}', 0), ('Sleeve{}', 1)],
              ['Tunic00', 'Panel00', 'Panel01', 'Sleeve0', 'Hood0', 'Cape0', 'Train0']),
    'hands': (3, [('Glove{}', 0), ('Glove{}', 1)], ['Glove0']),
    'feet': (3, [('Boot{}', 0), ('Boot{}', 1), ('Foot{}', 0), ('Foot{}', 1)], ['Boot0', 'Foot0']),
}
WEAPONS = ('staff', 'longsword', 'scepter', 'dirk', 'bow')
for kind, name in enumerate(WEAPONS):
    # Weapon5-11 are the legendary swords.
    SLOTS[name] = (12 + kind*COUNT, [('Weapon{}', 0)], [])

args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
slot = args[0]
focus = int(args[args.index('--focus')+1]) if '--focus' in args else None
body = int(args[args.index('--body')+1]) if '--body' in args else 0
first, pieces, swapped = SLOTS[slot]
weapon = slot in WEAPONS

GEAR_ONLY = (slot,)
exec(compile((here / 'hero.py').read_text(), str(here / 'hero.py'), 'exec'))
bpy.context.view_layer.update()
for name in ('Hall', 'Dummy', 'Spark'):
    if name in bpy.data.objects:
        bpy.data.objects[name].hide_render = True

items = list(range(first, first+COUNT)) if focus is None else [focus]
objects = bpy.data.objects
missing = [p.format(i, body=body) for i in items for p, _ in pieces if p.format(i, body=body) not in objects]
if slot == 'torso':
    missing += [f'Tunic{i}{b}' for i in items for b in (0, 1) if f'Tunic{i}{b}' not in objects]
if slot in ('longsword', 'dirk'):
    missing += [f'Scabbard{i}' for i in items if f'Scabbard{i}' not in objects]
assert not missing, f'missing meshes: {missing}'

if focus is None and '--no-export' not in args:
    folder = here.parent / 'Content/Voxels'
    names = {p.format(i, body=b) for i in items for p, _ in pieces for b in (0, 1)}
    if slot in ('longsword', 'dirk'):
        names |= {f'Scabbard{i}' for i in items}
    for name in sorted(names):
        save(objects[name], folder)
        raw = (folder / (name+'.vxm')).read_bytes()
        for face in struct.iter_unpack('<9f4B', raw[4:]):
            assert all(math.isfinite(n) for n in face), name
            assert len({face[i:i+3] for i in range(0, 9, 3)}) == 3, f'{name} has a degenerate triangle'
    print(f'Exported {len(names)} meshes for {slot}')


def bounds(obj):
    points = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    return [round(min(p[k] for p in points), 1) for k in range(3)] + [round(max(p[k] for p in points), 1) for k in range(3)]


reference = {'head': 'Hood0', 'cloak': 'Cape0', 'torso': f'Tunic0{body}', 'hands': 'Glove0', 'feet': 'Boot0'}
if weapon:
    reference[slot] = f'Weapon{WEAPONS.index(slot)}'
print('reference', reference[slot], bounds(objects[reference[slot]]))
for i in items:
    print(i, '  '.join(f'{p.format(i, body=body)} {bounds(objects[p.format(i, body=body)])}' for p, m in pieces if not m))

# The mannequin is everything the hero scene shows by default, minus the pieces this slot replaces.
gone = {objects[n].data.name for n in swapped}
if weapon:
    gone |= {objects['Weapon4'].data.name, objects['PreviewString'].data.name}
mannequin = [o for o in scene.objects if o.type == 'MESH' and not o.hide_render and o.data.name not in gone]
if slot == 'torso':
    # New torso pieces replace the starter belt and chest straps with their own waist.
    mannequin = [o for o in mannequin if o.data.name != objects['Belt0'].data.name]
for o in scene.objects:
    o.hide_render = True


def place(obj, pose, mirror=False, local=False):
    copy = obj.copy()
    scene.collection.objects.link(copy)
    world = Matrix() if local else obj.matrix_world.copy()
    if mirror:
        world = Matrix.Scale(-1, 4, Vector((1, 0, 0))) @ world
    copy.matrix_world = pose @ world
    copy.hide_render = False
    copy.hide_set(False)
    copy['preview'] = True
    return copy


def dress(i, pose):
    if weapon:
        # Weapons are drawn in their own mesh frame; bows turn so the limbs face the camera.
        turn = pose @ Matrix.Rotation(math.radians(90 if slot == 'bow' else 0), 4, 'Z')
        place(objects[f'Weapon{i}'], turn, local=True)
        if slot == 'bow':
            place(objects['PreviewString'], turn, local=True)
        return
    for o in mannequin:
        place(o, pose)
    for p, m in pieces:
        place(objects[p.format(i, body=body)], pose, m)


facing = 200 if slot == 'cloak' else 22
if weapon:
    height = {'staff': 235, 'longsword': 125, 'scepter': 235, 'dirk': 80, 'bow': 145}[slot]
    width = {'staff': 34, 'longsword': 30, 'scepter': 32, 'dirk': 22, 'bow': 40}[slot]
else:
    height, width = 235, 82
if focus is None:
    for n, i in enumerate(items):
        row, col = divmod(n, 8)
        pose = Matrix.Translation(((col-3.5)*width, 0, (3-row)*height))
        if not weapon:
            pose = pose @ Matrix.Rotation(math.radians(facing), 4, 'Z') @ Matrix.Translation((0, 240, 0))
        dress(i, pose)
    span = (8*width, 4*height)
else:
    angles = (25, 120, 205) if not weapon else (0, 90, 35)
    for n, angle in enumerate(angles):
        pose = Matrix.Translation(((n-1)*width*1.4, 0, 0)) @ Matrix.Rotation(math.radians(angle), 4, 'Z')
        if not weapon:
            pose = pose @ Matrix.Translation((0, 240, 0))
        dress(focus, pose)
        if slot in ('longsword', 'dirk') and n == 2:
            place(objects[f'Scabbard{focus}'], Matrix.Translation((width*1.4, 0, 0)) @ pose, local=True)
    span = (3*width*1.4 + (width*1.4 if slot in ('longsword', 'dirk') else 0), height)

shown = [o for o in scene.objects if o.type == 'MESH' and not o.hide_render]
low = Vector([min(bounds(o)[k] for o in shown) for k in range(3)])
high = Vector([max(bounds(o)[k+3] for o in shown) for k in range(3)])
centre = (low+high)/2

scene.world = bpy.data.worlds.new('Studio')
scene.world.color = (.34, .36, .44)
sun = bpy.data.objects.new('Key', bpy.data.lights.new('Key', 'SUN'))
sun.data.energy = 3.2
sun.data.angle = .2
sun.rotation_euler = (.75, -.35, .35)
scene.collection.objects.link(sun)
camera = bpy.data.objects.new('Sheet', bpy.data.cameras.new('Sheet'))
scene.collection.objects.link(camera)
scene.camera = camera
camera.data.type = 'ORTHO'
camera.data.clip_end = 20000
aspect = (high.x-low.x+40)/(high.z-low.z+40)
camera.data.ortho_scale = max(high.x-low.x, high.z-low.z)+40
camera.location = centre + Vector((0, -2000, 300))
camera.rotation_euler = (centre-camera.location).to_track_quat('-Z', 'Y').to_euler()
backdrop = bpy.data.objects.new('Paper', bpy.data.meshes.new('Paper'))
backdrop.data.from_pydata([(-1, 0, -1), (1, 0, -1), (1, 0, 1), (-1, 0, 1)], [], [(0, 1, 2, 3)])
backdrop.scale = (6000, 1, 6000)
backdrop.location = (centre.x, high.y+400, centre.z)
paper = bpy.data.materials.new('Paper')
paper.use_nodes = True
glow = paper.node_tree.nodes.get('Principled BSDF')
glow.inputs['Emission Color'].default_value = (.83, .85, .9, 1)
glow.inputs['Emission Strength'].default_value = 1
backdrop.data.materials.append(paper)
backdrop.visible_diffuse = backdrop.visible_glossy = backdrop.visible_shadow = False
scene.collection.objects.link(backdrop)
scene.render.engine = 'CYCLES'
scene.cycles.samples = 12
scene.view_settings.look = 'AgX - High Contrast'
long_side = 2000 if focus is None else 1500
scene.render.resolution_x = round(long_side*min(1, aspect))
scene.render.resolution_y = round(long_side*min(1, 1/aspect))
if focus is None:
    target = here / 'gear' / (slot + '.png')
else:
    target = Path('/tmp/cyradil-gear') / f'{slot}-{focus}.png'
    target.parent.mkdir(exist_ok=True)
scene.render.filepath = str(target)
bpy.ops.render.render(write_still=True)
print('Rendered', target)
