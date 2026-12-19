iron, plate, edge, glint = '393543','626273','9496a2','c8c9cd'
soot, strap, hide, rust = '241f2b','593036','984835','bd6642'
brass, gold, bone = 'c17b38','fbbd5e','ffeac3'
leaf, skin, moss = 'bbca6a','90a44d','5c6939'
red, flame = 'a42539','ee4e36'

part('Root',(0,0,0))
loft([(29,23,17),(39,22,17),(49,20,16)],[red,strap],12)
for i in range(10):
    a=math.tau*i/10
    def flap(t,r,z):
        return (r*math.sin(t+a),-.8*r*math.cos(t+a),z)
    patch([flap(-.3,22,42),flap(-.32,26,30),flap(0,27,24+i%2*4),
           flap(.32,26,30),flap(.3,22,42)],plate if i%2 else iron)
    rod(flap(0,23,36),flap(0,27,36),1.2,1.3,brass)
loft([(39,24,19),(46,24,19)],[strap],12)
box(0,-19,42,12,3,8,gold)
box(0,-21,42,8,2,5,soot)
box(4,-22,42,6,2,1.6,brass)
part('Belt',(0,0,38),'Root')

loft([(45,22,17),(52,26,20),(68,27,20),(76,24,18),(82,15,12)],
     [iron,plate,iron,strap],12)
for z,r in [(48,25),(57,28),(66,28)]:
    loft([(z,r,.76*r),(z+2,r,.76*r),(z+9,r-2,.76*r-2)],[edge,plate],12)
for s in [-1,1]:
    for z in [53,62,71]:
        rod((s*14,-15,z),(s*14,-19,z),1.8,1.4,brass)
    rod((s*15,-18,73),(0,-22,61),2,2,iron,4)
rod((0,-22,62),(0,-23,62),5,4,gold,4)
loft([(73,20,18),(78,25,20),(84,21,17)],[red,'801f2f'])
part('Cuirass',(0,0,46),'Belt')

loft([(76,12,10,0,-13),(81,19,15,0,-12),(94,23,19,0,-10),
      (108,22,18,0,-8),(114,16,14,0,-8)],[moss,skin,skin,leaf],12)
loft([(77,9,6,0,-23),(81,15,9,0,-23),(87,16,9,0,-23),
      (91,14,7,0,-23)],[moss,skin,leaf],10)
for s in [-1,1]:
    def mark(points,col):
        patch([(x*s,y,z) for x,y,z in points],col)
    rod((17*s,-10,94),(40*s,-6,104),9,0.12,skin,6)
    mark([(20,-18,98),(24,-17,90),(39,-7,104)],'a7643d')
    mark([(2,-31,99),(19,-23,104),(15,-26,94),(5,-31,92)],soot)
    mark([(4,-31.2,98),(17,-24.5,102),(13,-27,95),(7,-30.7,94)],'ffbb32')
    rod((10*s,-29.6,94),(10*s,-29.6,100),1.7,1.5,soot)
    rod((2*s,-31,100),(19*s,-24,105),3,2,moss)
    mark([(9,-29,92),(21,-22,95),(15,-26,88)],leaf)
    mark([(0,-33,90),(9,-31,89),(15,-28,85),(0,-33,87)],soot)
    rod((11*s,-30,85),(12*s,-32,90),2.9,1.9,bone)
    rod((12*s,-32,90),(11*s,-32,95),1.9,0.12,bone)
    rod((4*s,-33,89),(4*s,-33,86.5),1.7,1,bone,4)
loft([(89,4,3,0,-31),(92,7,6,0,-32),(96,5,5,0,-31),(101,2,2,0,-28)],
     [moss,leaf,skin],7)
for s in [-1,1]:
    rod((s*3,-36,92),(s*3,-38,92),1.5,1,moss)
part('Jaw',(0,-7,80),'Cuirass')

loft([(102,26,23,0,-8),(104,28,25,0,-8),(107,28,25,0,-8),
      (108,24,21,0,-8),(121,22,20,0,-8),(125,19,17,0,-8)],
     [iron,edge,glint,plate,edge],12)
for s in [-1,1]:
    x=s*23
    for z in [111,119]:
        rod((x-s*2,-8,z),(x+10*s,-8,z),2,2,iron)
    rod((x+10*s,-8,111),(x+10*s,-8,119),2.5,2.5,strap)
for i in range(12):
    a=i*math.tau/12
    rod((22*math.sin(a),-8-20*math.cos(a),111),
        (24*math.sin(a),-8-22*math.cos(a),111),1.5,1.2,brass)
for x,z in [(8,117),(12,115),(-17,112)]:
    y=-29+abs(x)*.34
    patch([(x,y-1,z-3),(x+1,y-1,z-3),(x+4,y,z+4)],iron)
rod((0,-8,124),(0,-8,129),7,4,brass,8)
part('Pot',(0,-8,103),'Jaw')
loft([(127,3,3,0,-8),(135,7,9,0,-3),(141,5,11,0,4),(144,2,4,0,8)],
     [red,flame,'ff8253'],7)
rod((0,8,137),(0,21,134),6,5,red)
rod((0,20,134),(0,29,116),5,0.12,flame)
rod((0,18,135),(0,33,125),4,0.12,red)
part('Plume',(0,-8,128),'Pot')

