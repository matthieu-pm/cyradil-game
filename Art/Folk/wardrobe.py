"""Clothes, hats and hair of the eleven realms, worn by person() in create.py.

Garments go in a person's `wear` list and draw onto each part as it is built, so everything that covers a limb moves with it.
Prints are pixel art laid on the cloth as single faces: a digit picks an ink, a dot leaves the cloth bare.
"""
import math
import random
import sys
from pathlib import Path

from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from create import shade, slabs, cloth, skins
from blocks import box, colors, faces, pick, rgba, verts

skins.update(sand=('e6bd92', 'd2a075'), honey=('dcab7c', 'c59064'), olive=('c28d60', 'aa764c'),
             umber=('7f5036', '683f29'), ebony=('553526', '43281c'))
white, cream, linen, straw, gold, bronze, silver, black = (
    'f6f1e6', 'efe2c4', 'ddcfb0', 'dcb865', 'dcb14c', 'b0793f', 'c3cad3', '2a262b')

stripes = '1.'
wide_stripes = '1122..'
bands = '1 2 . .'
check = '12 21'
gingham = '1. ..'
pin = '1...'
flecks = '..1... ...... 1....2 ...... ...1.. .2....'
zigzag = '1... .1.1 ..1. ....'
bold_zigzag = '1..11. .11..1 ...... 222222 ......'
teeth = '111111. .11111. ..111.. ...1... 2222222 .......'
diamonds = '..11..2 .1111.. 11..11. .1111.. ..11..2 .......'
mud = '1.1.1. 111111 ...... .1..1. 1.11.1 .1..1. ...... 111111'
steps = '1....2 11..22 111222 ......'
ikat = '..1..3 .111.. .121.3 1121.. .121.3 .111.. ..1..3 ......'
flame = '..1... .121.. .121.3 .121.3 ..1..3 ......'
knit = '1111 .1.1 .... 2..2 .22. 2..2 .... 1.1. 1111 .... ....'
stars = '1..1.. .11... .11..2 1..1.. ...... 222222 ......'
lozenge = '..1.. .1.1. 1.2.1 .1.1. ..1.. .....'
stitch = '1.. .1. ..1 ...'
crosses = '.1.... 111... .1.... ....2. ...222 ....2.'
waves = '.11. 1..1 .... ....'
petals = '.1.... 121... .1.... ....2. ...212 ....2.'
hem = '2222 .... .... .... .... .... .... ....'

crests = {
    'Vale': '...1... ..11... .111.1. .11111. 1112111 1122211 .12221.',
    'Rime': '...1... .1.1.1. ..111.. 1112111 ..111.. .1.1.1. ...1...',
    'Osric': '.11111. 11...11 1.....1 1.....1 11...11 .1...1. 11...11',
    'Toll': '...1... ..1.1.. ...1... .11111. 1..1..1 11.1.11 ..111..',
    'Enshu': '...1... ..111.. ..111.. .11111. 1121111 1121111 .11211.',
    'Ur': '...1... ..111.. ...1... .11111. .1.1.1. ...1... .11111.',
    'Kai': '1.....1 .1.1.1. ..111.. ...1... 111.111 ...1... .11111.',
    'Amat': '.1.1... .1.1.1. .1.1.1. 11.1.1. 1111111 .11111. ..111..',
    'Nai': '...1... ..121.. .12221. 1222221 .12221. ..121.. ...1...',
    'Sula': '...1... ..111.. ..121.. .11211. .12221. 1122211 1111111',
    'Keld': '.1...1. ..1.1.. .1...1. .11111. 1112111 1122211 .11111.'}


def front(wide):
    """How far the chest reaches, for things worn on top of it."""
    return max(14, 13.6*wide)


def tilt(start, at, degrees, axis='Y'):
    """Turn everything drawn since `start` about a point."""
    turn, at = Matrix.Rotation(math.radians(degrees), 3, axis), Vector(at)
    for i in range(start, len(verts)):
        verts[i] = tuple(at + turn @ (Vector(verts[i])-at))


def patch(side, block, u, v, w, h, color, lift=.5):
    """One face lying on the front, back, right or left of a block."""
    x, y, z, bw, bd, _ = block
    n = len(verts)
    for i, k in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        a, b = u+i*w/2, z+v+k*h/2
        verts.append({'f': (x+a, y-bd/2-lift, b), 'b': (x-a, y+bd/2+lift, b),
                      'r': (x+bw/2+lift, y+a, b), 'l': (x-bw/2-lift, y-a, b)}[side])
    faces.append((n, n+1, n+2, n+3))
    colors.extend(rgba(color)*4)


def tile(blocks, art, inks, px=4.5, sides='fb', lift=.5):
    """Print pixel art over blocks from the top down, mirrored about the middle of the body."""
    rows, line = art.split(), 0
    for block in sorted(blocks, key=lambda b: -b[2]):
        x, y, z, w, d, h = block
        tall = max(1, round(h/px))
        for side in sides:
            span = w if side in 'fb' else d
            many = max(1, round(span/px))
            pw, ph = span/many, h/tall
            grid = {}
            for i in range(many):
                u = (i+.5)*pw-span/2
                away = abs({'f': x+u, 'b': x-u, 'r': y+u, 'l': y-u}[side])
                for j in range(tall):
                    row = rows[(line+j) % len(rows)]
                    grid[i, j] = row[int(away/pw+1e-4) % len(row)]
            # Neighbours of one colour share a face.
            for j in range(tall):
                for i in range(many):
                    ink = grid[i, j]
                    if ink == '.':
                        continue
                    a = b = 1
                    while grid.get((i+a, j)) == ink:
                        a += 1
                    while all(grid.get((i+k, j+b)) == ink for k in range(a)):
                        b += 1
                    for k in range(a):
                        for m in range(b):
                            grid[i+k, j+m] = '.'
                    patch(side, block, (i+a/2)*pw-span/2, h/2-(j+b/2)*ph, a*pw, b*ph, inks[int(ink)-1], lift)
        line += tall


