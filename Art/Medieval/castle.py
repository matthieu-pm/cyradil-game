from math import cos, pi, sin
from grid import Model, masonry, sides
from village import door, roof, window


def parapet(m,x,y,z,w,d):
    b = m.box
    for level,lip,h,color in [(8,0,16,'base'),(27,18,22,'cap'),(47,10,18,'stone')]:
        b(x,y,z+level,w+lip,d+lip,h,color)
    for side in sides:
        for i in range(round(w/106)+1):
            u = x+(w-52)*(i/round(w/106)-.5)
            v = y+side*(d-52)/2
            b(u,v,z+89,52,49,66,'stone')
            b(u,v,z+125,60,56,11,'cap')
            b(u,v,z-16,32,34,32,'base')
        for i in range(1,round(d/106)):
            v = y+(d-52)*(i/round(d/106)-.5)
            u = x+side*(w-52)/2
            b(u,v,z+89,49,52,66,'stone')
            b(u,v,z+125,56,60,11,'cap')


def slit(m,x,y,z):
    m.box(x,y,z,42,18,114,'base')
    m.box(x,y-10,z,19,6,97,'black')
    for s in sides:
        m.box(x,y-6,z+s*58,63,38,16,'cap')


def flag(m,x,y,z):
    m.box(x,y,z+78,10,10,163,'beam')
    m.box(x,y,z+163,17,17,18,'gold')
    for i in range(13):
        length = 65-abs(i-6)*2
        m.box(x+i*10+8,y+7*sin(i*.55),z+110-1.6*i,11,6,length,'wine')
        m.box(x+i*10+8,y+7*sin(i*.55),z+111-1.6*i,11,8,7,'brass')


def walls():
    m = Model('WallStraight',800,185)
    masonry(m,800,178,0,543)
    m.box(0,0,35,799,203,70,'base')
    parapet(m,0,0,543,782,226)
    for face in (0,pi):
        m.angle = face
        for x in (-291,-98,98,291):
            slit(m,x,-95,287)
        for x in (-196,196):
            m.box(x,-102,221,61,44,442,'stone')
            m.box(x,-109,457,75,59,32,'cap')
            m.box(x,-110,47,82,63,94,'base')
        m.ivy(137,-110,510,15)
        m.ivy(-323,-111,518,9)
    yield m

    m = Model('WallCornerBastion',324,324)
    masonry(m,305,305,0,670)
    parapet(m,0,0,670,340,340)
    for z in (36,339):
        m.box(0,0,z,324,324,47,'base')
    for i in range(4):
        m.angle = i*pi/2
        if i:
            slit(m,0,-160,189)
        else:
            door(m,0,-165,'wood')
        slit(m,0,-160,478)
        m.ivy(103,-162,627,11)
    yield m

    m = Model('Gatehouse',800,363)
    b = m.box
    for s in sides:
        x = s*274
        for i in range(24):
            for j in range(3):
                b(x+(j-1)*77,0,19+i*38,76,326+(i%2)*3,37,'stone')
            for k in range(4):
                b(x+s*116,(k-1.5)*80,19+i*38,11,78,37,'stone')
        b(x,0,48,247,352,96,'base')
        b(x,0,348,250,352,33,'cap')
        parapet(m,x,0,912,236,369)
        for side in sides:
            for z in (130,256,444,564,694,817):
                b(x+side*97,-165,z,38,33,78,'cap')
        m.pennant(x,-190,816,'teal',14)
        slit(m,x,-169,445)
        b(x,-194,265,14,72,17,'beam')
        m.lantern(x,-216,219)
        m.ivy(x+s*72,-196,908,12)
        for i in range(9):
            b(s*141,0,20+i*40,32,319,39,'cap')
    b(0,0,635,340,274,370,'stone')
    for i in range(-9,10):
        h = 343+110*(1-(i/10)**2)**.5
        b(i*16,0,(h+461)/2,16,273,461-h,'base')
    for side in sides:
        for i in range(15):
            t = (i+.5)*pi/15
            m.beam((126*cos(t),side*147,342+110*sin(t)),
                   (164*cos(t),side*147,342+155*sin(t)),32,'cap',30)
        for j in range(7):
            for k in range(4):
                b((k-1.5)*75,side*137,516+43*j,74,15,42,'stone')
    for x in range(-105,106,35):
        b(x,0,427,12,22,93,'iron')
    b(0,0,408,243,29,13,'wood')
    b(0,-158,622,237,33,179,'beam')
    b(0,-177,622,210,10,151,'teal')
    m.crest(0,-185,622,14)
    for s in sides:
        b(s*77,-186,622,44,6,7,'brass')
    m.angle = pi
    door(m,-274,-178,'wood')
    m.angle = 0
    parapet(m,0,0,817,314,285)
    yield m


