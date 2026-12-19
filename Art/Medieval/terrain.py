from math import hypot, pi, sin, cos
from grid import Model, palette
from props import nature


def rectangles(cells):
    while cells:
        x,y = next(iter(cells))
        color = cells[x,y]
        w = d = 1
        while cells.get((x+w,y)) == color:
            w += 1
        while all(cells.get((i,y+d))==color for i in range(x,x+w)):
            d += 1
        for i in range(x,x+w):
            for j in range(y,y+d):
                del cells[i,j]
        yield x,y,w,d,color


def tile(name,paint):
    m = Model(name,800,800)
    m.is_tile = True
    m.cells = {}
    colors = {}
    patches = {}
    for x in range(32):
        for y in range(32):
            kind = paint(x,y)
            m.cells[x,y] = kind
            key = x//4,y//4,kind
            if key not in patches:
                patches[key] = m.rng.choice(palette[kind][1:5] if kind=='grass' else palette[kind])
            colors[x,y] = kind,patches[key]
    m.box(0,0,-66,800,800,18,'soil')
    for x,y,w,d,(kind,color) in rectangles(colors):
        h = 7 if kind in ('water','shallow') else 29 if kind=='rock' else 57
        m.box((x+w/2-16)*25,(y+d/2-16)*25,h/2-57,w*25,d*25,h,color)
    return m


def meadow(name):
    return tile(name,lambda x,y:'grass')


def scatter(m,count,flowers=False):
    r = m.rng
    for _ in range(count):
        x,y = r.randrange(2,30),r.randrange(2,30)
        if m.cells[x,y]!='grass':
            continue
        for i in range(r.randint(3,6)):
            u,v = (x-16)*25+r.randint(-19,22),(y-16)*25+r.randint(-23,21)
            h = r.randint(9,28)
            m.box(u,v,h/2,r.randint(6,16),r.randint(5,15),h,'leaf' if i%2 else 'moss')
            if i==1 and r.random()<(.73 if flowers else .09):
                m.box(u,v,h+4,11,10,9,'flower')
    return m


def ground():
    yield scatter(meadow('GrassGround'),38)
    yield scatter(meadow('GrassFlowers'),67,True)
    m = scatter(meadow('GrassRocks'),41)
    for x,y in [(-227,180),(126,-164),(154,252),(-168,-143)]:
        for i in range(6):
            h = m.rng.randrange(18,73)
            m.box(x+m.rng.randrange(-77,78),y+m.rng.randrange(-57,58),h/2,68,61,h,'rock',rz=i*.61)
    yield m


def road(distance):
    return 'grass' if distance>=7 else 'sand'


