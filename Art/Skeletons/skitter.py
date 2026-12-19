ivory, bone, joint, stain = 'fff4cd', 'e6d3a6', 'c3aa82', '907658'
pit, venom, spark = '191724', '77fa28', 'eeff8a'
moss, fern, lichen = '314833', '577535', '93ab46'
hide, copper, gold = '49302a', 'ae612d', 'ffc55f'
sides = ((-1,'L'), (1,'R'))

def bone_span(a,b,r):
    u,v = Vector(a),Vector(b)
    rod(u,u.lerp(v,.19),r*1.52,r,joint)
    rod(u.lerp(v,.18),u.lerp(v,.84),r,r*.87,bone)
    rod(u.lerp(v,.83),v,r*.87,r*1.45,ivory)

part('Root',(0,0,0))
loft([(42,7,5),(48,13,9),(54,11,8)], [joint,bone],8)
for s,_ in sides:
    rod((s*7,0,45),(s*14,2,55),4,5.5,bone)
    rod((s*8,-7,44),(s*14,-7,49),2.6,3,ivory)
part('Hips',(0,0,50),'Root')
for s,side in sides:
    hip,knee,heel = (11*s,0,50),(20*s,-18,28),(16*s,0,6)
    bone_span(hip,knee,3)
    rod((s*20,-21,26),(s*20,-21,31),2.7,3.8,ivory)
    part('Thigh'+side,hip,'Hips')
    bone_span(knee,heel,2.4)
    rod((s*23,-17,27),(s*18,1,6),1.25,1.1,joint)
    rod((s*18,-8,16),(s*17,-2,9),4.3,3.8,moss)
    rod((s*18,-7,15),(s*18,-5,13),4.6,4.4,fern)
    part('Calf'+side,knee,'Thigh'+side)
    loft([(0,3.6,4,s*16,0),(4,4,5,s*16,0),(8,3,3,s*16,0)],[joint,bone],7)
    for i in range(-1,3):
        x = s*(16+i*3.1)
        rod((16*s+i*s,-2,5),(x,-10,2.5),1.4,1.65,bone)
        rod((x,-10,2.5),(x+s,-16+abs(i)*1.6,1.6),1.65,1.25,ivory)
    part('Foot'+side,heel,'Calf'+side)

for i in range(12):
    a = tau*i/12
    def rag(angle,r,z):
        return r*sin(angle),-.75*r*cos(angle),z
    top = rag(a,14,55)
    l,r = rag(a-.33,18,46),rag(a+.33,18,46)
    fold = rag(a,20,45)
    end = rag(a+.17,21,29+(i*7)%13)
    for p,q,c in [(l,fold,fern),(fold,r,moss)]:
        patch([top,p,q],c)
        patch([p,q,end],c)
loft([(49,17,13),(53,16,12),(54,16,12)],[hide,copper],12)
box(-4,-13,51,7,3,6,gold)
box(-4,-15,51,4,1.5,3,hide)
part('Rags',(0,0,51),'Hips')

for i in range(11):
    z,y = 53+i*4,4-.13*i*i
    rod((0,y,z),(0,y-.26*i,z+3.7),3.7,4.4,bone)
    rod((0,y+1,z),(0,y+7,z+5),2.8,.6,joint)
for s,_ in sides:
    for i in range(4):
        z,y,r = 65+i*5.7,-2-i*1.5,13+i*1.75
        arc = [(s*2,y+7,z+3),(s*r*.72,y+6,z+3),(s*r,y-2,z),
               (s*r*.8,y-10,z-3),(s*(7 if i==0 else 1),y-13,z-5+i)]
        for j,(a,b) in enumerate(zip(arc,arc[1:])):
            rod(a,b,1.95,1.85 if i or j!=3 else .65,[joint,bone,bone,ivory][j])
    bone_span((0,-20,85),(s*21,-9,89),2.4)
    rod((s*13,1,80),(s*19,-6,89),3,5,joint)
