"""Sculpt permanent character variants from the rigged adventurer meshes."""

from dataclasses import dataclass
from math import radians
from pathlib import Path
import sys

import bpy
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
import fit
from tailoring import Details

root = here.parents[1]
stage = root / '.artifacts/showcase'
stage.mkdir(parents=True, exist_ok=True)
sources = here / 'Travelers'


@dataclass(frozen=True)
class Pair:
    name: str
    people: str
    cloth: str
    face: str
    hair: str
    eyes: str
    width: float
    height: float
    build: float
    cut: int
    boot: int
    scarf: str
    style: str


# Mantle, tunic, sleeves, trim, leather and breeches. Each portrait has its own pigments.
pairs = [
    Pair(
        'Courier',
        'Finn Nessa',
        '963c2b e7d1a7 dbba89 e5a546 713b24 3c3942',
        'e6ad7e c78358',
        'ad5128 4a2921',
        '437454 367274',
        0.92,
        -0.9,
        0.94,
        0,
        1,
        'tie',
        'windswept',
    ),
    Pair(
        'Forester',
        'Alden Runa',
        '345339 88653b cfaf76 99a365 4e3023 353931',
        'b27651 e4af86',
        '32251f 9c4624',
        '7c5524 52735b',
        1.14,
        1.1,
        1.11,
        9,
        5,
        'open',
        'braids',
    ),
    Pair(
        'Mariner',
        'Ivo Mira',
        '28545b 437883 d2c5a1 c7b585 583829 263847',
        '784336 96543a',
        '241e23 2a2022',
        '815130 97623f',
        1.04,
        -0.2,
        1.03,
        4,
        -4,
        'wrap',
        'curls',
    ),
    Pair(
        'Scribe',
        'Lys Orris',
        '4c3b58 352d43 a89799 b69355 39272a 282538',
        'f0c3a2 b88062',
        'af8856 30262c',
        '486083 466d65',
        0.86,
        -1,
        0.91,
        25,
        0,
        'open',
        'knot',
    ),
    Pair(
        'Shepherd',
        'Tobin Edda',
        'b29772 775040 e7d4b8 754130 65422c 463733',
        '925c3e edbd93',
        '392520 c08a46',
        '634032 618678',
        1.13,
        0.3,
        1.13,
        13,
        3,
        'wool',
        'mop',
    ),
    Pair(
        'Guide',
        'Bram Liv',
        '354d66 584235 566b80 d4b895 50352c 303846',
        'ce8961 c18464',
        '81736b 9c8a7f',
        '547483 377080',
        1.19,
        1.25,
        1.14,
        18,
        8,
        'wool',
        'silver',
    ),
    Pair(
        'Vintner',
        'Perrin Alba',
        '733549 9e6347 f0d5aa d0a660 452623 47303a',
        'f1bd8c 713b29',
        '542728 211b20',
        '538565 925e29',
        1.02,
        -0.65,
        1.06,
        5,
        -2,
        'tie',
        'waves',
    ),
    Pair(
        'Pilgrim',
        'Ren Tala',
        'b78642 e4cfa3 a66b35 6b3825 744632 4b3830',
        '945338 c58954',
        '201b1a 482b24',
        '483024 57402e',
        0.87,
        0.05,
        0.97,
        29,
        1,
        'wrap',
        'crop',
    ),
    Pair(
        'Weaver',
        'Ellis Sana',
        '44687a 365662 b5c0ae d89965 73442d 31313c',
        'd7a47e e9b78e',
        'ae7e45 823124',
        '326777 427052',
        0.97,
        -0.45,
        0.95,
        15,
        4,
        'cowl',
        'part',
    ),
    Pair(
        'Wayfarer',
        'Cairn Maud',
        '483b36 806745 46423d b25734 382927 292624',
        'ad6a48 94614a',
        '2c2320 837770',
        '536449 995931',
        1.1,
        1,
        1.02,
        22,
        6,
        'cowl',
        'long',
    ),
]


def ramp(v, low, high):
    q = np.clip((v - low) / (high - low), 0, 1)
    return q * q * (3 - 2 * q)


def color(code):
    return np.array(tuple(bytes.fromhex(code)), dtype=float) / 255


def values(collection, attr, size, dtype=np.float32):
    data = np.empty(len(collection) * size, dtype)
    collection.foreach_get(attr, data)
    return data.reshape(-1, size)


def surface(mesh):
    # Average texture samples only at shared vertices, preserving the original UV islands.
    uv = values(mesh.uv_layers.active.data, 'uv', 2)
    tex = bpy.data.images['Color']
    w, h = tex.size
    pixels = np.empty(w * h * 4, np.float32)
    tex.pixels.foreach_get(pixels)
    samples = pixels.reshape(h, w, 4)[(uv[:, 1] * h).astype(int) % h, (uv[:, 0] * w).astype(int) % w, :3]
    indices = values(mesh.loops, 'vertex_index', 1, np.int32).ravel()
    total = np.bincount(indices, minlength=len(mesh.vertices))
    return (
        np.column_stack([np.bincount(indices, weights=c, minlength=len(total)) for c in samples.T])
        / np.maximum(total, 1)[:, None]
    )


