"""Many-legged, winged and legless creatures of the wide world: blender -b --factory-startup -P Art/Monsters/swarm.py [-- --preview]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from rigs import *


def jointed(b, n, x, z, ys, out, tints, w=8, claw='1d1719', high=16, foot=2):
    """n pairs of bent legs that arch up and come down on a point."""
    for k, side in zip(sides, 'LR'):
        for i in range(n):
            y, fan = ys[i], (i-(n-1)/2)*8
            knee = (k*(x+out*.5), y+fan*.5, z+high)
            b.tube((k*x, y, z), knee, w*.6, tints)
            b.end(f'leg{side}{i}', 'body', k*x, y, z)
            b.tube(knee, (k*(x+out), y+fan, foot+6), w*.5, tints, w*.35)
            b.box(k*(x+out), y+fan, foot+3, w*.8, w*.8, 8, claw)
            b.end(f'shin{side}{i}', f'leg{side}{i}', *knee)


def beetle(name, s, shell, copper, queen=False):
    """Its antlers saw metal out of living trees."""
    b = Maker(name, s, 7)
    b.ball(0, 0, 38, 30, ['2f2724', '3b312d'], 40, 20)
    b.end('body', None, 0, 0, 38)
    b.ball(0, 14, 46, 38, lambda p: shell[2] if abs(p[0]) < 7*s else pick(shell[:2]), 46, 32)
    b.clay.cells = {c: v for c, v in b.clay.cells.items() if c[2] >= 5}
    for i in range(9 if queen else 6):
        a = rand(-26, 26)
        b.box(a, rand(-16, 44), 74-abs(a)*.35, 11, 11, 9, pick(copper))
    if queen:
        for i in range(5):
            b.box(0, -16+i*15, 82-abs(i-2)*3, 9, 10, 20-abs(i-2)*4, copper[i % 2])
    b.end('shell', 'body', 0, 40, 50)
    b.ball(0, -44, 38, 21, ['2f2724', '453934'], 15, 15)
    for k in sides:
        b.eye(k*12, -59, 44, 8, 'ffcf5a')
        for j in range(8 if queen else 6):
            x, y, z = k*(9+j*5.5), -56-j*8+max(0, j-4)*8, 46+j*5
            b.box(x, y, z, 10-j*.5, 12, 9, copper[j % len(copper)])
            if j in (2, 4, 6):
                b.box(x+k*2, y-9, z+5, 6, 14, 6, copper[1])
                b.box(x+k*2, y-9, z+13, 5, 5, 11, 'ffd9a0')
        b.box(k*7, -64, 28, 6, 11, 7, 'e9dcc0')
    b.end('head', 'body', 0, -34, 40)
    jointed(b, 3, 26, 32, (-24, 4, 30), 38, ['3b312d', '2f2724'], 9)
    b.back = 34*s
    return finish(b, with_more(bug(b, 3), lambda clip, t, hit: {'shell': {'turn': (0, 0, 0) if clip != 'Attack' else (26*max(0, -hit), 0, 0)}}))


def tick(name, s, husk, belly, brood=False):
    """A flat seed with legs, swollen when it has fed."""
    b = Maker(name, s, 6 if not brood else 7)
    r = 40 if brood else 30
    b.ball(0, 16, 36, r, lambda p: pick(husk[2:]) if int(abs(p[0])/(8*s)) % 2 else pick(husk[:2]), r*1.2, r*.72)
    b.ball(0, 18, 28, r*.86, belly, r, r*.6)
    if brood:
        for i in range(16):
            t = i*2.4
            q = 6*math.sqrt(i)
            b.box(math.cos(t)*q, 24+math.sin(t)*q, 66-q*.28, 12, 12, 13, pick(['f2e3b3', 'e8cf8a', 'fff3cf']))
    b.end('body', None, 0, 0, 32)
    f = 12 if brood else 0
    b.ball(0, -26-f, 30, 13+f*.3, ['4a2b22', '5b372b'], 12+f*.5, 10+f*.3)
    b.box(0, -44-f*1.6, 26, 6, 18, 6, 'c94f45')
    for k in sides:
        b.box(k*7, -42-f*1.6, 27, 4, 14, 5, '2b1a18')
        b.eye(k*8, -38-f*1.6, 36, 7, 'ff6a4a')
    b.end('head', 'body', 0, -18, 32)
    jointed(b, 4, 18, 28, (-18, -4, 10, 26), 30 if not brood else 42, ['6b4535', '5b372b'], 6, high=20)
    b.back = 26*s
    return finish(b, bug(b, 4))


def scorpion(name, s, salt, joint, king=False):
    """Crusted in salt. The tail comes over the top."""
    b = Maker(name, s, 7)
    skin = lambda p: pick(salt) if p[2] > 34*s or random.random() < .4 else pick(joint)
    b.ball(0, 0, 34, 27, skin, 44, 15)
    b.ball(0, -34, 35, 21, skin, 16, 12)
    for k in sides:
        b.eye(k*8, -50, 40, 7, '7fe9ff')
        b.box(k*5, -52, 30, 5, 8, 6, joint[0])
    for i in range(6):
        b.box(rand(-14, 14), -26+i*11, 50, 12, 9, 10+(12 if king else 0), pick(salt))
    b.end('body', None, 0, 0, 34)
    points = [(0, 40, 38), (0, 66, 54), (0, 76, 84), (0, 62, 112), (0, 34, 124)]
    names = ['tail', 'tail2', 'tail3', 'tail4']
    for i, n in enumerate(names):
        b.ball(*[(p+q)/2 for p, q in zip(points[i], points[i+1])], 13-i, skin, 15-i, 15-i)
        if i == 3:
            b.box(0, 30, 122, 15, 18, 15, joint[0])
            for j in range(4):
                b.box(0, 20-j*5, 118-j*9, 9-j*2, 9-j*2, 11, ['ff8a5a', 'ff6a4a', 'e84f3a', 'fff0d0'][j])
        b.end(n, 'body' if i == 0 else names[i-1], *points[i])
    for k, side in zip(sides, 'LR'):
        b.path([(k*20, -34, 32), (k*44, -52, 38)], [8, 9], skin)
        b.end(f'arm{side}', 'body', k*18, -32, 32)
        b.ball(k*46, -74, 38, 15 if not king else 19, skin, 19, 12)
        for j in range(3):
            b.box(k*(40-j), -94-j*9, 38, 8, 11, 12-j*3, salt[j % 3])
            b.box(k*(56-j*2), -94-j*9, 38, 8, 11, 12-j*3, joint[0])
        b.end(f'claw{side}', f'arm{side}', k*44, -54, 38)
    jointed(b, 4, 20, 30, (-20, -4, 12, 28), 36, joint, 7, high=14)
    b.back = 18*s
    walk = bug(b, 4, lunge=26)

    def more(clip, t, hit):
        lift, press = max(0, -hit), max(0, hit)
        limp = ease(t, .1, .6) if clip == 'Death' else 0
        p = {n: {'turn': ((-7*lift+(17 if i else 10)*press)*(1-limp)-20*limp+3*wave(t, 1, .1*i), 0, 3*wave(t, 1, .15*i))} for i, n in enumerate(names)}
        for side, k in zip('LR', sides):
            p[f'arm{side}'] = {'turn': (0, 0, k*(6*wave(t, 1)+18*lift-16*press))}
            p[f'claw{side}'] = {'turn': (-14*lift, 0, k*(5*wave(t, 2)+12*lift))}
        return p
    return finish(b, with_more(walk, more))


def stinger(name, s, body, band, wing, sting, queen=False, ember=False):
    """Bees whose bodies are mostly needle, and wasps with a coal for a tail."""
    b = Maker(name, s, 6)
    h = 118
    b.ball(0, -4, h, 18, ['f3dfae', 'e2c98c', 'fff0c8'] if not ember else body, 17, 17)
    if ember:
        for i in range(6):
            b.box(rand(-10, 10), rand(-12, 8), h+16, 7, 7, 7, pick(band))
    b.end('body', None, 0, 0, h)
    b.ball(0, -28, h+2, 14, body, 11, 13)
    for k in sides:
        b.box(k*11, -34, h+5, 9, 11, 14, '2b1a30' if not ember else '1d1719')
        b.box(k*12, -40, h+8, 5, 3, 6, 'ffffff' if not ember else 'ffc754')
        b.box(k*6, -40, h+18, 4, 12, 4, body[0])
        b.box(k*8, -47, h+22, 5, 5, 5, body[0])
        b.box(k*5, -39, h-8, 5, 8, 6, 'e9dcc0')
    if queen:
        for i in range(-2, 3):
            b.box(i*6, -24, h+19+(2-abs(i))*4, 5, 6, 14, 'f0b93e' if not ember else 'ff8a3a')
    b.end('head', 'body', 0, -18, h)
    striped = lambda p: pick(band) if int((p[1]/s+200)/10) % 2 else pick(body)
    b.ball(0, 34, h-8, 17 if not queen else 23, striped, 28 if not queen else 38, 16 if not queen else 21)
    n = 8 if not ember else 4
    for i in range(n):
        b.box(0, (60 if not queen else 68)+i*7, h-14-i*3, max(2.5, 9-i), 8, max(2.5, 9-i), sting[i % len(sting)])
    b.end('tail', 'body', 0, 12, h-3)
    for k, side in zip(sides, 'LR'):
        for j, (y, long, name2) in enumerate(((-6, 54, 'wing'), (8, 38, 'under'))):
            for i in range(5):
                q = (i+.5)/5
                b.box(k*(8+q*long), y+q*10+j*6, h+15, long/5+1, 20*math.sin(math.pi*(q*.8+.15))+4, 2.6, wing[i % 2])
            b.end(f'{name2}{side}', 'body', k*8, y, h+15)
        for i in range(3):
            b.box(k*13, -10+i*9, h-22, 4, 4, 18, band[0])
            b.box(k*15, -14+i*9, h-33, 4, 9, 4, band[0])
        b.end(f'feet{side}', 'body', k*9, 0, h-14)
    wings = [(f'{n}{side}', k, 1 if n == 'wing' else .8, .12*(n == 'under')) for n in ('wing', 'under') for side, k in zip('LR', sides)]
    fly = flyer(b, wings, flaps=(15, 7), sweep=46, high=8, dive=56, rest=20, stoop=22)
    return finish(b, with_more(fly, lambda clip, t, hit: {
        'tail': {'turn': (-16+5*wave(t, 2)+30*max(0, -hit)-96*max(0, hit), 0, 0)},
        **{f'feet{side}': {'turn': (12*wave(t, 2, .2)+(24 if clip == 'Run' else 0)-30*max(0, hit), 0, 0)} for side in 'LR'}}))


def moth(name, s, paper, inkling, eyespot, big=False):
    """Folded from printed sheets, down to the lettering."""
    b = Maker(name, s, 6)
    h = 112
    b.path([(0, -18, h+4), (0, 6, h), (0, 36, h-8)], [11, 12, 6], lambda p: pick(paper) if int(p[1]/(7*s)) % 2 else inkling[1])
    for i in range(7):
        b.box(rand(-9, 9), -20+rand(-3, 6), h+12, 8, 8, 9, 'ffffff')
    b.end('body', None, 0, 0, h)
    b.ball(0, -32, h+6, 11, paper, 9, 10)
    for k in sides:
        b.eye(k*7, -40, h+8, 8, eyespot[1], h=10)
        for i in range(5):
            b.box(k*(6+i*4), -38-i*4, h+17+i*5, 4, 4, 7, inkling[0])
            b.box(k*(10+i*4), -38-i*4, h+17+i*5, 9, 3, 3, paper[i % 3])
    b.end('head', 'body', 0, -24, h+4)
    for k, side in zip(sides, 'LR'):
        for which, y0, long, deep, sweep in (('wing', -16, 84, 54, -20), ('under', 14, 58, 44, 24)):
            steps = 7 if which == 'wing' else 5
            for i in range(steps):
                q = (i+.5)/steps
                d = deep*(.5+.5*math.sin(math.pi*min(1, q*.9+.2)))
                for j in range(3):
                    y = y0+q*sweep+(j-1)*d/3
                    edge = i == steps-1 or (j == 0 and which == 'wing')
                    b.box(k*(9+q*long), y, h+8+q*6, long/steps+.8, d/3+.8, 3, inkling[2] if edge else pick(paper))
                    if not edge:
                        # Rows of type that nobody can read.
                        for m in (-1, 1):
                            b.box(k*(9+q*long)+rand(-1, 1), y+m*d/12, h+9.9+q*6, long/steps*.7, 2.2, 1.4, inkling[0])
            q = .66
            b.box(k*(9+q*long), y0+q*sweep, h+11+q*6, 17, 17, 3, eyespot[0])
            b.box(k*(9+q*long), y0+q*sweep, h+12.6+q*6, 9, 9, 3, eyespot[1])
            b.end(f'{which}{side}', 'body', k*8, y0, h+8)
    wings = [(f'{n}{side}', k, 1 if n == 'wing' else .75, -.09*(n == 'under')) for n in ('wing', 'under') for side, k in zip('LR', sides)]
    return finish(b, flyer(b, wings, flaps=(3, 2), sweep=44, high=12, dive=50, rest=8, roll=14, stoop=30, droop=3))


def kite(name, s, cloth, frame, trim, matriarch=False):
    """Paper and bone, trailing the chain it slipped."""
    b = Maker(name, s, 7)
    h = 146
    g = 8
    for i in range(-5, 6):
        for j in range(-7, 8):
            v = abs(i)/5.5+abs(j-(-2 if j < 0 else 0))/(5.4 if j < 0 else 8)
            if v > 1:
                continue
            tint = frame[0] if i == 0 or j == -2 else cloth[(i > 0)^(j > -2)]
            b.box(i*g*1.25, j*g, h-abs(i)*2.2+j*-1.2, g*1.25+.5, g+.5, 4, tint)
    for k in sides:
        b.box(k*20, -30, h+5, 17, 17, 4, 'fff3d8')
        b.box(k*20, -33, h+7.5, 9, 9, 4, '1d1719')
    b.box(0, -52, h-3, 13, 17, 11, frame[1])
    b.box(0, -64, h-8, 8, 11, 11, '2b1f1f')
    if matriarch:
        for i in range(-3, 4):
            b.box(i*11, -40-(3-abs(i))*7, h+9, 7, 19, 7, trim[0])
    b.end('body', None, 0, -8, h)
    for k, side in zip(sides, 'LR'):
        for i in range(6):
            q = i/6
            b.box(k*(62+i*9), -18+i*8, h-8, 10, 34-i*4, 4, trim[i % 2] if i > 3 else cloth[i % 2])
        b.box(k*84, -2, h-5, 52, 5, 5, frame[0])
        b.end(f'wing{side}', 'body', k*56, -14, h-7)
    names = [f'chain{i}' for i in range(5)]
    for i, n in enumerate(names):
        for j in range(2):
            y, z = 56+i*24+j*12, h-14-i*17-j*8
            if j:
                b.box(0, y, z, 5, 13, 11, '7e848e')
            else:
                b.box(0, y, z, 13, 13, 5, '9aa1ab')
        if i < 4:
            b.box(0, 56+i*24, h-24-i*17, 21-i*2, 3, 13, trim[i % 2])
        else:
            for j, (dy, dz) in enumerate(((12, -10), (16, -22), (6, -32), (-7, -30), (-12, -18))):
                b.box(0, 164+dy-6, h-90+dz+10, 8, 11, 12, '5d6470' if j < 4 else 'dfe5ea')
        b.end(n, 'body' if i == 0 else names[i-1], 0, 50+i*24, h-10-i*17)
    fly = flyer(b, [(f'wing{side}', k, 1, 0) for side, k in zip('LR', sides)], flaps=(2, 2), sweep=20, high=14, dive=58, rest=10, roll=10, stoop=40, droop=4, tail=names)

    def more(clip, t, hit):
        # The chain whips under the frame and brings the hook round first.
        return {n: {'turn': ((12 if clip == 'Run' else 5)*wave(t, 1, -.15*i)-8*max(0, -hit)+(26 if i else 34)*max(0, hit), 0, 13*wave(t, 1, .1-.17*i))} for i, n in enumerate(names)}
    return finish(b, with_more(fly, more))


def bat(name, s, fur, skin, bell, elder=False):
    """Roosts in the clappers and rings when it squeaks."""
    b = Maker(name, s, 6)
    h = 126
    b.ball(0, 0, h, 17, fur, 15, 21)
    for i in range(12):
        t = math.tau*i/12
        for j, r in enumerate((11, 14, 19)):
            b.box(math.cos(t)*r, math.sin(t)*r, h-20-j*9, r*.6, r*.6, 9.6, bell[(i+j) % 3])
    b.box(0, 0, h-48, 11, 11, 12, '5a3b1c')
    b.end('body', None, 0, 0, h)
    b.ball(0, -10, h+27, 16, fur, 14, 14)
    b.box(0, -25, h+22, 13, 7, 9, skin[0])
    for k in sides:
        b.eye(k*8, -22, h+31, 8, 'ffe36b')
        b.box(k*13, -5, h+48, 12, 6, 24, fur[0])
        b.box(k*13, -8, h+46, 6, 3, 16, skin[1])
        b.box(k*4, -28, h+16, 4, 4, 8, 'fff6e0')
    b.end('head', 'body', 0, -6, h+16)
    for k, side in zip(sides, 'LR'):
        for i in range(5):
            b.box(k*(18+i*11), 2, h+8+i*3, 11.6, 4, 38-i*3, skin[i % 2])
            b.box(k*(18+i*11), 1, h+27+i*2, 12, 6, 6, fur[0])
            if i % 2:
                b.box(k*(18+i*11), 2, h-14+i*4, 5, 4, 12, skin[i % 2])
        b.end(f'wing{side}', 'body', k*13, 0, h+14)
        for i in range(4):
            b.box(k*(73+i*9), 4, h+20-i*6, 10, 4, 34-i*7, skin[(i+1) % 2])
            b.box(k*(73+i*9), 3, h+36-i*8, 10, 6, 6, fur[0])
        b.end(f'tip{side}', f'wing{side}', k*68, 0, h+24)
    wings = [(f'wing{side}', k, 1, 0) for side, k in zip('LR', sides)]+[(f'tip{side}', k, .8, -.14) for side, k in zip('LR', sides)]
    return finish(b, flyer(b, wings, flaps=(6, 4), sweep=38, high=9, dive=62, rest=14, roll=180, stoop=34, droop=-6))


def hawk(name, s, glass, back, beak, thief=False):
    """Every feather a mirror, so it hunts itself."""
    b = Maker(name, s, 7)
    h = 138
    b.path([(0, -22, h+4), (0, 8, h), (0, 34, h-6)], [15, 17, 9], coat(back, glass, glass, (h-4)*s, (h+8)*s))
    b.end('body', None, 0, 0, h)
    b.ball(0, -40, h+12, 15, back, 14, 14)
    for j, (y, z, w) in enumerate(((-56, 10, 11), (-64, 7, 9), (-69, 1, 6))):
        b.box(0, y, h+z, w, 10, 11-j*2, beak[j % 2])
    for k in sides:
        b.eye(k*9, -51, h+17, 7, 'ffe36b')
        b.box(k*10, -50, h+23, 9, 9, 4, back[0])
    if thief:
        # Yesterday's face, stolen from a court.
        b.box(0, -56, h+16, 30, 5, 34, 'fbf5ea')
        b.box(0, -59, h+6, 10, 3, 4, 'c8323c')
        for k in sides:
            b.box(k*8, -59, h+20, 8, 3, 4, '1d1719')
            b.box(k*8, -59, h+28, 6, 3, 3, 'c8323c')
        b.box(0, -58, h+35, 34, 7, 7, 'd9a441')
    b.end('head', 'body', 0, -28, h+8)
    for k, side in zip(sides, 'LR'):
        for i in range(5):
            b.box(k*(16+i*12), -8+i*1.5, h+8, 12.6, 25, 7, back[i % 2])
            for j in range(3):
                b.box(k*(16+i*12), 9+j*12, h+5-j, 11, 13, 3.4, glass[(i+j) % 4])
        b.end(f'wing{side}', 'body', k*12, 0, h+8)
        for i in range(5):
            b.box(k*(77+i*9), -4+i*7, h+7, 9, 18-i*2, 5, back[i % 2])
            b.box(k*(77+i*9), 18+i*8, h+4, 7, 34, 3, glass[i % 4])
        b.end(f'tip{side}', f'wing{side}', k*72, 0, h+8)
        for i in range(3):
            b.box(k*10+(i-1)*6, -6, h-28, 4, 12, 5, beak[0])
            b.box(k*10+(i-1)*6, -13, h-33, 4, 5, 9, '1d1719')
        b.box(k*10, 0, h-20, 7, 7, 16, beak[1])
        b.end(f'claw{side}', 'body', k*10, 2, h-10)
    for i in range(5):
        b.box((i-2)*10, 52+(2-abs(i-2))*5, h-8, 9.4, 38, 4, glass[i % 4])
    b.end('tail', 'body', 0, 32, h-6)
    wings = [(f'wing{side}', k, 1, 0) for side, k in zip('LR', sides)]+[(f'tip{side}', k, .7, -.13) for side, k in zip('LR', sides)]
    fly = flyer(b, wings, flaps=(3, 2), sweep=32, high=12, dive=76, rest=14, roll=12, stoop=52, droop=3, tail=('tail',))
    return finish(b, with_more(fly, lambda clip, t, hit: {f'claw{side}': {'turn': (30-30*max(0, -hit)-88*max(0, hit), 0, 0)} for side in 'LR'}))


def wader(name, s, coatc, belly, beak, leg, tall=70, long=30, stub=False, riders=False, brass=False, disc=False):
    """Birds that would rather walk. tall is the height of the legs, long the length of the bill."""
    b = Maker(name, s, 7)
    h = tall+22
    b.ball(0, 6, h, 24, b.coat(coatc, coatc, belly, h-6, h+4), 32, 22)
    for i in range(3):
        b.box(0, 36+i*8, h+8-i*2, 24-i*6, 14, 8, coatc[i % 3])
    if riders:
        for i in range(5):
            x, y = rand(-13, 13), -8+i*8
            b.box(x, y, h+23, 11, 12, 9, pick(['8a5a3a', 'a06b45', 'c9955c']))
            b.box(x, y-5, h+24, 5, 4, 4, 'ff6a4a')
    if brass:
        for i in range(7):
            b.box(rand(-16, 16), -10+i*6, h+21+rand(0, 5), 13, 13, 6, pick(['e0ab52', 'c98f3a', 'f3c766']))
    b.end('body', None, 0, 0, h)
    b.path([(0, -18, h+10), (0, -28, h+30)], [11, 10], coatc)
    b.ball(0, -34, h+40, 15, b.coat(coatc, belly, belly, h+30, h+46), 15, 14)
    for j in range(4):
        b.box(0, -50-j*long/4, h+38-j*j*.8, 13-j*2, long/4+1, 12-j*2, beak[j % 2])
    if disc:
        for i in range(8):
            t = math.tau*i/8
            b.box(math.cos(t)*9, -60-long*.3, h+34+math.sin(t)*9, 8, 5, 8, 'dfe5ea')
    for k in sides:
        b.eye(k*9, -46, h+45, 7, 'ffe36b' if not disc else '7fe9ff')
    if not stub:
        b.box(0, -20, h+54, 7, 22, 8, coatc[2])
    b.end('head', 'body', 0, -16, h+12)
    for k, side in zip(sides, 'LR'):
        for i in range(2 if stub else 4):
            b.box(k*(25+i), 4+i*11, h+2-i*2, 7, 14, 26-i*4 if not stub else 15, coatc[(i+1) % 3])
        b.end(f'wing{side}', 'body', k*23, -6, h+10)
        b.box(k*11, 2, h-22, 8, 9, 14, coatc[0])
        b.box(k*11, 4, tall*.55+2, 5, 5, tall*.45, leg[0])
        b.end(f'leg{side}', 'body', k*11, 4, h-16)
        b.box(k*11, 4, tall*.5, 8, 8, 8, leg[1])
        b.box(k*11, 4, tall*.27, 5, 5, tall*.42, leg[0])
        for j in (-1, 0, 1):
            b.box(k*11+j*6, -4, 2.5, 5, 18, 5, leg[1])
        b.end(f'shin{side}', f'leg{side}', k*11, 4, tall*.5)

    def animate(clip, t):
        hit = strike(t) if clip == 'Attack' else 0
        lift, press = max(0, -hit), max(0, hit)
        run = clip == 'Run'
        p = {'body': {'at': (0, (12*lift-26*press)*s, (5*abs(wave(t, 1)) if run else 1.3*wave(t, 1))*s), 'turn': (6*run-12*lift+20*press, 4*wave(t, 1) if run else 0, 0)},
             'head': {'turn': (-30*lift+46*press+(9*wave(t, 2) if run else 0), 0, 14*wave(t, 1) if clip == 'Idle' else 0)}}
        for side, k in zip('LR', sides):
            step = wave(t, 1, 0 if k > 0 else .5) if run else 0
            p[f'leg{side}'] = {'turn': (step*36, 0, 0)}
            p[f'shin{side}'] = {'turn': (max(0, wave(t, 1, .25 if k > 0 else .75))*52 if run else 0, 0, 0)}
            p[f'wing{side}'] = {'turn': (0, -k*(3+3*wave(t, 1)+58*lift+34*press+(10*abs(wave(t, 2)) if run else 0)), 0)}
        if clip == 'Hit':
            u = shock(t)
            p['body'] = {'at': (0, 14*s*u, 0), 'turn': (-16*u, 8*u, 0)}
            for side, k in zip('LR', sides):
                p[f'wing{side}'] = {'turn': (0, -k*70*u, 0)}
        if clip == 'Death':
            u = ease(t, .08, .6)
            p['body'] = {'at': (18*s*u, 0, -(h-24)*s*u+6*s*math.sin(math.pi*ease(t, .6, .84))), 'turn': (0, 92*u, 0)}
            p['head'] = {'turn': (38*u, 0, 16*u)}
            for side, k in zip('LR', sides):
                p[f'leg{side}'] = {'turn': (24*u*k, 0, 0)}
                p[f'wing{side}'] = {'turn': (0, -k*30*u, 0)}
        return p
    return finish(b, animate)


def skate(name, s, back, belly, spots, old=False):
    """Swims through dry sand with no eyes at all, only ears."""
    b = Maker(name, s, 7)
    h = 26
    hide = lambda p: pick(spots) if random.random() < .1 else coat(back, back, belly, 16*s, 22*s)(p)
    b.ball(0, -4, h, 28, hide, 44, 13)
    b.ball(0, -34, h, 17, hide, 24, 10)
    for i in range(7):
        b.box(0, -26+i*12, h+13, 7, 9, 9+(i % 2)*5+(8 if old else 0), spots[0])
    for k in sides:
        # Ears like shells, cupped forward for the slosh of water.
        b.box(k*13, -32, h+15, 15, 7, 15, belly[0])
        b.box(k*13, -36, h+15, 9, 3, 9, 'c98a7a')
        for j in range(3):
            b.box(k*(4+j*5), -56+j*3, h-3, 3, 16, 3, back[2])
    b.box(0, -52, h-5, 25, 6, 5, '7a4a40')
    b.end('body', None, 0, 0, h)
    for k, side in zip(sides, 'LR'):
        for i in range(4):
            b.box(k*(27+i*8), -4+i*3, h-1, 9, 74-i*13, 12-i*1.6, pick(back))
            b.box(k*(27+i*8), -4+i*3, h-7+i*.8, 9, 70-i*13, 3, belly[0])
        b.end(f'wing{side}', 'body', k*22, 0, h)
        for i in range(4):
            b.box(k*(59+i*8), 7+i*4, h-1, 9, 36-i*8, 7-i, back[i % 3])
        if old:
            b.box(k*62, -10, h, 12, 10, 12, 'f3c766')
        b.end(f'tip{side}', f'wing{side}', k*54, 6, h)
    names = ['tail', 'tail2', 'tail3']
    for i, n in enumerate(names):
        b.box(0, 54+i*26, h-i*2, 11-i*3, 28, 9-i*2, back[i % 3])
        if i == 2:
            b.box(0, 118, h+4, 4, 22, 13, spots[0])
        b.end(n, 'body' if i == 0 else names[i-1], 0, 40+i*26, h)

    def animate(clip, t):
        hit = strike(t) if clip == 'Attack' else 0
        lift, press = max(0, -hit), max(0, hit)
        run = clip == 'Run'
        dead = ease(t, .1, .6) if clip == 'Death' else 0
        deep = (30 if run else 16)*(1-dead)
        turns = 2 if run else 1
        p = {'body': {'at': (0, (24*lift-66*press)*s, ((3 if run else 2)*wave(t, turns)-9*lift+44*math.sin(math.pi*ease(t, .3, .7))*(clip == 'Attack'))*s), 'turn': (16*lift-12*press, 5*wave(t, 1) if run else 0, 0)}}
        for side, k in zip('LR', sides):
            p[f'wing{side}'] = {'turn': (0, -k*(deep*.5*wave(t, turns)+6+24*lift-10*press-16*dead), 0)}
            p[f'tip{side}'] = {'turn': (0, -k*(deep*wave(t, turns, -.2)+20*lift-30*dead), 0)}
        for i, n in enumerate(names):
            p[n] = {'turn': (-24*press, 0, (18 if run else 9)*wave(t, turns, -.16*(i+1))*(1-dead))}
        if clip == 'Hit':
            u = shock(t)
            p['body'] = {'at': (0, 15*s*u, 9*s*u), 'turn': (-14*u, 12*u, 0)}
        if clip == 'Death':
            p['body'] = {'at': (0, 0, 60*s*math.sin(math.pi*dead)-6*s*dead), 'turn': (0, 180*dead, 0)}
        return p
    return finish(b, animate)


def eel(name, s, hide, belly, fin, lock=False, slag=False, legs=0):
    """A long body hung from its head. Legs make it a centipede."""
    b = Maker(name, s, 7)
    h = 40 if not slag else 30
    skin = b.coat(hide, hide, belly, h-9, h+7)
    n = 7
    zs = [h]*(n+1)
    b.ball(0, -30, h+8, 20, skin, 27, 16)
    for k in sides:
        b.eye(k*12, -48, h+17, 9, fin[1])
        b.box(k*8, -52, h, 4, 5, 9, 'fff6e0')
        if slag:
            for j in range(3):
                b.box(k*(16-j*2), -58-j*9, h, 8, 11, 8-j, 'ffb347' if j == 2 else hide[2])
        else:
            for j in range(4):
                b.box(k*(20+j*5), -22+j*4, h+13+j*4, 7, 13, 5, fin[j % 2])
    if lock:
        for i in range(12):
            t = math.tau*i/12
            b.box(math.cos(t)*24, -8, h+8+math.sin(t)*20, 12, 13, 12, ['b57f2d', 'd9a441', '7a5a2a'][i % 3])
        b.box(0, -40, h+31, 15, 15, 11, 'd9a441')
        b.box(0, -47, h+32, 5, 4, 7, '2b1a18')
    b.end('head', None, 0, -6, h+6)
    b.slab(0, -36, h-7, 26, 34, 9, belly)
    b.end('jaw', 'head', 0, -18, h-3)
    chain = ['head']
    for i in range(n-1):
        r = 18-i*1.6 if not slag else 19-i*.9
        y = 4+i*25
        b.tube((0, y, h), (0, y+22, h), r, skin, r-1.4)
        if slag:
            b.box(0, y+11, h+r*.86, r*1.9, 21, 9, pick(hide))
            b.box(0, y+11, h+r*.86+4, r, 11, 6, pick(fin))
            for k in sides:
                b.box(k*r*.8, y+23, h, 7, 6, 15, pick(fin))
        else:
            for j in range(2):
                b.box(0, y+6+j*12, h+r+6-(i > 4)*4, 4, 13, 17-i*1.6, fin[(i+j) % 2])
        if i == n-2:
            b.box(0, y+32, h, 5, 24, 28 if not slag else 8, fin[0])
        name2 = f'seg{i}'
        b.end(name2, chain[-1], 0, y-2, h)
        chain.append(name2)
        if legs and i < n-2:
            for k, side in zip(sides, 'LR'):
                b.box(k*(r+7), y+10, h-2, 16, 6, 6, hide[2])
                b.box(k*(r+14), y+10, h-14, 6, 6, 22, fin[0])
                b.end(f'foot{side}{i}', name2, k*(r-2), y+10, h)
    base = serpent(b, chain, bend=24 if not slag else 17, lunge=64, rear=30, cycles=1., rest=22*s)

    def more(clip, t, hit):
        p = {}
        dead = ease(t, .1, .6) if clip == 'Death' else 0
        if legs:
            for i in range(n-2):
                for side, k in zip('LR', sides):
                    beat = wave(t, 2, -.2*i+(k > 0)*.5) if clip == 'Run' else .1*wave(t, 1, .2*i)
                    p[f'foot{side}{i}'] = {'turn': (0, -k*(max(0, beat)*20+34*dead), 28*k*beat)}
        return p
    return finish(b, with_more(base, more))


def shellback(name, s, shell, band, legs_, crystals):
    """The west's kiln crab, wearing whatever its own shore had to offer."""
    b = crab(name, s, shell, band, legs_)
    parent, pivot, old = b.parts['shell']
    bpy.data.objects.remove(old)
    for k, (r, z) in enumerate(((44, 58), (47, 72), (42, 86), (32, 99), (19, 110))):
        ring(0, 12*s, z*s, r*.66*s, 16*s, shell, 10, r*.66*s)
    for i in range(crystals[1]):
        t = i*2.4+.5
        q = 7*math.sqrt(i)+4
        x, y, z = math.cos(t)*q, 12+math.sin(t)*q, 112-q*.7
        tall = rand(20, 40)-q*.2
        for j in range(3):
            w = (15-j*4)
            box((x*(1+j*.13))*s, (12+(y-12)*(1+j*.13))*s, (z+j*tall*.42)*s, w*s, w*s, tall*.46*s, crystals[0][(i+j) % len(crystals[0])])
    b.parts['shell'] = (parent, pivot, None)
    verts[:] = [tuple(Vector(v)-pivot) for v in verts]
    b.parts['shell'] = (parent, pivot, mesh(f'{name}.shell'))
    save(b.parts['shell'][2], folder)
    b.s = s
    b.motion = b.animate
    return b


