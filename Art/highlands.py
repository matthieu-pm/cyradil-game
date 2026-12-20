"""Briarwell's landscape. Layout is in metres east and north of the well."""
import math
import random
from collections import defaultdict

import bpy
import numpy as np
from blocks import scene, box, block, mesh, pick, rand, rgba, verts, faces, colors, teal, brass, gold, iron

EAST, NORTH = 225, 175
X, Y = EAST+36, NORTH+36
crossings = [-131, -54, 7, 67, 137]
orchards = [(76, 57), (110, -39), (152, 108), (-153, 43)]
fields = [(-58, -89), (-160, -27), (116, -101), (168, 36), (-141, 103), (54, 103)]
rock = ['737375','8d897d','999182','817d76']
stone = ['998f7d','bfb399','b6a387','918982','ada18d']
leaf = ['54813b','799647','95aa4c','6b943d']
soil = ['ac8153','ba905d','b88750','ad8658']
plots = []
groups = defaultdict(list)


def channel(y):
    return round(38 + 12*math.sin(y/24)*min(1, max(0, (abs(y)-15)/40)) + 5*math.sin(y/10)*min(1, max(0, (abs(y)-15)/36)))


def river(y):
    for c in crossings:
        if abs(y-c) <= 6:
            return channel(c)
        if abs(y-c) < 18:
            return round(channel(c) + (channel(y)-channel(c))*(abs(y-c)-6)/12)
    return channel(y)


def lanes(x, y):
    west = np.maximum(0, np.minimum(1, (np.abs(x-38)-15)/45))
    roads = [np.abs(y-c-west*(8*np.sin((x-38)/29+i)+4*np.sin(x/17+i))) for i,c in enumerate(crossings) if c!=7]
    main = np.clip((np.abs(x)-47)/50,0,1)
    roads.append(np.abs(y-7-main*10*np.sin((x-44)/24)))
    for i,c in enumerate([-190,-109,-41,89,145,194]):
        roads.append(np.abs(x-c-8*np.sin(y/23+i)-4*np.cos(y/15)))
    roads.append(np.abs(x-9*np.sin(y/18)*np.clip((-y-22)/20,0,1))+np.maximum(0,y+17))
    roads.append(np.abs(x+8*np.sin(y/21))+np.maximum(0,32-y))
    wild = np.minimum.reduce(roads)
    street = np.minimum.reduce([np.maximum.reduce([np.abs(y-bend(x)-n),left-x,x-right])
                               for n,left,right in avenues])
    walk = np.maximum(np.abs(np.abs(x)-92),np.maximum(-31-y,y-np.where(x>0,27,46)))
    return np.minimum(np.where((np.abs(x)>24)&(np.abs(x)<130)&(y>-32)&(y<55),100,wild),np.minimum(street,walk))


avenues = [(7,-135,138),(-12,-130,-22),(26,-113,-24),(-31,-102,-24),(46,-102,-43),
           (26,62,132),(-12,58,138)]
districts = [
    (7, [-34,-51,-69,-104]), (-12, [-39,-57,-79,-107]),
    (26, [-33,-50,-74,-102]), (-31, [-37,-61,-79]), (46, [-55,-78]),
    (7, [65,106]), (-12, [68,125]), (26, [80,109]),
    (7, [-82,-121,81,124]), (-12, [-122,81,106]), (26,[64,125]),
    (-31, [-105]), (46, [-103])
]


def bend(x):
    return np.round((2*np.sin((x+24)/11)+np.sin((x+24)/7))*np.clip((np.abs(x-12)-35)/12,0,1))


