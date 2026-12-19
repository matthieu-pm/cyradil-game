skin, sun, shade = 'b6c843', 'd4e461', '749439'
bone, tooth, bark = 'e2b87f', 'fff3cc', '552b21'
black, fire, ember = '311f2b', 'ff7321', 'bc3720'
leaves = ['235846','378347','4d9d4b','1d6452']

part('Root',(0,0,0))
loft([(31,15,12),(40,16,12),(47,11,9)],['352732',bark],8)
part('Hips',(0,0,41),'Root')
for s,side in ((-1,'L'),(1,'R')):
    rod((9*s,0,39),(19*s,-10,23),7,5,skin)
    rod((16*s,-7,28),(18*s,-9,25),6.2,6,bark)
    part('Thigh'+side,(9*s,0,39),'Hips')
    rod((19*s,-10,24),(16*s,2,6),5.5,3.8,shade)
    rod((17*s,-3,14),(16*s,1,7),5.5,5,'954a2b')
    for y,z in ((-3,14),(0,9)):
        rod((17*s,y,z),(17*s,y+1,z-2),5.7,5.7,bone)
    part('Calf'+side,(19*s,-10,23),'Thigh'+side)
    loft([(0,7,10,17*s,-3),(4,7,10,17*s,-3),(8,4,5,16*s,1)],[shade,skin],8)
    for i in (-1,0,1):
        x=(17+i*4)*s
        rod((x,-8,3),(x,-14,2.4),2.8,2.2,sun)
        rod((x,-14,2.4),(x,-17,1),2,.15,bone)

    part('Foot'+side,(16*s,2,6),'Calf'+side)
for i in range(13):
    a=math.tau*i/13
    def leaf(r,z,offset=0):
        return r*math.sin(a+offset),-.83*r*math.cos(a+offset),z
    top=leaf(13,45)
    left,right=leaf(21,35,-.32),leaf(21,35,.32)
    mid=leaf(23,34)
    tip=leaf(24,22+i%4*2,.09)
    patch([top,left,mid],leaves[i%3])
    patch([top,mid,right],leaves[i%3+1])
    patch([mid,left,tip],leaves[i%3])
    patch([mid,tip,right],leaves[i%3+1])
loft([(40,17,14),(44,16,13),(46,15,12)],[bark,'bd7238'],12)
box(0,-14,43,6,3,7,bone)
box(0,-16,43,3,2,4,black)

part('Kilt',(0,0,44),'Hips')
loft([(42,11,9),(53,10,9,0,-1),(65,19,13,0,-4),
      (71,19,12,0,-5),(77,9,9,0,-7)],[shade,skin,skin,sun],10)
for s in (-1,1):
    rod((s*14,-8,74),(0,-18,59),1.6,1.3,bark)
    for j in range(3):
        x,y,z=s*(2+4*j),-18+2.6*j,61+4*j
        rod((x,y,z),(x+s,-18+2*j,z-9+j),2.4,.15,tooth,5)

part('Body',(0,0,44),'Hips')
loft([(67,9,9,0,-17),(75,17,14,0,-15),(87,21,17,0,-14),
      (97,17,15,0,-13),(103,9,10,0,-11)], [shade,skin,skin,sun],10)
part('Head',(0,-9,76),'Body')
for s,side in ((-1,'L'),(1,'R')):
    rod((15*s,-11,84),(40*s,-6,104),8.5,.1,skin,5)
    patch([(17*s,-20,87),(37*s,-7,102),(23*s,-17,85)],'ce6a32')
    rod((24*s,-12,84),(24*s,-12,79),1.2,1.2,bark)
    rod((24*s,-12,79),(25*s,-13,71),2.3,.15,tooth,5)

    part('Ear'+side,(16*s,-11,84),'Head')
for s in (-1,1):
    rod((4*s,-30,84),(14*s,-26,87),6,7,black,7)
    rod((5*s,-31,84),(13*s,-28,87),5,5.6,'ffeb99',7)
    box(8*s,-36,85,3,2,7,'ac3720')
    box(8*s,-37,85,1.6,1,5,black)
    box(7*s,-38,87,1.4,1,1.4,tooth)
    rod((1*s,-33,88),(19*s,-26,96),3.7,3.4,shade,5)
    rod((2*s,-34,90),(20*s,-26,98),2.1,2.6,sun,5)
    rod((11*s,-28,78),(19*s,-20,82),3,3,sun,5)
    for j in (0,1):
        rod(((12+j*3)*s,-30+j*2,81+j),((11+j*3)*s,-29+j*2,76+j),1.4,.2,ember,4)
    rod((0,-31,72),(14*s,-27,76),3.6,1,black)
    for i in range(3):
        x,y,z=(2+4*i)*s,-34+i*2,74+i
        rod((x,y,z),(x,y,z-4+i*.5),1.7,.1,tooth,4)
    rod((7*s,-32,69),(9*s,-32,75),1.8,.1,tooth)
loft([(66,6,5,0,-25),(69,11,7,0,-26),(71,9,6,0,-26)],[shade,skin],8)
loft([(76,3,3,0,-39),(81,6,6,0,-34),(91,2,3,0,-29)],[shade,sun],6)

