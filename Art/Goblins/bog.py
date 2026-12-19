skin, pale, shade = '75aa72', 'aece7c', '367866'
ink, hide, leather = '272039', '543037', 'a65336'
bone, rope, brass = 'ffebba', 'e4ac68', 'f18c31'


def bulb(x, y, z, w, d, h, color, sides=8):
    loft([(z+h*a, w*r, d*r, x, y) for a,r in
          [(-1,.37),(-.52,.88),(.16,1),(.72,.74),(1,.32)]], [color]*4, sides)


part('Root', (0,0,0))
loft([(29,20,13),(39,18,14),(46,16,13)], ['472740','78353c'])
loft([(41,18,15),(47,18,15)], [hide])
box(0,-15,44,10,3,7,brass)
box(0,-17,44,6,1,4,hide)
for s in (-1,1):
    for i in range(3):
        x = s*(4+i*6)
        rod((x,-14+i*2,41),(x+s*2,-16+i*2,30+i*3),3,.25,
            [leather,'cb6834',hide][i],4)
part('Hips', (0,1,39), 'Root')
for s in (-1,1):
    rod((10*s,0,37),(17*s,-6,21),9,7,'382838',8)
    bulb(17*s,-6,21,7,7,7,skin)
    part('Thigh'+str(s), (10*s,0,36), 'Hips')
    rod((17*s,-6,21),(18*s,1,5),6,4,shade)
    for i in range(3):
        rod((18*s,-i*1.6,8+i*3),(18*s,-i*1.6-1.6,11+i*3),5+i*.55,5.6+i*.55,[hide,leather,rope][i])
    part('Shin'+str(s), (17*s,-6,21), 'Thigh'+str(s))
    loft([(0,8,10,19*s,-4),(4,8,10,19*s,-4),(9,5,6,18*s,0)], [shade,skin],8)
    for i in range(3):
        x = s*(14+5*i)
        bulb(x,-13+i,3,3,5,3,skin,6)
        rod((x,-16+i,3),(x,-20+i,.8),2,.15,bone,5)
    part('Foot'+str(s), (18*s,1,5), 'Shin'+str(s))

loft([(44,16,13),(57,20,15,0,2),(72,26,18,0,4),(84,18,15,0,6),(90,8,9,0,4)],
     ['64323a','813939',shade,skin])
rod((-15,-10,47),(14,-14,70),4,4,leather,5)
for i in range(7):
    x = i*4-12
    rod((x,-15,65+abs(x)*.25),(x,-18,54+abs(x)*.45),2.3,.25,brass if i==3 else bone,5)
part('Back', (0,1,45), 'Hips')

for j,(top,bottom,radius) in enumerate([(77,29,25),(80,44,29),(85,56,31)]):
    loft([(bottom+9,radius-3,radius-4,0,9),(top,17,14,0,6)],['1d453d'],12)
    for i in range(-5,6):
        a = i*.38 + j*.07
        def leaf(u,r,z):
            return (math.sin(u)*r,8+math.cos(u)*r,z)
        l = leaf(a-.23,radius-2,bottom+15)
        r = leaf(a+.23,radius-2,bottom+15)
        k = leaf(a,radius+2,bottom+12)
        p = leaf(a,15,top)
        q = leaf(a+.08,radius+1,bottom+((i*7+j)%5)+abs(i)*2)
        colors = [('163b39','25594c'),('2c6346','508242'),('678d38','a3b93f')][j]
        for edge,c in zip([l,r],colors):
            patch((p,edge,k),c)
            patch((q,edge,k),c)
part('Mantle',(0,7,78),'Back')
for s in (-1,1):
    rod((21*s,0,72),(32*s,0,49),9,6,skin,8)
    bulb(24*s,0,70,12,13,9,'44703c')
    for i in range(4):
        rod(((19+4*i)*s,-8,76),((23+5*i)*s,-11,61+i%2*4),5,.25,
            ['638936','acc344','84a52f','426943'][i],5)
    part('Arm'+str(s), (22*s,0,70), 'Back')
    rod((32*s,0,49),(37*s,-19,44),7,5,skin,8)
    for i in range(3):
        rod(((33+i)*s,-4-i*4,48-i),((34+i)*s,-8-i*4,47-i),7.8-i*.3,7.5-i*.3,[leather,hide,rope][i],8)
    part('Forearm'+str(s), (32*s,0,49), 'Arm'+str(s))
    bulb(38*s,-21,44,7,6,7,skin)
    for i in range(3):
        if s==1:
            rod((42+i,-23,41+3*i),(35+i,-26,41+3*i),2.2,1.9,pale)
        else:
            x = -43+4*i
            rod((x,-23,44),(x,-26,34+i),2.6,1.7,skin)
            rod((x,-26,34+i),(x+1,-29,32+i),1.75,.1,bone)
    rod((34*s,-21,48),(31*s,-26,43),3,2,skin)
    part('Hand'+str(s), (37*s,-19,44), 'Forearm'+str(s))

