"""Centimetres, east/north/up. Models face south. Box origins are bottom centres."""
import math
import random
import struct
from functools import lru_cache
from pathlib import Path

here = Path(__file__).resolve().parent
out = here.parents[1] / 'Content/Voxels/Dungeon'
models = {}
instances = []
lights = []
solids = []
sides = (-1, 1)
faces = ((0,2,3,1), (4,5,7,6), (0,1,5,4), (2,6,7,3), (0,4,6,2), (1,3,7,5))
stone = 'bc8056 ca9564 d09b67 c88d5b b97c51 d6a16c'.split()
trim = 'e4b47c f0c58b dca66d e8b777'.split()
moss = '615343 735e48 686041 766840 554842'.split()
wood = '532f33 603936 694038 573136 6e443a'.split()
iron, steel, edge, shade = '385556', '678682', 'a4beb0', '25353b'
gold, ochre, bone = 'ffdc82', 'b97a36', 'ebd9ad'
leaf = '325735 54772e 80a43a 44652a 698e34'.split()
red, blue, green, yellow = 'a52532', '185478', '28593b', 'c7831d'
houses = [red, blue, yellow, green]
rng = random.Random()
pick = rng.choice
rand = rng.randint


def model(name, build, *args):
    if name not in models:
        global parts
        parts = models[name] = []
        rng.seed(name)
        build(*args)
        assert parts, name
    return name


def box(x,y,z,w,d,h,c):
    assert min(w,d,h)>0, (x,y,z,w,d,h)
    parts.append((x,y,z,w,d,h,c))


def place(name,x,y,z=0,angle=0,scale=1,action='Static'):
    assert name in models, name
    instances.append((name,x,y,z,angle,scale,action))


def block(x,y,top,w,d,h=180):
    solids.append((y,x,top-h/2,d/2,w/2,h/2))


def light(x,y,z,power=380,radius=480,color='ff993f'):
    lights.append((x,y,z,power,radius,color))


def corners(part):
    x,y,z,w,d,h,c = part
    return [(x+i*w/2,y+j*d/2,z+k*h) for k in (0,1) for j in sides for i in sides]


@lru_cache(None)
def linear(code):
    return tuple((v/255)**2.2 for v in bytes.fromhex(code))


def rows(file, lines):
    (out/file).write_text(''.join(' '.join(map(str,row))+'\n' for row in lines))


def export_meshes(folder):
    folder.mkdir(exist_ok=True,parents=True)
    for name,parts in models.items():
        with (folder/(name+'.vxm')).open('wb') as f:
            f.write(b'VXM2')
            for part in parts:
                rgb = [round(v*255) for v in linear(part[-1])]
                points = [(y,x,z) for x,y,z in corners(part)]
                for a,b,c,d in faces:
                    for t in ((a,b,c),(a,c,d)):
                        f.write(struct.pack('<9f4B',*(v for i in t for v in points[i]),*rgb,255))


def export():
    export_meshes(out)
    rows('layout.txt',((n,y,x,z,-a,s,k) for n,x,y,z,a,s,k in instances))
    rows('lights.txt',((y,x,z,p,r,c) for x,y,z,p,r,c in lights))
    rows('collision.txt',solids)
    print(len(models),'models,',len(instances),'placements,',len(solids),'collision boxes')


def brick(x,y,z,w,d,h,palette=stone):
    box(x,y,z,w,d,h,pick(palette))
    if w>=24:
        for i in range(rand(1,3)):
            box(x+rand(-int(w/2)+8,int(w/2)-8),y-d/2,z+rand(2,int(h)-5),rand(4,14),1,4,pick(palette))


