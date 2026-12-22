"""Things that were made, planted or left behind: blender -b --factory-startup -P Art/Monsters/spirits.py [-- --preview]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from rigs import *

iron = ['3b3f48', '4a4f5a', '2f333b']
paperish = ['f3ead4', 'e8dcc0', 'fbf5e6']


def robe(b, top, low, rx, ry, tints, trim=None, n=6, flare=1.5):
    """A hanging gown in courses, wider below."""
    for i in range(n):
        q = (i+.5)/n
        r = 1+(flare-1)*q
        for j in range(12):
            t = math.tau*(j+.5*(i % 2))/12
            b.box(math.cos(t)*rx*r, math.sin(t)*ry*r, top-(top-low)*q, rx*r*.62, ry*r*.62, (top-low)/n+1, trim if trim and i == n-1 else pick(tints))


def wraith(name, s, cloth, trim, glow, post=False):
    """An auditor who kept the books past the end. Its ledger is chained on."""
    b = Maker(name, s, 7)
    robe(b, 150, 78, 17, 13, cloth, None, 6, 1.35)
    for k in sides:
        b.box(k*22, 0, 148, 18, 24, 13, cloth[0])
        b.box(k*9, -19, 122, 5, 5, 52, trim)
    b.box(0, -21, 138, 13, 5, 13, glow[0])
    b.box(0, 18, 128, 26, 12, 40, '6d4a30' if post else cloth[2])
    if post:
        # The strap and bag of the last delivery.
        for i in range(7):
            b.box(-24+i*8, -23, 146-i*9, 11, 5, 11, '6d4a30')
        b.box(33, 4, 88, 17, 32, 30, '7d5535')
        b.box(33, 2, 104, 20, 35, 9, '9c6c44')
        for i in range(4):
            b.box(30+i*3, -10+i*8, 112, 4, 15, 14, pick(paperish))
    b.end('body', None, 0, 0, 120)
    robe(b, 80, 34, 23, 17, cloth, trim, 4, 1.3)
    b.end('hem', 'body', 0, 0, 82)
    for i in range(8):
        t = math.tau*i/8
        b.box(math.cos(t)*25, math.sin(t)*19, 22-(i % 3)*6, 13, 13, 24, cloth[i % 3])
    b.end('rags', 'hem', 0, 0, 36)
    b.ball(0, 2, 178, 22, cloth, 21, 24)
    b.slab(0, -14, 174, 27, 13, 27, ['120f18', '1b1723'])
    for k in sides:
        b.box(k*7, -23, 178, 7, 4, 9, glow[1])
        b.box(k*7, -25, 180, 3, 3, 4, 'ffffff')
    if post:
        b.box(0, -2, 200, 52, 50, 6, trim)
        b.box(0, 2, 209, 42, 40, 14, '8c3b32')
        b.box(0, -21, 208, 15, 5, 13, 'f0b93e')
        b.box(0, -25, 200, 42, 12, 4, '2b2327')
    else:
        b.box(0, 10, 200, 19, 22, 13, cloth[2])
        b.box(0, 20, 192, 13, 17, 11, cloth[1])
    b.end('head', 'body', 0, 0, 158)
    for k, side in zip(sides, 'LR'):
        b.path([(k*24, 0, 148), (k*33, -10, 118)], [9, 12], cloth)
        b.box(k*34, -14, 108, 23, 23, 9, trim)
        for i in range(3):
            b.box(k*34+(i-1)*6, -20, 95, 4, 5, 19, 'cfd6c8')
        if k < 0:
            b.box(-36, -40, 104, 44, 34, 9, '6b2f3a' if not post else '3f5f7a')
            b.box(-36, -40, 110, 39, 30, 6, 'fbf5e6')
            b.box(-36, -40, 113.4, 3, 30, 1.6, '8a7f8f')
            for i in range(4):
                for q in (-1, 1):
                    b.box(-36+q*10, -50+i*7, 113.6, 13, 2, 1.4, '5a5068')
        else:
            for i in range(7):
                b.box(36, -26-i*6, 92+i*7, 5, 6, 9, glow[0] if i > 4 else 'f3ead4')
        b.end(f'arm{side}', 'body', k*22, 0, 148)
    return finish(b, ghost(b, hem=('hem', 'rags'), drop=60))


def folio(name, s, cover, leaf, glow):
    """An open book that flies on its own pages and reads you aloud."""
    b = Maker(name, s, 6)
    h = 112
    b.box(0, 0, h, 11, 62, 13, cover[2])
    for i in range(5):
        b.box(0, -24+i*12, h+3, 14, 4, 13, 'd9a441')
    b.box(0, -34, h+4, 13, 7, 13, glow)
    b.box(0, -38, h+5, 6, 3, 6, '1d1719')
    b.box(0, 40, h-10, 7, 4, 34, 'c94f45')
    b.end('body', None, 0, 0, h)
    for k, side in zip(sides, 'LR'):
        for j in range(3):
            b.box(k*(12+j*16), 0, h-3, 16.4, 72, 5, cover[j % 2])
        b.box(k*47, -32, h-3, 9, 10, 8, 'd9a441')
        b.box(k*47, 32, h-3, 9, 10, 8, 'd9a441')
        b.box(k*27, -10, h-6.5, 17, 17, 3, 'd9a441')
        b.end(f'wing{side}', 'body', k*4, 0, h)
        for j in range(3):
            b.box(k*(10+j*13), 0, h+3+(1-abs(j-1))*2, 13.2, 64, 6, leaf[j % 3])
        for i in range(6):
            b.box(k*23, -24+i*9, h+8.4, 26, 2.2, 1.4, '6b6078')
        b.end(f'page{side}', 'body', k*4, 0, h+3)
        for i in range(4):
            b.box(k*(12+i*9), (i % 2)*3, h+13+i*2, 9.4, 58-i*3, 2.4, leaf[(i+1) % 3])
        b.end(f'leaf{side}', 'body', k*4, 0, h+9)
    wings = [(f'{n}{side}', k, q, ph) for n, q, ph in (('wing', 1, 0), ('page', .9, -.07), ('leaf', 1.25, -.16)) for side, k in zip('LR', sides)]
    return finish(b, flyer(b, wings, flaps=(4, 3), sweep=36, high=10, dive=60, rest=8, roll=0, stoop=36, droop=4))


def mask(name, s, face, silk, trim, judge=False):
    """A lacquer mask with nobody behind it, wearing what the wearer left."""
    b = Maker(name, s, 7)
    robe(b, 138, 70, 18, 12, silk, trim, 6, 1.45)
    b.box(0, -18, 112, 40, 5, 13, trim)
    b.box(0, -21, 112, 17, 5, 19, face[1])
    for k in sides:
        b.box(k*20, 0, 138, 24, 26, 11, silk[0])
        b.box(k*8, -17, 130, 7, 4, 22, trim)
    b.end('body', None, 0, 0, 112)
    for i in range(4):
        for j in range(8):
            t = math.tau*(j+i*.5)/8
            r = 27-i*4
            b.box(math.cos(t)*r, math.sin(t)*r*.7, 60-i*13, 13-i*1.5, 13-i*1.5, 14, silk[(i+j) % 3])
    b.end('hem', 'body', 0, 0, 70)
    # A shield of lacquer, slightly domed.
    for i in range(-3, 4):
        for j in range(-4, 5):
            if (i/3.6)**2+(j/4.7)**2 > 1 or (j < -2 and abs(i) > 1):
                continue
            b.box(i*7.4, -16+abs(i)*2.4+abs(j)*.8, 176+j*7.4, 7.6, 8, 7.6, face[0] if (i+j) % 5 else face[2])
    for k in sides:
        b.box(k*9, -20, 181, 11, 5, 5, '1d1719')
        b.box(k*9, -22, 181, 5, 3, 3, 'ffe36b')
        b.box(k*9, -20, 191, 10, 4, 3.6, trim)
        b.box(k*15, -18, 170, 7, 4, 6, face[1])
        b.box(k*24, -8, 200, 9, 9, 25, trim)
        b.box(k*28, -8, 217, 8, 8, 15, 'f3c766')
    b.box(0, -23, 173, 6, 7, 11, face[0])
    b.box(0, -20, 157, 16, 5, 7, '1d1719')
    b.box(0, -21, 154, 11, 5, 3, 'fff6e0')
    if judge:
        for k in sides:
            for j in range(5):
                b.box(k*(30+j*7), -6, 206+j*8-(j > 2)*6, 11-j, 9, 13, 'f3c766')
        b.box(0, -8, 218, 42, 26, 15, '2b2327')
        b.box(0, -8, 232, 23, 22, 17, '2b2327')
        b.box(0, -23, 219, 13, 4, 11, 'f3c766')
        for i in range(4):
            b.box(0, -20-i, 143-i*8, 17-i*4, 7, 9, 'f7f4ee')
    for i in range(5):
        b.box((i-2)*8, 8, 178-abs(i-2)*4, 7, 9, 52, ['2b2327', '3a3038'][i % 2])
    b.end('head', 'body', 0, 0, 152)
    for k, side in zip(sides, 'LR'):
        for i in range(3):
            b.box(k*(30+i*7), -4-i*3, 132-i*13, 20, 24+i*4, 15, silk[i % 3])
        b.box(k*46, -11, 95, 19, 34, 5, trim)
        b.box(k*47, -14, 88, 11, 11, 13, face[1])
        if k > 0:
            # An iron fan.
            for i in range(5):
                a = math.radians(-50+i*25)
                for j in range(3):
                    b.box(47+math.sin(a)*(10+j*11), -20-math.cos(a)*(10+j*11), 84, 10, 11, 3, trim if j == 2 else face[0])
        b.end(f'arm{side}', 'body', k*22, 0, 136)
    if judge:
        for i, (x, z) in enumerate(((-62, 190), (62, 190), (-78, 140), (78, 140))):
            for u in (-1, 0, 1):
                for v in (-1, 0, 1):
                    b.box(x+u*7, 8+abs(u)*2, z+v*8, 7.4, 6, 8.4, [face[0], 'c94f45', '3f7f8c', 'f3c766'][i])
            for u in (-1, 1):
                b.box(x+u*6, 3, z+4, 6, 4, 3, '1d1719')
            b.box(x, 3, z-8, 8, 4, 3, '1d1719')
        b.end('witness', 'body', 0, 8, 165)
    base = ghost(b, hem=('hem',), drop=60)
    if judge:
        base = with_more(base, lambda clip, t, hit: {'witness': {'turn': (0, 7*wave(t, 1), 30*hit), 'at': (0, 0, 6*s*wave(t, 1, .3))}})
    return finish(b, base)


def clerk(name, s, ice, coatc, ink, head=False):
    """Frozen at the desk, coat, quill and all."""
    b = Maker(name, s, 7)
    b.slab(0, 0, 82, 34, 22, 14, coatc)
    b.end('hips', None, 0, 0, 82)
    b.path([(0, 0, 92), (0, 0, 126)], [17, 21], coatc)
    for k in sides:
        b.box(k*9, -19, 112, 5, 5, 40, ink)
        b.box(k*22, 0, 134, 19, 25, 12, ice[1])
        for i in range(3):
            b.box(k*(16+i*6), rand(-6, 8), 143+rand(0, 5), 6, 6, 13, ice[2])
    b.box(0, -21, 128, 9, 5, 22, ice[0])
    b.end('torso', 'hips', 0, 0, 90)
    for i in range(3):
        for j in (-1, 0, 1):
            b.box(j*13, 15+i*3, 76-i*16, 13, 7, 17, coatc[(i+j) % 3])
    b.end('cape', 'hips', 0, 13, 88)
    b.slab(0, 0, 160, 34, 30, 34, ice)
    for i in range(6):
        b.box((i-2.5)*6, -2, 180+abs((i % 3)-1)*4, 8, 27, 13+rand(0, 9), pick(ice))
    for k in sides:
        b.box(k*8, -17, 163, 11, 4, 11, '1c3a52')
        b.box(k*8, -19, 163, 5, 3, 6, 'c8fbff')
        b.box(k*8, -18.4, 171, 14, 3, 3, ink)
    b.box(0, -19, 163, 6, 3, 3, ink)
    for i in range(4):
        b.box((i-1.5)*7, -16, 143-(i % 2)*5, 6, 6, 13, ice[2])
    if head:
        b.box(0, 0, 192, 52, 46, 5, ink)
        b.box(0, 0, 208, 36, 32, 30, ink)
        b.box(0, 0, 198, 38, 34, 7, 'd9a441')
    b.end('head', 'torso', 0, 0, 142)
    for k, side in zip(sides, 'LR'):
        b.slab(k*30, 0, 116, 14, 15, 30, coatc)
        b.end(f'arm{side}', 'torso', k*27, 0, 130)
        b.slab(k*31, -2, 88, 13, 14, 27, ice)
        b.box(k*31, -2, 100, 17, 18, 6, ink)
        if k > 0:
            for i in range(8):
                b.box(31, -12-i*8, 78+i*1.2, 9-i, 9, 9-i, ice[2] if i < 7 else '1c3a52')
            b.box(31, 6, 80, 5, 28, 15, 'f7fbff')
        else:
            b.box(-34, -14, 76, 8, 30, 40, '7d5535')
            b.box(-38, -14, 76, 3, 25, 34, 'fbf5e6')
        b.end(f'hand{side}', f'arm{side}', k*31, 0, 102)
        b.slab(k*11, 0, 60, 15, 17, 30, coatc)
        b.end(f'leg{side}', 'hips', k*11, 0, 76)
        b.slab(k*11, 0, 30, 14, 16, 34, ice)
        b.box(k*11, -5, 6, 18, 30, 12, ink)
        b.end(f'shin{side}', f'leg{side}', k*11, 0, 46)
    return finish(b, walker(b, style='thrust', stride=26))


def rootling(name, s, bark, leaf, eyes):
    """A cut stool that grew legs instead of poles."""
    b = Maker(name, s, 8)
    b.path([(0, 0, 40), (0, 0, 78)], [26, 21], bark)
    for i in range(9):
        t = math.tau*i/9
        b.box(math.cos(t)*24, math.sin(t)*22, 46+rand(-6, 14), 9, 9, 30, pick(bark))
    b.box(0, 0, 86, 38, 36, 6, 'e3c08a')
    b.box(0, 0, 90, 24, 22, 3, 'c99a62')
    b.box(0, 0, 92, 11, 10, 3, 'e3c08a')
    for k in sides:
        b.eye(k*10, -25, 66, 11, eyes)
    b.box(0, -25, 48, 23, 5, 7, '1d1719')
    b.box(-5, -26, 51, 5, 5, 5, 'e3c08a')
    b.end('body', None, 0, 0, 44)
    for i in range(5):
        t = i*math.tau/5+.4
        x, y = math.cos(t)*14, math.sin(t)*13
        h = 26+rand(0, 26)
        b.box(x, y, 90+h/2, 5, 5, h, bark[2])
        for j in range(4):
            b.box(x+rand(-8, 8), y+rand(-8, 8), 90+h-j*7, 13, 13, 8, pick(leaf))
    b.end('crown', 'body', 0, 0, 90)
    for k, side in zip(sides, 'LR'):
        b.path([(k*24, -4, 62), (k*42, -16, 52), (k*48, -36, 40)], [7, 7, 6], bark)
        for i in (-1, 0, 1):
            b.box(k*48+i*7, -46, 36+abs(i)*3, 5, 16, 5, bark[2])
        b.end(f'arm{side}', 'body', k*22, 0, 62)
    jointed(b, 3, 18, 36, (-18, 2, 22), 26, bark, 9, bark[2], 12)
    b.back = 26*s

    def more(clip, t, hit):
        lift, press = max(0, -hit), max(0, hit)
        dead = clip == 'Death'
        p = {'crown': {'turn': (6*wave(t, 1, .1)-10*press, 6*wave(t, 1, .35), 0)}}
        for side, k in zip('LR', sides):
            p[f'arm{side}'] = {'turn': (-96*lift+36*press+6*wave(t, 1, .2*k), 0, k*(6*wave(t, 1)-12*press)) if not dead else (0, 0, 0)}
        return p
    return finish(b, with_more(bug(b, 3, over=False), more))


def jointed(b, n, x, z, ys, out, tints, w=8, claw='1d1719', high=16, foot=2):
    for k, side in zip(sides, 'LR'):
        for i in range(n):
            y, fan = ys[i], (i-(n-1)/2)*8
            knee = (k*(x+out*.5), y+fan*.5, z+high)
            b.tube((k*x, y, z), knee, w*.7, tints)
            b.end(f'leg{side}{i}', 'body', k*x, y, z)
            b.tube(knee, (k*(x+out), y+fan, foot+6), w*.6, tints, w*.5)
            b.box(k*(x+out), y+fan, foot+2, w*1.4, w*1.4, 7, claw)
            b.end(f'shin{side}{i}', f'leg{side}{i}', *knee)


def giant(name, s, body, seams, glow, crown, hands, style='slam', head=None, back=None, wide=1.):
    """A great two-legged thing. crown, hands, head and back draw what makes each its own."""
    b = Maker(name, s, 11)
    b.slab(0, 0, 92, 70*wide, 54, 34, body)
    b.end('hips', None, 0, 0, 92)
    b.path([(0, 2, 116), (0, 6, 158)], [36*wide, 45*wide], body)
    for z in (124, 152, 178):
        b.box(0, 0, z, (84+(z-124)*.4)*wide, 78+(z-124)*.2, 7, pick(seams))
    b.box(0, -47*wide, 158, 22, 9, 26, glow[0])
    b.box(0, -52*wide, 158, 11, 5, 15, glow[1])
    if back:
        back(b)
    b.end('torso', 'hips', 0, 0, 108)
    if head:
        head(b)
    else:
        b.slab(0, -28, 208, 46, 44, 38, body)
        b.box(0, -52, 219, 50, 11, 10, seams[0])
        for k in sides:
            b.box(k*11, -52, 208, 14, 5, 11, glow[0])
            b.box(k*11, -55, 208, 7, 3, 7, glow[1])
        b.box(0, -51, 195, 24, 5, 6, '2b1a18')
    crown(b)
    b.end('head', 'torso', 0, -14, 192)
    for k, side in zip(sides, 'LR'):
        b.ball(k*62*wide, 3, 170, 26, body, 26, 23)
        b.path([(k*66*wide, 0, 160), (k*70*wide, -2, 138)], [17, 16], body)
        b.end(f'arm{side}', 'torso', k*56*wide, 0, 172)
        b.path([(k*70*wide, -2, 134), (k*72*wide, -10, 94)], [18, 23], body)
        b.box(k*71*wide, -6, 122, 44, 46, 8, seams[0])
        hands(b, k, k*72*wide)
        b.end(f'hand{side}', f'arm{side}', k*70*wide, -2, 138)
        b.path([(k*24*wide, 0, 82), (k*27*wide, 0, 54)], [19, 18], body)
        b.end(f'leg{side}', 'hips', k*24*wide, 0, 84)
        b.path([(k*27*wide, 0, 46), (k*28*wide, -3, 22)], [19, 21], body)
        b.box(k*28*wide, -8, 7, 48, 62, 14, seams[1] if len(seams) > 1 else seams[0])
        b.end(f'shin{side}', f'leg{side}', k*27*wide, 0, 50)
    b.thick = 44*s
    return finish(b, walker(b, style=style, stride=24, heavy=1.1, sway=5))


def fists(tints):
    def draw(b, k, x):
        for i in (-1, 0, 1):
            b.box(x+i*13, -26, 72, 12, 26, 20, pick(tints))
    return draw


def warden(name, s):
    """An orchard that stood up to its owner."""
    bark, leaf = ['6b4e38', '7a5a42', '5a402d'], ['7f9a45', '94ad55', '66803a']

    def crown(b):
        for i in range(16):
            t = i*2.4
            q = 11*math.sqrt(i)
            b.ball(math.cos(t)*q, 4+math.sin(t)*q, 254-q*.35+rand(-6, 6), 19, leaf, 19, 15)
        for i in range(8):
            t = i*2.4+1
            b.box(math.cos(t)*34, -6+math.sin(t)*34, 236+rand(-6, 20), 12, 12, 12, pick(['d5463f', 'e2645a', 'f2c14e']))
        for k in sides:
            b.path([(k*8, -8, 214), (k*24, -4, 240)], [8, 7], bark)

    def hands(b, k, x):
        for i in (-1, 0, 1):
            b.box(x+i*14, -20-abs(i)*2, 66, 9, 12, 38, pick(bark))
            b.box(x+i*14, -26, 46, 7, 9, 13, bark[2])

    def back(b):
        for i in range(12):
            b.box(rand(-46, 46), rand(-34, 40), 206+rand(-6, 6), 24, 24, 12, pick(leaf))
    return giant(name, s, bark, ['5a402d', '4a3425'], ['c8e86a', 'f4ffc0'], crown, hands, 'both', back=back)


def mason(name, s):
    """Laid itself, course by course, inside the pipe."""
    sand = ['d9b27a', 'c9a068', 'e6c48f', 'be9259']

    def crown(b):
        for i in range(3):
            b.box(0, -20, 226+i*11, 58-i*15, 50-i*13, 11, sand[i])
        b.box(0, -20, 262, 13, 13, 13, '3f8f9a')

    def hands(b, k, x):
        fists(sand)(b, k, x)
        if k > 0:
            b.box(x, -58, 76, 12, 52, 11, '7a573a')
            b.box(x, -98, 76, 58, 42, 7, 'b9bec6')
            b.box(x, -122, 76, 34, 20, 7, 'dfe5ea')
            b.box(x-8, -92, 83, 30, 26, 9, sand[1])
        else:
            b.box(x, -34, 82, 44, 26, 26, 'b4775f')
    return giant(name, s, sand, ['3f8f9a', 'b4775f'], ['4fd6e0', 'e0ffff'], crown, hands, 'chop')


def ochre(name, s):
    red = ['a8482e', 'b9573a', '943c26', 'c96a44']

    def crown(b):
        for i in range(9):
            t = math.tau*i/9
            b.box(math.cos(t)*21, -24+math.sin(t)*19, 230, 13, 13, 17+(i % 3)*9, pick(['e0a03a', 'f2b94e', 'c9862c']))

    def back(b):
        for z, c in ((112, 'e0a03a'), (138, 'f0d9b0'), (166, 'e0a03a'), (188, 'f0d9b0')):
            b.box(0, 2, z, 100, 92, 6, c)
    return giant(name, s, red, ['e0a03a', '7a3320'], ['ffd36a', 'fff3c4'], crown, fists(['7a3320', 'a8482e']), 'both', back=back)


def hammerman(name, s):
    """One of three steam hammers, off its bolts."""
    bronze = ['b5793a', 'c98b48', '9c652e']

    def head(b):
        b.slab(0, -24, 206, 40, 40, 34, iron)
        b.box(0, -46, 206, 34, 5, 11, '1d1719')
        for i in range(3):
            b.box((i-1)*11, -49, 206, 7, 4, 8, 'ff8a3a')

    def crown(b):
        b.box(0, -24, 227, 50, 50, 8, bronze[0])
        b.box(0, -24, 236, 22, 22, 13, bronze[1])

    def back(b):
        for k in sides:
            for i in range(6):
                b.box(k*25, 50, 160+i*17, 21, 21, 17.6, bronze[i % 3] if i < 5 else '2f333b')
            b.box(k*25, 50, 268, 14, 14, 17, 'dfe5ea')
            b.box(k*25+3, 54, 284, 19, 17, 13, 'f3f6f8')
        b.box(0, 46, 138, 76, 26, 40, iron[0])

    def hands(b, k, x):
        if k > 0:
            b.box(x, -20, 74, 13, 13, 26, iron[1])
            b.box(x, -20, 44, 66, 60, 44, iron[0])
            b.box(x, -20, 24, 70, 64, 9, bronze[1])
            b.box(x, -20, 62, 70, 64, 8, bronze[0])
        else:
            fists(iron)(b, k, x)
    return giant(name, s, bronze, ['3b3f48', '2f333b'], ['ff7a2d', 'ffd36a'], crown, hands, 'chop', head, back)


def oni(name, s):
    """It wears its drums, and the thunder is only it walking."""
    skin = ['c94a45', 'd95f55', 'b23d3c']

    def head(b):
        b.slab(0, -24, 208, 46, 42, 40, skin)
        for k in sides:
            b.box(k*11, -47, 214, 13, 5, 10, 'fff3c4')
            b.box(k*10, -50, 213, 5, 3, 6, '1d1719')
            b.box(k*11, -48, 223, 17, 6, 6, '2b1a18')
            b.box(k*13, -48, 193, 7, 8, 17, 'fff6e0')
            b.box(k*28, -20, 208, 10, 10, 14, skin[2])
        b.box(0, -49, 206, 13, 9, 11, skin[2])
        b.box(0, -47, 194, 32, 5, 9, '4a1518')

    def crown(b):
        for k in sides:
            for i in range(4):
                b.box(k*(15+i*3), -26-i*2, 234+i*11, 13-i*2.5, 13-i*2.5, 12, ['f3c766', 'ffe08f'][i % 2])
        for i in range(10):
            b.box(rand(-22, 22), -8+rand(-8, 20), 230+rand(-4, 7), 17, 17, 15, pick(['f0ead8', 'dfe5ea', 'ffffff']))
        b.box(0, 8, 200, 44, 17, 40, 'f0ead8')

    def back(b):
        # A halo of seven drums.
        for i in range(7):
            a = math.pi*(i/6)
            x, z = math.cos(a)*82, 176+math.sin(a)*86
            b.box(x, 46, z, 34, 17, 34, '8c3b32')
            b.box(x, 36, z, 27, 5, 27, 'f3ead4')
            b.box(x, 33, z, 11, 3, 11, 'e0a03a')
        for i in range(9):
            a = math.pi*(i/8)
            b.box(math.cos(a)*60, 50, 172+math.sin(a)*64, 15, 11, 15, '3a2a26')
        for j in range(5):
            b.box((j-2)*19, -40, 116, 18, 11, 20, ['e0a03a', '2b2327'][j % 2])

    def hands(b, k, x):
        for i in (-1, 0, 1):
            b.box(x+i*12, -24, 74, 11, 22, 18, skin[1])
        b.box(x, -62, 78, 12, 70, 12, '7a573a')
        b.box(x, -100, 78, 24, 26, 24, 'e0a03a')
    return giant(name, s, skin, ['f3c766', '3a2a26'], ['ffd36a', 'ffffff'], crown, hands, 'both', head, back)


def sentinel(name, s, rock, glow):
    """An inspection post that never got the order to stop."""
    b = Maker(name, s, 9)
    h = 104
    for i in range(5):
        r = [22, 34, 38, 34, 22][i]
        for j in range(4):
            a = math.pi/4+math.pi/2*j
            b.box(math.cos(a)*r*.5, math.sin(a)*r*.5, h-36+i*18, r, r, 17, pick(rock))
    b.box(0, -38, h, 44, 9, 44, rock[0])
    b.box(0, -43, h, 32, 6, 32, '1d2430')
    b.box(0, -46, h, 18, 5, 18, glow[0])
    b.box(0, -49, h, 8, 4, 8, glow[1])
    b.box(0, 0, h+46, 26, 26, 8, glow[0])
    b.box(0, 0, h+56, 13, 13, 17, rock[2])
    b.end('body', None, 0, 0, h)
    names = []
    for i in range(4):
        a = math.pi/4+math.pi/2*i
        x, y = math.cos(a)*62, math.sin(a)*62
        b.box(x, y, h-8, 22, 22, 50, pick(rock))
        b.box(x, y, h+22, 15, 15, 13, rock[1])
        b.box(x, y, h-38, 13, 13, 13, rock[1])
        b.box(x*1.16, y*1.16, h-6, 9, 9, 22, glow[0])
        b.end(f'pillar{i}', 'body', 0, 0, h)
        names.append(f'pillar{i}')
    for i in range(12):
        a = math.tau*i/12
        b.box(math.cos(a)*48, math.sin(a)*48, h-60, 19, 19, 6, glow[0] if i % 3 == 0 else rock[1])
    b.end('ring', 'body', 0, 0, h-60)

    def animate(clip, t):
        hit = strike(t) if clip == 'Attack' else 0
        lift, press = max(0, -hit), max(0, hit)
        dead = ease(t, .05, .6) if clip == 'Death' else 0
        spin = 90*t*(2 if clip == 'Run' else 1) if clip in ('Idle', 'Run') else 0
        p = {'body': {'at': (0, (20*lift-30*press)*s, (6*wave(t, 1)+14*lift-6*press)*s-(h-40)*s*dead), 'turn': ((10 if clip == 'Run' else 0)-14*lift+18*press, 70*dead, 0)},
             'ring': {'turn': (0, 0, -spin*2+180*(hit if clip == 'Attack' else 0)), 'at': (0, 0, 5*s*wave(t, 1, .3)+20*s*dead)}}
        for i, n in enumerate(names):
            p[n] = {'turn': (0, 0, spin+60*lift), 'at': (0, 0, 6*s*wave(t, 1, i*.25)-(22*s*dead if i % 2 else 0)), 'scale': (1+.25*lift-.12*press,)*3}
        if clip == 'Hit':
            u = shock(t)
            p['body'] = {'at': (0, 18*s*u, 0), 'turn': (-14*u, 14*u, 0)}
        return p
    return finish(b, animate)


def lantern(name, s, paper, wood, glow, ferry=False):
    """A light that repeats what was promised over it."""
    b = Maker(name, s, 7)
    h = 118 if not ferry else 132
    for i in range(5):
        r = [17, 23, 25, 23, 17][i]
        for j in range(8):
            t = math.tau*j/8
            b.box(math.cos(t)*r, math.sin(t)*r, h-24+i*12, r*.8, r*.8, 11, paper[(i+j) % 3])
    for z in (h-34, h+34):
        b.box(0, 0, z, 34, 34, 8, wood[0])
    for k in sides:
        b.box(k*9, -27, h+4, 9, 5, 14, '2b1a30')
        b.box(k*9, -30, h+7, 4, 3, 6, glow[1])
    b.box(0, -27, h-12, 13, 5, 6, '2b1a30')
    b.box(0, 0, h+44, 8, 8, 15, wood[1])
    b.end('body', None, 0, 0, h)
    for i in range(5):
        t = math.tau*i/5
        for j in range(2):
            b.box(math.cos(t)*(11-j*2), math.sin(t)*(11-j*2), h-46-j*13, 5, 5, 14, glow[j])
    b.end('tassel', 'body', 0, 0, h-38)
    names = []
    for i in range(3):
        t = math.tau*i/3
        b.box(math.cos(t)*50, math.sin(t)*50, h-10+i*14, 10, 10, 10, glow[1])
        b.box(math.cos(t)*50, math.sin(t)*50, h-10+i*14, 15, 5, 5, glow[0])
        b.end(f'mote{i}', 'body', 0, 0, h)
        names.append(f'mote{i}')

    def more(clip, t, hit):
        dead = ease(t, .1, .7) if clip == 'Death' else 0
        p = {n: {'turn': (0, 0, 360*t*(1 if clip in ('Idle', 'Run') else 0)+140*hit), 'at': (0, 0, 9*s*wave(t, 1, i*.33)), 'scale': max(.02, (1+.5*abs(hit))*(1-dead))} for i, n in enumerate(names)}
        p['tassel'] = {'turn': (10*wave(t, 2)+(14 if clip == 'Run' else 0), 8*wave(t, 1, .3), 0)}
        return p
    return finish(b, with_more(ghost(b, hands=False, drop=80, high=9), more))


def ferryman(name, s):
    """Poles a boat that isn't there any more, and never says where."""
    b = Maker(name, s, 7)
    straw, cloth = ['c9a85f', 'b8964e', 'd9bb74'], ['3f5b66', '4a6a76', '344c56']
    robe(b, 140, 62, 17, 13, cloth, None, 6, 1.4)
    for i in range(3):
        for j in range(12):
            t = math.tau*(j+i*.5)/12
            r = 21+i*6
            b.box(math.cos(t)*r, math.sin(t)*r*.8, 142-i*13, 13, 13, 16, straw[(i+j) % 3])
    b.end('body', None, 0, 0, 110)
    for i in range(3):
        for j in range(9):
            t = math.tau*(j+i*.5)/9
            r = 25-i*5
            b.box(math.cos(t)*r, math.sin(t)*r*.8, 54-i*14, 13, 13, 15, (cloth+['6fd6b0'])[(i*2+j) % 4 if i else j % 3])
    b.end('hem', 'body', 0, 0, 62)
    b.slab(0, -3, 164, 27, 25, 27, ['16201f', '1d2a29'])
    for k in sides:
        b.box(k*7, -18, 164, 7, 4, 7, '8cffd0')
    for i, r in enumerate((40, 32, 23, 14, 6)):
        for j in range(14):
            t = math.tau*j/14
            b.box(math.cos(t)*r, -2+math.sin(t)*r, 178+i*7, r*.5+4, r*.5+4, 7.4, straw[(i+j) % 3])
    b.end('head', 'body', 0, 0, 150)
    for k, side in zip(sides, 'LR'):
        b.path([(k*20, 0, 138), (k*30, -14, 112)], [9, 11], cloth)
        b.box(k*31, -20, 103, 10, 13, 15, '9fb8a8')
        if k > 0:
            b.box(32, -24, 116, 7, 7, 232, '7a573a')
            b.box(32, -24, 8, 13, 13, 22, '5b3f2a')
            b.box(32, -40, 224, 6, 40, 6, '5b3f2a')
            b.box(32, -56, 208, 22, 22, 24, 'b8ffd8')
            b.box(32, -56, 222, 26, 26, 6, '3a2a26')
            b.box(32, -56, 194, 26, 26, 6, '3a2a26')
        b.end(f'arm{side}', 'body', k*20, 0, 138)
    base = ghost(b, hem=('hem',), drop=52)
    return finish(b, with_more(base, lambda clip, t, hit: {} if clip != 'Attack' else {'armR': {'turn': (-12-34*max(0, -hit)+30*max(0, hit), 0, -10*hit)}}))


