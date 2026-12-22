"""Roads, passes, boats and guild posts. Anything afloat has the water at z = 0 and its bow to the north."""
from .tools import *
from .relics import ashlar, bluish

hullwood = ['8a5533', '9a6240', '7d4a2c', 'a56c46']
decking = ['ab6c43', 'b47541', 'c6884d', 'bb7647']
linen = ['efe2c2', 'e6d6b0', 'f5ebd2']
tar = ['3a2c28', '4a3830', '32262a']


def signpost():
    beam((0, 0, -10), (4, 0, 262), 15, oak)
    for i in range(5):
        t = tau*i/5+.4
        chunk(cos(t)*20, sin(t)*18, -6, 26, 24, 22, granite, uni(0, 90), .7)
    for z, a, w, c in ((214, 14, 104, oak[2]), (178, 172, 92, oak[0]), (142, -20, 84, oak[4])):
        with at(2, 0, z, rz=a):
            box(w*.42, -10, 0, w, 7, 27, c)
            beam((w*.92, -10, 0), (w*.92+22, -10, 0), 27, c, 7, .15)
            for i in range(4):
                box(w*(.16+i*.16), -14.5, uni(-2, 2), w*.09, 3, 8, cream)
            for s in sides:
                box(0, -14, s*8, 5, 4, 5, iron)
    chunk(4, 0, 260, 22, 22, 16, brass, 45, .2)
    beam((4, -2, 238), (40, -26, 246), 5, iron)
    lantern(42, -28, 224, .7)
    tuft(-24, -16, 0, 28)
    solid(0, 0, 34, 34, 260)


def milestone():
    with at(rx=-3, ry=3):
        chunk(0, 0, -20, 58, 34, 84, bluish, 0, .96)
        chunk(0, 0, 62, 56, 33, 26, bluish, 0, .6)
        box(0, -17.5, 50, 38, 3, 34, shade(bluish[0], 1.16))
        for x in (-10, 0, 10):
            box(x, -19.5, 50, 4, 2, 22, '4a4f5a')
        box(0, -18, 24, 20, 3, 5, '4a4f5a')
    chunk(10, 0, 84, 26, 24, 8, moss, 10, .7)
    for i in range(4):
        chunk(uni(-44, 44), uni(-30, 26), -6, 24, 20, 14, bluish, uni(0, 90), .7)
    tuft(-34, -14, 0, 26)
    tuft(36, -8, 0, 22)
    solid(0, 0, 60, 40, 86)


def beacon():
    c = ashlar
    lathe(0, 0, -20, [(0, 176), (44, 170)], stone, 12)
    for k in range(6):
        n = 9
        for i in range(n):
            t = tau*(i+.5*(k % 2))/n
            r = 128-k*7
            if k < 3 and abs((math.degrees(t)-270+180) % 360-180) < 33:
                continue
            with at(cos(t)*r, sin(t)*r, 24+k*50, rz=math.degrees(t)):
                box(uni(-3, 3), 0, 25, 62, tau*r/n*1.04, 48, c)
    lathe(0, 0, 322, [(0, 116), (24, 142), (40, 142)], shade(c, 1.08), 12)
    for i in range(8):
        t = tau*i/8
        chunk(cos(t)*126, sin(t)*126, 360, 40, 46, 34, c, math.degrees(t), .92)
    for i in range(4):
        t = tau*i/4+tau/8
        beam((cos(t)*30, sin(t)*30, 360), (cos(t)*70, sin(t)*70, 440), 9, iron)
    hoop(0, 0, 432, 70, 9, 14, iron, 10)
    hoop(0, 0, 396, 50, 7, 10, iron, 10)
    for i in range(6):
        t = tau*i/6
        rod((cos(t)*46, sin(t)*46, 372), (-cos(t)*20, -sin(t)*20, 466), 10, 8, bark, 6)
    flame(0, 0, 410, 90)
    flame(-20, 16, 400, 60)
    light(0, -20, 480, 'ff9a3c')
    up(0, -112, 24, 104, 40, 150, dark)
    up(0, -136, 24, 78, 12, 132, timber)
    for z in (52, 122):
        up(0, -143, z, 78, 5, 9, iron)
    for s in sides:
        up(s*50, -138, 24, 22, 34, 136, shade(c, 1.1))
    up(0, -140, 158, 126, 38, 24, shade(c, 1.12))
    chunk(0, -170, -8, 100, 50, 22, stone, 0, .92)
    for i in range(8):
        beam((-150-22, 60, 40+i*40), (-150+22, 60, 40+i*40), 6, oak)
    for s in sides:
        beam((-172 if s < 0 else -128, 60, 20), (-172+16 if s < 0 else -128+16, 60, 372), 9, oak)
    for i in range(3):
        for j in range(3-i):
            rod((160+j*30+i*15, -70, 14+i*25), (160+j*30+i*15, 40, 14+i*25), 15, 14, bark, 6)
    solid(0, 0, 270, 270, 360)
    solid(190, -14, 100, 120, 70)


def passgate():
    """Two stone posts and a snow roof over the road: five metres between them."""
    for s in sides:
        up(s*336, 0, -20, 172, 230, 50, shade(ashlar, .9))
        for k in range(8):
            for j in sides:
                chunk(s*336, j*48, 30+k*54, 146-k*3, 98, 55, ashlar, 0, .99)
        up(s*336, 0, 462, 176, 226, 26, shade(ashlar, 1.1))
        up(s*336, -104, 190, 40, 10, 96, dark)
        with glow():
            up(s*336, -106, 198, 26, 10, 80, 'ffbd4e')
        for x in sides:
            for z in (0, 90):
                up(s*336+x*24, -110, 186+z*1.1, 10, 10, 10, brass)
        lathe(s*336, -150, 0, [(0, 26), (18, 20), (60, 12), (74, 30), (90, 34)], iron, 8)
        flame(s*336, -150, 84, 36)
        light(s*336, -160, 120, 'ff9a3c')
        # Banners in no realm's colours: the pass belongs to whoever clears it.
        for i in range(6):
            box(s*336, -98-3*sin(i), 430-i*28, 62-(i == 5)*24, 7, 28, ['5b6472', '6b7482'] if i % 5 else brass)
        beam((s*262, 0, 330), (s*150, 0, 470), 26, oak)
        beam((s*336, -96, 490), (s*336, 96, 490), 30, oak)
    for y in (-66, 66):
        beam((-440, y, 502), (440, y, 502), 36, oak)
    for i in range(9):
        up((i-4)*98, 0, 520, 60, 210, 18, timber)
    # Steep roof with the snow still on it.
    for s in sides:
        for i in range(4):
            for j in range(9):
                with at((j-4)*106, s*(24+i*40), 672-i*33, rx=-s*39):
                    box(0, 0, uni(0, 4), 105, 54, 14, ['4a4f5e', '565b6b', '424756'])
        # The drift has slid by a different length in every column.
        for j in range(9):
            deep = [2.6, 1.9, 2.2, 1.2, .8, 1.4, 2.4, 2.9, 1.7][j if s < 0 else 8-j]
            with at((j-4)*106, s*(6+deep*20), 690-deep*16.5, rx=-s*39):
                chunk(0, 0, 4, 107, deep*51, 16, ['c9d6e2', 'd3dee8'], 0, .96)
    beam((-490, 0, 700), (490, 0, 700), 30, oak)
    for s in sides:
        chunk(s*486, 0, 690, 30, 44, 54, brass, 0, .5)
        for j in sides:
            beam((s*440, j*140, 560), (s*440, 0, 690), 20, oak)
    box(0, -90, 502, 190, 12, 60, teal)
    for i, x in enumerate((-60, -30, 0, 30, 60)):
        box(x, -98, 502, 16, 5, 30 if i != 2 else 16, gold)
    for s in sides:
        for i in range(4):
            chunk(s*uni(290, 430), uni(-170, 150), -8, uni(60, 110), uni(50, 80), uni(16, 34), snow+granite[:2], uni(0, 90), .7)
        solid(s*336, 0, 172, 230, 490)
        solid(s*336, -150, 70, 70, 100)


