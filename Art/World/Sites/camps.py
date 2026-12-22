"""Camps and everything people carry to them."""
from .tools import *

straw = ['b99b57', 'a98b4c', 'c7aa66']


def ridge_side(w, h, d, s, c, y0, sag=9, nu=4, nv=8):
    def f(u, v):
        return (s*w/2*u, y0+d*v, h*(1-u)-sag*sin(pi*u)*(.6+.8*abs(sin(v*pi*2)))+6)
    cloth(f, nu, nv, c)


def tent0():
    w, h, d = 290, 205, 380
    y0 = -170
    stripe = ['d9c08f', 'e0c898', 'cdb27e']
    for s in sides:
        ridge_side(w, h, d, s, lambda i, j: 'a8472f' if j in (0, 7) else 'c1623c' if i == 3 else pick(stripe), y0)
        # Poles cross above the ridge, front and back.
        for y in (y0+6, y0+d-6):
            beam((s*(w/2+8), y, -10), (-s*16, y, h+34), 11, oak)
        for i, y in enumerate((-120, 20, 160)):
            line((s*w*.3, y, h*.4), (s*(w/2+62), y+(i-1)*18, 4), 0, 3.5, rope, 1)
            chunk(s*(w/2+64), y+(i-1)*18, 0, 7, 7, 18, oak, 0, .7)
    beam((0, y0-26, h+8), (0, y0+d+20, h+8), 11, oak[1])
    sheet([(-w/2+6, y0+4, 4), (-26, y0+4, 4), (-3, y0+4, h-4)], 'b8542f')
    sheet([(w/2-6, y0+4, 4), (w/2-34, y0-46, 4), (3, y0+4, h-4)], 'c4653d')
    sheet([(-w/2, y0+d-3, 4), (w/2, y0+d-3, 4), (0, y0+d-3, h)], stripe)
    box(0, 20, 3, w-26, d-30, 5, '4b372c')
    up(26, -30, 5, 84, 190, 12, 'a0453a')
    up(26, 40, 16, 72, 40, 14, cream)
    box(26, -80, 18, 88, 16, 4, gold)
    lantern(-18, y0+40, 142, .8)
    pennant(4, y0-20, h+66, 56, wine)
    beam((0, y0-22, h), (0, y0-22, h+72), 6, oak)
    solid(0, y0+d/2+12, w*.78, d-24, 190)


def tent1():
    """A round felt house with a painted door."""
    felt = ['e6dcc4', 'dccfb2', 'efe7d2']
    r = 232
    lathe(0, 0, -6, [(0, r+6), (26, r+4)], '8c6a45', 16)
    lathe(0, 0, 18, [(0, r), (132, r-4)], felt, 16)
    for z, h, c in ((22, 14, '9c3943'), (74, 9, 'c99355'), (134, 20, '9c3943')):
        hoop(0, 0, z, r+1, 9, h, c, 16)
    for i in range(16):
        t = tau*i/16
        if i not in (11, 12, 13):
            chunk(cos(t)*(r+3), sin(t)*(r+3), 98, 24, 24, 24, [teal, 'c98a2e'][i % 2], 45+math.degrees(t), 1)
    lathe(0, 0, 148, [(0, r+16), (44, r*.7), (78, r*.38), (92, r*.2)], [felt, felt, ['cfbf9f', 'd8c9a8']], 16)
    for k, (q, z, c) in enumerate([(.93, 158, '9c3943'), (.8, 176, 'c98a2e'), (.5, 219, '9c3943')]):
        for i in range(32 if k < 2 else 16):
            t = tau*(i+.5)/(32 if k < 2 else 16)
            if k != 1 or i % 2:
                chunk(cos(t)*(r+16)*q, sin(t)*(r+16)*q, z-6, 26, 26 if k else 40, 13, c, math.degrees(t), .7)
    for i in range(8):
        t = tau*(i+.5)/8
        line((cos(t)*(r+17), sin(t)*(r+17), 150), (cos(t)*50, sin(t)*50, 243), -7, 7, 'a5703e', 3)
        beam((cos(t)*(r+17), sin(t)*(r+17), 150), (cos(t)*(r+34), sin(t)*(r+34), 6), 5, rope)
    hoop(0, 0, 238, 46, 14, 16, oak, 10)
    for a in (0, 90):
        with at(z=250, rz=a):
            arch(0, 0, 0, 40, 8, 8, oak[2], 5, .6)
    up(0, -r+6, 0, 132, 44, 166, 'a34a35')
    up(0, -r-18, 8, 94, 8, 138, teal)
    for s in sides:
        up(s*26, -r-24, 20, 34, 6, 46, 'c98a2e')
        up(s*26, -r-24, 80, 34, 6, 46, 'c98a2e')
        up(s*62, -r-20, 0, 16, 16, 168, oak)
    up(0, -r-20, 160, 156, 24, 20, brass)
    up(0, -r-64, 0, 130, 88, 8, 'a0453a')
    up(0, -r-64, 5, 90, 60, 5, 'c98a2e')
    lantern(-92, -r-22, 128, .9)
    door(0, -r-50)
    solid(0, 0, r*1.5, r*1.9, 230)
    solid(0, 0, r*1.95, r*1.1, 230)


