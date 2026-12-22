"""Realm soldiers and guild fighters: blender -b --factory-startup -P Art/Monsters/soldiers.py [-- --preview]

Eleven realms, three ranks each: 0 on foot, 1 at range, 2 the captain. Heads come from the vale's own folk.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from rigs import *
from rigs import Maker as Body

# The folk script builds everyone when it runs, so borrow only what comes before its cast.
kin = {'__name__': 'folk', '__file__': str(here.parent/'Folk/create.py')}
exec(compile((here.parent/'Folk/create.py').read_text().split('\ncast = []')[0], 'folk', 'exec'), kin)
face, hair, beard, slabs, cloth, shade = (kin[n] for n in ('face', 'hair', 'beard', 'slabs', 'cloth', 'shade'))
steel, silver = ['8e949e', 'a3a8b0', '7e848e'], 'dfe5ea'


def helm(style, c, metal, trim, chief):
    """What each realm puts on its head. c is the realm's colour."""
    m = [metal, shade(metal, 1.1), shade(metal, .88)]
    dark = shade(c, .7)
    if style == 'kettle':
        for i in range(12):
            t = math.tau*i/12
            box(math.cos(t)*30, 2+math.sin(t)*29, 192, 19, 19, 5, m[i % 3])
        box(0, 2, 200, 48, 46, 14, m[0])
        box(0, 2, 209, 34, 32, 7, m[1])
        box(0, 2, 196, 50, 48, 5, c)
    elif style == 'fur':
        for i in range(12):
            t = math.tau*i/12
            box(math.cos(t)*27, 3+math.sin(t)*25, 192+rand(-2, 2), 16, 16, 15, pick(['f0ede6', 'dcd9d3', 'ffffff']))
        box(0, 3, 204, 44, 42, 17, c)
        box(0, 3, 214, 30, 28, 9, dark)
        for k in sides:
            box(k*27, 6, 174, 7, 26, 28, 'dcd9d3')
    elif style == 'spire':
        box(0, 3, 197, 53, 50, 13, m[0])
        for i, w in enumerate((44, 34, 23, 12, 6)):
            box(0, 3, 206+i*8, w, w, 9, m[i % 3])
        box(0, 3, 190, 56, 53, 5, c)
        for k in sides:
            box(k*28, 6, 176, 5, 32, 24, m[2])
        box(0, 28, 172, 48, 5, 32, m[2])
        box(0, 10, 243, 5, 22, 7, c)
    elif style == 'bandana':
        box(0, 3, 199, 54, 50, 12, c)
        box(0, 5, 206, 42, 40, 6, shade(c, 1.1))
        box(26, 22, 188, 9, 9, 22, dark)
        box(0, -23.5, 197, 50, 3, 5, trim)
        box(24.6, -4, 168, 6, 6, 6, 'f3c766')
    elif style == 'tricorn':
        box(0, 3, 197, 60, 56, 6, c)
        box(0, 3, 206, 42, 40, 14, dark)
        for k in sides:
            box(k*29, 3, 205, 7, 52, 14, c)
        box(0, 28, 205, 56, 7, 14, c)
        box(0, -27, 200, 34, 6, 8, c)
        box(0, -30, 205, 11, 4, 11, trim)
        box(24, 12, 217, 5, 24, 13, silver)
    elif style == 'kabuto':
        box(0, 3, 199, 54, 50, 14, m[0])
        box(0, 4, 209, 42, 40, 8, m[1])
        for i in range(3):
            for k in sides:
                box(k*(28+i*4), 7, 186-i*9, 7, 38, 9, c if i % 2 else m[2])
            box(0, 29+i*4, 186-i*9, 54+i*6, 7, 9, c if i % 2 else m[2])
        box(0, -25, 193, 54, 9, 5, m[2])
        for k in sides:
            for i in range(4 if chief else 3):
                box(k*(8+i*6), -27, 205+i*8, 7, 4, 10, 'f3c766')
    elif style == 'turban':
        for i, (z, r) in enumerate(((194, 27), (203, 26), (211, 19))):
            for j in range(12):
                t = math.tau*(j+i*.5)/12
                box(math.cos(t)*r, 3+math.sin(t)*r*.95, z, 15, 15, 10, [c, shade(c, 1.12), shade(c, .9)][(i+j) % 3])
        box(0, 3, 212, 26, 26, 8, shade(c, 1.1))
        box(0, 29, 172, 28, 6, 36, c)
        box(0, -29, 204, 10, 6, 12, trim)
        box(0, -30, 215, 4, 4, 14, silver)
    elif style == 'cone':
        for i, r in enumerate((36, 29, 21, 12, 5)):
            for j in range(12):
                t = math.tau*(j+.5*(i % 2))/12
                box(math.cos(t)*r, 3+math.sin(t)*r, 192+i*6, r*.55+3, r*.55+3, 6.6, [c, shade(c, 1.1), shade(c, .9)][(i+j) % 3])
        box(0, 3, 219, 9, 9, 8, trim)
        for k in sides:
            box(k*22, -12, 172, 3, 3, 32, trim)
    elif style == 'crest':
        box(0, 3, 197, 53, 50, 11, m[0])
        for i in range(9):
            a = math.pi*(i+.5)/9
            box(math.cos(a)*30, 6, 200+math.sin(a)*24, 11, 7, 24 if chief else 17, [c, trim, 'fff3d8'][i % 3])
        box(0, -24, 193, 50, 5, 6, trim)
    elif style == 'glass':
        box(0, 3, 197, 53, 50, 11, c)
        for i in range(9 if chief else 7):
            a = math.pi*(i+.5)/(9 if chief else 7)
            tall = 26 if i % 2 else 15
            box(math.cos(a)*24, 3, 204+math.sin(a)*15, 8, 8, tall, ['b7f0ea', 'e6fffb', 'f7c8ec'][i % 3])
        box(0, -25, 194, 50, 5, 6, 'b7f0ea')
    elif style == 'ring':
        box(0, 3, 199, 54, 51, 14, m[0])
        box(0, 4, 208, 42, 40, 6, m[1])
        for i in range(3):
            box(0, 3, 193+i*8, 57-i*3, 54-i*3, 3.4, trim)
        for k in sides:
            box(k*28, 4, 176, 6, 34, 26, m[2])
        box(0, -26, 178, 7, 5, 22, m[2])


