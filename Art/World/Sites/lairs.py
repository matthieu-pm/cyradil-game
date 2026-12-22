"""Where the monsters sleep. The middle of a nest stays open so its owner can stand there."""
from .tools import *

soil = ['85653f', '7a5b3c', '6b4f35', '92734a']
brush = ['5b3928', '6b4231', '7a553a', '8c6a48']


def bonerod(a, b, r=6, c=bone):
    rod(a, b, r*.7, r*.7, c, 5)
    for p in (a, b):
        chunk(p[0], p[1], p[2]-r, r*2.6, r*2.6, r*2, c, uni(0, 90), .8)


def ribs(x, y, z, size, n=5, rz=0, c=bone):
    """A cage of ribs lying along its spine."""
    with at(x, y, z, rz=rz, s=size):
        for i in range(n+2):
            chunk(0, (i-(n+1)/2)*20, 62-abs(i-(n+1)/2)**2*1.6, 15, 17, 14, c, 0, .7)
        for i in range(n):
            q = 1-.09*abs(i-(n-1)/2)**1.6
            y0 = (i-(n-1)/2)*20
            for s in sides:
                limb([(s*5, y0, 66*q), (s*36*q, y0-3, 60*q), (s*50*q, y0-6, 30*q), (s*36*q, y0-10, 0)], [4.6, 4.4, 3.8, 1.8], c, 5)


def thorns(r, n, z, c=brush, gap=0, w=11, tall=40):
    """Branches woven round a bowl, left open to the south."""
    for i in range(n):
        t = tau*i/n+uni(-.1, .1)
        if gap and abs((math.degrees(t)-270+180) % 360-180) < gap:
            continue
        q = r*uni(.86, 1.12)
        u = t+uni(.32, .62)*pick(sides)
        p = q*uni(.92, 1.16)
        a = (cos(t)*q, sin(t)*q*.88, z+uni(-10, tall*.4))
        beam(a, (cos(u)*p, sin(u)*p*.88, z+uni(tall*.3, tall)), uni(w*.7, w*1.2), c, tip=.45)


def nest0():
    lathe(0, 0, -14, [(0, 262), (18, 250), (30, 214), (20, 176)], [soil, soil, ['6b5238', '5e4730']], 16, sy=.88)
    lathe(0, 0, -6, [(0, 190), (14, 170)], ['4e3d2b', '5b4833'], 12, sy=.88)
    thorns(224, 44, 14, gap=34, tall=70)
    thorns(204, 26, 44, gap=40, w=9, tall=74)
    for i in range(14):
        chunk(uni(-120, 120), uni(-90, 100), 6, uni(50, 90), uni(20, 36), 9, hay+['8d7a45'], uni(0, 180), .8)
    for x, y, r in ((-22, 44, 40), (38, 60, 36), (10, 92, 34)):
        with at(x, y, 8, rz=uni(0, 90), ry=uni(-14, 14)):
            lathe(0, 0, 0, [(0, r*.55), (r*.5, r*.8), (r*1.1, r*.72), (r*1.6, r*.36), (r*1.75, r*.1)], ['d8cfae', 'c9bd98', 'e4dcc0', '9c8f6e'], 8)
    ribs(-128, 6, 8, 1.1, 5, 24)
    skull(118, -36, 6, 2.4, -24)
    skull(-60, -112, 4, 1.6, 30)
    for i in range(9):
        t = uni(0, tau)
        a = (uni(-150, 150), uni(-150, 60), 12)
        bonerod(a, (a[0]+cos(t)*46, a[1]+sin(t)*46, 14), 6)
    for i in range(5):
        t = tau*(i+.4)/7
        limb([(cos(t)*230, sin(t)*200, 0), (cos(t)*270, sin(t)*236, 90), (cos(t)*246, sin(t)*214, 170)], [13, 10, 2], bone, 6)
    solid(0, 190, 380, 90, 80)
    for s in sides:
        solid(s*216, 10, 90, 300, 80)


def web(points, c=('dfe6ea', 'c9d4da')):
    """Spokes and rungs stretched over a corner given by its four ends."""
    a, b, d, e = map(Vector, points)
    f = lambda u, v: (a.lerp(b, u)).lerp(e.lerp(d, u), v)
    for i in range(5):
        u = i/4
        p = [f(u, v/3)-Vector((0, 0, 14*sin(pi*v/3)*sin(pi*u))) for v in range(4)]
        for m, n in zip(p, p[1:]):
            beam(m, n, 2.6, list(c))
    for j in range(1, 4):
        v = j/4
        p = [f(u/4, v)-Vector((0, 0, 16*sin(pi*u/4))) for u in range(5)]
        for m, n in zip(p, p[1:]):
            beam(m, n, 2.2, list(c))