def tent2():
    """A lean-to open to the south, patched and strewn with leaves."""
    w = 330
    skin = ['7b8a55', '6d7c4b', '88965f']
    f = lambda u, v: ((u-.5)*w, -96+230*v, 176*(1-v)-12*sin(pi*v)*(1+.5*sin(u*9))+4)
    cloth(f, 7, 6, lambda i, j: 'a8472f' if (i, j) in ((2, 1), (2, 2)) else 'c9a266' if (i, j) == (5, 3) else pick(skin))
    for s in sides:
        beam((s*w*.47, -98, -8), (s*w*.47, -98, 188), 13, bark)
        beam((s*w*.47-14, -98, 178), (s*w*.47-24, -98, 206), 9, bark)
        beam((s*w*.47+14, -98, 178), (s*w*.47+24, -98, 206), 9, bark)
        line((s*w*.47, -98, 182), (s*(w*.47+46), -178, 4), 0, 4, rope, 1)
        chunk(s*(w*.47+46), -178, 0, 8, 8, 18, bark, 0, .7)
    beam((-w*.56, -98, 184), (w*.56, -98, 184), 12, bark)
    for i in range(16):
        chunk(uni(-120, 130), uni(-60, 60), 0, rand(40, 80), rand(26, 44), rand(9, 18), straw, uni(0, 90), .8)
    up(-44, -6, 14, 150, 66, 12, '4f6d7a')
    up(-104, -6, 22, 34, 58, 14, cream)
    sack(98, 6, 6, 52)
    sack(134, -38, 0, 40)
    up(102, -58, 0, 46, 34, 30, timber)
    lantern(52, -98, 158, .8)
    for i in range(9):
        q = uni(.1, .8)
        x, y, z = f(uni(.1, .9), q)
        chunk(x, y, z, 26, 22, 7, leaf, uni(0, 90), .7)
    solid(0, 90, w*.95, 110, 90)
    for s in sides:
        solid(s*w*.47, -98, 22, 22, 180)


