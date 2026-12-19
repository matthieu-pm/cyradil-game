skin, mint, shade = '45a183', '76c398', '23625b'
coal, belt, hide, trim = '282033', '593038', '87463b', 'd7834d'
night, iris, silk = '352551', '654299', 'aa62ae'
bone, gold = 'ffe4ad', 'ffb444'

part('Root',(0,0,0))
loft([(36,15,11),(44,14,10),(49,12,9)],[night,coal])
loft([(43,16,12),(48,15,11)],[belt])
box(0,-11,46,9,2,7,gold)
box(0,-12,46,5,2,4,coal)
box(-12,-9,43,9,6,9,hide)
box(-12,-10,46,10,7,4,trim)
for x,z in [(-6,29),(0,23),(6,31)]:
    patch([(x-4,-12,44),(x,-15,z),(x+4,-12,44)],iris if x else silk)
part('Hips',(0,0,43),'Root')

loft([(47,12,9),(56,11,8),(70,19,12,0,-2),(75,17,10,0,-4),(81,9,8,0,-7)],
     [coal,night,'49336b',shade])
for y in [-1,1]:
    rod((-14,11*y,72),(10,7*y,49),3,2.4,hide,4)
rod((-6,-12,65),(-2,-12,61),3,3,gold,4)
loft([(72,13,12,0,-6),(77,23,19,0,-6),(81,24,20,0,-7),(87,19,17,0,-8)],
     [night,iris,silk])
patch([(-19,-20,81),(3,-24,67),(21,-19,82),(0,-29,78)],iris)
rod((-17,-20,80),(2,-25,70),1.9,1,silk,4)
part('Chest',(0,0,48),'Hips')
for i in [0,1]:
    a=(-12,7,83-i*5)
    b=(-15,7,76-i*6)
    c=(-31,30,89-i*16)
    d=(-31,28,77-i*12)
    e=(-46+i*10,54,78-i*23)
    patch([a,b,d],night)
    patch([a,d,c],iris)
    patch([d,e,c],iris if i else silk)
    patch([d,(-42,45,65-i*17),(-36,38,81-i*16)],iris)
part('Streamers',(-12,8,80),'Chest')

loft([(81,10,11,0,-12),(89,19,16,0,-11),(106,22,18,0,-10),
      (116,17,15,0,-8),(124,7,9,0,-3),(127,1,1,0,3)],
     [night,night,iris,'8053a3',silk],12)
loft([(82,8,7,0,-22),(89,15,12,0,-19),(98,18,14,0,-17),
      (109,16,13,0,-16),(115,9,8,0,-15)],[shade,skin,skin,mint],12)
for s in [-1,1]:
    def face(points,col):
        patch([(x*s,y,z) for x,y,z in points],col)
    base=(16*s,-12,105)
    tip=(42*s,-4,115)
    rod((15*s,-11,100),tip,8,0.12,skin,5)
    face([(18,-19,105),(21,-17,96),(41,-5,114)],shade)
    face([(19,-19.3,103),(22,-17,98),(35,-9,110)],'cf7763')
    rod((0,-26,115),(14*s,-25,108),3,3,iris,5)
    rod((14*s,-25,108),(19*s,-21,92),3,2,night)
    face([(1,-32,101),(16,-26,106),(12,-28,95),(4,-32,94)],coal)
    face([(2,-32.3,100),(14,-27.5,104),(11,-29,96),(5,-32,96)],'ffd344')
    rod((7*s,-31.6,96),(8*s,-31.4,101),.8,1.3,coal,5)
    rod((2*s,-32,102),(16*s,-26,107),2.3,1,shade,5)
    face([(3,-32,94),(15,-27,96),(13,-26,90)],mint)
    face([(0,-32,90),(13,-28,92+s),(9,-30,87),(0,-32,86)],coal)
    rod((9*s,-30,87),(11*s,-30,94),2,0.12,bone)
    rod((4*s,-32,90),(5*s,-32,87),1.3,0.12,bone)
loft([(91,1,2,0,-37),(94,5,6,0,-33),(103,2,2,0,-30)],[skin,mint],5)
for x in [24,28]:
    rod((x,-14,99+x-24),(x,-14,92+x-24),1.3,1,gold)
part('Head',(0,-9,81),'Chest')

