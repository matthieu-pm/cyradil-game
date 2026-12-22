"""Boss grounds. Piece 0 stands at the north edge of an open round about 60 m across, 1 and 2 are set around the rest."""
from .tools import *

frost = ['c3dbe8', 'b2cfe0', 'd3e6ef', 'a3c4d8']
deep = ['5a9fc6', '6fb0d2', '4a8cb8', '84c0dc']
night = '0d0b10'


def icicles(x0, x1, y, z, n, long=70, c=ice):
    for i in range(n):
        x = x0+(x1-x0)*(i+.5)/n+uni(-6, 6)
        rod((x, y, z+4), (x, y, z-uni(.35, 1)*long), uni(6, 11), .8, c, 5)


def drift(x, y, w, d, h, c=snow):
    chunk(x, y, -12, w, d, h+12, c, uni(-14, 14), .56)
    chunk(x+uni(-.2, .2)*w, y-d*.2, -12, w*.66, d*.8, h*.6+12, c, uni(-20, 20), .5)


def tiers(x, y, levels, c, n=20, sy=.8):
    """Round steps from (radius, height) pairs, each flag its own shade."""
    z = -20
    for r, h in levels:
        lathe(x, y, z, [(0, r), (h-z, r)], c, n, sy=sy)
        for i in range(n):
            t = tau*(i+.5)/n
            with at(x+cos(t)*(r-26), y+sin(t)*(r-26)*sy, h, rz=math.degrees(t)):
                up(0, 0, -6, 50, tau*r/n*.86, 10, shade(c, uni(.96, 1.08)))
        z = h-2


# ---- Court of Still Noon -------------------------------------------------------------------------------------------

def courtier(x, y, rz, tall=True, s=1.):
    """One of the royal household, caught in the ice."""
    with at(x, y, 0, rz=rz, s=s):
        cloak = pick(['4c5f86', '7a4458', '5b4a78', '3f6a72'])
        up(0, 0, 0, 50, 40, 20, cloak)
        chunk(0, 0, 18, 46, 36, 92 if tall else 50, cloak, 0, .72)
        z = 108 if tall else 66
        chunk(0, 0, z-6, 48, 30, 34, cloak, 0, .8)
        up(0, -2, z+28, 24, 24, 26, 'd9c3b4')
        up(0, 2, z+46, 28, 28, 12, gold)
        for i in range(5):
            t = tau*i/5+.4
            crystal((cos(t)*34, sin(t)*30, -10), (cos(t)*44, sin(t)*38, uni(50, 110)), 17, ice, 5, .4)
        chunk(0, 0, z+58, 26, 26, 12, snow, 12, .6)


def noon0():
    """The throne under a sundial that has shown one hour for two centuries."""
    tiers(0, 0, [(900, 34), (720, 72), (520, 112)], frost, 22, .62)
    for i in range(4):
        up(0, -560+i*52-20, -20, 360-i*14, 56, 46+i*30, shade(frost, .94))
    up(0, -420, 104, 150, 400, 12, '2c4a86')
    for s in sides:
        up(s*70, -420, 106, 12, 400, 13, gold)
    # The dial: a brass-rimmed wheel of ice nine metres high.
    R, cz = 520, 690
    with at(0, 190, cz, rx=90):
        hoop(0, 0, -34, R, 74, 68, [brass, 'c98a50', 'a96c3c'], 24, (.31, 1.19))
        hoop(0, 0, -44, R-60, 14, 88, gold, 24, (.31, 1.19))
        hoop(0, 0, -24, R-110, 80, 48, ice, 24)
        hoop(0, 0, -18, 250, 300, 30, deep, 16)
        for i in range(24):
            t = tau*i/24
            if .19 < i/24 < .31:
                continue
            q = 116 if i % 2 == 0 else 60
            with at(rz=math.degrees(t)):
                box(R-120, 0, 30, q, 22 if i % 2 == 0 else 12, 26, gold if i % 2 == 0 else brass)
        with glow():
            for i in range(12):
                if i == 3:
                    continue
                with at(rz=30*i):
                    box(R-210, 0, 24, 30, 30, 18, 'ffe9a0')
                    box(R-250, 0, 24, 22, 12, 18, 'ffcf6a')
            hoop(0, 0, 14, 118, 16, 14, 'ffd46e', 16)
        lathe(0, 0, 10, [(0, 100), (26, 92), (50, 30)], [[brass], ['ffd98c']], 12)
        # The shadow stroke. It never moves.
        with at(z=22, rz=64):
            solid8([(90, -40, 0), (450, -9, 0), (90, 40, 0), (450, 9, 0), (90, -40, 10), (450, -9, 10), (90, 40, 10), (450, 9, 10)], '1d3566')
    # The gnomon stands out from the wheel over the throne.
    beam((0, 190, cz), (0, -140, cz+210), 34, gold, 60, .3)
    beam((0, 170, cz-10), (0, -60, cz-130), 20, brass, 34, .3)
    # The throne.
    up(0, 40, 104, 300, 220, 50, shade(frost, .9))
    up(0, 60, 154, 236, 170, 26, ['2c4a86'])
    up(0, 40, 176, 210, 140, 12, 'e9dfc4')
    for s in sides:
        up(s*122, 34, 150, 44, 190, 86, ice)
        crystal((s*122, -52, 150), (s*122, -56, 330), 32, ice, 6, .4)
        chunk(s*122, 34, 236, 50, 180, 16, gold, 0, .86)
        crystal((s*96, 120, 150), (s*128, 132, 640), 54, ice, 6, .26)
        crystal((s*172, 110, 130), (s*250, 128, 500), 46, deep, 6, .28)
        crystal((s*236, 90, 110), (s*356, 110, 370), 38, ice, 6, .3)
    crystal((0, 128, 150), (0, 140, 740), 78, deep, 6, .24)
    up(0, 92, 176, 168, 30, 250, ['3a5b98', '2c4a86'])
    with glow():
        for x, z, w, h in ((0, 350, 12, 70), (0, 350, 70, 12), (-24, 374, 14, 14), (24, 374, 14, 14), (-24, 326, 14, 14), (24, 326, 14, 14)):
            box(x, 74, z, w, 8, h, 'ffe9a0')
    # One slice of the wheel has come down in front.
    with at(430, -230, 60, rz=-24, rx=12):
        hoop(0, 0, 0, 300, 74, 60, [brass, 'c98a50'], 4, (.62, .82))
        hoop(0, 0, 10, 250, 26, 50, ice, 4, (.63, .8))
    for s in sides:
        # Ice columns with cold fire, then the drift that is swallowing the whole court.
        for k, (x, y, h) in enumerate(((620, -40, 420), (800, -210, 330))):
            lathe(s*x, y, -20, [(0, 74), (60, 70), (70, 50), (h, 44), (h+14, 68), (h+44, 72)], [frost, frost, ice, frost, frost], 8)
            flame(s*x, y, h+24, 60, ('4a9fe0', '9adcff', 'e6faff'))
            light(s*x, y-20, h+70, '9adcff')
            icicles(s*x-60, s*x+60, y-64, h+4, 5, 80)
        crystal((s*560, 180, -20), (s*640, 200, 760), 92, deep, 6, .25)
        crystal((s*720, 140, -20), (s*860, 150, 560), 80, ice, 6, .28)
        crystal((s*880, 60, -20), (s*1050, 50, 380), 66, deep, 6, .3)
        crystal((s*960, -80, -20), (s*1110, -120, 230), 48, ice, 6, .34)
        crystal((s*470, 220, 60), (s*470, 230, 980), 70, ice, 6, .22)
        drift(s*700, 60, 420, 300, 80)
        drift(s*930, -60, 340, 300, 64)
        drift(s*520, 240, 480, 220, 130)
        courtier(s*330, -330, s*-20, False, 1.15)
        courtier(s*470, -300, s*-34, True, 1.15)
        courtier(s*610, -340, s*-46, False, 1.1)
        icicles(s*330-80, s*330+80, 150, cz-330, 5, 150)
    icicles(-250, 250, 120, cz-430, 12, 120, deep)
    # Snow lies along the top of the wheel.
    for i in range(9):
        t = math.radians(32+i*14.5)
        if 62 < math.degrees(t) < 118:
            continue
        chunk(cos(t)*(R+30), 190, cz+sin(t)*(R+30)-20, 110, 90, 46, snow, 0, .6)
    light(0, 60, cz, 'ffd98c')
    light(0, -40, 380, '9adcff')
    solid(0, 130, 760, 330, 700)
    solid(0, 40, 320, 230, 300)
    for s in sides:
        solid(s*640, 120, 520, 280, 500)
        solid(s*950, 20, 240, 340, 260)
        solid(s*800, -210, 140, 140, 330)
        solid(s*620, -40, 140, 140, 420)
        solid(s*470, -320, 360, 90, 180)


