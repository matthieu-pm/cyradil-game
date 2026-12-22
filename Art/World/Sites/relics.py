"""Shrines, statues, ruins and the working things of the open country."""
from .tools import *
from .lairs import skull

ashlar = ['a7a196', 'b6b0a2', '989286', 'c1baa9', 'a09a8f']
bluish = ['8d95a0', '9ba2ab', '7f8792', 'a8adb3']
plaster = ['e6dcc4', 'ddd0b4', 'efe7d2']


def turf(x, y, r, n, c=moss, z=-6):
    for _ in range(n):
        t, q = uni(0, tau), r*sqrt(uni(0, 1))
        chunk(x+cos(t)*q, y+sin(t)*q*.8, z, uni(30, 70), uni(26, 56), uni(9, 16), c, uni(0, 90), .7)


def candles(x, y, z, n, r):
    for i in range(n):
        a, b, h = x+uni(-r, r), y+uni(-r, r)*.6, uni(8, 24)
        up(a, b, z, 7, 7, h, ['f0e6c8', 'fbf3d8'])
        with glow():
            chunk(a, b, z+h, 5, 5, 10, 'ffc25a', 45, .2)


# ---- Shrines --------------------------------------------------------------------------------------------------------

def shrine0():
    """A wayside shrine: a small tiled roof over whoever looks after travellers here."""
    up(0, 0, -20, 170, 150, 40, stone)
    up(0, 4, 20, 134, 116, 22, stone)
    for i in range(3):
        for s in sides:
            up(s*52, 22, 42+i*36, 32, 72, 35, ashlar)
    up(0, 52, 42, 120, 16, 108, plaster)
    up(0, 6, 42, 74, 84, 20, oak)
    # The figure: a lantern-bearer in a blue cloak.
    chunk(0, 14, 62, 34, 28, 52, '3f6a8a', 0, .7)
    up(0, 12, 112, 18, 18, 20, 'e2c09a')
    chunk(0, 14, 126, 25, 25, 14, '3f6a8a', 0, .6)
    lantern(0, -10, 94, .55)
    for s in sides:
        beam((s*62, -34, 40), (s*62, -34, 156), 12, oak)
    for s in sides:
        for i in range(4):
            for j in range(4):
                with at(s*(12+i*24), -48+j*36, 206-i*17, ry=s*35):
                    box(0, 0, uni(0, 3), 31, 35, 9, ['a75337', 'ba5838', '8f4a35'])
    beam((0, -72, 218), (0, 76, 218), 16, '8f4a35')
    sheet([(-60, -60, 156), (60, -60, 156), (0, -60, 204)], plaster)
    candles(0, -44, 42, 5, 34)
    for i in range(8):
        chunk(uni(-56, 56), uni(-72, -56), 20, 10, 10, 12, ['c53551', 'ffda63', 'f0ece0'], uni(0, 90), .5)
    lathe(58, -62, 20, [(0, 10), (10, 14), (18, 10)], 'b5673f', 7)
    tuft(-92, -50, 0, 30)
    tuft(94, -30, 0, 32)
    solid(0, 6, 160, 140, 220)


def shrine1():
    """A spring that comes out of a carved mouth into a round basin."""
    for i in range(4):
        for k in range(3 if i in (1, 2) else 2):
            up((i-1.5)*68, 104, k*62-20, 67, 70, 62, mossy)
    chunk(0, 104, 160, 230, 84, 32, mossy, 0, .8)
    arch(0, 64, 100, 44, 22, 20, stone, 7)
    chunk(0, 62, 72, 56, 34, 50, stone, 0, .84)
    for s in sides:
        box(s*13, 44, 112, 11, 6, 9, '3a4038')
    box(0, 44, 90, 22, 8, 12, '3a4038')
    hoop(0, -30, -10, 112, 34, 46, stone, 12)
    hoop(0, -30, 34, 112, 42, 10, shade(stone, 1.1), 12)
    lathe(0, -30, -8, [(0, 98), (30, 98)], ['4f98a8', '5aa8b6', '478c9c'], 12)
    with glow():
        for i in range(4):
            box(uni(-2, 2), 36-i*6, 80-i*15, 17-i, 8, 18, ['a5e0ea', '86d0da'])
        lathe(0, 14, 23, [(0, 26), (2, 20)], 'c4eef2', 9)
    for i in range(4):
        lathe(uni(-70, 70), uni(-90, 0), 23, [(0, 12), (2, 12)], ['618032', '799647'], 6)
    chunk(-34, -70, 24, 12, 12, 9, 'f2c6d0', 20, .5)
    ivy(-84, 66, 150, 90, leaf, 28)
    ivy(90, 66, 130, 80, leaf, 24)
    for s in sides:
        boulder(s*170, uni(-20, 40), uni(56, 80), mossy, moss[0])
        tuft(s*140, -110, 0, 36, moss, 5)
    lathe(74, -138, 0, [(0, 12), (18, 17), (30, 11), (38, 14)], 'b5673f', 7)
    turf(0, 130, 160, 8)
    for i in range(5):
        chunk(uni(-60, 60), 104+uni(-20, 20), 188, uni(36, 60), uni(30, 50), 12, moss, uni(0, 90), .7)
    solid(0, 104, 280, 76, 190)
    solid(0, -30, 260, 250, 46)


def shrine2():
    """A wind shrine: a cairn, a forked mast, and a prayer flag for everyone who crossed."""
    c = ['8d95a0', '9ba2ab', 'a7a196', '7f8792']
    for k, (r, n) in enumerate([(98, 10), (74, 8), (50, 6), (24, 3)]):
        for i in range(n):
            t = tau*(i+.5*(k % 2))/n
            chunk(cos(t)*r*.8, sin(t)*r*.8, k*38-14, uni(52, 72), uni(44, 60), 44, c, uni(0, 90), .82)
    beam((0, 0, 40), (6, 0, 430), 17, bark, tip=.7)
    beam((-90, 0, 356), (96, 0, 372), 11, bark)
    flags = ['a8372f', 'e4cc98', '3f6a8a', 'c98a2e', '4f8a6a']
    for s, (x, y) in zip((0, 1, 2, 3), ((-230, -130), (236, -110), (-190, 170), (210, 160))):
        a, b = Vector((5, 0, 416)), Vector((x, y, 14))
        line(a, b, 24, 4, cream, 6)
        chunk(x, y, -6, 34, 30, 24, c, uni(0, 90), .7)
        for i in range(9):
            q = (i+.7)/10
            p = a.lerp(b, q)-Vector((0, 0, 24*4*q*(1-q)))
            w = 27
            d = (b-a).normalized()*w*.5
            blow = uni(-10, 10)
            sheet([p-d, p+d, p+d*.86+Vector((blow, blow*.6-4, -36)), p-d*.86+Vector((blow, blow*.6-4, -34))], flags[(i+s) % 5])
    # Wind wheels on the crossbar.
    for s in sides:
        with at(s*88, -9, 364, ry=s*20):
            for i in range(4):
                with at(0, 0, 0, ry=i*90+20):
                    sheet([(0, 0, 0), (30, -4, 4), (30, 4, 26), (6, 0, 24)], flags[i])
            box(0, -4, 0, 7, 8, 7, gold)
    line((-60, -4, 352), (-60, -4, 300), 0, 3, rope, 1)
    lathe(-60, -4, 272, [(0, 13), (20, 9), (28, 3)], brass, 7)
    line((52, -4, 358), (52, -4, 318), 0, 3, rope, 1)
    lathe(52, -4, 292, [(0, 11), (18, 8), (25, 3)], brass, 7)
    candles(0, -92, 16, 3, 30)
    solid(0, 0, 200, 190, 130)


