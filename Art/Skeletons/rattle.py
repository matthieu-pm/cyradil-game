ivory, bone, joint, worn = 'fff1cd','ead5aa','c4a47d','92705b'
void, rim, coal = '231b29','725044','432d33'
gold, brass, hide = 'ffbd50','b06a34','58302a'
sides = [(-1,'L'),(1,'R')]

def longbone(a,b,r):
    a,b = Vector(a),Vector(b)
    c,d = a.lerp(b,.18),a.lerp(b,.81)
    rod(a,c,1.52*r,r,joint,7)
    rod(c,d,r,.91*r,bone,7)
    rod(d,b,.91*r,1.48*r,ivory,7)

part('Root',(0,0,0))
loft([(61,6,6),(66,12,8),(75,15,9)],[joint,bone])
for s,_ in sides:
    rod((7*s,1,65),(14*s,0,76),4,6,ivory)
    rod((4*s,-5,63),(10*s,-6,68),2,3,bone)
loft([(71,17,11),(72,18,12),(78,18,12),(79,17,11)],['99502c',hide,'ca8043'],12)
box(-2,-12,75,10,3,8,brass)
box(-2,-13,75,9,2,7,gold)
box(-2,-14,75,6,1,4,coal)
box(0,-15,75,4,1,1.5,brass)
for s,_ in sides:
    box(11*s,-9.6,75,2,2,2,gold)
part('Hips',(0,0,68),'Root')

for s,side in sides:
    longbone((10*s,0,67),(16*s,-8,37),2.95)
    rod((16*s,-8,38),(16*s,-12,36),5,3.8,ivory)
    part('Thigh'+side,(10*s,0,67),'Hips')
    longbone((15*s,-8,36),(17*s,1,6),2.65)
    rod((19*s,-7,35),(20*s,1,7),1.6,1.25,joint)
    part('Calf'+side,(16*s,-8,36),'Thigh'+side)
    loft([(0,5,6,17*s,0),(4,6,7,17*s,0),(9,4,4,17*s,1)],[joint,bone],8)
    for i in range(4):
        x=(13+3.9*i)*s
        y=-16+i*1.35
        rod(((15+i*2)*s,-2,5),(x,y+3,2.4),1.65,2.1,bone)
        rod((x,y+4,2.15),(x,y,2.15),2.3,1.94,ivory)
    part('Foot'+side,(17*s,1,6),'Calf'+side)

rod((0,2,75),(0,3,112),3.7,3.4,worn)
for i in range(8):
    z=78+i*4.5
    rod((0,3,z),(0,3,z+3.6),4.6,5.3,bone,8)
    rod((0,6,z),(0,10,z+2),2.8,1.1,joint)
rod((0,3,110),(0,-9,127),5,4,joint)
for s,_ in sides:
    for i,width in enumerate((14,17,19,18)):
        z=88+i*6
        path=[(0,4,z+2),(.72*s*width,6,z+3),(width*s,-2,z+1),
              (.79*s*width,-11,z-1),((8 if i==0 else 2)*s,-15,z-4)]
        for j,(a,b) in enumerate(zip(path,path[1:])):
            rod(a,b,2.45,2.4 if j<3 else 1.9,[joint,bone,bone,ivory][j],7)
    rod((0,-13,107),(20*s,-4,112),2.6,3.2,ivory)
    rod((19*s,-4,111),(4*s,5,109),3.6,2.5,bone)
rod((0,-15,91),(0,-14,107),2.3,4.6,bone)
part('Body',(0,0,76),'Hips')

loft([(124,10,9,0,-12),(130,18,15,0,-11),(141,21,18,0,-11),
      (150,18,16,0,-10),(155,11,11,0,-9),(156,6,7,0,-9)],
     [joint,bone,ivory,ivory,ivory],12)
loft([(122,11,7,0,-22),(129,14,9,0,-21),(139,12,8,0,-21)],[bone,bone])
box(0,-22,121,19,10,7,void)
for s,_ in sides:
    rod((9*s,-26,128),(17*s,-21,131),3.5,4.1,ivory)
    contour=[(-6,-1),(-4,-5),(2,-6),(7,-3),(7,3),(4,6),(-5,3)]
    def socket(scale,depth):
        return [((9+u*scale)*s,-31+.38*u*scale+depth,136+v*scale) for u,v in contour[::s]]
    bridge(socket(1.23,1),socket(1,0),joint)
    bridge(socket(1,0),socket(.83,.8),rim)
    poly(socket(.83,.8),'211927')
    rod((1.7*s,-31,139),(17*s,-24.5,145),2.6,3.2,ivory,7)
    rod((8*s,-31,135),(8*s,-32.6,135),2.5,1.95,'ff7617',6)
    box(8*s,-32.8,135.5,1.75,1,3.1,'fff48a')
    rod((.4*s,-30,132),(1.6*s,-30,127),.6,1.65,void,5)
    for j in range(3):
        box((1.9+3.6*j)*s,-28.3+.67*j,122,3.1,4,5-j%2,ivory)
for a,b in [((4,-28.6,143),(8,-26.6,148)),((8,-26.6,148),(5,-26,149)),
            ((5,-26,149),(8,-21,153))]:
    rod(a,b,.72,.48,worn,4)
part('Head',(0,-8,123),'Body')
loft([(114,8,5,0,-22),(116,11,7,0,-22),(118,11,7,0,-22)],[joint,bone])
for s,_ in sides:
    rod((9*s,-22,116),(13*s,-13,128),2.8,3.4,bone)
    for j in range(3):
        box((1.9+3.6*j)*s,-27+j*.69,118,3,3,3+j*.35,ivory)