def tent3():
    """A commander's pavilion: striped canvas, twin peaks, a map table inside the open front."""
    w, d, h = 620, 460, 218
    a, b = ['a8372f', '9c2f2d', 'b34136'], ['ead9b0', 'e0cda0', 'f1e4c2']
    n = 14
    up(0, 0, -20, w+30, d+30, 28, timber)
    up(0, 0, 8, w-20, d-20, 4, '7c3230')
    for i in range(n):
        x = (i+.5)*w/n-w/2
        c = a if i % 2 else b
        for k in range(2):
            up(x, d/2-6+uni(-3, 3), 8+k*h/2, w/n, 12, h/2, c)
        if abs(x) > 150:
            up(x, -d/2+6+uni(-4, 4), 8, w/n, 12, h, c)
    for s in sides:
        for j in range(10):
            up(s*(w/2-6)+uni(-3, 3), (j+.5)*d/10-d/2, 8, 12, d/10, h, a if j % 2 else b)
        # Curtains gathered against the opening.
        for k in range(4):
            box(s*(148-k*9), -d/2-6, 214-k*46, 40-k*4, 22, 48, a)
        box(s*124, -d/2-14, 72, 34, 28, 12, gold)
        beam((s*(w/2+4), -d/2-4, -10), (s*(w/2+4), -d/2-4, 262), 17, oak)
        beam((s*(w/2+4), d/2+4, -10), (s*(w/2+4), d/2+4, 262), 17, oak)
        chunk(s*(w/2+4), -d/2-4, 262, 26, 26, 30, brass, 45, .2)
        for y in (-d*.5, 0, d*.5):
            line((s*(w/2+4), y, 226), (s*(w/2+96), y*1.18, 2), 0, 5, rope, 1)
            chunk(s*(w/2+98), y*1.18, 0, 10, 10, 24, oak, 0, .7)
    # The roof swoops up to a peak over each mast.
    peak = lambda x: max(0, 1-abs(abs(x)-w*.24)/(w*.27))
    def roof(sy):
        def f(u, v):
            x = (u-.5)*(w+46)
            q = 1-v
            top = 292+150*peak(x)**1.6
            return x, sy*(d/2+24)*v, 226+(top-226)*q**1.7
        return f
    for sy in sides:
        cloth(roof(sy), n, 5, lambda i, j: a if i % 2 else b)
    for i in range(n):
        x = ((i+.5)/n-.5)*(w+46)
        for sy in sides:
            box(x, sy*(d/2+24), 216, (w+46)/n, 7, 34 if i % 2 else 24, b if i % 2 else 'c98a2e')
    for s in sides:
        beam((s*w*.24, 0, 0), (s*w*.24, 0, 512), 18, oak)
        chunk(s*w*.24, 0, 508, 30, 30, 34, gold, 45, .1)
        pennant(s*w*.24+6, 0, 500, 130, [wine, teal][s > 0])
    up(0, 40, 12, 170, 96, 62, dark)
    up(0, 40, 74, 200, 118, 10, oak)
    up(-6, 38, 84, 150, 84, 4, 'e8d9b0')
    for i in range(5):
        chunk(uni(-60, 60), 38+uni(-28, 28), 87, 9, 9, 14, [wine, teal][i % 2], 0, .5)
    up(0, -d/2-70, 0, 180, 120, 7, '8f3331')
    for s in sides:
        up(s*82, -d/2-70, 3, 14, 122, 6, gold)
        up(s*196, -d/2-52, 0, 13, 13, 96, dark)
        shield(s*196, -d/2-66, 78, 44, teal if s > 0 else wine)
        lantern(s*132, -d/2-40, 178, 1.1)
    door(0, -d/2-60)
    solid(0, d/2-10, w, 30, 260)
    for s in sides:
        solid(s*(w/2-6), 0, 34, d, 260)
        solid(s*(w/2-70), -d/2+4, 150, 34, 260)
    solid(0, 40, 200, 118, 90)


def campfire():
    for i in range(10):
        t = tau*i/10+uni(-.1, .1)
        chunk(cos(t)*56, sin(t)*56, -5, 32, 27, uni(20, 32), granite, math.degrees(t)+90, .76)
    lathe(0, 0, 0, [(0, 44), (6, 40)], '2a2322', 9)
    for i in range(6):
        t = tau*i/6+.3
        rod((cos(t)*46, sin(t)*46, 7), (cos(t+2.8)*10, sin(t+2.8)*10, 34), 7.5, 6, [bark[i % 3], '39281f'], 6)
    for i in range(7):
        chunk(uni(-24, 24), uni(-24, 24), 5, 14, 14, 8, ['ee5d26', '5a4038', 'f4a036'], uni(0, 90), .7)
    rod((-96, 60, 14), (60, 112, 14), 15, 14, bark, 7)
    flame(0, 0, 14, 52)
    flame(-14, 12, 12, 34)
    light(0, 0, 60, 'ff9a3c')
    solid(0, 0, 112, 112, 40)