def shrine3():
    """A stone lantern under a maple, swept every morning by somebody."""
    up(0, 0, -20, 130, 130, 34, bluish)
    lathe(0, 0, 14, [(0, 48), (18, 42), (26, 24), (104, 21), (112, 40), (128, 46)], bluish, 8)
    for i in sides:
        for j in sides:
            up(i*27, j*27, 128, 13, 13, 48, bluish)
    with glow():
        up(0, 0, 130, 46, 46, 42, ['ffcf7a', 'ffbd4e'])
    for i in range(6):
        t = tau*(i+.5)/6
        x, y = cos(t), sin(t)
        x2, y2 = cos(t+tau/6), sin(t+tau/6)
        poly([(x*60, y*60, 184), (x2*60, y2*60, 184), (x2*22, y2*22, 214), (x*22, y*22, 214)], bluish)
        poly([(x*60, y*60, 184), (x*46, y*46, 175), (x2*46, y2*46, 175), (x2*60, y2*60, 184)], shade(bluish, .8))
        beam((x*52, y*52, 188), (x*66, y*66, 197), 11, bluish, 8)
    lathe(0, 0, 212, [(0, 18), (12, 22), (26, 16), (44, 2)], bluish, 7)
    light(0, -40, 152)
    for i in range(3):
        chunk((i-1)*62+uni(-8, 8), -118-abs(i-1)*8, -6, 56, 44, 16, bluish, uni(-20, 20), .84)
    for s in sides:
        beam((s*98, -50, 0), (s*98, -50, 66), 11, ['b9a46a', 'a8945c'])
        beam((s*98, 60, 0), (s*98, 60, 66), 11, ['b9a46a', 'a8945c'])
        for z in (26, 52):
            beam((s*98, -58, z), (s*98, 68, z), 8, ['b9a46a', 'a8945c'])
    for i in range(5):
        chunk(uni(-26, 26), uni(-26, 26), 186+uni(10, 30), 26, 22, 8, moss, uni(0, 90), .7)
    for i in range(12):
        chunk(uni(-120, 120), uni(-120, 90), 0, 13, 11, 4, ['c8472f', 'e07a3a', 'b23a2c'], uni(0, 90), .8)
    solid(0, 0, 126, 126, 230)
    for s in sides:
        solid(s*98, 5, 16, 130, 66)


def stele():
    """A tall inscribed slab on the back of a tortoise."""
    c = bluish
    chunk(0, 0, 6, 170, 210, 50, c, 0, .78)
    for i in range(3):
        for j in range(3):
            chunk((i-1)*42, (j-1)*54, 50-abs(i-1)*8-abs(j-1)*6, 38, 48, 18, shade(c, uni(.9, 1.06)), 0, .7)
    for i in sides:
        chunk(i*84, -70, -8, 48, 40, 32, c, i*20, .8)
        chunk(i*84, 76, -8, 44, 38, 30, c, -i*20, .8)
    chunk(0, -122, 10, 56, 70, 44, c, 0, .8)
    for s in sides:
        box(s*22, -152, 42, 8, 7, 8, '2a2d33')
    box(0, -158, 24, 34, 6, 4, '5b616b')
    up(0, 0, 62, 118, 40, 250, shade(c, .96))
    chunk(0, 0, 306, 142, 54, 56, c, 0, .74)
    for s in sides:
        limb([(s*52, -26, 316), (s*22, -30, 344), (0, -30, 326)], [9, 8, 4], c, 5)
    for i in range(4):
        for j in range(7):
            if uni(0, 1) < .9:
                box((i-1.5)*24, -21, 284-j*29, 13, 5, 18, '565c67')
    box(0, -28, 340, 24, 6, 24, brass)
    turf(0, 60, 130, 6)
    tuft(-96, -100, 0, 30)
    solid(0, -10, 180, 250, 70)
    solid(0, 0, 130, 50, 360)


def standing(h, w, lean, cap, marks, tint):
    def make():
        with at(rx=lean[0], ry=lean[1], rz=uni(-14, 14)):
            chunk(0, 0, -30, w, w*.62, h*.44+30, tint, 0, .95)
            chunk(3, 0, h*.42, w*.92, w*.56, h*.34, tint, 3, .9)
            chunk(-2, 0, h*.74, w*.8, w*.48, h*.26, tint, -4, .56)
            if marks:
                with glow():
                    y = -w*.33
                    if marks == 1:
                        for i in range(12):
                            t = i*.62
                            r = 7+i*3.1
                            box(cos(t)*r, y, h*.6+sin(t)*r, 9, 7, 9, ['7fe6d2', '5fd3c4'])
                    else:
                        for x, z, a, b in ((0, .66, 8, 66), (-15, .7, 30, 8), (13, .62, 26, 8), (0, .46, 8, 26), (0, .38, 34, 8)):
                            box(x, y, h*z, a, 7, b, ['ffcf7a', 'ffbd4e'])
            for i in range(cap):
                chunk(uni(-w, w)*.3, -w*.3, h*uni(.1, .5), 26, 10, 20, moss, 0, .8)
            chunk(0, 0, h*.98, w*.4, w*.3, 10, moss, 10, .7)
        if marks:
            light(0, -w*.6, h*.6, '6fe0d0' if marks == 1 else 'ffc25a')
        for i in range(5):
            t = tau*i/5+uni(-.3, .3)
            chunk(cos(t)*w*.66, sin(t)*w*.5, -8, uni(24, 44), uni(20, 36), uni(16, 26), tint, uni(0, 90), .7)
        for s in sides:
            tuft(s*w*.7, -w*.45, 0, 30, moss)
        solid(0, 0, w*1.02, w*.7, h)
    return make


# ---- Statues --------------------------------------------------------------------------------------------------------

def statue0():
    """A warden in marble, sword point down, one hand worn smooth."""
    c = ['b9bcc0', 'c6c8ca', 'aaaeb4']
    up(0, 0, -20, 190, 180, 56, stone)
    up(0, 0, 36, 156, 146, 60, ashlar)
    up(0, 0, 96, 172, 162, 16, stone)
    box(0, -76, 66, 90, 6, 34, '5d6570')
    for i in range(3):
        box(0, -80, 76-i*10, 60-i*12, 4, 4, brass)
    for s in sides:
        chunk(s*24, 0, 112, 38, 46, 104, c, 0, .9)
        chunk(s*25, -8, 112, 42, 60, 18, c, 0, .86)
    chunk(0, 4, 204, 104, 66, 92, c, 0, .82)
    for i in range(5):
        box((i-2)*19, -26, 214, 12, 14, 54-abs(i-2)*8, shade(c, .92))
    chunk(0, 2, 290, 96, 62, 86, c, 0, 1.16)
    chunk(0, 30, 130, 126, 22, 244, shade(c, .88), 0, .8)
    for s in sides:
        chunk(s*62, 2, 336, 48, 56, 44, c, 0, .76)
        beam((s*66, 0, 350), (s*56, -30, 286), 28, c)
        beam((s*56, -30, 288), (s*10, -56, 268), 24, c)
    chunk(0, 0, 376, 48, 48, 56, c, 0, .88)
    box(0, -23, 408, 32, 8, 8, '4d525c')
    chunk(0, 2, 420, 56, 56, 22, c, 0, .6)
    chunk(0, 10, 440, 12, 50, 30, c, 0, .5)
    beam((0, -60, 262), (0, -60, 116), 18, shade(c, 1.05), 7)
    up(0, -60, 262, 64, 12, 10, c)
    up(0, -60, 272, 11, 11, 26, c)
    ivy(-52, -20, 230, 110, leaf, 14)
    for i in range(5):
        chunk(uni(-80, 80), uni(-70, 70), 108, uni(18, 34), uni(16, 30), 9, moss, uni(0, 90), .7)
    solid(0, 0, 180, 172, 430)