def surface(part, s):
    """The cloth person() makes for a part, as blocks."""
    w, robe = s.get('wide', 1), s['kind'] in ('robe', 'dress')
    if part == 'Torso':
        return [(0, 0, 109.5+i*9, (41+3*t)*w, 27*w+(28-27*w)*t, 9.4) for i in range(4) for t in ((i+.5)/4,)]
    if part == 'Hips':
        return [(0, 0, z, k*w, (k-15)*w, 6.9) for z, k in ((85.2, 46), (91.8, 44))] if s['kind'] in ('tunic', 'coat', 'armor') else []
    if part == 'Arm':
        return [(25.5, 0, 111+35*t, (15+2*t)*w, 18+3*t, 12) for i in range(3) for t in ((i+.5)/3,)]
    if part == 'Forearm':
        return [] if s.get('bare') else [(28, -6, 101.3, 14*w, 16, 8.9), (28, -6, 109.8, 14*w, 16, 8.9)]
    if part == 'Thigh':
        if robe:
            return [(k*w/2, 0, z, k*w, d*w, 13.6) for z, k, d in ((91, 23, 31), (78, 25, 35), (65, 27, 38), (52, 28.5, 41))]
        return [(11, 0, 53+45*t, (19+2*t)*w, (23+2*t)*w, 15.4) for i in range(3) for t in ((i+.5)/3,)]
    if part == 'Shin':
        return [(15*w, 0, 41, 30*w, 43*w, 12)] if robe else [(11, 0, 23, 19.4*w, 22.4*w, 22)]
    return []


def garment(draw):
    """Lets a spec name a garment with its colours. It is drawn later, once per part."""
    return lambda *a, **k: lambda part, s: draw(part, s, *a, **k)


def worn(draw):
    """The same for hats."""
    return lambda *a, **k: lambda *_: draw(*a, **k)


@garment
def printed(part, s, art, inks, on=('Torso', 'Hips', 'Arm', 'Forearm', 'Thigh', 'Shin'), px=4.5):
    if part in on:
        tile(surface(part, s), art, inks, px, 'fb' if part == 'Torso' else 'fbr')


@garment
def childlike(part, s):
    if part == 'Head':
        for i, v in enumerate(verts):
            verts[i] = tuple(Vector((0, 0, 145))+(Vector(v)-Vector((0, 0, 145)))*1.1)


@garment
def sash(part, s, color, tails=True, art=None, inks=(), low=97, high=110):
    if part == 'Hips':
        w, mid = s.get('wide', 1), (low+high)/2
        block = (0, 0, mid, 46.5*w, 2*front(w)+5, high-low)
        box(*block, color)
        box(0, 0, mid-(high-low)*.2, 47.3*w, 2*front(w)+5.8, 2, shade(color, .82))
        if art:
            tile([block], art, inks, 3.4, 'fb', .8)
        if tails:
            y = -front(w)-3.4
            box(-12*w, y, mid, 8, 3.4, 9, shade(color, .9))
            box(-15*w, y+.4, mid-9, 5, 2.4, 13, color)
            box(-9*w, y+.4, mid-7.5, 5, 2.4, 10, shade(color, .86))


@garment
def lapels(part, s, color, under=None, deep=4):
    """Crossed or open collar edges running down to the sash."""
    if part == 'Torso':
        y = -front(s.get('wide', 1))-.6
        if under:
            box(0, y+.6, 140, 12, 1.6, 9, under)
        for i in range(deep):
            for k in (-1, 1):
                box(k*(9.4-i*2.5), y, 141.6-i*6, 5.4, 2.2, 6.6, color)
        box(0, 1, 147, 31, 29, 4.4, color)


@garment
def neck(part, s, color=None):
    """An open collar showing skin."""
    if part == 'Torso':
        y = -front(s.get('wide', 1))
        box(0, y, 141.5, 15, 1.6, 8, skins[s['skin']][1])
        box(0, y, 135, 7, 1.6, 6, skins[s['skin']][1])
        if color:
            for k in (-1, 1):
                box(k*9, y-.4, 140.5, 4, 2, 11, color)


@garment
def sleeves(part, s, color, trim, art=None, inks=(), deep=25):
    """Wide sleeves that hang from the forearm."""
    if part == 'Forearm':
        block = (28.6, -2.5, 104.5, 17.4*s.get('wide', 1), deep, 19)
        box(*block, color)
        box(*block[:2], 94.6, block[3]+.8, deep+.8, 3, trim)
        if art:
            tile([block], art, inks, 4.5, 'fbr')


@garment
def skirts(part, s, color, trim, low=58, art=None, inks=(), open=None, px=4.5):
    """The skirts of a long coat, worn over trousers and carried by the thighs."""
    if part == 'Thigh':
        w = s.get('wide', 1)
        tiers = [(k*w/2, 0, z, k*w, d*w, 13.6) for z, k, d in ((91, 23, 31), (78, 24.5, 33.5), (65, 26, 36)) if z-7 >= low-1]
        for block, tint in zip(tiers, cloth(color)):
            box(*block, tint)
        x, _, z, k, d, _ = tiers[-1]
        box(x, 0, z-7, k+.6, d+.8, 3, trim)
        if art:
            tile(tiers, art, inks, px, 'fbr')
        if open:
            for block in tiers:
                patch('f', block, 2.4-block[0], 0, 4.8, 13.6, open, .9)
                patch('f', block, 6-block[0], 0, 2.6, 13.6, trim, .9)


@garment
def vest(part, s, color, trim, buttons=None, art=None, inks=()):
    if part == 'Torso':
        w = s.get('wide', 1)
        y = front(w)+.4
        box(0, y, 124, 43.4*w, 2.4, 38, color)
        for k in (-1, 1):
            block = (k*15.4*w, -y, 124, 13.6*w, 2.4, 38)
            box(*block, color)
            box(k*8.6*w, -y-.5, 124, 2.6, 2.4, 38, trim)
            box(k*16, 0, 144.6, 12, 2*y+1.6, 6, color)
            if art:
                tile([block], art, inks, 3.4, 'f')
            if buttons:
                for z in (111, 119, 127, 135):
                    patch('f', (k*12.6*w, -y, z, 3, 2.4, 3), 0, 0, 3, 3, buttons, .9)
        box(0, 0, 106, 44*w, 2*y+1.4, 2.6, trim)


