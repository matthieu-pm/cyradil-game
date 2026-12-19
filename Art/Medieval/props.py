from math import cos, pi, sin, sqrt
from grid import Model, sides, palette


def barrel(m,x,y,z=0):
    b = m.box
    for i in range(12):
        t = i*pi/6
        b(x+34*sin(t),y-34*cos(t),z+44,18,14,87,'wood',rz=t)
        for h in (16,68):
            b(x+38*sin(t),y-38*cos(t),z+h,21,11,9,'iron',rz=t)
    for i in range(-2,3):
        b(x+i*12,y,z+80,11,2*sqrt(32**2-(i*12)**2),6,'board')
    b(x+16,y-6,z+85,10,10,5,'beam')


def crate(m,x,y,z=0):
    b = m.box
    for i in range(5):
        b(x+(i-2)*16,y,z+39,15,76,78,'board')
    for s in sides:
        for t in sides:
            b(x+s*37,y+t*37,z+41,11,11,82,'beam')
            b(x,y+s*39,z+40+t*34,86,9,12,'wood')
            b(x+s*39,y,z+40+t*34,9,79,11,'wood')
        m.beam((x-33,y+s*42,z+10),(x+33,y+s*42,z+70),9,'wood')
        m.beam((x+s*42,y-33,z+10),(x+s*42,y+33,z+70),9,'wood')
        b(x+29*s,y+45,z+73,5,4,5,'iron')


def bridge_top(x):
    return 102*(1-(x/550)**2)


def bridge():
    m = Model('StoneBridge',1100,300)
    b = m.box
    for x in range(-550,550,50):
        z = bridge_top(x+25)
        underside = max(-58,-75+129*sqrt(max(0,1-((x+25)/282)**2)))
        b(x+25,0,(z+underside-10)/2,50,294,z-underside-10,'stone')
        for j in range(-2,3):
            m.beam((x,j*50,bridge_top(x)-9),(x+49,j*50,bridge_top(x+49)-9),18,'paving',49)
        for s in sides:
            y = s*138
            for k in range(2):
                b(x+25,y,z+10+k*24,49,32,25,'stone')
            m.beam((x,y,bridge_top(x)+52),(x+49,y,bridge_top(x+49)+52),14,'cap',39)
            if m.rng.random()<.25:
                b(x+25,y,z+61,32,26,8,'moss')
    for s in sides:
        for i in range(17):
            t = pi*(i+.5)/17
            m.beam((282*cos(t),s*148,129*sin(t)-75),(313*cos(t),s*148,162*sin(t)-75),36,'cap',18)
        for x in (-514,514):
            b(x,s*139,52,55,49,104,'base')
            b(x,s*139,104,64,57,14,'cap')
            b(x,s*139,116,34,32,12,'brass')
    return m


def nature():
    for name,w,h in [('OakTree',450,573),('PineTree',400,717),('BirchTree',320,546)]:
        m = Model(name,64,64)
        b = m.box
        birch = name=='BirchTree'
        trunk = 'dec8ac' if birch else '584134'
        size = 39 if birch else 56
        b(0,0,h*.32,size,size,h*.64,trunk)
        for s in sides:
            m.beam((s*46,0,9),(0,0,73),17,trunk)
            if birch:
                for i in range(4):
                    b(s*10,-20,33+i*62+s*19,18,4,9,'beam')
                    b(20,s*10,52+i*64+s*8,4,18,8,'beam')
        if name=='PineTree':
            for i,c in enumerate(palette['pine']):
                span = 327-i*48
                b(0,0,213+i*88,span,span,127,c)
                for s in sides:
                    b(s*span*.44,0,207+i*88,span*.33,span*.69,81,c)
                    b(0,s*span*.44,196+i*88,span*.62,span*.33,76,c)
        else:
            for i in range(9):
                t = i*pi/4
                x,y = (w*.29*sin(t),w*.29*cos(t)) if i<8 else (0,0)
                z = h-126-(m.rng.randrange(55,155) if i<8 else 0)+i*.23
                m.beam((0,0,h*.36),(x,y,z),23,trunk)
                color = 'birch' if birch else 'oak'
                b(x,y,z,w*.39,w*.38,150,color)
                b(x-9,y-12,z+87,w*.32,w*.31,78,'birch' if birch else 'moss')
        yield m

    m = Model('Rocks',309,202)
    for x,y,z in [(-85,22,92),(0,33,124),(74,-12,71),(125,41,57),(-6,-46,68),(-100,-70,38)]:
        m.box(x,y,z/2,112,96,z,'rock',rz=m.rng.uniform(-.45,.45))
        m.box(x+5,y-6,z+4,75,63,12,'moss' if z>80 else 'stone')
    yield m


def cart():
    m = Model('HayCart',190,334)
    b = m.box
    for i in range(6):
        b(0,5+i*28,59,139,27,13,'board')
    for s in sides:
        m.beam((s*53,-167,17),(s*53,146,56),13,'wood')
        for k in range(3):
            b(s*69,74,73+18*k,10,166,15,'wood')
            b(0,154,73+18*k,140,11,15,'wood')
        for y in (0,149):
            b(s*70,y,90,16,16,81,'beam')
        x = s*84
        for i in range(14):
            t,u = i*pi/7,(i+1)*pi/7
            m.beam((x,63+49*cos(t),55+49*sin(t)),(x,63+49*cos(u),55+49*sin(u)),13,'iron')
            if i%2==0:
                m.beam((x,63,55),(x,63+47*cos(t),55+47*sin(t)),7,'board')
        b(x,63,55,24,24,24,'wood')
    b(0,63,55,192,15,15,'beam')
    for i in range(6):
        b(i*20-50,74,94,20,145,54,'straw')
        b(i*20-50,83,121,20,118,m.rng.randint(19,46),'e5b455')
    for y in (45,113):
        b(0,y,144,122,8,7,'wood')
        for s in sides:
            b(s*61,y,121,6,8,46,'wood')
    return m


def props():
    m = Model('Fence',400,22)
    for x in (-189,-63,63,189):
        m.box(x,0,49,21,20,98,'wood')
        m.box(x,0,99,22,22,9,'beam')
        for z in (36,74):
            m.box(x,-14,z,6,6,6,'iron')
    for z in (36,74):
        m.box(0,0,z,398,13,14,'wood')
    yield m
    yield bridge()
    yield from nature()
    m = Model('Barrel',86,86)
    barrel(m,0,0)
    yield m
    m = Model('Crate',88,88)
    crate(m,0,0)
    yield m
    yield cart()
    m = Model('Banner',72,72)
    m.box(0,0,21,72,72,42,'stone')
    m.box(0,0,48,81,81,14,'cap')
    m.box(0,0,240,16,16,372,'wood')
    for z in (65,381,420):
        m.box(0,0,z,23,23,14,'brass')
    m.pennant(0,-14,392,'teal',12)
    yield m
    m = Model('LampPost',54,54)
    m.box(0,0,115,22,22,230,'beam')
    m.box(0,0,31,51,51,62,'stone')
    m.box(0,0,67,57,57,12,'cap')
    m.box(0,-20,218,23,99,14,'wood')
    m.beam((0,0,172),(0,-40,216),11,'wood')
    for z in (83,160,230):
        m.box(0,0,z,27,27,9,'brass')
    m.lantern(0,-58,168)
    yield m