def statue1():
    """A great stone lion, asleep on its plinth with a child's wreath round its neck."""
    c = ['c9b48c', 'd6c29a', 'bba67e']
    up(0, 0, -20, 180, 330, 70, stone)
    up(0, 0, 50, 196, 346, 16, shade(stone, 1.08))
    chunk(0, 60, 66, 112, 190, 92, c, 0, .8)
    chunk(0, 122, 66, 132, 86, 84, c, 0, .78)
    for s in sides:
        chunk(s*46, -86, 66, 34, 130, 30, c, 0, .92)
        chunk(s*46, -150, 66, 38, 26, 26, c, 0, .8)
        chunk(s*66, 120, 66, 38, 92, 44, c, 0, .8)
        for i in range(3):
            box(s*46+(i-1)*11, -163, 74, 4, 5, 14, '7d6a4a')
    limb([(56, 160, 90), (92, 120, 78), (92, 40, 76), (78, -6, 78)], [13, 11, 10, 14], c, 6)
    for k in range(3):
        for i in range(11):
            t = tau*i/11
            r = 62-k*8
            chunk(cos(t)*r, -44-k*22, 126+sin(t)*r, 40, 36, 38, shade(c, .84), uni(0, 90), .7)
    chunk(0, -106, 92, 78, 60, 74, c, 0, .84)
    chunk(0, -138, 94, 46, 34, 38, c, 0, .86)
    box(0, -156, 126, 18, 7, 9, '7d6a4a')
    box(0, -156, 106, 30, 5, 3, '7d6a4a')
    for s in sides:
        box(s*22, -137, 142, 18, 6, 4, '6b5a3e')
        chunk(s*36, -94, 160, 24, 18, 22, c, 0, .7)
    for i in range(12):
        t = pi+pi*i/11
        chunk(cos(t)*66, -118, 118+sin(t)*52, 15, 13, 13, ['c53551', 'ffda63', 'f8b526', '6b943d', '799647'], uni(0, 90), .7)
    turf(0, 40, 60, 4, moss, 156)
    ivy(-88, 20, 64, 60, leaf, 8)
    tuft(110, -120, 0, 30)
    tuft(-112, 90, 0, 36)
    solid(0, 0, 196, 346, 170)


def statue2():
    """What is left of a colossus: a face to the brow in the ground, and a hand further on."""
    c = ['b0a58c', 'bdb297', 'a2977f']
    with at(-60, 40, -40, rz=-12, ry=-13, rx=-22):
        chunk(0, 20, 0, 236, 210, 150, c, 0, 1.04)
        chunk(0, 24, 146, 246, 216, 74, c, 0, .96)
        chunk(0, 40, 216, 232, 190, 60, c, 0, .7)
        chunk(0, -104, 86, 46, 58, 100, c, 0, .56)
        for z, w, k in ((62, 92, .62), (74, 104, 1.06), (48, 86, 1.02)):
            box(0, -90, z, w, 22, 11, shade(c, k))
        chunk(0, -80, 6, 120, 40, 40, c, 0, 1.1)
        for s in sides:
            box(s*60, -84, 150, 70, 10, 38, shade(c, .5))
            chunk(s*60, -86, 133, 62, 20, 26, shade(c, 1.12), 0, .8)
            box(s*60, -90, 178, 86, 30, 18, c)
            chunk(s*126, 10, 96, 26, 60, 84, c, 0, .9)
            chunk(s*84, -78, 86, 50, 24, 40, shade(c, 1.05), 0, .7)
        # A bronze circlet, robbed of all its stones but one.
        for i in range(9):
            box((i-4)*28, -94+abs(i-4)*3, 214, 27, 16, 20, brass)
            chunk((i-4)*28, -90+abs(i-4)*3, 222, 18, 13, 30 if i % 2 == 0 else 16, ['b97743', 'c98a50', '5a968b'], 0, .4)
        box(0, -104, 214, 15, 8, 15, '5fd3c4')
        for p, q in (((52, -100, 206), (84, -98, 160)), ((84, -98, 160), (64, -100, 110)), ((64, -100, 110), (92, -86, 60))):
            beam(p, q, 6, '5d5442', 5)
    with at(210, -90, -20, rz=24, rx=-14):
        chunk(0, 0, 0, 96, 60, 120, c, 0, 1.04)
        for i in range(4):
            limb([((i-1.5)*24, 0, 116), ((i-1.5)*27, -10, 168-abs(i-1.5)*8), ((i-1.5)*27, -30, 204-abs(i-1.5)*10)], [14, 13, 10], c, 6)
        limb([(-46, -8, 60), (-80, -20, 96), (-84, -34, 128)], [16, 14, 10], c, 6)
    for i in range(12):
        chunk(uni(-200, 250), uni(-150, 130), -10, uni(60, 120), uni(50, 90), uni(16, 34), ['85653f', '92734a']+moss[:2], uni(0, 90), .66)
    for x, y in ((-180, -120), (110, -130), (260, 0)):
        tuft(x, y, 0, 40, moss, 5)
    ivy(-150, -80, 200, 120, leaf, 24)
    solid(-60, 30, 280, 260, 220)
    solid(210, -90, 120, 90, 160)


# ---- Ruins ----------------------------------------------------------------------------------------------------------

def tumble(x, y, w, d, n, c, small=24, big=62):
    for _ in range(n):
        s = uni(small, big)
        chunk(x+uni(-w, w)/2, y+uni(-d, d)/2, -8, s, s*uni(.6, .9), s*uni(.5, .8), c, uni(0, 90), .8)


def ragged(low, high, step=90, tilt=0):
    """A broken top that wanders between two heights."""
    at_ = [uni(low, high) for _ in range(14)]
    return lambda m: at_[int(m/step) % 14]*.5+at_[int(m/step+1) % 14]*.5+tilt*m


def ruin0():
    """A crofter's house, roof gone, one gable and the chimney still proud."""
    c = ['8c8a86', '9d9a93', '7e7c7a', 'aaa69c']
    up(0, 0, -20, 660, 500, 26, ['6e675d'])
    for i in range(9):
        for j in range(3):
            if uni(0, 1) < .7:
                up((i-4)*66, (j-1)*140, 4, 62, 130, 6, ['7b7468', '6b655b', '877f72'])
    gate = lambda m, z: 250 < m < 370 and z < 210
    window = lambda m, z: abs(m-250) < 48 and 90 < z < 190
    bricks((-320, -240), (320, -240), 0, 260, 58, c, 66, 44, ragged(120, 250), gate)
    bricks((-320, 240), (320, 240), 0, 300, 58, c, 66, 44, ragged(150, 290))
    peak = lambda m: 440-abs(m-250)*.86
    bricks((-320, -240), (-320, 240), 0, 440, 58, c, 66, 44, peak, window)
    bricks((320, 240), (320, -240), 0, 250, 58, c, 66, 44, ragged(60, 210), window)
    up(-10, -240, 212, 170, 66, 26, bark)
    # Chimney stack on the gable.
    for k in range(5):
        chunk(-318, 20, 380+k*36, 84, 92, 37, c, uni(-3, 3), .97)
    up(-280, 20, 0, 40, 130, 90, '2f2a2a')
    for s in sides:
        up(-268, 20+s*74, 0, 60, 26, 100, c)
    up(-268, 20, 100, 70, 190, 22, c)
    for a, b in (((-290, -120, 300), (150, -80, 20)), ((-290, 120, 310), (40, 130, 150)), ((60, 230, 270), (240, -40, 16))):
        beam(a, b, 24, bark)
    tumble(300, -140, 200, 260, 14, c)
    tumble(-60, -330, 420, 90, 10, c, 20, 46)
    ivy(-250, -272, 220, 170, leaf, 40)
    ivy(240, -272, 170, 120, leaf, 34)
    # An ash sapling owns the kitchen now.
    limb([(120, 90, 0), (126, 84, 150), (112, 88, 270)], [13, 10, 5], bark, 6)
    for i in range(8):
        t = i*2.4
        chunk(114+cos(t)*46, 88+sin(t)*42, 210+i*13, 84, 80, 56, leaf, uni(0, 90), .7)
    turf(60, 40, 200, 8, moss, 2)
    for x, y in ((-380, -200), (370, 60), (-120, -330)):
        tuft(x, y, 0, 38)
    solid(-195, -240, 250, 60, 220)
    solid(190, -240, 250, 60, 200)
    solid(0, 240, 660, 60, 240)
    solid(-320, 0, 70, 500, 400)
    solid(320, 0, 70, 500, 160)
    solid(120, 90, 40, 40, 200)