def noon1():
    """An hour stone: a pillar of ice with its number burning inside."""
    lathe(0, 0, -20, [(0, 210), (44, 204), (46, 158), (84, 152)], [frost, frost, shade(frost, .9)], 8)
    lathe(0, 0, 64, [(0, 112), (50, 96), (470, 78), (520, 104), (560, 108)], [shade(frost, .92), ice, frost, frost], 6)
    for z in (118, 440, 520):
        hoop(0, 0, z, 98 if z > 500 else 90, 26, 22, [brass, 'c98a50'], 6)
    crystal((0, 0, 600), (0, 0, 900), 74, deep, 6, .5)
    for i in range(6):
        t = tau*(i+.5)/6
        crystal((cos(t)*86, sin(t)*86, 590), (cos(t)*150, sin(t)*150, 720), 26, ice, 5, .5)
    with glow():
        # Twelve, in strokes.
        for x, w, lean in ((-34, 12, 24), (-34, 12, -24), (12, 12, 0), (38, 12, 0)):
            with at(x, -92, 300, ry=lean):
                box(0, 0, 0, w, 12, 110, 'ffe9a0')
        for z in (238, 362):
            box(0, -92, z, 118, 12, 10, 'ffcf6a')
    light(0, -130, 300, 'ffe0a0')
    for s in sides:
        chain((s*76, -60, 520), (s*190, -120, 60), 40, 26, iron)
        chunk(s*196, -126, -8, 40, 40, 66, iron, 45, .7)
        crystal((s*150, 60, -20), (s*230, 84, 280), 48, ice, 6, .34)
        crystal((s*210, -10, -20), (s*300, -14, 160), 34, deep, 6, .4)
    icicles(-90, 90, -92, 566, 7, 90)
    chunk(0, 0, 618, 210, 200, 26, snow, 10, .7)
    drift(-90, 130, 300, 180, 80)
    drift(150, 120, 240, 160, 60)
    drift(-170, -120, 150, 110, 34)
    solid(0, 0, 300, 300, 560)
    for s in sides:
        solid(s*200, 20, 120, 160, 160)


def noon2():
    """A stretch of the royal arcade, half melted once and frozen again."""
    for x, h in ((-330, 470), (0, 470), (330, 300)):
        lathe(x, 0, -20, [(0, 96), (54, 92), (66, 62), (h, 54), (h+12, 86), (h+54, 90)], [frost, frost, ice, frost, frost], 8)
        hoop(x, 0, 60, 66, 12, 18, brass, 8)
        for i in range(4):
            t = tau*i/4+.6
            crystal((x+cos(t)*70, sin(t)*70, -10), (x+cos(t)*104, sin(t)*96, uni(80, 170)), 24, ice, 5, .4)
    arch(-165, 0, 500, 164, 70, 110, frost, 9)
    arch(-165, 0, 500, 122, 14, 90, brass, 9)
    arch(165, 0, 500, 164, 70, 110, frost, 5, arc=(.24, .5))
    icicles(-290, -40, -20, 610, 9, 150)
    icicles(20, 160, -20, 610, 6, 130)
    for i in range(5):
        up(-330+i*92, 0, 700 if i < 4 else 690, 90, 130, 52, frost)
        chunk(-330+i*92, 0, 748, 92, 136, 30, snow, uni(-5, 5), .7)
    # A banner that froze mid-gust.
    f = lambda u, v: (-60+u*150+sin(v*3)*8, -70-40*v-20*sin(u*5+v*2), 640-v*300-u*24)
    cloth(f, 5, 7, lambda i, j: gold if j == 6 or i in (0, 4) and j % 2 else ['2c4a86', '35559a', '26407a'])
    with glow():
        for x, z, w, h in ((14, 500, 12, 70), (14, 500, 60, 12)):
            box(x, -128, z, w, 6, h, 'ffe9a0')
    light(14, -150, 500, 'ffe0a0')
    for x, y, s in ((190, -110, 120), (290, -80, 90), (90, -130, 70)):
        boulder(x, y, s, frost, snow, .7)
    courtier(-165, -20, 6, True, 1.2)
    drift(-330, 110, 330, 180, 90)
    drift(80, 120, 420, 190, 74)
    drift(330, 60, 260, 240, 60)
    for x, h in ((-330, 500), (0, 500), (330, 320)):
        solid(x, 0, 170, 170, h)
    solid(-165, -10, 110, 100, 200)
    solid(190, -100, 280, 110, 90)


# ---- The Unmoored Fell ----------------------------------------------------------------------------------------------

pumice = ['a59a8c', 'b4a999', '95897b', 'c1b6a4']
loam = ['6b5a44', '5c4c39', '78664e']
kitecloth = ['d9622e', 'e27a3a', 'c9522a']


def kite(size, c, trim, tail=6, cross='6b4231'):
    """A diamond kite lying in the east-west plane, nose up, middle at the origin, bellied to the south."""
    w, up_, down = size*.5, size*.46, size*.74
    f = lambda x, z: -size*.13*max(0, 1-abs(x)/w)*(1-.5*abs(z)/down)
    n = 4
    for s in sides:
        for k, (tip, sign) in enumerate(((up_, 1), (down, -1))):
            for i in range(n):
                a, b = i/n, (i+1)/n
                for j in range(3):
                    u, v = j/3, (j+1)/3
                    p = []
                    for q, r in ((a, u), (b, u), (b, v), (a, v)):
                        # q runs outwards along the spar and r from the spar to the tip.
                        x, z = s*w*q*(1-r), sign*tip*r
                        p.append((x, f(x, z), z))
                    shade_c = trim if (i == n-1 and k == 0) or (j == 0 and i % 2 == k) else c
                    sheet(p, shade_c)
        beam((0, f(0, 0)+9, 0), (s*w, 9, 0), size*.026, cross)
        for sign, tip in ((1, up_), (-1, down)):
            line((s*w, 2, 0), (0, 2, sign*tip), 0, size*.014, cream, 1)
    beam((0, f(0, 0)*.6+9, up_), (0, f(0, 0)*.6+9, -down), size*.03, cross)
    z, x = -down, 0
    for i in range(tail):
        x2, z2 = sin(i*1.1)*size*.12, z-size*.12
        beam((x, 2, z), (x2, -size*.03*(i+1), z2), size*.012, rope)
        for s in sides:
            sheet([(x2, -size*.03*(i+1), z2), (x2+s*size*.1, -size*.03*(i+1)-6, z2+size*.045), (x2+s*size*.1, -size*.03*(i+1)-6, z2-size*.045)], trim if i % 2 else c)
        x, z = x2, z2


