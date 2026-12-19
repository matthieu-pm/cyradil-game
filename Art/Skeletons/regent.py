ivory,bone,joint='fff2d1','e9d4ad','b99a81'
gold,light,brass='f7b640','ffea89','af5a28'
silk,velvet,shadow='893acf','532099','311550'
gem,glow,dark='ce53ff','ff37cf','21132c'
sides=((-1,'L'),(1,'R'))

def jewel(x,y,z,w,h):
    ring=[(x-w,y,z),(x,y,z-h),(x+w,y,z),(x,y,z+h)]
    for i,c in enumerate(('8627ca','51209b',gem,'ffbaff')):
        patch([ring[i],ring[(i+1)%4],(x,y-w*.62,z+1)],c)

def shaft(a,b,r):
    a,b=Vector(a),Vector(b)
    c,e=a.lerp(b,.17),a.lerp(b,.84)
    rod(a,c,r*1.6,r,joint)
    rod(c,e,r,r*.91,bone)
    rod(e,b,r*.91,r*1.5,ivory)

part('Root',(0,0,0))
for s,_ in sides:
    rod((0,-4,77),(11*s,1,80),3,5,bone)
    rod((10*s,1,78),(15*s,2,88),4,7,ivory)
    rod((4*s,-5,76),(12*s,-5,82),2,3,bone)
loft([(82,18,11),(84,19,12),(90,19,12),(92,17,11)],[brass,shadow,gold],12)
rod((0,-11,87),(0,-14,87),8,7,gold,4)
jewel(0,-14.2,87,4,5)
for s,_ in sides:
    for x,y in ((9,-11),(16,-6)):
        box(x*s,y,87,2.7,2.7,3,light)
part('Hips',(0,0,78),'Root')
for s,side in sides:
    shaft((11*s,0,78),(15*s,-5,43),3.1)
    rod((15*s,-5,44),(15*s,-10,42),5.4,4,ivory,5)
    part('Thigh'+side,(11*s,0,78),'Hips')
    shaft((14*s,-5,43),(16*s,1,6),2.65)
    rod((18*s,-4,42),(20*s,1,7),1.6,1.3,joint)
    for z in (10,15):
        rod((17*s,0,z),(17*s,0,z+3),5,5.5,gold)
    part('Calf'+side,(15*s,-5,43),'Thigh'+side)
    loft([(0,5,6,s*17,1),(4,6,7,s*17,1),(9,4,4,s*17,1)],[joint,bone],8)
    for i in range(4):
        x,y=s*(12+4*i),-17+i*1.1
        rod((s*(14+2*i),-2,5),(x,y+4,2.2),1.6,2,bone)
        rod((x,y+5,2.1),(x,y,2.1),2.2,2,ivory)
    part('Foot'+side,(17*s,1,6),'Calf'+side)

rod((0,3,82),(0,3,133),3.5,4,joint)
for z in range(91,132,5):
    rod((0,3,z),(0,3,z+4),4.6,5.3,bone,8)
rod((0,3,129),(0,-4,149),4,5,bone)
for s,_ in sides:
    for i,w in enumerate((14,17,20,21,19)):
        z=103+i*6
        path=[(0,4,z+2),(s*w*.72,7,z+3),(s*w,-1,z),
              (s*w*.79,-10,z-2),(s*(9 if not i else 2),-14,z-5)]
        for a,b,c in zip(path,path[1:],(joint,bone,bone,ivory)):
            rod(a,b,2.36,2.17,c)
    rod((0,-13,127),(23*s,0,133),2.6,3.8,ivory)
    loft([(125,13,12,s*23,2),(130,17,15,s*22,2),(137,14,13,s*20,3),
          (141,8,9,s*16,4)],[shadow,velvet,silk],8)
    rod((12*s,-10,138),(36*s,-5,129),1.9,1.4,gold)
    rod((12*s,-10,138),(28*s,-3,142),2,1.2,light)
    rod((12*s,-10,135),(0,-16,125),1.2,1.2,gold)
    rod((13*s,-10,134),(13*s,-14,134),5,4,gold,8)
    jewel(13*s,-14.2,134,3,3.5)
    patch([(30*s,1,131),(38*s,4,128),(34*s,4,107)],velvet)
    patch([(30*s,1,131),(34*s,4,107),(26*s,8,117)],shadow)
