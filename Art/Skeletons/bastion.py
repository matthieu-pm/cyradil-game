iron, steel, glint = '202332','39455c','63758a'
brass, gold, tarnish = 'bf823e','ffd380','84512d'
bone, ivory, ochre = 'e4c28e','fff0bd','ad8057'
red, wine, scarlet = 'ac2633','60192b','ec4331'
void, hide = '150f1e','492733'
sides = ((-1,'L'),(1,'R'))

part('Root',(0,0,0))
loft([(75,10,8),(83,21,12),(90,17,11),(94,14,10)],[ochre,bone,hide])
loft([(82,21,14),(84,22,15),(91,21,14),(93,19,13)],[tarnish,iron,brass],12)
box(0,-15,87,14,4,11,brass)
box(0,-17,87,9,2,7,hide)
box(2,-19,87,6,2,2,gold)
part('Hips',(0,0,85),'Root')
for s,side in sides:
    x=16*s
    rod((12*s,0,82),(x,-7,47),5,3.8,bone)
    for i in (-1,1):
        rod((x,-7,51),(x+i*3,-7,44),3,4,ivory)
    for z in (64,72):
        loft([(z,12,11,15*s,-4),(z+2,12,11,15*s,-4),(z+10,9,9,13*s,-1)],
             [brass if z==64 else glint,steel],8)
    part('Thigh'+side,(12*s,0,82),'Hips')
    x=17*s
    for i in (-1,1):
        rod((x+3*i,-7,44),(x+2*i,1,10),2.6,1.9,bone if i==s else ochre)
    loft([(8,7,7,x,1),(20,6,6,x,-1),(32,9,8,x,-4),(35,9,8,x,-4)],[steel,iron,brass],8)
    rod((x,-7,11),(x,-12,33),1,2,glint,4)
    loft([(38,3,4,x,-12),(45,9,7,x,-10),(51,7,6,x,-10),(53,6,5,x,-10)],[iron,steel,brass],6)
    box(x,-17,46,3,2,4,brass)
    part('Calf'+side,(x,-7,45),'Thigh'+side)
    loft([(0,9,15,x,-6),(3,9,15,x,-6),(7,9,14,x,-6),(13,7,7,x,1)],
         [hide,steel,iron],8)
    for y,z in ((-16,8),(-10,10)):
        rod((x-6,y,z),(x+6,y,z),1.5,1.5,brass if y==-16 else glint,5)
    part('Foot'+side,(x,1,10),'Calf'+side)

for i,(l,r,z) in enumerate([(-12,-5,56),(-6,4,46),(3,11,60)]):
    patch([(l,-14,83),(r,-14,83),(r+2,-19,z+7),(l+2,-20,z)],red if i==1 else wine)
    patch([(l+1,-19,65),(r,-19,69),(r,-19,67),(l+1,-19,63)],brass)
part('Tabard',(0,-14,83),'Hips')

for z in range(94,149,5):
    rod((0,2,z-2),(0,2,z+2),6,5,bone if z%2 else ochre)
loft([(105,8,7,0,0),(121,21,12,0,-1),(136,24,13,0,-2),(143,12,10,0,-2)],
     [void,iron,hide])
for s,side in sides:
    for j in range(4):
        z=134-7*j
        x=24-j*2
        path=[(0,7,z),(x*s,0,z-4),(.68*x*s,-12,z-7),(3*s,-17,z-3)]
        for a,b,c in zip(path,path[1:],(ochre,bone,ivory)):
            rod(a,b,2.7,2.4,c)
    rod((0,-15,136),(24*s,-5,140),4,3,ivory)
    rod((0,-16,136),(s*25,-10,142),2,3,brass)
rod((0,-17,112),(0,-17,134),2.5,5,bone)
loft([(137,13,13,0,-3),(141,22,16,0,-3),(148,16,14,0,-4)],
     [wine,red])
rod((0,-19,138),(0,-22,138),5,5,brass,8)
rod((0,-22,138),(0,-24,138),3,2,scarlet,5)
part('Body',(0,0,91),'Hips')