# ---- Piers and boats ------------------------------------------------------------------------------------------------

def jetty():
    for i in range(20):
        up(uni(-3, 3), (i+.5)*40-400, 108, 300+uni(-10, 6), 38, 12+uni(0, 1.5), decking if i % 7 else grey)
    for s in sides:
        beam((s*118, -400, 100), (s*118, 400, 100), 20, oak, 18)
        for y in (-330, 0, 330):
            rod((s*132, y, -230), (s*132, y, 176 if y else 150), 15, 14, tar, 7)
            hoop(s*132, y, 150 if y else 128, 15, 5, 12, rope, 7)
            chunk(s*132, y, 174 if y else 148, 26, 26, 7, ['5fa08a', '8a8f86'], 0, .8)
            lathe(s*132, y, -26, [(0, 17), (30, 16.5)], ['3f5f4a', '4d7058'], 7)
        for y in (-165, 165):
            beam((s*132, y-165, -30), (s*132, y+165, 80), 9, tar)
        line((s*132, -330, 158), (s*132, 0, 136), 26, 6, rope, 5)
        line((s*132, 0, 136), (s*132, 330, 158), 26, 6, rope, 5)
    for y in (-330, 0, 330):
        beam((-150, y, 84), (150, y, 84), 16, tar)
    beam((132, 330, 170), (132, 330, 262), 9, oak)
    beam((132, 330, 256), (104, 330, 256), 7, oak)
    lantern(102, 330, 232, .9)
    barrel(-96, 250, 120, .72)
    hoop(96, -230, 120, 22, 12, 9, rope, 9)
    hoop(96, -230, 129, 18, 11, 8, rope, 9)
    for i in range(4):
        beam((-150, -40, 6+i*28), (-150, -96, 6+i*28), 7, oak)
    solid(0, 0, 300, 800, 12, 108)
    for s in sides:
        for y in (-330, 0, 330):
            solid(s*132, y, 30, 30, 60, 120)
    solid(-96, 250, 50, 50, 62, 120)


