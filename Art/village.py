import bpy
import math
import random
import sys
from pathlib import Path
from mathutils import Vector

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
from blocks import scene, box, block, mesh, crest, verts, pick, rand, dark, oak, iron, brass, gold, teal
from export import export
import highlands

scene.name = 'Village'
random.seed(872)
timber = ['724635','804c34','925637','6c4033','9e603b']
rock = ['86827a','888884','9d9588','a49683','797b7c','787675']
ashlar = ['b4ae98','a89d89','968d7b','c3b295']
brick = ['a75337','ba5838','d07345','be6141','a04935']
tile = ['3f535f','485c6a','445664','516576','4a6171']
leaves = ['3c653b','618032','92a33e','507336','779440']
beamwood = '462e2a'
coal = '28232b'
cream = 'e4cc98'
aqua = '28716c'
sides = (-1,1)


def beam(a,b,w,color,depth=None):
    a,b = Vector(a),Vector(b)
    axis = b-a
    rotation = axis.to_track_quat('Z','Y')
    box(0,0,0,w,depth or w,axis.length+1,color)
    verts[-8:] = [tuple(rotation @ Vector(v)+(a+b)*.5) for v in verts[-8:]]


def lantern(x,y,z):
    box(x,y,z,24,24,38,'ffbd4e')
    box(x,y-12,z,15,2,27,'fff0a1')
    for s in sides:
        box(x+s*12,y,z,4,26,44,iron)
        box(x,y,z+22*s,33,32,8,iron)
    box(x,y,z+32,15,16,12,brass)
    box(x,y+17,z+47,9,47,10,iron)


def entrance(x,y):
    box(x,y,140,317,42,280,coal)
    for i in range(-6,6):
        h = 232+int(5.5-abs(i+.5))*9
        box(x+22*i+11,y-22,h/2,20,12,h,pick(oak))
    for s in sides:
        for i in range(6):
            box(x+s*152,y-14,i*39+19,40,60,37,pick(ashlar))
        for i in range(5):
            box(x+s*(142-29*i),y-15,245+15*i,37,59,48,pick(ashlar))
        for z in [38,199]:
            box(x+91*s,y-30,z,86,10,16,iron)
            for i in [62,111]:
                box(x+i*s,y-36,z,7,5,7,brass)
        box(x+s*6,y-30,130,8,9,260,beamwood)
        box(x+s*26,y-40,102,12,14,30,gold)
        lantern(x+199*s,y-45,175)
    box(x,y-26,305,40,60,55,brass)
    box(x,y-34,175,88,9,92,teal)
    crest(x,y-41,177,9)
    for i in range(-3,4):
        box(x+i*53,y-54,5,52,80,10,pick(ashlar))


entrance(0,0)
mesh('HallDoor',hidden=True)


def ivy(x,y,z,length):
    for strand in range(rand(3,6)):
        a = x+rand(-43,43)
        for i in range(rand(3,length)):
            a += rand(-7,7)
            box(a,y-rand(0,6),z-i*15,rand(14,32),15,18,pick(leaves))


def window(x,y,z,lit=False,boarded=False):
    box(x,y,z,110,15,126,beamwood)
    for i in sides:
        for j in sides:
            pane = pick(['ffcc64','ffad42']) if lit else pick(['375263','223343','41606b'])
            box(x+i*21,y-9,z+j*26,36,6,46,pane)
        box(x+i*61,y-8,z,14,24,124,pick(timber))
        box(x,y-10,z+i*61,144,36,14,pick(timber))
    if boarded:
        for s in sides:
            beam((x-70,y-31,z+37*s),(x+70,y-31,z-40*s),16,pick(timber))
    else:
        for s in sides:
            for i in range(3):
                box(x+s*(78+i*12),y,z,11,13,105,aqua if lit else pick(timber))
            for h in [-35,35]:
                box(x+s*90,y-9,z+h,43,9,10,iron)


def rubble(x,y,n,radius):
    for _ in range(n):
        size = rand(12,46)
        box(x+rand(-radius,radius),y+rand(-radius,radius),size*.29,size,rand(13,40),size*.67,pick(rock+brick))