def nest1():
    """A hollow under dead trees, hung with webs and what they caught."""
    wood = ['4b4149', '564a52', '40373f', '5f525a']
    silk = ['e6ebee', 'd5dde2', 'f2f5f7']
    lathe(0, 0, -16, [(0, 284), (18, 270), (21, 190), (19, 90)], ['5c5a49', '66634f', '53503f'], 14, sy=.86)
    tops = []
    for k, (t, h, bend) in enumerate([(200, 330, .5), (150, 420, .42), (92, 460, .3), (34, 400, .44), (-18, 320, .52)]):
        a = math.radians(t)
        x, y = cos(a)*240, sin(a)*205
        p = [(x, y, -20), (x*.98, y*.98, h*.4), (x*(1-bend*.5), y*(1-bend*.5), h*.78), (x*(1-bend), y*(1-bend), h)]
        limb(p, [34, 27, 19, 6], wood, 7)
        tops.append((p[2], p[1]))
        for u in (0, 2.2, 4.3):
            limb([(x, y, 20), (x+cos(u)*56, y+sin(u)*52, 4), (x+cos(u)*92, y+sin(u)*86, -12)], [18, 11, 3], wood, 5)
        limb([p[1], (p[1][0]*1.2, p[1][1]*1.2, h*.62), (p[1][0]*1.24, p[1][1]*1.24, h*.8)], [13, 8, 2], wood, 5)
    for (a, b), (c, d) in zip(tops, tops[1:]):
        web([a, c, d, b])
    web([tops[1][0], tops[3][0], tops[2][0], tops[2][0]])
    for x, y, z, s in ((-96, 62, 214, 1.), (84, 92, 236, 1.15), (6, 124, 262, .8)):
        lathe(x, y, z-96*s, [(0, 8*s), (22*s, 25*s), (62*s, 24*s), (92*s, 9*s)], silk, 8)
        line((x, y, z-4), (x*.9, y+20, z+116), 0, 3.4, silk[0], 1)
        for h in (28, 48, 66):
            hoop(x, y, z-96*s+h*s, 24*s, 3, 4, 'b9c4ca', 8)
    with glow():
        for x, y, r in ((-30, 96, 30), (22, 108, 36), (-6, 70, 24), (56, 78, 22), (-66, 82, 20)):
            lathe(x, y, 0, [(0, r*.6), (r*.6, r), (r*1.3, r*.7), (r*1.7, r*.2)], ['b9e6b0', 'd8f3c4', '9fd49a'], 8)
    light(0, 60, 70, 'b8f0a8')
    for i in range(12):
        t = uni(0, tau)
        r = uni(110, 220)
        beam((cos(t)*r, sin(t)*r*.8, 5), (cos(t+.9)*r*uni(.7, 1.1), sin(t+.9)*r*.76, 7), 3.4, silk, 2)
    skull(120, -84, 0, 1.7, -30)
    bonerod((-150, -70, 8), (-104, -98, 8))
    bonerod((-120, -118, 8), (-140, -66, 14))
    for x, y in ((-200, -120), (196, -130), (-250, 60)):
        boulder(x, y, uni(50, 80), ['5f5d5c', '6d6a68'], None)
    solid(0, 190, 340, 100, 200)
    for s in sides:
        solid(s*226, 60, 100, 220, 160)


