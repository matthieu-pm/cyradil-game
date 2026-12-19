from math import cos, sin, tau

from model import beam, box, bridge, finish, group, poly, rectangle, rotate, solid, verts


ivory = ('f7f5f2', 'e4e6ed', 'fffefa')
indigo = ('1a2864', '14204d', '21316e')
ink = ('112234', '0e1724', '162a3d')
wine, black = '481a16', '0e1821'


def jacket(pieces, name, fabric, body):
    base, fold, light = fabric
    w = 36-2*body
    low = rectangle(0,0,100,w-3,24,4)
    chest = rectangle(0,0,128,w,26,4)
    shoulder = rectangle(0,0,144,w,24,4)
    neck = rectangle(0,0,144,16,16,3)
    solid(low,chest,base)
    bridge(chest,shoulder,base)
    bridge(shoulder,neck,base)
    bridge(neck,rectangle(0,0,128,14,16,3),fold)
    for i in range(10):
        x,z = 8.5-i*2.35, 142.5-i*3.35
        right = w/2-4
        box((x+right)/2,-12.7,z,right-x,2,3.35,base)
        box(x-.8,-13.1,z,2.4,1.3,3.35,ivory[1] if i<4 else fold)
    for i in range(4):
        box(-8+i*2,-12.05,142.5-i*3.35,3.6,2.2,3.35,ivory[1])
    for s in (-1,1):
        box(8*s,-2,144.5,4,19,3,ivory[0])
    box(0,8,144.5,19,4,3,light)
    box(0,-12.8,109,w-10,2,8,base)
    finish(pieces,f'{name}Tunic{body}')


def sleeves(pieces, name, fabric):
    base, fold, light = fabric
    shoulder = rectangle(1,0,2,12,16,2)
    elbow = rectangle(5,-2,-31,17,20,2)
    solid(elbow,shoulder,base)
    for i in range(3):
        start = len(verts)
        box(6-i*.6,-6.8+i*5,-14,4,4,29,light if i==0 else base)
        rotate(start,-7-i*2,'Y',(2,0,0))
    finish(pieces,name+'Sleeve')
    top = rectangle(0,0,2,17.4,20.4,2)
    bottom = rectangle(5,-4,-12,20,23,1.6)
    solid(bottom,top,base)
    cuff = rectangle(6.6,-6,-19,20,23,1.6)
    opening = rectangle(6.6,-6,-19,13,15,1.6)
    bridge(cuff,bottom,ivory[1])
    bridge(opening,cuff,ivory[1])
    bridge(rectangle(5,-4,-12,12,14,1.6),opening,fold)
    finish(pieces,name+'Cuff')


def sash(pieces, name, tint, body):
    width = 39-2*body
    solid(rectangle(0,0,96,width,31,5),rectangle(0,0,106,width,31,5),tint)
    for i in range(5):
        box(-11+5.5*i,-15.7,100,5,2,8-(i%3),tint)
    box(5,-17,102,7,3,6,tint)
    box(0,16,101,12,6,8,tint)
    finish(pieces,f'{name}Obi{body}')


def hakama(pieces, name, fabric, side):
    base, fold, light = fabric
    n = 20
    def point(a, radius, z):
        return radius*sin(a), -radius*.83*cos(a), z
    for i in range(10):
        a = (i+.5+side*10)*tau/n
        def pleat(z, r, depth):
            profile = [(-.5,r-depth), (.5,r-depth), (.5,r-.8),
                       (.31,r+depth*.51), (-.34,r+depth*.51), (-.5,r-.8)]
            return [point(a+offset*tau/n,rad,z) for offset,rad in profile]
        hem = pleat(11+(i%3)*.75,37,5.8)
        waist = pleat(100,18,3.3)
        poly(hem,fold)
        poly(waist[::-1],fold)
        for j in range(6):
            tint = (light if i%4==0 else base) if j==4 else fold
            poly([hem[j],hem[j-1],waist[j-1],waist[j]],tint)
    finish(pieces,name+'Panel'+str(1-side),(0,-10,104))


def sandals(pieces):
    sole = '42251a'
    box(1,-4,-9.6,11.4,22,2.8,sole)
    box(1,-4,-7.7,10.5,21,1,'d49c57')
    box(1,-4,-4.7,10,20,5,'ffe4b2')
    box(1,0,-1,9,10,7,'fae1b5')
    for s in (-1,1):
        start = len(verts)
        box(1+s*2.5,-8,-1.7,2,8,2,sole)
        rotate(start,-s*44,'Z',(1+s*2.5,-8,0))
    box(1,-11,-4,2,2,6,sole)
    finish(pieces,'Zori')
    beam(0,0,-42,0,8,9,'fae1b5')
    finish(pieces,'Tabi')


def build():
    for name,fabric in [('Snow',ivory),('Indigo',indigo)]:
        pieces = group(name+' kosode')
        for body in range(2):
            jacket(pieces,name,fabric,body)
        sleeves(pieces,name,fabric)
    for name,fabric,tint in [('Snow',ivory,wine),('Ink',ink,black)]:
        pieces = group(name+' hakama')
        for i in range(2):
            sash(pieces,name,tint,i)
            hakama(pieces,name,fabric,i)
    sandals(group('Footwear'))
