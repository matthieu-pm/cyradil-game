"""Model the people of the west: blender -b --factory-startup -P Art/Folk/create.py [-- --preview]

Everyone is eight rigid voxel parts on the heirs' joints, facing -Y. The game mirrors the limbs for the left side.
"""
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent))
from blocks import scene, box, mesh, pick, verts
from export import save

folder = here.parents[1]/'Content/Voxels/Folk'
folder.mkdir(parents=True, exist_ok=True)
pivots = {'Hips': (0,0,101), 'Torso': (0,0,101), 'Head': (0,0,144), 'Arm': (17,0,140), 'Forearm': (22,-2,111),
          'Thigh': (11,0,101), 'Shin': (11,0,53), 'Foot': (11,0,11)}
skins = {'fair': ('f3cda9', 'e2ae88'), 'rosy': ('eebc98', 'd99b78'), 'tan': ('d29b6d', 'b87f54'),
         'brown': ('9c6542', '80502f'), 'deep': ('6a412b', '53311f'), 'pale': ('f7dcc4', 'e3bd9f')}
hairs = {'black': ('2a2329', '3a3138'), 'brown': ('5f3b26', '744a30'), 'auburn': ('8f4326', 'a9552f'),
         'red': ('c2562a', 'd96b34'), 'blond': ('dcab55', 'ecc474'), 'grey': ('8f8d8f', 'a9a7a8'),
         'white': ('dcd9d3', 'f0ede6'), 'ash': ('8a7458', 'a08a6b')}


def shade(color, k):
    """A darker or lighter neighbour of a hex colour."""
    parts = [int(color[i:i+2], 16) for i in (0, 2, 4)]
    return ''.join(f'{max(0, min(255, round(c*k))):02x}' for c in parts)


def cloth(color):
    return [color, shade(color, 1.05), shade(color, .94)]


def slabs(x, y, low, high, w, d, tints, top=None, n=3):
    """A garment block in worn courses, tapering to the top size."""
    tw, td = top or (w, d)
    for i in range(n):
        t = (i+.5)/n
        box(x, y, low+(high-low)*t, w+(tw-w)*t, d+(td-d)*t, (high-low)/n+.4, pick(tints))


def face(spec):
    skin, blush = skins[spec['skin']]
    old = spec.get('old')
    box(0, 0, 147, 19, 19, 10, blush)
    box(0, 0, 173, 48, 44, 42, skin)
    box(0, -1, 153, 42, 40, 6, skin)
    for k in (-1, 1):
        box(k*25, 2, 171, 5, 10, 13, blush)
        box(k*11.5, -22.6, 172, 9, 2, 12, 'fdf8ee')
        box(k*11, -23.4, 171, 6.5, 2, 9, spec.get('eyes', '4a6a3a'))
        box(k*11, -24, 170.5, 3.6, 1.6, 6, '1d1719')
        box(k*12.5, -24.4, 174.5, 2, 1.4, 2.4, 'ffffff')
        box(k*11.5, -23.6, 181, 12, 3, 3 if not old else 4, shade(hairs[spec['hair']][0], .8))
        box(k*16, -22.4, 161.5, 8, 1.4, 4, shade(blush, 1.04))
    box(0, -24, 166, 7, 6, 7, blush)
    box(0, -22.6, 157, 12, 1.6, 2.6, shade(blush, .66))
    if old:
        for k in (-1, 1):
            box(k*12, -22.7, 163.5, 10, 1, 1.6, shade(blush, .84))