part('Jaw',(0,-13,127),'Head')

for s,side in sides:
    longbone((21*s,-4,111),(29*s,2,86),2.65)
    rod((21*s,-2,111),(21*s,-7,111),5.5,4.1,ivory,8)
    part('Arm'+side,(21*s,-4,111),'Body')
    z=75 if s>0 else 68
    y=-22 if s>0 else -16
    longbone((28*s,2,86),(33*s,y,z),2)
    rod((31*s,2,87),(36*s,y,z),1.9,1.6,joint)
    part('Wrist'+side,(29*s,2,86),'Arm'+side)
    if s<0:
        for i in range(4):
            x=-29-3.1*i
            rod((-32-i,-16,68),(x,-22,61),1.6,1.9,bone)
            rod((x,-22,61),(x,-25,54+i*.6),1.8,1.4,ivory)
            rod((x,-25,54+i*.6),(x+1,-28,53+i*.6),1.5,.75,joint)
        rod((-31,-18,66),(-26,-23,61),2.3,1.6,bone)
        rod((-26,-23,61),(-26,-27,58),1.65,1,ivory)
    else:
        for i in range(4):
            x,z=34+i,69+i*3
            rod((34,-22,75),(x+3,-27,z),1.7,1.94,bone)
            rod((x+3,-27,z),(x,-31,z),1.8,1.6,ivory)
            rod((x,-31,z),(x-3,-29,z),1.6,1.2,joint)
        rod((31,-22,76),(32,-30,78),2.4,2,ivory)
    part('Hand'+side,(34*s,y,z if s<0 else 75),'Wrist'+side)

def blade(x,z,d=0):
    return (36+.91*x+.414*z,-27+d-.18*z,75+.91*z-.414*x)

rod(blade(0,-14),blade(0,9),2.5,2.5,hide,8)
rod(blade(0,-16),blade(0,-11),3,4,brass)
rod(blade(0,-12),blade(0,-10),4,3,gold)
for s,_ in sides:
    rod(blade(0,9),blade(11*s,8),3.4,2.3,brass)
    rod(blade(10*s,8),blade(14*s,11),2.6,1,gold)
rod(blade(0,9),blade(0,9,-4),4.3,3,gold,6)
rod(blade(0,9,-4),blade(0,9,-5),2.3,1.6,'b83820',6)
for s,profile in [(-1,[(11,6),(18,7),(27,7),(29,4),(30,7),(53,7)]),
                  (1,[(11,6),(18,7),(33,7),(34,5),(36,7),(42,7)])]:
    for (z,w),(h,v) in zip(profile,profile[1:]):
        for d in (-1,1):
            patch([blade(0,z,2*d),blade(w*s,z),blade(v*s,h),blade(0,min(h,39),2*d)],
                  '9bb6cb' if s<0 else '526683')
            patch([blade(w*s,z),blade((w+1)*s,z),blade((v+1)*s,h),blade(v*s,h)],'edfaff')
    end=profile[-1][0]
    patch([blade(0,39,-2),blade(s*7,end),blade(0,39,2)],'e4faff')
part('Sword',(36,-27,75),'HandR')

def pose(clip,t):
    wave=math.sin(math.tau*t)
    b=wave if clip=='idle' else 0
    w=wave if clip=='walk' else 0
    chatter=math.sin(3*math.tau*t)**6 if clip in ('idle','walk') else 0
    def ease(a,b):
        u=max(0,min(1,(t-a)/(b-a)))
        return u*u*(3-2*u)
    def swing(a,b,c):
        return ease(a,b)-ease(b,c) if clip=='attack' else 0
    pull=swing(0,.35,.53)
    chop=swing(.35,.55,.98)
    snap=swing(.44,.55,.76)
    hit=ease(0,.18)-ease(.18,1) if clip=='hit' else 0
    fall=ease(.08,.72) if clip=='death' else 0
    flop=ease(.58,.93) if clip=='death' else 0
    p={'Hips':(-90*fall,0,0,2*w,-8*chop+8*fall,0),
       'Body':(3*b-10*pull+15*chop-21*hit,5*pull-4*chop,8*w+34*pull-32*chop-18*hit),
       'Head':(-4*b+4*chatter+8*pull-11*chop-14*hit,6*b+16*hit,8*b-7*w-24*pull+22*chop+23*flop),
       'Jaw':(13*chatter+23*pull+7*snap+22*hit+15*flop,0,0),
       'ArmR':(17*w-95*pull-36*chop-19*hit+18*flop,-22*pull-16*flop,-6*chop),
       'WristR':(-4*b-9*pull+35*chop+49*flop,0,-13*chop),
       'HandR':(6*b-9*w+45*pull+92*chop+9*snap-67*flop,-16*pull-27*chop,0),
       'ArmL':(-26*w-48*pull+26*chop-31*hit+14*flop,17*pull+27*flop,0),
       'WristL':(-7*b-21*pull+24*flop,0,9*chop),
       'HandL':(12*b+12*w-19*hit,0,9*chatter)}
    for s,side in sides:
        lift=max(0,s*math.cos(math.tau*t)) if clip=='walk' else 0
        p['Thigh'+side]=(-23*w*s-21*lift+9*fall,0,0)
        p['Calf'+side]=(39*lift-15*fall,0,0)
        p['Foot'+side]=(23*w*s-18*lift+12*fall,0,s*22*flop)
    return p
