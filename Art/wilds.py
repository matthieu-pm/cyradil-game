"""Hand-built places in the country around Briarwell, and who or what waits at each."""
import math
import random
from contextlib import contextmanager

from mathutils import Matrix
from blocks import box, block, mesh, pick, rand, crest, scene, oak, iron, brass, gold, teal
import highlands
from highlands import places, height, spot, stone, rock, leaf, tile

sides = (-1,1)
clay = ['b5673f','c67a4a','a85a38','d08a58']
pale = ['c9b483','bda676','d2c194','a58f66']
blue = ['7f9aa6','8ca7b0','738d9b']
bark = ['5b3928','6b4231','4e3024']
hide = ['8d6a44','a37c50','765636']
ash = ['4a4340','5a504a','3b3534','6b5f56']
wax = ['f0e6c8','fbf3d8','e4d5ae']
glow = ['f4a036','ee5d26','ffc754']
dark = '462e2a'
parts = []


@contextmanager
def ground(x, y, z=None):
    """Build around a spot in the country, given in metres, standing on its ground."""
    first = len(scene.objects)
    yield
    z = height(x, y) if z is None else z
    move = Matrix.Translation((x*100, y*100, z))
    for obj in list(scene.objects)[first:]:
        if obj.type == 'MESH':
            obj.data.transform(move)
        else:
            obj.location = move @ obj.location


def part(name, kind='solid'):
    parts.append((kind, name))
    return mesh(name)