def wall(height,style):
    for j in range(height//30):
        gap = 0
        if style in ('Arch','Slit','Window','Stepped') and 2<=j<9:
            gap = dict(Arch=60,Slit=30,Window=48,Stepped=55)[style]
            if j==8 and style!='Window':
                gap -= 12
        for i in range(-3,4):
            x = i*60+(j%2)*30
            a,b = max(-150,x-30),min(150,x+30)
            if gap:
                if x<0: b=min(-gap,b)
                else: a=max(gap,a)
            if b<=a: continue
            patch = abs(x+35)+abs(j-5)*34<80
            p = moss if style=='Ruin' or (style=='Hollow' and patch) else stone
            depth = 46 if patch and style=='Relief' else 33+rand(0,2)
            brick((a+b)/2,0,j*30,b-a-1,depth,29,p)
    if style=='Plaster':
        box(0,-18,0,300,4,height-32,'c18c61')
        for _ in range(13):
            box(rand(-131,131),-20,rand(1,height-51),rand(6,35),2,rand(3,14),pick(stone))
    for i in range(5):
        brick(i*60-120,0,height,59,48,22,moss if style=='Ruin' else trim)


def pillar(h,ruin=False,slim=False):
    p = moss if ruin else stone
    w = 34 if slim else 64
    for z in range(0,h,30):
        brick(0,0,z,w,w,29,p)
        for s in sides:
            box(s*(w/2-5),0,z,7,w+4,30,pick(p))
    for z in (0,78,h-45,h-22):
        if z<h:
            brick(0,0,z,w+14,w+14,21,p if ruin else trim)
    if ruin and h<330:
        for i in range(6):
            box(rand(-20,20),rand(-20,20),h,15,16,rand(5,32),pick(moss))


def tile(style):
    p = moss if style=='Basalt' else stone
    box(0,0,-38,149,149,32,'855138' if p==stone else '46323a')
    if style.startswith('Path') or style=='Grass':
        box(0,0,-9,150,150,9,'98734e')
        for i in range(-4,5):
            for j in range(-4,5):
                if (abs(i)<2 and ('N' in style and j>=0 or 'S' in style and j<=0) or
                    abs(j)<2 and ('W' in style and i<=0 or 'E' in style and i>=0)):
                    continue
                box(i*16.6,j*16.6,-6,16.7,16.7,rand(7,10),pick(leaf))
                if rand(0,12)==0:
                    box(i*17,j*17,2,4,5,rand(5,14),pick(leaf))
        return
    if style=='Earth':
        box(0,0,-9,150,150,9,'c2976d')
    else:
        for i in (-1,1):
            for j in (-1,1):
                box(i*37.5,j*37.5,-8,74,74,8,pick(p))
    for _ in range(4):
        x,y=rand(-55,55),rand(-55,55)
        for i in range(3):
            box(x+rand(-9,9),y+i*5,0,rand(5,17),4,.6,pick(p))


def cliff(style):
    box(0,0,-300,294,294,299,'563b38' if style!='Earth' else '996a50')
    for s in sides:
        for i in range(5):
            for j in range(8):
                if style=='Earth' and rand(0,5): continue
                w=58
                z=-300+j*37
                for a,b in ((1,0),(0,1)):
                    box((i-2)*60*a+s*147*b,(i-2)*60*b+s*147*a,z,w*a+6*b,w*b+6*a,36,
                        pick(moss if style=='Basalt' else stone))
        for i in range(10):
            box(i*30-135,148*s,-310,29,12,rand(25,70),'493034')


def flight(steps):
    for i in range(steps):
        for s in sides:
            brick(s*50,i*30+15,0,99,30,12*(i+1),trim)
            box(s*50,i*30+2,12*i+6,99,8,6,pick(stone))


def rail(length):
    for x in range(0,length,50):
        box(x+25-length/2,0,0,49,32,14,pick(trim))
        box(x+25-length/2,0,82,49,34,14,pick(trim))
        box(x+25-length/2,0,14,18,18,68,pick(stone))
        box(x+25-length/2,0,55,26,26,12,pick(stone))


def lintel():
    for s in sides:
        for i in range(10):
            brick(s*127,0,i*30,46,54,29)
        for z in (0,208,269):
            brick(s*127,0,z,60,62,28,trim)
        for i in range(3):
            brick(s*(110-i*12),0,235+i*15,44,55,15,trim)
    for i in range(-3,4):
        brick(i*44,0,300,43,66,34,trim)
    brick(0,0,282,54,74,59,trim)


def hasp(x,y,z):
    box(x,y,z,23,9,25,shade)
    for s in sides:
        box(x+s*10,y-5,z,5,8,26,steel)
    box(x,y-6,z+21,21,9,6,edge)
    box(x,y-6,z,21,8,5,iron)
    box(x,y-9,z+8,5,6,9,edge)


def door(w,h):
    for i in range(w//20):
        x=i*20+10
        box(x,0,0,19.7,16,h,pick(wood))
        for j in range(6):
            box(x+rand(-6,6),-8,rand(0,h-24),4,2,rand(5,23),pick(wood))
    for z in (h*.21,h*.72):
        box(w*.42,-10,z,w*.84,9,24,iron)
        box(w*.42,-15,z+4,w*.84,3,17,steel)
        for i in range(3):
            box(9+i*w*.31,-18,z+9,6,5,6,edge)
    hasp(w-19,-12,h*.47)


def bars(w,h,gate=False,broken=False):
    for z in (0,h-10):
        box(w/2,0,z,w+8,14,10,iron)
        box(w/2,-7,z+5,w+8,3,4,edge)
    for x in range(10,w,20):
        cut = broken and w*.3<x<w*.68
        for z in range(10,h-10,15):
            if cut and 50<z<h-70: continue
            off=(z-40)*.3 if cut and z<60 else 0
            box(x+off,0,z,8,9,15,pick([steel,steel,iron]))
            box(x+off-3,-5,z,2,2,15,edge)
    if gate:
        hasp(w-20,-6,h*.4)
        box(w/2,0,h-40,w,11,7,steel)


def architecture():
    for h in (150,300):
        for style in ('Brick','Plaster','Hollow','Relief','Ruin','Arch','Window','Slit','Stepped'):
            if h==300 or style in ('Brick','Plaster','Hollow','Relief','Ruin'):
                model(style+str(h),wall,h,style)
    for h in (60,120,180,240,300,330):
        for style in ('Column','Rubble','Fluted'):
            model(style+str(h),pillar,h,style=='Rubble',style=='Fluted')
    for n in ('Earth','Stone','Basalt','Grass','PathNS','PathEW','PathNE','PathNW','PathSE','PathSW','PathNSE','PathNSW','PathNSEW'):
        model(n,tile,n)
    for n in ('Earth','Stone','Basalt'):
        model(n+'Block',cliff,n)
    for n in (3,5,10): model('Steps'+str(n),flight,n)
    for n in (150,300): model('Rail'+str(n),rail,n)
    model('Portal',lintel)
    for w in (60,100,120,160): model('Door'+str(w),door,w,235)
    for h in (150,240):
        for n in ('Grid','Bent','Gate'):
            model(n+str(h),bars,120 if n=='Gate' else 180,h,n=='Gate',n=='Bent')

def chest(w,d,lid):
    h=d*.59
    if lid:
        for i in range(10):
            z=h*.67-(i-4.5)**2*h*.022
            box(0,-d*(i+.5)/10,0,w,d/10,z,pick(wood))
            for s in sides:
                box(s*(w/2-4),-d*(i+.5)/10,0,9,d/10,z+3,pick([steel,edge]))
        box(0,-d/2,0,w+3,d+3,6,iron)
        hasp(0,-d-2,-14)
    else:
        box(0,0,0,w,d,7,wood[0])
        for s in sides:
            for i in range(4):
                box(0,s*(d/2-4),i*h/4,w,8,h/4,pick(wood))
                box(s*(w/2-4),0,i*h/4,8,d,h/4,pick(wood))
            for t in sides:
                box(s*(w/2-4),t*(d/2-4),0,11,11,h,steel)
            for z in (0,h-6):
                box(0,s*d/2,z,w+3,6,6,steel)
                box(s*w/2,0,z,6,d,6,iron)
        for i in range(w):
            x=rand(-w//2+14,w//2-14)
            y=rand(-d//2+14,d//2-14)
            box(x,y,7,9,9,rand(int(h*.5),int(h)-7),pick([gold,ochre,'f7b634','ffce57']))


sigils = [
    ('....###....','...#...#...','#...#.#...#','.#...#...#.','..##...##..','#...###...#','.##.....##.'),
    ('##..###..##','#..#...#..#','..#..#..#..','#..#...#..#','##..###..##'),
    ('#..#####..#','..#.....#..','.#..###..#.','...#...#...','....###....','..#.....#..','...#####...'),
    ('.....#.....','...#####...','.#.#...#.#.','#..#####..#','.#.#...#.#.','...#####...','.....#.....')]


def cloth(house,banner=False,design=0):
    c=houses[house]
    thread=[gold,'c6d6c1','ffe19f','ebdd87'][house]
    def stitch(x,y,w,d,color,top=0):
        if banner: box(x,-top*1.6,y-d/2,w,3,d,color)
        else: box(x,y,top*1.6,w,d,2,color)
    if banner:
        for i in range(-9,10):
            length=158 if (abs(i)<4)==(house in (0,2)) else 132
            stitch(i*6,80-length/2,6,length,c if abs(i)<9 else thread)
            stitch(i*6,83-length,6,6,thread,1)
            if i%4==0:
                stitch(i*6,20,6,113,['8b2130','174761','af681c','234c32'][house],1)
        stitch(0,78,114,5,thread,2)
        box(0,0,82,136,9,8,ochre)
    else:
        stitch(0,0,142,142,c)
        if design==1: return
        for s in sides:
            stitch(s*70,0,4,142,thread,1)
            if design!=2:
                stitch(0,s*78,108,16,c)
                stitch(0,s*84,108,4,thread,1)
                for t in sides:
                    stitch(t*51,s*76,4,16,thread,1)
                    stitch(t*61,s*69,18,4,thread,1)
                    stitch(t*18,s*63,5,10,thread,1)
                stitch(0,s*58,33,5,thread,1)
            for t in sides:
                stitch(s*56,35*t,5,17,thread,1)
                stitch(s*49,28*t,6,5,thread,1)
        if design!=0: return
    for j,row in enumerate(sigils[house]):
        for i,v in enumerate(row):
            if v=='#': stitch((i-5)*7,(6 if banner else 3)*7-j*7,7,7,thread,2)


def bed(house):
    c=houses[house]
    for s in sides:
        for t in sides:
            box(67*s,110*t,0,12,12,118 if t>0 else 45,pick(wood))
        box(0,108,46,134,12,45,pick(wood))
    box(0,0,28,138,222,16,wood[0])
    box(0,0,44,130,213,19,'d6ba8f')
    box(0,72,63,79,41,16,'f5e1b5')
    box(0,-32,45,138,155,25,c)
    box(0,37,68,142,20,8,c)
    box(0,-92,70,105,4,2,gold)
    for s in sides:
        box(s*51,-35,70,4,115,2,gold)
        box(s*37,-81,70,6,6,2,gold)


def knight(house):
    c=houses[house] if house!=4 else iron
    for s in sides:
        x=19*s
        box(x,-6,0,29,53,12,shade)
        box(x,-6,12,27,48,10,steel)
        box(x,0,22,25,30,62,iron)
        box(x,-12,28,19,10,42,steel)
        box(x,-16,57,27,11,18,edge)
        box(x,0,76,34,44,27,c)
        box(x*2,0,108,22,36,35,iron)
        box(x*2,0,131,28,43,20,c)
        box(x*2,0,143,29,43,9,steel)
        box(x*2,0,152,23,35,6,edge)
        box(x*2,-26,105,22,50,21,steel)
        box(x*2,-32,118,24,18,10,edge)
        box(x,-45,106,28,21,21,iron)
        box(x,-53,111,24,10,15,steel)
    box(0,0,88,55,42,60,iron)
    box(0,-16,108,48,22,37,steel)
    box(0,-25,132,48,9,15,c)
    box(0,-31,132,11,5,15,edge)
    box(0,0,150,44,45,40,shade)
    box(0,0,152,51,53,18,steel)
    box(0,0,177,54,55,17,steel)
    box(0,1,194,44,43,8,iron)
    box(0,8,202,10,53,9,steel)
    box(0,-28,181,54,6,7,edge)
    box(0,-28,164,7,7,16,iron)
    for i in range(-2,3): box(i*8,-27,155,3,4,10,shade)
    box(0,-48,0,14,9,103,edge)
    box(0,-54,10,4,4,85,steel)
    box(0,-48,97,62,16,10,iron)
    box(0,-48,106,12,12,20,shade)
    box(0,-48,126,17,16,13,edge)


def furniture(w,d,h,shelves,back):
    for s in sides:
        for t in sides: box((w/2-8)*s,(d/2-7)*t,0,9,9,h,wood[0])
        if back:
            box((w/2-8)*s,d/2-7,h,9,9,55,wood[0])
    if back: box(0,d/2-7,h+30,w,9,18,pick(wood))
    for j in range(shelves):
        z=h-j*64-10
        for i in range(4):
            y=(i-1.5)*d/4
            box(0,y,z,w,d/4-1,10,pick(wood))
            for _ in range(3):
                box(rand(-w//3,w//3),y+rand(-3,3),z+10,w/6,3,.6,pick(wood))


def book(c):
    box(0,0,0,32,41,9,c)
    box(2,-1,2,31,40,5,bone)
    box(0,0,9,32,41,2,c)
    box(0,0,11,9,9,1,gold)
    for s in sides: box(0,15*s,11,30,2,1,ochre)


def picture(kind):
    box(0,0,0,106,10,124,wood[0])
    box(0,-5,7,92,3,110,'563734' if kind<2 else 'b59264')
    if kind<2:
        c=houses[kind]
        box(0,-8,14,65,3,24,c)
        box(0,-8,38,43,3,14,c)
        box(0,-8,60,32,3,34,bone)
        box(-6,-9,84,38,4,16,shade)
        box(-14,-9,68,18,4,22,shade)
        box(17,-9,70,8,4,8,bone)
    elif kind==2:
        box(-21,-7,68,23,4,23,gold)
        for i in range(-4,5): box(i*10,-8,8,10,4,60-abs(i-2)*7,green)
    else:
        for i in range(6): box(-9,-7,25+i*14,rand(32,64),4,5,wood[2])


def wardrobe():
    box(0,0,0,126,67,12,wood[0])
    box(0,29,11,120,8,220,wood[0])
    for s in sides: box(57*s,0,11,9,68,220,pick(wood))
    for z in (90,162,231): box(0,0,z,122,68,9,pick(wood))


def furnishings():
    for w,d in [(60,46),(90,72),(160,74),(200,94)]:
        model('Chest'+str(w),chest,w,d,False)
        model('Lid'+str(w),chest,w,d,True)
    for i in range(4):
        model('Banner'+str(i),cloth,i,True)
        model('Bed'+str(i),bed,i)
        model('Book'+str(i),book,houses[i])
        model('Painting'+str(i),picture,i)
        for j in range(4): model(f'Rug{i}_{j}',cloth,i,False,j)
    for i in range(5): model('Knight'+str(i),knight,i)
    for name,args in dict(Table=(180,165,85,1,False),Shelf=(166,60,181,3,False),
                          Bench=(160,46,46,1,False),Settle=(150,48,46,1,True),
                          Chair=(52,51,45,1,True),Stool=(51,51,45,1,False),
                          Desk=(160,78,80,1,False)).items():
        model(name,furniture,*args)
    model('Wardrobe',wardrobe)


def bridge(broken,ropes):
    for i in range(12):
        y=i*25-137.5
        z=-22+int(21*(y/138)**2)
        if broken and i in (4,5,8):
            box(80,y,z-15,58,22,10,wood[0])
            continue
        box(0,y,z-12,216,23,12,pick(wood))
        for s in sides:
            box(92*s,y,z,6,6,3,ochre)
            box(70*s,y,z-25,10,26,13,wood[0])
        box(rand(-50,50),y,z,75,4,1,pick(wood))
    if ropes:
        for s in sides:
            for t in sides:
                box(s*114,t*147,-58,11,11,165,wood[0])
                box(s*114,t*147,88,20,20,12,ochre)
            for i in range(50):
                y=i*6-147
                box(s*114,y,54+int(40*(y/147)**2),8,7,9,pick(trim))


def ladder(n,metal):
    for s in sides: box(s*33,0,0,10,14,30*n+20,steel if metal else wood[1])
    for i in range(n): box(0,0,12+i*30,62,10,9,edge if metal else pick(wood))


def railtrack(metal):
    for i in range(6): box(0,i*25-63,0,128,15,7,iron if metal else pick(wood))
    for s in sides: box(s*48,0,7,12,150,9,steel)


def cart(wheels):
    for s in sides:
        if wheels:
            for t in sides:
                box(48*s,43*t,0,14,30,30,shade)
                box(55*s,43*t,7,6,17,17,steel)
        for i in range(4):
            box(0,s*(64+i*3),24+i*17,99+i*6,10,17,iron if i!=3 else steel)
            box(s*(44+i*3),0,24+i*17,10,126+i*6,17,iron if i!=3 else steel)
    box(0,0,23,97,128,11,shade)


def pot(n):
    for i,w in enumerate((28,39,45,46,43,33,26,34)[:n]):
        box(0,0,i*8,w,w,8,pick(stone))
    box(0,0,8*n,23,23,1,shade)


def skull():
    box(0,0,6,26,23,20,bone)
    box(0,0,26,20,18,4,bone)
    for s in sides:
        box(s*7,-12,12,7,3,8,shade)
        box(s*5,-7,0,4,8,7,bone)
    box(0,-12,8,4,3,4,shade)


def skeleton(shield):
    for s in sides:
        box(13*s,0,0,6,8,66,bone)
        box(13*s,-8,0,8,21,6,bone)
        box(13*s,0,33,10,10,9,'b49674')
        box(24*s,0,77,6,7,33,bone)
        box(24*s,-14,76,7,33,7,bone)
    box(0,0,60,34,11,10,bone)
    box(0,0,65,6,8,58,bone)
    for i in range(4): box(0,0,83+i*8,32+i*5,12,4,bone)
    box(0,0,118,28,26,27,bone)
    for s in sides: box(s*8,-14,128,7,5,8,shade)
    box(-25,-26,61,6,6,93,steel)
    box(-25,-26,90,35,7,6,ochre)
    if shield:
        box(24,-32,45,44,8,53,wood[1])
        box(24,-37,51,34,4,41,ochre)
        box(24,-42,66,14,7,14,steel)


def tool(i):
    if i<2:
        box(0,0,0,6,34,6,gold)
        box(6,-14,0,12,5,6,gold)
        for s in sides:
            box(10*s,22,0,5,19,6,gold)
            box(0,22+s*8,0,20,5,6,gold)
        if i: box(6,-5,0,12,5,6,gold)
    else:
        box(0,0,0,7,84,7,wood[1])
        if i==2:
            box(0,16,0,13,76,8,edge)
            box(0,-22,0,44,9,10,steel)
            box(0,-43,0,11,9,10,ochre)
        else:
            box(0,33,0,52 if i==3 else 32,10,11,steel)
            for s in sides: box(s*23,26,0,9,21 if i==3 else 35,10,edge)


def vine(n):
    x=0
    for i in range(n):
        x+=pick([-6,6])
        box(x,0,-12*i,10,9,16,green)
        box(x+(-1)**i*10,-6,-12*i,21,18,8,pick(leaf))
        box(x,-7,-12*i+6,10,13,6,pick(leaf))


def brazier(h):
    if h:
        brick(0,0,0,57,57,h)
        for z in (0,h-19): brick(0,0,z,68,68,18,trim)
    for i in range(4):
        box(0,0,h+i*7,44+i*10,44+i*10,7,iron if i!=2 else ochre)
    box(0,0,h+28,55,55,4,shade)


def flame():
    for i in range(12):
        box(rand(-17,17),rand(-17,17),0,12,12,rand(14,47),pick(['ff8928','ffbd36','ffe78e']))
    box(0,0,0,16,16,56,'ffda60')
    box(6,0,53,9,10,14,'ffaf33')
    for _ in range(6): box(rand(-26,26),rand(-26,26),rand(44,110),3,3,5,'ff8011')


def trap(spikes):
    if spikes:
        for i in range(-2,3):
            for j in range(-2,3):
                for k in range(3): box(20*i,20*j,k*15,10-3*k,10-3*k,15,steel if k<2 else edge)
    else:
        box(0,0,0,112,112,5,iron)
        for i in range(-2,3):
            for j in range(-2,3): box(20*i,20*j,5,13,13,2,shade)


def extras():
    model('Pergola',bower,False)
    model('Trellis',bower,True)
    model('Map',scroll)
    model('Gantry',pier)
    for n in (3,6,9): model('Debris'+str(n),debris,n)
    for w in (60,100): model('RightDoor'+str(w),back_door,w)

    for i in range(4): model('Bridge'+str(i),bridge,i%2,i<2)
    for n in (4,7,10):
        for i in range(2): model(f'Ladder{n}_{i}',ladder,n,i)
    for i in range(2):
        model('Rails'+str(i),railtrack,i)
        model('Cart'+str(i),cart,i)
        model('Bones'+str(i),skeleton,i)
    for i in range(3,9): model('Jar'+str(i),pot,i)
    for i,n in enumerate(('Key','WardKey','Sword','Pick','Axe')): model(n,tool,i)
    for i in (4,8,14,20): model('Ivy'+str(i),vine,i)
    for i in (0,60,140,210): model('Brazier'+str(i),brazier,i)
    model('Flame',flame)
    model('Skull',skull)
    model('Plate',trap,False)
    model('Spikes',trap,True)
    model('Bone',box,0,0,0,8,43,7,bone)
    model('Switch',box,0,0,0,14,43,12,steel)
    model('Coping',box,0,0,0,30,74,16,trim[1])
    model('Pit',box,0,0,-1800,15000,15000,50,'18121e')


def bower(grown):
    for s in sides:
        for t in sides:
            box(s*106,t*97,0,15,15,240,pick(wood))
            box(s*106,t*97,0,25,25,26,ochre)
        box(s*106,0,228,22,244,20,pick(wood))
    for j in range(10):
        box(0,j*26-117,248,263,19,12,pick(stone))
    if grown:
        for i in range(9):
            x=rand(-107,107)
            for j in range(14):
                x+=rand(-7,7)
                box(x,117-j*18,260,16,19,6,green)
                box(x+pick([-10,10]),117-j*18,266,25,18,rand(6,15),pick(leaf))
            for j in range(rand(2,9)):
                box(x,-134,260-14*j,13,16,17,pick(leaf))


def debris(n):
    for _ in range(n):
        box(rand(-40,40),rand(-32,32),0,rand(8,22),rand(8,21),rand(6,17),pick(stone))


def scroll():
    box(0,0,0,53,43,3,bone)
    for s in sides: box(27*s,0,0,8,47,9,'d0ac72')
    for i in range(6): box(-8,i*5-13,3,rand(10,26),2,1,'936244')


def pier():
    for s in sides:
        box(s*103,0,0,16,18,240,wood[2])
        box(s*103,0,208,27,27,19,ochre)
    box(0,0,235,260,22,19,wood[1])
    for i in range(5): box(51*i-102,0,253,45,33,13,pick(wood))



def back_door(w):
    door(w,235)
    parts[:] = [(x,-y,z,a,b,h,c) for x,y,z,a,b,h,c in parts]