def layout():
    y,x = np.mgrid[-Y:Y+1,-X:X+1]
    bank = np.abs(x-np.array([river(j) for j in range(-Y,Y+1)])[:,None])
    road = lanes(x,y)
    for n,columns in districts:
        for a in columns:
            plots.append((a,n+int(bend(a))+8,12,12))
    base = 7+5*np.sin(x/34+y/39)+3*np.sin(y/16)*np.cos(x/22)+2*np.sin(x/14)
    base += 13*np.exp(-((x+143)**2+(y-134)**2)/4400)+10*np.exp(-((x-161)**2+(y-138)**2)/4900)
    base *= np.clip((bank-9)/64,0,1)
    base *= np.clip(np.maximum(np.abs(x)-24,np.abs(y-3)-23)/45,0,1)
    base *= np.clip(np.maximum.reduce([x-137,-133-x,y-64,-36-y])/23,0,1)
    fixed = np.full(x.shape,np.nan)
    fixed[(np.abs(x)<=24)&(y>=-20)&(y<=26)] = 0
    fixed[bank<=9] = 0
    for a,b,w,d in plots:
        fixed[Y+b-d//2-1:Y+b+d//2+2,X+a-w//2-1:X+a+w//2+2] = base[Y+b,X+a]
    # Relax the height field with rigid plot tops and limit grades between adjacent lots.
    z = np.where(np.isnan(fixed),base,fixed)
    for _ in range(24):
        z = np.where(np.isnan(fixed), (z*4+np.roll(z,1,0)+np.roll(z,-1,0)+np.roll(z,1,1)+np.roll(z,-1,1))/8, fixed)
        for view in (z,z.T):
            for rows in (view,view[::-1]):
                for i in range(1,len(rows)):
                    np.minimum(rows[i],rows[i-1]+.32,out=rows[i])
        for a,b,w,d in plots:
            region = np.s_[Y+b-d//2-1:Y+b+d//2+2,X+a-w//2-1:X+a+w//2+2]
            fixed[region] = z[region].min()
            z[region] = fixed[region]
    # Carry the flat village floor through the steps to the edge of the southern plot.
    z[(x>=-22)&(x<=2)&(y>=-23)&(y<-20)] = 0
    z -= np.clip((7-bank)*.415,0,1.66)
    for c in crossings:
        if c!=7:
            z = np.where((np.abs(y-c)<=3)&(bank<7),np.maximum(z,-.87),z)
    return np.round(z*100,1), road


def height(x,y):
    i,j = math.floor(x),math.floor(y)
    u,v = x-i,y-j
    a,b = heights[Y+j,X+i:X+i+2]
    c,d = heights[Y+j+1,X+i:X+i+2]
    return float(a+(b-a)*u+(d-b)*v if u>=v else a+(c-a)*v+(d-c)*u)


def tile(points,tint):
    n = len(verts)
    verts.extend(points)
    faces.append((n,n+1,n+2,n+3))
    colors.extend(rgba(tint)*4)


def surface():
    rng = random.Random(46)
    roads = lanes(*np.meshgrid(np.arange(-X,X)+.5,np.arange(-Y,Y)+.5))
    meadow = ['697e3e','6e8541','778f44','819246','839b4d','889e52','91a554']
    for j in range(-Y,Y):
        for i in range(-X,X):
            verts.append((i*100,j*100,heights[Y+j,X+i]))
        verts.append((X*100,j*100,heights[Y+j,-1]))
    for i in range(-X,X+1):
        verts.append((i*100,Y*100,heights[-1,X+i]))
    row = 2*X+1
    for j in range(-Y,Y):
        stream = river(j)
        for i in range(-X,X):
            n=(Y+j)*row+X+i
            faces.extend(((n,n+1,n+row+1),(n,n+row+1,n+row)))
            wave = math.sin(i/9+j/13)+math.cos(j/5-i/16)+math.sin(i/27-j/30)
            index = round(3+wave*.75+rng.uniform(-1.3,1.3))
            color = meadow[max(0,min(6,index))]
            if roads[Y+j,X+i]<rng.uniform(1.45,2.55):
                color=rng.choice(soil)
            if abs(i+.5-stream)<6:
                color=rng.choice(rock)
            if -24<=i<24 and -20<=j<20:
                color=rng.choice(meadow[2:5])
            colors.extend(rgba(color)*6)
    mesh('Hills')
    for s in (-1,1):
        block(s*(EAST*100+50),0,100,2*NORTH*100+200,3500)
        block(0,s*(NORTH*100+50),2*EAST*100,100,3500)


def scatter(name,x,y):
    x,y = round(x*100),round(y*100)
    groups[name].append((x,y,height(x/100,y/100)))


def instances(name):
    obj = mesh(name)
    data = bpy.data.meshes.new(name+' sites')
    data.from_pydata(groups[name],[],[])
    sites = bpy.data.objects.new(name+' sites',data)
    scene.collection.objects.link(sites)
    sites.instance_type='VERTS'
    obj.parent=sites


def brook():
    surface_tiles, glints = [], []
    for j in range(-Y,Y):
        x0,x1 = river(j)*100,river(j+1)*100
        y=j*100
        ford = any(c!=7 and abs(j+.5-c)<3 for c in crossings)
        if not ford and abs(j+.5-7)>2:
            block((x0+x1)/2,y+50,880+abs(x1-x0),101,450).location.z = 25
        for i in range(-6,6):
            a,b = x0+100*i,x1+100*i
            light = ['4da399','52aaa0','58afa2','5db4a4']
            blue = ['227083','207889','237b8c','24788b']
            tint = pick(light if ford or abs(i+.5)>3 else blue)
            surface_tiles.append(([(a,y,-78),(a+100,y,-78),(b+100,y+100,-78),(b,y+100,-78)],tint))
        for i in range(5):
            glints.append((x0+rand(-390,390),y+rand(0,100),-77,rand(6,15),rand(29,82),2,
                                     pick(['85cec2','5bb8b4','92d0c3'])))
        for side in (-1,1):
            if ford:
                for i in range(3):
                    box(x0+side*(120*i+46)+rand(-19,19),y+rand(0,80),-83,rand(45,76),rand(35,65),19,pick(stone))
            elif abs(j+.5-7)>3:
                for _ in range(rand(1,3)):
                    x=x0+side*rand(476,601)
                    z=height(x/100,j)
                    box(x,y,z,rand(49,87),rand(61,131),rand(58,99),pick(rock))
                if rand(0,2):
                    scatter('Reeds',x0/100+side*5.7,j)
    mesh('Banks')
    for points,tint in surface_tiles:
        tile(points,tint)
    mesh('River')
    for glint in glints:
        box(*glint)
    mesh('PreviewGlints')['preview'] = True
    box(0,0,0,5,5,8,'b8f5f4')
    mesh('Droplet', hidden=True)


def bridge(beam,lantern):
    cx,cy=3800,700
    def top(x):
        return 98*(1-(x/800)**2)
    for x in range(-800,800,50):
        tile([(cx+i,cy+j,top(i)) for i,j in [(x,-200),(x+50,-200),(x+50,200),(x,200)]],pick(stone))
    mesh('Deck')
    for x in range(-800,800,50):
        for j in range(7):
            a,b = cx+x,cy+(j-3)*54
            beam((a,b,top(x)-8),(a+49,b,top(x+49)-8),22,pick(stone),52)
        arch = -147+202*math.sqrt(max(0,1-((x+25)/536)**2))
        h=top(x+25)-arch
        box(cx+x+25,cy,arch+h/2-5,51,416,h,pick(rock))
    for s in (-1,1):
        y=cy+s*211
        block(cx,y,1600,47,218)
        for i in range(21):
            t=math.pi*(i+.5)/21
            a,b = 548*math.cos(t),205*math.sin(t)-137
            beam((cx+a*.94,y,b-9),(cx+a*1.04,y,b+32),59,pick(stone),47)
        for x in range(-780,800,60):
            z=top(x)
            for k in range(2):
                box(cx+x,y,z+12+k*28,59,48,30,pick(rock))
            box(cx+x,y,z+59,59,55,14,pick(stone))
            if rand(0,3)==0:
                box(cx+x,y,z+68,45,41,9,pick(leaf))
        for end in (-1,1):
            x=cx+end*740
            for i in range(4):
                box(x,y,18+34*i,72,72,33,pick(stone))
            box(x,y,148,88,88,18,iron)
            lantern(x,y,192)
            box(x,y,218,49,46,9,teal)
            box(x,y,230,20,19,18,brass)
    mesh('Bridge')


def survey():
    for index,(a,b,w,d) in enumerate(plots):
        z=height(a,b)
        marker=bpy.data.objects.new('Plot',None)
        scene.collection.objects.link(marker)
        marker['plot']=index+1
        marker.location=a*100,b*100,z
        marker.scale=w*50,d*50,1
        marker.empty_display_type='CUBE'
        marker.hide_set(True)
        if index>=23:
            continue
        for i in (-1,1):
            for j in (-1,1):
                x,y = a*100+i*w*50,b*100+j*d*50
                box(x,y,z+49,15,15,98,'80472e')
                box(x,y,z+33,18,18,11,brass)
                box(x,y,z+84,19,19,29,teal)
                box(x,y,z+103,23,23,10,gold)
                for k in range(4):
                    box(x+21+10*k,y,z+84,11,6,26-5*k,teal if k<3 else gold)
                for k in range(3):
                    box(x-i*(25+k*28),y,z+2,26,13,5,pick(stone))
                    box(x,y-j*(25+k*28),z+2,13,26,5,pick(stone))
            for k in range(-w//2+2,w//2-1,2):
                box(a*100+k*100,b*100+i*d*50,z+1,36,9,4,'c9b486')
            for k in range(-d//2+2,d//2-1,2):
                box(x,b*100+k*100,z+1,9,36,4,'c9b486')
    mesh('Survey')
    for x in [*range(-13200,-2399,68), *range(4610,13400,68)]:
        center=700+100*float(bend(x/100))
        for k in range(-2,3):
            box(x,center+k*46,1,rand(56,65),rand(35,44),rand(3,6),pick(stone))
    for a,b,w,d in plots:
        for i in range(2):
            box(a*100+(-1)**i*542,b*100-469,73,23,21,146,'79452b')
            box(a*100+(-1)**i*542,b*100-469,152,36,37,29,'ffce74')
            box(a*100+(-1)**i*542,b*100-469,174,48,49,15,teal)
        for k in range(10):
            for side in (-1,1):
                box(a*100+side*35,b*100-780+45*k,1,rand(55,67),rand(35,43),4,pick(stone))
        for side in (-1,1):
            x,y=a*100+side*493,b*100-528
            for i in range(5):
                box(x-side*i*44,y,44,18,19,rand(69,105),'714634')
            for z in [27,61]:
                box(x-side*89,y,z,221,17,14,'925737')
            for i in range(12):
                box(x-side*rand(0,180),y-23,rand(12,48),23,21,21,pick(leaf))
            for i in range(8):
                box(x-side*rand(0,180),y-23,53,12,14,13,pick(['efac49','fff2ce','ed8881']))
    for x in range(-10,-4):
        for y in range(42,54):
            if abs(x*68+500)<174:
                box(x*68,y*46,1,63,41,5,pick(stone))
    for x in range(-12,7):
        for y in range(40,42):
            if abs(x*68+min(500,(y-23)*31))<171:
                box(x*68,y*46,1,62,41,5,pick(stone))
    for x in range(34,45):
        for y in range(-31,40):
            if abs(x-38)<2 or abs(y-15)<3 or (y<11 and abs(y+30)<2):
                box(x*68,y*46,1,63,41,6,pick(stone))
    for x,y in [(-825,2180),(-171,2180),(-815,1873),(260,1431),(2520,1239),(2572,-740),(2550,-128),(2543,1665)]:
        for i in range(6):
            box(x,y,12+i*25,48,48,24,pick(stone))
        box(x,y,194,41,41,61,'ffcb65')
        for z in [161,225]:
            box(x,y,z,63,62,9,iron)
        box(x,y,241,21,21,21,brass)
    mesh('Lanes')


def plants():
    box(0,0,45,54,54,152,'5b3928')
    instances('Trunk')
    for kind in ['Apple','Oak','Fir','Birch']:
        box(0,0,177,49,49,184,'664331' if kind!='Birch' else 'dec8ac')
        if kind=='Fir':
            for i in range(6):
                size=352-48*i
                box(0,0,215+i*88,size,size,117,['1e4a3f','225044','2a5b43','2f6849','427948','598842'][i])
                for s in (-1,1):
                    box(s*size*.43,0,207+i*88,size*.4,size*.72,81,'326549')
        else:
            palette = {'Apple':['4f812f','70972b','93a73b'],'Oak':['315737','44753c','608836'],
                       'Birch':['789738','9bac3d','bfc756']}[kind]
            size = 125 if kind=='Apple' else 162
            box(0,0,254,64,64,200,'664331')
            for i in range(9):
                t=i*math.pi/4
                x,y=(math.sin(t)*size*.87,math.cos(t)*size*.87) if i<8 else (0,0)
                z=rand(246,332)+(90 if i==8 else 0)+(90 if kind!='Apple' else 0)
                box(x*.5,y*.5,z*.73,56,52,124,'64402d')
                box(x,y,z,size,size,151,pick(palette[:2]))
                box(x,y,z+82,size*.87,size*.87,69,pick(palette[1:]))
                if kind=='Apple':
                    for _ in range(4):
                        box(x+rand(-52,52),y-66,z+rand(-49,58),19,17,21,pick(['e06233','ae3630','f08835']))
        instances('Crown'+kind)
    for kind in ['Grass','Flowers','Reeds','Barley','Heather','Shingle']:
        if kind=='Shingle':
            for i in range(4):
                box(rand(-23,23),rand(-23,23),0,rand(8,31),rand(9,24),13,pick(stone))
        else:
            for i in range(9):
                x,y=rand(-36,36),rand(-38,38)
                h=rand(16,39) if kind in ('Grass','Flowers') else rand(40,85)
                color=pick(leaf) if kind!='Barley' else pick(['b58a3d','ba9745','a18236'])
                w=24 if kind=='Heather' else rand(6,14)
                box(x,y,h*.4,w,w,h+12,color)
                if kind=='Flowers' and i%2:
                    box(x,y,h,13,13,13,pick(['f8d163','fff5cc','e88853']))
                if kind=='Barley':
                    box(x,y,h,w,w,29,'e5b455')
                if kind=='Heather':
                    box(x,y,h,w,w,18,pick(['ba81ad','905d92','ac78a6']))
                if kind=='Reeds' and i%3==0:
                    box(x,y,h,9,9,32,'84432c')
        instances(kind)
    for i in range(6):
        x,y=rand(-44,44),rand(-41,41)
        box(x,y,5,rand(47,85),rand(40,73),rand(43,83),pick(rock))
    instances('Scree')


def countryside(market_path):
    wooded = np.zeros(heights.shape,dtype=bool)
    occupied = np.zeros_like(wooded)
    for a,b,w,d in plots:
        occupied[Y+b-d//2-2:Y+b+d//2+3,X+a-w//2-2:X+a+w//2+3]=True
    def tree(x,y,kind):
        scatter('Trunk',x,y)
        scatter('Crown'+kind,x,y)
        j,i = Y+round(y),X+round(x)
        wooded[j-3:j+4,i-3:i+4]=True
    for a,b in orchards:
        for i in range(-2,3):
            for j in range(-2,3):
                x,y = a+i*6,b+j*5
                if roads[Y+y,X+x]>3.4 and abs(x-river(y))>9:
                    tree(x,y,'Apple')
    for a,b in fields:
        for i in range(-15,16):
            for j in range(-11,12):
                x,y=a+i,b+j
                if roads[Y+y,X+x]>3 and abs(x-river(y))>10:
                    occupied[Y+y,X+x]=True
                    if i%5 and j%8:
                        scatter('Barley',x,y)
                        scatter('Barley',x+.4,y+.4)
                    elif i%5==0:
                        scatter('Shingle',x,y)
    occupied[Y+17:Y+38,X-24:X+24]=True
    for _ in range(31000):
        x,y=rand(-X+4,X-4),rand(-Y+4,Y-4)
        j,i = Y+y,X+x
        if abs(x)<=25 and -22<=y<=28 or abs(x-river(y))<=9:
            continue
        if abs(x)<=26 and abs(y)<=26:
            continue
        if occupied[j,i] or wooded[j,i] or roads[j,i]<3.9:
            continue
        fringe = abs(x)>EAST or abs(y)>NORTH
        if not fringe and (math.cos(x/14+y/23)+math.sin(y/11-x/19)<.98 or rand(0,2)):
            continue
        tree(x,y,pick(['Fir','Fir','Oak']) if y>76 or fringe else pick(['Oak','Birch','Fir']))
    for s in (-1,1):
        for i in range(-EAST,EAST+1,3):
            kind = pick(['Oak','Fir'])
            if abs(i-river(s*(NORTH+2)))>6:
                tree(i,s*(NORTH+2),kind)
        for i in range(-NORTH,NORTH+1,3):
            tree(s*(EAST+2),i,pick(['Oak','Fir']))
    for _ in range(87000):
        x,y=rand(-EAST*100,EAST*100)/100,rand(-NORTH*100,NORTH*100)/100
        if abs(x)<23 and abs(y)<18 or abs(x-river(round(y)))<7.7:
            continue
        j,i=Y+round(y),X+round(x)
        if occupied[j,i]:
            continue
        if roads[j,i]<2:
            if rand(0,3)==0:
                scatter('Shingle',x,y)
            continue
        patch=math.sin(y/5+x/6)+math.cos(x/7-y/3)
        if rand(0,25)==0 and roads[j,i]>4:
            kind='Scree'
        elif patch>1.3 and y>52:
            kind='Heather'
        elif patch<-.65:
            kind='Flowers'
        else:
            kind='Grass'
        if -24<y<-17 and market_path(x*100,y*100)<30:
            continue
        scatter(kind,x,y)
    plants()


def build(beam,lantern,market_path):
    global heights, roads
    random.seed(5168)
    heights, roads = layout()
    surface()
    brook()
    bridge(beam,lantern)
    survey()
    countryside(market_path)
    print(f'{len(plots)} plots, {heights.max()/100:.1f}m high, {len(groups["Trunk"])} trees')