rod((32,-19,31),(49,-23,65),3,4,hide,7)
rod((47,-23,61),(62,-26,96),4,7,'794336',7)
rod((49,-24,63),(63,-23,73),4,2,leather)
rod((56,-24,79),(47,-23,90),5,1.5,hide)
for i in range(4):
    rod((42+i,-22,51+2*i),(43+i,-22,53+2*i),4.3,4.4,[rope,leather][i%2])
bulb(32,-19,31,5,5,4,leather)
loft([(69,7,7,53,-26),(76,14,11,56,-26),(89,15,13,60,-26),
      (99,12,10,65,-26),(104,7,6,66,-25)],['39334b','535269','73768a','a2a4ac'],7)
for i in range(3):
    rod((46+i*3,-36,84-i*4),(73+i,-37,95-i*4),1.65,1.6,rope)
    rod((49+i*3,-37,94),(65+i*3,-38,75),1.6,1.65,'bf7440')
    rod((46,-34,80+i*4),(46,-17,80+i*4),1.6,1.6,rope)
    rod((74,-36,83+i*4),(74,-18,83+i*4),1.6,1.6,rope)
    rod((46,-16,80+i*4),(74,-15,83+i*4),1.6,1.6,rope)
bulb(59,-40,85,4,2,4,hide,6)
part('Maul',(38,-21,44),'Hand1')

loft([(69,10,9,0,-18),(76,16,14,0,-17),(87,21,16,0,-14),
      (101,20,16,0,-13),(110,13,11,0,-12)],[shade,skin,skin,shade],12)
bulb(0,-29,77,13,6,5,pale)
bulb(0,-34,79,12,2,3,ink)
for s in (-1,1):
    bulb(15*s,-26,85,6,4,4,pale,6)
    bulb(10*s,-29,92,9.5,5,9,ink,10)
    bulb(10*s,-31,92,7.8,5,7.7,'ff8918',10)
    bulb(9.5*s,-34,92,6,3,6,'ffd73f')
    bulb(8.7*s,-36,92,1.8,1.6,5,ink,6)
    bulb(8.7*s-1,-37.4,94,1.15,.7,1.25,'ffffdf',6)
    rod((2*s,-35,96),(20*s,-29,104),3.7,2,shade,5)
    rod((3*s,-36,97),(19*s,-30,104),2,1,pale,5)
    rod((9*s,-35,77),(11*s,-37,85+s),2.3,.15,bone,5)
    rod((5*s,-36,81),(5*s,-36,78),1.3,.15,bone,5)
    for i in range(3):
        bulb((14+i*2)*s,-30+i,84+i%2*2,.85,.7,.9,'eed769',5)
loft([(81,3,3,0,-35),(85,6,6,0,-35),(90,3,4,0,-33),(96,2,2,0,-30)],
     [shade,skin,pale],7)
for s in (-1,1):
    bulb(3*s,-39,84,1.2,.9,1,shade,5)
part('Head',(0,-6,79),'Back')
for s in (-1,1):
    a,b,c,d,e,f,g = [(s*x,y,z) for x,y,z in [(16,-16,100),(37,-10,96),(47,-9,75),
        (31,-14,85),(17,-19,82),(29,-21,92),(29,-7,91)]]
    for u,v in [(a,b),(b,c),(c,d),(d,e),(e,a)]:
        patch((u,v,f),skin if u in (a,b) else shade)
        patch((u,v,g),shade)
    patch(((21*s,-21,96),(35*s,-18,94),(43*s,-13,81),(30*s,-22,89),(21*s,-21,86)),'cf7660')
    bulb(31*s,-16,85,2,2,2,brass)
    rod((31*s,-16,84),(31*s,-16,77),1.7,.1,bone)
    part('Ear'+str(s),(18*s,-13,92),'Head')