loft([(149,8,7,0,-13),(157,13,11,0,-10),(166,15,14,0,-9),(176,10,10,0,-7)],
     [ochre,bone,ivory])
loft([(143,6,5,0,-18),(146,10,7,0,-17),(150,10,6,0,-17)],[ochre,bone],8)
box(0,-22,151,17,5,7,void)
for s,side in sides:
    rod((10*s,-15,147),(12*s,-13,159),2.6,3,bone)
    rod((3*s,-22,160),(11*s,-19,162),5.4,6,void,8)
    rod((6*s,-27,160),(9*s,-26,161),2,2.5,'ff4218')
    box(7*s,-29,161,1.8,1,3,'ffeb72')
    rod((1*s,-26,163),(15*s,-21,169),2.6,3.3,ivory,5)
    rod((7*s,-22,154),(14*s,-19,157),2.2,3,ivory)
    for j in range(3):
        x=s*(1.55+j*3)
        box(x,-25+j*.5,153,2.6,4,5-j*.6,ivory)
        box(x,-24+j*.5,149,2.4,3,3,bone)
    rod((s*2,-25,155),(0,-25,160),1.7,.3,void,5)
    rod((14*s,-11,169),(15*s,-14,150),5,2,steel,5)
    rod((15*s,-16,165),(16*s,-17,152),1.3,1,brass,4)
loft([(166,17,18,0,-8),(169,19,20,0,-8),(171,19,20,0,-8),
      (177,16,17,0,-7),(183,8,10,0,-6),(184,5,6,0,-6)],
     [iron,brass,steel,glint,steel],12)
rod((0,-28,168),(0,-23,178),2,2,brass,5)
rod((0,-23,178),(0,-7,184),2,2,brass,5)
rod((0,-6,182),(0,-6,188),5,4,brass,8)
part('Head',(0,-5,146),'Body')
for i,c in enumerate((wine,red,scarlet)):
    a=(0,-6,187)
    for b,r,q in [((-8,2,194+i*2),4,5),((-21,12,192+i*3),5,4),
                  ((-31,20,181+i*6),4,2.8),((-33-i*5,24,165+i*10),3,.2)]:
        rod(a,b,r,q,c,5)
        a=b
part('Plume',(0,-6,186),'Head')

for s,side in sides:
    x=34*s
    rod((24*s,-2,137),(x,0,105),4.8,3.8,bone)
    rod((x,0,110),(x,-1,102),6,6,ochre)
    if s<0:
        loft([(118,15,14,-34,0),(121,16,15,-34,0),(131,14,13,-32,0)],
             [tarnish,steel],8)
        loft([(127,20,19,-33,0),(131,21,20,-33,0),(144,18,17,-31,0),
              (151,13,12,-29,0),(153,10,9,-29,0)],[brass,iron,steel,brass],10)
        for i in (-1,0,1):
            rod((-32+i*11,-14,136),(-32+i*11,-20+abs(i)*4,136),2,1.6,gold)
            rod((-30+i*9,0,148),(-35+i*12,0,160-i*4),4,.2,glint,5)
    else:
        loft([(127,12,12,29,0),(130,13,13,29,0),(141,11,11,27,0),(146,6,7,26,0)],
             [brass,steel,iron],8)
    part('Arm'+side,(25*s,-1,137),'Body')
    x=40*s
    for i in (-1,1):
        rod((34*s+3*i,0,105),(x+2*i,-25,87),2.6,2,bone)
    for i,c in enumerate((brass,steel,iron,brass)):
        a=Vector((37*s,-12,96))
        b=Vector((x,-25,87))
        rod(a.lerp(b,i/4),a.lerp(b,(i+1)/4),9-i,8-i,c,8)
    rod((x,-24,87),(x,-31,82),5,5,ochre)
    for j in range(4):
        if s>0:
            a=(44,-29,87-j*3)
            b=(44,-37,87-j*3)
            c=(38,-38,87-j*3)
        else:
            a=(x,-26-j*3,82)
            b=(x-2,-30-j*3,74+j)
            c=(x+2,-32-j*3,70+j)
        rod(a,b,1.8,1.6,bone)
        rod(b,c,1.8,1.3,ivory)
    rod((x-4*s,-30,87),(x-3*s,-38,84),2.5,2,ivory)
    part('Wrist'+side,(34*s,0,105),'Arm'+side)