def round_wall(r, h, c, n, course, top, hole=None, th=64, sy=1):
    """A drum of stones. top takes the angle in degrees."""
    for k in range(round(h/course)):
        for i in range(n):
            t = tau*(i+.5*(k % 2))/n
            a = math.degrees(t) % 360
            z = (k+.5)*course
            if z > top(a) or hole and hole(a, z):
                continue
            with at(cos(t)*r, sin(t)*r*sy, 0, rz=a):
                box(uni(-3, 3), 0, z, th+uni(-5, 5), tau*r/n*1.02, course-2, c)


def ruin1():
    """A watch tower split from top to bottom."""
    c = ['8c8a86', '9d9a93', '7e7c7a', 'aaa69c']
    top = lambda a: 760-(abs((a-120+180) % 360-180)/180)**1.2*640+26*sin(a*.2)
    hole = lambda a, z: abs((a-270+180) % 360-180) < 22 and z < 230 or abs((a-150+180) % 360-180) < 12 and 380 < z < 500 or abs((a-60+180) % 360-180) < 11 and 300 < z < 400
    lathe(0, 0, -20, [(0, 262), (34, 250)], shade(c, .9), 18)
    round_wall(216, 780, c, 19, 50, top, hole)
    lathe(0, 0, 0, [(18, 186), (20, 184)], ['6e675d', '7b7468'], 14)
    # The stair still climbs the inside, to nothing.
    for i in range(16):
        t = math.radians(290+i*13)
        with at(cos(t)*158, sin(t)*158, 0, rz=math.degrees(t)):
            box(0, 0, 26+i*25, 64, 40, 20, ashlar)
    for a in (100, 150, 200):
        t = math.radians(a)
        beam((cos(t)*190, sin(t)*190, 330), (cos(t)*70, sin(t)*70, 330-uni(0, 30)), 22, bark)
    arch(0, -214, 200, 84, 34, 74, ashlar, 7, .7)
    tumble(190, -240, 360, 200, 20, c, 30, 84)
    tumble(-200, -270, 240, 120, 9, c, 20, 50)
    ivy(-120, -246, 330, 260, leaf, 30)
    ivy(70, -262, 250, 100, leaf, 24)
    turf(150, -130, 160, 7, moss, 6)
    for x, y in ((-280, -160), (290, -60), (60, -330)):
        tuft(x, y, 0, 40)
    for a in range(0, 360, 45):
        t = math.radians(a+22)
        if abs((a+22-270+180) % 360-180) > 30:
            solid(cos(t)*216, sin(t)*216, 140, 140, max(120, top(a+22)*.9))


def ruin2():
    """The west window of a chapel, standing by habit."""
    c = ashlar
    hole = lambda m, z: abs(m-330) < 110 and 130 < z < 420 or abs(m-330) < 74 and 380 < z < 520
    peak = lambda m: min(690-abs(m-330)*.86, 690 if m < 350 else 640-(m-350)*1.1+uni(-40, 30))
    bricks((-330, 0), (330, 0), -20, 700, 74, c, 70, 48, peak, hole)
    arch(0, -14, 396, 116, 34, 96, shade(c, 1.1), 11, 1.18)
    for s in sides:
        up(s*118, -18, 118, 30, 92, 284, shade(c, 1.08))
        for k in range(6):
            chunk(s*330, -20, k*74-20, 104-k*6, 170-k*20, 75, c, 0, .97)
        chunk(s*330, -4, 424, 80, 80, 40, shade(c, 1.1), 0, .3)
    up(0, -14, 104, 290, 104, 24, shade(c, 1.1))
    # Tracery and what is left of the glass.
    for x in (-38, 38):
        up(x, -10, 128, 13, 26, 300, shade(c, 1.12))
    with at(0, -10, 452, rx=90):
        hoop(0, 0, -13, 42, 14, 26, shade(c, 1.12), 10)
    for x, z, w, h, g in ((-76, 200, 56, 110, '3f8aa0'), (-76, 300, 56, 60, 'a8472f'), (0, 160, 56, 50, 'c98a2e'), (76, 330, 56, 90, '4f8a6a'), (0, 388, 56, 60, '7a5aa0'), (76, 180, 56, 70, 'c98a2e')):
        up(x, -8, z, w, 5, h, g)
    for k in range(4):
        for s in sides:
            bricks((s*330, 40), (s*330, 330-k*60), k*48-20, 48, 60, c, 66, 48)
    # Fallen columns of the nave.
    for x, h in ((-170, 150), (170, 90)):
        lathe(x, 230, -20, [(0, 46), (30, 44), (40, 32), (h, 31)], c, 9)
    with at(120, -170, 24, rz=24, ry=90):
        lathe(0, 0, -130, [(0, 32), (90, 32)], c, 9)
        lathe(0, 0, -30, [(0, 32), (110, 31)], c, 9)
    for i in range(3):
        for j in range(4):
            if uni(0, 1) < .66:
                up((i-1)*150+uni(-9, 9), 90+j*70, -14, 130, 64, 18, ['8f897c', '9a9486', '827c70'])
    tumble(-200, -140, 260, 130, 12, c, 22, 56)
    ivy(-250, -44, 480, 280, leaf, 40)
    ivy(236, -44, 330, 200, leaf, 34)
    turf(0, 180, 240, 10, moss, 0)
    for x in (-360, 330, -60):
        tuft(x, -140+uni(-20, 20), 0, 40)
    solid(-230, 0, 220, 90, 520)
    solid(230, 0, 220, 90, 460)
    solid(0, 0, 260, 90, 120)
    for s in sides:
        solid(s*330, 170, 70, 330, 150)
        solid(s*330, -20, 110, 170, 420)
    solid(-170, 230, 90, 90, 140)
    solid(170, 230, 90, 90, 90)
    solid(110, -170, 260, 130, 60)


def dune(x, y, w, d, h):
    chunk(x, y, -14, w, d, h+14, ['e0c088', 'd9b67c'], uni(-12, 12), .5)
    chunk(x+uni(-20, 20), y-20, -14, w*.7, d*.9, h*.6+14, ['e6c995'], uni(-12, 12), .5)


def sand_column(x, y, h, r=36, cap=True):
    up(x, y, -20, r*2.7, r*2.7, 44, sand)
    lathe(x, y, 24, [(0, r*1.2), (16, r), (h-24, r*.88)], [shade(sand, 1.06), sand], 9)
    for z in range(90, int(h)-30, 96):
        hoop(x, y, z, r*.95, 7, 8, shade(sand, .86), 9)
    if cap:
        chunk(x, y, h, r*1.8, r*1.8, 34, shade(sand, 1.08), 0, 1.4)
        for i in range(4):
            t = tau*i/4+tau/8
            beam((x+cos(t)*r, y+sin(t)*r, h-4), (x+cos(t)*r*1.8, y+sin(t)*r*1.8, h+26), 13, ['4f8a80', '5a968b'])