def roof(x,y,z,width,depth,colors,damage=0):
    half = width/2+45
    rows = math.ceil(half/31)
    pitch = 0.79
    front = y-depth/2-50
    for s in sides:
        for i in range(0, int(depth)+80, 119):
            end = half if damage < 2 or s < 0 else half*.6
            beam((x,front+i,z+half*pitch),(x+s*end,front+i,z+(half-end)*pitch),21,beamwood)
        for i in range(rows):
            step = half/rows
            u = step*(i+.5)
            level = z+(half-u)*pitch
            box(x+s*u,front+12,level,step+1,36,34,beamwood)
            box(x+s*u,front-7,level+9,step+1,6,13,pick(timber))
            for j in range(math.ceil((depth+100)/55)):
                if damage and s==1 and (i-rows*.58)**2+(j-4)**2 < damage*10+rand(-4,4):
                    continue
                if damage==2 and j<6 and i>rows*.65:
                    continue
                color = pick(leaves) if rand(0,28)<damage else pick(colors)
                box(x+s*u,front+27+j*55,level+21+rand(-2,1),step+1,54,30,color)
        box(x+s*(half-12),y,z-8,32,depth+110,32,beamwood)
    for j in range(math.ceil((depth+100)/45)):
        box(x,front+22+j*45,z+half*pitch+24,48,44,32,pick(colors))


def chimney(x,y,z):
    for i in range(7):
        box(x+(-1)**i*5,y,z+i*31,78,79,30,pick(rock))
        box(x+(-1)**i*21,y-42,z+i*31,31,9,24,pick(ashlar))
    box(x,y,z+215,107,103,23,'554340')
    box(x,y,z+232,64,64,17,coal)


def barrel(x,y,z=0):
    for i in range(12):
        t=i*math.pi/6
        box(x+34*math.sin(t),y+34*math.cos(t),z+44,17,16,85,pick(timber))
    box(x,y,z+78,56,56,8,oak[0])
    for h in [17,67]:
        for i in range(12):
            t=i*math.pi/6
            box(x+36*math.sin(t),y+36*math.cos(t),z+h,19,18,9,iron)


