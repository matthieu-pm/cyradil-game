skin, sun, shade = '83b948', 'a4d459', '568336'
blood, red, silk = '862535', 'c43239', 'ed5439'
coal, metal, rim = '312b38', '505268', '9999a5'
ivory, gold = 'fff1cd', 'ffb543'

part('Root', (0,0,0))
loft([(35,28,17),(46,27,19),(56,23,17)], ['392838','503340'], 12)
loft([(44,28,20),(50,29,21),(56,27,20),(59,26,19)], [blood,red,silk], 12)
box(-16,-18,51,12,8,10,blood)
box(-15,-21,52,9,5,8,red)

part('Hips', (0,0,48), 'Root')
for d in (-1,1):
    rod((-15,-20,51),(-15+7*d,-24,36),5,6,red,4)
    rod((-15+7*d,-24,36),(-12+11*d,-22,22+5*d),6,.3,silk if d==1 else blood,4)

part('Sash', (-15,-20,50), 'Hips')
for s, side in ((-1,'L'),(1,'R')):
    rod((15*s,0,44),(23*s,-6,25),14,11,'49303b',8)
    rod((21*s,-5,30),(23*s,-6,24),12,11,'855337',8)
    part('Thigh'+side,(15*s,0,44),'Hips')
    rod((23*s,-6,25),(24*s,1,7),10,7,skin,8)
    rod((23*s,-4,20),(24*s,0,10),10,9,'693d32',8)
    rod((23*s,-3,19),(23*s,-2,16),10.5,10,'bd8353',8)
    part('Shin'+side,(23*s,-6,24),'Thigh'+side)
    loft([(0,11,14,25*s,-4),(6,11,14,25*s,-4),(11,7,8,24*s,0)],[shade,skin],8)
    for i in range(-1,2):
        x = (25+i*6)*s
        box(x,-15,3,6,10,6,skin)
        box(x,-19,4,4,4,4,'cfca88')

    part('Foot'+side,(24*s,1,8),'Shin'+side)
loft([(50,23,17),(65,29,22),(82,40,25),(94,43,22),(103,26,17),(110,13,13)],
     [shade,skin,skin,sun,skin],12)
for s in (-1,1):
    loft([(73,10,4,s*16,-19),(81,19,10,s*16,-16),(94,17,7,s*16,-15)], [shade,skin],8)
    rod((s*25,-14,98),(s*20,-25,77),5,4,'633631',5)
    rod((s*20,-25,77),(s*7,-22,57),4,4,'88462d',5)
    box(s*19,-29,76,6,3,6,gold)

part('Chest',(0,0,55),'Hips')
loft([(92,18,14,0,-18),(104,25,20,0,-17),(118,26,21,0,-16),
      (130,19,17,0,-14),(135,10,10,0,-13)], [shade,skin,skin,sun],12)
for s in (-1,1):
    rod((20*s,-15,112),(44*s,-7,128),10,.2,skin,5)
    patch([(23*s,-24,112),(40*s,-10,125),(27*s,-20,118)],'b06b46')
    rod((6*s,-37,111),(17*s,-33,115),6,6,'384026',6)
    rod((6*s,-38,111),(16*s,-35,114),4.4,4.6,'ffbd38',6)
    box(9*s,-42,112,3,2,6,coal)
    box(8*s,-43,114,1.4,1,1.5,ivory)
    rod((2*s,-39,115),(21*s,-32,122),4,5,shade,5)
    rod((3*s,-40,117),(21*s,-32,124),3,3,sun,5)
    rod((15*s,-34,105),(23*s,-26,110),5,5,sun,5)
    rod((4*s,-44,105),(6*s,-43,106),1.7,1.5,'455526')
for z in (109,104):
    rod((-26,-17,z),(-26,-17,z-5),2,2,gold)
loft([(103,7,5,0,-39),(108,9,7,0,-38),(119,3,4,0,-35)],[shade,sun],8)
part('Head',(0,-10,101),'Chest')
loft([(82,14,11,0,-28),(87,22,17,0,-28),(98,23,18,0,-28),
      (102,20,17,0,-28)], [shade,skin,sun],10)
rod((-17,-39,101),(17,-39,101),3,3,'391d24',8)
box(0,-44,101,24,4,3,'391d24')
for s in (-1,1):
    rod((14*s,-42,96),(15*s,-44,104),4,3,ivory)
    rod((15*s,-44,104),(13*s,-43,113),3,.2,ivory)
    rod((7*s,-46,99),(7*s,-46,104),2,.1,ivory)