@garment
def shawl(part, s, color, trim, art=None, inks=(), pin=None):
    """Lies on the chest and on each arm, so a raised arm lifts its own side."""
    w = s.get('wide', 1)
    y = front(w)+2.4
    tints = cloth(color)
    if part == 'Torso':
        blocks = [(0, .5, 143, 41*w, 2*y-2, 8), (0, .5, 135.5, 44.6*w, 2*y, 8), (0, .5, 128, 41*w, 2*y+1, 8)]
        for block, tint in zip(blocks, tints):
            box(*block, tint)
        if art:
            tile(blocks, art, inks, 4)
        box(0, .5, 123.6, 41.6*w, 2*y+1.8, 2.4, trim)
        box(0, y+.6, 118, 30, 2.6, 10, tints[2])
        box(0, y+.6, 111, 16, 2.6, 6, trim)
        box(0, -y-.6, 121, 11, 2.6, 13, tints[1])
        if pin:
            box(0, -y-1.6, 133, 8, 2.4, 8, pin)
            box(0, -y-2.4, 133, 4, 2.4, 4, shade(pin, 1.3))
    if part == 'Arm':
        block = (25.8, .5, 139, 19.6*w, 25, 17)
        box(*block, tints[0])
        box(*block[:2], 130, block[3]+.8, 25.8, 2.4, trim)
        if art:
            tile([block], art, inks, 4, 'fbr')


@garment
def fur(part, s, color, low=134):
    """A shaggy collar over the shoulders."""
    tints = [color, shade(color, .93), shade(color, 1.06)]
    y = front(s.get('wide', 1))
    if part == 'Torso':
        for i in range(5):
            for k in (-1, 1):
                box((i-2)*8.6, k*(y+1), 141+rnd(3)-(low < 130)*4, 9.6, 7, 13+rnd(3)+(low < 130)*8, pick(tints))
        box(0, 0, 147, 36, 30, 6, tints[1])
    if part == 'Arm':
        for i in (-1, 0, 1):
            box(26, i*8, 144+rnd(2), 19.6*s.get('wide', 1), 9, 12, pick(tints))


def rnd(k):
    return random.uniform(-k, k)


@garment
def cape(part, s, color, trim, low=80, clasp=None, art=None, inks=()):
    """Falls straight behind the arms' swing and flares away from the legs."""
    if part == 'Torso':
        w = s.get('wide', 1)
        tints = cloth(color)
        blocks = []
        for i in range(5):
            tall = (145-low)/5
            blocks.append((0, front(w)+4+i*2.4, 145-(i+.5)*tall, 39.6, 3.6, tall+.6))
            box(*blocks[-1], tints[i % 3])
        if art:
            tile(blocks, art, inks, 5, 'b')
        x, y, z, k, d, h = blocks[-1]
        box(x, y, low+1, k+.8, d+.8, 3, trim)
        box(0, 0, 146, 40, 2*front(w)+5, 6, tints[2])
        if clasp:
            for k in (-1, 1):
                box(k*12, -front(w)-3, 144, 6, 2.4, 6, clasp)
            box(0, -front(w)-2.8, 143, 20, 1.6, 2, clasp)
    if part == 'Arm':
        box(25.4, .5, 143.6, 18.6*s.get('wide', 1), 24, 9, cloth(color)[1])


@garment
def straw_cape(part, s):
    tints = ['d9b866', 'c9a552', 'e6c97e', 'b99445']
    if part == 'Torso':
        blocks = [(0, .5, 141, 41, 32, 11), (0, .5, 131, 45, 36, 12), (0, .5, 120, 43, 39, 13)]
        for i, block in enumerate(blocks):
            box(*block, tints[i % 2])
        tile(blocks, '1.2..3 1.2.3. ..2.31', tints[1:], 4, 'fb')
        box(0, 0, 147.5, 32, 29, 4, '8c6a34')
        for k in (-1, 1):
            box(k*4, -20.4, 133, 2, 2, 20, 'a5382f')
    if part == 'Arm':
        blocks = [(26, .5, 143, 20, 27, 10), (26.6, .5, 133, 21.6, 30, 12), (27, .5, 124, 22, 32, 8)]
        for i, block in enumerate(blocks):
            box(*block, tints[i % 2])
        tile(blocks, '1.2..3 1.2.3. ..2.31', tints[1:], 4, 'fbr')


@garment
def strap(part, s, color, wide=9, seal=None):
    """A band from one shoulder to the other hip."""
    if part == 'Torso':
        y = front(s.get('wide', 1))+2.2
        for k in (-1, 1):
            n = len(verts)
            box(0, k*y, 125.5, 53, 2.6, wide, color)
            box(0, k*(y+.3), 125.5+wide*.28, 53, 2.6, 1.6, shade(color, 1.25))
            tilt(n, (0, 0, 125.5), -44)
        if seal:
            box(3, -y-1.8, 129, 9, 2.4, 9, seal)
            box(3, -y-2.8, 129, 5, 2.4, 5, shade(seal, 1.28))


@garment
def satchel(part, s, leather='7d5232', papers=cream):
    """Rides on the front of the waist, clear of the lap and the arms' swing, with letters showing."""
    if part == 'Torso':
        y = -front(s.get('wide', 1))-6
        box(-11, y, 114.5, 18, 8, 14, leather)
        box(-11, y-.6, 118.6, 19, 9, 7, shade(leather, .8))
        box(-11, y-5, 114.6, 4, 2, 5, gold)
        for i, tint in enumerate((papers, shade(papers, .92), 'c5443c')):
            box(-16+i*5, y+.6, 124.6+i, 4, 5, 7, tint)