def cottage(x,y,name,damage,smith=False):
    w,d,h=760,660,312
    block(x,y+d/2,w,d,400)
    box(x,y+d/2,20,w,d,40,beamwood)
    for i in range(-5,6):
        box(x+i*68,y,32,67,48,62,pick(rock))
    rng = random.Random(x+y)
    for i in range(-5,6):
        box(x+i*68,y+d,44,67,48,88,rng.choice(rock))
    for i in range(16):
        for j in range(4):
            box(x-270+j*180,y+30+i*40,41,178,38,5,rng.choice(timber))
    for side in sides:
        for i in range(9):
            box(x+side*366,y+40+72*i,41,34,71,81,rng.choice(rock))
        for i in range(3):
            box(x+side*360,y+20+310*i,73,28,34,137,beamwood)
    for i in range(5):
        box(x+193,y+420+i*32,93,207,31,16,timber[i])
    for side in sides:
        for j in [420,545]:
            box(x+193+side*87,y+j,67,18,18,57,beamwood)
    barrel(x-241,y+548,41)
    barrel(x-156,y+566,41)
    if damage:
        beam((x-99,y+385,51),(x+186,y+167,58),22,beamwood)
        beam((x-73,y+289,68),(x+106,y+489,93),18,oak[1])
        for i in range(24):
            box(x+rng.randint(-94,107),y+rng.randint(218,511),57,32,28,28,rng.choice(rock))
    mesh(name+'Base')
    box(x,y+d/2,178,w-18,d-10,265,'b99974' if not smith else '736463')
    for s in sides:
        for i in range(2):
            box(x+s*(374-i*229),y,183,28,47,275,beamwood)
        box(x+s*372,y+d/2,294,32,d,36,beamwood)
        for j in [0,220,440,650]:
            box(x+s*374,y+j,180,28,25,270,beamwood)
        for j in range(3):
            beam((x+s*380,y+j*220,70),(x+s*380,y+(j+1)*220,275),20,beamwood)
        beam((x+s*350,y-13,242),(x+s*284,y-13,300),21,beamwood)
        window(x+s*250,y-10,168,damage==0 and not smith,damage>0)
    for z in [64,285]:
        box(x,y-8,z,w,33,25,beamwood)
    for i in range(-10,11):
        height=32+(10-abs(i))*28
        box(x+36*i,y+14,h+height/2,36,36,height,cream if i%4 else beamwood)
    window(x,y-8,415,damage==0 and not smith,damage>0)
    box(x,y-8,113,177,49,226,beamwood)
    for i in range(-4,5):
        box(x+i*16,y-36,103,15,12,204,pick(timber) if damage else aqua)
    for z in [26,177]:
        box(x,y-46,z,156,10,14,iron)
    box(x+43,y-55,103,13,16,19,gold)
    lantern(x-112,y-56,181)
    box(x,y-70,6,214,99,13,pick(ashlar))
    if smith or name=='South':
        box(x-202,y-76,289,17,173,16,beamwood)
        for dx in [-31,31]:
            box(x-202+dx,y-153,260,5,6,62,iron)
        box(x-202,y-153,207,113,18,81,beamwood)
        if smith:
            box(x-202,y-165,202,13,7,48,brass)
            box(x-202,y-165,223,56,7,21,cream)
        else:
            box(x-202,y-165,206,64,7,26,'d99b58')
            box(x-202,y-165,221,47,7,10,cream)
            for dx in [-16,0,16]:
                box(x-202+dx,y-170,215,5,6,14,oak[0])
    roof(x,y+d/2,h,w,d,tile if smith or damage==1 else brick,damage)
    chimney(x-210,y+456,481)
    ivy(x-314,y-39,301,14)
    ivy(x+161,y-40,309,9)
    if damage:
        rubble(x+265,y-86,28,85)
        beam((x+180,y-147,14),(x+338,y-58,181),18,pick(timber))
        block(x+278,y-68,179,156,65)
        for i in range(26):
            box(x+rand(75,313),y+rand(30,302),349+rand(0,40),65,36,36,pick(rock+timber))
    else:
        barrel(x+293,y-76)
        block(x+293,y-76,80,80,90)
    mesh(name)


def guildhall():
    block(0,1960,1810,1000,620)
    rng = random.Random(115)
    box(0,1960,15,1800,982,30,beamwood)
    for i in range(21):
        box(0,1490+i*47,31,1770,45,5,rng.choice(timber))
    for side in sides:
        for i in range(19):
            box(side*883,1514+i*50,49,46,49,97,rng.choice(rock))
            box(i*93-837,1960+side*473,49,92,44,97,rng.choice(rock))
    mesh('GuildBase')
    box(0,1960,227,1800,982,452,'6c6766')
    for i in range(-10,11):
        for j in range(9):
            box(i*85+(j%2)*20,1465,j*47+24,84,38,46,pick(rock))
    for s in sides:
        x = 660*s
        roof(x,1950,467,470,988,tile,1 if s==1 else 0)
        box(x,1462,485,470,41,131,beamwood)
        for dx in [-99,99]:
            window(x+dx,1429,214,True)
        for dx in [-210,210]:
            box(x+dx,1430,226,47,82,450,beamwood)
            for z in [45,378,443]:
                box(x+dx,1430,z,79,103,59,pick(ashlar))
        for i in range(5):
            box(x,1461,555+22*i,405-i*76,41,25,beamwood)
        ivy(x+s*162,1375,436,21)
        chimney(x,2060,613)
        box(s*332,1409,295,54,110,590,beamwood)
        box(s*332,1407,64,100,150,129,pick(ashlar))
        for i in range(-3,4):
            length=238-abs(i)*15-rand(0,29)
            box(s*332+i*21,1345,490-length/2,22,10,length,teal if abs(i)<3 else brass)
        crest(s*332,1335,391,14)
        rubble(552*s,1304,14,79)
    box(0,1970,507,820,1030,174,beamwood)
    for i in range(-9,10):
        height = 49+int(9-abs(i))*32
        box(i*44,1970,581+height/2,44,1060,height,cream if i%3 else beamwood)
    roof(0,1960,580,822,1070,tile,1)
    for s in sides:
        beam((0,1408,579),(360*s,1408,802),32,beamwood)
    box(0,1405,500,864,56,39,timber[0])
    box(0,1400,422,286,54,128,beamwood)
    box(0,1369,422,256,14,106,teal)
    crest(0,1356,418,12)
    for s in sides:
        box(s*90,1355,423,59,12,7,brass)
    entrance(0,1422)
    block(0,1424,504,102,360)
    mesh('Guild')


