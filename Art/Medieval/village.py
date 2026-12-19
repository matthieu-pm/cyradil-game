from math import ceil, cos, pi, sin
from grid import Model, masonry, sides
from props import barrel, crate


def roof(m,x,y,z,width,depth,kind,pitch=.78):
    b = m.box
    half = width/2
    rows = ceil(half/31)
    step = half/rows
    for s in sides:
        for i in range(rows):
            u = step*(i+.5)
            level = z+(half-u)*pitch
            for j in range(ceil(depth/55)):
                span = depth/ceil(depth/55)
                tint = 'moss' if m.rng.random()<.018 else kind
                b(x+s*u,y-depth/2+(j+.5)*span,level,step+1,span-.8,step*pitch+10,tint)
        for t in sides:
            v = y+t*(depth/2-5)
            m.beam((x,v,z+half*pitch-16),(x+s*half,v,z-16),20,'beam',23)
        b(x+s*(half-12),y,z-17,22,depth+6,21,'beam')
    for j in range(ceil(depth/47)):
        span = depth/ceil(depth/47)
        b(x,y-depth/2+(j+.5)*span,z+half*pitch,47,span-1,31,kind)


def window(m,x,y,z,shutters=True,lit=False):
    b = m.box
    b(x,y,z,111,17,125,'beam')
    for i in sides:
        for j in sides:
            b(x+i*21,y-10,z+j*26,36,7,45,'light' if lit else 'glass')
        b(x+i*51,y-10,z,12,17,124,'wood')
        b(x,y-10,z+i*61,129,28,13,'wood')
        if shutters:
            for j in range(3):
                b(x+i*(65+j*10),y-6,z,9,12,108,'aqua')
            for h in (-34,34):
                b(x+i*75,y-14,z+h,33,6,9,'iron')
    b(x,y-20,z-70,136,47,10,'cap')


def door(m,x,y,color='aqua'):
    b = m.box
    b(x,y,116,166,35,232,'beam')
    for i in range(-4,5):
        b(x+i*15,y-20,110,14,13,213,color)
    for z in (29,181):
        b(x,y-30,z,141,10,13,'iron')
        for s in sides:
            b(x+s*56,y-36,z,7,5,7,'brass')
    b(x+42,y-39,100,14,14,21,'gold')
    b(x,y-54,6,187,86,12,'cap')
    b(x-102,y-23,220,10,57,9,'iron')
    m.lantern(x-102,y-47,175)


def chimney(m,x,y,z):
    for i in range(7):
        m.box(x+(-1)**i*3,y,z+i*32,71,79,31,'rock')
        m.box(x+(-1)**i*18,y-41,z+i*32,28,8,21,'cap')
    m.box(x,y,z+218,96,98,21,'base')
    m.box(x,y,z+230,62,68,6,'black')


def sign(m,x,y,smith):
    b = m.box
    b(x,y-60,266,16,134,14,'wood')
    for s in sides:
        b(x+35*s,y-114,245,6,6,43,'iron')
    b(x,y-114,193,111,17,82,'beam')
    b(x,y-124,193,98,8,68,'teal' if smith else 'wine')
    if smith:
        b(x,y-132,188,12,7,44,'brass')
        b(x,y-132,207,54,7,17,'cream')
    else:
        b(x,y-133,194,31,7,38,'gold')
        b(x,y-133,212,37,8,9,'cream')
        for h in (-7,7):
            b(x+21,y-133,194+h,15,7,6,'gold')
        b(x+27,y-133,194,6,7,16,'gold')


def thatch(m,w,d,z):
    b = m.box
    for i in range(10):
        span = w+108-51*i
        length = d+117-54*i
        h = z+i*22
        b(0,0,h,span,length,28.5,'straw')
        count = round(span/27)
        for s in sides:
            for j in range(count):
                x = (j+.5-count/2)*span/count
                b(x,s*(length/2-9),h-5,span/count,37,m.rng.randrange(34,48),'straw')
            count_y = max(1,round(length/29))
            for j in range(count_y):
                y = (j+.5-count_y/2)*length/count_y
                b(s*(span/2-12),y,h-4.25,34,length/count_y,m.rng.randrange(34,46),'straw')
    b(0,0,z+222,216,47,24,'board')
    for s in sides:
        for t in sides:
            m.beam((s*112,t*11,z+236),(s*(w/2+67),t*(d/2+63),z+12),13,'wood')