def blade(x,y,z):
    return (40+x,-34+y,82+z)

def shaft(z,h,r,q,c):
    rod(blade(0,0,z),blade(0,0,h),r,q,c,8)

shaft(-22,16,3,3,hide)
shaft(-24,-20,3,6,brass)
shaft(-20,-16,6,3,steel)
shaft(9,14,4,5,brass)
for s,side in sides:
    rod(blade(0,0,16),blade(s*17,0,16),5,3.5,brass,6)
    rod(blade(s*16,0,16),blade(s*23,0,24),4,.5,gold,5)
    rod(blade(0,s*4,17),blade(0,s*7,17),7,4,tarnish,4)
    rod(blade(0,s*7,17),blade(0,s*8,17),4,2,scarlet,4)
snap=[(-12,63),(-9,69),(-5,78),(-2,64),(3,72),(6,60),(10,65),(12,68)]
for s,side in sides:
    def section(x,z):
        return blade(x,s*(.7 if abs(x)==12 else 3.5-abs(x)*.08),z)
    for (x,z),(u,h),c in zip(snap,snap[1:],('eaf4fe','99afc4','99afc4',steel,'637990','637990','cadcea')):
        patch([section(x,18),section(u,18),section(u,h),section(x,z)],c)
        patch([section(x,z),section(u,h),blade(u,0,h+.5),blade(x,0,z+.5)],'ebf5ff')
    patch([blade(12*s,-.7,18),blade(12*s,.7,18),blade(12*s,.7,snap[-1 if s>0 else 0][1]),
           blade(12*s,-.7,snap[-1 if s>0 else 0][1])],ivory)
    patch([blade(-1,s*3.7,23),blade(0,s*3.7,50),blade(2,s*3.7,23)],gold)
part('Sword',blade(0,0,0),'WristR')

def pose(clip,t):
    wave=math.sin(math.tau*t)
    b=wave if clip=='idle' else 0
    w=wave if clip=='walk' else 0
    def ease(a,b):
        u=max(0,min(1,(t-a)/(b-a)))
        return u*u*(3-2*u)
    def pulse(a,b,c):
        return ease(a,b)-ease(b,c)
    pull=pulse(0,.39,.57) if clip=='attack' else 0
    cut=pulse(.39,.58,.99) if clip=='attack' else 0
    hit=pulse(0,.17,1) if clip=='hit' else 0
    d=ease(.09,.76) if clip=='death' else 0
    fall=ease(.02,.56) if clip=='death' else 0
    p={'Hips':(-90*d,0,0,2*w,-9*cut+21*d,-4*cut-63*d),
       'Body':(2*b-11*pull+13*cut-16*hit,4*pull,6*w+22*pull-25*cut-14*hit),
       'Head':(-3*b+9*pull-9*cut-15*hit-5*d,5*b+18*d,-5*w-17*pull+19*cut),
       'Tabard':(-8*abs(w)-9*cut,4*w,0),
       'Plume':(6*b+10*w-24*cut+16*hit,6*b+13*pull,12*w+60*d),
       'ArmR':(13*w-121*pull-46*cut-23*hit+14*d,-10*pull-12*fall,0),
       'WristR':(-4*b-22*pull-9*cut+44*d,0,0),
       'Sword':(49+4*b-9*w+71*pull+129*cut-67*fall,26-18*pull-22*cut+34*fall,0),
       'ArmL':(-21*w-41*pull+32*cut-22*hit+10*d,19*pull+18*d,0),
       'WristL':(5*b-13*pull+42*d,0,0)}
    for s,side in sides:
        k=max(0,s*math.cos(math.tau*t)) if clip=='walk' else 0
        a=-25*w*s-20*k-12*cut+2*d
        q=39*k+23*cut+9*d
        p['Thigh'+side]=(a,-6*s*d,0)
        p['Calf'+side]=(q,0,0)
        p['Foot'+side]=(-a-q+8*k,0,0)
    return p