def fence(x,y,count,dx,dy):
    for i in range(count+1):
        a,b=x+dx*i,y+dy*i
        height=rand(74,108)
        box(a,b,height/2,21,21,height,pick(timber))
        box(a,b,height,26,26,8,beamwood)
        if i<count:
            for z in [35,70]:
                if rand(0,10)==0:
                    continue
                beam((a,b,z),(a+dx,b+dy,z if rand(0,6) else 12),14,pick(timber))
    block(x+count*dx/2,y+count*dy/2,abs(dx*count)+23,abs(dy*count)+23,86)


def well():
    for i in range(16):
        t=i*math.pi/8
        for j in range(4):
            a=t+(j%2)*math.pi/16
            u,v=math.sin(a),math.cos(a)
            beam((u*116-v*23,v*116+u*23,14+j*27),(u*116+v*23,v*116-u*23,14+j*27),26,
                 pick(rock if j<3 else ashlar),38)
    for i in range(-5,6):
        box(i*18,0,50,18,2*math.sqrt(101**2-(i*18)**2),8,'2a797a')
    for s in sides:
        box(147*s,0,136,24,29,270,beamwood)
        box(147*s,0,59,42,45,114,pick(rock))
        beam((s*147,0,176),(s*84,0,248),16,timber[1])
    box(0,0,257,353,35,27,pick(timber))
    box(0,0,190,374,19,19,pick(oak))
    for i in range(-4,5):
        box(i*8,0,190,7,31,31,'c79558')
    box(0,-12,154,6,6,80,cream)
    box(183,0,164,10,13,64,iron)
    box(201,0,133,44,13,13,iron)
    for i in range(-2,3):
        box(i*10,-14,105,9,47,58,pick(timber))
    for z in [87,125]:
        box(0,-14,z,53,52,6,iron)
    ivy(-109,-93,107,6)
    block(0,0,292,257,120)
    mesh('Well')


guildhall()
cottage(-1540,953,'West',2)
cottage(1540,953,'Home',0)
cottage(-1530,-298,'Forge',0,True)
cottage(1240,-1390,'South',1)
well()


def stall(x,y,cloth,broken,index):
    for i in sides:
        for j in sides:
            h = 98 if broken and i==1 else 235
            box(x+i*164,y+j*92,h/2,16,16,h,beamwood)
    for i in range(-5,6):
        a=x+i*34
        color=cloth if i%2 else cream
        if broken and i>1:
            beam((a,y-86,42),(a+64,y+69,81),24,pick(timber))
            continue
        sag=(i+5)*17 if broken else 0
        for j in range(9):
            box(a,y-120+j*30,221+12*(4-abs(j-4))-sag,34,32,14,color)
        box(a,y-129,204-sag,34,12,32 if i%3 else 22,color)
    mesh(f'Canopy{index}')
    for i in range(4):
        box(x,y-91,16+i*21,344,60,19,pick(oak))
    box(x,y-91,89,372,89,11,beamwood)
    for i in range(3 if not broken else 1):
        a=x-111+i*102
        for j in sides:
            box(a+j*42,y-80,107,8,66,33,pick(timber))
            box(a,y-80+j*32,107,90,8,33,pick(timber))
    block(x,y-12,365,231,142)


