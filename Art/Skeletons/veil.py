ivory,bone,joint='fff4d6','e7d6b3','ae9077'
ink,deep,sea,fold,edge='0c1425','103044','105065','147783','46cec1'
brass,gold,ice='996037','ffce72','48ffff'
sides=((-1,'L'),(1,'R'))

def shaft(a,b,r):
    a,b=Vector(a),Vector(b)
    c,d=a.lerp(b,.16),a.lerp(b,.84)
    rod(a,c,r*1.52,r,joint)
    rod(c,d,r,r*.87,bone)
    rod(d,b,r*.9,r*1.42,ivory)

part('Root',(0,0,0))
loft([(71,6,5),(76,12,8),(82,14,9)],[joint,bone])
for s,_ in sides:
    rod((7*s,1,73),(13*s,0,82),3,5,ivory)
    rod((4*s,-5,72),(10*s,-6,77),1.8,2,bone)
loft([(79,15,10),(81,16,11),(86,15,10),(87,14,10)],[fold,deep,brass])
rod((0,-11,83),(0,-13,83),5,4,gold,4)
rod((0,-13,83),(0,-14,83),3,2,sea,4)
part('Hips',(0,0,78),'Root')
for s,side in sides:
    knee=(15*s,-9-4*s,42)
    ankle=(19*s,2-8*s,6)
    shaft((10*s,0,77),knee,2.7)
    rod(knee,(15*s,-13-4*s,42),4.6,3.8,ivory)
    part('Thigh'+side,(10*s,0,77),'Hips')
    shaft(knee,ankle,2.4)
    rod((18*s,-8-4*s,41),(22*s,2-8*s,7),1.35,1.1,joint)
    for i in range(3):
        a,b=Vector(ankle),Vector(knee)
        rod(a.lerp(b,.09+i*.07),a.lerp(b,.16+i*.07),4,4,[brass,deep,fold][i])
    part('Calf'+side,knee,'Thigh'+side)
    x,y,z=ankle
    loft([(0,5,5,x,y),(4,5,6,x,y),(8,4,4,x,y)],[joint,bone],8)
    for i in range(4):
        toe=x+(i*3.3-2)*s
        rod((x+s*(i-1),y,5),(toe,y-11+i,2),1.4,1.95,bone)
        rod((toe,y-11+i,2),(toe+s,y-16+i,2),2,1.7,ivory)
    part('Foot'+side,ankle,'Calf'+side)

rod((0,3,83),(0,2,132),3.1,3.4,joint)
for i in range(9):
    z=88+i*4.4
    rod((0,3,z),(0,3,z+3.4),4,4.7,bone,7)
for s,_ in sides:
    for i,r in enumerate((12,15,17,17)):
        z=98+i*5.8
        arc=[(0,4,z+3),(s*r*.7,7,z+3),(r*s,-1,z),
             (.77*r*s,-10,z-1),((8 if not i else 1)*s,-13,z-4)]
        for a,b,c in zip(arc,arc[1:],(joint,bone,bone,ivory)):
            rod(a,b,2.15,1.86,c)
    rod((0,-12,117),(18*s,-2,121),2.6,3.1,ivory)
rod((0,-13,99),(0,-12,117),1.7,3.8,bone)
loft([(114,8,7,0,-6),(120,24,16),(124,25,17),(131,15,13)],
     [deep,sea,fold],12)
for s,_ in sides:
    rod((21*s,-6,124),(-3*s,-17,118+s*2),4,3.6,sea if s<0 else fold)
    rod((20*s,-8,122),(0,-18,115+s*2),1,1,edge)
rod((-8,-17,120),(-8,-20,120),5.4,4,gold,6)
rod((-8,-20,120),(-8,-22,120),3.4,2,ice,6)
part('Body',(0,0,83),'Hips')