rod((0,-16,66),(0,-21,86),1.6,3.2,bone)
rod((0,-7,88),(0,-22,103),5,4,joint)
loft([(87,10,10,0,-12),(91,16,13,0,-12),(96,13,12,0,-13)],[moss,fern],9)
rod((-14,-10,92),(-24,3,86),4,2,moss)
patch([(-13,-6,95),(-22,1,84),(-37,14,81),(-25,7,91)],fern)
patch([(-16,-7,92),(-21,2,85),(-30,13,71)],moss)
part('Body',(0,0,53),'Hips')

loft([(98,9,8,0,-31),(103,14,12,0,-28),(111,18,15,0,-25),
      (119,16,15,0,-24),(125,9,10,0,-23),(126,5,6,0,-23)],
     [joint,bone,bone,ivory,ivory],10)
loft([(96,8,5,0,-37),(100,10,6,0,-36),(106,6,5,0,-36)],[bone,ivory],8)
box(0,-37,95,16,7,6,pit)
for s,_ in sides:
    rod((3*s,-40,106),(13*s,-35,109),5.2,6.6,pit,8)
    rod((3*s,-45,106),(10*s,-42,109),2,3.1,venom,6)
    rod((5*s,-47,106),(8*s,-46,108),1.25,1.6,spark)
    rod((s,-43,110),(16*s,-35,116),2.6,3.8,ivory,5)
    rod((8*s,-40,100),(16*s,-34,104),2.3,3.2,bone)
    rod((s,-42,104),(2*s,-43,100),.45,1.75,pit,5)
    for i in range(3):
        x,y = s*(1.55+i*3),-41+i*.65
        rod((x,y,98),(x,y,94-(i==2)*2),1.65,1.1 if i<2 else .25,ivory,5)
for a,b in [((8,-36,122),(5,-39,119)),((5,-39,119),(9,-39,117)),((9,-39,117),(7,-42,114))]:
    rod(a,b,.55,.35,stain,4)
part('Head',(0,-18,98),'Body')
for s,_ in sides:
    rod((s*12,-29,102),(s*9,-37,91),2.8,2.3,joint)
    rod((s*9,-37,91),(0,-40,90),2.6,2.8,bone)
    for i in range(3):
        x,y = s*(1.5+i*3),-40+i*.8
        rod((x,y,91),(x,y,94-i%2),1.4,.85,ivory,5)
part('Jaw',(0,-29,101),'Head')

for s,side in sides:
    shoulder,elbow,wrist = (s*21,-9,89),(s*34,1,60),(s*39,-27,48)
    bone_span(shoulder,elbow,2.7)
    rod((s*21,-9,86),(s*21,-9,92),5,4,ivory)
    rod((s*24,-7,83),(s*27,-4,76),4.8,4,moss)
    rod((s*25,-6,81),(s*26,-5,79),5,4.7,lichen)
    part('Arm'+side,shoulder,'Body')
    for j in (-1,1):
        bone_span((s*(34+j*2),1,60),(s*39,-27,48+j*2),1.65)
    rod((s*37,-15,53),(s*39,-27,48),5,4,hide)
    for i in range(3):
        y,z = -16-i*4,53-i*1.8
        rod((s*(37+i),y,z),(s*(38+i),y-2,z-1),5.1,5,[copper,fern,moss][i])
    part('Wrist'+side,elbow,'Arm'+side)
    for i in range(4):
        if s<0:
            x = -46+i*4
            a,b,c = (x,-34,44),(x+i-1,-40,38+abs(i-1)),(x+3,-40,31+abs(i-1)*2)
            tip = (x+5,-36,c[2]-3)
        else:
            x,z = 37+i*2.35,44+i*2.3
            a,b,c,tip = (x,-33,z),(x+2,-38,z),(x+5,-38,z-4),(x+5,-34,z-6)
        rod(wrist,a,1.75,2,bone)
        rod(a,b,2,1.6,ivory)
        rod(b,c,1.7,1.3,bone)
        rod(c,tip,1.35,.15,ivory)
    rod((s*36,-29,48),(s*30,-36,46),2.1,1.75,bone)
    rod((s*30,-36,46),(s*(37 if s>0 else 29),-39,41),1.8,.65,ivory)
    part('Hand'+side,wrist,'Wrist'+side)