@garment
def beads(part, s, *strings):
    """Necklaces, each given as its colours."""
    if part == 'Torso':
        y = front(s.get('wide', 1))
        for r, tints in enumerate(strings):
            n = 3+min(r, 2)
            for i in range(-n, n+1):
                z = 141.5-r*4.6-(1-(i/(n+.6))**2)*(5+r*1.4)
                patch('f', (i*3.7, 0, z, 0, 2*y, 0), 0, 0, 3.4, 3.6, tints[(i+n) % len(tints)], 1.6)


@garment
def brooch(part, s, metal=silver, gem='7fb4d0', x=0, z=137, size=9):
    if part == 'Torso':
        y = -front(s.get('wide', 1))-4
        box(x, y, z, size, 2.4, size*.62, metal)
        box(x, y, z, size*.62, 2.4, size, metal)
        box(x, y-1, z, size*.45, 2.4, size*.45, gem)


@garment
def chain(part, s, metal=gold, gem='b5343a'):
    """A chain of office with its medal."""
    if part == 'Torso':
        y = -front(s.get('wide', 1))-3
        for i in range(5):
            for k in (-1, 1):
                box(k*(16-i*3.2), y, 143-i*5.4, 5, 2.4, 5, metal if i % 2 else shade(metal, .82))
        box(0, y-.6, 116, 12, 2.6, 12, metal)
        box(0, y-1.6, 116, 6, 2.6, 6, gem)


@garment
def crest(part, s, realm, ink, second, sides='fb', z=126, px=3):
    if part == 'Torso':
        rows = crests[realm].split()
        y = front(s.get('wide', 1))
        for side in sides:
            for j, row in enumerate(rows):
                i = 0
                while i < 7:
                    n = 1
                    while i+n < 7 and row[i+n] == row[i]:
                        n += 1
                    if row[i] != '.':
                        patch(side, (0, 0, z, 0, 2*y, 0), (i+n/2-3.5)*px, (3-j)*px, n*px, px, (ink, second)[int(row[i])-1], 3.4)
                    i += n


@garment
def tabard(part, s, color, trim):
    """The guild's colours, hung front and back and split over the legs."""
    w = s.get('wide', 1)
    y = front(w)+1
    if part == 'Torso':
        for k in (-1, 1):
            box(0, k*y, 124.5, 31, 2.6, 40, color)
            box(k*15.6, -y-.2, 124.5, 2, 2.8, 40, trim)
            box(k*15.6, y+.2, 124.5, 2, 2.8, 40, trim)
            box(k*10.5, 0, 146, 10, 2*y+2.6, 4, color)
    if part == 'Thigh':
        for x, _, z, _, d, h in surface(part, s) if s['kind'] in ('robe', 'dress') else [(0, 0, 80, 0, 33*w, 32)]:
            if z > 60:
                box(7.8, -d/2-.9, z, 15.6, 1.8, h, color)
                box(15.6, -d/2-1.1, z, 2, 1.8, h, trim)


@garment
def pinny(part, s, color, trim, low=52, art=None, inks=()):
    """An apron tied at the waist. It opens over the knees and moves with the legs."""
    w = s.get('wide', 1)
    if part == 'Thigh':
        blocks = [(8*w, -d/2-.8, z, 16*w, 1.6, h) for x, _, z, _, d, h in surface(part, s) if z+h/2 > low]
        if s['kind'] not in ('robe', 'dress'):
            blocks = [(9*w, -13*w-.8, 73, 18*w, 1.6, 48)]
        for block in blocks:
            box(*block, color)
        if art:
            tile(blocks, art, inks, 4.5, 'f')
        x, y, z, k, d, h = min(blocks, key=lambda b: b[2])
        box(x, y-.2, z-h/2+1.6, k+.4, d+.4, 3.2, trim)
    if part == 'Hips':
        box(0, 0, 103.6, 45.4*w, 30.4*w, 5, trim)


@garment
def bib(part, s, color, trim):
    if part == 'Torso':
        y = -front(s.get('wide', 1))-.8
        box(0, y, 121, 27, 2, 31, color)
        box(0, y-.3, 136, 27.4, 2, 2.6, trim)
        for k in (-1, 1):
            box(k*11, -12, 143, 4, 8, 7, trim)


@garment
def stole(part, s, color, trim, art=None, inks=()):
    """Two long bands worn over a robe."""
    y = front(s.get('wide', 1))+1
    if part == 'Torso':
        for k in (-1, 1):
            block = (k*11, -y, 124.5, 8.4, 2.4, 41)
            box(*block, color)
            if art:
                tile([block], art, inks, 2.8, 'f')
            box(k*11, 0, 146.4, 8.6, 2*y+2, 3.6, color)
    if part == 'Thigh':
        for x, _, z, k, d, h in surface(part, s):
            if z > 60:
                box(11, -d/2-.8, z, 8.4, 1.6, h, color)
        box(11, -d/2+.4, 60, 9, 2.4, 3.4, trim)


@garment
def epaulettes(part, s, color=gold):
    if part == 'Arm':
        w = s.get('wide', 1)
        box(26.4, 0, 147.6, 16.6*w, 23, 3.4, color)
        for i in range(5):
            patch('r', (26.4, (i-2)*4.6, 142.6, 16.8*w, 0, 0), 0, 0, 2.6, 7, shade(color, .86 if i % 2 else 1.08), 1.2)


@garment
def wraps(part, s, color, trim):
    """Cloth or rope wound round the shins."""
    if part == 'Shin':
        w = s.get('wide', 1)
        box(11, 0, 24, 20.4*w, 23.4*w, 18, color)
        for z in (17, 24, 31):
            box(11, 0, z, 21*w, 24*w, 1.8, trim)


@garment
def baggy(part, s, color):
    """Full trousers gathered at the knee."""
    w = s.get('wide', 1)
    if part == 'Thigh':
        for block, tint in zip([(12*w, 0, 84, 23.6*w, 29*w, 20), (12.4*w, 0, 67, 24.4*w, 31*w, 18)], cloth(color)):
            box(*block, tint)
    if part == 'Shin':
        box(12*w, 0, 49, 22.6*w, 27*w, 13, shade(color, .92))