def turret(m,x,y,r,deck,pinnacle,pennant=False):
    b = m.box
    rows = round(deck/41)
    count = 18 if r>160 else 12
    for j in range(4):
        b(x,y,deck/2,r*1.1,r*1.1,deck,'base',rz=j*pi/8)
    for i in range(rows):
        for j in range(count):
            t = (j+(i%2)*.5)*2*pi/count
            radius = r*.82
            color = 'base' if i<2 or i==rows//2 else 'stone'
            b(x+radius*sin(t),y-radius*cos(t),(i+.5)*deck/rows,
              2*pi*(radius+15)/count,42,deck/rows-.75,color,rz=t)
    for i in range(8):
        t = i*pi/4
        for z in (deck*.31,deck*.68):
            a,c = x+(r*.82+23)*sin(t),y-(r*.82+23)*cos(t)
            b(a,c,z,30,17,95,'black',rz=t)
            b(a,c,z-51,54,31,13,'cap',rz=t)
        a,c = x+r*.86*sin(t),y-r*.86*cos(t)
        b(a,c,deck+37,55,47,74,'stone',rz=t)
        b(a,c,deck+77,63,55,13,'cap',rz=t)
    for j in range(count):
        t = j*2*pi/count
        b(x+r*.86*sin(t),y-r*.86*cos(t),deck-13,6*r/count,52,28,'cap',rz=t)
    n = round((pinnacle-deck)/31)
    for i in range(n):
        span = r*1.52*(1-i/n)
        for j in range(2):
            b(x,y,deck+17+i*31,span,span,36-j*2,'slate',rz=j*pi/4)
    if pennant:
        flag(m,x,y,deck+n*31)
    else:
        b(x,y,deck+n*31+13,24,24,29,'brass')


def towers():
    m = Model('RoundTower',473,473)
    turret(m,0,0,259,1040,1550,True)
    door(m,0,-239,'wood')
    yield m
    m = Model('SquareTower',410,410)
    masonry(m,390,390,0,1020)
    for z in (30,332,641,978):
        m.box(0,0,z,411,411,39,'base')
    for i in range(4):
        m.angle = i*pi/2
        for z in (476,813):
            window(m,0,-203,z,False)
        if i:
            slit(m,0,-203,178)
        else:
            door(m,0,-200,'wood')
        m.ivy(-133,-215,938,14)
    m.angle = 0
    parapet(m,0,0,1020,428,428)
    for i in range(11):
        m.box(0,0,1078+31*i,362-31*i,362-31*i,35,'tile')
    flag(m,0,0,1390)
    yield m

    m = Model('Keep',1060,973)
    masonry(m,936,836,0,1064,46)
    for z in (49,340,681,1010):
        m.box(0,0,z,954,856,39,'base')
    for face in range(4):
        m.angle = face*pi/2
        y = -428 if face%2==0 else -478
        for x in (-196,0,196):
            for z in (174,512,853):
                if face or x or z>630:
                    window(m,x,y,z,False,z==512)
        if face==0:
            door(m,-64,y,'wood')
            door(m,64,y,'wood')
            m.box(0,y-57,273,379,142,24,'slate',rx=.16)
            m.pennant(0,y-38,625,'teal',16)
        for x in (-292,292):
            m.ivy(x,y-21,953,19)
    m.angle = 0
    parapet(m,0,0,1064,952,864)
    for i in range(-10,11):
        h = (11-abs(i))*32
        m.box(i*35,0,1100+h/2,35,725,h,'cream' if i%4 else 'beam')
    roof(m,0,0,1118,824,790,'tile',.85)
    for x in (-424,424):
        for y in (-373,373):
            turret(m,x,y,145,1260,1610)
    m.box(0,0,1441,258,258,230,'stone')
    parapet(m,0,0,1540,266,266)
    for i in range(9):
        m.box(0,0,1607+30*i,218-23*i,218-23*i,32,'slate')
    flag(m,0,0,1852)
    yield m