stall(-914,-735,'993841',True,0)
mesh('Stall')
stall(-1445,-987,'477778',False,1)
rubble(-882,-991,20,110)
barrel(-1696,-1081)
block(-1696,-1081,84,81,90)
beam((-982,-951,15),(-802,-1072,8),22,timber[2])
mesh('Market')
for s in sides:
    fence(1480+s*410,-295,6,0,131)
    fence(1480+s*131,-295,2,s*139,0)
fence(1070,491,6,137,0)
for i in [-2,-1,1,2]:
    x=1480+i*145
    box(x,92,3,118,645,9,'684637')
    for s in sides:
        box(x+s*57,92,14,9,645,25,timber[0])
    block(x,92,113,647,42)
    for j in range(8):
        if rand(0,6)==0:
            continue
        y=-176+j*76
        for dx,dy in [(0,18),(-18,0),(18,0),(0,-18)]:
            box(x+dx,y+dy,22,25,24,rand(14,32),pick(leaves))
        box(x,y,36,32,32,26,pick(['acbb4e','7ca847','e3a042']))
mesh('Garden')
box(-1828,-500,37,93,82,73,timber[0])
for z,w in [(78,94),(93,54),(114,123)]:
    box(-1828,-500,z,w,59,20,iron)
box(-1753,-500,118,43,35,14,iron)
block(-1828,-500,113,92,124)
for i in range(4):
    box(-1260,-418,24+32*i,197-i*26,92,31,pick(rock))
box(-1260,-418,158,150,84,24,coal)
for i in range(19):
    box(-1260+rand(-66,66),-418+rand(-34,34),174,18,16,rand(7,28),pick(['f48a2a','ed5223','ffbd55',coal]))
block(-1260,-418,198,100,172)
mesh('Anvil')

for x,y,dx in [(-655,480,1),(573,488,-1)]:
    box(x,y,41,178,65,13,pick(oak))
    for s in sides:
        box(x+s*66,y,21,24,52,42,beamwood)
    block(x,y,178,66,49)
for x,y in [(-381,952),(411,955),(-615,-275),(665,-362)]:
    box(x,y,80,22,22,162,beamwood)
    box(x,y,35,52,52,70,pick(rock))
    box(x,y,169,72,16,20,oak[0])
    lantern(x,y-30,132)
    block(x,y,54,54,170)
mesh('Square')


def path(x,y):
    radius=math.hypot(x,y)
    road=min(abs(x)-164,abs(y-691)-131,
             abs(y+526)-133 if x<0 else 999,
             abs(y+495)-131 if x>0 else 999,
             abs(x-1240)-118 if y<-500 else 999,
             abs(x+1140)-150 if y<-450 else 999,
             abs(x-1480)-95 if -469<y<760 else 999)
    return min(radius-488,road)


grass = ['708340','748645','84944b','7b9144','788943','869850']
dirt = ['a47c51','ae895a','b08a5a','ad8258']
paving = ['bca985','b5a080','a89b81','c6b592','a99c86','b4a485']
for i in range(-27,28):
    for j in range(-22,23):
        x,y=i*102,j*102
        distance=path(x,y)
        tint = pick(dirt if distance<rand(-20,75) else grass)
        if abs(i)<=23 and abs(j)<=18:
            box(x,y,-5,102,102,12,tint)
for j in range(-39,40):
    y=j*46
    for i in range(-34,35):
        x=i*68+(j%2)*34
        if path(x,y)<rand(-76,13) and rand(1,10)>1:
            box(x+rand(-2,2),y,0,rand(56,65),rand(35,44),rand(4,9),pick(paving))
for i in range(56):
    t = math.pi*i/28
    a,b = math.cos(t),math.sin(t)
    beam((a*431+b*22,b*431-a*22,3),(a*431-b*22,b*431+a*22,3),13,pick(ashlar),35)
