"""Build the Watchers' Vault. Layout is shared by Unreal and Blender."""
from kit import (architecture, furnishings, extras, block, place, export,
                 sides, light, models, instances, rng, pick, rand)


def floor(x,y,w,d,z=0,style='Stone'):
    block(x,y,z,w,d,45)
    for i in range(w//150):
        for j in range(d//150):
            place(style,x-w/2+75+i*150,y-d/2+75+j*150,z,90*rand(0,3))
    for i in range(w//300):
        for j in range(d//300):
            if i in (0,w//300-1) or j in (0,d//300-1):
                place(style+'Block',x-w/2+150+i*300,y-d/2+150+j*300,z-35)


def fire(x,y,h=140,z=0,scale=1):
    place('Brazier'+str(h),x,y,z,0,scale)
    place('Flame',x,y,z+(h+32)*scale,0,scale,'Glow')
    light(x,y,z+(h+86)*scale,460*scale**2,540*scale)
    if h: block(x,y,z+(h+25)*scale,61*scale,61*scale,(h+25)*scale)


def chest(x,y,w,z=0):
    d={60:46,90:72,160:74,200:94}[w]
    place('Chest'+str(w),x,y,z)
    place('Lid'+str(w),x,y+d/2,z+d*.59,0,1,'Lid')
    block(x,y,z+d,w,d,d)


def prop(name,x,y,w,d,h=110,z=0):
    place(name,x,y,z)
    block(x,y,z+h,w,d,h)


def door(x,y,z,w=100):
    for s in sides:
        place(('RightDoor' if s>0 else 'Door')+str(w),x+s*w,y,z,0 if s<0 else 180,1,'Left' if s<0 else 'Right')


def stairs(x,y,n):
    place('Steps'+str(n),x,y)
    for j in range(n): block(x,y+15+j*30,12*(j+1),200,30,12*(j+1))


def pottery(x,y,z=0):
    for i,n in enumerate((8,5,7,3)):
        place('Jar'+str(n),x+(i%2)*52,y-(i//2)*53,z)


def approach():
    floor(0,-900,300,1800)
    for s in sides:
        block(157*s,-900,230,14,1800,300)
        for i in range(24): place('Coping',136*s,-37.5-75*i)
        for y in (-1080,-420):
            for j in range(4): place('StoneBlock',s*355,y,-80-j*300)
            for i in (-1,1):
                for j in (-1,1): place('Stone',s*355+75*i,y+75*j,-44)
            place('Knight0',355*s,y,-44,-90*s,2.4)
            for t in sides: fire(355*s+t*102,y-112,0,-44,.74)
            light(214*s,y+90,410,580,520,'ffcb84')
        for y in range(-1650,0,300):
            for j in range(5): place('BasaltBlock',s*930,y,300-j*300)
            place('Plaster300',s*780,y,300,-90*s)
            place('Brick300',s*780,y,622,-90*s)
            place('Column330',s*748,y+150,300)
            place('Column330',s*748,y+150,630)
        place('Banner0',s*543,-184,720,0,3.8)
        place('Banner0',s*704,-750,645,-90*s,2.6)
        for y in (-1300,-650,-50):
            fire(s*670,y,210,0,1.3)
            place('StoneBlock',s*712,y,0,0,.62)
        light(s*530,-630,-380,750,970,'d55422')
    for x,y,a,name in [(-63,-1110,39,'Sword'),(58,-1280,-16,'Skull'),(-91,-980,12,'Skull'),
                      (67,-813,74,'Pick'),(-50,-483,63,'Bone'),(-81,-376,50,'Skull'),
                      (52,-168,-34,'Sword'),(65,-1563,21,'Book0'),(-94,-708,17,'Bone')]:
        place(name,x,y,2,a)
    light(0,-1320,420,460,780,'fff0bf')
    light(0,-520,320,460,640,'ffd284')


def treasury():
    floor(0,750,1800,1500)
    for s in sides:
        for i in range(3):
            x=s*(150+i*300)
            place('Rail300',s*(300+i*300),20,0)
            place('Rail300',s*(300+i*300),1190,0)
            for j in range(2 if not i else 0,3):
                place(pick(['Relief300','Brick300','Plaster300']),x,1500,322*j)
            place('Column330',s*(300+i*300),1460)
            place('Column330',s*(300+i*300),1460,330)
        for y in (150,450,1050,1350):
            place('Arch300' if y in (450,1050) else 'Brick300',s*900,y,0,-90*s)
            place('Ruin300',s*900,y,322,-90*s)
            block(s*900,y,450,45,300,500)
        for y in (20,1190):
            block(s*525,y,96,750,33,96)
            for x in (186,842): fire(s*x,y,140)
        for y in (126,1110):
            prop('Column330',s*665,y,70,70,330)
            place('Banner0',s*665,y-43,245,0,.88)
        place('Banner0',s*456,1415,531,0,2.15)
        place('Banner0',s*754,1415,383,0,1.2)
        place('Knight4',s*348,1320,0,0,1.35)
        fire(s*195,1360,210)
        place('Portal',s*900,750,0,90)
        for y in (622,878): block(s*900,y,312,65,56,312)
        for y in (500,1000): fire(s*802,y,60)
        pottery(s*550,296)
        chest(s*563,926,90)
        for i in range(6):
            place(pick(['Skull','Bone','Axe','Jar4']),s*rand(330,690),rand(353,821),2,rand(0,360))
        for i in range(3): place('Ivy14',s*(750+i*35),1434,641)
    vault()

    place('Portal',0,1420,120)
    for s in sides:
        for z in range(0,644,161): place('Brick300',s*225,1500,z,0,.5)
    place('Brick150',0,1500,472)
    door(0,1420,120)
    stairs(0,1050,10)
    block(0,1425,120,240,150,120)
    for s in sides: place('Stone',s*75,1425,120)
    for i in range(3): place('Rug0_2',0,121+142*i,1)
    floor(0,708,450,300,36)
    stairs(0,468,3)
    place('Rug0_0',0,702,37,0,1.67)
    chest(0,750,200,45)
    for s in sides:
        fire(s*180,770,0,36,.86)
        for i in range(4): place('Jar'+str(i+3),s*(120+rand(0,64)),rand(587,652),36,0,.6)
    light(0,672,340,1350,610,'ffdc91')
    light(0,1280,395,720,595,'ffb54a')
    place('Key',-31,640,45,40)


def crossing(x,y,angle):
    for s in sides:
        place('Bridge0',x+150*s*(angle==90),y+150*s*(angle==0),0,angle)
        for j in range(12):
            offset=150*s+j*25-137.5
            z=-22+int(21*((j*25-137.5)/138)**2)
            along=angle==90
            block(x+offset*along,y+offset*(not along),z,25 if along else 208,208 if along else 25,36)
        block(x+(angle==0)*118*s,y+(angle==90)*118*s,120,14 if angle==0 else 600,600 if angle==0 else 14,200)


def quarters():
    floor(2250,750,1500,1500,0,'Earth')
    for i in range(4):
        x=1675+355*i
        prop('Bed'+str(i),x,1310,142,224)
        place('Banner'+str(i),x,1464,245,0,1.08)
        place(f'Rug{i}_0',x,1073,1,0,1.2)
        prop('Table',x,354,180,165,85)
        place(f'Rug{i}_3',x,354,86)
        place('Book'+str(i),x-24,364,91,14)
        place(('Axe','Sword','Key','WardKey')[i],x+34,338,91,18)
        prop(('Bench','Chair','Settle','Stool')[i],x,211,100 if i%2 else 153,46,46)
        place(f'Rug{i}_1',x,350,1)
        place(f'Rug{i}_2',x,511,1)
        fire(x+135,1403,140,0,.72)
        place('Painting'+str(i),x+118,1465,125)
    for x in (1585,2910):
        prop('Shelf',x,872,166,60,182)
        for z in (53,117,181):
            for i in range(3): place('Book'+str(rand(0,3)),x+50*i-50,872,z,rand(-10,10))
        fire(x,454,140,0,.7)
    prop('Desk',2840,85,160,78,80)
    place('Map',2840,85,81)
    for x in (1930,2570):
        prop('Wardrobe',x,94,126,69,240)
        door(x,56,0,60)
    chest(2830,636,60)
    chest(2260,1350,160)
    light(2220,470,378,940,976,'ffd2a0')


def prison():
    floor(-2250,750,1500,1500,0,'Basalt')
    for i in range(5):
        x=-3000+i*300
        h=150 if i<2 else 240
        place(('Bent' if i in (1,4) else 'Grid')+str(h),x,1030)
        block(x+90,1030,h,180,16,h)
        place('Gate'+str(h),x+180,1030,0,0,1,'Left')
        place('Bones'+str(i%2),x+126,1310,0,rand(-33,33))
        place('Skull',x+75,1174,0)
        if i%2==0: fire(x+72,1420,60)
        place('Ladder7_'+str(i%2),x+221,1453)
    for i in range(9): place('Rails'+str(i%2),-2850+i*150,298,0,90)
    for i in range(2):
        x=-2730+i*512
        place('Cart'+str(i),x,298,16 if i else -7,90)
        block(x,298,112,147,100,112)
    place('Gantry',-1900,298,0,90)
    for i in range(3): place('Debris'+str(3*i+3),-2710+415*i,151)
    for x in (-2610,-2450,-2290):
        place('Plate',x,735)
        place('Spikes',x,735,6,0,1,'Trap')
    place('Switch',-1955,692,63,0,1,'Lever')
    prop('Rubble60',-1955,704,65,65,60)
    chest(-2830,785,160)
    fire(-2880,498,140)
    fire(-1755,975,140)
    prop('Bones0',-2790,485,62,54)
    prop('Bones1',-1830,446,62,54)
    for x in range(-2680,-1860,110):
        place(pick(['Skull','Bone','Axe','Pick']),x,rand(501,591),0,rand(0,359))
    light(-2410,755,355,700,780,'83cbef')


def garden():
    crossing(-2250,-300,0)
    floor(-2250,-1200,1500,1200,0,'Earth')
    for i in range(10):
        for j in range(8):
            x,y=-2925+150*i,-1725+150*j
            style='Grass'
            if i==4: style='PathNS' if j!=4 else 'PathNSEW'
            elif j==4: style='PathEW'
            elif i==5 and j>=4: style='PathNSW' if j==4 else 'PathNS'
            place(style,x,y,2)
    for i in range(5):
        x=-2850+i*300
        place('Ruin300',x,-1780,0,180,.45)
        for j in range(2):
            y=-1480+675*j
            h=pick([60,120,180,240,300])
            if i!=2: prop('Rubble'+str(h),x,y,68,68,h)
            if i!=2: place('Ivy8',x,y-41,h)
    for s in sides:
        fire(-2250+s*188,-737,60)
        fire(-2250+s*370,-1520,140)
    chest(-2250,-1600,90)
    place('Portal',-2250,-1501)
    for i in range(7): place('Ivy'+pick(['4','8','14']),-2382+i*43,-1539,327)
    place('Trellis',-2780,-1150)
    place('Pergola',-1720,-1150)
    place('Bridge1',-1650,-1945)
    place('Bridge3',-1650,-2250)
    place('Bridge2',-1650,-2550)
    place('Rubble330',-2945,-1190)
    for i,style in enumerate(('NE','NW','SE','SW','NSE','NSW')):
        place('Path'+style,-2775+150*(i%3),-1425+150*(i//3),8)
    for i in range(2):
        place('Ladder10_'+str(i),-2950+i*1360,1460)
        place('Ladder4_'+str(i),-2730+i*950,1016)
    light(-2220,-1200,580,1290,1310,'9bcfff')


def vault():
    floor(0,1800,900,600,120,'Basalt')
    for s in sides:
        block(450*s,1500,1000,690,54,1040)
        block(450*s,1800,500,40,600,400)
        for y in (1650,1950): place('Hollow300',s*450,y,120,-90*s)
        place('Column300',s*145,1480,120)
        fire(s*315,1890,140,120)
        place('Rail150',s*315,1590,120)
        place('Ivy20',s*384,2050,422)
    block(0,2100,500,900,40,400)
    for x in (-300,0,300): place('Ruin300',x,2100,120)
    stairs_base=120
    place('Steps5',0,1680,stairs_base)
    for i in range(5): block(0,1695+i*30,stairs_base+(i+1)*12,200,30,(i+1)*12)
    floor(0,1980,300,300,180)
    chest(0,1970,160,180)
    place('Banner2',0,2060,417,0,1.3)
    light(0,1860,478,940,690,'ffcb74')


def armory():
    crossing(2250,-300,0)
    floor(2250,-1200,1500,1200)
    for s in sides:
        block(2250+s*750,-1200,280,16,1200,290)
        block(2250+s*435,-600,280,630,16,290)
        for j in range(4):
            y=-750-300*j
            place(('Brick150','Plaster150','Hollow150','Relief150')[j],2250+s*750,y,0,-90*s)
            place('Fluted'+str(60*(j+1)),2250+s*711,y-116)
        for j,h in enumerate((60,120,180,240)):
            prop('Column'+str(h),2250+550*s,-1610+j*256,72,72,h)
            place(('Axe','Sword','Skull','Book2')[j],2250+550*s,-1610+j*256,h,20)
        fire(2250+340*s,-990,140)
        fire(2250+411*s,-1670,60)
        place('Fluted330',2250+s*151,-613)
        place('Fluted300',2250+s*151,-1610)
    for i in range(5):
        place('Ruin150',1650+300*i,-1800,0,180)
    block(2250,-1800,280,1500,16,290)
    for i in range(3):
        x=1950+300*i
        prop('Knight'+str(i+1),x,-1450,110,120,220)
        place('Rug'+str(i+1)+'_0',x,-1470,1)
    for x,w in [(1900,120),(2600,160)]:
        place('Brick300',x,-600)
        place('Door'+str(w),x-w/2,-638,0,0,1,'Left')
        place('Sword',x,-695,3,45)
    light(2250,-1280,575,1760,1090,'ffdcaa')


def build():
    architecture()
    furnishings()
    extras()
    rng.seed(704)
    place('Pit',0,0)
    approach()
    treasury()
    for s in sides:
        crossing(1200*s,750,90)
        for i in range(5):
            place(('Window300','Plaster300','Slit300','Relief300','Stepped300')[i],s*(1650+i*300),1500)
            place('Brick300',s*(1650+i*300),1500,322)
            place('Column330',s*(1500+i*300),1490)
            place('Brick300',s*3000,150+i*300,0,-90*s)
        block(s*2250,1500,400,1500,48,420)
        block(s*3000,750,400,48,1500,420)
        for x in (900,1500):
            for y in (300,1200): block(s*x,y,200,16,600,250)
        for t in sides: block(2250*s+435*t,0,200,630,16,230)
    armory()
    block(0,-1800,200,300,16,230)
    quarters()
    prison()
    garden()
    for s in sides:
        block(-2250+750*s,-1200,200,16,1200,230)
        block(-2250+435*s,-600,200,630,16,230)
    block(-2250,-1800,200,1500,16,230)
    print('Library only:',sorted(models.keys()-{p[0] for p in instances}))


if __name__=='__main__':
    build()
    export()