profiles = [(18,102,0),(35,104,0),(36,108,0),(29,120,-2),(18,129,-4),(7,133,-5)]
for i in range(16):
    def cap_point(j,u):
        r,z,x = profiles[j]
        a = (i+u)*math.tau/16
        return Vector((x+r*math.sin(a),-13-r*.9*math.cos(a),z+r*.09*math.sin(a+.4)))
    for j,color in enumerate(['edb77b','ffcd94','bd233d','e63839','f35439']):
        a,b,c,d = cap_point(j,0),cap_point(j,1),cap_point(j+1,1),cap_point(j+1,0)
        poly((a,b,c,d),color)
        if j==0:
            rod((a+b)*.5,(c+d)*.5,1.3,.7,'fff0bf',4)
        if j>=2 and (i+2*j)%3==0:
            center = (a+b+c+d)*.25
            u,v = (b-a+c-d).normalized(),(d-a+c-b).normalized()
            n = u.cross(v).normalized()
            size = [2.4,4.2,3.3,1.8][(i+j)%4]
            rod(center-n*1.1,center+n*.85,size*1.12,size,'ffdfab',7)
    poly((d,c,(-5,-13,134)),'f35439')
part('Cap',(0,-13,104),'Head')


def pose(clip,t):
    wave = math.sin(math.tau*t)
    rise = math.sin(math.pi*t)**2
    p = {}
    if clip=='idle':
        p['Back'] = (2*wave,0,2*wave,0,0,wave)
        p['Head'] = (-3*wave,2*wave,-5*wave)
        p['Maul'] = (4*wave,-3*wave,0)
        p['Cap'] = (0,-2*wave,0)
        for s in (-1,1):
            p['Ear'+str(s)] = (0,s*5*wave,0)
            p['Arm'+str(s)] = (3*s*wave,0,0)
    if clip=='walk':
        p['Hips'] = (0,0,6*wave,2*wave,0,3*wave**2)
        p['Back'] = (6+3*wave**2,4*wave,-14*wave)
        p['Head'] = (-6,0,8*wave)
        p['Mantle'] = (-9*wave**2,0,5*wave)
        p['Cap'] = (3*math.sin(2*math.tau*t),0,0)
        for s in (-1,1):
            k = str(s)
            lift = max(0,-s*math.cos(math.tau*t))
            p['Thigh'+k] = (s*32*wave-22*lift,0,0)
            p['Shin'+k] = (38*lift,0,0)
            p['Foot'+k] = (-s*32*wave-16*lift,0,0)
            p['Arm'+k] = (-s*18*wave,0,0)
            p['Ear'+k] = (0,7*s*wave**2,0)
    if clip=='attack':
        def ease(a,b):
            f = min(1,max(0,(t-a)/(b-a)))
            return f*f*(3-2*f)
        wind = ease(0,.29)-ease(.29,.50)
        slam = ease(.29,.50)-ease(.56,1)
        p['Back'] = (-19*wind+24*slam,0,27*wind-22*slam)
        p['Head'] = (16*wind-17*slam,0,-18*wind+13*slam)
        p['Arm1'] = (-133*wind-83*slam,-24*wind-12*slam,0)
        p['Forearm1'] = (18*wind+28*slam,0,0)
        p['Maul'] = (86*wind+131*slam,-20*wind,0)
        p['Arm-1'] = (-35*wind+51*slam,22*rise,0)
        p['Mantle'] = (-20*slam,0,0)
        p['Cap'] = (7*slam,0,0)
    if clip=='hit':
        recoil = math.sin(math.pi*t)*(1-t)*1.6
        p['Back'] = (-26*recoil,-15*recoil,12*recoil)
        p['Head'] = (-19*recoil,0,-25*recoil)
        p['Arm1'] = (17*rise,-30*rise,0)
        p['Arm-1'] = (-32*rise,22*rise,0)
        p['Maul'] = (-34*rise,0,0)
    if clip=='death':
        f = min(1,t/.72)
        fall = f*f*(3-2*f)
        p['Hips'] = (-81*fall,0,0,0,10*fall,-16*fall)
        p['Back'] = (-12*rise,0,-8*fall)
        p['Head'] = (9*fall,0,20*fall)
        p['Mantle'] = (-24*fall,0,0)
        p['Arm1'] = (55*fall,-37*fall,0)
        p['Arm-1'] = (51*fall,52*fall,0)
        p['Maul'] = (-72*fall,33*fall,0)
        p['Cap'] = (14*fall,0,0)
        for s in (-1,1):
            p['Thigh'+str(s)] = (29*fall-16*rise,-15*s*fall,0)
            p['Shin'+str(s)] = (32*rise,0,0)
    return p