for s,side in sides:
    def strip(x,y,z,w):
        return [(x-w,y,z),(x,y-3,z+2),(x+w,y+1,z)]
    start=strip(10*s,10,126,10)
    mid=strip(17*s-6,19,94,10)
    end=strip(24*s-14,26,70+6*s,9)
    for j in range(2):
        patch([start[j],start[j+1],mid[j+1]],sea)
        patch([start[j],mid[j+1],mid[j]],deep if j else fold)
    part('Cape'+side,(10*s,10,126),'Body')
    for j in range(2):
        patch([mid[j],mid[j+1],end[j+1]],sea)
        patch([mid[j],end[j+1],end[j]],deep if j else fold)
        tip=(end[j][0]-11,32,40+j*12+7*s)
        patch([end[j],end[j+1],tip],sea if j else fold)
    rod(mid[0],end[0],.85,.85,edge)
    rod(end[0],(end[0][0]-11,32,40+7*s),.85,.08,edge)
    part('Hem'+side,(mid[1][0],19,94),'Cape'+side)

outline=[(0,121),(13,124),(19,134),(19,149),(13,159),(0,165),
         (-13,159),(-19,149),(-19,134),(-13,124)]
def hood(y,scale,z):
    return [(x*scale,y-(5 if i==5 else 0),z+(h-144)*scale)
            for i,(x,h) in enumerate(outline)]
inner=hood(-19,.89,143)
rim=hood(-21,1,144)
outer=hood(-19,1.05,144)
back=hood(1,1.09,144)
for a,b,c in [(inner,rim,deep),(rim,outer,edge),(outer,back,fold),
              (back,hood(14,.79,144),sea),(hood(14,.79,144),hood(21,.12,137),deep)]:
    bridge(b,a,c)
patch(hood(21,.12,137),deep)
patch(inner,ink)
loft([(132,9,7,0,-20),(139,14,10,0,-20),(149,14,11,0,-19),
      (155,10,8,0,-18),(158,4,4,0,-16)],[joint,bone,ivory,bone],10)
box(0,-25,132,16,7,7,ink)
loft([(126,6,5,0,-22),(129,10,7,0,-22),(131,9,7,0,-22)],[joint,bone],8)
for s,_ in sides:
    rod((3*s,-29,142),(10*s,-27,144),4.7,5.1,ink,8)
    rod((6*s,-34,142),(7*s,-34,144),2.15,1.85,ice,7)
    rod((6*s,-36,142),(6.6*s,-36,144),.9,.8,'edffff')
    rod((1*s,-31,145),(13*s,-26,151),2.4,2.1,ivory)
    rod((8*s,-28,137),(13*s,-24,139),2,2.5,ivory)
    rod((.5*s,-31,141),(2*s,-31,137),.5,1.55,ink,5)
    for j in range(3):
        x,y=s*(1.55+j*3),-29+j*.6
        rod((x,y,136),(x,y,132+j*.4),1.63,1.32,ivory,5)
        rod((x,y,129),(x,y,131+j*.4),1.48,1.22,bone,5)
part('Head',(0,-4,128),'Body')

for s,side in sides:
    shoulder=(18*s,-2,121)
    elbow=(29*s,-1 if s>0 else 6,96)
    hand=(39,-25,106) if s>0 else (-47,1,110)
    shaft(shoulder,elbow,2.45)
    part('Arm'+side,shoulder,'Body')
    for i in (-1,1):
        shaft(Vector(elbow)+Vector((i*1.6,0,i)),Vector(hand)+Vector((i,0,i*1.4)),1.44)
    a,b=Vector(elbow),Vector(hand)
    for j,c in enumerate((brass,sea,deep,gold)):
        rod(a.lerp(b,.51+j*.09),a.lerp(b,.6+j*.09),5.1-j*.28,4.8-j*.28,c,8)
    x,y,z=hand
    box(x,y,z,6,6,8,bone)
    for j in range(4):
        h=z-4+j*2.35
        tip=(x+5*s,y-4,h)
        rod((x,y-2,h),tip,1.35,1.15,ivory)
        rod(tip,(x+(1 if s>0 else 8)*s,y-6,h+1),1.1,.9,bone)
    rod((x-2*s,y,z+3),(x-2*s,y-6,z+1),1.7,1.2,ivory)
    part('Wrist'+side,elbow,'Arm'+side)