def bedroll():
    c = ['4f6d7a', '58788a', '476371']
    for i in range(6):
        chunk(uni(-4, 4), -78+i*30, 0, 88+uni(-5, 5), 33, 13, 'a98b5c', 0, .94)
    for i in range(5):
        chunk(0, -76+i*27, 11, 82, 30, 13+3*sin(i*1.4), c if i != 4 else cream, uni(-2, 2), .92)
    chunk(0, 72, 12, 70, 32, 18, ['ead9b0'], 3, .8)
    beam((-52, -60, 24), (52, -60, 24), 8, 'c98a2e', 4)
    beam((-52, -6, 26), (52, -6, 26), 8, 'c98a2e', 4)
    # Pack, boots and a book beside the bed.
    chunk(78, 48, 0, 44, 32, 46, ['8a5a34'], 8, .84)
    chunk(78, 48, 42, 46, 34, 12, ['a5703e'], 8, .8)
    rod((54, 48, 62), (102, 52, 62), 10, 10, '7d8a55', 7)
    box(76, 30, 24, 22, 6, 18, 'a5703e')
    for s in sides:
        chunk(70+s*11, -46, 0, 15, 22, 9, '5b3928', 6, .9)
        chunk(70+s*11, -40, 7, 14, 13, 20, '6b4231', 6, .95)
    chunk(66, 4, 0, 24, 18, 6, wine, 24, 1)
    solid(0, 0, 88, 170, 26)


def cookpot():
    for i in range(3):
        t = tau*i/3+.5
        beam((cos(t)*72, sin(t)*72, -8), (-cos(t)*8, -sin(t)*8, 178), 9, bark)
    hoop(0, 0, 158, 9, 6, 12, rope, 6)
    chain((0, 0, 156), (0, 0, 104), 0, 14)
    arch(0, 0, 74, 34, 5, 5, iron, 6)
    lathe(0, 0, 38, [(0, 16), (8, 29), (22, 35), (36, 31), (42, 35), (46, 34)], iron, 10)
    lathe(0, 0, 80, [(0, 30), (2, 30)], 'b8703a', 10)
    for i in range(6):
        chunk(uni(-19, 19), uni(-19, 19), 80, 10, 9, 6, ['d9a04a', '7f9a45', 'c9562f'], uni(0, 90), .8)
    beam((8, 4, 78), (34, 14, 118), 5, oak)
    for i in range(8):
        t = tau*i/8
        chunk(cos(t)*42, sin(t)*42, -4, 24, 20, 18, granite, math.degrees(t), .76)
    for i in range(3):
        rod((cos(i*2.1)*34, sin(i*2.1)*34, 6), (-cos(i*2.1)*30, -sin(i*2.1)*30, 10), 6, 6, bark, 5)
    flame(0, -6, 8, 26)
    light(0, -10, 36, 'ff9a3c')
    # Bowls and a board of vegetables.
    up(96, -26, 0, 60, 38, 8, oak)
    for i in range(5):
        chunk(76+i*10, -26+uni(-9, 9), 8, 11, 11, 9, ['c9562f', '7f9a45', 'e4cc98'], uni(0, 90), .7)
    for i in range(3):
        lathe(-92, -20, i*7, [(0, 9), (8, 16)], cream, 7)
    solid(0, 0, 104, 104, 110)


def crates():
    crate(-48, 14, 0, 86, 6)
    crate(48, 26, 0, 72, -10)
    crate(-30, 20, 86, 62, 18)
    crate(62, -52, 0, 52, 24)
    sack(-42, -58, 0, 54)
    sack(-4, -66, 0, 44)
    up(48, 26, 72, 46, 40, 6, straw)
    for i in range(6):
        chunk(48+uni(-18, 18), 26+uni(-15, 15), 76, 16, 16, 13, ['c53e36', 'd45a3c', '8ba046'], uni(0, 90), .6)
    solid(-44, 14, 98, 96, 148)
    solid(48, 26, 84, 84, 74)
    solid(62, -52, 60, 60, 52)
    solid(-24, -62, 90, 46, 44)