def ruin3():
    """A merchant's court with the dune coming in at the door."""
    blue = ['2f6d8c', '3a7f9e', 'e9cf97']
    up(0, 0, -20, 740, 600, 24, sand)
    gate = lambda m, z: abs(m-360) < 74 and z < 250
    bricks((-360, 290), (360, 290), 0, 340, 60, sand, 74, 48, ragged(180, 330), lambda m, z: abs(m-150) < 44 and 100 < z < 220 or abs(m-560) < 44 and 100 < z < 220)
    bricks((-360, -290), (-360, 290), 0, 330, 60, sand, 74, 48, ragged(150, 320))
    bricks((360, -290), (360, 290), 0, 200, 60, sand, 74, 48, ragged(40, 200))
    bricks((-360, -290), (360, -290), 0, 300, 60, sand, 74, 48, lambda m: 290 if 230 < m < 490 else 150+60*sin(m*.02), gate)
    arch(0, -292, 200, 86, 32, 76, shade(sand, 1.1), 9)
    for i in range(7):
        box((i-3)*36, -326, 312, 32, 8, 32, blue[i % 2])
        box((i-3)*36, -326, 340, 34, 10, 12, blue[2])
    for x, y, h in ((-190, 110, 260), (190, 110, 230), (-190, -120, 150), (190, -120, 0)):
        if h:
            sand_column(x, y, h, 30, h > 200)
    beam((-240, 110, 306), (150, 110, 306), 40, sand, 44)
    # Dry pool with a tiled star.
    hoop(0, 0, 0, 96, 24, 30, shade(sand, 1.08), 8)
    lathe(0, 0, 0, [(3, 86), (8, 84)], ['3a7f9e', '2f6d8c', '4a93b0'], 8)
    for i in range(8):
        with at(z=8, rz=i*45):
            box(44, 0, 3, 60, 12, 5, 'e9cf97')
    dune(290, -190, 300, 330, 130)
    dune(-270, 210, 230, 190, 90)
    dune(100, -370, 260, 130, 40)
    tumble(210, -90, 200, 160, 12, sand, 26, 62)
    for x, y, s in ((-270, -200, 56), (-226, -222, 40)):
        lathe(x, y, 0, [(0, s*.3), (s*.4, s*.52), (s*.9, s*.4), (s*1.1, s*.24), (s*1.24, s*.3)], ['b5673f', 'a85a38'], 9)
    solid(0, 290, 760, 70, 260)
    solid(-360, 0, 70, 600, 240)
    solid(360, 0, 70, 600, 140)
    solid(-220, -290, 280, 70, 200)
    solid(220, -290, 280, 70, 200)
    solid(-190, 110, 80, 80, 260)
    solid(190, 110, 80, 80, 230)
    solid(-190, -120, 80, 80, 150)


def ruin4():
    """A processional colonnade, four and a half columns of it."""
    for i in range(10):
        for j in range(3):
            up((i-4.5)*92+uni(-3, 3), (j-1)*92, -20, 89, 89, 30+uni(-3, 3), sand)
    for i, h in enumerate((420, 420, 420, 300, 150)):
        sand_column(-350+i*175, 30, h, 40, h > 400)
    for i in range(2):
        up(-262+i*175, 30, 456, 176, 84, 46, shade(sand, 1.05))
        up(-262+i*175, 30, 502, 186, 100, 24, shade(sand, 1.1))
        for j in range(3):
            box(-262+i*175+(j-1)*54, -16, 480, 26, 7, 28, ['2f6d8c', 'a8472f'][(i+j) % 2])
    up(-370, 30, 456, 60, 84, 46, sand)
    chunk(60, 30, 456, 90, 84, 44, sand, 0, .6)
    with at(230, -80, 34, rz=-34, ry=90):
        lathe(0, 0, -190, [(0, 36), (110, 35)], sand, 9)
        lathe(0, 0, -70, [(0, 35), (130, 34)], sand, 9)
        lathe(0, 0, 74, [(0, 34), (24, 52), (50, 54)], [sand, shade(sand, 1.08)], 9)
    tumble(210, 60, 300, 150, 12, sand, 26, 64)
    dune(330, 130, 260, 170, 80)
    dune(-430, -70, 170, 150, 50)
    dune(-60, 140, 300, 110, 46)
    for i, h in enumerate((420, 420, 420, 300, 150)):
        solid(-350+i*175, 30, 104, 104, h)
    solid(230, -80, 330, 200, 70)


def ruin5():
    """An iwan: half a great pointed gate, tiled for a city that moved."""
    tilec = ['2f6d8c', '3a7f9e', '4a93b0', '2a5f7c']
    for s, h in ((-1, 700), (1, 430)):
        for k in range(round(h/54)):
            for j in range(2):
                up(s*(236+j*84), 0, k*54-20, 83, 210+uni(-4, 4), 53, sand)
            if s < 0 or k < 6:
                box(s*180, -100, k*54+8, 26, 20, 50, tilec)
        for z in range(90, h-90, 130):
            up(s*278, -108, z, 100, 12, 92, tilec)
            up(s*278, -114, z+12, 74, 10, 66, shade(sand, 1.1))
            with at(s*278, -121, z+46, ry=45):
                box(0, 0, 0, 34, 6, 34, ['e9cf97', 'a8472f'])
    chunk(-278, 0, 680, 190, 224, 40, shade(sand, 1.1), 0, .92)
    chunk(-320, 0, 716, 80, 90, 74, sand, 4, .8)
    # The surviving half of the arch leans out over nothing.
    for i in range(7):
        t0, t1 = i/7*1.15, (i+1)/7*1.15
        a = (-196+190*sin(t0)**1.6, 420+230*sin(t0))
        b = (-196+190*sin(t1)**1.6, 420+230*sin(t1))
        beam((a[0], 0, a[1]), (b[0], 0, b[1]), 190, sand, 62)
        beam((a[0]+20, -96, a[1]-26), (b[0]+20, -96, b[1]-26), 16, tilec, 22)
    up(0, 0, -20, 330, 230, 26, shade(sand, 1.04))
    dune(300, -170, 330, 230, 110)
    dune(-330, -150, 230, 140, 60)
    dune(160, 160, 300, 150, 80)
    tumble(140, -190, 330, 200, 16, sand+tilec[:2], 26, 76)
    solid(-278, 0, 190, 220, 700)
    solid(278, 0, 190, 220, 420)


def vines(x, y, z, drop, n=3):
    for i in range(n):
        ivy(x+(i-(n-1)/2)*44, y, z-uni(0, 30), drop*uni(.6, 1.1), leaf, 20)


def ruin6():
    """A forest arch, with a tree sitting on it like a rider."""
    for s in sides:
        for k in range(8):
            chunk(s*(210+uni(-3, 3)), 0, k*56-20, 128-k*2, 140, 57, mossy, uni(-2, 2), .98)
        chunk(s*300, 20, -20, 90, 120, 240, mossy, s*4, .7)
    arch(0, 0, 420, 212, 96, 128, mossy, 11, .8)
    up(0, 0, 640, 560, 120, 44, mossy)
    for i in range(6):
        chunk((i-2.5)*94, uni(-10, 10), 680, 100, 118, uni(20, 54), moss, uni(-12, 12), .7)
    wood = ['6b5340', '7a6049', '5c4736']
    limb([(70, 10, 660), (60, 6, 800), (96, 0, 900), (70, 0, 1010)], [46, 36, 27, 12], wood, 7)
    limb([(96, 0, 890), (190, -10, 960)], [20, 8], wood, 6)
    for p in ([(60, -40, 720), (150, -84, 640), (196, -90, 420), (226, -96, 200), (262, -120, -10)],
              [(50, -40, 720), (-60, -80, 660), (-190, -84, 500), (-206, -92, 220), (-170, -120, -10)],
              [(90, 40, 700), (200, 90, 560), (240, 100, 240), (210, 130, -10)], [(110, -30, 700), (296, -50, 560), (330, -60, 260), (380, -90, -10)]):
        limb(p, [26, 22, 18, 15, 8][:len(p)], wood, 6)
    for x, y, z, r in ((40, 0, 1010, 190), (180, -10, 980, 130), (-50, 30, 960, 140)):
        for i in range(8):
            t = i*2.4
            q = r*.6*sqrt(i/8)
            chunk(x+cos(t)*q, y+sin(t)*q, z-20+(8-i)*12, r*.72, r*.7, r*.44, leaf, uni(0, 90), .7)
    vines(-90, -70, 640, 210)
    vines(110, -70, 650, 160)
    chunk(0, -8, 590, 86, 150, 80, shade(mossy, 1.1), 0, 1.1)
    skull(0, -88, 606, 2., c=shade(mossy, 1.15))
    tumble(-330, -90, 160, 180, 9, mossy, 26, 60)
    tumble(340, 60, 130, 200, 8, mossy, 26, 60)
    turf(0, 0, 330, 14)
    for x, y in ((-150, -110), (120, 100), (330, -150), (-380, 60)):
        tuft(x, y, 0, 44, moss, 5)
    for s in sides:
        solid(s*230, 0, 190, 160, 560)


