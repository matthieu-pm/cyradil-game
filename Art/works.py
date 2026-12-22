"""Briarwell's restorable landmarks. Each has a ruined and a restored form built around its own front."""
import math
import random
from contextlib import contextmanager

from blocks import box, block, mesh, pick, rand, crest, scene, verts, oak, iron, brass, gold, teal
import highlands
from highlands import tile, stone, rock, leaf, road_gap

sides = (-1,1)
# Order matches Briar::Works: name, model, east, north.
sites = [
    ('West bridge','Bridge',-4500,-700), ('East bridge','Bridge',4500,-700), ('Mill','Mill',-3350,520), ('Docks','Docks',5030,1800),
    ('Market square','Market',-7250,-330), ('Shrine','Shrine',1900,-2600), ('Lamps','Lamps',0,0), ('Watchtower','Watchtower',-14200,-700),
]


@contextmanager
def work(model, stage):
    """Barriers made inside belong to this form of the landmark instead of the whole village."""
    start = len(scene.objects)
    yield
    for obj in list(scene.objects)[start:]:
        if obj.name.startswith('Barrier'):
            obj['work'] = f'{model}{stage}'


def make(v):
    beam, lantern, planter, barrel = v['beam'], v['lantern'], v['planter'], v['barrel']
    flowers, rubble, ivy, roof, stall = v['flowers'], v['rubble'], v['ivy'], v['roof'], v['stall']
    window, chimney, bench, lamp = v['window'], v['chimney'], v['bench'], v['lamp']
    timber, dark, cream, wine = v['timber'], v['beamwood'], v['cream'], v['wine']

    def part(name):
        return mesh(name, hidden=True)

    def top(x):
        return 98*(1-(x/800)**2)

    def crown(x, side):
        y = side*211
        for k in range(2):
            box(x, y, top(x)+12+k*28, 59, 48, 30, pick(rock))
        box(x, y, top(x)+59, 59, 55, 14, pick(stone))
        if rand(0,3) == 0:
            box(x, y, top(x)+68, 45, 41, 9, pick(leaf))

    def post(end, side, lit):
        x, y = end*740, side*211
        for i in range(4 if lit else 2):
            box(x, y, 18+34*i, 72, 72, 33, pick(stone))
        if lit:
            box(x, y, 148, 88, 88, 18, iron)
            lantern(x, y, 192)
            box(x, y, 218, 49, 46, 9, teal)
            box(x, y, 230, 20, 19, 18, brass)

    def span(lo, hi, gap=lambda x, j: False):
        for x in range(lo, hi, 50):
            for j in range(7):
                if gap(x, j):
                    continue
                y = (j-3)*54
                beam((x,y,top(x)-8), (x+49,y,top(x+49)-8), 22, pick(stone), 52)

    with work('Bridge', 1):
        for x in range(-800, 800, 50):
            tile([(x+i,j,top(x+i)) for i,j in [(0,-200),(50,-200),(50,200),(0,200)]], pick(stone))
        part('Deck')
        span(-800, 800)
        for x in range(-800, 800, 50):
            arch = -147+202*math.sqrt(max(0, 1-((x+25)/536)**2))
            h = top(x+25)-arch
            box(x+25, 0, arch+h/2-5, 51, 416, h, pick(rock))
        for s in sides:
            block(0, s*211, 1600, 47, 218)
            for i in range(21):
                t = math.pi*(i+.5)/21
                a, b = 548*math.cos(t), 205*math.sin(t)-137
                beam((a*.94,s*211,b-9), (a*1.04,s*211,b+32), 59, pick(stone), 47)
            for x in range(-780, 800, 60):
                crown(x, s)
            for end in sides:
                post(end, s, True)
        part('Bridge1')

    with work('Bridge', 0):
        def torn(x, j):
            edge = 470+40*math.sin(j*2.1)
            return abs(x+25) < edge
        span(-800, 800, torn)
        for end in sides:
            for x in range(480, 800, 50):
                h = top(x)+110-(800-x)*.02
                box(end*(x+10), 0, top(x)-h/2-6, 51, 400-rand(0,50), h, pick(rock))
            for s in sides:
                for x in range(560, 800, 60):
                    if rand(0,4):
                        crown(end*x, s)
                post(end, s, end*s > 0)
            for i in range(9):
                box(end*rand(180,470), rand(-190,190), rand(-122,-66), rand(44,110), rand(36,84), rand(34,72), pick(rock+stone))
        # Someone roped off the drop and left a plank out.
        for end in sides:
            for s in sides:
                box(end*600, s*150, 82, 20, 20, 150, pick(timber))
            beam((end*600,-150,128), (end*600,150,112), 7, cream)
            box(end*600, 0, 98, 8, 92, 40, pick(timber))
            box(end*604, 0, 98, 8, 60, 9, wine)
        beam((-470,40,40), (-160,75,-70), 40, pick(timber), 12)
        block(0, 0, 1230, 470, 420)
        part('Bridge0')

    def millhouse(restored):
        block(0, 330, 700, 640, 420)
        for i in range(-5, 6):
            for j in range(5):
                box(i*64, 14, 22+j*43, 62, 48, 42, pick(rock))
                box(i*64, 646, 22+j*43, 62, 48, 42, pick(rock))
        for s in sides:
            for i in range(10):
                for j in range(5):
                    box(s*338, 45+i*64, 22+j*43, 48, 62, 42, pick(rock))
        box(0, 330, 12, 660, 620, 24, dark)
        box(0, 330, 330, 660, 610, 230, 'cbb185' if restored else 'a8987c')
        for s in sides:
            for y in (12, 330, 648):
                box(s*336, y, 334, 32, 36, 244, dark)
            for x in (120, 336):
                box(s*x, 8, 334, 30, 30, 244, dark)
            beam((s*130,4,226), (s*326,4,444), 20, dark)
            window(s*226, 2, 330, restored, not restored)
        box(0, -6, 108, 172, 40, 216, dark)
        for i in range(-4, 5):
            box(i*17, -26, 103, 16, 13, 202, pick(oak))
        for z in (32, 176):
            box(0, -36, z, 156, 9, 13, iron)
        roof(0, 330, 452, 680, 640, ['8a5a34','9a6a3c','7a4d30'], 0 if restored else 2)
        # Axle and race on the river side.
        box(-440, 330, 250, 230, 40, 40, oak[0])
        for s in sides:
            box(-420, 330+s*250, 40, 60, 60, 300, pick(rock))
        if restored:
            chimney(230, 480, 610)
            lantern(-118, -40, 190)
            lantern(118, -40, 190)
            for i in range(5):
                box(300+(i%3)*58, -70+(i//3)*4, 28+(i//3)*48, 54, 44, 50, pick(['e6d3a4','dcc694','efe0b8']))
                box(300+(i%3)*58, -70+(i//3)*4, 56+(i//3)*48, 20, 20, 12, 'b79862')
            block(358, -68, 190, 70, 110)
            for k, icon in enumerate(['..#..','.###.','#.#.#','..#..']):
                for i, c in enumerate(icon):
                    if c == '#':
                        box((i-2)*20, -12, 268-k*18, 19, 8, 17, gold)
            planter(-236, -46, 170)
        else:
            rubble(250, -90, 30, 110)
            beam((-260,-120,12), (-60,-30,190), 22, pick(timber))
            ivy(-240, -12, 420, 22)
            ivy(210, -12, 380, 17)

    with work('Mill', 1):
        millhouse(True)
        part('Mill1')
        for i in range(12):
            t = i*math.pi/6
            c, s = math.cos(t), math.sin(t)
            for x in (-46, 46):
                beam((x,0,0), (x,232*c,232*s), 15, pick(oak))
                u = t+math.pi/6
                beam((x,226*c,226*s), (x,226*math.cos(u),226*math.sin(u)), 21, pick(timber))
            beam((-58,230*c,230*s), (58,230*c,230*s), 62, pick(timber), 12)
        box(0, 0, 0, 150, 46, 46, iron)
        part('MillWheel')
    with work('Mill', 0):
        millhouse(False)
        for i in range(12):
            if i in (2, 3, 4, 8):
                continue
            t = i*math.pi/6
            c, s = math.cos(t), math.sin(t)
            for x in (-686, -594):
                beam((x,330,200), (x,330+222*c,200+222*s), 15, pick(oak))
            if i % 3:
                beam((-698,330+226*c,200+226*s), (-582,330+226*c,200+226*s), 56, pick(timber), 12)
        part('Mill0')

    def jetty(restored):
        for i in range(11):
            x = 20-i*42
            if not restored and i in (3, 6, 7, 9, 10):
                continue
            tilt = 0 if restored else rand(-16,4)
            box(x, 0, 2+tilt, 40, 300, 12, pick(timber))
            box(x, 330, 2+tilt, 40, 260, 12, pick(timber)) if i < 5 and restored else None
        for x in (10, -190, -390):
            for y in (-142, 142):
                h = 170 if restored else rand(60,150)
                box(x, y, h/2-90, 28, 28, h, dark)
                if restored:
                    box(x, y, h-4, 34, 34, 9, brass)

    def boat(x, y, z, hull, sunk=False):
        for i in range(-4, 5):
            w = 96-abs(i)**1.7*7
            for s in sides:
                box(x+s*w/2, y+i*36, z+22+abs(i)*2, 15, 37, 40, hull)
                box(x+s*w/2, y+i*36, z+44+abs(i)*2, 19, 37, 8, cream)
            box(x, y+i*36, z+6, w, 37, 10, pick(timber))
        if not sunk:
            for i in (-2, 1):
                box(x, y+i*36, z+34, 84, 26, 9, oak[2])
            beam((x-70,y-30,z+52), (x+86,y+34,z+56), 9, oak[1])

    with work('Docks', 1):
        jetty(True)
        boat(-250, -260, -84, teal)
        boat(-240, 560, -84, wine)
        for x in (330,):
            box(x, 330, 14, 420, 380, 28, dark)
            for i in range(-4, 5):
                box(x+i*46, 140, 124, 45, 22, 216, pick(timber))
                box(x+i*46, 520, 124, 45, 22, 216, pick(timber))
            for s in sides:
                box(x+s*205, 330, 124, 22, 380, 216, pick(timber))
            for i in range(9):
                box(x, 330, 240+i*15, 470-i*44, 440, 16, ['3f6d74','4a7c80','386069'][i%3])
            box(x, 126, 96, 110, 22, 192, dark)
            box(x, 112, 94, 92, 8, 180, aqua := '2f7a78')
            block(x, 330, 440, 400, 280)
        for i in range(3):
            barrel(150+i*2, -150-i*92)
            box(150+i*2, -150-i*92, 92, 52, 52, 12, pick(['9fb8c4','8aa7b6']))
        block(150, -242, 90, 270, 100)
        # Nets drying by the hut.
        for x in (290, 510):
            box(x, -190, 96, 14, 14, 192, dark)
        beam((290,-190,184), (510,-190,184), 8, oak[1])
        for i in range(10):
            for j in range(6):
                if (i+j) % 2:
                    box(306+i*21, -190, 172-j*20, 20, 5, 19, pick(['c9bd92','b7aa7e']))
        block(400, -190, 240, 24, 190)
        lantern(20, -160, 118)
        lantern(20, 160, 118)
        part('Docks1')
    with work('Docks', 0):
        jetty(False)
        boat(-230, -250, -128, '5d4a3f', True)
        for i in range(-4, 5):
            if i not in (0, 2):
                box(330+i*46, 520, rand(30,80), 45, 22, rand(60,160), pick(timber))
        rubble(330, 330, 26, 170)
        beam((180,200,12), (420,420,120), 20, pick(timber))
        block(330, 380, 380, 320, 130)
        barrel(150, -150)
        block(150, -150, 80, 80, 90)
        part('Docks0')

    cloths = ['993841','477778','c98a2e','5b7a3f']
    spots = [(-880,120),(-300,120),(300,120),(880,120)]
    with work('Market', 1):
        for i in range(-19, 20):
            for j in range(-2, 13):
                x, y = i*68+(j%2)*34, j*46
                if (x/1330)**2+((y-230)/330)**2 < 1:
                    box(x, y, 1, 63, 42, 6, pick(stone+['c79a78','b9866a'] if (i+j) % 7 == 0 else stone))
        for (x, y), cloth in zip(spots, cloths):
            v['stall'](x, y+110, cloth, False)
        for k, (x, y) in enumerate(spots):
            for i in range(3):
                for _ in range(9):
                    box(x-111+i*102+rand(-28,28), y+30+rand(-18,18), rand(116,130), 17, 18, 18,
                        pick([['ad3130','dc483a'],['db9a27','ecc04a'],['82a039','6b9530'],['8fb4c4','b7d3dc']][(i+k)%4]))
        for x, y in [(-1120,470),(-590,500),(0,480),(590,500),(1120,470)]:
            barrel(x, y)
            box(x+76, y+10, 28, 66, 60, 56, pick(timber))
            box(x+76, y+10, 60, 54, 48, 12, pick(['ecc04a','ad3130','82a039','efe0b8']))
            block(x+40, y, 170, 90, 90)
        for x in (-1240, 0, 1240):
            box(x, 560, 180, 22, 22, 360, dark)
            box(x, 560, 366, 34, 34, 18, gold)
            block(x, 560, 34, 34, 360)
        v['pennants'](-1240, 560, 0)
        v['pennants'](0, 560, 1240)
        part('Market1')
    with work('Market', 0):
        v['stall'](-880, 230, cloths[0], True)
        for i in range(5):
            box(330+i*44, 230, 42, 42, 139, 15, pick(timber))
        for s in sides:
            box(418, 230+s*70, 62, 226, 11, 17, pick(timber))
            for j in range(12):
                t = j*math.pi/6
                box(418+47*math.cos(t), 230+s*85, 50+47*math.sin(t), 25, 13, 17, dark)
        block(418, 230, 260, 190, 110)
        rubble(-150, 280, 44, 190)
        rubble(900, 260, 40, 150)
        for x, y in [(-60,260),(840,300),(970,180)]:
            beam((x-120,y-60,14), (x+110,y+80,rand(40,120)), 20, pick(timber))
        block(-150, 280, 300, 260, 60)
        block(900, 250, 280, 240, 80)
        box(1240, 560, 90, 22, 22, 180, dark)
        ivy(-880, 90, 210, 9)
        part('Market0')

    def dais(broken):
        for r, z in [(330,8),(270,22),(210,36)]:
            for i in range(-6, 7):
                w = 2*math.sqrt(max(0, r*r-(i*r/6.5)**2))
                if w > 20:
                    box(i*r/6.5, 330, z/2+4, r/6.5+1, w, z, pick(stone))
        block(0, 330, 200, 200, 330)
        for i in range(6):
            t = i*math.pi/3+math.pi/6
            x, y = 290*math.cos(t), 330+290*math.sin(t)
            h = 260 if not broken else [260,90,40,150,30,210][i]
            for k in range(h//38):
                box(x, y, 24+k*38, 46-2*(k%2), 46-2*(k%2), 37, pick(stone))
            box(x, y, 12, 62, 62, 26, pick(rock))
            block(x, y, 60, 60, max(80,h))
            if not broken:
                box(x, y, 268, 66, 66, 18, 'd8c7a2')
                box(x, y, 286, 34, 34, 20, '4a3d38')
                box(x, y, 304, 24, 24, 26, 'ffb347')
                box(x, y, 320, 12, 12, 18, 'fff0a8')

    def swallow(z, whole):
        """Briarwell's household spirit: a swallow with a sprig in its beak."""
        pale, wing, blaze = 'e9dfc8', '49677a', 'b5563c'
        box(0, 330, 100, 120, 120, 130, pick(stone))
        box(0, 330, 172, 144, 144, 18, 'd8c7a2')
        crest(0, 268, 104, 9)
        if not whole:
            box(18, 336, 206, 70, 60, 52, pale)
            box(-40, 250, 60, 54, 46, 40, pale)
            return
        for i, (y, h, w) in enumerate([(360,0,54),(338,18,70),(314,40,66),(296,64,52)]):
            box(0, y, z+h, w, 44, 48, pale)
            box(0, y+9, z+h+18, w+6, 36, 26, wing)
        box(0, 280, z+94, 50, 50, 46, wing)
        box(0, 262, z+84, 34, 22, 26, blaze)
        box(0, 246, z+90, 12, 20, 9, gold)
        box(0, 236, z+92, 60, 6, 6, '6d904e')
        for s in sides:
            box(s*14, 262, z+102, 7, 6, 9, dark)
            box(s*24, 234, z+97, 16, 7, 10, '829a51')
            for k in range(6):
                box(s*(46+k*30), 344+k*14, z+58+k*21, 34, 66-k*7, 14, wing if k % 2 else '5c7e92')
                box(s*(46+k*30), 338+k*14, z+50+k*21, 32, 44-k*5, 8, pale)
            for k in range(4):
                box(s*(12+k*11), 394+k*26, z-8-k*6, 14, 34, 10, wing)

    with work('Shrine', 1):
        dais(False)
        swallow(206, True)
        for s in sides:
            planter(s*430, 40, 150)
            for k in range(5):
                box(s*(390+k*8), 160+k*78, 30, 80, 76, 60, pick(leaf))
                flowers(s*(390+k*8), 160+k*78, 56, 6, 26)
        for i in range(8):
            box(rand(-150,150), rand(50,110), 54, 13, 13, rand(16,34), 'f3e7c2')
        part('Shrine1')
    with work('Shrine', 0):
        dais(True)
        swallow(206, False)
        rubble(-120, 120, 26, 130)
        rubble(210, 520, 30, 120)
        for k in range(14):
            box(rand(-330,330), rand(40,640), 20, rand(30,70), rand(30,70), rand(24,60), pick(leaf))
        ivy(0, 262, 170, 9)
        part('Shrine0')

    spots = lamp_posts()
    with work('Lamps', 1):
        for x, y in spots:
            lamp(x*100, y*100)
        part('Lamps1')
    with work('Lamps', 0):
        for i, (x, y) in enumerate(spots):
            x, y = x*100, y*100
            h = rand(46,130)
            box(x, y, h/2, 20, 20, h, dark)
            for k in range(3):
                box(x, y, 13+k*22, 48-k*5, 48-k*5, 22, pick(rock))
            if i % 2:
                beam((x+30,y-10,8), (x+150,y+44,14), 17, dark)
            else:
                box(x-52, y-20, 12, 33, 33, 24, iron)
            block(x, y, 48, 48, 110)
        part('Lamps0')
    for x, y in spots:
        highlands.spot('lamp', 'Lamp', x, y-.58)

    def palisade(x, y, n, dx, dy, whole):
        for i in range(n):
            h = 210+rand(0,26)
            if not whole and i % 5 in (1, 2):
                h = rand(26,90)
            a, b = x+dx*i, y+dy*i
            box(a, b, h/2, 38, 38, h, pick(timber))
            box(a, b, h+10, 24, 24, 24, pick(timber))
        for z in (70, 160):
            if whole:
                beam((x,y-20,z), (x+dx*(n-1),y+dy*(n-1)-20,z), 15, dark)
        block(x+dx*(n-1)/2, y+dy*(n-1)/2, abs(dx*(n-1))+40, abs(dy*(n-1))+40, 240)

    with work('Watchtower', 1):
        palisade(0, 520, 13, 0, 40, True)
        palisade(0, -640, 13, 0, -40, True)
        for s in sides:
            for k in range(8):
                box(0, -200+s*300, 20+k*40, 74-(k%2)*8, 74-(k%2)*8, 40, pick(stone))
            block(0, -200+s*300, 80, 80, 330)
            lantern(0, -200+s*300-52, 250)
        box(0, -200, 342, 60, 700, 40, dark)
        box(0, -200, 372, 92, 740, 20, 'a55136')
        box(-36, -200, 300, 9, 190, 78, teal)
        # The tower stands on four raked legs over a stone foot.
        for i in range(-3, 4):
            for j in range(-3, 4):
                if max(abs(i), abs(j)) == 3:
                    for k in range(3):
                        box(i*46, 330+j*46, 21+k*42, 45, 45, 41, pick(rock))
        block(0, 330, 330, 330, 330)
        for a in sides:
            for b in sides:
                beam((a*138,330+b*138,120), (a*104,330+b*104,760), 34, dark)
        for z in (250, 420, 590):
            r = 132-(z-120)*.053
            for s in sides:
                beam((-r,330+s*r,z), (r,330+s*r,z+110), 18, pick(oak))
                beam((s*r,330-r,z), (s*r,330+r,z+110), 18, pick(oak))
        box(0, 330, 770, 330, 330, 26, pick(timber))
        for s in sides:
            for k in range(-3, 4):
                box(k*50, 330+s*158, 818, 42, 16, 78, pick(timber))
                box(s*158, 330+k*50, 818, 16, 42, 78, pick(timber))
            for t in sides:
                box(s*146, 330+t*146, 900, 24, 24, 250, dark)
        for i in range(8):
            w = 430-50*i
            box(0, 330, 1030+i*22, w, w, 24, ['98462f','b85a35','b15431'][i%3])
        box(0, 330, 1230, 18, 18, 130, brass)
        for k in range(6):
            box(20+k*17, 330, 1262-k*3, 18, 6, 52-k*6, wine if k % 2 else gold)
        box(0, 330, 812, 60, 60, 50, iron)
        for k in range(9):
            box(rand(-22,22), 330+rand(-22,22), 850, 16, 16, rand(26,62), pick(['f4a036','ee5d26','ffc754']))
        for z in range(140, 760, 38):
            box(0, 178, z, 64, 9, 9, oak[2])
        for s in sides:
            box(s*36, 178, 440, 9, 9, 660, dark)
        part('Watchtower1')
    with work('Watchtower', 0):
        palisade(0, 520, 13, 0, 40, False)
        palisade(0, -640, 13, 0, -40, False)
        for i in range(-3, 4):
            for j in range(-3, 4):
                if max(abs(i), abs(j)) == 3 and (i*3+j) % 4:
                    for k in range(rand(1,3)):
                        box(i*46, 330+j*46, 21+k*42, 45, 45, 41, pick(rock))
        block(0, 330, 330, 330, 140)
        for a, b, h in [(-1,-1,330),(1,-1,120),(-1,1,210),(1,1,80)]:
            box(a*138, 330+b*138, h/2, 34, 34, h, '3a2a28')
        beam((-150,240,20), (190,480,150), 26, '3a2a28')
        rubble(40, 330, 34, 170)
        for s in sides:
            box(0, -200+s*300, 60, 74, 74, 120, pick(stone))
            block(0, -200+s*300, 80, 80, 130)
        part('Watchtower0')

    for k, (label, model, x, y) in enumerate(sites):
        highlands.spot('work', model, x/100, y/100, k)
        built = '--restored' in v['sys'].argv
        for name in [f'{model}{int(built)}']:
            obj = v['bpy'].data.objects[name].copy()
            obj['preview'] = True
            obj.location = (x, y, 0)
            scene.collection.objects.link(obj)
            obj.hide_render = False
            obj.hide_set(False)


def lamp_posts():
    """Street corners along the lanes, clear of the lots, the bridges and the road itself."""
    found = []
    random.seed(77)
    for width, kind, gate, line in highlands.paths:
        if kind not in ('paved','dirt') or gate != '-':
            continue
        gone = 7.
        for (ax,ay), (bx,by) in zip(line, line[1:]):
            length = math.hypot(bx-ax, by-ay)
            gone += length
            if gone < 15 or not (-140 < bx < 122 and -48 < by < 56):
                continue
            nx, ny = (ay-by)/length, (bx-ax)/length
            for s in (1, -1):
                x, y = bx+nx*s*(width+.75), by+ny*s*(width+.75)
                if road_gap(x, y) < .25 or abs(abs(x)-45) < 10 or math.hypot(x, y) < 6:
                    continue
                if any(abs(x-a) < w/2+.7 and abs(y-b) < d/2+.7 for a, b, w, d in highlands.plots+[(*p,12,12) for p in highlands.fixed_lots.values()]):
                    continue
                if any(math.hypot(x-a, y-b) < 11 for a, b in found):
                    continue
                if any(abs(x-a) < w and abs(y-b) < d for a, b, w, d in [(-72.5,2,15,8),(-16,-27,8,8),(19,-24,6,6),(-33,8,6,7),(0,28,17,8),(55,20,6,8)]):
                    continue
                found.append((round(x,2), round(y,2)))
                gone = 0
                break
    return found