part('Mask',(0,-21,84),'Head')
for i,(y,z,dy,dz) in enumerate([(-23,96,-11,15),(-20,99,-3,22),(-14,101,5,23),
                                (-7,101,11,20),(0,97,14,17),(2,91,17,9),(2,85,14,3)]):
    x=2*(-1)**i
    rod((0,y,z-3),(x,y+dy*.43,z+dz*.43),6,4.7,ember if i%2 else 'ed5015',5)
    rod((x,y+dy*.43,z+dz*.43),(x*2,y+dy,z+dz),5,.1,fire if i%2 else 'ff9e1d',5)

part('Crest',(0,-10,100),'Head')
for s,side in ((-1,'L'),(1,'R')):
    rod((15*s,-5,69),(27*s,1,49),6.5,4,skin)
    rod((17*s,-4,66),(20*s,-3,61),7,6,leaves[0])
    rod((18*s,-4,65),(19*s,-4,63),7.3,7,bone)
    part('Arm'+side,(17*s,-5,68),'Body')
    rod((27*s,1,49),(34*s,-21,42),5,4,sun)
    rod((30*s,-8,46),(34*s,-21,42),6,5,bark)
    for i in range(3):
        rod(((31+i)*s,-11-i*4,45-i),((32+i)*s,-13-i*4,44-i),6,6,'c27c41')
    box(35*s,-25,41,10,10,11,skin)
    for i in (-1,0,1):
        x,z=(36+i)*s,41+i*3.6
        rod((x+3*s,-27,z),(x-3*s,-33,z),2,1.8,sun)
        if s<0:
            rod((x-3*s,-33,z),(x-1*s,-36,z-2),1.8,.1,tooth)
    rod((31*s,-25,45),(31*s,-32,42),3,2,sun)

    part('Wrist'+side,(27*s,1,49),'Arm'+side)
path=[(31,-26,26),(40,-31,58),(51,-29,70),(48,-35,85),(58,-39,99)]
for a,b,r,q in zip(path,path[1:],(2.5,3,5,6),(3.5,5,6,4)):
    rod(a,b,r,q,'794026' if r<5 else bark,7)
for a,b in [((45,-30,64),(53,-29,60)),((50,-31,75),(63,-29,83)),
            ((49,-35,84),(38,-38,94)),((53,-37,91),(50,-42,104)),
            ((55,-38,95),(67,-39,98)),((50,-34,80),(50,-46,85))]:
    mid=Vector(a).lerp(Vector(b),.65)
    rod(a,mid,4,2.2,'8f542d')
    rod(mid,b,2.3,.1,bone)
for i in range(3):
    rod((38+i,-30,51+i*3),(39+i,-30,53+i*3),4,4,leaves[2])
rod((58,-39,99),(63,-41,104),4,.1,'e8a653')

part('Branch',(35,-28,41),'WristR')
def pose(clip,t):
    wave=math.sin(math.tau*t)
    b=wave if clip=='idle' else 0
    w=wave if clip=='walk' else 0
    def ease(a,b):
        u=max(0,min(1,(t-a)/(b-a)))
        return u*u*(3-2*u)
    def strike(a,b,c):
        return ease(a,b)-ease(b,c) if clip=='attack' else 0
    pull=strike(0,.29,.49)
    slash=strike(.29,.54,.96)
    snap=strike(.38,.51,.81)
    h=ease(0,.16)-ease(.16,1) if clip=='hit' else 0
    d=ease(.07,.7) if clip=='death' else 0
    p={'Hips':(-89*d,4*w,0,2*w,-11*slash+7*d,2*b+4*w*w-4*pull-3*slash-25*d),
       'Body':(4*b-9*pull+13*slash-19*h,7*pull-6*slash,9*w+39*pull-33*slash-17*h),
       'Kilt':(7*w-8*slash,0,-6*w),
       'Head':(-4*b+8*pull-8*slash-14*h,7*b+12*h,-6*w-26*pull+21*slash+9*b),
       'Crest':(9*b+12*w-19*snap+13*h,0,0),
       'ArmR':(24*w-48*pull-49*slash-21*h+12*d,-16*pull,-10*pull-18*slash),
       'WristR':(-9*b-27*pull+26*slash+80*d,0,-12*slash),
       'Branch':(13*b-16*w+32*pull+90*slash+10*snap+72*d,15*pull-17*slash,0),
       'ArmL':(-31*w-54*pull+29*slash-38*h+12*d,18*pull,0),
       'WristL':(-10*b-19*pull+80*d,0,11*slash)}
    for side,s in (('L',-1),('R',1)):
        k=max(0,s*math.cos(math.tau*t)) if clip=='walk' else 0
        p['Ear'+side]=(0,s*(6*b+10*w+20*h-9*pull+14*snap),0)
        p['Thigh'+side]=(-33*w*s-16*k+13*d,0,0)
        p['Calf'+side]=(43*k,0,0)
        p['Foot'+side]=(33*w*s-27*k,0,0)
    return p