def islet(x, y, z, r, h, top=moss):
    """A piece of the hill that has come loose, roots and all."""
    n = 13
    rings = [(0, .98), (-.16, 1.04), (-.42, .8), (-.7, .46), (-1, .1)]
    rows = []
    for q, f in rings:
        rows.append([(x+cos(tau*i/n)*r*f*uni(.86, 1.12), y+sin(tau*i/n)*r*f*.74*uni(.86, 1.12), z+q*h*(uni(.9, 1.1) if q else 1)) for i in range(n)])
    for k in range(len(rows)-1):
        for i in range(n):
            a, b, c, d = rows[k+1][i-1], rows[k+1][i], rows[k][i], rows[k][i-1]
            poly((a, b, c), loam if k == 0 else pumice)
            poly((a, c, d), loam if k == 0 else pumice)
    poly(rows[-1][::-1], pumice)
    poly(rows[0], top)
    for i in range(int(r/11)):
        t, q = uni(0, tau), sqrt(uni(0, 1))*r*.86
        s = uni(.14, .34)*r
        chunk(x+cos(t)*q, y+sin(t)*q*.74, z-10, s, s*.8, uni(12, 34), top, uni(0, 90), .8)
    for i in range(n):
        t = tau*(i+uni(-.3, .3))/n
        q = r*uni(.5, .98)
        a = (x+cos(t)*q, y+sin(t)*q*.74, z-h*.3)
        drop = uni(.3, .85)*h
        limb([a, (a[0]+uni(-24, 24), a[1]-uni(0, 16), a[2]-drop*.55), (a[0]+uni(-40, 40), a[1]-uni(0, 20), a[2]-drop)], [7, 5, 1], bark, 5)


def mooring(x, y, s=1.):
    """An iron ring set in a block of dressed stone."""
    for i in range(3):
        chunk(x, y, i*36*s-14, (150-i*28)*s, (130-i*24)*s, 38*s, stone, uni(-4, 4), .94)
    with at(x, y, 96*s, rx=70):
        hoop(0, 0, 0, 30*s, 12*s, 12*s, iron, 9)
    solid(x, y, 140*s, 120*s, 100*s)


def fell0():
    """The winch crag rose with the rain and tore half its chains out."""
    islet(0, 80, 640, 640, 460)
    islet(-820, 30, 420, 210, 220)
    islet(800, 120, 760, 190, 210)
    # Springs still run off the edge.
    with glow():
        for x, y, z, d in ((-300, -300, 610, 300), (330, -270, 610, 250), (-760, -110, 400, 160)):
            for i in range(9):
                q = i/9
                box(x+uni(-5, 5), y-20*q, z-d*q, 34*(1-q*.7), 14, d/9*(1-q*.45), ['7fc6d8', 'a5dde8', '65b2c8'])
    # The winch house and its broken mast.
    for i in range(8):
        for j in (0, 1):
            for k in range(3):
                up(-120+(i-3.5)*62, 180+j*250, 640+k*62, 60, 60, 61, pumice+stone)
    for s in sides:
        for j in range(3):
            for k in range(3):
                up(-120+s*217, 240+j*62, 640+k*62, 60, 60, 61, pumice+stone)
    up(-120, 146, 640, 120, 14, 150, dark)
    for i in range(6):
        for s in sides:
            with at(-120+s*(26+i*40), 306, 940-i*28, ry=s*35):
                box(0, 0, 0, 54, 420, 16, ['8a5a34', '7a4d30', '9a6a3c'])
    wheel(210, 100, 780, 130, 44, oak, 8, 'y', 24, 14)
    wheel(210, 60, 780, 60, 60, iron, 6, 'y', 12, 10)
    for s in sides:
        beam((210+s*110, 150, 620), (210, 150, 800), 26, oak)
    # Mast, snapped, with the chain running from its head.
    rod((120, 260, 620), (150, 250, 1130), 44, 34, oak, 9)
    rod((150, 250, 1130), (210, 235, 1250), 34, 6, ['c99a5c', 'b08a5a'], 7)
    for z in (760, 900, 1040):
        t = (z-620)/510
        hoop(120+30*t, 260-10*t, z, 42-8*t, 12, 26, iron, 9)
    beam((-40, 240, 1010), (320, 250, 1050), 24, oak)
    with at(300, 246, 1130, ry=62):
        rod((0, 0, 0), (0, 0, 420), 30, 20, oak, 8)
        hoop(0, 0, 200, 32, 12, 24, iron, 8)
    chain((150, 250, 1090), (-860, -300, 90), 90, 66)
    chain((330, 60, 800), (900, -330, 90), 60, 66)
    chain((-420, -200, 520), (-560, -360, 90), 0, 58)
    chain((470, -160, 520), (520, -400, 120), 0, 58)
    chain((-640, 90, 560), (-690, 40, 440), 20, 40)
    chain((640, 120, 600), (690, 130, 700), 10, 40)
    # A great kite has wrapped itself round the wreck of the mast, another flies on.
    with at(-330, 30, 1070, ry=-24, rx=-20):
        kite(620, kitecloth, 'f0dcae', 7)
    line((-330, 30, 1040), (130, 250, 1080), 30, 7, rope, 5)
    with at(620, 200, 1220, ry=26, rx=-24):
        kite(380, ['3a7f86', '46919a', '2f6d74'], 'f0dcae', 6)
    line((620, 200, 1200), (330, 250, 1080), 24, 6, rope, 5)
    for x, y in ((-860, -300), (900, -330), (-560, -370), (520, -410)):
        mooring(x, y, 1.25)
    # What is left on the ground: the socket the hill came out of.
    for i in range(20):
        t = tau*i/20+uni(-.1, .1)
        if 240 < math.degrees(t) % 360 < 300:
            continue
        chunk(cos(t)*uni(430, 560), 90+sin(t)*uni(260, 330), -20, uni(110, 190), uni(90, 150), uni(60, 150), pumice+loam, uni(0, 90), .7)
    lathe(0, 90, -16, [(0, 470), (20, 440)], ['5c4c39', '66553f'], 16, sy=.62)
    for i in range(12):
        chunk(uni(-330, 330), uni(-100, 260), 0, uni(40, 90), uni(30, 70), uni(16, 40), pumice, uni(0, 90), .7)
    with glow():
        lathe(60, 100, 4, [(0, 190), (3, 186)], ['4f98ac', '5aa6ba'], 12, sy=.5)
    for x, y, h, r in ((-420, 120, 150, 90), (430, 180, 190, 110), (-300, -90, 90, 60), (380, -60, 80, 60)):
        limb([(x, y, 640), (x+8, y, 640+h)], [16, 8], bark, 6)
        for i in range(6):
            t = i*2.4
            chunk(x+cos(t)*r*.4, y+sin(t)*r*.4, 640+h-30+i*8, r*.8, r*.8, r*.5, leaf, uni(0, 90), .7)
    light(-120, 120, 720, 'ffbd4e')
    for s in sides:
        solid(s*440, 120, 300, 420, 160)
    solid(0, 330, 700, 160, 160)