def sculpt(coords, samples, pair, female):
    x, y, z = coords.T
    out = coords.copy()
    X, Y, Z = out.T
    side = np.sign(x)
    a = abs(x)
    eye = 140 if female else 147
    u = z - eye
    style = pair.style
    chin = 121 if female else 134
    head_scale = ramp(z, chin - 7, chin)
    X += x * (pair.width - 1) * 0.34 * head_scale
    Z += u * pair.height * 0.022 * head_scale
    shoulder = ramp(z, 80, 106) * ramp(z, chin - 2, chin - 15) * ramp(y, 15, 5)
    X += x * (pair.build - 1) * shoulder
    Y += y * (pair.build - 1) * 0.6 * shoulder
    # Change the cut of the mantle, rolled sleeves and boots on the skinned mesh itself.
    # Keep the mantle inside the shared fall pose. The longer split hems follow the legs.
    back = ramp(y, 7, 17) * ramp(z, 65, 84) * ramp(z, 116, 94)
    Z -= back * (pair.cut - 12) * 0.065
    sleeves = ramp(a, 17, 26) * ramp(z, 74, 96) * ramp(z, 115, 98) * ramp(y, 14, 6)
    Z -= sleeves * (pair.cut * 0.35 - 3)
    X += side * sleeves * (pair.cut * 0.09)
    leg = ramp(z, 16, 34) * ramp(z, 56, 39)
    Z += leg * pair.boot
    X += leg * (x - side * 15) * pair.boot * 0.016
    Y += leg * y * pair.boot * 0.018

    cape, shirt, sleeve, trim, boot, pants = map(color, pair.cloth.split())
    hair, skin, iris = [color(p.split()[int(female)]) for p in (pair.hair, pair.face, pair.eyes)]
    r, g, b = (np.clip(samples, 0, 1) ** (1 / 2.2) * 255).T
    light = (r + g + b) / 3
    rgb = np.ones_like(samples)

    def dye(mask, tone, base):
        rgb[mask] = (tone / color(base)) ** 1.1

    head = (z >= chin) | ((y > 19) & (z > 115) & female)
    flesh = (r > 180) & (r - b > 29) & (g - b > 8)
    cloth = (z > 65) & ~head
    cloak = cloth & (g >= r - 5) & (g - b > 5) & (light < 191) & ((z > 102) | (y > 6))
    linen = cloth & (light > 160) & ~flesh & ~cloak
    leather = (r - g > 8) & ~head & ~flesh
    dye(z < 43, boot, '533a2c')
    dye((z >= 39) & (z < 69) & (a < 25), pants, '33302e')
    dye(leather, boot, '503426')
    dye((z < 42) & (light > 150), trim * 0.77, '69584c')
    dye(linen, shirt, 'c2b8a9')
    dye(linen & (a > 17), sleeve, 'c2b8a9')
    dye(cloak, cape, '515445' if not female else '43503d')
    dye(flesh, skin, 'f4cba3')
    eyes = (abs(u) < 4.4) & (a < 13.7) & (a > 1.8) & (y < -9)
    pupil = eyes & (light < 118) & (y > (-17.6 if female else -16))
    rgb[pupil] = np.clip(iris / color('53352a'), 0.78, 1.18)
    strands = head & ~flesh & ~eyes & (r > g + 3) & (light < 165)
    # Keep the texture's light and shade without turning ash hair yellow.
    reference = color('493226' if not female else '483025')
    local = np.clip(samples[strands] / reference, 0.68, 1.6)
    shade = local.mean(axis=1, keepdims=True) ** 0.58
    rgb[strands] = (hair * shade / (reference * local)) ** 1.1
    band = head & (y > 7) & (z > 150) & (g > r)
    rgb[band] = np.clip(cape / color('44503d'), 0.6, 1.34)
    if style in ('crop', 'waves'):
        stripe = cloak & (abs((z - 0.34 * a) % 9 - 4) < 0.83)
        dye(stripe, trim, '59614d')
    if pair.cut > 13:
        dye(linen & (a < 2.8), trim * 0.84, 'c2b8a9')
    return out, np.clip(rgb / 5, 0, 1)