coral = ['e8717a', 'f2938a', 'd95a72', 'ffb7a0', 'f3dfc0']
prism = ['c8f0ff', 'f7c8ec', 'fff2b8', 'ffffff', 'b7f5d8']
flock = [
    beetle('AntlerBeetle', 1., ['9a3f2f', 'b04c38', '6d2c22'], ['d98a4a', 'b97743', 'f0ad6a']),
    beetle('BeetleQueen', 1.7, ['3f7a5f', '4f9070', '2c5a45'], ['e8a052', 'c98338', 'ffc67d'], True),
    tick('SeedTick', .95, ['c9a26b', 'b98f58', '6b4a30', '7a573a'], ['e8d9b5', 'd8c69c']),
    tick('BroodTick', 1.7, ['d9b36a', 'c79d52', '8a4a32', '9c573c'], ['f0dfb8', 'e2cc9c'], True),
    scorpion('SaltScorpion', 1., ['f1ede4', 'ffffff', 'dcd8d2'], ['b4775f', 'a0654f', '8c5543']),
    scorpion('SaltKing', 1.7, ['f7e3da', 'ffffff', 'eccfc6'], ['8c4a5f', '7a3d50', '9c5870'], True),
    stinger('NeedleBee', 1., ['f2b53a', 'ffc857', 'dc9c28'], ['3a2620', '4a332b'], ['dff4ff', 'c6e6f5'], ['dfe5ea', 'b9c2cc']),
    stinger('NeedleQueen', 1.75, ['f7d06a', 'ffe08f', 'e2b74a'], ['5b2b4a', '6d3a5b'], ['ffe9c8', 'f7d59f'], ['f4f8ff', 'c9d3de'], queen=True),
    stinger('AshWasp', 1., ['4a4448', '5a5358', '39343a'], ['ff8a3a', 'f4622d'], ['8d8a8c', '757276'], ['ffd36a', 'ff8a3a'], ember=True),
    stinger('AshQueen', 1.8, ['2f2a30', '3d373e', '241f26'], ['ffb03a', 'ff6a2d'], ['b0564a', '8f3f38'], ['fff0b8', 'ff9a3a'], queen=True, ember=True),
    moth('PaperMoth', 1., ['f3ead4', 'e8dcc0', 'fbf5e6'], ['3a3340', '8a7f8f', 'c9b48a'], ['c8323c', 'ffd36a']),
    moth('PowderMoth', 1.65, ['a9cdf0', 'c2def7', '93bbe4'], ['3d4f7a', '7d93c0', '5f7fb8'], ['fff3c4', '3a5fa0'], True),
    kite('ChainKite', 1., ['c94f45', 'f0e2c0'], ['7a573a', '5b3f2a'], ['f2c14e', '3f7f8c']),
    kite('KiteMatriarch', 1.55, ['3f6f8c', 'f3c766'], ['4a3425', '35251a'], ['c94f45', 'fff3d8'], True),
    bat('Bellbat', .95, ['6d5a72', '7c6882', '5c4b61'], ['a8677a', 'b97a8a'], ['c98f3a', 'e0ab52', 'a9742b']),
    bat('OldClapper', 1.7, ['4a4450', '5a535f', '3b3641'], ['7a4a6a', '8c5a7a'], ['7f9a86', '96b09b', '6a8572'], True),
    hawk('MirrorHawk', 1., ['e6f3fa', 'b9d6e8', 'ffffff', '93b8d4'], ['8a6242', '9c7250', '75512f'], ['f2b53a', 'd9922a']),
    hawk('MaskThief', 1.6, ['f7e3b0', 'e2c078', 'fff5d8', 'c79d52'], ['5b2f3a', '6d3b47', '4a242e'], ['2b2a30', '4a4850'], True),
    wader('Plover', 1., ['b98f58', 'c9a26b', 'a67c48'], ['fff6e0', 'f0e4c6'], ['3a2a26', '4a3830'], ['e8a052', 'd98a3a'], 92, 26, riders=True),
    wader('SaltGull', 1., ['e8ecee', 'f7f9fa', 'cfd6da'], ['ffffff', 'f2f5f6'], ['f2b53a', 'd9922a'], ['f0a04a', 'dc8a34'], 40, 26, stub=True),
    wader('BrassGull', 1.75, ['b9c2c8', 'cbd3d8', '9fa9b0'], ['f2f5f6', 'ffffff'], ['e0ab52', 'c98f3a'], ['c98f3a', 'a9742b'], 42, 34, stub=True, brass=True),
    wader('IronGull', 1.05, ['59626e', '6a7480', '49515c'], ['e2e6ea', 'cfd5da'], ['2f333b', '4a4f5a'], ['8a5a4a', '6f4539'], 46, 44),
    wader('BlankGull', 1.7, ['dfe3e6', 'eef1f3', 'c9cfd4'], ['ffffff', 'f7f8f9'], ['3b3f48', '5d6470'], ['5d6470', '3b3f48'], 48, 46, disc=True),
    skate('SandSkate', 1., ['d9b27a', 'c9a068', 'e6c48f'], ['f7e9cc', 'ecd9b4'], ['8a5f3c', 'f7e9cc']),
    skate('OldSlosher', 1.8, ['a8765a', '96664c', 'ba886b'], ['ecd2b4', 'dfc19e'], ['5b3a2c', 'f0c8a0'], True),
    eel('InkEel', 1., ['2a2f55', '343a66', '222646'], ['8f9ac9', 'a5afd9'], ['4fd6e0', '9df5f0']),
    eel('LockEel', 1.6, ['2f5f58', '3a7068', '264d48'], ['c9d8b0', 'b8c99c'], ['e0693a', 'ffb04a'], lock=True),
    eel('SlagCrawler', 1., ['35292b', '42343a', '2a2023'], ['ee5d26', 'ffb347'], ['ff7a2d', 'ffc754'], slag=True, legs=1),
    eel('SlagMother', 1.7, ['4a3a52', '574560', '3a2d42'], ['ff6a4a', 'ffc754'], ['ff9a3a', 'fff0a8'], slag=True, legs=1),
    shellback('CoralCrab', 1.05, ['5f8fa8', '6fa0b8', '527f97'], 'f3dfc0', ['c9563f', 'de6a50', 'b04735'], (coral, 11)),
    shellback('PrismCrab', 1., ['7f7a9a', '8d88aa', '6d6888'], 'c8f0ff', ['4f6f94', '6285ab', '41597a'], (prism, 12)),
    shellback('Reefback', 1.8, ['3f7a6d', '4c8d7e', '34675c'], 'ffe08f', ['8a4a6f', 'a05a83', '743c5c'], (coral+prism, 22)),
]
print('Swarm:', *(f'{b.name} {len(b.order)}' for b in flock))
if '--preview' in sys.argv:
    half = len(flock)//2
    sheet(here/'WorldSwarm.png', flock[:half])
    sheet(here/'WorldShore.png', flock[half:])