def weapon(kind, x, y, z, c, trim, metal='cfd6dd'):
    """Held at the fist and pointing forward, along -Y."""
    wood = ['7a573a', '6b4a30']
    if kind in ('spear', 'trident', 'glaive', 'halberd', 'pole', 'hook'):
        for i in range(9):
            box(x, y+46-i*20, z, 5, 20.6, 5, wood[i % 2])
        tip = y-134
        if kind == 'spear':
            for i, w in enumerate((13, 16, 11, 5)):
                box(x, tip-6-i*9, z, w, 10, 4, metal)
            box(x, tip+9, z, 11, 7, 11, c)
        elif kind == 'trident':
            box(x, tip, z, 34, 6, 5, metal)
            for i in (-1, 0, 1):
                box(x+i*14, tip-15-(i == 0)*6, z, 5, 28, 5, metal)
        elif kind == 'glaive':
            for i in range(5):
                box(x+i*i*.9, tip-4-i*11, z, 13-i*1.6, 12, 4, metal)
            box(x, tip+8, z, 14, 5, 9, trim)
        elif kind == 'halberd':
            for i in range(3):
                box(x, tip-4-i*10, z, 11-i*3, 11, 4, metal)
            box(x, tip+7, z+15, 5, 24, 24, metal)
            box(x, tip+7, z-11, 4, 9, 13, metal)
        elif kind == 'hook':
            box(x, tip-9, z, 7, 22, 7, metal)
            box(x, tip-9, z-13, 6, 7, 22, metal)
            box(x, tip+2, z-22, 6, 20, 6, metal)
    elif kind in ('sword', 'saber', 'cutlass', 'katana'):
        box(x, y+9, z, 6, 22, 6, '4a372a')
        box(x, y+22, z, 9, 7, 9, 'd9b45a')
        box(x, y-4, z, 24 if kind == 'sword' else 13, 6, 9, 'd9b45a')
        n = 8
        for i in range(n):
            bend = i*i*{'sword': 0, 'saber': .32, 'cutlass': .22, 'katana': .16}[kind]
            box(x, y-13-i*11, z+bend, 4, 11.6, (9 if kind != 'cutlass' else 13)-(i > n-2)*4, metal if i % 3 else silver)
    elif kind in ('axe', 'hammer', 'mace'):
        for i in range(5):
            box(x, y+20-i*18, z, 6, 18.5, 6, wood[i % 2])
        end = y-60
        if kind == 'axe':
            box(x, end, z, 9, 17, 15, '5d6470')
            box(x, end, z-14, 5, 30, 17, metal)
            box(x, end, z-23, 4, 38, 5, silver)
        elif kind == 'hammer':
            box(x, end, z, 22, 24, 44, '5d6470')
            box(x, end, z+21, 25, 27, 7, trim)
            box(x, end, z-21, 25, 27, 7, trim)
        else:
            box(x, end, z, 22, 26, 22, metal)
            for i in range(4):
                a = math.pi/2*i
                box(x+math.cos(a)*14, end, z+math.sin(a)*14, 9, 18, 9, trim)
    elif kind == 'staff':
        for i in range(8):
            box(x, y+44-i*18, z, 6, 18.6, 6, wood[i % 2])
        for i in range(4):
            a = math.pi/2*i
            box(x+math.cos(a)*11, y-104, z+math.sin(a)*11, 6, 24, 6, 'd9b45a')
        box(x, y-108, z, 15, 17, 15, trim)
        box(x, y-108, z, 8, 22, 8, 'ffffff')
    elif kind == 'bow':
        # Lies along the fist while the arm hangs, so it stands upright once the arm is raised to shoot.
        for i in range(-6, 7):
            box(x, y+i*8.4, z-16+abs(i)**1.7*1.15, 7, 9, 9, ['b07a45', '9a6838'][i % 2] if abs(i) < 5 else trim)
        for i in range(-6, 7):
            box(x, y+i*8.4, z-12+6**1.7*1.15, 1.8, 8.6, 1.8, 'f3ead4')
    elif kind == 'crossbow':
        box(x, y-20, z, 9, 66, 9, wood[0])
        for i in range(-4, 5):
            box(x+i*7, y-46+abs(i)*3.4, z+2, 8, 7, 6, metal)
        box(x, y-34, z+7, 3, 44, 3, silver)
    elif kind == 'gun':
        box(x, y+9, z-2, 9, 34, 13, wood[0])
        box(x, y-38, z+3, 8, 74, 8, '5d6470')
        box(x, y-74, z+3, 12, 9, 12, trim)
        box(x, y-6, z+12, 5, 13, 9, 'd9b45a')