@garment
def furred(part, s, color, low=False):
    """Sheepskin edges on cuffs, and on boots when low."""
    tints = [color, shade(color, .94)]
    if part == 'Forearm':
        box(28.6, -7, 98.6, 18*s.get('wide', 1), 20, 8, tints[0])
    if low and part == 'Shin':
        box(11, 0, 34.5, 23*s.get('wide', 1), 26*s.get('wide', 1), 9, tints[1])


@garment
def drape(part, s, color, trim, art=None, inks=()):
    """A length of cloth over one shoulder, brought round under the other arm."""
    if part == 'Torso':
        y = front(s.get('wide', 1))+1.2
        for k in (-1, 1):
            n = len(verts)
            block = (0, k*y, 126, 59, 2.6, 19)
            box(*block, color)
            box(0, k*(y+.2), 117.2, 59, 2.6, 2.4, trim)
            if art:
                tile([block], art, inks, 4, 'f' if k < 0 else 'b')
            tilt(n, (0, 0, 126), 42)
        box(-17, 0, 146.4, 15, 2*y+2.4, 6, color)
        box(21.4, 0, 108, 5, 2*y+2.4, 12, color)


@garment
def earrings(part, s, color=gold):
    if part == 'Head':
        for k in (-1, 1):
            box(k*27.6, 1, 161, 3, 4, 7, color)


# Hair, called with its two tones.
def cropped(a, b):
    box(0, 2, 195.4, 49.6, 46, 7, a)
    box(0, 3, 199.6, 42, 39, 3, b)
    box(0, 21, 184, 49.6, 6, 24, a)
    for k in (-1, 1):
        box(k*23.4, 6, 187, 5, 32, 14, b)


def afro(a, b):
    disc(200, 33.5, 16, a, 3)
    disc(211, 29, 8, b, 3)
    disc(217, 20, 5, a, 4)
    box(0, 26, 180, 52, 14, 32, a)
    for k in (-1, 1):
        box(k*28.5, 7, 183, 12, 36, 24, b)
        box(k*30, 9, 171, 7, 24, 8, a)


def rows(a, b, beads=('dcb14c', 'f6f1e6', 'c4512d')):
    """Braided rows ending in beads."""
    cropped(b, b)
    for i in range(5):
        x = (i-2)*10
        box(x, 1, 200, 6, 47, 5, a)
        box(x, 26, 176, 6, 6, 44, a)
        box(x, 26, 152, 7, 7, 5, beads[i % len(beads)])
    for k in (-1, 1):
        box(k*27, 4, 172, 5, 7, 28, a)
        box(k*27, 4, 156, 6, 8, 5, beads[0])


def locs(a, b):
    cropped(a, b)
    for i in range(9):
        t = (math.pi+.8)*i/8-.4
        long = 34+(i % 3)*6
        box(math.cos(t)*27, 5+math.sin(t)*22, 196-long/2, 9, 9, long, (a, b)[i % 2])
    box(0, 2, 203, 38, 36, 6, a)


def topknot(a, b):
    cropped(a, b)
    box(0, 8, 205, 12, 12, 8, a)
    box(0, 8, 204, 14, 14, 3, 'f6f1e6')
    box(0, 8, 211, 16, 16, 8, b)


def dressed(a, b, pin='dcb14c', flower='e98a8a'):
    """Hair put up with combs and pins."""
    box(0, 3, 196.5, 51, 47, 11, a)
    box(0, -21, 193, 44, 7, 7, b)
    for k in (-1, 1):
        box(k*27, 4, 184, 10, 34, 20, b)
    box(0, 24, 182, 48, 10, 28, a)
    box(0, 12, 208, 30, 24, 15, b)
    box(0, 12, 216, 20, 16, 6, a)
    box(0, 4, 206, 44, 4, 4, pin)
    for k in (-1, 1):
        box(k*24, 2, 205, 5, 6, 6, flower)


def buns(a, b, tie='c5443c'):
    cropped(a, b)
    box(0, -21, 193.5, 44, 7, 8, a)
    for k in (-1, 1):
        box(k*20, 6, 208, 17, 17, 14, b)
        box(k*17, 6, 201, 14, 14, 4, tie)


def bowl(a, b):
    box(0, 2, 196, 53, 49, 12, a)
    box(0, 3, 203, 42, 40, 5, b)
    box(0, -22.6, 189, 51, 5, 11, b)
    box(0, 22, 180, 53, 8, 28, a)
    for k in (-1, 1):
        box(k*25, 5, 182, 7, 40, 24, b)


def crowned(a, b):
    """A plait wound round the head."""
    box(0, 3, 195, 51, 47, 8, a)
    box(0, -21.6, 192, 48, 6, 9, b)
    box(0, 22, 181, 50, 8, 28, a)
    for k in (-1, 1):
        box(k*24.6, 7, 186, 6, 34, 16, b)
    for i in range(12):
        t = math.tau*i/12
        box(math.cos(t)*23, 3+math.sin(t)*21, 202, 12, 12, 9, (a, b)[i % 2])


def flowing(a, b):
    """Very long, straight hair tied low."""
    box(0, 3, 196, 52, 48, 10, a)
    box(0, 4, 202, 40, 36, 4, b)
    for k in (-1, 1):
        box(k*16, -22, 191, 17, 6, 11, b)
        box(k*25.4, 3, 172, 6, 38, 42, a)
    box(0, 23, 172, 50, 9, 50, a)
    box(0, 25, 138, 30, 7, 26, b)
    box(0, 25.6, 131, 32, 7, 4, 'f6f1e6')
    box(0, 26, 116, 24, 6, 26, a)


# Hats, called when the head is built.
def disc(z, r, h, color, y=2):
    """A round of cloth or straw, stepped at the corners."""
    box(0, y, z, 2*r, .96*r, h, color)
    box(0, y, z, .96*r, 2*r, h*.98, color)
    square = (1.82 if r < 38 else 1.56)*r
    box(0, y, z, square, square, h*.96, color)