def fell1():
    """A mooring mast that lost."""
    for k in range(3):
        for i in range(8):
            t = tau*(i+.5*(k % 2))/8
            chunk(cos(t)*(130-k*16), sin(t)*(130-k*16), k*52-20, 104, 84, 54, stone, 90+math.degrees(t), .94)
    rod((0, 0, 20), (26, 0, 560), 50, 38, oak, 9)
    for i in range(5):
        t = tau*i/5
        beam((26+cos(t)*22, sin(t)*22, 550), (30+cos(t)*30, sin(t)*30, 620+uni(-20, 60)), 20, ['c99a5c', 'b08a5a'], 14, .15)
    for z in (150, 290, 430):
        hoop(26*z/560, 0, z, 47-z*.018, 13, 28, iron, 9)
    for t in (0, 2.1, 4.2):
        beam((cos(t)*170, sin(t)*150, -10), (10+cos(t)*36, sin(t)*36, 240), 28, oak)
    # The head came down beside it with the pulley still on.
    with at(150, -110, 40, rz=-28, ry=82):
        rod((0, 0, -30), (0, 0, 420), 36, 28, oak, 8)
        for z in (60, 320):
            hoop(0, 0, z, 38, 12, 26, iron, 8)
        beam((-150, 0, 350), (150, 0, 350), 26, oak)
        wheel(0, 60, 350, 74, 22, iron, 6, 'y', 14, 10)
    chain((20, -40, 420), (-300, -210, 40), 60, 48)
    chain((-300, -210, 24), (-190, -300, 14), 0, 48)
    mooring(-310, -200, .9)
    chain((40, -30, 500), (120, -90, 170), 0, 48)
    f = lambda u, v: (30-u*230, -18-26*sin(u*4+v), 470-v*130*(1-u*.4)-u*70)
    cloth(f, 6, 3, lambda i, j: 'f0dcae' if j == 1 else kitecloth if (i+j) % 5 else shade(kitecloth, .8))
    scree(60, 90, 190, 16, pumice, 24, 70, .6)
    solid(0, 0, 270, 270, 400)
    solid(330, -190, 420, 170, 120)


def fell2():
    """A kite the size of a barn, down in the grass with its ballast still tied on."""
    with at(0, 60, 400, rz=9, rx=-34, ry=24):
        kite(980, kitecloth, 'f0dcae', 5)
        # Eyes, painted to frighten birds.
        for s in sides:
            with at(s*120, -118, 110, rx=90):
                lathe(0, 0, -14, [(0, 58), (8, 56)], cream, 12)
                lathe(0, 0, -6, [(0, 34), (8, 32)], '2a2230', 10)
    for p, q in (((-300, 120, 520), (-390, -60, 16)), ((330, 60, 330), (420, -120, 16)), ((-40, -30, 480), (-150, -230, 16))):
        line(p, q, 26, 9, rope, 6)
        lathe(q[0], q[1], -10, [(0, 40), (30, 50), (64, 40), (74, 18)], pumice, 8)
        hoop(q[0], q[1], 18, 50, 7, 10, rope, 8)
        solid(q[0], q[1], 100, 100, 70)
    for x, y in ((190, 210), (-250, 250), (60, 260)):
        beam((x, y, -10), (x*.8, y-90, 330), 24, oak)
    for i in range(9):
        t = uni(0, tau)
        chunk(cos(t)*300, 90+sin(t)*170, -10, uni(60, 130), uni(50, 100), uni(24, 60), pumice+moss[:2], uni(0, 90), .7)
    solid(120, 40, 420, 260, 300)
    solid(-200, 150, 260, 200, 400)


# ---- Rain Without Ground --------------------------------------------------------------------------------------------

temple = ['7d8a80', '8b978b', '6f7c74', '99a295']
wet = ['5f7069', '6a7c74', '54645e']
water = ['5fb4c4', '86d0da', '4a9fb4', 'a8e2e6']
lacquer, jadeite = ['a8372f', 'b8443a'], ['3f8f7c', '4a9f8a', '35806e']


def hanging(x, y, z, drop, r, n=22):
    """Water that stopped halfway down: a rope of it above, then loose drops, waiting."""
    with glow():
        for i in range(n):
            q = (i+.5)/n
            s = r*(1.1-.75*q)*uni(.7, 1.25)
            a, b = uni(-1, 1)*r*(.15+q*1.3), uni(-1, 1)*r*(.15+q*1.1)
            h = s*uni(1.1, 2.2)
            lathe(x+a, y+b, z-drop*q-h/2, [(0, s*.12), (h*.34, s*.5), (h, s*.06)], water, 5, cap=False)


def pagoda_roof(x, y, z, w, d, rise, c, eave=70):
    """Hipped tiles with upturned corners."""
    n = 5
    for k in range(n):
        q0, q1 = k/n, (k+1)/n
        a, b = (w/2+eave)*(1-q0)+w*.1*q0, (w/2+eave)*(1-q1)+w*.1*q1
        e, g = (d/2+eave)*(1-q0)+d*.1*q0, (d/2+eave)*(1-q1)+d*.1*q1
        h0, h1 = z+rise*q0**1.5, z+rise*q1**1.5
        m = 7-k
        lift = 34*(1-q0)**3
        up0 = 34*(1-q1)**3
        for s in sides:
            for i in range(m):
                u0, u1 = 2*i/m-1, 2*(i+1)/m-1
                l = lambda u, v: v*abs(u)**3
                p = [(x+a*u0, y+s*e, h0+l(u0, lift)), (x+a*u1, y+s*e, h0+l(u1, lift)), (x+b*u1, y+s*g, h1+l(u1, up0)), (x+b*u0, y+s*g, h1+l(u0, up0))]
                poly(p if s < 0 else p[::-1], c)
                p = [(x+s*a, y+e*u0, h0+l(u0, lift)), (x+s*a, y+e*u1, h0+l(u1, lift)), (x+s*b, y+g*u1, h1+l(u1, up0)), (x+s*b, y+g*u0, h1+l(u0, up0))]
                poly(p if s > 0 else p[::-1], c)
    a, e = w/2+eave, d/2+eave
    poly([(x-a, y-e, z), (x-a, y+e, z), (x+a, y+e, z), (x+a, y-e, z)], '5b3a2c')
    for i in sides:
        for j in sides:
            beam((x+i*a, y+j*e, z+30), (x+i*(a+26), y+j*(e+26), z+62), 14, gold)
    chunk(x, y, z+rise-6, w*.24, d*.24, 40, lacquer, 0, .8)
    chunk(x, y, z+rise+30, 34, 34, 70, gold, 45, .2)


def fern(x, y, z, s=60):
    for i in range(7):
        t = tau*i/7+uni(-.2, .2)
        a, b = cos(t), sin(t)
        sheet([(x, y, z), (x+a*s*.5-b*s*.14, y+b*s*.5+a*s*.14, z+s*.5), (x+a*s, y+b*s, z+s*.24), (x+a*s*.5+b*s*.14, y+b*s*.5-a*s*.14, z+s*.5)], moss)