def ruin7():
    """A round temple to something with many arms; ferns keep the services."""
    for r, h in ((330, 20), (280, 48), (232, 76)):
        lathe(0, 0, -20, [(0, r), (h+20, r-4)], mossy, 16)
    for i in range(9):
        t = math.radians(-90+20+i*40)
        h = (330, 330, 210, 330, 90, 330, 330, 150, 330)[i]
        x, y = cos(t)*196, sin(t)*196
        lathe(x, y, 76, [(0, 34), (18, 32), (28, 23), (h-20, 21), (h, 34)], mossy, 8)
        if h > 300:
            chunk(x, y, 76+h, 66, 66, 26, mossy, math.degrees(t), 1)
        solid(x, y, 62, 62, h+70)
    for i in (0, 5):
        t0, t1 = [math.radians(-90+20+(i+k)*40) for k in (0, 1)]
        beam((cos(t0)*196, sin(t0)*196, 456), (cos(t1)*196, sin(t1)*196, 456), 62, mossy, 48)
        chunk(cos((t0+t1)/2)*190, sin((t0+t1)/2)*190, 478, 110, 60, 22, moss, math.degrees((t0+t1)/2)+90, .7)
    c = ['4f8a80', '5a968b', '477c73']
    lathe(0, 10, 76, [(0, 62), (16, 58), (24, 44), (34, 50)], mossy, 9)
    chunk(0, 10, 110, 66, 56, 74, c, 0, .7)
    chunk(0, 8, 182, 40, 38, 44, c, 0, .84)
    chunk(0, 8, 224, 30, 30, 34, brass, 0, .2)
    for s in sides:
        for a in (.1, .7, 1.25):
            limb([(s*24, 8, 164), (s*(40+30*cos(a)), 0, 150+50*sin(a)), (s*(50+56*cos(a)), -14, 170+84*sin(a))], [9, 8, 6], c, 5)
        with glow():
            box(s*8, -12, 206, 7, 4, 5, 'ffd86a')
    for i in range(3):
        up(0, -250-i*34, -20, 170+i*20, 36, 76-i*22, mossy)
    with at(-180, -260, 14, rz=30, ry=90):
        lathe(0, 0, -100, [(0, 24), (190, 22)], mossy, 8)
    for i in range(16):
        t = uni(0, tau)
        r = uni(240, 330)
        x, y = cos(t)*r, sin(t)*r
        if y > -200:
            for k in range(5):
                a = tau*k/5+t
                sheet([(x, y, 20), (x+cos(a)*28-sin(a)*9, y+sin(a)*28+cos(a)*9, 58), (x+cos(a)*62, y+sin(a)*62, 40), (x+cos(a)*28+sin(a)*9, y+sin(a)*28-cos(a)*9, 58)], moss)
    vines(-190, -40, 440, 160, 2)
    turf(0, 0, 210, 10, moss, 72)
    solid(0, 10, 130, 120, 260)
    solid(0, 40, 560, 420, 60)


def ruin8():
    """A black hall the lava stopped inside of."""
    c = basalt
    red = ['ff7a26', 'ffa23c', 'f4511e']
    up(0, 0, -20, 640, 520, 26, shade(c, .84))
    gate = lambda m, z: abs(m-310) < 80 and z < 260
    bricks((-310, 250), (310, 250), 0, 400, 70, c, 78, 52, lambda m: 400-m*.3+20*sin(m*.05), lambda m, z: abs(m-310) < 30 and 150 < z < 300)
    bricks((-310, -250), (-310, 250), 0, 400, 70, c, 78, 52, lambda m: 250+m*.3+20*sin(m*.05))
    bricks((310, -250), (310, 250), 0, 230, 70, c, 78, 52, ragged(60, 230))
    bricks((-310, -250), (310, -250), 0, 330, 70, c, 78, 52, lambda m: 320-m*.24+20*sin(m*.04), gate)
    for s in sides:
        up(s*96, -262, -10, 40, 96, 272, shade(c, 1.3))
        up(s*96, -270, 150, 30, 90, 14, brass)
    up(0, -262, 256, 280, 100, 40, shade(c, 1.3))
    with glow():
        for x, w, h in ((0, 12, 24), (-22, 10, 10), (22, 10, 10)):
            box(x, -315, 276, w, 6, h, red[1])
    # Lava, crusted over and split.
    for i in range(26):
        x, y = uni(-240, 240), uni(-40, 200)
        chunk(x, y, 0, uni(90, 150), uni(70, 120), uni(18, 40)+max(0, y)*.24, shade(c, .8), uni(0, 90), .8)
    with glow():
        up(0, 80, 8, 520, 260, 20, red)
        for p, q in (((-240, -30), (-60, -60)), ((-60, -60), (30, -160)), ((30, -160), (10, -260)), ((10, -260), (26, -350)), ((26, -350), (4, -420)), ((-60, -60), (190, -40))):
            beam((*p, 10), (*q, 10), 26, red, 9)
    for s in sides:
        for i in range(3):
            lathe(s*(390+uni(-20, 20)), -120+i*70, -20, [(0, 32), (uni(70, 190), 30), (uni(192, 200), 24)], c, 6)
    lathe(-150, 60, 0, [(0, 50), (24, 44), (34, 32), (250, 28)], shade(c, 1.25), 8)
    lathe(150, 60, 0, [(0, 50), (24, 44), (34, 32), (130, 30)], shade(c, 1.25), 8)
    light(0, 40, 130, 'ff8a3a')
    tumble(290, -120, 180, 260, 12, c, 30, 74)
    solid(0, 250, 640, 80, 320)
    solid(-310, 0, 80, 520, 330)
    solid(310, 0, 80, 520, 160)
    solid(-205, -255, 210, 90, 290)
    solid(205, -255, 210, 90, 230)


def column():
    c = ashlar
    up(0, 0, -20, 116, 116, 44, c)
    lathe(0, 0, 24, [(0, 50), (14, 48), (24, 38), (116, 37)], c, 10)
    lathe(2, 1, 142, [(0, 37), (90, 36)], c, 10)
    lathe(-3, 0, 234, [(0, 36), (74, 35)], c, 10)
    chunk(-3, 0, 300, 52, 50, 34, c, 20, .5)
    hoop(0, 0, 134, 38, 6, 7, brass, 10)
    with at(98, -46, 24, rz=36, ry=90):
        lathe(0, 0, -40, [(0, 36), (70, 35)], c, 10)
    chunk(-84, -52, -6, 44, 36, 30, c, 24, .8)
    chunk(-40, -84, -6, 26, 24, 18, c, 50, .8)
    ivy(-10, -40, 220, 180, leaf, 18)
    tuft(66, 40, 0, 34)
    tuft(-70, 40, 0, 30)
    solid(0, 0, 110, 110, 320)
    solid(98, -46, 80, 90, 60)


def rubble(c, extra):
    def make():
        tumble(0, 0, 180, 130, 16, c, 30, 66)
        for i in range(6):
            chunk(uni(-50, 50), uni(-30, 40), uni(20, 34), uni(44, 70), uni(36, 56), uni(26, 40), c, uni(0, 90), .84)
        extra()
        solid(0, 0, 180, 130, 60)
    return make


def rubble0():
    lathe(-64, -46, 0, [(0, 27), (40, 26)], ashlar, 9)
    beam((20, -60, 10), (92, 30, 74), 15, bark)
    turf(0, 30, 90, 6, moss, 6)
    tuft(80, -60, 0, 30)