def make(v):
    beam, rubble, lantern, barrel, bench = v['beam'], v['rubble'], v['lantern'], v['barrel'], v['bench']
    timber, cream, wine, flowers, ivy = v['timber'], v['cream'], v['wine'], v['flowers'], v['ivy']

    def boulder(x, y, s, tint=None, solid=True):
        for i in range(5):
            box(x+rand(-s//5,s//5), y+rand(-s//5,s//5), s*.12*(i+1), s*(1-.13*i), s*(1-.13*i)*random.uniform(.8,1), s*.3, pick(tint or rock))
        if solid and s > 70:
            block(x, y, s*.9, s*.85, s*.9)

    def ring(x, y, r, z, h, tints, n=12, w=None):
        w = w or math.tau*r/n*1.12
        for i in range(n):
            t = math.tau*(i+.5)/n
            a, b = math.cos(t), math.sin(t)
            beam((x+a*r-b*.1,y+b*r,z), (x+a*r,y+b*r,z+h), w, pick(tints), w*.8)

    def jar(x, y, z, s, tints=clay, band=None, broken=False, lean=0):
        """A potter's crock: foot, belly, shoulder, neck and lip."""
        profile = [(0,.52),(.18,.74),(.36,.9),(.54,.94),(.72,.82),(.88,.58),(1.02,.44),(1.12,.54)]
        for k, (h, r) in enumerate(profile):
            if broken and k > 4:
                break
            for i in range(10):
                if broken and k > 1 and i in (7, 8) or broken and k == 4 and i % 3:
                    continue
                t = math.tau*(i+.5*(k%2))/10
                c = band if band and k in (3, 6) else pick(tints)
                box(x+math.cos(t)*r*s*.5+lean*h*s, y+math.sin(t)*r*s*.5, z+h*s, r*s*.36, r*s*.36, s*.2, c)
        box(x+lean*.9*s, y, z+s*(.5 if broken else .95), s*.5, s*.5, s*.08, '2b1f1f')

    def logs(x, y, n, along=True):
        for row in range(n):
            for i in range(n-row):
                d = (i-(n-row-1)/2)*44
                box(x+(0 if along else d), y+(d if along else 0), 21+row*38, 230 if along else 42, 42 if along else 230, 40, pick(bark))
                for s in sides:
                    box(x+(s*117 if along else d), y+(d if along else s*117), 21+row*38, 6 if along else 32, 32 if along else 6, 30, 'd0a067')
        block(x, y, 240 if along else 44*n, 44*n if along else 240, 38*n)

    def crate(x, y, s=62, z=0):
        box(x, y, z+s/2, s, s, s, pick(timber))
        for h in (8, s-6):
            box(x, y, z+h, s+6, s+6, 9, dark)
        if not z:
            block(x, y, s, s, s)

    def fire(x, y, big=1):
        for i in range(9):
            t = i*math.tau/9
            box(x+52*big*math.cos(t), y+52*big*math.sin(t), 10, 27, 27, 22, pick(rock))
        for i in range(4):
            t = i*math.pi/4
            beam((x-40*big*math.cos(t),y-40*big*math.sin(t),12), (x+40*big*math.cos(t),y+40*big*math.sin(t),24), 13, pick(bark))
        for i in range(13):
            box(x+rand(-24,24)*big, y+rand(-24,24)*big, 34, 14, 14, rand(22,72), pick(glow))
        block(x, y, 104*big, 104*big, 44)

    def tent(x, y, w, d, h, cloth, trim):
        for i in range(int(d//30)):
            for s in sides:
                for k in range(6):
                    t = (k+.5)/6
                    box(x+s*w*.5*(1-t), y+15+i*30, h*t, w/12+4, 31, h/6+5, trim if i % 4 == 3 else pick(cloth))
        for i in (0, int(d//30)-1):
            beam((x-w*.52,y+15+i*30,0), (x+18,y+15+i*30,h+36), 13, dark)
            beam((x+w*.52,y+15+i*30,0), (x-18,y+15+i*30,h+36), 13, dark)
        box(x, y+d*.55, h*.33, w*.62, d*.8, h*.55, '241a1c')
        block(x, y+d/2, w*.8, d, h)

    def banner(x, y, h, color, mark=gold):
        box(x, y, h/2, 15, 15, h, dark)
        box(x, y, h+6, 24, 24, 14, brass)
        box(x+38, y-3, h-22, 84, 9, 10, dark)
        for i in range(-3, 4):
            n = 104-abs(i)*11
            box(x+38+i*11, y-6, h-28-n/2, 11, 5, n, color if abs(i) < 3 else mark)
        box(x+38, y-11, h-74, 26, 4, 30, mark)
        block(x, y, 24, 24, h)

    def candle(x, y, z=0, big=1.):
        h = rand(14,46)*big
        box(x, y, z+h/2, 15*big, 15*big, h, pick(wax))
        box(x+rand(-6,6), y-7*big, z+h*.3, 8*big, 7*big, h*.5, wax[0])
        box(x, y, z+h+7*big, 6*big, 6*big, 13*big, 'ffb64a')

    def grave(x, y, wood=False):
        if wood:
            box(x, y, 42, 13, 12, 84, pick(bark))
            box(x, y, 58, 52, 11, 12, pick(bark))
        else:
            box(x, y, 34, 58, 18, 68, pick(stone))
            box(x, y, 72, 42, 17, 16, pick(stone))
            box(x, y-10, 42, 30, 3, 6, '6d6a61')
        for i in range(5):
            box(x+rand(-32,32), y-55-i*16, 6, rand(40,60), 20, 14, pick(['7a5b3c','6b4f35','85653f']))
        block(x, y, 60, 24, 80)

    def cage(x, y):
        box(x, y, 9, 190, 170, 18, pick(timber))
        for s in sides:
            box(x, y+s*82, 196, 196, 14, 16, pick(timber))
            box(x+s*91, y, 196, 14, 150, 16, pick(timber))
        box(x, y, 196, 12, 150, 10, iron)
        for i in range(-4, 5):
            for s in sides:
                box(x+i*22, y+s*80, 104, 10, 10, 176, iron)
                if abs(i) < 4:
                    box(x+s*90, y+i*20, 104, 10, 10, 176, iron)
        box(x+4, y-88, 102, 26, 12, 32, brass)

    def well_loved(x, y, n=8, r=150):
        for _ in range(n):
            flowers(x+rand(-r,r), y+rand(-r,r), 0, 5, 24)

    # ---- Bramble Kiln: Potter Fen's bottle kiln, half taken by thorns.
    a, b = places['BrambleKiln'][:2]
    with ground(a, b):
        for k in range(15):
            r = [205,214,214,208,196,180,160,138,118,100,86,76,70,70,78][k]
            for i in range(16):
                t = math.tau*(i+.5*(k%2))/16
                x, y = r*math.cos(t), 420+r*math.sin(t)
                if k < 4 and abs(x) < 62 and y < 420:
                    continue
                box(x, y, 24+k*47, r*.42, r*.42, 46, pick(['a75337','ba5838','b96844','8f4a35','c47a4e']))
        for k in (3, 8, 13):
            ring(0, 420, [208,118,72][(k-3)//5]+22, k*47+8, 12, [iron], 16)
        box(0, 330, 92, 104, 30, 190, '1d1415')
        for _ in range(22):
            box(rand(-40,40), 312, rand(16,80), 16, 14, rand(16,46), pick(glow))
        for s in sides:
            box(s*70, 212, 96, 38, 46, 196, pick(clay))
        box(0, 212, 208, 184, 50, 34, pick(clay))
        block(0, 420, 400, 400, 600)
        for t in (.3, 1.1, 2.2, 2.9, 3.9):
            px, py = 270*math.cos(t), 420+270*math.sin(t)
            for k in range(7):
                x, y = px-70*math.cos(t)*k/7+22*math.sin(k), py-70*math.sin(t)*k/7
                box(x, y, 28+k*52, 30, 30, 62, pick(['4a3032','5b3a3c']))
                if k % 2:
                    box(x+rand(-24,24), y-12, 40+k*52, 62, 52, 40, pick(['5f7a35','4f6a31']))
                    box(x+rand(-24,24), y-30, 52+k*52, 13, 13, 13, 'a33b56')
        part('Kiln', 'canopy')
    spot('light', 'Kiln', a, b+2.6, 900)
    with ground(a, b):
        # The potter's shelter, wheel and six cracked pitchers.
        for x in (-820,-420):
            for y in (120,470):
                box(x, y, 118, 20, 20, 236, dark)
                block(x, y, 24, 24, 236)
        for i in range(-3, 4):
            box(-620, 295+i*62, 262-abs(i)*24, 500, 64, 18, pick(['b58a3d','c79a48','a17c34']))
        box(-620, 295, 276, 512, 40, 20, 'd1a95a')
        part('KilnShelter', 'canopy')
    with ground(a, b):
        box(-620, 400, 60, 330, 76, 12, oak[1])
        for s in sides:
            box(-620+s*150, 400, 28, 18, 66, 56, dark)
        block(-620, 400, 330, 80, 90)
        for i in range(6):
            jar(-748+i*51, 400, 72, 44, clay, None, i in (1, 4))
            box(-742+i*51, 376, 96, 4, 4, 26, '3a2522')
        box(-560, 210, 28, 74, 74, 56, oak[3])
        ring(-560, 210, 42, 56, 9, [pick(timber)], 12)
        jar(-560, 210, 62, 40)
        block(-560, 210, 84, 84, 100)
        for i in range(16):
            box(-860+rand(-70,70), -120+rand(-60,60), rand(10,60), rand(44,84), rand(44,84), 42, pick(blue))
        block(-860, -120, 170, 150, 80)
        logs(620, 520, 4)
        for i, (x, y, s) in enumerate([(430,130,92),(560,40,70),(700,150,110),(-320,-520,84),(330,-480,60)]):
            jar(x, y, 0, s, clay, teal if i % 2 else gold, i in (2, 3))
            block(x, y, s, s, s)
        rubble(480, -80, 34, 160)
        lantern(-420, 90, 150)
        bench(-1000, 330)
        part('KilnYard')
    spot('npc', 'Fen', a-6.2, b+1, 0, 180)
    spot('recruit', 'Orla', a+4.4, b-2.2, 0, 200)
    for x, y in [(-9,-2.6),(-7,-3.2),(11,4)]:
        spot('node', 'Clay', a+x, b+y)

    # ---- Swallow Pit: a clay working with nest pillars left standing.
    a, b = places['SwallowPit'][:2]
    pillars = [(-7.5,5,520),(6.5,6.5,610),(-2,9,450),(9,-3.5,400),(-9.5,-4.5,470)]
    for k, (x, y, h) in enumerate(pillars):
        with ground(a+x, b+y):
            for i in range(h//46):
                r = 170-abs(i*46-h*.45)*.16
                box(rand(-9,9), rand(-9,9), 22+i*46, r, r*.95, 47, pick(blue if i % 5 == 2 else pale))
            for _ in range(15):
                z = rand(130,h-50)
                box(rand(-58,58), -84, z, 24, 16, 22, '3a2c26')
                box(rand(-58,58), -88, z-14, 30, 14, 7, pick(['8a7350','9c8259']))
            box(0, 0, h+6, 150, 140, 26, pick(leaf))
            block(0, 0, 160, 150, h)
            part(f'Pillar{k}', 'canopy')
    with ground(a, b):
        for i in range(-7, 8):
            box(i*62, -340, 7, 16, 170, 12, pick(bark))
        for s in sides:
            box(0, -340+s*52, 17, 930, 11, 13, iron)
        for x in (160,):
            for i in range(-2, 3):
                box(x+i*38, -340, 64, 37, 118, 70, pick(timber))
            box(x, -340, 104, 200, 130, 12, iron)
            for _ in range(12):
                box(x+rand(-78,78), -340+rand(-44,44), 114, 44, 44, 34, pick(blue))
            for s in sides:
                for t in sides:
                    ring_x = x+s*66
                    box(ring_x, -340+t*66, 24, 46, 12, 46, iron)
            block(x, -340, 210, 140, 130)
        rubble(-420, 300, 34, 160)
        for i in range(3):
            boulder(rand(-700,700), rand(300,700), rand(80,130), pale)
        part('PitFloor')
    spot('den', 'PitGolem', a, b+3.5, 6)
    for x, y, l in [(-6,-1,3),(5,-7,4),(-10,2,4),(8,2,5)]:
        spot('den', 'Claykin', a+x, b+y, l)
    for x, y in [(-12.5,2),(-11,-8),(0,-11),(12.5,-1),(11.5,8),(2.5,12.5),(-6.5,12)]:
        spot('node', 'Clay', a+x, b+y)
    for x, y in [(13.5,4),(-13.5,-3)]:
        spot('node', 'Ore', a+x, b+y)
    spot('swallows', 'Swallows', a, b+4)
    a, b = places['QuarryYard'][:2]
    with ground(a, b):
        tent(-260, 120, 300, 240, 200, ['b98f58','c79d64','a9804e'], '7d5a35')
        fire(120, -40)
        crate(330, 190)
        crate(330, 190, 46, 62)
        crate(400, 150, 54)
        for i in range(3):
            beam((250+i*26,-200,8), (330+i*26,-160,90), 9, oak[1])
            box(332+i*26, -158, 94, 46, 12, 13, iron)
        barrel(-60, 330)
        block(-60, 330, 80, 80, 90)
        # A gallows crane reaches over the pit.
        box(-480, -260, 180, 34, 34, 360, dark)
        beam((-480,-260,350), (-760,-300,390), 24, oak[0])
        beam((-480,-260,240), (-610,-280,362), 16, oak[0])
        box(-752, -300, 280, 6, 6, 210, cream)
        for i in range(3):
            box(-752, -300, 150+i*24, 70-i*4, 70-i*4, 23, pick(timber))
        block(-480, -260, 44, 44, 360)
        part('QuarryYard')
    spot('light', 'Fire', a+1.2, b-.4, 60)
    spot('recruit', 'Tobb', a+2.6, b-1.7, 0, 200)

    # ---- Crock Meadow: buried jars the kiln crabs have moved into.
    a, b = places['CrockMeadow'][:2]
    jars = [(-13,12,330,.1),(10,20,410,-.05),(16,7,300,.12),(-20,-3,270,-.1),(-6,-15,350,.06),(12,-14,290,0),(23,-7,250,.1),(-27,15,300,0),(0,2,230,.18),(27,18,340,-.1)]
    for k, (x, y, s, lean) in enumerate(jars):
        with ground(a+x, b+y):
            jar(0, 0, -s*.24, s, clay if k % 3 else ['8fa9ae','7c979d','a3bcc0'], [teal,gold,wine][k%3], k in (1, 4, 7), lean)
            for _ in range(8):
                box(rand(-s//2,s//2), rand(-s//2,s//2), 8, rand(40,86), rand(40,86), 26, pick(['8d6f3f','987846','7a6035']))
            for _ in range(6):
                box(rand(-s,s)*.8, -s*.6+rand(-60,40), 9, rand(18,50), rand(16,40), 12, pick(clay))
            block(0, 0, s*.86, s*.86, s*.8)
            part(f'Crock{k}', 'canopy')
    with ground(a, b):
        box(-420, 420, 96, 18, 18, 192, dark)
        box(-420, 420, 146, 170, 15, 15, dark)
        for i in range(-4, 5):
            box(-420+i*17, 412, 118-abs(i)*4, 17, 12, 62, pick(['7f8f55','9e4640','b58a3d']))
        jar(-420, 420, 172, 50)
        block(-420, 420, 60, 60, 190)
        for x, y in [(640,-420),(-960,250),(760,980),(-300,-1240)]:
            box(x, y, 66, 13, 13, 132, pick(bark))
            lantern(x, y-10, 118)
        for x, y in [(330,520),(-760,-560),(1420,240)]:
            for k in range(4):
                ring(x, y, 78-k*17, 12+k*34, 34, ['d8b158','caa14a','e2bf6c'], 10)
            box(x, y, 140, 40, 40, 26, 'e2bf6c')
            block(x, y, 150, 150, 130)
        part('MeadowYard')
    for x, y, l in [(-15,7,3),(7,11,4),(-9,-9,5),(17,-3,5),(9,-19,6),(-24,4,6),(24,12,7)]:
        spot('den', 'KilnCrab', a+x, b+y, l)
    spot('den', 'Glazeback', a+2, b-3.5, 7)
    spot('recruit', 'Nyx', a+20, b-15, 0, 230)
    spot('cache', 'Cache', a-29, b+21, 3)
    for x, y in [(-12,-20),(19,17),(-2,23)]:
        spot('node', 'Herbs', a+x, b+y)

    # ---- The Buried Oven: a potters' furnace swallowed by its own hill.
    a, b = places['BuriedOven'][:2]
    z = height(a, b)
    with ground(a, b):
        brick = ['8f4a35','a75337','7c4232','96523b','6d3a2e']
        for i in range(-11, 12):
            for k in range(13):
                w = 430-max(0,k-7)*46
                x = i*58+(k%2)*29
                if abs(x) > w or (abs(x) < 122 and k < 7-abs(x)//50):
                    continue
                box(x, 640+rand(-6,6), 22+k*44, 57, 90+(k%2)*8, 43, pick(brick))
        box(0, 690, 160, 270, 60, 320, '150e10')
        for i in range(13):
            t = math.pi*i/12
            beam((148*math.cos(t),588,168+148*math.sin(t)), (206*math.cos(t),588,168+206*math.sin(t)), 46, pick(['c9a26a','b98f58','d6b27a']), 60)
        for s in sides:
            for k in range(4):
                box(s*177, 588, 22+k*42, 60, 64, 41, pick(['c9a26a','b98f58']))
            for k in range(17):
                r = 104-k*2
                box(s*380, 760, 40+k*46, r, r, 47, pick(brick))
            box(s*380, 760, 832, 118, 118, 26, '4a3a35')
            for j in range(5):
                box(s*380+rand(-20,20), 760+rand(-20,20), 850+j*30, 52-j*7, 52-j*7, 32, pick(['5a504a','6b5f56','8b7f74']))
            block(s*380, 760, 120, 120, 800)
        block(-330, 660, 360, 130, 560)
        block(330, 660, 360, 130, 560)
        block(0, 730, 300, 60, 560)
        for i, w in enumerate((520,470,420)):
            box(0, 560-i*2, 580+i*20, w, 100, 21, pick(stone))
        part('OvenGate', 'canopy')
    with ground(a, b):
        # Three potters' stamps by the door give the order of the flues.
        for k in range(3):
            x = -310+k*310
            box(x, 330 if k != 1 else 250, 50, 96, 60, 100, pick(stone))
            box(x, 299 if k != 1 else 219, 58, 72, 7, 62, 'b5673f')
            y = 294 if k != 1 else 214
            for i in range(k+1):
                box(x-14*k+i*28, y, 58, 13, 5, 40, gold)
            block(x, 330 if k != 1 else 250, 96, 60, 110)
        for s in sides:
            box(s*250, 470, 60, 62, 62, 120, iron)
            for _ in range(12):
                box(s*250+rand(-22,22), 470+rand(-22,22), 128, 16, 16, rand(26,66), pick(glow))
            block(s*250, 470, 70, 70, 130)
        for _ in range(60):
            box(rand(-900,900), rand(-820,480), 5, rand(24,72), rand(24,60), rand(8,18), pick(ash+clay))
        for x, y, s in [(-560,280,110),(620,180,90),(-700,-260,80),(520,-470,100)]:
            jar(x, y, 0, s, ash, 'ee5d26', True)
            block(x, y, s, s, s)
        for x, y in [(-900,520),(860,560),(-1000,-60)]:
            boulder(x, y, 170, ash)
        part('OvenYard')
    spot('door', 'Oven', a, b+5.1, 0, 0)
    for s in sides:
        spot('light', 'Brazier', a+s*2.5, b+4.7, 150)
    for x, y, l in [(-6,-3,5),(5.5,-2,6),(-8,1.5,6),(8.5,1,6)]:
        spot('den', 'Cinderling', a+x, b+y, l)

    # ---- Tallow Copse: candles for the woodcutters who never came home.
    a, b = places['TallowCopse'][:2]
    with ground(a, b):
        box(0, 260, 30, 260, 170, 60, pick(bark))
        box(0, 260, 64, 246, 158, 10, 'c79a62')
        for r in (30, 60, 92):
            for i in range(16):
                t = i*math.tau/16
                box(r*1.2*math.cos(t), 260+r*.75*math.sin(t), 70, 12, 9, 4, 'a87c48')
        for _ in range(34):
            candle(rand(-116,116), 260+rand(-66,66), 68)
        box(0, 270, 130, 12, 40, 120, iron)
        box(0, 262, 190, 66, 16, 40, iron)
        block(0, 260, 270, 180, 90)
        for i, (x, y) in enumerate([(-420,300),(-560,120),(420,320),(580,140),(-300,480),(320,500)]):
            grave(x, y, True)
            for _ in range(5):
                candle(x+rand(-60,60), y-rand(40,130))
        for x, y in [(-760,-300),(740,-280),(-120,-620),(260,-560),(-660,560),(690,600)]:
            for _ in range(9):
                candle(x+rand(-50,50), y+rand(-46,46), 0, 1.4)
        logs(-880, 60, 3, False)
        logs(870, 60, 4, False)
        part('CopseShrine')
        # A woodcutter's cabin, burnt back to two walls.
        for i in range(8):
            for k in range(5-i//2):
                box(-1050+i*52, 900, 24+k*46, 52, 46, 45, pick(bark if k < 3 else ash))
                if k < 4:
                    box(-1080, 640+i*36, 24+k*46, 46, 38, 45, pick(bark if k < 2 else ash))
        beam((-1060,660,190), (-700,900,60), 28, ash[0])
        rubble(-820, 760, 30, 150)
        block(-870, 900, 420, 50, 200)
        block(-1080, 770, 50, 300, 180)
        part('CopseCabin', 'canopy')
    spot('light', 'Candles', a, b+2.4, 130)
    for x, y in [(-7.6,-3),(7.4,-2.8)]:
        spot('light', 'Candles', a+x, b+y, 70)
    spot('recruit', 'Juniper', a+4.6, b-3.4, 0, 180)
    for x, y, l in [(-22,14,4),(-18,20,5),(17,21,5),(-28,-6,4),(20,-16,4)]:
        spot('den', 'Wolf', a+x, b+y, l)
    spot('den', 'AlphaWolf', a+25, b+8, 6)
    for x, y, l in [(30,26,7),(-33,24,7),(8,34,8)]:
        spot('den', 'Wick', a+x, b+y, l)
    for x, y in [(-7,-6),(8,-6.4),(-11,3),(12,4.6),(-2,9)]:
        spot('node', 'Wax', a+x, b+y)
    for x, y in [(-16,-12),(22,-3),(-24,9)]:
        spot('node', 'Wood', a+x, b+y)

    # ---- The den above the copse.
    a, b = places['WhiteDen'][:2]
    with ground(a, b):
        grey = ['7e7d78','8b8a84','6f6e6a','989690']
        for i in range(17):
            t = math.pi*i/16
            for k in range(6-abs(i-8)//3):
                r = 560-k*36
                box(r*math.cos(t)+rand(-20,20), 180+r*.9*math.sin(t), 60+k*92, 170-k*9, 170-k*9, 100, pick(grey))
        block(0, 690, 760, 200, 520)
        block(-520, 380, 190, 460, 400)
        block(520, 380, 190, 460, 400)
        box(0, 560, 130, 330, 90, 260, '15131a')
        for i in range(9):
            t = math.pi*i/8
            box(186*math.cos(t), 510, 130+160*math.sin(t), 80, 90, 80, pick(grey))
        part('DenRocks', 'canopy')
        for _ in range(22):
            x, y = rand(-320,320), rand(-200,380)
            beam((x,y,5), (x+rand(-60,60),y+rand(-40,40),7), 9, pick(['e6dcc4','d8cbb0']))
        for x, y in [(-200,120),(180,40),(40,260)]:
            for k in range(4):
                box(x-24+k*16, y, 20, 6, 34-abs(k-1.5)*8, 34, 'e6dcc4')
        part('DenBones')
    spot('den', 'WhiteMuzzle', a, b+2, 9)
    for x, y, l in [(-3.5,-2.6,6),(3.4,-3,7)]:
        spot('den', 'Wolf', a+x, b+y, l)
    spot('cache', 'Charter', a, b+4, 9)

    # ---- The toll camp: goblins who charge for a road nobody uses.
    a, b = places['TollCamp'][:2]
    with ground(a, b):
        rags = ['7d4a34','8f5a3c','6d5a34','5f6a3b']
        tent(-560, 380, 330, 270, 220, rags, 'c9a05a')
        tent(60, 600, 400, 300, 270, ['6d3a34','7d4a34','8a4238'], 'e0b45a')
        tent(650, 330, 300, 270, 200, rags, 'c9a05a')
        for i in range(34):
            t = math.pi*(-.16+1.32*i/33)
            x, y = 1240*math.cos(t), 160+1010*math.sin(t)
            h = rand(170,250)
            box(x, y, h/2, 44, 44, h, pick(bark))
            box(x, y, h+13, 26, 26, 30, pick(bark))
            if i % 6 == 0:
                box(x, y-24, h-26, 40, 10, 46, pick(['e6dcc4','b5563c']))
            block(x, y, 60, 60, 230)
        part('CampTents', 'canopy')
        fire(20, 130, 1.3)
        box(20, 130, 176, 10, 10, 60, iron)
        for s in sides:
            beam((20+s*110,130,0), (20,130,212), 11, bark[1])
        ring(20, 130, 40, 104, 44, [iron], 10)
        # The toll bar, with its price list crossed out and raised.
        for s in sides:
            box(-420+s*250-250, -820, 60, 44, 44, 120, pick(bark))
        beam((-920,-820,104), (-420,-820,150), 20, 'e6dcc4')
        for i in range(5):
            box(-880+i*100, -820, 108+i*9, 44, 24, 24, 'a33b2e')
        box(-300, -800, 92, 14, 14, 184, dark)
        box(-300, -812, 150, 150, 10, 90, pick(timber))
        for k in range(3):
            box(-300-20*k, -820, 176-k*24, 90-k*14, 4, 9, 'e6dcc4')
        beam((-366,-822,120), (-240,-822,178), 7, 'a33b2e')
        block(-300, -800, 150, 30, 190)
        block(-920, -820, 50, 50, 120)
        for x, y, s in [(330,340,62),(400,300,50),(360,400,48),(-280,560,58)]:
            crate(x, y, s)
        for i in range(26):
            box(300+rand(-60,60), 210+rand(-50,50), rand(4,30), 17, 17, 12, pick([gold,'ffda63',brass]))
        for k in range(5):
            box(-900, 160, 30+k*56, 74-k*6, 74-k*6, 56, pick(bark))
            for s in sides:
                box(-900+s*18, 160-40+k*3, 36+k*56, 15, 8, 15, pick(['ffcc64','a33b2e']))
        for s in sides:
            beam((-900,160,250), (-900+s*90,160,330), 16, 'e6dcc4')
        block(-900, 160, 80, 80, 300)
        banner(-190, -700, 330, 'a33b2e', 'e6dcc4')
        banner(260, -640, 330, 'a33b2e', 'e6dcc4')
        part('CampYard')
        cage(820, -120)
        part('Cage')
    spot('light', 'Fire', a+.2, b+1.3, 80)
    spot('recruit', 'Sera', a+8.2, b-1.2, 0, 210)
    for name, x, y, l in [('Thorn',-5,-5,2),('Bog',-2,2.4,3),('Shard',4,-4.5,4),('Thorn',6,3,4),('Kettle',1.5,3.6,5),('Bog',-8,2,4),('Knuckle',2,-1,6)]:
        spot('den', name, a+x, b+y, l)
    spot('cache', 'Cache', a+3.8, b+2.9, 5)
    # Scouts on the way in, for a hero's first fights.
    for name, x, y, l in [('Thorn',62,107,1),('Bog',88,118,2),('Shard',100,134,3)]:
        spot('den', name, x, y, l)

    # ---- The herbalist's hut.
    a, b = places['HermitHut'][:2]
    with ground(a, b):
        for k in range(6):
            for i in range(14):
                t = math.tau*i/14
                x, y = 210*math.cos(t), 330+190*math.sin(t)
                if abs(x) < 60 and y < 330 and k < 5:
                    continue
                box(x, y, 22+k*42, 96, 88, 42, pick(['b9a27a','a8926b','c7b088','9b8762']))
        for k in range(8):
            r = 300-k*36
            for i in range(14):
                t = math.tau*(i+.5*(k%2))/14
                box(r*math.cos(t), 330+r*.92*math.sin(t), 262+k*34, r*.5+16, r*.5+16, 36, pick(['8a7a3c','9b8a45','7a6b34','6f7d3a']))
        box(0, 330, 545, 70, 70, 60, pick(bark))
        box(0, 172, 96, 116, 18, 190, '2b1f1f')
        box(0, 158, 92, 100, 12, 180, pick(oak))
        lantern(-90, 140, 170)
        block(0, 330, 430, 400, 330)
        part('HermitHut', 'canopy')
        for i in range(3):
            for j in range(5):
                x, y = 360+i*92, -40+j*70
                box(x, y, 8, 80, 62, 16, '684637')
                for _ in range(4):
                    box(x+rand(-28,28), y+rand(-20,20), 26, 16, 16, rand(18,44), pick(['7ca847','9db55a','ba81ad','f1c83b']))
        fire(-300, -60)
        ring(-300, -60, 44, 60, 40, [iron], 10)
        bench(-520, 120)
        for x in (-560,-330):
            box(x, 300, 90, 12, 12, 180, pick(bark))
        beam((-560,300,176), (-330,300,176), 6, cream)
        for i in range(6):
            box(-536+i*36, 300, 150, 20, 14, 44, pick(['7ca847','ba81ad','d6a24a','83985a']))
        part('HermitYard')
    spot('npc', 'Hazel', a-2.4, b-2.2, 1, 170)
    spot('light', 'Fire', a-3, b-.6, 80)
    for x, y in [(4,1),(-7,-3),(6,-5)]:
        spot('node', 'Herbs', a+x, b+y)

    # ---- The old watch: a tower that fell before Briarwell was named.
    a, b = places['OldTower'][:2]
    with ground(a, b):
        for k in range(17):
            for i in range(18):
                t = math.tau*(i+.5*(k%2))/18
                top = 9+5*math.sin(t*1.5+1)+2*math.sin(t*5)
                x, y = 250*math.cos(t), 300+250*math.sin(t)
                if k > top or (abs(x) < 80 and y < 300 and k < 5):
                    continue
                box(x, y, 24+k*47, 92, 92, 46, pick(['9d9588','888884','a49683','7f8a6a']))
        block(0, 520, 380, 90, 500)
        block(-235, 320, 90, 330, 420)
        block(235, 320, 90, 330, 420)
        ivy(-190, 40, 390, 22)
        ivy(170, 40, 330, 18)
        part('TowerRuin', 'canopy')
        for i in range(6):
            boulder(rand(-650,650), rand(-520,-120), rand(50,90), ['9d9588','888884'])
        rubble(360, 40, 36, 190)
        box(0, 330, 30, 120, 60, 60, pick(timber))
        banner(-420, -60, 300, teal)
        part('TowerYard')
    spot('cache', 'Cache', a, b+2.3, 2)
    for x, y, l in [(-5.5,-4.5,2),(6,-5,2)]:
        spot('den', 'Briarling', a+x, b+y, l)
    spot('node', 'Ore', a+7, b+2)

    # ---- The standing stones.
    a, b = places['StandingStones'][:2]
    with ground(a, b):
        for i in range(9):
            t = math.tau*i/9+.2
            x, y = 620*math.cos(t), 560*math.sin(t)
            h = 250+60*math.sin(i*2.3)
            if i == 6:
                box(x, y, 40, 300, 120, 80, pick(rock))
                block(x, y, 300, 120, 90)
                continue
            for k in range(int(h//52)):
                box(x+rand(-4,4), y, 26+k*52, 122-k*6, 84-k*4, 53, pick(['7e7d78','8b8a84','6f7a66']))
            for k in range(3):
                box(x+(-12 if k % 2 else 10), y-46, 78+k*46, 22, 6, 26, '7de0d8')
            block(x, y, 120, 84, h)
        for r in (150, 210):
            ring(0, 0, r, 0, 8, ['8b8a84','7de0d8','6f7a66'], 20, 34)
        box(0, 0, 34, 120, 120, 68, pick(rock))
        box(0, 0, 74, 88, 88, 12, '7de0d8')
        block(0, 0, 130, 130, 80)
        part('Stones')
    spot('light', 'Runes', a, b, 130)
    spot('visit', 'Stones', a, b-1.6)
    for x, y, l in [(-10,8,6),(9,9,7),(0,12,7)]:
        spot('den', 'Wick', a+x, b+y, l)

    # ---- The fallen chapel.
    a, b = places['FallenChapel'][:2]
    with ground(a, b):
        for s in sides:
            for i in range(9):
                for k in range(max(1,int(7-abs(i-4-s)*1.2))):
                    box(s*330, 60+i*76, 26+k*52, 70, 75, 51, pick(stone))
                if i % 4 == 0:
                    box(s*380, 60+i*76, 120, 60, 60, 240, pick(rock))
            block(s*340, 370, 120, 700, 300)
        for i in range(-5, 6):
            for k in range(11-abs(i)):
                if abs(i) < 2 and 2 < k < 8:
                    box(i*62, 716, 26+k*52, 61, 24, 51, pick(['3f8fa0','6ec0c8','d8a24a','b5563c']))
                    continue
                box(i*62, 716, 26+k*52, 61, 70, 51, pick(stone))
        block(0, 716, 700, 90, 480)
        ivy(-230, 670, 400, 24)
        ivy(250, 670, 330, 20)
        part('Chapel', 'canopy')
        for i in range(-4, 5):
            for j in range(8):
                if rand(0,5):
                    box(i*70, 60+j*76, 2, 67, 73, 10, pick(stone))
        box(0, 600, 46, 190, 84, 92, pick(stone))
        box(0, 600, 96, 214, 100, 14, 'd8c7a2')
        box(0, 556, 50, 44, 6, 44, gold)
        for _ in range(8):
            candle(rand(-84,84), 600+rand(-26,26), 102)
        block(0, 600, 210, 100, 110)
        for x, y in [(-180,230),(170,300)]:
            for s in sides:
                box(x, y+s*30, 40, 210, 14, 11, pick(timber))
                box(x+s*88, y, 20, 14, 60, 40, dark)
            block(x, y, 210, 74, 56)
        for i in range(7):
            grave(-900+(i%3)*150, 80+(i//3)*230)
        for i in range(5):
            grave(640+(i%3)*150, 120+(i//3)*230)
        rubble(120, -90, 40, 220)
        part('ChapelYard')
    spot('light', 'Candles', a, b+5.8, 140)
    spot('recruit', 'Bastian', a+1.7, b+4.4, 0, 180)
    for x, y, l in [(-9,-1.5,4),(8.5,-1,5),(-7,10,6)]:
        spot('den', 'Wick', a+x, b+y, l)
    spot('cache', 'Cache', a-6.6, b+8.4, 4)

    # ---- Mirror Mere.
    a, b, r, _ = places['MirrorMere']
    level = height(a, b)+44
    with ground(a, b, level):
        for i in range(8):
            box(680+i*44, -760, 20, 42, 150, 11, pick(timber))
        for x in (690, 980):
            for s in sides:
                box(x, -760+s*70, -10, 22, 22, 110, dark)
        for i in range(-3, 4):
            w = 88-abs(i)**1.7*8
            for s in sides:
                box(420+i*38, 330+s*w/2, 20+abs(i)*2, 39, 14, 36, teal)
            box(420+i*38, 330, 5, 39, w, 10, pick(timber))
        beam((330,300,36), (520,410,42), 9, oak[1])
        for _ in range(26):
            t, d = random.uniform(0,math.tau), random.uniform(560,1000)
            x, y = d*math.cos(t), d*math.sin(t)
            box(x, y, 3, rand(34,60), rand(34,60), 5, pick(['5f8d43','6f9d4c','4d7a3b']))
            if rand(0,2) == 0:
                box(x, y, 13, 22, 22, 15, pick(['f5d4dc','fff1d2','e99285']))
        part('MereWater')
    spot('recruit', 'Ilse', a+13.2, b-11, 0, 150)
    for x, y in [(14.6,5),(-14.8,4),(-9,-13.5),(3,15.4),(-12,11)]:
        spot('node', 'Herbs', a+x, b+y)
    for x, y, l in [(-19,-6,2),(-15,18,3),(18,16,2)]:
        spot('den', 'Thornboar', a+x, b+y, l)

    # ---- The lone oak.
    a, b = places['LoneOak'][:2]
    with ground(a, b):
        for k in range(8):
            w = 190-k*12
            box(rand(-8,8), 200+rand(-8,8), 40+k*78, w, w, 80, pick(bark))
        for i in range(6):
            t = i*math.pi/3
            beam((0,200,20), (170*math.cos(t),200+170*math.sin(t),2), 50, pick(bark))
            beam((0,200,430), (330*math.cos(t),200+330*math.sin(t),640), 52, pick(bark))
        for i in range(30):
            t, d = i*2.4, 90*math.sqrt(i)
            x, y, z = d*math.cos(t), 200+d*math.sin(t), 860-d*.42+rand(-30,30)
            box(x, y, z, 250, 250, 170, pick(['315737','44753c','3a6638']))
            box(x-8, y-10, z+104, 200, 200, 66, pick(['608836','6f9a3c','537c35']))
        block(0, 200, 190, 190, 600)
        part('GreatOak', 'canopy')
        for s in sides:
            box(-300+s*46, 60, 250, 6, 6, 400, cream)
        box(-300, 60, 52, 120, 40, 10, pick(timber))
        well_loved(0, -120, 12, 420)
        part('OakYard')
    spot('cache', 'Cache', a+2.2, b+4.4, 4)
    spot('recruit', 'Wren', a-3.4, b-2.4, 0, 170)
    for x, y, l in [(9,-6,5),(-12,1.5,6)]:
        spot('den', 'Thornboar', a+x, b+y, l)

    # ---- The bee field.
    a, b = places['BeeField'][:2]
    hives = [(-420,330),(-140,420),(140,420),(420,330),(-300,60),(300,60)]
    with ground(a, b):
        for x, y in hives:
            box(x, y, 24, 96, 84, 12, pick(timber))
            for s in sides:
                box(x+s*36, y, 10, 12, 70, 22, dark)
            for k in range(6):
                ring(x, y, [46,50,49,43,32,17][k], 32+k*21, 22, ['d8b158','caa14a','e2bf6c'], 12)
            box(x, y-50, 48, 22, 10, 16, '2b1f1f')
            block(x, y, 104, 96, 150)
        for i in range(12):
            flowers(rand(-700,700), rand(-420,300), 0, 6, 50)
        part('Hives')
    spot('npc', 'Barnaby', a-.4, b-2.2, 2, 180)
    for x, y in [(-1.4,2.8),(1.4,2.8),(4.2,1.9)]:
        spot('node', 'Honey', a+x, b+y)
    for x, y, l in [(-13,-8,2),(14,6,3)]:
        spot('den', 'Thornboar', a+x, b+y, l)

    # ---- The east road, dug clear of its rockfall.
    a, b = places['Rockfall'][:2]
    with ground(a, b):
        for i in range(34):
            side = sides[i % 2]
            boulder(rand(40,560), side*rand(360,760), rand(90,250), solid=False)
        for s in sides:
            block(300, s*560, 500, 340, 400)
        for i in range(16):
            box(rand(20,560), sides[i % 2]*rand(290,350), 8, rand(14,34), rand(14,34), rand(10,24), pick(['8d897d','999182','737375']))
        part('Rockfall')
    with ground(a, b):
        for s in sides:
            box(-420, s*270, 60, 22, 22, 120, dark)
        # The bar stands raised.
        beam((-420,270,96), (-420,120,420), 16, pick(timber))
        box(-420, 318, 74, 34, 60, 44, pick(['737375','8d897d']))
        box(-430, -330, 130, 10, 130, 60, pick(timber))
        for k in range(3):
            box(-437, -330, 148-k*18, 4, 100-k*20, 7, cream)
        lantern(-430, 340, 110)
        part('RoadBarrier')
    spot('npc', 'Corporal', a-5.6, b+2.6, 3, 200)

    # Lone creatures and hidden stores along the trails.
    for name, x, y, l in [('Briarling',-166,-34,1),('Briarling',-206,-66,1),('Briarling',-178,-70,2),('Wolf',-120,104,1),('Wolf',-96,120,2),
                          ('Thornboar',-158,-88,2),('Briarling',-201,-112,3),('Briarling',-170,-120,3),('KilnCrab',-176,-94,2),('KilnCrab',-196,-90,3),
                          ('KilnCrab',-233,-116,3),('Claykin',-262,-140,3),('Wolf',-284,-30,3),('Wolf',-300,62,4),('Briarling',-262,-52,3),
                          ('Claykin',-342,-84,4),('Wick',-240,106,5),('Wolf',-190,120,4),('Thornboar',-376,60,5),('Thornboar',-370,142,5),
                          ('Wolf',46,-118,3),('Briarling',82,-96,2),('Thornboar',-60,-116,2),('Briarling',-104,-108,2),('Wolf',12,140,2),('Cinderling',-296,118,6)]:
        spot('den', name, x, y, l)
    for x, y, l in [(-252,-176,4),(-420,30,5),(-60,196,3),(172,-128,3),(-418,206,6)]:
        spot('cache', 'Cache', x, y, l)
    for x, y in [(-161.5,-73),(-222,-84),(-150,-128),(90,-60)]:
        spot('node', 'Berries', x, y)
    for x, y in [(-108,-94),(66,122),(-236,-150),(-352,170)]:
        spot('node', 'Wood', x, y)
    # Fish rise by the docks, below the west bridge and in Mirror Mere.
    for x, y, z in [(49.8,12.5,-78),(-40.1,-19,-78),(-215,49,1058.7),(-228,37,1058.7)]:
        spot('node', 'Shoal', x, y, z=z)
    # Somewhere to lose a villager.
    for x, y in [(-214,-20),(-160,-122),(-250,-60),(-290,40),(-180,96),(-230,82),(60,-94),(90,-122),(40,122),(-320,-60),(-366,96),(-150,130)]:
        spot('lost', 'Lost', x, y)

    # Briarwell itself.
    for name, x, y, tag, yaw in [('Tess',1.3,2.2,10,-137),('Mira',67,-1.6,11,90),('Oren',-68.6,-22.6,12,-48),('Alden',-18.6,-34.4,13,155),
                                 ('Marta',-75.6,-5.6,14,180),('Pell',50.6,15.6,15,240),('Joss',-30.8,3.4,16,180),('Linnet',5,-9.6,17,170),
                                 ('Bram',-139.6,-3.4,18,250),('Dot',-6.4,-13.4,19,60),('Wilf',8.2,-13.2,20,190)]:
        spot('npc', name, x, y, tag, yaw)
    with (v['folder']/'parts.txt').open('w') as out:
        names = [('walk', n) for n in v['chunks']]
        names += [('solid', n) for n in ('Banks','Shore','Survey','Lanes','Fingerposts','Square','Garden','Well','Anvil')]
        names += [('canopy', f'Canopy{i}') for i in (*range(8), 10)]
        for kind, name in names+parts:
            print(kind, name, file=out)
