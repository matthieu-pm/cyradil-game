"""Plants, stones and gathering models of the nineteen biomes, their ground colours, and how thickly each grows.

blender -b --factory-startup --python-exit-code 1 -P Art/World/nature.py [-- Meadow Reef ...] renders those biomes only.
"""
import math
import random
import sys
from math import cos, sin, tau
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent))
import bpy
import blocks
from blocks import scene, rgba, mesh, mat
from export import save

pick, rand = random.choice, random.randint
folder = here.parents[1]/'Content/Voxels/World/Nature'
parts, glows, book = [], [], {}
LIMIT = {'tree': 260, 'bush': 120, 'cover': 24, 'rock': 60, 'node': 130}


def box(x, y, z, w, d, h, color, turn=0, glow=False):
    """A block by its centre, turned about its own middle."""
    (glows if glow else parts).append((x, y, z, w, d, h, color if isinstance(color, str) else pick(color), turn))


def post(x, y, z, w, d, h, color, turn=0, glow=False):
    """A block by its foot."""
    box(x, y, z+h/2, w, d, h, color, turn, glow)


def model(kind, trunk=0):
    def keep(draw):
        book[draw.__name__] = (kind, trunk, draw)
        return draw
    return keep


def ring(n, r, start=0, wobble=0):
    for i in range(n):
        t = start+tau*i/n+random.uniform(-wobble, wobble)
        yield i, t, r*sin(t), r*cos(t)


def lump(x, y, z, w, h, body, cap, turn=0):
    """One mass of leaves with a paler top, the building block of every crown in the vale."""
    box(x, y, z, w, w, h, body, turn)
    box(x, y, z+h*.54, w*.87, w*.87, h*.45, cap, turn)


def limb(a, b, thick, thin, color, steps=4):
    for i in range(steps):
        t = (i+.5)/steps
        w = thick+(thin-thick)*t
        box(*(p+(q-p)*t for p, q in zip(a, b)), w, w, abs(b[2]-a[2])/steps+w*.7, color)


def spire(x, y, z, w, h, color, lean=(0, 0), steps=4, turn=0, glow=False):
    """A crystal: stacked blocks that taper and lean."""
    for i in range(steps):
        t = i/steps
        s = w*(1-.72*t)
        post(x+lean[0]*t, y+lean[1]*t, z+h*t, s, s, h/steps+1, color[min(len(color)-1, int(t*len(color)))], turn, glow)


def heap(n, spread, low, high, color, cap=None, flat=1.0):
    """A pile of stones, the tallest in the middle."""
    for i in range(n):
        near = 1 if i == 0 else random.uniform(.35, 1)
        t = i*2.4+random.uniform(-.4, .4)
        x, y = (0, 0) if i == 0 else (spread*near*sin(t), spread*near*cos(t))
        h = high if i == 0 else random.uniform(low, high*(1.15-.6*near))
        w = random.uniform(.75, 1.25)*h*flat+14
        d = random.uniform(.75, 1.15)*h*flat+14
        turn = random.uniform(-.5, .5)
        post(x, y, -8, w, d, h+8, color, turn)
        if cap and (i < 3 or rand(0, 1)):
            post(x, y, h-1, w*.86, d*.86, max(5, h*.1), cap, turn)


def tuft(n, spread, low, high, color, tip=None, w=(6, 12), lean=0):
    for i in range(n):
        x, y = rand(-spread, spread), rand(-spread, spread)
        h, t = rand(low, high), rand(*w)
        post(x, y, -5, t, t, h+5, color, random.uniform(0, 1.5))
        if tip:
            post(x+lean*rand(0, 1), y, h-2, t*1.25, t*1.25, max(6, h*.24), tip, random.uniform(0, 1.5))