class Hull:
    """Planked hull built from stations: length, beam, deck height, draught and how much the ends rise."""

    def __init__(self, length, beam_, deck, draught, sheer, n=14, bluff=2.2, stern=.72, wood=hullwood, paint=teal, strakes=5, rail=0, skip=None):
        self.L, self.B, self.deck, self.n, self.rail = length, beam_, deck, n, rail
        self.sheer, self.bluff, self.stern, self.draught = sheer, bluff, stern, draught
        rows = [self.section(i/n, strakes) for i in range(n+1)]
        tones = [[wood[(j*2+(i+j*2)//4) % len(wood)] for i in range(n)] for j in range(strakes)]
        for i in range(n):
            for s in sides:
                for j in range(strakes):
                    if skip and skip(i, j, s):
                        continue
                    a, b = rows[i], rows[i+1]
                    q = [(s*a[j][0], a[j][1], a[j][2]), (s*b[j][0], b[j][1], b[j][2]), (s*b[j+1][0], b[j+1][1], b[j+1][2]), (s*a[j+1][0], a[j+1][1], a[j+1][2])]
                    c = (paint if isinstance(paint, str) else paint[i//3 % len(paint)]) if j == strakes-1 else shade(tones[j][i], .72 if j == 0 else uni(.95, 1.04))
                    q = q if s > 0 else q[::-1]
                    if skip or not deck:
                        sheet(q, c)
                    else:
                        poly(q, c)
            for s in sides:
                a, b = rows[i][-1], rows[i+1][-1]
                if not (skip and skip(i, strakes-1, s)):
                    beam((s*a[0], a[1], a[2]), (s*b[0], b[1], b[2]), max(5, length*.007), oak, max(6, length*.009))
        # Transom.
        w = rows[0]
        ring = [(p[0], p[1], p[2]) for p in w]+[(-p[0], p[1], p[2]) for p in w[::-1]]
        sheet(ring, wood[0])

    def half(self, u):
        """Half breadth at u from stern (0) to bow (1)."""
        body = 1-max(0, (u-.5)/.5)**self.bluff
        return self.B/2*body*(self.stern+(1-self.stern)*min(1, u/.35)**.8)

    def top(self, u):
        return self.deck+self.rail+self.sheer*(abs(2*u-.92))**2.2

    def section(self, u, strakes):
        y = (u-.5)*self.L
        r, t = self.half(u), self.top(u)
        low = -self.draught*(1-.55*max(0, (u-.7)/.3)**2)
        out = []
        for j in range(strakes+1):
            q = j/strakes
            rake = self.L*.07*q*max(0, (u-.6)/.4)**1.5
            out.append((r*(.18+.82*q**.5), y+rake, low+(t-low)*q))
        return out

    def floor(self, z, u0=.02, u1=.94, c=decking, planks=8, inset=.95):
        steps = 10
        for i in range(steps):
            a, b = u0+(u1-u0)*i/steps, u0+(u1-u0)*(i+1)/steps
            za, zb = z(a) if callable(z) else z, z(b) if callable(z) else z
            for j in range(planks):
                p, q = 2*j/planks-1, 2*(j+1)/planks-1
                ra, rb = self.half(a)*inset, self.half(b)*inset
                ya, yb = (a-.5)*self.L, (b-.5)*self.L
                poly([(p*ra, ya, za), (q*ra, ya, za), (q*rb, yb, zb), (p*rb, yb, zb)], c)


def oar(a, b, c='c9935a'):
    a, b = Vector(a), Vector(b)
    beam(a, b, 6, c)
    d = (b-a).normalized()
    beam(b-d*4, b+d*44, 15, c, 4)


def rowboat():
    h = Hull(390, 150, 38, 26, 26, 10, 2.1, .74, paint=jade, strakes=4)
    h.floor(-4, .04, .84, oak, 5, .78)
    for u in (.2, .46, .7):
        w = h.half(u)*1.9
        up(0, (u-.5)*390, 22, w, 30, 7, decking)
    for s in sides:
        up(s*h.half(.46)*.98, -34, h.top(.46), 8, 8, 14, iron)
        oar((s*18, -30, 46), (s*150, -76, 12))
    hoop(0, 128, -4, 20, 10, 8, rope, 8)
    hoop(0, 128, 4, 16, 9, 7, rope, 8)
    chunk(-28, -132, 29, 34, 28, 22, 'b58a3d', 12, .9)
    beam((0, 186, 30), (0, 232, 74), 13, oak)
    lantern(0, 214, 92, .6)
    solid(0, 0, 130, 360, 60, -20)


def shrouds(x, y, top, h, beam_, spread, deck, c=tar):
    for s in sides:
        for t in sides:
            line((x, y, top), (s*beam_, y+t*spread, deck), 0, 5, c, 1)
        for k in range(1, 7):
            q = k/7
            z = top+(deck-top)*q
            line((x+(s*beam_-x)*q, y-spread*q, z), (x+(s*beam_-x)*q, y+spread*q, z), 0, 3.4, c, 1)


def squaresail(y, z, w, h, belly, cloth_c, mark=None, nu=8, nv=5, trim=None):
    """Hung from a yard, filled by a following wind."""
    beam((-w*.56, y, z), (w*.56, y, z), 13, oak)
    for s in sides:
        chunk(s*w*.57, y, z-8, 16, 16, 16, brass, 0, 1)
    f = lambda u, v: ((u-.5)*w*(1+.1*v), y+10+belly*sin(pi*(.12+.8*v))*(1-(2*u-1)**2*.55), z-8-v*h)
    c = lambda i, j: trim if trim and (j == nv-1 or i in (0, nu-1)) else pick(cloth_c)
    cloth(f, nu, nv, c)
    for s in sides:
        line(f(.5+s*.5, 1), (s*w*.5, y-70, z-h-60), 0, 3.4, rope, 1)
    if mark:
        n = max(len(r) for r in mark)
        unit = w*.5/n
        for j, row in enumerate(mark):
            for i, p in enumerate(row):
                if p == '#':
                    u, v = .5+(i-(n-1)/2)*unit/w, .3+(j+.5)*unit/h
                    x, yy, zz = f(u, v)
                    box(x, yy-3, zz, unit, 5, unit, trim or gold)


crown = ['..#..', '#.#.#', '#####', '.###.']


def cabin(y, z, w, d, h, wall=timber, roof_c=teal, lit=True):
    up(0, y, z, w, d, h, wall)
    for s in sides:
        up(s*w/2, y-d/2, z, 14, 14, h, dark)
        up(s*w/2, y+d/2, z, 14, 14, h, dark)
    up(0, y, z+h, w+26, d+26, 12, roof_c if isinstance(roof_c, list) else [roof_c])
    if lit:
        with glow():
            for i in (-1, 0, 1):
                up(i*w*.28, y-d/2-1, z+h*.4, w*.16, 6, h*.34, 'ffc56a')
        for i in (-1, 0, 1):
            up(i*w*.28, y-d/2-5, z+h*.4+h*.15, w*.18, 5, 5, dark)


def rails(h, u0, u1, n, rise, c=oak):
    for s in sides:
        last = None
        for i in range(n+1):
            u = u0+(u1-u0)*i/n
            p = (s*h.half(u), (u-.5)*h.L, h.top(u))
            up(*p, 7, 7, rise, c)
            q = (p[0], p[1], p[2]+rise)
            if last:
                beam(last, q, 9, c)
            last = q


def ferry():
    h = Hull(1180, 380, 70, 60, 46, 14, 3.4, .84, paint='a8472f')
    h.floor(66, .02, .95, decking, 10)
    rails(h, .04, .9, 9, 46)
    # One broad sail, amidships, with room round it for carts.
    rod((0, 70, 60), (0, 70, 860), 21, 13, oak, 8)
    squaresail(70, 790, 560, 420, 96, linen, crown, 8, 5, 'a8472f')
    shrouds(0, 70, 830, 760, 186, 90, 116)
    line((0, 70, 846), (0, 690, 150), 10, 5, tar, 4)
    line((0, 70, 846), (0, -560, 130), 10, 5, tar, 4)
    pennant(4, 70, 900, 130, 'a8472f')
    up(0, 70, 846, 7, 7, 66, oak)
    cabin(-430, 66, 210, 190, 130, timber, ['3f535f', '485c6a'])
    beam((60, -560, 180), (90, -650, -40), 13, oak)
    up(96, -652, -50, 12, 70, 120, oak)
    for s in sides:
        up(s*120, -210, 66, 34, 230, 34, oak)
        up(s*138, -210, 100, 10, 230, 30, oak)
    crate(-90, 250, 66, 74)
    crate(-84, 330, 66, 60)
    barrel(96, 290, 66, .9)
    barrel(100, 210, 66, .9)
    sack(90, 370, 66, 54)
    lantern(0, -330, 250, 1.1)
    lantern(0, 600, 178, 1.1)
    beam((0, 580, 110), (0, 600, 210), 9, oak)
    for s in sides:
        for u in (.3, .5, .7):
            with at(s*(h.half(u)+8), (u-.5)*1180, 50, ry=90):
                hoop(0, 0, -6, 24, 13, 13, rope, 8)
    solid(0, 0, 360, 1080, 76, -10)
    for s in sides:
        solid(s*186, -30, 20, 960, 60, 66)
    solid(0, -430, 220, 200, 140, 66)
    solid(0, 70, 50, 50, 400, 66)


def shipmast(y, foot, top, spread, half_, sails, colour, mark, flag):
    rod((0, y, foot), (0, y, top), 27, 13, oak, 8)
    lathe(0, y, foot+(top-foot)*.62, [(0, 30), (24, 52), (32, 52)], oak, 9)
    hoop(0, y, foot+(top-foot)*.62+32, 48, 6, 26, oak, 9)
    for z, w, h, m in sails:
        squaresail(y, z, w, h, w*.17, linen, mark if m else None, 9, 5, colour)
    shrouds(0, y, foot+(top-foot)*.62, 0, half_, spread, foot+50)
    pennant(5, y, top+30, 190, flag)
    up(0, y, top-6, 9, 9, 46, oak)


def ship():
    """Twenty-four metres, two masts, a stern castle with lit windows."""
    h = Hull(2140, 580, 210, 150, 110, 18, 2.6, .8, paint=teal, strakes=7, rail=60)
    h.floor(lambda u: 206, .02, .95, decking, 14, .98)
    # Gilded wales and gun-port shutters painted shut.
    for s in sides:
        for z in (120, 200):
            for i in range(12):
                u0, u1 = .04+i*.066, .04+(i+1)*.066
                q = lambda u: s*h.half(u)*(.18+.82*((z+150)/(h.top(u)+150))**.5)+s*4
                beam((q(u0), (u0-.5)*2140, z), (q(u1), (u1-.5)*2140, z), 10, brass, 14)
        for i in range(6):
            u = .2+i*.09
            x = s*(h.half(u)*(.18+.82*((165+150)/(h.top(u)+150))**.5)+4)
            box(x, (u-.5)*2140, 160, 12, 52, 46, 'c98a2e')
            box(x+s*3, (u-.5)*2140, 160, 12, 34, 30, '3a2c28')
    rails(h, .3, .84, 9, 36)
    # Stern castle in two steps.
    w = h.half(.12)*2
    for k in range(3):
        for i in range(6):
            up((i-2.5)*w/6, -1070+300, 206+k*46, w/6-2, 14, 45, timber)
        for s in sides:
            for i in range(5):
                up(s*(w/2-8), -1040+i*62, 206+k*46, 16, 61, 45, timber)
    up(0, -915, 340, w+16, 330, 14, decking)
    for s in sides:
        up(s*(w/2), -915, 354, 14, 330, 52, teal)
        up(s*(w/2), -915, 402, 20, 336, 10, gold)
        for i in range(3):
            with glow():
                box(s*(w/2+2), -1010+i*90, 280, 8, 46, 58, 'ffc56a')
            for t in sides:
                box(s*(w/2+5), -1010+i*90+t*28, 280, 8, 9, 72, brass)
        # Stairs up from the waist.
        for i in range(6):
            up(s*170, -756+i*26, 206, 74, 27, 132-i*22, oak)
        lantern(s*(w/2-4), -1086, 470, 1.6)
        beam((s*(w/2-4), -1070, 400), (s*(w/2-4), -1086, 440), 8, iron)
    up(0, -1078, 354, w, 16, 74, teal)
    up(0, -1080, 424, w+20, 24, 14, gold)
    up(0, -1092, 226, w-30, 24, 104, shade(teal, .9))
    with glow():
        for i in range(5):
            up((i-2)*w*.17, -1104, 240, w*.11, 8, 66, 'ffc56a')
    for i in range(6):
        up((i-2.5)*w*.17, -1108, 232, 10, 10, 84, gold)
    for j, row in enumerate(crown):
        for i, p in enumerate(row):
            if p == '#':
                box((i-2)*20, -1090, 406-j*16, 20, 8, 16, gold)
    # Wheel, hatch, boats and cargo.
    beam((0, -860, 354), (0, -860, 420), 16, oak)
    wheel(0, -872, 424, 48, 9, oak, 8, 'y')
    up(0, -100, 206, 190, 230, 20, oak)
    for i in range(5):
        box((i-2)*36, -100, 230, 12, 226, 8, dark)
    for i in range(6):
        box(0, -100+(i-2.5)*36, 231, 186, 12, 8, dark)
    with at(0, 250, 224, s=.8):
        g = Hull(330, 130, 38, 20, 20, 8, 2.1, .74, paint=jade, strakes=3)
        g.floor(0, .04, .84, oak, 4, .78)
    for x, y in ((-170, -330), (-200, -270), (190, -300)):
        barrel(x, y, 206, .9)
    crate(180, 90, 206, 76)
    crate(-190, 120, 206, 66)
    # Beak, bowsprit and the figure under it.
    beam((0, 900, 250), (0, 1420, 470), 26, oak, tip=.6)
    chunk(0, 1190, 236, 40, 60, 70, gold, 0, .8, (0, 10))
    chunk(0, 1206, 300, 30, 34, 34, 'e2c09a', 0, .8)
    for s in sides:
        limb([(s*18, 1180, 290), (s*66, 1130, 330), (s*90, 1040, 350)], [14, 10, 3], gold, 5)
        chain((s*110, 860, 262), (s*150, 1010, 20), 20, 26)
        with at(s*150, 960, 190):
            beam((0, 0, 60), (0, 0, -50), 11, iron)
            for t in sides:
                beam((0, 0, -50), (0, t*40, -20), 10, iron)
    shipmast(-300, 206, 1500, 170, 285, [(1370, 420, 280, False), (1020, 620, 420, True)], 'a8472f', crown, 'a8472f')
    shipmast(420, 206, 1340, 150, 250, [(1220, 380, 260, False), (900, 540, 370, True)], 'a8472f', crown, 'a8472f')
    line((0, -300, 1490), (0, 420, 1330), 26, 5, tar, 5)
    line((0, 420, 1330), (0, 1410, 468), 20, 6, tar, 5)
    line((0, -300, 1490), (0, -1080, 440), 20, 5, tar, 5)
    f = lambda u, v: (-6-30*sin(pi*v)*(1-u), 560+u*770*(1-v*.12)-v*40*(1-u), 1080-u*650-v*(560-u*520))
    cloth(f, 6, 4, lambda i, j: 'a8472f' if j == 3 else pick(linen))
    solid(0, 0, 560, 1900, 216, -10)
    for s in sides:
        solid(s*280, 0, 24, 1700, 110, 206)
    solid(0, -920, 480, 330, 200, 206)
    solid(0, -300, 60, 60, 600, 206)
    solid(0, 420, 60, 60, 600, 206)
    solid(0, 250, 120, 280, 60, 206)


def junk():
    """Eighteen metres, high in the stern, with battened sails the colour of rust."""
    lac = ['a8372f', '9c2f2d']
    h = Hull(1640, 470, 150, 110, 150, 15, 3.6, .88, wood=['6b4231', '7a4d38', '5e3a2c'], paint='a8372f', strakes=6, rail=40)
    h.floor(146, .02, .95, decking, 11, .98)
    rails(h, .3, .86, 8, 34, lac)
    w = h.half(.12)*2
    up(0, -640, 146, w-10, 270, 130, ['7a4d38', '8a5a40'])
    with glow():
        for i in range(4):
            up((i-1.5)*w*.2, -778, 180, w*.14, 6, 62, 'ffc56a')
        for s in sides:
            for i in range(2):
                box(s*(w/2-4), -700+i*120, 212, 8, 60, 56, 'ffc56a')
    for i in range(5):
        up((i-2)*w*.2, -782, 172, 9, 8, 78, lac)
    up(0, -640, 276, w+30, 310, 14, decking)
    for s in sides:
        up(s*(w/2+6), -640, 290, 10, 310, 40, lac)
        up(s*(w/2+6), -640, 328, 16, 316, 9, gold)
        lantern(s*(w/2-10), -790, 374, 1.4, 'ff9a5a')
        beam((s*(w/2-10), -780, 326), (s*(w/2-10), -790, 350), 8, iron)
        # Painted eyes, so it can find its own way.
        u = .9
        for rr, c, q in ((34, cream, 6), (19, '2a2230', 12)):
            with at(s*(h.half(u)*.86+q), (u-.5)*1640+30, 150, ry=s*78):
                lathe(0, 0, 0, [(0, rr), (5, rr*.9)], c, 9)
    up(0, -790, 290, w+20, 12, 46, lac)
    # Covered well amidships.
    for y in (-330, -130):
        for s in sides:
            beam((s*120, y, 146), (s*120, y, 290), 12, lac)
    for i in range(6):
        t0, t1 = pi*i/6, pi*(i+1)/6
        a, b = (cos(t0)*140, 286+sin(t0)*64), (cos(t1)*140, 286+sin(t1)*64)
        for j in range(3):
            y0, y1 = -350+j*80, -272+j*80
            sheet([(a[0], y0, a[1]), (a[0], y1, a[1]), (b[0], y1, b[1]), (b[0], y0, b[1])], ['b5975a', 'c4a668', 'a5884e'])
    rust = ['b5532e', 'c4623a', 'a6482a']

    def battened(y, foot, top, width, turn):
        rod((0, y, 146), (0, y, top), 24, 13, oak, 8)
        with at(0, y, 0, rz=turn):
            n = 7
            hgt = top-foot-90
            back, front = -.3, .7
            f = lambda u, v: ((back+u*(front-back))*width*(1-.24*v)+width*.14*v, -18-34*sin(pi*u)*(.4+.6*sin(pi*((v*n) % 1))), foot+hgt*v+u*70*v)
            for j in range(n):
                g = lambda u, v, j=j: f(u, (j+v)/n)
                cloth(g, 6, 2, lambda i, k: rust if j != n-1 else shade(rust, .86))
                a, b = f(0, j/n), f(1, j/n)
                beam((a[0]-10, a[1]-6, a[2]), (b[0]+10, b[1]-6, b[2]), 9, 'd1a86a')
            a, b = f(0, 1), f(1, 1)
            beam((a[0]-10, a[1]-6, a[2]), (b[0]+10, b[1]-6, b[2]), 13, oak)
            for j in range(n):
                p = f(1, j/n)
                line((p[0], p[1], p[2]), (width*.72, -150, 330), 0, 3, rope, 1)
        pennant(5, y, top+36, 150, gold, lac[0])
        up(0, y, top-6, 8, 8, 50, oak)
    battened(-80, 330, 1160, 560, 12)
    battened(420, 300, 930, 420, 18)
    crate(-110, 190, 146, 70)
    crate(-100, 270, 146, 56)
    for x, y in ((120, 160), (150, 220), (100, 240)):
        lathe(x, y, 146, [(0, 18), (26, 28), (54, 20), (62, 14), (70, 17)], ['3f6a8a', '4f7a98'], 8)
    line((0, 420, 926), (0, 900, 330), 12, 5, tar, 4)
    line((0, -80, 1150), (0, -780, 330), 14, 5, tar, 4)
    beam((0, -800, 330), (0, -850, -80), 16, oak)
    up(0, -850, -90, 14, 90, 150, oak)
    solid(0, 0, 450, 1500, 156, -10)
    for s in sides:
        solid(s*226, 20, 22, 1200, 80, 146)
    solid(0, -640, 420, 300, 160, 146)
    solid(0, -80, 60, 60, 500, 146)
    solid(0, 420, 60, 60, 500, 146)
    solid(0, -230, 270, 230, 10, 340)


def wreck():
    """A trader that came ashore on her side. Half her planks have gone to other people's roofs."""
    holes = lambda i, j, s: (i*7+j*5+(s > 0)*3) % 11 in (0, 4) and 3 < i < 13 or s > 0 and 6 < i < 10 and j > 2
    worn = ['6e5a4a', '7d6755', '5f4d40', '8a7360']
    with at(0, 0, 150, rz=74, ry=62):
        h = Hull(1900, 520, 170, 130, 90, 16, 2.6, .8, wood=worn, paint=['4f6d6a', '5d7d78'], strakes=6, skip=holes)
        for i in range(2, 16):
            u = i/17
            p = h.section(u, 5)
            for s in sides:
                q = [(s*(a[0]-12), a[1], a[2]) for a in p]
                for a, b in zip(q, q[1:]):
                    beam(a, b, 17, shade(worn, .8))
        beam((0, -950, -128), (0, 860, -128), 30, shade(worn, .7))
        for i in range(12):
            if i in (4, 5, 8):
                continue
            u = .06+i*.07
            up(0, (u-.5)*1900, 130, h.half(u)*1.86, 100, 10, decking if i % 3 else worn)
        rod((0, -160, 100), (10, -170, 560), 26, 21, worn, 8)
        rod((10, -170, 556), (16, -176, 610), 21, 5, ['c99a5c', 'b08a5a'], 7)
        up(0, -720, 150, 360, 260, 120, worn)
        for i in range(3):
            up((i-1)*100, -856, 180, 60, 10, 60, '241c1e')
    # The rest of the mast and its sail, further up the beach.
    beam((430, -330, 14), (820, -120, 40), 34, worn, tip=.8)
    f = lambda u, v: (470+u*300-v*60, -330+u*150-v*190, 24+26*sin(u*5+v*2)+10*v)
    cloth(f, 7, 4, lambda i, j: ['d9ccb0', 'cbbd9f', 'e2d6bb'] if (i, j) != (3, 1) else ['8a7a64'])
    # Ghost of a figurehead, crates, sand drifted against the hull.
    for x, y, w, d, hh in ((-560, -250, 330, 190, 90), (100, -290, 420, 170, 64), (620, 150, 330, 230, 80), (-300, 260, 480, 190, 90)):
        chunk(x, y, -20, w, d, hh+20, ['d9c394', 'cfb884'], uni(-14, 14), .5)
    crate(-240, -350, -8, 76, 20)
    crate(-140, -390, -14, 60, 50)
    barrel(-20, -350, 26, .9, lying=30)
    for i in range(16):
        x, y = uni(-700, 760), uni(-420, -250)
        chunk(x, y, 0, uni(50, 130), uni(14, 22), 9, worn, uni(-60, 60), .9)
    for x, y in ((-700, -160), (-420, -330), (300, -380)):
        boulder(x, y, uni(60, 110), ['6f7275', '7d8083'], ['4d7058'])
    chain((-760, 60, 160), (-980, -160, 10), 30, 34)
    solid(0, 40, 1700, 330, 420)
    solid(560, -200, 330, 200, 50)
    solid(-190, -370, 170, 90, 70)


# ---- Guild posts ----------------------------------------------------------------------------------------------------

def outpost():
    """Ten metres by eight: a stone ground floor, a jettied hall above, a lookout and a yard gate."""
    w, d = 820, 620
    up(0, 40, -20, w+60, d+60, 40, stone)
    gate = lambda m, z: abs(m-w/2) < 82 and z < 235
    bricks((-w/2, 40-d/2), (w/2, 40-d/2), 20, 270, 60, ashlar, 82, 54, None, gate)
    for s in sides:
        bricks((s*w/2, 40-d/2), (s*w/2, 40+d/2), 20, 270, 60, ashlar, 96, 54)
    bricks((-w/2, 40+d/2), (w/2, 40+d/2), 20, 270, 60, ashlar, 110, 54)
    up(0, 40, 286, w+20, d+20, 16, oak)
    # Buttressed corners and arrow slits.
    for i in sides:
        for j in sides:
            for k in range(5):
                chunk(i*(w/2+6), 40+j*(d/2+6), k*56-20, 116-k*8, 116-k*8, 58, shade(ashlar, .94), 0, .98)
    for s in sides:
        up(s*250, 40-d/2-34, 120, 22, 14, 90, '1d1a22')
        up(s*250, 40-d/2-30, 104, 60, 10, 14, shade(ashlar, 1.1))
        up(s*250, 40-d/2-30, 212, 60, 10, 14, shade(ashlar, 1.1))
    # Door.
    up(0, 40-d/2-8, 20, 170, 40, 226, '2a1f1e')
    for i in range(6):
        up((i-2.5)*26, 40-d/2-32, 20, 25, 14, 216, timber)
    for z in (70, 180):
        up(0, 40-d/2-40, z, 150, 8, 14, iron)
    arch(0, 40-d/2-20, 226, 96, 34, 72, shade(ashlar, 1.1), 7, .5)
    box(34, 40-d/2-44, 130, 10, 8, 20, gold)
    up(0, 40-d/2-80, -20, 220, 100, 36, stone)
    # Timber hall.
    f = 40-d/2-44
    up(0, 40, 302, w+40, d+60, 200, 'd8c49c')
    studs(0, f+20, 302, w+50, 200, 'e0cda6', dark, 8, True, 18)
    for s in sides:
        up(s*(w/2+22), 40, 302, 14, d+70, 200, 'cdb88e')
        for j in range(5):
            up(s*(w/2+28), 40+(j-2)*(d+40)/4, 302, 14, 20, 200, dark)
        for z in (312, 490):
            box(s*(w/2+28), 40, z, 14, d+70, 18, dark)
        for i in (150, 290):
            x = s*i
            with glow():
                up(x, f+4, 360, 62, 14, 84, 'ffc56a')
            for t in sides:
                up(x+t*36, f, 352, 11, 18, 100, dark)
            up(x, f, 398, 70, 18, 8, dark)
            up(x, f-8, 344, 96, 26, 12, oak)
            for k in range(4):
                chunk(x+(k-1.5)*20, f-12, 356, 18, 16, 16, ['c53551', 'ffda63']+leaf[:2], uni(0, 90), .7)
        for i in range(6):
            beam((s*(60+i*62), 40-d/2-10, 268), (s*(60+i*62), f, 304), 15, dark)
    gable(0, 40, 510, w+40, d+60, 330, ['4a5a66', '55666f', '3f4d59', '5f7078'], 7, 9, 36, 18, ridge=['3b4753'])
    # Gable end over the front.
    for i in range(7):
        q = 1-abs(i-3)/3.6
        up((i-3)*112, f+34, 500, 110, 12, 300*q, 'e0cda6')
    for s in sides:
        beam((s*(w/2+30), f+22, 512), (0, f+22, 836), 22, dark)
    up(0, f+26, 500, 20, 16, 320, dark)
    beam((-240, f+26, 640), (240, f+26, 640), 18, dark)
    # The board over the door, left plain for whichever guild holds the place.
    up(0, f-6, 330, 130, 16, 130, oak)
    up(0, f-14, 344, 96, 8, 100, brass)
    chunk(0, f-18, 362, 52, 8, 62, dark, 0, .8)
    # Watch platform at the back corner.
    for i in sides:
        for j in sides:
            up(-260+i*96, 230+j*96, 600, 22, 22, 420, oak)
    up(-260, 230, 850, 240, 240, 16, timber)
    for s in sides:
        up(-260, 230+s*116, 866, 240, 10, 62, timber)
        up(-260+s*116, 230, 866, 10, 240, 62, timber)
    for k in range(4):
        r = 156-k*38
        for s in sides:
            for i in range(3):
                box(-260+(i-1)*r*.66, 230+s*r*.6, 1020+k*34, r*.66, r*.8, 34, ['4a5a66', '55666f', '3f4d59'])
    chunk(-260, 230, 1150, 26, 26, 60, brass, 45, .2)
    lantern(-260, 130, 960, 1.2)
    # Chimney, yard lamps, stores.
    for k in range(5):
        chunk(290, 250, 640+k*54, 90, 90, 55, ashlar, uni(-3, 3), .97)
    up(290, 250, 908, 108, 108, 18, shade(ashlar, .8))
    for s in sides:
        up(s*140, f-60, 0, 16, 16, 210, oak)
        beam((s*140, f-60, 204), (s*140, f-94, 204), 9, iron)
        lantern(s*140, f-94, 172, 1.2)
    barrel(-330, f-30, 0)
    barrel(-250, f-44, 0, .9)
    crate(320, f-30, 0, 78)
    crate(320, f-30, 78, 52)
    door(0, f-80)
    solid(0, 40, w+70, d+70, 520)
    solid(-290, f-36, 170, 80, 90)
    solid(320, f-30, 90, 90, 120)


# The atlas gives each guild its pigment; the emblem is what it does for a living.
guilds = [
    ('953925', 'f2d9a0', ['....#....', '...###...', '..#####..', '.##.#.##.', '##.###.##', '..#.#.#..', '..#####..', '...###...', '.#######.']),   # Hearth Wardens: a hearth under a roof
    ('465888', 'eef4f8', ['....#....', '....#....', '..#.#.#..', '...###...', '#########', '...###...', '..#.#.#..', '....#....', '....#....']),   # White Survey: a surveyor's star
    ('ac6828', 'fff0c8', ['...###...', '.#######.', '##.....##', '##.....##', '##.....##', '##.....##', '.##...##.', '.##...##.', '###...###']),   # Copper Riders: a horseshoe
    ('207774', 'f4e3b8', ['...###...', '...#.#...', '...###...', '.#######.', '....#....', '#...#...#', '##..#..##', '.##.#.##.', '..#####..']),   # Sound Pilots: an anchor
    ('893849', 'f3e6cf', ['....#....', '....#....', '...###...', '..#####..', '.#######.', '.##.####.', '.##.####.', '..##.##..', '...###...']),   # Ink Divers: a drop of ink
    ('974d23', 'f6dfa6', ['....#....', '...###...', '....#....', '..#.#.#..', '.#..#..#.', '#...#...#', '#########', '#.#.#.#.#', '#########']),   # Well Lancers: a lance in a well
    ('116a69', 'f0e2b6', ['...#.....', '...##....', '...###...', '...####..', '...#####.', '...#.....', '#########', '.#######.', '..#####..']),   # Reed Fleet: a sail
    ('9b481f', 'f7dca2', ['..#.#.#..', '..#.#.#..', '#.#.#.#..', '#.#####..', '#.#####..', '#######..', '.######..', '..#####..', '...###...']),   # Ochre Hands: a hand
    ('415780', 'bfe8ee', ['....#....', '...###...', '..##.##..', '..#...#..', '..#...#..', '.##...##.', '.#######.', '...###...', '....#....']),   # Glass Choir: a glass bell
    ('236357', 'f7f3e8', ['....#....', '...###...', '..#####..', '...###...', '.#..#..#.', '###...###', '#########', '###...###', '.#.....#.']),   # Salt Sisters: three crystals
    ('943426', 'ffd08a', ['.....##..', '....##...', '...####..', '..####...', '....####.', '..####...', '.####....', '..##.....', '.##......']),   # Ash Runners: a running flame
    ('154453', 'ffc573', ['...#...', '..###..', '.##.##.', '##...##', '.##.##.', '..###..', '#..#..#', '.#####.', '...#...']),               # Hearth: the hall's own crest
]


def banner(i):
    ground, mark, emblem = guilds[i]

    def make():
        up(0, 0, -10, 84, 84, 32, stone)
        chunk(0, 0, 22, 60, 60, 26, ashlar, 0, .8)
        beam((0, 0, 40), (0, 0, 484), 13, oak)
        for z in (60, 240, 420):
            hoop(0, 0, z, 9, 5, 9, brass, 6)
        chunk(0, 0, 484, 26, 26, 14, brass, 45, 1)
        chunk(0, 0, 496, 22, 22, 32, gold, 45, .1)
        beam((-84, -10, 446), (84, -10, 446), 11, oak)
        for s in sides:
            chunk(s*88, -10, 438, 17, 17, 17, gold, 45, 1)
            line((s*70, -10, 446), (0, -4, 486), 0, 3.4, rope, 1)
        # Eight strips so the cloth can belly; the hem is cut to a swallowtail.
        n = 8
        w = 148/n
        fold = lambda x: -16-5*sin(x*.085+i)
        for k in range(n):
            x = (k-(n-1)/2)*w
            length = 226+22*abs(k-(n-1)/2)*(.62 if i % 2 else 1)-(34 if i % 3 == 2 and k % 2 else 0)
            box(x, fold(x), 440-length/2, w+.4, 6, length, mark if k in (0, n-1) else shade(ground, 1-.07*(k % 2)))
        cols = max(map(len, emblem))
        u = 106/9
        for j, row in enumerate(emblem):
            run = None
            for k, p in enumerate(row+'.'):
                if p == '#' and run is None:
                    run = k
                elif p != '#' and run is not None:
                    box(((run+k-1)/2-(cols-1)/2)*u, -25, 402-j*u*1.25, (k-run)*u, 5, u*1.26, mark)
                    run = None
        for s in sides:
            box(s*70, -12, 442, 12, 12, 16, gold)
        solid(0, 0, 70, 70, 480)
    return make


def siege0():
    """A ram under a hide roof."""
    for s in sides:
        for y in (-170, 170):
            beam((s*106, y, 60), (s*70, y, 330), 20, oak)
            wheel(s*128, y, 52, 54, 18, oak, 6, 'x', 12, 10)
        beam((s*106, -230, 66), (s*106, 230, 66), 24, oak)
        beam((s*92, -170, 170), (s*92, 170, 170), 13, oak)
    for y in (-170, 170):
        beam((-130, y, 62), (130, y, 62), 22, oak)
        beam((-86, y, 316), (86, y, 316), 20, oak)
        beam((-70, y, 320), (0, y, 398), 18, oak)
        beam((70, y, 320), (0, y, 398), 18, oak)
    for s in sides:
        for i in range(3):
            for j in range(6):
                with at(s*(20+i*46), (j-2.5)*78, 402-i*43, ry=s*43):
                    box(0, 0, uni(0, 5), 66, 80, 10, ['7a5a42', '8d6a4e', '6b4d39', '9a785a'])
    rod((0, -330, 170), (0, 250, 170), 36, 32, bark, 9)
    with at(0, 250, 170, rx=-90):
        lathe(0, 0, 0, [(0, 40), (50, 46), (90, 34), (120, 12)], iron, 9)
        for s in sides:
            limb([(s*26, 0, 50), (s*66, -4, 60), (s*80, 10, 96)], [13, 10, 3], brass, 6)
    for y in (-250, -90, 90, 200):
        with at(0, y, 170, rx=90):
            hoop(0, 0, -9, 38, 9, 18, iron, 9)
    for y in (-130, 130):
        for s in sides:
            line((s*30, y, 178), (s*56, y, 316), 0, 9, rope, 1)
    solid(0, 0, 290, 480, 380)
    solid(0, 290, 90, 130, 210)


def siege1():
    """Scaling ladders, hooks and a mantlet to run behind."""
    for k, (x, a) in enumerate(((-70, 9), (20, -4))):
        with at(x, 30, 20+k*26, rz=a):
            for s in sides:
                beam((s*32, -260, 0), (s*28, 260, 8), 12, oak)
                beam((s*28, 252, 4), (s*28, 292, 34), 10, iron, tip=.4)
            for i in range(11):
                beam((-34, -230+i*46, 1), (34, -230+i*46, 1), 8, timber)
    for y in (-130, 190):
        up(-20, y, 0, 240, 26, 18, oak)
    with at(160, -110, 0, rx=-13):
        for i in range(5):
            up((i-2)*36, 0, uni(6, 12), 35, 13, uni(178, 206), timber)
        for z in (50, 140):
            box(0, -10, z, 184, 9, 18, iron)
        for i in range(4):
            box((i-1.5)*44, -15, 50, 9, 6, 9, brass)
            box((i-1.5)*44, -15, 140, 9, 6, 9, brass)
        up(0, -10, 86, 54, 8, 26, '1d1a22')
        for x, z in ((-50, 116), (58, 74), (20, 164)):
            beam((x, -10, z), (x+uni(-8, 8), -52, z+uni(6, 18)), 4, oak)
            box(x+uni(-4, 4), -50, z+12, 9, 9, 3, cream)
    beam((130, -70, 100), (120, 40, -6), 12, oak)
    beam((190, -70, 100), (200, 40, -6), 12, oak)
    for i in range(3):
        hoop(-170, -150, i*8, 26-i*2, 11, 8, rope, 9)
    solid(-20, 30, 220, 530, 70)
    solid(160, -90, 200, 110, 190)


# ---- Chests ---------------------------------------------------------------------------------------------------------

def chest(kind, opened):
    wood, band, trim, w = [(oak, '8a7a64', '6d5d4a', 92), (['4a4654', '565262', '423e4c'], iron, steel[0], 104), (['7c2434', '8f2c3d', '6d1f2e'], gold, 'ffe09a', 116)][kind]

    def make():
        d, h = w*.62, w*.44
        for i in range(4):
            up(0, 0, 6+i*h/4, w, d, h/4-.6, wood)
        for s in sides:
            for t in sides:
                up(s*(w/2-4), t*(d/2-4), 0, 14, 14, h+8, band)
            up(s*w*.24, 0, 4, 11, d+5, h+3, band)
            with at(s*(w/2+4), 0, h*.62, ry=90):
                hoop(0, 0, -2, 10, 4, 4, trim, 7)
        up(0, 0, h+2, w+5, d+5, 6, band)
        if kind:
            up(0, 0, 0, w+7, d+7, 8, band)
        with at(0, d/2, h+8, rx=-106 if opened else 0):
            # A barrel lid, hinged along the back.
            r = d/2+1
            for i in range(6):
                t0, t1 = pi*i/6, pi*(i+1)/6
                a, b = (-r+cos(t0)*r, sin(t0)*r*.82), (-r+cos(t1)*r, sin(t1)*r*.82)
                poly([(-w/2, a[0], a[1]), (-w/2, b[0], b[1]), (w/2, b[0], b[1]), (w/2, a[0], a[1])], wood)
                poly([(-w/2, b[0], b[1]-1), (-w/2, a[0], a[1]-1), (w/2, a[0], a[1]-1), (w/2, b[0], b[1]-1)], shade(wood, .55))
                for x in (-w/2+4, -w*.24, w*.24, w/2-4):
                    beam((x, a[0], a[1]), (x, b[0], b[1]), 11, band, 6)
            for s in sides:
                ring = [(s*w/2, -r+cos(pi*i/6)*r, sin(pi*i/6)*r*.82) for i in range(7)]
                poly(ring if s > 0 else ring[::-1], wood)
                poly(ring[::-1] if s > 0 else ring, shade(wood, .55))
            for y in (-2*r, 0):
                box(0, y, 3, w+4, 6, 7, band)
            box(0, -2*r-4, 2, 20, 8, 22, trim)
            if kind == 2:
                chunk(0, -2*r-7, 0, 11, 6, 11, '5fd3c4', 45, .5)
                for i in range(3):
                    chunk((i-1)*w*.3, -r, r*.8, 12, 12, 12, trim, 45, .3)
        if not opened:
            box(0, -d/2-5, h-2, 18, 8, 18, trim)
            box(0, -d/2-9, h-3, 5, 3, 8, '2a2230')
        else:
            up(0, 0, h-6, w-14, d-14, 8, '2a1f1e')
            loot = [['c9b27a', '9aa5b5', 'b5673f'], ['cfd6de', 'ffc573', '9aa5b5'], ['ffd45c', 'ffc573', 'ffe69a']][kind]
            for i in range(10+kind*4):
                x, y = uni(-.4, .4)*w, uni(-.34, .34)*d
                chunk(x, y, h-2+uni(0, 5+kind*3), 13, 13, 7, loot, uni(0, 90), .7)
            if kind == 0:
                chunk(-20, 4, h, 26, 20, 16, 'a0453a', 20, .8)
                rod((8, -8, h+6), (34, 10, h+16), 5, 5, cream, 6)
            else:
                with glow():
                    for x, y, c in ((-24, -6, '6fe0ff'), (18, 8, 'ff8aa0' if kind == 2 else '8ff0a0'), (30, -10, 'ffe08a')):
                        chunk(x, y, h+8, 12, 12, 13, c, 45, .3)
                lathe(-4, 10, h+3, [(0, 7), (4, 3), (14, 3), (18, 11), (30, 12)], gold, 7)
                light(0, -8, h+40, 'ffd98a')
        solid(0, 0, w+8, d+8, h+(6 if opened else d*.5))
    return make


pieces = [('Roads', [
    ('Signpost', signpost), ('Milestone', milestone), ('Beacon', beacon), ('PassGate', passgate, 'fixed')]),
    ('Water', [
    ('Ship', ship, 'fixed'), ('Junk', junk, 'fixed'), ('Ferry', ferry, 'fixed'), ('RowBoat', rowboat, 'fixed'), ('Jetty', jetty, 'fixed')]),
    ('Wreck', [('Wreck', wreck)]),
    ('Guild posts', [('Outpost', outpost), ('Siege0', siege0), ('Siege1', siege1)]),
    ('Banners', [(f'Banner{i}', banner(i)) for i in range(12)]),
    ('Chests', [(f'Chest{k}', chest(k, False)) for k in range(3)]+[(f'ChestOpen{k}', chest(k, True)) for k in range(3)])]