for s,k in [(1,'R'),(-1,'L')]:
    rod((s*13,0,36),(s*17,-4,20),9,7,strap)
    part('Thigh'+k,(s*13,0,36),'Belt')
    loft([(0,10,14,s*17,-5),(3,10,14,s*17,-5),(8,9,13,s*17,-5),
          (12,7,8,s*17,0),(19,8,8,s*17,-3),(22,9,9,s*17,-3)],
         [soot,hide,strap,iron,edge],8)
    rod((s*17,-9,20),(s*17,-13,20),7,5,plate,6)
    rod((s*17,-13,20),(s*17,-14,20),2,1.7,brass)
    part('Boot'+k,(s*17,-4,20),'Thigh'+k)
    rod((s*24,0,70),(s*34,-2,54),9,7,skin)
    loft([(60,12,12,s*31,-1),(63,12,12,s*31,-1),(71,11,12,s*29,0),
          (75,14,14,s*28,0),(82,8,9,s*26,0)],
         [edge,plate,iron,plate if s==1 else hide],8)
    for x in [24,31,37]:
        rod((s*x,-8,72),(s*x,-13,72),1.8,1.4,gold)
    part('Arm'+k,(s*24,0,70),'Cuirass')
    x=s*35
    rod((x,-2,54),(x,-23,54),8,6,strap)
    for y in [-7,-14]:
        rod((x,y,54),(x,y-5,54),9,7,plate)
        rod((x,y,54),(x,y-1,54),9.2,9,edge)
    box(x,-24,55,12,11,12,moss)
    for i in [-1,0,1]:
        rod((x+s*4,-23,55+3*i),(x+s*5,-30,55+3*i),2.5,2,skin)
        rod((x+s*5,-30,55+3*i),(x,-31,55+3*i),2,1.7,leaf)
    rod((x-s*5,-23,57),(x-s*2,-30,59),3,2,leaf)
    part('Gauntlet'+k,(x,-3,54),'Arm'+k)

rod((-35,-27,45),(-35,-27,65),2,2,hide)
for y,r,f,c in [(-31,20,24,iron),(-34,24,24,edge),(-37,24,21,brass),(-39,20,18,red),
                (-41,15,14,strap),(-43,11,8,plate),(-46,8,5,edge),(-49,4,3,gold)]:
    rod((-35,y,55),(-35,y-3,55),r,f,c,12)
for i in range(8):
    a=i*math.tau/8
    x,z=-35+18*math.cos(a),55+18*math.sin(a)
    rod((x,-40,z),(x,-43,z),1.8,1.6,gold)
part('Buckler',(-35,-26,55),'GauntletL')

rod((35,-23,40),(35,-30,67),2.5,2.5,strap)
rod((35,-23,43),(35,-22,38),4,3,brass)
rod((35,-41,64),(35,-18,70),3,3,gold,5)
rod((35,-29,63),(35,-31,71),5,4,iron,6)
blade=[(-36,68),(-44,72),(-47,86),(-44,88),(-49,90),(-55,110),(-45,104),(-44,110),
       (-37,106),(-30,84),(-31,81),(-29,80),(-25,72)]
for s in [-1,1]:
    a=(35+s*3,-34,71)
    b=(37+s*3,-45,104)
    for i,v in enumerate(blade):
        u=(35,*v)
        w=(35,*blade[(i+1)%len(blade)])
        patch([u,w,b if 3<=i<=9 else a],glint if i<6 else edge)
        if i in (2,9):
            patch([a,b,w],'e1edf0' if i==2 else plate)
part('Cleaver',(35,-26,55),'GauntletR')


def pose(clip,t):
    wave=math.sin(t*math.tau)
    stride=wave if clip=='walk' else 0
    idle=wave if clip=='idle' else 0
    hit=math.sin(math.pi*t) if clip=='hit' else 0
    wind=math.sin(math.pi*min(1,t/.42)) if clip=='attack' else 0
    blow=max(0,1-abs((t-.5)/(.19 if t<.5 else .5))) if clip=='attack' else 0
    fall=min(1,(t/.72)**2) if clip=='death' else 0
    bounce=math.sin(math.pi*max(0,(t-.72)/.28)) if clip=='death' else 0
    p={'Root':(76*fall-9*bounce,0,0,0,10*hit-16*blow,2*abs(stride)+15*fall),
       'Cuirass':(2*idle+9*wind-18*blow+17*hit,5*stride+6*blow,25*wind-23*blow+7*stride),
       'Jaw':(-4*idle+12*blow+17*hit,-9*hit,-16*wind+14*blow-9*stride),
       'Pot':(6*abs(stride)-8*hit+11*bounce,4*stride,0,0,0,5*hit+8*bounce),
       'Plume':(13*idle+20*abs(stride)-30*blow+22*hit,9*stride,64*fall),
       'Buckler':(9*idle+17*hit,-8*stride,14*wind),
       'Cleaver':(-47*blow+17*wind+14*fall,4*idle+17*(1-fall),39+61*fall-38*blow)}
    for k,s in [('R',1),('L',-1)]:
        right=k=='R'
        p['Thigh'+k]=(23*s*stride+4*fall,0,0)
        p['Boot'+k]=(24*max(0,s*stride)+12*fall,0,0)
        p['Arm'+k]=(13*s*stride+58*fall-14*hit+(-61*wind-19*blow if right else -18*wind+25*blow),
                    s*(4*idle+11*wind-34*fall),0)
        p['Gauntlet'+k]=(-58*fall-5*idle-13*abs(stride)+(-21*wind+16*blow if right else -16*hit),0,0)
    return p