def rubble1():
    dune(50, 40, 170, 110, 44)
    chunk(-50, -50, 0, 56, 50, 42, shade(sand, 1.08), 12, 1.3)
    box(-50, -78, 24, 30, 5, 16, '2f6d8c')
    lathe(66, -60, 0, [(0, 12), (18, 22), (30, 17)], 'b5673f', 8)


def rubble2():
    with glow():
        for x, y in ((-30, -40), (30, -10), (0, 30)):
            chunk(x, y, 4, 40, 30, 20, ['ff7a26', 'ffa23c'], uni(0, 90), .7)
    lathe(-76, 20, -10, [(0, 26), (90, 24), (98, 16)], basalt, 6)
    lathe(-40, 50, -10, [(0, 26), (130, 24), (138, 16)], basalt, 6)
    light(0, -30, 50, 'ff8a3a')


# ---- Working things --------------------------------------------------------------------------------------------------

def kiln():
    c = ['a75337', 'ba5838', '96523b', 'c47a4e', '8f4a35']
    lathe(0, 0, -20, [(0, 212), (40, 206)], stone, 16)
    prof = [176, 182, 182, 176, 164, 146, 124, 100, 80, 68, 62]
    for k, r in enumerate(prof):
        n = 14
        for i in range(n):
            t = tau*(i+.5*(k % 2))/n
            if k < 3 and abs((math.degrees(t)-270+180) % 360-180) < 17:
                continue
            with at(cos(t)*r, sin(t)*r, 20+k*40, rz=math.degrees(t)):
                box(uni(-3, 3), 0, 20, 44, tau*r/n*1.03, 38, c)
    for z, r in ((136, 188), (300, 128), (440, 72)):
        hoop(0, 0, z, r, 10, 14, iron, 14)
    up(0, -120, 10, 100, 60, 130, '1d1415')
    with glow():
        for i in range(8):
            chunk(uni(-34, 34), -152, 20, 24, 14, uni(24, 80), ['f4a036', 'ee5d26', 'ffc754'], 0, .4)
    light(0, -200, 80, 'ff9a3c')
    for s in sides:
        up(s*60, -170, -10, 32, 50, 130, c)
    arch(0, -170, 118, 58, 28, 52, c, 7, .7)
    lathe(0, 0, 452, [(0, 44), (6, 42)], coal, 10)
    for i in range(3):
        for j in range(3-i):
            x = 230+j*32+i*16
            rod((x, -90, 16+i*27), (x, 40, 16+i*27), 16, 15, bark, 7)
    for x, y, s in ((-220, -110, 60), (-262, -60, 48), (-206, -40, 40)):
        lathe(x, y, 0, [(0, s*.3), (s*.4, s*.5), (s*.9, s*.38), (s*1.1, s*.24), (s*1.22, s*.3)], ['b5673f', 'c67a4a'] if s != 48 else [teal], 9)
    up(-240, 40, 0, 110, 70, 60, timber)
    for i in range(3):
        lathe(-270+i*30, 40, 60, [(0, 9), (14, 13), (24, 8)], ['c67a4a', '7f9aa6'], 7)
    solid(0, 0, 390, 390, 460)
    solid(262, -24, 110, 140, 90)
    solid(-236, -20, 130, 220, 70)


def aqueduct():
    """Ten metres of channel on one tall arch. Two set end to end share their piers."""
    c = ['cbb78f', 'bfa97f', 'd6c49e', 'b39d75']
    for s in sides:
        for k in range(8):
            up(s*440, 0, k*62-20, 118-k*2, 190-k*4, 61, c)
        up(s*440, 0, 470, 120, 200, 26, shade(c, 1.1))
    arch(0, 0, 486, 382, 62, 170, shade(c, 1.05), 15, .62)
    n = 14
    for i in range(n):
        x = (i+.5)*1000/n-500
        under = 486+413*.62*sqrt(max(0, 1-(x/413)**2)) if abs(x) < 413 else 486
        top = 800
        m = max(1, round((top-under)/62))
        for k in range(m):
            up(x+uni(-2, 2), 0, under+(top-under)*k/m, 1000/n-2, 158+uni(-4, 4), (top-under)/m, c)
    up(0, 0, 798, 1000, 196, 22, shade(c, 1.1))
    for s in sides:
        for i in range(8):
            if (i, s) in ((5, -1),):
                continue
            up((i+.5)*125-500, s*76, 820, 122, 40, 56, c)
    up(0, 0, 820, 1000, 112, 30, ['4f98a8', '5aa8b6'])
    with glow():
        for i in range(6):
            box(uni(-460, 460), uni(-34, 34), 851, uni(40, 90), 9, 2, 'c4eef2')
    ivy(130, -104, 860, 300, leaf, 36)
    ivy(190, -100, 860, 160, leaf, 30)
    for s in sides:
        for i in range(3):
            chunk(s*440+uni(-80, 80), uni(-130, 130), -8, uni(50, 80), uni(40, 60), uni(20, 40), c+moss[:1], uni(0, 90), .7)
        solid(s*440, 0, 122, 194, 490)
    solid(0, 0, 1000, 190, 150, 740)


def windmill():
    """A tower mill with its cap to the south and four sails set."""
    c = plaster
    lathe(0, 0, -20, [(0, 262), (60, 254), (64, 226)], stone, 12)
    prof = [(44, 222), (180, 202), (320, 182), (460, 164), (590, 150)]
    for (z0, r0), (z1, r1) in zip(prof, prof[1:]):
        lathe(0, 0, 0, [(z0, r0), (z1, r1)], c, 12, cap=False)
        hoop(0, 0, z1-10, r1+3, 12, 20, oak, 12)
    for i in range(12):
        t = tau*(i)/12
        beam((cos(t)*216, sin(t)*216, 46), (cos(t)*148, sin(t)*148, 592), 13, oak)
    # Gallery round the middle.
    lathe(0, 0, 306, [(0, 258), (14, 258)], timber, 12)
    for i in range(12):
        t = tau*(i+.5)/12
        beam((cos(t)*184, sin(t)*184, 226), (cos(t)*246, sin(t)*246, 306), 11, oak)
        up(cos(t)*250, sin(t)*250, 320, 10, 10, 66, oak)
    hoop(0, 0, 380, 250, 10, 10, oak, 12)
    # Cap, stage and shaft.
    lathe(0, 0, 590, [(0, 176), (24, 172), (80, 150), (140, 100), (176, 30)], [['7a4d30'], ['8a5a34', '9a6a3c', '7a4d30']], 12)
    chunk(0, 0, 764, 26, 26, 50, gold, 45, .2)
    rod((0, -60, 660), (0, -262, 676), 24, 22, oak, 8)
    for i in range(4):
        with at(0, -250, 676, ry=45+i*90+7):
            beam((0, 0, 0), (0, 0, 430), 17, oak, tip=.7)
            for k in range(8):
                box(36, 0, 74+k*50, 84, 7, 8, oak)
            box(78, 0, 250, 7, 7, 356, oak)
            for k in range(7):
                sheet([(8, -6, 78+k*50), (74, -6, 78+k*50), (74, -6, 126+k*50), (8, -6, 126+k*50)], ['efe7d2', 'e4d8bd'] if k != 6 else ['a8472f'])
    with at(0, -262, 676, rx=90):
        lathe(0, 0, 0, [(0, 34), (24, 24)], brass, 8)
    # Door, windows, sacks.
    up(0, -216, 0, 116, 50, 196, oak)
    up(0, -238, 6, 84, 12, 170, teal)
    box(28, -246, 86, 8, 8, 16, gold)
    up(0, -262, -20, 150, 70, 32, stone)
    for z in (240, 480):
        up(0, -186+(z-240)*.12, z, 62, 26, 70, oak)
        with glow():
            up(0, -196+(z-240)*.12, z+9, 42, 16, 52, 'ffc56a')
    for x, y in ((130, -250), (170, -216), (146, -210)):
        sack(x, y, 0, 58)
    with at(-170, -250, 34, rx=78):
        hoop(0, 0, 0, 50, 46, 20, granite, 10)
    light(0, -290, 200)
    door(0, -300)
    solid(0, 0, 440, 440, 560)
    solid(150, -226, 90, 90, 60)