def strawman(name, s, straw, coatc, vine=False):
    """Set out to keep birds off one warm square of earth. Nobody told it to stop at birds."""
    b = Maker(name, s, 7)
    b.box(0, 0, 60, 8, 8, 120, '6d4a30')
    b.box(0, 0, 4, 17, 17, 9, '5a3d29')
    b.slab(0, 0, 92, 34, 22, 27, coatc)
    for i in range(8):
        b.box((i-3.5)*5, rand(-8, 8), 74-rand(0, 8), 5, 5, 22, pick(straw))
    b.end('hips', None, 0, 0, 70)
    b.path([(0, 0, 104), (0, 0, 132)], [16, 20], coatc)
    b.box(-9, -20, 118, 15, 4, 15, 'c9862c')
    b.box(9, -20, 106, 11, 4, 11, '3f7f8c')
    for i in range(9):
        t = math.tau*i/9
        b.box(math.cos(t)*14, math.sin(t)*12, 148, 5, 5, 15, pick(straw))
    if vine:
        for i in range(12):
            t = i*.9
            b.box(math.cos(t)*23, math.sin(t)*18, 92+i*5, 12, 12, 8, pick(['5f7a35', '4a5a2c']))
            if i % 2:
                b.box(math.cos(t)*28, math.sin(t)*22, 86+i*5, 13, 13, 17, pick(['6b2f5a', '8b3f72', '55254a']))
    b.end('torso', 'hips', 0, 0, 96)
    b.ball(0, 0, 170, 21, ['d9b36a', 'c9a25a', 'e3c07a'] if not vine else ['7a3a5f', '8c4a70', '6a2f51'], 20, 22)
    for k in sides:
        b.box(k*8, -20, 175, 9, 5, 9, '1d1719')
        b.box(k*8, -23, 175, 4, 3, 4, 'ff8a3a')
    for i in range(5):
        b.box((i-2)*6, -21, 160+(i % 2)*4, 6, 4, 4, '1d1719')
    for i in range(12):
        t = math.tau*i/12
        b.box(math.cos(t)*28, math.sin(t)*27, 190, 17, 17, 5, coatc[2])
    b.box(0, 0, 192, 44, 42, 6, coatc[2])
    b.box(0, 2, 203, 30, 28, 18, coatc[0])
    b.box(2, 5, 217, 19, 18, 14, coatc[0])
    b.box(0, 2, 197, 32, 30, 5, 'c94f45')
    b.end('head', 'torso', 0, 0, 150)
    for k, side in zip(sides, 'LR'):
        b.slab(k*32, 0, 132, 27, 15, 15, coatc)
        b.end(f'arm{side}', 'torso', k*18, 0, 132)
        b.slab(k*54, 0, 132, 20, 15, 15, coatc)
        for i in range(6):
            b.box(k*(68+rand(0, 6)), rand(-5, 5), 132+rand(-5, 5), 22, 4, 4, pick(straw))
        if k > 0:
            # A sickle.
            b.box(78, -10, 132, 7, 32, 7, '6d4a30')
            for i in range(7):
                a = math.radians(i*28)
                b.box(78+math.sin(a)*22, -44-math.cos(a)*22+20, 132, 10, 10, 4, 'dfe5ea' if i % 2 else 'b9c2cc')
        b.end(f'hand{side}', f'arm{side}', k*44, 0, 132)

    def animate(clip, t):
        hit = strike(t) if clip == 'Attack' else 0
        lift, press = max(0, -hit), max(0, hit)
        hop = abs(wave(t, 1)) if clip == 'Run' else 0
        p = {'hips': {'at': (0, (10*lift-26*press)*s, (26*hop+1.2*wave(t, 1))*s), 'turn': (10*(clip == 'Run')+8*wave(t, 2)*(clip == 'Run')-8*lift+10*press, 0, 0)},
             'torso': {'turn': (-8*lift+12*press, 3*wave(t, 1, .2), 44*lift-62*press)},
             'head': {'turn': (6*wave(t, 1, .1), 14*wave(t, 1), -30*hit+(16*wave(t, 1, .4) if clip == 'Idle' else 0))}}
        for side, k in zip('LR', sides):
            p[f'arm{side}'] = {'turn': (0, k*(7*wave(t, 1, .2*k)+10-14*hop), k*(-14*press))}
            p[f'hand{side}'] = {'turn': (0, k*(12+10*wave(t, 1, .3)), -k*(20*lift+30*press))}
        if clip == 'Hit':
            u = shock(t)
            p['hips'] = {'at': (0, 8*s*u, 0), 'turn': (-16*u, 10*u, 0)}
        if clip == 'Death':
            u = ease(t, .1, .6)
            p['hips'] = {'at': (0, 20*s*u, -52*s*u+5*s*math.sin(math.pi*ease(t, .6, .84))), 'turn': (-86*u, 0, 10*u)}
            p['head'] = {'at': (0, 0, 16*s*u), 'turn': (0, 0, 60*u)}
            for side, k in zip('LR', sides):
                p[f'arm{side}'] = {'turn': (0, k*24*u, 0)}
        return p
    return finish(b, animate)