def shield(kind, x, y, z, c, trim, badge):
    if kind == 'round':
        for i in range(-3, 4):
            for j in range(-3, 4):
                if i*i+j*j < 12:
                    box(x+i*9, y+abs(i)*1.5, z+j*9, 9.3, 7, 9.3, c if i*i+j*j < 7 else trim)
        box(x, y-6, z, 13, 7, 13, badge)
    elif kind == 'kite':
        for j in range(8):
            w = 44 if j > 2 else 14+j*11
            box(x, y, z-34+j*9.4, w, 7, 9.8, c if j % 7 else trim)
        box(x, y-5, z+4, 8, 4, 44, badge)
        box(x, y-5, z+12, 28, 4, 8, badge)
    elif kind == 'tower':
        for j in range(8):
            box(x, y, z-40+j*11, 44, 7, 11.4, [c, shade(c, 1.1)][j % 2])
            for k in sides:
                box(x+k*20, y-3, z-40+j*11, 7, 7, 11.4, trim)
        box(x, y-6, z+4, 17, 5, 17, badge)
    elif kind == 'hide':
        for j in range(9):
            w = 42*math.sin(math.pi*(j+.8)/10)+7
            box(x, y, z-40+j*10, w, 6, 10.4, [c, 'f0e6d0', trim][j % 3])
        box(x, y-4, z, 5, 4, 92, '5b3f2a')