def saltpan():
    """Six metres square and flat: brine between low banks, with the sky in it."""
    c = ['c9bda6', 'd6cbb5', 'b9ad96']
    brine = ['a9cfd6', 'b9d9dc', '9cc6d2', 'c9e2e2', 'd9c8d0']
    n = 6
    for i in range(n):
        for j in range(n):
            x, y = (i+.5)*92-276, (j+.5)*92-276
            t = (i+j)/(2*n-2)
            up(x, y, -14, 93, 93, 17, mix(pick(brine), 'f0dce0', .35*t))
    for s in sides:
        for i in range(8):
            up((i-3.5)*75, s*288, -18, 74, 25, 32+uni(-3, 3), c)
            up(s*288, (i-3.5)*75, -18, 25, 74, 32+uni(-3, 3), c)
    up(0, 0, -16, 552, 15, 25, c)
    # Bright streaks and crusts of new salt.
    for i in range(9):
        a = uni(-240, 200)
        box(a, uni(-240, 240), 4, uni(50, 120), 6, 2, 'f6fbfb')
    for i in range(16):
        s = pick(sides)
        chunk(uni(-260, 260), s*uni(236, 262) if i % 2 else s*uni(14, 40), 0, uni(30, 60), uni(18, 34), 7, snow, uni(0, 30), .7)
    for x, y, r in ((-170, 150, 52), (-60, 170, 40), (170, -150, 46)):
        lathe(x, y, 0, [(0, r), (r*.5, r*.6), (r*.9, r*.1)], ['f7f5f0', 'ece8e2', 'ffffff'], 8)
    beam((176, -96, 40), (90, -20, 6), 6, oak)
    box(90, -20, 9, 60, 9, 10, oak[2])
    for s in sides:
        solid(0, s*288, 600, 26, 16)
        solid(s*288, 0, 26, 600, 16)


def beehive():
    for x, s, h in ((-46, 1, 5), (44, .9, 5)):
        for i in sides:
            for j in sides:
                up(x+i*26, j*24, -8, 9, 9, 46, oak)
        up(x, 0, 36, 74, 68, 10, oak)
        for k in range(h):
            r = [32, 35, 33, 27, 16][k]*s
            lathe(x, 0, 46+k*15*s, [(0, r*.96), (7*s, r), (15*s, r*.94)], ['d8b158', 'caa14a', 'e2bf6c'], 10)
        box(x, -34*s, 56, 18, 8, 10, '3a2a20')
        chunk(x, 0, 46+h*15*s, 12, 12, 9, 'bd9340', 0, .5)
    for i in range(8):
        with glow():
            box(uni(-90, 90), uni(-70, -40), uni(50, 130), 4, 5, 4, 'ffc94a')
    for i in range(9):
        x, y = uni(-100, 100), uni(-66, 50)
        beam((x, y, 0), (x+uni(-4, 4), y, 24), 3, leaf)
        chunk(x, y, 22, 12, 12, 7, ['c53551', 'ffda63', 'a18bd2', 'f8b526'], uni(0, 90), .8)
    solid(0, 0, 170, 76, 120)


def scarecrow():
    beam((0, 0, -10), (0, 0, 170), 10, oak)
    beam((-78, 0, 128), (78, 0, 132), 8, oak)
    chunk(0, 0, 74, 46, 28, 68, ['7a4458', '6b3b4d'], 0, .9)
    for i in range(6):
        box(-20+i*8, uni(-10, 6), 66-uni(0, 12), 9, 9, 24, ['6b3b4d', '7a4458'])
    for s in sides:
        beam((s*20, 0, 130), (s*68, 0, 130), 23, ['7a4458', '6b3b4d'], 26)
        for k in range(4):
            beam((s*66, 0, 130), (s*(86+uni(0, 10)), uni(-10, 10), 122+uni(-14, 14)), 4, hay)
    box(8, -15, 104, 16, 3, 16, 'c98a2e')
    box(-12, -15, 90, 13, 3, 13, '3f6a8a')
    chunk(0, 0, 142, 34, 32, 34, ['d8c08a', 'cdb27e'], 4, .9)
    for s in sides:
        box(s*8, -17, 162, 6, 3, 6, '2a211f')
    for i in range(5):
        box((i-2)*5, -17, 150+abs(i-2)*1.6, 4, 3, 3, '2a211f')
    lathe(0, 0, 174, [(0, 34), (5, 33)], hay, 9)
    lathe(0, 0, 178, [(0, 19), (16, 15), (26, 4)], hay, 8)
    hoop(0, 0, 179, 19, 4, 6, wine, 8)
    for i in range(6):
        beam((uni(-10, 10), uni(-6, 6), 74), (uni(-22, 22), uni(-14, 14), 44), 4, hay)
    # A crow that has worked it out.
    chunk(58, 0, 142, 13, 22, 14, '2b2a35', 8, .8)
    chunk(58, -12, 152, 10, 11, 10, '2b2a35', 8, .8)
    box(58, -19, 156, 4, 8, 4, 'c98a2e')
    beam((58, 10, 148), (58, 26, 144), 8, '2b2a35', 3)
    for i in range(6):
        tuft(uni(-60, 60), uni(-30, 30), 0, 24, hay)
    solid(0, 0, 40, 30, 190)


def haystack():
    lathe(0, 0, -6, [(0, 128), (40, 138), (96, 128), (150, 92), (196, 46), (216, 14)], [hay, hay, hay, shade(hay, .92), shade(hay, .86)], 12)
    for i in range(54):
        t = uni(0, tau)
        z = uni(6, 190)
        r = 140*(1-(max(0, z-60)/170)**1.5)
        with at(cos(t)*r, sin(t)*r, z, rz=math.degrees(t), ry=max(0, z-60)*.34):
            box(0, 0, 0, 9, uni(30, 56), uni(20, 34), hay)
    beam((0, 0, 190), (0, 0, 250), 8, oak)
    beam((132, -86, 0), (92, -60, 172), 7, oak)
    for s in (-1, 0, 1):
        beam((92+s*3, -60, 170), (84+s*13, -56, 214), 4, steel)
    beam((82, -62, 176), (102, -52, 176), 4, steel)
    for i in range(12):
        t = uni(0, tau)
        chunk(cos(t)*uni(130, 180), sin(t)*uni(130, 170), 0, uni(30, 56), uni(16, 26), 6, hay, uni(0, 90), .7)
    solid(0, 0, 230, 230, 180)


pieces = [('Shrines and stones', [
    ('Shrine0', shrine0), ('Shrine1', shrine1), ('Shrine2', shrine2), ('Shrine3', shrine3), ('Stele', stele),
    ('StandingStone0', standing(260, 104, (2, 3), 3, 0, granite)), ('StandingStone1', standing(330, 118, (0, -4), 4, 1, mossy)),
    ('StandingStone2', standing(210, 132, (3, 2), 2, 2, ashlar)), ('Statue0', statue0), ('Statue1', statue1), ('Statue2', statue2)]),
    ('Ruins', [
    ('Ruin0', ruin0), ('Ruin1', ruin1), ('Ruin2', ruin2), ('Ruin3', ruin3), ('Ruin4', ruin4), ('Ruin5', ruin5),
    ('Ruin6', ruin6), ('Ruin7', ruin7), ('Ruin8', ruin8), ('Column', column),
    ('Rubble0', rubble(ashlar, rubble0)), ('Rubble1', rubble(sand, rubble1)), ('Rubble2', rubble(basalt, rubble2))]),
    ('Country', [
    ('Windmill', windmill), ('Aqueduct', aqueduct, 'fixed'), ('Kiln', kiln), ('SaltPan', saltpan), ('Beehive', beehive),
    ('Scarecrow', scarecrow), ('Haystack', haystack)])]