rod((0,-15,125),(0,-18,125),5,4,light,4)
jewel(0,-18.2,125,3,4)
part('Body',(0,0,88),'Hips')

for s,side in sides:
    for i,z in enumerate((22,40,29,53,31,44,19,39)):
        def fold(k,f):
            return (s*(k*4+(9+2*k)*f),11+19*f+4*(k%2),135-f*(135-z))
        a,b=fold(i,0),fold(i+1,0)
        c,e=fold(i,.86),fold(i+1,.86)
        tip=fold(i+.45,1)
        color=(velvet,shadow,silk,velvet)[i%4]
        patch([a,b,e,c],color)
        patch([c,e,tip],color)
        if i in (0,7):
            patch([a,fold(i+.38,0),fold(i+.38,.86),c],brass)
            patch([c,fold(i+.38,.86),tip],gold)
    part('Cape'+side,(s*14,13,135),'Body')

loft([(146,10,9,0,-6),(151,16,13,0,-5),(161,18,15,0,-4),
      (169,16,14,0,-3),(174,10,10,0,-3)],[joint,bone,ivory,bone],12)
loft([(137,7,6,0,-12),(140,10,8,0,-12),(144,11,7,0,-11)],[bone,joint],8)
box(0,-15,145,19,9,7,dark)
for s,_ in sides:
    rod((8*s,-14,141),(14*s,-6,151),2.6,3.6,bone)
    rod((7*s,-18,150),(16*s,-12,153),3.4,4,ivory)
    for i in range(3):
        x,y=s*(1.55+i*3.2),-20+i*.43
        rod((x,y,150),(x,y,145.5-i*.45),1.85,1.28,ivory)
        rod((x,y,140),(x,y,143.5+i*.3),1.75,1.25,bone)
    def orbit(size,depth):
        return [(s*(8+u*size),-20+.38*u*size+depth,156+v*size)
                for u,v in ((-6,1),(-4,-4),(2,-5),(7,-2),(7,6),(2,5))[::s]]
    bridge(orbit(1.15,.7),orbit(1,-.4),joint)
    poly(orbit(1,-.4),dark)
    rod((1*s,-22,159),(16*s,-15,165),2.6,3.3,ivory,5)
    rod((5*s,-22,155),(11*s,-19.8,157),2.1,2.4,glow,6)
    box(7*s,-23,156,2,1.5,3.4,'ffe3ff')
    patch([(0,-22.6,155),(3*s,-22,149),(0,-22.6,150)],dark)
loft([(164,18,16,0,-4),(166,20,18,0,-4),(171,20,18,0,-4),
      (173,21,19,0,-4)],[brass,gold,light],16)
for i in range(8):
    def crown(a,r,z):
        return (r*math.sin(a),-4-(r-2)*math.cos(a),z)
    a=math.tau*i/8
    l,r=crown(a-.4,20,171),crown(a+.4,20,171)
    tip=crown(a,24,192 if i%2==0 else 184)
    mid=crown(a,22,175)
    patch([l,mid,tip],light)
    patch([mid,r,tip],gold)
    patch([l,r,mid],brass)
    rod(crown(a,19,169),crown(a,21,169),3,2.5,gem,4)
rod((0,-21,171),(0,-25,171),7,6,brass,4)
jewel(0,-25.1,171,4,7)
part('Head',(0,-3,141),'Body')

for s,side in sides:
    shaft((24*s,0,131),(34*s,2,100),3.2)
    part('Arm'+side,(24*s,0,131),'Body')
    shaft((33*s,2,100),(38*s,-24,87),2.6)
    rod((36*s,2,101),(42*s,-24,88),1.6,1.3,ivory)
    for y in (-15,-21):
        z=101+y*.52
        rod((39*s,y,z),(39*s,y-3,z-1.6),5.4,5,gold,8)
    box(40*s,-27,86,8,7,10,bone)
    for i in range(4):
        z=90-i*3
        a=(43*s,-29,z)
        b=((43+i if s<0 else 42)*s,-36,z+1-i)
        c=((40+i if s<0 else 37)*s,-39 if s<0 else -35,z-i)
        rod(a,b,1.68,1.4,ivory)
        rod(b,c,1.46,1.25,bone)
        if s<0:
            rod(c,(c[0]+2,-38,c[2]-5),1.4,.2,ivory)
    rod((37*s,-27,90),(33*s,-34,89),2.2,1.6,ivory)
    part('Wrist'+side,(34*s,2,100),'Arm'+side)