def soldier(name, realm, rank, look):
    """One fighter. look fills in cloth, metal, helmet, weapon and the rest for this rank."""
    b = Body(name, 1. if rank < 2 else 1.13)
    chief = rank == 2
    c, legs_ = cloth(look['cloth']), cloth(look.get('legs', '4b4a52'))
    trim, metal = look['trim'], look.get('metal', '9aa1ab')
    m = cloth(metal)
    skin, blush = kin['skins'][look['skin']]
    armor, robe = look.get('armor', 1), look.get('robe')
    boots = look.get('boots', '4a372a')

    def end(part, parent, x, y, z):
        if b.s != 1:
            verts[:] = [tuple(a*b.s for a in v) for v in verts]
        b.part(part, parent, (x*b.s, y*b.s, z*b.s))
    # Hips, belt and skirts
    slabs(0, 0, 90, 104, 42, 28, legs_, n=1)
    box(0, 0, 104, 45, 31, 7, '5b3f2a')
    box(0, -16, 104, 11, 4, 10, 'd9b45a')
    if robe:
        slabs(0, 0, 40, 100, 58, 46, c, (43, 30), 5)
        box(0, 0, 41, 60, 48, 6, trim)
        box(0, -20, 74, 14, 9, 60, trim)
    else:
        slabs(0, 0, 76, 98, 49, 34, c, (43, 29), 2)
        box(0, 0, 76, 50.5, 35.5, 4, trim)
        for k in sides:
            if armor:
                box(k*21, 0, 86, 13, 31, 20, m[k > 0])
    end('hips', None, 0, 0, 101)
    slabs(0, 0, 105, 143, 42, 28, c, (46, 29), 4)
    if armor:
        slabs(0, -1, 112, 142, 48, 32, m, n=2)
        box(0, -17.6, 127, 24, 3, 27, look['cloth'])
        box(0, -19, 129, 12, 2.6, 13, trim)
    else:
        for i in range(5):
            box(-14+i*7, -15.6, 138-i*7, 9, 3, 9, trim)
    for k in sides:
        box(k*24, 0, 146, 21, 29, 9, m[1] if armor else trim)
        if chief:
            box(k*28, 0, 152, 25, 33, 7, 'd9b45a')
    box(0, 0, 147, 30, 25, 6, c[2])
    if look.get('quiver'):
        box(-9, 21, 130, 14, 13, 42, '7d4f2f')
        for i in range(3):
            box(-12+i*4, 21, 156, 2, 2, 14, 'd8c9a4')
            box(-12+i*4, 21, 163, 4, 4, 7, trim)
    if look.get('banner'):
        box(16, 21, 170, 5, 5, 100, '6b4a30')
        for i in range(4):
            box(2-i, 21, 207-i*13, 30, 3, 13.4, c[i % 3] if i % 2 else look['cloth'])
        box(2, 19, 193, 12, 3, 14, trim)
    end('torso', 'hips', 0, 0, 104)
    face({'skin': look['skin'], 'hair': look['hair'], 'eyes': look.get('eyes', '4a3a2a')})
    hair(look.get('style', 'crop'), look['hair'])
    if look.get('beard'):
        beard(look['beard'], look['hair'])
    if look.get('veil'):
        box(0, -21, 158, 44, 9, 20, look['veil'])
        for k in sides:
            box(k*24, 0, 158, 7, 42, 22, look['veil'])
    if look.get('helm'):
        helm(look['helm'], look.get('hat', look['cloth']), metal, trim, chief)
    if chief:
        for i in range(5):
            box(0, 6+i*7, 222-i*4+look.get('plume', 0), 8, 9, 20-i*2, trim)
    end('head', 'torso', 0, 0, 144)
    if chief or look.get('cape'):
        for i in range(6):
            for j in (-1, 0, 1):
                box(j*(15+i*.8), 19+i*1.8+abs(j)*-2, 138-i*14, 16+i*.8, 5, 14.6, c[(i+j) % 3] if i < 5 else trim)
        end('cape', 'torso', 0, 17, 143)
    for k, side in zip(sides, 'LR'):
        slabs(k*27, 0, 113, 146, 16, 19, c, (18, 22), 3)
        if armor:
            box(k*29, 0, 142, 21, 26, 13, m[1])
            box(k*29, 0, 134, 19, 24, 5, trim)
        end(f'arm{side}', 'torso', k*24, 0, 141)
        slabs(k*28, -2, 92, 114, 14, 16, m if armor else c, n=2)
        box(k*28, -2, 97, 17, 19, 5, trim)
        box(k*28, -4, 86, 13, 14, 13, look.get('gloves', skin))
        arm = look['arm']
        if arm in ('bow',):
            if k < 0:
                weapon('bow', -28, -14, 86, look['cloth'], trim)
            else:
                box(28, -26, 88, 2.4, 52, 2.4, 'd8c9a4')
                box(28, -54, 88, 6, 7, 6, silver)
                box(28, -2, 88, 7, 9, 5, trim)
        elif k > 0:
            weapon(arm, 28, -9, 86, look['cloth'], trim, look.get('edge', 'cfd6dd'))
        elif look.get('shield'):
            shield(look['shield'], -36, -15, 100, look['cloth'], trim, 'd9b45a')
        elif look.get('off') == 'orb':
            box(-28, -18, 82, 15, 15, 15, trim)
            box(-28, -18, 82, 8, 19, 8, 'ffffff')
        end(f'hand{side}', f'arm{side}', k*28, -2, 114)
        slabs(k*12, 0, 53, 96, 20, 24, legs_, (22, 26), 3)
        end(f'leg{side}', 'hips', k*12, 0, 98)
        slabs(k*12, 0, 30, 56, 18, 21, legs_, n=2)
        box(k*12, 0, 24, 20, 23, 30, m[0] if armor else boots)
        box(k*12, -11, 42, 15, 7, 15, m[1] if armor else shade(boots, 1.2))
        box(k*12, -5, 7, 19.5, 34, 13, boots)
        end(f'shin{side}', f'leg{side}', k*12, 0, 53)
    b.thick = 20*b.s
    style = 'bow' if look['arm'] == 'bow' else 'cast' if look['arm'] in ('staff', 'crossbow', 'gun') else \
        'chop' if look['arm'] in ('sword', 'saber', 'cutlass', 'katana', 'axe', 'hammer', 'mace') else 'thrust'
    return finish(b, walker(b, style=style, stride=36))


