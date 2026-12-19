"""Cutaway rooms. The rear door, main aisle and workstations share one camera framing."""
from math import sin, cos, pi
from grid import Model, sides
from props import barrel, crate
from village import door, window


class Room(Model):
    def __init__(self,key,title,action,undo,stone=False):
        super().__init__(key+'Room',1200,900)
        self.title = title
        self.actions = action,undo
        self.result = Model(key+'Result',1200,900)
        self.blocks = []
        self.beds = []
        self.fires = []
        self.shell(stone)

    def solid(self,x,y,w,d):
        self.blocks.append((x,y,125,w,d,250))

    def shell(self,stone):
        b = self.box
        self.blocks.append((0,0,-25,1260,960,50))
        b(0,0,-32,1270,970,49,'base' if stone else 'beam')
        rows = 15 if stone else 25
        for j in range(rows):
            ends = [-600]+list(range(-400-100*(j%2),600,200))+[600]
            for a,c in zip(ends,ends[1:]):
                b((a+c)/2,-450+(j+.5)*900/rows,-6,c-a-2,900/rows-1,12,'rock' if stone else 'wood')
        b(0,480,169,1260,59,338,'base' if stone else 'plaster')
        if stone:
            for j in range(8):
                for i in range(12):
                    b((i-5.5)*100,449,21+j*42,98,10,40,'stone')
        for s in sides:
            self.solid(618*s,0,36,980)
            self.solid(0,468*s,1236,36)
            for i in range(12):
                for j in range(1+i//3):
                    b(s*613,-412+i*75,20+j*40,44,74,39,'stone')
                b(s*613,-412+i*75,46+(i//3)*40,53,75,12,'cap' if stone else 'wood')
            for x in (167,583):
                b(s*x,436,171,29,39,343,'beam')
                m = 1 if x==167 else -1
                self.beam((s*x,419,231),(s*(x+104*m),419,323),19,'wood')
            window(self,s*357,430,208,not stone,True)
            b(s*114,382,239,9,83,10,'iron')
        for z in (44,328):
            b(0,435,z,1262,36,24,'beam')
        b(0,-460,8,1244,20,20,'cap' if stone else 'wood')
        door(self,0,422,'teal' if stone else 'wood')
        self.lantern(114,375,183)
        self.solid(0,420,245,80)
        b(0,401,278,105,19,68,'teal')
        self.crest(0,388,278,6)
        b(0,-16,2,188,729,4,'wine' if stone else 'teal')
        for s in sides:
            b(s*82,-16,5,6,725,2,'brass')
            for i in range(14):
                b((i-6.5)*13,s*372-16,3,7,18,4,'cream')
        for y in (-309,266):
            for i in range(-4,5):
                for s in sides:
                    b(i*10,y+s*(4-abs(i))*8,5,10,8,2,'gold')

    def table(self,x,y,w=256,d=113):
        self.solid(x,y,w,d)
        for s in sides:
            for t in sides:
                self.box(x+s*(w/2-14),y+t*(d/2-14),42,17,17,84,'beam')
            self.box(x,y+s*(d/2-12),73,w-10,15,16,'wood')
        for j in range(5):
            self.box(x,y+(j-2)*d/5,90,w,d/5-1,12,'board')

    def bed(self,x,y,color):
        self.beds.append((x,y))
        self.solid(x,y,248,144)
        b = self.box
        b(x,y,31,248,144,62,'beam')
        b(x,y,64,233,133,26,'cream')
        b(x-31,y,80,170,140,21,color)
        b(x+77,y,87,52,98,22,'fff3cb')
        b(x+119,y,58,16,146,116,'wood')
        for i in (0,1):
            b(x+25+i*14,y,92,6,141,3,'brass')
        for s in sides:
            b(x+118,y+65*s,121,22,22,14,'gold')

    def stores(self,x,y,casks=False):
        for i in (-1,0,1):
            (barrel if casks else crate)(self,x+i*103,y)
        if not casks:
            crate(self,x,y,83)
        self.solid(x,y,300,91)

    def shelf(self,x,y,books=False):
        self.solid(x,y,222,63)
        b = self.box
        b(x,y+24,116,221,14,231,'beam')
        for s in sides:
            b(x+104*s,y,117,15,65,234,'wood')
        for j in range(4):
            h = 12+j*69
            b(x,y,h,231,69,12,'board')
            if books:
                for i in range(11):
                    z = self.rng.randrange(31,56)
                    u = x+(i-5)*17
                    b(u,y,h+6+z/2,15,39,z,self.rng.choice(['wine','teal','brass','aqua','wood']))
                    b(u,y-20,h+15,14,3,3,'gold')
            else:
                for i in range(5):
                    bottle(self,x+(i-2)*37,y,h+6)

    def hearth(self,x,y,hot=True):
        self.solid(x,y,245,146)
        b = self.box
        b(x,y+35,105,202,58,210,'black')
        b(x,y,17,245,142,34,'base')
        for s in sides:
            for i in range(5):
                b(x+s*96,y,19+i*38,46,132,37,'rock')
        b(x,y,195,257,158,29,'cap')
        for i in range(4):
            b(x,y+10,226+i*34,201-i*26,106,33,'stone')
            b(x,y-35,40+i*12,140-15*i,59,16,'beam')
        self.fires.append((x,y-45,73,.63 if hot else .72))

    def meal(self,x,y,served):
        self.table(x,y,289,137)
        for i in range(-1,2):
            for s in sides:
                u,v = x+i*91,y+s*36
                self.box(u,v,100,51,43,8,'cream')
                served.box(u,v,111,34,32,14,'straw')
                served.box(u+6,v,123,18,14,14,'wine')
                served.box(u-33,v,110,16,18,28,'brass')
        for s in sides:
            v = y+s*113
            self.solid(x,v,259,41)
            self.box(x,v,48,259,41,12,'board')
            for t in sides:
                self.box(x+t*99,v,22,21,34,44,'beam')

    def rack(self,x,y,stock):
        self.solid(x,y,250,72)
        for s in sides:
            self.box(x+s*114,y,97,16,48,194,'beam')
        for z in (16,125,189):
            self.box(x,y,z,258,41,15,'wood')
        for i in range(-2,3):
            u = x+44*i
            stock.box(u,y-23,81,18,11,117,'cap')
            stock.box(u,y-30,81,5,4,113,'base')
            stock.box(u,y-23,143,41,15,10,'brass')
            stock.box(u,y-23,163,10,10,36,'iron')
            stock.box(u,y-23,184,16,13,12,'gold')


def bottle(m,x,y,z):
    tint = m.rng.choice(['aqua','wine','teal','moss'])
    m.box(x,y,z+16,22,22,32,tint)
    m.box(x,y,z+39,10,10,15,tint)
    m.box(x,y,z+48,13,13,6,'brass')


def rooms():
    m = Room('Cottage','Cottage','Rest until dawn','Rest until dusk')
    m.work = 360,60
    m.bed(*m.work,'aqua')
    m.hearth(-366,337)
    m.meal(-345,-101,m)
    m.shelf(462,387,True)
    m.stores(362,-333)
    yield m

    m = Room('Townhouse','Townhouse','Unroll the survey map','Roll up the map')
    m.work = -323,-48
    m.table(*m.work,285,175)
    m.bed(390,-193,'wine')
    m.shelf(-439,373,True)
    m.shelf(443,373,True)
    m.stores(388,133)
    m.lantern(-435,-42,128)
    m.result.box(-293,-48,98,192,145,4,'cream')
    for i in range(14):
        m.result.box(-358+i*10,-46+28*sin(i*.55),102,12,23,4,'water')
        m.result.box(-354+i*10,-92+i*7,105,9,8,3,'wine')
    for s in sides:
        m.result.box(-293+s*96,-48,105,13,149,14,'straw')
    yield m

    m = Room('ThatchedFarmhouse','Farmhouse','Fill the harvest bins','Empty the bins')
    m.work = -352,26
    m.solid(*m.work,310,119)
    for i in range(3):
        x = -352+102*(i-1)
        m.box(x,26,32,98,112,64,'board')
        for s in sides:
            m.box(x,26+s*52,69,98,10,21,'wood')
        for j in range(16):
            u,v = x-33+22*(j%4),-7+22*(j//4)
            m.result.box(u,v,79,21,21,m.rng.randrange(30,52),['wine','leaf','e67b31'][i])
            m.result.box(u,v,102,7,7,11,'oak')
    m.bed(395,121,'moss')
    m.hearth(-368,341)
    m.stores(368,-292,True)
    m.stores(-368,-292)
    yield m

    m = Room('Tavern','Tavern','Serve the feast','Clear the plates')
    m.work = 332,-65
    m.meal(*m.work,m.result)
    m.hearth(-398,332)
    m.table(-370,0,353,93)
    for i in range(7):
        bottle(m,-520+i*43,0,96)
    m.shelf(465,368)
    m.stores(-351,-316,True)
    m.pennant(194,383,308,'wine',9)
    yield m

    m = Room('Blacksmith','Blacksmith','Stoke the forge','Quench the forge',True)
    m.work = -361,325
    m.hearth(*m.work,False)
    m.rack(402,328,m)
    m.table(367,-51)
    for i in range(4):
        x = 283+56*i
        m.box(x,-56,107,24,83,21,'wood')
        m.box(x,-28,115,43,32,32,'iron')
    m.solid(-309,-86,175,88)
    for z,w,h,c in [(41,101,82,'wood'),(88,124,14,'iron'),(106,73,25,'iron'),(133,173,29,'base')]:
        m.box(-309,-86,z,w,88,h,c)
    m.result.box(-311,-79,156,98,30,17,'fire')
    m.stores(369,-341,True)
    yield m

    m = Room('Windmill','Windmill','Mill a batch of flour','Collect the flour')
    m.work = -351,86
    m.solid(*m.work,235,235)
    for i in range(16):
        t = i*pi/8
        for z,c in [(40,'base'),(104,'cap'),(126,'stone')]:
            m.box(-351+62*sin(t),86+62*cos(t),z,41,95,78 if z==40 else 40,c,rz=-t)
        m.box(-351+88*sin(t),86+88*cos(t),251,23,63,29,'board',rz=-t)
    m.box(-351,86,151,35,35,302,'beam')
    m.box(-351,86,250,204,21,24,'wood')
    m.box(-351,86,250,21,204,24,'wood')
    m.stores(384,333,True)
    m.table(368,26)
    for i in range(3):
        x = 282+i*84
        m.result.box(x,26,136,68,72,80,'cream')
        m.result.box(x,26,186,48,43,22,'cream')
        m.result.box(x,26,176,53,49,9,'brass')
        m.result.box(x,-11,137,19,6,42,'straw')
    for i in range(4):
        m.box(359,-300,24+47*i,251-30*i,116,46,'straw')
    m.solid(359,-300,252,116)
    m.stores(-336,-299)
    yield m

    yield from keep_floors()

    m = Room('RoundTower','Round tower','Light the signal fire','Douse the fire',True)
    m.work = -313,46
    m.solid(*m.work,202,202)
    for i in range(12):
        t = i*pi/6
        for z,r,w in [(28,50,62),(80,36,53),(123,60,78)]:
            m.box(-313+r*sin(t),46+r*cos(t),z,46,w,54,'rock' if z<120 else 'iron',rz=-t)
    m.box(-313,46,136,106,108,15,'black')
    for s in sides:
        m.box(-313,46,149,119,24,17,'beam',rz=s*.52)
    for i in range(17):
        m.result.box(-313+m.rng.randrange(-42,43),46+m.rng.randrange(-37,38),157,16,15,12,'b3320b')
    m.fires.append((-313,46,158,1.0))
    m.rack(381,342,m)
    m.bed(399,-113,'teal')
    m.stores(-354,-307)
    yield m

    m = Room('SquareTower','Square tower','Brew a tonic','Bottle the tonic',True)
    m.work = 323,25
    m.table(*m.work)
    m.shelf(457,370)
    m.shelf(-443,370,True)
    m.hearth(-395,44)
    for i in range(10):
        t = i*pi/5
        m.box(323+40*sin(t),25+40*cos(t),128,34,19,64,'iron',rz=-t)
        m.result.box(323+21*sin(t),25+21*cos(t),158,28,32,12,'61ecac')
        m.result.box(323+m.rng.randrange(-38,38),25+m.rng.randrange(-32,32),181+i*10,12,12,12,'95f8b5')
    for s in sides:
        bottle(m,323+s*89,25,96)
    m.stores(-353,-312,True)
    yield m

    m = Room('Gatehouse','Gatehouse','Prepare the watch','Store the blades',True)
    m.work = -350,103
    m.rack(*m.work,m.result)
    m.rack(364,103,m.result)
    m.pennant(-513,389,295,'teal',10)
    m.pennant(513,389,295,'teal',10)
    m.stores(374,-309)
    m.bed(-367,-261,'wine')
    yield m

    m = Room('WestBastion','West bastion','Loose a volley','Retrieve the arrows',True)
    m.work = 340,-149
    m.table(*m.work)
    for i in range(3):
        m.box(335,-182+i*32,104,161,8,8,'wood')
        m.box(253,-182+i*32,104,23,14,9,'cap')
    for s in sides:
        x = 340*s
        m.solid(x,264,162,69)
        for t in sides:
            m.box(x+54*t,278,86,16,24,172,'wood')
        for i,c in enumerate(['wood','cream','wine','cream','wine']):
            for j in range(4):
                m.box(x,263-7*i,163,140-i*28,12,140-i*28,c,ry=j*pi/8)
        for j in range(3):
            u = x-39+34*j
            z = 156+(-1)**j*22
            m.result.box(u,178,z,7,111,7,'board')
            m.result.box(u,129,z,17,28,16,'wine')
    m.stores(-343,-263,True)
    yield m

    m = Room('EastBastion','East bastion','Pack the supplies','Unpack the supplies',True)
    m.work = -350,-92
    m.table(*m.work)
    for i in range(3):
        crate(m.result,-436+86*i,-92,96)
    m.bed(366,98,'aqua')
    m.bed(366,-207,'wine')
    m.stores(-380,306,True)
    m.shelf(459,362)
    yield m


def entrances(models,layout):
    spaces = {r.name:r for r in rooms()}
    for name,x,y,turn in layout:
        key = name
        if name=='WallCornerBastion':
            key = 'WestBastion' if x<0 else 'EastBastion'
        room = spaces.pop(key+'Room',None)
        if not room:
            continue
        u,v = 0,-models[name].footprint[1]/2
        if name=='Blacksmith':
            u = -252
        if name=='Gatehouse':
            u,turn = -274,2
        for _ in range(turn):
            u,v = -v,u
        yield room,(x*25+u,y*25+v),turn
        if key=='Keep':
            for floor in ('Armoury','RoyalChambers','HighCouncil'):
                yield spaces.pop(floor+'Room'),(x*25+u,y*25+v),turn
    assert not spaces


class KeepFloor(Room):
    def __init__(self,level,key,title,action,undo):
        self.level = level
        super().__init__(key,title,action,undo)
        self.footprint = self.result.footprint = 2600,1800

    def shell(self,stone):
        b = self.box
        colour = ('wine','teal','aqua','wine')[self.level-1]
        for x in range(-1235,1300,130):
            for y in range(-870,900,60):
                if self.level>1 and -1170<x<-910 and 180<y<780:
                    continue
                b(x,y,-14,129,59,28,'wood' if self.level==3 else 'paving' if self.level==4 else 'rock')
        if self.level>1:
            for a,c,d,e in [(-1300,1300,-900,180),(-1300,1300,780,900),
                            (-1300,-1170,180,780),(-910,1300,180,780)]:
                self.blocks.append(((a+c)/2,(d+e)/2,-15,c-a,e-d,30))
            self.stairs(-1)
        else:
            self.blocks.append((0,0,-15,2600,1800,30))
        if self.level<4:
            self.stairs(1)
        for s in sides:
            self.solid(1325*s,0,50,1900)
            self.solid(0,925*s,2650,50)
            for i in range(18):
                y = i*100-850
                h = 77+35*(i//4)
                b(s*1326,y,h/2,58,98,h,'stone')
                b(s*1326,y,h+6,63,100,12,'cap')
            b(0,920*s,26,2610,44,52,'base')
        b(0,932,232,2660,58,464,'base')
        for j in range(10):
            for i in range(26):
                b((i-12.5)*100,900,j*46+23,98,18,44,'stone')
        for z in (50,433):
            b(0,883,z,2645,51,33,'cap')
        for s in sides:
            for x in (205,812,1266):
                b(x*s,859,230,61,97,460,'base')
                for z in (44,403):
                    b(x*s,850,z,82,120,54,'cap')
            for x in (389,614):
                window(self,s*x,881,279,False,True)
                for t in sides:
                    self.beam((s*x+68*t,866,351),(s*x,866,404),17,'cap')
            self.lantern(s*203,792,234)
            self.pennant(s*812,809,396,colour,12)
        if self.level==1:
            for s in sides:
                door(self,67*s,870,'wood')
            self.solid(0,867,316,69)
        else:
            self.pennant(0,865,437,colour,19)
        b(0,-12,3,278,1680,6,colour)
        for s in sides:
            b(129*s,-12,7,9,1676,3,'gold')
            for y in range(-752,812,175):
                for i in range(-4,5):
                    b(i*12,y+s*(4-abs(i))*11,7,13,12,3,'brass')
        for s in sides:
            for y in (-632,512):
                x = 809*s
                self.solid(x,y,105,105)
                for z,w,h,c in [(18,128,36,'base'),(50,101,28,'cap'),(177,70,226,'stone'),
                                (296,96,20,'cap'),(317,114,22,'base')]:
                    b(x,y,z,w,w,h,c)
                self.lantern(x,y,352)

    def stairs(self,direction):
        x = direction*1040
        b = self.box
        for i in range(15):
            y = 200+i*40
            top = (i+1)*16*direction
            b(x,y,top-12,260,40,24,'cap')
            b(x,y-17,top-3,260,6,6,'brass')
            if direction>0:
                b(x,y,top/2-9,258,39,top,'base')
            self.blocks.append((x,y,top-16,260,40,32))
        for s in sides:
            u = x+130*s
            self.solid(u,474,20,612)
            b(u,480,-98,19,611,376,'base')
            for i in range(6):
                z = i*48*max(0,direction)
                b(u,180+i*120,54+z/2,24,24,108+z,'wood')
                b(u,180+i*120,110+z,30,30,10,'brass')
            self.beam((u,180,114),(u,780,114+max(0,direction)*240),15,'wood')
            self.lantern(u,178,143)
        self.solid(x,798,271,36)
        b(x,798,-9,270,34,495,'base')
        for i in range(4):
            for s in sides:
                b(x+s*i*20,777,143+direction*(34-i*20),25,9,23,'gold')


def keep_floors():
    m = KeepFloor(1,'Keep','Great hall','Raise the guild colours','Take down the colours')
    m.work = 496,109
    m.table(*m.work)
    m.box(495,109,107,153,80,21,'teal')
    m.box(495,109,123,128,68,11,'cream')
    m.lantern(394,121,126)
    for s in sides:
        m.result.pennant(s*503,781,411,'wine',21)
        m.result.pennant(s*201,770,412,'teal',12)
        m.hearth(443*s,744)
        m.meal(s*484,-479,m)
        m.stores(s*1060,-658,True)
        m.table(s*1066,-236,240,94)
        for i in range(5):
            bottle(m,s*1066+42*(i-2),-236,96)
    m.meal(-498,116,m)
    m.shelf(-1100,698)
    yield m

    m = KeepFloor(2,'Armoury','Armoury','Issue the shields','Recall the shields')
    m.work = -452,47
    m.table(*m.work)
    for i in range(4):
        m.box(-531+52*i,47,114,36,51,36,'base')
        m.box(-531+52*i,19,117,34,7,9,'black')
    for s in sides:
        for i in range(2):
            m.rack(s*(330+277*i),700,m)
            x = s*(342+305*i)
            m.rack(x,-522,m.result)
            for t in sides:
                m.result.box(x+58*t,-566,103,93,15,114,'teal')
                m.result.crest(x+58*t,-578,106,9)
        m.stores(1046*s,-716)
        m.rack(1072*s,-253,m)
    m.hearth(495,105)
    yield m

    m = KeepFloor(3,'RoyalChambers','Royal chambers','Display the crown','Secure the crown')
    m.work = 463,44
    m.table(*m.work)
    m.box(463,44,110,156,98,28,'wine')
    for i in range(12):
        t = i*pi/6
        x,y = 463+46*sin(t),44+36*cos(t)
        m.result.box(x,y,142,26,12,32,'gold',rz=t)
        if i%2==0:
            m.result.box(x,y,168,17,14,32,'gold',rz=t)
            m.result.box(x,y,187,12,12,13,'wine')
    m.bed(-485,56,'wine')
    for s in sides:
        for t in sides:
            m.box(-485+s*128,56+t*78,140,12,12,280,'wood')
            m.box(-485+s*128,56+t*78,278,23,23,28,'gold')
        m.box(-485,56+s*79,253,266,16,44,'wine')
        m.box(-485+s*123,56,255,16,167,40,'wine')
        m.shelf(434*s,760,True)
        m.hearth(1048*s,-296)
        m.shelf(s*1033,-718,True)
        m.meal(s*444,-497,m)
    yield m

    m = KeepFloor(4,'HighCouncil','High council chamber','Convene the council','Adjourn the council')
    m.work = 543,168
    m.table(0,168,1130,283)
    m.box(0,168,99,841,252,6,'teal')
    m.box(0,168,105,528,207,6,'cream')
    for i in range(25):
        m.box(18*(i-12),175+54*sin(i*.38),110,21,24,5,'water')
    for i in range(9):
        x,y = (i%3-1)*164,84+79*(i//3)
        m.result.box(x,y,122,39,39,22,'stone')
        m.result.box(x,y,151,23,23,38,'slate')
        m.result.box(x,y,194,6,6,60,'beam')
        m.result.box(x+21,y,215,37,8,26,'wine' if i%2 else 'aqua')
    for s in sides:
        m.lantern(s*498,168,128)
        m.shelf(s*508,768,True)
        m.hearth(1035*s,-314)
        m.table(s*570,-597)
        for i in range(-2,3):
            m.box(s*570+i*41,-597,112,29,79,31,'cream')
            m.box(s*570+i*41,-597,112,31,9,33,'brass')
        m.result.pennant(s*508,805,448,'teal',16)
        for i in (-2,-1,0,1,2):
            x,y = i*213,168+225*s
            m.solid(x,y,90,90)
            m.box(x,y,29,83,83,58,'wood')
            m.box(x,y,65,84,85,16,'wine')
            m.box(x,y+41*s,108,93,13,111,'beam')
            m.box(x,y+41*s,165,99,17,11,'brass')
            m.box(x,y+49*s,127,66,7,56,'teal')
            m.result.box(x,168+s*99,115,74,45,11,'cream')
    m.shelf(1121,485,True)
    m.shelf(1121,735,True)
    yield m


def flame():
    m = Model('HearthFlame',120,110)
    for i in range(34):
        a = i*2.4
        r = 51*(i/34)**.5
        m.box(r*cos(a),r*sin(a),4,17,17,11,m.rng.choice(['ab1d04','fa4d05','db3304']))
    for i in range(11):
        a = i*2.4
        r = 43*(i/11)**.5
        count = (10,7,5,8,6,4,5,6,4,3,4)[i]
        for j in range(count):
            t = j/count
            size = 25-16*t
            x = r*cos(a)*(1-t*.53)+8*sin(t*5+i)+t*12
            y = r*sin(a)*(1-t*.42)
            tint = 'ca2402' if t>.79 else 'f74a02' if i>5 else 'ff870b'
            m.box(x,y,10+j*14,size,size,18,tint)
    for i in range(4):
        for j in range((2,4,6,3)[i]):
            m.box((i-1.5)*16+4*j,-41+3*j,12+j*12,18-j,15,15,'ffba29' if j>1 else 'ffde59')
    for i in range(9):
        m.box(m.rng.randrange(-49,50),m.rng.randrange(-36,37),162+i*7,5,5,6,'ff920f')
    return m