def house(name,width,depth,kind,stories=1):
    m = Model(name,width,depth)
    b = m.box
    tavern = name=='Tavern'
    farm = name=='ThatchedFarmhouse'
    front = -depth/2
    masonry(m,width,depth,0,290 if stories==2 else 65)
    for floor in range(stories):
        base = floor*290
        w = width+36*floor
        d = depth+36*floor
        if floor or stories==1:
            b(0,0,base+176,w,d,232,'b99974' if not farm else 'd1b582')
        for face in range(4):
            m.angle = face*pi/2
            span,y = (w,-d/2) if face%2==0 else (d,-w/2)
            for z in (61,281):
                b(0,y-3,base+z,span+22,26,23,'beam')
            for s in sides:
                u = s*(span/2-7)
                b(u,y,base+158,25,32,279,'beam')
                m.beam((u,y-12,base+211),(u-75*s,y-12,base+279),16,'wood')
                if face%2:
                    v = span*.26*s
                    window(m,v,y-10,base+163,False,face==1 and s==1)
                    m.beam((v-65,y-12,base+78),(v-102,y-12,base+134),12,'beam')
                else:
                    v = s*(span*.34)
                    window(m,v,y-8,base+165,span>610,face==0 and (s==1 or tavern))
                    b(s*112,y,base+166,21,32,237,'beam')
                    if face==0 and not floor:
                        b(v,y-44,84,119,38,21,'wood')
                        for i in range(10):
                            b(v+m.rng.randint(-48,48),y-46,100+m.rng.randrange(12),14,17,15,
                              'leaf' if i%3 else 'flower')
            if face%2:
                b(0,y,base+166,22,33,228,'beam')
            elif floor:
                window(m,0,y-6,base+164,False,tavern)
            if face==0:
                m.ivy(100-span/2,y-25,base+272,8)
        m.angle = 0
    eave = 290*stories
    if farm:
        thatch(m,w,d,eave)
    else:
        pitch = .78
        for i in range(-10,11):
            height = 28+(10.5-abs(i))*pitch*w/21
            b(i*w/21,0,eave+height/2,w/21,d,height,'cream' if i%4 else 'beam')
        for s in sides:
            m.beam((s*(w*.42),-d/2-11,eave),(0,-d/2-11,eave+w*.33*pitch),17,'wood')
        window(m,0,-d/2-18,eave+103,False,True)
        roof(m,0,0,eave,w+86,d+98,kind,pitch)
    chimney(m,-width*.28,depth*.23,eave+width*.21)
    door(m,0,front,'wood' if farm else 'aqua')
    if tavern:
        sign(m,131,front,False)
        barrel(m,243,front-94)
        barrel(m,319,front-136)
        for s in sides:
            m.pennant(s*136,front-53,561,'wine',7)
        b(0,front-74,277,361,144,16,'tile',rx=.16)
        for s in sides:
            b(s*165,front-125,125,18,18,250,'beam')
    elif farm:
        for s in sides:
            b(94*s,front-78,118,15,16,236,'beam')
            m.beam((s*94,front-78,177),(s*94,front-10,248),12,'wood')
        b(0,front-53,246,236,132,15,'wood',rx=.21)
        for i in range(3):
            b(237,front-47,35+i*28,88-i*18,67,31,'straw')
        b(237,front-47,66,8,70,102,'wood')
        for x,y,size in [(-209,-55,38),(-172,-88,28),(-234,-91,24)]:
            b(x,front+y,size/2,size,size,size,'d67e32')
            b(x,front+y,size+3,9,9,9,'moss')
    else:
        barrel(m,width*.39,front-47)
    return m


def smithy():
    m = Model('Blacksmith',772,502)
    b = m.box
    b(-141,0,150,484,500,300,'736463')
    for x in (-372,-139,91):
        for y in (-252,252):
            b(x,y,151,25,30,302,'beam')
    for i in range(-7,8):
        h = (8-abs(i))*26
        b(-141+i*32,0,300+h/2,32,500,h,'cream' if i%3 else 'beam')
    for z in (35,286):
        b(-141,0,z,498,527,34,'wood')
    door(m,-252,-257,'wood')
    window(m,-27,-260,166,False,True)
    sign(m,-50,-261,True)
    roof(m,-141,0,298,558,593,'slate')
    for i in range(10):
        b(111+i*31,0,314-i*9,33,554,22,'wood')
    for y in (-233,230):
        b(375,y,117,22,23,234,'beam')
        m.beam((375,y,151),(302,y,251),18,'wood')
    b(375,0,218,25,526,26,'beam')
    for i in range(4):
        b(230,110,16+i*31,206-i*11,160,29,'rock')
    b(230,110,130,189,145,16,'black')
    for i in range(29):
        b(m.rng.randrange(154,307),m.rng.randrange(54,162),142,21,17,m.rng.randrange(16,54),'fire')
    b(230,198,251,156,76,275,'stone')
    chimney(m,230,186,329)
    b(189,-179,36,79,69,72,'wood')
    for z,w in [(78,94),(93,54),(114,123)]:
        b(189,-179,z,w,59,20,'iron')
    b(265,-179,118,43,35,14,'base')
    m.ivy(-369,-273,296,11)
    return m