def barrels():
    barrel(-44, 22)
    barrel(34, 34)
    barrel(-4, 26, 86, .92)
    barrel(56, -46, 34, .9, lying=70)
    for s in sides:
        chunk(56+s*20, -46+s*8, 0, 22, 44, 14, oak, 70, .6)
    lathe(-54, -52, 0, [(0, 22), (32, 25)], timber, 9)
    lathe(-54, -52, 30, [(0, 20), (2, 20)], '4d7f8c', 9)
    hoop(-54, -52, 18, 24, 5, 6, iron, 9)
    solid(-6, 28, 160, 78, 160)
    solid(56, -46, 70, 80, 66)
    solid(-54, -52, 48, 48, 34)


def cart():
    with at(0, 20, 74, rx=-7):
        for i in range(5):
            box((i-2)*31, 0, 0, 30, 230, 11, timber)
        for s in sides:
            for k in range(2):
                box(s*80, 0, 18+k*26, 10, 236, 22, oak)
            for y in (-104, 0, 104):
                box(s*87, y, 26, 11, 13, 70, dark)
            box(s*52, 0, -12, 15, 240, 15, dark)
            beam((s*52, -110, -8), (s*34, -290, -14), 13, oak, tip=.8)
        for k in range(2):
            box(0, 113, 18+k*26, 160, 10, 22, oak)
        beam((-46, -272, -13), (46, -272, -13), 11, oak)
        for i in range(10):
            chunk(uni(-52, 52), uni(-70, 80), 5+uni(0, 26), uni(46, 66), uni(46, 66), 30, hay, uni(0, 90), .72)
        sack(-44, -84, 6, 50)
        lathe(40, -84, 6, [(0, 18), (20, 26), (34, 18), (40, 20)], ['b5673f'], 8)
        lantern(80, -122, 58, .8)
    rod((-104, 20, 58), (104, 20, 58), 8, 8, iron, 6)
    for s in sides:
        wheel(s*98, 20, 58, 60, 13, oak, 8, 'x')
        wheel(s*98, 20, 58, 62, 15, iron, 0, 'x', 5, 12)
        chunk(s*98, 76, 0, 20, 24, 18, granite, 0, .7)
    solid(0, 20, 190, 250, 130)


def woodpile():
    for row in range(5):
        for i in range(7-row):
            if row == 4 and i == 0:
                continue
            x = (i-(6-row)/2)*31
            y = uni(-7, 7)
            c = pick(bark)
            rod((x, -72+y, 15+row*27), (x, 72+y, 15+row*27), 16, 15.5, c, 7, False)
            for s in sides:
                r = [(x+16*cos(t*tau/7), y+s*72.1, 15+row*27+16*sin(t*tau/7)) for t in range(7)]
                poly(r if s < 0 else r[::-1], ['d8ad70', 'c99a5c', 'e2bd84'])
    for s in sides:
        beam((s*122, 40, -10), (s*108, 40, 108), 12, oak)
        beam((s*122, -40, -10), (s*108, -40, 108), 12, oak)
    # Chopping block with the axe left in it.
    lathe(160, -46, -5, [(0, 30), (44, 27)], bark, 9)
    lathe(160, -46, 39, [(0, 25), (2, 25)], ['d8ad70'], 9)
    beam((164, -46, 44), (206, -70, 98), 8, oak)
    with at(166, -47, 44, rz=-30, ry=-38):
        chunk(0, 0, 0, 9, 30, 20, steel, 0, .6)
    for i in range(5):
        chunk(142+uni(-30, 50), -92+uni(-14, 20), 0, 34, 11, 11, ['d8ad70', 'c99a5c'], uni(0, 90), .8)
    solid(0, 0, 232, 150, 130)
    solid(160, -46, 60, 60, 46)