grip=Vector((40,-28,106))
axis=Vector((.44,-.38,.81)).normalized()
cross=Vector((axis.z,0,-axis.x)).normalized()
normal=cross.cross(axis)
def blade(h,x=0,y=0):
    return grip+axis*h+cross*x+normal*y
for a,b,r,q,c in [(-12,-9,2,3.6,gold),(-9,-7,3.6,2,brass),(-7,7,1.8,1.8,ink),
                   (6,8,10,10,gold),(8,11,10,7,brass),(11,13,7,4,gold),(13,16,4,4,deep)]:
    rod(blade(a),blade(b),r,q,c,10)
for s in (-1,1):
    rod(blade(7),blade(7,14*s),1.45,1.15,gold)
    rod(blade(7,14*s),blade(7+s*4,15*s),1.15,1.85,gold)
for a,b in zip([(-9,0),(-6,7),(0,10)],[(-6,7),(0,10),(7,9)]):
    rod(blade(*a),blade(*b),1.2,1.25,gold)
for s in (-1,1):
    ridge=blade(36,0,s)
    for x,c in [(-1,'8ea8be'),(1,'e8fbff')]:
        p=blade(15,5*x)
        q=blade(51 if x<0 else 44,4.7*x)
        patch([blade(15,0,s),p,q],c)
        patch([blade(15,0,s),q,ridge],c)
        patch([ridge,q,blade(36)],'e5fcff')
    patch([blade(15,0,1.05*s),blade(15,-1.2,1.05*s),blade(31,0,1.05*s)],sea)
part('Sword',grip,'WristR')

def pose(clip,t):
    wave=math.sin(math.tau*t)
    b=wave if clip=='idle' else 0
    w=wave if clip=='walk' else 0
    def ease(a,b):
        u=max(0,min(1,(t-a)/(b-a)))
        return u*u*(3-2*u)
    def attack(a,b,c):
        return ease(a,b)-ease(b,c) if clip=='attack' else 0
    pull=attack(0,.29,.45)
    lunge=attack(.29,.48,.96)
    point=attack(.22,.42,.88)
    h=ease(0,.18)-ease(.18,1) if clip=='hit' else 0
    d=ease(.08,.75) if clip=='death' else 0
    p={'Hips':(-90*d,2*w,0,2*w,6*pull-19*lunge,0),
       'Body':(2*b-8*pull+13*lunge-18*h,4*pull,7*w+24*pull-21*lunge+16*h),
       'Head':(-3*b+6*pull-11*lunge-13*h,4*b,-5*w-19*pull+16*lunge-10*h),
       'ArmR':(9*w+28*pull-73*lunge-23*h+23*d,-6*b,-8*pull),
       'WristR':(-4*b-23*pull+43*lunge+81*d,0,-7*lunge),
       'Sword':(5*b-10*w-17*pull+76*point-12*h-122*d,0,-6*point),
       'ArmL':(-18*w-22*pull+56*lunge-31*h+20*d,8*b+21*lunge,0),
       'WristL':(6*b-18*pull+12*h+65*d,16*lunge,-7*w)}
    for s,side in sides:
        k=max(0,s*math.cos(math.tau*t)) if clip=='walk' else 0
        a=-26*w*s-15*k+(10-26*s)*lunge+(18+6*s)*d
        c=36*k+(6+6*s)*lunge-25*d
        p['Thigh'+side]=(a,0,0)
        p['Calf'+side]=(c,0,0)
        p['Foot'+side]=(-a-c,0,0)
        p['Cape'+side]=(5*b+8*w*s+10*lunge+13*h-23*d,4*b*s,0)
        p['Hem'+side]=(9*b+12*w*s+18*point-10*d,7*w,0)
    return p