def rain0():
    """Five terraces climb to a shrine, and the monsoon hangs over all of it."""
    w, d, h, y = 2100, 900, 118, 130
    z = -20
    for k in range(5):
        ww, dd = w-k*330, d-k*130
        top = (k+1)*h
        n = round(ww/150)
        yy = y+k*30
        up(0, yy, z, ww-30, dd-30, top-z-6, wet)
        for i in range(n):
            x = (i+.5)*ww/n-ww/2
            if abs(x) < 170:
                continue
            for r in range(2):
                box(x+uni(-3, 3), yy-dd/2+14+uni(-4, 4), top-h+30+r*52, ww/n-3, 50, 51, temple)
            up(x, yy-dd/2+22, top-14, ww/n-2, 90, 24, shade(temple, 1.08))
            if i % 3 == 1:
                box(x, yy-dd/2-14, top-h+50, 44, 10, 44, jadeite)
                box(x, yy-dd/2-20, top-h+50, 18, 8, 18, gold)
        for s in sides:
            for i in range(max(2, round(dd/170))):
                m = max(2, round(dd/170))
                up(s*(ww/2-20), yy+(i+.5)*dd/m-dd/2, top-h, 60, dd/m-3, h, temple)
                up(s*(ww/2-24), yy+(i+.5)*dd/m-dd/2, top-14, 84, dd/m-3, 24, shade(temple, 1.08))
        # Channels that used to carry the water down.
        for s in sides:
            up(s*(ww/2-130), yy-dd/2-2, top-h, 74, 34, h, wet)
            with glow():
                for i in range(4):
                    box(s*(ww/2-130)+uni(-6, 6), yy-dd/2-26, top-14-i*26, 46-i*9, 14, 24, water)
                up(s*(ww/2-130), yy-dd/2+80, top+8, 58, 130, 4, water)
            for i in range(3):
                x = s*uni(230, ww/2-190)
                fern(x, yy-dd/2+uni(30, 60), top+6, uni(50, 80))
            ivy(s*(ww/2-60-uni(0, 160)), yy-dd/2-20, top+4, h*uni(.7, 1.1), leaf, 40)
        z = top-8
    # The great stair.
    for i in range(20):
        q = i/20
        yy = -390+q*560
        up(0, yy, -20 if i < 2 else i*29.5-50, 270, 31, (i+1)*29.5+20-(0 if i < 2 else i*29.5-30), temple)
        if i % 4 == 3:
            for s in sides:
                up(s*160, yy, -20, 56, 62, (i+1)*29.5+60, wet)
                chunk(s*160, yy, (i+1)*29.5+40, 60, 60, 34, temple, 0, .7)
    for s in sides:
        # Serpents guard the foot of it.
        limb([(s*210, -380, -10), (s*226, -430, 60), (s*206, -440, 160), (s*196, -470, 214)], [40, 38, 32, 28], jadeite, 7)
        chunk(s*196, -498, 196, 66, 88, 48, jadeite, 0, .84)
        for i in range(4):
            beam((s*196+(i-1.5)*22, -466, 236), (s*196+(i-1.5)*36, -440, 290), 13, gold, tip=.2)
        with glow():
            for t in sides:
                box(s*196+t*20, -544, 226, 12, 8, 11, 'ffd86a')
        # Bronze pump pipes that ended the world here.
        rod((s*760, -120, -20), (s*760, -120, 470), 50, 50, ['4f8a80', '5a968b', '477c73'], 10)
        for zz in (100, 270, 430):
            hoop(s*760, -120, zz, 52, 20, 30, brass, 10)
        limb([(s*760, -120, 460), (s*740, -130, 560), (s*650, -140, 620), (s*560, -140, 600)], [50, 50, 48, 60], ['4f8a80', '5a968b', '477c73'], 10)
        hanging(s*545, -150, 560, 420, 60, 24)
        hanging(s*930, 60, 1100, 560, 70, 26)
        lantern(s*250, 40, 640, 1.9)
    # The shrine at the top.
    zt = 5*h
    yy = y+150
    for i in range(4):
        for s in sides:
            x = (i-1.5)*150
            rod((x, yy+s*140, zt), (x, yy+s*140, zt+230), 21, 19, lacquer, 8)
            chunk(x, yy+s*140, zt, 56, 56, 26, stone, 0, .8)
    up(0, yy+130, zt, 470, 20, 220, shade(lacquer, .8))
    up(0, yy, zt+226, 560, 370, 24, dark)
    pagoda_roof(0, yy, zt+246, 520, 330, 150, jadeite, 90)
    up(0, yy, zt+390, 230, 150, 70, lacquer)
    pagoda_roof(0, yy, zt+452, 230, 150, 130, jadeite, 60)
    # A great drum of still water where the image should be.
    with glow():
        lathe(0, yy, zt+30, [(0, 20), (40, 62), (100, 74), (150, 50), (180, 8)], water, 9)
    light(0, yy-150, zt+120, '8fe4ec')
    lathe(0, yy, zt, [(0, 90), (24, 80), (34, 50)], [[gold], [brass]], 10)
    for x, yq, zz, dr, r in ((-330, -60, 1080, 380, 46), (330, -40, 1120, 420, 50), (0, -330, 1000, 300, 44), (-620, 200, 1220, 460, 56), (640, 220, 1200, 440, 54)):
        hanging(x, yq, zz, dr, r, 18)
    for i in range(14):
        x = uni(-1000, 1000)
        if abs(x) > 260:
            boulder(x, uni(-420, -350), uni(50, 110), temple, pick(moss), .7)
    solid(0, 150, 1440, 820, 560)
    for s in sides:
        solid(s*620, 150, 860, 860, 116)
        solid(s*760, -120, 120, 120, 480)
        solid(s*205, -440, 90, 170, 240)


def rain1():
    """A pump wheel tipped out of its housing, still holding the last of its lift."""
    bronze = ['4f8a80', '5a968b', '477c73', '6aa598']
    for i in range(7):
        for k in range(3-(i % 2)):
            up((i-3)*78, 110, k*70-20, 76, 110, 71, temple)
    up(0, 40, -20, 560, 260, 40, wet)
    with at(0, 0, 330, rx=0, ry=-16):
        with at(rx=90):
            hoop(0, 0, -50, 290, 46, 100, bronze, 18)
            hoop(0, 0, -60, 318, 12, 120, brass, 18)
        for i in range(9):
            t = tau*i/9
            beam((cos(t)*40, 0, sin(t)*40), (cos(t)*280, 0, sin(t)*280), 30, bronze, 70)
            if i != 7:
                with at(cos(t+.3)*330, 0, sin(t+.3)*330, ry=-math.degrees(t+.3)):
                    chunk(0, 0, -36, 70, 120, 66, brass, 0, 1.2)
        rod((0, -90, 0), (0, 160, 0), 60, 60, brass, 10)
        rod((0, -104, 0), (0, -88, 0), 30, 44, gold, 8)
    for s in sides:
        beam((s*250, 130, -10), (s*30, 130, 340), 44, oak)
    hanging(-280, -40, 820, 560, 60, 26)
    hanging(250, -30, 700, 380, 50, 18)
    hanging(20, -80, 260, 200, 36, 10)
    for x, y in ((-260, -120), (270, -100), (-120, -140)):
        boulder(x, y, uni(70, 110), temple, pick(moss), .7)
        fern(x+60, y+10, 0, 70)
    ivy(-150, 40, 190, 120, leaf, 40)
    ivy(150, 40, 190, 150, leaf, 40)
    light(-280, -60, 420, '8fe4ec')
    solid(0, 40, 460, 230, 200)
    solid(0, 0, 300, 140, 640)


