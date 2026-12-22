"""Ways under the ground: mines, caves, tunnels and one imposing door for each kind of dungeon."""
from .tools import *

earth = ['85653f', '7a5b3c', '6b4f35', '92734a']
night = '0d0b10'
rail = ['4a4f5e', '5b6070']


def mouth(w, h, y, depth, c=night, side=None):
    """The darkness behind a doorway whose sill is at y."""
    up(0, y+depth, -5, w+60, 20, h+40, c)
    for s in sides:
        up(s*(w/2+14), y+depth/2, -5, 28, depth, h+20, side or shade(coal, .7))
    up(0, y+depth/2, h, w+60, depth, 24, c)
    up(0, y+depth/2, -5, w, depth, 7, '1c181b')


def tracks(y0, y1):
    for i in range(int((y1-y0)//44)):
        up(uni(-3, 3), y0+22+i*44, -4, 132, 19, 10, bark)
    for s in sides:
        up(s*42, (y0+y1)/2, 6, 9, y1-y0, 10, rail)


def set_frame(x, y, w, h, t=26, c=oak, brace=True):
    """Two posts and a cap, the way miners hold a roof up."""
    for s in sides:
        beam((x+s*(w/2+t), y, -20), (x+s*(w/2+t*.4), y, h+4), t, c)
        if brace:
            beam((x+s*(w/2-2), y, h-62), (x+s*(w/2-62), y, h+2), t*.6, c)
    beam((x-w/2-t*2, y, h+t*.5), (x+w/2+t*2, y, h+t*.5), t*1.1, c)


def minemouth():
    crag(1000, 560, 560, granite, moss, (150, 330, 250), 138)
    mouth(250, 300, -200, 160)
    for k, y in enumerate((-320, -236, -150)):
        set_frame(0, y, 250, 286+uni(-4, 4), 28)
    for i in range(7):
        box((i-3)*52, -278, 326, 50, 110, 11, timber)
    tracks(-430, -60)
    # Name board, hung lamps and the day's tools.
    for s in sides:
        chain((s*70, -340, 304), (s*70, -340, 268), 0, 13)
        lantern(s*158, -350, 236, 1.15)
        beam((s*158, -334, 288), (s*158, -356, 262), 6, iron)
    up(0, -340, 226, 178, 11, 44, oak[2])
    for i, c in enumerate((-50, -18, 18, 50)):
        box(c, -347, 248, 20, 4, 6 if i % 2 else 22, cream)
    scree(-330, -300, 110, 16, granite, 26, 74, .5)
    scree(330, -300, 110, 16, granite, 26, 74, .5)
    boulder(-420, -250, 130, granite, moss[0])
    boulder(424, -230, 150, granite, moss[1])
    barrel(226, -346, 0, .95)
    crate(-226, -350, 0, 62)
    beam((262, -372, 0), (286, -330, 112), 8, oak)
    with at(286, -330, 110, rz=30):
        beam((-38, 0, -9), (0, 0, 4), 9, steel)
        beam((0, 0, 4), (38, 0, -9), 9, steel)
    for x in (-300, -190, 210, 380):
        tuft(x, -330+uni(-20, 20), 0, 34)
    light(0, -250, 200, 'ff9a3c')
    door(0, -190)
    for s in sides:
        solid(s*330, 30, 340, 520, 460)
        solid(s*158, -230, 44, 220, 300)
        solid(s*250, -335, 120, 80, 100)
    solid(0, 130, 330, 300, 460)


def headframe():
    h = 700
    for i in range(4):
        for s in sides:
            up(s*150, -112+i*75, -20, 50, 72, 74, stone)
            up(-112+i*75, s*150, -20, 72, 50, 74, stone)
    up(0, 0, 20, 252, 252, 8, night)
    for i in sides:
        for j in sides:
            beam((i*176, j*146, -20), (i*58, j*52, h), 27, oak)
    for z in (170, 360, 545):
        a = 176-118*z/h
        b = 146-94*z/h
        for s in sides:
            beam((-a-16, s*b, z), (a+16, s*b, z), 17, oak)
            beam((s*a, -b-16, z), (s*a, b+16, z), 17, oak)
        if z < 500:
            for s in sides:
                beam((-a, s*b, z), (a*.68, s*b*.68, z+178), 12, timber)
                beam((s*a, b, z), (s*a*.68, -b*.68, z+178), 12, timber)
    # The back stays lean toward the winch.
    for s in sides:
        beam((s*64, 54, h-14), (s*140, 430, -20), 24, oak)
    for t in (.3, .6):
        beam((-64-76*t, 54+376*t, h-14-(h)*t), (64+76*t, 54+376*t, h-14-(h)*t), 14, oak)
    up(0, 0, h-6, 190, 160, 18, timber)
    for s in sides:
        beam((s*24, -70, h+10), (s*24, 0, h+112), 14, iron)
        beam((s*24, 70, h+10), (s*24, 0, h+112), 14, iron)
    wheel(0, 0, h+112, 118, 20, iron, 8, 'x', 17, 16)
    with at(0, 0, h+112, ry=90):
        hoop(0, 0, -4, 121, 6, 8, brass, 16)
    line((0, -112, h+112), (0, -112, 150), 0, 6, rope, 1)
    line((0, 40, h+214), (0, 420, 96), 6, 6, rope, 4)
    # A bucket on its way up.
    lathe(0, -108, 96, [(0, 32), (54, 42), (58, 42)], timber, 9)
    hoop(0, -108, 130, 42, 6, 9, iron, 9)
    for i in range(6):
        chunk(uni(-20, 20), -108+uni(-20, 20), 142, 24, 24, 18, granite, uni(0, 90), .7)
    for s in sides:
        beam((s*34, -108, 150), (0, -110, 196), 5, iron)
        up(s*86, 420, -20, 34, 90, 126, oak)
    rod((-96, 420, 84), (96, 420, 84), 34, 34, rope, 9)
    wheel(112, 420, 84, 66, 13, oak, 6, 'x', 12, 10)
    # Lean-to over the winch.
    for i in range(5):
        for j in range(3):
            with at((i-2)*66, 380+j*48, 212-j*16, rx=-19):
                box(0, 0, uni(0, 3), 65, 52, 12, ['3f535f', '485c6a', '516576'])
    for s in sides:
        beam((s*146, 486, -10), (s*146, 486, 178), 14, oak)
    crate(-240, 60, 0, 70)
    crate(-236, -30, 0, 54)
    for s in sides:
        solid(s*150, 0, 66, 330, 200)
        solid(0, s*150, 330, 66, 120)
    solid(0, 420, 300, 130, 200)
    solid(-238, 20, 80, 160, 70)


def minerig():
    """A headframe over a shaft, its wheel broadside to the south and the winch to the east."""
    with at(rz=-90):
        headframe()
    lantern(-150, -196, 170, 1.1)
    beam((-150, -170, 60), (-150, -196, 196), 9, oak)
    scree(210, -190, 70, 10, granite, 20, 50)


def orecart():
    tracks(-130, 130)
    with at(0, 0, 0):
        for s in sides:
            for y in (-46, 46):
                wheel(s*42, y, 34, 22, 10, iron, 4, 'x', 6, 9)
        up(0, 0, 40, 84, 146, 12, iron)
        # Flared iron-bound tub.
        for k in range(3):
            w, d = 92+k*13, 134+k*13
            for s in sides:
                box(s*w/2, 0, 64+k*25, 9, d, 26, timber)
                box(0, s*d/2, 64+k*25, w, 9, 26, timber)
        for s in sides:
            for y in (-54, 54):
                beam((s*50, y, 50), (s*66, y*1.1, 132), 8, iron, 12)
            box(s*64, 0, 128, 10, 170, 9, iron)
            box(0, s*84, 128, 136, 10, 9, iron)
            box(s*20, -88, 88, 9, 7, 86, iron)
        up(0, 0, 54, 96, 140, 48, '3a2f2d')
        for i in range(17):
            c = pick(granite) if i % 3 else pick(['c47a4e', 'd8935f', '6fa8a0'])
            chunk(uni(-42, 42), uni(-60, 60), 98+uni(0, 18), uni(26, 44), uni(26, 42), uni(24, 38), c, uni(0, 90), .66)
        beam((-22, 90, 60), (-22, 120, 112), 7, iron)
        beam((22, 90, 60), (22, 120, 112), 7, iron)
        beam((-30, 120, 112), (30, 120, 112), 9, oak)
    solid(0, 0, 140, 184, 140)


def spoilheap():
    c = ['85786a', '978a79', '76695e', '6c7078']
    for k, (r, z, n) in enumerate([(170, -10, 13), (118, 42, 9), (66, 88, 6), (14, 128, 2)]):
        for i in range(n):
            t = tau*i/n+k*.4+uni(-.1, .1)
            s = uni(76, 112)
            chunk(cos(t)*r*uni(.9, 1.08), sin(t)*r*.86, z, s, s*.9, uni(48, 72), c, uni(0, 90), .62)
    for _ in range(8):
        t, r = uni(0, tau), uni(40, 180)
        z = 118*(1-r/190)
        chunk(cos(t)*r, sin(t)*r*.86, z+18, 24, 24, 18, ['c47a4e', '5f9c95', 'd9b25c'], uni(0, 90), .6)
    scree(0, 0, 250, 20, c, 14, 40, .86)
    beam((-34, -190, 20), (18, -96, 104), 30, timber, 7)
    beam((92, -140, 30), (126, -80, 134), 8, oak)
    with at(92, -141, 26, rz=-22, rx=-30):
        chunk(0, 0, -30, 32, 6, 40, steel, 0, 1.1)
    solid(0, 0, 330, 290, 90)


def steps(w, y, n, rise, run, c, flare=0):
    """Stairs climbing north to y."""
    for i in range(n):
        ww = w+flare*(n-1-i)
        m = max(2, round(ww/120))
        for j in range(m):
            up((j+.5)*ww/m-ww/2, y-run*(n-i-.5), -20, ww/m-1, run+2, rise*(i+1)+20, c)


def brazier(x, y, z=0, s=1, c=('ee5d26', 'f4a036', 'ffe08a'), tint='ff9a3c', body=iron):
    for i in range(3):
        t = tau*i/3+.5
        beam((x+cos(t)*26*s, y+sin(t)*26*s, z), (x+cos(t)*8*s, y+sin(t)*8*s, z+72*s), 7*s, body)
    lathe(x, y, z+66*s, [(0, 12*s), (12*s, 30*s), (26*s, 34*s)], body, 8)
    flame(x, y, z+88*s, 40*s, c)
    light(x, y, z+120*s, tint)


def dungeonforest():
    """A door in the roots of a tree that fell and went on growing."""
    wood = ['5a4030', '684a36', '4d372b', '74553d']
    # The great stump: a splayed trunk, hollow at the front.
    prof = [(0, 1.32), (90, 1.1), (200, .98), (340, .92), (480, .96), (560, .9)]
    n = 18
    for k in range(len(prof)-1):
        (z0, r0), (z1, r1) = prof[k:k+2]
        for i in range(n):
            t0, t1 = tau*i/n, tau*(i+1)/n
            m = (t0+t1)/2
            if z1 <= 350 and abs(math.degrees(m)-270) < 34:
                continue
            g = lambda i, r: (1.07 if i % 2 else .95)*r
            a, b = [(cos(tau*q/n)*285*g(q, r0), 60+sin(tau*q/n)*230*g(q, r0), z0) for q in (i, i+1)]
            c, d = [(cos(tau*q/n)*285*g(q, r1), 60+sin(tau*q/n)*230*g(q, r1), z1+(uni(-50, 80) if k == len(prof)-2 else 0)) for q in (i+1, i)]
            sheet([a, b, c, d], wood)
    lathe(0, 60, 0, [(520, 236), (548, 236)], ['3a2a20', '46332a'], 14, sy=.82)
    # Roots pour over the doorway and out across the ground.
    for s in sides:
        limb([(s*60, -160, 420), (s*150, -240, 372), (s*196, -268, 220), (s*212, -330, 60), (s*300, -430, -14)], [44, 42, 38, 32, 12], wood, 7)
        limb([(s*230, -120, 330), (s*320, -190, 180), (s*400, -270, 40), (s*520, -330, -16)], [48, 44, 34, 10], wood, 7)
        limb([(s*270, 60, 260), (s*380, 40, 110), (s*500, 70, 14), (s*600, 60, -16)], [50, 42, 28, 9], wood, 7)
        limb([(s*160, 240, 220), (s*270, 330, 70), (s*380, 400, -14)], [48, 38, 12], wood, 7)
    limb([(-90, -180, 400), (0, -236, 398), (96, -180, 408)], [34, 40, 34], wood, 7)
    mouth(230, 300, -190, 150)
    # Old stone jambs show through.
    for s in sides:
        for i in range(5):
            chunk(s*136, -208, i*58-6, 56, 62, 60, mossy, uni(-4, 4), .95)
    for i in range(3):
        chunk((i-1)*98, -214, 288+(i == 1)*16, 102, 66, 56, mossy, uni(-3, 3), .92)
    with glow():
        for a, b, c, d in ((0, 332, 9, 40), (0, 340, 34, 8), (-14, 322, 8, 18), (14, 322, 8, 18)):
            box(a, -250, b, c, 6, d, '9be8a0')
    light(0, -290, 330, '8ff0a0')
    steps(260, -190, 3, 8, 44, mossy, 22)
    # Mushrooms, some of them lit.
    for x, y, z, r in ((-210, -340, 0, 34), (-250, -322, 0, 22), (226, -372, 0, 28), (-330, -150, 150, 26), (330, -180, 176, 30), (-190, -262, 250, 20), (180, -262, 286, 18)):
        rod((x, y, z-6), (x, y-4, z+r), r*.24, r*.2, bone, 6)
        with glow():
            lathe(x, y-4, z+r*.9, [(0, r), (r*.34, r*.8), (r*.62, r*.3)], ['5fd3c4', '7fe6d2', '4dbcb4'], 8)
    light(-220, -350, 60, '6fe0d0')
    light(240, -380, 50, '6fe0d0')
    for i in range(22):
        t = uni(0, tau)
        chunk(cos(t)*260, 60+sin(t)*205, uni(520, 580), uni(60, 120), uni(60, 110), uni(24, 44), moss, uni(0, 90), .7)
    for x, z, d in ((-150, 392, 150), (150, 396, 190), (-60, 440, 90), (60, 440, 70), (240, 470, 220), (-250, 460, 200)):
        ivy(x, -232+abs(x)*.35, z, d, leaf, 30)
    # New trees standing on the old one.
    for x, y, h, r in ((-150, 130, 210, 120), (130, 160, 280, 140), (20, 20, 120, 84)):
        limb([(x, y, 540), (x+10, y, 540+h*.6), (x+4, y, 540+h)], [20, 15, 9], wood, 6)
        for i in range(9):
            t = i*2.4
            q = r*.62*sqrt(i/9)
            chunk(x+cos(t)*q, y+sin(t)*q, 540+h-40+(9-i)*11, r*.75, r*.75, r*.5, leaf, uni(0, 90), .7)
    for x, y in ((-400, -230), (370, -340), (-120, -400), (150, -410), (450, -120), (-470, 40)):
        tuft(x, y, 0, 40, moss, 5)
    door(0, -180)
    solid(0, 150, 520, 360, 540)
    for s in sides:
        solid(s*210, -120, 170, 260, 380)
        solid(s*345, -30, 130, 220, 180)


def dungeondesert():
    """Two leaning pylons, a winged sun, and sand up to the knees of the guardians."""
    trim, lapis, red = 'e9cf97', '2f6d8c', 'a8472f'
    for s in sides:
        for k in range(11):
            f = 1-k*.028
            w = 330*f
            for j in range(3):
                box(s*(300-k*5)+(j-1)*w/3, 60, k*56+22, w/3-2, 330*f, 55, sand)
        box(s*246, 60, 628, 270, 270, 26, trim)
        up(s*246, 60, 641, 262, 262, 8, 'a87f48')
        for k in range(4):
            for t in sides:
                up(s*246+(k-1.5)*76, 60+t*134, 640, 74, 32, 30+22*(k % 2), sand)
                up(s*246+t*134, 60+(k-1.5)*76, 640, 32, 74, 30+22*(k % 2), sand)
        chunk(s*246+40, 110, 648, 150, 120, 26, ['e6c995'], 12, .4)
        # Painted reliefs: a tall figure on each tower.
        for z, w, h, c in ((190, 66, 120, lapis), (300, 80, 70, red), (372, 34, 44, 'c98f5a'), (408, 52, 22, gold), (120, 22, 40, 'c98f5a')):
            box(s*272, -108+z*.045, z, w, 10, h, c)
        box(s*(272-56), -104, 260, 9, 9, 270, gold)
        for i in range(5):
            box(s*(170+i*46), -92+24, 520, 28, 12, 52, [lapis, red][i % 2])
        beam((s*400, -120, -20), (s*388, -108, 760), 15, oak)
        pennant(s*392, -108, 750, 150, [red, lapis][s > 0], gold)
    # Lintel and winged disc.
    for i in range(5):
        up((i-2)*56, 20, 352, 57, 230, 96, sand)
    box(0, 10, 466, 330, 260, 30, trim)
    for i in range(3):
        chunk((i-1)*84, 30+uni(-30, 30), 478, 110, 130, 16, ['e6c995', 'e0c088'], uni(-20, 20), .4)
    with at(0, -100, 404, rx=90):
        lathe(0, 0, 0, [(0, 40), (12, 38), (20, 20)], [[gold], ['ffdf8f']], 14)
    for s in sides:
        for i in range(5):
            box(s*(56+i*17), -100, 412-i*5+10, 16, 9, 34-i*3, [lapis, trim, red, trim, lapis][i])
    mouth(236, 330, -96, 210, night, 'a57a45')
    for s in sides:
        up(s*140, -92, -10, 48, 60, 366, trim)
        for i in range(6):
            box(s*140, -124, 34+i*56, 34, 8, 20, [lapis, red, gold][i % 3])
    steps(250, -108, 4, 10, 46, sand, 40)
    # Seated lions with human faces.
    for s in sides:
        with at(s*196, -330, 0, rz=0):
            up(0, 20, -10, 122, 250, 46, stone)
            chunk(0, 60, 36, 92, 170, 78, sand, 0, .84)
            chunk(0, -34, 36, 84, 70, 118, sand, 0, .86)
            for t in sides:
                chunk(t*30, -92, 36, 26, 96, 28, sand, 0, .9)
                chunk(t*44, 104, 36, 30, 70, 50, sand, 0, .8)
            chunk(0, -52, 146, 78, 62, 74, [lapis], 0, .8)
            for t in range(4):
                box(0, -52, 156+t*17, 82, 66, 6, gold)
            chunk(0, -72, 148, 46, 40, 62, ['cf9d66', 'd8a870'], 0, .9)
            for t in sides:
                box(t*11, -93, 186, 10, 4, 6, '2a211f')
            box(0, -95, 162, 14, 5, 5, '8f5a3a')
            box(0, -92, 142, 12, 12, 26, gold)
        brazier(s*330, -300, 0, 1.15, body=[brass])
    # Drifts against the walls and a broken obelisk.
    for x, y, w, d, h in ((-440, -90, 250, 330, 120), (450, -40, 230, 380, 150), (-420, 200, 260, 200, 90), (420, 210, 240, 180, 80), (-300, -170, 200, 110, 46), (320, -160, 190, 110, 50)):
        chunk(x, y, -20, w, d, h, ['e0c088', 'd9b67c'], uni(-9, 9), .5)
        chunk(x+uni(-20, 20), y-30, -20, w*.7, d*1.1, h*.6, ['e6c995'], uni(-9, 9), .5)
    with at(-470, -300, 0, ry=14, rz=20):
        chunk(0, 0, -20, 70, 70, 210, sand, 0, .8)
        box(0, -33, 90, 26, 6, 24, lapis)
    scree(-440, -330, 80, 8, sand, 20, 56)
    door(0, -96)
    for s in sides:
        solid(s*290, 60, 340, 340, 620)
        solid(s*196, -310, 124, 250, 210)
        solid(s*330, -300, 70, 70, 100)
    solid(0, 170, 300, 110, 450)
    solid(-470, -300, 100, 100, 200)


def dungeonmountain():
    """Two stone wardens hold up the mountain on either side of a bronze-bound arch."""
    crag(1200, 560, 860, granite, snow, (190, 500, 250), 170, rise=lambda u, v: (1-.72*abs(u)**1.7)*(.55+.45*ramp(v, 0, .7)))
    mouth(280, 400, -190, 160)
    # Carved face around the door.
    for s in sides:
        for k in range(9):
            chunk(s*(170+(k % 2)*3), -236, k*50-10, 76, 92, 51, ['a9adb3', '9b9fa7', 'b7babd'], 0, 1)
        box(s*170, -290, 24, 100, 40, 60, stone)
        box(s*170, -288, 432, 104, 40, 32, stone)
        for k in range(4):
            box(s*170, -286, 110+k*86, 34, 8, 34, brass)
            box(s*170, -291, 110+k*86, 15, 6, 15, teal)
    arch(0, -236, 400, 158, 74, 96, ['b7babd', 'a9adb3', 'c2c4c5'], 9, .55)
    arch(0, -288, 400, 140, 18, 12, brass, 9, .55)
    chunk(0, -262, 452, 92, 96, 86, ['c2c4c5'], 0, 1.12)
    with at(0, -314, 500, rx=90):
        lathe(0, 0, 0, [(0, 30), (8, 26)], brass, 8)
    # The wardens, hooded, hands on their swords.
    for s in sides:
        with at(s*318, -258, 0):
            c = ['8f949c', '9b9fa7', '848992']
            up(0, 0, -20, 170, 150, 60, stone)
            up(0, 0, 40, 146, 126, 18, granite)
            chunk(0, 6, 58, 128, 96, 210, c, 0, .86)
            for i in range(4):
                box((i-1.5)*28, -44, 150, 8, 12, 170, shade(c[0], .82))
            chunk(0, 4, 262, 148, 98, 112, c, 0, .92)
            for t in sides:
                chunk(t*72, 0, 300, 58, 74, 84, c, 0, .8)
                beam((t*78, -4, 322), (t*30, -62, 252), 38, c)
            chunk(0, 2, 366, 86, 80, 92, c, 0, .7)
            box(0, -36, 400, 50, 16, 56, '3a3d46')
            with glow():
                for t in sides:
                    box(t*11, -45, 408, 11, 5, 7, 'ffcf70')
            chunk(0, -66, 236, 34, 30, 40, c, 0, 1)
            box(0, -70, 230, 82, 18, 16, brass)
            beam((0, -70, 226), (0, -70, 66), 30, steel, 12)
            chunk(0, 4, 452, 70, 66, 20, snow, 8, .7)
            for t in sides:
                chunk(t*74, 4, 380, 50, 60, 15, snow, uni(-8, 8), .7)
        light(s*318, -330, 408, 'ffcf70')
        brazier(s*196, -390, 0, 1.3)
    steps(330, -210, 5, 9, 46, granite, 30)
    for x, y, s in ((-500, -250, 170), (505, -230, 190), (-430, -330, 90), (440, -340, 100)):
        boulder(x, y, s, granite, snow[0])
    for i in range(14):
        chunk(uni(-560, 560), uni(-380, -300) if i % 2 else uni(-300, -240), -6, uni(60, 130), uni(40, 80), uni(12, 24), snow, uni(0, 90), .7)
    door(0, -190)
    solid(0, 130, 420, 280, 700)
    for s in sides:
        solid(s*380, 30, 380, 480, 620)
        solid(s*176, -240, 84, 110, 460)
        solid(s*318, -258, 172, 160, 440)
        solid(s*196, -390, 74, 74, 120)


def headstone(x, y, h, kind, rz=0):
    c = ['7d7f8a', '8b8d96', '70727e']
    with at(x, y, 0, rz=rz, rx=uni(-5, 5)):
        if kind:
            up(0, 0, -10, 16, 14, h+10, c)
            up(0, 0, h*.62, 48, 13, 15, c)
        else:
            up(0, 0, -10, 54, 16, h*.8+10, c)
            chunk(0, 0, h*.8, 54, 16, h*.2, c, 0, .6)
            box(0, -9, h*.55, 30, 4, 5, '4d4f5b')
            box(0, -9, h*.42, 22, 4, 5, '4d4f5b')
    chunk(x, y-46, -4, 56, 84, 14, ['5e5546', '6a604e'], rz, .8)


def dungeontomb():
    """A mausoleum with its bronze doors ajar and cold fire in the bowls."""
    m = ['8f8d9a', '9d9ba6', '838190', 'a8a5ae']
    pale = ['bcb7b6', 'c8c3c0', 'afaaac']
    blue = ('3b6fd0', '6fb4ff', 'd4f0ff')
    up(0, 60, -20, 820, 620, 46, m)
    up(0, 60, 26, 760, 560, 24, m)
    steps(330, -250, 5, 10, 40, pale, 24)
    for s in sides:
        bricks((s*330, -130), (s*330, 330), 50, 330, 60, m, 92, 55)
        bricks((min(s*330, s*130), -130), (max(s*330, s*130), -130), 50, 330, 56, m, 92, 55)
        # Niches with urns.
        up(s*232, -164, 120, 74, 12, 120, '3a3846')
        lathe(s*232, -178, 124, [(0, 14), (14, 25), (44, 28), (62, 13), (74, 20)], pale, 8)
    bricks((-330, 330), (330, 330), 50, 330, 60, m, 110, 55)
    # Portico.
    for x in (-290, -168, 168, 290):
        up(x, -226, 50, 78, 78, 26, pale)
        lathe(x, -226, 76, [(0, 30), (128, 28), (256, 25)], pale, 10)
        chunk(x, -226, 330, 60, 60, 24, pale, 0, 1.3)
    up(0, -196, 354, 720, 150, 44, pale)
    for i in range(12):
        box((i-5.5)*58, -274, 376, 24, 10, 24, m)
    up(0, 100, 380, 720, 470, 22, m)
    for k in range(6):
        up(0, -200, 398+k*24, 730-k*112, 130, 25, m if k % 2 else pale)
        for j in range(6):
            w = 700-k*112
            for t in sides:
                up(t*(w/2-32), 100+(j-2.5)*78, 402+k*24+uni(0, 5), 66 if k < 5 else w/2, 77, 25, ['5f6272', '6b6e7d', '565a6b', '747787'])
    skull(0, -268, 408, 4.6, c=pale)
    for s in sides:
        # Wings either side of the skull.
        for i in range(5):
            box(s*(66+i*24), -270, 440-i*9, 22, 10, 40-i*7, brass)
        chunk(s*366, -240, 398, 54, 54, 26, pale, 0, .8)
        chunk(s*366, -240, 424, 30, 30, 60, pale, 45, .2)
    chunk(0, -200, 540, 60, 60, 24, pale, 0, .8)
    up(0, -200, 564, 16, 16, 96, brass)
    up(0, -200, 616, 58, 14, 16, brass)
    mouth(200, 280, -140, 170)
    for s in sides:
        up(s*116, -168, 50, 34, 40, 300, pale)
        with at(s*98, -178, 0, rz=s*62):
            up(-s*46, 0, 52, 92, 12, 262, '4d6a63')
            for z in (92, 182, 272):
                box(-s*46, -8, z, 96, 7, 14, brass)
            box(-s*46, -10, 138, 40, 6, 44, '3d5650')
    up(0, -168, 330, 270, 44, 26, pale)
    for s in sides:
        up(s*410, -330, -20, 78, 78, 86, m)
        up(s*410, -330, 66, 92, 92, 16, pale)
        lathe(s*410, -330, 82, [(0, 18), (14, 38), (34, 44)], iron, 8)
        flame(s*410, -330, 110, 52, blue)
        light(s*410, -340, 150, '7fc0ff')
    for x, y, h, k, r in ((-560, -160, 92, 0, 6), (-540, -330, 84, 1, -8), (550, -150, 88, 1, 10), (570, -320, 96, 0, -5), (-566, 40, 80, 0, 4), (560, 60, 90, 0, -6)):
        headstone(x, y, h, k, r)
    # A dead tree leans over the roof.
    d = ['4b4149', '564a52', '40373f']
    limb([(470, 200, -20), (452, 190, 200), (500, 176, 380), (440, 150, 540)], [46, 34, 24, 7], d, 7)
    limb([(500, 176, 380), (590, 150, 470), (610, 120, 560)], [20, 13, 3], d, 6)
    limb([(452, 190, 220), (360, 120, 330), (300, 70, 400)], [18, 11, 3], d, 6)
    limb([(452, 172, 470), (380, 170, 560), (370, 190, 640)], [12, 8, 2], d, 5)
    for t in (0, 2.1, 4.2):
        limb([(470, 200, 30), (470+cos(t)*80, 200+sin(t)*80, 6), (470+cos(t)*130, 200+sin(t)*130, -14)], [26, 16, 5], d, 5)
    ivy(-330, -166, 340, 150, ['4a5a3e', '3f4f3a'], 34)
    ivy(300, -266, 400, 120, ['4a5a3e', '566848'], 30)
    door(0, -150)
    for s in sides:
        solid(s*245, 100, 260, 520, 400, 0)
        solid(s*230, -226, 210, 90, 380)
        solid(s*410, -330, 92, 92, 120)
    solid(0, 180, 300, 320, 400)
    solid(470, 200, 90, 90, 300)


def dungeonice():
    """A gate grown from the glacier, with something bright a long way in."""
    deep = ['5a9fc6', '6fb0d2', '4a8cb8', '84c0dc']
    crag(1080, 520, 480, snow, None, (170, 400, 260), 165, rise=lambda u, v: (1-.8*abs(u)**2)*(.5+.5*ramp(v, 0, .8)))
    mouth(250, 350, -150, 170, '10263e', '2c5f86')
    with glow():
        for i in range(5):
            crystal(((i-2)*44, 6, 0), ((i-2)*50+uni(-10, 10), 0, uni(90, 210)), 17, ['7fd8ff', 'a8ecff', '5cc0f0'], 5, .4)
    light(0, -110, 130, '6fd0ff')
    # Great shards cross above the door.
    for s in sides:
        crystal((s*210, -170, -30), (s*18, -230, 640), 78, ice, 6, .3)
        crystal((s*290, -110, -30), (s*230, -190, 560), 66, deep, 6, .3)
        crystal((s*380, -130, -30), (s*440, -210, 430), 60, ice, 6, .32)
        crystal((s*330, -250, -30), (s*372, -330, 250), 40, deep, 6, .36)
        crystal((s*480, -190, -30), (s*600, -250, 270), 44, ice, 6, .36)
        crystal((s*190, -296, -20), (s*226, -350, 130), 26, ice, 5, .4)
        crystal((s*450, 60, -30), (s*530, 40, 480), 64, deep, 6, .3)
        crystal((s*170, 80, 200), (s*130, 60, 780), 70, deep, 6, .28)
        for i in range(4):
            crystal((s*(520+uni(-60, 40)), uni(-320, -200), -10), (s*(540+uni(-60, 60)), uni(-340, -200), uni(60, 130)), uni(14, 22), ice, 5, .45)
    crystal((0, 40, 300), (0, 0, 900), 84, ice, 6, .3)
    # A carved lintel survives, with icicles from it.
    for i in range(5):
        chunk((i-2)*66, -176, 336+(2-abs(i-2))*9, 68, 80, 54, ['9fb6c8', 'aec3d2', '8fa8bd'], 0, .96)
    for s in sides:
        for k in range(6):
            chunk(s*152, -172, k*58-10, 58, 74, 59, ['9fb6c8', 'aec3d2', '8fa8bd'], 0, .98)
    for i in range(13):
        x = (i-6)*24
        rod((x, -206, 338), (x, -208, 338-uni(30, 92)), uni(6, 10), 1, ice, 5)
    with glow():
        for x, z, w, h in ((0, 372, 9, 34), (0, 372, 34, 9), (-20, 386, 9, 9), (20, 386, 9, 9), (-20, 358, 9, 9), (20, 358, 9, 9)):
            box(x, -222, z, w, 6, h, 'a8ecff')
    steps(270, -150, 4, 8, 44, ['b9d9e8', 'a8cde0', 'cbe5f0'], 30)
    for i in range(16):
        chunk(uni(-560, 560), uni(-330, -250), -8, uni(70, 150), uni(50, 90), uni(14, 34), snow, uni(0, 90), .66)
    # Someone who waited too long.
    with at(-330, -380, 0, rz=16):
        up(0, 0, -8, 30, 22, 96, '4a5f78')
        up(0, 0, 88, 42, 26, 56, '5b3f4a')
        up(0, -2, 144, 26, 26, 28, 'c9d6de')
        beam((20, -10, 136), (52, -34, 100), 11, '5b3f4a')
        beam((54, -36, -4), (54, -36, 176), 7, oak)
        crystal((-24, 10, -10), (-32, 14, 120), 26, ice, 6, .4)
        chunk(0, 0, 170, 32, 32, 12, snow, 10, .7)
    door(0, -150)
    solid(0, 130, 360, 260, 460)
    for s in sides:
        solid(s*320, 0, 300, 440, 420)
        solid(s*186, -200, 100, 120, 380)
        solid(s*420, -230, 160, 140, 240)


def cavemouth():
    c = ['7d7568', '8b8274', '6e675d', '978d7c']
    crag(820, 480, 430, c, moss, (150, 250, 230), 128)
    mouth(270, 236, -150, 150, night, '2b2624')
    for s in sides:
        chunk(s*176, -200, -20, 110, 130, 210, c, s*12, .8, (-s*24, 0))
        chunk(s*140, -190, 180, 120, 120, 100, c, -s*10, .8, (-s*30, 0))
        chunk(s*262, -230, -20, 120, 110, 130, c, s*24, .7)
    chunk(0, -190, 256, 190, 120, 80, c, 4, .84)
    for x, h in ((-86, 46), (-52, 70), (-18, 36), (30, 62), (70, 40)):
        rod((x, -186, 268), (x+3, -188, 268-h), 13, 2, c, 5)
    ivy(-120, -254, 290, 130, leaf, 34)
    ivy(128, -254, 300, 170, leaf, 34)
    ivy(20, -254, 330, 70, leaf, 60, 6)
    scree(-250, -310, 90, 12, c, 18, 60, .5)
    scree(250, -310, 90, 12, c, 18, 60, .5)
    for i in range(5):
        chunk(uni(-110, 110), -250+uni(-50, 30), -4, uni(50, 80), uni(30, 50), 8, earth, uni(0, 90), .8)
    with glow():
        for x, z in ((-70, 96), (-56, 96), (40, 62), (52, 62), (84, 130), (97, 130)):
            box(x, -30, z, 7, 5, 9, 'ffd86a')
    tuft(-200, -330, 0, 40)
    tuft(190, -340, 0, 44)
    tuft(320, -290, 0, 36)
    door(0, -160)
    solid(0, 110, 340, 260, 330)
    for s in sides:
        solid(s*290, 0, 270, 470, 300)
        solid(s*178, -200, 80, 130, 260)


def tunnelmouth():
    """A road tunnel: five metres between the walls, dark twelve paces in."""
    crag(1150, 640, 640, granite, moss, (290, 520, 420), 160)
    c = ['a89d89', 'b4ae98', '968d7b', 'c3b295']
    mouth(520, 470, -120, 300)
    for s in sides:
        bricks((s*292, -300), (s*292, 160), -20, 340, 60, c, 92, 60)
        for k in range(6):
            chunk(s*312, -322, k*62-20, 104, 84, 63, c, 0, .98)
        # Buttress with a lamp.
        chunk(s*420, -300, -20, 110, 120, 300, c, 0, .74)
        lantern(s*300, -394, 262, 1.5)
        beam((s*300, -356, 312), (s*300, -398, 300), 10, iron)
        chunk(s*312, -322, 352, 124, 100, 26, c, 0, 1)
    arch(0, -318, 330, 300, 88, 92, c, 13, .72)
    arch(0, -350, 330, 262, 14, 40, brass, 13, .72)
    chunk(0, -330, 520, 92, 116, 92, ['d0c4a8'], 0, 1.14)
    for i in range(9):
        up((i-4)*84, -306, 604, 82, 78, 34, c)
        if i % 2 == 0:
            up((i-4)*84, -306, 638, 60, 70, 40, c)
    box(0, -396, 566, 50, 10, 56, teal)
    box(0, -402, 566, 22, 6, 28, gold)
    # Worn paving down the middle.
    for i in range(6):
        for j in range(5):
            up((j-2)*98+uni(-3, 3), -360+i*62, -14, 94, 59, 16, ['8c8a86', '9a9791', '7f7d7b'])
    for x, y, s in ((-560, -280, 150), (560, -260, 170), (-500, -360, 80), (510, -370, 90)):
        boulder(x, y, s, granite, moss[0])
    door(0, -110)
    for s in sides:
        solid(s*420, 0, 260, 640, 600)
        solid(s*272, -80, 20, 480, 300)
    solid(0, 260, 600, 120, 600)


def hatch():
    """A trapdoor among stones, easy to walk past."""
    c = mossy
    for i in range(9):
        t = tau*(i+.3)/9
        if i in (6,):
            continue
        s = uni(56, 104)
        boulder(cos(t)*150, sin(t)*140, s, c, moss[i % 4] if i % 2 else None, uni(.6, 1.1))
    up(0, 0, -20, 168, 158, 26, ['5e5546'])
    for s in sides:
        up(s*78, 0, -10, 22, 164, 28, c)
        up(0, s*74, -10, 172, 22, 28, c)
    with at(0, 60, 14, rx=7):
        for i in range(5):
            box((i-2)*26, -62, 6, 25, 124, 10, ['5b4a38', '6a563f', '52422f'])
        for y in (-24, -96):
            box(0, y, 13, 132, 13, 5, iron)
        with at(34, -100, 14):
            hoop(0, 0, 0, 13, 5, 5, brass, 8)
    box(0, -56, 9, 118, 9, 9, night)
    for i in range(12):
        chunk(uni(-120, 120), uni(-110, 110), 6, uni(16, 34), uni(12, 24), 5, leaf+['b0682e', 'c98a2e'], uni(0, 90), .8)
    for x, y in ((-104, -96), (96, -110), (-60, 110), (130, 70)):
        tuft(x, y, 0, 36, moss, 5)
    door(0, -100)
    solid(0, 150, 260, 90, 80)
    for s in sides:
        solid(s*156, 10, 90, 200, 80)


pieces = [('Mines and caves', [
    ('MineMouth', minemouth), ('MineRig', minerig), ('CaveMouth', cavemouth), ('TunnelMouth', tunnelmouth, 'fixed'),
    ('OreCart', orecart), ('SpoilHeap', spoilheap), ('Hatch', hatch)]),
    ('Dungeon doors', [
    ('DungeonForest', dungeonforest), ('DungeonDesert', dungeondesert), ('DungeonMountain', dungeonmountain),
    ('DungeonTomb', dungeontomb), ('DungeonIce', dungeonice)])]