@worn
def coif(color=white, strings=True):
    box(0, 4, 199.4, 54, 50, 11, color)
    box(0, 7, 206, 44, 40, 4, shade(color, 1.03))
    box(0, 26, 180, 54, 8, 34, shade(color, .95))
    for k in (-1, 1):
        box(k*27.4, 6, 180, 5, 40, 34, shade(color, .98))
        if strings:
            box(k*22.6, -8, 154, 4, 14, 5, color)
    box(0, -21.4, 199.5, 50, 4, 5, shade(color, .9))


@worn
def wimple(color=white, veil=None):
    veil = veil or color
    box(0, 3, 199.6, 55, 51, 12, veil)
    box(0, 5, 207, 42, 38, 4, shade(veil, 1.04))
    box(0, 28, 172, 55, 7, 56, shade(veil, .94))
    for k in (-1, 1):
        box(k*28, 8, 172, 5, 40, 56, veil)
        box(k*22.6, -14, 156, 6, 16, 16, color)
    box(0, -17, 148.6, 42, 14, 7, color)


@worn
def chaperon(color, trim, tail=True):
    """A padded roll with cloth heaped over it."""
    dark = shade(color, .8)
    disc(199, 33, 13, dark, 1)
    disc(208, 24, 9, color, 3)
    box(12, 0, 213, 24, 26, 8, shade(color, 1.12))
    box(30, 4, 199, 12, 20, 16, color)
    if tail:
        box(33, 6, 174, 7, 12, 44, color)
        box(33, 6, 151, 8, 13, 4, trim)


@worn
def fur_hat(felt, fleece, flaps=True):
    tints = [fleece, shade(fleece, .92), shade(fleece, 1.05)]
    box(0, 4, 207, 46, 42, 12, felt)
    box(0, 4, 213, 32, 30, 5, shade(felt, 1.12))
    for i in range(5):
        for k in (-1, 1):
            box((i-2)*12, 3+k*25, 199+rnd(1.4), 13, 9, 13, pick(tints))
            if abs(i-2) < 2:
                box(k*28, 3+(i-2)*14, 199+rnd(1.4), 9, 15, 13, pick(tints))
    if flaps:
        for k in (-1, 1):
            box(k*27.6, 4, 178, 6, 22, 32, felt)
            box(k*28.4, 4, 164, 7, 24, 8, fleece)


@worn
def tail_cap(color, tassel, band=None):
    """A close cap whose long end falls to one side."""
    box(0, 4, 201, 53, 49, 13, color)
    box(4, 5, 209, 42, 38, 7, shade(color, 1.1))
    box(0, 4, 195, 54.4, 50.4, 4, band or shade(color, .75))
    for i, (x, z) in enumerate(((22, 210), (30, 202), (34, 191))):
        box(x, 8, z, 16-i*3, 22-i*5, 13, shade(color, 1-.05*i))
    box(35, 8, 182, 6, 7, 5, gold)
    box(35, 8, 171, 8, 9, 18, tassel)


@worn
def scarf(color, trim, art=None, inks=(), low=150, tied=True):
    """A square of cloth over the hair, knotted under the chin."""
    top = (0, 4, 201, 56, 51, 12)
    box(*top, color)
    box(0, 5, 208, 44, 40, 4, shade(color, 1.06))
    back = (0, 28, (207+low)/2, 56, 7, 207-low)
    box(*back, shade(color, .95))
    for k in (-1, 1):
        side = (k*28.4, 6, 181, 5, 44, 40)
        box(*side, color)
        box(k*28.8, -15, 181, 5.4, 3, 40, trim)
        if tied:
            box(k*20, -15, 154, 14, 14, 8, shade(color, .92))
        if art:
            tile([side], art, inks, 4.5, 'r' if k > 0 else 'l')
    box(0, -22.4, 199, 56.6, 3, 5, trim)
    if tied:
        box(0, -20, 147, 9, 7, 8, color)
        box(-5, -20.6, 140, 6, 4, 9, trim)
    if art:
        tile([top, back], art, inks, 4.5, 'b')
        tile([top], art, inks, 4.5, 'f')


@worn
def turban(color, second=None, cap=None, big=0, plume=None):
    second = second or shade(color, .9)
    disc(197, 31+big, 7, second, 3)
    disc(203.6, 33+big*1.4, 8, color, 3)
    disc(210.6, 29+big*1.4, 7, second, 4)
    disc(216, 20+big, 6, cap or color, 4)
    for k in (-1, 1):
        n = len(verts)
        box(k*10, -29-big*1.5, 203.5, 30, 4, 7, color if k > 0 else shade(color, 1.05))
        tilt(n, (k*10, -29, 203.5), k*24)
    box(20, 28, 180, 13, 5, 38, second)
    if plume:
        box(0, -32-big*1.5, 207, 9, 4, 10, gold)
        box(0, -34-big*1.5, 207, 5, 3, 6, plume)
        for i in range(3):
            box((i-1)*4, -31-big*1.4, 220+(i == 1)*4, 3.4, 4, 20, white if i % 2 else shade(white, .88))


@worn
def skullcap(color, trim, art=diamonds, inks=None, tall=12):
    block = (0, 4, 200+tall/2, 47, 43, tall)
    box(0, 4, 199.6, 48.6, 44.6, 4, trim)
    box(*block, color)
    box(0, 4, 201+tall, 34, 31, 3, shade(color, 1.12))
    tile([(0, 4, 202+tall/2, 47, 43, tall-3)], art, inks or [trim, trim], 3, 'fblr')


@worn
def fleece_hat(color):
    """A great shaggy sheepskin hat."""
    tints = [color, shade(color, 1.25), shade(color, .85)]
    box(0, 4, 204, 50, 46, 20, color)
    for i in range(26):
        t = i*2.4
        ring = 1 if i < 16 else .6
        box(math.cos(t)*28*ring, 4+math.sin(t)*26*ring, 200+(i % 3)*5 if i < 16 else 216, 15, 15, 13, pick(tints))