def well():
    m = Model('Well',278,248)
    b = m.box
    for i in range(16):
        for j in range(4):
            t = i*pi/8+(j%2)*pi/16
            b(106*sin(t),-106*cos(t),13+26*j,43,34,25,'stone' if j<3 else 'cap',rz=t)
    for i in range(-4,5):
        b(i*19,0,56,19,2*(91**2-(i*19)**2)**.5,8,'water')
    for s in sides:
        b(s*136,0,124,23,28,248,'beam')
        b(s*136,0,53,43,45,106,'rock')
        m.beam((s*136,0,173),(s*77,0,236),16,'wood')
    b(0,0,243,321,33,24,'wood')
    b(0,0,183,345,17,17,'wood')
    for i in range(-4,5):
        b(i*8,0,183,7,30,30,'board')
    b(0,-12,149,5,5,68,'cream')
    b(174,0,157,12,15,65,'iron')
    b(195,0,130,42,12,13,'wood')
    for i in range(-2,3):
        b(i*10,-14,105,9,47,58,'wood')
    for z in (87,125):
        b(0,-14,z,53,52,6,'iron')
    m.ivy(-79,-80,98,5)
    roof(m,0,0,243,365,221,'slate',.48)
    return m


def stall():
    m = Model('MarketStall',366,228)
    b = m.box
    for s in sides:
        for t in sides:
            b(s*165,t*91,115,15,16,230,'beam')
            m.beam((s*165,t*91,172),(s*113,t*91,224),11,'wood')
        b(0,s*92,224,358,16,13,'wood')
    for i in range(-5,6):
        color = 'cream' if i%2 else 'wine'
        for s in sides:
            b(i*34,s*64,242,34,140,11,color,rx=-s*.35)
        b(i*34,-129,204,34,12,30 if i%3 else 20,color)
        if i%2==0:
            b(i*34,-136,196,26,3,4,'brass')
    for i in range(4):
        b(0,-80,14+i*21,344,60,19,'wood')
    b(0,-80,89,372,89,11,'beam')
    for i,tint in enumerate(('ae3630','e3a042','7ca847')):
        x = (i-1)*108
        for s in sides:
            b(x+s*45,-80,108,8,66,31,'board')
            b(x,-80+s*31,108,98,8,31,'wood')
        for j in range(5):
            for k in range(3):
                b(x+16*(j-2),-80+16*(k-1),119+m.rng.randrange(15),15,15,16,tint,rz=m.rng.random())
    crate(m,-101,45)
    m.lantern(145,-93,177)
    return m


def mill():
    m = Model('Windmill',369,369)
    b = m.box
    for i in range(23):
        r = 171-i*2.5
        for j in range(14):
            t = (j+(i%2)*.5)*pi/7
            b(r*sin(t),-r*cos(t),18+i*36,.49*r,34,36.3,'wood' if i in (6,15,22) else 'rock' if i<6 else 'cap',rz=t)
    for i in range(6):
        for j in range(2):
            b(0,0,843+i*31,290-44*i,290-44*i,36-j*2,'tile',rz=j*pi/4)
    door(m,0,-178,'wood')
    for i in range(4):
        m.angle = i*pi/2
        window(m,0,-163,395,False)
    m.angle = 0
    b(0,-138,697,61,328,61,'beam')
    b(0,-309,697,42,27,42,'brass')
    for i in range(4):
        t = i*pi/2+.63
        def blade(u,v):
            return u*cos(t)-v*sin(t),-278,697+u*sin(t)+v*cos(t)
        m.beam(blade(0,0),blade(409,0),22,'beam')
        m.beam(blade(94,90),blade(400,90),11,'wood')
        for j in range(11):
            a = 105+28*j
            m.beam(blade(a,6),blade(a,88),26,'cream',7)
            m.beam(blade(a-14,0),blade(a-14,92),6,'board',12)
        m.beam(blade(400,0),blade(400,94),10,'beam')
    return m


def village():
    yield house('Cottage',584,452,'tile')
    yield house('Townhouse',653,520,'slate',2)
    yield house('ThatchedFarmhouse',559,454,'straw')
    yield house('Tavern',788,600,'tile',2)
    yield smithy()
    yield well()
    yield stall()
    yield mill()