def nest2():
    """Burrows: three mounds of thrown earth with dark ways down."""
    for x, y, r, turn in ((-150, 70, 150, -10), (140, 90, 172, 14), (4, -170, 92, 2)):
        with at(x, y, 0, rz=turn):
            for k, (q, z, n) in enumerate([(1., -14, 11), (.76, 34, 9), (.46, 74, 6)]):
                for i in range(n):
                    t = tau*(i+.5*(k % 2))/n
                    if k < 2 and abs((math.degrees(t)-270+180) % 360-180) < (34 if k else 30):
                        continue
                    s = r*.62*(1-.12*k)
                    chunk(cos(t)*r*q*.8, sin(t)*r*q*.7, z*r/150, s, s*.9, r*.42, soil, uni(0, 90), .66)
            chunk(0, 10, r*.62, r*.7, r*.62, r*.16, soil, 14, .6)
            up(0, -r*.2, 0, r*.84, r*.5, r*.5, '120d0b')
            for s in sides:
                chunk(s*r*.5, -r*.6, -8, r*.3, r*.32, r*.5, soil, s*14, .7)
            chunk(0, -r*.42, r*.5, r*.96, r*.34, r*.2, soil, 2, .8)
            # The apron of earth kicked out behind the digger.
            for i in range(4):
                chunk(uni(-r*.3, r*.3), -r*uni(.9, 1.2), -6, r*.46, r*.3, 12, soil, uni(-20, 20), .7)
            for i in range(4):
                t = uni(.3, 2.8)
                beam((cos(t)*r*.6, sin(t)*r*.5, r*.4), (cos(t)*r*.94, sin(t)*r*.8, r*.3), 5, brush, tip=.3)
            tuft(uni(-30, 30), r*.2, r*.74, r*.24, moss, 5)
    with glow():
        for x, y, z in ((122, 40, 40), (142, 38, 40), (-166, 26, 34), (-152, 28, 34)):
            box(x, y, z, 7, 5, 8, 'ffd86a')
    skull(96, -190, 0, 1.6, 20)
    bonerod((-150, -120, 8), (-110, -150, 8))
    bonerod((130, -96, 8), (170, -120, 8))
    solid(-150, 82, 220, 170, 110)
    solid(140, 104, 250, 190, 120)
    solid(4, -160, 130, 90, 60)


def boneheap():
    for i in range(16):
        t, r = i*2.4, 34*sqrt(i)
        chunk(cos(t)*r, sin(t)*r*.8, -8, uni(56, 90), uni(50, 76), 20+50*(1-r/140), ['b8a883', 'cfbf9b', 'a8966f'], uni(0, 90), .7)
    ribs(-34, 34, 34, 1.7, 6, 62)
    skull(62, -54, 22, 4.2, -18)
    for s in sides:
        with at(62, -54, 22, rz=-18):
            limb([(s*34, 10, 66), (s*76, 14, 92), (s*96, -8, 150)], [13, 10, 2], ['cfbf9b', 'b8a883'], 6)
    for i in range(24):
        t = uni(0, tau)
        r, u = uni(20, 128), uni(0, tau)
        z = 62*(1-r/150)+10
        a = (cos(t)*r, sin(t)*r*.8, z)
        bonerod(a, (a[0]+cos(u)*56, a[1]+sin(u)*50, max(8, z+uni(-26, 20))), uni(5, 8))
    skull(-104, -76, 4, 1.8, 24)
    skull(-12, -96, 16, 1.7, -8)
    skull(130, 34, 6, 1.6, -60)
    beam((-90, 60, 40), (-120, 78, 150), 8, steel, 3)
    up(-119, 77, 140, 6, 6, 6, brass)
    shield(-126, -8, 34, 32, wine, rx=50)
    solid(0, 0, 220, 180, 90)


def clawedrock():
    c = ['7d7568', '8b8274', '746c60']
    with at(rz=6):
        chunk(0, 10, -20, 210, 170, 130, c, 0, .92)
        chunk(-6, 14, 108, 186, 150, 104, c, 5, .84)
        chunk(10, 22, 208, 146, 116, 62, c, -6, .62)
        chunk(96, 34, -20, 90, 110, 120, c, 14, .7)
        chunk(-104, 30, -20, 96, 100, 84, c, -12, .7)
        # Four strokes, deep and pale at the edges.
        for i in range(4):
            x = -52+i*31
            for a, b in (((x+26, -74, 196), (x+10, -84, 118)), ((x+10, -84, 122), (x-8, -90, 46))):
                beam((a[0]+5, a[1]+4, a[2]), (b[0]+5, b[1]+4, b[2]), 15, 'a89c87', 12, .8)
                beam(a, b, 9, '2a2522', 12, .8)
        for i in range(3):
            x = 74+i*13
            beam((x, -26, 86), (x-14, -32, 34), 6, '2a2522', 10, .6)
        for x, y, z, r in ((-20, 36, 206, 100), (28, 10, 262, 70), (-100, 36, 58, 60), (100, 50, 92, 56)):
            chunk(x, y, z, r, r*.8, 14, moss, uni(-20, 20), .7)
    scree(0, -110, 130, 14, c, 14, 40, .3)
    for i in range(5):
        chunk(uni(-80, 80), -118+uni(-20, 16), 0, 8, 8, 20, 'd8cfae', uni(0, 90), .2)
    tuft(-128, -70, 0, 38)
    tuft(136, -50, 0, 34)
    solid(0, 14, 220, 170, 250)


pieces = [('Lairs', [('Nest0', nest0), ('Nest1', nest1), ('Nest2', nest2), ('BoneHeap', boneheap), ('ClawedRock', clawedrock)])]