for _ in range(1240):
    x,y=rand(-2320,2320),rand(-1810,1800)
    if path(x,y)<0:
        if rand(0,3)==0:
            box(x,y,6,rand(4,19),rand(5,15),6,pick(rock))
        continue
    for i in range(rand(2,5)):
        a,b=x+rand(-34,34),y+rand(-35,35)
        h=rand(7,28)
        box(a,b,h*.45,rand(6,23),rand(5,19),h,pick(leaves))
        if rand(0,10)==0:
            box(a,b,h+5,10,10,11,pick(['f1c83b','fff1ba','d47b55','b4a1db']))
mesh('Ground')


def tree(x,y,h):
    box(x,y,h*.34,60,68,h*.7,'584134')
    for i in range(7):
        a,b=x+rand(-110,110),y+rand(-91,91)
        z=h*random.uniform(.5,.91)
        beam((x,y,h*.41),(a,b,z),24,beamwood)
        box(a,b,z,rand(130,236),rand(148,219),rand(116,173),pick(['32573b','3f6338','45743e','547b37']))
        box(a-12,b-18,z+70,rand(92,161),rand(92,162),68,pick(leaves))


def counter(x,y,w,d):
    for i in sides:
        for j in sides:
            box(x+i*(w/2-13),y+j*(d/2-11),42,19,19,84,beamwood)
    for i in range(5):
        box(x,y+(i-2)*d/5,88,w,d/5-1,12,pick(timber))
    block(x,y,w,d,94)


def hearth(x,y,hot):
    for s in sides:
        for i in range(5):
            box(x+s*98,y,19+i*39,46,130,38,pick(rock))
    for j in range(6):
        box(x,y-64,187+j*12,230-j*17,22,11,rock[j])
    box(x,y+43,114,164,43,222,coal)
    box(x,y,213,268,158,37,pick(ashlar))
    for i in range(4):
        box(x,y,249+i*35,197-i*26,106,34,pick(rock))
        box(x,y-33,i*17+10,134-i*15,60,21,pick(oak))
    if hot:
        for i in range(16):
            box(x+rand(-66,66),y-44,67,15,24,rand(26,110),pick(['f4a036','ee5d26','ffc754']))
    block(x,y,263,151,284)