rod((31,-34,36),(51,-34,57),2.5,2.6,hide)
rod((30,-34,35),(34,-34,39),3.4,4,copper)
rod((41,-34,64),(57,-34,49),2.2,2.7,gold)
rod((57,-34,49),(62,-34,50),2.8,.65,copper)
rod((41,-34,64),(40,-34,68),2.2,.5,copper)
rod((49,-37,56),(49,-31,56),4.5,4.5,copper,6)
rod((49,-38,56),(49,-37,56),2.3,2.6,venom,5)
profiles = [
    [(46,60),(55,68),(61,75),(65,83),(68,95)],
    [(50,56),(60,64),(66,70),(70,78),(71,86)],
    [(53,54),(64,61),(71,67),(76,74),(77,83)],
    [(54,53),(66,59),(73,65),(79,73),(81,90)]]
for s in (-1,1):
    rows = [[(x,-34+s*d,z) for x,z in row] for row,d in zip(profiles,[1.1,2.1,1.4,0])]
    for j,c in enumerate(['4b5260','939fa8','f5ffff']):
        for i in range(4):
            a,b = rows[j][i:i+2]
            d,e = rows[j+1][i:i+2]
            patch([a,b,e],c)
            patch([a,e,d],['697684','bacbd1','ffffff'][j])
    if s<0:
        front = rows
for i in range(4):
    patch([front[0][i],front[0][i+1],rows[0][i+1],rows[0][i]],'393949')
for j in range(3):
    for i in (0,-1):
        rim = [front[j][i],front[j+1][i],rows[j+1][i],rows[j][i]]
        patch(rim if j<2 else [rim[0],rim[1],rim[3]],'64636a')
part('Sword',(41,-34,47),'HandR')

def pose(clip,t):
    wave = sin(tau*t)
    b = wave if clip=='idle' else 0
    w = wave if clip=='walk' else 0
    def ease(a,b):
        u = max(0,min(1,(t-a)/(b-a)))
        return u*u*(3-2*u)
    def pulse(a,b,c):
        return ease(a,b)-ease(b,c) if clip=='attack' else 0
    pull = pulse(0,.31,.47)
    cut = pulse(.31,.5,.96)
    snap = pulse(.37,.54,.87)
    hit = ease(0,.14)-ease(.14,1) if clip=='hit' else 0
    fall = ease(.08,.69) if clip=='death' else 0
    settle = ease(.69,.78)-ease(.78,.93) if clip=='death' else 0
    p = {
        'Hips':(-90*fall+5*settle,0,0,2*w,7*pull-22*cut+9*fall,1.6*b+3*w*w-5*pull-6*cut-36*fall),
        'Body':(4*b-9*pull+11*cut-18*hit+-10*fall,0,8*w+35*pull-35*cut-13*hit),
        'Rags':(8*w-12*cut,0,4*w),
        'Head':(-5*b+8*pull-9*cut-12*hit+-13*fall,6*b+11*hit+28*fall,7*b-6*w-24*pull+26*cut),
        'Jaw':(5*b-6*w*w-17*pull-24*cut-22*hit-14*fall,0,0),
        'ArmR':(17*w-24*pull-47*cut-24*hit+26*fall,-15*pull,-12*cut),
        'WristR':(-5*b-27*pull+32*cut+34*fall,0,-18*cut),
        'Sword':(9*b-11*w+12*pull-58*fall,-15*pull+26*snap,-32*snap),
        'ArmL':(-23*w-44*pull+38*cut-25*hit+24*fall,10*pull,0),
        'WristL':(-8*b-15*pull+31*fall,0,9*cut),
        'HandL':(12*b+17*w+20*cut,0,0)}
    for s,side in sides:
        lift = max(0,s*cos(tau*t)) if clip=='walk' else 0
        reach = -29*w*s-16*cut
        bend = 23*lift+7*pull+5*cut-31*fall
        p['Thigh'+side] = (reach-bend+9*fall,-s*16*fall,0)
        p['Calf'+side] = (2*bend,0,0)
        p['Foot'+side] = (-reach-bend+13*lift,0,0)
    return p