def pave(m):
    r = m.rng
    for (x,y),kind in m.cells.items():
        if kind!='grass' or not (1<x<30 and 1<y<30):
            continue
        for dx,dy in ((0,1),(0,-1),(1,0),(-1,0)):
            if m.cells[x+dx,y+dy]=='sand':
                u,v = (x-15.5+dx*.5)*25,(y-15.5+dy*.5)*25
                for _ in range(3):
                    a,c = u+r.randrange(-25,25),v+r.randrange(-25,25)
                    m.box(a,c,r.uniform(.1,.6),r.randrange(12,33),r.randrange(9,26),1.5,
                          'sand' if r.random()<.54 else 'grass')
                if r.random()<.33:
                    m.box(u,v,3,14,13,9,'rock')
    for j in range(18):
        v = j*44-374
        for i in range(11):
            u = i*66-346+j%2*32
            if m.cells[int((u+400)//25),int((v+400)//25)]!='sand':
                continue
            if r.random()>.09:
                m.box(u+r.randrange(-2,3),v,1.3,r.randrange(54,64),r.randrange(35,44),r.randrange(4,8),'paving')
            elif m.name!='CobblePlaza':
                m.box(u,v,2,17,11,6,'rock')
    return m


def roads():
    def paint(x,y):
        a,b = abs(x-15.5),abs(y-15.5)
        if name=='RoadCorner':
            return road(abs(hypot(31.5-x,y+.5)-16))
        if a<7 and (name=='RoadCrossroads' or name=='RoadT' and y<16):
            return 'sand'
        return road(b)

    for name in ('RoadStraight','RoadCorner','RoadT','RoadCrossroads'):
        yield scatter(pave(tile(name,paint)),68)

    m = pave(tile('CobblePlaza',lambda x,y:'sand'))
    for i in range(43):
        t = i*2*pi/43
        m.box(310*sin(t),-310*cos(t),5,44,28,8,'cap',rz=t)
    yield m


def waterways():
    def paint(x,y):
        if name=='RiverCorner':
            distance = abs(hypot(31.5-x,y+.5)-16)-7
        elif name=='BankStraight':
            distance = y-15.5
        elif name=='BankOuter':
            distance = max(x,y)-15.5
        elif name=='BankInner':
            distance = min(x,y)-15.5
        else:
            distance = abs(x-15.5)-7
        if distance<-2:
            return 'water'
        if distance<0:
            return 'shallow'
        if distance<1:
            return 'rock'
        if name=='RiverCrossing':
            return road(abs(y-15.5))
        return 'grass'

    for name in ('RiverStraight','RiverCorner','RiverCrossing','BankStraight','BankOuter','BankInner'):
        m = tile(name,paint)
        r = m.rng
        for (x,y),kind in m.cells.items():
            u,v = (x-15.5)*25,(y-15.5)*25
            if x in (0,31) or y in (0,31):
                continue
            if kind in ('water','shallow') and r.random()<.067:
                m.box(u,v,-49,7,r.randint(17,49),2,'85cec2')
            if kind=='rock':
                h = r.randrange(46,83)
                m.box(u,v,h/2-52,36,37,h,'rock',rz=r.random()*.4)
                if r.random()<.19:
                    for j in range(5):
                        a,c = u+r.randrange(-18,19),v+r.randrange(-18,19)
                        height = r.randrange(42,95)
                        m.box(a,c,height/2-18,7,7,height,'leaf')
                        if j%2:
                            m.box(a,c,height-18,9,9,24,'84432c')
        if name=='RiverCrossing':
            pave(m)
        yield scatter(m,39)


def fields():
    for wheat in (True,False):
        m = scatter(meadow('WheatField' if wheat else 'VegetableField'),25)
        b,r = m.box,m.rng
        for i in range(7):
            x = (i-3)*94
            b(x,0,3,78,639,9,'soil')
            if wheat:
                for j in range(39):
                    y = (j-19)*16
                    h = r.randrange(46,79)
                    u = x+r.randint(-29,29)
                    b(u,y,h/2,11,11,h,'straw')
                    b(u,y,h,12,12,25,'e5b455')
                    b(2*x-u,y,h*.41,9,9,h*.82,'straw')
            else:
                for j in range(12):
                    y = (j-5.5)*52
                    for k in range(3):
                        b(x+r.randint(-15,15),y+r.randint(-13,13),19,26,22,25,'leaf',rz=r.random())
                    b(x,y,34,26,25,24,['acbb4e','7ca847','e3a042'][i%3])
        yield m


def forest():
    oak,pine,birch,_ = nature()
    for name,trees in [
        ('ForestStraight',[(oak,8,24),(pine,24,24),(birch,15,12)]),
        ('ForestCorner',[(pine,8,24),(birch,21,22)]),
        ('ForestInner',[(pine,8,8),(oak,8,24),(pine,24,24),(birch,18,14)]),
        ('ForestFull',[(pine,8,8),(oak,8,24),(pine,24,24),(oak,24,8),(birch,16,16)])]:
        m = scatter(meadow(name),47,True)
        m.trunks = []
        for tree,x,y in trees:
            for (u,v,z),dims,angles,tint,lit in tree.parts:
                m.parts.append(((u+(x-16)*25,v+(y-16)*25,z),dims,angles,tint,lit))
            m.trunks.append((x,y))
        yield m


def terrain():
    yield from ground()
    yield from roads()
    yield from waterways()
    yield from fields()
    yield from forest()