def rain2():
    """A mooring stone: rafts tied up to it when there was a tide."""
    tiers(0, 0, [(250, 26), (190, 58)], temple, 10, .9)
    lathe(0, 0, 56, [(0, 84), (60, 60), (210, 52), (240, 110), (290, 170), (306, 172), (300, 140), (272, 120)], [temple, temple, temple, wet, temple, temple, wet], 10)
    for i in range(10):
        t = tau*i/10
        beam((cos(t)*96, sin(t)*96, 282), (cos(t)*196, sin(t)*196, 352), 44, temple, 18, .4)
    hoop(0, 0, 180, 60, 14, 26, gold, 10)
    with glow():
        lathe(0, 0, 330, [(0, 130), (4, 126)], water, 10)
        lathe(0, 0, 330, [(0, 60), (90, 26), (200, 20), (300, 40), (330, 12)], water, 7)
    hanging(0, 0, 900, 420, 80, 24)
    light(0, -120, 400, '8fe4ec')
    # A raft, tied and hanging a hand above dry ground.
    with at(330, -90, 34, rz=-16, ry=-5):
        for i in range(6):
            rod(((i-2.5)*38, -130, 0), ((i-2.5)*38+uni(-4, 4), 130+uni(-12, 12), 0), 19, 18, bark, 7)
        for s in sides:
            beam((-116, s*90, 20), (116, s*90, 20), 14, oak)
        beam((70, 60, 10), (76, 64, 270), 13, bark)
        lantern(92, 40, 236, 1.3)
        beam((76, 64, 262), (94, 38, 262), 8, bark)
        crate(-60, 40, 26, 60)
    line((232, -40, 60), (120, -60, 120), 20, 9, rope, 4)
    for x, y in ((-220, -110), (-240, 90), (180, 190)):
        boulder(x, y, uni(60, 100), temple, pick(moss), .7)
        fern(x+50, y-20, 0, 74)
    ivy(-60, -92, 230, 170, leaf, 30)
    ivy(70, -90, 210, 120, leaf, 26)
    solid(0, 0, 300, 280, 330)
    solid(330, -90, 260, 280, 60)


# ---- The Unheard Mile -----------------------------------------------------------------------------------------------

slate = ['4d5568', '5a6378', '434a5c', '667086']
walnut = ['4b3a3a', '5a4644', '413233']
spine = ['6f8fa8', '9aa9b8', '3f5f78', 'd9d3c2', '7a5f6e', '4f7f86', 'c2b8a0', '58688f']


def stack(w, h, bays, rows, d=130, z=0, fill=.93):
    """Shelves of records facing south, drawn around the middle of their back edge."""
    up(0, d*.36, z, w, d*.3, h, slate)
    for i in range(bays+1):
        up(-w/2+w*i/bays, 0, z, 22, d, h, walnut)
    for k in range(rows+1):
        up(0, 0, z+(h-18)*k/rows, w+22, d, 18, walnut)
    bw, bh = w/bays, (h-18)/rows
    for i in range(bays):
        for k in range(rows):
            x, zz = -w/2+bw*(i+.5), z+bh*k+18
            if uni(0, 1) > fill:
                box(x, 0, zz+bh*.36, bw-24, d*.6, bh*.72, '1c1c26')
                continue
            n = rand(3, 5)
            for j in range(n):
                bh2 = (bh-24)*uni(.66, .96)
                up(x+(j-(n-1)/2)*(bw-28)/n, -d*.16+uni(-9, 5), zz, (bw-28)/n-2, d*.56, bh2, spine)
    return bh


def horn(x, y, z, s, c=(brass, 'c98a50', 'a96c3c')):
    """A listening trumpet, open to the south."""
    p = [(0, .1), (.35, .13), (.7, .22), (1., .4), (1.22, .68), (1.32, 1.)]
    n = 12
    rows = [[(x+cos(tau*(i+.5)/n)*r*s, y-q*s, z+sin(tau*(i+.5)/n)*r*s+(1.32-q)**2*s*.24) for i in range(n)] for q, r in p]
    for a, b in zip(rows, rows[1:]):
        for i in range(n):
            sheet((a[i-1], a[i], b[i], b[i-1]), list(c))
    for i in range(n):
        beam(rows[-1][i-1], rows[-1][i], s*.06, gold)
    poly(rows[1], '16141c')


def mile0():
    """The archive of a sound nobody has made yet."""
    for k, (ww, h) in enumerate(((2100, 24), (1960, 50))):
        n = 14
        for i in range(n):
            up((i+.5)*ww/n-ww/2, 60, -20, ww/n-3, 640-k*80, h+20, slate)
    # Five leaning faces in a shallow curve, the tallest in the middle.
    for x, y, rz, w, h, b, r in ((0, 190, 0, 520, 940, 4, 6), (-520, 130, 16, 460, 700, 4, 5), (520, 130, -16, 460, 740, 4, 5), (-900, -60, 40, 360, 460, 3, 4), (900, -60, -40, 360, 420, 3, 4)):
        with at(x, y, 46, rz=rz):
            stack(w, h, b, r, 150)
            up(0, 0, h, w+80, 200, 34, slate)
            up(0, 6, h+34, w+20, 160, 26, walnut)
            for i in range(3 if w > 400 else 2):
                m = 3 if w > 400 else 2
                chunk((i-(m-1)/2)*w/m, 0, h+52, w/m*1.1, 190, uni(40, 64), snow, uni(-5, 5), .72)
            for s in sides:
                chunk(s*(w/2+20), -20, 0, 74, 200, h+40, slate, 0, .94)
                chunk(s*(w/2+20), -20, h+36, 88, 210, 30, slate, 0, .8)
                chunk(s*(w/2+20), -20, h+62, 70, 150, 26, snow, 0, .7)
            up(0, -96, -4, w+60, 60, 22, slate)
    # The great horn, packed with snow, and two that turned away.
    box(0, 60, 660, 250, 60, 250, slate)
    horn(0, 90, 640, 270)
    chunk(0, -250, 392, 270, 110, 110, snow, 4, .7)
    for s in sides:
        with at(s*560, 40, 470, rz=s*-14):
            horn(0, 60, 0, 130)
        # Lamps with no warmth in them.
        up(s*300, -170, 40, 30, 30, 220, walnut)
        lantern(s*300, -170, 286, 2., 'a9d8ff')
        with at(s*300, -90, 46, rx=-11):
            for t in sides:
                beam((t*32, 0, 0), (t*32, 0, 640), 13, oak)
            for i in range(14):
                beam((-32, 0, 26+i*44), (32, 0, 26+i*44), 9, oak)
        for i in range(5):
            drift(s*uni(300, 1000), uni(-190, -40), uni(180, 300), uni(120, 200), uni(30, 70))
        # Glass reeds took root in the broken records.
        with glow():
            for i in range(7):
                x, y = s*uni(640, 1000), uni(-300, -180)
                crystal((x, y, -10), (x+uni(-14, 14), y, uni(100, 230)), uni(6, 10), ['7fc4d6', 'a8e0ea', '5fa9c0'], 5, .3)
    # The reading table, one chair, one open book.
    up(0, -200, 50, 260, 120, 16, walnut)
    for s in sides:
        up(s*104, -200, 40, 24, 96, 90, walnut)
    up(0, -200, 122, 280, 136, 16, walnut)
    for s in sides:
        with at(s*34, -206, 142, ry=s*-10):
            box(0, 0, 0, 66, 80, 8, 'ece4d2')
        up(s*104, -196, 138, 34, 50, 26+12*(s > 0), spine)
    for i in range(30):
        x = uni(-900, 900)
        if abs(x) > 150:
            chunk(x, uni(-320, -190), 0, uni(40, 70), uni(28, 46), uni(8, 14), spine, uni(0, 90), 1)
    drift(-420, 330, 500, 160, 200)
    drift(430, 330, 520, 160, 180)
    drift(0, 340, 460, 120, 240)
    solid(0, 190, 620, 240, 1000)
    for s in sides:
        solid(s*520, 130, 520, 260, 740)
        solid(s*880, -60, 330, 330, 440)
        solid(s*300, -130, 100, 130, 300)
    solid(0, -200, 290, 140, 140)