def weaponrack():
    for s in sides:
        beam((s*108, 34, -8), (s*100, 0, 156), 14, oak)
        beam((s*108, -34, -8), (s*100, 0, 156), 14, oak)
        beam((s*106, -30, 22), (s*106, 30, 22), 9, dark)
    for z, y in ((142, -8), (56, -22)):
        beam((-122, y, z), (122, y, z), 13, oak[1])
    c = [steel[1], steel[0]]
    for i, x in enumerate((-78, -44, -10)):
        beam((x, -34, 8), (x+4, -16, 112), 11, c, 4)
        beam((x+4, -16, 112), (x+4.5, -14, 124), 11, c, 4, .2)
        with at(x, -34, 8, rx=-10):
            up(0, 0, -4, 32, 7, 7, brass)
            up(0, 0, -24, 7, 7, 20, wine)
            chunk(0, 0, -32, 11, 9, 9, brass, 45, 1)
    for x in (26, 48):
        beam((x, -40, 0), (x+2, -8, 206), 7, oak)
        chunk(x+2, -8, 204, 16, 5, 36, steel, 0, .1)
        box(x+2, -9, 200, 11, 9, 9, wine)
    beam((80, -38, 0), (82, -12, 150), 8, oak)
    for s in sides:
        chunk(82+s*20, -14, 118, 26, 6, 32, steel, 0, 1.2)
    shield(-60, -46, 42, 34, teal, rx=70)
    shield(98, -52, 40, 32, wine, rx=70)
    solid(0, 0, 240, 74, 160)


def stake(x, y, h, r=13, c=bark, z=-20):
    rod((x, y, z), (x+uni(-3, 3), y+uni(-3, 3), h-26), r*1.05, r, c, 6, False)
    q = pick(['b08a5a', 'a17c4e'])
    rod((x, y, h-28), (x, y, h), r, 1.5, q, 6, False)


def palisade():
    for i in range(15):
        stake(-186+i*26.6, uni(-4, 4), uni(232, 266))
    for z in (76, 176):
        beam((-200, 17, z), (200, 17, z), 13, oak, 15)
        for i in range(5):
            box(-160+i*80, 9, z, 13, 38, 16, rope)
    for x in (-120, 120):
        beam((x, 96, -8), (x, 20, 160), 14, oak)
    for i in range(6):
        chunk(-170+i*68, -20, -8, 62, 26, uni(18, 30), ['85653f', '7a5b3c'], uni(-6, 6), .7)
    for x in (-150, -30, 70, 160):
        tuft(x, -34, 0, 28)
    solid(0, 6, 400, 44, 250)


def palisadegate():
    """Five metres clear between the towers, and more than four high."""
    for s in sides:
        for i in range(6):
            stake(s*(272+i*25), uni(-3, 3)-70, uni(292, 330), 14)
            stake(s*(272+i*25), uni(-3, 3)+70, uni(292, 330), 14)
        for y in (-70, 70):
            beam((s*258, y, 120), (s*410, y, 120), 13, oak, 34)
            beam((s*258, y, 240), (s*410, y, 240), 13, oak, 34)
        for j in range(4):
            stake(s*404, -42+j*28, uni(292, 326), 14)
            stake(s*268, -42+j*28, uni(292, 320), 14)
        for y in (-76, 76):
            beam((s*268, y, -20), (s*268, y, 540), 26, oak)
        up(s*336, 0, 268, 150, 150, 12, timber)
        # Leaves of the gate folded back along the walls of the passage.
        for i in range(4):
            up(s*269, 98+i*30, 12, 13, 28, 268, timber)
        for z in (60, 220):
            box(s*260, 144, z, 7, 122, 16, iron)
        flame(s*336, -70, 352, 40)
        lathe(s*336, -70, 320, [(0, 12), (30, 26)], iron, 8)
        beam((s*336, -70, 278), (s*336, -70, 322), 9, iron)
        light(s*336, -84, 380, 'ff9a3c')
        shield(s*300, -90, 190, 46, wine if s < 0 else teal)
        solid(s*335, 0, 160, 166, 540)
        solid(s*266, 142, 26, 126, 290)
    for i in range(7):
        box((i-3)*92, 0, 432, 90, 136, 12, timber)
    for y in (-76, 76):
        beam((-300, y, 418), (300, y, 418), 24, oak)
        for i in range(9):
            stake((i-4)*70, y, uni(500, 522), 12, z=430)
        beam((-300, y, 474), (300, y, 474), 11, oak)
    for s in sides:
        beam((s*262, -78, 330), (s*180, -78, 414), 17, oak)
        beam((s*262, 78, 330), (s*180, 78, 414), 17, oak)
    skull(0, -98, 424, 3.1)
    for s in sides:
        limb([(s*18, -92, 470), (s*56, -96, 486), (s*82, -100, 530)], [9, 7, 1.5], bone, 6)
    pennant(268, -76, 640, 120, wine)
    beam((268, -76, 530), (268, -76, 646), 9, oak)