@worn
def pillbox(color, braid=gold, tassel=False):
    box(0, 4, 203, 46, 42, 12, color)
    box(0, 4, 199, 47.4, 43.4, 3, braid)
    box(0, 4, 209.6, 40, 36, 3, shade(color, 1.1))
    tile([(0, 4, 204, 46, 42, 8)], '1..1 .11.', [braid], 3, 'fblr')
    if tassel:
        box(24, 8, 206, 5, 7, 4, braid)
        box(26, 8, 194, 5, 7, 22, black)


@worn
def knit_cap(color, art=knit, inks=(white, white), bobble=None, flaps=None):
    low, high = (0, 4, 199, 54.6, 50.6, 14), (0, 4, 209.6, 46, 42, 9)
    box(*low, color)
    box(*high, shade(color, 1.06))
    box(0, 4, 215, 32, 30, 5, color)
    tile([low, high], art, inks, 3.6, 'fblr')
    if bobble:
        box(0, 4, 221, 15, 15, 12, bobble)
    if flaps:
        for k in (-1, 1):
            box(k*27.4, 4, 180, 5, 24, 26, flaps)
            box(k*27.4, -4, 159, 3, 4, 18, bobble or flaps)


@worn
def winged(color=white, trim='b5402f'):
    """A starched white scarf that stands out at the sides."""
    box(0, 4, 201, 54, 49, 11, color)
    box(0, -21.6, 198.6, 54.6, 3, 4, trim)
    box(0, 28, 184, 50, 6, 42, shade(color, .95))
    for k in (-1, 1):
        n = len(verts)
        box(k*37, 6, 204, 30, 38, 4, color)
        box(k*51, 6, 204, 3, 38.4, 4.4, trim)
        tilt(n, (k*26, 6, 204), -k*22)
        box(k*27.6, 12, 186, 4, 28, 28, shade(color, .97))


@worn
def beret(color, trim, side=1):
    disc(203, 31, 8, color, 3)
    box(0, 3, 197.4, 53, 49, 5, trim)
    box(side*10, 4, 209, 38, 40, 6, shade(color, 1.1))
    box(side*30, 6, 198, 14, 30, 7, shade(color, .9))


@worn
def cone(color, second, r=46, tall=26, band=None, peak=None):
    """A wide pointed hat, wound in rounds."""
    steps = 6
    for i in range(steps):
        t = i/(steps-1)
        disc(198+tall*t, r*(1-t)+7*t, tall/(steps-1)+1.2, (color, second)[i % 2], 2)
    if band:
        disc(198.4, r+.8, 2, band, 2)
    if peak:
        disc(198+tall, 9, 7, peak, 2)
    for k in (-1, 1):
        box(k*23.6, -12, 172, 1.8, 1.8, 40, shade(second, .6))


@worn
def eboshi(color=black, tall=34, gem=None):
    """The tall lacquered cap of the courts."""
    box(0, 4, 200, 46, 42, 5, shade(color, 1.35))
    n = len(verts)
    box(0, 6, 202+tall/2, 36, 26, tall, color)
    box(0, 6, 203+tall, 28, 20, 6, shade(color, 1.3))
    tilt(n, (0, 6, 202), -9, 'X')
    for k in (-1, 1):
        box(k*23.8, -14, 173, 1.8, 1.8, 44, white)
    box(0, -21, 151, 12, 3, 3, white)
    if gem:
        box(0, -11, 207, 8, 4, 8, gem)


@worn
def tenugui(color, second, knot=True, art=waves):
    """A cotton cloth tied round the head."""
    block = (0, 3, 199, 54.6, 50.6, 12)
    box(*block, color)
    box(0, 4, 206, 44, 40, 5, shade(color, .95))
    tile([block], art, [second, second], 3.6, 'fblr')
    if knot:
        box(0, 31, 194, 12, 8, 9, color)
        for k in (-1, 1):
            box(k*7, 32, 184, 7, 4, 15, shade(color, .92))


@worn
def headband(color, art=None, inks=(), z=193, knot=0, danglers=None):
    """A band round the brow. Its knot can sit behind (1) or at the brow (-1)."""
    block = (0, 1.4, z, 57, 57, 7.4)
    box(*block, color)
    if art:
        tile([block], art, inks, 2.6, 'fblr')
    if knot:
        y = 2+knot*30
        box(0, y, z, 10, 6, 9, color)
        for k in (-1, 1):
            n = len(verts)
            box(k*8, y+knot, z+1, 14, 3, 5, shade(color, .93))
            tilt(n, (0, y, z), -k*28)
    if danglers:
        for k in (-1, 1):
            for i in range(3):
                box(k*(29+i*.4), -14, 184-i*5.4, 3.6, 3.6, 4.4, danglers[i % len(danglers)])


@worn
def snow_hood(thatch=True):
    """Plaited straw that sheds snow from head to shoulders."""
    a, b, c = 'd9b866', 'c39d4b', 'e8cd86'
    box(0, 6, 201, 58, 54, 12, a)
    n = len(verts)
    box(0, 8, 211, 40, 46, 12, c)
    box(0, 10, 219, 16, 40, 10, b)
    tilt(n, (0, 8, 205), 8, 'X')
    back = (0, 30, 174, 58, 8, 58)
    box(*back, b)
    tile([back], '1..2. .1..2', [a, c], 5, 'b')
    for k in (-1, 1):
        side = (k*30, 8, 174, 6, 44, 58)
        box(*side, a)
        tile([side], '1..2. .1..2', [b, c], 5, 'r' if k > 0 else 'l')
        box(k*26, -17, 197, 12, 8, 12, c)
    box(0, -22, 201, 52, 6, 6, b)