def mile1():
    """One shelf of the Mile, leaning on its own spilled years."""
    with at(-40, 40, 0, ry=-9, rx=4):
        stack(330, 640, 3, 5, 130, 0, .8)
        up(0, 0, 640, 400, 180, 32, slate)
        chunk(-40, 0, 668, 280, 176, 56, snow, 4, .7)
        chunk(130, 0, 668, 130, 160, 34, snow, -6, .7)
        for s in sides:
            up(s*184, -6, -40, 44, 170, 690, slate)
    chunk(-270, 60, -20, 150, 180, 250, slate, 12, .7)
    for i in range(34):
        t = uni(0, tau)
        r = uni(20, 210)
        chunk(150+cos(t)*r, -60+sin(t)*r*.7, max(0, 90-r*.6), uni(44, 76), uni(30, 50), uni(10, 18), spine, uni(0, 90), 1)
    with glow():
        for i in range(8):
            x, y = uni(110, 300), uni(-160, 10)
            crystal((x, y, -10), (x+uni(-16, 16), y, uni(110, 260)), uni(7, 11), ['7fc4d6', 'a8e0ea', '5fa9c0'], 5, .3)
    light(200, -110, 130, '9fdcea')
    drift(-190, -70, 280, 180, 70)
    drift(190, 110, 330, 170, 90)
    drift(-20, 150, 420, 130, 120)
    solid(-50, 40, 440, 190, 640)
    solid(170, -20, 260, 170, 90)


def mile2():
    """A bell of glass with its tongue taken out, so that it could not be blamed."""
    for s in sides:
        for k in range(4):
            chunk(s*210, 0, k*56-20, 150-k*14, 170-k*18, 58, slate, uni(-3, 3), .94)
        beam((s*210, 0, 190), (s*176, 0, 620), 48, walnut)
        beam((s*230, 90, 190), (s*182, 10, 470), 24, walnut)
        beam((s*230, -90, 190), (s*182, -10, 470), 24, walnut)
        for z in (260, 420, 580):
            hoop(s*(210-34*(z-190)/430), 0, z, 34, 12, 22, iron, 6)
        chunk(s*210, 0, 200, 110, 130, 20, snow, 6, .6)
    beam((-290, 0, 634), (290, 0, 634), 60, walnut, 66)
    for i in range(3):
        chunk((i-1)*180, 0, 662, 190, 90, 34, snow, uni(-5, 5), .7)
    chain((0, 0, 610), (0, 0, 540), 0, 40)
    glass = ['8fc3d2', 'a9d9e2', '76afc2', 'c2e8ec']
    lathe(0, 0, 230, [(0, 150), (26, 138), (90, 112), (190, 92), (260, 74), (300, 30), (312, 22)], glass, 12)
    hoop(0, 0, 226, 150, 18, 20, brass, 12)
    hoop(0, 0, 400, 100, 10, 14, brass, 12)
    lathe(0, 0, 226, [(0, 132), (3, 130)], '1c2230', 12)
    # The crack, and light in it.
    with glow():
        for a, b in (((-40, -140, 240), (-10, -122, 300)), ((-10, -122, 300), (-34, -110, 360)), ((-34, -110, 360), (4, -98, 430)), ((-10, -122, 300), (30, -114, 340))):
            beam((a[0], a[1]-6, a[2]), (b[0], b[1]-6, b[2]), 9, 'd9fbff', 6)
    light(0, -160, 320, 'a9e6f2')
    with at(130, -170, 14, rz=30):
        rod((-90, 0, 14), (60, 0, 14), 9, 9, iron, 6)
        lathe(84, 0, -8, [(0, 12), (20, 27), (44, 12)], iron, 8)
    for i in range(10):
        chunk(uni(-240, 40), uni(-220, -110), 0, uni(44, 70), uni(30, 46), 12, spine, uni(0, 90), 1)
    drift(-200, 120, 340, 180, 80)
    drift(180, 120, 340, 180, 66)
    drift(-300, -60, 170, 160, 40)
    for s in sides:
        solid(s*215, 0, 160, 210, 620)
    solid(0, 0, 230, 230, 340, 220)


# ---- The Long Break -------------------------------------------------------------------------------------------------

firebrick = ['7c4232', '8f4a35', '6d3a2e', '9a5540', '5f3630']
lava = ['ff7a26', 'ffa23c', 'f4511e', 'ffd06a']


def seam(points, w=26, z=0):
    """A crack in black glass with the fire showing."""
    for a, b in zip(points, points[1:]):
        with glow():
            beam((a[0], a[1], z), (b[0], b[1], z), w, lava, 10)
        d = Vector((b[0]-a[0], b[1]-a[1], 0)).normalized()
        n = Vector((-d.y, d.x, 0))*(w*.5+15)
        for s in sides:
            beam((a[0]+s*n.x, a[1]+s*n.y, z), (b[0]+s*n.x, b[1]+s*n.y, z), 34, basalt, uni(16, 40))


def columns(x, y, r, h, n, c=basalt, size=62):
    """Six-sided basalt, tallest at the middle."""
    for i in range(n):
        t, q = i*2.4, r*sqrt(i/n)
        s = size*uni(.82, 1.12)
        z = h*(1-.62*(q/r)**1.3)*uni(.82, 1.1)
        a, b = x+cos(t)*q, y+sin(t)*q*.8
        lathe(a, b, -24, [(0, s*.6), (z+18, s*.58), (z+26, s*.46)], c, 6)