def blade(x,z,d=0):
    return (40+x*.94+z*.342,-32+d,86+z*.94-x*.342)

rod(blade(0,-17),blade(0,14),2.6,2.8,shadow,8)
for z in (-15,-10,8,11):
    rod(blade(0,z),blade(0,z+2),3.1,3.2,gold)
rod(blade(0,-18),blade(0,-14),3,5,gold,6)
rod(blade(0,-23),blade(0,-18),.2,3,gem,6)
for s,_ in sides:
    rod(blade(0,14),blade(s*14,13),4.4,2.7,brass,5)
    rod(blade(0,15,-2),blade(s*14,14,-2),2.8,1.8,light,5)
    rod(blade(s*13,13),blade(s*20,24),3.4,.2,gold,5)
    rod(blade(s*8,15),blade(s*12,31),2.8,.15,gold,5)
for d in (-1,1):
    for s,edge in ((-1,[(-9,16),(-9,38),(-6,41),(-9,43),(-9,75),(-3,61),(0,66)]),
                   (1,[(9,16),(9,46),(7,50),(9,51),(9,56),(5,53),(0,66)])):
        hub=blade(0,32,d*3)
        for a,b in zip(edge,edge[1:]):
            patch([hub,blade(*a),blade(*b)],'e1eaff' if s<0 else '7884aa')
        patch([hub,blade(0,16,d*3),blade(*edge[0])],'b1c2dd')
        patch([blade(0,18,d*3.4),blade(4*s,21,d*2.6),blade(0,45,d*3.4)],brass)
rod(blade(0,16,-5),blade(0,16,5),7,7,gold,4)
jewel(45.5,-37.2,101,4.6,6)
part('Sword',(40,-32,86),'WristR')

def pose(clip,t):
    wave=math.sin(math.tau*t)
    b=wave if clip=='idle' else 0
    w=wave if clip=='walk' else 0
    def ease(a,b):
        u=max(0,min(1,(t-a)/(b-a)))
        return u*u*(3-2*u)
    def pulse(a,b,c):
        return ease(a,b)-ease(b,c) if clip=='attack' else 0
    coil=pulse(0,.35,.56)
    cut=pulse(.35,.56,1)
    lift=pulse(.03,.32,.94)
    flare=pulse(.41,.65,1)
    h=ease(0,.18)-ease(.18,1) if clip=='hit' else 0
    d=ease(.08,.75) if clip=='death' else 0
    p={'Hips':(-89*d,2*w,0,2*w,-9*cut+11*d,1.2*b-4*coil-63*d),
       'Body':(-2*b+6*coil+5*cut-17*h,3*coil-5*cut,7*w-43*coil+49*cut-16*h),
       'Head':(-4*b-9*h+6*coil,5*b+9*h+9*d,-5*w+34*coil-35*cut+5*b),
       'ArmR':(14*w-35*lift-11*cut-16*h+9*d,-10*cut-28*d,-15*coil),
       'WristR':(-4*b-12*coil+57*d,0,-12*coil),
       'Sword':(6*b-9*w+112*lift+15*cut-66*d,12*cut-17*coil,-74*coil+17*cut),
       'ArmL':(-19*w-21*coil+24*cut-21*h+8*d,16*coil+20*cut+25*d,0),
       'WristL':(6*b-7*coil+53*d,0,14*cut)}
    for s,side in sides:
        k=max(0,s*math.cos(math.tau*t)) if clip=='walk' else 0
        p['Thigh'+side]=(-24*s*w-15*k+4*d,0,0)
        p['Calf'+side]=(34*k,0,0)
        p['Foot'+side]=(24*s*w-19*k,0,0)
        p['Cape'+side]=(3*b*s+7*w*s+9*abs(w)+13*coil+30*flare+10*h-12*d,
                        -s*(4*abs(w)+12*flare),-17*cut+12*coil)
    return p