def interior(x,y,name):
    box(x,y,-26,1450,1120,48,beamwood)
    block(x,y,1400,1100,-40)
    for i in range(27):
        for j in range(6):
            box(x-582+j*233,y-520+i*40,-4,231,39,9,pick(timber))
    for s in sides:
        for j in range(13):
            for i in range(2+j//3):
                box(x+s*709,y-510+j*85,i*42+21,54,84,41,pick(rock))
        block(x+s*717,y,69,1154)
        block(x,y+s*566,1460,61)
        for dx in [180,624]:
            box(x+s*dx,y+493,196,42,52,392,beamwood)
        window(x+s*384,y+488,223,name=='Hearth',name=='Broken')
    box(x,y+548,190,1410,109,380,'927461')
    for h in [42,348]:
        box(x,y+490,h,1440,42,44,beamwood)
    for side in sides:
        for k in [1,2]:
            beam((x+side*(185+k*77),y+484,344),(x+side*185,y+484,345-k*72),14,beamwood)
        for k in range(9):
            box(x+side*(51+k*74),y+475,27,73,51,54,rock[k%6])
    box(x,y+460,120,196,46,240,beamwood)
    for i in range(-4,5):
        box(x+i*18,y+430,112,17,21,222,pick(oak))
    for h in [34,194]:
        box(x,y+415,h,168,13,16,iron)
    box(x+54,y+400,98,17,12,24,gold)
    block(x,y+478,228,151,256)
    lantern(x-138,y+413,196)
    if name=='Hearth':
        for i in range(3):
            a,b=x+484,y+246-310*i
            box(a,b,24,292,186,48,beamwood)
            box(a,b,60,277,173,29,'e1c18b')
            box(a-43,b,82,186,181,20,[teal,'9e4640','455271'][i])
            box(a+98,b,88,51,116,29,cream)
            block(a,b,292,186,97)
        hearth(x-507,y+374,True)
        box(x-220,y-114,2,422,423,4,'a14d3a')
        for s in sides:
            box(x-220+s*184,y-114,5,14,408,4,brass)
        counter(x-220,y-114,310,147)
        for dx,dy in [(-85,36),(-85,-36),(91,3)]:
            box(x-220+dx,y-114+dy,102,41,38,19,cream)
            box(x-220+dx,y-114+dy,112,30,27,6,'c57b36')
        box(x-222,y-104,126,17,17,62,cream)
        box(x-222,y-104,168,12,12,21,gold)
        for i in range(3):
            box(x+536,y+246-310*i,96,23,174,14,brass)
            for j in range(3):
                box(x+429+j*31,y+246-310*i,94,15,19,7,cream)
    elif name=='Smithy':
        hearth(x-432,y+353,True)
        counter(x+475,y+186,277,129)
        for i in range(5):
            box(x+384+i*41,y+182,105,24,64,24,iron)
            box(x+396+i*41,y+188,130,11,15,52,pick(timber))
            box(x+396+i*41,y+188,161,22,44,23,iron)
        box(x-226,y-19,51,83,112,102,oak[0])
        box(x-226,y-19,113,179,93,29,iron)
        block(x-226,y-19,178,95,134)
        for i in range(4):
            barrel(x+540,y-396+i*111)
        block(x+540,y-230,88,431,95)
        for dx in [-490,421]:
            for i in range(6):
                box(x+dx+rand(-65,65),y-336+i*12,19+i*11,181,23,26,iron)
    elif name=='Bakery':
        hearth(x+446,y+352,False)
        counter(x-322,y+94,431,133)
        for i in range(5):
            box(x-481+i*79,y+97,99,59,86,8,iron)
        for j in range(3):
            box(x-437,y+419,64+j*78,341,69,22,beamwood)
            for i in range(3-j):
                box(x-556+i*68,y+422,105+j*78,55,43,56,pick(ashlar))
        block(x-437,y+419,341,88,281)
        for i in range(3):
            barrel(x+486,y-257+i*112)
        block(x+486,y-140,94,334,85)
        rubble(x-486,y-290,50,138)
    else:
        for s in sides:
            a=x+s*443
            rubble(a,y+108,129,211)
            beam((a-117,y-99,33),(a+140,y+366,227),46,beamwood)
            beam((a-102,y+267,159),(a+128,y+144,56),32,pick(oak))
            block(a,y+119,343,396,163)
            ivy(a,y+410,351,22)
            for i in range(61):
                box(a+rand(-196,185),y+rand(-399,230),16,26,25,rand(19,61),pick(leaves))
    mesh(name)


for i,name in enumerate(['Broken','Hearth','Smithy','Bakery']):
    interior(i*3200,-32000,name)

# The three tools share the palm pivot used by the character.
for side in sides:
    box(0,side*16,-12,7,5,28,iron)
box(0,0,1,7,35,6,timber[0])
box(0,0,-36,38,38,28,timber[1])
for h in [-48,-24]:
    box(0,0,h,41,41,6,iron)
box(0,0,-21,31,31,4,'458786')
mesh('Tool0',hidden=True)
box(0,0,6,7,7,66,timber[2])
box(0,-6,38,22,32,8,iron)
box(0,-20,32,19,7,13,iron)
mesh('Tool1',hidden=True)
box(0,0,5,7,7,56,timber[2])
box(0,0,31,17,36,17,iron)
box(0,-18,31,20,7,19,'848287')
mesh('Tool2',hidden=True)


def thicket(x,y,w):
    for i in range(w):
        a,b=x+rand(-122,122),y+rand(-66,66)
        h=rand(23,87)
        box(a,b,h*.39,rand(32,77),rand(35,79),h*.79,pick(['3a6837','44693b','546d32']))
        box(a-3,b,h*.8,rand(29,63),rand(26,69),h*.32,pick(leaves))
        if i%3==0:
            box(a,b,h,14,12,14,pick(['ebc76d','df905a','e9dcb6']))


for x,y in [(-815,1148),(795,1176),(-937,244),(944,239),(-1799,812),(2031,469),(1936,-1063),
            (-1804,-1486),(-1941,-1410),(705,-1016),(553,-850),(-539,-1344),(-621,-1421),
            (-167,-1637),(310,-1685),(1802,-1596),(-2132,1232),(2127,-265),(-390,147)]:
    thicket(x,y,20)
mesh('Shrubs')
for index,(x,y) in enumerate([(-911,1191),(918,1204),(-2066,1308),(2068,1330),(-2045,-1528),(2050,-1569)],2):
    tree(x,y,rand(389,531))
    block(x,y,71,71,380)
    mesh(f'Canopy{index}')
for x,y in [(-865,169),(469,-1084),(-436,-1261),(2020,888)]:
    for i in range(7):
        for j in range(rand(1,4)):
            box(x+i*51+(j%2)*14,y,14+j*27,50,53,26,pick(rock))
    block(x+151,y,357,52,101)
    rubble(x+109,y-56,11,58)
for i in range(750):
    x,y=rand(-2160,2160),rand(-1730,1730)
    if path(x,y)<-120 and rand(0,4)!=0:
        continue
    for j in range(rand(2,5)):
        box(x+rand(-27,27),y+rand(-31,31),4,rand(11,38),rand(12,31),rand(3,10),pick(leaves+grass))
for i in range(5):
    box(-524+i*44,-889,42,42,139,15,pick(timber))
for s in sides:
    for i in range(3):
        box(-437,-889+s*70,62+i*21,226,11,17,pick(timber))
    for j in range(12):
        t=j*math.pi/6
        box(-437+47*math.cos(t),-889+s*85,50+47*math.sin(t),25,13,17,beamwood)
    for j in range(3):
        a,b=44*math.cos(j*math.pi/3),44*math.sin(j*math.pi/3)
        beam((-437-a,-889+s*85,50-b),(-437+a,-889+s*85,50+b),8,timber[2])
    beam((-334,-889+s*51,54),(-168,-889+s*47,8),14,beamwood)
block(-437,-889,224,174,103)
rubble(-422,-1026,24,97)
for x in [1889,2180]:
    box(x,735,103,13,13,206,beamwood)
    block(x,735,14,14,212)
beam((1889,735,194),(2180,735,194),4,cream)
for i in range(5):
    h=rand(64,106)
    box(1932+i*52,735,194-h/2,43,9,h,[cream,teal,'9e4640',cream,cream][i])
mesh('Overgrowth')

highlands.build(beam,lantern)

scene.world = bpy.data.worlds.new('Briarwell')
scene.world.color=(.36,.44,.55)
sun = bpy.data.lights.new('Sun','SUN')
sun.energy=3.0
sun.angle=.12
ob=bpy.data.objects.new('Sun',sun)
scene.collection.objects.link(ob)
ob.rotation_euler=(.46,-.61,-.3)
camera = bpy.data.objects.new('View',bpy.data.cameras.new('View'))
scene.collection.objects.link(camera)
scene.camera = camera
camera.data.clip_end = 120000
camera.data.type = 'ORTHO'
camera.data.ortho_scale = 12100
camera.location=(1700,-16100,18750)
camera.rotation_euler=(Vector((1700,160,40))-camera.location).to_track_quat('-Z','Y').to_euler()
scene.render.engine='CYCLES'
scene.cycles.samples=4
scene.render.resolution_x=1440
scene.render.resolution_y=1080
scene.render.resolution_percentage=100
for area in bpy.context.screen.areas:
    if area.type == 'VIEW_3D':
        area.spaces.active.clip_end=120000
        area.spaces.active.region_3d.view_perspective='CAMERA'
        area.spaces.active.shading.color_type='VERTEX'
export(scene,here.parent/'Content/Voxels/Village')
bpy.ops.wm.save_as_mainfile(filepath=str(here/'Village.blend'),compress=True)
if '--preview' in sys.argv:
    scene.render.filepath=str(here/'Village.png')
    bpy.ops.render.render(write_still=True)