def break0():
    """The oldest kiln on the coast. The sea has been trying to put it out since the Break."""
    lathe(0, 80, -20, [(0, 1080), (30, 1020), (52, 860), (58, 700)], [basalt, basalt, shade(basalt, .9)], 22, sy=.52)
    prof = [430, 450, 456, 452, 440, 420, 396, 366, 334, 300, 268, 240, 222]
    n, course = 22, 86
    for k, r in enumerate(prof):
        for i in range(n):
            t = tau*(i+.5*(k % 2))/n
            a = math.degrees(t)
            front = abs((a-270+180) % 360-180)
            # The mouth split upwards when the shell failed.
            if front < (40 if k < 4 else 40-(k-3)*5.4+4*sin(k*2)):
                continue
            if k > 9 and 20 < a < 20+(k-9)*52:
                continue
            c = firebrick if uni(0, 1) < .9 else ['3a2a2c', 'b06a4a']
            with at(cos(t)*r, 150+sin(t)*r*.86, 40+k*course, rz=a):
                box(uni(-7, 7), 0, course/2, 74, tau*r/n*.98, course-3, c)
    # Molten light fills the inside.
    up(0, 200, 40, 620, 420, 6, '2a1a1c')
    with glow():
        lathe(0, 160, 44, [(0, 330), (8, 320)], lava, 14, sy=.84)
        for i in range(13):
            t = uni(0, tau)
            q = uni(40, 260)
            chunk(cos(t)*q, 190+sin(t)*q*.7, 50, uni(50, 110), uni(50, 90), uni(40, 200), lava, uni(0, 90), .4)
        for i in range(7):
            t = math.radians(200+i*23)
            box(cos(t)*330, 330-i*4, 300+uni(-140, 260), 40, 40, uni(80, 200), lava[2])
    for i in range(12):
        t = uni(0, tau)
        chunk(cos(t)*250, 180+sin(t)*190, 46, uni(60, 120), uni(50, 90), uni(20, 50), basalt, uni(0, 90), .7)
    # Iron bands: the second has sprung, the rivets are what you strike.
    for z, r, arc in ((166, 470, (-.13, .63)), (560, 424, (-.06, .54)), (892, 296, (.0, .5))):
        with at(0, 150, z):
            hoop(0, 0, 0, r, 26, 46, iron, 18, arc, .86)
            for i in range(9):
                t = tau*(arc[0]+(arc[1]-arc[0])*(i+.5)/9)
                chunk(cos(t)*(r+18), sin(t)*(r+18)*.86, 8, 30, 30, 30, brass, math.degrees(t), .7)
    beam((-300, -170, 580), (-470, -330, 420), 46, iron, 24)
    beam((-470, -330, 420), (-540, -410, 220), 46, iron, 24)
    # Buttresses and stoke holes.
    for s in sides:
        for k in range(5):
            chunk(s*(470-k*18), -60, 30+k*84, 170-k*22, 210-k*26, 88, firebrick, s*18, .94)
        with at(s*590, 60, 40, rz=s*50):
            for k in range(3):
                for t in sides:
                    chunk(t*96, 0, k*60, 64, 120, 62, firebrick, 0, 1)
            arch(0, 0, 180, 92, 54, 120, firebrick, 7)
            with glow():
                up(0, 24, 0, 130, 30, 200, lava)
        light(s*600, -20, 150, 'ff8a3a')
        # The rim of black glass, new every tide.
        columns(s*820, 160, 210, 420, 15)
        columns(s*980, -90, 150, 240, 10)
        columns(s*640, 330, 180, 360, 9)
    # The spill runs out through the split and divides.
    with glow():
        for i in range(8):
            q = i/8
            up(sin(i*.9)*26, -120-i*52, 34-q*30, 250-q*110+uni(-20, 20), 58, 16, lava)
    seam([(-90, -500), (-260, -560), (-420, -500), (-640, -480), (-800, -380)], 34, 14)
    seam([(90, -500), (230, -540), (430, -470), (600, -440), (830, -330)], 34, 14)
    seam([(-420, -500), (-460, -380), (-600, -300)], 22, 18)
    seam([(430, -470), (470, -350), (640, -260)], 22, 18)
    for i in range(16):
        x = uni(-560, 560)
        if abs(x) > 170:
            chunk(x, uni(-420, -260), 0, uni(60, 130), uni(50, 100), uni(30, 80), basalt+firebrick[:2], uni(0, 90), .7)
    light(0, -180, 260, 'ff8a3a')
    light(0, 160, 700, 'ff7a26')
    solid(0, 330, 840, 460, 1000)
    for s in sides:
        solid(s*400, 30, 330, 480, 700)
        solid(s*820, 160, 420, 360, 330)
        solid(s*980, -90, 280, 260, 180)


def break1():
    """A fin of new basalt with the old fire behind it."""
    columns(-60, 60, 250, 640, 22, size=74)
    columns(250, 40, 150, 340, 10, size=66)
    columns(-330, 20, 130, 260, 8, size=62)
    with glow():
        for a, b in (((-90, -150, 20), (-60, -146, 170)), ((-60, -146, 170), (-110, -120, 300)), ((-60, -146, 170), (10, -124, 260)), ((150, -80, 10), (176, -76, 170)), ((-250, -84, 0), (-262, -80, 130))):
            beam(a, b, 24, lava, 60)
    seam([(-300, -190), (-120, -230), (60, -200), (260, -220)], 24, 8)
    light(-60, -210, 150, 'ff8a3a')
    scree(0, -190, 280, 16, basalt, 24, 60, .3)
    solid(-60, 60, 460, 360, 480)
    solid(260, 40, 260, 230, 260)
    solid(-330, 20, 220, 200, 200)


def break2():
    """A relief stack from the old works, leaning, its plates sprung."""
    lathe(0, 40, -20, [(0, 230), (60, 214), (64, 170), (110, 160)], [firebrick, firebrick, shade(firebrick, .8)], 12)
    plate = ['4a4650', '56515c', '3e3a45', '6a5a58']
    with at(0, 40, 80, ry=9):
        lathe(0, 0, 0, [(0, 120), (150, 112), (300, 104), (450, 98), (600, 92), (640, 118), (690, 122)], [plate], 10)
        for z, r in ((0, 122), (146, 114), (296, 106), (446, 100), (590, 96)):
            hoop(0, 0, z, r, 18, 26, iron, 10)
            for i in range(10):
                t = tau*(i+.5)/10
                chunk(cos(t)*(r+6), sin(t)*(r+6), z+4, 17, 17, 17, brass, math.degrees(t), .7)
        with glow():
            for a, b in (((-40, -110, 30), (-10, -112, 150)), ((-10, -112, 150), (-46, -104, 280)), ((-10, -112, 150), (40, -104, 210))):
                beam(a, b, 20, lava, 20)
            lathe(0, 0, 680, [(0, 100), (16, 92)], lava, 10)
            for i in range(4):
                chunk(uni(-40, 40), uni(-40, 40), 690, 60, 60, uni(60, 130), lava, uni(0, 90), .2)
        for x, z, t in ((74, 250, 24), (-80, 400, -20)):
            with at(x, -78, z, rz=t, ry=t):
                box(0, 0, 0, 90, 10, 120, plate)
    light(-30, -120, 220, 'ff8a3a')
    light(110, 20, 800, 'ff8a3a')
    # Pipe torn off at the elbow.
    limb([(140, 60, 130), (270, 40, 120), (330, 0, 60)], [44, 44, 46], plate, 9)
    with glow():
        lathe(336, -40, -6, [(0, 92), (12, 84)], lava, 9, sy=.8)
    for i in range(9):
        t = tau*i/9
        chunk(cos(t)*250, 40+sin(t)*210, -10, uni(70, 120), uni(60, 100), uni(30, 80), basalt, uni(0, 90), .7)
    seam([(-260, -150), (-90, -190), (110, -170), (250, -200)], 22, 8)
    solid(0, 40, 380, 330, 700)
    solid(290, 20, 170, 140, 130)


pieces = [('Boss grounds', [
    ('Noon0', noon0), ('Fell0', fell0), ('Rain0', rain0), ('Mile0', mile0), ('Break0', break0)]),
    ('Boss rings', [
    ('Noon1', noon1), ('Noon2', noon2), ('Fell1', fell1), ('Fell2', fell2), ('Rain1', rain1), ('Rain2', rain2),
    ('Mile1', mile1), ('Mile2', mile2), ('Break1', break1), ('Break2', break2)])]