def lookout():
    h = 560
    for i in sides:
        for j in sides:
            beam((i*142, j*142, -20), (i*96, j*96, h+190), 21, oak)
    for z0, z1 in ((20, 260), (280, 520)):
        a, b = 142-46*z0/750, 142-46*z1/750
        for s in sides:
            beam((s*a, -a, z0), (s*b, b, z1), 11, timber)
            beam((s*a, a, z0), (s*b, -b, z1), 11, timber)
            beam((-a, s*a, z0), (b, s*b, z1), 11, timber)
        for s in sides:
            beam((-b-8, s*b, z1), (b+8, s*b, z1), 14, oak)
            beam((s*b, -b-8, z1), (s*b, b+8, z1), 14, oak)
    for i in range(8):
        up((i-3.5)*38, 0, h, 37, 300, 12, timber)
    for s in sides:
        for z in (h+46, h+88):
            beam((-146, s*142, z), (146, s*142, z), 10, oak)
            beam((s*142, -146, z), (s*142, 146, z), 10, oak)
        for i in range(8):
            up((i-3.5)*36, s*148, h+8, 32, 7, 84, timber)
            up(s*148, (i-3.5)*36, h+8, 7, 32, 84, timber)
    # Thatched cap.
    for k in range(5):
        a = 172-k*34
        for i in range(-3, 4):
            for s in sides:
                box(i*a/3.5, s*(a-10), h+186+k*30+uni(-4, 4), a/3.5, 44, 32, hay)
                box(s*(a-10), i*a/3.5, h+186+k*30+uni(-4, 4), 44, a/3.5, 32, hay)
    chunk(0, 0, h+322, 40, 40, 44, 'bd9340', 45, .3)
    beam((-54, -160, -8), (-40, -110, h+40), 9, oak)
    beam((8, -160, -8), (8, -110, h+40), 9, oak)
    for i in range(14):
        t = i/14
        beam((-60+13*t, -162+50*t, 18+t*(h-6)), (14, -162+50*t, 18+t*(h-6)), 8, timber)
    lathe(64, -40, h+12, [(0, 24), (56, 24)], timber, 8)
    flame(64, -40, h+64, 24)
    light(64, -60, h+100, 'ff9a3c')
    pennant(100, -100, h+286, 110, teal)
    beam((96, -96, h+180), (96, -96, h+296), 8, oak)
    crate(-88, 86, 0, 62)
    barrel(90, 80, 0, .9)
    for i in sides:
        for j in sides:
            solid(i*130, j*130, 40, 40, h)
    solid(-88, 86, 66, 66, 62)
    solid(-20, -140, 90, 50, 200)


pieces = [('Camps', [
    ('Tent0', tent0), ('Tent1', tent1), ('Tent2', tent2), ('Tent3', tent3), ('Lookout', lookout),
    ('Palisade', palisade, 'fixed'), ('PalisadeGate', palisadegate, 'fixed')]),
    ('Camp gear', [
    ('Campfire', campfire), ('Bedroll', bedroll), ('Cookpot', cookpot), ('Crates', crates), ('Barrels', barrels), ('Cart', cart),
    ('Woodpile', woodpile), ('WeaponRack', weaponrack)])]
