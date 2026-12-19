from random import Random

from model import beam, box, finish, group, loft, poly, rotate, solid, verts

wood, band, end = '40251b', '704a3b', '311b13'
bamboo, ochre, straw = 'f7d488', 'dca956', 'eab968'
steel, edge, iron = 'c5c9d9', 'f0f3ff', '68737f'
paper, shade = 'f6f5f2', 'dfe2ea'


def dummies():
    posts = group('Training')
    loft([(z, 12.6, 12.6) for z in (0, 15, 31, 148, 165, 175)],
         [wood, band, wood, band, wood], 8)
    for angle, z, length in [(-35,124,39), (65,112,43), (-87,95,42),
                              (93,95,42), (10,37,35)]:
        start = len(verts)
        for a,b,color in [(9,length-14,wood), (length-14,length-8,band),
                          (length-8,length,wood)]:
            box(0, -(a+b)/2, z, 7, b-a, 7, color)
        rotate(start, angle)
    finish(posts, 'WoodenDummy')

    for a,b,color in [(0,15,wood),(15,30,band),(30,155,wood),
                      (155,165,band),(165,175,wood)]:
        beam(0,0,a,b,18,18,color)
    rng = Random(23)
    for bottom, top, size, ties in [(64,118,36,[73,102]), (131,161,33,[142])]:
        beam(0,0,bottom,top,size-3,size-3,straw)
        for angle in range(0,360,90):
            start = len(verts)
            for i in range(-5,6):
                x = i*(size-4)/11
                y = -size/2+rng.uniform(-.6,.6)
                lo, hi = bottom-rng.uniform(0,3), top+rng.uniform(0,2)
                beam(x,y,lo,hi,(size-4)/11+.1,4,rng.choice([straw,bamboo,bamboo]))
                z = rng.uniform(lo+4,hi-4)
                box(x,y-2,z,2.4,.4,rng.uniform(3,9),rng.choice([straw,ochre]))
            for z in ties:
                box(0,-size/2-2,z,size+4,3,3.3,band)
            rotate(start,angle)
    box(0,0,108,124,7,7,wood)
    for s in (-1,1):
        for i in range(4):
            start = len(verts)
            box(s*40,0,113,20,11,3.7,bamboo)
            box(s*42,1,115,7,4,.65,straw)
            box(s*52,0,113,3,11,3.8,band)
            box(s*55,0,113,3.1,11,4.2,bamboo)
            rotate(start,90*i,'X',(0,0,108))
    finish(posts, 'StrawDummy')


def swords(weapons):
    for name, grip, cap in [('Ash', wood, end), ('Bamboo', bamboo, straw)]:
        beam(0,0,-24,-21,6,4.8,cap)
        beam(0,0,-21,20,6,4.8,grip)
        beam(0,0,20,22.5,6.1,5,iron)
        profile = [(-3,0,120), (0,-1.7,118), (3,0,116), (0,1.7,118)]
        bottom = [(x,y,22.5) for x,y,z in profile]
        poly(bottom[::-1], iron)
        for i, tint in enumerate(('afb4c9', steel, 'bfc3d6', steel)):
            poly([bottom[i-1], bottom[i], profile[i], profile[i-1]], tint)
        for i in (1,3):
            poly([profile[i-1],profile[i],profile[(i+1)%4]],steel)
        finish(weapons, name+'Sword')
        beam(0,0,22.5,120,6.5,5.3,grip)
        beam(0,0,120,123,6.5,5.3,cap)
        finish(weapons, name+'Scabbard')


def fan(weapons):
    for i, half in enumerate([9,9,8,7,6,4,2]):
        for x in range(-half,half+1):
            tint = shade if abs(x) in (i, i+1, 2*i+2) else paper
            box(3*x,0,3.7*i+3.3,3,2,3.7,tint)
    for s in (-1,1):
        box(0,1.3*s,1,59,1.5,3,bamboo)
        box(s*3,0,-1,3,3,4,straw)
    box(0,0,1,3,5,3,ochre)
    finish(weapons,'Fan')