# Colours and arms follow each realm's banner, climate and building kit.
realms = [
    ('Vale', dict(cloth='5f7a45', trim='e8c25a', metal='9aa1ab', skin='fair', hair='brown'),
     dict(helm='kettle', arm='spear', shield='kite'), dict(helm=None, style='tail', arm='bow', armor=0, quiver=1, cape=1),
     dict(helm='kettle', arm='sword', shield='kite', beard='full')),
    ('Rime', dict(cloth='3f5f94', trim='dfe9f2', metal='b4c4d2', skin='pale', hair='blond', hat='2f4a78'),
     dict(helm='fur', arm='halberd', beard='full'), dict(helm='fur', arm='crossbow', armor=0, cape=1),
     dict(helm='fur', arm='axe', shield='round', beard='long')),
    ('Osric', dict(cloth='b5622f', trim='f0d29a', metal='b97743', skin='tan', hair='black', hat='8c3b2a'),
     dict(helm='spire', arm='spear', shield='round', beard='moustache'), dict(helm='spire', arm='bow', armor=0, quiver=1),
     dict(helm='spire', arm='saber', banner=1, beard='full')),
    ('Toll', dict(cloth='2f7f8c', trim='f2a24a', metal='8d949d', skin='rosy', hair='red', legs='54483d'),
     dict(helm='bandana', arm='hook', armor=0, beard='full'), dict(helm='bandana', arm='gun', armor=0),
     dict(helm='tricorn', arm='cutlass', hat='28424f', beard='full')),
    ('Enshu', dict(cloth='46407a', trim='f3c0cc', metal='5d5a78', skin='fair', hair='black', edge='dfe9f7'),
     dict(helm='kabuto', arm='glaive'), dict(helm='cone', arm='staff', robe=1, armor=0, off='orb', hat='e8dcc0'),
     dict(helm='kabuto', arm='katana', banner=1)),
    ('Ur', dict(cloth='ecd9ac', trim='2f8f9a', metal='c9a24a', skin='brown', hair='black', legs='8a6a4a'),
     dict(helm='turban', arm='spear', shield='tower', hat='2f8f9a'), dict(helm='turban', arm='staff', robe=1, armor=0, veil='2f8f9a', hat='ecd9ac', off='orb'),
     dict(helm='turban', arm='saber', shield='round', hat='2f8f9a', beard='full')),
    ('Kai', dict(cloth='a83c42', trim='f0e2c0', metal='4a4f5a', skin='fair', hair='black', legs='3a3a48'),
     dict(helm='kabuto', arm='spear'), dict(helm='cone', arm='bow', armor=0, quiver=1, hat='c9a85f'),
     dict(helm='kabuto', arm='katana', banner=1, beard='moustache')),
    ('Amat', dict(cloth='d08a2e', trim='7a2f26', metal='b5793a', skin='deep', hair='black', legs='6b3a2a'),
     dict(helm='crest', arm='spear', shield='hide', armor=0), dict(helm='crest', arm='bow', armor=0, quiver=1),
     dict(helm='crest', arm='mace', shield='hide')),
    ('Nai', dict(cloth='7a5fa8', trim='a8f0e4', metal='9fc4d6', skin='brown', hair='brown', legs='3f3558', edge='c8f7f0'),
     dict(helm='glass', arm='glaive'), dict(helm='glass', arm='staff', robe=1, armor=0, off='orb'),
     dict(helm='glass', arm='sword', shield='round')),
    ('Sula', dict(cloth='f0f3f5', trim='2f6fb5', metal='c9d3dc', skin='tan', hair='brown', legs='2f4f7a'),
     dict(helm='bandana', arm='trident', shield='round', armor=0, hat='2f6fb5'), dict(helm='tricorn', arm='gun', armor=0, hat='2f4f7a'),
     dict(helm='tricorn', arm='cutlass', hat='234a80', beard='moustache')),
    ('Keld', dict(cloth='4a4d55', trim='ff8a3a', metal='7d7468', skin='rosy', hair='ash', legs='35373e'),
     dict(helm='ring', arm='hammer', beard='full'), dict(helm='ring', arm='crossbow', cape=1),
     dict(helm='ring', arm='hammer', beard='long', shield='round')),
]
army = []
for r, (realm, base, *ranks) in enumerate(realms):
    for rank, more in enumerate(ranks):
        army.append(soldier(f'{realm}{rank}', r, rank, {**base, **more}))
print('Soldiers:', len(army), 'with up to', max(len(b.order) for b in army), 'parts')
if '--preview' in sys.argv:
    sheet(here/'WorldSoldiers.png', army, poses=(('Idle', 0.), ('Run', .25), ('Attack', .26), ('Attack', .46)), columns=3, cell=170, turn=.45)
