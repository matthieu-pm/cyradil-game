"""Runners, crawlers and squashers of the wide world: blender -b --factory-startup -P Art/Monsters/beasts.py [-- --preview]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from rigs import *


def legs(b, pairs, x, top, knee, w, fur, foot, deep=None, hoof=False, splay=0):
    """Two-part legs: pairs lists (name, y)."""
    deep = deep or w*1.25
    for i, (pair, y) in enumerate(pairs):
        for k, side in zip(sides, 'LR'):
            b.tube((k*x, y, top), (k*(x+splay), y+(4 if i else -2), knee), w*.72, fur, w*.52)
            b.end(f'{pair}{side}', 'body', k*x, y, top)
            fx = k*(x+splay)
            b.tube((fx, y+(4 if i else -2), knee), (fx, y, 8), w*.5, fur, w*.42)
            b.box(fx, y-3, 4, w*1.05, deep, 8, foot)
            if not hoof:
                for j in (-1, 0, 1):
                    b.box(fx+j*w*.33, y-3-deep/2, 3, w*.22, 5, 5, 'e9dcc0')
            b.end(f'{pair}{side}Foot', f'{pair}{side}', fx, y, knee)


def hound(name, s, fur, belly, face, spikes, six=False, bells=False, frost=False, spots=None):
    """Sheepdogs gone wild in barbed wool, and their six-legged cousins of the snow."""
    b = Maker(name, s, 7)
    back = 78 if not six else 84
    cloth = b.coat(fur, fur, belly, back-22, back+8)
    b.ball(0, -24, back, 27, cloth, 32, 27)
    b.ball(0, 24, back-3, 23, cloth, 34, 23)
    if six:
        b.ball(0, 0, back-2, 22, cloth, 60, 22)
    for i in range(26 if not frost else 20):
        t, y = random.uniform(-1.25, 1.25), random.uniform(-46, 46)
        r = 27 if y < 0 else 24
        x, z = math.sin(t)*r, back+math.cos(t)*r
        if frost:
            b.box(x, y, z+6, 7, 9, 20, pick(spikes))
            b.box(x*1.05, y+3, z+17, 4, 5, 9, 'f4fbff')
        else:
            b.box(x, y, z+2, 13, 13, 12, pick(belly))
            b.box(x*1.24, y, z+9, 4, 4, 12, pick(spikes))
            if i % 2:
                b.box(x*1.24, y, z+11, 12, 3.4, 3.4, pick(spikes))
    b.end('body', None, 0, 0, back-6)
    ruff = belly if not frost else ['e9f3f8', 'd4e5ee']
    b.ball(0, -54, back+10, 20, ruff, 15, 22)
    b.ball(0, -70, back+20, 18, b.coat(face, face, face, back, back+30), 17, 17)
    b.slab(0, -92, back+15, 17, 22, 13, face)
    b.box(0, -104, back+20, 9, 5, 8, '1d1719')
    for k in sides:
        b.eye(k*10, -87, back+27, 8, 'ff6a4a' if not frost else '7fe9ff')
        b.box(k*7, -101, back+8, 4, 5, 8, 'fff6e0')
        if frost:
            b.box(k*13, -62, back+42, 9, 7, 22, fur[0])
            b.box(k*13, -65, back+40, 4, 3, 13, '8fb9cc')
        else:
            b.box(k*20, -64, back+26, 9, 14, 20, fur[2])
            b.box(k*23, -66, back+15, 8, 12, 9, fur[0])
    if bells:
        for i, x in enumerate((-13, 0, 13)):
            b.box(x, -70+abs(x)*.5, back-7, 13, 13, 13, ['e8b33f', 'ffd36a', 'c98f2c'][i])
            b.box(x, -70+abs(x)*.5, back-15, 6, 6, 5, '5a3b1c')
        b.box(0, -56, back+2, 42, 34, 5, '8c3b32')
    b.end('head', 'body', 0, -48, back+10)
    b.slab(0, -88, back+5, 13, 24, 6, face)
    b.box(0, -90, back+7.6, 9, 20, 3, 'c25a5a')
    b.end('jaw', 'head', 0, -76, back+7)
    b.path([(0, 50, back+2), (0, 72, back+12), (0, 90, back+4)], [9, 10, 6], cloth if not frost else ['e9f3f8', 'd4e5ee', 'ffffff'])
    b.end('tail', 'body', 0, 50, back+2)
    pairs = [('fore', -28), ('hind', 34)] if not six else [('fore', -36), ('mid', 0), ('hind', 38)]
    legs(b, pairs, 15, back-14, back*.42, 14, fur if not frost else fur, face[0])
    return finish(b, beast(b, pairs=[p for p, _ in pairs], bite=30))


def lynx(name, s, fur, belly, marks, whisker, old=False):
    b = Maker(name, s, 6)
    back = 66
    spots = lambda p: pick(marks) if random.random() < .17 and p[2] > 52*s else coat(fur, fur, belly, 50*s, 70*s)(p)
    b.ball(0, -24, back, 21, spots, 27, 22)
    b.ball(0, 22, back+3, 20, spots, 28, 21)
    b.tube((0, -20, back), (0, 20, back), 18, spots)
    if old:
        for i in range(7):
            b.box(rand(-8, 8), -30+i*10, back+24, 9, 9, 14+rand(0, 8), pick(['dff4ff', 'b9e2f4']))
    b.end('body', None, 0, 0, back)
    b.ball(0, -46, back+12, 17, belly, 12, 17)
    b.ball(0, -58, back+20, 19, b.coat(fur, fur, belly, back+12, back+20), 16, 16)
    b.slab(0, -74, back+13, 15, 9, 10, belly)
    b.box(0, -79, back+17, 7, 3, 5, 'd98a8f')
    for k in sides:
        b.eye(k*9, -73, back+25, 8, 'ffcf5a' if not old else 'bff6ff')
        b.box(k*14, -54, back+40, 10, 6, 14, fur[0])
        b.box(k*14, -54, back+52, 5, 4, 14, '2b2a30')
        b.box(k*19, -52, back+8, 9, 10, 20, belly[0])
        for j in range(3):
            # Whiskers rimed over into long icicles.
            b.box(k*(18+j*2), -76, back+13-j*4, 22+(10 if old else 0), 2.4, 2.4, whisker)
            b.box(k*(28+j*2+(5 if old else 0)), -76, back+7-j*4, 3, 3, 11+j*3+(8 if old else 0), pick(['dff4ff', 'b9e2f4']))
        if old:
            b.box(k*12, -72, back+3, 6, 6, 20, 'dff4ff')
    b.end('head', 'body', 0, -42, back+12)
    b.path([(0, 46, back+8), (0, 62, back+12), (0, 70, back+22)], [7, 6, 7], ['2b2a30', fur[0]])
    b.end('tail', 'body', 0, 46, back+8)
    legs(b, [('fore', -28), ('hind', 28)], 13, back-10, 30, 13, fur, belly[0], 20)
    b.wide = 22*s
    return finish(b, beast(b, stride=42, bite=20, lunge=78, bound=15))


def grazer(name, s, hide, slab, moss, calf=False):
    """A savanna grazer under a table of shale, which it tilts to gore and to shelter."""
    b = Maker(name, s, 9)
    b.ball(0, 0, 104, 42, b.coat(hide, hide, ['cdb38a', 'bda27a'], 84, 128), 66, 38)
    b.end('body', None, 0, 0, 100)
    n = 4
    for i in range(n):
        w, d = 150-i*16+rand(-6, 6), 196-i*24+rand(-6, 6)
        for x in (-1, 0, 1):
            for y in (-1, 0, 1):
                if i == n-1 and random.random() < .4:
                    continue
                b.box(x*w/3+rand(-3, 3), y*d/3+rand(-3, 3), 148+i*12, w/3-1, d/3-1, 12, pick(slab))
    for i in range(12):
        b.box(rand(-58, 58), rand(-80, 80), 186+rand(0, 5), rand(16, 34), rand(16, 34), 8, pick(moss))
    if calf:
        for i in range(5):
            b.box(rand(-46, 46), rand(-60, 60), 200, 9, 9, 26, pick(['e8a33c', 'ffcf6a']))
    b.end('slab', 'body', 0, 8, 142)
    b.tube((0, -56, 108), (0, -88, 96), 19, hide, 17)
    b.ball(0, -102, 90, 20, hide, 22, 21)
    b.slab(0, -124, 80, 28, 22, 22, ['8a6a4e', '7a5c43'])
    for k in sides:
        b.eye(k*18, -114, 98, 9, 'ffe28a')
        b.box(k*7, -136, 82, 6, 3, 7, '2a1e19')
        for j in range(4):
            b.box(k*(24+j*7), -100-j*9, 110-abs(j-1)*7+j*5, 15-j*2, 15-j*2, 14, pick(slab))
        b.box(k*28, -90, 98, 20, 8, 10, hide[0])
    b.end('head', 'body', 0, -60, 108)
    b.path([(0, 64, 108), (0, 84, 84), (0, 86, 58)], [6, 5, 7], [hide[2]])
    b.end('tail', 'body', 0, 62, 110)
    legs(b, [('fore', -40), ('hind', 42)], 28, 84, 44, 24, hide, '3a2d28', 26, True)
    b.wide = 44*s
    return finish(b, with_more(beast(b, stride=22, bite=16, lunge=44, bound=5, side=72), lambda clip, t, hit: {
        'slab': {'turn': (-9*max(0, -hit)+15*max(0, hit)+1.4*wave(t, 1, .2), 2*wave(t, 1, .4), 0)}}))


def boar(name, s, fur, belly, tusk, solo=False):
    """Its back is hollow as a drum, with a hide stretched over the hole."""
    b = Maker(name, s, 8)
    b.ball(0, -20, 74, 34, b.coat(fur, fur, belly, 56, 96), 40, 36)
    b.ball(0, 26, 68, 28, b.coat(fur, fur, belly, 52, 92), 34, 30)
    b.carve(0, -8, 112, 25, 34, 25)
    b.slab(0, -8, 86, 44, 56, 6, ['1a1416', '241a1c'])
    b.end('body', None, 0, 0, 64)
    for i in range(14):
        t = math.tau*i/14
        b.box(math.cos(t)*27, -8+math.sin(t)*36, 104, 11, 13, 13, pick(['c9a26b', 'b98f58', 'dab57f']))
        if i % 2:
            b.box(math.cos(t)*30, -8+math.sin(t)*39, 96, 5, 5, 9, '6b2f2a')
    b.box(0, -8, 105, 44, 60, 5, 'ead2a4')
    b.box(0, -8, 108, 24, 32, 2.4, 'a8483a')
    b.box(0, -8, 109.6, 12, 16, 2, 'ead2a4')
    b.end('drum', 'body', 0, -8, 100)
    b.ball(0, -62, 72, 25, fur, 23, 25)
    b.slab(0, -86, 62, 26, 24, 24, fur)
    b.box(0, -101, 62, 25, 7, 20, 'd49a86')
    for k in sides:
        b.box(k*6, -105, 63, 5, 3, 7, '2b1f1f')
        b.eye(k*14, -82, 82, 9, 'ffb347' if not solo else 'ff5a4a')
        b.box(k*20, -58, 100, 13, 8, 20, fur[2])
        for j in range(5 if solo else 3):
            b.box(k*(18+j*(5 if solo else 3)), -98-j*5+(j*j if solo else 0), 54+j*9, 9-j*.8, 9-j*.8, 12, tusk[j % 2])
    for i in range(6 if solo else 4):
        b.box(0, -78+i*9, 98+(i % 2)*4, 9, 9, 16+(8 if solo else 0), pick(['3a2a26', '4a352e']))
    b.end('head', 'body', 0, -46, 72)
    b.path([(0, 54, 78), (0, 66, 84), (4, 74, 74)], [4, 4, 6], [fur[2]])
    b.end('tail', 'body', 0, 52, 78)
    legs(b, [('fore', -28), ('hind', 34)], 19, 52, 28, 17, fur, '2b2324', 19, True)
    b.wide = 30*s
    return finish(b, with_more(beast(b, stride=30, bite=-26, lunge=50), lambda clip, t, hit: {
        'drum': {'scale': (1, 1, 1+.12*wave(t, 6 if clip == 'Run' else 2)), 'turn': (0, 0, 0)}}))


def stag(name, s, glass, core, dawn=False):
    """A deer blown from glass, its antlers a chandelier."""
    b = Maker(name, s, 7)
    skin = b.coat([glass[0], glass[1]], glass, [glass[2], core[0]], 86, 116)
    b.ball(0, -24, 104, 23, skin, 30, 25)
    b.ball(0, 24, 102, 20, skin, 30, 22)
    b.tube((0, -20, 102), (0, 20, 102), 17, skin)
    for i in range(9):
        b.box(rand(-10, 10), -38+i*9, 128+rand(-3, 4), 8, 8, 14+rand(0, 10), pick(glass))
    b.box(0, -48, 100, 14, 7, 18, core[0])
    b.box(0, -51, 100, 8, 4, 11, core[1])
    b.end('body', None, 0, 0, 100)
    b.path([(0, -44, 114), (0, -60, 136), (0, -68, 156)], [15, 12, 11], skin)
    b.ball(0, -76, 162, 13, glass, 16, 12)
    b.slab(0, -96, 156, 13, 18, 12, glass)
    b.box(0, -106, 158, 8, 4, 7, core[0])
    for k in sides:
        b.eye(k*9, -90, 167, 7, core[1], '20303a')
        b.box(k*18, -66, 170, 18, 6, 8, glass[1])
        # Each antler sweeps out like a chandelier arm and throws up a candle at every turn.
        for j in range(9 if dawn else 7):
            x, y, z = k*(8+j*7.5), -66+j*2.5-(j > 4)*(j-4)*7, 176+22*math.sin(j*.42)+j*2.5
            b.box(x, y, z, 11, 9, 9, glass[j % 3])
            if j > 1:
                b.box(x, y, z+10+j % 2*5, 5, 5, 16+j % 2*10, glass[2])
                b.box(x, y, z+22+j % 2*10, 6, 6, 9, core[1] if dawn else 'ffffff')
            if j == 3:
                b.box(x, y-12, z+2, 6, 22, 6, glass[1])
                b.box(x, y-23, z+9, 6, 6, 13, core[1] if dawn else 'ffffff')
    b.end('head', 'body', 0, -46, 114)
    b.box(0, 58, 112, 11, 14, 9, glass[2])
    b.end('tail', 'body', 0, 52, 110)
    legs(b, [('fore', -30), ('hind', 34)], 12, 90, 48, 12, glass, core[0], 13, True)
    b.wide = 22*s
    return finish(b, beast(b, stride=44, bite=-30, lunge=60, bound=16))


def drake(name, s, hide, belly, fin, mother=False):
    """A long, low shore lizard with two fins down its back."""
    b = Maker(name, s, 7)
    back = 44
    skin = b.coat(hide, hide, belly, 32, 54)
    b.path([(0, -46, back), (0, 0, back+4), (0, 44, back)], [22, 27, 18], skin)
    for k in sides:
        for i in range(8):
            h = 30-abs(i-3.2)*6
            b.box(k*(13+h*.12), -46+i*13, back+22+h/2, 5, 13.5, h, fin[i % 2])
            b.box(k*(13+h*.2), -46+i*13, back+24+h, 4, 9, 7, fin[2])
    b.end('body', None, 0, 0, back)
    b.path([(0, -56, back+4), (0, -84, back+4), (0, -120, back-2)], [19, 18, 12], skin)
    for k in sides:
        b.box(k*12, -92, back+24, 14, 17, 11, hide[1])
        b.eye(k*13, -101, back+24, 9, '9dff7a', h=8)
        for i in range(5):
            b.box(k*(15-i*1.3), -96-i*8, back-9, 4, 4, 9, 'fff6e0')
        b.box(k*6, -131, back+7, 5, 5, 5, '1b2426')
    if mother:
        for k in sides:
            for i in range(3):
                b.box(k*(22+i*5), -66+i*5, back+20+i*8, 7, 9, 15, fin[2])
    b.end('head', 'body', 0, -54, back+2)
    b.slab(0, -96, back-14, 26, 52, 9, belly)
    b.slab(0, -94, back-9, 17, 44, 4, 'cf6d72')
    for k in sides:
        for i in range(4):
            b.box(k*(13-i), -100-i*8, back-9, 4, 4, 8, 'fff6e0')
    b.end('jaw', 'head', 0, -74, back-8)
    points = [(0, 48, back), (0, 84, back-6), (0, 118, back-14), (0, 150, back-20)]
    names = ['tail', 'tail2', 'tail3']
    for i, name2 in enumerate(names):
        b.tube(points[i], points[i+1], [18, 14, 10][i], skin, [14, 10, 5][i])
        for k in sides:
            b.box(k*(8-i*2), points[i][1]+18, points[i][2]+18-i*2, 4, 26, 22-i*5, fin[i % 2])
        b.end(name2, 'body' if i == 0 else names[i-1], *points[i])
    for i, (pair, y) in enumerate((('fore', -34), ('hind', 34))):
        for k, side in zip(sides, 'LR'):
            b.tube((k*20, y, 40), (k*42, y+4, 34), 11, hide, 9)
            b.end(f'{pair}{side}', 'body', k*20, y, 40)
            b.tube((k*42, y+4, 34), (k*46, y-4, 9), 9, hide, 8)
            b.box(k*47, y-9, 4, 22, 26, 8, hide[2])
            for j in (-1, 0, 1):
                b.box(k*47+j*7, y-24, 4, 4, 8, 5, 'e9dcc0')
            b.end(f'{pair}{side}Foot', f'{pair}{side}', k*42, y+4, 34)
    b.wide = 30*s
    walk = beast(b, stride=26, bite=16, lunge=66, bound=3, side=168)
    return finish(b, with_more(walk, lambda clip, t, hit: {n: {'turn': (0, 0, (9 if clip == 'Run' else 6)*wave(t, 1, -.18*i)*(0 if clip == 'Death' else 1)-14*hit)} for i, n in enumerate(names)}))


def newt(name, s, glass, core, collar=False):
    """See-through heat thieves of the pipes, with an ember showing through the ribs."""
    b = Maker(name, s, 6)
    back = 34
    skin = lambda p: pick(core) if abs(p[0]) < 9*s and random.random() < .3 else pick(glass)
    b.path([(0, -34, back), (0, 0, back+3), (0, 34, back)], [15, 18, 13], skin)
    for i in range(6):
        b.box(0, -32+i*13, back+20+(i % 2)*3, 5, 9, 14, pick(core))
    for k in sides:
        for i in range(4):
            b.box(k*17, -24+i*15, back+2, 4, 5, 15, core[1])
    b.end('body', None, 0, 0, back)
    b.ball(0, -56, back+4, 21, skin, 22, 13)
    b.slab(0, -74, back+1, 30, 10, 8, glass)
    for k in sides:
        b.ball(k*14, -64, back+15, 8, ['fff3c4'])
        b.box(k*15, -72, back+16, 7, 4, 8, '1d1719')
        for j in range(3):
            b.box(k*(24+j*5), -44+j*3, back+8+j*5, 13, 5, 5, core[j % 2])
    if collar:
        for i in range(12):
            t = math.tau*i/12
            b.box(math.cos(t)*19, -36, back+4+math.sin(t)*17, 10, 13, 10, ['d9a441', 'f3c766', 'b57f2d'][i % 3])
        b.box(0, -44, back-14, 11, 7, 12, 'ffe49a')
    b.end('head', 'body', 0, -38, back+2)
    points = [(0, 36, back), (0, 62, back-6), (0, 90, back-14), (0, 116, back-20)]
    names = ['tail', 'tail2', 'tail3']
    for i, n in enumerate(names):
        b.tube(points[i], points[i+1], [13, 10, 7][i], skin, [10, 7, 3][i])
        b.box(0, points[i][1]+14, points[i][2]+13-i*2, 4, 22, 15-i*3, core[i % 2])
        b.end(n, 'body' if i == 0 else names[i-1], *points[i])
    for i, (pair, y) in enumerate((('fore', -24), ('hind', 26))):
        for k, side in zip(sides, 'LR'):
            b.tube((k*13, y, 30), (k*34, y+3, 26), 7, glass, 6)
            b.end(f'{pair}{side}', 'body', k*13, y, 30)
            b.tube((k*34, y+3, 26), (k*38, y-4, 7), 6, glass, 5)
            b.box(k*38, y-8, 3, 18, 18, 6, core[0])
            b.end(f'{pair}{side}Foot', f'{pair}{side}', k*34, y+3, 26)
    b.wide = 22*s
    walk = beast(b, stride=34, bite=12, lunge=62, bound=2, side=170)
    return finish(b, with_more(walk, lambda clip, t, hit: {n: {'turn': (0, 0, (20 if clip == 'Run' else 10)*wave(t, 1, -.2*i)*(0 if clip == 'Death' else 1)-20*hit)} for i, n in enumerate(names)}))


def rat(name, s, fur, king=False):
    b = Maker(name, s, 6)
    b.ball(0, 6, 34, 22, b.coat(fur, fur, ['c9ae93', 'b99c82'], 20, 40), 34, 23)
    if king:
        for i in range(8):
            b.box(rand(-14, 14), -10+i*6, 58, 13, 10, 7, pick(['c9a26b', 'e3c06f', 'b98f58']))
    b.end('body', None, 0, 0, 32)
    b.ball(0, -38, 38, 17, fur, 19, 15)
    b.slab(0, -58, 34, 13, 14, 11, fur)
    b.box(0, -67, 36, 7, 5, 6, 'e58c93')
    for k in sides:
        b.ball(k*14, -30, 54, 9, ['d98a90', fur[1]], 4, 10)
        b.eye(k*9, -56, 44, 7, 'ff5148')
        b.box(k*2.4, -65, 26, 4, 4, 9, 'fff6e0')
        b.box(k*15, -62, 34, 18, 1.6, 1.6, 'e8dfd2')
    if king:
        for i in range(-2, 3):
            b.box(i*6, -36, 58+(3-abs(i))*3, 5, 14, 14, 'f0b93e')
        b.box(0, -36, 54, 30, 22, 7, 'd59a2c')
        b.box(0, -48, 56, 6, 3, 6, 'e0483f')
    b.end('head', 'body', 0, -24, 38)
    names = ['tail', 'tail2', 'tail3']
    pts = [(0, 38, 30), (0, 60, 22), (0, 84, 12), (0, 108, 8)]
    for i, n in enumerate(names):
        b.tube(pts[i], pts[i+1], [6, 5, 4][i], ['d98a90', 'c97a82'])
        b.end(n, 'body' if i == 0 else names[i-1], *pts[i])
    legs(b, [('fore', -16), ('hind', 24)], 13, 24, 13, 11, fur, 'd98a90', 15)
    b.wide = 22*s
    walk = beast(b, stride=44, bite=20, lunge=56, bound=8)
    return finish(b, with_more(walk, lambda clip, t, hit: {n: {'turn': (0, 0, 18*wave(t, 1, -.2*i)*(0 if clip == 'Death' else 1))} for i, n in enumerate(names)}))


def frog(name, s, skin, belly, spots, bass=False):
    """A frog with a bell for a throat. It booms, then lashes out its tongue."""
    b = Maker(name, s, 8)
    hide = lambda p: pick(spots) if p[2] > 52*s and random.random() < .2 else coat(skin, skin, belly, 34*s, 58*s)(p)
    b.ball(0, 4, 46, 44, hide, 46, 33)
    b.ball(0, -34, 54, 40, hide, 24, 25)
    b.carve(0, -58, 50, 34, 14, 8)
    b.slab(0, -46, 50, 60, 6, 12, ['5a1f2a', '6b2733'])
    for k in sides:
        b.ball(k*24, -34, 80, 14, skin)
        b.box(k*25, -47, 82, 15, 5, 14, 'ffdf6a')
        b.box(k*25, -50, 82, 14, 3, 5, '1d1719')
    if bass:
        for i in range(9):
            t = math.pi*i/8
            b.box(math.cos(t)*30, 6, 78+math.sin(t)*12, 14, 22, 11, pick(['5d8f5a', '7fae58', 'e98aa0']))
    b.end('body', None, 0, 6, 34)
    metal = ['c98f3a', 'e0ab52', 'a9742b'] if bass else ['a87f3d', 'c0964e', '8d6931']
    for j, (z, r) in enumerate(((30, 17), (22, 21), (14, 25), (7, 30))):
        for i in range(12):
            t = math.tau*i/12
            b.box(math.cos(t)*r, -46+math.sin(t)*r*.72, z, r*.55, r*.5, 9, metal[(i+j) % 3])
    b.box(0, -46, 8, 13, 13, 13, '5a3b1c')
    b.end('bell', 'body', 0, -40, 34)
    b.box(0, -78, 50, 13, 60, 8, 'e0697a')
    b.box(0, -110, 50, 20, 18, 12, 'f08a98')
    b.end('tongue', 'body', 0, -48, 50)
    for k, side in zip(sides, 'LR'):
        b.tube((k*36, 24, 36), (k*56, 8, 52), 15, hide, 12)
        b.end(f'hind{side}', 'body', k*34, 26, 34)
        b.tube((k*56, 8, 50), (k*54, 32, 10), 10, skin, 8)
        b.box(k*56, 14, 4, 30, 44, 8, skin[2])
        for j in (-1, 0, 1):
            b.box(k*56+j*11, -10, 3, 8, 12, 6, belly[0])
        b.end(f'hind{side}Foot', f'hind{side}', k*56, 8, 50)
        b.tube((k*32, -28, 32), (k*42, -36, 8), 9, skin, 7)
        b.box(k*43, -42, 4, 22, 22, 8, skin[2])
        b.end(f'fore{side}', 'body', k*32, -26, 34)

    def animate(clip, t):
        hit = strike(t) if clip == 'Attack' else 0
        lift, press = max(0, -hit), max(0, hit)
        p = {'tongue': {'scale': (1, .03, .6)}}
        swell = 1+.05*wave(t, 2)+.34*lift
        p['bell'] = {'scale': (swell, swell, swell), 'turn': (6*wave(t, 2), 0, 0)}
        p['body'] = {'at': (0, (12*lift-22*press)*s, (1.5*wave(t, 1)-6*lift)*s), 'turn': (-14*lift+8*press, 0, 0)}
        for side in 'LR':
            p[f'hind{side}'] = {'turn': (0, 0, 0)}
        if clip == 'Run':
            # One hop a stride: crouch, spring, sail, land.
            air = math.sin(math.pi*ease(t, .18, .86))
            crouch = 1-ease(t, 0, .2)+ease(t, .86, 1)
            p['body'] = {'at': (0, 0, (44*air-9*crouch)*s), 'turn': (-22*math.sin(math.tau*ease(t, .18, .86)), 0, 0)}
            for side, k in zip('LR', sides):
                p[f'hind{side}'] = {'turn': (58*air, 0, 0)}
                p[f'hind{side}Foot'] = {'turn': (52*air, 0, 0)}
                p[f'fore{side}'] = {'turn': (-46*air, 0, 0)}
        if clip == 'Attack' and press > 0:
            p['tongue'] = {'scale': (1, max(.03, press*1.1), 1)}
        if clip == 'Hit':
            u = shock(t)
            p['body'] = {'at': (0, 14*s*u, -7*s*u), 'turn': (-10*u, 9*u, 0), 'scale': (1+.12*u, 1, 1-.16*u)}
        if clip == 'Death':
            u = ease(t, .05, .6)
            p['body'] = {'at': (0, 10*s*u, (52*math.sin(math.pi*u)+16*u)*s), 'turn': (0, 176*u, 0)}
            p['bell'] = {'turn': (0, 0, 0), 'scale': max(.3, 1-.7*u)}
            for side, k in zip('LR', sides):
                p[f'hind{side}'] = {'turn': (26*u+10*wave(t, 5)*(1-u), 0, 0)}
                p[f'fore{side}'] = {'turn': (0, k*30*u, 0)}
        return p
    return finish(b, animate)


def slime(name, s, jelly, core, pot=False):
    """Broth that got up. Lumps of the stew float inside its skin."""
    b = Maker(name, s, 8)
    skin = lambda p: pick([jelly[3], jelly[3], jelly[1]]) if p[2] > 58*s else pick(jelly[:3])
    b.ball(0, 0, 30, 46, skin, 44, 42)
    b.clay.cells = {c: v for c, v in b.clay.cells.items() if c[2] >= 0}
    for i in range(12):
        t = math.tau*i/12+.2
        r = 45+rand(-4, 5)
        b.box(math.cos(t)*r, math.sin(t)*r*.95, 5, 20, 20, 10, pick(jelly[:3]))
    for i in range(9):
        t, h = random.uniform(-2.6, 2.6), random.uniform(18, 56)
        r = 45*math.sqrt(max(.05, 1-((h-30)/42)**2))
        b.box(math.sin(t)*r, math.cos(t)*r, h, 13, 13, 11, pick(core))
    b.end('body', None, 0, 0, 0)
    for k in sides:
        b.box(k*15, -42, 44, 14, 7, 17, '2b1a18')
        b.box(k*14, -46, 48, 6, 3, 7, 'fff6e0')
    b.box(0, -46, 27, 22, 6, 7, '4a1f1c')
    b.end('face', 'body', 0, -36, 40)
    if pot:
        iron = ['3b3f48', '4a4f5a', '2f333b']
        for j, (z, r) in enumerate(((68, 34), (80, 38), (92, 38), (104, 35))):
            for i in range(14):
                t = math.tau*i/14
                b.box(math.cos(t)*r, math.sin(t)*r, z, 18, 18, 13, pick(iron) if j < 3 else '5d6470')
        b.box(0, 0, 100, 56, 56, 6, jelly[1])
        for i in range(6):
            t = i*2.4
            b.box(math.cos(t)*17, math.sin(t)*17, 106, 12, 12, 10, pick(core))
        for k in sides:
            b.box(k*50, 0, 88, 13, 20, 8, '5d6470')
        b.box(26, 14, 128, 7, 7, 62, 'b07a45')
        b.box(26, 14, 160, 14, 10, 12, 'c98f58')
        b.end('hat', 'body', 0, 0, 64)
    else:
        for i in range(4):
            b.box(rand(-12, 12), rand(-10, 10), 76+i*7, 14-i*2, 14-i*2, 8, 'fff3d6' if i % 2 else jelly[3])
        b.end('hat', 'body', 0, 0, 66)

    def animate(clip, t):
        hit = strike(t) if clip == 'Attack' else 0
        lift, press = max(0, -hit), max(0, hit)
        tall, at = 1+.06*wave(t, 1), (0, 0, 0)
        lean = 0
        if clip == 'Run':
            air = math.sin(math.pi*ease(t, .22, .8))
            squash = 1-ease(t, 0, .22)+ease(t, .8, 1)
            tall, at = 1+.34*air-.3*squash, (0, 0, 30*air*s)
        if clip == 'Attack':
            tall, at, lean = 1-.38*lift+.34*press, (0, -52*press*s, 20*press*s), 18*press
        if clip == 'Hit':
            tall, at = 1-.3*shock(t), (0, 12*s*shock(t), 0)
        wide = 1/math.sqrt(tall)
        if clip == 'Death':
            u = ease(t, .05, .7)
            tall, wide = max(.07, 1-.93*u), 1+.75*u
        p = {'body': {'at': at, 'turn': (lean, 0, 4*wave(t, 1) if clip != 'Death' else 0), 'scale': (wide, wide, tall)},
             'face': {'at': (0, 0, 2*wave(t, 1, .2)*s)},
             'hat': {'at': (0, 0, 4*s*wave(t, 1, -.15) if clip != 'Death' else 0), 'turn': (5*wave(t, 1, .1)-10*press, 6*wave(t, 1, .3), 0)}}
        return p
    return finish(b, animate)


herd = [
    hound('Burrdog', 1., ['8d8577', '9b9384', '7c7467'], ['d8cdb4', 'c9bda3', 'e4dac4'], ['3a3331', '463e3b', '302a29'], ['6f7680', '8d949d', '565c66']),
    hound('Bellwether', 1.35, ['4d4844', '5a544f', '413c39'], ['bfb196', 'cfc3a8', 'aea088'], ['2b2624', '352f2d', '241f1e'], ['9aa1ab', '7e848e', 'b9bec6'], bells=True),
    hound('SnowHound', 1.05, ['c4d3df', 'd6e2ea', 'b1c3d2'], ['f4f8fa', 'ffffff', 'e6eef3'], ['3b4a63', '46587a', '303d54'], ['9fe3f5', 'c8f3fb', '7ccfe8'], six=True, frost=True),
    hound('SnowAlpha', 1.6, ['4c5f80', '5b7196', '3f506d'], ['dfeaf2', 'f2f8fb', 'cddce8'], ['1f2a40', '2a3852', '182236'], ['9fe3f5', 'dff9ff', '7ccfe8'], six=True, frost=True),
    lynx('Lynx', 1.05, ['dfe4e2', 'cfd6d6', 'eef1ee'], ['f7f7f2', 'ffffff', 'eceee9'], ['a9b4ba', '93a0a8'], 'eaf8ff'),
    lynx('OldMilkstone', 1.5, ['c3cfd6', 'd3dde2', 'b1bfc8'], ['f4f8f9', 'ffffff', 'e6eef1'], ['7f95a3', '6d8593'], 'eaf8ff', True),
    grazer('ShaleGrazer', .95, ['a57a4e', 'b48858', '93693f'], ['6f6a68', '827c78', '5e5a5a', '948d86'], ['a3a052', '8a8f45', 'b9b06a']),
    grazer('SlabCalf', 1.3, ['8f5f45', 'a06d50', '7e513a'], ['7a5a52', '8d6a5f', '694b45', 'a37c6d'], ['c2a14a', 'a98a3b', 'd6b862'], True),
    boar('HollowBoar', 1.05, ['5d4a55', '6b5662', '4e3e48'], ['8b7580', '7d6872'], ['efe4c8', 'fff7e0']),
    boar('Soloist', 1.55, ['3c3344', '493f53', '302937'], ['6b5d78', '5e5169'], ['ffe9a8', 'fff7e0'], True),
    stag('GlassStag', 1., ['8fd6dc', 'aee6e8', '6fbfcb'], ['f7b7d8', 'ffe3f2']),
    stag('DawnStag', 1.4, ['f2b7a0', 'ffd3b8', 'dd97a4'], ['ffd36a', 'fff3b8'], True),
    drake('ShoreDrake', 1., ['3f8f8a', '4fa39b', '347a78'], ['e8dcae', 'd9cb98'], ['e98a5a', 'd9764a', 'ffc27a']),
    drake('TwinwakeMother', 1.5, ['4a5f9a', '5a71ad', '3d5085'], ['d9dcf0', 'c6cbe6'], ['f2c14e', 'e0a93a', 'fff0a8'], True),
    newt('GlassNewt', 1., ['b9e3dc', '9fd3cd', 'd3f0ea'], ['ff9a4a', 'ffc266']),
    newt('CollarNewt', 1.6, ['c9b6e8', 'b39ddb', 'e0d3f5'], ['ff6f4a', 'ffb04a'], True),
    rat('GranaryRat', 1.05, ['7a6656', '8a7463', '695747']),
    rat('RatKing', 1.75, ['4d4650', '5b535f', '403a43'], True),
    frog('Bellmouth', 1., ['5f9a5a', '71ad68', '4f854d'], ['efe6b0', 'e0d598'], ['2f6b5a', 'c9d86a']),
    frog('GreatBass', 1.7, ['3f6f86', '4d8099', '335d72'], ['f2d9a0', 'e6c988'], ['27506a', 'e8a24e'], True),
    slime('BrothSlime', 1., ['e8a24e', 'd98f3c', 'f0b562', 'ffd58a'], ['e0693a', '8fae4e', 'f4ead0', 'c9563a']),
    slime('Stockpot', 1.6, ['c95f3a', 'b8502f', 'd9724a', 'f09a5c'], ['f2c14e', '7fae58', 'f4ead0', '8a4a8f'], True),
]
print('Beasts:', *(f'{b.name} {len(b.order)}' for b in herd))
if '--preview' in sys.argv:
    sheet(here/'WorldBeasts.png', herd, columns=2)