def archery(weapons):
    for s in (-1,1):
        for i, y in enumerate([0,0,1,1,2,3,4,5,7,9,11,13,16,19,22,25,28,30,32]):
            z = s*(i*3+1.5)
            box(0,y,z,4.5 if i<14 else 3.6,7 if i<11 else 5,3,
                bamboo if i%4 else 'edc16e')
        box(0,33,s*57,4.8,5.1,3,'b3bcca')
        box(0,34,s*60,3,4,3,bamboo)
        box(0,32,s*63,3,3,3,straw)
    box(0,34,0,2,2.6,112,paper)
    finish(weapons,'Bow')

    beam(0,0,0,83,3,3,bamboo)
    for i, width in enumerate([8,6,4,2]):
        beam(0,0,83+2*i,85+2*i,width,3,iron if i<2 else '98a7af')
    for s in (-1,1):
        for i in range(4):
            box(s*(2+i*.9),0,11-i,1,2,16-i*2,paper if s>0 else shade)
    rotate(0,-90,'X')
    finish(weapons,'Arrow')


def tools(weapons):
    beam(0,0,-17,13,6.4,5,bamboo)
    beam(0,0,-20,-17,6.4,5,iron)
    beam(0,0,-22,-20,3.5,3,'a0afba')
    beam(0,0,13,37,3.5,3.5,'adb8c2')
    outline = [(-25,30), (-1.75,30), (-1.75,37), (-16,37), (-25,33)]
    front = [(x,-1.7 if h!=30 else -.5,h) for x,h in outline]
    back = [(x,-y,h) for x,y,h in front]
    solid(back,front,'d2dcde',iron)
    finish(weapons,'Kama')

    beam(0,0,-15,11,6,4.5,bamboo)
    beam(0,0,-18,-15,6,4.5,'9ba6b7')
    beam(0,0,11,61,4,3.5,steel)
    box(0,0,16,16,3.8,4,steel)
    for s in (-1,1):
        beam(s*9,0,17,28,3.3,3.6,steel)
        box(s*8,0,17,3.5,3.6,3.5,steel)
    finish(weapons,'Sai')


def poles(weapons):
    beam(0,0,-85,63,6,6,band)
    beam(0,0,61,68,11,10,iron)
    beam(0,0,68,93,4,6,iron)
    for s in (-1,1):
        for i in range(6):
            box(s*(6+i*2.7),0,67+3*i,5.5,4,4,iron if i<2 else 'cddcde')
    for i,width in enumerate([12,14,14,10,6,2]):
        z = 90+4*i
        box(0,0,z,width,4,4,'cfdee4')
        if i<4:
            box(0,0,z,4,6.2,4,iron)
    finish(weapons,'JumonjiYari')

    beam(0,0,-77,36,6,6,wood)
    beam(0,0,36,58,6,6,band)
    beam(0,0,58,62,11,9,wood)
    beam(0,0,62,65,6,6,end)
    for i,(left,right) in enumerate([(-4,4),(-4,4),(-7,4),(-7,4),(-10,4),
                                     (-10,4),(-10,4),(-10,4),(-10,4),(-10,4),
                                     (-13,4),(-13,4),(-10,4),(-10,4),(-13,4),
                                     (-13,4),(-13,1),(-16,1),(-16,-2),(-19,-5)]):
        z = 66.5+i*3
        box(left+1.5,0,z,3,4.2,3,'596473')
        box((left+right+3)/2,0,z,right-left-3,4,3,'808d92')
        box(right+1.5,0,z,3,2,3,'c1d0d5')
    finish(weapons,'Naginata')


def build():
    dummies()
    weapons = group('Equipment')
    swords(weapons)
    fan(weapons)
    archery(weapons)
    tools(weapons)
    poles(weapons)