for s,k in [(1,'R'),(-1,'L')]:
    rod((8*s,0,42),(16*s,-8,24),8,6,coal)
    rod((13*s,-6,30),(15*s,-7,26),7,6,hide)
    part('Thigh'+k,(9*s,0,41),'Hips')
    rod((16*s,-8,25),(17*s,1,6),5,4,skin)
    rod((16*s,-8,25),(16*s,-6,20),6,5,belt)
    rod((16*s,-6,20),(17*s,-1,10),5.4,4,hide)
    rod((16*s,-4,16),(16.5*s,-3,14),5.5,5.3,trim)
    loft([(0,7,11,18*s,-4),(2,7,11,18*s,-4),(6,6,9,18*s,-4),(10,5,5,17*s,0)],
         [coal,belt,hide],8)
    part('Shin'+k,(16*s,-8,24),'Thigh'+k)
    rod((17*s,-4,71),(29*s,0,54),6,4.5,skin)
    rod((17*s,-4,71),(22*s,-2,64),7,7,night)
    rod((22*s,-2,64),(23*s,-2,62),7,6.8,silk)
    if s==1:
        loft([(66,10,10,21,-4),(71,9,10,21,-4),(77,5,6,20,-4)],[hide,belt],8)
        for x in [20,26]:
            rod((x,-6,74),(x+4,-7,82-(x-20)),2.5,0.12,bone)
    part('Arm'+k,(18*s,-4,71),'Chest')
    y,z=(-22,47) if s==1 else (-14,37)
    rod((29*s,0,54),(32*s,y,z),5.5,4,skin)
    rod((30*s,.24*y,54+.24*(z-54)),(32*s,.9*y,54+.9*(z-54)),6,4.6,belt)
    for f in [.3,.67,.85]:
        rod((31*s,y*f,54+f*(z-54)),(31*s,y*(f+.09),54+(f+.09)*(z-54)),6,6,trim)
    box(32*s,y,z,9,10,9,shade)
    for i in [-1,0,1]:
        a=(33*s,y+i*3,z+2)
        b=(37*s,y+i*3,z-3)
        rod(a,b,2,1.7,skin)
        rod(b,(34*s,y+i*3,z-(6 if s==1 else 10)),1.8,.7,mint)
    rod((29*s,y+2,z+2),(31*s,y-5,z+4),2.5,2,mint)
    part('Wrist'+k,(29*s,0,54),'Arm'+k)

rod((32,-12,37),(32,-30,55),2.3,2.3,coal)
rod((32,-12,37),(32,-10,35),4,3,gold)
rod((29,-38,47),(35,-24,61),2,2.8,trim)
rod((32,-30,55),(32,-34,59),4,5,gold,7)
edge=[(-32,56),(-39,58),(-52,66),(-55,72),(-57,69),(-68,78),(-82,100),
      (-65,91),(-61,85),(-62,90),(-55,84),(-57,80),(-49,81),(-44,72),(-33,60)]
for s in [-1,1]:
    ridge=[(32+s*2,-36,60),(34+s*2,-53,75),(36+s*2,-66,85)]
    for i,a in enumerate(edge):
        b=edge[(i+1)%len(edge)]
        j=0 if i in (0,1,13,14) else 2 if 5<=i<=9 else 1
        def blade(p):
            return (32+(-32-p[0])*.13,*p)
        patch([blade(a),blade(b),ridge[j]],'d6f5eb' if i<7 else '68778a')
        if i in (1,5,9,12):
            q=0 if i in (1,12) else 2
            patch([blade(b),ridge[1],ridge[q]],'9cbdca' if i<7 else '495066')
part('Sabre',(32,-22,47),'WristR')


def pose(clip,t):
    wave=math.sin(math.tau*t)
    step=wave if clip=='walk' else 0
    pulse=math.sin(math.pi*t)
    wind=math.sin(math.pi*min(t/.4,1)) if clip=='attack' else 0
    cut=max(0,1-abs(t-.5)/.19)**2 if clip=='attack' else 0
    hit=pulse if clip=='hit' else 0
    fall=min(1,t*1.35)**2 if clip=='death' else 0
    breath=wave if clip=='idle' else 0
    p={'Root':(68*fall,0,0,0,-18*cut+10*hit,29*fall+3*abs(step)),
       'Chest':(3*breath+6*wind-17*cut+22*hit,8*step+12*cut,10*step+42*wind-52*cut),
       'Head':(-2*breath+11*cut+16*hit,-9*wind+10*hit,-9*step-33*wind+26*cut+6*breath),
       'Streamers':(9*breath+18*abs(step)+30*cut-62*fall,0,20*step-35*wind+23*fall),
       'Sabre':(-23*cut+18*wind-10*fall,9*step+12*(1-fall),39+58*fall-44*cut)}
    for s,k in [(1,'R'),(-1,'L')]:
        p['Thigh'+k]=(29*s*step+20*fall,4*s*fall,0)
        p['Shin'+k]=(29*max(0,s*step),0,0)
        p['Arm'+k]=(22*s*step+s*(15*wind-24*cut)-23*hit+10*fall,s*(13*wind-35*fall+6*breath),s*(26*wind-10*cut))
        p['Wrist'+k]=(-11*abs(step)-27*wind+15*cut+3*breath,0,0)
    return p