def hair(style, tone):
    a, b = hairs[tone]
    if callable(style):
        return style(a, b)
    tints = [a, b, a]
    if style == 'bald':
        for k in (-1, 1):
            box(k*24, 8, 176, 6, 26, 15, a)
        box(0, 22, 176, 46, 6, 16, b)
        return
    # A cap of locks over the skull, fringe to the front.
    box(0, 3, 195.5, 52, 48, 9, a)
    box(0, 4, 201, 42, 38, 6, b)
    box(0, 22, 180, 52, 9, 30, a)
    for k in (-1, 1):
        box(k*24.5, 7, 185, 7, 34, 19, pick(tints))
    fringe = {'swept': (13, 9, 6, 8, 11), 'crop': (6, 6, 7, 6, 6), 'curls': (10, 12, 9, 12, 10)}.get(style, (11, 9, 7, 9, 11))
    for i, drop in enumerate(fringe):
        box((i-2)*10, -22, 197-drop/2, 11, 8, drop+4, tints[i % 2])
    if style in ('long', 'braid', 'veil'):
        box(0, 22, 158, 48, 9, 34, b)
        for k in (-1, 1):
            box(k*25, 8, 163, 7, 27, 32, pick(tints))
            box(k*24, -12, 172, 6, 9, 26, a)
    if style == 'long':
        box(0, 22, 139, 40, 8, 14, a)
    if style == 'bob':
        box(0, 22, 165, 50, 10, 20, b)
        for k in (-1, 1):
            box(k*26, 3, 166, 8, 34, 24, pick(tints))
    if style == 'bun':
        box(0, 25, 199, 22, 20, 20, b)
        box(0, 25, 199, 26, 14, 12, a)
    if style == 'braid':
        for i in range(5):
            box(17-i*.8, -17-i*.6, 154-i*9, 12-i, 11-i, 9, tints[i % 2])
        box(14, -20, 111, 8, 8, 4, 'c94f45')
    if style == 'tail':
        for i in range(5):
            box(0, 29+math.sin(i)*3, 190-i*10, 16-i*1.6, 13-i, 11, tints[i % 2])
        box(0, 27, 194, 18, 8, 6, 'c94f45')
    if style == 'pigtails':
        for k in (-1, 1):
            for i in range(4):
                box(k*(31+i*1.5), 6, 178-i*9, 13-i*1.4, 13-i*1.4, 10, tints[i % 2])
            box(k*28, 6, 183, 7, 9, 7, 'e8b64c')
    if style == 'curls':
        for i in range(18):
            t = i*2.4
            box(math.cos(t)*24, 4+math.sin(t)*21, 188+(i % 4)*4, 13, 13, 12, pick(tints))
    if style == 'spikes':
        for i in range(9):
            box((i % 3-1)*15, 14-(i//3)*15, 205+(i % 2)*3, 12, 12, 11, pick(tints))


def beard(style, tone):
    a, b = hairs[tone]
    if style == 'moustache':
        for k in (-1, 1):
            box(k*7, -25, 160, 12, 5, 5, a)
            box(k*14, -24.4, 158, 5, 4, 6, b)
        return
    box(0, -21, 153, 40, 9, 10, a)
    for k in (-1, 1):
        box(k*22, -8, 160, 7, 27, 17, b)
        box(k*8, -25, 160.5, 12, 5, 5, b)
    if style == 'long':
        for i, w in enumerate((34, 28, 20, 12)):
            box(0, -22-i*.5, 146-i*8, w, 10-i, 9, (a, b)[i % 2])


def hat(style, color):
    if callable(style):
        return style(color)
    c = cloth(color)
    dark = shade(color, .72)
    if style == 'straw':
        for i in range(12):
            t = math.tau*i/12
            box(math.cos(t)*31, 2+math.sin(t)*30, 194, 22, 22, 4, pick(['e3c06f', 'd6b05c', 'eccd83']))
        box(0, 2, 195, 54, 52, 5, 'dcb865')
        box(0, 3, 203, 42, 40, 13, 'e3c06f')
        box(0, 3, 198.5, 44, 42, 4, color)
    elif style == 'cap':
        box(0, 3, 199, 54, 50, 13, c[0])
        box(0, 5, 207, 44, 40, 6, c[1])
        box(0, -27, 194, 40, 14, 4, dark)
    elif style == 'kerchief':
        box(0, 3, 199, 55, 52, 12, c[0])
        box(0, 25, 183, 54, 8, 32, c[2])
        for k in (-1, 1):
            box(k*27, 8, 186, 5, 32, 22, c[1])
        box(0, 30, 172, 12, 8, 14, dark)
        for i in range(5):
            box((i-2)*10, -23.6, 197, 3, 1, 3, 'fff3d8')
    elif style == 'hood':
        box(0, 5, 202, 58, 52, 10, c[0])
        box(0, 27, 178, 58, 9, 46, c[2])
        for k in (-1, 1):
            box(k*28.5, 4, 177, 7, 46, 46, c[1])
            box(k*24, -20, 154, 10, 9, 10, c[0])
        box(0, 24, 210, 28, 24, 9, dark)
    elif style == 'helmet':
        box(0, 3, 198, 56, 53, 16, 'a3a8b0')
        box(0, 4, 208, 44, 42, 7, 'b9bec6')
        box(0, -25, 192, 58, 5, 7, '7e848e')
        box(0, -26, 181, 6, 4, 17, '8e949e')
        box(0, 5, 214, 7, 44, 8, color)
    elif style == 'miner':
        box(0, 3, 200, 58, 54, 15, 'b98a3c')
        box(0, 3, 193, 64, 60, 4, 'a4772f')
        box(0, 4, 209, 44, 42, 6, 'c79a49')
        box(0, -29, 202, 14, 8, 13, '4a4038')
        box(0, -33.5, 202, 9, 2, 8, 'ffe28a')
    elif style == 'wide':
        for i in range(12):
            t = math.tau*i/12
            box(math.cos(t)*33, 3+math.sin(t)*31, 195, 23, 23, 4, pick(c))
        box(0, 3, 196, 56, 52, 5, c[0])
        box(0, 4, 204, 42, 40, 13, c[1])
        box(0, 4, 199.5, 44, 42, 4, dark)
        box(24, 6, 209, 4, 5, 26, 'e8e2d0')
        box(24, 10, 220, 4, 7, 14, 'd5553f')
    elif style == 'circlet':
        box(0, 0, 189, 54, 50, 4, 'd8b45a')
        box(0, -26, 190, 8, 4, 8, color)
    elif style == 'chef':
        box(0, 3, 201, 52, 48, 12, 'f4efe4')
        box(0, 4, 212, 60, 54, 14, 'fffaf0')
    elif style == 'flowers':
        for i in range(12):
            t = math.tau*i/12
            box(math.cos(t)*27, 2+math.sin(t)*25, 195, 11, 11, 8, pick(['f2d25c', 'e98aa0', 'fff4e2', '7fae58']))


def person(name, skin, tone, style, top, legs, **s):
    """Build one person and save their parts. Each function in wear adds its own pieces to every part."""
    s = {'skin': skin, 'hair': tone, **s}
    random.seed(name)
    parts = {}

    def part(which):
        for garment in s.get('wear', ()):
            garment(which, s)
        p = Vector(pivots[which])
        verts[:] = [tuple(Vector(v)-p) for v in verts]
        parts[which] = mesh(f'{name}.{which}')

    c, l = cloth(top), cloth(legs)
    trim = s.get('trim', shade(top, .7))
    leather, boots = s.get('belt', '6d4a30'), s.get('boots', '5a3d29')
    kind = s.get('kind', 'tunic')
    sleeve = cloth(s.get('sleeve', top))
    skin, blush = skins[s['skin']]
    wide = s.get('wide', 1)
    skirt = cloth(s.get('skirt', top))
    # Hips
    slabs(0, 0, 92, 103, 42*wide, 27*wide, l if kind == 'shirt' else c, n=1)
    box(0, 0, 103.5, 44*wide, 29*wide, 6, leather)
    if s.get('buckle', True):
        box(0, -14.8*wide, 103.5, 9, 2.4, 8, 'd9b45a')
    if kind in ('tunic', 'coat', 'armor'):
        slabs(0, 0, 82, 95, 47*wide, 32*wide, c, (43*wide, 28*wide), 2)
        box(0, 0, 81.5, 48.4*wide, 33.4*wide, 3, trim)
    if s.get('pouch'):
        box(20*wide, -11, 95, 13, 12, 14, 'a0724a')
        box(20*wide, -12, 100, 14, 12.6, 5, '7d5535')
    part('Hips')
    # Torso
    slabs(0, 0, 105, 141, 41*wide, 27*wide, c, (44*wide, 28), 4)
    box(0, 0, 143.5, 34, 25, 6, c[1])
    if kind in ('tunic', 'dress'):
        box(0, -11, 144, 15, 6, 8, blush)
        for k in (-1, 1):
            box(k*7, -14.4*(1 if wide == 1 else wide), 137, 3, 1.6, 14, trim)
    if kind == 'shirt':
        for k in (-1, 1):
            box(k*13, -14.3*wide, 123, 6, 2.2, 36, s.get('braces', leather))
            box(k*13, 14.3*wide, 123, 6, 2.2, 36, s.get('braces', leather))
        box(0, -13, 143, 24, 6, 7, shade(top, 1.12))
    if kind == 'coat':
        box(0, -14.2*wide, 122, 12, 2, 38, s.get('under', 'efe2c4'))
        for k in (-1, 1):
            box(k*8.5, -15*wide, 124, 5, 3, 40, trim)
            box(k*15, 0, 144.5, 10, 27, 7, trim)
        for z in (113, 123, 133):
            box(12, -15.4*wide, z, 3, 2, 3, 'e3bd62')
    if kind == 'armor':
        metal = s.get('metal', '9aa1ab')
        slabs(0, -1, 113, 141, 46*wide, 30*wide, cloth(metal), n=2)
        box(0, -16.6*wide, 127, 6, 2, 26, shade(metal, 1.15))
        for k in (-1, 1):
            box(k*22, 0, 143, 15, 24, 8, shade(metal, .9))
    if s.get('apron'):
        a = cloth(s['apron'])
        box(0, -15*wide, 121, 28, 2.4, 32, a[0])
        for k in (-1, 1):
            box(k*11, -13, 142, 4, 6, 9, a[2])
    if s.get('scarf'):
        a = cloth(s['scarf'])
        box(0, 0, 146.5, 36, 31, 9, a[0])
        box(10, -16, 134, 9, 4, 22, a[2])
    if s.get('shawl'):
        a = cloth(s['shawl'])
        slabs(0, 1, 126, 145, 56, 34, a, (42, 30), 3)
        box(0, -17, 129, 12, 3, 12, a[2])
    if s.get('cape'):
        a = cloth(s['cape'])
        for i in range(5):
            box(0, 17+i*1.6, 138-i*13, 40+i*3, 4, 13.6, a[i % 3])
        box(0, 0, 146, 40, 33, 6, a[2])
    if s.get('quiver'):
        box(-8, 20, 128, 13, 12, 42, '7d4f2f')
        for i in range(3):
            box(-11+i*4, 20, 154, 2, 2, 14, 'd8c9a4')
            box(-11+i*4, 20, 160, 4, 4, 7, pick(['d5553f', 'f0e6d0']))
    if s.get('pack'):
        box(0, 23, 124, 34, 18, 34, 'a4734a')
        box(0, 24, 144, 38, 14, 11, s['pack'])
        for k in (-1, 1):
            box(k*13, -14.8, 126, 5, 2, 34, '6d4a30')
    part('Torso')
    face(s)
    hair(style, tone)
    if s.get('beard'):
        beard(s['beard'], tone)
    if s.get('hat'):
        hat(s['hat'], s.get('hat_color', trim))
    if s.get('glasses'):
        for k in (-1, 1):
            for dx, dz, w, h in ((0,7,14,2), (0,-7,14,2), (-6,0,2,14), (6,0,2,14)):
                box(k*11.5+dx, -26, 172+dz, w, 1.6, h, 'c99a45')
        box(0, -26, 174, 9, 1.6, 2, 'c99a45')
    if s.get('patch'):
        box(11.5, -25, 172, 14, 2, 14, '2b2327')
        box(0, -24.6, 183, 50, 1.6, 3, '2b2327')
    if s.get('ears'):
        for k in (-1, 1):
            box(k*31, 4, 175, 10, 6, 8, skin)
            box(k*37, 6, 179, 8, 5, 6, blush)
    part('Head')
    # The right arm; its pivot is the shoulder.
    slabs(25.5, 0, 111, 146, 15*wide, 18, sleeve, (17*wide, 21), 3)
    if kind == 'armor':
        box(27, 0, 143, 20, 24, 11, cloth(s.get('metal', '9aa1ab'))[1])
    if s.get('mark'):
        box(34, 0, 131, 2.4, 12, 14, s['mark'])
    part('Arm')
    bare = s.get('bare')
    slabs(28, -6, 97, 114, 14*wide, 16, [skin] if bare else sleeve, n=2)
    if not bare:
        box(28.6, -7, 98, 16*wide, 17.6, 5, trim)
    if s.get('gloves'):
        box(29, -8.5, 89, 14, 15, 14, s['gloves'])
    else:
        box(29, -8.5, 89, 12.5, 13.5, 13, skin)
        box(23, -13, 91, 5, 5, 8, blush)
    part('Forearm')
    robe = kind in ('dress', 'robe')
    if robe:
        for i, (z, w, d) in enumerate(((91, 23, 31), (78, 25, 35), (65, 27, 38), (52, 28.5, 41))):
            box(w*wide/2, 0, z, w*wide, d*wide, 13.6, skirt[i % 3])
        if s.get('apron'):
            box(7.5, -20.6*wide, 70, 15, 2.4, 48, s['apron'])
    else:
        slabs(11, 0, 53, 98, 19*wide, 23*wide, l, (21*wide, 25*wide), 3)
    part('Thigh')
    if robe:
        box(15*wide, 0, 41, 30*wide, 43*wide, 12, skirt[2])
        box(15.5*wide, 0, 33.5, 31*wide, 44.4*wide, 4, s.get('hem', trim))
        box(11, 0, 22, 15, 17, 26, s.get('hose', 'e7dcc6'))
        box(11, 0, 15, 16, 18, 14, boots)
    else:
        slabs(11, 0, 34, 56, 18*wide, 21*wide, l, n=2)
        box(11, 0, 23, 19.4*wide, 22.4*wide, 26, boots)
        box(11, 0, 35, 21*wide, 24*wide, 5, s.get('cuff', shade(boots, 1.2)))
    part('Shin')
    shoes = s.get('shoes', boots)
    box(11, -5, 6.5, 19*wide, 33, 10, shoes)
    box(11, -5, 1.4, 20*wide, 34, 2.8, s.get('sole', shade(shoes, .6)))
    part('Foot')
    for obj in parts.values():
        save(obj, folder)
    cast.append((name, parts))


cast = []
if __name__ == '__main__':
    # Those with names, met around the vale.
    person('Fen', 'tan', 'grey', 'bald', 'a8673f', '6a5642', kind='shirt', apron='8d6a4a', beard='long', old=True, bare=True, eyes='5a4a3a')
    person('Hazel', 'fair', 'brown', 'braid', '6f8f4d', '6a5642', kind='dress', apron='efe2c4', hat='kerchief', hat_color='c9764a', eyes='5b7a3b')
    person('Barnaby', 'rosy', 'white', 'crop', '4d6c86', '54483d', kind='coat', beard='moustache', hat='straw', hat_color='4d6c86', wide=1.14, old=True)
    person('Corporal', 'brown', 'black', 'crop', 'a33f38', '4b4a52', kind='armor', hat='helmet', hat_color='c5443c', beard='moustache', cape='a33f38')
    person('Tess', 'fair', 'auburn', 'pigtails', 'd98a4a', '6a7f9c', kind='dress', scarf='e6c55c', eyes='4f7ab0')
    person('Mira', 'tan', 'brown', 'bun', '5f8a86', '5b4b3c', kind='dress', apron='f1e4c6', shawl='c98a5a', eyes='5b4a32')
    person('Oren', 'brown', 'grey', 'bald', '8c5a3a', '4a4038', kind='shirt', apron='5b4032', beard='long', bare=True, wide=1.16, old=True, gloves='4a372a')
    person('Alden', 'pale', 'white', 'swept', '7a3e52', '463c40', kind='coat', beard='moustache', hat='wide', hat_color='5d3142', old=True, wide=1.08, scarf='e0c06a')
    person('Marta', 'rosy', 'blond', 'bun', 'd0605a', '5b4b3c', kind='dress', apron='fff4df', hat='chef', wide=1.12)
    person('Pell', 'fair', 'ash', 'swept', '58789a', '6b5a45', kind='shirt', hat='cap', hat_color='58789a', pouch=True, scarf='e9dcc0')
    person('Joss', 'tan', 'red', 'crop', '3f7f8c', '54606b', kind='shirt', beard='full', hat='cap', hat_color='e3b84e', boots='39474f', bare=True)
    person('Linnet', 'deep', 'black', 'curls', 'e2b04a', '5b4b3c', kind='dress', shawl='a8506b', hat='flowers', eyes='5b3a22')
    person('Bram', 'fair', 'brown', 'spikes', '6b8c52', '6a5642', kind='tunic', pouch=True, bare=True, wide=1.05)
    person('Dot', 'brown', 'black', 'pigtails', 'b06aa3', '6a5642', kind='dress', scarf='f2d574')
    person('Wilf', 'pale', 'grey', 'long', '5b5f86', '474350', kind='robe', beard='long', hat='wide', hat_color='474a73', old=True, glasses=True)
    # Three of the eight who will follow the heir.
    person('Tobb', 'rosy', 'red', 'crop', '7b4a30', '4f4a46', kind='armor', metal='8b7a58', beard='long', hat='miner', wide=1.22, bare=True, gloves='4a372a', pack='4d6c86')
    person('Ilse', 'pale', 'white', 'braid', '4f86a8', '2f4a66', kind='robe', trim='d5e6ea', hat='circlet', hat_color='7fe0e6', cape='2f5a80', eyes='3f8fb0', ears=True)
    person('Wren', 'brown', 'brown', 'tail', '58703a', '5a4632', kind='tunic', hat='wide', hat_color='7a5a38', scarf='d5553f', quiver=True, gloves='6d4a30', cape='6f7f45', eyes='6b8a3a')
    # Townsfolk.
    plain = [
        ('fair', 'blond', 'swept', 'b7694a', '5f5342', dict(kind='shirt', hat='straw', hat_color='b7694a')),
        ('tan', 'black', 'braid', '7d9a5c', '5f5342', dict(kind='dress', apron='efe2c4')),
        ('brown', 'black', 'crop', '4f7d95', '54483d', dict(kind='tunic', pouch=True)),
        ('rosy', 'auburn', 'bob', 'c98a3f', '5f5342', dict(kind='dress', shawl='8b4f45')),
        ('deep', 'black', 'curls', '9d4f5e', '463f3a', dict(kind='coat', under='f1e4c6')),
        ('pale', 'grey', 'bun', '7a6a92', '5f5342', dict(kind='dress', shawl='cfc3a5', old=True)),
        ('fair', 'brown', 'crop', '8a7b45', '4b433b', dict(kind='shirt', beard='full', wide=1.12)),
        ('tan', 'ash', 'tail', '4e8a78', '5b4b3c', dict(kind='tunic', scarf='e6c55c')),
        ('brown', 'brown', 'long', 'd39a72', '5f5342', dict(kind='dress', hat='flowers')),
        ('rosy', 'white', 'bald', '6b7f55', '54483d', dict(kind='coat', beard='long', old=True)),
        ('fair', 'red', 'spikes', '55648f', '6b5a45', dict(kind='shirt', bare=True)),
        ('deep', 'black', 'bun', '3f7d6a', '5b4b3c', dict(kind='dress', apron='f3d99c', hat='kerchief', hat_color='e0a545')),
        ('tan', 'brown', 'swept', 'a65b3a', '4b433b', dict(kind='tunic', hat='cap', hat_color='7c4632', beard='moustache')),
        ('pale', 'blond', 'pigtails', '7f9fc0', '5b4b3c', dict(kind='dress', apron='fff4df')),
        ('brown', 'grey', 'crop', '7a5a45', '4b433b', dict(kind='shirt', apron='54483d', beard='full', bare=True, old=True)),
        ('rosy', 'brown', 'bob', 'b8566a', '5f5342', dict(kind='dress', hat='straw', hat_color='b8566a')),
    ]
    for i, (a, b, c, d, e, more) in enumerate(plain):
        person(f'Folk{i}', a, b, c, d, e, **more)
    # Guild hands for hire.
    hands = [
        ('tan', 'black', 'crop', '8f3f3a', '4b4a52', dict(kind='armor', cape='8f3f3a', gloves='4a372a')),
        ('fair', 'blond', 'tail', '4f7d54', '5a4632', dict(kind='tunic', quiver=True, hat='hood', hat_color='4f7d54', gloves='6d4a30')),
        ('deep', 'white', 'swept', '51558e', '3a3850', dict(kind='robe', trim='e0c06a', cape='6a4f95', glasses=True)),
        ('pale', 'auburn', 'bun', 'f0e6d0', '8a7458', dict(kind='robe', trim='d8a53e', scarf='d8a53e')),
        ('brown', 'black', 'spikes', '3a3b46', '2c2c36', dict(kind='tunic', scarf='a8393f', gloves='2b2327', pouch=True, patch=True)),
        ('rosy', 'brown', 'braid', '6a7fa0', '4b4a52', dict(kind='armor', metal='b0a27a', cape='4d6c86', gloves='6d4a30')),
        ('tan', 'red', 'long', '7a4b86', '433650', dict(kind='robe', trim='f0b04e', hat='wide', hat_color='5c3a68', ears=True)),
        ('fair', 'ash', 'crop', '7c6a45', '4b433b', dict(kind='tunic', hat='hood', hat_color='5c5236', quiver=True, beard='full')),
    ]
    for i, (a, b, c, d, e, more) in enumerate(hands):
        person(f'Hand{i}', a, b, c, d, e, **more)
    print('Folk:', len(cast), 'people')

    if '--preview' in sys.argv:
        bpy.context.preferences.filepaths.save_version = 0
        ink = bpy.data.worlds.new('Grey')
        ink.color = (.42, .46, .5)
        scene.world = ink
        sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN'))
        sun.data.energy = 3.4
        sun.rotation_euler = (.7, -.45, -.3)
        scene.collection.objects.link(sun)
        for i, (name, parts) in enumerate(cast):
            at = Vector(((i % 14)*92, 0, -(i//14)*255))
            for which, obj in parts.items():
                obj.location = at+Vector(pivots[which])
                if which in ('Arm', 'Forearm', 'Thigh', 'Shin', 'Foot'):
                    other = obj.copy()
                    scene.collection.objects.link(other)
                    x, y, z = pivots[which]
                    other.location = at+Vector((-x, y, z))
                    other.scale = (-1, 1, 1)
        camera = bpy.data.objects.new('View', bpy.data.cameras.new('View'))
        scene.collection.objects.link(camera)
        scene.camera = camera
        camera.data.type = 'ORTHO'
        camera.data.ortho_scale = 1330
        camera.data.clip_end = 9000
        camera.location = (13*46-500, -2600, 430)
        camera.rotation_euler = (Vector((13*46, 0, -150))-camera.location).to_track_quat('-Z', 'Y').to_euler()
        scene.render.engine = 'CYCLES'
        scene.cycles.samples = 12
        scene.render.resolution_x, scene.render.resolution_y = 1960, 1180
        scene.render.filepath = str(here/'Lineup.png')
        bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(here/'Folk.blend'), compress=True)
