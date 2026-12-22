"""The five that take a raid: blender -b --factory-startup -P Art/Monsters/titans.py [-- --preview]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from rigs import *


def auditor():
    """The crown's last auditor, frozen on the solstice nobody paid for. A sundial is the crown."""
    b = Maker('RimeAuditor', 1., 20)
    ice, deep = ['a9dcf0', 'c6ecf8', '8fc9e4'], ['3a5688', '47689c', '2f4774']
    gown, gold = ['2f3a63', '38456f', '273055'], ['d9b45a', 'f3d98a', 'b08d3c']

    def court(top, low, rx, ry, flare, n, tints, trim=None):
        for i in range(n):
            q = (i+.5)/n
            r = 1+(flare-1)*q
            for j in range(16):
                t = math.tau*(j+.5*(i % 2))/16
                b.box(math.cos(t)*rx*r, math.sin(t)*ry*r, top-(top-low)*q, rx*r*.46, ry*r*.46, (top-low)/n+2, pick(trim if trim and i == n-1 else tints))
    court(430, 250, 82, 62, 1.25, 6, gown)
    for k in sides:
        b.box(k*30, -80, 340, 14, 12, 180, gold[0])
        b.box(k*88, 0, 424, 84, 96, 44, gown[1])
        b.box(k*98, 0, 450, 92, 104, 16, gold[0])
        for i in range(7):
            b.box(k*(66+i*11), rand(-34, 34), 462+rand(0, 16), 20, 20, 36+rand(0, 30), pick(ice))
    # The tally: seven notched tablets, one left blank.
    for i in range(5):
        b.box((i-2)*24, -92, 286, 20, 10, 44, 'f3f8fa' if i != 3 else '1d2a44')
        for j in range(4 if i != 3 else 0):
            b.box((i-2)*24, -98, 272+j*10, 13, 4, 3, '47689c')
    b.box(0, -90, 392, 54, 18, 54, gold[0])
    b.box(0, -101, 392, 32, 9, 32, '9df5ff')
    b.end('body', None, 0, 0, 300)
    court(262, 120, 96, 74, 1.3, 5, gown)
    b.end('hem', 'body', 0, 0, 262)
    court(130, 18, 122, 94, 1.22, 4, gown, gold)
    for i in range(18):
        t = math.tau*i/18
        b.box(math.cos(t)*146, math.sin(t)*112, 22, 26, 26, 44+rand(0, 34), pick(ice))
    b.end('rags', 'hem', 0, 0, 130)
    b.ball(0, -8, 520, 54, ice, 50, 58)
    b.slab(0, -52, 524, 78, 22, 40, deep)
    for k in sides:
        b.box(k*20, -66, 528, 26, 9, 14, 'e8ffff')
        b.box(k*20, -70, 528, 11, 6, 9, 'ffffff')
        b.box(k*22, -64, 546, 38, 13, 10, ice[2])
    b.box(0, -66, 512, 16, 18, 30, ice[1])
    for i in range(9):
        for j in range(3 if abs(i-4) < 3 else 2):
            b.box((i-4)*12, -58+abs(i-4)*3, 484-j*28+abs(i-4)*4, 13, 15, 30, ice[(i+j) % 3])
    b.end('head', 'body', 0, 0, 466)
    # The dial stands behind the head like a halo, so it reads from above without hiding the face.
    for i in range(24):
        t = math.tau*i/24
        b.box(math.cos(t)*118, 62, 556+math.sin(t)*118, 33, 24, 33, gold[i % 3])
        if i % 2 == 0:
            r = 146 if i % 6 else 158
            b.box(math.cos(t)*r, 62, 556+math.sin(t)*r, 20 if i % 6 else 30, 17, 20 if i % 6 else 30, gold[1] if i % 6 else '9df5ff')
    for i in range(12):
        t = math.tau*i/12
        b.box(math.cos(t)*70, 66, 556+math.sin(t)*70, 44, 13, 44, gown[i % 3])
    b.end('dial', 'head', 0, 62, 556)
    for i in range(7):
        b.box(0, 44-i*17, 588+i*9, 13, 20, 24-i*2, '9df5ff' if i > 4 else gold[i % 3])
    b.end('gnomon', 'head', 0, 44, 588)
    for k, side in zip(sides, 'LR'):
        b.path([(k*112, 0, 424), (k*142, -14, 326)], [36, 42], gown)
        b.end(f'arm{side}', 'body', k*104, 0, 424)
        b.path([(k*144, -20, 318), (k*150, -66, 262)], [44, 52], gown)
        b.box(k*150, -72, 236, 104, 112, 20, gold[0])
        for i in range(4):
            b.box(k*150+(i-1.5)*21, -96, 204, 17, 30, 46, pick(ice))
        if k > 0:
            for i in range(17):
                w = 26-i
                b.box(150, -120-i*26, 206+i*3, w, 27, w, (ice[i % 3] if i > 3 else gold[0]) if i < 15 else '1d2a44')
            for i in range(8):
                b.box(150, -40+i*17, 210+i*8, 9, 18, 60-abs(i-3)*9, ['f3f8fa', 'c6d9ea'][i % 2])
        else:
            # An abacus the size of a door.
            for z in (96, 256):
                b.box(-150, -118, z, 212, 20, 18, '6b4a35')
            for x in (-248, -52):
                b.box(x, -118, 176, 18, 20, 176, '6b4a35')
            for i in range(6):
                b.box(-228+i*31, -118, 176, 5, 5, 146, gold[2])
                for j in range(5):
                    b.box(-228+i*31, -118, 112+j*22+(i*37 % 40), 25, 25, 18, ['9df5ff', 'f3f8fa', 'c8506a'][(i+j) % 3])
        b.end(f'hand{side}', f'arm{side}', k*142, -14, 322)
    names = []
    for i in range(4):
        t = math.tau*(i+.5)/4
        x, y = math.cos(t)*225, math.sin(t)*225
        for j in range(3):
            b.box(x, y, 300+j*34, 58-j*5, 58-j*5, 33, ice[(i+j) % 3])
        b.box(x, y, 334, 66, 66, 9, gold[0])
        b.end(f'tablet{i}', 'body', 0, 0, 330)
        names.append(f'tablet{i}')
    base = ghost(b, hem=('hem', 'rags'), drop=240, high=12, throw=60)

    def more(clip, t, hit):
        lift, press = max(0, -hit), max(0, hit)
        dead = ease(t, .1, .75) if clip == 'Death' else 0
        p = {'dial': {'turn': (0, (30*t if clip in ('Idle', 'Run') else 0)+90*hit, 0)}, 'gnomon': {'scale': (1, 1+.5*lift, 1)},
             'armR': {'turn': (-10-120*lift-40*press+4*wave(t, 1), 6, 0)}, 'handR': {'turn': (-16*lift+12*press, 0, 0)},
             'armL': {'turn': (-8-26*lift-52*press+4*wave(t, 1, .3), -6, 0)}, 'handL': {'turn': (0, 0, 0)}}
        for i, n in enumerate(names):
            p[n] = {'turn': (0, 0, (90*t if clip in ('Idle', 'Run') else 0)+90*hit), 'at': (0, 0, 22*wave(t, 1, i*.25)-210*dead), 'scale': 1+.25*lift}
        return p
    b.motion = None
    return finish(b, with_more(base, more))