part('Jaw',(0,-21,100),'Head')
for s, side in ((-1,'L'),(1,'R')):
    loft([(72,13,13,43*s,-1),(88,17,18,40*s,0),(98,13,14,39*s,0),
          (103,6,8,37*s,0)],[skin,skin,sun],8)
    rod((42*s,0,85),(52*s,-6,65),15,11,skin,8)
    rod((46*s,-2,78),(49*s,-4,72),15,14,red,8)
    if s<0:
        loft([(87,19,20,-40,0),(91,20,21,-40,0),(101,15,16,-40,0),
              (107,8,9,-40,0)], [rim,metal,coal],8)
        for x in (-52,-42,-32):
            rod((x,0,101),(x+(x+42)*.5,0,114),4,.2,rim)
    part('Arm'+side,(37*s,0,89),'Chest')
    rod((52*s,-6,65),(56*s,-33,55),13,10,skin,8)
    rod((53*s,-11,63),(55*s,-28,57),15,12,coal,8)
    for y,z,r in ((-12,63,16),(-24,58,14)):
        rod((54*s,y,z),(54*s,y-4,z-1),r,r-1,metal,8)
        box(54*s,y-2,z+r-2,5,5,3,rim)
    box(56*s,-35,54,19,16,19,skin)
    for i in range(-1,2):
        box((58+2*i)*s,-44,54+6*i,15,8,5.6,sun)
    rod((48*s,-36,62),(52*s,-47,56),5,4,skin)
    part('Forearm'+side,(52*s,-6,65),'Arm'+side)
def haft(z):
    return (56+.36*z,-38-.34*z,55+z)
for a,b,r,q,c in [(-23,-19,6,6,rim),(-19,16,4,5,'753d28'),(16,28,5,10,'994d28'),
                  (28,60,10,15,'ab5c31'),(60,66,15,12,'d18a48'),
                  (26,32,12,13,coal),(31,33,13,13,rim),(53,61,16,17,metal),
                  (59,61,17.2,17.4,rim)]:
    rod(haft(a),haft(b),r,q,c,9)
for a in range(-16,17,5):
    rod(haft(a),haft(a+2),5.2,5.2,'ae7249',9)
for j in range(8):
    a=j*math.tau/8
    v=Vector((math.cos(a),math.sin(a),.34*math.sin(a)-.36*math.cos(a))).normalized()
    rod(Vector(haft(57))+14*v,Vector(haft(57))+18*v,2.4,2,rim,5)
    rod(Vector(haft(32))+10*v,Vector(haft(53))+14*v,1.5,1.8,'723921',4)

part('Club',(56,-38,55),'ForearmR')
def pose(clip,t):
    wave=math.sin(math.tau*t)
    w=wave if clip=='walk' else 0
    b=wave if clip=='idle' else 0
    def ramp(a,b):
        u=max(0,min(1,(t-a)/(b-a)))
        return u*u*(3-2*u)
    def pulse(a,b,c):
        return ramp(a,b)-ramp(b,c) if clip=='attack' else 0
    lift=pulse(0,.32,.5)
    blow=pulse(.32,.5,.98)
    h=ramp(0,.2)-ramp(.2,1) if clip=='hit' else 0
    d=ramp(.1,.77) if clip=='death' else 0
    p={'Hips':(-89*d,3*w,0,3*w,-7*blow+10*d,-4*blow+b+3*w*w-26*d),
       'Chest':(2*b-11*lift+16*blow-21*h,4*w,-5*w+26*lift-22*blow+13*h),
       'Head':(-3*b+9*lift-10*blow-12*h,9*h,-17*lift+13*blow),
       'Jaw':(4+3*b+14*lift+9*h+7*d,0,0),
       'ArmR':(-5*b+16*w-76*lift-43*blow-24*h+16*d, -15*lift,0),
       'ForearmR':(-9*lift+38*blow-6*b+12*h+79*d,0,0),
       'Club':(4*b-9*w+18*lift+96*blow+59*d,0,0),
       'ArmL':(-19*w-35*lift+31*blow-25*h+16*d,12*lift,0),
       'ForearmL':(-8*b-19*lift-18*h+79*d,0,0),'Sash':(18*w-15*blow,0,4*b)}
    for side,s in (('L',-1),('R',1)):
        k=max(0,s*math.cos(math.tau*t)) if clip=='walk' else 0
        p['Thigh'+side]=(-27*w*s-21*k+10*d,0,0)
        p['Shin'+side]=(37*k,0,0)
        p['Foot'+side]=(27*w*s-16*k,0,0)
    return p