def material():
    mat = bpy.data.materials.new('Travel cloth')
    mat.use_nodes = True
    tree = mat.node_tree

    def node(kind, x, y):
        n = tree.nodes.new('ShaderNode' + kind)
        n.location = (x, y)
        return n

    def multiply(a, b, x, y):
        m = node('MixRGB', x, y)
        m.blend_type = 'MULTIPLY'
        m.inputs[0].default_value = 1
        tree.links.new(a, m.inputs[1])
        if isinstance(b, int):
            m.inputs[2].default_value = (b, b, b, 1)
        else:
            tree.links.new(b, m.inputs[2])
        return m.outputs[0]

    tex = node('TexImage', -1250, 350)
    tex.image = bpy.data.images['Color']
    tint = node('VertexColor', -1250, -100)
    tint.layer_name = 'Color'
    pigment = multiply(tint.outputs[0], tint.outputs[0], -825, -140)
    original = multiply(tex.outputs[0], 25, -825, 380)
    mask = node('MixRGB', -600, 280)
    mask.inputs[1].default_value = (1, 1, 1, 1)
    tree.links.new(tint.outputs[1], mask.inputs[0])
    tree.links.new(original, mask.inputs[2])
    result = multiply(pigment, mask.outputs[0], -350, 220)
    bsdf = tree.nodes.get('Principled BSDF')
    bsdf.inputs['Roughness'].default_value = 0.84
    tree.links.new(result, bsdf.inputs['Base Color'])
    return mat


def finish(body, rgb):
    mesh = body.data
    mesh.materials.clear()
    mesh.update()
    mesh.set_sharp_from_angle(angle=radians(38))
    mod = body.modifiers.new('Folds', 'WEIGHTED_NORMAL')
    mod.keep_sharp = True
    mod.weight = 65
    bpy.ops.object.modifier_move_to_index(modifier=mod.name, index=0)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    mesh = body.data
    paint = mesh.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT')
    data = np.column_stack((rgb, np.ones(len(rgb)))).astype(np.float32)
    paint.data.foreach_set('color', data.ravel())
    mesh.color_attributes.active_color = paint


def save(body, name, rig):
    rig.hide_set(False)
    rig.data.pose_position = 'REST'
    bpy.ops.object.select_all(action='DESELECT')
    body.select_set(True)
    rig.select_set(True)
    bpy.ops.export_scene.fbx(
        filepath=str(stage / f'SK_{name}.fbx'),
        use_selection=True,
        object_types={'ARMATURE', 'MESH'},
        add_leaf_bones=False,
        bake_anim=False,
        axis_forward='-Y',
        axis_up='Z',
        apply_unit_scale=True,
        use_mesh_modifiers=False,
        mesh_smooth_type='FACE',
        colors_type='LINEAR',
        path_mode='STRIP',
    )
    rig.data.pose_position = 'POSE'
    rig.hide_set(True)


def generate(female, start):
    base = 'AdventurerFemale' if female else 'Adventurer'
    bpy.ops.wm.open_mainfile(filepath=str(here / f'{base}.blend'))
    scene = bpy.context.scene
    original = bpy.data.objects[base]
    rig = original.parent
    rig.data.pose_position = 'REST'
    bpy.context.view_layer.objects.active = original
    if original.data.has_custom_normals:
        bpy.ops.mesh.customdata_custom_splitnormals_clear()
    fit.simplify(original, 198000, base, fitted=True)
    bpy.ops.object.vertex_group_normalize_all(lock_active=False)
    coords = values(original.data.vertices, 'co', 3)
    samples = surface(original.data)
    original.hide_render = True
    cloth = material()
    for i, pair in enumerate(pairs[start : start + 5]):
        name = pair.people.split()[int(female)]
        body = original.copy()
        body.data = original.data.copy()
        body.name = body.data.name = name
        scene.collection.objects.link(body)
        body.hide_render = False
        bpy.context.view_layer.objects.active = body
        shape, rgb = sculpt(coords, samples, pair, female)
        body.data.vertices.foreach_set('co', shape.ravel())
        finish(body, rgb)
        detail = Details()
        cape, shirt, _, trim, _, _ = map(color, pair.cloth.split())
        detail.hair(pair.style, color(pair.hair.split()[int(female)]), female)
        detail.collar(pair, female, cape, trim)
        detail.coat(pair, female, shirt, trim, cape)
        detail.join(body)
        body.data.materials.append(cloth)
        if '--sample' not in sys.argv:
            save(body, name, rig)
        body.hide_set(i != 0)
        body.hide_render = i != 0
    bpy.data.objects.remove(original, do_unlink=True)
    bpy.data.orphans_purge(do_recursive=True)
    rig.data.pose_position = 'POSE'
    scene.frame_set(1)
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            area.spaces.active.shading.type = 'MATERIAL'
    bpy.context.preferences.filepaths.save_version = 0
    directory = stage / 'samples' if '--sample' in sys.argv else sources
    directory.mkdir(exist_ok=True, parents=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(directory / f'{base}{1 + start // 5}.blend'), compress=True)


if __name__ == '__main__':
    if '--export' in sys.argv:
        rig = bpy.data.objects['Armature']
        for body in rig.children:
            body.hide_set(False)
            save(body, body.name, rig)
            body.hide_set(True)
    else:
        manifest = root / 'Content/Voxels/Showcase/Travelers.txt'
        manifest.write_text(''.join(f'{pair.name} {pair.people}\n' for pair in pairs))
        for female in (False, True):
            for start in (0, 5):
                generate(female, start)