def mother():
    """Mother of every kite that ever slipped its chain. She eats ballast to come down and drops it to go up."""
    b = Maker('KiteMother', 1., 20)
    patch = ['c94f45', 'f0e2c0', '3f6f8c', 'f2c14e', '8c4a6f', 'e58a4e']
    spar, bone = ['7a573a', '5b3f2a', '8f6a48'], ['f3ead4', 'dccfa8']
    h = 330
    g = 34
    for i in range(-6, 7):
        for j in range(-6, 10):
            v = abs(i)/6.6+abs(j)/(6.4 if j < 0 else 9.6)
            if v > 1:
                continue
            seam = i == 0 or j == 0
            b.box(i*g, j*g*.92, h-abs(i)*9-j*4, g+.6, g*.92+.6, 13, spar[(i+j) % 3] if seam else patch[((i+20)//3*2+(j+20)//3*5) % 6])
            if not seam and (i*7+j*3) % 11 == 0:
                b.box(i*g, j*g*.92, h-abs(i)*9-j*4+8, 5, 24, 5, 'fff6e0')
                b.box(i*g, j*g*.92, h-abs(i)*9-j*4+8, 24, 5, 5, 'fff6e0')
    for k in sides:
        b.box(k*70, -64, h+4, 74, 62, 11, 'fff3d8')
        b.box(k*70, -70, h+11, 44, 40, 9, 'e8a33c')
        b.box(k*70, -76, h+17, 22, 22, 9, '1d1719')
    b.end('body', None, 0, 0, h)
    for i in range(6):
        b.box(0, -200-i*18, h+14-i*i*2.2, 58-i*7, 20, 48-i*5, bone[i % 2] if i < 4 else '2b2327')
    for i in range(-4, 5):
        b.box(i*17, -176-(4-abs(i))*9, h+38, 13, 34, 13, patch[(i+4) % 6])
    b.end('head', 'body', 0, -176, h+6)
    for i in range(5):
        b.box(0, -190-i*17, h-24-i*8, 44-i*7, 18, 17, bone[1] if i < 4 else '2b2327')
    b.end('jaw', 'head', 0, -186, h-14)
    # The gut: a net of ballast stones she has swallowed.
    for i in range(9):
        t = i*2.4
        q = 17*math.sqrt(i)
        b.box(math.cos(t)*q, 10+math.sin(t)*q*1.2, h-66-rand(0, 44), 46, 46, 42, pick(['8f8a86', '7a7672', 'a39e98']))
    for i in range(10):
        t = math.tau*i/10
        b.box(math.cos(t)*62, 10+math.sin(t)*72, h-60, 7, 7, 96, spar[0])
    b.end('gut', 'body', 0, 10, h-20)
    for k, side in zip(sides, 'LR'):
        for i in range(6):
            deep = 230-i*20
            for j in range(4):
                b.box(k*(170+i*36), -58+i*17+(j-1.5)*deep/4, h-52-i*3, 36.6, deep/4+.6, 12, spar[1] if j == 1 else patch[(i//2+j*2+(k > 0)) % 6])
        b.box(k*262, -56, h-46, 240, 15, 17, spar[0])
        b.end(f'wing{side}', 'body', k*150, -20, h-46)
        for i in range(6):
            deep = 118-i*17
            b.box(k*(386+i*34), 44+i*21, h-70+i*2, 34.6, deep, 11, patch[(i+(k > 0)) % 6])
        b.box(k*440, 16, h-62, 130, 13, 13, spar[0])
        for i in range(5):
            b.box(k*(400+i*40), 96+i*17, h-96, 13, 7, 54, patch[(i*2) % 6])
        b.end(f'tip{side}', f'wing{side}', k*368, 0, h-66)
    names = []
    for c, x in enumerate((-90, 0, 90)):
        parent = 'body'
        for i in range(4):
            for j in range(3):
                y, z = 300+i*78+j*26-abs(x)*.6, h-44-i*36-j*12
                if j % 2:
                    b.box(x, y, z, 12, 32, 30, '6d747e')
                else:
                    b.box(x, y, z, 34, 32, 12, '8d949d')
            if i == 3:
                y, z = 300+4*78-abs(x)*.6, h-44-4*36
                if x:
                    b.box(x, y, z-24, 76, 70, 66, ['8f8a86', 'a39e98'][x > 0])
                    b.box(x, y, z-24, 82, 76, 13, '3b3f48')
                else:
                    b.box(0, y+10, z-20, 17, 17, 110, '3b3f48')
                    for q in sides:
                        b.box(q*30, y+10, z-64, 58, 17, 20, '3b3f48')
                        b.box(q*56, y+10, z-44, 20, 17, 36, '5d6470')
            name = f'chain{c}{i}'
            b.end(name, parent, x, 288+i*78-abs(x)*.6, h-40-i*36)
            parent = name
            names.append((name, c, i))
    fly = flyer(b, [('wingL', -1, 1, 0), ('wingR', 1, 1, 0), ('tipL', -1, 1.1, -.12), ('tipR', 1, 1.1, -.12)],
                flaps=(1, 1), sweep=17, high=34, dive=190, rest=52, roll=10, stoop=120, droop=5)

    def more(clip, t, hit):
        lift, press = max(0, -hit), max(0, hit)
        dead = ease(t, .1, .6) if clip == 'Death' else 0
        p = {n: {'turn': (((7 if i else -4)*(clip == 'Run')+5*wave(t, 1, -.14*i+c*.2)-9*lift+(24 if i else 10)*press)*(1-dead)+(6 if i == 0 else 3)*dead, 0, 9*wave(t, 1, .2*c-.16*i))} for n, c, i in names}
        p['jaw'] = {'turn': (4+3*wave(t, 1)+38*lift, 0, 0)}
        p['gut'] = {'turn': (5*wave(t, 1, .2), 5*wave(t, 1), 0), 'scale': (1, 1, 1-.55*dead)}
        return p
    return finish(b, with_more(fly, more))


def ray():
    """A monsoon with a mouth. Its rain has not touched the ground for years."""
    b = Maker('CloudRay', 1., 26)
    puff, storm, glow = ['f3f7fb', 'dfe8f1', 'ffffff'], ['5f6f94', '6f80a5', '4e5d80'], ['9df5ff', 'ffe36b']
    h = 350
    fluff = coat(puff, ['b9c8dc', 'a5b7d0'], storm, h-22, h+22)
    b.ball(0, 0, h, 128, fluff, 190, 66)
    b.ball(0, -130, h-6, 96, fluff, 90, 48)
    for x, y, r in ((-60, 50, 74), (54, 70, 70), (0, -30, 84), (-48, -96, 56), (52, -86, 58), (0, 130, 62)):
        b.ball(x, y, h+44, r, puff, r, r*.62)
    b.end('body', None, 0, 0, h)
    b.slab(0, -210, h-18, 150, 26, 22, ['1d2a44', '25344f'])
    for k in sides:
        for i in range(4):
            b.box(k*(88+i*4), -214-i*24, h-8-i*7, 34-i*5, 30, 26-i*3, storm[i % 3])
        b.box(k*62, -196, h+44, 52, 44, 26, '1d2a44')
        b.box(k*62, -204, h+53, 32, 36, 17, glow[0])
        b.box(k*62, -212, h+58, 13, 17, 13, 'ffffff')
    for i in range(7):
        b.box((i-3)*20, -222, h-18, 9, 9, 17, glow[0])
    b.end('head', 'body', 0, -170, h)
    chain = []
    for k, side in zip(sides, 'LR'):
        parent = 'body'
        for i, (x0, wide, deep, thick) in enumerate(((104, 150, 250, 42), (244, 150, 190, 32), (384, 150, 118, 22))):
            for j in range(3):
                x = x0+(j+.5)*wide/3
                d = deep-j*17
                b.ball(k*x, 14+i*36+j*10, h-4+i*7, wide/3*.95, fluff, d/2, thick)
                if (i+j) % 2 == 0:
                    b.ball(k*x, -30+i*40, h+16+i*6, 44-i*8, puff, 48-i*6, 28-i*5)
            # Lightning crawls out along each wing.
            for j in range(4):
                x = x0+(j+.5)*wide/4
                b.box(k*x, 34+i*40+(j % 2)*34, h+34+i*3-j, wide/4+9, 13, 24-i*3, glow[1])
                b.box(k*(x+wide/8), 51+i*40, h+34+i*3-j, 13, 44, 24-i*3, 'fff6c8')
            for j in range(2):
                b.ball(k*(x0+(j+.5)*wide/2), -deep*.36+i*36, h+13+i*5, wide/4, storm, 30-i*5, 26-i*5)
            b.end(f'wing{side}{i}', parent, k*x0, 10+i*30, h)
            parent = f'wing{side}{i}'
            chain.append((parent, k, i))
    # Rain hangs beneath in curtains that never land.
    rain = []
    for c in range(3):
        for i in range(17):
            x, y = (i-8)*24+rand(-5, 5), -96+c*96+rand(-22, 22)
            tall = rand(80, 170)-abs(i-8)*7
            b.box(x, y, h-66-tall/2, 7, 7, tall, ['7fb4dc', 'a5d0ee', '5f94c4'][i % 3])
        b.end(f'rain{c}', 'body', 0, -96+c*96, h-44)
        rain.append(f'rain{c}')
    for i, (x, z) in enumerate(((0, 0), (26, -34), (2, -60), (30, -98), (8, -132), (34, -176))):
        b.box(x-14, -8, h-60+z, 24, 15, 40, glow[1] if i % 2 else 'fff6c8')
    b.end('bolt', 'body', 0, 0, h-44)
    tail = []
    for i in range(5):
        b.ball(0, 210+i*74, h+4-i*3, 46-i*6, fluff, 52, 30-i*3)
        if i == 4:
            b.box(0, 524, h, 26, 60, 15, glow[1])
            for q in sides:
                b.box(q*26, 552, h, 40, 24, 13, glow[1])
        b.end(f'tail{i}', 'body' if i == 0 else f'tail{i-1}', 0, 178+i*74, h)
        tail.append(f'tail{i}')

    def animate(clip, t):
        hit = strike(t) if clip == 'Attack' else 0
        lift, press = max(0, -hit), max(0, hit)
        run = clip == 'Run'
        dead = ease(t, .05, .75) if clip == 'Death' else 0
        p = {'body': {'at': (0, (90*lift-210*press), 26*wave(t, 1)+90*lift-130*press-(h-78)*dead), 'turn': ((7 if run else 0)-13*lift+13*press, 4*wave(t, 1, .3)+8*dead, 0)},
             'head': {'turn': (-10*lift+10*press, 0, 6*wave(t, 1) if clip == 'Idle' else 0)}}
        for n, k, i in chain:
            p[n] = {'turn': (0, -k*(((13+5*i)*wave(t, 1, -.13*i)+16*lift-(9+6*i)*press)*(1-dead)-(7+3*i)*dead), 0)}
        for i, n in enumerate(rain):
            p[n] = {'turn': (10*(1 if run else .4)+5*wave(t, 1, i*.3)-16*press, 4*wave(t, 1, .2*i), 0), 'scale': (1, 1, max(.02, (1+.16*wave(t, 2, i*.33)+.3*press)*(1-dead)))}
        flash = max(0, press) if clip == 'Attack' else (1 if clip == 'Idle' and .46 < t < .53 else 0)
        p['bolt'] = {'scale': max(.02, flash*1.35)}
        for i, n in enumerate(tail):
            p[n] = {'turn': (5*wave(t, 1, -.14*i)-10*press*(i == 0), 0, 9*wave(t, 1, -.17*i))}
        if clip == 'Hit':
            u = shock(t)
            p['body'] = {'at': (0, 40*u, 16*u), 'turn': (-8*u, 7*u, 0)}
        return p
    return finish(b, animate)


def archivore():
    """It grazes on libraries. What it swallowed is shelved along its ribs, and tomorrow is heard in its horns."""
    b = Maker('Archivore', 1., 19)
    hide, belly = ['4a4a5f', '565670', '3f3f52'], ['8d86a0', '7d7690']
    books = ['8c3b45', '2f5f6a', 'c9a24a', '5f7a45', '6b3a6f', 'b5653a', '3f4f8a']
    brass = ['d9a441', 'f3c766', 'b57f2d']
    back = 330
    skin = b.coat(hide, hide, belly, back-70, back+60)
    b.path([(0, -150, back+10), (0, 0, back+26), (0, 160, back-8)], [104, 112, 88], skin)
    b.end('body', None, 0, 0, back)
    for k, side in zip(sides, 'LR'):
        for row in range(3):
            z = back-34+row*66
            x = k*(118+(row == 1)*10-(row == 2)*26)
            b.box(x, 0, z-33, 64, 330-row*30, 11, '6b4a35')
            y = -150+row*15
            while y < 146-row*15:
                w = rand(13, 26)
                tall = rand(38, 54)
                if random.random() < .9:
                    b.box(x+k*rand(0, 9), y+w/2, z-28+tall/2, 46, w-1, tall, pick(books))
                    b.box(x+k*24, y+w/2, z-28+tall*.62, 9, w-3, 6, brass[0])
                y += w
        for y in (-166, 0, 158):
            b.box(k*122, y, back+30, 74, 13, 214, '5b3f2d')
        b.end(f'shelf{side}', 'body', k*88, 0, back)
    for i in range(11):
        b.box(rand(-34, 34), -140+i*27, back+136+rand(0, 26), rand(44, 70), rand(34, 50), 17, pick(books))
        b.box(rand(-34, 34), -140+i*27, back+122, 60, 40, 11, 'f3ead4')
    b.end('stack', 'body', 0, 0, back+110)
    b.path([(0, -210, back+34), (0, -290, back+40)], [70, 62], skin)
    b.end('neck', 'body', 0, -180, back+20)
    b.ball(0, -350, back+40, 66, skin, 70, 58)
    b.path([(0, -400, back+26), (0, -540, back-26)], [44, 26], skin)
    for k in sides:
        b.box(k*50, -394, back+66, 22, 17, 26, 'ffd36a')
        b.box(k*53, -400, back+66, 11, 11, 14, '1d1719')
        # Gramophone ears.
        for j, r in enumerate((13, 17, 25, 37, 52)):
            for i in range(12):
                t = math.tau*i/12
                b.box(k*(56+j*26)+math.cos(t)*r*.35, -338-j*13+math.cos(t)*r*.4, back+88+j*13+math.sin(t)*r, r*.62+6, r*.5+7, r*.62+5, brass[(i+j) % 3])
        b.box(k*150, -376, back+136, 22, 22, 22, '1d1719')
    b.end('head', 'neck', 0, -296, back+40)
    b.path([(0, -400, back-12), (0, -530, back-52)], [28, 17], belly)
    b.end('jaw', 'head', 0, -390, back-2)
    # The tongue is a bookmark.
    for i in range(6):
        b.box(0, -540-i*30, back-44-i*5, 32, 31, 7, ['c8323c', 'dc4a50'][i % 2])
    for i in (-1, 0, 1):
        b.box(i*11, -722, back-74, 7, 24, 7, 'f3c766')
    b.end('tongue', 'head', 0, -520, back-38)
    tail = []
    for i in range(4):
        b.tube((0, 220+i*82, back-24-i*32), (0, 300+i*82, back-56-i*32), 56-i*11, skin, 45-i*11)
        for k in sides:
            b.box(k*(30-i*5), 260+i*82, back+8-i*32, 38, 66, 9, 'f3ead4' if i % 2 else 'e2d5b5')
        b.end(f'tail{i}', 'body' if i == 0 else f'tail{i-1}', 0, 206+i*82, back-18-i*32)
        tail.append(f'tail{i}')
    for pair, y in (('fore', -128), ('mid', 6), ('hind', 134)):
        for k, side in zip(sides, 'LR'):
            b.tube((k*86, y, back-40), (k*116, y, 168), 46, skin, 38)
            b.end(f'{pair}{side}', 'body', k*84, y, back-40)
            z = 158
            for i in range(5):
                b.box(k*118+rand(-5, 5), y+rand(-5, 5), z-15, 82-rand(0, 13), 82-rand(0, 13), 30, books[(i*2+(k > 0)) % 7])
                b.box(k*118, y, z-15, 72, 90-rand(0, 9), 17, 'f3ead4')
                z -= 31
            b.end(f'{pair}{side}Foot', f'{pair}{side}', k*116, y, 166)
    b.wide = 120
    walk = beast(b, pairs=('fore', 'mid', 'hind'), stride=17, bite=22, lunge=96, bound=13, side=84)

    def more(clip, t, hit):
        lift, press = max(0, -hit), max(0, hit)
        dead = ease(t, .1, .6) if clip == 'Death' else 0
        p = {n: {'turn': (4*wave(t, 1, -.1*i), 0, 10*wave(t, 1, -.16*i)*(1-dead))} for i, n in enumerate(tail)}
        p['neck'] = {'turn': (-16*lift+15*press+3*wave(t, 1, .1), 0, 7*wave(t, 1)*(clip == 'Idle'))}
        p['tongue'] = {'scale': (1, max(.03, 1.1*press+(.35*abs(wave(t, 1)) if clip == 'Idle' else 0)), 1), 'turn': (6, 0, 0)}
        p['stack'] = {'turn': (2*wave(t, 1, .3), 3*wave(t, 1), 0), 'at': (0, 0, 5*abs(wave(t, 1)) if clip == 'Run' else 0)}
        for side, k in zip('LR', sides):
            p[f'shelf{side}'] = {'turn': (0, k*(-3*abs(wave(t, 1)) if clip == 'Run' else 9*lift), 0)}
        return p
    return finish(b, with_more(walk, more))


def kiln():
    """They fired a whole coast in it once. The sea hardens its feet, for a while."""
    b = Maker('WalkingKiln', 1., 22)
    brick, soot = ['8f4a35', 'a75337', '7c4232', '96523b'], ['3a2e2e', '4a3a38', '2f2527']
    fire, iron = ['f4a036', 'ee5d26', 'ffc754'], ['3b3f48', '4a4f5a', '2f333b']
    basalt = ['3f3b44', '4d4852', '35313a']
    base = 210
    profile = [(0, 150), (40, 178), (84, 190), (128, 186), (172, 170), (216, 146), (260, 118), (304, 92), (348, 74), (392, 64), (436, 62)]
    for j, (z, r) in enumerate(profile[:6]):
        n = 20
        for i in range(n):
            t = math.tau*(i+.5*(j % 2))/n
            x, y = math.cos(t)*r, math.sin(t)*r
            if y < -r*.72 and j in (1, 2, 3, 4):
                continue
            crack = (i*5+j*3) % 17 == 0
            b.box(x, y, base+z, r*.36, r*.36, 45, pick(fire) if crack else pick(brick))
    b.box(0, 0, base-24, 270, 270, 30, iron[0])
    b.box(0, 0, base-44, 210, 210, 17, 'ee5d26')
    # The mouth.
    b.box(0, -100, base+100, 200, 70, 190, '2b1614')
    for i in range(30):
        b.box(rand(-84, 84), -144+rand(-9, 9), base+22+rand(0, 110)*(1-abs(rand(-78, 78))/160), 34, 30, 44, pick(fire))
    for i in range(9):
        t = math.pi*i/8
        b.box(math.cos(t)*112, -170, base+92+math.sin(t)*96, 44, 38, 40, pick(brick))
    for i in range(5):
        b.box((i-2)*40, -168, base+26, 17, 24, 44, iron[1])
        b.box((i-2)*40, -168, base+136-abs(i-2)*9, 17, 24, 38, iron[1])
    for k in sides:
        b.box(k*74, -152, base+216, 62, 52, 40, 'ffc754')
        b.box(k*74, -172, base+222, 28, 22, 26, 'fff6d8')
        b.box(k*80, -138, base+246, 88, 52, 20, iron[2])
    b.end('body', None, 0, 0, base+40)
    for j, (z, r) in enumerate(profile[5:]):
        n = 14
        for i in range(n):
            t = math.tau*(i+.5*(j % 2))/n
            b.box(math.cos(t)*r, math.sin(t)*r, base+z+8, r*.5, r*.5, 45, pick(brick if j < 4 else soot))
    b.end('stack', 'body', 0, 0, base+220)
    # Iron hoops held by the rivets you are meant to break.
    for z, r in ((20, 184), (150, 196), (236, 150)):
        for i in range(24):
            t = math.tau*i/24
            if math.sin(t) < -.7 and z == 150:
                continue
            b.box(math.cos(t)*r, math.sin(t)*r, base+z, 54, 54, 20, iron[i % 3])
            if i % 4 == 0:
                b.box(math.cos(t)*(r+24), math.sin(t)*(r+24), base+z, 26, 26, 26, 'f3c766')
    b.end('hoops', 'body', 0, 0, base+40)
    for i in range(15):
        t = i*2.4
        q = 15*math.sqrt(i)
        b.box(math.cos(t)*q, math.sin(t)*q, base+480+(15-i)*13, 50, 50, 74, pick(fire+['5a504a']) if i > 2 else 'fff0b8')
    b.end('smoke', 'stack', 0, 0, base+448)
    for pair, y in (('fore', -128), ('hind', 128)):
        for k, side in zip(sides, 'LR'):
            b.box(k*138, y, base-10, 96, 96, 74, iron[1])
            b.path([(k*150, y, base-6), (k*216, y*1.35, base+34)], [46, 40], basalt)
            b.box(k*220, y*1.38, base+40, 98, 98, 38, iron[0])
            b.box(k*220, y*1.38, base+64, 44, 44, 20, 'f3c766')
            b.end(f'{pair}{side}', 'body', k*130, y, base)
            b.path([(k*222, y*1.38, base+12), (k*234, y*1.42, 60)], [42, 52], lambda p: pick(fire) if random.random() < .13 else pick(basalt))
            b.box(k*236, y*1.43, 30, 138, 138, 60, pick(basalt))
            b.box(k*236, y*1.43, 9, 158, 158, 18, 'ee5d26')
            for i in range(4):
                a = math.pi/2*i+.78
                b.box(k*236+math.cos(a)*80, y*1.43+math.sin(a)*80, 20, 38, 38, 38, pick(basalt+fire))
            b.end(f'{pair}{side}Foot', f'{pair}{side}', k*222, y*1.38, base+24)
    feet = [('foreL', -1, 0), ('foreR', 1, .5), ('hindL', -1, .5), ('hindR', 1, 0)]

    def animate(clip, t):
        hit = strike(t) if clip == 'Attack' else 0
        lift, press = max(0, -hit), max(0, hit)
        run = clip == 'Run'
        dead = ease(t, .1, .7) if clip == 'Death' else 0
        p = {'body': {'at': (0, 60*lift-80*press, (13*abs(wave(t, 1)) if run else 4*wave(t, 1))+44*lift-36*press-128*dead), 'turn': (-11*lift+12*press+5*dead, (4*wave(t, 1) if run else 0)+7*dead, 0)}}
        for name, k, phase in feet:
            fore = name[0] == 'f'
            up = max(0, wave(t, 1, phase+.25)) if run else 0
            step = wave(t, 1, phase) if run else 0
            p[name] = {'turn': (step*13+(-40*lift+6*press if fore else 0), -k*(up*17+(16*lift if fore else 0)-24*dead), 0)}
            p[f'{name}Foot'] = {'turn': ((30*lift if fore else 0)-step*9, k*(up*13+(12*lift if fore else 0)-20*dead), 0)}
        heat = 1+.12*wave(t, 3)
        p['stack'] = {'turn': (4*wave(t, 1, .2)+9*press-6*lift, 3*wave(t, 1), 0), 'at': (0, 0, -40*dead)}
        p['hoops'] = {'scale': (1+.012*wave(t, 2)+.03*lift,)*3, 'at': (0, 0, -30*dead)}
        p['smoke'] = {'scale': (max(.02, heat*(1-dead)), max(.02, heat*(1-dead)), max(.02, (heat+.5*lift+.3*press)*(1-dead))), 'turn': (8*wave(t, 1)+(12 if run else 0), 7*wave(t, 1, .3), 0)}
        if clip == 'Hit':
            u = shock(t)
            p['body'] = {'at': (0, 26*u, -9*u), 'turn': (-5*u, 5*u, 0)}
        return p
    return finish(b, animate)


crew = [auditor(), mother(), ray(), archivore(), kiln()]
for b in crew:
    low, high = bounds(b, b.motion('Idle', 0))
    print('Titan', b.name, len(b.order), 'parts', tuple(round(v) for v in high-low), 'cm', sum(len(o.data.polygons)*2 for _, _, o in b.parts.values()), 'triangles')
if '--preview' in sys.argv:
    sheet(here/'WorldTitans.png', crew, columns=1, cell=400)