host = [
    wraith('LedgerWraith', 1., ['4a4668', '565279', '3d3a57'], 'c9a24a', ['5fd6c8', 'a8fff0']),
    wraith('Postmaster', 1.5, ['2f3f5f', '3a4c70', '26334d'], 'e0a03a', ['ff7a4a', 'ffc08a'], True),
    folio('Folio', 1., ['8c3b45', '7a303a', '5f242d'], paperish, 'ffd36a'),
    folio('GrandFolio', 1.75, ['2f5f6a', '275059', '1f4049'], ['e8f3ea', 'd5e6da', 'f7fcf5'], 'ff8ad0'),
    mask('MaskSpirit', 1., ['fbf5ea', 'e8d9c0', 'f7c9c0'], ['b23a48', 'c44a57', '9a2f3c'], '2f4a6a'),
    mask('LastJudge', 1.55, ['f3ead0', 'dccfa8', 'e0a03a'], ['3a2f5f', '483b73', '2e254d'], 'c9463f', True),
    clerk('IceClerk', 1., ['a9dcf0', 'c6ecf8', 'e8fbff'], ['3f4f7a', '4a5c8c', '35436a'], 'dfe5ea'),
    clerk('HeadClerk', 1.5, ['8fc4e8', 'b0dcf5', 'e0f6ff'], ['5a2f4a', '6b3a59', '4a253c'], '2b2a3a', True),
    rootling('Rootling', 1., ['7a5a42', '8a694e', '664934'], ['8fae4e', 'a3c25e', '769440'], 'ffd36a'),
    warden('Rootwarden', 1.35),
    mason('SandMason', 1.25),
    ochre('OchreGolem', 1.2),
    hammerman('Hammerman', 1.3),
    oni('DrumOni', 1.35),
    sentinel('Sentinel', 1., ['9a968e', 'aaa69e', '85817a'], ['4fd6e0', 'e8ffff']),
    sentinel('HighWatcher', 1.6, ['6a6f85', '7a8097', '585d72'], ['ffb03a', 'fff3c4']),
    lantern('FenLantern', 1., ['f2d58a', 'ffe6a8', 'e8c26a'], ['5b3f2a', '3a2a26'], ['5fe0a8', 'd0ffe6'],),
    ferryman('Ferryman', 1.45),
    strawman('Strawman', 1., ['e3c06f', 'd6b05c', 'eccd83'], ['5f6f8a', '6d7e9b', '4a576d']),
    strawman('Vintner', 1.5, ['b8964e', 'a5843f', 'c9a85f'], ['6b2f4a', '7c3a58', '55243a'], True),
]
print('Spirits:', *(f'{b.name} {len(b.order)}' for b in host))
if '--preview' in sys.argv:
    sheet(here/'WorldSpirits.png', host)