def cone(color, base, step, tiers, foot, snow=None, wing='326549', droop=0):
    for i in range(tiers):
        size = base*(1-i/(tiers+.45))
        z = foot+i*step
        box(0, 0, z, size, size, step*1.33, color[min(i*len(color)//tiers, len(color)-1)])
        for s in (-1, 1):
            box(s*size*.43, 0, z-8-droop, size*.4, size*.72, step*.92, wing)
            box(0, s*size*.43, z-14-droop, size*.7, size*.38, step*.8, wing)
        if snow:
            box(0, 0, z+step*.7, size*.9, size*.9, step*.17, snow)
            for k, t, x, y in ring(4, size*.46, .78):
                box(x*1.02, y*1.02, z+step*.62, size*.2, size*.2, step*.22, snow)


# --- the temperate west -------------------------------------------------------------------------------------------------

def round_tree(palette, size, high, bark, trunk, fruit=None, lift=90):
    post(0, 0, -30, 54, 54, 150, trunk)
    box(0, 0, 177, 49, 49, 184, bark)
    box(0, 0, 254, 58, 58, 200, bark)
    for i in range(9):
        t = i*math.pi/4
        x, y = (sin(t)*size*.87, cos(t)*size*.87) if i < 8 else (0, 0)
        z = high+rand(0, 86)+(90 if i == 8 else 0)
        box(x*.5, y*.5, z*.73, 52, 50, 124, bark)
        lump(x, y, z, size, 151, palette[:2], palette[1:])
        if fruit:
            for _ in range(4):
                box(x+rand(-52, 52), y-66, z+rand(-49, 58), 19, 17, 21, fruit)


@model('tree', 34)
def Oak():
    round_tree(['315737', '44753c', '608836'], 162, 336, '664331', '5b3928')


@model('tree', 32)
def Birch():
    round_tree(['789738', '9bac3d', 'bfc756'], 150, 336, 'dec8ac', 'cbb799')
    for z in (60, 105, 170, 214):
        box(rand(-14, 14), -27, z, rand(16, 30), 3, 9, '4b423a')


@model('tree', 32)
def Apple():
    round_tree(['4f812f', '70972b', '93a73b'], 125, 246, '664331', '5b3928', ['e06233', 'ae3630', 'f08835'])


@model('tree', 30)
def Pear():
    post(0, 0, -30, 46, 46, 210, '6a4a36')
    for i, (z, s) in enumerate([(230, 150), (300, 190), (385, 176), (470, 138), (545, 92)]):
        for k, t, x, y in ring(4, s*.36, i*.5):
            lump(x, y, z+rand(-14, 14), s*.62, 92, ['6f8f33', '7f9c39'], ['95ad45', 'a8b94f'])
            if i < 4:
                box(x*1.7, y*1.7-10, z-rand(20, 40), 17, 17, 26, ['e2c04a', 'd9ab3a'])
    lump(0, 0, 575, 72, 70, ['8ca642'], ['b0bf55'])


@model('tree', 28)
def Cherry():
    post(0, 0, -30, 44, 44, 170, '5e3c38')
    for i, t, x, y in ring(5, 88, .3, .2):
        limb((0, 0, 120), (x, y, 250), 34, 22, '6b4540', 3)
    for i, t, x, y in ring(7, 122, 0, .15):
        lump(x, y, rand(268, 322), 118, 96, ['e39aa8', 'eeb0b6'], ['f7ccca', 'fbe0da'])
    lump(0, 0, 372, 156, 104, ['e8a4b0'], ['fbe0da', 'f7ccca'])
    for _ in range(12):
        box(rand(-150, 150), rand(-150, 150), 2, 16, 16, 4, ['f7ccca', 'eeb0b6'])


@model('tree', 34)
def Willow():
    post(0, 0, -30, 58, 58, 200, '664331')
    box(0, 0, 264, 72, 72, 210, '6f5238')
    for i, t, x, y in ring(10, 125):
        box(x*.55, y*.55, 372, 96, 96, 78, ['7d9a45', '8dab50'])
        for k in range(5):
            box(x*(1+.09*k), y*(1+.09*k), 356-52*k, 54, 54, 60, ['7d9a45', '92b055', 'a7c063', '6b8a3d'])
    box(0, 0, 424, 210, 210, 78, '9bb757')


@model('tree', 36)
def Fir():
    post(0, 0, -30, 54, 54, 200, '5b3928')
    for i, c in enumerate(['1e4a3f', '225044', '2a5b43', '2f6849', '427948', '598842']):
        size = 352-48*i
        box(0, 0, 215+i*88, size, size, 117, c)
        for s in (-1, 1):
            box(s*size*.43, 0, 207+i*88, size*.4, size*.72, 81, '326549')


@model('tree', 60)
def ElderOak():
    post(0, 0, -30, 104, 104, 330, '5a3d2c')
    for i, t, x, y in ring(6, 78, .2, .2):
        post(x, y, -20, 44, 44, rand(48, 90), ['5a3d2c', '6a4a35'], t)
        post(x*1.5, y*1.5, -20, 32, 32, rand(30, 44), ['6a4a35', '4f6a35'], t)
    for i, t, x, y in ring(6, 210, .4, .1):
        limb((0, 0, 240), (x, y, 420), 54, 34, '64452f', 4)
        lump(x*1.08, y*1.08, rand(420, 490), 190, 150, ['2f5434', '3d6838'], ['527c3a', '6a8f3f'])
    for i, t, x, y in ring(6, 128, .9, .1):
        lump(x, y, rand(560, 610), 176, 140, ['3a6437', '4a763a'], ['5f8a3c', '7a9c46'])
    lump(0, 0, 676, 200, 130, ['4a763a'], ['7a9c46', '6a8f3f'])
    for i, t, x, y in ring(7, 200, .1, .2):
        post(x*1.1, y*1.1, 330-rand(20, 70), 12, 12, rand(50, 90), ['6f8c48', '86a055'])
    for i in range(4):
        box(-54, -20+rand(-20, 20), 60+i*34, 14, 34, 9, ['c98d56', 'dba56a'])


@model('bush', 26)
def Hawthorn():
    post(0, 0, -10, 24, 24, 90, '5c4034')
    for i, t, x, y in ring(6, 52, 0, .2):
        lump(x, y, rand(66, 104), 74, 62, ['4a7436', '5b853b'], ['76994a', '88a955'])
        for _ in range(3):
            box(x+rand(-28, 28), y+rand(-28, 28), rand(118, 146), 14, 14, 11, ['fff2ea', 'f6cfd0'])
    lump(0, 0, 138, 88, 62, ['5b853b'], ['88a955'])
    for _ in range(6):
        box(rand(-34, 34), rand(-34, 34), 186, 14, 14, 10, ['fff2ea', 'f6cfd0'])


@model('bush')
def FallenLog():
    for i in range(6):
        box(i*46-116, sin(i)*4, 27, 48, 52-i*3, 52-i*3, ['6a4b38', '5d4131', '75543e'])
        box(i*46-116, 0, 54-i*1.5, 44, 40-i*3, 10, ['5f8a3f', '76a04a', '6a4b38'])
    box(-141, 0, 27, 6, 42, 42, 'd8b483')
    box(-145, 0, 27, 4, 22, 22, 'b98a5c')
    post(30, 14, 40, 18, 18, 46, '6a4b38')
    for i in range(4):
        x = rand(-90, 90)
        post(x, -30, 14, 10, 10, 14, 'e9dfc4')
        post(x, -30, 27, 24, 24, 9, ['d08a4a', 'c4643f'])


@model('cover')
def Grass():
    tuft(9, 37, 16, 39, ['54813b', '799647', '95aa4c', '6b943d'])


@model('cover')
def Flowers():
    for i in range(9):
        x, y, h = rand(-36, 36), rand(-38, 38), rand(16, 39)
        w = rand(6, 12)
        post(x, y, -6, w, w, h+6, ['54813b', '799647', '6b943d'])
        if i % 2:
            box(x, y, h, 13, 13, 13, ['f8d163', 'fff5cc', 'e88853'])


@model('cover')
def Cornflowers():
    for i in range(8):
        x, y, h = rand(-38, 38), rand(-38, 38), rand(24, 48)
        post(x, y, -5, 6, 6, h+5, ['5f8a42', '7a9a4a'])
        box(x, y, h+3, 15, 15, 8, ['5a7fd0', '7c9be0', '4a6bbf'])
        box(x, y, h+8, 7, 7, 5, 'dfe6ff')


@model('cover')
def Clover():
    for i in range(9):
        x, y = rand(-42, 42), rand(-42, 42)
        post(x, y, 0, 24, 24, rand(6, 12), ['4f8840', '62994a', '71a653'], i)
        if i % 3 == 0:
            post(x, y, 10, 11, 11, 13, ['f3e6ee', 'e6a9c4'])


@model('cover')
def Windfalls():
    for i in range(7):
        x, y = rand(-48, 48), rand(-48, 48)
        post(x, y, 0, 18, 18, 17, ['d5493a', 'e07a35', 'b8b03e'], i)
        box(x, y, 19, 4, 4, 6, '5b3928')
    tuft(6, 40, 14, 26, ['6b943d', '95aa4c'])


@model('cover')
def Fern():
    post(0, 0, -5, 20, 20, 24, '3f6a36')
    for i, t, x, y in ring(7, 1):
        for k in range(3):
            box(x*(9+17*k), y*(9+17*k), 20+11*(k == 1)+3*k, 18, 20, 9, ['4d7a3b', '5f8d43', '3f6a36'], -t)


@model('cover')
def Toadstools():
    for i in range(4):
        x, y, h = rand(-30, 30), rand(-30, 30), rand(12, 30)
        post(x, y, 0, 9, 9, h, 'e9dfc4')
        box(x, y, h+4, 27, 27, 11, ['b8503a', 'd08a4a', 'a34c56'])
        box(x, y, h+11, 15, 15, 7, 'f3dfb8')


@model('rock', 0)
def FieldStone():
    heap(5, 40, 12, 34, ['8d897d', '999182', '817d76'], flat=1.3)


@model('rock', 62)
def Boulder():
    heap(7, 66, 34, 98, ['737375', '8d897d', '999182', '817d76'], ['a39d8e', '7f9455'], .95)


@model('rock', 52)
def MossStone():
    heap(6, 58, 24, 82, ['66705f', '747b6c', '5a6258'], ['5f8a3f', '76a04a', '8bae55'], .95)


# --- steppe -------------------------------------------------------------------------------------------------------------

@model('tree', 26)
def Poplar():
    post(0, 0, -30, 40, 40, 190, '7a6048')
    for i in range(8):
        s = [96, 118, 126, 122, 108, 90, 68, 42][i]
        lump(rand(-6, 6), rand(-6, 6), 176+i*82, s, 84, ['8a9a3e', '9aa845'], ['b4b850', 'c8c35c'], i*.35)
        for k, t, x, y in ring(3, s*.5, i):
            box(x, y, 160+i*82, s*.42, s*.42, 58, ['7f9139', '9aa845'])


@model('bush', 20)
def SteppeShrub():
    for i, t, x, y in ring(7, 40, 0, .3):
        limb((0, 0, 0), (x, y, 56), 11, 8, '7b5b3e', 3)
        lump(x*1.15, y*1.15, rand(58, 80), 44, 34, ['8d8f43', 'a09a4a'], ['c2b25c', 'b5a852'], t)


@model('cover')
def GoldGrass():
    for i in range(10):
        x, y, h = rand(-38, 38), rand(-38, 38), rand(44, 84)
        post(x, y, -6, 8, 8, h, ['b79a45', 'a98a3c', 'c4a850'], i)
        post(x+3, y, h-8, 11, 11, 24, ['ecd07c', 'dfbb5c', 'f4e0a0'], i)


@model('cover')
def FeatherGrass():
    for i, t, x, y in ring(9, 1, 0, .3):
        r, h = rand(6, 20), rand(38, 62)
        post(x*r, y*r, -6, 7, 7, h, ['a8a456', 'b9ae5c'])
        box(x*(r+9), y*(r+9), h+2, 10, 22, 12, ['f2e8c8', 'e6d7a8'], -t)


@model('cover')
def Sagebrush():
    for i in range(9):
        x, y = rand(-34, 34), rand(-34, 34)
        post(x, y, 0, rand(20, 32), rand(20, 32), rand(18, 42), ['8d9c84', '9dab90', '7c8d78'], i)
        if i % 3 == 0:
            post(x, y, 38, 9, 9, 13, ['b09ac0', 'c5b1d0'])


@model('cover')
def Poppies():
    for i in range(7):
        x, y, h = rand(-38, 38), rand(-38, 38), rand(22, 44)
        post(x, y, -5, 5, 5, h+5, ['7c8c3e', '94a04a'])
        box(x, y, h+4, 18, 18, 10, ['d9452f', 'e85c38', 'c93a30'])
        box(x, y, h+9, 7, 7, 4, '3a2a2a')


@model('rock', 48)
def Standstone():
    for i in range(6):
        s = 78-i*7
        post(rand(-5, 5), rand(-5, 5), i*34-6, s, s*.8, 36, ['b39a72', 'a68c66', 'c2aa80'], i*.2)
    post(rand(-3, 3), 0, 196, 40, 34, 10, 'd2bd92')
    heap(4, 82, 14, 28, ['a68c66', 'b39a72'])


# --- the cold north -----------------------------------------------------------------------------------------------------

@model('tree', 32)
def Spruce():
    post(0, 0, -30, 46, 46, 180, '54392d')
    cone(['1f4540', '26514a', '2e5d4e', '3a6b54'], 236, 92, 9, 150, wing='214a43', droop=10)
    post(0, 0, 930, 22, 22, 60, '4a7d5c')


@model('tree', 28)
def Larch():
    post(0, 0, -30, 40, 40, 200, '6a4c3a')
    cone(['b98a34', 'c99a3c', 'd8ad48', 'e4c25e'], 260, 96, 6, 200, wing='a87a30', droop=6)


@model('bush', 18)
def Juniper():
    for i in range(6):
        s = 74-i*9
        lump(rand(-6, 6), rand(-6, 6), 18+i*30, s, 34, ['3d5f55', '476b5c'], ['5b806a', '6b8f74'], i*.5)
    for _ in range(10):
        box(rand(-36, 36), rand(-40, -30), rand(20, 110), 9, 9, 9, ['5a6fa8', '7d8fc4'])


@model('cover')
def Lingonberry():
    for i in range(9):
        x, y = rand(-36, 36), rand(-36, 36)
        post(x, y, 0, rand(16, 28), rand(16, 28), rand(10, 24), ['3f6a3c', '4f7a42', '5d6a34'], i)
        if i % 2:
            post(x+rand(-6, 6), y-6, 20, 10, 10, 9, ['d23b3f', 'e8584a'])


@model('cover')
def TaigaGrass():
    tuft(9, 36, 20, 46, ['6b7f4c', '7f8f55', '93995a', '5c7347'], None, (6, 11))


@model('rock', 56)
def GreyStone():
    heap(6, 62, 26, 92, ['6b737a', '7b838a', '5d656d'], ['8e979c', '79885f'], .9)


@model('tree', 34)
def SnowFir():
    post(0, 0, -30, 50, 50, 180, '4f382f')
    cone(['23504a', '2b5b50', '356757', '43765f'], 330, 104, 6, 190, ['eef4fa', 'dfeaf4'], wing='2a574e', droop=4)
    box(0, 0, 800, 44, 44, 50, 'f4f8fc')


@model('tree', 26)
def SnowBirch():
    post(0, 0, -30, 32, 32, 300, 'e2dcd2')
    for z in (40, 90, 150, 215):
        box(rand(-6, 6), -17, z, rand(12, 22), 3, 8, '4a4547')
    for i, t, x, y in ring(6, 110, .2, .25):
        z = 200+i*36
        limb((0, 0, z), (x, y, z+130), 18, 9, 'cfc8c0', 5)
        limb((x*.6, y*.6, z+76), (x*.6+y*.45, y*.6-x*.45, z+140), 10, 7, 'b9b1ab', 3)
        box(x*.8, y*.8, z+112, 40, 20, 8, 'f4f8fc', -t)
        box(x, y, z+142, 26, 26, 9, 'f4f8fc', -t)
    limb((0, 0, 270), (10, -6, 500), 26, 9, 'd8d1c8', 6)


@model('bush', 22)
def SnowHolly():
    for i, t, x, y in ring(6, 40, 0, .2):
        lump(x, y, rand(34, 60), 58, 52, ['2f5b48', '386852'], ['eef4fa', '386852'], t)
        box(x*1.5, y*1.5-6, rand(38, 62), 11, 11, 11, ['d43a3f', 'ee5a4c'])
    lump(0, 0, 88, 66, 50, ['386852'], ['f4f8fc'])
    for _ in range(5):
        box(rand(-30, 30), -36, rand(64, 104), 11, 11, 11, ['d43a3f', 'ee5a4c'])


@model('cover')
def SnowTuft():
    tuft(7, 32, 16, 40, ['a89c7a', 'b8ab86', '97906f'], 'f1f6fb', (6, 9))
    post(0, 0, -4, 62, 52, 10, 'eaf1f8', .4)


@model('rock', 58)
def SnowRock():
    heap(6, 60, 26, 88, ['68727e', '78828e', '59636f'], ['f1f6fb', 'e2ecf5'], .95)


@model('rock', 0)
def SnowDrift():
    for i in range(5):
        post(i*42-84, sin(i*1.3)*14, -6, 66, 58-abs(i-2)*9, 32-abs(i-2)*7, ['f4f8fc', 'e6eff7'], .1*i)
        post(i*42-84, 10+sin(i*1.3)*14, 20-abs(i-2)*7, 46, 30, 10, 'ffffff', .1*i)


ice = ['5f9fc4', '86c1dc', 'b4e0ee', 'e4f7fb']


@model('tree', 70)
def IceSpire():
    spire(0, 0, -20, 128, 660, ice, (24, 10), 7, .3)
    for i, (x, y, w, h) in enumerate([(-88, 24, 84, 380), (82, -30, 78, 300), (34, 86, 70, 420), (-46, -84, 66, 230), (112, 62, 46, 170), (-128, -36, 44, 150)]):
        spire(x, y, -20, w, h, ice, (x*.35, y*.35), 5, i*.7)
    for i, t, x, y in ring(8, 142, .2, .3):
        spire(x, y, -8, 34, rand(44, 92), ice[1:], (x*.12, y*.12), 3, t)
    for i in range(3):
        spire([4, -84, 38][i], [-46, -20, 48][i], 40, 26, [430, 210, 250][i], ['9fe6ff', 'd8f8ff'], (18, 6), 5, .3, True)


@model('tree', 26)
def FrozenTree():
    post(0, 0, -30, 40, 40, 210, '7fa3b8')
    for i, t, x, y in ring(7, 118, .1, .2):
        z = 150+i*30
        limb((0, 0, z), (x, y, z+128), 24, 11, ['8fb4c8', 'a7cbdb'], 5)
        for k in range(3):
            f = .55+.22*k
            post(x*f, y*f, z+128*f-34-rand(8, 40), 10, 10, rand(34, 60), ['d8f3fa', 'b4e0ee'])
        spire(x, y, z+124, 26, 58, ice[1:], (x*.12, y*.12), 3, t)
    limb((0, 0, 180), (0, 0, 420), 32, 14, '9cc0d2', 5)
    spire(0, 0, 410, 34, 90, ice[1:], (8, 0), 4)


@model('cover')
def IceShards():
    for i, t, x, y in ring(5, 26, .3, .4):
        spire(x, y, -4, rand(14, 22), rand(26, 66), ice[rand(0, 1):], (x*.5, y*.5), 3, t)


@model('cover')
def FrostBloom():
    for k in range(3):
        a, b, h = [(0, 0, 34), (30, -18, 22), (-28, 20, 26)][k]
        post(a, b, 0, 6, 6, h, '6f9db0')
        for i, t, x, y in ring(4, 10, k):
            box(a+x, b+y, h+2, 12, 12, 7, ['e6f6ff', 'c5def5', 'cfc6f2'], t)
        box(a, b, h+7, 9, 9, 7, '8f9fe0')


@model('rock', 64)
def IceBlock():
    heap(6, 66, 28, 96, ['6fadcf', '8cc4de', 'a5d5e8'], ['f1fafd', 'd8f0f8'], 1.0)


# --- vines, cedars and maples ------------------------------------------------------------------------------------------

@model('tree', 38)
def Olive():
    for i, (x, y, z, w) in enumerate([(0, 0, -30, 66), (9, 5, 34, 58), (-8, 8, 82, 54), (6, -6, 124, 50)]):
        post(x, y, z, w, w*.86, 66, ['8a7a66', '968672', '7c6d5b'], i*.3)
    for i, t, x, y in ring(6, 112, .2, .25):
        limb((0, 0, 160), (x, y, 262), 36, 22, '8a7a66', 3)
        lump(x*1.05, y*1.05, rand(268, 318), 116, 86, ['6f8060', '7d8d6b'], ['98a583', 'aab594'], t*.3)
        box(x*1.4, y*1.4-16, rand(232, 268), 12, 12, 15, ['40384a', '5b4a5e'])
    for i, t, x, y in ring(3, 52, .7):
        lump(x, y, 368, 104, 74, ['7d8d6b'], ['aab594', '98a583'], t)


@model('bush')
def Vine():
    """One trellised length. Rows run east and west."""
    for x in (-118, 0, 118):
        post(x, 0, -8, 12, 12, 138, '8a6442')
    for z in (66, 118):
        box(0, 0, z, 246, 5, 5, 'b08a5c')
    for i in range(6):
        x = i*46-115
        post(x, 0, 0, 13, 13, 74, ['5f4433', '6d5040'])
        lump(x+rand(-6, 6), rand(-5, 5), 96+rand(-10, 12), 56, 48, ['5d8036', '6d9040'], ['87a64a', '9bb556'], i*.4)
        for _ in range(2):
            box(x+rand(-18, 18), -29, rand(66, 92), 15, 12, 23, ['5b2f66', '74407a', '47265a'])


@model('tree', 26)
def Cypress():
    post(0, 0, -30, 34, 34, 110, '6a4d3b')
    for i in range(9):
        s = [62, 84, 96, 98, 92, 82, 68, 50, 30][i]
        box(0, 0, 90+i*76, s, s, 82, ['2f5240', '385e47', '2a4a3b'], i*.42)
        for k, t, x, y in ring(3, s*.42, i*.8):
            box(x, y, 104+i*76, s*.4, s*.4, 66, ['41694c', '385e47', '4d7753'], t)


@model('cover')
def Lavender():
    for i in range(10):
        x, y, h = rand(-34, 34), rand(-34, 34), rand(26, 42)
        post(x, y, -5, 7, 7, h, ['8a9a72', '9aa980'], i)
        post(x, y, h-8, 11, 11, 22, ['8f78c4', 'a58fd6', '7a64b0'], i)


@model('cover')
def DryGrass():
    tuft(9, 37, 16, 40, ['a5a050', 'b9ac5a', '8d9548', 'c9b868'])


@model('cover')
def Thyme():
    for i in range(9):
        x, y = rand(-38, 38), rand(-38, 38)
        post(x, y, 0, rand(20, 32), rand(20, 32), rand(8, 18), ['6f8656', '7f9562', '92a56f'], i)
        if i % 2:
            post(x, y, 14, 9, 9, 9, ['e2b7d2', 'f0d3e2'])


@model('rock', 54)
def Limestone():
    heap(6, 62, 22, 76, ['c9bda0', 'd8cdb0', 'b8ab8f'], ['e8dfc6'], 1.15)


def cedar(snow):
    post(0, 0, -30, 74, 74, 330, '6b4032')
    post(0, 0, 280, 50, 50, 420, '7a4a3a')
    for i, t, x, y in ring(5, 52, .3):
        post(x, y, -20, 34, 34, rand(40, 78), '6b4032', t)
    for i in range(6):
        z, r = 262+i*92, 232-i*36
        for k, t, x, y in ring(5, r*.62, i*.7, .1):
            box(x, y, z+rand(-8, 8), r*.72, r*.72, 34, ['2f5a4b', '386656', '274e42'], t)
            box(x*1.06, y*1.06, z+(24 if snow else 22), r*.62, r*.62, 14, ['f1f6fb', 'e3edf6'] if snow else ['4d7d62', '5b8a68'], t)
        box(0, 0, z+12, r*.8, r*.8, 40, '2f5a4b')
    box(0, 0, 806, 60, 60, 44, '386656')
    box(0, 0, 832, 48, 48, 14, 'f4f8fc' if snow else '6b9a72')


@model('tree', 44)
def SnowCedar():
    cedar(True)


@model('tree', 44)
def Cedar():
    cedar(False)


def maple(dark, light):
    post(0, 0, -30, 44, 44, 160, '54392f')
    for i, t, x, y in ring(5, 118, .5, .15):
        limb((0, 0, 110), (x, y, 246+i*14), 32, 17, '5f4136', 4)
        for k, u, a, b in ring(3, 48, t):
            lump(x+a, y+b, 268+i*14+rand(-10, 16), 92, 58, dark, light, u)
    for i, t, x, y in ring(4, 62, .2, .2):
        lump(x, y, rand(352, 388), 112, 66, dark, light, t)
    lump(0, 0, 432, 112, 62, dark, light)
    for _ in range(14):
        box(rand(-190, 190), rand(-190, 190), 2, 17, 17, 4, light, rand(0, 3))


@model('tree', 30)
def RedMaple():
    maple(['a8322b', 'bd3f2e'], ['d6553a', 'e56e48'])


@model('tree', 30)
def GoldMaple():
    maple(['c9732b', 'd58a34'], ['e6a647', 'f0bd60'])


@model('tree', 40)
def Bamboo():
    for i in range(9):
        t = i*2.4
        x, y = (16+i*8)*sin(t), (16+i*8)*cos(t)
        h, lean = rand(430, 690), (rand(-26, 26), rand(-26, 26))
        tint = pick(['7f9c4a', '92ad55', '6f8f45'])
        n = 5
        for k in range(n):
            f = k/n
            px, py = x+lean[0]*f*f*2, y+lean[1]*f*f*2
            post(px, py, h*f-12*(k == 0), 15, 15, h/n, tint)
            box(px, py, h*(f+1/n), 19, 19, 6, 'c2cf86')
        for k in range(6):
            f = .52+.09*k
            a = t+k*1.9
            box(x+lean[0]*f*f*2+32*sin(a), y+lean[1]*f*f*2+32*cos(a), h*f+18, 20, 62, 12, ['6d9a48', '86b058', '5a8a42'], -a)


@model('cover')
def MapleLeaves():
    for i in range(14):
        box(rand(-52, 52), rand(-52, 52), 2+i*.3, rand(12, 20), rand(12, 18), 4, ['c9452f', 'e2703c', 'e8a24a', 'a8322b'], i)


@model('cover')
def Iris():
    for i in range(6):
        x, y, h = rand(-30, 30), rand(-30, 30), rand(34, 54)
        post(x, y, -5, 9, 5, h, ['5f8a4a', '729b55'], i)
        if i % 2 == 0:
            box(x, y, h+2, 20, 20, 9, ['6a5fc0', '8478d6'], i)
            box(x, y, h+9, 10, 10, 9, ['a79df0', 'f3d36a'], i)


@model('cover')
def MossPad():
    post(0, 0, -3, 74, 74, 9, '5f8a3f')
    for i in range(7):
        post(rand(-40, 40), rand(-40, 40), -3, rand(28, 48), rand(28, 48), rand(9, 18), ['5f8a3f', '76a04a', '8bb058', '4f7a3a'], i*.4)


@model('rock', 46)
def GardenStone():
    post(0, 0, -8, 96, 74, 92, ['6d6f73', '7c7e82'], .2)
    post(4, 2, 80, 74, 56, 24, '8b8d90', .3)
    post(6, 0, 102, 58, 44, 9, '76a04a', .3)
    post(-58, -30, -8, 58, 54, 46, '7c7e82', -.2)
    post(-58, -30, 36, 50, 46, 7, '8bb058', -.2)
    post(56, -34, -8, 40, 44, 30, '6d6f73', .6)


# --- sand and water ----------------------------------------------------------------------------------------------------

def cactus_arm(s, y, z, reach, high):
    box(s*(26+reach/2), y, z, reach+24, 30, 30, '4d8552')
    post(s*(38+reach), y, z-15, 32, 32, high, ['5a9660', '4d8552'])
    post(s*(38+reach), y, z-15+high, 22, 22, 10, '7bb377')
    box(s*(38+reach), y, z+high-1, 14, 14, 11, 'f2a0b0')


@model('tree', 30)
def Saguaro():
    for i in range(5):
        post(0, 0, i*68-18, 54-i*2, 54-i*2, 69, ['4d8552', '558f59'])
        for k, t, x, y in ring(4, 27):
            box(x, y, i*68+20, 10, 10, 52, '74ad70')
    post(0, 0, 322, 38, 38, 14, '7bb377')
    for k, t, x, y in ring(3, 12):
        box(x, y, 340, 15, 15, 12, ['f6d2d8', 'f2a0b0'])
    cactus_arm(1, 0, 140, 34, 122)
    cactus_arm(-1, 4, 190, 26, 92)


@model('bush', 28)
def BarrelCactus():
    for a, b, s in [(0, 0, 66), (58, -22, 44), (-46, -34, 36)]:
        post(a, b, -6, s, s, s*.95, ['5f9a5c', '549054'], .2)
        post(a, b, s*.9-6, s*.72, s*.72, s*.18, '7db673', .2)
        for k, t, x, y in ring(6, s*.52):
            box(a+x, b+y, s*.44, 6, 6, s*.8, 'd9d99a')
        for k, t, x, y in ring(3, s*.17):
            box(a+x, b+y, s*1.08, s*.2, s*.2, 11, ['f28a4a', 'f6c24e', 'e8586a'])


@model('bush', 14)
def DryScrub():
    for i, t, x, y in ring(9, 46, 0, .25):
        h = rand(34, 74)
        limb((x*.1, y*.1, 0), (x*.85, y*.85, h*.8), 9, 6, ['9a7a55', '8a6a48'], 3)
        box(x, y, h, 26, 12, 9, ['b3a05a', 'c2ad66', 'a08c4c'], -t)
        if i % 2:
            box(x*1.25, y*1.25, h-12, 15, 15, 11, ['8f9450', 'c2ad66'], t)


@model('tree', 24)
def DeadThorn():
    limb((0, 0, -20), (18, 6, 150), 40, 26, '8c6f55', 4)
    for i, (x, y, z) in enumerate([(120, 20, 280), (-96, 40, 250), (30, -92, 232), (54, 96, 300), (-36, -40, 318)]):
        limb((18, 6, 140), (x*.6, y*.6, z*.8), 22, 14, ['8c6f55', '9b7d61'], 4)
        limb((x*.6, y*.6, z*.8), (x*1.1, y*1.1, z*.98), 13, 8, '9b7d61', 3)
        limb((x*.6, y*.6, z*.8), (x*.5+y*.3, y*.5-x*.3, z*1.1), 11, 7, 'a98a6c', 3)


@model('cover')
def DuneGrass():
    for i, t, x, y in ring(9, 1, 0, .3):
        r, h = rand(5, 17), rand(26, 58)
        post(x*r, y*r, -8, 6, 6, h, ['c2ab62', 'd0ba74', 'a99750'])
        box(x*(r+8), y*(r+8), h-9, 6, 18, 6, ['d9c584', 'c2ab62'], -t)


@model('rock', 66)
def Sandstone():
    for i in range(6):
        s = [150, 138, 122, 126, 96, 70][i]
        post(i*5-10, sin(i)*8, i*25-8, s, s*.78, 26, ['c98a55', 'dba468', 'b97646', 'e6b97e'][i % 4], .12*i)
    post(16, 4, 140, 52, 42, 14, 'efcb94')
    heap(4, 108, 16, 34, ['dba468', 'c98a55'], None, 1.2)


def palm(height, lean, fronds, bark, leaf, reach=5, nut=None):
    steps = 8
    px = py = 0
    for i in range(steps):
        f = i/steps
        px, py = lean[0]*f*f, lean[1]*f*f
        w = 44-16*f
        post(px, py, height*f-(24 if i == 0 else 0), w, w, height/steps*.72+(24 if i == 0 else 0), bark[0], f)
        post(px, py, height*(f+.72/steps), w+9, w+9, height/steps*.3, bark[1], f)
    tx, ty = lean
    box(tx, ty, height+6, 46, 46, 40, leaf[0])
    for i, t, x, y in ring(fronds, 1, .2, .12):
        rise = 26 if i % 2 else 0
        for k in range(reach):
            r = 28+42*k
            z = height+24+rise+20*k-9.5*k*k
            wide = [28, 44, 48, 38, 22][min(k, 4)]
            box(tx+x*r, ty+y*r, z, wide, 48, 11, leaf[1+(i+k) % (len(leaf)-1)], -t)
            box(tx+x*r, ty+y*r, z+6, 8, 48, 6, leaf[-1], -t)
    if nut:
        for i, t, x, y in ring(5, 32, .5):
            box(tx+x, ty+y, height-14, 24, 24, 26, nut)


@model('tree', 26)
def DatePalm():
    palm(430, (38, -14), 9, ['8a6646', 'a57f58'], ['4f7a3a', '5c8a40', '6d9a48', '86ad55'], nut=['c9702e', 'a8502a', 'dd8f3c'])


@model('tree', 24)
def CoconutPalm():
    palm(520, (150, -40), 8, ['9a8468', 'b59d7c'], ['4a8a3f', '5a9c46', '6fae50', '93c564'], nut=['7a5236', '6a442c'])


@model('bush', 22)
def FanPalm():
    post(0, 0, -8, 30, 30, 52, '8a6646')
    for i, t, x, y in ring(9, 1, 0, .1):
        z = 62+26*(i % 3)
        limb((0, 0, 44), (x*52, y*52, z+18), 8, 6, '7d9a48', 3)
        for s in (-1, 0, 1):
            a = t+s*.42
            box(52*x+26*sin(a), 52*y+26*cos(a), z+24-abs(s)*6, 15, 48, 8, ['5c8f42', '73a44e', '88b45a'], -a)


@model('cover')
def Reeds():
    for i in range(10):
        x, y, h = rand(-34, 34), rand(-34, 34), rand(56, 118)
        post(x, y, -10, 8, 8, h+10, ['6f8a45', '84a052', '96ad5a'], i)
        if i % 3 == 0:
            post(x, y, h-6, 13, 13, 32, ['84432c', '9a5535'])


@model('cover')
def Papyrus():
    for i in range(5):
        x, y, h = rand(-28, 28), rand(-28, 28), rand(88, 136)
        post(x, y, -10, 7, 7, h+10, '6f9a4a')
        for s in (0, 1):
            box(x, y, h+6-s*7, 42, 11, 9, ['a5c25e', '92b454'], i+s*1.57)


@model('cover')
def LushGrass():
    tuft(10, 36, 22, 54, ['4f8a3c', '65a047', '7fb554', '427a38'], None, (7, 13))


@model('cover')
def Hibiscus():
    for i in range(6):
        x, y = rand(-30, 30), rand(-30, 30)
        post(x, y, 0, 32, 32, rand(26, 46), ['3f7a3c', '4f8c44'], i)
        if i % 2:
            box(x, y-6, 50, 24, 24, 10, ['e8486a', 'f2705a'], i)
            box(x, y-6, 58, 8, 8, 12, 'ffd968')


@model('tree', 60)
def Mangrove():
    for i, t, x, y in ring(9, 128, .1, .2):
        r = 1 if i % 2 else .72
        for k in range(5):
            f = k/4
            post(x*r*(1-f**1.6), y*r*(1-f**1.6), -40+f*150, 22, 22, 58, ['6a4a3e', '7b594a', '5d4036'], t)
    limb((0, 0, 130), (14, -8, 330), 56, 40, '6f4f41', 5)
    for i, t, x, y in ring(6, 140, .3, .2):
        limb((10, -6, 270), (x, y, 372), 34, 22, '6f4f41', 3)
        lump(x*1.05, y*1.05, rand(380, 430), 136, 92, ['2f6a4a', '3a7a50'], ['55935a', '6fa863'], t*.3)
    for i, t, x, y in ring(4, 72, .8, .2):
        lump(x, y, rand(478, 510), 128, 88, ['3a7a50'], ['6fa863', '55935a'], t*.3)
    for i, t, x, y in ring(8, 158, .1, .2):
        post(x, y, rand(230, 280), 9, 9, rand(70, 130), ['7fa566', '5f8a5a'])


@model('bush', 24)
def MangroveSprout():
    for i, t, x, y in ring(5, 42, .2, .2):
        for k in range(3):
            f = k/2
            post(x*(1-f*.9), y*(1-f*.9), -20+f*50, 12, 12, 34, ['7b594a', '6a4a3e'])
    post(0, 0, 44, 18, 18, 70, '7b594a')
    for i, t, x, y in ring(4, 32, .6, .2):
        lump(x, y, rand(116, 144), 58, 42, ['3a7a50', '2f6a4a'], ['6fa863', '84b86c'], t)


@model('tree', 34)
def LanternCap():
    post(0, 0, -20, 58, 58, 130, ['cfc3c8', 'bfb2bd'])
    post(4, 0, 100, 46, 46, 110, 'ddd3d6')
    post(4, 0, 196, 190, 190, 26, '3d8a8a', .1)
    for i, t, x, y in ring(8, 86):
        box(4+x, y, 186, 22, 22, 26, 'e8ffe8', t, True)
    box(4, 0, 190, 150, 150, 14, '8ff5d0', .1, True)
    post(4, 0, 220, 158, 158, 34, '4a9e98', .1)
    post(4, 0, 252, 104, 104, 24, '62b5a8', .1)
    for x, y, z in [(-60, -52, 224), (48, -66, 224), (66, 30, 224), (-22, 58, 224), (10, -20, 276), (-30, -62, 250)]:
        box(x, y, z, 26, 26, 12, 'd6fff0', .1, True)
    for a, b, h in [(74, -56, 56), (-70, 40, 40), (-52, -74, 30)]:
        post(a, b, -10, 18, 18, h+10, 'cfc3c8')
        post(a, b, h, 58, 58, 18, '4a9e98')
        box(a, b, h-3, 42, 42, 8, '8ff5d0', 0, True)
        post(a, b, h+17, 34, 34, 11, '62b5a8')


@model('cover')
def Glowcaps():
    for i in range(4):
        x, y, h = rand(-30, 30), rand(-30, 30), rand(14, 34)
        post(x, y, 0, 8, 8, h, 'cfc3c8')
        box(x, y, h+4, 28, 28, 9, ['4a9e98', '7a6ab8'])
        box(x, y, h-2, 20, 20, 5, ['8ff5d0', 'b9a8ff'], 0, True)
        box(x+6, y-6, h+10, 8, 8, 5, 'd6fff0', 0, True)


@model('cover')
def RootKnees():
    for i in range(9):
        x, y = rand(-46, 46), rand(-46, 46)
        post(x, y, -10, rand(9, 15), rand(9, 15), rand(24, 58), ['6a4a3e', '7b594a', '4f6a45'], i)


@model('rock', 44)
def MudStone():
    heap(6, 52, 18, 58, ['4f5a52', '5f6a5c', '6b5f50'], ['5f8f52', '4a7a4a'], 1.2)


# --- the warm south ----------------------------------------------------------------------------------------------------

@model('tree', 34)
def Acacia():
    limb((0, 0, -20), (-14, 0, 170), 46, 36, '6f5040', 4)
    for i, (x, y, z) in enumerate([(140, 30, 372), (-128, 54, 400), (20, -120, 352), (-30, 140, 380), (-150, -70, 344)]):
        limb((-14, 0, 160), (x, y, z), 28, 15, '7a5a48', 5)
        s = 190 if i < 2 else 160
        box(x, y, z+22, s, s*.86, 34, ['5f7a35', '6d863b'], i*.4)
        box(x, y, z+44, s*.84, s*.72, 20, ['8a9d47', '9cab52'], i*.4)
        for k, t, a, b in ring(4, s*.5, i):
            box(x+a, y+b, z+14, 58, 58, 24, ['6d863b', '7c9241'], t)
    box(0, 10, 424, 210, 180, 32, '7c9241', .2)
    box(0, 10, 444, 170, 146, 18, 'a5b257', .2)


@model('tree', 88)
def Baobab():
    for i in range(5):
        s = [176, 162, 158, 146, 122][i]
        post(rand(-4, 4), rand(-4, 4), i*78-24, s, s, 80, ['9a7a68', 'a5846f', '8d6f5f'], i*.2)
    for i, t, x, y in ring(8, 86, .1, .1):
        post(x, y, -20, 40, 40, rand(60, 130), ['8d6f5f', '9a7a68'], t)
    for i, t, x, y in ring(7, 170, .3, .12):
        z = 470+30*(i % 3)
        limb((x*.2, y*.2, 344), (x*.72, y*.72, z-20), 44, 26, 'a5846f', 3)
        limb((x*.72, y*.72, z-20), (x*1.15, y*1.15, z+36), 22, 12, 'a5846f', 2)
        lump(x*1.12, y*1.12, z+62, 88, 42, ['6d863b', '7c9241'], ['a0ae52', '8f9f49'], t)
        box(x*.7, y*.7, z+30, 60, 60, 28, ['7c9241', '8f9f49'], t)


@model('rock', 58)
def TermiteMound():
    for i in range(7):
        s = 104-i*13
        post(sin(i)*7, cos(i*1.7)*6, i*38-10, s, s*.86, 42, ['b5663c', 'c2744a', 'a5582f'], i*.35)
    spire(46, 18, -8, 54, 170, ['a5582f', 'b5663c', 'cf8557'], (12, 6), 4, .4)
    spire(-44, -16, -8, 46, 130, ['b5663c', 'c2744a', 'cf8557'], (-10, -4), 4, .8)
    for x, y, z in [(-18, -44, 60), (20, -38, 112), (-4, -28, 164)]:
        box(x, y, z, 13, 9, 15, '5a2d1c')


@model('cover')
def SavannaGrass():
    for i in range(10):
        x, y, h = rand(-38, 38), rand(-38, 38), rand(32, 66)
        post(x, y, -6, 8, 8, h, ['c09a4a', 'ad8a40', 'cfae5c', '94883e'], i)
        if i % 3 == 0:
            post(x, y, h-8, 12, 12, 16, ['e8cd88', 'd98a55'])


@model('cover')
def Aloe():
    for i, t, x, y in ring(9, 1, 0, .1):
        for k in range(2):
            box(x*(12+15*k), y*(12+15*k), 14+13*k, 12, 21, 13, ['5f9a72', '74ad82'], -t)
    post(0, 0, 0, 7, 7, 68, 'a5764a')
    for i in range(3):
        box(0, 0, 54+i*12, 17-i*4, 17-i*4, 12, ['ee6a3c', 'f59248'])


@model('rock', 60)
def RedStone():
    heap(6, 66, 26, 100, ['a8583c', 'b86a48', '95492f'], ['d08a62', 'c67a54'], .95)


glass = ['5a8fb0', '7fc0cf', 'b1e8e4', 'e8fff8']
violet = ['7a68b8', '9f8ed8', 'c9bdf2', 'f1ebff']


@model('tree', 32)
def CrystalTree():
    spire(0, 0, -20, 58, 330, ['55607e', '6a7a98', '8398b2'], (12, 0), 6)
    for i, t, x, y in ring(6, 124, .3, .15):
        z = 190+i*26
        limb((8, 0, z), (x, y, z+96), 24, 14, ['6a7a98', '8398b2'], 4)
        tone = glass if i % 2 else violet
        for k, u, a, b in ring(5, 26, t):
            spire(x+a, y+b, z+70, 34, rand(78, 128), tone[1:], (a*1.5, b*1.5), 3, u)
        spire(x, y, z+84, 26, 118, ['baf7ff', 'eaffff'] if i % 2 else ['d9c8ff', 'f6eeff'], (x*.12, y*.12), 3, t, True)
        post(x*.6, y*.6, z+18, 10, 10, 30, tone[2:])
    for k, u, a, b in ring(5, 36, .5):
        spire(12+a, b, 316, 44, 156, glass[1:], (a, b), 4, u)
    spire(12, 0, 330, 34, 176, ['baf7ff', 'eaffff'], (6, 0), 4, 0, True)


@model('tree', 26)
def GlassPine():
    post(0, 0, -20, 34, 34, 130, '5a6a86')
    for i in range(6):
        s, z = 196-i*30, 110+i*84
        for k, t, x, y in ring(6, s*.42, i*.5):
            spire(x, y, z, s*.34, 70, [glass, violet][i % 2][1:], (x*.42, y*.42), 2, t)
        post(0, 0, z, s*.5, s*.5, 84, ['6fa9c0', '8a7cc6'][i % 2], i*.4)
    spire(0, 0, 610, 40, 110, ['d8fff8', 'ffffff'], (0, 0), 3, .4, True)


@model('cover')
def GlassReeds():
    for i in range(7):
        x, y, h = rand(-32, 32), rand(-32, 32), rand(60, 122)
        spire(x, y, -6, 12, h, glass[rand(0, 1):], (rand(-10, 10), rand(-10, 10)), 2, i)
        if i % 3 == 0:
            box(x, y, h+3, 11, 11, 22, 'c8fff4', i, True)


@model('cover')
def PrismBloom():
    for k in range(2):
        a, b, h = [(-12, 6, 42), (22, -14, 27)][k]
        post(a, b, 0, 6, 6, h, '6f8ab0')
        for i, t, x, y in ring(4, 11, k):
            spire(a+x, b+y, h-3, 14, 22, violet[1:] if k else ['e79ac8', 'f7c6e2'], (x, y), 2, t)
        box(a, b, h+5, 8, 8, 9, 'fff3c8', 0, True)


@model('cover')
def PaleGrass():
    tuft(9, 36, 18, 44, ['7fae9c', '96c2ac', '6a9a92', 'b2d4bc'])


@model('rock', 50)
def PrismStone():
    heap(4, 56, 24, 56, ['5b6580', '6b7690', '4d566f'])
    for i, (x, y, w, h) in enumerate([(0, 0, 44, 150), (-38, 14, 34, 104), (36, -14, 32, 88), (10, 40, 28, 116), (-18, -40, 26, 70)]):
        spire(x, y, 10, w, h, [glass, violet][i % 2], (x*.45, y*.45), 4, i*.6)
    spire(6, -16, 20, 20, 104, ['baf7ff', 'eaffff'], (6, -8), 3, .4, True)


# --- moss, fire and heath ----------------------------------------------------------------------------------------------

@model('tree', 18)
def DwarfBirch():
    for i, (x, y, z) in enumerate([(64, 12, 150), (-58, 32, 166), (6, -60, 138), (-10, 60, 180)]):
        limb((x*.12, y*.12, -10), (x, y, z), 18, 11, 'd6c7b2', 5)
        box(x*.5, y*.5-7, z*.45, 12, 5, 8, '4b423a')
        for k, t, a, b in ring(3, 34, i):
            lump(x+a, y+b, z+rand(6, 40), 62, 42, ['a8913a', '8f9a42'], ['cdb14e', 'dcc462'], t)


@model('bush')
def MossMound():
    for i in range(7):
        t = i*2.4
        r = 0 if i == 0 else 48
        post(r*sin(t), r*cos(t), -6, rand(70, 92), rand(66, 88), rand(34, 48) if i else 66, ['5f8a3a', '6f9a42', '527a36'], t)
        post(r*sin(t), r*cos(t), 28 if i else 58, 56, 54, 14, ['8fb552', 'a2c25c'], t)
    for _ in range(6):
        post(rand(-56, 56), rand(-56, 56), 38, 5, 5, 24, 'c26a45')


@model('cover')
def CottonGrass():
    for i in range(9):
        x, y, h = rand(-36, 36), rand(-36, 36), rand(24, 48)
        post(x, y, -5, 5, 5, h+5, ['7f8f4a', '96a055'])
        if i % 4 != 3:
            box(x+3, y, h+5, 15, 15, 14, ['fbf8ee', 'efeadb'], i)


@model('cover')
def Cloudberry():
    for i in range(8):
        x, y = rand(-38, 38), rand(-38, 38)
        post(x, y, 0, rand(22, 32), rand(22, 32), rand(8, 17), ['6b8a3e', '8a9a42', 'a5803c'], i)
        if i % 2:
            post(x, y, 15, 12, 12, 11, ['f0933a', 'f6b050'])


@model('rock', 52)
def LichenStone():
    heap(6, 58, 22, 76, ['7a807c', '8a908a', '6a706e'], ['b9c46a', 'd6a84e', '9fb06a'], 1.1)


@model('tree', 32)
def CharTree():
    limb((0, 0, -20), (-10, 8, 210), 52, 34, ['2f2a2d', '3a3437'], 5)
    for i, (x, y, z) in enumerate([(104, 26, 330), (-96, -10, 356), (14, 94, 300), (-28, -84, 276), (30, -10, 400)]):
        limb((-10, 8, 170), (x*.62, y*.62, z*.78), 28, 18, ['2f2a2d', '3a3437'], 4)
        limb((x*.62, y*.62, z*.78), (x, y, z), 16, 9, '463e40', 3)
        limb((x*.62, y*.62, z*.78), (x*.7+y*.4, y*.7-x*.4, z*.98), 12, 8, '463e40', 2)
        box(x, y, z+8, 11, 11, 13, ['ff9a3c', 'ff6a2a'], i, True)
    for x, y, z, h in [(-3, -25, 40, 54), (-7, -21, 112, 40), (22, 2, 70, 44)]:
        box(x, y, z, 9, 9, h, ['ff7a2c', 'ffa44a'], 0, True)


@model('rock', 72)
def BasaltColumns():
    for i in range(13):
        t = i*2.4
        r = 25*math.sqrt(i)
        h = max(24, 214-r*1.7+rand(-26, 26))
        post(r*sin(t), r*cos(t), -10, 42, 42, h+10, ['3d3c44', '484750', '33323a'], .5236*(i % 2))
        post(r*sin(t), r*cos(t), h-1, 37, 37, 7, ['5c5b64', '6a6972'], .5236*(i % 2))


@model('rock', 62)
def SteamVent():
    for i, t, x, y in ring(8, 54, 0, .1):
        post(x, y, -8, 42, 42, rand(26, 50), ['3d3c44', '4b4750', '5a4a45'], t)
        if i % 2:
            post(x*1.05, y*1.05, 34, 28, 28, 9, ['d8b04a', 'c99a3c'], t)
    post(0, 0, -6, 84, 84, 14, '2b2529')
    box(0, 0, 11, 62, 62, 7, 'ff7a2c', .4, True)
    for i in range(6):
        s = 26+i*11
        box(sin(i*1.3)*9+i*5, cos(i*1.1)*8, 46+i*36, s, s, s*.7, ['e9ebee', 'f6f7f8', 'd9dde2'], i*.5)


@model('cover')
def EmberOrchid():
    for i in range(3):
        x, y, h = [(0, 6, 56), (28, -16, 38), (-26, -10, 44)][i]
        post(x, y, 0, 6, 6, h, '4a6a44')
        box(x, y, 7, 38, 12, 8, ['3f6a45', '527d50'], i*1.1)
        for k in range(3):
            box(x+9*(k % 2)-4, y-5, h-k*13, 19-k*2, 14, 11, ['e85aa0', 'f283b8', 'd8489a'], i)
        box(x, y-12, h-3, 7, 6, 7, 'ffe27a')


@model('cover')
def AshGrass():
    tuft(8, 34, 16, 42, ['6b6660', '7c7568', '575350', '8f7a5c'], None, (6, 10))


@model('rock', 48)
def LavaStone():
    heap(6, 56, 24, 72, ['35323a', '423e46', '2a282e'], None, 1.1)
    for x, y, z, w, d, h in [(0, -40, 30, 10, 9, 44), (24, -34, 16, 34, 9, 9), (-30, -24, 20, 9, 26, 10), (0, 0, 74, 40, 10, 6), (8, 0, 74, 9, 38, 6)]:
        box(x, y, z, w, d, h, ['ff7a2c', 'ff9a3c'], .2, True)


@model('tree', 22)
def Rowan():
    limb((0, 0, -20), (6, 0, 180), 34, 26, '77706c', 4)
    for i, t, x, y in ring(6, 84, .2, .2):
        limb((4, 0, 140), (x, y, 236), 20, 13, '77706c', 3)
        lump(x*1.05, y*1.05, rand(240, 300), 94, 72, ['4c7a40', '5d8a48'], ['7da155', '6e9450'], t)
        for _ in range(3):
            box(x*1.3+rand(-22, 22), y*1.3-16+rand(-14, 8), rand(214, 268), 19, 19, 15, ['e04a34', 'f06a3c'])
    lump(0, 0, 356, 112, 78, ['5d8a48'], ['7da155'])


@model('tree', 26)
def WindPine():
    limb((0, 0, -20), (70, 24, 230), 40, 26, '6b4a3c', 6)
    limb((70, 24, 220), (170, 52, 312), 24, 14, '6b4a3c', 4)
    for i, (x, y, z, s) in enumerate([(62, 26, 262, 128), (134, 40, 292, 138), (204, 60, 330, 122), (118, -26, 334, 104), (150, 92, 344, 100), (262, 74, 356, 84)]):
        box(x, y, z, s, s*.8, 36, ['3a6a52', '43745a'], .3)
        box(x+8, y+3, z+25, s*.8, s*.62, 18, ['5c8c64', '6d9b6e'], .3)


@model('bush', 24)
def Gorse():
    for i, t, x, y in ring(7, 42, 0, .25):
        lump(x, y, rand(28, 56), 54, 48, ['4f6f3a', '5d7d40'], ['e8bf3a', 'f4d252', '5d7d40'], t)
        box(x*1.3, y*1.3-6, rand(30, 66), 18, 18, 14, ['f4d252', 'e8bf3a'], t)
    lump(0, 0, 82, 60, 44, ['5d7d40'], ['f4d252'])


@model('cover')
def Heather():
    for i in range(9):
        x, y, h = rand(-36, 36), rand(-38, 38), rand(22, 46)
        post(x, y, -5, 22, 22, h, ['5c7a48', '6d8850', '4f6b42'], i)
        post(x, y, h-7, 24, 24, 15, ['ba81ad', '905d92', 'ac78a6', 'cf9cc2'], i)


@model('cover')
def HeathGrass():
    tuft(9, 37, 18, 44, ['8a8a4e', '9d9858', '76804a', 'b0a466'])


@model('cover')
def Bracken():
    post(0, 0, -5, 20, 20, 28, '8f7a3c')
    for i, t, x, y in ring(7, 1, 0, .15):
        for k in range(3):
            box(x*(12+17*k), y*(12+17*k), 24+12*(k == 1)-3*k, 24-4*k, 19, 9, ['a5703a', 'b98545', '8f7a3c'], -t)


@model('rock', 56)
def Slate():
    for i in range(7):
        x = i*22-66
        h = [48, 92, 146, 118, 164, 84, 40][i]
        post(x, sin(i*1.9)*16, -10, 19, 78-abs(i-3)*8, h+10, ['4d5566', '5b6476', '434a5a', '68728a'], .14)
    heap(4, 86, 10, 20, ['5b6476', '4d5566'], None, 1.7)


@model('rock', 0)
def SlateScree():
    for i in range(8):
        post(rand(-56, 56), rand(-50, 50), -3, rand(30, 62), rand(22, 46), rand(8, 20), ['4d5566', '5b6476', '68728a', '7a849a'], i*.5)


# --- reef ---------------------------------------------------------------------------------------------------------------

@model('bush', 26)
def Pandanus():
    for i, t, x, y in ring(5, 34, .2, .1):
        limb((x, y, -10), (x*.15, y*.15, 60), 12, 12, 'a58c6c', 3)
    post(0, 0, 44, 24, 24, 62, '9a8062')
    for i, t, x, y in ring(10, 1, .1, .1):
        for k in range(3):
            box(x*(18+30*k), y*(18+30*k), 122+(i % 3)*13+16*k-13*k*k, 15, 34, 9, ['5a9a55', '6fae5c', '88c070'], -t)
    box(20, -24, 104, 24, 24, 26, ['e8903c', 'f0ab4a'])


@model('cover')
def BeachGrass():
    for i, t, x, y in ring(9, 1, 0, .3):
        r, h = rand(5, 22), rand(28, 60)
        post(x*r, y*r, -8, 7, 7, h, ['8fae5a', 'a5bd66', 'c2c77a'])
        box(x*(r+7), y*(r+7), h-8, 7, 16, 6, ['c2c77a', 'a5bd66'], -t)


@model('cover')
def Shells():
    for i in range(5):
        x, y = rand(-44, 44), rand(-44, 44)
        post(x, y, 0, 21, 17, 9, ['f5d9c4', 'efb9a4', 'f7eadb'], i)
        post(x+3, y, 8, 12, 11, 7, ['fbeee2', 'e59a88'], i)
    for i, t, x, y in ring(5, 13):
        post(26+x, 20+y, 0, 9, 17, 7, 'f08a4a', -t)
    post(26, 20, 0, 14, 14, 9, 'f6a868')


@model('bush', 30)
def FanCoral():
    for i, (x, h) in enumerate([(0, 116), (-30, 92), (30, 98), (-58, 60), (58, 66)]):
        limb((x*.2, 0, -8), (x, 0, h), 18, 10, ['e85a6a', 'f0757a'], 5)
        for s in (-1, 1):
            box(x+s*13, 0, h*.7, 21, 9, 9, 'f58f8c')
            box(x+s*10, 0, h+3, 15, 9, 13, ['f9aba0', 'f58f8c'])
    for a, b, s in [(52, -36, 46), (-44, -40, 36)]:
        post(a, b, -6, s, s, s*.7, ['e8a63c', 'f0b850'], .3)
        for k in range(3):
            box(a+(k-1)*s*.3, b, s*.66, s*.14, s*.9, 6, 'c9812c', .3)
    for i in range(4):
        post(24-i*17, 34, -6, 13, 13, 40+13*(i % 2), ['8a6ad0', 'a488e4'])
        post(24-i*17, 34, 34+13*(i % 2), 8, 8, 7, 'd3c0ff')


@model('rock', 56)
def ReefStone():
    heap(6, 60, 22, 80, ['b3a68c', 'c4b89c', '9c9280'], ['e0d6bc', '7fae8a'], 1.1)
    for _ in range(5):
        box(rand(-60, 60), rand(-66, -40), rand(8, 24), 12, 12, 10, ['f0757a', 'e8a63c', 'fbeee2'])


# --- things to gather --------------------------------------------------------------------------------------------------

def bedrock(color, cap=None):
    """A low broken base, so every vein stands on the same kind of stone."""
    for i, t, x, y in ring(8, 58, .2, .15):
        h = rand(20, 46)
        post(x, y, -10, rand(42, 58), rand(42, 58), h+10, color, t)
        if cap and i % 2:
            post(x, y, h-1, 38, 38, 6, cap, t)
    post(0, 0, -10, 92, 92, 62, color, .3)


@model('node', 60)
def OreCopper():
    bedrock(['5b5450', '6b625c', '4d4743'])
    for x, y, z, s in [(0, 0, 50, 66), (-38, -18, 34, 46), (36, -22, 38, 48), (16, 34, 44, 44), (-22, 30, 54, 38), (4, -48, 14, 34)]:
        post(x, y, z-12, s, s, s*.85, ['d0713a', 'c0602e'], x*.02)
        post(x, y, z-12+s*.8, s*.66, s*.66, s*.24, ['f2a060', 'ef8f4c'], x*.02)
        box(x-s*.32, y-s*.5, z+s*.2, s*.3, 7, s*.34, ['4fb39a', '6bc9ad'], x*.02)
    for x, y in [(-60, -40), (62, -34), (52, 40)]:
        post(x, y, 24, 20, 20, 19, ['e98544', 'f2a060'], .5)


@model('node', 58)
def OreTin():
    bedrock(['6b6a66', '7a7974', '5c5b58'])
    for i, (x, y, h) in enumerate([(0, 6, 92), (-34, -14, 66), (34, -10, 74), (8, -40, 44), (-10, 42, 58)]):
        for k in range(int(h/15)):
            s = 46-(k % 2)*13
            post(x+(k % 3)*3, y, 30+k*15, s, s, 14, ['d6dbd2', 'b9c0b8', 'e8ece4'][k % 3], k*.35+i)


@model('node', 58)
def OreIron():
    for i in range(6):
        w = 126-i*13
        post(i*4-10, 0, i*27-10, w, w*.72, 28, ['6a4a44', 'a8452e', '58403c', 'c2563a'][i % 4], .09*i)
    for x, y, z in [(-34, -46, 24), (22, -44, 58), (-10, -38, 98), (44, -30, 20), (12, -30, 128)]:
        box(x, y, z, 30, 20, 24, ['e07a4a', 'd0603a'], .2)
        box(x-5, y-11, z+5, 11, 5, 9, 'f6b088', .2)
    heap(5, 88, 12, 32, ['58403c', 'a8452e', '6a4a44'])


@model('node', 58)
def OreSilver():
    bedrock(['4a4f5c', '565c6a', '3f4450'])
    for s, x in [(1, -26), (-1, 28)]:
        for i in range(5):
            post(x+s*i*3, s*6, 30+i*24, 58-i*9, 50-i*8, 25, ['565c6a', '4a4f5c'], .2*s)
            box(x+s*i*3+4*s, s*6-(26-i*4), 44+i*24, 44-i*7, 9, 10, ['f2f6fa', 'd8e0ea'], .2*s)
        spire(x+s*14, s*6, 146, 20, 44, ['d8e0ea', 'ffffff'], (s*4, 0), 3)
    for x, y in [(-56, -34), (54, -38), (2, -58)]:
        spire(x, y, 18, 18, 40, ['c5cfdb', 'f2f6fa', 'ffffff'], (x*.15, -5), 3, .5)


@model('node', 58)
def OreGold():
    bedrock(['7d6f62', '8d7e6f', '6e6157'])
    for i, (x, y, w, h) in enumerate([(0, 6, 72, 118), (-40, -8, 50, 78), (40, -4, 52, 90)]):
        post(x, y, 0, w, w*.8, h, ['efe6d6', 'ddd2c0'], i*.2)
    for x, y, z, w, h in [(-14, -28, 24, 20, 30), (2, -28, 46, 24, 28), (-10, -28, 70, 24, 30), (10, -28, 96, 28, 30), (-42, -32, 40, 24, 42), (42, -30, 34, 22, 36), (34, -30, 64, 26, 30)]:
        box(x, y, z, w, 16, h, ['f6c02e', 'ffd95a', 'eaa81e'])
    post(0, 6, 114, 42, 34, 15, 'ffd95a', .3)
    post(40, -4, 87, 30, 26, 12, 'f6c02e', .2)
    for x, y in [(-60, -44), (30, -62), (66, 28)]:
        post(x, y, 6, 22, 22, 20, ['ffd95a', 'f6c02e'], .6)


@model('node', 58)
def OreCobalt():
    bedrock(['3f4048', '4b4c55', '35363d'])
    for i, (x, y, z, s) in enumerate([(0, 4, 34, 74), (-40, -14, 26, 50), (40, -16, 28, 54), (14, -44, 12, 40), (-14, 40, 34, 48), (4, 4, 96, 44), (-26, -8, 72, 30)]):
        post(x, y, z, s, s, s*.9, ['2450c4', '1c3fa6', '2f62dc'], i*.35)
        post(x, y, z+s*.88, s*.72, s*.72, 7, ['6a98ff', '86b0ff'], i*.35)


@model('node', 56)
def OreCrystal():
    bedrock(['4b4a5e', '57566c', '403f52'])
    for i, (x, y, w, h) in enumerate([(0, 4, 48, 178), (-36, -12, 38, 122), (38, -8, 36, 134), (8, -42, 30, 82), (-14, 40, 34, 140), (44, 36, 26, 84), (-52, 24, 24, 72)]):
        spire(x, y, 20, w, h, ['8a58d8', 'b07ef0', 'd8b4ff', 'f6e8ff'], (x*.55, y*.55), 4, i*.5)
    for x, y, h in [(12, -20, 132), (-26, -28, 84), (30, -26, 86)]:
        spire(x, y, 24, 17, h, ['d9a8ff', 'fbe8ff'], (x*.4, y*.2), 3, .4, True)


@model('node', 58)
def OreSalt():
    for i, (x, y, z, s) in enumerate([(0, 6, 0, 86), (-46, -10, 0, 60), (48, -6, 0, 66), (6, -48, 0, 48), (-4, 50, 0, 56), (6, 8, 76, 58), (-34, -4, 54, 36), (42, 2, 60, 38), (0, 12, 128, 34), (62, 44, 0, 36), (-58, 38, 0, 40)]):
        post(x, y, z-6, s, s, s*.94, ['f6eee8', 'f2d6d0', 'ffffff', 'e9b8b4'][i % 4], .05)
        post(x-s*.14, y-s*.14, z-6+s*.93, s*.6, s*.6, 6, 'ffffff', .05)


@model('node', 56)
def OreObsidian():
    for i, t, x, y in ring(7, 60, .1, .2):
        post(x, y, -10, 46, 46, rand(24, 42), ['4d4540', '5a514a'], t)
    for i, (x, y, w, h) in enumerate([(0, 0, 60, 196), (-36, -10, 44, 132), (38, -6, 46, 152), (10, -42, 34, 88), (-16, 38, 38, 144)]):
        spire(x, y, -6, w, h, ['17141f', '221c30', '2f2645'], (x*.5+10, y*.5), 5, .5+i*.4)
        for k in range(3):
            f = .14+k*.25
            box(x+(x*.5+10)*f-w*.36*(1-.7*f), y+y*.5*f-w*.42*(1-.7*f), h*f+16, 7, 7, h*.18, ['8f7ad8', 'c4b4ff'], .5+i*.4)


@model('node', 66)
def OreStarmetal():
    for i, t, x, y in ring(10, 92, 0, .08):
        post(x, y, -10, 46, 46, rand(20, 38), ['4a3f3a', '5a4c44', '3b3330'], t)
    post(0, 0, -8, 132, 132, 14, '2b2526', .3)
    for x, y, z, s in [(0, 0, 4, 92), (-22, -14, 26, 66), (24, 10, 30, 66), (4, -6, 70, 56)]:
        post(x, y, z, s, s, s*.72, ['3b4660', '4a5878', '2f3850'], x*.02)
    post(2, 0, 108, 36, 34, 12, '7f94c0', .4)
    for x, y, z, w, d, h in [(-14, -50, 34, 11, 10, 46), (16, -48, 58, 38, 10, 10), (40, -30, 30, 10, 10, 34), (4, -36, 88, 11, 9, 34), (-48, -20, 48, 9, 10, 36), (2, 0, 121, 26, 9, 5), (8, 0, 121, 9, 28, 5)]:
        box(x, y, z, w, d, h, ['8af0ff', 'ffe9a0', 'c8f8ff'], 0, True)
    for x, y in [(-72, -52), (76, -40), (54, 66)]:
        box(x, y, 34, 13, 13, 13, ['ffe9a0', '8af0ff'], .7, True)


def timber(bark, core, heart, dress, thick=46):
    """Felled trunks stacked beside their stump, the axe still in it."""
    first = len(parts)
    for x, z, w in [(-4, 24, thick), (thick+4, 24, thick*.96), (thick*.5, 24+thick*.86, thick*.94)]:
        for k in range(4):
            box(x, -58+k*44, z, w-(k % 2)*4, 45, w-(k % 2)*4, bark)
        box(x, -83, z, w*.84, 7, w*.84, core)
        box(x, -87, z, w*.54, 4, w*.54, heart)
        box(x, -89, z, w*.26, 4, w*.26, core)
    dress()
    # Drawn end on, then swung round so the camera sees both the lengths and the pale ends.
    a = 1.02
    for n in range(first, len(parts)):
        x, y, z, w, d, h, color, turn = parts[n]
        parts[n] = (x*cos(a)-y*sin(a)+12, x*sin(a)+y*cos(a)+22, z, w, d, h, color, turn+a)
    x, y = -66, -66
    post(x, y, -12, thick*1.4, thick*1.4, 44, bark, .2)
    post(x, y, 31, thick*1.2, thick*1.2, 5, core, .2)
    post(x, y, 35, thick*.66, thick*.66, 3, heart, .2)
    box(x-4, y, 45, 30, 9, 20, 'b8c4d2', .2)
    box(x-20, y-3, 45, 8, 10, 26, 'e6edf4', .2)
    for k in range(3):
        box(x+12+k*13, y+3, 55+k*13, 15, 8, 15, 'a8713f', .2)


@model('node', 56)
def LogOak():
    def leaves():
        for x, y, z in [(70, 70, 66), (96, 40, 34), (30, 96, 86)]:
            lump(x, y, z, 48, 40, ['44753c', '608836'], ['7a9c46', '93a73b'], x)
    timber(['6a4632', '5b3928'], 'e2b980', 'c08f58', leaves)


@model('node', 56)
def LogFir():
    def needles():
        for i in range(4):
            box(82, 78, 30+i*26, 86-i*20, 86-i*20, 28, ['225044', '2f6849', '427948', '598842'][i], i*.3)
        for x in (-10, 58):
            box(x, 20, 104 if x < 50 else 58, 30, 62, 10, '2f6849', .3)
    timber(['4d342b', '5a3d31'], 'f0cf9a', 'd49f62', needles)


@model('node', 56)
def LogCedar():
    def snow():
        for x, y, z, w in [(20, 30, 88, 44), (54, -10, 54, 30)]:
            box(x, y, z, w, 66, 9, 'f4f8fc')
        for i in range(3):
            box(84, 72, 26+i*30, 108-i*28, 96-i*26, 20, ['2f5a4b', '386656', '4d7d62'][i], i*.3)
            box(84, 72, 38+i*30, 90-i*26, 78-i*24, 8, 'e3edf6', i*.3)
    timber(['7a4a3a', '8a5542'], 'd9704a', 'b04a32', snow)


@model('node', 56)
def LogPalm():
    def fronds():
        for i, t, x, y in ring(6, 1, .3):
            for k in range(3):
                box(70+x*(18+32*k), 70+y*(18+32*k), 62+16*k-13*k*k, 32-6*k, 38, 9, ['5c8a40', '6d9a48', '86ad55'], -t)
        for k in range(4):
            for x, z in [(-4, 24), (46, 24), (21, 60)]:
                box(x, -46+k*40, z, 47, 9, 47, 'c9a878')
        for x in (28, 50, 6):
            box(x, -70, 8, 24, 24, 24, ['7a5236', '6a442c'])
    timber(['a08058', '8f7049'], 'f3e2b8', 'd8bd86', fronds, 42)


@model('node', 58)
def LogIronwood():
    def bands():
        for x, z in [(-4, 24), (54, 24), (25, 68)]:
            for y in (-50, 30):
                box(x, y, z, 53, 9, 53, ['8b9bb0', '6d7c92'])
        for x, y, z in [(76, 74, 60), (98, 40, 30), (40, 98, 84)]:
            lump(x, y, z, 44, 34, ['4a3550', '5b4262'], ['7d5c86', '9672a0'], x)
    timber(['2b2a33', '37353f'], '8fa3b8', '55677e', bands, 50)


@model('node', 0)
def HerbFrostcap():
    post(0, 0, -5, 92, 80, 14, 'eaf3fb', .2)
    for i, (x, y, h, s) in enumerate([(0, 6, 78, 72), (-36, -14, 48, 48), (36, -12, 56, 52), (12, -38, 28, 34), (-16, 38, 42, 40)]):
        post(x, y, 0, s*.26, s*.26, h, 'dfeaf6')
        post(x, y, h-4, s, s, s*.24, ['5fa6e8', '4b8fdc'], i*.4)
        post(x, y, h+s*.17, s*.74, s*.74, s*.2, 'a9d6ff', i*.4)
        post(x, y, h+s*.34, s*.42, s*.42, s*.16, 'ffffff', i*.4)
        box(x, y, h-7, s*.72, s*.72, 6, 'b8f0ff', i*.4, True)


@model('node', 0)
def HerbSunpetal():
    for i, (x, y, h, s) in enumerate([(0, 8, 112, 1), (-36, -12, 78, .78), (36, -8, 88, .84)]):
        post(x, y, -5, 10, 10, h+5, ['5b8a38', '6d9c42'])
        for k in (0, 1):
            box(x+(18 if k else -18), y, h*(.35+.2*k), 34, 18, 7, ['6d9c42', '84b050'], .3)
        for k, t, a, b in ring(8, 27*s):
            box(x+a, y-7, h+b, 20*s, 9, 24*s, ['ffc928', 'ffb31a'], 0)
            box(x+a*1.35, y-5, h+b*1.35, 14*s, 7, 14*s, 'ffe26a', 0)
        box(x, y-13, h, 30*s, 12, 30*s, '7a4422')
        box(x, y-20, h, 15*s, 5, 15*s, 'a8622c')


@model('node', 0)
def HerbGlowmoss():
    heap(4, 34, 22, 48, ['46504c', '535e58', '3a433f'], None, 1.3)
    for i in range(9):
        t = i*2.4
        r = 8+i*5
        z = max(6, 58-r*.95)
        post(r*sin(t), r*cos(t), z-8, 32, 32, 17, ['3f9a4a', '58b858'], t)
        post(r*sin(t), r*cos(t)-3, z+7, 21, 21, 8, ['b4ff6a', 'd8ff9a', '7dffb0'], t, True)
    for x, y, h in [(-12, -8, 88), (18, 8, 98), (30, -26, 62), (-34, 12, 66)]:
        post(x, y, 34, 5, 5, h-34, '58b858')
        box(x, y, h, 14, 14, 14, ['d8ff9a', '7dffb0'], .5, True)


@model('node', 0)
def HerbEmberbloom():
    heap(4, 38, 10, 22, ['2f2a2d', '3a3437'], None, 1.4)
    for i, (x, y, h, s) in enumerate([(0, 4, 74, 1), (-34, -12, 46, .72), (34, -14, 54, .78)]):
        post(x, y, 0, 9, 9, h, '3a2a2c')
        box(x+12, y, h*.45, 28, 13, 7, '5a3436', .5)
        for k, t, a, b in ring(6, 19*s, i):
            spire(x+a, y+b, h-6, 20*s, 52*s, ['c42a1c', 'e8482a', 'ff8a3a'], (a*.75, b*.75), 3, t)
        spire(x, y, h, 24*s, 66*s, ['ff9a2c', 'ffc84a', 'fff0a0'], (0, 0), 3, i, True)


@model('node', 0)
def HerbDreamroot():
    for i, t, x, y in ring(6, 1, .2, .2):
        for k in range(4):
            f = 14+k*17
            post(x*f+k*k*1.6*y, y*f-k*k*1.6*x, -8, 21-k*3, 21-k*3, [44, 40, 27, 14][k]+8, ['6b3f7a', '7f4f8e', '5a3468'], t+k*.4)
    post(0, 0, 0, 40, 40, 52, '7f4f8e', .4)
    for i, (x, y, h) in enumerate([(0, 6, 116), (-32, -12, 82), (30, -10, 92)]):
        limb((x*.2, y*.2, 44), (x, y, h), 10, 7, '8a6aa0', 4)
        post(x, y-9, h-26, 34, 34, 22, ['b48af0', 'a274e4'], .3)
        post(x, y-9, h-6, 22, 22, 13, 'cfb0ff', .3)
        box(x, y-9, h-30, 21, 21, 10, ['ffe6ff', 'f2c8ff'], .3, True)


@model('node', 0)
def FibreFlax():
    for i in range(19):
        t = i*2.4
        r = 10.5*math.sqrt(i)
        h = 104-r*.6+rand(-8, 10)
        post(r*sin(t), r*cos(t), -5, 7, 7, h+5, ['8fa84a', 'a5b855', 'bcc668'], t)
        if i % 2 or i < 6:
            box(r*sin(t), r*cos(t), h+4, 23, 23, 11, ['4f86e8', '6aa0f8', '3f70d4'], t)
            box(r*sin(t), r*cos(t), h+11, 8, 8, 5, 'fff3b0', t)
    for i, t, x, y in ring(9, 36):
        box(x, y, 38, 28, 10, 15, 'd9b06a', -t)


@model('node', 0)
def FibreCotton():
    for i, t, x, y in ring(6, 34, 0, .2):
        limb((0, 0, 0), (x, y, 62), 10, 7, '7a5a40', 3)
        box(x*.8, y*.8, 40, 34, 34, 15, ['5d8a42', '4d7a3a'], t)
        z = 72+14*(i % 3)
        box(x*1.16, y*1.16, z-12, 24, 24, 8, '8a6242', t)
        lump(x*1.16, y*1.16, z+4, 36, 28, ['fbf9f2'], ['ffffff'], t)
    limb((0, 0, 0), (0, 0, 96), 12, 8, '7a5a40', 4)
    box(0, 0, 70, 48, 48, 14, '5d8a42', .4)
    box(0, 0, 102, 28, 28, 8, '8a6242')
    lump(0, 0, 118, 44, 34, ['fbf9f2'], ['ffffff'], .3)


@model('node', 0)
def FibreSilkpod():
    for i, t, x, y in ring(5, 52, .3, .15):
        for k in range(5):
            f = k/4
            post(x*f*1.05, y*f*1.05, 118*f*(1.62-.62*f)-6, 10, 10, 34, ['7f9a58', '6d8a4c'], t)
        px, py = x*1.3, y*1.3
        box(px, py, 104, 12, 12, 10, '6d8a4c', t)
        for k, (w, h) in enumerate([(20, 12), (34, 22), (36, 18), (22, 14)]):
            box(px, py, 94-k*17, w, w, h+3, ['f6e2a0', 'ffd98a', 'f2c8a8', 'e8b088'][k], t)
        box(px, py-19, 74, 9, 5, 30, 'fffbe8')
    for i, t, x, y in ring(6, 24, .1):
        box(x, y, 10, 17, 40, 8, ['6d8a4c', '86a562'], -t)


@model('node', 0)
def Shoal():
    """Fish at the surface of the water. The origin is the water level."""
    for r, n in ((72, 14), (108, 18)):
        for i, t, x, y in ring(n, r, r):
            if i % 5:
                box(x, y, 1, r*.36, 8, 3, 'e8fbff', -t)
    for i, (x, y, turn, up) in enumerate([(-34, -10, .5, 18), (30, 14, .7, 24), (6, -46, .3, 12), (-8, 44, .9, 15), (62, -30, .5, 9)]):
        a, b = cos(turn), sin(turn)
        c = [['5f8fc4', 'a9cbe8'], ['e88a4a', 'ffd0a0']][i % 2]
        for k, (s, w, h) in enumerate([(-30, 9, 22), (-17, 13, 15), (0, 21, 25), (18, 19, 21), (31, 12, 13)]):
            box(x+a*s, y+b*s, up-abs(k-2)*4, 16, w, h, c[0], turn)
        box(x, y, up-9, 40, 17, 9, c[1], turn)
        box(x-a*3, y-b*3, up+16, 19, 6, 13, c[0], turn)
        box(x+a*30-b*7, y+b*30+a*7, up+1, 6, 5, 6, '1d2430', turn)
    for i in range(7):
        box(rand(-52, 52), rand(-52, 52), rand(18, 58), 9, 9, 9, ['ffffff', 'c8f2ff'])


# --- what grows where --------------------------------------------------------------------------------------------------

BIOMES = ['Meadow', 'Orchard', 'Dalewood', 'Steppe', 'Taiga', 'Snow', 'Ice', 'Vineyard', 'Cedar', 'Maple', 'Desert', 'Oasis',
          'Mangrove', 'Savanna', 'Glasswood', 'Moss', 'Volcanic', 'Heath', 'Reef']
sand = 'c9b07a d8c08a e6d3a2'
# Ground from dark to light, cliff, shore, then plants per hundred square metres and how much they keep together.
land = {
    'Meadow': ('697e3e 6e8541 778f44 819246 839b4d 889e52 91a554', '737375 8d897d 999182 817d76', 'a89668 b8a678 c8b888',
               'Oak .5 .8, Birch .4 .8, Willow .12 .5, Hawthorn .35 .5, Grass 24 .45, Flowers 8 .7, Clover 4 .8, Cornflowers 3 .85, FieldStone 1.2 .3, Boulder .25 .4'),
    'Orchard': ('6a8240 728a43 7b9447 85994a 8ea250 98a956 a3b05c', '8a8275 9a917f a89e8a b5aa93', 'b3a06e c2b07e d0c08e',
                'Apple 1.3 0, Pear .7 0, Cherry .5 0, Hawthorn .2 .5, Grass 22 .4, Clover 7 .7, Windfalls 3 .7, Flowers 6 .7, FieldStone .8 .3'),
    'Dalewood': ('45592f 4f6535 58703a 637a3f 6d8444 778d49 7f8f4b', '66685f 7a7b6e 8a8a78 737468', '8f8460 a0946e b0a47c',
                 'Oak 1.5 .6, Fir 1.3 .7, ElderOak .3 .3, Hawthorn .5 .5, FallenLog .25 .3, Fern 14 .6, Toadstools 3 .8, Grass 12 .4, MossStone .8 .4'),
    'Steppe': ('8f8440 9b8d45 a7984b b2a250 bba956 c5b260 cfbd6c', '97805c a88f68 b89f76 8a7452', 'bfa873 ccb682 d9c592',
               'Poplar .16 .8, SteppeShrub .8 .5, GoldGrass 24 .5, FeatherGrass 11 .6, Sagebrush 5 .6, Poppies 3 .9, FieldStone .6 .4, Standstone .12 .3'),
    'Taiga': ('45583c 4e6341 586d46 63774b 6c7f50 788857 82905e', '5b636b 6b737a 7b838a 8a9298', '7f8478 90958a a3a79c',
              'Spruce 1.7 .7, Fir .9 .7, Larch .5 .8, Juniper .5 .5, FallenLog .15 .3, TaigaGrass 14 .4, Lingonberry 8 .7, Fern 5 .7, GreyStone .7 .4'),
    'Snow': ('b9c8d8 c4d2df cddae6 d6e2ec dfe9f1 e8f0f6 f0f6fa', '59636f 68727e 78828e 8b95a0', 'a9b4bd bcc7cf d2dce3',
             'SnowFir 1.2 .7, SnowBirch .5 .7, SnowHolly .7 .5, SnowTuft 12 .5, SnowDrift 1 .3, SnowRock .7 .4'),
    'Ice': ('8fb9d2 9cc5da a9d0e1 b7dae8 c4e3ee d3ecf4 e2f4f9', '4f86a8 6aa3c2 86bed8 a5d5e8', '9cc0d2 b4d4e2 cfe6ef',
            'IceSpire .35 .6, FrozenTree .3 .6, IceShards 5 .7, FrostBloom 4 .8, SnowDrift 1 .4, IceBlock .7 .4'),
    'Vineyard': ('8a8446 958c4a a0964f aa9f55 b3a85c bdb065 c7ba70', 'b8ab8f c9bda0 d8cdb0 a89b80', 'cbb98e d8c89d e4d6ae',
                 'Olive .7 .3, Vine 1.3 0, Cypress .4 .5, Lavender 9 .8, DryGrass 18 .4, Thyme 6 .6, Limestone .5 .4'),
    'Cedar': ('8f9f96 a3b1aa b6c3bf c6d2d0 d3dedd dfe8e9 eaf1f3', '5a5f66 6b7077 7d8289 8f949a', '98a09c adb5b1 c4cbc8',
              'SnowCedar 1.3 .6, Cedar .4 .6, SnowBirch .2 .7, Juniper .9 .5, SnowTuft 11 .5, Lingonberry 3 .7, SnowRock .8 .4'),
    'Maple': ('5a6e3a 66793f 738343 838a46 95904a a8924c b8934e', '62645f 73756f 85877f 979990', 'a39a80 b4ab90 c5bda2',
              'RedMaple 1 .6, GoldMaple .6 .6, Bamboo .8 .85, MapleLeaves 10 .6, MossPad 5 .6, Fern 6 .6, Iris 3 .8, Grass 7 .4, GardenStone .6 .4'),
    'Desert': ('c49a5c cda566 d6af70 deb97b e5c387 ebcd94 f0d6a2', 'b97646 c98a55 dba468 a5663a', 'd8bc84 e4ca94 eed8a8',
               'Saguaro .4 .4, BarrelCactus .5 .6, DryScrub 1.5 .5, DeadThorn .15 .3, DuneGrass 6 .7, Sandstone .35 .4'),
    'Oasis': ('8a8d4a 95984f a2a355 b0ad5e c0b86c d0c37c dfcf8e', 'b98a5a c99c68 d9ae78 a87a4c', sand,
              'DatePalm 1.1 .7, FanPalm 1.2 .6, Reeds 7 .85, Papyrus 5 .85, LushGrass 14 .6, Hibiscus 4 .7, Sandstone .2 .3'),
    'Mangrove': ('3f4f3a 48593d 516341 5b6c45 66744a 707c50 7c8558', '3f4a45 4f5a52 5f6a5c 6b7466', '5f5a48 6e6752 7d755e',
                 'Mangrove 1.3 .6, MangroveSprout 1.1 .6, LanternCap .35 .7, Glowcaps 4 .8, RootKnees 6 .6, Reeds 5 .8, LushGrass 9 .5, MudStone .6 .4'),
    'Savanna': ('a3803f ae8a45 b8954b c1a052 caaa5b d3b566 dcc173', '95492f a8583c b86a48 c67a54', 'c2a068 cfb078 dcc08a',
                'Acacia .45 .5, Baobab .07 .2, TermiteMound .25 .5, SteppeShrub .5 .5, SavannaGrass 28 .5, Aloe 2.5 .7, RedStone .35 .4'),
    'Glasswood': ('4f7a78 588682 63928b 6f9e95 7daa9f 8db6aa 9fc3b6', '4d566f 5b6580 6b7690 7f8aa4', '8ea6b0 a3bac2 bacfd5',
                  'CrystalTree .8 .6, GlassPine .7 .6, GlassReeds 7 .8, PrismBloom 4 .8, PaleGrass 16 .4, PrismStone .5 .5'),
    'Moss': ('566b34 61783a 6c8540 779146 849b4c 93a553 a5b05c', '666c6a 767c78 868c86 989e96', '7f826e 90937e a4a690',
             'DwarfBirch 1.1 .7, MossMound 1.3 .5, Juniper .3 .5, CottonGrass 9 .8, Cloudberry 7 .7, MossPad 9 .5, TaigaGrass 8 .4, LichenStone .9 .4'),
    'Volcanic': ('2f2d33 37353b 403d43 49454a 534d50 5f5654 6d605a', '2a282e 35323a 423e46 504c54', '3a383e 4a474c 5c585b',
                 'CharTree .5 .6, BasaltColumns .5 .5, SteamVent .3 .4, LavaStone .6 .5, EmberOrchid 7 .8, AshGrass 10 .5'),
    'Heath': ('6a6a42 747246 7e7a4a 888250 958c58 86756a 7a6480', '434a5a 4d5566 5b6476 6d768a', '7e8088 90929a a5a7ae',
              'WindPine .45 .5, Rowan .4 .6, Gorse 1 .6, Heather 16 .75, HeathGrass 14 .4, Bracken 6 .7, Slate .4 .5, SlateScree .8 .5'),
    'Reef': ('c8ac76 d0b682 d8c08c dfca97 e5d3a2 ebdcae f0e4bb', '9c9280 b3a68c c4b89c d6cbb0', 'e4d0a0 eedcb2 f6e8c6',
             'CoconutPalm .7 .7, Pandanus .7 .6, BeachGrass 9 .7, LushGrass 4 .8, Hibiscus 1.5 .8, Shells 2.5 .5, FanCoral .7 .8, ReefStone .5 .4'),
}


def growth(biome):
    for row in land[biome][3].split(','):
        name, dense, close = row.split()
        yield name, float(dense), float(close)


def flush(name, boxes):
    unit = [(i, j, k) for k in (-1, 1) for j in (-1, 1) for i in (-1, 1)]
    sides = ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5))
    for x, y, z, w, d, h, color, turn in boxes:
        n = len(blocks.verts)
        c, s = cos(turn), sin(turn)
        for i, j, k in unit:
            a, b = i*w/2, j*d/2
            blocks.verts.append((x+a*c-b*s, y+a*s+b*c, z+k*h/2))
        blocks.faces.extend(tuple(n+i for i in f) for f in sides)
        blocks.colors.extend(rgba(color)*24)
    return mesh(name, hidden=True)


def build():
    folder.mkdir(parents=True, exist_ok=True)
    rows = []
    for old in folder.glob('*.vxm'):
        old.unlink()
    for name, (kind, trunk, draw) in book.items():
        random.seed(name)
        parts.clear()
        glows.clear()
        draw()
        if name.startswith(('Herb', 'Fibre')):
            for boxes in (parts, glows):
                boxes[:] = [(*(v*1.25 for v in b[:6]), *b[6:]) for b in boxes]
        count = len(parts)+len(glows)
        assert count <= LIMIT[kind], f'{name} has {count} blocks'
        height = max(b[2]+b[5]/2 for b in parts+glows)
        rows.append(f'plant {name} {kind} {trunk} {round(height)}')
        save(flush(name, parts), folder)
        if glows:
            save(flush(name+'Glow', glows), folder)
    for i, biome in enumerate(BIOMES):
        ground, cliff, shore, _ = land[biome]
        for word, tones, n in (('ground', ground, 7), ('cliff', cliff, 4), ('shore', shore, 3)):
            assert len(tones.split()) == n, (biome, word)
            rows.append(f'{word} {i} {tones}')
        total = 0
        for name, dense, close in growth(biome):
            assert name in book, name
            total += dense
            rows.append(f'grow {i} {name} {dense:g} {close:g}')
        assert total <= 60, (biome, total)
        print(f'{biome:10} {total:5.1f} plants per 100 square metres')
    (folder/'nature.txt').write_text('\n'.join(rows)+'\n')
    print(len(book), 'models')


if __name__ == '__main__':
    build()
    sys.path.insert(0, str(here))
    import nature_sheet
    nature_sheet.render(sys.modules['__main__'], sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