@worn
def headcloth(color, band, long=True):
    """Linen wound at the brow that shades the neck."""
    disc(198, 31, 8, color, 3)
    box(0, 4, 206, 48, 44, 8, shade(color, 1.03))
    box(0, 3, 199, 57, 53, 3.4, band)
    low = 146 if long else 168
    box(0, 29, (200+low)/2, 52, 6, 200-low, shade(color, .93))
    for k in (-1, 1):
        box(k*29, 12, (200+low)/2+4, 5, 30, 192-low, shade(color, .97))


@worn
def felt_cap(color, band):
    box(0, 4, 202, 50, 46, 12, color)
    box(0, 4, 210, 42, 38, 7, shade(color, 1.07))
    box(0, 4, 215, 26, 24, 4, shade(color, 1.12))
    box(0, 4, 197, 51.4, 47.4, 3.4, band)


@worn
def loose_scarf(color, trim, art=None, inks=()):
    """Set back on the hair, one end thrown over the shoulder."""
    top = (0, 9, 204, 57, 42, 7)
    box(*top, color)
    back = (0, 30, 172, 56, 6, 66)
    box(*back, shade(color, .95))
    for k in (-1, 1):
        side = (k*29.4, 10, 174, 5, 38, 62)
        box(*side, shade(color, .98))
        box(k*29.8, -9.6, 174, 5.4, 3, 62, trim)
        if art:
            tile([side], art, inks, 5, 'r' if k > 0 else 'l')
    box(0, -12.6, 204, 57.6, 3, 7.6, trim)
    box(0, -9, 145.4, 45, 20, 6, color)
    if art:
        tile([back], art, inks, 5, 'b')


@worn
def gele(color, second, big=0, art=None, inks=()):
    """A head tie folded high and wide."""
    band = (0, 3, 199, 56, 52, 13)
    box(*band, color)
    if art:
        tile([band], art, inks, 3.6, 'fblr')
    for i, (lean, up, tint) in enumerate(((-24, 0, second), (17, 5, color), (-9, 11, shade(second, 1.12)))):
        n = len(verts)
        box(0, 6-i*2, 211+up, 62+big*2-i*9, 38-i*7, 12+big*.5, tint)
        tilt(n, (0, 6, 209+up), lean)
    box(0, 4, 216+big*.4, 24, 26, 14, color)


@worn
def straw_hat(color, band, r=44, tall=13):
    a, b = color, shade(color, .92)
    disc(196.6, r, 3.6, b, 1)
    disc(198.4, r*.8, 3, a, 1)
    box(0, 1.6, 198+tall/2, 54, 52, tall, a)
    box(0, 2, 199+tall, 42, 40, 4, shade(color, 1.06))
    box(0, 1.6, 201.4, 55.4, 53.4, 4.6, band)


@worn
def bicorne(color, trim, cockade):
    box(0, 4, 201, 52, 46, 12, color)
    for k in (-1, 1):
        box(0, 3+k*25, 209, 78, 5, 16, color)
        box(0, 3+k*25, 217.6, 62, 5.6, 5, color)
        box(0, 3+k*25, 201.4, 79, 5.8, 3, trim)
        box(k*37, 3, 207, 8, 50, 11, color)
    box(0, 3, 214, 60, 46, 8, shade(color, 1.15))
    box(0, -25.4, 210, 11, 3, 11, cockade)
    box(0, -26.6, 210, 5, 3, 5, trim)


@worn
def crown(metal, gem, points=5, tall=16, cap=None):
    """Points all round, tallest over the brow."""
    if cap:
        box(0, 4, 203, 46, 42, 14, cap)
    box(0, 2, 196, 56, 53, 7, metal)
    for i in range(points):
        x = (i-(points-1)/2)*50/(points-1)
        rise = tall*(1.4 if i == points//2 else 1 if i % 2 == 0 else .6)
        box(x, -23, 199+rise/2, 7, 4, rise, metal)
        box(x, -23, 200+rise, 4.6, 3.6, 5, gem)
        box(x, 27, 199+tall*.3, 7, 4, tall*.6, metal)
    for k in (-1, 1):
        box(k*27, 2, 199+tall*.3, 4, 8, tall*.6, metal)
    box(0, -25.4, 196.4, 8, 3, 6, gem)


@worn
def crescent(metal, glass, cloth_color):
    """A bright crescent rising from a bound cloth."""
    box(0, 3, 197.5, 55, 51.5, 10, cloth_color)
    tile([(0, 3, 197.5, 55, 51.5, 10)], diamonds, [metal, glass], 3, 'fblr')
    for i in range(7):
        x = (i-3)*10.5
        z = 208+abs(i-3)**1.7*2.6
        box(x, -18, z, 11, 4, 13, metal if i % 2 else shade(metal, 1.12))
        box(x, -18, z+9, 5, 4.4, 6, glass)


@worn
def leather_cap(color, trim, goggles=False):
    box(0, 4, 201, 54, 50, 13, color)
    box(0, 4, 209, 42, 38, 5, shade(color, 1.12))
    box(0, 4, 208, 5, 51, 8, shade(color, .8))
    box(0, 26, 184, 52, 6, 24, shade(color, .92))
    for k in (-1, 1):
        box(k*27, 6, 182, 5, 28, 26, color)
        box(k*27, -2, 166, 4, 8, 8, trim)
    if goggles:
        box(0, -22, 197.5, 54.6, 4, 5, shade(color, .6))
        for k in (-1, 1):
            box(k*11, -25, 198, 15, 5, 11, trim)
            box(k*11, -27.4, 198, 10, 2, 7, '9fd0d8')


@worn
def tall_cap(color, band, gem, cloth_color=None):
    """A ribbed cap of state."""
    block = (0, 4, 212, 44, 40, 28)
    box(*block, color)
    tile([block], '1..', [shade(color, .84)], 3.6, 'fblr')
    box(0, 4, 199.4, 50, 46, 8, band)
    box(0, 4, 226, 46, 42, 4, band)
    box(0, -20, 206, 9, 4, 13, gem)
    if cloth_color:
        box(0, 29, 176, 48, 5, 48, cloth_color)
        for k in (-1, 1):
            box(k*27.6, 12, 178, 4, 26, 44, cloth_color)
